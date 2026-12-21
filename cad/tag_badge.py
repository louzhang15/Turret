"""Wearable IR laser-tag badge: TSOP38238 receiver, ATtiny85, buzzer, red LED, CR2032.

Frame: front face +Z (the side that faces the turret), badge centred on the origin,
back opening at z = 0 closed by a flat lid. A 25 mm strap runs through two loops on the lid.

Run:  python tag_badge.py   -> exports badge parts to ../exports
"""
from __future__ import annotations

import math
import os

import cadquery as cq

B = dict(
    r=30.0,          # outer hexagon, centre to corner (pointy top): 52 x 60 mm
    wall=2.0, front=2.0, depth=18.0,   # shell: cavity depth, front wall thickness
    plate=1.0,       # raised front plate
    lid_t=2.0, strap_w=27.0, strap_h=3.5,
    boss_x=19.5, pilot=1.7, f_m2=2.4,
    board=(30.0, 32.0, 1.6), board_z=6.0,
    tsop_y=12.0, buzzer_y=-1.0, led_y=-13.0, led_d=5.2,
)
Z_FRONT_IN = B["depth"]                       # inside face of the front wall
Z_FRONT = B["depth"] + B["front"]             # outside of the front wall
Z_PLATE = Z_FRONT + B["plate"]


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl(d, z0, z1, x=0.0, y=0.0):
    return cq.Workplane("XY").circle(d / 2).extrude(z1 - z0).translate((x, y, z0))


def hexagon(r, z0, z1, fillet=0.0):
    w = cq.Workplane("XY").polygon(6, 2 * r).extrude(z1 - z0).rotate((0, 0, 0), (0, 0, 1), 90).translate((0, 0, z0))
    return w.edges("|Z").fillet(fillet) if fillet else w


def inner_r(r, t):
    return r - t / math.cos(math.radians(30))


def badge_shell():
    r = B["r"]
    s = hexagon(r, 0, Z_FRONT, fillet=4.0).faces(">Z").edges().chamfer(1.0)
    s = s.union(hexagon(r - 6, Z_FRONT - 0.01, Z_PLATE, fillet=3.0).faces(">Z").edges().chamfer(0.5))
    s = s.cut(hexagon(inner_r(r, B["wall"]), -1, Z_FRONT_IN, fillet=2.5))
    # engraved ring on the plate and two accent stripes under the LED
    ring = hexagon(r - 9, Z_PLATE - 0.6, Z_PLATE + 1, fillet=2.0).cut(hexagon(r - 9.8, Z_PLATE - 1, Z_PLATE + 2, fillet=1.6))
    s = s.cut(ring)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 5.5, sx * 11.0))
        s = s.cut(box(x0, x1, B["led_y"] - 0.6, B["led_y"] + 0.6, Z_PLATE - 0.6, Z_PLATE + 1))
    # receiver window: counter-sunk so the TSOP sees +/-45 deg
    ty = B["tsop_y"]
    s = s.cut(box(-3.0, 3.0, ty - 2.6, ty + 2.6, Z_FRONT_IN - 1, Z_PLATE + 1))
    s = s.cut(cq.Workplane("XY").rect(6.0, 5.2).workplane(offset=Z_PLATE - Z_FRONT_IN + 0.01).rect(10.0, 9.2)
              .loft().translate((0, ty, Z_FRONT_IN)).intersect(box(-6, 6, ty - 6, ty + 6, Z_FRONT - 0.5, Z_PLATE + 0.01)))
    # buzzer grille
    for i in range(5):
        x = -5.0 + 2.5 * i
        h = math.sqrt(max(0.0, 5.5 ** 2 - x ** 2))
        s = s.cut(box(x - 0.7, x + 0.7, B["buzzer_y"] - h, B["buzzer_y"] + h, Z_FRONT_IN - 1, Z_PLATE + 1))
    # hit LED
    s = s.cut(cyl(B["led_d"], Z_FRONT_IN - 1, Z_PLATE + 1, 0, B["led_y"]))
    s = s.cut(cyl(7.5, Z_PLATE - 0.6, Z_PLATE + 1, 0, B["led_y"]))
    # lid screw bosses and board pegs (the board sits against the pegs, the battery holder on the lid holds it there)
    for sx in (-1, 1):
        x = sx * B["boss_x"]
        s = s.union(cyl(6.0, 0, Z_FRONT_IN + 0.01, x, 0))
        s = s.cut(cyl(B["pilot"], -1, 10, x, 0))
    bz = B["board_z"] + B["board"][2]
    for x in (-12.0, 12.0):
        for y in (-14.0, 14.0):
            s = s.union(cyl(3.0, bz, Z_FRONT_IN + 0.01, x, y))
    return s


