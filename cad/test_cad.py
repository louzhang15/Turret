"""CAD checks for the laser tracker. Run:  python test_cad.py  (or pytest test_cad.py)

1. every part is one valid closed solid
2. static interference between every pair of bodies (parts + hardware)
3. pan range of motion: the head turned 0..350 deg against the base
4. tilt range of motion: the head tilted -30..+60 deg against the head
5. gear mesh: the pinion and gear turned together over two tooth pitches
6. print-bed fit on the Bambu A1 in each part's print orientation
7. fits and wall thickness rules
8. wire path: a USB-A plug and the servo/laser leads pass the hub bore
9. tilt balance: holding torque against the MG90S rating
"""
from __future__ import annotations

import itertools
import math
import sys

import cadquery as cq

import laser_tracker as L

TOL_MM3 = 0.5   # overlap below this counts as touching
BED = 256.0

_parts, _hw = L.build_all()
_spares = L.build_spares()
ALL = {**_parts, **_hw}
PRINTED = {**_parts, **_spares}
RESULTS: list[tuple[str, bool, str]] = []


def record(name, ok, info=""):
    RESULTS.append((name, ok, info))
    print(("PASS " if ok else "FAIL ") + name + (f"  [{info}]" if info else ""))
    return ok


def overlap(a: cq.Workplane, b: cq.Workplane) -> float:
    sa, sb = a.val(), b.val()
    ba, bb = sa.BoundingBox(), sb.BoundingBox()
    if (ba.xmax < bb.xmin or bb.xmax < ba.xmin or ba.ymax < bb.ymin or bb.ymax < ba.ymin
            or ba.zmax < bb.zmin or bb.zmax < ba.zmin):
        return 0.0
    try:
        return sa.intersect(sb).Volume()
    except Exception:
        return float("nan")


def rot(w: cq.Workplane, origin, axis, ang):
    end = tuple(o + a for o, a in zip(origin, axis))
    return w.rotate(origin, end, ang)


# ------------------------------------------------------------------- tests
def test_solids():
    bad = []
    for k, v in ALL.items():
        n = len(v.solids().vals())
        if n != 1 or not v.val().isValid():
            bad.append(f"{k}: {n} solids, valid={v.val().isValid()}")
    assert record("solids: every body is one valid solid", not bad, "; ".join(bad))


def test_static_interference():
    names = list(ALL)
    hits = []
    for a, b in itertools.combinations(names, 2):
        v = overlap(ALL[a], ALL[b])
        if not (v < TOL_MM3):
            hits.append(f"{a} x {b}: {v:.1f} mm3")
    assert record(f"static interference: {len(names)} bodies, {len(names)*(len(names)-1)//2} pairs",
                  not hits, "; ".join(hits))


def test_pan_rom():
    head = {k: ALL[k] for k in L.PAN_GROUP}
    base = {k: v for k, v in ALL.items() if k not in L.PAN_GROUP and k != "pinion"}
    hits = []
    for ang in range(0, 360, 10):
        for hk, hv in head.items():
            r = rot(hv, (0, 0, 0), (0, 0, 1), ang)
            for bk, bv in base.items():
                if bk in ("hw_lazy_susan",):
                    continue
                v = overlap(r, bv)
                if not (v < TOL_MM3):
                    hits.append(f"{ang} deg: {hk} x {bk} {v:.1f}")
    assert record("pan range: head turned 0..350 deg in 10 deg steps vs base", not hits, "; ".join(hits[:6]))


def test_tilt_rom():
    moving = {k: ALL[k] for k in L.TILT_GROUP}
    fixed = {k: ALL[k] for k in ("turntable", "yoke", "servo_cover", "bearing_cover", "hw_mg90s", "hw_608")}
    hits = []
    ax_o = (0, 0, L.Z_AXIS)
    for ang in range(-30, 61, 5):
        for mk, mv in moving.items():
            r = rot(mv, ax_o, (1, 0, 0), ang)
            for fk, fv in fixed.items():
                if (mk, fk) in (("hw_m8_bolt", "hw_608"),):
                    continue
                v = overlap(r, fv)
                if not (v < TOL_MM3):
                    hits.append(f"{ang} deg: {mk} x {fk} {v:.1f}")
    assert record("tilt range: head + camera + laser -30..+60 deg in 5 deg steps", not hits,
                  "; ".join(hits[:6]))


