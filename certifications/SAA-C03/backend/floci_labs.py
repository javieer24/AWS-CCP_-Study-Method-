# floci_labs.py — Labs interactivos en vivo contra Floci (emulador local de AWS)
#
# Floci (https://github.com/floci-io/floci) corre en Docker en localhost:4566.
# Este backend corre en la MISMA máquina, así que puede llamar boto3 directo
# contra ese endpoint sin restricciones de CORS de navegador.
#
# Alcance deliberadamente FIJO y SEGURO: cada acción es una demo idempotente,
# de un solo propósito, que crea sus propios recursos de prueba (con nombre
# fijo "saa-c03-lab-*") y los limpia al final. No hay ejecución de comandos
# arbitrarios ni parámetros libres que lleguen a boto3: todo está hardcodeado.

import io
import json
import time
import uuid
import zipfile
from typing import Any, Dict

import boto3
from botocore.config import Config as BotoConfig
from botocore.exceptions import BotoCoreError, ClientError, EndpointConnectionError

FLOCI_ENDPOINT = "http://localhost:4566"
REGION = "us-east-1"
DUMMY_CREDS = {"aws_access_key_id": "test", "aws_secret_access_key": "test"}

# Nombres fijos de recursos de demo — no configurables desde el cliente.
BUCKET_NAME = "saa-c03-lab-bucket"
QUEUE_NAME = "saa-c03-lab-queue.fifo"
STREAM_NAME = "saa-c03-lab-stream"
TABLE_NAME = "saa-c03-lab-table"
LAMBDA_FN_NAME = "saa-c03-lab-fn"
SNS_TOPIC_NAME = "saa-c03-lab-topic"
SNS_FANOUT_QUEUE_NAME = "saa-c03-lab-fanout-queue"
IAM_ROLE_NAME = "saa-c03-lab-role"
CFN_STACK_NAME = "saa-c03-lab-stack"
CFN_BUCKET_NAME = "saa-c03-lab-cfn-bucket"


class FlociUnavailableError(Exception):
    """Se lanza cuando Floci no responde en localhost:4566."""
    pass


def _client(service: str):
    """Crea un cliente boto3 apuntando a Floci, con timeouts cortos
    para no colgar la petición HTTP si Floci no está corriendo."""
    cfg = BotoConfig(
        connect_timeout=2,
        read_timeout=5,
        retries={"max_attempts": 1},
    )
    return boto3.client(
        service,
        endpoint_url=FLOCI_ENDPOINT,
        region_name=REGION,
        config=cfg,
        **DUMMY_CREDS,
    )


def check_floci_health() -> Dict[str, Any]:
    """Comprueba si Floci está arriba. No lanza excepción: siempre
    devuelve un dict para que el frontend pueda mostrar un mensaje claro."""
    try:
        s3 = _client("s3")
        s3.list_buckets()
        return {"available": True, "endpoint": FLOCI_ENDPOINT}
    except Exception as exc:
        return {
            "available": False,
            "endpoint": FLOCI_ENDPOINT,
            "error": str(exc),
            "hint": (
                "Floci no está corriendo. Inícialo con: "
                "docker run -d --name floci -p 4566:4566 floci/floci"
            ),
        }


