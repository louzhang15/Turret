// Marker game with a Class 2 laser dot (under 1 mW). For the printed target card only.
// The laser is on only while all of these hold:
//   - the game key is seated and homing has finished
//   - the head is level or pointing down
//   - the laptop confirmed one marker and no detected person within the last 200 ms
//   - the current shot is younger than LASER_ON_MS
// The gate pull-down resistor and the switch on the hand controller act without this code.
#include <Servo.h>
#include <avr/wdt.h>
#include "Game.h"

constexpr uint8_t STEP_PIN=2, DIR_PIN=3, ENABLE_PIN=4, HALL_PIN=6;
constexpr uint8_t BUTTON_PIN=8, SERVO_PIN=9, TOKEN_PIN=12;
constexpr int X_CENTER=512, Y_CENTER=512, DEAD=65;
constexpr int CENTER_US=1500, US_PER_DEG=10, TILT_SIGN=1;
constexpr int PAN_SIGN=1, MIN_TILT=-20, MAX_TILT=30;
constexpr long STEPS_REV=200L*16*4;
constexpr int HOME_SPAN=30L*STEPS_REV/360, LIMIT=145L*STEPS_REV/360;
// The sensor turns on before the magnet is centred. Calculated 13 to 16 degrees. Measure and adjust.
constexpr int HOME_OFFSET=14L*STEPS_REV/360;
static_assert(HOME_OFFSET>=0 && HOME_OFFSET<HOME_SPAN, "Check home offset");
static_assert(CENTER_US>=1450 && CENTER_US<=1550 && US_PER_DEG>=5 && US_PER_DEG<=10, "Check servo calibration");
static_assert((TILT_SIGN==1 || TILT_SIGN==-1) && (PAN_SIGN==1 || PAN_SIGN==-1), "Sign must be +/-1");
static_assert(X_CENTER>=400 && X_CENTER<=624 && Y_CENTER>=400 && Y_CENTER<=624, "Check joystick centers");

enum Phase { CENTER, OUTBOUND, SEEK, PLAY, FAILED };
Phase phase=CENTER;
Game game;
Servo tilt;
int pan=0, tiltTenths=0, x=0, y=0;
uint32_t startAt, lastStep, lastInput, lastReport, hallSince;
bool detecting=false;

constexpr uint8_t LASER_PIN=5;
constexpr uint32_t LINK_MS=200, AIM_MS=500, LASER_ON_MS=400, REARM_MS=1500;
constexpr int LASER_MAX_TILT=0; // tenths of a degree, never above level
int followX=0, followY=0;
uint32_t lastTrack=0, clearAt=0, lockSince=0, laserAt=0, lastShot=0;
bool automatic=false, locked=false, clear=false, firing=false, laserLit=false, shotYet=false;

void laser(bool on) {
  laserLit=on;
  digitalWrite(LASER_PIN,on ? HIGH : LOW);
}

bool down(uint8_t pin) { return digitalRead(pin)==LOW; }

void report(const char *event, uint32_t now) {
  Serial.print(F("V10,"));
  Serial.print(now);
  Serial.print(',');
  Serial.print(event);
  Serial.print(',');
  Serial.println(game.ammo);
  lastReport=now;
}

void manual(uint32_t now) {
  followX=followY=0;
  locked=clear=firing=false;
  laser(false);
  if (automatic) report("MANUAL",now);
  automatic=false;
}

void tracking(uint32_t now, bool overrideStick) {
  // Three-byte frames: 0xA5, ASCII command, bitwise complement.
  static int state=0;
  static uint8_t code=0;
  if (automatic && (overrideStick || !game.rawToken || (!game.ammo && !firing) || now-lastTrack>=LINK_MS))
    manual(now);
  for (int n=0;n<12 && Serial.available();++n) {
    uint8_t ch=Serial.read();
    if (ch==0xA5) { state=1; continue; }
    if (state==0) continue;
    if (state==1) { code=ch; state=2; continue; }
    state=0;
    if ((ch^code)!=255 || code=='-') { manual(now); continue; }
    if (code=='+' && !overrideStick && game.rawToken && game.inserted && game.ammo) {
      automatic=true;
      firing=clear=false;
      report("AUTO",now);
    }
    // '!' centred, one marker, no person. '=' one marker, no person, manual aiming.
    clear=code=='!' || code=='=';
    if (clear) clearAt=now;
    if (!automatic) continue;
    lastTrack=now;
    followX=followY=0;
    if (code=='!') {
      if (!locked) lockSince=now;
      locked=true;
      continue;
    }
    locked=false;
    if (code>='A' && code<='Y') {
      int pos=code-'A';
      followX=pos%5-2;
      followY=pos/5-2;
    } else if (code!='.' && code!='+') manual(now);
  }
}

void fault(uint32_t now) {
  laser(false);
  digitalWrite(ENABLE_PIN,HIGH);
  tilt.detach();
  phase=FAILED;
  game.ammo=0;
  report("FAULT",now);
}

