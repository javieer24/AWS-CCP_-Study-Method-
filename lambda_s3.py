
import boto3, json

def handler(event, context):
    s3 = boto3.client("s3", endpoint_url="http://host.docker.internal:4566")
    buckets = s3.list_buckets()
    nombres = [b["Name"] for b in buckets["Buckets"]]
    print(f"Buckets encontrados: {nombres}")
    return {"statusCode": 200, "body": json.dumps({"buckets": nombres})}