def test_gear_mesh():
    g, p = ALL["pan_gear"], ALL["pinion"]
    mx, my = L.MOTOR_XY
    ratio = L.P["z_gear"] / L.P["z_pinion"]
    pitch = 360 / L.P["z_gear"]
    hits, minvol = [], 0.0
    n = 0
    for i in range(0, 25):
        th = 2 * pitch * i / 24
        gr = rot(g, (0, 0, 0), (0, 0, 1), th)
        pr = rot(p, (mx, my, 0), (0, 0, 1), -th * ratio)
        v = overlap(gr, pr)
        n += 1
        if not (v < TOL_MM3):
            hits.append(f"{th:.2f} deg: {v:.2f}")
    cd = math.hypot(mx, my)
    ok_cd = abs(cd - 37.80) < 1e-6
    assert record(f"gear mesh: {n} positions over 2 tooth pitches, centre distance {cd:.2f} mm",
                  not hits and ok_cd, "; ".join(hits[:6]))


def test_bed_fit():
    bad, sizes = [], []
    for p in L.PARTS:
        po = L.print_oriented(PRINTED[p.name], p.orient)
        bb = po.val().BoundingBox()
        dims = (bb.xlen, bb.ylen, bb.zlen)
        sizes.append(f"{p.name} {dims[0]:.0f}x{dims[1]:.0f}x{dims[2]:.0f}")
        if max(dims) > BED - 6 or abs(bb.zmin) > 1e-6:
            bad.append(p.name)
    assert record("bed fit: every part inside 250 x 250 x 250 on the A1", not bad,
                  ", ".join(bad) if bad else "; ".join(sizes))


def test_first_layer():
    """The face on the bed must be a real flat area, not an edge or a point."""
    bad = []
    for p in L.PARTS:
        po = L.print_oriented(PRINTED[p.name], p.orient)
        bb = po.val().BoundingBox()
        # measured: cross-section 0.2 mm above the bed (an edge or a tangent curve gives ~0)
        layer = po.val().intersect(cq.Solid.makeBox(1000, 1000, 0.2, cq.Vector(-500, -500, bb.zmin)))
        area = layer.Volume() / 0.2
        need = min(300.0, 0.5 * bb.xlen * bb.ylen) if bb.xlen * bb.ylen > 900 else 120.0   # small tips: brim
        if area < need:
            bad.append(f"{p.name} {area:.0f} mm2")
    assert record("first layer: bed contact >= 300 mm2 or half the footprint (120 mm2 + brim for parts under 30 mm)", not bad, "; ".join(bad))


def test_fits_and_walls():
    P = L.P
    checks = {
        "608 press 22.10 (bearing 22.00)": 22.05 <= P["f_608"] <= 22.20,
        "M3 clearance 3.4": P["f_m3"] == 3.4,
        "M3 insert 4.0 x 7": P["f_insert3"] == 4.0 and P["insert3_depth"] >= 6.5,
        "M8 clearance 8.4 in cradle": 8.3 <= P["f_m8"] <= 8.6,
        "laser bore 6.2 (module 6.0)": 6.1 <= P["f_laser"] <= 6.3,
        "D-shaft bore 5.15 / flat 4.65": P["f_shaft"] == 5.15 and P["shaft_flat"] == 4.65,
        "M8 nut trap 13.3 AF": P["f_nut8"] == 13.3,
        "gear centre distance 37.80 (0.30 mm print allowance)": abs(L.CD - 37.80) < 1e-9,
        "608 lip >= 2.5 mm thick": P["bear_arm_t"] - 7.0 >= 2.5,
        "turntable insert floor >= 1.5 mm": P["tt_t"] - P["tt_insert_depth"] >= 1.5,
        "servo horn face meets cradle plate": abs((-P["arm_in"] - P["servo_arm_t"] + P["servo_horn_h"]) - (-P["cradle_in"] - P["cradle_t"])) < 1e-9,
        "hall sensor top within 4 mm of magnet": (L.Z_GEAR_BOT - (L.Z_SHELF_TOP + 6 + 1.6)) <= 4.0,
        "web between hall slot and pilot hole >= 2 mm": (-23.5 - (L.MOTOR_XY[1] + (P["nema_pilot"] + 0.4) / 2)) >= 2.0,
        "hub insert wall >= 3 mm each side": (18.5 - 2.0 - P["bore"] / 2) >= 3 and (P["hub_od"] / 2 - 18.5 - 2.0) >= 3,
        "pinion collar clears gear underside >= 1.5 mm": (L.Z_GEAR_BOT - L.Z_PIN_BOT) >= 1.5,
        "shelf clears collar >= 1 mm": (L.Z_COLLAR_BOT - L.Z_SHELF_TOP) >= 1,
        "motor shaft reaches pinion top (24 mm shaft)": (L.Z_SHELF_BOT + 24) >= L.Z_PIN_TOP,
        "48 mm motor clears base plate": (L.Z_SHELF_BOT - P["nema_len"]) > L.Z_TUB_BOT,
        "lazy susan ID clears hub": P["sus_id"] >= P["hub_od"] + 4,
        "turntable reaches susan holes (r66 top, r90 bottom inside 152 sq)": P["sus_top_r"] < P["tt"] / 2 and P["sus_bot_r"] / math.sqrt(2) < P["sus"] / 2,
        "round turntable covers the square susan corners": P["tt"] / 2 > P["sus"] / math.sqrt(2) + 1.0,
        "susan bottom nuts (7 mm) clear the housing columns": P["col_r"] - P["col_d"] / 2 - (P["sus_bot_r"] + 3.5) > 1.0,
    }
    bad = [k for k, ok in checks.items() if not ok]
    # measured: 608 pocket diameter in the printed part
    cyls = [f for f in _parts["yoke"].faces().vals() if f.geomType() == "CYLINDER"]
    radii = sorted({round(f._geomAdaptor().Cylinder().Radius() * 2, 3) for f in cyls})
    if 22.10 not in radii:
        bad.append(f"608 pocket not found in yoke (diameters {radii})")
    assert record(f"fits and walls: {len(checks) + 1} rules", not bad, "; ".join(bad))


