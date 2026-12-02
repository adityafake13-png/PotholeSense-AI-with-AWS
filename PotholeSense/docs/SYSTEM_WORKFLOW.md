# End-to-end system workflow

1. Operator powers the rover and joins the ESP8266 Wi-Fi access point.
2. Phone browser sends `F`, `B`, `L`, `R` or `S` commands to the ESP8266.
3. ESP8266 drives the L298N inputs; L298N drives the left and right motor groups.
4. Raspberry Pi captures frames from the USB camera.
5. Ultralytics YOLO runs inference and filters detections using confidence threshold 0.60.
6. For each accepted box, Pi estimates dimensions using calibrated scale constants and samples the HC-SR04.
7. The Pi classifies severity, creates a pothole ID, uploads the image to private S3, and posts JSON to API Gateway.
8. `PotholeCalculator` reads `SurveyState`. If status is not ACTIVE or no route is assigned, it rejects the detection with HTTP 409.
9. If active, Lambda uses the cloud-owned `route_id`, computes volume/material/wastage/cost and stores a record in `PotholeData`.
10. Dashboard calls survey status and pothole reader endpoints. `PotholeReader` scans records and creates temporary image URLs.
11. START/STOP buttons call `SurveyControl`; this changes cloud survey state only. It does not physically switch rover power or directly start/stop the Pi camera process.

## Component ownership

| Component | Owns |
|---|---|
| Raspberry Pi 5 | Camera, YOLO inference, ultrasonic read, image upload, pothole POST |
| ESP8266 | Rover Wi-Fi access point and motor commands |
| AWS API Gateway | HTTP routing to Lambda |
| PotholeCalculator | Survey gate, route assignment, calculations, DynamoDB write |
| PotholeReader | DynamoDB read and S3 presigned image URLs |
| SurveyControl | Survey route lifecycle |
| Website | User interface and API client |
