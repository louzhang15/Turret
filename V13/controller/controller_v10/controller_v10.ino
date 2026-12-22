#include <Servo.h>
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

constexpr uint8_t LED_PIN=5;
int followX=0, followY=0;
uint32_t lastTrack=0, flashAt=0;
bool automatic=false, locked=false, flashing=false;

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
  locked=flashing=false;
  if (automatic) report("MANUAL",now);
  automatic=false;
}

void tracking(uint32_t now, bool overrideStick) {
  // Three-byte frames: 0xA5, ASCII command, bitwise complement.
  static int state=0;
  static uint8_t code=0;
  if (automatic && (overrideStick || !game.rawToken || !game.ammo || now-lastTrack>=200))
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
      flashing=false;
      report("AUTO",now);
    }
    if (!automatic) continue;
    lastTrack=now;
    followX=followY=0;
    locked=false;
    if (code>='A' && code<='Y') {
      int pos=code-'A';
      followX=pos%5-2;
      followY=pos/5-2;
      locked=pos==12;
    } else if (code!='.' && code!='+') manual(now);
  }
}

void fault(uint32_t now) {
  digitalWrite(LED_PIN,LOW);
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
  pinMode(LED_PIN,OUTPUT);
  digitalWrite(LED_PIN,LOW);
  digitalWrite(ENABLE_PIN,HIGH);
  pinMode(ENABLE_PIN,OUTPUT);
  pinMode(STEP_PIN,OUTPUT);
  pinMode(DIR_PIN,OUTPUT);
  pinMode(HALL_PIN,INPUT_PULLUP);
  pinMode(BUTTON_PIN,INPUT_PULLUP);
  pinMode(TOKEN_PIN,INPUT_PULLUP);
  Serial.begin(115200);
  startAt=lastInput=millis();
}

void loop() {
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
    if (event[0]=='S' && !automatic) { flashAt=now; flashing=true; }
  }
  if (!game.ready) return;
  tracking(now,abs(x)>DEAD || abs(y)>DEAD);
  if (flashing && (now-flashAt>=120 || !game.rawToken)) flashing=false;
  digitalWrite(LED_PIN,locked || flashing ? HIGH : LOW);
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
