# Algorithms, formulas and calibration

## YOLO detection
The Pi loads `pothole_best.pt` with Ultralytics YOLO, captures frames with OpenCV, and evaluates detections using a confidence threshold of 0.60. Detections below threshold are ignored.

## Dimension estimation
The report code estimates:
- `length_cm = bounding_box_pixel_length × CM_PER_PX_LENGTH`
- `width_cm = bounding_box_pixel_width × CM_PER_PX_WIDTH`

The constants in the report are intentionally zero placeholders. Calibrate with a known-size target at the same camera height, tilt and working distance as the actual rover. Perspective distortion means one global scale may not work across the full image. The bounding-box axis alignment may also overestimate irregular pothole geometry.

## Ultrasonic distance
HC-SR04 uses a trigger pulse and measures echo round-trip time:
`distance = speed_of_sound × echo_time / 2`.
The Pi source uses 343 m/s, applies a 40 mm bench offset, takes three valid samples and uses the median. Its current loops lack timeout bounds and must be hardened before outdoor operation.

## Severity thresholds in the report code
| Severity | Rule |
|---|---|
| Critical | depth ≥ 10 cm OR longest dimension ≥ 50 cm |
| High | depth ≥ 5 cm OR longest dimension ≥ 35 cm |
| Medium | depth ≥ 2 cm OR longest dimension ≥ 20 cm |
| Low | otherwise |

The OR conditions mean a pothole can be elevated by either depth or its longest dimension. Thresholds are project-specific heuristics, not a road-authority standard.

## Material and cost
The backend approximates the hole as a rectangular prism:
`V = L × W × D`
`V(m³) = V(cm³) / 1,000,000`
`Mbase = V(m³) × density`
`Mwaste = Mbase × wastage% / 100`
`Mfinal = Mbase + Mwaste`
`Cost = Mfinal × price_per_kg`

Default example assumptions are 2,400 kg/m³, 10% wastage, and ₹15/kg. Real repair quantities depend on compaction, mix design, voids, tack coat, base preparation and local pricing. Treat outputs as preliminary estimates.
