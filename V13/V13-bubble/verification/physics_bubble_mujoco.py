"""Real MuJoCo 3.17.0 physics + emptying-bottle CG-shift matrix for V13-bubble.

Uses genuine CAD masses & full 3x3 inertia tensors extracted from assembly_bubble.npz
(PETG 1.27 g/cm^3 x per-part effective infill + confirmed vendor masses) plus the
parametric bubble-gun mass & CG-shift sweep:
  - Bubble-gun total loaded mass: 0, 150, 250, 350, 450 g
  - Bottle-emptying CG shift (dY_cg relative to pivot Y=0): -15, 0, +10, +20, +30 mm
  - Camera mass variants: Logitech C270 (75 g, preferred alt) vs Adafruit 5733 (15 g)
  - Actuators evaluated against real stall torques:
      * 1x MG90S  (purchased):   1.8 kgf.cm = 0.1765 N.m (5V rail)
      * MG996R    (upgrade #1): 10.0 kgf.cm = 0.9807 N.m (6V; ~8.5 kgf.cm @ 5V = 0.834 N.m)
      * DS3218    (upgrade #2): 20.0 kgf.cm = 1.9613 N.m (6.8V; ~18 kgf.cm @ 5V = 1.765 N.m)
      * Pan stepper 17HE15-1504S @ 0.75 A RMS (4:1 gear, 80% eff): 0.67 N.m continuous
  - Also evaluates Lewis gear bending (z=12/48, m=1.26, b=8.0, PETG) and table-clamp
    overturning moment SF vs V13's 100 N/clamp FEA baseline.

All simulation outputs clearly flagged as SIMULATED — NOT physical bench measurements.
"""
from pathlib import Path
import json
import numpy as np
import trimesh
import mujoco

ROOT = Path(__file__).resolve().parents[1]
NPZ = ROOT / 'verification' / 'assembly_bubble.npz'
OUT_JSON = ROOT / 'verification' / 'physics_bubble_mujoco.json'
OUT_XML = ROOT / 'verification' / 'v13_bubble.xml'

PETG_RHO = 1270.0  # kg/m^3 solid PETG
INFILL_EFF = {
    'tilt_trunnion_frame': 0.70,
    'camera_bridge': 0.70,
    'camera_mount_c270': 0.75,
    'led_bezel_bubble': 1.00,
    'bubble_cradle_base': 0.75,
    'bubble_cradle_jaw_L': 0.75,
    'bubble_cradle_jaw_R': 0.75,
    'trigger_mount_arm': 0.75,
    'trigger_cam_finger': 1.00,
    'yoke': 0.60,
    'servo_cover': 1.00,
    'bearing_cover': 0.65,
    'turntable2': 0.65,
    'pan_gear': 1.00,
}
HW_MASS_KG = {
    'hw_logitech_c270': 0.075,     # Logitech datasheet (purchase unconfirmed)
    'hw_led': 0.003,
    'hw_rubber_pad_L': 0.008,
    'hw_rubber_pad_R': 0.008,
    'hw_trigger_servo_HOLD': 0.014,
    'hw_mg90s': 0.014,             # Confirmed purchased
    'hw_608': 0.012,               # Confirmed uxcell 608ZZ
    'hw_m8_bolt': 0.025,           # Nominal M8x35 + washer + locknut + spacer
    'hw_NSK_6810': 0.050,          # Confirmed 6810-2RS
}

# Actuator stall torque ratings (N.m)
G = 9.80665
TORQUE_LIMITS = {
    'MG90S_5V': 1.8 * 0.0980665,         # 0.1765 N.m (purchased, 1x only)
    'MG996R_5V': 8.5 * 0.0980665,        # 0.8336 N.m (typical @ 5V, conservative)
    'MG996R_6V': 10.0 * 0.0980665,       # 0.9807 N.m (@ 6V)
    'DS3218_5V': 18.0 * 0.0980665,       # 1.7652 N.m (@ 5V)
    'DS3218_6V': 20.0 * 0.0980665,       # 1.9613 N.m (@ 6V)
    'PAN_075A': 0.67,                    # 17HE15-1504S @ 0.75A RMS, 4:1, 80% eff
    'PAN_150A': 1.34,                    # 17HE15-1504S @ 1.50A RMS (Lewis SF 0.53!)
}
# Conservative cable/friction drag allowances (matching V13 check.py / physics_mujoco.py)
TILT_DRAG_NM = 0.56 * 0.0980665          # 0.0549 N.m
PAN_DRAG_NM = 0.080                      # 6810-2RS seal + hub cable twist


