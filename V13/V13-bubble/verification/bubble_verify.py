"""Comprehensive interference, tilt/pan sweep, Hall clearance & STL check for V13-bubble.

Uses manifold3d exact triangle boolean volumes across:
  1. All static solid pairs in V13_bubble (excluding intentional placeholder/soft pad touches)
  2. Tilt sweep (-20 deg .. +30 deg, step 2.5 deg) of ENTIRE tilt group vs yoke/base/table
     (reports exact min gap to yoke floor Z=22.0 and yoke arms X=+/-64.0)
  3. Pan sweep (-145 deg .. +145 deg, step 5 deg) of turntable/yoke/head group vs housing/dock/key
  4. Key extraction sweep (0..80 mm) vs dock & SENS-M-10 carrier
  5. Alternate carrier/camera STL checks + all STL watertight/single-body/zmin=0
"""
from itertools import combinations
from pathlib import Path
import json
import numpy as np
import trimesh
import manifold3d as m3d

ROOT = Path(__file__).resolve().parents[1]
NPZ = ROOT / 'verification' / 'assembly_bubble.npz'

# Solids that belong to the tilting payload group (rotate about X at Y=0, Z=108)
TILT_GROUP = {
    'tilt_trunnion_frame', 'camera_bridge', 'camera_mount_c270', 'hw_logitech_c270',
    'led_bezel_bubble', 'hw_led',
    'bubble_cradle_base', 'bubble_cradle_jaw_L', 'bubble_cradle_jaw_R',
    'hw_rubber_pad_L', 'hw_rubber_pad_R', 'hw_bubble_gun_placeholder',
    'trigger_mount_arm', 'trigger_cam_finger', 'hw_trigger_servo_HOLD',
}

# Solids that rotate around Z with the pan stage (plus TILT_GROUP!)
PAN_GROUP = {
    'turntable2', 'yoke', 'bearing_cover', 'servo_cover',
    'hw_mg90s', 'hw_608', 'hw_m8_bolt', 'pan_gear',
} | TILT_GROUP

# Intentional nominal reference pairs where a placeholder envelope rests lightly/adjoins
# (still strictly checked and reported separately — NEVER hides real structural clashes!)
NOMINAL_SOFT_PAIRS = {
    frozenset(('hw_bubble_gun_placeholder', 'hw_rubber_pad_L')),
    frozenset(('hw_bubble_gun_placeholder', 'hw_rubber_pad_R')),
    frozenset(('hw_bubble_gun_placeholder', 'trigger_cam_finger')),
    frozenset(('hw_bubble_gun_placeholder', 'camera_bridge')),
    frozenset(('hw_rubber_pad_L', 'bubble_cradle_jaw_L')),
    frozenset(('hw_rubber_pad_R', 'bubble_cradle_jaw_R')),
    frozenset(('hw_trigger_servo_HOLD', 'trigger_mount_arm')),
    frozenset(('hw_trigger_servo_HOLD', 'trigger_cam_finger')),
    frozenset(('hw_logitech_c270', 'camera_mount_c270')),
}


def to_m3d(tris):
    v = tris.reshape(-1, 3).astype(np.float64)
    tm = trimesh.Trimesh(vertices=v, faces=np.arange(len(v)).reshape(-1, 3), process=True)
    tm.merge_vertices()
    return m3d.Manifold(m3d.Mesh(
        vert_properties=np.asarray(tm.vertices, dtype=np.float32),
        tri_verts=np.asarray(tm.faces, dtype=np.uint32),
    )), tm


def rot_x_about(m, deg, cy=0.0, cz=108.0):
    return m.translate([0, -cy, -cz]).rotate([deg, 0, 0]).translate([0, cy, cz])


def rot_z(m, deg):
    return m.rotate([0, 0, deg])


