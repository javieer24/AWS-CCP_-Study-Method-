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
import urllib.error
import urllib.request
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
SFN_STATE_MACHINE_NAME = "saa-c03-lab-workflow"
EVB_BUS_NAME = "saa-c03-lab-bus"
EVB_RULE_NAME = "saa-c03-lab-rule"
EVB_QUEUE_NAME = "saa-c03-lab-events-queue"
SECRET_NAME = "saa-c03-lab-secret"
EC2_ROLE_NAME = "saa-c03-lab-ec2-role"
EC2_INSTANCE_PROFILE_NAME = "saa-c03-lab-ec2-profile"
EC2_IMAGE_ID = "ami-alpine"  # catálogo Floci: imagen mínima y rápida de arrancar
EC2_INSTANCE_TYPE = "t2.micro"
APIGW_NAME = "saa-c03-lab-api"
APIGW_STAGE = "demo"
KMS_ALIAS_NAME = "alias/saa-c03-lab-key"
CW_NAMESPACE = "SAAC03Lab"
CW_METRIC_NAME = "ErrorCount"
CW_ALARM_NAME = "saa-c03-lab-alarm"
R53_ZONE_NAME = "saa-c03-lab.internal"
R53_RECORD_NAME = "app.saa-c03-lab.internal"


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


# ─── Step Functions: workflow secuencial real, historial de transiciones ──

@_wrap_errors
def run_step_functions_demo() -> Dict[str, Any]:
    """Crea una state machine Standard de 3 estados (Validate → Process →
    Notify, todos Pass states), arranca una ejecución real, hace poll hasta
    SUCCEEDED y devuelve el historial real de transiciones (nombres de
    estado + timestamps) tal cual lo entrega Floci. Limpia la state
    machine al final."""
    sfn = _client("stepfunctions")
    steps = []

    definition = {
        "Comment": "Workflow demo SAA-C03: validar -> procesar -> notificar",
        "StartAt": "Validate",
        "States": {
            "Validate": {
                "Type": "Pass",
                "Result": {"status": "validado"},
                "ResultPath": "$.validate",
                "Next": "Process",
            },
            "Process": {
                "Type": "Pass",
                "Result": {"status": "procesado"},
                "ResultPath": "$.process",
                "Next": "Notify",
            },
            "Notify": {
                "Type": "Pass",
                "Result": {"status": "notificado"},
                "ResultPath": "$.notify",
                "End": True,
            },
        },
    }

    try:
        existing = sfn.list_state_machines().get("stateMachines", [])
        for sm in existing:
            if sm["name"] == SFN_STATE_MACHINE_NAME:
                sfn.delete_state_machine(stateMachineArn=sm["stateMachineArn"])
    except Exception:
        pass

    created = sfn.create_state_machine(
        name=SFN_STATE_MACHINE_NAME,
        definition=json.dumps(definition),
        roleArn="arn:aws:iam::000000000000:role/sfn-lab-role",
        type="STANDARD",
    )
    state_machine_arn = created["stateMachineArn"]
    steps.append({"step": "create_state_machine", "state_machine_arn": state_machine_arn})

    execution = sfn.start_execution(
        stateMachineArn=state_machine_arn,
        input=json.dumps({"pedido_id": "saa-c03-demo-1"}),
    )
    execution_arn = execution["executionArn"]
    steps.append({"step": "start_execution", "execution_arn": execution_arn})

    final_status = "RUNNING"
    for _ in range(20):
        desc = sfn.describe_execution(executionArn=execution_arn)
        final_status = desc["status"]
        if final_status in ("SUCCEEDED", "FAILED", "TIMED_OUT", "ABORTED"):
            output = desc.get("output")
            break
        time.sleep(0.3)
    else:
        output = None
    steps.append({"step": "poll_execution", "status": final_status, "output": output})

    history = sfn.get_execution_history(executionArn=execution_arn, maxResults=50)
    transitions = []
    for event in history.get("events", []):
        etype = event["type"]
        if etype in ("PassStateEntered", "PassStateExited", "ExecutionStarted", "ExecutionSucceeded"):
            state_name = None
            details = event.get("stateEnteredEventDetails") or event.get("stateExitedEventDetails")
            if details:
                state_name = details.get("name")
            transitions.append({
                "type": etype,
                "state": state_name,
                "timestamp": str(event["timestamp"]),
            })
    steps.append({"step": "execution_history", "transitions": transitions})

    sfn.delete_state_machine(stateMachineArn=state_machine_arn)
    steps.append({"step": "cleanup", "ok": True})

    return {"demo": "step_functions", "steps": steps}


