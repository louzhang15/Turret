#pragma once
// Host stand-in for the AVR watchdog. It records the last feed time.
#include <stdint.h>
enum { WDTO_250MS };
static int MCUSR=0;
static bool watchdog=false;
static uint32_t watchdogFed=0;
uint32_t millis();
inline void wdt_enable(int) { watchdog=true; watchdogFed=millis(); }
inline void wdt_disable() { watchdog=false; }
inline void wdt_reset() { watchdogFed=millis(); }
