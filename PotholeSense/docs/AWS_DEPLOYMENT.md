# AWS deployment guide

Use the AWS region `ap-south-1` (Mumbai), as used in the project setup. Resource names below are examples; create resources in your own account.

## 1. Create DynamoDB tables

### PotholeData
- Partition key: `pothole_id` (String)
- Billing: on-demand is convenient for a student prototype.
- Store one item per detection.

### SurveyState
- Partition key: `state_id` (String)
- Seed one item:
```json
{
  "state_id": "SURVEY",
  "status": "IDLE",
  "last_route_number": 0,
  "route_id": null
}
```
DynamoDB does not accept `null` as an attribute in all low-level representations; omit `route_id` until a route is active if necessary.

## 2. Create private S3 image bucket
- Create a bucket in `ap-south-1`.
- Keep Block Public Access enabled.
- Enable default encryption.
- Pi uploads images using IAM permissions; Reader Lambda creates presigned GET URLs.
- Set bucket CORS only if browser direct uploads are implemented. Current design serves images through presigned URLs.

## 3. Create Lambda functions
Create three Python Lambda functions using the source folders:
- `PotholeCalculator`
- `PotholeReader`
- `SurveyControl`

Set environment variables:

| Function | Variables |
|---|---|
| Calculator | `AWS_REGION`, `POTHOLE_TABLE`, `SURVEY_TABLE`, `S3_BUCKET`, `CORS_ORIGIN`, `MATERIAL_DENSITY_KG_M3`, `WASTAGE_PERCENT`, `COST_PER_KG_INR` |
| Reader | `AWS_REGION`, `DYNAMODB_TABLE`, `S3_BUCKET`, `CORS_ORIGIN`, `PRESIGNED_URL_TTL` |
| SurveyControl | `AWS_REGION`, `SURVEY_TABLE`, `CORS_ORIGIN` |

Boto3 is available in the Lambda Python runtime. Add dependencies only if your chosen runtime requires packaging them.

## 4. IAM permissions
Use least privilege. Example action sets:
- Calculator: `dynamodb:GetItem` on SurveyState; `dynamodb:PutItem` on PotholeData; `s3:HeadObject` (IAM action `s3:GetObject` permission is generally needed for HeadObject) on the image bucket.
- Reader: `dynamodb:Scan` on PotholeData; `s3:GetObject` on image bucket for presigned URLs.
- SurveyControl: `dynamodb:GetItem` and `dynamodb:PutItem` on SurveyState.
- Raspberry Pi identity: `s3:PutObject` on the image prefix used by the Pi. Avoid embedding long-lived keys in code.

## 5. API Gateway HTTP API
Create routes and integrations:

| Route | Integration |
|---|---|
| `POST /pothole` | PotholeCalculator |
| `GET /pothole` | PotholeReader |
| `POST /survey/start` | SurveyControl |
| `POST /survey/stop` | SurveyControl |
| `GET /survey/status` | SurveyControl |

Enable CORS for your real dashboard origin, `content-type` and `authorization` headers as needed, and `GET`, `POST`, `OPTIONS`. Deploy the `$default` stage or your selected stage.

## 6. Test sequence
1. GET `/survey/status` should report IDLE.
2. POST `/survey/start` should create Route-1.
3. POST `/pothole` with a small test payload should save to PotholeData.
4. GET `/pothole` should return the record and an image URL if `image_key` exists and object is present.
5. POST `/survey/stop` should set IDLE.
6. POST `/pothole` while IDLE should return 409 and not save.

## 7. Static website hosting
Upload `website/index.html` to an S3 website bucket or use another static host. The website bucket is separate from the private image bucket. Update the API base URL in the HTML to your API Gateway invoke URL. Do not make the image bucket public.

## Cost controls
- Prefer on-demand DynamoDB for small test volume and delete demo records when finished.
- Set Lambda timeouts and memory appropriate to the small workload.
- Configure AWS Budgets/Free Tier alerts.
- Delete unused test resources after the demonstration.
- Remember that S3 storage/requests, API Gateway, Lambda and data transfer can incur charges beyond free allowances.
