# SolidCraft model

`laser_tracker_v1.sc` is the same tracker rebuilt live in SolidCraft through its MCP server, from the sizes in `cad/laser_tracker.py`. `laser_tracker_v1.step` is its STEP export.

19 bodies: the 11 printed parts plus stand-ins for the NEMA17, its shaft, the lazy susan, MG90S, 608 bearing, M8 bolt, webcam and laser module.

Printed-part volumes match the CadQuery model (pan gear 0.65% lower, because SolidCraft's gear tool reaches the 0.9 addendum through a -0.1 profile shift).

Checks run in SolidCraft (`inspect.interference`):
- all 19 bodies at rest: 0 overlaps
- tilt -45 deg and +60 deg (cradle, webcam, laser against arms, servo, bearing, bolt, turntable): 0
- pan 90 deg and 170 deg (whole upper assembly against housing, bracket, clamps, pinion, lazy susan, shaft): 0
- gear mesh through one full tooth in 1/8-tooth steps (pan gear 0.75 deg, pinion -3 deg): 0

![iso](../docs/solidcraft_iso.png)
