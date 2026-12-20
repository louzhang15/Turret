// Laser-dot tracker v1 firmware: Arduino Nano, TMC2209 (standalone, 16 microsteps),
// MG90S tilt servo, Class 2 laser through a 2N7000, hall sensor for pan home.
// Library: AccelStepper (Library Manager). Servo is built in.
//
// Serial 115200, one line per command from the laptop:
//   M <pan_deg> <tilt_deg> <laser 0|1>\n   absolute targets
//   H\n                                     re-home pan
// Replies: "OK <pan> <tilt> <laser>" every 10th command, "ERR ..." on bad input.
//
// Safety: the laser is ON only while ALL hold:
//   - a fresh M command asked for it (< 200 ms old)
//   - the beam points level or down (tilt <= LASER_MAX_TILT)
//   - it has been on for < 2 s in a row (then 0.5 s forced off)
//   - homing is done
// The hardware laser-arm switch cuts laser power independently.

#include <AccelStepper.h>
#include <Servo.h>

const uint8_t PIN_STEP = 2, PIN_DIR = 3, PIN_EN = 4;   // EN active LOW, 10k pullup on the board
const uint8_t PIN_HALL = 6;                            // SS441A/A1120 open collector, 10k pullup
const uint8_t PIN_LASER = 8;                           // 2N7000 gate, 100k pulldown
const uint8_t PIN_TILT = 9;                            // via 1k series resistor

const float STEPS_PER_DEG = 200.0 * 16.0 * 4.0 / 360.0; // 1.8 deg motor, 16 usteps, 60:15 gears
const float PAN_LIMIT = 170.0;                          // cable wrap limit, degrees
const float TILT_MIN = -30.0, TILT_MAX = 45.0;           // -30: the long barrel shroud clears the base
const float LASER_MAX_TILT = 0.0;                       // never above level
const int   TILT_CENTER_US = 1500, TILT_US_PER_DEG = 10; // calibrate; flip sign if reversed
const int   TILT_SIGN = 1;
const unsigned long CMD_TIMEOUT_MS = 200, LASER_MAX_ON_MS = 2000, LASER_COOL_MS = 500;
const unsigned long HOLD_TIMEOUT_MS = 1000;

AccelStepper pan(AccelStepper::DRIVER, PIN_STEP, PIN_DIR);
Servo tilt;

bool homed = false;
bool laserWanted = false, laserOn = false;
float tiltNow = 0;
unsigned long lastCmd = 0, laserSince = 0, laserOffSince = 0;
char buf[48];
uint8_t len = 0;
unsigned long cmdCount = 0;

void laser(bool on) {
  unsigned long now = millis();
  if (on && !laserOn) laserSince = now;
  if (!on && laserOn) laserOffSince = now;
  laserOn = on;
  digitalWrite(PIN_LASER, on ? HIGH : LOW);
}

void setTilt(float deg) {
  tiltNow = constrain(deg, TILT_MIN, TILT_MAX);
  tilt.writeMicroseconds(TILT_CENTER_US + TILT_SIGN * (int)(tiltNow * TILT_US_PER_DEG));
}

bool hallActive() { return digitalRead(PIN_HALL) == LOW; }

// Search +200 deg, then -400 deg, at low speed. Centre the head by hand before power-up.
bool homePan() {
  laser(false);
  homed = false;
  pan.setMaxSpeed(20 * STEPS_PER_DEG);
  pan.setAcceleration(100 * STEPS_PER_DEG);
  long spans[2] = {(long)(200 * STEPS_PER_DEG), (long)(-400 * STEPS_PER_DEG)};
  for (uint8_t i = 0; i < 2; i++) {
    pan.move(spans[i]);
    while (pan.distanceToGo() != 0) {
      if (hallActive()) {
        pan.setCurrentPosition(0);
        pan.moveTo(0);
        homed = true;
        break;
      }
      pan.run();
    }
    if (homed) break;
  }
  pan.setMaxSpeed(180 * STEPS_PER_DEG);       // 180 deg/s at the head
  pan.setAcceleration(1800 * STEPS_PER_DEG);
  return homed;
}

void handleLine(char *s) {
  if (s[0] == 'H') {
    Serial.println(homePan() ? F("HOMED") : F("ERR home not found"));
    return;
  }
  if (s[0] != 'M') { Serial.println(F("ERR unknown")); return; }
  char *p = s + 1;
  float panDeg = strtod(p, &p);
  float tiltDeg = strtod(p, &p);
  long las = strtol(p, &p, 10);
  if (!homed) { Serial.println(F("ERR not homed")); return; }
  panDeg = constrain(panDeg, -PAN_LIMIT, PAN_LIMIT);
  pan.moveTo((long)(panDeg * STEPS_PER_DEG));
  setTilt(tiltDeg);
  laserWanted = (las == 1);
  lastCmd = millis();
  if (++cmdCount % 10 == 0) {
    Serial.print(F("OK ")); Serial.print(pan.currentPosition() / STEPS_PER_DEG, 2);
    Serial.print(' '); Serial.print(tiltNow, 1); Serial.print(' '); Serial.println(laserOn);
  }
}

void setup() {
  pinMode(PIN_LASER, OUTPUT);
  digitalWrite(PIN_LASER, LOW);
  pinMode(PIN_HALL, INPUT_PULLUP);
  pan.setEnablePin(PIN_EN);
  pan.setPinsInverted(false, false, true);       // EN is active LOW
  pan.enableOutputs();
  tilt.attach(PIN_TILT);
  setTilt(0);
  Serial.begin(115200);
  Serial.println(homePan() ? F("HOMED") : F("ERR home not found"));
}

void loop() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\n' || c == '\r') {
      if (len) { buf[len] = 0; handleLine(buf); len = 0; }
    } else if (len < sizeof(buf) - 1) {
      buf[len++] = c;
    } else {
      len = 0;                                   // overlong line: drop it
    }
  }
  unsigned long now = millis();
  bool fresh = (now - lastCmd) < CMD_TIMEOUT_MS;
  bool cooled = laserOn || (now - laserOffSince) >= LASER_COOL_MS;
  bool want = homed && laserWanted && fresh && cooled && tiltNow <= LASER_MAX_TILT;
  if (laserOn && (now - laserSince) >= LASER_MAX_ON_MS) want = false;
  if (want != laserOn) laser(want);
  if ((now - lastCmd) > HOLD_TIMEOUT_MS) pan.moveTo(pan.currentPosition());  // laptop gone: stop
  pan.run();
}
