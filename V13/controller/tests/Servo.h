#pragma once
struct Servo {
  bool enabled=false;
  int pulse=0;
  void attach(int) { enabled=true; }
  void detach() { enabled=false; }
  void writeMicroseconds(int n) { pulse=n; }
};
