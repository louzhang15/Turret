# Build notes: laser-dot tracker v1

## Print list (Bambu Lab A1, 0.4 mm nozzle, PETG)
Printed sizes are in print orientation. The 3MF and STL files are already laid this way.

| Part | Size, mm | Settings | Orientation |
|---|---|---|---|
| base_plate | 180 x 240 x 13 | 4 walls, 25% gyroid | flat, bosses up |
| pan_housing | 180 x 180 x 95 | 4 walls, 20% gyroid | deck on the bed |
| motor_bracket | 50 x 74 x 36 | 5 walls, 40% gyroid | shelf on the bed |
| pinion | 18 x 18 x 18 | 100%, 0.12 mm layers | collar down |
| pan_gear | 62 x 62 x 8 | 100%, 0.12 mm layers | flat |
| turntable | 152 x 152 x 33 | 5 walls, 30% gyroid | plate on the bed, hub up |
| arm_servo | 80 x 70 x 22 | 5 walls, 40% gyroid | outer face on the bed |
| arm_bearing | 80 x 70 x 24 | 5 walls, 40% gyroid | outer face on the bed |
| cradle | 123 x 50 x 44 | 4 walls, 30% gyroid | back face on the bed |
| table_clamp_L, _R | 103 x 70 x 25 | 100% infill | C profile on the bed |

- About 1.3 kg of PETG in total. The housing alone is about 430 g.
- Turn on elephant foot compensation (0.15 mm) for the two gears.
- No part needs supports. The largest bridges are 6 to 7 mm hole roofs.
- Print a tolerance coupon first, and change the matching `f_*` value in `P` if a fit is off:
  - 608 bore at 21.95, 22.05, 22.10, 22.15 and 22.20
  - D-shaft at 5.05, 5.15 and 5.25 with a 4.65 flat
  - insert holes at 3.9, 4.0 and 4.1
  - laser bore at 6.1, 6.2 and 6.3
  - M8 nut trap at 13.1, 13.3 and 13.5

## Hardware
- NEMA17, 40 or 48 mm long, 5 mm D shaft at least 22 mm long. TMC2209 module with a heatsink.
- MG90S metal gear servo with its round horn. Measure the tab top to horn face. The model assumes 13 mm (`servo_horn_h`); a different value changes `servo_arm_t`.
- 6 in (152 mm) square lazy susan bearing, about 8 mm thick. Measure its hole positions and set `sus_bot_r`, `sus_top_r` and `sus_access`. Defaults: bottom ring holes on the diagonals at r 90, top ring holes on the axes at r 66.
- 608ZZ bearing, M8 x 35 bolt, nylock nut, M8 washer, plus an 8.2 x 12 x 1 shim so the washer only touches the inner race.
- M8 x 60 bolt and nut for each clamp, with a printed or rubber pad on the tip.
- 650 nm 6 mm laser module, sold as under 1 mW. Measure it, because many "<1 mW" modules are 3 to 5 mW. Or use a 5 mm LED in a printed sleeve.
- 6 x 3 mm disc magnet and an SS441A or A1120 hall sensor (A3144 is discontinued).
- Heat-set inserts: about 18 x M3 (5.7 long) and 4 x M4 for the turntable.
- M3 screws: 4 x 8 for the motor, 2 x 12 for the bracket, 3 x 10 for the gear, 4 x 10 for the arm feet, 4 x 8 for the base plate, 4 for the board. 2 x M2 self-tappers for the servo tabs, and 2 for the horn.
- Arduino Nano, 12 V 2 A adapter, 5.5 x 2.1 panel jack, T2A fuse, SS34 reverse diode, rocker switch, toggle for laser arm, LM2596 or MP1584 buck set to 5.0 V, 2N7000, 470 to 1000 uF caps, 90 x 70 perfboard.

## Assembly order
1. Press inserts: housing column bottoms, bracket top, turntable (hub bottom, arm feet, M4 underside), base plate bosses.
2. Bolt the motor to the bracket shelf. Push the pinion on the shaft with the grub on the D flat, 11 mm above the motor face, and tighten it.
3. Put the bracket in the housing. Screw it up through the deck slots, loosely for now.
4. Bolt the lazy susan bottom ring to the deck (M4 bolts from below).
5. Drop the turntable hub through the bearing. Screw the top ring to the turntable through the deck access hole, turning the head to reach each screw.
6. From below, bolt the gear to the hub (3 x M3). Slide the bracket along its deck slots until the gears mesh with a hint of play, then tighten. Glue the magnet in the gear pocket and the hall sensor on the bracket boss.
7. Press the 608 into the bearing arm. Screw the servo into the servo arm from outside, then screw both arms to the turntable.
8. Centre the servo (1500 us), fix the horn to the cradle, and bolt the other side with the M8, shim and nut.
9. Fit the laser (grub screw from below) and the webcam (1/4 in screw or zip ties). Run its USB and the servo and laser leads down the hub bore with a loop of slack.
10. Wire the board on the base plate, then screw the housing onto the plate (4 x M3 from below).
11. Clamp to the table: the plate tail sits on the table edge, and the clamps squeeze the tail and table together.

Maintenance: the base plate comes off with 4 screws. Lift the housing off with the motor and gears still in it, and the electronics stay on the plate. The arms, cradle, servo and laser all come off with screws.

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
| D8 | 2N7000 gate through 100 ohm, 100 k pulldown; drain to laser minus |
| D9 | tilt servo signal through 1 k |

## Laser safety
- Use Class 2 only (under 1 mW), and measure the module before use.
- The firmware turns the laser off when:
  - commands stop for 200 ms,
  - it has been on for 2 s (then a 0.5 s pause),
  - the beam points above level,
  - homing has not finished.
- The laptop asks for the laser only when the target is centred and no person is in the frame.
- The arm toggle cuts the laser power in hardware.
- Do not aim at people, animals, windows or mirrors.

## CAD checks (`cad/test_cad.py`)
All 11 checks pass:
- Every part is one valid solid.
- No overlaps among 20 bodies (190 pairs).
- Pan range 0 to 350 deg and tilt range -45 to +60 deg are clear.
- The gears mesh through 2 tooth pitches at a 37.80 mm centre distance.
- Every part fits the A1 bed and has a flat first layer.
- 21 fit and wall rules hold.
- A USB-A plug and the leads pass through the hub.
- Fastener tool access works.
- Tilt holding torque gives a factor of 3.2 on the MG90S.

Two independent reviews checked the exported files:
- Every STL is watertight.
- STL and STEP volumes agree within 0.02%.
- The assembly STEP has no overlaps.
- No part needs supports.

The firmware and the host script are not compiled or run yet. Calibrate the pan and tilt directions and the servo microseconds per degree on the first power-up.
