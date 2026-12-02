import json
import os
import boto3
from datetime import datetime, timezone

AWS_REGION = os.environ.get("AWS_REGION", "ap-south-1")
TABLE_NAME = os.environ.get("SURVEY_TABLE", "SurveyState")
dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)
table = dynamodb.Table(TABLE_NAME)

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

def lambda_handler(event, context):
    try:
        state_id = "SURVEY"
        result = table.get_item(Key={"state_id": state_id})
        state = result.get("Item", {})
        current_status = state.get("status", "IDLE")
        last_route_number = int(state.get("last_route_number", 0))
        current_route_id = state.get("route_id")

        path = event.get("rawPath", "")
        body = event.get("body")
        if body:
            if isinstance(body, str):
                try:
                    body = json.loads(body)
                except json.JSONDecodeError:
                    body = {}
        else:
            body = {}

        action = body.get("action")
        if path.endswith("/survey/start"):
            action = "start"
        elif path.endswith("/survey/stop"):
            action = "stop"
        elif path.endswith("/survey/status"):
            action = "status"

        if action == "status":
            return response(200, {
                "success": True,
                "status": current_status,
                "route_id": current_route_id,
                "last_route_number": last_route_number,
                "message": (
                    "Survey is currently active."
                    if current_status == "ACTIVE"
                    else "Survey is currently stopped."
                )
            })

        if action == "start":
            if current_status == "ACTIVE":
                return response(200, {
                    "success": True,
                    "status": "ACTIVE",
                    "route_id": current_route_id,
                    "message": "Survey is already running."
                })

            new_route_number = last_route_number + 1
            new_route_id = f"Route-{new_route_number}"
            started_at = datetime.now(timezone.utc).isoformat()

            table.put_item(Item={
                "state_id": state_id,
                "status": "ACTIVE",
                "route_id": new_route_id,
                "last_route_number": new_route_number,
                "started_at": started_at
            })
            return response(200, {
                "success": True,
                "status": "ACTIVE",
                "route_id": new_route_id,
                "started_at": started_at,
                "message": f"{new_route_id} started successfully."
            })

        if action == "stop":
            if current_status != "ACTIVE":
                return response(200, {
                    "success": True,
                    "status": "IDLE",
                    "route_id": None,
                    "message": "Survey is already stopped."
                })

            stopped_route = current_route_id
            stopped_at = datetime.now(timezone.utc).isoformat()
            table.put_item(Item={
                "state_id": state_id,
                "status": "IDLE",
                "route_id": None,
                "last_route_number": last_route_number,
                "started_at": state.get("started_at", ""),
                "stopped_at": stopped_at,
                "last_completed_route": stopped_route
            })
            return response(200, {
                "success": True,
                "status": "IDLE",
                "route_id": stopped_route,
                "stopped_at": stopped_at,
                "message": f"{stopped_route} stopped successfully."
            })

        return response(400, {
            "success": False,
            "error": "Invalid action.",
            "allowed_actions": ["start", "stop", "status"]
        })
    except Exception as exc:
        print(f"ERROR: {exc}")
        return response(500, {"success": False, "error": "Survey operation failed"})
