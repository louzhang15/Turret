#pragma once
#include <stdint.h>

// One event per update. Debounce uses unsigned differences across millis rollover.
struct Game {
  uint8_t ammo = 0;
  bool inserted = false, ready = false;
  bool rawToken = false, rawButton = false, armed = false;
  uint32_t tokenAt = 0, buttonAt = 0;

  void begin(uint32_t now, bool token, bool pressed) {
    rawToken = token;
    rawButton = pressed;
    tokenAt = buttonAt = now;
    ammo = 0;
    ready = inserted = armed = false;
  }

  const char *update(uint32_t now, bool token, bool pressed) {
    if (rawToken != token) {
      rawToken = token;
      tokenAt = now;
      armed = false;  // first open contact inhibits even before stable removal
    }
    if (rawButton != pressed) {
      rawButton = pressed;
      buttonAt = now;
    }
    if (now - tokenAt < 100) return nullptr;
    if (!ready || inserted != token) {
      bool initial = !ready;
      ready = true;
      inserted = token;
      ammo = token ? 3 : 0;
      armed = false;
      buttonAt = now; // require a fresh, full release interval
      return initial ? "READY" : token ? "RELOAD" : "REMOVED";
    }
    if (!inserted || now - buttonAt < 30) return nullptr;
    if (!pressed) {
      armed = true;
      return nullptr;
    }
    if (!armed) return nullptr;
    armed = false;
    if (!ammo) return "EMPTY";
    --ammo;
    return "SHOT";
  }
};
