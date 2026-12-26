"""Replaceable Hall sensor carriers for V13-bubble (D6 Home & D12 Reload Key).

Supports BOTH:
  - SENS-M-10 nominal breakout module (32.0 x 14.0 x 10.0 mm, UNCONFIRMED exact rev)
  - Bare TO-92 Hall sensor (A1101EUA-T / US1881, 4.2 x 3.4 x 1.7 mm)

Standardized 2x M3 carrier mounting sockets let you print/swap carriers without
reprinting dock or motor_bracket if the exact purchased Hall PCB differs.

All dimensions in mm, global V13 STEP coordinates.
"""
import cadquery as cq

# --- Nominal SENS-M-10 breakout envelope (placeholder until photo/caliper check) ---
SENSM10_LEN = 32.0
SENSM10_W = 14.0
SENSM10_H = 10.0
SENSM10_FIT = 0.35          # Slide-in clearance per side for FDM PETG

# --- Standardized D12 dock carrier socket (on -X face of dock at X=112.0) ---
DOCK_MOUNT_X = 112.0
DOCK_CARRIER_Y = 15.0       # 2x M3 at (y=+/-15.0, z=-60.0), clears dock bolts at y=+/-30
DOCK_CARRIER_Z = -60.0
DOCK_SLOT_W = 15.0          # y=-7.5..+7.5 (fits 14 mm SENS-M-10 + 0.5 mm/side)
DOCK_SLOT_H = 11.0          # z=-65.5..-54.5 (fits 10 mm SENS-M-10 + 0.5 mm/side)
DOCK_FRONT_WALL = 1.20      # Blind front wall to dock face X=119.50 (3 full 0.4 mm walls)
DOCK_POCKET_X1 = 119.50 - DOCK_FRONT_WALL  # 118.30 mm

# --- Standardized D6 home carrier socket (on top of motor_bracket at Z=-36.0) ---
HOME_MAG_X = 0.0
HOME_MAG_Y = -21.45         # Exact pan_gear magnet pocket center (r=21.45 mm at 270 deg)
HOME_BASE_Z = -36.0         # Flat motor_bracket top surface (outside NEMA 17 pilot)
HOME_MOUNT_X = 12.0         # 2x M3 at (x=+/-12.0, y=-15.5) -> 7.6 mm clear of NEMA bolts
HOME_MOUNT_Y = -15.5


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, (x0, y0, z0))


def cyl_x(x0, x1, r, y=0.0, z=0.0):
    return cq.Solid.makeCylinder(r, x1 - x0, (x0, y, z), (1, 0, 0))


def cyl_z(z0, z1, r, x=0.0, y=0.0):
    return cq.Solid.makeCylinder(r, z1 - z0, (x, y, z0))


def dock_carrier_sensm10():
    """Radial SENS-M-10 carrier bolting to dock -X face (X=112.0).

    Holds the 32x14x10 mm module from X=86.3..118.3 (IC sensing end pressed flush
    behind the 1.20 mm blind front wall; 3-pin header open toward -X interior).
    Flange fits completely inside pan_housing's 40x24 mm dock opening.
    """
    flange = box(109.2, DOCK_MOUNT_X, -19.2, 19.2, -67.5, -52.5)
    # Hollow rear sleeve inside housing (x=86.0..109.2) supporting PCB body
    hw = (SENSM10_W / 2.0) + SENSM10_FIT + 1.8  # 9.15 mm outer half-width
    hh = (SENSM10_H / 2.0) + SENSM10_FIT + 1.6  # 6.95 mm outer half-height
    sleeve = box(86.0, 109.5, -hw, hw, DOCK_CARRIER_Z - hh, DOCK_CARRIER_Z + hh)
    # Zip-tie retention ears (CT-105-BLACK slots 3.2x1.8 mm) on sleeve top/bottom sides
    tie_ear_L = box(92.0, 96.5, -hw - 2.6, -hw, DOCK_CARRIER_Z - 3.5, DOCK_CARRIER_Z + 3.5)
    tie_ear_R = box(92.0, 96.5, hw, hw + 2.6, DOCK_CARRIER_Z - 3.5, DOCK_CARRIER_Z + 3.5)
    body = flange.fuse(sleeve, tie_ear_L, tie_ear_R)
    # Through cavity for 32x14x10 mm module + 3-pin header clearance out -X
    cav_hw = (SENSM10_W / 2.0) + SENSM10_FIT   # 7.35 mm
    cav_hh = (SENSM10_H / 2.0) + SENSM10_FIT   # 5.35 mm
    body = body.cut(box(85.0, DOCK_MOUNT_X + 0.5, -cav_hw, cav_hw,
                        DOCK_CARRIER_Z - cav_hh, DOCK_CARRIER_Z + cav_hh))
    # Rear inspection / pin-exit window on top wall so PCB can be pushed home & zip-tied
    body = body.cut(box(85.0, 102.0, -5.0, 5.0, DOCK_CARRIER_Z, DOCK_CARRIER_Z + hh + 1.0))
    # Tie slots
    for sgn in (-1, 1):
        yc = sgn * (hw + 1.2)
        body = body.cut(box(93.1, 95.4, yc - 0.9, yc + 0.9, DOCK_CARRIER_Z - 4.5, DOCK_CARRIER_Z + 4.5))
    # Standardized 2x M3 clearance holes (button head Fgruh M3)
    for y in (-DOCK_CARRIER_Y, DOCK_CARRIER_Y):
        body = body.cut(cyl_x(108.5, DOCK_MOUNT_X + 0.5, 1.7, y, DOCK_CARRIER_Z))
    return body.clean()


