# Marker-tracking camera turret

This is a 3D printed tabletop turret for a camera target game. It clamps to a table, turns and tilts a small camera, and follows a printed target card. The player aims at the card, presses a button and scores points on a laptop.

It is meant to be printed and assembled at home from C$199.29 of listed parts, before tax and shipping. It fires nothing. The light on the nose is a red LED, and the "laser beam" is drawn on the laptop screen.

**Newest version: [V13](V13/README.md)** | [Assembly guide](V13/V13-assembly-guide.pdf) | [Parts list](V13/V13-Canada.xlsx) | [Wiring](V13/controller/V13-wiring.pdf) | [Firmware](V13/controller/README.md) | [Game app](V13/scoring/README.md)

## What it does

| Function | How it works |
|---|---|
| Turn and tilt | A stepper motor pans about 145° each way. A servo tilts from 20° down to 30° up. |
| Manual aiming | A wired hand controller has a joystick for movement and a button for scoring. |
| Target following | Press T on the laptop and the turret keeps one printed marker, number 7, centred in the camera view. It follows no other object. |
| Lock light | The red LED turns on when the marker is centred. |
| Scoring | Pressing the button uses one attempt. It scores when the on-screen cross is on the marker. |
| Reload key | Each round has three attempts. Pulling out the magnetic key and putting it back restores them. |
| Homing | At startup the turret finds its centre position with a magnet and a sensor. |
| Stopping | Following stops moving if the marker disappears or a second one appears. Moving the joystick takes over at once. |
| Table mounting | Two printed clamps hold tabletops 15 to 50 mm thick, with no drilling. |

## How it fits together

1. The camera sends video to the laptop over USB.
2. The laptop app finds the marker and sends small movement commands to an Arduino Nano.
3. The Nano drives the motors, reads the hand controller and key, and reports each button press.
4. The laptop shows the video, the drawn beam, the attempts left and the score.

## Status

The V13 design passes its fit checks, controller simulation and scoring tests on a computer. It has not been built or powered yet. Read the [V13 notes](V13/README.md) and [test record](V13/VALIDATION.md) before buying parts.

Use printed target cards on a stand, never a person. Keep hands and faces away from the moving head.

---

## Rebuild the game

Keep the V10 input folder beside V13. Use [the rebuild instructions](V13/VALIDATION.md) to regenerate all 28 print files and the three STEP files. If you have already printed V13, no new prints are required. Update the Nano firmware and camera app together. Confirm centre-positive polarity on the new 3 A adapter before use.

## Earlier version: v4 laser-dot tracker

The folders below belong to the older v4 design, which used a different camera program and a real Class 2 laser dot. V13 does not use them.

A table-clamped camera pan-tilt head. A laptop runs YOLO on the webcam image. An Arduino Nano turns the head with a NEMA17 (pan) and an MG90S servo (tilt). It switches on a Class 2 laser dot when the target sits in the image centre.

![assembly](docs/assembly_iso.png)

| Folder | What |
|---|---|
| `cad/laser_tracker.py` | Parametric CadQuery model. Every size is in `P` at the top. |
| `cad/test_cad.py` | 11 CAD checks: `python test_cad.py` |
| `cad/render.py` | Redraws `docs/assembly_iso.png` |
| `exports/step/` | One STEP per part, laid in print orientation. Opens in SolidCraft and SolidWorks. |
| `exports/laser_tracker_assembly.step` | All parts and hardware stand-ins in place |
| `exports/stl/`, `exports/3mf/` | Print files for Bambu Studio |
| `firmware/laser_tracker/` | Arduino Nano sketch (needs AccelStepper) |
| `host/track.py` | Laptop YOLO tracker |
| `docs/build_notes.md` | Printing, hardware, wiring, assembly and safety |

To regenerate the files: `pip install cadquery`, then `cd cad`, `python laser_tracker.py` and `python test_cad.py`.
