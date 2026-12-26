# V13 camera game | Check the parts before printing

**Ready for fit tests. Hold the full print and powered motion until the checks below pass.** This build uses a Nano, MG90S, two digital Hall switches and a camera with laptop scoring. The LED is a status indicator. The physical trigger requests a virtual score. Use only the V13 folder.

[Assembly pictures](V13-assembly-guide.pdf) · [Wiring](controller/V13-wiring.pdf) · [Independent review prompt](CLAUDE-REVIEW.md) · [Original parts reference](V13-shopping.html)

## 1. Sort this hardware variant

The shopping sheet and assembly guide show the reference build. The following substitutions describe a kit variant. A matching product name does not prove that a particular unit clears the print.

| Part | Use and decision |
|---|---|
| STEPPERONLINE 42 × 42 × 38 mm, 1.5 A, 42 N·cm, four leads, B0B38GX54H | Keep the existing motor bracket. Verify 31 mm square M3 pattern, Ø22 pilot and connector exit. Measure shaft from the motor face. Compare with the [drive drawing](drive-fit.md) before fitting the pinion. A round shaft or long round shoulder needs a new pinion decision. |
| METALLIXITY 6810-2RS, 50 × 65 × 7 | One for pan. The STEP name hw_NSK_6810 is a dimensional placeholder. Keep the seals. Check both bearing faces for rubbing. |
| uxcell 608ZZ, 8 × 22 × 7 | One for tilt, one spare. Install from inside the right fork. |
| Fgruh M3 × 0.5 button assortment | Sort two 8 mm buttons and five nuts. Check head diameter ≤5.7, height ≤1.65, 2 mm drive. Leave 16 and 25 mm screws aside. Never substitute a longer screw into a blind hole. |
| Zmbroll M2 self-tappers | Six 6 mm and two 8 mm. Check the actual thread, head and pilot on a scrap print before committing. Keep the servo's own centre screw. |
| ELEGOO Rapid PETG, black, 1.75 mm | Two 1 kg rolls cover the initial tests. The prior slice estimated 2.41 kg including supports. Slice the full set before starting and allow about 410 g more plus failed prints if that estimate holds. |
| Five-minute two-part epoxy | Dry-fit the magnet and check polarity before bonding. Keep epoxy off bearing seals, lenses and connector contacts. Allow full cure per the product label. |

**Count separately.** V13 calls for M3 socket caps in lengths 6 / 8 / 10 / 20 mm, quantities 4 / 26 / 5 / 2 respectively, in addition to the two buttons. Check the M3 × 6 flat-point grub screw, 31 M3 heat-set inserts (Ø4.2 × 5), M8 × 1.25 × 35 hex bolt, nylon locknut and Ø16 × 1.6 washer. The button assortment does not establish socket-cap clearance. Test the inserts and pilot depth on scrap. Confirm the two Ø6 × 3 N52 magnets and secure enclosure of both before use.

## 2. Verify the ABRA hardware

| Group | Bench check before committing |
|---|---|
| MG90S | Body fits a 23.6 × 13 mm pocket. Confirm 27.8 mm ear spacing, horn face 13 mm from the mounting plane and screw access. Centre the servo before attaching the horn. |
| GK-AMO-AJOY and 16 mm normally open trigger | Compare to the 34 × 26 mm board, available lands, pin exit and full stick sweep in [controls-fit](controls-fit.md). Centre the stick under the panel opening before bonding. |
| ARD-NANO, BRD-7X9-DS-BK, 965-POLOLU and FH-1X20 headers | Confirm classic 5 V Nano, data cable, board 90 × 70 mm with mounting centres 82 × 62 mm. Trial-stack the sockets and verify USB access. Check copper clearances at mounting screws. |
| 1N5822, LED-5R, four 10 kΩ, 1 kΩ, 470 Ω, 100R25, 220R25 and two CM104 | Compare polarity, values and locations with the [controller guide](controller/README.md). Confirm the LED fits the bezel. Check the moving lead bundle. Male jumpers are useful for signals on the bench. Use the specified power conductors and flexible moving leads. |
| DC-1203-2.1, CON-DC-PJ-2.1, CT-105-BLACK | Check panel cutout, thread length, polarity with the meter and strain relief. Confirm actual 5 V regulator, TMC2209 board revision and pin orientation, protective fuse and switch ratings against the wiring guide before power. The reference diagram assumes Watterott v2.x. Check holder and fuse type together if using an inline substitute. |
| Home and reload sensors | D6 and D12 require active-low digital switching. The dock's modeled Hall body is 1.7 × 4.2 × 3.4 mm. A complete SENS-M-10 module cannot occupy this pocket. An A1302 analog output is incompatible with this digital interface. Verify part marking, pinout, logic and release distance at both locations. For a module, measure its board, sensing point and cable exit, then redesign and retest its mount before printing the dock or bracket. |
| Camera | The [stock saddle](head-fit.md) reserves 25 × 8 × 4.8 mm for the 5733 board. A finished webcam needs a separate mount. Get width, height, depth, lens offset, attachment, cable bend and mass first. Use an external stationary webcam only to test image capture and scoring. Keep automatic motor tracking disabled until the camera moves with the head and mapping is checked. |

