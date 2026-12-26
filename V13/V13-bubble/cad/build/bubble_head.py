"""Modular V13-bubble tilting trunnion frame and interchangeable camera mounts.

Replaces V13's monolithic head / head_back / camera_carrier inside the EXACT
existing V13 yoke envelope:
  - Bare yoke inner gap:  X = -64.0 .. +64.0 mm (128.0 mm)
  - Left MG90S horn face: X = -59.0 mm
  - Right 608ZZ bearing:  X = +64.0 mm (M8x35 washer face at X = +55.0 mm)
  - Tilt pivot axis:      Y = 0.0, Z = 108.0 mm
  - Yoke floor top:       Z = 22.0 mm (86.0 mm clearance below pivot)

Standardized 42 mm M3 camera interface at top of camera_bridge (BRIDGE_Z=152 mm)
accepts BOTH:
  - camera_mount_c270  (Logitech C270, 72.91 x 31.91 x 66.64 mm, 75 g, UNCONFIRMED)
  - camera_mount_5733  (Adafruit 5733, 25 x 8 x 4.8 mm, 15 g)
plus a front LED-5R scoring indicator bezel mount.

All dimensions in mm, global V13 STEP coordinates.
"""
import cadquery as cq

# --- Frozen V13 mating datum parameters ---
PIVOT_Y = 0.0
PIVOT_Z = 108.0
LEFT_CHEEK_X0 = -59.0       # Mates MG90S horn face
LEFT_CHEEK_X1 = -53.0       # 6.0 mm thick cheek
RIGHT_CHEEK_X0 = 55.0       # Seats M8x35 washer (x=53.4..55.0)
RIGHT_CHEEK_X1 = 59.0       # 4.0 mm cheek wall (+ hub boss to 64.0 for 608ZZ)
RIGHT_HUB_X1 = 64.0         # Meets 608ZZ inner race face
M8_BORE_R = 4.15            # 8.3 mm bore over M8x35 shaft (r=3.95)

# --- Parametric frame & camera bridge height ---
RAIL_Z0 = 70.0
RAIL_Z1 = 78.0              # Lower cradle mounting plane (Z=78.0)
RAIL_Y0 = -55.0
RAIL_Y1 = 55.0
RAIL_IN_X = 40.0            # Leaves 80 mm wide open center bay (X=-40..+40), bolt slots at +/-47
CHEEK_TOP_Z = 138.0         # Bridge flange mounting plane (Z=138.0)
BRIDGE_Z = 152.0            # Parametric: raise if bubble gun exceeds ~70 mm above rail
CAM_SCREW_X = 21.0          # Standardized 42 mm M3 camera mount pattern
CAM_SCREW_Y = -15.0

# --- Logitech C270 nominal datasheet dimensions (purchase unconfirmed) ---
C270_W = 72.91
C270_H = 31.91
C270_D = 66.64


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, (x0, y0, z0))


def cyl_x(x0, x1, r, y=PIVOT_Y, z=PIVOT_Z):
    return cq.Solid.makeCylinder(r, x1 - x0, (x0, y, z), (1, 0, 0))


def cyl_y(y0, y1, r, x=0.0, z=0.0):
    return cq.Solid.makeCylinder(r, y1 - y0, (x, y0, z), (0, 1, 0))


def cyl_z(z0, z1, r, x=0.0, y=0.0):
    return cq.Solid.makeCylinder(r, z1 - z0, (x, y, z0))


def slot_xy(cx, cy, length, width, z0, z1, angle=0):
    return (cq.Workplane('XY', origin=(cx, cy, z0))
            .slot2D(length, width, angle)
            .extrude(z1 - z0).val())


