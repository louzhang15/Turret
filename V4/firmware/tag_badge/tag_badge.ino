// Laser-tag badge: ATtiny85 (ATTinyCore, 1 MHz internal clock to save the CR2032),
// TSOP38238 IR receiver, 3 V active buzzer through a 2N7000, red LED.
//
// Pins:  PB2 (pin 7) <- TSOP38238 OUT (active LOW, 10k pullup to VCC, 100 nF + 100 R on its supply)
//        PB0 (pin 5) -> red LED through 220 R
//        PB1 (pin 6) -> 2N7000 gate (100k pulldown); drain to buzzer minus, buzzer plus to VCC
// Power: CR2032 -> 100 uF across the supply (buzzer pulses).
//
// A hit is one valid packet from the turret: 2.4 ms header mark, then 16 bits LSB first
// (1.2 ms mark = 1, 0.6 ms mark = 0), low byte = turret id, high byte = its inverse.
// Each hit: LED flash + short buzz, then 1.5 s safe time. After MAX_HITS: long buzz, LED on,
// out for OUT_MS, then the badge resets and the player is back in.

const uint8_t PIN_IR = 2, PIN_LED = 0, PIN_BUZZ = 1;
const uint8_t TURRET_ID = 0x5A;
const uint8_t MAX_HITS = 5;
const unsigned long SAFE_MS = 1500, OUT_MS = 10000;

uint8_t hits = 0;

// Length of the next LOW period (a mark) on the TSOP, in us; 0 on timeout.
unsigned long markLen(unsigned long timeoutUs) {
  unsigned long t0 = micros();
  while (digitalRead(PIN_IR) == HIGH) if (micros() - t0 > timeoutUs) return 0;
  unsigned long m0 = micros();
  while (digitalRead(PIN_IR) == LOW) if (micros() - m0 > 4000) return 0;
  return micros() - m0;
}

bool readPacket() {
  unsigned long h = markLen(100000UL);
  if (h < 1900 || h > 3000) return false;              // header 2.4 ms
  uint16_t code = 0;
  for (uint8_t i = 0; i < 16; i++) {
    unsigned long m = markLen(2000);
    if (m == 0) return false;
    if (m > 900 && m < 1600) code |= (1u << i);
    else if (m < 350 || m >= 1600) return false;      // 0.6 ms = 0
  }
  uint8_t id = code & 0xFF, inv = code >> 8;
  return id == TURRET_ID && (uint8_t)~id == inv;
}

void signal(unsigned long ms, bool buzz) {
  digitalWrite(PIN_LED, HIGH);
  if (buzz) digitalWrite(PIN_BUZZ, HIGH);
  delay(ms);
  digitalWrite(PIN_LED, LOW);
  digitalWrite(PIN_BUZZ, LOW);
}

void setup() {
  pinMode(PIN_IR, INPUT_PULLUP);
  pinMode(PIN_LED, OUTPUT);
  pinMode(PIN_BUZZ, OUTPUT);
  for (uint8_t i = 0; i < 2; i++) { signal(80, true); delay(80); }   // power-on chirp
}

void loop() {
  if (!readPacket()) return;
  hits++;
  if (hits >= MAX_HITS) {
    signal(2000, true);
    digitalWrite(PIN_LED, HIGH);
    delay(OUT_MS);
    digitalWrite(PIN_LED, LOW);
    hits = 0;
    for (uint8_t i = 0; i < 3; i++) { signal(60, true); delay(60); }  // back in the game
    return;
  }
  signal(300, true);
  for (uint8_t i = 1; i < hits; i++) { delay(120); signal(60, false); } // blinks = hits so far
  delay(SAFE_MS);
}
