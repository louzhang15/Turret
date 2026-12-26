"""Adjustable universal electronics adapter tray for V13-bubble base bay.

Sits on base_plate flat floor (Z=-87.0) in the clear +X/-Y bay (X=30..78, Y=-56..-12),
holding EITHER:
  - Compact RECOM R-78K5.0-2.0 switching regulator (11.6 x 8.5 x 10.4 mm SIP-3)
  - Larger generic buck converter (e.g., LM2596 / PSM-166 up to 45 x 23 x 16 mm)
  - Inline fuse holder / WAGO splices / spare wire loops
using universal M3 slots + CT-105-BLACK cable-tie retention slots.

All dimensions in mm, global V13 STEP coordinates.
"""
import cadquery as cq

TRAY_X0 = 30.0
TRAY_X1 = 78.0      # 48 mm wide (fits LM2596 45 mm length)
TRAY_Y0 = -56.0
TRAY_Y1 = -12.0     # 44 mm deep
TRAY_Z0 = -87.0     # Rests flush on base_plate top (Z=-87.0)
TRAY_FLOOR_H = 3.2
TRAY_RIM_H = 6.2


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, (x0, y0, z0))


def slot_xy(cx, cy, length, width, z0, z1, angle=0):
    return (cq.Workplane('XY', origin=(cx, cy, z0))
            .slot2D(length, width, angle)
            .extrude(z1 - z0).val())


def build_tray():
    plate = box(TRAY_X0, TRAY_X1, TRAY_Y0, TRAY_Y1, TRAY_Z0, TRAY_Z0 + TRAY_FLOOR_H)
    # Low perimeter retaining walls on -Y/+Y sides to keep loose modules/wiring neat
    rim_front = box(TRAY_X0, TRAY_X1, TRAY_Y1 - 2.4, TRAY_Y1, TRAY_Z0, TRAY_Z0 + TRAY_RIM_H)
    rim_back = box(TRAY_X0, TRAY_X1, TRAY_Y0, TRAY_Y0 + 2.4, TRAY_Z0, TRAY_Z0 + TRAY_RIM_H)
    tray = plate.fuse(rim_front, rim_back)
    # Universal M3 adjustment slots (two rows along X for buck converters & boards)
    for cy in (-44.0, -24.0):
        for cx in (41.0, 67.0):
            tray = tray.cut(slot_xy(cx, cy, 12.0, 3.4, TRAY_Z0 - 0.5, TRAY_Z0 + TRAY_FLOOR_H + 0.5, 0))
    # Corner hold-down slots for bonding/screwing tray to base_plate if desired
    for cx, cy in ((35.0, -50.5), (73.0, -50.5), (35.0, -17.5), (73.0, -17.5)):
        tray = tray.cut(cq.Solid.makeCylinder(1.7, TRAY_FLOOR_H + 1.0, (cx, cy, TRAY_Z0 - 0.5)))
    # CT-105-BLACK cable-tie slots (3.4 x 2.0 mm) through floor near edges for zip-tying modules
    for cx in (46.0, 54.0, 62.0):
        for cy in (-50.5, -34.0, -17.5):
            tray = tray.cut(box(cx - 1.7, cx + 1.7, cy - 1.0, cy + 1.0, TRAY_Z0 - 0.5, TRAY_Z0 + TRAY_FLOOR_H + 0.5))
    # Open cable-routing notch in rims
    tray = tray.cut(box(49.0, 59.0, TRAY_Y0 - 1.0, TRAY_Y0 + 4.0, TRAY_Z0 + TRAY_FLOOR_H, TRAY_Z0 + TRAY_RIM_H + 1.0))
    tray = tray.cut(box(49.0, 59.0, TRAY_Y1 - 4.0, TRAY_Y1 + 1.0, TRAY_Z0 + TRAY_FLOOR_H, TRAY_Z0 + TRAY_RIM_H + 1.0))
    return tray.clean()


def buck_placeholder():
    """Envelope of optional larger LM2596/PSM-166 buck module (43x21x14 mm) for clearance proof."""
    return box(33.5, 76.5, -44.5, -23.5, TRAY_Z0 + TRAY_FLOOR_H, TRAY_Z0 + TRAY_FLOOR_H + 14.0)


def apply(d):
    d['elec_adapter_tray'] = build_tray()
    d['hw_buck_envelope_alt'] = buck_placeholder()