def build_trunnion():
    """Twin-cheek open-center tilting trunnion (READY TO PRINT NOW)."""
    # Left cheek (MG90S side)
    l_lower = box(LEFT_CHEEK_X0, LEFT_CHEEK_X1, -34.0, 34.0, RAIL_Z0, 118.0)
    l_upper = box(LEFT_CHEEK_X0, LEFT_CHEEK_X1, -18.0, 18.0, 114.0, CHEEK_TOP_Z)
    # Bridge mounting pad (thickened inward to X=-47 at top for 2x M3 vertical bolts)
    l_flange = box(LEFT_CHEEK_X0, -47.0, -14.0, 14.0, CHEEK_TOP_Z - 6.0, CHEEK_TOP_Z)
    # Circular pivot boss reinforcing MG90S horn face
    l_boss = cyl_x(LEFT_CHEEK_X0, LEFT_CHEEK_X1, 16.0)
    left = l_lower.fuse(l_upper, l_flange, l_boss)

    # Cut MG90S horn center screw bore + exact V13 radial horn slots (Z=108 +/- 9.5)
    left = left.cut(cyl_x(LEFT_CHEEK_X0 - 1.0, LEFT_CHEEK_X1 + 1.0, 3.0))
    for sign in (-1, 1):
        horn_slot = (cq.Workplane('YZ', origin=(LEFT_CHEEK_X0 - 1.0, PIVOT_Y, PIVOT_Z + sign * 9.5))
                     .slot2D(6.4, 2.4, 90).extrude(LEFT_CHEEK_X1 - LEFT_CHEEK_X0 + 2.0).val())
        left = left.cut(horn_slot)

    # Right cheek (608ZZ + M8x35 side)
    r_lower = box(RIGHT_CHEEK_X0, RIGHT_CHEEK_X1, -34.0, 34.0, RAIL_Z0, 118.0)
    r_upper = box(RIGHT_CHEEK_X0, RIGHT_CHEEK_X1, -18.0, 18.0, 114.0, CHEEK_TOP_Z)
    r_flange = box(47.0, RIGHT_CHEEK_X1, -14.0, 14.0, CHEEK_TOP_Z - 6.0, CHEEK_TOP_Z)
    # Bearing stub hub reaching X=64.0 (outer radius 5.9 mm seats 608ZZ inner race)
    r_boss = cyl_x(RIGHT_CHEEK_X0, RIGHT_CHEEK_X1, 14.5)
    r_hub = cyl_x(RIGHT_CHEEK_X1, RIGHT_HUB_X1, 5.85)
    right = r_lower.fuse(r_upper, r_flange, r_boss, r_hub)
    # Clear M8x35 bolt bore (Ø8.3 mm)
    right = right.cut(cyl_x(RIGHT_CHEEK_X0 - 1.0, RIGHT_HUB_X1 + 1.0, M8_BORE_R))

    # Open-center lower CG-balance rails (X=-59..-45 and +45..+59, Y=-55..+55)
    rail_L = box(LEFT_CHEEK_X0, -RAIL_IN_X, RAIL_Y0, RAIL_Y1, RAIL_Z0, RAIL_Z1)
    rail_R = box(RAIL_IN_X, RIGHT_CHEEK_X1, RAIL_Y0, RAIL_Y1, RAIL_Z0, RAIL_Z1)
    # Low front/rear cross-ties preserving 90 x 94 mm open center bottle bay
    tie_back = box(LEFT_CHEEK_X0, RIGHT_CHEEK_X1, RAIL_Y0, RAIL_Y0 + 8.0, RAIL_Z0, RAIL_Z1)
    tie_front = box(LEFT_CHEEK_X0, RIGHT_CHEEK_X1, RAIL_Y1 - 8.0, RAIL_Y1, RAIL_Z0, RAIL_Z1)

    # Corner gussets outside bubble_cradle_base (Y=-42..+42) so cradle sits flat at Z=78..83!
    g_LF = box(LEFT_CHEEK_X0, LEFT_CHEEK_X1, 43.0, 51.0, RAIL_Z1 - 0.5, 88.0)
    g_LB = box(LEFT_CHEEK_X0, LEFT_CHEEK_X1, -51.0, -43.0, RAIL_Z1 - 0.5, 88.0)
    g_RF = box(RIGHT_CHEEK_X0, RIGHT_CHEEK_X1, 43.0, 51.0, RAIL_Z1 - 0.5, 88.0)
    g_RB = box(RIGHT_CHEEK_X0, RIGHT_CHEEK_X1, -51.0, -43.0, RAIL_Z1 - 0.5, 88.0)

    frame = left.fuse(right, rail_L, rail_R, tie_back, tie_front, g_LF, g_LB, g_RF, g_RB)

    # Cut fore/aft CG-balance M3 slots on BOTH lower rails (X=+/-47.0, inside cheeks!)
    for xc in (-47.0, 47.0):
        frame = frame.cut(slot_xy(xc, -26.0, 26.0, 3.4, RAIL_Z0 - 1.0, RAIL_Z1 + 1.0, 90))
        frame = frame.cut(slot_xy(xc, 26.0, 26.0, 3.4, RAIL_Z0 - 1.0, RAIL_Z1 + 1.0, 90))

    # Cut 4x M3 camera_bridge bolt holes on cheek top flanges (X=+/-53.0, Y=+/-8.0)
    for xc in (-53.0, 53.0):
        for yc in (-8.0, 8.0):
            frame = frame.cut(cyl_z(CHEEK_TOP_Z - 7.0, CHEEK_TOP_Z + 1.0, 1.55, xc, yc))

    # Cut lightweighting / cable-tie slots on front & rear cross-ties
    for xc in (-24.0, 0.0, 24.0):
        frame = frame.cut(box(xc - 8.0, xc + 8.0, RAIL_Y0 + 2.5, RAIL_Y0 + 5.5, RAIL_Z0 - 0.5, RAIL_Z1 + 0.5))
        frame = frame.cut(box(xc - 8.0, xc + 8.0, RAIL_Y1 - 5.5, RAIL_Y1 - 2.5, RAIL_Z0 - 0.5, RAIL_Z1 + 0.5))

    return frame.clean()


