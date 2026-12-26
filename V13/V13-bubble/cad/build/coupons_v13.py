"""Generate quick-print V13-rev fit-test coupons for Bambu Lab A1 (ELEGOO Rapid PETG).

Outputs to V13/fit-test/:
  1. fastener_insert_coupon.stl  - M3 heat-set insert pilots (3.9/4.0/4.1/4.2),
                                   M2 self-tapper pilots (1.68/1.75),
                                   Fgruh M3 button-head recess (6.5x2.1),
                                   M3 socket-cap recess (6.4x3.0).
  2. pinion_shaft_coupon.stl     - Quick D-shaft (5.30, flat 2.28) + M3 nut/grub test gauge
                                   for the 17HE15-1504S stepper shaft before 0.12mm pinion print.
  3. hall_pocket_coupon.stl      - Revised 1.20 mm dock front wall + TO-92 Hall pocket
                                   + Handset_guide thickened test bore (10.50 mm) +
                                   magnet press-fit pocket (6.60 dia, 1.40 blind floor).
"""
from pathlib import Path
import cadquery as cq

from bushing import HANDSET_BORE_HOLE_D, CABLE_BORE_ID
from controls11 import (
    DOCK_HALL_FRONT_WALL,
    DOCK_HALL_POCKET_X1,
    DOCK_HALL_POCKET_X0,
    KEY_MAGNET_FRONT_WALL,
)

OUT = Path(__file__).resolve().parents[1] / "fit-test"


def fastener_insert_coupon():
    # 56 x 24 x 9 mm block
    blk = cq.Solid.makeBox(56, 24, 9, (0, 0, 0))
    # Row 1 (y=17): M3 heat-set insert pilots D=3.9, 4.0, 4.1, 4.2 (6.0 mm deep from top)
    for x, d in zip((7, 19, 31, 43), (3.9, 4.0, 4.1, 4.2)):
        blk = blk.cut(cq.Solid.makeCylinder(d / 2.0, 6.5, (x, 17, 3.0)))
    # Row 2 (y=7): M2 self-tappers (1.68, 1.75) + Fgruh button recess (6.5x2.1 + 3.4 thru)
    #              + socket cap recess (6.4x3.0 + 3.4 thru)
    for x, d in ((7, 1.68), (17, 1.75)):
        blk = blk.cut(cq.Solid.makeCylinder(d / 2.0, 6.0, (x, 7, 3.5)))
    # Button-head recess (matches motor_bracket recess in pan_housing)
    blk = blk.cut(cq.Solid.makeCylinder(3.4 / 2.0, 11.0, (31, 7, -1.0)))
    blk = blk.cut(cq.Solid.makeCylinder(6.5 / 2.0, 2.6, (31, 7, 6.9)))
    # Socket-cap recess (matches base_plate corner recess)
    blk = blk.cut(cq.Solid.makeCylinder(3.4 / 2.0, 11.0, (45, 7, -1.0)))
    blk = blk.cut(cq.Solid.makeCylinder(6.4 / 2.0, 3.5, (45, 7, 6.0)))
    # Small corner notch on +X/+Y side to identify orientation
    blk = blk.cut(cq.Solid.makeBox(3, 3, 12, (54, 22, -1)))
    return blk.clean()


def pinion_shaft_coupon():
    # Matches drive11.py D-shaft (r=2.65 -> D=5.30, flat at x=+2.28) + M3 nut slot + grub hole
    cyl = cq.Solid.makeCylinder(9.0, 10.0, (0, 0, 0))
    bore = cq.Solid.makeCylinder(2.65, 12.0, (0, 0, -1)).cut(
        cq.Solid.makeBox(5.0, 10.0, 14.0, (2.28, -5.0, -2.0))
    )
    cyl = cyl.cut(bore)
    # M3 nut pocket (5.5 AF -> 5.7 wide x 2.7 thick, open at bottom face z=0..8)
    nut_slot = cq.Solid.makeBox(2.7, 5.7, 8.0, (3.6, -2.85, -0.1))
    grub_hole = cq.Solid.makeCylinder(1.6, 8.0, (9.5, 0, 5.0), (-1, 0, 0))
    return cyl.cut(nut_slot).cut(grub_hole).clean()


def hall_pocket_coupon():
    # Tests revised dock 1.20 mm front wall + 5x6.5 Hall pocket + 6.6 magnet cup (1.40 floor)
    # + revised 10.50 mm Handset_guide test bore
    blk = cq.Solid.makeBox(38, 22, 12, (0, 0, 0))
    # Revised dock Hall pocket: 1.20 mm front wall on +Y face? Put it on Z top for clean print!
    # Put pocket opening on -X face (same print orientation as dock!) with 1.20 mm front wall to X=12.0
    pocket_depth = 7.30
    blk = blk.cut(cq.Solid.makeBox(pocket_depth, 5.0, 6.5, (12.0 - DOCK_HALL_FRONT_WALL - pocket_depth, 8.5, 2.75)))
    # Magnet blind pocket (D=6.60, 1.40 mm blind floor at bottom)
    blk = blk.cut(cq.Solid.makeCylinder(3.30, 12.0, (21.0, 11.0, KEY_MAGNET_FRONT_WALL)))
    # Handset_guide enlarged bore D=10.50 mm (thru)
    blk = blk.cut(cq.Solid.makeCylinder(HANDSET_BORE_HOLE_D / 2.0, 14.0, (31.5, 11.0, -1.0)))
    # Orientation notch on -X/-Y
    blk = blk.cut(cq.Solid.makeBox(3, 3, 14, (-1, -1, -1)))
    return blk.clean()


def export_coupons():
    OUT.mkdir(exist_ok=True)
    items = {
        "fastener_insert_coupon": fastener_insert_coupon(),
        "pinion_shaft_coupon": pinion_shaft_coupon(),
        "hall_pocket_coupon": hall_pocket_coupon(),
    }
    for name, solid in items.items():
        assert solid.isValid() and len(solid.Solids()) == 1, name
        dest = OUT / f"{name}.stl"
        solid.exportStl(str(dest), tolerance=0.01, angularTolerance=0.08)
        print(f"PASS coupon {name}.stl vol={solid.Volume():.1f} mm3 bbox=({solid.BoundingBox().xlen:.1f}x{solid.BoundingBox().ylen:.1f}x{solid.BoundingBox().zlen:.1f})")


if __name__ == "__main__":
    export_coupons()
