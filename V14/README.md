# V14 | Automatic tracking with a laser dot

V14 adds a visible laser dot to the [V13 camera turret](../V13/README.md). Press T and the camera follows printed marker 7. After a steady half-second lock, the turret fires a red dot at the card and scores the hit.

Nothing here has been built or powered. All results come from CAD checks, a controller simulation and app tests.

## Laser rules

- Buy only the module named below. Its label must say Class II and below 1 mW.
- Aim at the printed card only. Put a matte backstop behind it and remove mirrors, glass and glossy surfaces.
- Keep people and animals out of the room area in front of the turret. The person check can miss someone, and it does not look for animals.
- Never look into the beam or point it at a face, a window, a vehicle or an aircraft.
- Turn the laser switch off before anyone moves the card, services the head or opens the turret.

## When the laser can light

The Nano lights the laser only while every condition holds.

| Condition | Enforced by |
| --- | --- |
| Laser switch on the hand controller is on | Switch in the laser power wire |
| Key is seated and homing has finished | Nano |
| Head is level or pointing down | Nano, from its commanded tilt |
| Laptop approved the shot within the last 200 ms | Nano |
| Exactly one marker 7 is visible and the expected dot is well inside it | Laptop |
| No person detected in the last 2 seconds, with a camera check under 0.4 seconds old | Laptop |
| Shot is younger than 400 ms | Nano |

A shot that loses any condition ends at once and does not resume. A 10 kΩ resistor holds the laser off while the Nano starts or is disconnected. A watchdog resets the Nano if its program stalls for 250 ms. Some older Nano bootloaders then stay in a reset loop. The laser stays off in that state, and unplugging USB for a few seconds clears it.

## Play

1. Place the card so its centre is no higher than the laser nose. The laser never fires above level.
2. Start V13's normal sequence, insert the key and wait for READY.
3. Switch the laser on and press T. The turret follows the card.
4. A steady lock of 0.5 seconds fires one shot. Shots are at least 1.5 seconds apart, and three shots end the round.
5. Pull the key fully out and slide it back for three more.
6. Press T again or move the joystick to take over. In manual mode the button still scores. It lights the laser only when the same conditions hold.

The bottom line in the video window shows whether the person check allows the laser and why it is blocked.

## Parts to add to V13

| Part | Price | Notes |
| --- | --- | --- |
| [Quarton VLM-650-03 LPT](https://www.digikey.ca/en/products/detail/quarton-inc/VLM-650-03-LPT/1010454) | C$40.16 | Class II, below 1 mW, 7 × 21 mm. The LPA version is stronger and must not be used. |
| [2N7000](https://www.digikey.ca/en/products/detail/onsemi/2N7000/244278) | C$0.99 | Switches the laser from D5 |
| [Mini toggle switch, SPDT](https://store.qkits.com/mini-toggle-switch-spdt-6a-on-on-451-302.html) | US$2.25, about C$3 | 6 mm bushing. Body up to 8.4 × 13.4 mm |
| 1 kΩ and 10 kΩ resistors, 100 nF capacitor | under C$1 | Same values as V13 uses elsewhere |

The upgrade adds about C$44, so the full turret comes to about C$243 before tax and shipping. V13 alone is C$199.29. The red LED and its 470 Ω resistor are no longer needed in the finished build, but keep them for the circuit test. Prices were checked on 21 December 2026.

## Build

Print one [laser_nose](stl/laser_nose.stl) with its wide end down and one [Panel](stl/Panel.stl). They replace `led_bezel` and `Panel` from V13. Use the same PETG and settings.

1. Wire the driver from the [laser wiring sheet](controller/V14-laser-wiring.pdf). Run its LED test before connecting the laser.
2. Fit the toggle in the new Panel hole. Connect it with two of the three spare Cat6 cores.
3. Feed the laser wires through the barrel where the LED pair ran. Solder and insulate them at the board end, with slack for full pan and tilt.
4. Slide the module into the nose from behind, lens first. It rests on the front lip. Add one wrap of polyimide tape if it is loose. The metal case carries +5 V.
5. Fix the nose with two M2 × 6 self-tapping screws through the long driver holes. The head face stops the module from sliding back.
6. Upload [controller_v14.ino](controller/controller_v14/controller_v14.ino). The V13 and V14 firmware and apps must not be mixed.

[V14.step](V14.step) and [V14_handset.step](V14_handset.step) hold the full assemblies.

## Laptop app

From the `scoring` folder in PowerShell:

    py -3.10 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe -m unittest discover -v
    .\.venv\Scripts\python.exe score.py --port COM4 --camera 0

Replace COM4 with the controller port. The app runs offline and saves no video.

**Line up the dot once.** Set the laser switch on, stay in manual mode, aim at the card and press the button. If the dot misses the yellow cross on the card, move the cross with I, J, K and L until they match. The offset is saved in `aim.json`. A correction past 80 pixels means the module or camera is crooked.

The laser sits 29 mm below the lens. The app uses the 60 mm black marker square to work out where the dot lands at any distance.

The person check uses Google's [EfficientDet-Lite0 model](https://developers.google.com/edge/mediapipe/solutions/vision/object_detector), listed under [Apache 2.0](https://huggingface.co/litert-community/efficientdet), through MediaPipe. If MediaPipe or the model is missing, the game runs with the laser off.

## Checks

| Check | Result |
| --- | --- |
| [Fit](verification/laser_fit.txt) | 42 turret and 6 hand controller solids clear, 101 tilt positions clear, module and screw gauges pass |
| [Controller simulation](verification/controller.txt) | Laser rules checked at every simulated millisecond, with three automatic shots and six ways to lose permission |
| [Firmware compile](verification/compile.txt) | No warnings for the ATmega328P. A stand-in Servo header was used, so compile once in the Arduino IDE |
| [App tests](verification/scoring.txt) | 20 tests, including the compiled controller link and the person model on one sample photo |

Rebuild with `python build/laser14.py`. It reads the V13 STEP files beside this folder.

Measure these on the real build: dot position, module fit, tilt servo load with the heavier nose (estimated margin falls from 2.0 to about 1.9), switch body size, and laser off during reset and upload.
