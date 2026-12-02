import json
import os
import uuid
import boto3
from datetime import datetime, timezone
from decimal import Decimal

AWS_REGION = os.environ.get("AWS_REGION", "ap-south-1")
POTHOLE_TABLE = os.environ.get("POTHOLE_TABLE", "PotholeData")
SURVEY_TABLE = os.environ.get("SURVEY_TABLE", "SurveyState")
S3_BUCKET = os.environ["S3_BUCKET"]

dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)
pothole_table = dynamodb.Table(POTHOLE_TABLE)
survey_table = dynamodb.Table(SURVEY_TABLE)
s3 = boto3.client("s3", region_name=AWS_REGION)

def response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": os.environ.get("CORS_ORIGIN", "*"),
            "Access-Control-Allow-Headers": "content-type,authorization",
            "Access-Control-Allow-Methods": "GET,POST,OPTIONS"
        },
        "body": json.dumps(body)
    }

def parse_payload(event):
    body = event.get("body")
    if body is None:
        return event
    if isinstance(body, str):
        return json.loads(body)
    return body

def lambda_handler(event, context):
    try:
        data = parse_payload(event)

        survey_response = survey_table.get_item(Key={"state_id": "SURVEY"})
        survey_state = survey_response.get("Item", {})
        survey_status = survey_state.get("status", "IDLE")
        active_route_id = survey_state.get("route_id")

        if survey_status != "ACTIVE" or not active_route_id:
            return response(409, {
                "success": False,
                "saved_to_dynamodb": False,
                "message": "Survey is not active. Pothole data was not saved.",
                "status": survey_status
            })

        pothole_id = data.get("pothole_id", str(uuid.uuid4()))
        # Route assignment is authoritative in SurveyState, not client payload.
        route_id = active_route_id

        length_cm = float(data.get("length_cm", 0))
        width_cm = float(data.get("width_cm", 0))
        depth_cm = float(data.get("depth_cm", 0))
        if min(length_cm, width_cm, depth_cm) < 0:
            return response(400, {"success": False, "error": "Dimensions cannot be negative"})

        yolo_confidence = data.get("yolo_confidence", data.get("confidence"))
        if yolo_confidence is not None:
            try:
                yolo_confidence = float(yolo_confidence)
            except (TypeError, ValueError):
                yolo_confidence = None

        latitude = data.get("latitude")
        longitude = data.get("longitude")
        severity = data.get("severity", data.get("severity_level"))
        if severity is not None:
            severity = str(severity).strip() or None

        image_key = data.get("image_key", "")
        image_exists = False
        if image_key:
            try:
                s3.head_object(Bucket=S3_BUCKET, Key=image_key)
                image_exists = True
            except Exception as exc:
                print(f"S3 image not found: {exc}")

        volume_cm3 = length_cm * width_cm * depth_cm
        volume_m3 = volume_cm3 / 1_000_000
        density_kg_per_m3 = float(os.environ.get("MATERIAL_DENSITY_KG_M3", "2400"))
        material_kg = volume_m3 * density_kg_per_m3
        wastage_percent = float(os.environ.get("WASTAGE_PERCENT", "10"))
        wastage_kg = material_kg * (wastage_percent / 100)
        total_material_kg = material_kg + wastage_kg
        cost_per_kg = float(os.environ.get("COST_PER_KG_INR", "15"))
        estimated_cost = total_material_kg * cost_per_kg
        timestamp = datetime.now(timezone.utc).isoformat()

        item = {
            "pothole_id": pothole_id,
            "route_id": route_id,
            "length_cm": Decimal(str(round(length_cm, 2))),
            "width_cm": Decimal(str(round(width_cm, 2))),
            "depth_cm": Decimal(str(round(depth_cm, 2))),
            "volume_cm3": Decimal(str(round(volume_cm3, 2))),
            "volume_m3": Decimal(str(round(volume_m3, 6))),
            "material_kg": Decimal(str(round(material_kg, 2))),
            "wastage_kg": Decimal(str(round(wastage_kg, 2))),
            "total_material_kg": Decimal(str(round(total_material_kg, 2))),
            "estimated_cost_inr": Decimal(str(round(estimated_cost, 2))),
            "timestamp": timestamp
        }
        if yolo_confidence is not None:
            item["yolo_confidence"] = Decimal(str(round(yolo_confidence, 4)))
        if severity is not None:
            item["severity"] = severity
        if latitude is not None:
            item["latitude"] = Decimal(str(latitude))
        if longitude is not None:
            item["longitude"] = Decimal(str(longitude))
        if image_key:
            item["image_key"] = image_key
            item["image_exists"] = image_exists

        pothole_table.put_item(Item=item)

        return response(200, {
            "success": True,
            "pothole_id": pothole_id,
            "route_id": route_id,
            "survey_status": survey_status,
            "severity": severity,
            "length_cm": round(length_cm, 2),
            "width_cm": round(width_cm, 2),
            "depth_cm": round(depth_cm, 2),
            "volume_cm3": round(volume_cm3, 2),
            "volume_m3": round(volume_m3, 6),
            "material_kg": round(material_kg, 2),
            "wastage_kg": round(wastage_kg, 2),
            "total_material_kg": round(total_material_kg, 2),
            "estimated_cost_inr": round(estimated_cost, 2),
            "timestamp": timestamp,
            "saved_to_dynamodb": True,
            "image_key": image_key,
            "image_exists_in_s3": image_exists,
            "yolo_confidence": yolo_confidence
        })
    except (ValueError, TypeError, json.JSONDecodeError) as exc:
        print(f"Invalid input: {exc}")
        return response(400, {"success": False, "error": "Invalid request payload", "saved_to_dynamodb": False})
    except Exception as exc:
        print(f"ERROR: {exc}")
        return response(500, {"success": False, "error": "Internal processing error", "saved_to_dynamodb": False})
