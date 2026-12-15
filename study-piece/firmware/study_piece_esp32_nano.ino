/*
 * HUMAN ON DISPLAY — Phase-0 A4 Study Piece Starter Firmware (Arduino C++)
 * Compatible with: ESP32 / Arduino Nano / Raspberry Pi Pico (Arduino-Pico core)
 * USB 5V Powered (for 1x micro servo + 1x 28BYJ-48 stepper; keep USB >= 500 mA)
 *
 * Wiring (Arduino Nano defaults; adjust pin numbers for ESP32):
 *   ULN2003 IN1..IN4 -> D2, D3, D4, D5
 *   Eye Pan Servo    -> D9
 *   Eye Tilt Servo   -> D10 (optional 2nd servo)
 */

#include <Arduino.h>
#include <Servo.h>

const int STEP_PINS[4] = {2, 3, 4, 5};
const int SERVO_PAN_PIN = 9;

const uint8_t HALF_STEP[8][4] = {
  {1,0,0,0}, {1,1,0,0}, {0,1,0,0}, {0,1,1,0},
  {0,0,1,0}, {0,0,1,1}, {0,0,0,1}, {1,0,0,1}
};

Servo panServo;
int stepIdx = 0;
float currentAngle = 90.0f;

void stepperRelease() {
  for (int i = 0; i < 4; i++) digitalWrite(STEP_PINS[i], LOW);
}

void stepperRunRpm(float rpm, unsigned long durationMs) {
  if (rpm <= 0.0f) {
    stepperRelease();
    delay(durationMs);
    return;
  }
  unsigned long delayUs = max(1000UL, (unsigned long)(1000000.0f / ((rpm / 60.0f) * 4096.0f)));
  unsigned long tEnd = millis() + durationMs;
  while ((long)(tEnd - millis()) > 0) {
    stepIdx = (stepIdx + 1) & 7;
    for (int i = 0; i < 4; i++) digitalWrite(STEP_PINS[i], HALF_STEP[stepIdx][i]);
    delayMicroseconds(delayUs);
  }
}

void easeEyeTo(float targetDeg, unsigned long durationMs, bool detachAfter = true) {
  targetDeg = constrain(targetDeg, 35.0f, 145.0f);
  if (!panServo.attached()) panServo.attach(SERVO_PAN_PIN);
  float start = currentAngle;
  int steps = max(10, (int)(durationMs / 20));
  for (int i = 1; i <= steps; i++) {
    float t = (float)i / steps;
    float s = 0.5f - 0.5f * cosf(PI * t);
    currentAngle = start + (targetDeg - start) * s;
    panServo.write((int)roundf(currentAngle));
    delay(20);
  }
  if (detachAfter) {
    delay(60);
    panServo.detach(); // Eliminates analog servo holding buzz
  }
}

void setup() {
  Serial.begin(115200);
  for (int i = 0; i < 4; i++) pinMode(STEP_PINS[i], OUTPUT);
  stepperRelease();
  easeEyeTo(90.0f, 400, true);
  Serial.println("HUMAN ON DISPLAY — Phase-0 Study Piece Ready");
}

void loop() {
  Serial.println("[STATE] CALM IDLE (5 RPM)");
  easeEyeTo(65.0f, 900);
  stepperRunRpm(5.0f, 3000);
  easeEyeTo(115.0f, 1100);
  stepperRunRpm(5.0f, 3000);

  Serial.println("[STATE] STARTLE FREEZE");
  stepperRelease();
  easeEyeTo(90.0f, 220);
  delay(2500);

  Serial.println("[STATE] TENSE (10 RPM)");
  const float targets[4] = {82, 98, 86, 94};
  for (int i = 0; i < 4; i++) {
    easeEyeTo(targets[i], 280);
    stepperRunRpm(10.0f, 1200);
  }

  Serial.println("[STATE] UNEVEN RECOVERY");
  stepperRelease();
  delay(800);
  stepperRunRpm(6.0f, 2000);
  stepperRelease();
  delay(1500);
}
