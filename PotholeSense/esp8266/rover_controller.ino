#include <ESP8266WiFi.h>
#include <ESP8266WebServer.h>
/* ---- Motor control pins (NodeMCU labels) ----
   D1/D2/D5/D6 are boot-safe general-purpose outputs on the NodeMCU.
   L298N ENA/ENB jumpers remain fitted (full speed). */
#define IN1 D1
#define IN2 D2
#define IN3 D5
#define IN4 D6
/* ---- Access-point credentials for the operator phone ---- */
const char* AP_SSID = "PotholeSense-Rover";
const char* AP_PASS = "CHANGE_THIS_PASSWORD";
ESP8266WebServer server(80);
void stopMotors() { digitalWrite(IN1, LOW);  digitalWrite(IN2, LOW);
                    digitalWrite(IN3, LOW);  digitalWrite(IN4, LOW); }
void forward()    { digitalWrite(IN1, HIGH); digitalWrite(IN2, LOW);
                    digitalWrite(IN3, HIGH); digitalWrite(IN4, LOW); }
void reverse()    { digitalWrite(IN1, LOW);  digitalWrite(IN2, HIGH);
                    digitalWrite(IN3, LOW);  digitalWrite(IN4, HIGH); }
void leftTurn()   { digitalWrite(IN1, LOW);  digitalWrite(IN2, HIGH);
                    digitalWrite(IN3, HIGH); digitalWrite(IN4, LOW); }
void rightTurn()  { digitalWrite(IN1, HIGH); digitalWrite(IN2, LOW);
                    digitalWrite(IN3, LOW);  digitalWrite(IN4, HIGH); }
const char* PAGE = R"RAW(
<html><head><meta name='viewport' content='width=device-width,initial-scale=1'>
<style>body{font-family:sans-serif;text-align:center;margin-top:40px}
button{width:90px;height:60px;margin:6px;font-size:18px}</style></head><body>
<h3>PotholeSense Rover Control</h3>
<div><button onclick="g('F')">&#9650;</button></div>
<div><button onclick="g('L')">&#9664;</button>
<button onclick="g('S')">&#9632;</button>
<button onclick="g('R')">&#9654;</button></div>
<div><button onclick="g('B')">&#9660;</button></div>
<script>function g(c){fetch('/?cmd='+c);}</script>
</body></html>
)RAW";
void handleRoot() {
  if (server.hasArg("cmd")) {
    String c = server.arg("cmd");
    if      (c == "F") forward();
    else if (c == "B") reverse();
    else if (c == "L") leftTurn();
    else if (c == "R") rightTurn();
    else               stopMotors();
  }
  server.send(200, "text/html", PAGE);
}
void setup() {
  pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT);
  pinMode(IN3, OUTPUT); pinMode(IN4, OUTPUT);
  stopMotors();
  WiFi.softAP(AP_SSID, AP_PASS);
  server.on("/", HTTP_GET, handleRoot);
  server.begin();
}
void loop() {
  server.handleClient();
}
