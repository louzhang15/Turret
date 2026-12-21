# Build notes: laser-dot tracker v4 (turret look, laser-tag mode)

## Print list (Bambu Lab A1, 0.4 mm nozzle, black PETG or PLA)
Sizes are in print orientation. The 3MF and STL files are already laid this way.

| Part | Size, mm | Settings | Orientation |
|---|---|---|---|
| base_plate | 220 x 220 x 13 | 4 walls, 25% gyroid | flat, bosses up |
| pan_housing | 220 x 220 x 95 | 4 walls, 20% gyroid | deck on the bed |
| motor_bracket | 50 x 74 x 36 | 5 walls, 40% gyroid | shelf on the bed |
| pinion | 18 x 18 x 18 | 100%, 0.12 mm layers | collar down |
| pan_gear | 62 x 62 x 8 | 100%, 0.12 mm layers | flat |
| turntable | 220 x 220 x 33 | 5 walls, 30% gyroid | plate on the bed, hub up |
| yoke | 183 x 93 x 118 | 5 walls, 30% gyroid | foot on the bed |
| servo_cover, bearing_cover | 118 x 90 x 3 | 100% | flat |
| head | 123 x 69 x 184 | 4 walls, 20% gyroid | back on the bed, barrel up |
| head_back | 118 x 44 x 3 | 100% | flat |
| tip_ir | 22 x 22 x 32 | 100%, 0.12 mm layers, brim | plug end on the bed |
| tip_laser | 22 x 22 x 28 | 100%, 0.12 mm layers, brim | plug end on the bed |
| badge_shell (one per player) | 52 x 59 x 21 | 3 walls, 20% gyroid | front plate on the bed |
| badge_lid (one per player) | 52 x 59 x 7 | 3 walls, 20% gyroid | inside face on the bed, strap loops up |

- Turn on elephant foot compensation (0.15 mm) for the two gears.
- No part needs supports.
- Print a tolerance coupon first, and change the matching `f_*` value in `P` if a fit is off:
  - 608 bore at 21.95, 22.05, 22.10, 22.15 and 22.20
  - D-shaft at 5.05, 5.15 and 5.25 with a 4.65 flat
  - insert holes at 3.9, 4.0 and 4.1
  - laser bore at 6.1, 6.2 and 6.3

## Hardware
- NEMA17, 40 or 48 mm long, 5 mm D shaft at least 22 mm long. TMC2209 module with a heatsink.
- MG90S metal gear servo with its round horn. Measure the tab top to horn face. The model assumes 13 mm (`servo_horn_h`); a different value changes `servo_arm_t`.
- 6 in (152 mm) square lazy susan bearing, about 8 mm thick. Measure its hole positions and set `sus_bot_r`, `sus_top_r` and `sus_access`. Defaults: bottom ring holes on the diagonals at r 90, top ring holes on the axes at r 66.
- 608ZZ bearing, M8 x 35 bolt, nylock nut, M8 washer, plus an 8.2 x 12 x 1 shim so the washer only touches the inner race.
- Four 12 mm stick-on rubber feet (the base plate has recesses for them). No table clamps.
- A few 2.5 mm zip ties and JST-XH 2.54 mm headers and plugs (2, 3 and 4 pin) for every lead at the board.
- Emitter tips (only one is in the muzzle at a time):
  - Visible tip: 650 nm 6 mm laser module, sold as under 1 mW. Measure it, because many "<1 mW" modules are 3 to 5 mW.
  - IR tip: 5 mm 940 nm IR LED (TSAL6200 or similar), 100 ohm series resistor (about 37 mA peak, the level of a TV remote), 100 k ID resistor.
  - Per tip: a 3-pin male 2.54 mm header glued in the plug. In the barrel: a 3-pin female header glued at the bottom of the muzzle socket, wired to the board.