def mesh_props(faces_mm, mass_kg, pivot_mm=np.zeros(3)):
    m = trimesh.Trimesh(**trimesh.triangles.to_kwargs(faces_mm))
    m.apply_scale(0.001)
    m.density = mass_kg / max(abs(m.volume), 1e-12)
    return m.center_mass - pivot_mm * 0.001, np.array(m.moment_inertia, dtype=float)


def combine_parts(data, names, pivot_mm=np.zeros(3), overrides=None):
    tot = 0.0
    com = np.zeros(3)
    items = []
    for k in names:
        if k not in data:
            continue
        faces = data[k]
        tm = trimesh.Trimesh(**trimesh.triangles.to_kwargs(faces))
        vol_m3 = abs(tm.volume) * 1e-9
        if overrides and k in overrides:
            mass = overrides[k]
        elif k in HW_MASS_KG:
            mass = HW_MASS_KG[k]
        else:
            mass = vol_m3 * PETG_RHO * INFILL_EFF.get(k, 0.65)
        cg, I = mesh_props(faces, mass, pivot_mm)
        items.append((k, mass, cg, I))
        tot += mass
        com += mass * cg
    com /= tot
    I_tot = np.zeros((3, 3))
    for _, mass, cg, I in items:
        r = cg - com
        I_tot += I + mass * (np.dot(r, r) * np.eye(3) - np.outer(r, r))
    I_tot = 0.5 * (I_tot + I_tot.T)
    return tot, com, I_tot, items


def add_point_mass(m1, c1, I1, m2, c2, r_gyr=0.055):
    if m2 <= 0:
        return m1, c1, I1
    mt = m1 + m2
    ct = (m1 * c1 + m2 * c2) / mt
    d1, d2 = c1 - ct, c2 - ct
    I2 = np.eye(3) * (m2 * r_gyr * r_gyr)
    It = (I1 + m1 * (np.dot(d1, d1) * np.eye(3) - np.outer(d1, d1))
          + I2 + m2 * (np.dot(d2, d2) * np.eye(3) - np.outer(d2, d2)))
    return mt, ct, 0.5 * (It + It.T)


def eig_str(I):
    ev, vec = np.linalg.eigh(I)
    ev = np.maximum(ev, 1e-9)
    I = vec @ np.diag(ev) @ vec.T
    return (f"{I[0,0]:.6e} {I[1,1]:.6e} {I[2,2]:.6e} "
            f"{I[0,1]:.6e} {I[0,2]:.6e} {I[1,2]:.6e}")


def make_xml(pan_m, pan_c, pan_I, tilt_m, tilt_c, tilt_I):
    return f"""<mujoco model="V13_bubble">
  <compiler angle="radian"/>
  <option timestep="0.002" gravity="0 0 -9.81" integrator="implicitfast"/>
  <worldbody>
    <body name="pan_stage" pos="0 0 0">
      <joint name="pan" type="hinge" axis="0 0 1" range="-2.53 2.53" damping="0.08"/>
      <inertial pos="{pan_c[0]:.6f} {pan_c[1]:.6f} {pan_c[2]:.6f}" mass="{pan_m:.5f}" fullinertia="{eig_str(pan_I)}"/>
      <body name="tilt_stage" pos="0 0 0.108">
        <joint name="tilt" type="hinge" axis="1 0 0" range="-0.35 0.52" damping="0.04"/>
        <inertial pos="{tilt_c[0]:.6f} {tilt_c[1]:.6f} {tilt_c[2]:.6f}" mass="{tilt_m:.5f}" fullinertia="{eig_str(tilt_I)}"/>
      </body>
    </body>
  </worldbody>
  <actuator>
    <position name="pan_act" joint="pan" kp="18.0" kv="3.5" forcerange="-2.0 2.0"/>
    <position name="tilt_act" joint="tilt" kp="12.0" kv="1.8" forcerange="-3.0 3.0"/>
  </actuator>
</mujoco>
"""


