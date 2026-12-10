/*
  ============================================================================
   NAFSAN MARS R1  -  6-wheel rocker-bogie Mars rover, Bluetooth controlled
  ============================================================================
   Hardware : Arduino Uno
              L298N motor driver: 3 TT motors in parallel on each side
                 (OUT1/OUT2 = the 3 LEFT motors, OUT3/OUT4 = the 3 RIGHT motors)
              4 x MG90S (or SG90) steering servos on the corner wheels
              2 x SG90 on the camera mast (PAN = turn the head, TILT = look up/down)
              HC-SR04 ultrasonic "eyes" in the mast head
              HC-05 / HC-06 Bluetooth on the hardware serial port (D0/D1)
              optional: passive buzzer, 2 white LEDs (headlights)
              2 x 18650 (7.4 V): L298N + Uno VIN;  5 V 3 A buck converter: all 6 servos
   Phone app: NafsanMars_Controller.aia (MIT App Inventor) - or any
              "Bluetooth RC car" / terminal app that sends the characters below.

   Commands (single characters, 9600 baud):
     F forward      B back        S stop
     G forward + curve left       I forward + curve right
     H back + curve left          J back + curve right
     L turn left on the spot      R turn right on the spot
     0..9 speed (slow..fast)      q fastest
     P / O  mast: look left / right     U / u  mast: look up / down
     N      mast: look straight ahead   K      look around (panorama)
     C  calibrate: every servo to its centre (fit the horns in this pose)
     W / w  headlights on / off         V / v  horn on / off
     A  auto explore (drives on its own, scans with the mast, avoids obstacles)
     M  manual mode                     D  stop everything
     #  "smart app" hello: turns on the connection-lost failsafe and the
        distance telemetry "D<cm>" (the NAFSAN MARS app sends it)

   UPLOADING: the HC-05 is on D0/D1, the same pins as USB. Unplug the HC-05
   (or just its TXD wire) while uploading, then plug it back in.
  ============================================================================
*/
#include <Servo.h>

// ---------------- pins ----------------
// (chosen so that no two jumper wires cross in Images/mars_wiring_diagram.png)
//  D0/D1 HC-05   D2 free   D3 buzzer   D4 headlights
//  D5..D10 L298N (ENB IN4.. see below)  D11/D12 HC-SR04   D13 on-board LED
//  A0..A5: the 6 servos, all on one little servo power board
const uint8_t BUZZER = 3;
const uint8_t HEADLIGHTS = 4;
const uint8_t ENB = 5;      // PWM  RIGHT motors   (5 and 6: the only PWM pins free with Servo + tone)
const uint8_t ENA = 6;      // PWM  LEFT motors
const uint8_t IN4 = 7;      // L298N IN3 / IN4: RIGHT motors
const uint8_t IN3 = 8;
const uint8_t IN2 = 9;      // L298N IN1 / IN2: LEFT motors
const uint8_t IN1 = 10;
const uint8_t TRIG = 11;
const uint8_t ECHO = 12;
const uint8_t STATUS_LED = 13;
// steering servos: FL, FR, RL, RR
const uint8_t STEER_PIN[4] = {A0, A1, A2, A3};
const uint8_t PAN_PIN = A4;
const uint8_t TILT_PIN = A5;

// ---------------- calibration ----------------
// Fine trim in degrees, after the horns are fitted in calibrate pose 'C' (see README).
int8_t STEER_TRIM[4] = {0, 0, 0, 0};
int8_t PAN_TRIM = 0, TILT_TRIM = 0;
// If a wheel steers the wrong way when you send G (front wheels must point LEFT),
// flip its -1 to +1. Same for the mast: P must turn the head LEFT, U must look UP.
const int8_t STEER_DIR[4] = {-1, -1, -1, -1};
const int8_t PAN_DIR = 1, TILT_DIR = -1;
// If a side drives backwards when you send F, flip it here (no rewiring needed).
const bool INVERT_LEFT = false;
const bool INVERT_RIGHT = false;

