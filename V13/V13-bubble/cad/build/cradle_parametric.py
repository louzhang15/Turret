"""Universal, adjustable, removable parametric bubble-gun cradle (HOLD — prototype).

IMPORTANT: No physical bubble-gun measurements or loaded weights have been confirmed.
Every dimension below is a NAMED PARAMETRIC PLACEHOLDER. Measure your actual bubble
gun with calipers before printing the final cradle, then update the constants below
and re-run build/make_bubble.py.

Features:
  - Fore/aft CG-balance adjustment (+/-25 mm) via trunnion lower rail slots
  - Width-adjustable side jaws (40..96 mm gun widths) via transverse M3 slots
  - 2.0 mm recessed protective rubber/EPDM pad pockets on both jaws
  - Huge open bottom cutout (70 x 62 mm) for bubble solution bottle & battery door
  - Removable without reprinting the turret, trunnion, or camera bridge
  - Semi-transparent hw_bubble_gun_placeholder for visual inspection ONLY

All dimensions in mm, global V13 STEP coordinates.
"""
import cadquery as cq

# ==============================================================================
# EDITABLE BUBBLE GUN PARAMETERS — REPLACE WITH MEASURED CALIPER VALUES
# ==============================================================================
GUN_BODY_W = 58.0          # [UNVERIFIED] Width across cradle clamping zone (mm)
GUN_BODY_L = 165.0         # [UNVERIFIED] Overall body length (mm)
GUN_BODY_H = 50.0          # [UNVERIFIED] Body height above bottom contact plane (mm)
BOTTLE_DIA = 52.0          # [UNVERIFIED] Bubble solution bottle outer diameter (mm)
BOTTLE_DROP = 50.0         # [UNVERIFIED] Bottle drop below cradle floor Z=83 (clears yoke floor Z=22!)
PAD_THICK = 2.0            # Protective rubber/EPDM/foam pad thickness per jaw (mm)
CG_SHIFT_Y = 0.0           # Adjust -25..+25 mm to balance loaded CoG on pivot Y=0
# ==============================================================================

CRADLE_Z0 = 78.0           # Seats flat on tilt_trunnion_frame lower rails (Z=78.0)
CRADLE_H = 5.0             # Base plate thickness (top surface Z=83.0)
BASE_X0 = -52.5            # Fits cleanly INSIDE left trunnion cheek (X=-53.0)
BASE_X1 = 54.5             # Fits cleanly INSIDE right trunnion cheek (X=+55.0)
BASE_Y = 42.0              # Fits between trunnion front/rear cross-ties (-47..+47)
JAW_WALL_T = 4.5
JAW_H = 34.0               # Upright clamping wall height above Z=83.0 (to Z=117)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, (x0, y0, z0))


def cyl_z(z0, z1, r, x=0.0, y=0.0):
    return cq.Solid.makeCylinder(r, z1 - z0, (x, y, z0))


def slot_xy(cx, cy, length, width, z0, z1, angle=0):
    return (cq.Workplane('XY', origin=(cx, cy, z0))
            .slot2D(length, width, angle)
            .extrude(z1 - z0).val())


def build_cradle_base():
    """Open-center universal cradle plate with fore/aft CG slots & lateral jaw slots."""
    plate = box(BASE_X0, BASE_X1, -BASE_Y + CG_SHIFT_Y, BASE_Y + CG_SHIFT_Y,
                CRADLE_Z0, CRADLE_Z0 + CRADLE_H)
    # Huge open center bay for drop-down bubble solution bottle & battery compartment
    # Leaves 11 mm front/rear crossbars and 14.5..16.5 mm left/right rail flanges
    cut_w = 76.0   # X = -38..+38 (fits bottles up to Ø72 mm!)
    cut_l = 60.0   # Y = -30..+30
    plate = plate.cut(box(-cut_w / 2.0, cut_w / 2.0,
                          -cut_l / 2.0 + CG_SHIFT_Y, cut_l / 2.0 + CG_SHIFT_Y,
                          CRADLE_Z0 - 0.5, CRADLE_Z0 + CRADLE_H + 0.5))
    # 4x M3 mounting holes matching tilt_trunnion_frame lower rail CG slots (X=+/-47.0)
    for xc in (-47.0, 47.0):
        for yc in (-26.0, 26.0):
            plate = plate.cut(cyl_z(CRADLE_Z0 - 0.5, CRADLE_Z0 + CRADLE_H + 0.5, 1.75,
                                    xc, yc + CG_SHIFT_Y))
    # Transverse jaw-adjustment M3 slots (cover gun widths 40..96 mm!)
    for yc in (-36.0 + CG_SHIFT_Y, 36.0 + CG_SHIFT_Y):
        for xc in (-33.0, 33.0):
            plate = plate.cut(slot_xy(xc, yc, 18.0, 3.4,
                                      CRADLE_Z0 - 0.5, CRADLE_Z0 + CRADLE_H + 0.5, 0))
    return plate.clean()


