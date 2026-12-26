# V13 · Marker-tracking camera turret

A 3D-printed tabletop game with a wired joystick, a USB camera and a magnetic reload key. Aim by hand or let the camera follow a printed target. You get three attempts to line up the crosshair and press the score button.

**[Claude CAD instructions](V13/CLAUDE-CAD.md)** · [Hardware fit checks](V13/BUILD-REVIEW.md) · [Independent review](V13/CLAUDE-REVIEW.md)

For CAD work, use the current `main` branch. The versioned print kit below predates these review instructions and the interactive viewer generator.

**[Download the V13 print and build kit (ZIP, 30.7 MiB)](https://github.com/louzhang15/Turret/releases/download/v13.0.0/Turret-V13.zip)** · [Release notes](https://github.com/louzhang15/Turret/releases/tag/v13.0.0)

Extract the ZIP and open `START-HERE.txt` for the print checklist. The kit includes the STL and STEP files, assembly guide, parts list, wiring diagrams, firmware, camera app and target card.

[**Build guide**](V13/V13-assembly-guide.pdf) · [Canadian parts list](V13/V13-Canada.xlsx) · [3D assembly](V13/V13.step) · [Wiring](V13/controller/V13-wiring.pdf) · [Game setup](V13/scoring/README.md)

![V13 CAD views showing the table clamps, joystick and score button, USB camera, tilt pivot, rotating base, red LED and side-loading key](V13/images/v13-overview.png)

**Build status** — The CAD, firmware and scoring software have passed [computer-based checks](V13/VALIDATION.md). Physical assembly and powered operation remain unverified. The pictures are CAD renders and simulated game screens.

## Play a round

1. **Set up the card.** Print [marker 7](V13/scoring/marker-7.svg) at 100% scale. The square measures 80 mm including its white border. Mount it flat on a stand and keep people clear of the moving head.
2. **Aim.** Wait for `READY`, insert the key and move the joystick. Press **T** in the camera window to follow the card. Moving the joystick takes back manual control.
3. **Score.** Press the orange button when the yellow crosshair is on the marker. Each valid press spends one attempt. A hit earns one point.
4. **Reload.** Pull the key fully out of its side dock and slide it back in to restore three attempts. Press **Q** or **Esc** to quit.

![Simulated V13 display. Left, the camera follows an off-centre card with three attempts available. Right, a centred button press earns the first point and leaves two attempts.](V13/images/v13-round.png)

On the left, the red line follows the detected card while the crosshair is still off target. On the right, the player has centred the card and scored. **The crosshair determines the hit.** The line is drawn on the laptop. The physical red LED lights on centre lock and flashes on a manual attempt. V13 has no laser or projectile mechanism.

## V14 laser upgrade

[V14](V14/README.md) adds a real red dot to V13. The camera follows printed marker 7, holds a steady lock for half a second and then lights a Class 2 laser on the card for up to 0.4 seconds. Each shot uses one of the three attempts.

The laser stays off when a person is detected, the card is lost or duplicated, the key is out, or the head points above level. It adds about C$44 of parts and two printed parts. V14 has passed computer checks only, like V13.

## Bubble machine

[The bubble machine](Bubble-machine/README.md) is a separate design with a round head and no laser. It follows the same printed card and blows bubbles toward it. The folder has the 3D model, print files and [parts list](Bubble-machine/PARTS.md). It is CAD only so far, and its ESP32 code is not written yet.

## How it works

The USB camera sends video to the laptop. OpenCV finds the corners of ArUco marker 7 and measures how far its centre is from the crosshair. In follow mode, the app sends small pan and tilt commands over USB to an Arduino Nano.

![Exploded CAD views. The turntable sits over a bearing, gears and stepper motor. A Hall sensor in the side dock detects a magnet sealed in the reload key.](V13/images/v13-mechanics.png)

| Component | Role |
| --- | --- |
| Pan drive | A NEMA 17 stepper turns the base through a 4∶1 gear reduction. Firmware limits travel to 145° either side of centre. |
| Tilt pivot | An MG90S servo moves the camera from 20° down to 30° up. |
| Magnetic key | A Hall sensor in the dock detects the sealed magnet. The Nano restores attempts after removal and reinsertion. A separate sensor establishes pan home at startup. |
| Camera and controller | The app checks alignment when it receives a button press. Tracking alone never awards points. |

If the card disappears or a duplicate appears, the app asks the head to hold position. Following can resume when one card returns. If the camera feed fails or a frame is older than 150 ms, press **T** to re-enable following after recovery. The Nano independently leaves follow mode after 200 ms without commands.

## Build V13

**Estimated parts cost is C$199.29** before tax and delivery, assuming you have a laptop, a printer and basic tools. Check current prices and shipping before ordering. Allow at least **236 × 220 × 214 mm** of usable print space plus slicer margins. The reference slice uses about **2.41 kg of PETG** including supports and test prints.

| Step | Files and instructions |
| --- | --- |
| 1. Check fit and cost | [Build notes](V13/README.md) · [Parts and suppliers](V13/V13-Canada.xlsx) · [Printable fit tests](V13/fit-test/) |
| 2. Print and assemble | [Illustrated guide](V13/V13-assembly-guide.pdf) · [Print one of each main part](V13/stl/) · [Print two of each clamp part](V13/clamps/) |
| 3. Wire and calibrate | [Wiring diagram](V13/controller/V13-wiring.pdf) · [Nano setup](V13/controller/README.md) · [Firmware sketch](V13/controller/controller_v10/controller_v10.ino) |
| 4. Start the game | [Camera app and controls](V13/scoring/README.md) · [Target card](V13/scoring/marker-7.svg) |

Before connecting power, confirm the 12 V adapter is centre-positive. Check magnet retention, clamp grip and cable movement with power disconnected. Follow the commissioning sequence on page 22 of the guide.

## Design files and versions

- **[V13](V13/)** is the current game. Open the [turret](V13/V13.step), [handset](V13/Handset.step) and [axle spacer](V13/axle_spacer.step) in a STEP viewer.
  The [CAD inputs](V13/build/inputs/V10/) needed to [rebuild V13](V13/VALIDATION.md) are included in the build folder.
- **[V14](V14/README.md)** is the laser upgrade for V13. It has its own firmware, camera app, two prints and STEP files.
- **[Bubble machine](Bubble-machine/README.md)** is the card-following bubble machine. It shares only the printed card with V13.
- **[V4](V4/README.md)** is the archived design. Its CAD, print exports, firmware and host software are separate from the V13 build.
