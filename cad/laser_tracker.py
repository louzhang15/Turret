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
    tub_d=220.0, tub_h=95.0, wall=3.0, deck=5.0, tub_chamfer=3.0,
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
    axis_h=62.0,          # tilt axis above turntable top
    servo_horn_h=13.0,    # MG90S tab top to horn face (measure yours)
    arm_in=64.0,          # arm inner faces at +/- arm_in
    servo_arm_t=8.0, bear_arm_t=10.0, arm_w=70.0, arm_top=18.0, arm_r=26.0, foot_screw_y=29.0,
    foot_len=14.0, foot_t=6.0,
    cradle_in=55.0, cradle_t=4.0, cradle_d=44.0, cradle_r=25.0,
    # fits
    f_608=22.10, f_m3=3.4, f_insert3=4.0, insert3_depth=7.0, tt_insert_depth=6.0,
    f_insert4=5.6, f_m8=8.4, f_laser=6.2, f_shaft=5.15, shaft_flat=4.65,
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
    r = P["tub_d"] / 2
    p = cyl(P["tub_d"], z0, z1)
    tw = P["bp_tail_w"] / 2
    p = p.union(box(-tw, tw, P["bp_y_min"], 0, z0, z1))
    # electronics bosses for a 90 x 70 perfboard (holes 82 x 62)
    for x in (-41, 41):
        for y in (14, 76):
            p = p.union(cyl(8, z1, z1 + 8, x, y))
            p = p.cut(cyl(P["f_insert3"], z1 + 1, z1 + 8.01, x, y))
    # housing screws into the column inserts, counterbored from below
    for x, y in COL_XY:
        p = p.cut(cyl(P["f_m3"], z0 - 1, z1 + 1, x, y))
        p = p.cut(cyl(6.5, z0 - 1, z0 + 3.0, x, y))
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
    # +X wall: DC jack, power switch, laser arm switch, USB slot
    for y, dia in ((50, 12.0), (25, 12.0), (0, 12.0)):
        t = t.cut(cyl_x(dia, 85, r + 1, y, -60))
    t = t.cut(box(80, r + 1, 53, 67, -88, -76))
    # -X wall vents
    for i in range(5):
        y = -16 + 8 * i
        t = t.cut(box(-r - 1, -95, y - 1.5, y + 1.5, -80, -40))
    return t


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
    # arm feet inserts from the top
    fx = P["arm_in"] - P["foot_len"] / 2
    for x in (-fx, fx):
        for y in (-P["foot_screw_y"], P["foot_screw_y"]):
            t = t.cut(cyl(P["f_insert3"], Z_TT_TOP - P["tt_insert_depth"], Z_TT_TOP + 1, x, y))
    return t


def arm_profile(x0, t):
    """Yoke side plate: 70 wide at the foot, tapering to a round top of radius arm_r about the tilt axis."""
    w, r = P["arm_w"] / 2, P["arm_r"]
    z0 = Z_TT_TOP
    pts = [(-w, z0), (w, z0), (w, z0 + 20), (r, Z_AXIS - 16), (r, Z_AXIS)]
    prof = (cq.Workplane("YZ").polyline(pts)
            .threePointArc((0, Z_AXIS + r), (-r, Z_AXIS))
            .lineTo(-r, Z_AXIS - 16).lineTo(-w, z0 + 20).close())
    return prof.extrude(t).translate((x0, 0, 0))


def _arm(side):
    """side -1: servo arm (-X), +1: bearing arm (+X)."""
    ai = P["arm_in"]
    t = P["servo_arm_t"] if side < 0 else P["bear_arm_t"]
    w = P["arm_w"] / 2
    x0 = -ai - t if side < 0 else ai
    a = arm_profile(x0, t)
    if side < 0:
        a = a.union(box(-ai, -ai + P["foot_len"], -w, w, Z_TT_TOP, Z_TT_TOP + P["foot_t"]))
    else:
        a = a.union(box(ai - P["foot_len"], ai, -w, w, Z_TT_TOP, Z_TT_TOP + P["foot_t"]))
    fx = side * (ai - P["foot_len"] / 2)
    for y in (-P["foot_screw_y"], P["foot_screw_y"]):
        a = a.cut(cyl(P["f_m3"], Z_TT_TOP - 1, Z_TT_TOP + P["foot_t"] + 1, fx, y))
        a = a.cut(cyl(6.0, Z_TT_TOP + P["foot_t"] - 3.2, Z_TT_TOP + P["foot_t"] + 1, fx, y))
    return a


