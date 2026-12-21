"""Laser-dot pan-tilt tracker v1: parametric CadQuery model.

World frame = assembly frame: X right, Y forward (camera looks +Y), Z up.
Origin is the pan axis at the top face of the housing deck. Motor and
table clamps sit on the -Y side.

Run:  python laser_tracker.py            -> exports to ../exports
Every printed part is built in its assembly position; PRINT_ORIENT gives the
rotation that lays it on the A1 bed.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import cadquery as cq

# ----------------------------------------------------------------- parameters
P = dict(
    # housing: round puck
    tub_d=220.0, tub_h=95.0, wall=4.0, deck=5.0, tub_chamfer=3.0,
    band_z=(-34.0, -28.0), band_depth=2.0,   # shadow gap that splits the puck into two tiers
    col_r=102.0, col_d=11.0,   # insert columns on the diagonals, clear of the susan nuts at r 90
    # base plate / clamp tail
    bp_t=5.0, bp_y_min=-140.0, bp_tail_w=180.0,   # round plate + clamp tail (250 mm long)
    # lazy susan (6 in square, measure yours and edit)
    sus=152.0, sus_h=8.0, sus_id=100.0,
    sus_bot_r=90.0,     # bottom ring holes, on the diagonals
    sus_top_r=66.0,     # top ring holes, on the X/Y axes
    sus_access=(0.0, 66.0, 16.0),  # deck access hole x, y, dia: under a top-ring screw
    # turntable
    tt=220.0, tt_t=8.0, tt_chamfer=3.0, hub_od=48.0, bore=26.0,   # tt = disc diameter, covers the susan corners (r 107.5)
    # gears (module 1)
    m=1.0, z_gear=60, z_pinion=15, gear_face=8.0, pinion_face=10.0,
    backlash_cd=0.30, gear_addendum=0.9,
    pinion_collar_d=18.0, pinion_collar_h=8.0,
    # motor
    nema=42.3, nema_len=48.0, nema_pilot=22.0, nema_holes=31.0,
    # tilt
    axis_h=92.0,          # tilt axis above turntable top (tall yoke so the long barrel clears)
    servo_horn_h=13.0,    # MG90S tab top to horn face (measure yours)
    arm_in=64.0,          # arm inner faces at +/- arm_in
    servo_arm_t=8.0, bear_arm_t=10.0, arm_w=90.0, arm_top=18.0, arm_r=26.0, foot_screw_y=(-41.0, 44.0),
    arm_out=91.5, cover_t=3.0,   # hollow yoke arms: outer face of the arm body, snap-on cover thickness
    foot_len=14.0, foot_t=6.0,
    cradle_in=55.0, cradle_t=4.0, cradle_d=44.0, cradle_r=25.0,
    # fits
    f_608=22.10, f_m3=3.4, f_insert3=4.0, insert3_depth=7.0, tt_insert_depth=6.0,
    f_insert4=5.6, f_m8=8.4, f_laser=6.2, f_tip=16.4, tip_flat=6.4, f_shaft=5.15, shaft_flat=4.65,
    f_nut3=5.7, f_nut8=13.3,
    # clamp
    clamp_w=25.0, clamp_x=60.0, throat=38.0, clamp_arm=30.0,
    table_edge_y=-142.0,   # table edge, 2 mm past the plate tail
)

Z_DECK_TOP = 0.0
Z_TUB_BOT = -P["tub_h"]
Z_TT_BOT = P["sus_h"]
Z_TT_TOP = Z_TT_BOT + P["tt_t"]
Z_GEAR_TOP = -17.0
Z_GEAR_BOT = Z_GEAR_TOP - P["gear_face"]          # -25
Z_PIN_TOP = Z_GEAR_TOP
Z_PIN_BOT = Z_PIN_TOP - P["pinion_face"]          # -27
Z_COLLAR_BOT = Z_PIN_BOT - P["pinion_collar_h"]  # -35
Z_SHELF_TOP = Z_COLLAR_BOT - 1.0                  # -36
Z_SHELF_BOT = Z_SHELF_TOP - 5.0                   # -41 (motor face)
Z_AXIS = Z_TT_TOP + P["axis_h"]                   # 78
CD = P["m"] * (P["z_gear"] + P["z_pinion"]) / 2 + P["backlash_cd"]  # 37.65
MOTOR_XY = (0.0, -CD)
BRACKET_SCREW_Y = -81.5
BARREL_END = 150.0     # barrel tip, mm forward of the tilt axis
TIP_Y0 = BARREL_END - 14.0   # back of the swappable emitter tip
WEBCAM_Z = 14.0        # webcam underside above the tilt axis
COL_XY = [(P["col_r"] * math.cos(math.radians(45 + 90 * k)),
           P["col_r"] * math.sin(math.radians(45 + 90 * k))) for k in range(4)]
CLAMP_HOLE_Y = P["table_edge_y"] + 22.0     # M8 screw 22 mm in from the table edge
CLAMP_Y_END = P["table_edge_y"] + 37.0      # top bar end, clear of the round housing


# ------------------------------------------------------------------- helpers
def box(x0, x1, y0, y1, z0, z1) -> cq.Workplane:
    return (cq.Workplane("XY")
            .box(x1 - x0, y1 - y0, z1 - z0, centered=False)
            .translate((x0, y0, z0)))


def cyl(d, z0, z1, x=0.0, y=0.0) -> cq.Workplane:
    return cq.Workplane("XY").circle(d / 2).extrude(z1 - z0).translate((x, y, z0))


def cyl_x(d, x0, x1, y, z) -> cq.Workplane:
    return (cq.Workplane("YZ").circle(d / 2).extrude(x1 - x0)
            .translate((x0, y, z)))


def cyl_y(d, y0, y1, x, z) -> cq.Workplane:
    return (cq.Workplane("XZ").circle(d / 2).extrude(-(y1 - y0))
            .translate((x, y0, z)))


def hexagon(af, z0, z1, x=0.0, y=0.0) -> cq.Workplane:
    return (cq.Workplane("XY").polygon(6, af / math.cos(math.pi / 6))
            .extrude(z1 - z0).translate((x, y, z0)))


def slot_y(w, length, z0, z1, x, y) -> cq.Workplane:
    """Stadium slot, long along Y, total length `length`, width w."""
    return (cq.Workplane("XY").slot2D(length, w, angle=90)
            .extrude(z1 - z0).translate((x, y, z0)))


# --------------------------------------------------------------------- gears
def _inv(a):
    return math.tan(a) - a


def gear_outline(m, z, pa_deg=20.0, flank_pts=12, add=1.0):
    """Closed list of 2D points of an external involute spur gear.
    Tooth 0 is centred on +X."""
    pa = math.radians(pa_deg)
    r = m * z / 2
    rb = r * math.cos(pa)
    ra = r + add * m
    rf = r - 1.25 * m
    psi = math.pi / (2 * z)

    def phi(rr):
        rr = max(rr, rb)
        ar = math.acos(min(1.0, rb / rr))
        return psi + _inv(pa) - _inv(ar)

    r_start = max(rf, rb)
    radii = [r_start + (ra - r_start) * i / (flank_pts - 1) for i in range(flank_pts)]
    pts = []
    step = 2 * math.pi / z
    for k in range(z):
        c = k * step
        lower = []
        if rf < rb:
            lower.append((rf, c - phi(rb)))
        lower += [(rr, c - phi(rr)) for rr in radii]
        upper = [(rr, c + phi(rr)) for rr in reversed(radii)]
        if rf < rb:
            upper.append((rf, c + phi(rb)))
        for rr, a in lower + upper:
            pts.append((rr * math.cos(a), rr * math.sin(a)))
        # root arc to the next tooth
        a0 = c + phi(rb if rf < rb else rf)
        a1 = c + step - phi(rb if rf < rb else rf)
        for i in range(1, 4):
            a = a0 + (a1 - a0) * i / 4
            pts.append((rf * math.cos(a), rf * math.sin(a)))
    return pts


def spur(m, z, face, z0, x=0.0, y=0.0, rot_deg=0.0, add=1.0) -> cq.Workplane:
    pts = gear_outline(m, z, add=add)
    g = cq.Workplane("XY").polyline(pts).close().extrude(face)
    return g.rotate((0, 0, 0), (0, 0, 1), rot_deg).translate((x, y, z0))


# ------------------------------------------------------------- printed parts
def base_plate():
    t = P["bp_t"]
    z1 = Z_TUB_BOT
    z0 = z1 - t
    p = cyl(P["tub_d"], z0, z1)
    # electronics bosses for a 90 x 70 perfboard (holes 82 x 62)
    for x in (-41, 41):
        for y in (14, 76):
            p = p.union(cyl(8, z1, z1 + 8, x, y))
            p = p.cut(cyl(P["f_insert3"], z1 + 1, z1 + 8.01, x, y))
    # housing screws into the column inserts, counterbored from below
    for x, y in COL_XY:
        p = p.cut(cyl(P["f_m3"], z0 - 1, z1 + 1, x, y))
        p = p.cut(cyl(6.5, z0 - 1, z0 + 3.0, x, y))
    # four 12 mm stick-on rubber feet, 1 mm locating recesses
    for k in range(4):
        a = math.radians(90 * k)
        p = p.cut(cyl(12.4, z0 - 1, z0 + 1.0, 92 * math.cos(a), 92 * math.sin(a)))
    return p


def pan_housing():
    r, h, w, d = P["tub_d"] / 2, P["tub_h"], P["wall"], P["deck"]
    t = (cq.Workplane("XY").circle(r).extrude(h).translate((0, 0, -h))
         .faces(">Z").edges().chamfer(P["tub_chamfer"])
         .faces("<Z").edges().chamfer(2.0))
    t = t.cut(cyl(2 * (r - w), -h - 1, -d))
    # columns on the diagonals with heat-set inserts at the bottom
    for cx, cy in COL_XY:
        t = t.union(cyl(P["col_d"], -h, -d + 0.01, cx, cy))
        t = t.cut(cyl(P["f_insert3"], -h - 1, -h + P["insert3_depth"], cx, cy))
    # deck: hub hole, lazy susan bottom ring bolts, access hole, bracket screws
    t = t.cut(cyl(P["hub_od"] + 6, -d - 1, 1))
    for k in range(4):
        a = math.radians(45 + 90 * k)
        t = t.cut(cyl(4.5, -d - 1, 1, P["sus_bot_r"] * math.cos(a), P["sus_bot_r"] * math.sin(a)))
    ax, ay, ad = P["sus_access"]
    t = t.cut(cyl(ad, -d - 1, 1, ax, ay))
    for x in (-15, 15):   # slotted +/-1.5 mm along Y to set the gear mesh
        t = t.cut(slot_y(P["f_m3"], P["f_m3"] + 3.0, -d - 1, 1, x, BRACKET_SCREW_Y))
    # two-tier look: shallow recessed band around the wall
    z0b, z1b = P["band_z"]
    t = t.cut(cyl(2 * r + 2, z0b, z1b).cut(cyl(2 * (r - P["band_depth"]), z0b - 1, z1b + 1)))
    # back wall (-Y, table side): DC jack, power switch, laser arm switch, USB slot, vents
    for x in (50, 30, -30):
        t = t.cut(cyl_y(12.0, -r - 2, -90, x, -60))
    t = t.cut(box(-60, -38, -r - 2, -85, -89, -75))   # cable slot: webcam USB-A plug (16 x 8) and the Nano USB lead
    for i in range(5):
        x = -12 + 6 * i
        t = t.cut(box(x - 1.5, x + 1.5, -r - 2, -100, -80, -45))
    # armour bolt heads around the upper tier (clear of the front light)
    for k in range(16):
        a = math.radians(11.25 + 22.5 * k)
        d = cq.Vector(math.cos(a), math.sin(a), 0)
        t = t.union(cq.Workplane().add(cq.Solid.makeCylinder(2.5, 2.0, d * (r - 0.5) + cq.Vector(0, 0, -14), d)))
    # front: laser-armed status light
    t = t.cut(cyl_y(5.2, 100, r + 2, 0, -15))
    # lower tier: vertical flutes all round, except behind the back panel and the nameplate
    for k in range(36):
        a = 10.0 * k + 5.0
        if 200 < a < 340 or 72 < a < 108:
            continue
        ar = math.radians(a)
        fl = box(-1.0, 1.0, r - 1.0, r + 2, -86, -42).rotate((0, 0, 0), (0, 0, 1), a - 90)
        t = t.cut(fl)
    # front nameplate on the lower tier: raised plate, engraved name
    plate = (cq.Workplane("XZ").rect(64, 16).extrude(-3.0).edges("|Y").fillet(3.0)
             .translate((0, r - 1.5, -60)))
    plate = plate.intersect(cyl(2 * r + 2, -70, -50))
    t = t.union(plate)
    txt = cq.Workplane("XZ").text("LT-1  SENTRY", 7.0, -0.8, kind="bold").translate((0, r + 1.5 + 0.01, -60))
    return t.cut(txt)


def motor_bracket():
    mx, my = MOTOR_XY
    x0, x1 = -25, 25
    wall_y0, wall_y1 = -85.5, -77.5
    b = box(x0, x1, wall_y0, wall_y1, Z_SHELF_BOT, -P["deck"])           # wall plate
    b = b.union(box(x0, x1, wall_y0, -12, Z_SHELF_BOT, Z_SHELF_TOP))     # shelf
    b = b.union(box(-4, 4, -26, -18, Z_SHELF_TOP - 0.01, Z_SHELF_TOP + 6))  # hall sensor boss
    # gussets
    for gx0 in (x0, x1 - 4):
        g = (cq.Workplane("YZ")
             .polyline([(wall_y1, Z_SHELF_TOP), (wall_y1, -10), (-50, Z_SHELF_TOP)])
             .close().extrude(4).translate((gx0, 0, 0)))
        b = b.union(g)
    # pilot hole and motor screw holes (round: the mesh is set by sliding the
    # whole bracket along the deck slots, from above, before the susan goes on)
    b = b.cut(cyl(P["nema_pilot"] + 0.4, Z_SHELF_BOT - 1, Z_SHELF_TOP + 1, mx, my))
    hs = P["nema_holes"] / 2
    for dx in (-hs, hs):
        for dy in (-hs, hs):
            b = b.cut(cyl(P["f_m3"], Z_SHELF_BOT - 1, Z_SHELF_TOP + 1, mx + dx, my + dy))
    # hall sensor lead slot through the boss (sensor face ~2 mm under the magnet)
    b = b.cut(box(-2.5, 2.5, -23.5, -20.5, Z_SHELF_BOT - 1, Z_SHELF_TOP + 7))
    # inserts in the wall plate top (screws come down through the deck slots)
    for x in (-15, 15):
        b = b.cut(cyl(P["f_insert3"], -P["deck"] - P["insert3_depth"], -P["deck"] + 1, x, BRACKET_SCREW_Y))
    return b


def pinion():
    mx, my = MOTOR_XY
    # tooth 0 points +X; rotate so a tooth points +Y (towards the gear centre)
    p = spur(P["m"], P["z_pinion"], P["pinion_face"], Z_PIN_BOT, mx, my, rot_deg=90)
    p = p.union(cyl(P["pinion_collar_d"], Z_COLLAR_BOT, Z_PIN_BOT + 0.01, mx, my))
    # D bore: round 5.15 with a flat 4.65 across (flat on the +X side)
    bore = cyl(P["f_shaft"], Z_COLLAR_BOT - 1, Z_PIN_TOP + 1, mx, my)
    flat_x = P["shaft_flat"] - P["f_shaft"] / 2
    bore = bore.cut(box(mx + flat_x, mx + 5, my - 5, my + 5, Z_COLLAR_BOT - 2, Z_PIN_TOP + 2))
    p = p.cut(bore)
    # M3 grub along +X onto the flat, with a nut slot open at the bottom
    zg = Z_COLLAR_BOT + 5.0   # 11 mm above the motor face, on the D flat
    p = p.cut(cyl_x(3.2, mx, mx + 10, my, zg))
    p = p.cut(box(mx + 3.6, mx + 3.6 + 2.7, my - P["f_nut3"] / 2, my + P["f_nut3"] / 2,
                  Z_COLLAR_BOT - 1, zg + 2.9))
    return p


def pan_gear():
    # a tooth gap faces -Y so the pinion tooth (pointing +Y) sits in it
    step = 360 / P["z_gear"]
    g = spur(P["m"], P["z_gear"], P["gear_face"], Z_GEAR_BOT, rot_deg=-90 + step / 2, add=P["gear_addendum"])
    g = g.cut(cyl(P["bore"], Z_GEAR_BOT - 1, Z_GEAR_TOP + 1))
    for adeg in (90, 210, 330):
        a = math.radians(adeg)
        x, y = 18.5 * math.cos(a), 18.5 * math.sin(a)
        g = g.cut(cyl(P["f_m3"], Z_GEAR_BOT - 1, Z_GEAR_TOP + 1, x, y))
        g = g.cut(cyl(6.0, Z_GEAR_BOT - 1, Z_GEAR_BOT + 3.2, x, y))
    # homing magnet pocket (6 x 3 disc magnet) at r 22 on -Y, from below
    g = g.cut(cyl(6.2, Z_GEAR_BOT - 1, Z_GEAR_BOT + 3.2, 0, -22))
    return g


def turntable():
    t = (cq.Workplane("XY").circle(P["tt"] / 2).extrude(P["tt_t"])
         .faces(">Z").edges().chamfer(P["tt_chamfer"]).translate((0, 0, Z_TT_BOT)))
    t = t.union(cyl(P["hub_od"], Z_GEAR_TOP, Z_TT_BOT + 0.01))
    t = t.cut(cyl(P["bore"], Z_GEAR_TOP - 1, Z_TT_TOP + 1))
    # gear inserts in the hub bottom
    for adeg in (90, 210, 330):
        a = math.radians(adeg)
        t = t.cut(cyl(P["f_insert3"], Z_GEAR_TOP - 1, Z_GEAR_TOP + P["insert3_depth"],
                      18.5 * math.cos(a), 18.5 * math.sin(a)))
    # lazy susan top ring: M4 inserts from below
    for k in range(4):
        a = math.radians(90 * k)
        t = t.cut(cyl(P["f_insert4"], Z_TT_BOT - 1, Z_TT_BOT + 6,
                      P["sus_top_r"] * math.cos(a), P["sus_top_r"] * math.sin(a)))
    # skirt over the 8 mm gap to the housing, hides the lazy susan
    t = t.union(cyl(P["tt"], 2.0, Z_TT_BOT + 0.01).cut(cyl(P["tt"] - 2.8, 1.0, Z_TT_BOT + 1)))
    # styling: round lightening pockets on the visible rim, 1.5 mm deep
    for adeg in (45, 90, 135, 225, 270, 315):
        a = math.radians(adeg)
        t = t.cut(cyl(14.0, Z_TT_TOP - 1.5, Z_TT_TOP + 1, 88 * math.cos(a), 88 * math.sin(a)))
    # arm feet inserts from the top
    fx = P["arm_in"] - P["foot_len"] / 2
    for x in (-fx, fx):
        for y in P["foot_screw_y"]:
            t = t.cut(cyl(P["f_insert3"], Z_TT_TOP - P["tt_insert_depth"], Z_TT_TOP + 1, x, y))
    return t


def inset(pts, d, open_edge=None):
    """Offset a closed (y, z) polygon inward by d (counter-clockwise points)."""
    n = len(pts)
    lines = []
    for i in range(n):
        (y0, z0), (y1, z1) = pts[i], pts[(i + 1) % n]
        L = math.hypot(y1 - y0, z1 - z0)
        ny, nz = -(z1 - z0) / L, (y1 - y0) / L          # left normal = inward for CCW
        dd = -1.0 if i == open_edge else d                # the open edge moves outward 1 mm
        lines.append(((y0 + ny * dd, z0 + nz * dd), (y1 - y0, z1 - z0)))
    out = []
    for i in range(n):
        (p, u), (q, v) = lines[i - 1], lines[i]
        den = u[0] * v[1] - u[1] * v[0]
        t = ((q[0] - p[0]) * v[1] - (q[1] - p[1]) * v[0]) / den
        out.append((round(p[0] + u[0] * t, 3), round(p[1] + u[1] * t, 3)))
    return out


ARM_OUT = [(-45, 16), (45, 16), (45, 30), (26, Z_AXIS - 16), (26, Z_AXIS)]   # (y, z), mirrored, round top r 26
ARM_IN = [(-42, 22), (42, 22), (42, 0), (23, 0), (23, Z_AXIS)]
_ai = inset([(-45, 16), (45, 16), (45, 30), (26, Z_AXIS - 16), (26, Z_AXIS + 30), (-26, Z_AXIS + 30), (-26, Z_AXIS - 16), (-45, 30)], 3)
ARM_IN[2], ARM_IN[3] = _ai[2], _ai[3]                                       # 3 mm walls along the taper
ARM_IN[0], ARM_IN[1] = (-42, 22), (42, 22)
COVER_BOSSES = [(-35.0, 27.0), (35.0, 27.0), (0.0, Z_AXIS + 15)]          # (y, z) cover screw bosses


def profile_yz(pts, r, x0, t):
    """Closed YZ profile: pts up one side (y, z), a top arc of radius r about the tilt axis, mirrored back down."""
    pts = [(y, z) for y, z in pts]
    w = cq.Workplane("YZ").polyline(pts).threePointArc((0, Z_AXIS + r), (-pts[-1][0], pts[-1][1]))
    for y, z in reversed(pts[2:-1]):
        w = w.lineTo(-y, z)
    return w.close().extrude(t).translate((x0, 0, 0))


def yoke():
    """One-piece U yoke: base plate on the turntable and two hollow tapered arms."""
    ai, ao = P["arm_in"], P["arm_out"]
    w, fs = P["arm_w"] / 2, P["foot_screw_y"]
    y = box(-ai, ai, -w, w + 3, Z_TT_TOP, Z_TT_TOP + P["foot_t"])
    for side in (-1, 1):
        xin = side * ai
        xwall = side * (ai + (P["servo_arm_t"] if side < 0 else P["bear_arm_t"]))
        x0, x1 = sorted((xin, side * ao))
        y = y.union(profile_yz(ARM_OUT, P["arm_r"], x0, x1 - x0))
        c0, c1 = sorted((xwall, side * (ao + 0.1)))
        y = y.cut(profile_yz(ARM_IN, P["arm_r"] - 3, c0, c1 - c0))
        for by, bz in COVER_BOSSES:
            b0, b1 = sorted((xwall - side * 0.5, side * ao))
            y = y.union(cyl_x(8.0, b0, b1, by, bz))
            i0, i1 = sorted((side * (ao - P["insert3_depth"]), side * (ao + 0.5)))
            y = y.cut(cyl_x(P["f_insert3"], i0, i1, by, bz))
    # cable hole over the hub bore, servo lead hole and groove to it
    y = y.cut(cyl(30.0, Z_TT_TOP - 1, Z_TT_TOP + P["foot_t"] + 1))
    y = y.cut(cyl_x(8.0, -ai - P["servo_arm_t"] - 1, -ai + 1, -20, Z_TT_TOP + 12))
    y = y.cut(box(-ai, -14, -24, -16, Z_TT_TOP + P["foot_t"] - 3, Z_TT_TOP + P["foot_t"] + 0.01))
    # zip-tie anchor behind the head for the moving cable loop (two slots joined by a tunnel underneath)
    for zx in (-9, 9):
        y = y.cut(box(zx - 2, zx + 2, -27, -23, Z_TT_TOP - 1, Z_TT_TOP + P["foot_t"] + 1))
    y = y.cut(box(-9, 9, -27, -23, Z_TT_TOP - 0.01, Z_TT_TOP + 2))
    # turntable screws, counterbored from the top, clear of the head at rest
    fx = ai - P["foot_len"] / 2
    for sx in (-fx, fx):
        for sy in fs:
            y = y.cut(cyl(P["f_m3"], Z_TT_TOP - 1, Z_TT_TOP + P["foot_t"] + 1, sx, sy))
            y = y.cut(cyl(6.0, Z_TT_TOP + P["foot_t"] - 3.2, Z_TT_TOP + P["foot_t"] + 1, sx, sy))
    # MG90S pocket through the servo arm's inner wall (tabs on its outer face)
    t = P["servo_arm_t"]
    yc = 22.8 / 2 - 5.95
    y = y.cut(box(-ai - t - 1, -ai + 1, yc - 22.9 / 2, yc + 22.9 / 2, Z_AXIS - 6.25, Z_AXIS + 6.25))
    for sy in (yc - 13.9, yc + 13.9):
        y = y.cut(cyl_x(1.7, -ai - t - 1, -ai + 1, sy, Z_AXIS))
    # 608 pocket in the bearing arm's inner wall, lip keeps the outer race
    y = y.cut(cyl_x(P["f_608"], ai - 1, ai + 7.0, 0, Z_AXIS))
    y = y.cut(cyl_x(19.0, ai, ai + P["bear_arm_t"] + 1, 0, Z_AXIS))
    return y


def arm_cover(side):
    ao, t = P["arm_out"], P["cover_t"]
    x0 = ao if side > 0 else -ao - t
    c = profile_yz(ARM_OUT, P["arm_r"], x0, t)
    for by, bz in COVER_BOSSES:
        c = c.cut(cyl_x(P["f_m3"], x0 - 1, x0 + t + 1, by, bz))
    # styling: lightening-pocket look on the outer face (1.2 mm deep) and a ring around the pivot
    xo = x0 + t if side > 0 else x0
    p0, p1 = sorted((xo, xo - side * 1.2))
    pocket = (cq.Workplane("YZ").polyline([(-33, 34), (33, 34), (24, 70), (-24, 70)]).close()
              .extrude(p1 - p0 + 0.02).translate((p0 - 0.01, 0, 0)).edges("|X").fillet(4.0))
    c = c.cut(pocket)
    ring = cyl_x(40.0, p0 - 0.01, p1 + 0.01, 0, Z_AXIS).cut(cyl_x(36.0, p0 - 1, p1 + 1, 0, Z_AXIS))
    return c.cut(ring)


HEAD_OUT = [(-34, -22), (22, -22), (36, -10), (38, 4), (26, 22), (-34, 22)]     # (y, z above axis), armoured wedge
HEAD_IN = inset(HEAD_OUT, 3, open_edge=5)                                      # back edge left open
HEAD_BOSSES = [(sx * 50.5, sz * 15.5) for sx in (-1, 1) for sz in (-1, 1)]     # (x, z above axis)
BARREL_RIBS = (70.0, 92.0, 114.0)                                              # rib ring starts, 6 mm long
WEBCAM_Y = -8.0                                                                # webcam centre, behind the axis


def prism_x(pts, x0, x1):
    return (cq.Workplane("YZ").polyline([(y, Z_AXIS + z) for y, z in pts]).close()
            .extrude(x1 - x0).translate((x0, 0, 0)))


def head():
    """Armoured head: wedge glacis, mantlet and a long ribbed barrel shroud around the laser, webcam sight box on top."""
    ci, ct = P["cradle_in"], P["cradle_t"]
    A = Z_AXIS
    h = prism_x(HEAD_OUT, -ci - ct, ci + ct).edges("|X").chamfer(2.0).faces("<X or >X").edges().chamfer(1.5)
    h = h.cut(prism_x(HEAD_IN, -ci, ci))                              # hollow, open at the back
    for bx, bz in HEAD_BOSSES:                                       # back cover screw bosses
        h = h.union(cyl_y(8.0, -34, -16, bx, A + bz))
        h = h.cut(cyl_y(P["f_insert3"], -34.1, -34 + P["insert3_depth"], bx, A + bz))
    # servo horn side: hub clearance + two M2 pilots; bearing side: boss on the 608 inner race
    h = h.cut(cyl_x(7.0, -ci - ct - 1, -ci + 1, 0, A))
    for z in (A - 10, A + 10):
        h = h.cut(cyl_x(1.7, -ci - ct - 1, -ci + 1, 0, z))
    h = h.union(cyl_x(11.0, ci + ct - 0.01, P["arm_in"], 0, A))
    h = h.cut(cyl_x(P["f_m8"], ci - 1, P["arm_in"] + 1, 0, A))
    # mantlet, barrel, rib rings and muzzle; the laser sits in the muzzle, its leads run back down the barrel
    h = h.union(cyl_y(34.0, 33, 46, 0, A))
    h = h.union(cyl_y(16.0, 45.99, BARREL_END, 0, A))
    for y0 in BARREL_RIBS:
        h = h.union(cyl_y(20.0, y0, y0 + 6, 0, A))
    h = h.union(cyl_y(22.0, BARREL_END - 22, BARREL_END, 0, A))
    # muzzle socket for the swappable emitter tip: D-shaped (flat on top) so the tip only goes in one way,
    # 3-pin female header at the bottom of the socket, harness down a 4 mm channel to the head
    h = h.cut(tip_plug(P["f_tip"], TIP_Y0 - 0.2, BARREL_END + 1, P["tip_flat"] + 0.2))
    h = h.cut(box(-4.2, 4.2, TIP_Y0 - 9, TIP_Y0 + 0.01, A - 1.7, A + 1.7))   # female header 7.6 x 2.5 x 8.5
    h = h.cut(cyl_y(4.0, 30, TIP_Y0 - 8.9, 0, A))
    h = h.cut(cyl(2.5, A - 12, A, 0, BARREL_END - 7))                # M3 grub (tapped) from below holds the tip
    # bolt heads along the upper glacis
    gy, gz = (38 + 26) / 2, (4 + 22) / 2
    n = (18 / math.hypot(18, 12), 12 / math.hypot(18, 12))            # outward normal of the upper glacis
    for bx in (-44, -24, 24, 44):
        base = cq.Vector(bx, gy - n[0] * 0.5, A + gz - n[1] * 0.5)
        h = h.union(cq.Workplane().add(cq.Solid.makeCylinder(2.0, 2.0, base, cq.Vector(0, n[0], n[1]))))
    # webcam sight box on top: open front for the lens, cable slot at the back, 1/4-20 screw from inside
    wy0, wy1 = WEBCAM_Y - 15, WEBCAM_Y + 15
    h = h.union(box(-41, 41, wy0 - 2, wy1 + 4, A + 22, A + 47).edges("|Y or |X").chamfer(1.5))
    h = h.cut(box(-38, 38, wy0, wy1 + 5, A + WEBCAM_Z, A + 44))
    h = h.union(box(-ci, ci, wy0, wy1, A + WEBCAM_Z - 3, A + WEBCAM_Z))  # webcam shelf, wall to wall
    h = h.cut(box(-7, 7, wy0 - 3, wy0 + 1, A + WEBCAM_Z, A + WEBCAM_Z + 9))
    h = h.cut(cyl(6.5, A + WEBCAM_Z - 4, A + WEBCAM_Z + 1, 0, WEBCAM_Y))
    return h


def tip_plug(d, y0, y1, flat):
    """D-shaped plug along +Y on the tilt axis, flat at z = axis + flat."""
    return cyl_y(d, y0, y1, 0, Z_AXIS).intersect(box(-d, d, y0 - 1, y1 + 1, Z_AXIS - d, Z_AXIS + flat))


def tip_common(front):
    """Plug that slides into the muzzle socket plus a 22 mm muzzle face; male pins face the socket header."""
    A = Z_AXIS
    t = tip_plug(16.0, TIP_Y0, BARREL_END + 0.01, P["tip_flat"])
    t = t.union(cyl_y(22.0, BARREL_END, BARREL_END + 6, 0, A))
    t = t.union(front)
    t = t.cut(box(-4.0, 4.0, TIP_Y0 - 0.1, TIP_Y0 + 6, A - 1.4, A + 1.4))      # male header spacer, pins out the back
    t = t.cut(cyl_y(9.0, TIP_Y0 + 5.9, BARREL_END + 0.5, 0, A))                # cavity: resistors and joints
    t = t.cut(box(-1.5, 1.5, BARREL_END - 9, BARREL_END - 5, A - 8.5, A - 6.5))  # grub screw flat
    return t


def tip_laser():
    """Visible Class 2 laser tip: ported muzzle brake, 6 mm module glued in its bore."""
    A, y0 = Z_AXIS, BARREL_END + 6
    f = cyl_y(20.0, y0 - 0.01, y0 + 8, 0, A)
    t = tip_common(f)
    t = t.cut(cyl_y(P["f_laser"], BARREL_END + 0.4, y0 + 8.1, 0, A))
    for sx in (-1, 1):                                                       # side ports
        x0, x1 = sorted((sx * 4.5, sx * 11))
        t = t.cut(box(x0, x1, y0 + 1.5, y0 + 6, A - 2.5, A + 2.5))
    return t.faces(">Y").edges().chamfer(1.0)


def tip_ir():
    """IR laser-tag tip: 5 mm 940 nm LED in a printed collimating sleeve under a flared hood."""
    A, y0 = Z_AXIS, BARREL_END + 6
    cone = cq.Workplane().add(cq.Solid.makeCone(10.0, 8.0, 12.0, cq.Vector(0, y0 - 0.01, A), cq.Vector(0, 1, 0)))
    t = tip_common(cone)
    for k in range(6):                                                       # hood flutes
        a = math.radians(30 + 60 * k)
        t = t.cut(cq.Workplane().add(cq.Solid.makeCylinder(1.2, 10.0, cq.Vector(9.6 * math.cos(a), y0 + 3, A + 9.6 * math.sin(a)),
                                                            cq.Vector(0, 1, 0))))
    t = t.cut(cyl_y(6.1, BARREL_END - 0.2, BARREL_END + 1.2, 0, A))           # LED flange 5.8
    t = t.cut(cyl_y(5.15, BARREL_END + 1.0, y0 + 12.1, 0, A))                # LED body + sleeve to the aperture
    return t.faces(">Y").edges().chamfer(0.6)


def head_back():
    ci, ct, A = P["cradle_in"], P["cradle_t"], Z_AXIS
    b = box(-ci - ct, ci + ct, -37, -34, A - 22, A + 22)
    for bx, bz in HEAD_BOSSES:
        b = b.cut(cyl_y(P["f_m3"], -38, -33, bx, A + bz))
    b = b.cut(cyl_y(6.0, -38, -33, 0, A - 10))                        # laser leads out to the cable loop
    return b


# ------------------------------------------------------- reference hardware
def hardware():
    mx, my = MOTOR_XY
    hw = {}
    n = P["nema"] / 2
    m = box(mx - n, mx + n, my - n, my + n, Z_SHELF_BOT - P["nema_len"], Z_SHELF_BOT)
    m = m.union(cyl(22.0, Z_SHELF_BOT, Z_SHELF_BOT + 2.0, mx, my))
    hw["hw_nema17"] = m
    sh = cyl(5.0, Z_SHELF_BOT + 2.0, Z_SHELF_BOT + 24.0, mx, my)
    sh = sh.cut(box(mx + 2.0, mx + 3, my - 3, my + 3, Z_SHELF_BOT + 6, Z_SHELF_BOT + 25))
    hw["hw_shaft"] = sh
    s = P["sus"] / 2
    hw["hw_lazy_susan"] = box(-s, s, -s, s, 0, P["sus_h"]).cut(cyl(P["sus_id"], -1, P["sus_h"] + 1))
    # MG90S: tabs on the arm outer face, top of case inward
    ai, t = P["arm_in"], P["servo_arm_t"]
    xo = -ai - t
    yc = 22.8 / 2 - 5.95
    hh = P["servo_horn_h"]
    sv = box(xo - 18.5, xo + 6.5, yc - 11.4, yc + 11.4, Z_AXIS - 6.1, Z_AXIS + 6.1)
    sv = sv.union(box(xo - 2.5, xo, yc - 16.25, yc + 16.25, Z_AXIS - 6.1, Z_AXIS + 6.1))
    sv = sv.union(cyl_x(5.0, xo + 6.5, xo + hh - 2.0, 0, Z_AXIS))
    sv = sv.union(cyl_x(20.0, xo + hh - 2.0, xo + hh, 0, Z_AXIS))  # horn disc
    hw["hw_mg90s"] = sv
    hw["hw_608"] = cyl_x(22.0, ai, ai + 7.0, 0, Z_AXIS).cut(cyl_x(8.0, ai - 1, ai + 8, 0, Z_AXIS))
    hw["hw_m8_bolt"] = cyl_x(7.9, P["cradle_in"] - 7.0, ai + P["bear_arm_t"] + 2, 0, Z_AXIS)
    hw["hw_webcam"] = box(-37.5, 37.5, WEBCAM_Y - 15, WEBCAM_Y + 15, Z_AXIS + WEBCAM_Z, Z_AXIS + WEBCAM_Z + 30)
    hw["hw_ir_led"] = cyl_y(5.0, BARREL_END + 1.2, BARREL_END + 9.8, 0, Z_AXIS).union(
        cyl_y(5.8, BARREL_END + 0.2, BARREL_END + 1.2, 0, Z_AXIS))
    hw["hw_tip_socket"] = box(-3.8, 3.8, TIP_Y0 - 8.5, TIP_Y0, Z_AXIS - 1.25, Z_AXIS + 1.25)
    return hw


# ------------------------------------------------------------ registry
@dataclass
class Part:
    name: str
    build: object
    material: str
    orient: tuple  # (axis, angle_deg) rotations applied in order for printing
    qty: int = 1
    note: str = ""
    fitted: bool = True   # False: a spare that swaps with a fitted part (kept out of the assembly checks)


PARTS = [
    Part("base_plate", base_plate, "PETG, 4 walls, 25% gyroid", (), 1, "flat, bosses up"),
    Part("pan_housing", pan_housing, "PETG, 4 walls, 20% gyroid", (("X", 180),), 1, "deck on the bed, open bottom up"),
    Part("motor_bracket", motor_bracket, "PETG, 5 walls, 40% gyroid", (), 1, "shelf flat on the bed"),
    Part("pinion", pinion, "PETG, 100% infill, 0.12 mm layers", (), 1, "collar down"),
    Part("pan_gear", pan_gear, "PETG, 100% infill, 0.12 mm layers", (), 1, "flat"),
    Part("turntable", turntable, "PETG, 5 walls, 30% gyroid", (("X", 180),), 1, "plate top on the bed, hub up"),
    Part("yoke", yoke, "PETG, 4 walls, 30% gyroid", (), 1, "base plate on the bed, arms up (608 and servo pockets bridge)"),
    Part("servo_cover", lambda: arm_cover(-1), "PETG, 3 walls, 20% gyroid", (("Y", 90),), 1, "flat"),
    Part("bearing_cover", lambda: arm_cover(1), "PETG, 3 walls, 20% gyroid", (("Y", -90),), 1, "flat"),
    Part("head", head, "PETG, 4 walls, 25% gyroid", (("X", 90),), 1, "open back on the bed, barrel up"),
    Part("head_back", head_back, "PETG, 3 walls, 20% gyroid", (("X", 90),), 1, "flat"),
    Part("tip_ir", tip_ir, "PETG, 100% infill, 0.12 mm layers", (("X", -90),), 1, "plug end on the bed"),
    Part("tip_laser", tip_laser, "PETG, 100% infill, 0.12 mm layers", (("X", -90),), 1, "plug end on the bed", fitted=False),
]

PAN_GROUP = ["turntable", "pan_gear", "yoke", "servo_cover", "bearing_cover", "head", "head_back",
             "hw_mg90s", "hw_608", "hw_m8_bolt", "hw_webcam", "hw_ir_led", "hw_tip_socket", "tip_ir"]
TILT_GROUP = ["head", "head_back", "hw_webcam", "hw_ir_led", "hw_tip_socket", "tip_ir", "hw_m8_bolt"]


def build_all():
    parts = {p.name: p.build() for p in PARTS if p.fitted}
    return parts, hardware()


def build_spares():
    return {p.name: p.build() for p in PARTS if not p.fitted}


def print_oriented(shape: cq.Workplane, orient) -> cq.Workplane:
    s = shape
    for axis, ang in orient:
        vec = {"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}[axis]
        s = s.rotate((0, 0, 0), vec, ang)
    bb = s.val().BoundingBox()
    return s.translate((-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))


def export_all(out_dir):
    import os
    parts, hw = build_all()
    spares = build_spares()
    for sub in ("step", "stl", "3mf"):
        os.makedirs(os.path.join(out_dir, sub), exist_ok=True)
    asm = cq.Assembly(name="laser_tracker")
    palette = {"hw": cq.Color(0.55, 0.55, 0.6)}
    for p in PARTS:
        shp = parts[p.name] if p.fitted else spares[p.name]
        if p.fitted:
            asm.add(shp, name=p.name, color=cq.Color(0.95, 0.55, 0.15))
        po = print_oriented(shp, p.orient)
        cq.exporters.export(po, os.path.join(out_dir, "step", f"{p.name}.step"))
        cq.exporters.export(po, os.path.join(out_dir, "stl", f"{p.name}.stl"), tolerance=0.01, angularTolerance=0.1)
        cq.exporters.export(po, os.path.join(out_dir, "3mf", f"{p.name}.3mf"), tolerance=0.01, angularTolerance=0.1)
    for k, shp in hw.items():
        asm.add(shp, name=k, color=palette["hw"])
    asm.save(os.path.join(out_dir, "laser_tracker_assembly.step"))
    return parts, hw


if __name__ == "__main__":
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    export_all(os.path.join(here, "..", "exports"))
    print("exported")