def build_camera_bridge():
    """Removable top arch carrying standardized 42 mm M3 camera mount + LED-5R bezel."""
    # Foot pads seating flat on trunnion cheek tops at Z=CHEEK_TOP_Z (138.0)
    foot_L = box(-59.0, -47.0, -14.0, 14.0, CHEEK_TOP_Z, CHEEK_TOP_Z + 4.0)
    foot_R = box(47.0, 59.0, -14.0, 14.0, CHEEK_TOP_Z, CHEEK_TOP_Z + 4.0)
    # Upright risers staying clear inside X=-59..+59 (never touch yoke arms!)
    leg_L = box(-54.0, -47.0, -14.0, 14.0, CHEEK_TOP_Z + 3.5, BRIDGE_Z + 3.0)
    leg_R = box(47.0, 54.0, -14.0, 14.0, CHEEK_TOP_Z + 3.5, BRIDGE_Z + 3.0)
    # Top horizontal cross-deck (standardized camera interface at Z=BRIDGE_Z+3.0=155.0)
    deck = box(-54.0, 54.0, -24.0, 12.0, BRIDGE_Z - 2.0, BRIDGE_Z + 3.0)
    # Front tab for LED-5R 5 mm red scoring indicator bezel facing +Y
    led_tab = box(-9.5, 9.5, 11.0, 15.0, BRIDGE_Z - 8.0, BRIDGE_Z + 3.0)
    # Slight gussets under deck corners
    g_L = box(-47.5, -36.0, -12.0, 12.0, BRIDGE_Z - 7.0, BRIDGE_Z - 1.5)
    g_R = box(36.0, 47.5, -12.0, 12.0, BRIDGE_Z - 7.0, BRIDGE_Z - 1.5)
    bridge = foot_L.fuse(foot_R, leg_L, leg_R, deck, led_tab, g_L, g_R)

    # 4x M3 foot bolt holes matching trunnion cheek tops
    for xc in (-53.0, 53.0):
        for yc in (-8.0, 8.0):
            bridge = bridge.cut(cyl_z(CHEEK_TOP_Z - 1.0, CHEEK_TOP_Z + 5.0, 1.75, xc, yc))
    # Access clearance straight down from above for vertical hex driver on X=+/-53?
    # Cut notches in deck edges above feet so straight hex key reaches bolt heads at Z=142!
    for xc in (-53.0, 53.0):
        for yc in (-8.0, 8.0):
            bridge = bridge.cut(cyl_z(CHEEK_TOP_Z + 4.0, BRIDGE_Z + 4.0, 3.1, xc, yc))

    # Standardized 42 mm M3 camera mount pattern (matches V13 camera_carrier!)
    for xc in (-CAM_SCREW_X, CAM_SCREW_X):
        bridge = bridge.cut(cyl_z(BRIDGE_Z - 3.0, BRIDGE_Z + 4.0, 1.75, xc, CAM_SCREW_Y))
    # Secondary forward M3 pair for heavier webcams (optional anti-twist)
    for xc in (-CAM_SCREW_X, CAM_SCREW_X):
        bridge = bridge.cut(cyl_z(BRIDGE_Z - 3.0, BRIDGE_Z + 4.0, 1.75, xc, 4.0))

    # LED-5R through-hole (Ø5.4 mm body + Ø6.6 mm flange pocket up to bezel seat Y=15.0)
    led_z = BRIDGE_Z - 2.5
    bridge = bridge.cut(cyl_y(9.5, 16.0, 2.75, 0.0, led_z))
    bridge = bridge.cut(cyl_y(9.5, 14.9, 3.25, 0.0, led_z))
    # 2x M2 bezel holes matching V13 led_bezel spacing (+/-6.3 mm)
    for xc in (-6.3, 6.3):
        bridge = bridge.cut(cyl_y(11.0, 16.0, 0.85, xc, led_z))

    return bridge.clean()


