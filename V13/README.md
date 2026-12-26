# V13 | Magnetic key and lower cost

[Check the alternate hardware kit and print order](BUILD-REVIEW.md) · [Claude CAD task](CLAUDE-CAD.md) · [Independent review](CLAUDE-REVIEW.md)

V13 is a tabletop camera turret for a target game. It follows one printed marker or is aimed by joystick, and the player presses a button to score. The laptop shows the video, a drawn beam and the score. See the [project README](../README.md) for the full list of functions.

Start with the [30-page illustrated guide](V13-assembly-guide.pdf). **From a finished V12, print only dock, Reload_key, key_cap and axle_spacer.** The other 24 print files are unchanged, and V13_guide is the V12 guide under a new name. Fit the LED after step 11 and before adding the camera. See p. 27 for the nose, p. 28 for tracking and pp. 29–30 for wiring.

Open [V13.step](V13.step) and [Handset.step](Handset.step) separately. The [axle spacer](axle_spacer.step) has its own editable STEP file. Print only the STL files in [stl](stl/), [clamps](clamps/) and [fit-test](fit-test/). The [V10 source geometry](build/inputs/V10/) is included for CAD rebuilds. Upload the V13 firmware even if V12 firmware is already on the board. This revision fixes homing and reports the control mode in each heartbeat. Pair controller/controller_v10 with the included V13 scoring app. Older firmware cannot track.

**Controls** — Wait for READY and insert the key. Focus the video window and press T to follow a single printed marker 7. A missing or duplicate marker holds motion. Following can resume when one reappears. Use T or move the joystick to take over. Press the physical button to score. Remove and reinsert the key for three more attempts. Q exits. Disconnect power before servicing.

**Light** — The [20° red LED](https://www.kingbrightusa.com/images/catalog/SPEC/WP7113LSECK-J3.pdf) indicates centre lock and flashes on a valid manual attempt. Its broad light may be hard to see on a distant surface. The beam is drawn on the laptop. No laser, projectile or automatic shot is fitted.

**Reload key** — The key now holds a sealed magnet that a Hall sensor reads through the dock wall. It has no wires, plug or contacts. Pull it fully clear of the dock to reload. Never leave the magnet loose or exposed.

## View and revise the CAD

Open [V13.step](V13.step) and [Handset.step](Handset.step) in a CAD viewer. For offline interactive views, install NumPy and trimesh 5.2.2, then run `python V13/verification/preview.py ../V13-view` from the repository root. Open the generated HTML files in a WebGL browser. Drag to orbit and scroll to zoom. Select a part to isolate it. Explode separates the parts for inspection only. These previews use the saved verification meshes, omit the table and show the axle spacer inside the modeled fastener stack. Slice the separate [spacer](stl/axle_spacer.stl) for fabrication.

To have Claude revise the design, give it the V13 folder including build/inputs and [the CAD task](CLAUDE-CAD.md). Use a working copy and keep trial parts separate. Check the [alternate hardware guide](BUILD-REVIEW.md) before the full print.

## Before spending money

See [Canadian parts list](V13-shopping.html) or [editable workbook](V13-Canada.xlsx). The C$199.29 estimate compares with C$313.86 for V12. It relies on several sale prices, and it includes one sealed bearing and one [DIY CNC Canada screw pack](https://diycnc.ca/product/hex-drive-button-head-cap-machine-screw-304-stainless-steel-m3/?attribute_finish=Original&attribute_length-pcs=M3%20x%208%20-%2020%20PCs). Select Original, M3 x 8 - 20 PCs, SKU 20479-8-W. Fit two screws and keep the other eighteen. It excludes tax and delivery and assumes a laptop, two free USB ports, printer and basic electronics tools. Confirm exact variants, lead lengths, pack sizes and prices before ordering.

1. **Use one Uxcell 6810-2RS, 50 × 65 × 7 mm.** The previous NSK 6810 prints carry over unchanged. This revision uses two circular seats and a gear with an integral retaining lip. If upgrading from the original square-bearing version, replace pan_housing, turntable2 and pan_gear as a matched set. Print both 6810 test rings first. See the [drive guide](drive-fit.md) for tolerances and installation.
2. Check for at least 236 × 220 mm of usable bed space, 214 mm of height and extra room for your slicer's print margins. Print at 100% in mm. Inspect supports, especially inside the head, housing, clamp pockets and key. Print one short screw sample and one nut first. Test the pinion, insert pilots and cable guides before committing the large prints.
3. For a new build, print one of each of the 21 files in stl and two of each of the four clamp models. The guides are PETG. Keep the custom clamp threads unmirrored. The full set, sliced with supports and the three fit tests, came to about 2.41 kg, so plan on three 1 kg rolls. Your slicer settings will change this figure.
4. For older builds compare the complete V13 print set, especially the round bearing seats, bracket channel and deck access hole.

## Purchasing revision

The 53 shopping lines include the LED, 470 Ω resistor, flexible wire, heat shrink and two extra screws. Confirm shipping across suppliers, especially for small orders. The [Watterott kit](https://spool3d.ca/watterott-tmc2209-stepper-driver-kit/) needs its own pin layout and heatsink. Its STEP allocation is now 32 mm tall. The power adapter is external. The parts are spread over multiple sellers, so check delivery before ordering. The 7 ft Cat6 patch cable, with both plugs cut off, is the stationary hand control lead. Its jacket must measure 6.2 mm or less. A second one supplies signal wire. The ABRA DC-1203-2.1 restores 12 V, 3 A supply capacity. Confirm the unpublished polarity before ordering and meter the plug for centre positive before use. Keep the provisional 2 A fuse and check actual load current. The RECOM regulator remains limited to 2 A.

The list uses Sunlu and Standard Line PETG at 1.75 mm. Print the fit tests and all bearing-fit parts from one brand. Refill rolls need the reusable spool. Print and inspect the test pieces with your machine and spool, and check the clamped assembly for creep under supervision before use. The original stiffness model remains an estimate.

## Assembly and commissioning

Use the [two-sheet wiring diagram](controller/V13-wiring.pdf) with the [harness and setup guide](controller/README.md). Confirm the board matches the Watterott v2.x top view before soldering.

- [Pan drive and tilt axle](drive-fit.md) covers bearing access, insert depths, the revised shaft flat and M8 stack. Use button heads for the bracket. Test rotation before attaching the drive.
- [Camera and servo](head-fit.md) covers the removable saddle, screws, optical alignment, cable exit and horn. Verify the ear spacing and horn plane on the actual MG90S variant.
- [Controls and guides](controls-fit.md) covers joystick placement, the magnetic key, nut seats, cable guides and strain relief. The two printed guides replace the rubber kit.
- [Power and wiring](controller/README.md) covers pin assignments, isolated servo supply, common signal ground, startup and calibration. The four electronics solids are allocation volumes. Drill the 90 × 70 board to the 82 × 62 pattern only after confirming copper and solder clearance. Drill the fuse holder and regulator holes listed on p. 19 of the illustrated guide. Reserve space for terminals, capacitors, USB overhang and bends. Verify the power jack rating, lead lengths and fuse before connecting power. Check actual cable sweep by hand with both drives disengaged. Secure the home magnet against removal. Keep children away from loose magnets and moving parts.
- [Scorekeeper](scoring/README.md) covers camera, serial setup and the marker. Use the included controller and scorekeeper together. Check that the key sensor switches before use. Confirm release, press, depletion and reload on the bench.
- [Validation and rebuild](VALIDATION.md) explains which results are simulated. A supervised physical build and test remains necessary before competition use.
