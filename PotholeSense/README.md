# PotholeSense — YOLO-Based Pothole Detection & Road Monitoring

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![AWS](https://img.shields.io/badge/Cloud-AWS-orange)](https://aws.amazon.com/)
[![Computer Vision](https://img.shields.io/badge/AI-YOLO-green)](https://github.com/ultralytics/ultralytics)
[![Platform](https://img.shields.io/badge/Edge-Raspberry%20Pi%205-red)](https://www.raspberrypi.com/)

A final-year B.Tech Electronics & Telecommunication engineering project that combines edge-based pothole detection, ultrasonic depth sensing, a mobile rover, AWS serverless services, and a web dashboard for route-wise road-condition reporting.

> **Project status and accuracy note:** This repository contains source code transcribed from the project report and Lambda code supplied by the project team, with public-facing configuration values replaced by placeholders. Hardware calibration, model weights, AWS account resources, and live deployment are environment-specific. Review the [implementation status](docs/IMPLEMENTATION_STATUS.md) before treating any feature as field-validated.

## What the system does

1. A USB camera connected to Raspberry Pi 5 captures road images.
2. A YOLO model running on the Pi detects pothole objects and produces bounding boxes and confidence values.
3. The Pi estimates length/width using calibration constants and reads depth from a downward-facing HC-SR04 ultrasonic sensor.
4. The Pi stores the image in a private S3 bucket and posts the record to API Gateway over HTTPS.
5. API Gateway invokes Lambda functions.
6. `PotholeCalculator` checks the cloud-managed survey state, assigns the active route, estimates volume/material/wastage/cost, and stores the record in DynamoDB.
7. `PotholeReader` returns records and temporary presigned image URLs.
8. `SurveyControl` manages START, STOP and STATUS actions.
9. A browser dashboard displays the survey and pothole records.

## Architecture

```mermaid
flowchart LR
  CAM[USB Camera] --> PI[Raspberry Pi 5]
  PI --> YOLO[YOLO pothole detector]
  US[HC-SR04] --> PI
  PI -->|image upload| S3[(Private Amazon S3)]
  PI -->|HTTPS JSON| APIGW[API Gateway]
  APIGW --> CALC[Lambda: PotholeCalculator]
  APIGW --> READ[Lambda: PotholeReader]
  APIGW --> CTRL[Lambda: SurveyControl]
  CALC --> DATA[(DynamoDB: PotholeData)]
  CALC --> STATE[(DynamoDB: SurveyState)]
  CTRL --> STATE
  READ --> DATA
  READ --> S3
  WEB[Web Dashboard] -->|GET/POST| APIGW
  ESP[ESP8266 NodeMCU] --> L298[L298N Motor Driver]
  L298 --> MOT[Four DC Gear Motors]
  PHONE[Operator Phone] -->|Wi-Fi AP / HTTP| ESP
```

## Technology stack

| Layer | Technology | Responsibility |
|---|---|---|
| Edge compute | Raspberry Pi 5 | Camera processing, YOLO inference, sensor reading |
| Computer vision | Ultralytics YOLO, OpenCV | Pothole detection and image processing |
| Depth sensing | HC-SR04 | Distance measurement used to estimate pothole depth |
| Rover control | ESP8266 NodeMCU, L298N | Wi-Fi access point and motor control |
| API | Amazon API Gateway HTTP API | HTTPS endpoints |
| Serverless compute | AWS Lambda, Python, Boto3 | Survey state, calculations, data retrieval |
| Database | Amazon DynamoDB | Pothole and survey-state records |
| Object storage | Amazon S3 | Private pothole images and static website hosting |
| Frontend | HTML, CSS, JavaScript | Dashboard and reports |

## Repository layout

```text
PotholeSense-GitHub/
├── README.md
├── LICENSE
├── .gitignore
├── .env.example
├── raspberry-pi/
│   ├── main.py
│   └── requirements.txt
├── esp8266/
│   └── rover_controller.ino
├── aws/
│   └── lambda/
│       ├── pothole_calculator/lambda_function.py
│       ├── pothole_reader/lambda_function.py
│       ├── survey_control/lambda_function.py
│       └── requirements.txt
├── website/
│   └── index.html
├── docs/
└── tests/
```

## Quick start

### 1. Clone

```bash
git clone https://github.com/YOUR_GITHUB_USERNAME/PotholeSense.git
cd PotholeSense
```

### 2. Configure AWS

Create the resources described in [`docs/AWS_DEPLOYMENT.md`](docs/AWS_DEPLOYMENT.md). Set Lambda environment variables and IAM permissions. Do not put AWS access keys in source code. On Raspberry Pi, use an IAM role where available or a dedicated least-privilege credential profile.

### 3. Configure the Pi

```bash
cd raspberry-pi
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Install Raspberry Pi GPIO support for your Raspberry Pi OS version, place your trained model at `pothole_best.pt`, configure the API endpoint and private bucket, and set the calibration constants only after physical calibration.

### 4. Flash rover firmware

Open `esp8266/rover_controller.ino` in Arduino IDE, install the ESP8266 board package, set a unique Wi-Fi password, select the correct NodeMCU board and port, then upload. Connect the phone to the rover access point and open `http://192.168.4.1`.

### 5. Host the dashboard

Upload `website/index.html` to an S3 static website bucket or serve it locally for testing. Replace `YOUR_API_ID` with your own API Gateway ID and configure CORS to the exact dashboard origin.

## API endpoints

| Method | Path | Lambda | Purpose |
|---|---|---|---|
| POST | `/pothole` | PotholeCalculator | Validate survey, calculate, store detection |
| GET | `/pothole` | PotholeReader | Return pothole records and presigned image URLs |
| POST | `/survey/start` | SurveyControl | Start a new route |
| POST | `/survey/stop` | SurveyControl | Stop current route |
| GET | `/survey/status` | SurveyControl | Read survey status |

See [`docs/API.md`](docs/API.md) for request/response examples.

## Calculation model

The backend currently uses a rectangular approximation:

- `volume_cm3 = length_cm × width_cm × depth_cm`
- `volume_m3 = volume_cm3 ÷ 1,000,000`
- `base_material_kg = volume_m3 × density_kg_per_m3`
- `wastage_kg = base_material_kg × wastage_percent / 100`
- `total_material_kg = base_material_kg + wastage_kg`
- `estimated_cost_inr = total_material_kg × cost_per_kg`

Current default assumptions in the submitted implementation: density 2,400 kg/m³, wastage 10%, and price ₹15/kg. These are demonstration assumptions and must be checked against the selected repair mix and local supplier rates before real-world use.

## Security

- Never commit AWS access keys, session tokens, account IDs, personal contact details, or private endpoint URLs.
- Keep the pothole image bucket private. The reader Lambda issues short-lived presigned URLs.
- Restrict API Gateway CORS to the actual website origin for deployment.
- Add authentication/authorization before exposing write endpoints publicly.
- Give each Lambda only the DynamoDB/S3 permissions it needs.
- Rotate any credentials that were ever committed publicly.

## Limitations to understand

- The Pi code in the report has zero-valued pixel-to-centimetre calibration constants. Until calibrated, length/width output will be zero and material estimates will be invalid.
- HC-SR04 measures distance to a reflecting surface; pothole depth requires a known normal-road reference distance and repeatable sensor mounting.
- The report code's ultrasonic polling loops do not include timeouts; the Pi may hang if an echo is not received. Add bounded timeouts before field deployment.
- DynamoDB `Scan` is acceptable for a small demonstration dataset, but a query/GSI is preferable at scale.
- `SurveyControl` uses a read-then-write route counter; concurrent START requests can race. Use conditional writes or transactions for production.
- The Pi source shown in the report posts detections but does not check the HTTP response status. Add retry/backoff and durable offline buffering for robust operation.
- GPS is described as future scope in the report and is not wired in the documented prototype.
- This is a prototype for preliminary inspection, not a certified road-engineering measurement instrument.

## Documentation

- [System workflow](docs/SYSTEM_WORKFLOW.md)
- [AWS deployment](docs/AWS_DEPLOYMENT.md)
- [API reference](docs/API.md)
- [Database design](docs/DATABASE.md)
- [Hardware and wiring](docs/HARDWARE.md)
- [Algorithms and calculations](docs/ALGORITHMS.md)
- [Testing checklist](docs/TESTING.md)
- [Implementation status](docs/IMPLEMENTATION_STATUS.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md)
- [Interview preparation](docs/INTERVIEW_GUIDE.md)

## Team and project report

The project report identifies the title as **“YOLO-Based Pothole Detection System for Road Safety and Maintenance”** (session 2026–2027), developed by a four-member team under faculty guidance at Priyadarshini College of Engineering, Nagpur. This public code repository intentionally excludes the full thesis document because it contains personal contact information and institutional signatures.

## Contributing

Issues and pull requests are welcome. Before submitting, run the syntax checks and ensure no credentials, personal data, trained model weights, or private datasets are included.

## License

This repository uses the MIT License as a suggested default. Confirm that all team members agree before publishing under an open-source licence.