// ---------------- geometry (matches the 3D model) ----------------
const float WHEEL_X = 95.0;      // corner wheels are 95 mm in front of / behind the middle wheels
const float HALF_TRACK = 100.0;  // wheel centre plane -> middle of the rover
const float CURVE_R = 420.0;     // turning radius of G / I / H / J (mm, to the rover's centre)
const float STEER_MAX = 45.0;    // tested collision-free range (CAD/check_fit.py)
const float PAN_MIN = -80, PAN_MAX = 80, TILT_MIN = -30, TILT_MAX = 35;

// ---------------- tuning ----------------
const uint16_t TICK_MS = 20;         // 50 Hz control loop
const float STEER_RATE = 5.0;        // fastest steering movement, degrees per tick
const float MAST_RATE = 3.0;         // mast, degrees per tick (smooth camera moves)
const int RAMP = 18;                 // motor PWM change per tick (soft start: easy on the L298N)
const uint16_t FAILSAFE_MS = 700;
const uint8_t STOP_CM = 15;          // manual mode: refuses to drive forward into walls
const uint8_t AVOID_CM = 30;         // auto mode: obstacle closer than this -> stop and scan

// ---------------- state ----------------
Servo steer[4], pan, tilt;
float steerCur[4] = {0, 0, 0, 0}, steerTgt[4] = {0, 0, 0, 0};
float panCur = 0, panTgt = 0, tiltCur = 0, tiltTgt = 0;
int pwmCur[2] = {0, 0}, pwmTgt[2] = {0, 0};   // left, right (-255..255)
int speedPwm = 190;
char driveCmd = 'S';
bool smartApp = false, hornOn = false;
unsigned long lastRx = 0, lastTick = 0, lastTelemetry = 0, lastSonar = 0;
int distanceCm = 999;

enum Mode { MANUAL, EXPLORE, PANORAMA };
Mode mode = MANUAL;
uint8_t astep = 0;
unsigned long auntil = 0;
int scanLeft = 0, scanRight = 0;

// ---------------- helpers ----------------
float clampf(float v, float lo, float hi) { return v < lo ? lo : (v > hi ? hi : v); }
float approach(float cur, float tgt, float rate) { return cur + clampf(tgt - cur, -rate, rate); }

void beep(int f, int ms) { tone(BUZZER, f, ms); }

void writeServos() {
  for (uint8_t i = 0; i < 4; i++)
    steer[i].write(constrain((int)(90 + STEER_DIR[i] * steerCur[i] + STEER_TRIM[i] + 0.5), 0, 180));
  pan.write(constrain((int)(90 + PAN_DIR * panCur + PAN_TRIM + 0.5), 0, 180));
  tilt.write(constrain((int)(90 + TILT_DIR * tiltCur + TILT_TRIM + 0.5), 0, 180));
}

void sideOut(uint8_t en, uint8_t a, uint8_t b, int pwm, bool inv) {
  if (inv) pwm = -pwm;
  digitalWrite(a, pwm > 0);
  digitalWrite(b, pwm < 0);
  analogWrite(en, abs(pwm));
}

bool steerReady() {
  for (uint8_t i = 0; i < 4; i++)
    if (fabs(steerCur[i] - steerTgt[i]) > 2.0) return false;
  return true;
}

// Point the 4 corner wheels for a curve around a centre on the left (r > 0) or right (r < 0)
// of the rover, r = 0 means straight. Sets the motor speeds of the two sides to match.
void setCurve(float r, int dir) {      // dir: +1 forward, -1 back
  const float X[4] = {WHEEL_X, WHEEL_X, -WHEEL_X, -WHEEL_X};
  const float Y[4] = {HALF_TRACK, -HALF_TRACK, HALF_TRACK, -HALF_TRACK};
  float kL = 1, kR = 1;
  for (uint8_t i = 0; i < 4; i++) {
    float a = 0;
    if (r != 0) a = degrees(atan(X[i] / (r - Y[i])));
    steerTgt[i] = clampf(a, -STEER_MAX, STEER_MAX);
  }
  if (r != 0) {                           // outer side runs faster than the inner side
    float rl = fabs(r - HALF_TRACK), rr = fabs(r + HALF_TRACK), rm = max(rl, rr);
    kL = rl / rm;
    kR = rr / rm;
  }
  pwmTgt[0] = dir * speedPwm * kL;
  pwmTgt[1] = dir * speedPwm * kR;
}

