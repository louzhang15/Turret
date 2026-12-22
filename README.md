# Laser-dot tracking turret

**Newest version: [V13 camera game](V13/README.md)**, with its [assembly guide](V13/V13-assembly-guide.pdf), [parts list](V13/V13-Canada.xlsx) and [wiring](V13/controller/V13-wiring.pdf). Everything below describes the earlier v4 design.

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
