# Hardware, wiring and electrical safety

The supplied project report describes this hardware set:

- Raspberry Pi 5 and USB camera
- HC-SR04 ultrasonic sensor
- ESP8266 NodeMCU
- L298N dual H-bridge motor driver
- Four DC gear motors (left pair and right pair)
- 12 V motor battery
- regulated 5 V supply for logic boards/sensor
- common ground across subsystems

## Connection schedule from report Annexure D

| Source | Pin | Destination | Pin |
|---|---|---|---|
| Pi 5 | GPIO5 (BCM) | HC-SR04 | TRIG |
| HC-SR04 | ECHO | Voltage divider / level shifter | Pi GPIO6 (BCM) |
| Pi 5 | USB | USB camera | USB |
| ESP8266 | D1 | L298N | IN1 |
| ESP8266 | D2 | L298N | IN2 |
| ESP8266 | D5 | L298N | IN3 |
| ESP8266 | D6 | L298N | IN4 |
| L298N | OUT1/OUT2 | Left motor group | motor terminals |
| L298N | OUT3/OUT4 | Right motor group | motor terminals |
| 12 V battery + | — | L298N | motor supply input |
| All subsystem grounds | — | Common ground | GND |

ENA/ENB jumpers are shown fitted for full-speed operation. If PWM speed control is required, remove jumpers and connect enable pins to suitable PWM outputs.

## Critical electrical safety
- HC-SR04 ECHO is 5 V logic. Raspberry Pi GPIO is 3.3 V only. Use a correctly calculated resistor divider or level shifter. Never connect ECHO directly to Pi GPIO.
- All grounds must share a common reference for the signal connections.
- Do not power DC motors from Raspberry Pi 5 V/GPIO pins.
- Verify the L298N board's motor supply and logic supply requirements.
- Check the polarity and current rating of the battery and buck converter.
- Disconnect power before rewiring.
- Confirm the motor orientation physically; if a wheel spins backwards, swap that motor's two output wires or adjust the firmware logic.

## Ultrasonic depth principle
The sensor measures distance to a reflecting surface, not depth directly. For a downward-facing sensor with a fixed mounting height:
`pothole_depth = distance_to_pothole_bottom - distance_to_normal_road_surface`
(or the equivalent sign convention based on the sensor/reference setup). The exact reference must be calibrated and validated on a known-depth test object.

## Rover control
The ESP8266 creates a Wi-Fi access point. A phone connects to it and opens `http://192.168.4.1`. The commands are `F` forward, `B` reverse, `L` left, `R` right and `S` stop. The ESP8266 handles motors only; it does not run YOLO or send cloud data.