void setSpin(int dir) {                  // dir: +1 = turn left (anticlockwise seen from above)
  const float a = degrees(atan(WHEEL_X / HALF_TRACK));   // 43.5 deg: wheels on a circle
  steerTgt[0] = -a; steerTgt[1] = a; steerTgt[2] = a; steerTgt[3] = -a;
  int s = speedPwm * 0.85;
  pwmTgt[0] = -dir * s;
  pwmTgt[1] = dir * s;
}

void stopMotors() { pwmTgt[0] = pwmTgt[1] = 0; }

void driveCommand(char c) {
  driveCmd = c;
  switch (c) {
    case 'F': setCurve(0, 1); break;
    case 'B': setCurve(0, -1); break;
    case 'G': setCurve(CURVE_R, 1); break;
    case 'I': setCurve(-CURVE_R, 1); break;
    case 'H': setCurve(CURVE_R, -1); break;
    case 'J': setCurve(-CURVE_R, -1); break;
    case 'L': setSpin(1); break;
    case 'R': setSpin(-1); break;
    default: driveCmd = 'S'; stopMotors(); break;
  }
}

int readDistance() {
  digitalWrite(TRIG, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG, LOW);
  unsigned long us = pulseIn(ECHO, HIGH, 25000UL);
  return us == 0 ? 999 : (int)(us / 58);
}

void setMode(Mode m) {
  mode = m;
  astep = 0;
  driveCommand('S');
  panTgt = 0; tiltTgt = 0;
  if (m != MANUAL) beep(1800, 80);
}

// ---------------- commands ----------------
void handle(char c) {
  if (c >= '0' && c <= '9') { speedPwm = map(c - '0', 0, 9, 110, 245); if (mode == MANUAL) driveCommand(driveCmd); return; }
  switch (c) {
    case 'q': speedPwm = 255; if (mode == MANUAL) driveCommand(driveCmd); return;
    case 'P': panTgt = clampf(panTgt + 15, PAN_MIN, PAN_MAX); return;
    case 'O': panTgt = clampf(panTgt - 15, PAN_MIN, PAN_MAX); return;
    case 'U': tiltTgt = clampf(tiltTgt + 10, TILT_MIN, TILT_MAX); return;
    case 'u': tiltTgt = clampf(tiltTgt - 10, TILT_MIN, TILT_MAX); return;
    case 'N': panTgt = 0; tiltTgt = 0; return;
    case 'K': setMode(PANORAMA); return;
    case 'C':
      setMode(MANUAL);
      for (uint8_t i = 0; i < 4; i++) steerTgt[i] = steerCur[i] = 0;
      panTgt = panCur = tiltTgt = tiltCur = 0;
      writeServos();
      beep(2400, 120);
      return;
    case 'W': digitalWrite(HEADLIGHTS, HIGH); return;
    case 'w': digitalWrite(HEADLIGHTS, LOW); return;
    case 'V': hornOn = true; tone(BUZZER, 880); return;
    case 'v': hornOn = false; noTone(BUZZER); return;
    case 'A': setMode(EXPLORE); return;
    case 'M': setMode(MANUAL); return;
    case 'D': setMode(MANUAL); digitalWrite(HEADLIGHTS, LOW); noTone(BUZZER); hornOn = false; return;
    case '#': smartApp = true; beep(2600, 60); return;
    case 'F': case 'B': case 'S': case 'G': case 'I': case 'H': case 'J': case 'L': case 'R':
      if (mode != MANUAL) setMode(MANUAL);
      driveCommand(c);
      return;
  }
}

// ---------------- auto explore ----------------
// 0 cruise forward, mast sweeping   1 stopped, look left   2 look right   3 decide
// 4 turning on the spot             5 backing off
void explore(unsigned long now) {
  switch (astep) {
    case 0:
      if (driveCmd != 'F') driveCommand('F');
      panTgt = 20.0 * sin(now / 900.0);                // look around while driving
      tiltTgt = -8;
      if (distanceCm < AVOID_CM) {
        driveCommand('S');
        beep(1500, 90);
        panTgt = 60; tiltTgt = 0;
        astep = 1; auntil = now + 700;
      }
      break;
    case 1:
      if (now > auntil) { scanLeft = distanceCm; panTgt = -60; astep = 2; auntil = now + 1100; }
      break;
    case 2:
      if (now > auntil) { scanRight = distanceCm; panTgt = 0; astep = 3; }
      break;
    case 3:
      if (scanLeft < AVOID_CM && scanRight < AVOID_CM) {
        driveCommand('B'); astep = 5; auntil = now + 1200;
      } else {
        driveCommand(scanLeft >= scanRight ? 'L' : 'R');
        astep = 4; auntil = now + 1500;
      }
      break;
    case 4:
      if (now > auntil) { driveCommand('S'); astep = 0; }
      break;
    case 5:
      if (now > auntil) { driveCommand('L'); astep = 4; auntil = now + 1500; }
      break;
  }
}

