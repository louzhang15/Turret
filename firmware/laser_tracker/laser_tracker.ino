// Laser-dot tracker firmware: Arduino Nano, TMC2209 (standalone, 16 microsteps),
// MG90S tilt servo, hall sensor for pan home, and a swappable emitter tip in the muzzle:
//   LASER tip: Class 2 visible laser (target marking, no people)
//   IR tip:    940 nm LED at TV-remote power, 38 kHz shots for laser tag with TSOP38238 badges
// Only one tip fits the muzzle at a time. The tip's ID line (A0) says which one is in.
// Library: AccelStepper (Library Manager). Servo is built in.
//
// Serial 115200, one line per command from the laptop:
//   M <pan_deg> <tilt_deg> <emit 0|1>\n    absolute targets; emit = laser on (LASER tip) or fire one shot (IR tip)
//   H\n                                     re-home pan
//   T\n                                     report the fitted tip: "TIP LASER", "TIP IR" or "TIP NONE"
// Replies: "OK <pan> <tilt> <emitting> <tip>" every 10th command, "ERR ..." on bad input.
//
// LASER tip: the laser is ON only while ALL hold:
//   - a fresh M command asked for it (< 200 ms old)
//   - the beam points level or down (tilt <= LASER_MAX_TILT)
//   - it has been on for < 2 s in a row (then 0.5 s forced off)
//   - homing is done
// The hardware laser-arm switch cuts laser power independently.
//
// IR tip: one 16-bit shot (Sony-style timing on a 38 kHz carrier) per rising edge of emit,
// at most one every SHOT_GAP_MS, only when homed and the command is fresh.
// Tip ID: 100k pulldown on A0. LASER tip ties ID to the tip's +5 V, IR tip has 100k from +5 V,
// so A0 reads ~1023 / ~512 / ~0 (NONE, also when the arm switch is off).

#include <AccelStepper.h>
#include <Servo.h>

const uint8_t PIN_STEP = 2, PIN_DIR = 3, PIN_EN = 4;   // EN active LOW, 10k pullup on the board
const uint8_t PIN_HALL = 6;                            // SS441A/A1120 open collector, 10k pullup
const uint8_t PIN_EMIT = 11;                           // OC2A (Timer2) -> 100R -> 2N7000 gate, 100k pulldown
const uint8_t PIN_TIP_ID = A0;                         // 100k pulldown
const uint8_t PIN_TILT = 9;                            // via 1k series resistor

const float STEPS_PER_DEG = 200.0 * 16.0 * 4.0 / 360.0; // 1.8 deg motor, 16 usteps, 60:15 gears
const float PAN_LIMIT = 170.0;                          // cable wrap limit, degrees
const float TILT_MIN = -30.0, TILT_MAX = 45.0;           // -30: the long barrel shroud clears the base
const float LASER_MAX_TILT = 0.0;                       // never above level
const int   TILT_CENTER_US = 1500, TILT_US_PER_DEG = 10; // calibrate; flip sign if reversed
const int   TILT_SIGN = 1;
const unsigned long CMD_TIMEOUT_MS = 200, LASER_MAX_ON_MS = 2000, LASER_COOL_MS = 500;
const unsigned long HOLD_TIMEOUT_MS = 1000;
const unsigned long SHOT_GAP_MS = 400;
const uint8_t TURRET_ID = 0x5A;                         // badges accept id + ~id

enum Tip : uint8_t { TIP_NONE, TIP_LASER, TIP_IR };
Tip tip = TIP_NONE, tipSeen = TIP_NONE;
uint8_t tipCount = 0;
unsigned long tipCheckAt = 0, lastShot = 0;
bool emitWanted = false, emitPrev = false;
void carrier(bool on);
const char *tipName(Tip t) { return t == TIP_LASER ? "LASER" : t == TIP_IR ? "IR" : "NONE"; }

AccelStepper pan(AccelStepper::DRIVER, PIN_STEP, PIN_DIR);
Servo tilt;