## 3. CAD and assembly order

1. Open [V13.step](V13.step), [Handset.step](Handset.step) and [axle_spacer.step](axle_spacer.step) in millimetres. Section through the pan axis and tilt bolt. Hide hardware placeholders to inspect pocket walls, cable exits and tool access. Leave scale at 100%. Do not print the complete STEP.
2. First print [6810_hub](fit-test/6810_hub.stl), [6810_seat](fit-test/6810_seat.stl), [short_screw](fit-test/short_screw.stl), the [pinion](stl/pinion.stl) and [spacer](stl/axle_spacer.stl). The short screw checks clamp threads. The hub is Ø49.8 and the seat Ø65.2. Reject binding, rocking, seal drag or a pinion that needs force. Adjust local compensation only. Print the spacer flat, chamfer up, five 0.2 mm layers, solid, then measure 1.00 ± 0.05 mm.
3. Print one of each [stl](stl/) part and two of each [clamp](clamps/) part, counting usable trials above once. Keep clamp thread orientation. Fit the motor and home sensor before the deck. Start around 38 mm drive centre distance. Turn through the entire mesh by hand with cables disconnected before setting the grub screw. Follow [drive-fit](drive-fit.md) for shimming, bearing installation and bolt access.
4. Fit the head and axle following guide pages 13–16. Fit the dock before closing the base. Route cables with slack through the full intended range. Check both Hall transitions and ten key removals and insertions before final bonding. Inspect clamp seating and cable pinch with power off. Follow the staged [commissioning sequence](controller/README.md). Stop on binding, lost home, brownouts or heating.
5. Change the generator when a dimension fails. Use [drive11.py](build/drive11.py) for the pan seat and pinion, [head11.py](build/head11.py) for the camera and servo, [controls11.py](build/controls11.py) for the dock and joystick, [make.py](build/make.py) for PCB envelopes and [spacer.py](build/spacer.py) for the axle spacer. Rebuild in a clean copy. The generator overwrites STEP, STL and verification meshes. Repeat the relevant fit test with the actual part.

## 4. Check measured values

From V13 run `python verification/kit_fit.py` with NumPy for the bearing and pinion reference checks. Add only groups actually measured. Example values below are illustrative.

```sh
python verification/kit_fit.py --button 5.7 1.65 8 --shaft 5 4.6 4.2 24 --bag 6 2 5
```

Button inputs are head diameter, head height and under-head length. Shaft inputs are diameter, distance from flat to opposite tangent, end of the round shoulder from the face and total projection. Bag counts are M2 × 6, M2 × 8 and M3 nuts. These are conservative review thresholds, not vendor tolerances. Flag heads outside Ø5.4–5.7 × 1.4–1.65 and shafts outside Ø4.98–5.02, 4.45–4.60 across the flat, 0–4.2 shoulder and 23.5–24 projection for manual review. Confirm actual flat orientation and grub contact. Passing the screen does not measure parts, predict torque or qualify the build.
