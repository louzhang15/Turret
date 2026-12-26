// Run with a native C++11 compiler and -Itests. No Arduino board required.
#include <stdint.h>
#define F(x) x
enum { LOW, HIGH, INPUT_PULLUP, OUTPUT, A1, A2 };
int abs(int v) { return v<0 ? -v : v; }
int constrain(int v,int lo,int hi) { return v<lo ? lo : v>hi ? hi : v; }
uint32_t clockMs=0;
uint32_t millis() { return clockMs; }
uint32_t micros() { return clockMs*1000; }
int joyX=512,joyY=512,hall=HIGH,enablePin=-1;
int analogRead(int p) { return p==A1 ? joyX : joyY; }
int token=HIGH, led=-1, button=HIGH;
// Magnet model: shaft angle in steps from the true centre, low within the switching window.
bool magnet=false;
int shaft=0, direction=0;
int digitalRead(int pin) { return pin==6 ? (magnet ? (abs(shaft)<=(hall==LOW ? 640 : 498) ? hall=LOW : hall=HIGH) : hall) : pin==12 ? token : button; }
void digitalWrite(int pin,int v) { if (pin==4) enablePin=v; if(pin==5) led=v; if(pin==3) direction=v==HIGH ? 1 : -1; if(pin==2 && v==HIGH) shaft+=direction; }
void delayMicroseconds(int) {}
void pinMode(int,int) {}
struct {
  const char *event=nullptr;
  uint8_t rx[3];
  int remaining=0;
  int available() {return remaining;}
  int read() {return rx[3-remaining--];}
  void command(uint8_t c) {rx[0]=165;rx[1]=c;rx[2]=255-c;remaining=3;}
  void begin(int) {}
  void print(const char *s) { event=s; }
  void print(char) {}
  void print(uint32_t) {}
  void println(uint8_t) {}
} Serial;
#include "../controller_v14/controller_v14.ino"
bool equal(const char *a,const char *b) {
  if (!a || !b) return a==b;
  while (*a && *a==*b) { ++a; ++b; }
  return *a==*b;
}
#define CHECK(c) do { if (!(c)) return __LINE__; } while (0)
#define EXPECT(t,k,b,e) CHECK(equal(game.update(t,k,b),e))
uint32_t now_clear_age() { return clear ? clockMs-clearAt : 100000; }
int badLaser=0;
uint32_t litFor=0;
// Laser rules checked after every simulated millisecond.
void run(int count) {
  while (count--) {
    ++clockMs;
    loop();
    litFor=led==HIGH ? litFor+1 : 0;
    if (led==HIGH && (token!=LOW || phase!=PLAY || tiltTenths>0 || now_clear_age()>=200 || litFor>400)) badLaser=__LINE__;
    if (!watchdog || watchdogFed!=clockMs) badLaser=__LINE__;
  }
}
void boot() {
  phase=CENTER;
  detecting=false;
  x=y=pan=tiltTenths=0;
  hall=HIGH;
  joyX=joyY=512;
  setup();
}
int main() {
  wdt_enable(WDTO_250MS);
  game.begin(0,true,true);
  EXPECT(99,true,true,nullptr);
  EXPECT(100,true,true,"READY");
  EXPECT(500,true,true,nullptr);
  CHECK(game.ammo==3);
  EXPECT(510,true,false,nullptr);
  EXPECT(540,true,false,nullptr);
  EXPECT(550,true,true,nullptr);
  EXPECT(569,true,false,nullptr);
  EXPECT(570,true,true,nullptr);
  EXPECT(599,true,true,nullptr);
  EXPECT(600,true,true,"SHOT");
  EXPECT(1600,true,true,nullptr);
  EXPECT(1610,true,false,nullptr);
  EXPECT(1640,true,false,nullptr);
  EXPECT(1650,true,true,nullptr);
  EXPECT(1680,true,true,"SHOT");
  EXPECT(1700,true,false,nullptr);
  EXPECT(1730,true,false,nullptr);
  EXPECT(1800,true,true,nullptr);
  EXPECT(1830,true,true,"SHOT");
  CHECK(game.ammo==0);
  EXPECT(1840,true,false,nullptr);
  EXPECT(1870,true,false,nullptr);
  EXPECT(1880,true,true,nullptr);
  EXPECT(1910,true,true,"EMPTY");
  EXPECT(1920,false,true,nullptr);
  EXPECT(2019,true,true,nullptr);
  EXPECT(2119,true,true,nullptr);
  CHECK(game.ammo==0);
  EXPECT(2120,false,true,nullptr);
  EXPECT(2220,false,true,"REMOVED");
  EXPECT(2230,true,true,nullptr);
  EXPECT(2329,false,true,nullptr);
  EXPECT(2330,true,true,nullptr);
  EXPECT(2430,true,true,"RELOAD");
  EXPECT(2900,true,true,nullptr);
  CHECK(game.ammo==3);
  EXPECT(3000,true,false,nullptr);
  EXPECT(3030,true,false,nullptr);
  EXPECT(3040,true,true,nullptr);
  EXPECT(3070,false,true,nullptr);
  EXPECT(3170,false,true,"REMOVED");
  CHECK(game.ammo==0);
  game.begin(0xffffffd0U,false,false);
  EXPECT(52,false,false,"READY");
  CHECK(game.ammo==0);
  EXPECT(60,true,false,nullptr);
  EXPECT(160,true,false,"RELOAD");
  boot();
  run(12000);
  CHECK(phase==FAILED && enablePin==HIGH && !tilt.enabled && equal(Serial.event,"FAULT"));
  boot();
  hall=LOW;
  run(4000);
  CHECK(phase==FAILED);
  boot();
  joyX=900;
  run(10);
  CHECK(phase==FAILED);
  // Homing from both ends and the middle of the permitted start window.
  magnet=true;
  for (int start=-355;start<=355;start+=71) {
    boot();
    shaft=start;
    run(699);
    CHECK(shaft==start && enablePin==LOW);
    run(9000);
    CHECK(phase==PLAY && abs(pan-shaft)<=20);
  }
  magnet=false;
  boot();
  run(4000);
  CHECK(phase==SEEK);
  hall=LOW;
  run(31);
  CHECK(phase==PLAY && pan==HOME_OFFSET);
  run(100);
  CHECK(equal(Serial.event,"READY"));
  run(500);
  CHECK(equal(Serial.event,"STATUS"));
  token=LOW; run(120);
  Serial.command('Y'); run(35);
  CHECK(!automatic && led==LOW && pan==HOME_OFFSET);
  // Following never lights the laser by itself.
  Serial.command('+'); run(1);
  Serial.command('Y'); run(40);
  CHECK(automatic && pan>HOME_OFFSET && tiltTenths>0 && game.ammo==3 && led==LOW);
  for (int i=0;i<8;++i) { Serial.command('M'); run(100); }
  CHECK(automatic && equal(Serial.event,"TRACKING") && game.ammo==3 && led==LOW);
  // Above level: a cleared lock must not fire.
  CHECK(tiltTenths>0);
  for (int i=0;i<8;++i) { Serial.command('!'); run(100); }
  CHECK(automatic && locked && led==LOW && game.ammo==3);
  while (tiltTenths>-10) { Serial.command('C'); run(10); }
  Serial.command('M'); run(1);
  // Three automatic shots of 400 ms each, then automatic mode ends.
  for (int shot=1;shot<=3;++shot) {
    int wait=0;
    while (led!=HIGH && wait<2000) { if (wait%40==0) Serial.command('!'); run(1); ++wait; }
    CHECK(led==HIGH && game.ammo==3-shot && wait>=(shot==1 ? 500 : 1000));
    int lit=0;
    while (led==HIGH && lit<1000) { if (lit%40==0) Serial.command('!'); run(1); ++lit; }
    CHECK(lit==400);
  }
  run(2);
  CHECK(!automatic && game.ammo==0);
  for (int i=0;i<60;++i) { Serial.command('!'); run(40); CHECK(led==LOW); }
  // Each lost permission ends a shot at once and the shot does not resume.
  for (int reason=0;reason<6;++reason) {
    token=HIGH; button=HIGH; joyX=512; run(150);
    token=LOW; run(1600);
    CHECK(game.ammo==3 && led==LOW);
    Serial.command('+'); run(1);
    int wait=0;
    while (led!=HIGH && wait<2000) { if (wait%40==0) Serial.command('!'); run(1); ++wait; }
    CHECK(led==HIGH);
    if (reason==0) { Serial.command('M'); run(3); }      // person seen or aim moved
    if (reason==1) { Serial.command('.'); run(3); }      // card lost
    if (reason==2) { Serial.command('-'); run(3); }      // stopped by the player
    if (reason==3) { token=HIGH; run(1); }               // key pulled
    if (reason==4) { joyX=900; run(12); }                // joystick override
    if (reason==5) run(201);                             // laptop silent
    CHECK(led==LOW);
    if (reason<2) { for (int i=0;i<10;++i) { Serial.command('!'); run(40); CHECK(led==LOW); } }
  }
  // Damaged command frames are refused.
  token=HIGH; joyX=512; run(150); token=LOW; run(200);
  Serial.command('+'); Serial.rx[2]=0; run(1);
  CHECK(!automatic);
  // Manual button: scores without permission, lights only with it.
  button=LOW; run(35);
  CHECK(game.ammo==2 && led==LOW);
  button=HIGH; run(100);
  Serial.command('='); run(1); button=LOW; run(35);
  CHECK(game.ammo==1 && led==HIGH && !automatic);
  token=HIGH; run(1);
  CHECK(led==LOW);
  button=HIGH; run(150); token=LOW; run(200);
  Serial.command('='); run(1); button=LOW; run(35);
  CHECK(led==HIGH);
  run(201);
  CHECK(led==LOW);
  CHECK(!badLaser);
  joyX=joyY=1023;
  run(12000);
  CHECK(pan==LIMIT && tilt.pulse==1800);
  joyX=joyY=0;
  run(24000);
  CHECK(pan==-LIMIT && tilt.pulse==1300);
  CHECK(!badLaser);
  return 0;
}
