# PotholeSense - Raspberry Pi 5 detection and cloud upload program
import time
import os
import uuid
import cv2
import requests
import RPi.GPIO as GPIO
from ultralytics import YOLO
API_BASE = os.environ.get("POTHOLESENSE_API_BASE", "https://YOUR_API_ID.execute-api.ap-south-1.amazonaws.com")
CONF_THRESHOLD = 0.60
S3_BUCKET = os.environ.get("S3_BUCKET", "YOUR_PRIVATE_S3_BUCKET")
# HC-SR04 ultrasonic sensor on Raspberry Pi GPIO (BCM numbering)
ULTRASONIC_TRIG_PIN = 5
ULTRASONIC_ECHO_PIN = 6
ULTRASONIC_OFFSET_MM = 40.0     # bench calibration offset
ULTRASONIC_SAMPLES = 3
ULTRASONIC_RETRY_DELAY = 0.06
ULTRASONIC_MAX_MM = 4000.0
# Bench-calibrated pixel-to-cm mapping constants (from camera calibration record)
CM_PER_PX_LENGTH = 0.0   # fill from calibration record
CM_PER_PX_WIDTH  = 0.0   # fill from calibration record
GPIO.setmode(GPIO.BCM)
GPIO.setup(ULTRASONIC_TRIG_PIN, GPIO.OUT)
GPIO.setup(ULTRASONIC_ECHO_PIN, GPIO.IN)
model = YOLO("pothole_best.pt")
cap = cv2.VideoCapture(0)
def ultrasonic_read_once():
    GPIO.output(ULTRASONIC_TRIG_PIN, False)
    time.sleep(ULTRASONIC_RETRY_DELAY)
    GPIO.output(ULTRASONIC_TRIG_PIN, True)
    time.sleep(0.00001)
    GPIO.output(ULTRASONIC_TRIG_PIN, False)
    t_start = time.time()
    while GPIO.input(ULTRASONIC_ECHO_PIN) == 0:
        t_start = time.time()
    t_end = time.time()
    while GPIO.input(ULTRASONIC_ECHO_PIN) == 1:
        t_end = time.time()
    raw_mm = (t_end - t_start) * 343.0 / 2.0 * 1000.0
    if raw_mm <= 0.0 or raw_mm >= ULTRASONIC_MAX_MM:
        return 9999.0
    return max(0.0, raw_mm - ULTRASONIC_OFFSET_MM)
def ultrasonic_read_cm():
    samples = []
    for _ in range(ULTRASONIC_SAMPLES):
        d = ultrasonic_read_once()
        if 0.0 < d < 9999.0:
            samples.append(d)
        time.sleep(ULTRASONIC_RETRY_DELAY)
    if not samples:
        return 0.0
    samples.sort()
    return round(samples[len(samples) // 2] / 10.0, 1)
def compute_severity(length_cm, width_cm, depth_cm):
    longest = max(length_cm, width_cm)
    if depth_cm >= 10 or longest >= 50:
        return "Critical"
    if depth_cm >= 5 or longest >= 35:
        return "High"
    if depth_cm >= 2 or longest >= 20:
        return "Medium"
    return "Low"
def estimate_dimensions_cm(box):
    x1, y1, x2, y2 = box.xyxy[0].tolist()
    length_cm = round((x2 - x1) * CM_PER_PX_LENGTH, 1)
    width_cm = round((y2 - y1) * CM_PER_PX_WIDTH, 1)
    return length_cm, width_cm
def upload_image(frame, pothole_id):
    # Store the detection image in the private S3 bucket and return its key.
    import boto3
    key = f"potholes/{pothole_id}.jpg"
    ok, buf = cv2.imencode(".jpg", frame)
    if ok:
        boto3.client("s3").put_object(
            Bucket=S3_BUCKET, Key=key,
            Body=buf.tobytes(), ContentType="image/jpeg")
    return key
while True:
    ret, frame = cap.read()
    if not ret:
        break
    results = model(frame, conf=CONF_THRESHOLD)
    for result in results:
        for box in result.boxes:
            conf = float(box.conf[0])
            if conf < CONF_THRESHOLD:
                continue
            pothole_id = f"P-{uuid.uuid4().hex[:6].upper()}"
            length_cm, width_cm = estimate_dimensions_cm(box)
            depth_cm = ultrasonic_read_cm()
            severity = compute_severity(length_cm, width_cm, depth_cm)
            image_key = upload_image(frame, pothole_id)
            payload = {
                "pothole_id": pothole_id,
                "length_cm": length_cm,
                "width_cm": width_cm,
                "depth_cm": depth_cm,
                "yolo_confidence": round(conf, 3),
                "severity": severity,
                "image_key": image_key,
            }
            try:
                requests.post(API_BASE + "/pothole",
                              json=payload, timeout=10)
            except Exception as e:
                print("Upload failed:", e)
    time.sleep(0.2)
cap.release()
GPIO.cleanup()