def test_wire_path():
    plug = L.box(-8, 8, -4, 4, -40, L.Z_TT_TOP + 5)            # USB-A plug 16 x 8
    leads = L.cyl(6, -40, L.Z_TT_TOP + 5, x=0, y=8)            # servo + laser leads bundle
    hits = []
    for nm in ("turntable", "pan_gear", "motor_bracket", "pinion", "pan_housing"):
        for wn, w in (("USB plug", plug), ("leads", leads)):
            for ang in (0, 90, 170, -170):
                v = overlap(rot(w, (0, 0, 0), (0, 0, 1), ang), ALL[nm])
                if not (v < TOL_MM3):
                    hits.append(f"{wn} x {nm} at {ang}: {v:.1f}")
    assert record("wire path: USB-A plug and leads pass the 26 mm hub bore", not hits, "; ".join(hits[:6]))


def test_tilt_balance():
    # masses (g) at their centres: PETG ~1.27 g/cm3 at ~60% effective fill
    rho = 1.27e-3 * 0.6
    items = [(nm, ALL[nm].val().Volume() * rho, ALL[nm].val().Center()) for nm in ("head", "head_back")]
    tip = ALL["tip_ir"].val()
    items.append(("tip", tip.Volume() * 1.27e-3, tip.Center()))                 # printed solid
    items += [
             ("webcam", 160.0, ALL["hw_webcam"].val().Center()),
             ("emitter", 3.0, ALL["hw_ir_led"].val().Center())]
    m = sum(i[1] for i in items)
    cy = sum(i[1] * i[2].y for i in items) / m
    cz = sum(i[1] * i[2].z for i in items) / m
    off = math.hypot(cy, cz - L.Z_AXIS)            # mm
    hold = m / 1000 * off / 10                     # kg.cm
    worst = hold + 0.36 + 0.2                      # + dynamic + cable drag (spec)
    sf = 1.8 / worst
    assert record("tilt balance: worst-case torque vs MG90S 1.8 kg.cm at 4.8 V", sf >= 1.5,
                  f"head {m:.0f} g, CoG {off:.1f} mm off axis, hold {hold:.2f} kg.cm, worst {worst:.2f}, factor {sf:.1f}")


def test_tip_swap():
    """Both emitter tips fit the same muzzle socket and clear the base through the full tilt range."""
    hits = []
    las = _spares["tip_laser"]
    for nm in ("head", "hw_tip_socket"):
        v = overlap(las, ALL[nm])
        if not v < TOL_MM3:
            hits.append(f"tip_laser x {nm} {v:.1f}")
    fixed = {k: ALL[k] for k in ("turntable", "yoke", "servo_cover", "bearing_cover", "pan_housing")}
    for ang in range(-30, 61, 5):
        r = rot(las, (0, 0, L.Z_AXIS), (1, 0, 0), ang)
        for fk, fv in fixed.items():
            v = overlap(r, fv)
            if not v < TOL_MM3:
                hits.append(f"{ang} deg: tip_laser x {fk} {v:.1f}")
    # the tip plug must fill the socket: same D shape, 0.2 mm clearance
    gap = (L.P["f_tip"] - 16.0) / 2
    if not 0.1 <= gap <= 0.3:
        hits.append(f"socket clearance {gap:.2f}")
    assert record("tip swap: laser tip fits the IR tip's socket and clears -30..+60 deg tilt", not hits, "; ".join(hits[:6]))


