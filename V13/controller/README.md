# V13 marker-tracking camera controller

[Printable wiring diagram and power sequence](V13-wiring.pdf) · Watterott SilentStepStick TMC2209 v2.x and the included firmware. Verify the module markings before soldering.

Use controller_v10/controller_v10.ino with a classic 5 V ATmega328P Nano, Arduino AVR Boards and Servo. The stick controls movement locally. The trigger records virtual points only. Use the sketch in this package. V13 corrects the homing range and the centre offset. The folder retains its old name. D5 drives a resistor-limited LED. USB can request marker tracking. Use this harness with the included firmware. Earlier controller sketches and tip wiring are incompatible.

## Harness

| Nano | Connection |
| --- | --- |
| A1, A2 | X and Y wipers of a spring-centered dual potentiometer stick. Connect the outer terminals to Nano 5 V and GND. |
| D8 | Normally open momentary trigger or stick button to GND. Internal pull-up. |
| D12 | OUT of the key Hall sensor, A1101EUA-T, behind the dock wall. 10 kΩ pull-up to Nano 5 V and 100 nF from VCC to GND at the sensor. Low means key inserted. |
| D2, D3, D4 | TMC2209 STEP, DIR, active-low EN. Fit 10 kΩ STEP pull-down and 10 kΩ EN pull-up to VIO. |
| D5 | 470 ohm series resistor at board, then red LED anode. LED cathode returns to Nano GND. |
| D6 | Active-low open-collector home sensor with 10 kΩ pull-up to Nano 5 V. Use a sensor rated for 5 V. |
| D9 | MG90S signal via 1 kΩ. |
| USB | Nano power and outgoing events to the computer. The camera has a separate USB connection. |

The reload key is a sealed magnet with no wiring. Both Hall sensors use pin 1 VCC to Nano 5 V, pin 2 GND and pin 3 OUT. Before assembly check that D12 reads high with the key out and low with it seated. If it never goes low, turn the magnet over. The sensor detects a magnetic field, so it cannot tell a partly inserted key from a seated one.

Keep the stick, key and trigger on the stationary side. Route the LED pair, servo lead and camera USB through the moving joint. Thread the USB connector first. Use the yoke groove for the servo lead and protect all wires from edges and gears. Leave slack and strain relief at both ends. Verify combined pan and tilt by hand with drives disengaged. The physical harness and key sensing distance need bench checks.

## V13 Watterott driver kit

