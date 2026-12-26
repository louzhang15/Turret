"""Build V13-bubble assembly, categorized STLs, coupons, and STEP files.

Outputs:
  - V13_bubble.step              (full bubble-turret assembly w/ placeholders)
  - Handset.step                 (unchanged verified V13-rev handset)
  - axle_spacer.step             (unchanged verified V13-rev spacer)
  - stl/ready_print_now/         (confirmed parts safe to print immediately!)
  - stl/conditional_sensors_cam/ (SENS-M-10/TO-92 carriers, C270/5733 mounts)
  - stl/hold_cradle_trigger/     (WAIT for bubble-gun measurements / servo purchase)
  - fit-test/                    (8 quick-print Bambu Lab A1 fit coupons)
  - verification/assembly_bubble.npz (fast mesh cache for sweep/viewer/physics)
"""
from pathlib import Path
import shutil
import numpy as np

from base import cq, INPUTS
import base
import controls11
import drive11
import bracket_access
import bushing
import hall_carriers
import elec_tray
import bubble_head
import cradle_parametric
import trigger_actuator
from coupons_v13 import export_coupons
from spacer import export_spacer

OUT = Path(__file__).resolve().parents[1]

# Categorized STL routing for clear print-now vs conditional vs HOLD guidance
CONDITIONAL_PARTS = {
    'dock_hall_carrier_SENSM10',
    'home_hall_carrier_SENSM10',
    'dock_hall_carrier_TO92',
    'home_hall_carrier_TO92',
    'camera_mount_c270',
    'camera_mount_5733',
}
HOLD_PARTS = {
    'bubble_cradle_base',
    'bubble_cradle_jaw_L',
    'bubble_cradle_jaw_R',
    'trigger_mount_arm',
    'trigger_cam_finger',
}
# Parts replaced by V13-bubble modules (never exported as V13-bubble ready STLs)
REPLACED_PARTS = {'head', 'head_back', 'camera_carrier', 'led_bezel'}


def triangles(s):
    pts, tris = s.tessellate(0.015, 0.10)
    return np.array([p.toTuple() for p in pts], dtype='f')[np.asarray(tris)]


def orient_legacy(k, s):
    if k in ['led_bezel']:
        s = s.rotate((0, 0, 0), (1, 0, 0), 90)
    if k in ['key_cap']:
        s = s.rotate((0, 0, 0), (0, 1, 0), 90)
    if k in ['Reload_key', 'dock']:
        s = s.rotate((0, 0, 0), (0, 1, 0), -90)
    if k in ['turntable2', 'pan_housing']:
        s = s.rotate((0, 0, 0), (1, 0, 0), 180)
    b = s.BoundingBox()
    return s.translate((-b.xmin, -b.ymin, -b.zmin))


def orient_part(k, s):
    if k.startswith(('dock_hall_carrier', 'home_hall_carrier')):
        return hall_carriers.orient_for_print(k, s)
    if k in ('camera_bridge', 'led_bezel_bubble'):
        return bubble_head.orient_for_print(k, s)
    if k.startswith('bubble_cradle'):
        return cradle_parametric.orient_for_print(k, s)
    if k.startswith('trigger_'):
        return trigger_actuator.orient_for_print(k, s)
    return orient_legacy(k, s)


def export_extra_coupons():
    """Add sensm10_pocket_coupon.stl and c270_clip_coupon.stl (8 coupons total)."""
    ft = OUT / 'fit-test'
    ft.mkdir(exist_ok=True)
    # 1. SENS-M-10 pocket gauge (tests 32x14x10 nominal fit + 1.20 mm dock wall + 2xM3)
    blk = cq.Solid.makeBox(42, 22, 13, (0, 0, 0))
    blk = blk.cut(cq.Solid.makeBox(32.7, 14.7, 11.0, (1.2, 3.65, 2.5)))
    for y in (4.0, 18.0):
        blk = blk.cut(cq.Solid.makeCylinder(1.7, 15.0, (37.5, y, -1.0)))
    blk = blk.clean()
    assert blk.isValid() and len(blk.Solids()) == 1
    blk.exportStl(str(ft / 'sensm10_pocket_coupon.stl'), tolerance=0.01, angularTolerance=0.08)
    print(f"PASS coupon sensm10_pocket_coupon.stl vol={blk.Volume():.1f} mm3")

    # 2. Logitech C270 clip width gauge (tests 72.9 mm width cradle + zip-tie slot)
    c = cq.Solid.makeBox(80, 18, 12, (0, 0, 0))
    c = c.cut(cq.Solid.makeBox(73.6, 20.0, 9.0, (3.2, -1.0, 3.5)))
    for x in (10.0, 70.0):
        c = c.cut(cq.Solid.makeBox(3.6, 3.0, 6.0, (x - 1.8, 7.5, -1.0)))
    c = c.clean()
    assert c.isValid() and len(c.Solids()) == 1
    c.exportStl(str(ft / 'c270_clip_coupon.stl'), tolerance=0.01, angularTolerance=0.08)
    print(f"PASS coupon c270_clip_coupon.stl vol={c.Volume():.1f} mm3")


