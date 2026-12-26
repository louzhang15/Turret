V13-bubble Editable Parametric CAD Build Scripts
================================================

These Python (CadQuery 2.7 / OCCT 7.8) scripts rebuild V13_bubble.step,
Handset.step, axle_spacer.step, categorized STLs, and all 8 fit-test coupons.

Prerequisites:
  - Copy the preserved V10 baseline inputs folder from the GitHub repository:
      Turret/V13/build/inputs/V10  -->  cad/build/inputs/V10
  - Run with Python having cadquery>=2.7.0, numpy, trimesh, manifold3d:
      python make_bubble.py

Key Parametric Files to Edit When Your Bubble Gun Arrives:
  - cradle_parametric.py:
      GUN_BODY_W = 58.0   # Caliper width across clamping zone (mm)
      GUN_BODY_L = 165.0  # Overall body length (mm)
      GUN_BODY_H = 50.0   # Body height above cradle resting plane (mm)
      BOTTLE_DIA = 52.0   # Bubble solution bottle outer diameter (mm)
      BOTTLE_DROP = 50.0  # Bottle drop below cradle top (clears yoke Z=22!)
      PAD_THICK = 2.0     # Protective rubber/EPDM pad thickness per jaw (mm)
      CG_SHIFT_Y = 0.0    # Fore/aft CG offset (-25..+25 mm)
  - bubble_head.py:
      BRIDGE_Z = 152.0    # Raise if your bubble gun exceeds ~65 mm above rail
  - hall_carriers.py:
      SENSM10_LEN/W/H = 32.0 / 14.0 / 10.0  # Update after confirming Hall PCB rev
