# SolidCraft model

`laser_tracker_v3.sc` is the current model, rebuilt live in SolidCraft through its MCP server from the sizes in `cad/laser_tracker.py`. `laser_tracker_v3.step` is its STEP export. `laser_tracker_v1.*` is the first, plain version, kept for reference.

v3 look: two-tier round base with a bolt ring, standing on rubber feet. A one-piece hollow U yoke with screw-on side covers hides the servo. The armoured head has a wedge front, a mantlet and a 150 mm ribbed barrel-style shroud. The shroud holds only the Class 2 laser at its tip. The webcam sits in a sight box on top. Everything prints in black PETG.

All 19 bodies match the CadQuery volumes.

Checks run in SolidCraft (`inspect.interference`):
- all 19 bodies at rest: 0 overlaps
- head tilted to -30 deg, the lowest the firmware allows with the long barrel: 0
- earlier versions were also checked at pan 90 and 170 deg and through a full gear tooth

![side](../docs/solidcraft_side.png)