- Per tag badge: ATtiny85 (DIP-8 + socket), TSOP38238, 3 V active buzzer (12 mm), 5 mm red LED + 220 ohm, 2N7000 + 100 k, 10 k pullup, 100 uF + 100 nF, CR2032 holder, 30 x 32 mm perfboard, 2 x M2 x 6 self-tappers, 25 mm strap.
- 6 x 3 mm disc magnet and an SS441A or A1120 hall sensor (A3144 is discontinued).
- Heat-set inserts: about 18 x M3 (5.7 long) and 4 x M4 for the turntable.
- M3 screws: 4 x 8 for the motor, 2 x 12 for the bracket, 3 x 10 for the gear, 4 x 10 for the arm feet, 4 x 8 for the base plate, 4 for the board. 2 x M2 self-tappers for the servo tabs, and 2 for the horn.
- Arduino Nano, 12 V 2 A adapter, 5.5 x 2.1 panel jack, T2A fuse, SS34 reverse diode, rocker switch, toggle for laser arm, LM2596 or MP1584 buck set to 5.0 V, 2N7000, 470 to 1000 uF caps, 90 x 70 perfboard.

## Assembly order
1. Press inserts: housing column bottoms, bracket top, turntable (hub bottom, yoke feet, M4 underside), base plate bosses, yoke cover bosses, head back bosses.
2. Bolt the motor to the bracket shelf. Push the pinion on the shaft with the grub on the D flat, 11 mm above the motor face, and tighten it.
3. Put the bracket in the housing. Screw it up through the deck slots, loosely for now.
4. Bolt the lazy susan bottom ring to the deck (M4 bolts from below).
5. Drop the turntable hub through the bearing. Screw the top ring to the turntable through the deck access hole, turning the turntable to reach each screw.
6. From below, bolt the gear to the hub (3 x M3). Slide the bracket along its deck slots until the gears mesh with a hint of play, then tighten. Glue the magnet in the gear pocket and the hall sensor on the bracket boss.
7. Screw the yoke onto the turntable (4 x M3 through its feet).
8. Fit the servo in the left arm cavity, lead down the groove and through the 8 mm hole. Press the 608 into the right arm.
9. Fit the laser in the barrel tip (grub screw from below), lead down the 4 mm channel. Fit the webcam in the sight box.
10. Centre the servo (1500 us), put the head on the horn, and drive the horn screw with a long 3 mm driver through the 608 and the M8 hole. Then fit the M8 bolt, shim and nut.
11. Run the laser lead out through the head back cover hole, and the webcam USB out of the sight box. Gather the three cables at the yoke floor with a zip tie through the anchor slots, leave a slack twist loop, and feed them down the hub bore.
12. Screw on the arm covers (3 x M3 each) and the head back cover (4 x M3).
13. Wire the board on the base plate with a JST-XH header for every lead. Pass the webcam USB and the Nano USB out of the back slot (22 x 14 mm). Screw the housing onto the plate (4 x M3 from below) and stick on the feet.

## Connections and service access
Only three cables cross the pan joint: servo lead, laser lead and webcam USB. They go through the yoke's 30 mm centre hole and the 26 mm hub bore, with a twist loop under the hub that allows about +/-170 deg of pan.

| Part | Plug at the board | Route | To reach it |
|---|---|---|---|
| Laser | JST-XH 2 | barrel channel, head back cover hole, yoke hole, hub | head back cover, 4 x M3; grub screw under the tip |
| Webcam | its own USB lead to the laptop | sight box back, yoke hole, hub, back slot | unplug at the laptop |
| MG90S tilt servo | JST-XH 3 | arm groove, 8 mm hole, yoke hole, hub | left arm cover, 3 x M3 |
| NEMA17 | JST-XH 4 | inside the puck | lift the housing (4 x M3 under the plate) |
| Hall sensor | JST-XH 3 | inside the puck | lift the housing |
| 12 V jack, power and arm switches | JST-XH | back wall | lift the housing |
| Status LED | JST-XH 2 | front wall | lift the housing |
| Nano USB | USB lead | back slot | always open |

Lifting the housing takes the motor and gears with it; the board stays on the base plate.

## Wiring
- 12 V jack, then the SS34 diode, the T2A fuse and the rocker switch.
- From there 12 V feeds the TMC2209 VM (100 uF 25 V at the pins) and the buck.
- Buck 5 V feeds the servo (220 uF + 100 nF at the servo end) and the laser through the arm toggle.
- Star ground at the buck and supply ground. One signal ground wire runs to the Nano. The buck 5 V never connects to the Nano 5 V or VIN.
- The Nano is powered by the laptop USB. Its 5 V feeds TMC2209 VIO, the hall sensor, and the 10 k pullups.
- TMC2209 pins: MS1 and MS2 to VIO (16 microsteps), PDN_UART to GND, EN with a 10 k pullup to VIO (motor off during reset), STEP with a 10 k pulldown. Set motor current to 0.8 A RMS with Vref.