def arm_servo():
    a = _arm(-1)
    ai, t = P["arm_in"], P["servo_arm_t"]
    # MG90S pocket 22.9 x 12.5; output shaft on the tilt axis, 5.95 mm from the body end
    yc = 22.8 / 2 - 5.95
    a = a.cut(box(-ai - t - 1, -ai + 1, yc - 22.9 / 2, yc + 22.9 / 2, Z_AXIS - 6.25, Z_AXIS + 6.25))
    for y in (yc - 13.9, yc + 13.9):
        a = a.cut(cyl_x(1.7, -ai - t - 1, -ai + 1, y, Z_AXIS))
    return a


def arm_bearing():
    a = _arm(1)
    ai, t = P["arm_in"], P["bear_arm_t"]
    a = a.cut(cyl_x(P["f_608"], ai - 1, ai + 7.0, 0, Z_AXIS))   # 608 pocket, 7 deep
    a = a.cut(cyl_x(19.0, ai, ai + t + 1, 0, Z_AXIS))           # lip leaves the outer race seated
    return a


def cradle():
    ci, ct, cd = P["cradle_in"], P["cradle_t"], P["cradle_d"] / 2
    # round side plates about the tilt axis, joined by the camera platform and a top bar
    rr = P["cradle_r"]
    c = cyl_x(2 * rr, -ci - ct, -ci, 0, Z_AXIS)
    c = c.union(cyl_x(2 * rr, ci, ci + ct, 0, Z_AXIS))
    c = c.intersect(box(-ci - ct - 1, ci + ct + 1, -cd, cd, Z_AXIS - rr - 1, Z_AXIS + rr + 1))  # flat back for the bed
    c = c.union(box(-ci - ct, ci + ct, -cd, cd, Z_AXIS - 16, Z_AXIS - 12))  # camera platform
    c = c.union(box(-ci, ci, -12, 12, Z_AXIS + 19, Z_AXIS + 22))            # top bar over the webcam
    # bearing-side boss touching only the 608 inner race
    c = c.union(cyl_x(11.0, ci + ct - 0.01, P["arm_in"], 0, Z_AXIS))
    c = c.cut(cyl_x(P["f_m8"], ci - 1, P["arm_in"] + 1, 0, Z_AXIS))
    # servo horn side: hub clearance + two M2 pilots
    c = c.cut(cyl_x(7.0, -ci - ct - 1, -ci + 1, 0, Z_AXIS))
    for z in (Z_AXIS - 10, Z_AXIS + 10):
        c = c.cut(cyl_x(1.7, -ci - ct - 1, -ci + 1, 0, z))
    # laser holder under the platform, bore along +Y
    zl = Z_AXIS - 22
    c = c.union(cyl_y(12.0, -cd, cd, 0, zl))
    c = c.union(box(-4, 4, -cd, cd, zl, Z_AXIS - 15.99))
    c = c.cut(cyl_y(P["f_laser"], -cd - 1, cd + 1, 0, zl))
    c = c.cut(cyl(2.5, zl - 7, zl, 0, 16.75))                       # M3 grub (tapped) from below
    # 1/4-20 camera screw hole and zip-tie slots
    c = c.cut(cyl(6.5, Z_AXIS - 17, Z_AXIS - 11))
    for x in (-40, 40):
        for y in (-12, 12):
            c = c.cut(box(x - 1.25, x + 1.25, y - 2.5, y + 2.5, Z_AXIS - 17, Z_AXIS - 11))
    return c


