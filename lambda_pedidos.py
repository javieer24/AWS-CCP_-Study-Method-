import json

def handler(event, context):
    for record in event.get("Records", []):
        body = json.loads(record["body"])
        mensaje = json.loads(body.get("Message", record["body"]))
        print(f"Procesando pedido: {mensaje.get(chr(39)+'pedido_id'+chr(39), 'N/A')}")
        print(f"Cliente: {mensaje.get(chr(39)+'cliente'+chr(39), 'N/A')}")
        print(f"Monto: ${mensaje.get(chr(39)+'monto'+chr(39), 0)}")
    return {"statusCode": 200, "procesados": len(event.get("Records", []))}