# ─── EventBridge: bus + regla con patrón + target SQS — solo lo que ─────────
# ─── matchea el patrón llega a destino ─────────────────────────────────────

@_wrap_errors
def run_eventbridge_demo() -> Dict[str, Any]:
    """Crea un event bus personalizado, una regla con un patrón de evento
    que filtra por 'detail-type', y como target una cola SQS. Publica un
    evento que SÍ matchea el patrón y otro que NO matchea, y muestra que
    solo el evento que matchea llega realmente a la cola. Limpia bus,
    regla y cola al final."""
    events = _client("events")
    sqs = _client("sqs")
    steps = []

    try:
        events.create_event_bus(Name=EVB_BUS_NAME)
    except ClientError:
        pass
    steps.append({"step": "create_event_bus", "bus_name": EVB_BUS_NAME})

    queue = sqs.create_queue(QueueName=EVB_QUEUE_NAME)
    queue_url = queue["QueueUrl"]
    queue_arn = sqs.get_queue_attributes(
        QueueUrl=queue_url, AttributeNames=["QueueArn"]
    )["Attributes"]["QueueArn"]
    steps.append({"step": "create_queue", "queue_url": queue_url, "queue_arn": queue_arn})

    policy = {
        "Version": "2012-10-17",
        "Statement": [{
            "Effect": "Allow",
            "Principal": {"Service": "events.amazonaws.com"},
            "Action": "sqs:SendMessage",
            "Resource": queue_arn,
        }],
    }
    sqs.set_queue_attributes(QueueUrl=queue_url, Attributes={"Policy": json.dumps(policy)})

    event_pattern = {"source": ["saa.c03.lab"], "detail-type": ["PedidoCreado"]}
    events.put_rule(
        Name=EVB_RULE_NAME,
        EventBusName=EVB_BUS_NAME,
        EventPattern=json.dumps(event_pattern),
        State="ENABLED",
    )
    steps.append({"step": "put_rule", "rule_name": EVB_RULE_NAME, "pattern": event_pattern})

    events.put_targets(
        Rule=EVB_RULE_NAME,
        EventBusName=EVB_BUS_NAME,
        Targets=[{"Id": "saa-c03-lab-target", "Arn": queue_arn}],
    )
    steps.append({"step": "put_targets", "target": "sqs:" + EVB_QUEUE_NAME})

    matching_event = {
        "Source": "saa.c03.lab",
        "DetailType": "PedidoCreado",
        "Detail": json.dumps({"pedido_id": "saa-c03-demo-1", "monto": 250}),
        "EventBusName": EVB_BUS_NAME,
    }
    non_matching_event = {
        "Source": "saa.c03.lab",
        "DetailType": "PedidoCancelado",  # No matchea el patrón de la regla
        "Detail": json.dumps({"pedido_id": "saa-c03-demo-2"}),
        "EventBusName": EVB_BUS_NAME,
    }
    put_resp = events.put_events(Entries=[matching_event, non_matching_event])
    steps.append({
        "step": "put_events",
        "sent": [
            {"detail_type": "PedidoCreado", "matches_pattern": True},
            {"detail_type": "PedidoCancelado", "matches_pattern": False},
        ],
        "failed_entry_count": put_resp.get("FailedEntryCount", 0),
    })

    received = []
    for _ in range(6):
        resp = sqs.receive_message(QueueUrl=queue_url, MaxNumberOfMessages=10, WaitTimeSeconds=1)
        for msg in resp.get("Messages", []):
            received.append(json.loads(msg["Body"]))
            sqs.delete_message(QueueUrl=queue_url, ReceiptHandle=msg["ReceiptHandle"])
        if received:
            break
        time.sleep(0.4)

    arrived_detail_types = []
    for msg in received:
        detail_type = msg.get("detail-type") or msg.get("DetailType")
        arrived_detail_types.append(detail_type)
    steps.append({
        "step": "receive_from_queue",
        "arrived_detail_types": arrived_detail_types,
        "only_matching_arrived": arrived_detail_types == ["PedidoCreado"],
    })

    try:
        events.remove_targets(Rule=EVB_RULE_NAME, EventBusName=EVB_BUS_NAME, Ids=["saa-c03-lab-target"])
        events.delete_rule(Name=EVB_RULE_NAME, EventBusName=EVB_BUS_NAME)
        events.delete_event_bus(Name=EVB_BUS_NAME)
        sqs.delete_queue(QueueUrl=queue_url)
        steps.append({"step": "cleanup", "ok": True})
    except Exception as exc:
        steps.append({"step": "cleanup", "ok": False, "error": str(exc)})

    return {"demo": "eventbridge", "steps": steps}