def badge_lid():
    r = B["r"]
    t = B["lid_t"]
    lid = hexagon(r, -t, 0, fillet=4.0).faces("<Z").edges().chamfer(0.8)
    for sx in (-1, 1):
        x = sx * B["boss_x"]
        lid = lid.cut(cyl(B["f_m2"], -t - 1, 1, x, 0))
        lid = lid.cut(cq.Workplane("XY").circle(2.3).workplane(offset=1.2).circle(1.2).loft().translate((x, 0, -t - 0.01)))
    # strap loops: a 25 mm strap runs along X under two bridges
    sw, sh = B["strap_w"], B["strap_h"]
    for sx in (-1, 1):
        x = sx * 13.0
        br = box(x - 3, x + 3, -sw / 2 - 2, sw / 2 + 2, -t - sh - 1.6, -t + 0.01)
        br = br.cut(box(x - 4, x + 4, -sw / 2, sw / 2, -t - sh, -t + 0.02))
        lid = lid.union(br.edges("|X").fillet(0.8))
    return lid


def badge_hardware():
    bw, bh, bt = B["board"]
    z0 = B["board_z"]
    z1 = z0 + bt
    hw = {
        "hw_badge_board": box(-bw / 2, bw / 2, -bh / 2, bh / 2, z0, z1),
        "hw_cr2032_holder": box(-10, 10, -12, 12, 0, 5.5),
        "hw_tsop38238": box(-3.45, 3.45, B["tsop_y"] - 2.8, B["tsop_y"] + 2.8, Z_FRONT_IN - 6.0, Z_FRONT_IN - 0.1),
        "hw_buzzer": cyl(12.0, z1, z1 + 9.5, 0, B["buzzer_y"]),
        "hw_led": cyl(5.0, Z_FRONT_IN - 8.0, Z_FRONT, 0, B["led_y"]).union(cyl(5.8, Z_FRONT_IN - 9.0, Z_FRONT_IN - 8.0, 0, B["led_y"])),
        "hw_attiny85": box(-14.5, -7.0, 1.0, 11.0, z1, z1 + 8.5),
    }
    return hw


BADGE_PARTS = {
    "badge_shell": (badge_shell, (("X", 180),), "front plate on the bed"),
    "badge_lid": (badge_lid, (("X", 180),), "inside face on the bed, strap loops up"),
}


def build_badge():
    return {k: v[0]() for k, v in BADGE_PARTS.items()}, badge_hardware()


if __name__ == "__main__":
    import laser_tracker as L
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "..", "exports")
    parts, hw = build_badge()
    asm = cq.Assembly(name="tag_badge")
    for k, (fn, orient, _) in BADGE_PARTS.items():
        asm.add(parts[k], name=k, color=cq.Color(0.95, 0.55, 0.15))
        po = L.print_oriented(parts[k], orient)
        cq.exporters.export(po, os.path.join(out, "step", f"{k}.step"))
        cq.exporters.export(po, os.path.join(out, "stl", f"{k}.stl"), tolerance=0.01, angularTolerance=0.1)
        cq.exporters.export(po, os.path.join(out, "3mf", f"{k}.3mf"), tolerance=0.01, angularTolerance=0.1)
    for k, shp in hw.items():
        asm.add(shp, name=k, color=cq.Color(0.55, 0.55, 0.6))
    asm.save(os.path.join(out, "tag_badge_assembly.step"))
    print("exported badge")