def color_for(k):
    if k == 'hw_bubble_gun_placeholder':
        return (0.20, 0.72, 0.90, 0.32)   # Semi-transparent cyan placeholder!
    if k == 'hw_trigger_servo_HOLD':
        return (0.95, 0.35, 0.35, 0.65)   # Reddish = unpurchased HOLD servo
    if k == 'hw_logitech_c270':
        return (0.22, 0.25, 0.30, 0.85)
    if k in ('hw_rubber_pad_L', 'hw_rubber_pad_R'):
        return (0.12, 0.12, 0.12, 1.0)
    if k in ('hw_key_hall_sensm10', 'hw_home_hall_sensm10', 'hw_buck_envelope_alt'):
        return (0.10, 0.58, 0.32, 0.90)
    if k == 'hw_led':
        return (1.0, 0.11, 0.16, 1.0)
    if k == 'Table_reference':
        return (0.85, 0.79, 0.67, 1.0)
    if k.startswith('hw_'):
        return (0.40, 0.47, 0.53, 1.0)
    if k in ('camera_mount_c270', 'camera_mount_5733', 'led_bezel_bubble', 'Reload_key',
             'pinion', 'dock_hall_carrier_SENSM10', 'home_hall_carrier_SENSM10',
             'elec_adapter_tray'):
        return (0.96, 0.51, 0.20, 1.0)   # Orange accent (swappable/service parts)
    if k in HOLD_PARTS:
        return (0.18, 0.62, 0.55, 1.0)   # Teal = HOLD parametric prototype parts
    if k in ('tilt_trunnion_frame', 'camera_bridge'):
        return (0.12, 0.28, 0.46, 1.0)   # Deep steel blue = structural ready-print
    return (0.09, 0.20, 0.31, 1.0)       # V13 slate blue


def electronics(d):
    def block(x, y, z, w, l, h):
        return cq.Solid.makeBox(w, l, h, (x - w / 2, y - l / 2, z))
    pcb = block(0, 45, -87, 90, 70, 1.5)
    for x in [-41, 41]:
        for y in [14, 76]:
            pcb = pcb.cut(cq.Solid.makeCylinder(1.8, 4, (x, y, -88)))
    for x in (1.46, 4, 6.54):
        pcb = pcb.cut(cq.Solid.makeCylinder(0.65, 4, (x, 61, -88)))
    for x in (-26.87, -17.13):
        for y in (14.8, 18.2):
            pcb = pcb.cut(cq.Solid.makeCylinder(0.85, 4, (x, y, -88)))
    d['hw_perfboard'] = pcb
    d['hw_fuse'] = block(-22, 16.5, -85.5, 18, 12, 24)
    for name, x, y, w, l in [('nano', -16, 32, 45, 18), ('tmc', 20, 32, 25.4, 25.4), ('regulator', 4, 61, 13, 10)]:
        d['hw_' + name] = block(x, y, -85.5, w, l, 32 if name == 'tmc' else (20 if name == 'regulator' else 22))
    # Replace 48 mm NEMA 17 stand-in with purchased 38 mm STEPPERONLINE 17HE15-1504S!
    # (keeps mounting face at Z=-41, pilot collar Z=-39..-41, rear ends at Z=-79 -> 8 mm above base_plate!)
    if 'hw_nema17' in d:
        body38 = cq.Solid.makeBox(42.3, 42.3, 38.0, (-21.15, -37.8 - 21.15, -79.0))
        pilot = cq.Solid.makeCylinder(11.0, 2.0, (0.0, -37.8, -41.0))
        d['hw_nema17'] = body38.fuse(pilot).clean()


def save_stl_cat(k, s, dirs):
    if k in CONDITIONAL_PARTS:
        dest_dir = dirs['cond']
    elif k in HOLD_PARTS:
        dest_dir = dirs['hold']
    else:
        dest_dir = dirs['ready']
    out_s = orient_part(k, s)
    assert out_s.isValid() and len(out_s.Solids()) == 1, f"invalid STL {k}"
    out_s.exportStl(str(dest_dir / f"{k}.stl"), tolerance=0.01, angularTolerance=0.08, relative=True)
    return dest_dir.name