def table_clamp(xc):
    w = P["clamp_w"] / 2
    ztop_plate = Z_TUB_BOT                     # top of base plate tail (-95)
    z_table = Z_TUB_BOT - P["bp_t"]            # table top (-100)
    arm = P["clamp_arm"]
    e = P["table_edge_y"]
    y_sp0, y_sp1 = e - 33.0, e - 3.0          # spine just past the table edge
    z_low_top = z_table - P["throat"]          # -138
    z_low_bot = z_low_top - arm                # -168
    c = box(xc - w, xc + w, y_sp0, CLAMP_Y_END, ztop_plate, ztop_plate + arm)
    c = c.union(box(xc - w, xc + w, y_sp0, y_sp1, z_low_bot, ztop_plate + arm))
    c = c.union(box(xc - w, xc + w, y_sp0, CLAMP_Y_END, z_low_bot, z_low_top))
    c = c.cut(cyl(8.5, z_low_bot - 1, z_low_top + 1, xc, CLAMP_HOLE_Y))
    c = c.cut(hexagon(P["f_nut8"], z_low_top - 7.0, z_low_top + 1, xc, CLAMP_HOLE_Y))  # nut pulled down onto the pocket floor
    return c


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
    hw["hw_webcam"] = box(-37.5, 37.5, -15, 15, Z_AXIS - 12, Z_AXIS + 18)
    hw["hw_laser"] = cyl_y(6.0, P["cradle_d"] / 2 - 10.5, P["cradle_d"] / 2, 0, Z_AXIS - 22)
    hw["hw_table"] = box(-300, 300, P["table_edge_y"], 300, Z_TUB_BOT - P["bp_t"] - 30, Z_TUB_BOT - P["bp_t"])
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


PARTS = [
    Part("base_plate", base_plate, "PETG, 4 walls, 25% gyroid", (), 1, "flat, bosses up"),
    Part("pan_housing", pan_housing, "PETG, 4 walls, 20% gyroid", (("X", 180),), 1, "deck on the bed, open bottom up"),
    Part("motor_bracket", motor_bracket, "PETG, 5 walls, 40% gyroid", (), 1, "shelf flat on the bed"),
    Part("pinion", pinion, "PETG, 100% infill, 0.12 mm layers", (), 1, "collar down"),
    Part("pan_gear", pan_gear, "PETG, 100% infill, 0.12 mm layers", (), 1, "flat"),
    Part("turntable", turntable, "PETG, 5 walls, 30% gyroid", (("X", 180),), 1, "plate top on the bed, hub up"),
    Part("arm_servo", arm_servo, "PETG, 5 walls, 40% gyroid", (("Y", -90),), 1, "outer face on the bed"),
    Part("arm_bearing", arm_bearing, "PETG, 5 walls, 40% gyroid", (("Y", 90),), 1, "outer face on the bed (608 axis vertical)"),
    Part("cradle", cradle, "PETG, 4 walls, 30% gyroid", (("X", 90),), 1, "back face on the bed (laser bore vertical)"),
    Part("table_clamp_L", lambda: table_clamp(-P["clamp_x"]), "PETG, 100% infill", (("Y", 90),), 1, "C profile flat on the bed"),
    Part("table_clamp_R", lambda: table_clamp(P["clamp_x"]), "PETG, 100% infill", (("Y", 90),), 1, "C profile flat on the bed"),
]

PAN_GROUP = ["turntable", "pan_gear", "arm_servo", "arm_bearing", "cradle",
             "hw_mg90s", "hw_608", "hw_m8_bolt", "hw_webcam", "hw_laser"]
TILT_GROUP = ["cradle", "hw_webcam", "hw_laser", "hw_m8_bolt"]


def build_all():
    parts = {p.name: p.build() for p in PARTS}
    return parts, hardware()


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
    for sub in ("step", "stl", "3mf"):
        os.makedirs(os.path.join(out_dir, sub), exist_ok=True)
    asm = cq.Assembly(name="laser_tracker")
    palette = {"hw": cq.Color(0.55, 0.55, 0.6)}
    for p in PARTS:
        shp = parts[p.name]
        asm.add(shp, name=p.name, color=cq.Color(0.95, 0.55, 0.15))
        po = print_oriented(shp, p.orient)
        cq.exporters.export(po, os.path.join(out_dir, "step", f"{p.name}.step"))
        cq.exporters.export(po, os.path.join(out_dir, "stl", f"{p.name}.stl"), tolerance=0.01, angularTolerance=0.1)
        cq.exporters.export(po, os.path.join(out_dir, "3mf", f"{p.name}.3mf"), tolerance=0.01, angularTolerance=0.1)
    for k, shp in hw.items():
        if k == "hw_table":
            continue
        asm.add(shp, name=k, color=palette["hw"])
    asm.save(os.path.join(out_dir, "laser_tracker_assembly.step"))
    return parts, hw


if __name__ == "__main__":
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    export_all(os.path.join(here, "..", "exports"))
    print("exported")
