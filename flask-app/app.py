import json
import random
import time
import requests as http_req
from pathlib import Path
from flask import Flask, render_template, jsonify, request

app = Flask(__name__)
app.secret_key = "aws-ccp-study-local"

DATA = Path(__file__).parent / "data"

FLOCI_URL = "http://localhost:4566"
FLOCI_CREDS = dict(
    aws_access_key_id="test",
    aws_secret_access_key="test",
    region_name="us-east-1",
    endpoint_url=FLOCI_URL,
)

def aws(service):
    import boto3
    return boto3.client(service, **FLOCI_CREDS)

def floci_ok():
    try:
        http_req.get(f"{FLOCI_URL}/health", timeout=1)
        return True
    except Exception:
        return False

def load_cards():
    with open(DATA / "flashcards.json", encoding="utf-8") as f:
        return json.load(f)

def load_quiz():
    with open(DATA / "preguntas.json", encoding="utf-8") as f:
        return json.load(f)

def load_conceptos():
    with open(DATA / "servicios_conceptos.json", encoding="utf-8") as f:
        return json.load(f)

@app.route("/")
def index():
    cards = load_cards()
    quiz  = load_quiz()
    stats = {
        "total_cards": len(cards),
        "total_quiz":  len(quiz),
        "domains": {
            "D1": sum(1 for c in cards if c["d"] == "D1"),
            "D2": sum(1 for c in cards if c["d"] == "D2"),
            "D3": sum(1 for c in cards if c["d"] == "D3"),
            "D4": sum(1 for c in cards if c["d"] == "D4"),
        }
    }
    return render_template("index.html", stats=stats)

@app.route("/flashcards")
def flashcards():
    domain = request.args.get("d", "all")
    cards  = load_cards()
    if domain != "all":
        cards = [c for c in cards if c["d"] == domain]
    random.shuffle(cards)
    return render_template("flashcards.html", cards=cards, domain=domain, total=len(cards))

@app.route("/simulacro")
def simulacro():
    domain = request.args.get("d", "all")
    n_raw  = request.args.get("n")          # None si no viene param
    quiz   = load_quiz()
    total_banco = len(quiz)
    if domain != "all":
        quiz = [q for q in quiz if q["d"] == domain]
    random.shuffle(quiz)
    if n_raw is None:
        # Sin parámetro → pantalla de config
        selected = []
    else:
        n = int(n_raw)
        selected = quiz if n == 0 else quiz[:n]
    for q in selected:
        correct_text = q["opts"][q["c"]]
        opts_shuffled = q["opts"][:]
        random.shuffle(opts_shuffled)
        q["opts_display"] = opts_shuffled
        q["correct_text"] = correct_text
    return render_template("simulacro.html", quiz=selected, domain=domain,
                           total=len(selected), total_banco=total_banco)

@app.route("/repaso")
def repaso():
    return render_template("repaso.html")

@app.route("/conceptos")
def conceptos():
    domain = request.args.get("d", "all")
    conceptos_list = load_conceptos()
    if domain != "all":
        conceptos_list = [c for c in conceptos_list if c["d"] == domain]
    return render_template("conceptos.html", conceptos=conceptos_list, domain=domain)

@app.route("/api/conceptos")
def api_conceptos():
    domain = request.args.get("d", "all")
    conceptos_list = load_conceptos()
    if domain != "all":
        conceptos_list = [c for c in conceptos_list if c["d"] == domain]
    return jsonify(conceptos_list)

@app.route("/servicios")
def servicios():
    try:
        resp = http_req.get(f"{FLOCI_URL}/health", timeout=2).json()
        svcs = resp.get("services", {})
        version = resp.get("version", "?")
    except Exception:
        svcs = {}
        version = "offline"
    return render_template("servicios.html", services=svcs, version=version)

@app.route("/api/cards")
def api_cards():
    domain = request.args.get("d", "all")
    cards  = load_cards()
    if domain != "all":
        cards = [c for c in cards if c["d"] == domain]
    return jsonify(cards)

@app.route("/api/quiz")
def api_quiz():
    domain = request.args.get("d", "all")
    n      = int(request.args.get("n", 65))
    quiz   = load_quiz()
    if domain != "all":
        quiz = [q for q in quiz if q["d"] == domain]
    random.shuffle(quiz)
    return jsonify(quiz[:n])

def _ok(data):
    return jsonify({"ok": True, **data})

def _err(e):
    return jsonify({"ok": False, "error": str(e)}), 200