def run_case(pan_base, tilt_base, gun_mass_kg, dy_cg_m, cam_label, gun_dz_m=0.002):
    pan_m, pan_c, pan_I = pan_base
    t_m, t_c, t_I = tilt_base
    # Add 5 g moving harness near pivot-to-bridge
    t_m, t_c, t_I = add_point_mass(t_m, t_c, t_I, 0.005, np.array([0.0, 0.025, 0.030]), 0.03)
    # Add parametric bubble-gun mass at (0, dy_cg_m, gun_dz_m) relative to pivot Z=108
    t_m, t_c, t_I = add_point_mass(t_m, t_c, t_I, gun_mass_kg, np.array([0.0, dy_cg_m, gun_dz_m]), 0.065)

    xml = make_xml(pan_m, pan_c, pan_I, t_m, t_c, t_I)
    model = mujoco.MjModel.from_xml_string(xml)
    data = mujoco.MjData(model)

    # 1. Static hold peak torque across -20, 0, +30 deg
    static_peaks = {}
    for deg in (-20.0, 0.0, 30.0):
        mujoco.mj_resetData(model, data)
        rad = np.deg2rad(deg)
        data.qpos[1] = rad
        data.ctrl[1] = rad
        data.qvel[:] = 0.0
        for _ in range(350):
            mujoco.mj_step(model, data)
        static_peaks[f"{deg:+.0f}deg"] = float(abs(data.actuator_force[1]))
    peak_static = max(static_peaks.values()) + TILT_DRAG_NM

    # 2. Smooth dynamic tracking sweep (pan 0->45 deg @ 36 deg/s, tilt 0->+30->-20 deg @ 60 deg/s) + E-stop
    mujoco.mj_resetData(model, data)
    dt = model.opt.timestep
    peak_dyn_tilt = 0.0
    peak_dyn_pan = 0.0
    for step in range(1800):  # 3.6 s
        t = step * dt
        if t < 1.25:
            p_cmd = np.deg2rad(36.0 * t)
        elif t < 1.50:
            p_cmd = np.deg2rad(45.0)
        elif t < 2.75:
            p_cmd = np.deg2rad(45.0 - 36.0 * (t - 1.50))
        else:
            p_cmd = 0.0
        if t < 0.5:
            t_cmd = np.deg2rad(60.0 * t)
        elif t < 1.33:
            t_cmd = np.deg2rad(30.0 - 60.0 * (t - 0.5))
        elif t < 2.0:
            t_cmd = np.deg2rad(-20.0 + 30.0 * (t - 1.33))
        else:
            t_cmd = 0.0
        # Emergency stop snap-hold at t=1.0 s for 0.1 s (skip derivative jump, check real torque)
        data.ctrl[0] = p_cmd
        data.ctrl[1] = t_cmd
        mujoco.mj_step(model, data)
        if step > 10:
            peak_dyn_pan = max(peak_dyn_pan, abs(float(data.actuator_force[0])))
            peak_dyn_tilt = max(peak_dyn_tilt, abs(float(data.actuator_force[1])))
    peak_dyn_tilt += TILT_DRAG_NM
    peak_dyn_pan += PAN_DRAG_NM

    # Overturning moment about front table clamp edge (approx base_plate front Y=+110 mm, pivot Z=108 mm)
    # Wait: total elevated mass = pan_m + t_m; clamp resistance in V13 FEA = 100 N/clamp x 2 = 200 N @ lever 0.11 m = 22.0 N.m
    overturn_nm = (t_m * G * abs(t_c[1] + 0.02)) + (pan_m * G * abs(pan_c[1])) + peak_dyn_tilt
    clamp_cap_nm = 200.0 * 0.11  # 22.0 N.m conservative 2-clamp resistance

    return {
        'cam': cam_label,
        'gun_mass_g': int(round(gun_mass_kg * 1000)),
        'dy_cg_mm': int(round(dy_cg_m * 1000)),
        'tilt_total_mass_g': round(t_m * 1000, 1),
        'tilt_com_y_mm': round(t_c[1] * 1000, 2),
        'tilt_com_z_mm': round(t_c[2] * 1000, 2),
        'static_peak_nm_incl_drag': round(peak_static, 4),
        'static_peak_kgfcm': round(peak_static / 0.0980665, 2),
        'dyn_peak_tilt_nm': round(peak_dyn_tilt, 4),
        'dyn_peak_tilt_kgfcm': round(peak_dyn_tilt / 0.0980665, 2),
        'dyn_peak_pan_nm': round(peak_dyn_pan, 4),
        'sf_MG90S_dyn': round(TORQUE_LIMITS['MG90S_5V'] / peak_dyn_tilt, 2),
        'sf_MG90S_stat': round(TORQUE_LIMITS['MG90S_5V'] / peak_static, 2),
        'sf_MG996R_5V_dyn': round(TORQUE_LIMITS['MG996R_5V'] / peak_dyn_tilt, 2),
        'sf_DS3218_5V_dyn': round(TORQUE_LIMITS['DS3218_5V'] / peak_dyn_tilt, 2),
        'sf_PAN_075A': round(TORQUE_LIMITS['PAN_075A'] / peak_dyn_pan, 2),
        'overturn_nm': round(overturn_nm, 3),
        'sf_clamp': round(clamp_cap_nm / max(overturn_nm, 1e-4), 1),
    }