# ─── Secrets Manager: crear, leer, rotar manualmente (nueva versión) ──────

@_wrap_errors
def run_secrets_manager_demo() -> Dict[str, Any]:
    """Crea un secreto (credenciales de BD simuladas), lo recupera,
    rota su valor con put_secret_value (nueva versión AWSCURRENT) y
    muestra el cambio de versión real. Patrón de examen: usar Secrets
    Manager en vez de credenciales hardcodeadas. Limpia el secreto
    al final (con eliminación forzada, sin ventana de recuperación)."""
    sm = _client("secretsmanager")
    steps = []

    try:
        sm.delete_secret(SecretId=SECRET_NAME, ForceDeleteWithoutRecovery=True)
    except Exception:
        pass

    initial_value = {"username": "admin", "password": "demo-pwd-v1"}
    created = sm.create_secret(Name=SECRET_NAME, SecretString=json.dumps(initial_value))
    secret_arn = created["ARN"]
    initial_version_id = created["VersionId"]
    steps.append({"step": "create_secret", "secret_arn": secret_arn, "version_id": initial_version_id})

    fetched = sm.get_secret_value(SecretId=SECRET_NAME)
    steps.append({
        "step": "get_secret_value",
        "version_id": fetched["VersionId"],
        "secret_value": json.loads(fetched["SecretString"]),
    })

    rotated_value = {"username": "admin", "password": "demo-pwd-v2-rotada"}
    rotated = sm.put_secret_value(
        SecretId=SECRET_NAME,
        SecretString=json.dumps(rotated_value),
        VersionStages=["AWSCURRENT"],
    )
    rotated_version_id = rotated["VersionId"]
    steps.append({
        "step": "put_secret_value_rotate",
        "new_version_id": rotated_version_id,
        "version_changed": rotated_version_id != initial_version_id,
    })

    fetched_after = sm.get_secret_value(SecretId=SECRET_NAME)
    steps.append({
        "step": "get_secret_value_after_rotation",
        "version_id": fetched_after["VersionId"],
        "secret_value": json.loads(fetched_after["SecretString"]),
    })

    sm.delete_secret(SecretId=SECRET_NAME, ForceDeleteWithoutRecovery=True)
    steps.append({"step": "cleanup", "ok": True})

    return {"demo": "secrets_manager", "steps": steps}


# ─── EC2: instancia real en Docker + rol IAM vía instance profile ──────────

