# Testing and verification checklist

## Lambda/API functional tests
- [ ] GET `/survey/status` when table is seeded as IDLE.
- [ ] POST `/survey/start`; verify Route-1 and ACTIVE.
- [ ] POST `/pothole` while ACTIVE; verify saved record and active route.
- [ ] POST `/survey/stop`; verify IDLE and `last_completed_route`.
- [ ] POST `/pothole` while IDLE; expect HTTP 409 and no record.
- [ ] GET `/pothole`; verify JSON conversion and newest-first order.
- [ ] Upload a test image to private S3 and verify a presigned URL can read it until expiry.
- [ ] Test missing image key and missing S3 object cases.

## Hardware tests
- [ ] Verify Pi camera can capture frames.
- [ ] Verify YOLO model file exists and inference works.
- [ ] Calibrate length/width scale constants using a known-size object.
- [ ] Verify HC-SR04 ECHO is level-shifted to 3.3 V.
- [ ] Measure known distances and establish normal-road reference for depth.
- [ ] Test ultrasonic timeout behaviour before use.
- [ ] Test each rover movement direction with wheels lifted.
- [ ] Confirm emergency stop command stops all motors.

## Example calculation
For 12 cm × 8 cm × 2 cm:
- Volume = 192 cm³ = 0.000192 m³
- Base material = 0.000192 × 2400 = 0.4608 kg
- 10% wastage = 0.04608 kg
- Total = 0.50688 kg ≈ 0.51 kg
- Cost at ₹15/kg ≈ ₹7.60

This is a calculation example, not a measured road repair result.
