# HTTP API reference

Set `API_BASE` to your API Gateway invoke URL. Examples use placeholders.

## POST /survey/start
Starts the next route. Body may be empty or `{ "action": "start" }`.

Successful response includes `status: ACTIVE`, `route_id`, `started_at`.

## POST /survey/stop
Stops the active route. Successful response includes `status: IDLE`, completed route ID and `stopped_at`.

## GET /survey/status
Returns current status, route ID and last route number.

## POST /pothole
Requires an active survey. Example:
```json
{
  "pothole_id": "P-DEMO001",
  "length_cm": 12,
  "width_cm": 8,
  "depth_cm": 2,
  "yolo_confidence": 0.91,
  "severity": "Medium",
  "image_key": "potholes/P-DEMO001.jpg"
}
```
The server assigns `route_id` from `SurveyState`. Client-provided route IDs are not trusted. If survey is inactive, returns HTTP 409.

## GET /pothole
Returns:
```json
{
  "success": true,
  "count": 1,
  "potholes": [
    {
      "pothole_id": "P-DEMO001",
      "route_id": "Route-1",
      "image_key": "potholes/P-DEMO001.jpg",
      "image_url": "https://temporary-presigned-url",
      "timestamp": "UTC ISO-8601 timestamp"
    }
  ]
}
```
Presigned URLs expire (default 3600 seconds). Refresh records to get a new URL.

## PowerShell test example
```powershell
$base = "https://YOUR_API_ID.execute-api.ap-south-1.amazonaws.com"
Invoke-RestMethod -Method Get -Uri "$base/survey/status"
Invoke-RestMethod -Method Post -Uri "$base/survey/start" -ContentType "application/json" -Body "{}"
$payload = @{
  pothole_id="P-DEMO001"; length_cm=12; width_cm=8; depth_cm=2
  yolo_confidence=0.91; severity="Medium"; image_key=""
} | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri "$base/pothole" -ContentType "application/json" -Body $payload
Invoke-RestMethod -Method Get -Uri "$base/pothole"
Invoke-RestMethod -Method Post -Uri "$base/survey/stop" -ContentType "application/json" -Body "{}"
```