@_wrap_errors
def run_ec2_demo() -> Dict[str, Any]:
    """Crea un rol IAM + instance profile, lanza una instancia EC2 (Floci
    corre cada instancia como un contenedor Docker real), espera a que
    quede 'running', y muestra el campo IamInstanceProfile real devuelto
    por describe_instances — el concepto de examen 'rol de instancia EC2
    vs credenciales hardcodeadas'. Floci expone IMDS (169.254.169.254)
    dentro del propio contenedor de la instancia, un flujo de red interno
    al que este proceso backend no tiene ruta directa; por eso la demo
    se limita a lo verificable por API: el instance profile realmente
    adjunto a la instancia en vuelo, en vez de fabricar una respuesta de
    credenciales temporales. Termina la instancia y limpia el rol al final."""
    iam = _client("iam")
    ec2 = boto3.client(
        "ec2",
        endpoint_url=FLOCI_ENDPOINT,
        region_name=REGION,
        config=BotoConfig(connect_timeout=3, read_timeout=60, retries={"max_attempts": 1}),
        **DUMMY_CREDS,
    )
    steps = []

    # Limpieza previa por si quedó algo de una corrida anterior.
    try:
        iam.remove_role_from_instance_profile(
            InstanceProfileName=EC2_INSTANCE_PROFILE_NAME, RoleName=EC2_ROLE_NAME
        )
    except Exception:
        pass
    try:
        iam.delete_instance_profile(InstanceProfileName=EC2_INSTANCE_PROFILE_NAME)
    except Exception:
        pass
    try:
        iam.detach_role_policy(
            RoleName=EC2_ROLE_NAME, PolicyArn="arn:aws:iam::aws:policy/AmazonS3ReadOnlyAccess"
        )
    except Exception:
        pass
    try:
        iam.delete_role(RoleName=EC2_ROLE_NAME)
    except Exception:
        pass

    trust_policy = {
        "Version": "2012-10-17",
        "Statement": [{
            "Effect": "Allow",
            "Principal": {"Service": "ec2.amazonaws.com"},
            "Action": "sts:AssumeRole",
        }],
    }
    role = iam.create_role(
        RoleName=EC2_ROLE_NAME,
        AssumeRolePolicyDocument=json.dumps(trust_policy),
        Description="Rol demo SAA-C03 via Floci, para instance profile de EC2",
    )
    role_arn = role["Role"]["Arn"]
    policy_arn = "arn:aws:iam::aws:policy/AmazonS3ReadOnlyAccess"
    iam.attach_role_policy(RoleName=EC2_ROLE_NAME, PolicyArn=policy_arn)
    steps.append({"step": "create_role", "role_arn": role_arn, "attached_policy": policy_arn})

    profile = iam.create_instance_profile(InstanceProfileName=EC2_INSTANCE_PROFILE_NAME)
    profile_arn = profile["InstanceProfile"]["Arn"]
    iam.add_role_to_instance_profile(
        InstanceProfileName=EC2_INSTANCE_PROFILE_NAME, RoleName=EC2_ROLE_NAME
    )
    steps.append({"step": "create_instance_profile", "instance_profile_arn": profile_arn})

    # El profile tarda un instante en estar listo para asociarse a una instancia.
    time.sleep(1)

    run = ec2.run_instances(
        ImageId=EC2_IMAGE_ID,
        InstanceType=EC2_INSTANCE_TYPE,
        MinCount=1,
        MaxCount=1,
        IamInstanceProfile={"Name": EC2_INSTANCE_PROFILE_NAME},
    )
    instance_id = run["Instances"][0]["InstanceId"]
    steps.append({
        "step": "run_instances",
        "instance_id": instance_id,
        "image_id": EC2_IMAGE_ID,
        "instance_type": EC2_INSTANCE_TYPE,
    })

    state = "pending"
    iam_profile_field = None
    for _ in range(40):
        desc = ec2.describe_instances(InstanceIds=[instance_id])
        instance = desc["Reservations"][0]["Instances"][0]
        state = instance["State"]["Name"]
        iam_profile_field = instance.get("IamInstanceProfile")
        if state == "running":
            break
        time.sleep(1)
    steps.append({
        "step": "wait_running",
        "state": state,
        "iam_instance_profile": iam_profile_field,
    })

    terminate = ec2.terminate_instances(InstanceIds=[instance_id])
    term_state = terminate["TerminatingInstances"][0]["CurrentState"]["Name"]
    for _ in range(20):
        if term_state == "terminated":
            break
        time.sleep(1)
        desc = ec2.describe_instances(InstanceIds=[instance_id])
        term_state = desc["Reservations"][0]["Instances"][0]["State"]["Name"]
    steps.append({"step": "terminate_instances", "final_state": term_state})

    try:
        iam.remove_role_from_instance_profile(
            InstanceProfileName=EC2_INSTANCE_PROFILE_NAME, RoleName=EC2_ROLE_NAME
        )
        iam.delete_instance_profile(InstanceProfileName=EC2_INSTANCE_PROFILE_NAME)
        iam.detach_role_policy(RoleName=EC2_ROLE_NAME, PolicyArn=policy_arn)
        iam.delete_role(RoleName=EC2_ROLE_NAME)
        steps.append({"step": "cleanup", "ok": True})
    except Exception as exc:
        steps.append({"step": "cleanup", "ok": False, "error": str(exc)})

    return {"demo": "ec2", "steps": steps}


