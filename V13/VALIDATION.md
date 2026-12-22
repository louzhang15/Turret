# V13 verification record

## Reliability revision

A clean build from the included V10 inputs and V13/build produced 28 STLs, V13.step, Handset.step and axle_spacer.step. Geometry checks were repeated against those outputs. The scoring app and controller now agree on the control mode at each heartbeat. Duplicate cards and images older than 150 ms cannot score. A failed or stale camera frame disarms tracking. Loss of the printed marker alone requests a hold.

The Canadian list now budgets C$199.29 before tax and shipping, including the 12 V 3 A adapter. The release test checks all 53 line totals, destination links across formats, file counts and the printed power labels. It cannot check live availability or polarity. Confirm centre-positive before using the adapter. The regulator and provisional fuse remain at 2 A. Check temperature, peak current and polarity on the bench.

## Original V13 design and repeated tests

V13 changes four printed parts from V12: dock, Reload_key, key_cap and axle_spacer. It also replaces the regulator, fuse holder, key contact and handset cable. All checks below were run again on the finished V13 files on 21 December 2026, after three separate reviews of the fit, the electronics and the documents. No hardware was built or powered.

The reviews led to these corrections. The key cap screws now bite in full plastic, a nib holds the magnet with 0.1 play, and the wall under the sensor pocket is thicker. The axle spacer is 11.5 wide with a chamfer that clears the bolt head fillet. The controller now homes from the whole 10 degree start window. V12 firmware fails this in simulation when it starts on the negative side.

| V13 item | Observed result |
|---|---|
| Magnetic key | 2.70 gap between magnet and Hall envelope, blind floor intact, full bite around both cap screws, cap clear at 51 offsets, sensor and lead corridor clear |
| Printed axle spacer | Bore 8.30, outside 11.50, thickness 1.00. Matches the 1.00 gap of the five shims it replaces. 49.8 mm² contact on the inner race side |
| Board holes | Four fuse holder and three regulator gauges clear the modelled board. Copper and lead positions are unchecked |
| Handset cable | Ø6.2 cable gauge passes both Ø6.7 guides |
| Homing | 11 simulated start angles from −10 to +10 degrees reach home. Calculated sensor window is 13 to 16 degrees each side of centre, so HOME_OFFSET is 14 until measured |
| Filament | 2,410 g sliced with supports, 2,290 g without, including the three fit tests |

The switching distance is calculated from an ideal magnet and the published sensor thresholds. It has not been measured. The axle spacer is not a separate solid in V13.step. Print it from stl. The printed spacer has not been tested for creep under clamp load.


The files in verification contain the executed logs. Dimensions are millimetres. V10 was preserved. The build maps its STEP solids to named regression meshes by bounds. Unchanged components retain their V10 meshes. Revised components use tessellated CadQuery solids.

| Test | Observed result |
|---|---|
| STEP reimport | Handset 5 and assembly 42 valid solids. Maximum sorted volume discrepancy against meshes below 0.06% |
| Print meshes | 28 closed single solids with paired edges, including three samples |
| Hand controls | 10 static pairs and 169 modeled stick attitudes clear |
| Main assembly | 861 static pairs, 91 tilt attitudes for each moving part, 6,555 pan comparisons and 121 gear positions passed |
| Clamps | 100% of both 692.23 mm² jaw seats covered, housing clearance above 2.33, tabletop 15–50 in 1 mm increments and 153 screw positions each side passed |
| Cable and key | Ø4 servo path clearance to yoke 0.972, USB gauges clear, 81 key withdrawal positions clear. Two Ø6.5 guide gauges passed separately |
| Frame model | Independent rerun and final assembly rerun gave 0.23477 mm opening at assumed 100 N per clamp, projected 2D model at 1 GPa, 133,509 elements. No physical load rating |
| Tilt model | Estimated static 0.334 kgf cm and 2.014 assumed stall-to-demand ratio with 15 g camera and 3 g LED hardware allowances, 0.56 kgf cm additional demand and 1.8 kgf cm assumed stall. No continuous torque or temperature guarantee |
| Firmware | Arduino CLI full Nano link with Servo, 5,674 flash bytes and 358 bytes of static RAM. Native controller return code 0 |
| Scoring | 14 tests passed, including the compiled serial pipeline, no skips |

## LED checks from V12, repeated

The LED insertion test checked 41 bezel offsets, flange and lens allowances, driver clearance and two Ø1.9 insulated splice envelopes. Two Ø1.3 gauges fit through the hub beside Ø5 USB and Ø4 servo gauges. See led_fit.txt. Confirm insulation and wire length on the bench. Estimated tilt margin fell from 2.21 to 2.014. Actual cable drag is unknown. Measure the real assembled head and check temperature and holding behaviour.

The native simulation covers manual override, key removal, timeout and lock lighting. The 14 host tests include the serial fixture and display. The marker_loop test requires pdftoppm and OpenCV. It detects the black 60 mm square inside the 80 mm target on p. 24 and converges from nine simulated offsets with ideal pixel feedback. Camera buffering, actual control direction, tracking stability, brightness and hardware response remain untested.