| Nano pin | To |
|---|---|
| D2, D3, D4 | STEP, DIR, EN (EN active LOW) |
| D6 | hall sensor output, 10 k pullup, 100 nF |
| D11 | 2N7000 gate through 100 ohm, 100 k pulldown; drain to tip pin 2 (Timer2 makes the 38 kHz carrier here) |
| A0 | tip ID, tip pin 3, 100 k pulldown |
| D9 | tilt servo signal through 1 k |

## Emitter tips and laser-tag mode
The muzzle takes one tip at a time. Loosen the M3 grub under the muzzle, pull the tip out, push the other in. The socket is D-shaped, so the 3-pin plug can only go in one way.

| Tip pin | Board side | Visible laser tip | IR tip |
|---|---|---|---|
| 1 | +5 V after the arm switch | laser + | IR LED anode through 100 ohm |
| 2 | 2N7000 drain | laser - | IR LED cathode |
| 3 | A0, 100 k to GND | tied to pin 1 (reads ~1023) | 100 k to pin 1 (reads ~512) |

The firmware reads the ID every 50 ms. With no tip, or with the arm switch off, A0 reads ~0 and nothing can emit. Changing tips turns the emitter off before the new mode starts.

- Visible tip: all the laser rules below apply, and the host refuses to run tag mode.
- IR tip: each `M ... 1` rising edge fires one 32 ms shot, at most one every 400 ms: a 2.4 ms header and 16 bits on a 38 kHz carrier (turret id 0x5A and its inverse). The visible laser is physically out of the turret.
- Host: `python track.py --port COM5 --mode tag` tracks people, aims at the chest where the badge sits, beeps and shows LOCKED, and fires only if the player is still in the open after 1 s (`--warn-s`). Duck behind cover to dodge.
- Badge (`firmware/tag_badge`, ATTinyCore, ATtiny85 at 1 MHz internal): TSOP38238 on PB2, LED on PB0, buzzer through the 2N7000 on PB1. A hit flashes and buzzes, then gives 1.5 s of safe time. Five hits: long buzz, LED on for 10 s, then the player is back in. Program it with the Nano as ISP.
- The IR LED runs at TV-remote power and is eye safe, but the turret still never fires the visible laser at people.

## Laser safety
- Use Class 2 only (under 1 mW), and measure the module before use.
- The firmware turns the laser off when:
  - commands stop for 200 ms,
  - it has been on for 2 s (then a 0.5 s pause),
  - the beam points above level (tilt above 0 deg; the tilt range is -30 to +60 deg),
  - homing has not finished.
- The laptop asks for the laser only when the target is centred and no person is in the frame.
- The arm toggle cuts the laser power in hardware.
- Do not aim at people, animals, windows or mirrors.

## CAD checks (`cad/test_cad.py`)
All 13 checks pass:
- Every part is one valid solid.
- No overlaps between the printed parts and the hardware stand-ins.
- Pan range 0 to 350 deg and tilt range -30 to +60 deg are clear (the long barrel clears the base).
- The gears mesh through 2 tooth pitches at a 37.80 mm centre distance.
- Every part fits the A1 bed and has a flat first layer.
- Fit and wall rules hold.
- A USB-A plug and the leads pass through the hub.
- Tool access: foot screws, cover screws, and a 3 mm driver to the servo horn screw through the 608.
- Tip swap: the laser tip fits the IR tip's socket and clears the base from -30 to +60 deg.
- Tag badge: shell, lid, board, CR2032 holder, TSOP38238, buzzer, LED and ATtiny85 fit with no overlaps and print flat.
- Tilt holding torque gives a factor of 1.6 on the MG90S (head 284 g with the IR tip, balance point 19.6 mm off the axis). A stronger servo or a counterweight is the first upgrade.

The turret firmware compiles for the Nano (12.4 kB, 459 B RAM) and the badge firmware for the ATtiny85 (1.2 kB). Neither has run on hardware yet. Calibrate the pan and tilt directions and the servo microseconds per degree on the first power-up.