def build_c270_mount():
    """Removable Logitech C270 carrier on standardized 42 mm M3 pattern.

    Cradles the folded C270 (72.91 x 31.91 x 66.64 mm, 75 g) slightly aft for
    better tilt CG balance, lens facing +Y, zip-tie strap slots + open rear USB-A exit.
    NOTE: C270 purchase is UNCONFIRMED — mount is marked CONDITIONAL.
    """
    z0 = BRIDGE_Z + 3.0  # 155.0 mm
    plate = box(-38.0, 38.0, -24.0, 11.0, z0, z0 + 3.5)
    # Front lip (prevents forward slide, clears lens barrel!) & rear lip
    stop_L = box(-38.0, -20.0, 8.0, 11.0, z0, z0 + 9.0)
    stop_R = box(20.0, 38.0, 8.0, 11.0, z0, z0 + 9.0)
    side_L = box(-39.0, -35.8, -24.0, 11.0, z0, z0 + 13.0)
    side_R = box(35.8, 39.0, -24.0, 11.0, z0, z0 + 13.0)
    # Rear folded-clip cradle rail (open center for USB-A cord exit!)
    rear_L = box(-38.0, -14.0, -24.0, -21.0, z0, z0 + 11.0)
    rear_R = box(14.0, 38.0, -24.0, -21.0, z0, z0 + 11.0)
    mount = plate.fuse(stop_L, stop_R, side_L, side_R, rear_L, rear_R)

    # 4x M3 mounting slots matching camera_bridge
    for xc in (-CAM_SCREW_X, CAM_SCREW_X):
        for yc in (CAM_SCREW_Y, 4.0):
            mount = mount.cut(slot_xy(xc, yc, 6.4, 3.4, z0 - 0.5, z0 + 4.5, 90))
    # CT-105-BLACK zip-tie strap slots on left/right sides (hold C270 clip down firmly)
    for xc in (-31.0, 31.0):
        mount = mount.cut(box(xc - 1.8, xc + 1.8, -14.0, -11.0, z0 - 0.5, z0 + 4.5))
        mount = mount.cut(box(xc - 1.8, xc + 1.8, -2.0, 1.0, z0 - 0.5, z0 + 4.5))
    return mount.clean()


