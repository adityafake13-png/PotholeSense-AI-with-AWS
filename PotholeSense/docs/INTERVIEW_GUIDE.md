# Interview preparation

## 60-second project explanation
“I worked on PotholeSense, a YOLO-based pothole detection and road-monitoring rover. The Raspberry Pi 5 runs the camera and YOLO inference, reads pothole depth from an HC-SR04 sensor, uploads images to private Amazon S3 and sends structured JSON to API Gateway. AWS Lambda checks whether a survey is active, assigns the official route from DynamoDB, calculates approximate pothole volume, repair material, wastage and cost, and stores records in DynamoDB. A second Lambda provides records with temporary S3 presigned image URLs, while a third manages survey START/STOP/STATUS. The dashboard presents route-wise information. An ESP8266 separately controls the rover motors through an L298N driver.”

## What I personally implemented
Be accurate about your own contribution. The AWS/API/dashboard work includes:
- Designing the API routes and Lambda integration.
- Implementing survey state and cloud-owned route numbering.
- Implementing the calculation and DynamoDB persistence path.
- Implementing record retrieval and private S3 presigned URLs.
- Connecting the browser dashboard to the API.
Do not claim to have trained YOLO or designed hardware if those were team members' tasks.

## Common interview questions

**Why use Lambda?** It runs event-driven code without managing servers and scales with API requests. Costs depend on invocations, duration and other AWS services.

**Why DynamoDB?** The records are structured key-value/document items and the prototype needs a managed NoSQL store with low operational overhead.

**Why S3 for images?** Object storage is appropriate for image files; DynamoDB stores metadata and the S3 object key rather than binary image payloads.

**Why presigned URLs?** They allow time-limited access to private objects without making the bucket public.

**Why route assignment in the cloud?** It creates one authoritative route state and prevents the edge device from selecting or spoofing route IDs.

**Why return 409 when survey is stopped?** The request conflicts with the current survey state, so the backend refuses to persist the detection.

**What is the limitation of Scan?** Scan reads the table rather than selecting only a key range; it becomes inefficient as the table grows. Add a GSI and query.

**What would you improve?** Add authentication, conditional writes/transactions for route numbering, input validation, idempotency, retry queues/offline buffering, scan pagination/query indexes, metrics/alarms, and robust sensor calibration.

**How is pothole depth measured?** The ultrasonic module measures distance to the surface. Depth is computed relative to a known normal-road reference, not directly from a single raw distance reading.

## Be ready to demonstrate
1. Show the architecture diagram.
2. Start a survey and show Route-1.
3. POST a test pothole and show the DynamoDB item.
4. Stop the survey and show that a further pothole POST is rejected.
5. Open a record image through its expiring presigned URL.
6. Explain the calculation assumptions and sensor calibration limitations.