def _build_jaw(side):
    """side = -1 (left) or +1 (right). Slide in/out to clamp gun width GUN_BODY_W."""
    z_top = CRADLE_Z0 + CRADLE_H  # 83.0 mm
    inner_x = side * (GUN_BODY_W / 2.0 + PAD_THICK)  # Leaves exact 2.0 mm pad pocket!
    outer_x = inner_x + side * JAW_WALL_T
    x0, x1 = sorted((inner_x, outer_x))
    # Horizontal mounting foot sliding underneath gun edges across Y=-42..+42
    foot_in = inner_x - side * 8.0
    foot_out = outer_x + side * 6.0
    fx0, fx1 = sorted((foot_in, foot_out))
    # Keep foot clear of center bottle cutout (only front/rear crossbars Y=+/-30..42)
    foot_b = box(fx0, fx1, -41.5 + CG_SHIFT_Y, -30.5 + CG_SHIFT_Y, z_top, z_top + 4.0)
    foot_f = box(fx0, fx1, 30.5 + CG_SHIFT_Y, 41.5 + CG_SHIFT_Y, z_top, z_top + 4.0)
    # Upright clamp wall (stops cleanly below pivot cheeks!)
    wall = box(x0, x1, -38.0 + CG_SHIFT_Y, 38.0 + CG_SHIFT_Y, z_top, z_top + JAW_H)
    jaw = wall.fuse(foot_b, foot_f)

    # 2.0 mm recessed protective rubber-pad seat on the inner vertical face
    seat_depth = 0.8
    sx0, sx1 = (inner_x, inner_x + seat_depth) if side == 1 else (inner_x - seat_depth, inner_x)
    jaw = jaw.cut(box(sx0, sx1, -31.0 + CG_SHIFT_Y, 31.0 + CG_SHIFT_Y, z_top + 5.0, z_top + JAW_H - 4.0))

    # 2x M3 bolt holes matching transverse slots on cradle base (adjustable!)
    hole_x = side * max(26.0, min(42.0, GUN_BODY_W / 2.0 + PAD_THICK + JAW_WALL_T / 2.0))
    # Keep bolt holes on the outer foot tab (outside wall!)
    bolt_x = outer_x + side * 3.0
    for yc in (-36.0 + CG_SHIFT_Y, 36.0 + CG_SHIFT_Y):
        jaw = jaw.cut(cyl_z(z_top - 0.5, z_top + 5.0, 1.75, bolt_x, yc))

    # Velcro / CT-105-BLACK top strap slots (non-marring retention over gun top)
    for yc in (-22.0 + CG_SHIFT_Y, 22.0 + CG_SHIFT_Y):
        jaw = jaw.cut(box(x0 - 0.5, x1 + 0.5, yc - 2.0, yc + 2.0, z_top + JAW_H - 9.0, z_top + JAW_H - 4.0))

    return jaw.clean()


def _build_pad(side):
    """2.0 mm protective EPDM/rubber pad seated inside jaw recess."""
    z_top = CRADLE_Z0 + CRADLE_H
    p_in = side * (GUN_BODY_W / 2.0)
    p_out = side * (GUN_BODY_W / 2.0 + PAD_THICK + 0.7)
    x0, x1 = sorted((p_in, p_out))
    return box(x0, x1, -30.5 + CG_SHIFT_Y, 30.5 + CG_SHIFT_Y, z_top + 5.5, z_top + JAW_H - 4.5)


def build_bubble_gun_placeholder():
    """Nominal UNVERIFIED transparent bubble-gun placeholder for clearance checks.

    Represented geometry (NOT measured from user's gun!):
      - Body/barrel: 58 W x 165 L x 54 H mm resting at Z=87.5..141.5 (clears jaw feet Z=87.0!)
      - Lower bottle: Ø52 x 50 mm hanging cleanly through open cradle cutout (Y=+3)
      - Grip stub & trigger lever seated inside the open center bay
    """
    z_gun0 = CRADLE_Z0 + CRADLE_H + 4.5  # 87.5 mm (0.5 mm clear above jaw feet Z=87.0)
    # Main barrel/housing slightly offset forward for realistic nozzle overhang
    body = box(-GUN_BODY_W / 2.0, GUN_BODY_W / 2.0,
               -56.0 + CG_SHIFT_Y, -56.0 + GUN_BODY_L + CG_SHIFT_Y,
               z_gun0, z_gun0 + GUN_BODY_H)
    # Bubble nozzle ring on front (+Y)
    nozzle = cq.Solid.makeCylinder(18.0, 12.0,
                                   (0.0, -56.0 + GUN_BODY_L + CG_SHIFT_Y, z_gun0 + GUN_BODY_H * 0.52),
                                   (0, 1, 0))
    # Drop-down bubble bottle inside open cradle cutout (Y=+3..+29, clear of rear crossbar!)
    bottle_top_z = z_gun0 + 1.0
    bottle = cq.Solid.makeCylinder(BOTTLE_DIA / 2.0, BOTTLE_DROP,
                                   (0.0, 3.0 + CG_SHIFT_Y, bottle_top_z - BOTTLE_DROP))
    # Compact grip stub inside open bay behind bottle (Y=-28..-10)
    grip = box(-14.0, 14.0, -28.0 + CG_SHIFT_Y, -10.0 + CG_SHIFT_Y,
               z_gun0 - 28.0, z_gun0 + 1.0)
    # Trigger lever just forward/below rear side for manual actuator alignment check
    trigger = box(-4.5, 4.5, -28.5 + CG_SHIFT_Y, -23.0 + CG_SHIFT_Y,
                  z_gun0 - 16.0, z_gun0 - 2.0)
    return body.fuse(nozzle, bottle, grip, trigger).clean()


def orient_for_print(name, s):
    if name == 'bubble_cradle_jaw_L':
        s = s.rotate((0, 0, 0), (0, 1, 0), 90)
    elif name == 'bubble_cradle_jaw_R':
        s = s.rotate((0, 0, 0), (0, 1, 0), -90)
    b = s.BoundingBox()
    return s.translate((-b.xmin, -b.ymin, -b.zmin))


def apply(d):
    d['bubble_cradle_base'] = build_cradle_base()
    d['bubble_cradle_jaw_L'] = _build_jaw(-1)
    d['bubble_cradle_jaw_R'] = _build_jaw(+1)
    d['hw_rubber_pad_L'] = _build_pad(-1)
    d['hw_rubber_pad_R'] = _build_pad(+1)
    d['hw_bubble_gun_placeholder'] = build_bubble_gun_placeholder()