void movePan(int direction, uint32_t interval) {
  uint32_t us=micros();
  if (us-lastStep<interval) return;
  lastStep=us;
  digitalWrite(DIR_PIN,direction*PAN_SIGN>0 ? HIGH : LOW);
  delayMicroseconds(3);
  digitalWrite(STEP_PIN,HIGH);
  delayMicroseconds(3);
  digitalWrite(STEP_PIN,LOW);
  pan+=direction;
}

void setup() {
  digitalWrite(LASER_PIN,LOW);
  pinMode(LASER_PIN,OUTPUT);
  MCUSR=0;
  wdt_disable();
  digitalWrite(ENABLE_PIN,HIGH);
  pinMode(ENABLE_PIN,OUTPUT);
  pinMode(STEP_PIN,OUTPUT);
  pinMode(DIR_PIN,OUTPUT);
  pinMode(HALL_PIN,INPUT_PULLUP);
  pinMode(BUTTON_PIN,INPUT_PULLUP);
  pinMode(TOKEN_PIN,INPUT_PULLUP);
  Serial.begin(115200);
  startAt=lastInput=millis();
  wdt_enable(WDTO_250MS); // A stalled loop resets the board, which releases the laser gate.
}

void loop() {
  wdt_reset();
  uint32_t now=millis();
  if (phase==FAILED) {
    if (now-lastReport>=500) report("FAULT",now);
    return;
  }
  bool sample=now-lastInput>=10;
  if (sample) {
    lastInput=now;
    x=analogRead(A1)-X_CENTER;
    y=analogRead(A2)-Y_CENTER;
  }
  if (phase!=PLAY) {
    if (Serial.available()) Serial.read();
    if (abs(x)>DEAD || abs(y)>DEAD || now-startAt>=12000) {
      fault(now);
      return;
    }
    if (phase==CENTER) {
      if (now-startAt<500) return;
      tilt.attach(SERVO_PIN);
      tilt.writeMicroseconds(CENTER_US);
      digitalWrite(ENABLE_PIN,LOW);
      phase=OUTBOUND;
      return;
    }
    // Approach the home edge from the positive side, never scan a full turn.
    if (phase==OUTBOUND) {
      if (now-startAt<700) return; // Driver standstill after enable.
      if (pan<HOME_SPAN) movePan(1,2500);
      else if (down(HALL_PIN)) fault(now);
      else phase=SEEK;
      return;
    }
    if (down(HALL_PIN)) {
      if (!detecting) hallSince=now;
      detecting=true;
      if (now-hallSince>=30) {
        pan=HOME_OFFSET;
        phase=PLAY;
        game.begin(now,down(TOKEN_PIN),down(BUTTON_PIN));
      }
    } else {
      detecting=false;
      if (pan<=-HOME_SPAN) fault(now);
      else movePan(-1,2500);
    }
    return;
  }

  const char *event=game.update(now,down(TOKEN_PIN),down(BUTTON_PIN));
  if (event) {
    report(event,now);
    if (event[0]=='S') { laserAt=lastShot=now; firing=shotYet=true; }
  }
  if (!game.ready) { laser(false); return; }
  tracking(now,abs(x)>DEAD || abs(y)>DEAD);
  bool safe=clear && now-clearAt<LINK_MS && game.rawToken && game.inserted && tiltTenths<=LASER_MAX_TILT;
  // Automatic shot: a steady lock spends one attempt, exactly like the button.
  if (automatic && locked && safe && !firing && game.ammo && now-lockSince>=AIM_MS
      && (!shotYet || now-lastShot>=REARM_MS)) {
    --game.ammo;
    laserAt=lastShot=now;
    firing=shotYet=true;
    report("SHOT",now);
  }
  // A shot that loses its permission ends. It does not resume.
  if (firing && (!safe || now-laserAt>=LASER_ON_MS)) firing=false;
  laser(firing);
  if (now-lastReport>=500) report(automatic ? "TRACKING" : "STATUS",now);
  if (automatic) {
    int dir=followX>0 ? 1 : -1;
    if (followX && abs(pan+dir)<=LIMIT)
      movePan(dir,followX==dir ? 6000 : 2200);
    if (sample && followY) {
      tiltTenths=constrain(tiltTenths+followY,10*MIN_TILT,10*MAX_TILT);
      tilt.writeMicroseconds(CENTER_US + TILT_SIGN*tiltTenths*US_PER_DEG/10);
    }
    return;
  }
  if (abs(x)>DEAD) {
    int dir=x>0 ? 1 : -1;
    if (abs(pan+dir)<=LIMIT)
      movePan(dir,1000000UL/(100+2*(abs(x)-DEAD)));
  }
  if (sample && abs(y)>DEAD) {
    int delta=(y>0 ? 1 : -1)*(1+(abs(y)-DEAD)/150);
    tiltTenths=constrain(tiltTenths+delta,10*MIN_TILT,10*MAX_TILT);
    tilt.writeMicroseconds(CENTER_US + TILT_SIGN*tiltTenths*US_PER_DEG/10);
  }
}
