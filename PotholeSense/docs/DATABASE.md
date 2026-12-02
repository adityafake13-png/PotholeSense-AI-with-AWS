# DynamoDB data model

## PotholeData
Partition key: `pothole_id` (String).

Typical attributes:
- `route_id` (String)
- `length_cm`, `width_cm`, `depth_cm` (Number)
- `volume_cm3`, `volume_m3` (Number)
- `material_kg`, `wastage_kg`, `total_material_kg` (Number)
- `estimated_cost_inr` (Number)
- `severity` (String)
- `yolo_confidence` (Number)
- `image_key` (String), `image_exists` (Boolean)
- `latitude`, `longitude` (Number, optional)
- `timestamp` (ISO-8601 UTC string)

## SurveyState
Partition key: `state_id` (String), with the single control item `SURVEY`.

Attributes:
- `status`: `IDLE` or `ACTIVE`
- `route_id`: active route identifier, absent/null when idle
- `last_route_number`: integer counter
- `started_at`, `stopped_at`: ISO-8601 UTC timestamps
- `last_completed_route`: most recently completed route

## Access patterns and scaling
The current Reader Lambda uses Scan to retrieve all records. For larger datasets, add a GSI with `route_id` as partition key and `timestamp` as sort key, then query by route. A second GSI can support newest-first global reads. Design indexes around dashboard access patterns and project expected data volume.
