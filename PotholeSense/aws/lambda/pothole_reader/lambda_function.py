import json
import os
import boto3
from decimal import Decimal
from botocore.config import Config

# Configure these as Lambda environment variables.
AWS_REGION = os.environ.get("AWS_REGION", "ap-south-1")
DYNAMODB_TABLE = os.environ.get("DYNAMODB_TABLE", "PotholeData")
S3_BUCKET = os.environ["S3_BUCKET"]

dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)
table = dynamodb.Table(DYNAMODB_TABLE)

s3 = boto3.client(
    "s3",
    region_name=AWS_REGION,
    config=Config(
        signature_version="s3v4",
        s3={"addressing_style": "virtual"}
    )
)

def decimal_to_number(obj):
    """Recursively convert DynamoDB Decimal values to JSON numbers."""
    if isinstance(obj, Decimal):
        if obj % 1 == 0:
            return int(obj)
        return float(obj)
    if isinstance(obj, dict):
        return {key: decimal_to_number(value) for key, value in obj.items()}
    if isinstance(obj, list):
        return [decimal_to_number(value) for value in obj]
    return obj

def get_image_url(image_key):
    """Create a temporary URL for an object in the private S3 bucket."""
    try:
        return s3.generate_presigned_url(
            "get_object",
            Params={"Bucket": S3_BUCKET, "Key": image_key},
            ExpiresIn=int(os.environ.get("PRESIGNED_URL_TTL", "3600"))
        )
    except Exception as exc:
        print(f"Could not create presigned URL for {image_key}: {exc}")
        return None

def response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": os.environ.get("CORS_ORIGIN", "*"),
            "Access-Control-Allow-Headers": "content-type,authorization",
            "Access-Control-Allow-Methods": "GET,OPTIONS"
        },
        "body": json.dumps(body)
    }

def lambda_handler(event, context):
    try:
        # Scan is suitable for a small prototype. Use pagination or a query/GSI
        # for a larger dataset; DynamoDB Scan reads the whole table.
        items = []
        scan_kwargs = {}
        while True:
            result = table.scan(**scan_kwargs)
            items.extend(result.get("Items", []))
            last_key = result.get("LastEvaluatedKey")
            if not last_key:
                break
            scan_kwargs["ExclusiveStartKey"] = last_key

        items = decimal_to_number(items)

        for item in items:
            image_key = item.get("image_key")
            item["image_url"] = get_image_url(image_key) if image_key else None

        items.sort(
            key=lambda item: item.get("timestamp", ""),
            reverse=True
        )

        return response(200, {
            "success": True,
            "count": len(items),
            "potholes": items
        })
    except Exception as exc:
        print(f"ERROR: {exc}")
        return response(500, {"success": False, "error": "Unable to read pothole records"})