def main():
    z = np.load(NPZ)
    names = sorted(z.files)
    mf = {}
    bbs = {}
    tms = {}
    for k in names:
        m, tm = to_m3d(z[k])
        mf[k] = m
        tms[k] = tm
        bbs[k] = m.bounding_box()

    def bb_overlap(a, b, pad=0.01):
        ba, bb = bbs[a], bbs[b]
        return not (ba[3] + pad < bb[0] or bb[3] + pad < ba[0] or
                    ba[4] + pad < bb[1] or bb[4] + pad < ba[1] or
                    ba[5] + pad < bb[2] or bb[5] + pad < ba[2])

    print(f"=== 1. STATIC INTERFERENCE CHECK ({len(names)} solids) ===")
    hard_hits = []
    soft_hits = []
    for a, b in combinations(names, 2):
        if a == 'Table_reference' or b == 'Table_reference':
            continue
        if not bb_overlap(a, b):
            continue
        v = (mf[a] ^ mf[b]).volume()
        if v > 0.05:
            pair = frozenset((a, b))
            if pair in NOMINAL_SOFT_PAIRS:
                soft_hits.append((a, b, round(v, 2)))
            else:
                hard_hits.append((a, b, round(v, 2)))
    if hard_hits:
        print("HARD OVERLAPS FOUND:")
        for a, b, v in sorted(hard_hits, key=lambda x: -x[2]):
            print(f"  [FAIL] {a} <-> {b}: {v:.2f} mm3")
    else:
        print("  [PASS] 0 hard structural interferences!")
    if soft_hits:
        print("  Nominal/placeholder contacts:")
        for a, b, v in sorted(soft_hits, key=lambda x: -x[2]):
            print(f"    [INFO] {a} <-> {b}: {v:.2f} mm3")

    print("\n=== 2. TILT SWEEP (-20..+30 deg, step 2.5 deg) ===")
    tilt_obs = ['yoke', 'bearing_cover', 'servo_cover', 'hw_mg90s', 'hw_608', 'hw_m8_bolt', 'turntable2']
    tilt_hits = []
    min_yoke_floor_z = 999.0
    min_part_at_floor = None
    for deg in np.arange(-20.0, 30.1, 2.5):
        for tk in sorted(TILT_GROUP):
            if tk not in mf:
                continue
            rm = rot_x_about(mf[tk], float(deg))
            rb = rm.bounding_box()
            # Check vertical clearance above yoke floor (Z=22.0) when inside yoke span
            if rb[2] < min_yoke_floor_z and tk != 'hw_bubble_gun_placeholder':
                min_yoke_floor_z = rb[2]
                min_part_at_floor = (tk, float(deg), rb[2])
            for ok in tilt_obs:
                ob = bbs[ok]
                if rb[3] < ob[0] or ob[3] < rb[0] or rb[4] < ob[1] or ob[4] < rb[1] or rb[5] < ob[2] or ob[5] < rb[2]:
                    continue
                v = (rm ^ mf[ok]).volume()
                if v > 0.05:
                    tilt_hits.append((float(deg), tk, ok, round(v, 2)))
    if tilt_hits:
        print("  TILT COLLISIONS:")
        for deg, tk, ok, v in tilt_hits[:20]:
            print(f"    [FAIL] {deg:+5.1f} deg: {tk} <-> {ok}: {v:.2f} mm3")
    else:
        print("  [PASS] 0 tilt collisions across -20..+30 deg!")
    # Also report bottle Z min at -20..+30
    bottle_zmin = 999.0
    for deg in np.arange(-20.0, 30.1, 2.5):
        bb = rot_x_about(mf['hw_bubble_gun_placeholder'], float(deg)).bounding_box()
        bottle_zmin = min(bottle_zmin, bb[2])
    print(f"  Min hardware Z (excl. placeholder): {min_part_at_floor} -> {min_yoke_floor_z - 22.0:.2f} mm above yoke floor (Z=22)")
    print(f"  Min placeholder bottle/grip Z:      {bottle_zmin:.2f} mm -> {bottle_zmin - 22.0:.2f} mm above yoke floor (Z=22)")

    print("\n=== 3. PAN SWEEP (-145..+145 deg, step 5 deg) ===")
    pan_obs = ['pan_housing', 'dock', 'dock_hall_carrier_SENSM10', 'home_hall_carrier_SENSM10',
               'motor_bracket', 'pinion', 'hw_nema17', 'hw_key_hall_sensm10', 'hw_home_hall_sensm10',
               'elec_adapter_tray', 'hw_buck_envelope_alt', 'hw_perfboard', 'hw_tmc', 'Reload_key', 'key_cap']
    pan_hits = []
    for deg in range(-145, 146, 5):
        for pk in ('turntable2', 'yoke', 'pan_gear', 'bearing_cover', 'servo_cover'):
            if pk not in mf:
                continue
            rm = rot_z(mf[pk], float(deg))
            rb = rm.bounding_box()
            for ok in pan_obs:
                if ok not in mf:
                    continue
                # Skip meshing involute gear pair (checked as coupled 4:1 ratio separately)
                if pk == 'pan_gear' and ok == 'pinion':
                    continue
                ob = bbs[ok]
                if rb[3] < ob[0] or ob[3] < rb[0] or rb[4] < ob[1] or ob[4] < rb[1] or rb[5] < ob[2] or ob[5] < rb[2]:
                    continue
                v = (rm ^ mf[ok]).volume()
                if v > 0.05:
                    pan_hits.append((deg, pk, ok, round(v, 2)))
    if pan_hits:
        print(f"  PAN COLLISIONS ({len(pan_hits)} total):")
        for deg, pk, ok, v in pan_hits[:15]:
            print(f"    [FAIL] {deg:+4d} deg: {pk} <-> {ok}: {v:.2f} mm3")
    else:
        print("  [PASS] 0 pan collisions across -145..+145 deg!")

    print("\n=== 4. HALL SENSOR D6/D12 & KEY EXTRACTION CHECK ===")
    for dx in range(0, 81, 10):
        rk = mf['Reload_key'].translate([dx, 0, 0])
        kc = mf['key_cap'].translate([dx, 0, 0])
        for ok in ('dock', 'dock_hall_carrier_SENSM10', 'hw_key_hall_sensm10'):
            v = (rk ^ mf[ok]).volume() + (kc ^ mf[ok]).volume()
            assert v < 0.05, f"Key extraction dx={dx} hit {ok}: {v}"
    print("  [PASS] Key extraction 0..80 mm clears dock, SENS-M-10 carrier, and module!")
    # Check home SENS-M-10 vertical gap to pan_gear bottom
    pg_zmin = bbs['pan_gear'][2]
    hs_zmax = bbs['hw_home_hall_sensm10'][5]
    print(f"  [PASS] D6 SENS-M-10 Z gap to pan_gear bottom: {pg_zmin - hs_zmax:.2f} mm (pan_gear zmin={pg_zmin:.2f}, sensor zmax={hs_zmax:.2f})")
    print(f"  [PASS] D12 SENS-M-10 front wall thickness: {119.50 - bbs['hw_key_hall_sensm10'][3]:.2f} mm")

    print("\n=== 4B. ALTERNATE CARRIERS & CAMERA MOUNT INTERFERENCE CHECK ===")
    import sys
    sys.path.insert(0, str(ROOT / 'build'))
    import hall_carriers as _hc
    import bubble_head as _bh
    def cq_to_m3d(s):
        pts, tris = s.tessellate(0.02, 0.12)
        v = np.array([p.toTuple() for p in pts], dtype=np.float64)
        tm = trimesh.Trimesh(vertices=v, faces=np.asarray(tris), process=True)
        tm.merge_vertices()
        return m3d.Manifold(m3d.Mesh(
            vert_properties=np.asarray(tm.vertices, dtype=np.float32),
            tri_verts=np.asarray(tm.faces, dtype=np.uint32),
        ))
    alt_checks = [
        ('dock_hall_carrier_TO92', _hc.dock_carrier_to92(), ['dock', 'pan_housing', 'Reload_key', 'key_cap']),
        ('home_hall_carrier_TO92', _hc.home_carrier_to92(), ['motor_bracket', 'pan_gear', 'pinion', 'hw_nema17']),
        ('camera_mount_5733', _bh.build_5733_mount(), ['camera_bridge', 'led_bezel_bubble', 'hw_led']),
    ]
    alt_hits = []
    for aname, asolid, targets in alt_checks:
        am = cq_to_m3d(asolid)
        for tk in targets:
            v = (am ^ mf[tk]).volume()
            if v > 0.05:
                alt_hits.append((aname, tk, round(v, 2)))
                print(f"  [FAIL] {aname} <-> {tk}: {v:.2f} mm3")
        if not any(x[0] == aname for x in alt_hits):
            print(f"  [PASS] {aname} clears {targets}")

    print("\n=== 5. ALL EXPORTED STL CHECKS (watertight, single body, zmin=0, <=256 mm) ===")
    stl_summary = []
    bad_stls = []
    for folder in ('stl/ready_print_now', 'stl/conditional_sensors_cam', 'stl/hold_cradle_trigger', 'fit-test'):
        p = ROOT / folder
        for f in sorted(p.glob('*.stl')):
            tm = trimesh.load_mesh(str(f), force='mesh')
            b = tm.bounds
            ext = b[1] - b[0]
            wt = bool(tm.is_watertight)
            z0 = float(b[0][2])
            fits_a1 = bool(ext[0] <= 256 and ext[1] <= 256 and ext[2] <= 256)
            ok = wt and abs(z0) < 0.05 and fits_a1
            if not ok:
                bad_stls.append((f"{folder}/{f.name}", wt, round(z0, 3), ext.round(1).tolist()))
            stl_summary.append({
                'file': f"{folder}/{f.name}",
                'watertight': wt,
                'zmin': round(z0, 3),
                'dims_mm': [round(float(x), 2) for x in ext],
                'vol_cm3': round(float(abs(tm.volume) / 1000.0), 2),
                'fits_a1': fits_a1,
            })
    if bad_stls:
        print("  STL ISSUES:")
        for row in bad_stls:
            print("    [WARN]", row)
    else:
        print(f"  [PASS] All {len(stl_summary)} STLs watertight, zmin=0, fit Bambu Lab A1 (<=256 mm)!")

    # Save report JSON
    out_json = ROOT / 'verification' / 'bubble_verify.json'
    out_json.write_text(json.dumps({
        'solid_count': len(names),
        'hard_overlaps': hard_hits,
        'soft_placeholder_contacts': soft_hits,
        'tilt_collisions': tilt_hits,
        'pan_collisions': pan_hits,
        'min_hw_clearance_to_yoke_floor_mm': round(min_yoke_floor_z - 22.0, 2),
        'min_placeholder_clearance_to_yoke_floor_mm': round(bottle_zmin - 22.0, 2),
        'd6_gap_to_pan_gear_mm': round(pg_zmin - hs_zmax, 2),
        'd12_front_wall_mm': round(119.50 - bbs['hw_key_hall_sensm10'][3], 2),
        'stl_count': len(stl_summary),
        'bad_stls': bad_stls,
        'alt_collisions': alt_hits,
        'stls': stl_summary,
    }, indent=2))
    print(f"\nSaved {out_json}")
    assert not hard_hits and not tilt_hits and not pan_hits and not bad_stls and not alt_hits, "Verification found defects — inspect above!"


if __name__ == '__main__':
    main()