The final integrated log is combined.txt. See drive.txt for the shoulder and axial stop tests and bearing_check.txt for printed gauge sizes and a sweep of 121 gear phases per centre distance. At 37.45 mm the gear cross-sections overlap. At 37.60, 37.65, 37.80, 38.00 and 38.35 mm there was zero measured overlap. Use the bracket slots as described in drive-fit.md. These checks do not determine backlash or torque under load. Three independent design reviews covered drive, controls and head. Their scripts run separately against the original input. The final combined run covers all changes. Collision sampling tests discrete positions with numerical tolerances. It cannot certify real mating, dynamic cable strain, printed strength, thermal behaviour, wire terminations, driver settings or camera focus. Internal bearing details, individual electronic leads and most fasteners are represented by dimensions or separate gauges, not complete purchased-part CAD. Verify real race retention, pad and gear clearances and off-axis stability under load.

## Sealed bearing substitution

The Uxcell 6810-2RS substitution leaves CAD geometry unchanged. The sealed_fit.py test imports V13.step, excludes the matching reference solid and tests the replacement against the surrounding parts. Both the nominal envelope and a gauge enlarged by 0.09 mm radially on both interfaces had zero interference. Both shoulder contact regions passed. The seller does not dimension the seals, so the physical seal contact and running torque remain unverified. The bearing_check.py gear and coupon tests were also repeated. The remaining logs apply to the unchanged hardware geometry and software.

## Canadian shopping revision

Updated the driver allowance to 25.4 × 25.4 × 32. Rebuilt and reran STEP import, print checks, combined geometry, bearing and sealed envelope checks. Controller, scoring and frame checks were repeated for this release. purchase_fit.py also tested a 15 × 25 × 32 driver allocation, both guides with a Ø6.2 cable, six resistor spaces, the axial diode and a spare ceramic capacitor location. See purchase_fit.txt. The 32 height allows 3 for the board, 13 for the supplied heatsink and 16 for socket and pins. Verify actual stack and pin access, bypass placement by the sensor, lead bends, soldering, driver cooling and printed material performance on the bench. No electrical layout, thermal or physical quality certification is implied.

## Bracket screws and wiring

The new DIY CNC 20479-8-W screws fit the existing geometry. See bracket_fit.txt for the 62 sampled placements. The two-sheet PDF uses the Watterott v2.x top view. The generator checks the Nano pin constants, pull-up modes, enable polarity and 1/16 stepping assumption against the sketch. Compare actual board markings and verify the motor winding pairs before connecting. The power sequence, 2 A fuse choice, servo peak current, thermal performance and electrical operation still need verification with physical hardware. The firmware does not implement a normal shutdown command.

## Illustrated guide access checks

The assembly_access.py script uses the saved meshes and a separate outside-in bolt gauge. See assembly_access.txt for the 608 entry, head with horn, bare servo entry, centre driver access, rear nut and washer insertion, bolt insertion, socket, cover, carrier and Hall wire checks. The new axle_path.py checks the outside-in stack against the rebuilt mesh and sweeps each insertion segment. The bracket_access.py gauges clear at ±10.429° across the continuous 3 mm adjustment with the yoke off. The Hall route cleared vertical insertion at 26 positions and has 3.2 mm nominal vertical separation from the gear. A 16 × 8 plug cleared the route and bracket at 31 offsets. These tests exclude actual solder joints, bypass capacitor, wire stiffness and magnetic switching distance. Checks assume a 7.90 mm effective shank and the specified hardware envelopes. No tool swing, physical engagement, screw tightening force, bearing preload or wire flex is certified. The 80 mm marker on page 24 decoded as ArUco ID 7 in a rendered-page check.

## Rebuild

The STEP and the four changed parts come from a fresh build. Unchanged parts keep their earlier meshes, and the fresh build matched their volumes within 0.001%. build/make.py includes the spacer. Running build/spacer.py separately refreshes its STL and STEP exports. The original [V10 geometry](build/inputs/V10/) is bundled inside the build directory. The print test scans only `stl/`, `clamps/` and `fit-test/` so the nine input meshes are excluded.

Use Python 3.10 with CadQuery 2.7.0, NumPy, manifold3d, SciPy and scikit-fem. Keep `V13/build/inputs/V10/` intact. Run the following from the directory containing `V13/` without Python optimisation. Use a separate copy for a custom build so the supplied test record stays intact.

    python V13/build/head11.py
    python V13/build/drive11.py
    python V13/build/controls11.py
    python V13/build/bushing.py
    python V13/build/make.py
    python V13/build/spacer.py
    cd V13
    python verification/step_check.py
    python verification/print_check.py
    python verification/check.py
    python verification/bearing_check.py
    python verification/sealed_fit.py
    python verification/purchase_fit.py
    python verification/assembly_access.py
    python verification/axle_path.py
    python verification/bracket_access.py
    python verification/generate_wiring.py
    python verification/frame_check.py
    python verification/led_fit.py
    python verification/marker_loop.py
    python verification/key_fit.py
    python verification/spacer_fit.py
    python verification/release_check.py
    arduino-cli compile --fqbn arduino:avr:nano controller/controller_v10

The diagram generator uses ReportLab, pypdf and Arial, or Liberation Sans where Arial is missing. The controller_v10 folder and V10 telemetry prefix are retained. Use the V13 folder on both ends. See scoring/README.md for dependencies, then run python -m unittest discover -v from scoring.

The Windows controller test used the following from controller with Clang and LLD.

    clang++ -std=c++11 -shared -O2 -Itests -ffreestanding -nostdlib -fno-stack-protector -fuse-ld=lld "-Wl,/noentry,/nodefaultlib" tests/windows.cpp -o check.dll
    python -c "import ctypes,pathlib; assert ctypes.CDLL(str(pathlib.Path('check.dll').resolve())).run_test()==0"

No hardware was connected or flashed.