@app.route("/api/floci/estado")
def floci_estado():
    try:
        resp = http_req.get(f"{FLOCI_URL}/health", timeout=2).json()
        return _ok({"services": resp.get("services", {}), "version": resp.get("version", "?")})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/s3/buckets")
def floci_s3_buckets():
    try:
        resp = aws("s3").list_buckets()
        buckets = [
            {"name": b["Name"], "creado": b["CreationDate"].strftime("%Y-%m-%d %H:%M")}
            for b in resp.get("Buckets", [])
        ]
        return _ok({"items": buckets, "total": len(buckets)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/s3/<bucket>/objetos")
def floci_s3_objetos(bucket):
    try:
        resp = aws("s3").list_objects_v2(Bucket=bucket, MaxKeys=50)
        objs = [
            {"key": o["Key"], "size": o["Size"], "modificado": o["LastModified"].strftime("%Y-%m-%d %H:%M")}
            for o in resp.get("Contents", [])
        ]
        return _ok({"items": objs, "total": len(objs)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/ec2/instancias")
def floci_ec2_instancias():
    try:
        resp = aws("ec2").describe_instances()
        instancias = []
        for r in resp.get("Reservations", []):
            for i in r.get("Instances", []):
                nombre = next((t["Value"] for t in i.get("Tags", []) if t["Key"] == "Name"), "--")
                instancias.append({
                    "id": i["InstanceId"],
                    "tipo": i["InstanceType"],
                    "estado": i["State"]["Name"],
                    "nombre": nombre,
                    "ami": i.get("ImageId", "--"),
                })
        return _ok({"items": instancias, "total": len(instancias)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/dynamodb/tablas")
def floci_dynamo_tablas():
    try:
        resp = aws("dynamodb").list_tables()
        tablas = resp.get("TableNames", [])
        detalle = []
        for t in tablas[:20]:
            info = aws("dynamodb").describe_table(TableName=t)["Table"]
            detalle.append({
                "nombre": t,
                "estado": info.get("TableStatus", "?"),
                "items": info.get("ItemCount", 0),
                "bytes": info.get("TableSizeBytes", 0),
            })
        return _ok({"items": detalle, "total": len(tablas)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/sqs/colas")
def floci_sqs_colas():
    try:
        resp = aws("sqs").list_queues()
        urls = resp.get("QueueUrls", [])
        colas = [{"url": u, "nombre": u.split("/")[-1]} for u in urls]
        return _ok({"items": colas, "total": len(colas)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/lambda/funciones")
def floci_lambda_funciones():
    try:
        resp = aws("lambda").list_functions()
        fns = [
            {
                "nombre": f["FunctionName"],
                "runtime": f.get("Runtime", "?"),
                "memoria": f.get("MemorySize", 0),
                "timeout": f.get("Timeout", 0),
                "estado": f.get("State", "?"),
            }
            for f in resp.get("Functions", [])
        ]
        return _ok({"items": fns, "total": len(fns)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/iam/usuarios")
def floci_iam_usuarios():
    try:
        resp = aws("iam").list_users()
        users = [
            {"nombre": u["UserName"], "id": u["UserId"], "creado": u["CreateDate"].strftime("%Y-%m-%d")}
            for u in resp.get("Users", [])
        ]
        return _ok({"items": users, "total": len(users)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/iam/roles")
def floci_iam_roles():
    try:
        resp = aws("iam").list_roles()
        roles = [
            {"nombre": r["RoleName"], "id": r["RoleId"], "creado": r["CreateDate"].strftime("%Y-%m-%d")}
            for r in resp.get("Roles", [])
        ]
        return _ok({"items": roles, "total": len(roles)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/rds/instancias")
def floci_rds_instancias():
    try:
        resp = aws("rds").describe_db_instances()
        dbs = [
            {
                "id": d["DBInstanceIdentifier"],
                "engine": d.get("Engine", "?"),
                "clase": d.get("DBInstanceClass", "?"),
                "estado": d.get("DBInstanceStatus", "?"),
            }
            for d in resp.get("DBInstances", [])
        ]
        return _ok({"items": dbs, "total": len(dbs)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/sns/temas")
def floci_sns_temas():
    try:
        resp = aws("sns").list_topics()
        temas = [{"arn": t["TopicArn"], "nombre": t["TopicArn"].split(":")[-1]} for t in resp.get("Topics", [])]
        return _ok({"items": temas, "total": len(temas)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/kinesis/streams")
def floci_kinesis_streams():
    try:
        resp = aws("kinesis").list_streams()
        streams = [{"nombre": s} for s in resp.get("StreamNames", [])]
        return _ok({"items": streams, "total": len(streams)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/secretsmanager/secretos")
def floci_secrets():
    try:
        resp = aws("secretsmanager").list_secrets()
        secretos = []
        for s in resp.get("SecretList", []):
            fecha = s.get("LastChangedDate", s.get("CreatedDate", ""))
            secretos.append({
                "nombre": s["Name"],
                "arn": s.get("ARN", ""),
                "modificado": fecha.strftime("%Y-%m-%d") if hasattr(fecha, "strftime") else "--",
            })
        return _ok({"items": secretos, "total": len(secretos)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/ssm/parametros")
def floci_ssm_params():
    try:
        resp = aws("ssm").describe_parameters()
        params = []
        for p in resp.get("Parameters", []):
            fecha = p.get("LastModifiedDate", "")
            params.append({
                "nombre": p["Name"],
                "tipo": p.get("Type", "?"),
                "modificado": fecha.strftime("%Y-%m-%d") if hasattr(fecha, "strftime") else "--",
            })
        return _ok({"items": params, "total": len(params)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/ecs/clusters")
def floci_ecs_clusters():
    try:
        resp = aws("ecs").list_clusters()
        arns = resp.get("clusterArns", [])
        clusters = [{"arn": a, "nombre": a.split("/")[-1]} for a in arns]
        return _ok({"items": clusters, "total": len(clusters)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/cloudformation/stacks")
def floci_cf_stacks():
    try:
        resp = aws("cloudformation").list_stacks(
            StackStatusFilter=["CREATE_COMPLETE", "UPDATE_COMPLETE", "ROLLBACK_COMPLETE"]
        )
        stacks = [
            {"nombre": s["StackName"], "estado": s["StackStatus"], "creado": s["CreationTime"].strftime("%Y-%m-%d %H:%M")}
            for s in resp.get("StackSummaries", [])
        ]
        return _ok({"items": stacks, "total": len(stacks)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/route53/zonas")
def floci_route53():
    try:
        resp = aws("route53").list_hosted_zones()
        zonas = [
            {"id": z["Id"], "nombre": z["Name"], "registros": z["ResourceRecordSetCount"]}
            for z in resp.get("HostedZones", [])
        ]
        return _ok({"items": zonas, "total": len(zonas)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/logs/grupos")
def floci_logs():
    try:
        resp = aws("logs").describe_log_groups()
        grupos = [
            {"nombre": g["logGroupName"], "bytes": g.get("storedBytes", 0)}
            for g in resp.get("logGroups", [])
        ]
        return _ok({"items": grupos, "total": len(grupos)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/cognito/pools")
def floci_cognito():
    try:
        resp = aws("cognito-idp").list_user_pools(MaxResults=20)
        pools = [
            {"id": p["Id"], "nombre": p["Name"]}
            for p in resp.get("UserPools", [])
        ]
        return _ok({"items": pools, "total": len(pools)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/kms/claves")
def floci_kms():
    try:
        resp = aws("kms").list_keys()
        claves = [{"id": k["KeyId"], "arn": k["KeyArn"]} for k in resp.get("Keys", [])]
        return _ok({"items": claves, "total": len(claves)})
    except Exception as e:
        return _err(e)

# POST: crear recursos demo

@app.route("/api/floci/s3/buckets", methods=["POST"])
def floci_s3_crear():
    nombre = (request.json or {}).get("nombre", f"demo-bucket-{int(time.time())}")
    try:
        aws("s3").create_bucket(Bucket=nombre)
        aws("s3").put_object(Bucket=nombre, Key="hello-world.txt", Body=b"Hola desde Floci!")
        return _ok({"nombre": nombre, "msg": f"Bucket '{nombre}' creado con objeto demo"})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/dynamodb/tablas", methods=["POST"])
def floci_dynamo_crear():
    nombre = (request.json or {}).get("nombre", f"demo-tabla-{int(time.time())}")
    try:
        aws("dynamodb").create_table(
            TableName=nombre,
            KeySchema=[{"AttributeName": "id", "KeyType": "HASH"}],
            AttributeDefinitions=[{"AttributeName": "id", "AttributeType": "S"}],
            BillingMode="PAY_PER_REQUEST",
        )
        aws("dynamodb").put_item(
            TableName=nombre,
            Item={"id": {"S": "item-1"}, "nombre": {"S": "Demo"}, "valor": {"N": "42"}},
        )
        return _ok({"nombre": nombre, "msg": f"Tabla '{nombre}' creada con item demo"})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/sqs/colas", methods=["POST"])
def floci_sqs_crear():
    nombre = (request.json or {}).get("nombre", f"demo-cola-{int(time.time())}")
    try:
        resp = aws("sqs").create_queue(QueueName=nombre)
        url = resp["QueueUrl"]
        aws("sqs").send_message(QueueUrl=url, MessageBody="Mensaje de demo desde Floci")
        return _ok({"nombre": nombre, "url": url, "msg": f"Cola '{nombre}' creada con mensaje demo"})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/sqs/recibir", methods=["POST"])
def floci_sqs_recibir():
    url = (request.json or {}).get("url", "")
    if not url:
        return _err(Exception("Se requiere url de la cola"))
    try:
        resp = aws("sqs").receive_message(QueueUrl=url, MaxNumberOfMessages=5, WaitTimeSeconds=0)
        msgs = [{"id": m["MessageId"], "body": m["Body"]} for m in resp.get("Messages", [])]
        return _ok({"items": msgs, "total": len(msgs)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/sns/temas", methods=["POST"])
def floci_sns_crear():
    nombre = (request.json or {}).get("nombre", f"demo-tema-{int(time.time())}")
    try:
        resp = aws("sns").create_topic(Name=nombre)
        arn = resp["TopicArn"]
        aws("sns").publish(TopicArn=arn, Message="Notificacion de demo", Subject="Demo")
        return _ok({"nombre": nombre, "arn": arn, "msg": f"Tema SNS '{nombre}' creado y publicado"})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/secretsmanager/secretos", methods=["POST"])
def floci_secrets_crear():
    nombre = (request.json or {}).get("nombre", f"demo-secreto-{int(time.time())}")
    try:
        resp = aws("secretsmanager").create_secret(
            Name=nombre,
            SecretString=json.dumps({"usuario": "admin", "password": "demo-pass-123"}),
        )
        return _ok({"nombre": nombre, "arn": resp.get("ARN", ""), "msg": f"Secreto '{nombre}' creado"})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/ssm/parametros", methods=["POST"])
def floci_ssm_crear():
    nombre = (request.json or {}).get("nombre", f"/demo/param-{int(time.time())}")
    try:
        aws("ssm").put_parameter(Name=nombre, Value="valor-demo", Type="String", Overwrite=True)
        return _ok({"nombre": nombre, "msg": f"Parametro SSM '{nombre}' guardado"})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/kinesis/streams", methods=["POST"])
def floci_kinesis_crear():
    nombre = (request.json or {}).get("nombre", f"demo-stream-{int(time.time())}")
    try:
        aws("kinesis").create_stream(StreamName=nombre, ShardCount=1)
        return _ok({"nombre": nombre, "msg": f"Stream Kinesis '{nombre}' creado con 1 shard"})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/cloudformation/stacks", methods=["POST"])
def floci_cf_crear():
    nombre = (request.json or {}).get("nombre", f"demo-stack-{int(time.time())}")
    ts = int(time.time())
    template = json.dumps({
        "AWSTemplateFormatVersion": "2010-09-09",
        "Description": "Stack demo AWS CCP Study",
        "Resources": {
            "DemoBucket": {
                "Type": "AWS::S3::Bucket",
                "Properties": {"BucketName": f"cf-bucket-{ts}"}
            }
        }
    })
    try:
        resp = aws("cloudformation").create_stack(StackName=nombre, TemplateBody=template)
        return _ok({"nombre": nombre, "stack_id": resp.get("StackId", ""), "msg": f"Stack '{nombre}' creado"})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/iam/usuarios", methods=["POST"])
def floci_iam_crear_usuario():
    nombre = (request.json or {}).get("nombre", f"demo-user-{int(time.time())}")
    try:
        resp = aws("iam").create_user(UserName=nombre)
        user = resp["User"]
        return _ok({"nombre": nombre, "id": user["UserId"], "msg": f"Usuario IAM '{nombre}' creado"})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/iam/roles", methods=["POST"])
def floci_iam_crear_rol():
    nombre = (request.json or {}).get("nombre", f"demo-role-{int(time.time())}")
    politica = json.dumps({
        "Version": "2012-10-17",
        "Statement": [{"Effect": "Allow", "Principal": {"Service": "lambda.amazonaws.com"}, "Action": "sts:AssumeRole"}]
    })
    try:
        resp = aws("iam").create_role(RoleName=nombre, AssumeRolePolicyDocument=politica)
        role = resp["Role"]
        return _ok({"nombre": nombre, "id": role["RoleId"], "msg": f"Rol IAM '{nombre}' creado para Lambda"})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/lambda/funciones", methods=["POST"])
def floci_lambda_crear():
    nombre = (request.json or {}).get("nombre", f"demo-fn-{int(time.time())}")
    code = b'def handler(event, context):\n    return {"statusCode": 200, "body": "Hola desde Lambda!"}\n'
    import io, zipfile
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("handler.py", code.decode())
    buf.seek(0)
    try:
        resp = aws("lambda").create_function(
            FunctionName=nombre,
            Runtime="python3.11",
            Role="arn:aws:iam::000000000000:role/demo-role",
            Handler="handler.handler",
            Code={"ZipFile": buf.read()},
            Description="Funcion demo AWS CCP Study",
        )
        return _ok({"nombre": nombre, "arn": resp.get("FunctionArn", ""), "msg": f"Lambda '{nombre}' creada"})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/rds/instancias", methods=["POST"])
def floci_rds_crear():
    nombre = (request.json or {}).get("nombre", f"demo-db-{int(time.time())}")
    try:
        resp = aws("rds").create_db_instance(
            DBInstanceIdentifier=nombre,
            DBInstanceClass="db.t3.micro",
            Engine="mysql",
            MasterUsername="admin",
            MasterUserPassword="demo-pass-123",
            AllocatedStorage=20,
        )
        db = resp["DBInstance"]
        return _ok({"nombre": nombre, "engine": db.get("Engine", "?"), "msg": f"RDS '{nombre}' creada (MySQL)"})
    except Exception as e:
        return _err(e)

# ── Nuevos servicios Floci ─────────────────────────────────────────────────

@app.route("/api/floci/apigateway/apis")
def floci_apigw_apis():
    try:
        resp = aws("apigateway").get_rest_apis()
        apis = [{"nombre": a["name"], "id": a["id"], "endpoint": a.get("endpointConfiguration", {}).get("types", ["?"])[0]} for a in resp.get("items", [])]
        return _ok({"items": apis, "total": len(apis)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/apigateway/apis", methods=["POST"])
def floci_apigw_crear():
    nombre = (request.json or {}).get("nombre", f"demo-api-{int(time.time())}")
    try:
        resp = aws("apigateway").create_rest_api(name=nombre, endpointConfiguration={"types": ["REGIONAL"]})
        return _ok({"nombre": nombre, "id": resp["id"], "msg": f"API Gateway '{nombre}' creada"})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/ses/identidades")
def floci_ses():
    try:
        resp = aws("ses").list_identities()
        ids = [{"identidad": i} for i in resp.get("Identities", [])]
        return _ok({"items": ids, "total": len(ids)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/ses/identidades", methods=["POST"])
def floci_ses_crear():
    email = (request.json or {}).get("nombre", "demo@example.com")
    try:
        aws("ses").verify_email_identity(EmailAddress=email)
        return _ok({"nombre": email, "msg": f"Identidad SES '{email}' verificada"})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/stepfunctions/maquinas")
def floci_sfn():
    try:
        resp = aws("stepfunctions").list_state_machines()
        maquinas = [{"nombre": m["name"], "arn": m["stateMachineArn"], "tipo": m.get("type", "STANDARD")} for m in resp.get("stateMachines", [])]
        return _ok({"items": maquinas, "total": len(maquinas)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/stepfunctions/maquinas", methods=["POST"])
def floci_sfn_crear():
    nombre = (request.json or {}).get("nombre", f"demo-sfn-{int(time.time())}")
    definicion = json.dumps({"Comment": "Demo","StartAt": "Estado1","States": {"Estado1": {"Type": "Pass","Result": "OK","End": True}}})
    try:
        resp = aws("stepfunctions").create_state_machine(name=nombre, definition=definicion, roleArn="arn:aws:iam::000000000000:role/demo-role")
        return _ok({"nombre": nombre, "arn": resp.get("stateMachineArn", ""), "msg": f"Step Function '{nombre}' creada"})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/eventbridge/buses")
def floci_eb():
    try:
        resp = aws("events").list_event_buses()
        buses = [{"nombre": b["Name"], "arn": b.get("Arn", "")} for b in resp.get("EventBuses", [])]
        return _ok({"items": buses, "total": len(buses)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/eventbridge/buses", methods=["POST"])
def floci_eb_crear():
    nombre = (request.json or {}).get("nombre", f"demo-bus-{int(time.time())}")
    try:
        resp = aws("events").create_event_bus(Name=nombre)
        return _ok({"nombre": nombre, "arn": resp.get("EventBusArn", ""), "msg": f"Event Bus '{nombre}' creado"})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/sts/identidad")
def floci_sts():
    try:
        resp = aws("sts").get_caller_identity()
        items = [{"cuenta": resp["Account"], "arn": resp["Arn"], "user_id": resp["UserId"]}]
        return _ok({"items": items, "total": 1})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/acm/certificados")
def floci_acm():
    try:
        resp = aws("acm").list_certificates()
        certs = [{"dominio": c["DomainName"], "estado": c.get("Status", "?"), "arn": c["CertificateArn"]} for c in resp.get("CertificateSummaryList", [])]
        return _ok({"items": certs, "total": len(certs)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/acm/certificados", methods=["POST"])
def floci_acm_crear():
    dominio = (request.json or {}).get("nombre", "demo.example.com")
    try:
        resp = aws("acm").request_certificate(DomainName=dominio, ValidationMethod="DNS")
        return _ok({"nombre": dominio, "arn": resp.get("CertificateArn", ""), "msg": f"Certificado ACM para '{dominio}' solicitado"})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/elasticache/clusters")
def floci_elasticache():
    try:
        resp = aws("elasticache").describe_cache_clusters()
        clusters = [{"id": c["CacheClusterId"], "engine": c.get("Engine", "?"), "estado": c.get("CacheClusterStatus", "?")} for c in resp.get("CacheClusters", [])]
        return _ok({"items": clusters, "total": len(clusters)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/opensearch/dominios")
def floci_opensearch():
    try:
        resp = aws("opensearch").list_domain_names()
        dominios = [{"nombre": d["DomainName"]} for d in resp.get("DomainNames", [])]
        return _ok({"items": dominios, "total": len(dominios)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/opensearch/dominios", methods=["POST"])
def floci_opensearch_crear():
    nombre = (request.json or {}).get("nombre", "demo-domain")
    try:
        aws("opensearch").create_domain(DomainName=nombre, ClusterConfig={"InstanceType": "t3.small.search", "InstanceCount": 1}, EBSOptions={"EBSEnabled": True, "VolumeSize": 10})
        return _ok({"nombre": nombre, "msg": f"Dominio OpenSearch '{nombre}' creado"})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/firehose/streams")
def floci_firehose():
    try:
        resp = aws("firehose").list_delivery_streams()
        streams = [{"nombre": s} for s in resp.get("DeliveryStreamNames", [])]
        return _ok({"items": streams, "total": len(streams)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/firehose/streams", methods=["POST"])
def floci_firehose_crear():
    nombre = (request.json or {}).get("nombre", f"demo-firehose-{int(time.time())}")
    ts = int(time.time())
    try:
        resp = aws("firehose").create_delivery_stream(
            DeliveryStreamName=nombre,
            S3DestinationConfiguration={"RoleARN": "arn:aws:iam::000000000000:role/demo-role", "BucketARN": f"arn:aws:s3:::demo-bucket-{ts}", "Prefix": "firehose/"}
        )
        return _ok({"nombre": nombre, "arn": resp.get("DeliveryStreamARN", ""), "msg": f"Firehose '{nombre}' creado → S3"})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/ecr/repositorios")
def floci_ecr():
    try:
        resp = aws("ecr").describe_repositories()
        repos = [{"nombre": r["repositoryName"], "uri": r.get("repositoryUri", "")} for r in resp.get("repositories", [])]
        return _ok({"items": repos, "total": len(repos)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/ecr/repositorios", methods=["POST"])
def floci_ecr_crear():
    nombre = (request.json or {}).get("nombre", f"demo-repo-{int(time.time())}")
    try:
        resp = aws("ecr").create_repository(repositoryName=nombre)
        return _ok({"nombre": nombre, "uri": resp["repository"].get("repositoryUri", ""), "msg": f"Repo ECR '{nombre}' creado"})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/glue/bases")
def floci_glue():
    try:
        resp = aws("glue").get_databases()
        dbs = [{"nombre": d["Name"], "descripcion": d.get("Description", "--")} for d in resp.get("DatabaseList", [])]
        return _ok({"items": dbs, "total": len(dbs)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/glue/bases", methods=["POST"])
def floci_glue_crear():
    nombre = (request.json or {}).get("nombre", f"demo_db_{int(time.time())}")
    try:
        aws("glue").create_database(DatabaseInput={"Name": nombre, "Description": "BD demo AWS CCP"})
        return _ok({"nombre": nombre, "msg": f"BD Glue '{nombre}' creada"})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/athena/workgroups")
def floci_athena():
    try:
        resp = aws("athena").list_work_groups()
        groups = [{"nombre": g["Name"], "estado": g.get("State", "?")} for g in resp.get("WorkGroups", [])]
        return _ok({"items": groups, "total": len(groups)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/redshift/clusters")
def floci_redshift():
    try:
        resp = aws("redshift").describe_clusters()
        clusters = [{"id": c["ClusterIdentifier"], "estado": c.get("ClusterStatus", "?"), "nodos": c.get("NumberOfNodes", 0)} for c in resp.get("Clusters", [])]
        return _ok({"items": clusters, "total": len(clusters)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/config/recorders")
def floci_config():
    try:
        resp = aws("config").describe_configuration_recorders()
        recorders = [{"nombre": r["name"], "rol": r.get("roleARN", "?"), "todo": r.get("recordingGroup", {}).get("allSupported", False)} for r in resp.get("ConfigurationRecorders", [])]
        return _ok({"items": recorders, "total": len(recorders)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/cloudtrail/trails")
def floci_cloudtrail():
    try:
        resp = aws("cloudtrail").describe_trails()
        trails = [{"nombre": t["Name"], "bucket": t.get("S3BucketName", "?"), "multi_region": t.get("IsMultiRegionTrail", False)} for t in resp.get("trailList", [])]
        return _ok({"items": trails, "total": len(trails)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/cloudtrail/trails", methods=["POST"])
def floci_cloudtrail_crear():
    nombre = (request.json or {}).get("nombre", f"demo-trail-{int(time.time())}")
    bucket = f"trail-{int(time.time())}"
    try:
        aws("s3").create_bucket(Bucket=bucket)
        aws("cloudtrail").create_trail(Name=nombre, S3BucketName=bucket, IsMultiRegionTrail=False)
        return _ok({"nombre": nombre, "bucket": bucket, "msg": f"Trail '{nombre}' creado → S3 bucket '{bucket}'"})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/waf/acls")
def floci_waf():
    try:
        resp = aws("wafv2").list_web_acls(Scope="REGIONAL")
        acls = [{"nombre": a["Name"], "id": a["Id"]} for a in resp.get("WebACLs", [])]
        return _ok({"items": acls, "total": len(acls)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/appsync/apis")
def floci_appsync():
    try:
        resp = aws("appsync").list_graphql_apis()
        apis = [{"nombre": a["name"], "id": a["apiId"], "auth": a.get("authenticationType", "?")} for a in resp.get("graphqlApis", [])]
        return _ok({"items": apis, "total": len(apis)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/xray/reglas")
def floci_xray():
    try:
        resp = aws("xray").get_sampling_rules()
        reglas = [{"nombre": r["SamplingRule"]["RuleName"], "prioridad": r["SamplingRule"].get("Priority", "?"), "rate": r["SamplingRule"].get("FixedRate", 0)} for r in resp.get("SamplingRuleRecords", [])]
        return _ok({"items": reglas, "total": len(reglas)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/iot/things")
def floci_iot():
    try:
        resp = aws("iot").list_things()
        things = [{"nombre": t["thingName"], "tipo": t.get("thingTypeName", "--")} for t in resp.get("things", [])]
        return _ok({"items": things, "total": len(things)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/iot/things", methods=["POST"])
def floci_iot_crear():
    nombre = (request.json or {}).get("nombre", f"demo-device-{int(time.time())}")
    try:
        resp = aws("iot").create_thing(thingName=nombre)
        return _ok({"nombre": nombre, "arn": resp.get("thingArn", ""), "msg": f"IoT Thing '{nombre}' creado"})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/msk/clusters")
def floci_msk():
    try:
        resp = aws("kafka").list_clusters()
        clusters = [{"nombre": c["ClusterName"], "arn": c["ClusterArn"], "estado": c.get("State", "?")} for c in resp.get("ClusterInfoList", [])]
        return _ok({"items": clusters, "total": len(clusters)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/glacier/vaults")
def floci_glacier():
    try:
        resp = aws("glacier").list_vaults(accountId="-")
        vaults = [{"nombre": v["VaultName"], "arn": v["VaultARN"], "archivos": v.get("NumberOfArchives", 0)} for v in resp.get("VaultList", [])]
        return _ok({"items": vaults, "total": len(vaults)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/glacier/vaults", methods=["POST"])
def floci_glacier_crear():
    nombre = (request.json or {}).get("nombre", f"demo-vault-{int(time.time())}")
    try:
        aws("glacier").create_vault(accountId="-", vaultName=nombre)
        return _ok({"nombre": nombre, "msg": f"Vault Glacier '{nombre}' creado"})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/transfer/servers")
def floci_transfer():
    try:
        resp = aws("transfer").list_servers()
        servers = [{"id": s["ServerId"], "estado": s.get("State", "?"), "protocolo": ",".join(s.get("Protocols", ["SFTP"]))} for s in resp.get("Servers", [])]
        return _ok({"items": servers, "total": len(servers)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/transfer/servers", methods=["POST"])
def floci_transfer_crear():
    try:
        resp = aws("transfer").create_server(Protocols=["SFTP"])
        return _ok({"id": resp.get("ServerId", ""), "msg": f"Servidor SFTP Transfer '{resp.get('ServerId','')}' creado"})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/sagemaker/endpoints")
def floci_sagemaker():
    try:
        resp = aws("sagemaker").list_endpoints()
        endpoints = [{"nombre": e["EndpointName"], "estado": e.get("EndpointStatus", "?")} for e in resp.get("Endpoints", [])]
        return _ok({"items": endpoints, "total": len(endpoints)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/timestream/bases")
def floci_timestream():
    try:
        resp = aws("timestream-write").list_databases()
        dbs = [{"nombre": d["DatabaseName"], "tablas": d.get("TableCount", 0)} for d in resp.get("Databases", [])]
        return _ok({"items": dbs, "total": len(dbs)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/timestream/bases", methods=["POST"])
def floci_timestream_crear():
    nombre = (request.json or {}).get("nombre", f"demo-ts-{int(time.time())}")
    try:
        aws("timestream-write").create_database(DatabaseName=nombre)
        return _ok({"nombre": nombre, "msg": f"BD Timestream '{nombre}' creada"})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/cloudfront/distribuciones")
def floci_cloudfront():
    try:
        resp = aws("cloudfront").list_distributions()
        items = resp.get("DistributionList", {}).get("Items", []) or []
        dists = [{"id": d["Id"], "dominio": d.get("DomainName", "?"), "estado": d.get("Status", "?")} for d in items]
        return _ok({"items": dists, "total": len(dists)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/eks/clusters")
def floci_eks():
    try:
        resp = aws("eks").list_clusters()
        clusters = [{"nombre": c} for c in resp.get("clusters", [])]
        return _ok({"items": clusters, "total": len(clusters)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/eks/clusters", methods=["POST"])
def floci_eks_crear():
    nombre = (request.json or {}).get("nombre", f"demo-eks-{int(time.time())}")
    try:
        resp = aws("eks").create_cluster(name=nombre, version="1.27", roleArn="arn:aws:iam::000000000000:role/demo-role", resourcesVpcConfig={"subnetIds": ["subnet-00000000"], "securityGroupIds": []})
        return _ok({"nombre": nombre, "arn": resp.get("cluster", {}).get("arn", ""), "msg": f"Cluster EKS '{nombre}' creado"})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/elasticbeanstalk/apps")
def floci_beanstalk():
    try:
        resp = aws("elasticbeanstalk").describe_applications()
        apps = [{"nombre": a["ApplicationName"], "descripcion": a.get("Description", "--")} for a in resp.get("Applications", [])]
        return _ok({"items": apps, "total": len(apps)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/elasticbeanstalk/apps", methods=["POST"])
def floci_beanstalk_crear():
    nombre = (request.json or {}).get("nombre", f"demo-app-{int(time.time())}")
    try:
        aws("elasticbeanstalk").create_application(ApplicationName=nombre, Description="App demo AWS CCP Study")
        return _ok({"nombre": nombre, "msg": f"Aplicacion Elastic Beanstalk '{nombre}' creada"})
    except Exception as e:
        return _err(e)

if __name__ == "__main__":
    print("\n  AWS CCP Study App -- Flask")
    print("  Abre: http://localhost:5000\n")
    app.run(debug=True, port=5000)