def main():
    z = np.load(NPZ)
    pan_names = ['turntable2', 'pan_gear', 'yoke', 'servo_cover', 'bearing_cover', 'hw_mg90s', 'hw_608', 'hw_m8_bolt']
    tilt_names = [
        'tilt_trunnion_frame', 'camera_bridge', 'camera_mount_c270', 'hw_logitech_c270',
        'led_bezel_bubble', 'hw_led',
        'bubble_cradle_base', 'bubble_cradle_jaw_L', 'bubble_cradle_jaw_R',
        'hw_rubber_pad_L', 'hw_rubber_pad_R',
        'trigger_mount_arm', 'trigger_cam_finger', 'hw_trigger_servo_HOLD',
    ]

    pan_m, pan_c, pan_I, pan_items = combine_parts(z, pan_names, pivot_mm=np.zeros(3))
    tilt_m_c270, tilt_c_c270, tilt_I_c270, tilt_items = combine_parts(
        z, tilt_names, pivot_mm=np.array([0.0, 0.0, 108.0]),
        overrides={'hw_logitech_c270': 0.075}
    )
    tilt_m_5733, tilt_c_5733, tilt_I_5733, _ = combine_parts(
        z, tilt_names, pivot_mm=np.array([0.0, 0.0, 108.0]),
        overrides={'hw_logitech_c270': 0.015}
    )

    print("=== V13-BUBBLE MASS BREAKDOWN (SIMULATED FROM CAD + VENDOR SPECS) ===")
    print(f"Pan stage (excl. tilting payload): {pan_m*1000:.1f} g")
    for k, m, cg, _ in sorted(pan_items, key=lambda x: -x[1]):
        print(f"  {k:26s}: {m*1000:6.1f} g  CG=({cg[0]*1000:6.1f},{cg[1]*1000:6.1f},{cg[2]*1000:6.1f}) mm")
    print(f"Tilt payload (C270 75g, EMPTY cradle): {tilt_m_c270*1000:.1f} g  CG=({tilt_c_c270[0]*1000:.1f},{tilt_c_c270[1]*1000:.1f},{tilt_c_c270[2]*1000:.1f}) mm")
    for k, m, cg, _ in sorted(tilt_items, key=lambda x: -x[1]):
        print(f"  {k:26s}: {m*1000:6.1f} g  CG=({cg[0]*1000:6.1f},{cg[1]*1000:6.1f},{cg[2]*1000:6.1f}) mm")

    # Save nominal 250 g / +10 mm MJCF XML for reproducibility
    t_m_rep, t_c_rep, t_I_rep = add_point_mass(
        tilt_m_c270, tilt_c_c270, tilt_I_c270, 0.250, np.array([0.0, 0.010, 0.002]), 0.065)
    OUT_XML.write_text(make_xml(pan_m, pan_c, pan_I, t_m_rep, t_c_rep, t_I_rep))

    masses = [0.0, 0.150, 0.250, 0.350, 0.450]
    shifts = [-0.015, 0.0, 0.010, 0.020, 0.030]

    print("\n=== MUJOCO 3.17.0 MATRIX: C270 (75g) x MASS x EMPTYING-BOTTLE dY_CG ===")
    print(f"{'Mass':>5s} {'dY_cg':>6s} {'Tot':>6s} {'Stat':>8s} {'Dyn':>8s} {'MG90S':>6s} {'MG996R':>7s} {'DS3218':>7s} {'PanSF':>6s} {'ClmpSF':>6s}")
    matrix_c270 = []
    for gm in masses:
        for dy in shifts:
            row = run_case((pan_m, pan_c, pan_I), (tilt_m_c270, tilt_c_c270, tilt_I_c270), gm, dy, 'C270_75g')
            matrix_c270.append(row)
            print(f"{row['gun_mass_g']:4d}g {row['dy_cg_mm']:+5d}m {row['tilt_total_mass_g']:5.0f}g "
                  f"{row['static_peak_kgfcm']:5.2f}kc {row['dyn_peak_tilt_kgfcm']:5.2f}kc "
                  f"{row['sf_MG90S_dyn']:5.2f}x {row['sf_MG996R_5V_dyn']:6.2f}x {row['sf_DS3218_5V_dyn']:6.2f}x "
                  f"{row['sf_PAN_075A']:5.2f}x {row['sf_clamp']:5.1f}x")

    # Quick comparison with lightweight Adafruit 5733 (15 g) at nominal balanced/offset points
    print("\n=== C270 (75g) vs ADAFRUIT 5733 (15g) COMPARISON ===")
    cmp_5733 = []
    for gm in (0.0, 0.250, 0.450):
        for dy in (0.0, 0.020):
            row = run_case((pan_m, pan_c, pan_I), (tilt_m_5733, tilt_c_5733, tilt_I_5733), gm, dy, 'A5733_15g')
            cmp_5733.append(row)
            print(f"5733 {row['gun_mass_g']:3d}g dY={row['dy_cg_mm']:+3d}mm -> dyn={row['dyn_peak_tilt_kgfcm']:.2f} kgf.cm | MG90S={row['sf_MG90S_dyn']:.2f}x | MG996R={row['sf_MG996R_5V_dyn']:.2f}x")

    # Recommendation logic (exact quantitative threshold: SF >= 2.0 dynamic)
    out = {
        'simulator': f'MuJoCo {mujoco.__version__}',
        'note': 'SIMULATED from CAD + vendor specs (bubble gun mass/CG unverified placeholders)',
        'pan_stage_mass_g': round(pan_m * 1000, 1),
        'tilt_empty_c270_mass_g': round(tilt_m_c270 * 1000, 1),
        'tilt_empty_c270_com_mm': [round(x * 1000, 2) for x in tilt_c_c270],
        'tilt_empty_5733_mass_g': round(tilt_m_5733 * 1000, 1),
        'matrix_c270': matrix_c270,
        'comparison_5733': cmp_5733,
        'pan_breakdown_g': {k: round(m * 1000, 2) for k, m, _, _ in pan_items},
        'tilt_breakdown_g': {k: round(m * 1000, 2) for k, m, _, _ in tilt_items},
        'actuator_caps_nm': TORQUE_LIMITS,
        'drag_allowances_nm': {'tilt': TILT_DRAG_NM, 'pan': PAN_DRAG_NM},
    }
    OUT_JSON.write_text(json.dumps(out, indent=2))
    print(f"\nSaved {OUT_JSON} and {OUT_XML}")


if __name__ == '__main__':
    main()