# ─── API Gateway: REST API con integración MOCK, deploy e invocación real ──

@_wrap_errors
def run_api_gateway_demo() -> Dict[str, Any]:
    """Crea una REST API con un recurso /demo y método GET con integración
    MOCK (sin Lambda), la despliega a un stage y la invoca de verdad contra
    el endpoint execute-api que Floci expone en localhost:4566. Muestra la
    respuesta real devuelta por el gateway. Limpia la API al final."""
    apigw = _client("apigateway")
    steps = []

    # Limpieza previa: borra cualquier API de corridas anteriores con el mismo nombre.
    try:
        existing = apigw.get_rest_apis().get("items", [])
        for api in existing:
            if api.get("name") == APIGW_NAME:
                apigw.delete_rest_api(restApiId=api["id"])
    except Exception:
        pass

    api = apigw.create_rest_api(name=APIGW_NAME, description="Demo SAA-C03 via Floci: REST API con integración MOCK")
    api_id = api["id"]
    steps.append({"step": "create_rest_api", "api_id": api_id, "name": APIGW_NAME})

    resources = apigw.get_resources(restApiId=api_id)
    root_id = next(r["id"] for r in resources["items"] if r["path"] == "/")

    resource = apigw.create_resource(restApiId=api_id, parentId=root_id, pathPart="demo")
    resource_id = resource["id"]
    steps.append({"step": "create_resource", "path": "/demo", "resource_id": resource_id})

    apigw.put_method(
        restApiId=api_id, resourceId=resource_id, httpMethod="GET", authorizationType="NONE"
    )
    apigw.put_integration(
        restApiId=api_id,
        resourceId=resource_id,
        httpMethod="GET",
        type="MOCK",
        requestTemplates={"application/json": '{"statusCode": 200}'},
    )
    steps.append({"step": "put_method_and_mock_integration", "http_method": "GET", "integration_type": "MOCK"})

    response_body = {"message": "Hola desde API Gateway (integración MOCK) via Floci", "exam_topic": "resource policies / method de API Gateway"}
    apigw.put_method_response(
        restApiId=api_id, resourceId=resource_id, httpMethod="GET", statusCode="200"
    )
    apigw.put_integration_response(
        restApiId=api_id,
        resourceId=resource_id,
        httpMethod="GET",
        statusCode="200",
        responseTemplates={"application/json": json.dumps(response_body)},
    )
    steps.append({"step": "put_method_response_and_integration_response", "status_code": "200"})

    apigw.create_deployment(restApiId=api_id, stageName=APIGW_STAGE)
    invoke_url = f"{FLOCI_ENDPOINT}/restapis/{api_id}/{APIGW_STAGE}/_user_request_/demo"
    steps.append({"step": "create_deployment", "stage": APIGW_STAGE, "invoke_url": invoke_url})

    try:
        with urllib.request.urlopen(invoke_url, timeout=10) as resp:
            status_code = resp.status
            body = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        status_code = exc.code
        body = exc.read().decode("utf-8", errors="replace")
    steps.append({
        "step": "invoke_real_request",
        "status_code": status_code,
        "response_body": body,
    })

    apigw.delete_rest_api(restApiId=api_id)
    steps.append({"step": "cleanup", "ok": True})

    return {"demo": "api_gateway", "steps": steps}


# ─── KMS: clave simétrica real, cifrado/descifrado, alias, rotación ───────