def build_c270_envelope():
    """Nominal Logitech C270 placeholder solid (lens head + folded clip)."""
    z0 = BRIDGE_Z + 6.5  # 158.5 mm resting on mount plate
    head = box(-C270_W / 2.0, C270_W / 2.0, -12.0, 12.0, z0 + 12.0, z0 + 12.0 + C270_H)
    # Folded clip/base resting on plate (total depth ~66.6 mm when unfolded, ~40 folded)
    clip = box(-28.0, 28.0, -20.5, 7.5, z0, z0 + 12.2)
    lens = cyl_y(11.8, 14.5, 8.0, 0.0, z0 + 12.0 + C270_H / 2.0)
    return head.fuse(clip, lens).clean()


def build_5733_mount():
    """Drop-in Adafruit 5733 (25 x 8 x 4.8 mm) mount on same 42 mm M3 pattern."""
    z0 = BRIDGE_Z + 3.0  # 155.0 mm
    plate = box(-28.0, 28.0, -22.0, 10.0, z0, z0 + 3.5)
    pedestal = box(-14.0, 14.0, -9.0, -0.4, z0 + 3.0, z0 + 11.0)
    lip_f = box(-14.0, 14.0, -1.6, -0.4, z0 + 10.5, z0 + 12.8)
    lip_b = box(-14.0, 14.0, -9.0, -7.0, z0 + 10.5, z0 + 12.8)
    mount = plate.fuse(pedestal, lip_f, lip_b)
    for xc in (-CAM_SCREW_X, CAM_SCREW_X):
        mount = mount.cut(cyl_z(z0 - 0.5, z0 + 4.5, 1.75, xc, CAM_SCREW_Y))
    return mount.clean()


def build_led_bezel_bubble():
    """Front LED-5R collar matching camera_bridge front face (Y=15.0)."""
    led_z = BRIDGE_Z - 2.5
    bez = cyl_y(15.0, 17.4, 9.0, 0.0, led_z).cut(cyl_y(14.5, 18.0, 2.75, 0.0, led_z))
    for xc in (-6.3, 6.3):
        bez = bez.cut(cyl_y(14.5, 18.0, 1.2, xc, led_z))
    return bez.clean()


def build_led_hw_bubble():
    led_z = BRIDGE_Z - 2.5
    return (cyl_y(13.6, 14.6, 2.95, 0.0, led_z)
            .fuse(cyl_y(14.6, 19.7, 2.5, 0.0, led_z),
                  cq.Solid.makeSphere(2.5, (0.0, 19.7, led_z), (0, 1, 0)))).clean()


def orient_for_print(name, s):
    if name == 'camera_bridge':
        # Print upside down flat on top deck (Z=BRIDGE_Z+3 -> Z=0) for zero deck support!
        s = s.rotate((0, 0, 0), (1, 0, 0), 180)
    elif name == 'led_bezel_bubble':
        s = s.rotate((0, 0, 0), (1, 0, 0), 90)
    b = s.BoundingBox()
    return s.translate((-b.xmin, -b.ymin, -b.zmin))


def apply(d):
    """Replace V13's monolithic head / head_back / camera_carrier with modular trunnion."""
    for old in ('head', 'head_back', 'camera_carrier', 'hw_webcam', 'led_bezel', 'hw_led'):
        if old in d:
            del d[old]
    # Preserve V11/V13 MG90S body pocket in left yoke arm (0.4 mm nominal clearance)
    d['yoke'] = d['yoke'].cut(box(-73.0, -63.0, -6.35, 17.25, 101.5, 114.5)).clean()
    d['tilt_trunnion_frame'] = build_trunnion()
    d['camera_bridge'] = build_camera_bridge()
    d['camera_mount_c270'] = build_c270_mount()
    d['hw_logitech_c270'] = build_c270_envelope()
    d['led_bezel_bubble'] = build_led_bezel_bubble()
    d['hw_led'] = build_led_hw_bubble()


def alternates():
    return {
        'camera_mount_5733': build_5733_mount(),
    }
