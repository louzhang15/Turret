// A host-only test double. No serial port or camera operations.
#include <stdint.h>
#define F(x) x
enum { LOW, HIGH, INPUT_PULLUP, OUTPUT, A1, A2 };
int abs(int v) { return v<0 ? -v : v; }
int constrain(int v,int lo,int hi) { return v<lo ? lo : v>hi ? hi : v; }
uint32_t clockMs=0;
uint32_t millis() { return clockMs; }
uint32_t micros() { return clockMs*1000; }
bool inserted=true, pressed=true;
int analogRead(int) { return 512; }
int digitalRead(int p) {
  bool active = p==6 ? clockMs>=4000 : p==8 ? pressed : p==12 && inserted;
  return active ? LOW : HIGH;
}
void digitalWrite(int,int) {}
void delayMicroseconds(int) {}
void pinMode(int,int) {}
struct {
  char buffer[4096];
  int n;
  uint8_t rx[3];
  int remaining=0;
  int available() {return remaining;}
  int read() {return rx[3-remaining--];}
  void command(uint8_t c) {rx[0]=165;rx[1]=c;rx[2]=255-c;remaining=3;}
  void begin(int) {}
  void print(char c) { if(n<4095) buffer[n++]=c; }
  void print(const char *s) { while(*s) print(*s++); }
  void print(uint32_t v) { if(v>=10) print(v/10); print(char('0'+v%10)); }
  void println(uint8_t v) { print(uint32_t(v)); print("\r\n"); }
} Serial;
#include "../controller/controller_v10/controller_v10.ino"
void run(int count) { while(count--) { ++clockMs; loop(); } }
#ifdef _WIN32
#define EXPORT __declspec(dllexport)
#else
#define EXPORT
#endif
extern "C" EXPORT const char *sample_trace() {
  setup();
  run(4900); // held during startup and through first heartbeat
  pressed=false; run(40);
  pressed=true; run(12); pressed=false; run(8); pressed=true; run(1100);
  for(int i=0;i<3;i++) {
    pressed=false; run(45); pressed=true; run(90);
  }
  inserted=false; run(130);
  inserted=true; run(670); // press held during reload
  pressed=false; run(50); pressed=true; run(100);
  Serial.buffer[Serial.n]=0;
  return Serial.buffer;
}
