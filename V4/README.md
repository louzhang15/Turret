# V4 · Archived laser-dot tracker

For the current camera game, see [V13](../V13/README.md). All paths below are relative to this folder. The [SolidCraft archive](solidcraft/README.md) includes the V4 assembly and earlier models.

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