@_wrap_errors
def run_kms_demo() -> Dict[str, Any]:
    """Crea una clave KMS simétrica (AES-256-GCM real en Floci), cifra un
    texto plano pequeño, lo descifra y muestra que el round-trip es exacto
    (el concepto de examen 'KMS: envelope encryption, no se expone la
    clave'). Crea un alias amigable y activa/consulta la rotación
    automática real de la clave. Floci no permite borrar una clave KMS de
    forma inmediata (igual que AWS real): en vez de eso se programa su
    eliminación con la ventana mínima de 7 días (schedule_key_deletion),
    que es inofensiva en un emulador local de un solo uso — no se intenta
    forzar un borrado inmediato que no existe en la API real."""
    kms = _client("kms")
    steps = []

    try:
        kms.delete_alias(AliasName=KMS_ALIAS_NAME)
    except Exception:
        pass

    created = kms.create_key(Description="Clave demo SAA-C03 via Floci (envelope encryption)")
    key_id = created["KeyMetadata"]["KeyId"]
    key_arn = created["KeyMetadata"]["Arn"]
    steps.append({"step": "create_key", "key_id": key_id, "key_arn": key_arn})

    plaintext = b"Secreto de examen SAA-C03: 123-456"
    ciphertext = kms.encrypt(KeyId=key_id, Plaintext=plaintext)["CiphertextBlob"]
    steps.append({"step": "encrypt", "ciphertext_bytes": len(ciphertext)})

    decrypted = kms.decrypt(CiphertextBlob=ciphertext)["Plaintext"]
    steps.append({
        "step": "decrypt",
        "roundtrip_ok": decrypted == plaintext,
        "plaintext": decrypted.decode("utf-8", errors="replace"),
    })

    kms.create_alias(AliasName=KMS_ALIAS_NAME, TargetKeyId=key_id)
    steps.append({"step": "create_alias", "alias": KMS_ALIAS_NAME})

    kms.enable_key_rotation(KeyId=key_id)
    rotation = kms.get_key_rotation_status(KeyId=key_id)
    steps.append({
        "step": "key_rotation_status",
        "rotation_enabled": rotation.get("KeyRotationEnabled"),
        "rotation_period_days": rotation.get("RotationPeriodInDays"),
    })

    kms.delete_alias(AliasName=KMS_ALIAS_NAME)
    deletion = kms.schedule_key_deletion(KeyId=key_id, PendingWindowInDays=7)
    steps.append({
        "step": "schedule_key_deletion",
        "pending_window_days": 7,
        "deletion_date": str(deletion.get("DeletionDate")),
        "note": "KMS no permite borrado inmediato (ni en AWS real ni en Floci); se programa con la ventana mínima de 7 días.",
    })

    return {"demo": "kms", "steps": steps}


# ─── CloudWatch: métrica custom + alarma real que transiciona a ALARM ─────

@_wrap_errors
def run_cloudwatch_demo() -> Dict[str, Any]:
    """Publica una métrica custom, crea una alarma con un umbral que el
    propio dato publicado rompe, y hace poll sobre describe_alarms para
    mostrar la transición REAL de estado (OK/INSUFFICIENT_DATA -> ALARM)
    que el evaluador de alarmas de Floci ejecuta cada ~10s — no se simula
    ninguna transición que no ocurra de verdad. Limpia la alarma al final."""
    cw = _client("cloudwatch")
    steps = []

    try:
        cw.delete_alarms(AlarmNames=[CW_ALARM_NAME])
    except Exception:
        pass

    cw.put_metric_data(
        Namespace=CW_NAMESPACE,
        MetricData=[{"MetricName": CW_METRIC_NAME, "Value": 42, "Unit": "Count"}],
    )
    steps.append({"step": "put_metric_data", "namespace": CW_NAMESPACE, "metric": CW_METRIC_NAME, "value": 42})

    cw.put_metric_alarm(
        AlarmName=CW_ALARM_NAME,
        Namespace=CW_NAMESPACE,
        MetricName=CW_METRIC_NAME,
        Statistic="Sum",
        Period=10,
        EvaluationPeriods=1,
        Threshold=10,
        ComparisonOperator="GreaterThanThreshold",
        TreatMissingData="notBreaching",
    )
    steps.append({
        "step": "put_metric_alarm",
        "alarm": CW_ALARM_NAME,
        "threshold": 10,
        "comparison": "GreaterThanThreshold",
    })

    transitions = []
    final_state = "UNKNOWN"
    for _ in range(20):
        desc = cw.describe_alarms(AlarmNames=[CW_ALARM_NAME])["MetricAlarms"][0]
        state = desc["StateValue"]
        if not transitions or transitions[-1]["state"] != state:
            transitions.append({"state": state, "reason": desc.get("StateReason")})
        final_state = state
        if state == "ALARM":
            break
        time.sleep(2)
    steps.append({
        "step": "poll_alarm_state",
        "observed_transitions": transitions,
        "final_state": final_state,
        "note": "Transición real observada contra el evaluador de alarmas de Floci (periodo de evaluación de 10s), sin simulación.",
    })

    cw.delete_alarms(AlarmNames=[CW_ALARM_NAME])
    steps.append({"step": "cleanup", "ok": True})

    return {"demo": "cloudwatch", "steps": steps}


