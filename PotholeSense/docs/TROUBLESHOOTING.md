# Troubleshooting

| Symptom | Checks |
|---|---|
| Dashboard says Failed to fetch | Verify API invoke URL, API deployment, CORS origin/methods/headers, browser console and network |
| Pothole POST returns 409 | Start a survey first; inspect SurveyState item `SURVEY` |
| Image URL is null | Check image_key, bucket name, Lambda IAM `s3:GetObject`, and whether object exists |
| DynamoDB AccessDenied | Check Lambda execution role and exact table ARN |
| Reader returns incomplete list | Ensure Scan pagination is enabled; for scale use GSI/query |
| Pi ultrasonic code hangs | Report source has no timeout around ECHO polling; add timeout and handle no-echo |
| Pi dimensions are zero | Calibrate and set CM_PER_PX_LENGTH / CM_PER_PX_WIDTH; report defaults are zero |
| YOLO model not found | Put trained `pothole_best.pt` in working directory or configure an explicit model path |
| Motors run opposite direction | Check motor polarity and IN1–IN4 mapping |
| Pi GPIO errors | Confirm Raspberry Pi OS GPIO library compatibility and BCM numbering |
| CORS preflight fails | Configure API Gateway CORS and Lambda response headers consistently |

Do not solve CORS by leaving all origins open in a production deployment. Use the exact frontend origin.
