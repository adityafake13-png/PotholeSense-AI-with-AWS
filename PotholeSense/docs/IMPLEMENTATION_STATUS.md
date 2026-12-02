# Implementation status and provenance

This repository combines (1) three Lambda source files pasted directly by the project owner, (2) Raspberry Pi and ESP8266 source code transcribed from Annexures A and B of the supplied 2026–2027 project report, and (3) the latest available dashboard HTML from the project workspace. Public-sensitive values were replaced with placeholders/environment variables.

## Included source
- `aws/lambda/pothole_reader/lambda_function.py`: based on the submitted PotholeReader code. It adds scan pagination and environment-based configuration.
- `aws/lambda/survey_control/lambda_function.py`: based on the submitted SurveyControl code. It retains the same state transitions and uses environment-based table/CORS configuration.
- `aws/lambda/pothole_calculator/lambda_function.py`: based on the submitted PotholeCalculator code. It preserves the survey check, route assignment, S3 existence check and calculations; adds environment-based assumptions and basic invalid-input handling.
- `raspberry-pi/main.py`: transcribed from report Annexure B. Account-specific endpoint and bucket are placeholders. Calibration constants remain zero because the report says they must be filled from the calibration record.
- `esp8266/rover_controller.ino`: transcribed from report Annexure A. The default AP password was replaced with `CHANGE_THIS_PASSWORD`.
- `website/index.html`: copied from the latest dashboard HTML available in the working project and sanitised to remove the account-specific API URL and bucket name.

## Not included / not verified
- Trained YOLO weights (`pothole_best.pt`) and private training dataset.
- Actual AWS deployment exports, IAM role policies, API Gateway integration export, and live AWS account resources.
- A calibrated pixel-to-centimetre record.
- A GPS module/driver; the report marks GPS as future scope.
- Automated end-to-end test against a live AWS account.
- Hardware validation on your exact assembled rover.

Do not claim the repository is a reproducible one-command deployment. AWS resource IDs, IAM policies, bucket names, API URL, camera settings, YOLO weights and calibration must be configured by the deployer.
