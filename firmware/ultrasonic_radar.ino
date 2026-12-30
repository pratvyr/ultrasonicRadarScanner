// Ultrasonic radar scanner firmware: SG90 servo + HC-SR04 on an Arduino Uno/Nano.
//
// Wiring: servo signal -> D9, HC-SR04 trig -> D7, echo -> D8, both on 5V/GND.
// Output over Serial at 9600 baud, one line per ping:  angle,distance_cm
// distance_cm is -1 when no echo comes back within the timeout.
//
// NOTE: written from the datasheets, NOT hardware-validated yet. Servo
// settling time and the echo timeout are the first things to tune on a
// real bench (cheap SG90s jitter if you ping before they stop moving).

#include <Servo.h>

const int SERVO_PIN = 9;
const int TRIG_PIN = 7;
const int ECHO_PIN = 8;
const int STEP_DEG = 3;
const int SETTLE_MS = 60;          // let the servo actually arrive
const unsigned long ECHO_TIMEOUT_US = 30000UL;  // ~5 m round trip, generous

Servo servo;

float pingCm() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);
  unsigned long us = pulseIn(ECHO_PIN, HIGH, ECHO_TIMEOUT_US);
  if (us == 0) return -1.0;        // no echo
  return us * 0.0343 / 2.0;        // speed of sound, round trip
}

void setup() {
  Serial.begin(9600);
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  servo.attach(SERVO_PIN);
  Serial.println("# ultrasonic-radar-scanner ready");
}

void loop() {
  for (int angle = 0; angle <= 180; angle += STEP_DEG) {
    servo.write(angle);
    delay(SETTLE_MS);
    Serial.print(angle);
    Serial.print(',');
    Serial.println(pingCm(), 1);
  }
  for (int angle = 180; angle >= 0; angle -= STEP_DEG) {
    servo.write(angle);
    delay(SETTLE_MS);
    Serial.print(angle);
    Serial.print(',');
    Serial.println(pingCm(), 1);
  }
}