def main():
    dirs = {
        'ready': OUT / 'stl' / 'ready_print_now',
        'cond': OUT / 'stl' / 'conditional_sensors_cam',
        'hold': OUT / 'stl' / 'hold_cradle_trigger',
    }
    for p in dirs.values():
        p.mkdir(parents=True, exist_ok=True)
    (OUT / 'fit-test').mkdir(exist_ok=True)
    (OUT / 'clamps').mkdir(exist_ok=True)
    (OUT / 'verification').mkdir(exist_ok=True)

    # Load preserved V10 base STEP solids
    d, h = base.load(), base.load(True)
    assert len(d) == 31 and len(h) == 4
    orig = {**d, **h}

    # Apply verified V13-rev modifications + V13-bubble modular additions
    controls11.apply(d, h)
    drive11.apply(d)
    bracket_access.apply(d)
    electronics(d)
    bushing.apply(d, h)
    hall_carriers.apply(d)
    elec_tray.apply(d)
    bubble_head.apply(d)
    cradle_parametric.apply(d)
    trigger_actuator.apply(d)

    # Build V13_bubble assembly STEP & mesh cache
    asm = cq.Assembly(name='V13_bubble')
    base_npz = np.load(INPUTS / 'verification' / 'assembly.npz')
    meshes = {}

    for k, s in sorted(d.items()):
        assert s.isValid() and len(s.Solids()) == 1, f"Bad solid {k}: valid={s.isValid()} n={len(s.Solids())}"
        rgba = color_for(k)
        asm.add(s, name=k, color=cq.Color(*rgba))
        if orig.get(k) is s and k in base_npz.files:
            meshes[k] = base_npz[k]
        else:
            meshes[k] = triangles(s)

        if orig.get(k) is s and not k.startswith('hw_') and k != 'Table_reference':
            if k.endswith(('_L', '_R')):
                if k.endswith('_L'):
                    fn = k[:-2] + '_x2.stl'
                    shutil.copyfile(INPUTS / 'clamps' / fn, dirs['ready'] / fn)
                continue
            src_stl = INPUTS / 'stl' / f"{k}.stl"
            if src_stl.exists():
                # Preserve V13's verified flat print orientation for untouched parts
                # (e.g., bearing_cover 118x90x14.5 mm, servo_cover 118x90x3.0 mm).
                shutil.copyfile(src_stl, dirs['ready'] / f"{k}.stl")
                continue

        if k == 'Table_reference' or k.startswith('hw_'):
            if k == 'hw_grommet':
                bushing.print_shape(s, False).exportStl(
                    str(dirs['ready'] / 'V13_guide.stl'), tolerance=0.01, angularTolerance=0.08)
            continue

        cat = save_stl_cat(k, s, dirs)
        print(f"EXPORT {cat:24s} -> {k}.stl  vol={s.Volume():9.1f} mm3")

    # Export optional alternate STLs (TO-92 carriers + Adafruit 5733 camera mount)
    alt_parts = {}
    alt_parts.update(hall_carriers.alternates())
    alt_parts.update(bubble_head.alternates())
    for k, s in sorted(alt_parts.items()):
        assert s.isValid() and len(s.Solids()) == 1, f"Bad alt solid {k}"
        cat = save_stl_cat(k, s, dirs)
        print(f"EXPORT {cat:24s} -> {k}.stl  (ALT) vol={s.Volume():9.1f} mm3")

    # Save Handset_guide + Handset.step + axle_spacer.step (preserved V13-rev)
    h_asm = cq.Assembly(name='Handset')
    h_npz = np.load(INPUTS / 'verification' / 'handset.npz')
    h_meshes = {}
    for k, s in sorted(h.items()):
        assert s.isValid() and len(s.Solids()) == 1, k
        h_asm.add(s, name=k, color=cq.Color(*color_for(k)))
        h_meshes[k] = h_npz[k] if (orig.get(k) is s and k in h_npz.files) else triangles(s)
        if k == 'hw_grommet':
            bushing.print_shape(s, True).exportStl(
                str(dirs['ready'] / 'Handset_guide.stl'), tolerance=0.01, angularTolerance=0.08)
        elif not k.startswith('hw_'):
            orient_legacy(k, s).exportStl(
                str(dirs['ready'] / f"{k}.stl"), tolerance=0.01, angularTolerance=0.08, relative=True)

    np.savez_compressed(OUT / 'verification' / 'assembly_bubble.npz', **meshes)
    np.savez_compressed(OUT / 'verification' / 'handset_bubble.npz', **h_meshes)
    asm.export(str(OUT / 'V13_bubble.step'))
    h_asm.export(str(OUT / 'Handset.step'))
    export_spacer()
    # Keep axle_spacer.stl in ready_print_now too!
    shutil.copyfile(OUT / 'stl' / 'axle_spacer.stl', dirs['ready'] / 'axle_spacer.stl')
    export_coupons()
    export_extra_coupons()
    # Copy drive11 bearing coupons + short_screw.stl
    shutil.copyfile(INPUTS / 'fit-test' / 'short_screw.stl', OUT / 'fit-test' / 'short_screw.stl')
    for name, gauge in drive11.coupons().items():
        gauge.exportStl(str(OUT / 'fit-test' / f"{name}.stl"), tolerance=0.01, angularTolerance=0.08)

    print(f"\nDONE V13_bubble.step: {len(d)} solids, Handset.step: {len(h)} solids")


if __name__ == '__main__':
    main()