def dock_carrier_to92():
    """Drop-in bare TO-92 (A1101EUA-T / US1881) plug matching the same dock socket."""
    flange = box(109.2, DOCK_MOUNT_X, -19.2, 19.2, -67.5, -52.5)
    # Plug fills the enlarged dock opening right up to X=118.30 minus pocket
    plug = box(DOCK_MOUNT_X, DOCK_POCKET_X1, -7.25, 7.25, -65.25, -54.75)
    body = flange.fuse(plug)
    # Rear lead channel + TO-92 pocket (5.0 x 6.5 mm open to -X)
    body = body.cut(box(108.5, DOCK_POCKET_X1, -2.5, 2.5, -64.5, -58.0))
    for y in (-DOCK_CARRIER_Y, DOCK_CARRIER_Y):
        body = body.cut(cyl_x(108.5, DOCK_MOUNT_X + 0.5, 1.7, y, DOCK_CARRIER_Z))
    return body.clean()


def dock_sensm10_envelope():
    """Nominal placeholder solid for SENS-M-10 at D12 (NOT verified exact PCB rev)."""
    return box(DOCK_POCKET_X1 - SENSM10_LEN, DOCK_POCKET_X1,
               -SENSM10_W / 2.0, SENSM10_W / 2.0,
               DOCK_CARRIER_Z - SENSM10_H / 2.0, DOCK_CARRIER_Z + SENSM10_H / 2.0)


def home_carrier_sensm10():
    """Horizontal flat SENS-M-10 carrier bolting onto motor_bracket (Z=-36.0).

    Positions the IC sensing tip under pan_gear magnet pocket (0, -21.45, -24.9)
    with the module lying flat at Z=-36.0..-26.0 (1.0 mm clear below pan_gear bottom
    Z=-25.0, 1.1 mm below magnet face), extending in +Y (-26.5..+5.5) into wide-open
    bay with 3-pin header completely unobstructed.
    """
    hw = (SENSM10_W / 2.0) + SENSM10_FIT + 1.8   # 9.15 mm outer half-width
    # Thin base plate ears at Z=-36.0..-33.5 sitting flat outside the PCB cavity
    ears = box(-HOME_MOUNT_X - 4.0, HOME_MOUNT_X + 4.0, -20.5, -10.5, HOME_BASE_Z, HOME_BASE_Z + 2.8)
    # U-channel rails cradling the module sides (-Y front stop wall + side guides)
    # PCB rests directly on motor_bracket top Z=-36.0 (open floor inside cavity) so Z_top = -26.0!
    left_rail = box(-hw, -hw + 1.8, -28.0, 4.5, HOME_BASE_Z, HOME_BASE_Z + 9.2)
    right_rail = box(hw - 1.8, hw, -28.0, 4.5, HOME_BASE_Z, HOME_BASE_Z + 9.2)
    front_stop = box(-hw, hw, -28.0, -26.4, HOME_BASE_Z, HOME_BASE_Z + 8.0)
    # Subtle rear retention lip with zip-tie slot across PCB back
    back_bridge_L = box(-hw, -hw + 3.0, 2.5, 4.5, HOME_BASE_Z, HOME_BASE_Z + 10.2)
    back_bridge_R = box(hw - 3.0, hw, 2.5, 4.5, HOME_BASE_Z, HOME_BASE_Z + 10.2)
    body = ears.fuse(left_rail, right_rail, front_stop, back_bridge_L, back_bridge_R)
    # Clear PCB pocket (32.7 x 14.7 mm) open bottom & top for max magnet proximity
    body = body.cut(box(-7.35, 7.35, -26.4, 6.0, HOME_BASE_Z - 0.5, HOME_BASE_Z + 11.5))
    # Clear 2x M3 mount holes at (x=+/-12.0, y=-15.5)
    for x in (-HOME_MOUNT_X, HOME_MOUNT_X):
        body = body.cut(cyl_z(HOME_BASE_Z - 0.5, HOME_BASE_Z + 4.0, 1.7, x, HOME_MOUNT_Y))
    return body.clean()