void panorama(unsigned long now) {
  // a slow look around, like the real rover taking a panorama
  static const int8_t P[] = {70, 70, 35, 0, -35, -70, -70, 0};
  static const int8_t T[] = {10, -15, -15, 15, -15, -15, 10, 0};
  if (now > auntil) {
    if (astep >= sizeof(P)) { setMode(MANUAL); return; }
    panTgt = P[astep]; tiltTgt = T[astep];
    astep++;
    auntil = now + 900;
  }
}

// ---------------- setup / loop ----------------
void setup() {
  pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT); pinMode(IN3, OUTPUT); pinMode(IN4, OUTPUT);
  pinMode(ENA, OUTPUT); pinMode(ENB, OUTPUT);
  pinMode(TRIG, OUTPUT); pinMode(ECHO, INPUT);
  pinMode(BUZZER, OUTPUT); pinMode(HEADLIGHTS, OUTPUT); pinMode(STATUS_LED, OUTPUT);
  sideOut(ENA, IN1, IN2, 0, false);
  sideOut(ENB, IN3, IN4, 0, false);
  Serial.begin(9600);
  for (uint8_t i = 0; i < 4; i++) steer[i].attach(STEER_PIN[i]);
  pan.attach(PAN_PIN);
  tilt.attach(TILT_PIN);
  writeServos();
  beep(1200, 80); delay(110); beep(1800, 80); delay(110); beep(2600, 120);
}

void loop() {
  unsigned long now = millis();
  while (Serial.available()) {
    char c = Serial.read();
    lastRx = now;
    if (c != '\r' && c != '\n' && c != ' ') handle(c);
  }
  if (smartApp && mode == MANUAL && driveCmd != 'S' && now - lastRx > FAILSAFE_MS) driveCommand('S');

  if (now - lastSonar >= 60) {             // the sonar looks where the mast looks
    lastSonar = now;
    distanceCm = readDistance();
  }
  if (now - lastTick < TICK_MS) return;
  lastTick = now;

  if (mode == EXPLORE) explore(now);
  else if (mode == PANORAMA) panorama(now);

  // safety: do not drive forward into something right in front of the eyes
  bool fwd = (driveCmd == 'F' || driveCmd == 'G' || driveCmd == 'I');
  if (mode == MANUAL && fwd && fabs(panCur) < 25 && distanceCm < STOP_CM) {
    driveCommand('S');
    beep(1000, 150);
  }

  // smooth servo moves
  for (uint8_t i = 0; i < 4; i++) steerCur[i] = approach(steerCur[i], steerTgt[i], STEER_RATE);
  panCur = approach(panCur, panTgt, MAST_RATE);
  tiltCur = approach(tiltCur, tiltTgt, MAST_RATE);
  writeServos();

  // motors only run once the wheels point the right way (important when going into a spin)
  bool ready = steerReady();
  for (uint8_t s = 0; s < 2; s++) {
    int tgt = ready ? pwmTgt[s] : 0;
    pwmCur[s] += constrain(tgt - pwmCur[s], -RAMP, RAMP);
  }
  sideOut(ENA, IN1, IN2, pwmCur[0], INVERT_LEFT);
  sideOut(ENB, IN3, IN4, pwmCur[1], INVERT_RIGHT);
  digitalWrite(STATUS_LED, (pwmCur[0] || pwmCur[1]) ? HIGH : (now / 500) % 2);

  if (smartApp && now - lastTelemetry > 400) {
    lastTelemetry = now;
    Serial.print('D'); Serial.println(distanceCm);
  }
}