def test_badge():
    """Tag badge: valid solids, parts and electronics do not overlap, both parts print flat on the A1."""
    import tag_badge as T
    parts, hw = T.build_badge()
    allb = {**parts, **hw}
    bad = [f"{k} not one valid solid" for k, v in allb.items() if len(v.solids().vals()) != 1 or not v.val().isValid()]
    for a, b in itertools.combinations(allb, 2):
        v = overlap(allb[a], allb[b])
        if not v < TOL_MM3:
            bad.append(f"{a} x {b} {v:.1f}")
    for k, (_, orient, _) in T.BADGE_PARTS.items():
        po = L.print_oriented(parts[k], orient)
        bb = po.val().BoundingBox()
        layer = po.val().intersect(cq.Solid.makeBox(1000, 1000, 0.2, cq.Vector(-500, -500, bb.zmin))).Volume() / 0.2
        if layer < 0.5 * bb.xlen * bb.ylen * 0.6:
            bad.append(f"{k} first layer {layer:.0f} mm2")
    assert record("tag badge: shell, lid, board, CR2032, TSOP38238, buzzer, LED, ATtiny85 fit without overlaps",
                  not bad, "; ".join(bad))


def test_assembly_access():
    """Tool paths for fasteners that must be reachable with the parts in place."""
    hits = []
    # 1. lazy susan top-ring screw through the deck access hole (driver from below)
    ax, ay, _ = L.P["sus_access"]
    drv = L.cyl(5.0, -60, L.Z_TT_BOT, ax, ay)
    v = overlap(drv, ALL["pan_housing"])
    if not v < TOL_MM3:
        hits.append(f"susan screw driver x deck {v:.1f}")
    on_screw = any(abs(math.hypot(ax, ay) - L.P["sus_top_r"]) < 0.5 and abs(math.degrees(math.atan2(ay, ax)) - 90 * k) < 0.5
                   for k in range(-1, 3))
    if not on_screw:
        hits.append("access hole is not under a top-ring screw")
    # 2. yoke screws: hex key straight down with the head level
    fx = L.P["arm_in"] - L.P["foot_len"] / 2
    for sx in (-fx, fx):
        for sy in L.P["foot_screw_y"]:
            key = L.cyl(6.0, L.Z_TT_TOP + L.P["foot_t"], L.Z_AXIS + 60, sx, sy)
            for nm in ("head", "head_back", "hw_webcam", "hw_mg90s", "yoke"):
                v = overlap(key, ALL[nm])
                if not v < TOL_MM3:
                    hits.append(f"foot screw ({sx:.0f},{sy:.0f}) key x {nm} {v:.1f}")
    # 3. servo horn screw: 3 mm driver along the tilt axis from the bearing side, through the
    #    608 and the head's M8 hole, before the M8 bolt and the bearing cover go in
    drv = L.cyl_x(3.0, -L.P["cradle_in"] - L.P["cradle_t"] + 1, L.P["arm_out"], 0, L.Z_AXIS)
    for nm in ("head", "yoke", "hw_608"):
        v = overlap(drv, ALL[nm])
        if not v < TOL_MM3:
            hits.append(f"horn screw driver x {nm} {v:.1f}")
    # 4. bracket deck screws reachable from above (outside the lazy susan)
    for x in (-15, 15):
        key = L.cyl(6.0, 0, 40, x, L.BRACKET_SCREW_Y)
        v = overlap(key, ALL["hw_lazy_susan"])
        if not v < TOL_MM3:
            hits.append(f"bracket screw under lazy susan {v:.1f}")
    assert record("assembly access: susan screws, yoke screws, horn screw, bracket screws", not hits, "; ".join(hits))


ALL_TESTS = [test_badge, test_tip_swap, test_assembly_access, test_solids, test_static_interference, test_pan_rom, test_tilt_rom, test_gear_mesh,
             test_bed_fit, test_first_layer, test_fits_and_walls, test_wire_path, test_tilt_balance]

if __name__ == "__main__":
    for t in ALL_TESTS:
        try:
            t()
        except AssertionError:
            pass
    n_fail = sum(1 for r in RESULTS if not r[1])
    print(f"\n{len(RESULTS) - n_fail}/{len(RESULTS)} checks passed")
    sys.exit(1 if n_fail else 0)