def home_carrier_to92():
    """Drop-in bare TO-92 carrier matching motor_bracket's standardized 2x M3 socket."""
    ears = box(-HOME_MOUNT_X - 4.0, HOME_MOUNT_X + 4.0, -20.5, -10.5, HOME_BASE_Z, HOME_BASE_Z + 2.8)
    # Central pedestal raising bare TO-92 to Z=-30.0..-28.2 right under (0, -21.45)
    stem = box(-4.0, 4.0, -25.0, -11.5, HOME_BASE_Z, -29.0)
    head = box(-4.2, 4.2, -25.0, -17.9, -29.0, -26.8)
    body = ears.fuse(stem, head)
    # TO-92 pocket facing +Z (4.6 x 3.6 x 2.0 deep)
    body = body.cut(box(-2.3, 2.3, -23.4, -19.8, -29.0, -26.5))
    # Rear wire channel toward +Y
    body = body.cut(box(-2.0, 2.0, -20.0, -10.5, -29.6, -26.5))
    for x in (-HOME_MOUNT_X, HOME_MOUNT_X):
        body = body.cut(cyl_z(HOME_BASE_Z - 0.5, HOME_BASE_Z + 4.0, 1.7, x, HOME_MOUNT_Y))
    return body.clean()


def home_sensm10_envelope():
    """Nominal placeholder solid for SENS-M-10 at D6 (lying flat on motor_bracket)."""
    # Positioned at Y=-26.0..+6.0 so IC sensing zone near -Y tip is right at Y=-21.45
    return box(-SENSM10_W / 2.0, SENSM10_W / 2.0,
               -26.0, -26.0 + SENSM10_LEN,
               HOME_BASE_Z, HOME_BASE_Z + SENSM10_H)


def orient_for_print(name, s):
    if name.startswith("dock_hall_carrier"):
        # Lay flat on -X flange face (rotate +90 around Y so X points +Z)
        s = s.rotate((0, 0, 0), (0, 1, 0), 90)
    b = s.BoundingBox()
    return s.translate((-b.xmin, -b.ymin, -b.zmin))


def apply(d):
    """Register replaceable carriers and SENS-M-10 envelopes in assembly dict."""
    d['dock_hall_carrier_SENSM10'] = dock_carrier_sensm10()
    d['home_hall_carrier_SENSM10'] = home_carrier_sensm10()
    d['hw_key_hall_sensm10'] = dock_sensm10_envelope()
    d['hw_home_hall_sensm10'] = home_sensm10_envelope()
    # Replace old bare TO-92 floating blocks with the active SENS-M-10 placeholders
    if 'hw_key_hall' in d:
        del d['hw_key_hall']
    if 'hw_hall_route' in d:
        del d['hw_hall_route']


def alternates():
    """Return optional TO-92 carriers exported as STLs (not mounted simultaneously)."""
    return {
        'dock_hall_carrier_TO92': dock_carrier_to92(),
        'home_hall_carrier_TO92': home_carrier_to92(),
    }