bool homed = false;
bool laserOn = false;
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
  carrier(false);
  digitalWrite(PIN_EMIT, on ? HIGH : LOW);
}

// ---- 38 kHz carrier on OC2A (D11): Timer2 CTC, toggle on match, 16 MHz / (2 * 210) = 38.1 kHz
void carrierSetup() {
  TCCR2A = _BV(WGM21);
  TCCR2B = _BV(CS20);
  OCR2A = 209;
}
void carrier(bool on) {
  if (on) TCCR2A |= _BV(COM2A0);
  else { TCCR2A &= ~_BV(COM2A0); digitalWrite(PIN_EMIT, LOW); }
}
void mark(unsigned int us) { carrier(true); delayMicroseconds(us); carrier(false); }

// One shot: 2.4 ms header, then 16 bits LSB first (1 = 1.2 ms mark, 0 = 0.6 ms mark), 0.6 ms gaps. ~32 ms.
void irShot() {
  uint16_t code = TURRET_ID | ((uint16_t)(uint8_t)~TURRET_ID << 8);
  mark(2400);
  for (uint8_t i = 0; i < 16; i++) {
    delayMicroseconds(600);
    mark((code >> i) & 1 ? 1200 : 600);
  }
  lastShot = millis();
}

Tip readTip() {
  int v = analogRead(PIN_TIP_ID);
  if (v > 800) return TIP_LASER;
  if (v > 300 && v < 700) return TIP_IR;
  return TIP_NONE;
}

void updateTip(unsigned long now) {
  if (now < tipCheckAt) return;
  tipCheckAt = now + 50;
  Tip t = readTip();
  if (t == tipSeen) { if (tipCount < 3) tipCount++; }
  else { tipSeen = t; tipCount = 0; }
  if (tipCount == 3 && tipSeen != tip) {        // stable for 150 ms: switch modes with the emitter off
    laser(false);
    tip = tipSeen;
    emitWanted = emitPrev = false;
    Serial.print(F("TIP ")); Serial.println(tipName(tip));
  }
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
  if (s[0] == 'T') { Serial.print(F("TIP ")); Serial.println(tipName(tip)); return; }
  if (s[0] != 'M') { Serial.println(F("ERR unknown")); return; }
  char *p = s + 1;
  float panDeg = strtod(p, &p);
  float tiltDeg = strtod(p, &p);
  long las = strtol(p, &p, 10);
  if (!homed) { Serial.println(F("ERR not homed")); return; }
  panDeg = constrain(panDeg, -PAN_LIMIT, PAN_LIMIT);
  pan.moveTo((long)(panDeg * STEPS_PER_DEG));
  setTilt(tiltDeg);
  emitWanted = (las == 1);
  lastCmd = millis();
  if (++cmdCount % 10 == 0) {
    Serial.print(F("OK ")); Serial.print(pan.currentPosition() / STEPS_PER_DEG, 2);
    Serial.print(' '); Serial.print(tiltNow, 1); Serial.print(' '); Serial.print(laserOn);
    Serial.print(' '); Serial.println(tipName(tip));
  }
}

void setup() {
  pinMode(PIN_EMIT, OUTPUT);
  digitalWrite(PIN_EMIT, LOW);
  carrierSetup();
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
  updateTip(now);
  if (tip == TIP_LASER) {
    bool want = homed && emitWanted && fresh && cooled && tiltNow <= LASER_MAX_TILT;
    if (laserOn && (now - laserSince) >= LASER_MAX_ON_MS) want = false;
    if (want != laserOn) laser(want);
  } else {
    if (laserOn) laser(false);
    bool edge = emitWanted && !emitPrev;
    if (tip == TIP_IR && edge && homed && fresh && (now - lastShot) >= SHOT_GAP_MS) irShot();
  }
  emitPrev = emitWanted;
  if ((now - lastCmd) > HOLD_TIMEOUT_MS) pan.moveTo(pan.currentPosition());  // laptop gone: stop
  pan.run();
}
