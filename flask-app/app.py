import json
import random
import requests as http_req
from pathlib import Path
from flask import Flask, render_template, jsonify, request

app = Flask(__name__)
app.secret_key = "aws-ccp-study-local"

DATA = Path(__file__).parent / "data"

# ─── Floci / LocalStack ───────────────────────────────────────────────────────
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

# ─── Datos de estudio ─────────────────────────────────────────────────────────
def load_cards():
    with open(DATA / "flashcards.json", encoding="utf-8") as f:
        return json.load(f)

def load_quiz():
    with open(DATA / "preguntas.json", encoding="utf-8") as f:
        return json.load(f)

# ─── Páginas ──────────────────────────────────────────────────────────────────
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
    n      = int(request.args.get("n", 65))
    quiz   = load_quiz()
    if domain != "all":
        quiz = [q for q in quiz if q["d"] == domain]
    random.shuffle(quiz)
    selected = quiz[:n]
    for q in selected:
        correct_text = q["opts"][q["c"]]
        opts_shuffled = q["opts"][:]
        random.shuffle(opts_shuffled)
        q["opts_display"] = opts_shuffled
        q["correct_text"] = correct_text
    return render_template("simulacro.html", quiz=selected, domain=domain, total=len(selected))

@app.route("/repaso")
def repaso():
    return render_template("repaso.html")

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

# ─── API estudio ──────────────────────────────────────────────────────────────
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

# ─── API Floci — recursos de cada servicio ───────────────────────────────────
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
                nombre = next((t["Value"] for t in i.get("Tags", []) if t["Key"] == "Name"), "—")
                instancias.append({
                    "id": i["InstanceId"],
                    "tipo": i["InstanceType"],
                    "estado": i["State"]["Name"],
                    "nombre": nombre,
                    "ami": i.get("ImageId", "—"),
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
        secretos = [
            {"nombre": s["Name"], "arn": s.get("ARN", ""), "modificado": s.get("LastChangedDate", s.get("CreatedDate", "")).strftime("%Y-%m-%d") if hasattr(s.get("LastChangedDate", ""), "strftime") else "—"}
            for s in resp.get("SecretList", [])
        ]
        return _ok({"items": secretos, "total": len(secretos)})
    except Exception as e:
        return _err(e)

@app.route("/api/floci/ssm/parametros")
def floci_ssm_params():
    try:
        resp = aws("ssm").describe_parameters()
        params = [
            {"nombre": p["Name"], "tipo": p.get("Type", "?"), "modificado": p.get("LastModifiedDate", "").strftime("%Y-%m-%d") if hasattr(p.get("LastModifiedDate", ""), "strftime") else "—"}
            for p in resp.get("Parameters", [])
        ]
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

if __name__ == "__main__":
    print("\n  AWS CCP Study App — Flask")
    print("  Abre: http://localhost:5000\n")
    app.run(debug=True, port=5000)
