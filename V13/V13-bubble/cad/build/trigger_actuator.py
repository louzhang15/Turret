"""Removable manual mechanical trigger actuator (HOLD — unpurchased servo).

SAFETY & CONTROL DESIGN:
  - Trigger is actuated ONLY manually when the user presses joystick button D8.
  - Camera is strictly for tracking and virtual scoring — NEVER auto-fires.
  - Uses a DEDICATED micro-servo (NOT purchased yet — do NOT confuse with the
    1x purchased MG90S tilt servo!).
  - Clamps non-destructively onto the rear-right edge of bubble_cradle_base
    (X=42.5..53.5, Y=-42..-30.5 -> stays cleanly inside trunnion cheeks X<=55
    and clears bubble_cradle_jaw_R foot X<=41.5!).

All dimensions in mm, global V13 STEP coordinates.
"""
import cadquery as cq

from cradle_parametric import CRADLE_Z0, CRADLE_H, CG_SHIFT_Y

# Micro-servo pocket (fits MG90S / SG90 23.6 x 13.0 mm body, 27.8 mm ear pitch)
SERVO_POCKET_L = 23.6
SERVO_POCKET_W = 13.0
SERVO_EAR_PITCH = 27.8

ARM_Z0 = CRADLE_Z0 + CRADLE_H      # 83.0 mm (seats flat on cradle base top)
# Positioned aft of cradle jaw_R (Y=-42..-62, X=+42.5..+53.5) — 100% clear of cheeks & yoke!
SERVO_CY = -54.0
SERVO_CZ = 99.0


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, (x0, y0, z0))


def cyl_x(x0, x1, r, y, z):
    return cq.Solid.makeCylinder(r, x1 - x0, (x0, y, z), (1, 0, 0))


def slot_xy(cx, cy, length, width, z0, z1, angle=0):
    return (cq.Workplane('XY', origin=(cx, cy, z0))
            .slot2D(length, width, angle)
            .extrude(z1 - z0).val())


def build_trigger_arm():
    """Slotted removable servo bracket clamping onto rear-right edge of cradle base."""
    # Foot sits on cradle base rear-right edge (X=42.5..53.5, Y=-41.5..-30.5)
    foot = box(42.5, 53.5, -41.5 + CG_SHIFT_Y, -30.5 + CG_SHIFT_Y, ARM_Z0, ARM_Z0 + 4.0)
    # Rear extension arm staying strictly inside X=42.5..53.5 and above trunnion tie Z=78
    ext = box(43.5, 52.5, -66.0 + CG_SHIFT_Y, -41.0 + CG_SHIFT_Y, ARM_Z0, ARM_Z0 + 4.5)
    # Upright servo-mount wall (X=47.0..52.5)
    wall = box(47.0, 52.5, -68.0 + CG_SHIFT_Y, -39.0 + CG_SHIFT_Y, ARM_Z0 + 4.0, ARM_Z0 + 26.0)
    arm = foot.fuse(ext, wall)
    # Servo body pocket (fits 23.6 x 13.0 micro-servo body mounted on inner face X=47)
    arm = arm.cut(box(46.0, 53.5,
                      SERVO_CY - SERVO_POCKET_L / 2.0 + CG_SHIFT_Y,
                      SERVO_CY + SERVO_POCKET_L / 2.0 + CG_SHIFT_Y,
                      SERVO_CZ - SERVO_POCKET_W / 2.0,
                      SERVO_CZ + SERVO_POCKET_W / 2.0))
    # 2x ear screw pilot holes
    for dy in (-SERVO_EAR_PITCH / 2.0, SERVO_EAR_PITCH / 2.0):
        arm = arm.cut(cyl_x(46.0, 53.5, 1.0, SERVO_CY + dy + CG_SHIFT_Y, SERVO_CZ))
    # Clamping slot on foot (bolts down into cradle base rear-right area)
    arm = arm.cut(slot_xy(47.0, -36.0 + CG_SHIFT_Y, 6.4, 3.4, ARM_Z0 - 0.5, ARM_Z0 + 4.5, 0))
    return arm.clean()


def build_trigger_cam_finger():
    """Removable ~12 mm stroke finger gliding over cradle crossbar into open bay."""
    # Shaft hub sits clear of servo body inner face (X=30.5..34.0)
    hub = cyl_x(30.5, 34.0, 5.5, SERVO_CY + CG_SHIFT_Y, SERVO_CZ)
    # Reach slightly aft/up to clear cradle rear edge Y=-42 & jaw_R foot Y=-41.5
    riser = box(30.5, 34.0, -49.0 + CG_SHIFT_Y, -43.0 + CG_SHIFT_Y, 84.0, SERVO_CZ + 3.5)
    # Cross bar strictly behind cradle rear edge (Y=-49..-43, 1.0 mm clear of Z=83 base!)
    inward = box(-3.0, 34.0, -49.0 + CG_SHIFT_Y, -43.0 + CG_SHIFT_Y, 84.0, 87.0)
    # Forward tip glides along centerline X=-3..+3 (1.0 mm above base Z=83, 0.5 mm below gun Z=87.5,
    # 20 mm clear of BOTH jaw feet!) straight up to placeholder trigger at Y=-28.5!
    tip = box(-3.0, 3.0, -49.0 + CG_SHIFT_Y, -28.6 + CG_SHIFT_Y, 84.0, 87.0)
    finger = hub.fuse(riser, inward, tip)
    # Connect hub center (Y=-54) to riser (Y=-49)
    link = box(30.5, 34.0, SERVO_CY + CG_SHIFT_Y, -48.5 + CG_SHIFT_Y, SERVO_CZ - 3.5, SERVO_CZ + 3.5)
    finger = finger.fuse(link).cut(cyl_x(29.5, 35.0, 2.2, SERVO_CY + CG_SHIFT_Y, SERVO_CZ))
    return finger.clean()


def build_trigger_servo_hw():
    """Nominal HOLD placeholder envelope for unpurchased dedicated trigger micro-servo."""
    return box(34.5, 53.5,
               SERVO_CY - SERVO_POCKET_L / 2.0 + 0.5 + CG_SHIFT_Y,
               SERVO_CY + SERVO_POCKET_L / 2.0 - 0.5 + CG_SHIFT_Y,
               SERVO_CZ - SERVO_POCKET_W / 2.0 + 0.5,
               SERVO_CZ + SERVO_POCKET_W / 2.0 - 0.5)


def orient_for_print(name, s):
    if name == 'trigger_cam_finger':
        s = s.rotate((0, 0, 0), (1, 0, 0), 90)
    b = s.BoundingBox()
    return s.translate((-b.xmin, -b.ymin, -b.zmin))


def apply(d):
    d['trigger_mount_arm'] = build_trigger_arm()
    d['trigger_cam_finger'] = build_trigger_cam_finger()
    d['hw_trigger_servo_HOLD'] = build_trigger_servo_hw()