Use the [Watterott SilentStepStick TMC2209 pinout](https://learn.watterott.com/silentstepstick/pinconfig/tmc2209/). Identify the module revision and follow signal names before soldering. The ADI breakout used in the previous budget has a different layout. Use MS1 and MS2 at VIO for standalone 1/16 operation. Confirm the selected mode, VIO, EN and STEP pull resistors before applying power. Leave clearance for the heatsink, wiring and airflow. Confirm the complete fitted height above the board stays within 32 mm. Check current and temperature under actual load.

Follow the [manufacturer power instructions](https://learn.watterott.com/silentstepstick/faq/) for your board. For the variable logic version, apply VM before VIO. For normal shutdown stop the motor and disable its outputs before removing VIO, then VM. Account for USB supplying VIO independently. Verify safe startup and shutdown on the bench with the drive disengaged.

## Power and calibration

- Use a 12 V 3 A adapter with a 5.5 × 2.1 mm centre-positive plug. Meter the plug first. The Keystone 3568 holder on the board carries a 2 A MINI fuse, followed by the 1N5822 diode with its band toward VM. The RECOM R-78K5.0-2.0 makes the servo rail: pin 1 VIN, pin 2 GND, pin 3 +5 V. Its input starts at 6.5 V.
- Use a fused, switched supply appropriate to the motor driver and servo regulator. Feed the driver motor rail from the motor supply and the servo from a separate regulated 5 V rail sized for its peak current. Join signal grounds. Keep regulator positive separate from Nano USB 5 V and VIN. Nano 5 V supplies logic VIO, joystick and Hall sensor. Disconnect USB and motor power before wiring.
- Use the driver board's specified decoupling, current setting and standalone 16-microstep configuration. Verify winding pairs, rated motor current and cooling for the actual board before enabling. Never unplug the stepper while powered.
- Start with the drive mechanically disengaged. Check the 1.8 degree stepper and 4 to 1 reduction assumption, home magnet position, direction and servo pulse travel. X_CENTER and Y_CENTER default to 512 with a 65-count deadband. The permitted center settings are 400 to 624. Servo center defaults to 1500 microseconds with 10 microseconds per degree. The default pulse span is 1300 to 1800 microseconds. Change signs or narrow limits in the sketch only after checking physical travel.
- Before each start or serial reconnect, align the camera within 10 degrees of the centered Hall mark, untwist cables, release the controls and clear the mechanism. Opening the Nano USB port can reset the board, start homing and reset the round. Keep the drive powered during homing. If the motor rail is interrupted, switch off and repeat startup before using the stick.
- After 500 ms centered the controller commands level tilt, waits 200 ms for the driver, moves about 30 degrees positive, requires Hall inactive, then searches back to 30 degrees negative relative to startup. A 30 ms active signal sets the position to HOME_OFFSET, 14 degrees by default. The sensor turns on before the magnet is centred, by a calculated 13 to 16 degrees. If the centre is off after homing, measure the error and change HOME_OFFSET. A deflected stick during startup, missing edge, stuck active sensor or 12 s timeout disables the driver and detaches servo pulses. Support the head before resetting. No software stop can replace a power disconnect.
- Once ready, stick displacement commands speed. Release to hold. Travel is limited to about +/-145 degrees of pan and -20 to +30 degrees of tilt. Position is open-loop. Lost steps, unplugged analog inputs and cable loads are not detected. Test with low loads and keep a power cutoff accessible.

## Game and serial output

At 115200 baud each line is V10,<millis>,<event>,<ammo> with a decimal unsigned millisecond timestamp and 0 to 3 remaining rounds. READY starts a session with 3 if the key is present or 0 if absent. During play only a stable removal (REMOVED, 0) followed by stable insertion (RELOAD, 3) refills. Each key state takes 100 ms. A raw contact break immediately inhibits scoring. A held trigger at startup or insertion cannot score. Release for 30 ms and press for 30 ms to record one SHOT, reported after decrement. Further presses with an empty inserted key report EMPTY. With no key presses are ignored. STATUS follows 500 ms without events. A latched FAULT repeats every 500 ms instead. STATUS with 0 alone cannot tell an absent key from an empty one.

## V13 marker tracking

Use the paired [camera game](../scoring/README.md) on a trusted laptop. The USB connection is bidirectional and unauthenticated. Only the physical button can produce SHOT. The camera app sends three bytes per request, 0xA5, ASCII code and its bytewise complement. Plus requests AUTO with stick centered and key inserted with ammo. Minus disarms. Period holds both axes and extinguishes the LED while remaining in tracking mode. A through Y encode a 5 by 5 grid, left to right, bottom to top. M holds at center with D5 high. Rates use nominal 6 or 2.2 ms pan step intervals and 0.1 or 0.2 degree tilt increments per 10 ms sample.

Every 500 ms without another event the controller sends TRACKING in automatic mode or STATUS in manual mode. AUTO and MANUAL events report mode changes using the existing envelope. Joystick deflection, raw key removal, zero ammo or 200 ms without a valid update disarms tracking. Joystick control remains available. Manual SHOT lights D5 for 120 ms. The camera cannot verify alignment, brightness or contact with the physical spot.

## Reproduce checks

From this directory with Arduino CLI and a native C++11 compiler installed, run

    arduino-cli compile --fqbn arduino:avr:nano controller_v10
    clang++ -std=c++11 -Itests tests/sim.cpp -o sim
    ./sim

The simulation includes the actual sketch with fake pins, clock, servo and serial. Exit zero means all checks passed. A failure returns the source line. Homing is simulated from 11 start angles across the 10 degree window. Checks cover debounce, held inputs, three rounds, removal during a press, reload, time rollover, homing faults, status and travel limits. The V13 sketch compiled without warnings for the ATmega328P with avr-gcc and Arduino AVR core 1.8.6. A stand-in Servo header was used, so compile once in the Arduino IDE before uploading. These are software checks only. No upload or hardware testing was performed.