# ─── Route 53: zona privada, registro A, lectura real, cleanup ────────────

@_wrap_errors
def run_route53_demo() -> Dict[str, Any]:
    """Crea una hosted zone privada asociada a la VPC por defecto, crea un
    registro A, lo lee de vuelta con list_resource_record_sets (prueba de
    que el registro existe y es consultable vía API) y limpia el registro
    y la zona al final. No se demuestran políticas de enrutamiento
    (weighted/failover): son un concepto de configuración, no algo que
    tenga sentido ejecutar en vivo contra un único registro simple."""
    r53 = _client("route53")
    ec2 = _client("ec2")
    steps = []

    default_vpc = ec2.describe_vpcs(Filters=[{"Name": "is-default", "Values": ["true"]}])["Vpcs"]
    if not default_vpc:
        default_vpc = ec2.describe_vpcs()["Vpcs"]
    vpc_id = default_vpc[0]["VpcId"]
    steps.append({"step": "find_default_vpc", "vpc_id": vpc_id})

    # Limpieza previa por si quedó algo de una corrida anterior.
    try:
        existing = r53.list_hosted_zones().get("HostedZones", [])
        for z in existing:
            if z["Name"].rstrip(".") == R53_ZONE_NAME:
                zid = z["Id"]
                recs = r53.list_resource_record_sets(HostedZoneId=zid)["ResourceRecordSets"]
                for rr in recs:
                    if rr["Type"] not in ("NS", "SOA"):
                        r53.change_resource_record_sets(
                            HostedZoneId=zid,
                            ChangeBatch={"Changes": [{"Action": "DELETE", "ResourceRecordSet": rr}]},
                        )
                r53.delete_hosted_zone(Id=zid)
    except Exception:
        pass

    created = r53.create_hosted_zone(
        Name=R53_ZONE_NAME,
        CallerReference=str(uuid.uuid4()),
        VPC={"VPCRegion": REGION, "VPCId": vpc_id},
        HostedZoneConfig={"Comment": "Zona privada demo SAA-C03 via Floci", "PrivateZone": True},
    )
    zone_id = created["HostedZone"]["Id"]
    steps.append({
        "step": "create_private_hosted_zone",
        "zone_id": zone_id,
        "zone_name": R53_ZONE_NAME,
        "private": created["HostedZone"].get("Config", {}).get("PrivateZone"),
    })

    record = {
        "Name": R53_RECORD_NAME,
        "Type": "A",
        "TTL": 60,
        "ResourceRecords": [{"Value": "10.0.0.5"}],
    }
    r53.change_resource_record_sets(
        HostedZoneId=zone_id,
        ChangeBatch={"Changes": [{"Action": "CREATE", "ResourceRecordSet": record}]},
    )
    steps.append({"step": "create_a_record", "name": R53_RECORD_NAME, "value": "10.0.0.5"})

    listing = r53.list_resource_record_sets(HostedZoneId=zone_id)["ResourceRecordSets"]
    found = next((rr for rr in listing if rr["Name"].rstrip(".") == R53_RECORD_NAME), None)
    steps.append({
        "step": "list_resource_record_sets",
        "record_found": found is not None,
        "resolved_value": found["ResourceRecords"][0]["Value"] if found else None,
    })

    r53.change_resource_record_sets(
        HostedZoneId=zone_id,
        ChangeBatch={"Changes": [{"Action": "DELETE", "ResourceRecordSet": record}]},
    )
    r53.delete_hosted_zone(Id=zone_id)
    steps.append({"step": "cleanup", "ok": True})

    return {"demo": "route53", "steps": steps}