def _wrap_errors(fn):
    def inner(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except (EndpointConnectionError, ConnectionError) as exc:
            raise FlociUnavailableError(
                "No se pudo conectar a Floci en localhost:4566. "
                "¿Está corriendo el contenedor Docker? "
                "Inícialo con: docker run -d --name floci -p 4566:4566 floci/floci"
            ) from exc
        except (ClientError, BotoCoreError) as exc:
            raise FlociUnavailableError(f"Error de Floci/AWS SDK: {exc}") from exc
    return inner


# ─── S3: bucket + objeto + presigned URL + lifecycle rule ──────────────────

@_wrap_errors
def run_s3_demo() -> Dict[str, Any]:
    """Crea un bucket demo, sube un objeto, genera una URL prefirmada,
    configura una regla de lifecycle (STANDARD_IA a 30 días) y la
    lee de vuelta. Limpia todo al final."""
    s3 = _client("s3")
    steps = []

    s3.create_bucket(Bucket=BUCKET_NAME)
    steps.append({"step": "create_bucket", "bucket": BUCKET_NAME, "ok": True})

    key = "demo/hello.txt"
    body = b"Hola desde el lab de S3 (SAA-C03) via Floci"
    s3.put_object(Bucket=BUCKET_NAME, Key=key, Body=body)
    steps.append({"step": "put_object", "key": key, "size_bytes": len(body)})

    listing = s3.list_objects_v2(Bucket=BUCKET_NAME)
    objects = [o["Key"] for o in listing.get("Contents", [])]
    steps.append({"step": "list_objects", "objects": objects})

    presigned = s3.generate_presigned_url(
        "get_object", Params={"Bucket": BUCKET_NAME, "Key": key}, ExpiresIn=300
    )
    steps.append({"step": "generate_presigned_url", "url": presigned})

    lifecycle_cfg = {
        "Rules": [
            {
                "ID": "demo-ia-after-30-days",
                "Filter": {"Prefix": "demo/"},
                "Status": "Enabled",
                "Transitions": [{"Days": 30, "StorageClass": "STANDARD_IA"}],
            }
        ]
    }
    s3.put_bucket_lifecycle_configuration(
        Bucket=BUCKET_NAME, LifecycleConfiguration=lifecycle_cfg
    )
    read_back = s3.get_bucket_lifecycle_configuration(Bucket=BUCKET_NAME)
    steps.append({"step": "lifecycle_rule", "rules": read_back.get("Rules", [])})

    # Limpieza
    s3.delete_object(Bucket=BUCKET_NAME, Key=key)
    s3.delete_bucket(Bucket=BUCKET_NAME)
    steps.append({"step": "cleanup", "ok": True})

    return {"demo": "s3", "steps": steps}


# ─── SQS FIFO: MessageGroupId y orden garantizado por grupo ────────────────

@_wrap_errors
def run_sqs_fifo_demo() -> Dict[str, Any]:
    """Crea una cola FIFO, envía mensajes con distintos MessageGroupId,
    los recibe y muestra el orden real — la contraparte directa de
    Kinesis partition key para el tema débil 'SQS FIFO vs Kinesis'."""
    sqs = _client("sqs")
    steps = []

    queue = sqs.create_queue(
        QueueName=QUEUE_NAME,
        Attributes={"FifoQueue": "true", "ContentBasedDeduplication": "true"},
    )
    queue_url = queue["QueueUrl"]
    steps.append({"step": "create_queue", "queue_url": queue_url})

    messages = [
        {"body": "pedido-1 creado", "group": "cliente-A"},
        {"body": "pedido-2 creado", "group": "cliente-B"},
        {"body": "pedido-1 pagado", "group": "cliente-A"},
        {"body": "pedido-1 enviado", "group": "cliente-A"},
        {"body": "pedido-2 pagado", "group": "cliente-B"},
    ]
    for i, m in enumerate(messages):
        sqs.send_message(
            QueueUrl=queue_url,
            MessageBody=m["body"],
            MessageGroupId=m["group"],
            MessageDeduplicationId=f"{uuid.uuid4()}-{i}",
        )
    steps.append({"step": "send_messages", "sent": len(messages)})

    received = []
    for _ in range(5):
        resp = sqs.receive_message(
            QueueUrl=queue_url,
            MaxNumberOfMessages=10,
            MessageAttributeNames=["All"],
            AttributeNames=["MessageGroupId"],
            WaitTimeSeconds=1,
        )
        for msg in resp.get("Messages", []):
            received.append({
                "body": msg["Body"],
                "group_id": msg.get("Attributes", {}).get("MessageGroupId"),
            })
            sqs.delete_message(QueueUrl=queue_url, ReceiptHandle=msg["ReceiptHandle"])
        if len(received) >= len(messages):
            break
        time.sleep(0.3)

    steps.append({"step": "receive_messages_in_order", "order_received": received})

    sqs.delete_queue(QueueUrl=queue_url)
    steps.append({"step": "cleanup", "ok": True})

    return {"demo": "sqs_fifo", "steps": steps}


# ─── Kinesis: partition key determina el shard, NO el orden global ────────

@_wrap_errors
def run_kinesis_demo() -> Dict[str, Any]:
    """Crea un stream de 1 shard, pone records con distintas partition
    keys y los lee agrupados por shard — para contrastar con SQS FIFO:
    aquí la partition key decide el shard de destino, no un orden
    estricto global como el MessageGroupId de SQS FIFO."""
    kinesis = _client("kinesis")
    steps = []

    kinesis.create_stream(StreamName=STREAM_NAME, ShardCount=1)
    waiter_tries = 0
    while waiter_tries < 10:
        desc = kinesis.describe_stream(StreamName=STREAM_NAME)
        if desc["StreamDescription"]["StreamStatus"] == "ACTIVE":
            break
        time.sleep(0.5)
        waiter_tries += 1
    steps.append({"step": "create_stream", "stream": STREAM_NAME})

    records = [
        {"data": "sensor-temp-101:22.5C", "partition_key": "sensor-101"},
        {"data": "sensor-temp-202:19.0C", "partition_key": "sensor-202"},
        {"data": "sensor-temp-101:22.7C", "partition_key": "sensor-101"},
        {"data": "sensor-temp-101:23.0C", "partition_key": "sensor-101"},
    ]
    for r in records:
        kinesis.put_record(
            StreamName=STREAM_NAME,
            Data=r["data"].encode("utf-8"),
            PartitionKey=r["partition_key"],
        )
    steps.append({"step": "put_records", "sent": len(records)})

    shards = kinesis.describe_stream(StreamName=STREAM_NAME)["StreamDescription"]["Shards"]
    read_records = []
    for shard in shards:
        shard_id = shard["ShardId"]
        iterator = kinesis.get_shard_iterator(
            StreamName=STREAM_NAME, ShardId=shard_id, ShardIteratorType="TRIM_HORIZON"
        )["ShardIterator"]
        out = kinesis.get_records(ShardIterator=iterator, Limit=50)
        for rec in out.get("Records", []):
            read_records.append({
                "shard_id": shard_id,
                "partition_key": rec["PartitionKey"],
                "data": rec["Data"].decode("utf-8", errors="replace"),
            })
    steps.append({"step": "read_records_by_shard", "records": read_records})

    kinesis.delete_stream(StreamName=STREAM_NAME)
    steps.append({"step": "cleanup", "ok": True})

    return {"demo": "kinesis", "steps": steps}


# ─── DynamoDB: clave de partición + clave de ordenamiento, query ───────────

@_wrap_errors
def run_dynamodb_demo() -> Dict[str, Any]:
    """Crea una tabla con clave compuesta (partición + ordenamiento) en modo
    on-demand (PAY_PER_REQUEST), inserta items, hace un query por partición
    y muestra el modo de capacidad. Limpia la tabla al final."""
    ddb = _client("dynamodb")
    steps = []

    ddb.create_table(
        TableName=TABLE_NAME,
        AttributeDefinitions=[
            {"AttributeName": "pk", "AttributeType": "S"},
            {"AttributeName": "sk", "AttributeType": "S"},
        ],
        KeySchema=[
            {"AttributeName": "pk", "KeyType": "HASH"},
            {"AttributeName": "sk", "KeyType": "RANGE"},
        ],
        BillingMode="PAY_PER_REQUEST",
    )
    waiter_tries = 0
    while waiter_tries < 10:
        desc = ddb.describe_table(TableName=TABLE_NAME)["Table"]
        if desc["TableStatus"] == "ACTIVE":
            break
        time.sleep(0.5)
        waiter_tries += 1
    billing_mode = desc.get("BillingModeSummary", {}).get("BillingMode", "PAY_PER_REQUEST")
    steps.append({"step": "create_table", "table": TABLE_NAME, "billing_mode": billing_mode})

    items = [
        {"pk": "USER#101", "sk": "PROFILE#101", "name": "Ana", "role": "architect"},
        {"pk": "USER#101", "sk": "ORDER#1", "amount": "250"},
        {"pk": "USER#202", "sk": "PROFILE#202", "name": "Luis", "role": "dev"},
    ]
    for it in items:
        ddb.put_item(TableName=TABLE_NAME, Item={k: {"S": v} for k, v in it.items()})
    steps.append({"step": "put_items", "count": len(items)})

    query = ddb.query(
        TableName=TABLE_NAME,
        KeyConditionExpression="pk = :pk",
        ExpressionAttributeValues={":pk": {"S": "USER#101"}},
    )
    found = [{k: v["S"] for k, v in it.items()} for it in query.get("Items", [])]
    steps.append({"step": "query_by_partition_key", "pk": "USER#101", "items": found})

    ddb.delete_table(TableName=TABLE_NAME)
    steps.append({"step": "cleanup", "ok": True})

    return {"demo": "dynamodb", "steps": steps}


# ─── Lambda: función inline, invocación síncrona, respuesta real ──────────

@_wrap_errors
def run_lambda_demo() -> Dict[str, Any]:
    """Crea una función Lambda trivial (echo del event), la invoca
    síncronamente y muestra la respuesta real devuelta por el runtime.
    Floci ejecuta Lambda en contenedores Docker reales (imágenes
    public.ecr.aws/lambda/python), así que la primera invocación puede
    tardar por el pull de la imagen. Limpia la función al final."""
    lam = boto3.client(
        "lambda",
        endpoint_url=FLOCI_ENDPOINT,
        region_name=REGION,
        config=BotoConfig(connect_timeout=3, read_timeout=90, retries={"max_attempts": 1}),
        **DUMMY_CREDS,
    )
    steps = []

    handler_code = (
        "def handler(event, context):\n"
        "    return {'echo': event, 'msg': 'hola desde Lambda via Floci'}\n"
    )
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("lambda_function.py", handler_code)
    buf.seek(0)
    zip_bytes = buf.read()

    try:
        lam.delete_function(FunctionName=LAMBDA_FN_NAME)
    except Exception:
        pass

    lam.create_function(
        FunctionName=LAMBDA_FN_NAME,
        Runtime="python3.12",
        Role="arn:aws:iam::000000000000:role/lambda-role",
        Handler="lambda_function.handler",
        Code={"ZipFile": zip_bytes},
        Timeout=30,
    )
    steps.append({"step": "create_function", "function": LAMBDA_FN_NAME})

    try:
        resp = lam.invoke(
            FunctionName=LAMBDA_FN_NAME,
            InvocationType="RequestResponse",
            Payload=json.dumps({"hello": "saa-c03"}).encode("utf-8"),
        )
        payload = resp["Payload"].read().decode("utf-8", errors="replace")
        steps.append({
            "step": "invoke_sync",
            "status_code": resp.get("StatusCode"),
            "response_payload": payload,
        })
    except Exception as exc:
        steps.append({
            "step": "invoke_sync",
            "ok": False,
            "error": (
                f"La invocación falló o tardó demasiado ({exc}). Floci ejecuta Lambda "
                "en contenedores Docker reales (public.ecr.aws/lambda/python3.12); "
                "si la imagen no está cacheada localmente, el pull puede ser lento "
                "o fallar en este entorno."
            ),
        })

    try:
        lam.delete_function(FunctionName=LAMBDA_FN_NAME)
        steps.append({"step": "cleanup", "ok": True})
    except Exception as exc:
        steps.append({"step": "cleanup", "ok": False, "error": str(exc)})

    return {"demo": "lambda", "steps": steps}


# ─── SNS: fan-out a SQS — patrón clásico del examen ────────────────────────

@_wrap_errors
def run_sns_demo() -> Dict[str, Any]:
    """Crea un topic SNS, suscribe una cola SQS (patrón fan-out), publica
    un mensaje y lo recibe desde la cola para probar la entrega real.
    Limpia topic y cola al final."""
    sns = _client("sns")
    sqs = _client("sqs")
    steps = []

    topic = sns.create_topic(Name=SNS_TOPIC_NAME)
    topic_arn = topic["TopicArn"]
    steps.append({"step": "create_topic", "topic_arn": topic_arn})

    queue = sqs.create_queue(QueueName=SNS_FANOUT_QUEUE_NAME)
    queue_url = queue["QueueUrl"]
    queue_attrs = sqs.get_queue_attributes(QueueUrl=queue_url, AttributeNames=["QueueArn"])
    queue_arn = queue_attrs["Attributes"]["QueueArn"]
    steps.append({"step": "create_queue", "queue_url": queue_url, "queue_arn": queue_arn})

    # Política para que SNS pueda enviar mensajes a la cola (fan-out).
    policy = {
        "Version": "2012-10-17",
        "Statement": [{
            "Effect": "Allow",
            "Principal": {"Service": "sns.amazonaws.com"},
            "Action": "sqs:SendMessage",
            "Resource": queue_arn,
            "Condition": {"ArnEquals": {"aws:SourceArn": topic_arn}},
        }],
    }
    sqs.set_queue_attributes(QueueUrl=queue_url, Attributes={"Policy": json.dumps(policy)})

    subscription = sns.subscribe(
        TopicArn=topic_arn, Protocol="sqs", Endpoint=queue_arn, ReturnSubscriptionArn=True
    )
    steps.append({"step": "subscribe_sqs_to_topic", "subscription_arn": subscription["SubscriptionArn"]})

    sns.publish(TopicArn=topic_arn, Message="Alerta de examen SAA-C03: fan-out funcionando")
    steps.append({"step": "publish", "ok": True})

    received = []
    for _ in range(5):
        resp = sqs.receive_message(QueueUrl=queue_url, MaxNumberOfMessages=5, WaitTimeSeconds=1)
        for msg in resp.get("Messages", []):
            received.append(msg["Body"])
            sqs.delete_message(QueueUrl=queue_url, ReceiptHandle=msg["ReceiptHandle"])
        if received:
            break
        time.sleep(0.3)
    steps.append({"step": "receive_from_queue", "messages": received})

    sns.delete_topic(TopicArn=topic_arn)
    sqs.delete_queue(QueueUrl=queue_url)
    steps.append({"step": "cleanup", "ok": True})

    return {"demo": "sns_fanout", "steps": steps}


# ─── IAM + STS: rol, política, credenciales temporales ─────────────────────

@_wrap_errors
def run_iam_sts_demo() -> Dict[str, Any]:
    """Crea un rol IAM con trust policy, le adjunta una política gestionada,
    y usa STS assume_role para obtener credenciales temporales — el
    concepto de 'roles IAM / credenciales temporales' del examen.
    Limpia el rol al final."""
    iam = _client("iam")
    sts = _client("sts")
    steps = []

    trust_policy = {
        "Version": "2012-10-17",
        "Statement": [{
            "Effect": "Allow",
            "Principal": {"Service": "ec2.amazonaws.com"},
            "Action": "sts:AssumeRole",
        }],
    }

    try:
        iam.delete_role(RoleName=IAM_ROLE_NAME)
    except Exception:
        pass

    role = iam.create_role(
        RoleName=IAM_ROLE_NAME,
        AssumeRolePolicyDocument=json.dumps(trust_policy),
        Description="Rol demo SAA-C03 via Floci, solo lectura S3",
    )
    role_arn = role["Role"]["Arn"]
    steps.append({"step": "create_role", "role_arn": role_arn})

    policy_arn = "arn:aws:iam::aws:policy/AmazonS3ReadOnlyAccess"
    iam.attach_role_policy(RoleName=IAM_ROLE_NAME, PolicyArn=policy_arn)
    attached = iam.list_attached_role_policies(RoleName=IAM_ROLE_NAME)
    steps.append({
        "step": "attach_policy",
        "policy_arn": policy_arn,
        "attached_policies": [p["PolicyName"] for p in attached.get("AttachedPolicies", [])],
    })

    assumed = sts.assume_role(
        RoleArn=role_arn, RoleSessionName="saa-c03-lab-session"
    )
    creds = assumed["Credentials"]
    access_key = creds["AccessKeyId"]
    masked_key = access_key[:6] + "..." + access_key[-4:] if len(access_key) > 10 else "***"
    masked_token = creds["SessionToken"][:12] + "...(truncado)"
    steps.append({
        "step": "assume_role",
        "assumed_role_arn": assumed["AssumedRoleUser"]["Arn"],
        "temporary_access_key_id": masked_key,
        "temporary_session_token": masked_token,
        "expiration": str(creds["Expiration"]),
    })

    iam.detach_role_policy(RoleName=IAM_ROLE_NAME, PolicyArn=policy_arn)
    iam.delete_role(RoleName=IAM_ROLE_NAME)
    steps.append({"step": "cleanup", "ok": True})

    return {"demo": "iam_sts", "steps": steps}


# ─── CloudFormation: stack mínimo (un bucket S3) ───────────────────────────

@_wrap_errors
def run_cloudformation_demo() -> Dict[str, Any]:
    """Despliega un stack CloudFormation mínimo (un bucket S3), hace poll
    hasta CREATE_COMPLETE (o timeout), muestra los recursos del stack y
    lo elimina al final (DELETE_COMPLETE)."""
    cfn = _client("cloudformation")
    steps = []

    template = {
        "AWSTemplateFormatVersion": "2010-09-09",
        "Resources": {
            "DemoBucket": {
                "Type": "AWS::S3::Bucket",
                "Properties": {"BucketName": CFN_BUCKET_NAME},
            }
        },
    }

    try:
        cfn.delete_stack(StackName=CFN_STACK_NAME)
    except Exception:
        pass

    cfn.create_stack(StackName=CFN_STACK_NAME, TemplateBody=json.dumps(template))
    steps.append({"step": "create_stack", "stack": CFN_STACK_NAME})

    status = "UNKNOWN"
    for _ in range(20):
        desc = cfn.describe_stacks(StackName=CFN_STACK_NAME)["Stacks"][0]
        status = desc["StackStatus"]
        if status in ("CREATE_COMPLETE", "CREATE_FAILED", "ROLLBACK_COMPLETE"):
            break
        time.sleep(0.5)
    steps.append({"step": "poll_status", "status": status})

    try:
        resources = cfn.describe_stack_resources(StackName=CFN_STACK_NAME)["StackResources"]
        steps.append({
            "step": "describe_resources",
            "resources": [
                {"logical_id": r["LogicalResourceId"], "type": r["ResourceType"], "status": r["ResourceStatus"]}
                for r in resources
            ],
        })
    except Exception as exc:
        steps.append({"step": "describe_resources", "ok": False, "error": str(exc)})

    cfn.delete_stack(StackName=CFN_STACK_NAME)
    final_status = "DELETE_IN_PROGRESS"
    for _ in range(20):
        try:
            desc = cfn.describe_stacks(StackName=CFN_STACK_NAME)["Stacks"][0]
            final_status = desc["StackStatus"]
        except ClientError:
            final_status = "DELETE_COMPLETE"
            break
        time.sleep(0.5)
    steps.append({"step": "cleanup", "final_status": final_status})

    return {"demo": "cloudformation", "steps": steps}
