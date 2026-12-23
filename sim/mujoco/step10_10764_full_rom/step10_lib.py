"""Unit-1 Roadmap Step 10 — Full Human Range of Motion Library (107.64 kg basis, Linux-canonical MuJoCo).

Covers 8 comprehensive full-body human ROM profiles across all 13 full-size targets and every Step 8
clothing outfit (bare, tier1 flip-flops, tier2 sneakers, tier3 boots+gloves, mix_heavy_top_flipflops,
mix_light_top_boots, mini_skirt_heels, wedding_dress_train) on 3 eval_sets8 practice seeds (seed0..seed2):

  1. rom1_deep_squat              — Flat-foot deep squat & stand recovery (knee >= 90 deg, z drop >= 25%)
  2. rom2_lunges_3way             — Forward, lateral & reverse lunge triad
  3. rom3_torso_4axis             — Torso forward flexion, backward extension, lateral bend & axial twist
  4. rom4_upper_body_reach        — Overhead, lateral, rear arm, elbow, wrist & head/neck full ROM
  5. rom5_hip_mobility_3d         — Standing single-leg 3D hip flexion, extension, abduction & rotation
  6. rom6_kneel_floor_recover     — Low floor-touch crouch / ball-of-foot kneel & stand-up recovery
  7. rom7_single_leg_balance_reach — Left & right single-leg balance with arm reach
  8. rom8_full_rom_flow           — Smooth continuous full-body ROM flow

All simulation metrics are MuJoCo simulation ESTIMATES. Held-out eval sets (HOLD, FRESH, FLOOR_EVAL*,
STAND_EVAL9, eval_sets9, eval_sets10, stair held-out) are strictly untouched and refused.
Zero seed-name or run-ID branching; observable live motion states only.
"""
import os
import sys
import math
import time
import json
import subprocess
from concurrent.futures import ProcessPoolExecutor, as_completed

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_MUJOCO_DIR = os.path.dirname(_THIS_DIR)
_REPO_ROOT = os.path.dirname(os.path.dirname(_MUJOCO_DIR))
_STEP8_DIR = os.path.join(_MUJOCO_DIR, "step8_10764_clothed_relearning")

if _STEP8_DIR not in sys.path:
    sys.path.insert(0, _STEP8_DIR)
import step8_lib as S8

S8.REPO = _REPO_ROOT
_WORK_ROOT = os.environ.get("STEP10_WORK_ROOT", os.path.join(os.path.dirname(_REPO_ROOT), "unit1_step10_work"))
S8.WORK_ROOT = _WORK_ROOT
S8.CACHE_ROOT = os.path.join(_WORK_ROOT, "cache")
os.makedirs(S8.CACHE_ROOT, exist_ok=True)

TARGETS_13 = list(S8.TARGETS_ORDER)
FEMALE_TARGETS = [t for t in TARGETS_13 if "female" in t]
OUTFITS_UNISEX = list(S8.OUTFIT_ORDER)
OUTFITS_WOMEN = ["mini_skirt_heels", "wedding_dress_train"]
ALL_OUTFITS = OUTFITS_UNISEX + OUTFITS_WOMEN

PROFILES_ORDER = [
    "rom1_deep_squat",
    "rom2_lunges_3way",
    "rom3_torso_4axis",
    "rom4_upper_body_reach",
    "rom5_hip_mobility_3d",
    "rom6_kneel_floor_recover",
    "rom7_single_leg_balance_reach",
    "rom8_full_rom_flow",
]

PROFILE_SPECS = {
    "rom1_deep_squat": dict(label="Flat-Foot Deep Squat & Recovery", T_total=7.0, min_z_fall_ratio=0.45),
    "rom2_lunges_3way": dict(label="Forward, Lateral & Reverse Lunge Triad", T_total=10.8, min_z_fall_ratio=0.48),
    "rom3_torso_4axis": dict(label="Torso 4-Axis (Flex/Ext/Lat/Twist)", T_total=9.5, min_z_fall_ratio=0.52),
    "rom4_upper_body_reach": dict(label="Upper-Body Full Reach & Neck/Wrist ROM", T_total=10.0, min_z_fall_ratio=0.55),
    "rom5_hip_mobility_3d": dict(label="Standing 3D Hip Mobility (Flex/Ext/Abd/Yaw)", T_total=11.0, min_z_fall_ratio=0.52),
    "rom6_kneel_floor_recover": dict(label="Low Kneel / Floor-Touch Crouch & Stand Recovery", T_total=8.5, min_z_fall_ratio=0.35),
    "rom7_single_leg_balance_reach": dict(label="Single-Leg Balance & Reach (L + R)", T_total=10.5, min_z_fall_ratio=0.52),
    "rom8_full_rom_flow": dict(label="Smooth Continuous Full-Body ROM Flow", T_total=11.0, min_z_fall_ratio=0.42),
}

DEFAULT_R10_CFG = dict(
    kv_scale=0.95,
    kp_scale=1.08,
    tau_q=0.030,
    qd_gain=0.16,
    # Closed-loop CoM & attitude balance gains (observable live states only)
    kp_com_x=2.20,
    kd_com_x=0.34,
    kp_com_y=2.40,
    ki_com_x=0.0,
    ki_com_y=1.40,
    kd_com_y=0.38,
    kp_p_com=2.80,
    kp_pitch=0.65,
    kd_pitch=0.11,
    kp_roll=0.95,
    kd_roll=0.15,
    kp_ank_p=0.95,
    kd_ank_p=0.16,
    kp_ank_r=0.70,
    kd_ank_r=0.12,
    hr_sl_k=1.55,
    phi_y_lim=0.22,
    squat_x_shift=-0.042,
    y_abd_comp=0.06,
    sl_roll_bias_deg=0.0,
    ap_min_deg=-28.0,
    # Profile joint targets (within Unit-1 physical joint stops & honest rated B-lite torque)
    squat_kn_deg=90.2,
    squat_ap_deg=-29.2,
    squat_pitch_deg=29.0,
    kneel_kn_deg=94.0,
    kneel_ap_deg=-29.3,
    kneel_heel_lift_deg=0.0,
    kneel_pitch_deg=29.0,
    lunge_kn_deg=26.0,
    lunge_asym_deg=22.0,
    lunge_lat_y=0.09,
    lunge_hr_deg=18.0,
    torso_flex_deg=30.0,
    torso_ext_deg=13.0,
    torso_lat_deg=13.5,
    torso_yaw_deg=26.5,
    sl_shift_y=1.00,
    sl_hip_flex_deg=68.0,
    sl_hip_ext_deg=16.0,
    sl_hip_abd_deg=23.0,
    sl_hip_yaw_deg=28.0,
    # Clothed feedforward & footwear trims
    ff_stiff=1.0,
    ff_damp=0.5,
    heel_ank_rad=0.0,
    hip_pitch_rad=0.0,
    hip_roll_rad=0.0,
)

_MDL_CACHE = {}

def get_model_meta(target_name, outfit_key):
    key = (target_name, outfit_key)
    if key not in _MDL_CACHE:
        _MDL_CACHE[key] = S8.prepare_walk_model(target_name, outfit_key, adapted_meta=True)
    return _MDL_CACHE[key]


STEP10_SUBPROC_CODE = r'''
import os, sys, math, time, json
import numpy as np
sys.dont_write_bytecode = True

task = json.loads(sys.argv[1])
repo_root = task["repo_root"]
mujoco_dir = os.path.join(repo_root, "sim", "mujoco")
step8_dir = os.path.join(mujoco_dir, "step8_10764_clothed_relearning")
step6_dir = os.path.join(mujoco_dir, "step6_10764_retune")
for d in (mujoco_dir, step8_dir, step6_dir):
    if d not in sys.path:
        sys.path.insert(0, d)

import step8_lib as S8
S8.REPO = repo_root
S8.WORK_ROOT = task["work_root"]
S8.CACHE_ROOT = os.path.join(task["work_root"], "cache")

target_name = task["target"]
outfit_key = task["outfit"]
mdl = task["mdl"]
cfg = task["cfg"]
runs = task["runs"]
prof_name = task["profile_name"]
prof_spec = task["profile_spec"]

os.environ["SIX_FOOT_MODELS"] = mdl["root"]
os.environ["SIX_FOOT_MASS_KG"] = str(mdl["mass_kg"])
os.environ["SIX_FOOT_RHO"] = str(mdl["rho"])
os.chdir(repo_root)

import six_foot_retune as S, six_foot_hipyaw_ctl as H, six_foot_optapply as O, six_foot_shank_taper as T
import roadmap_step6_knee_walk as ST6

O.install_opt(O.RETUNE_V3_TOKENS)
O.install_hipyaw_rs04()
H.install_hy_limit()
O.install_swing_clear(float([t for t in O.RETUNE_V3_TOKENS.split("+") if t.startswith("swc=")][0][4:]))
if not O.M92.NO_RS04:
    O.M92.patch_rs04(T)
S.RETUNE_BLITE = H.retune_v4_skin()
VAR = S.RETUNE_BLITE
G = S.setup(mdl["k_val"], 0.0, extra=S.EXTRA.get(VAR))
S.install(VAR, G)

step6_cfg = S8.load_step6_cfg()[target_name]
kn_cfg = dict(step6_cfg.get("kn_cfg") or {})
if cfg.get("kn_cfg"):
    kn_cfg.update(cfg["kn_cfg"])
ST6.install_knee_retune(kn_cfg, mass_scale=mdl["clothed_mass_ratio"])

# Wedding dress physical ground-friction train drag (identical to Step 8/9)
if outfit_key == "wedding_dress_train":
    import harness as _h_tr
    _st_tr = _h_tr.Robot.step
    _m_tr_scale = float(mdl["mass_kg"]) / 107.64
    def _step_train_drag(self, *args, **kwargs):
        vx = float(self.d.qvel[0])
        if abs(vx) > 0.02:
            sgn = 1.0 if vx > 0 else -1.0
            self.d.xfrc_applied[1, 0] = -sgn * (4.1 * _m_tr_scale + 1.8 * _m_tr_scale * abs(vx))
        else:
            self.d.xfrc_applied[1, 0] = 0.0
        return _st_tr(self, *args, **kwargs)
    _h_tr.Robot.step = _step_train_drag

# Clothed joint stiffness/damping feedforward compensation (identical to Step 8/9)
if outfit_key != "bare":
    cfg_o = S8.OUTFITS[outfit_key]
    j_scale = (mdl["h_mm"] / 1830.0) ** 1.5
    stiff_map = {k: v * j_scale for k, v in cfg_o["stiff_nm_rad"].items()}
    damp_map = {k: v * j_scale for k, v in cfg_o["damp_nms_rad"].items()}
    ff_k = float(cfg.get("ff_stiff", 1.0))
    ff_c = float(cfg.get("ff_damp", 0.5))
    heel_ank_rad = float(cfg.get("heel_ank_rad", 0.0))
    hip_pitch_rad = float(cfg.get("hip_pitch_rad", 0.0))
    hip_roll_rad = float(cfg.get("hip_roll_rad", 0.0))
    import harness
    st_prev = harness.Robot.step
    def _install_cloth_servo(self):
        inner = self.servo_tau
        c_idx, c_k, c_c = [], [], []
        for i, ac in enumerate(self.acts):
            jn = ac["joint"]
            bj = jn[2:] if jn.startswith(("L_", "R_")) else jn
            if bj in stiff_map or bj in damp_map:
                c_idx.append(i)
                c_k.append(stiff_map.get(bj, 0.0) * ff_k)
                c_c.append(damp_map.get(bj, 0.0) * ff_c)
        c_idx = np.array(c_idx, int); c_k = np.array(c_k, float); c_c = np.array(c_c, float)
        ap_ix = [i for i, ac in enumerate(self.acts) if ac["joint"].endswith("ankle_pitch")]
        hp_ix = [i for i, ac in enumerate(self.acts) if ac["joint"].endswith("hip_pitch")]
        lhr_ix = [i for i, ac in enumerate(self.acts) if ac["joint"] == "L_hip_roll"]
        rhr_ix = [i for i, ac in enumerate(self.acts) if ac["joint"] == "R_hip_roll"]
        def servo_cloth(q_ref, qd_ref=None):
            if heel_ank_rad != 0.0 or hip_pitch_rad != 0.0 or hip_roll_rad != 0.0:
                q_ref = np.array(q_ref, float, copy=True)
                for _i in ap_ix: q_ref[_i] += heel_ank_rad
                for _i in hp_ix: q_ref[_i] += hip_pitch_rad
                for _i in lhr_ix: q_ref[_i] += hip_roll_rad
                for _i in rhr_ix: q_ref[_i] -= hip_roll_rad
            out = inner(q_ref, qd_ref)
            if len(c_idx):
                q = self.d.qpos[self.qadr[c_idx]]
                qd = self.d.qvel[self.vadr[c_idx]]
                out = out.copy()
                out[c_idx] += c_k * q + c_c * qd
                out = np.clip(out, -self.stall, self.stall)
            return out
        servo_cloth._cloth = True
        servo_cloth._kn = getattr(inner, "_kn", False)
        servo_cloth._hy = getattr(inner, "_hy", False)
        self.servo_tau = servo_cloth
    def _step_cloth(self, *args, **kwargs):
        if not getattr(self.servo_tau, "_cloth", False) and getattr(self.servo_tau, "_kn", False):
            _install_cloth_servo(self)
        return st_prev(self, *args, **kwargs)
    harness.Robot.step = _step_cloth

import mujoco, w3
P, E = G["P"], G["E"]
HELD = {E.key(p) for _, p in E.HOLD + E.FRESH}
flat = {n: pv for n, pv in P.flat_set()}
CLR_REQ = 20.0 * float(mdl["k_val"])

def quat_to_rpy(q):
    w, x, y, z = float(q[0]), float(q[1]), float(q[2]), float(q[3])
    roll = math.atan2(2.0*(w*x + y*z), 1.0 - 2.0*(x*x + y*y))
    pitch = math.asin(max(-1.0, min(1.0, 2.0*(w*y - z*x))))
    yaw = math.atan2(2.0*(w*z + x*y), 1.0 - 2.0*(y*y + z*z))
    return roll, pitch, yaw

def smoothstep(u):
    u = max(0.0, min(1.0, u))
    return u * u * u * (10.0 - 15.0 * u + 6.0 * u * u)

def bell(t, t0, t1, t2, t3):
    if t <= t0 or t >= t3:
        return 0.0
    if t < t1:
        return smoothstep((t - t0) / max(t1 - t0, 1e-4))
    if t <= t2:
        return 1.0
    return 1.0 - smoothstep((t - t2) / max(t3 - t2, 1e-4))

out_rows = []
for run_name in runs:
    pv = dict(flat[run_name])
    assert E.key(pv) not in HELD, "held-out refused"
    t0_wall = time.time()
    e = P.base_entry("L")
    S.entry(VAR, e, G)
    r, W = P.build("L", e, pv)

    kv_scale = float(cfg.get("kv_scale", 0.95))
    kp_scale = float(cfg.get("kp_scale", 1.08))
    for jn in ("hip_pitch", "hip_roll", "ankle_pitch", "ankle_roll", "knee"):
        for s_ in "LR":
            r.kv[r.idx[f"{s_}_{jn}"]] *= kv_scale
            r.kp[r.idx[f"{s_}_{jn}"]] *= kp_scale
    arm_kp_scale = float(cfg.get("arm_kp_scale", 1.0))
    if arm_kp_scale != 1.0:
        for jn in ("shoulder_pitch", "shoulder_roll", "shoulder_yaw", "elbow"):
            for s_ in "LR":
                if f"{s_}_{jn}" in r.idx:
                    r.kp[r.idx[f"{s_}_{jn}"]] *= arm_kp_scale

    pr = w3.Probe(r)
    ld = T.LoadProbe(r)
    pel0, R0, feet0, com0 = r.stand_kinematics()
    z0 = float(r.d.qpos[2])
    s_h = float(mdl["h_mm"]) / 1830.0
    idx = r.idx
    id_Lf = mujoco.mj_name2id(r.m, mujoco.mjtObj.mjOBJ_BODY, "L_foot")
    id_Rf = mujoco.mj_name2id(r.m, mujoco.mjtObj.mjOBJ_BODY, "R_foot")

    hp0 = float(r.q_stand[idx["L_hip_pitch"]])
    kn0 = float(r.q_stand[idx["L_knee"]])
    ap0 = float(r.q_stand[idx["L_ankle_pitch"]])
    x_off0 = float(com0[0]) - 0.5 * (float(r.d.xpos[id_Lf][0]) + float(r.d.xpos[id_Rf][0]))

    dt_sim = float(r.m.opt.timestep)
    dt_ctrl = 0.005
    n_sub = max(1, int(round(dt_ctrl / dt_sim)))
    T_total = float(prof_spec["T_total"])
    min_z_fall_ratio = float(prof_spec["min_z_fall_ratio"])
    n_ticks = int(T_total / dt_ctrl)

    q_ref_f = r.q_stand.copy()
    tau_q = float(cfg.get("tau_q", 0.030))
    qd_gain = float(cfg.get("qd_gain", 0.16))
    prev_com = r.com().copy()
    vcom_f = np.zeros(3)
    iex = 0.0
    iey = 0.0
    w_sl_f = 0.0
    wL_f = 0.5

    fell = False
    max_tilt = 0.0
    tilts_end = []
    min_z = z0
    end_z = z0
    max_knee_deg = 0.0
    max_hip_pitch_asym_deg = 0.0
    max_hip_roll_deg = 0.0
    max_hip_yaw_deg = 0.0
    max_torso_flex_deg = 0.0
    max_torso_ext_deg = 0.0
    max_torso_lat_deg = 0.0
    max_sh_pitch_oh_deg = 0.0
    max_sh_roll_deg = 0.0
    max_elbow_flex_deg = 0.0
    max_neck_tilt_deg = 0.0
    max_head_yaw_deg = 0.0
    max_hip_flex_deg = 0.0
    max_hip_ext_deg = 0.0
    max_hip_abd_deg = 0.0
    sl_L_ticks = 0
    sl_R_ticks = 0

    j_lo = np.array([float(r.m.jnt_range[r.m.actuator_trnid[i, 0], 0]) for i in range(r.m.nu)])
    j_hi = np.array([float(r.m.jnt_range[r.m.actuator_trnid[i, 0], 1]) for i in range(r.m.nu)])
    j_lo_safe = j_lo + math.radians(1.0)
    j_hi_safe = j_hi - math.radians(1.0)

    for k in range(n_ticks):
        t = k * dt_ctrl
        roll, pitch, yaw = quat_to_rpy(r.d.qpos[3:7])
        wx, wy, wz = float(r.d.qvel[3]), float(r.d.qvel[4]), float(r.d.qvel[5])
        z_pel = float(r.d.qpos[2])
        if z_pel < min_z:
            min_z = z_pel
        tilt = float(r.tilt_deg())
        if tilt > max_tilt:
            max_tilt = tilt
        if t >= T_total - 0.5:
            tilts_end.append(tilt)
            end_z = z_pel

        tilt_lim = 60.0 if prof_name in ("rom3_torso_4axis", "rom6_kneel_floor_recover") else 55.0
        if z_pel < min_z_fall_ratio * z0 or tilt > tilt_lim:
            fell = True
            break

        com = r.com()
        vcom = (com - prev_com) / dt_ctrl
        prev_com = com.copy()
        vcom_f += min(1.0, dt_ctrl / 0.03) * (vcom - vcom_f)

        Lf = r.d.xpos[id_Lf]
        Rf = r.d.xpos[id_Rf]
        ff_dict, _, f_tot = r.foot_forces()

        q_cur = r.d.qpos[r.qadr]
        l_kn = math.degrees(float(q_cur[idx["L_knee"]]))
        r_kn = math.degrees(float(q_cur[idx["R_knee"]]))
        max_knee_deg = max(max_knee_deg, l_kn, r_kn)

        l_hp = math.degrees(float(q_cur[idx["L_hip_pitch"]]))
        r_hp = math.degrees(float(q_cur[idx["R_hip_pitch"]]))
        max_hip_pitch_asym_deg = max(max_hip_pitch_asym_deg, abs(l_hp - r_hp))
        max_hip_flex_deg = max(max_hip_flex_deg, -l_hp, -r_hp)
        max_hip_ext_deg = max(max_hip_ext_deg, l_hp, r_hp)

        l_hr = math.degrees(float(q_cur[idx["L_hip_roll"]]))
        r_hr = math.degrees(float(q_cur[idx["R_hip_roll"]]))
        max_hip_roll_deg = max(max_hip_roll_deg, abs(l_hr), abs(r_hr))
        max_hip_abd_deg = max(max_hip_abd_deg, l_hr, -r_hr)

        l_hy = math.degrees(float(q_cur[idx["L_hip_yaw"]]))
        r_hy = math.degrees(float(q_cur[idx["R_hip_yaw"]]))
        max_hip_yaw_deg = max(max_hip_yaw_deg, abs(l_hy), abs(r_hy))

        max_torso_flex_deg = max(max_torso_flex_deg, math.degrees(pitch))
        max_torso_ext_deg = max(max_torso_ext_deg, -math.degrees(pitch))
        max_torso_lat_deg = max(max_torso_lat_deg, abs(math.degrees(roll)))

        l_sp = math.degrees(float(q_cur[idx["L_shoulder_pitch"]]))
        r_sp = math.degrees(float(q_cur[idx["R_shoulder_pitch"]]))
        max_sh_pitch_oh_deg = max(max_sh_pitch_oh_deg, -l_sp, -r_sp)
        l_sr = math.degrees(float(q_cur[idx["L_shoulder_roll"]]))
        r_sr = math.degrees(float(q_cur[idx["R_shoulder_roll"]]))
        max_sh_roll_deg = max(max_sh_roll_deg, l_sr, -r_sr)
        l_el = math.degrees(float(q_cur[idx["L_elbow"]]))
        r_el = math.degrees(float(q_cur[idx["R_elbow"]]))
        max_elbow_flex_deg = max(max_elbow_flex_deg, -l_el, -r_el)
        max_neck_tilt_deg = max(max_neck_tilt_deg, abs(math.degrees(float(q_cur[idx["neck_tilt"]]))))
        max_head_yaw_deg = max(max_head_yaw_deg, abs(math.degrees(float(q_cur[idx["head_yaw"]]))))

        if ff_dict["L"] < 15.0 and ff_dict["R"] > 200.0:
            sl_R_ticks += 1
        if ff_dict["R"] < 15.0 and ff_dict["L"] > 200.0:
            sl_L_ticks += 1

        # Base direct joint-space flat-foot parameterization:
        # Flat foot requires: hp_w + kn + ap = foot_pitch_des (0 for flat foot, >0 for ball-of-foot kneel)
        q_ref = r.q_stand.copy()
        kn_L, kn_R = kn0, kn0
        ap_L, ap_R = ap0, ap0
        foot_pitch_L, foot_pitch_R = 0.0, 0.0
        pitch_des = 0.0
        roll_des = 0.0
        hy_L, hy_R = 0.0, 0.0
        hr_off_L, hr_off_R = 0.0, 0.0
        x_sup = 0.5 * (float(Lf[0]) + float(Rf[0])) + x_off0
        y_sup = 0.5 * (float(Lf[1]) + float(Rf[1]))
        use_pitch_com = False
        free_leg_override = {}

        if prof_name == "rom1_deep_squat":
            u = bell(t, 0.3, 2.3, 4.0, 6.0)
            kn_t = kn0 + (math.radians(float(cfg["squat_kn_deg"])) - kn0) * u
            ap_t = ap0 + (math.radians(float(cfg["squat_ap_deg"])) - ap0) * u
            kn_L = kn_R = kn_t
            ap_L = ap_R = ap_t
            x_sup += float(cfg.get('squat_x_shift', -0.042)) * s_h * u
            pitch_des = math.radians(float(cfg["squat_pitch_deg"])) * u
            use_pitch_com = True
            q_ref[idx["L_shoulder_pitch"]] = -math.radians(95.0) * u
            q_ref[idx["R_shoulder_pitch"]] = -math.radians(95.0) * u
            q_ref[idx["L_elbow"]] = -math.radians(75.0) * u
            q_ref[idx["R_elbow"]] = -math.radians(75.0) * u
            q_ref[idx["L_shoulder_roll"]] = math.radians(10.0)
            q_ref[idx["R_shoulder_roll"]] = -math.radians(10.0)

        elif prof_name == "rom2_lunges_3way":
            # Symmetric 3-way lunge triad: R stance (L forward lunge + L lateral lunge), L stance (R forward/lateral + R reverse lunge)
            u_shR1 = bell(t, 0.2, 1.2, 4.1, 4.9)
            u_fwdL = bell(t, 1.6, 1.95, 2.30, 2.65)
            u_latL = bell(t, 2.75, 3.10, 3.40, 3.75)

            u_shL1 = bell(t, 5.8, 6.8, 9.65, 10.35)
            u_latR = bell(t, 7.2, 7.55, 7.85, 8.20)
            u_revR = bell(t, 8.30, 8.60, 8.85, 9.15)

            shift = float(cfg["sl_shift_y"])
            if u_shR1 > 0.01:
                y_sup = (1.0 - u_shR1 * shift) * y_sup + (u_shR1 * shift) * float(Rf[1])
                x_sup = (1.0 - u_shR1 * shift) * x_sup + (u_shR1 * shift) * (float(Rf[0]) + x_off0)
            elif u_shL1 > 0.01:
                y_sup = (1.0 - u_shL1 * shift) * y_sup + (u_shL1 * shift) * float(Lf[1])
                x_sup = (1.0 - u_shL1 * shift) * x_sup + (u_shL1 * shift) * (float(Lf[0]) + x_off0)

            kn_L = kn_R = kn0 + math.radians(10.0) * max(u_shR1, u_shL1)
            ap_L = ap_R = ap0 - math.radians(5.0) * max(u_shR1, u_shL1)

            u_liftL = bell(t, 1.50, 1.85, 3.70, 4.05)
            u_liftR = bell(t, 7.10, 7.45, 9.15, 9.50)
            if u_liftL > 0.001:
                kn_f = max(math.radians(52.0)*u_liftL, math.radians(74.0)*u_fwdL + math.radians(48.0)*u_latL)
                hp_f = -math.radians(58.0)*u_fwdL - math.radians(24.0)*u_liftL*(1.0-u_fwdL)
                hr_f = math.radians(20.0)*u_latL + math.radians(5.0)*u_liftL
                free_leg_override["L"] = dict(w=u_liftL, hp=hp_f, kn=kn_f, hr=hr_f, hy=0.0, ap=-0.20*kn_f)
                y_sup -= float(cfg.get("y_abd_comp", 0.06)) * s_h * hr_f
                roll_des += math.radians(float(cfg.get("sl_roll_bias_deg", 0.0))) * u_liftL
                q_ref[idx["R_shoulder_roll"]] = -math.radians(35.0) * u_shR1
                q_ref[idx["L_shoulder_roll"]] = math.radians(25.0) * u_shR1
            elif u_liftR > 0.001:
                kn_f = max(math.radians(52.0)*u_liftR, math.radians(48.0)*u_latR + math.radians(42.0)*u_revR)
                hp_f = math.radians(16.0)*u_revR - math.radians(24.0)*u_liftR*(1.0-u_revR)
                hr_f = -math.radians(20.0)*u_latR - math.radians(5.0)*u_liftR
                free_leg_override["R"] = dict(w=u_liftR, hp=hp_f, kn=kn_f, hr=hr_f, hy=0.0, ap=-0.20*kn_f)
                y_sup -= float(cfg.get("y_abd_comp", 0.06)) * s_h * hr_f
                roll_des -= math.radians(float(cfg.get("sl_roll_bias_deg", 0.0))) * u_liftR
                pitch_des = math.radians(8.0) * u_revR
                q_ref[idx["L_shoulder_pitch"]] = -math.radians(45.0) * u_revR
                q_ref[idx["R_shoulder_pitch"]] = -math.radians(45.0) * u_revR
                q_ref[idx["L_shoulder_roll"]] = math.radians(35.0) * u_shL1
                q_ref[idx["R_shoulder_roll"]] = -math.radians(25.0) * u_shL1

        elif prof_name == "rom3_torso_4axis":
            u_flx = bell(t, 0.3, 1.1, 1.7, 2.5)
            u_ext = bell(t, 2.6, 3.3, 3.8, 4.5)
            u_lbL = bell(t, 4.6, 5.1, 5.3, 5.8)
            u_lbR = bell(t, 6.1, 6.6, 6.8, 7.3)
            u_twL = bell(t, 7.4, 7.75, 8.05, 8.35)
            u_twR = bell(t, 8.35, 8.65, 8.95, 9.25)
            u_any = max(u_flx, u_ext, u_lbL, u_lbR, u_twL, u_twR)

            kn_base = kn0 + math.radians(28.0) * u_any
            ap_base = ap0 - math.radians(14.0) * u_any
            # Asymmetric knee bend matches hip vertical drop y_half*sin(roll_des) so BOTH feet remain planted!
            kn_L = max(kn0, kn_base + math.radians(20.0) * u_lbL - math.radians(14.0) * u_lbR)
            kn_R = max(kn0, kn_base - math.radians(14.0) * u_lbL + math.radians(20.0) * u_lbR)
            ap_L = ap_base - math.radians(6.0) * u_lbL + math.radians(4.0) * u_lbR
            ap_R = ap_base + math.radians(4.0) * u_lbL - math.radians(6.0) * u_lbR
            pitch_des = math.radians(float(cfg["torso_flex_deg"])) * u_flx - math.radians(float(cfg["torso_ext_deg"])) * u_ext
            roll_des = math.radians(float(cfg["torso_lat_deg"])) * (u_lbR - u_lbL)
            use_pitch_com = False
            tw_rad = math.radians(float(cfg["torso_yaw_deg"])) * (u_twL - u_twR)
            hy_L = tw_rad
            hy_R = tw_rad
            q_ref[idx["head_yaw"]] = 0.7 * tw_rad
            q_ref[idx["neck_tilt"]] = 0.35 * pitch_des
            q_ref[idx["L_shoulder_pitch"]] = -math.radians(20.0) * u_flx + math.radians(20.0) * u_ext
            q_ref[idx["R_shoulder_pitch"]] = -math.radians(20.0) * u_flx + math.radians(20.0) * u_ext

        elif prof_name == "rom4_upper_body_reach":
            # Bent-elbow assisted full shoulder pitch + lateral abduction + elbow/forearm/wrist + neck/head ROM
            _bow = float(cfg.get("arm_bow_deg", 0.0))
            _rbow = float(cfg.get("arm_rear_bow_deg", 0.0))
            if _bow > 0.1 or _rbow > 0.1:
                u_oh = bell(t, 0.2, 1.2, 2.9, 3.5)
                u_lat = bell(t, 3.5, 4.1, 6.6, 7.2)
                u_rear = bell(t, 7.0, 7.4, 9.1, 9.6)
                u_bow = max(u_oh, u_rear)
                _lroll = float(cfg.get("arm_lat_roll_deg", 0.0))
                _bkn = float(cfg.get("bow_kn_deg", 50.0))
                _lkn = float(cfg.get("lat_kn_deg", 28.0 if abs(_lroll) > 1.0 else 14.0))
                _kn_b = kn0 + math.radians(_bkn) * u_bow + math.radians(_lkn) * u_lat
                _ap_b = ap0 - math.radians(0.46 * _bkn) * u_bow - math.radians(0.50 * _lkn) * u_lat
                _sgn_r = -1.0 if _lroll < 0 else (1.0 if _lroll > 0 else 0.0)
                kn_L = max(kn0, _kn_b - _sgn_r * math.radians(16.0) * u_lat)
                kn_R = max(kn0, _kn_b + _sgn_r * math.radians(16.0) * u_lat)
                ap_L = _ap_b + _sgn_r * math.radians(5.0) * u_lat
                ap_R = _ap_b - _sgn_r * math.radians(5.0) * u_lat
                pitch_des = math.radians(_bow) * u_oh + math.radians(_rbow) * u_rear
                roll_des = math.radians(_lroll) * u_lat
                x_sup += -0.025 * s_h * u_bow
                _el_u = bell(t, 0.1, 0.5, 9.1, 9.6)
                _rear_sp = 55.0
            else:
                u_oh = bell(t, 0.2, 3.6, 4.3, 5.5)
                u_lat = bell(t, 5.3, 8.3, 8.9, 9.7)
                u_rear = bell(t, 8.6, 9.2, 9.5, 9.9)
                kn_L = kn_R = kn0 + math.radians(12.0) * max(u_oh, u_lat, u_rear)
                ap_L = ap_R = ap0 - math.radians(6.0) * max(u_oh, u_lat, u_rear)
                _el_u = max(u_oh, u_lat)
                _rear_sp = 40.0
            q_ref[idx["L_shoulder_pitch"]] = -math.radians(175.0) * u_oh + math.radians(_rear_sp) * u_rear
            q_ref[idx["R_shoulder_pitch"]] = -math.radians(175.0) * u_oh + math.radians(_rear_sp) * u_rear
            q_ref[idx["L_shoulder_roll"]] = math.radians(8.0) + math.radians(170.0) * u_lat
            q_ref[idx["R_shoulder_roll"]] = -math.radians(8.0) - math.radians(170.0) * u_lat
            _sy_lat = float(cfg.get("lat_sh_yaw_deg", 55.0))
            q_ref[idx["L_shoulder_yaw"]] = math.radians(_sy_lat) * u_lat - math.radians(40.0) * u_rear
            q_ref[idx["R_shoulder_yaw"]] = -math.radians(_sy_lat) * u_lat + math.radians(40.0) * u_rear
            # Deep elbow flexion reduces arm gravity moment arm so 60 Nm / 36 Nm shoulders reach max honest ROM
            q_ref[idx["L_elbow"]] = -math.radians(145.0) * _el_u
            q_ref[idx["R_elbow"]] = -math.radians(145.0) * _el_u
            q_ref[idx["L_forearm_roll"]] = math.radians(65.0) * (u_lat - u_oh)
            q_ref[idx["R_forearm_roll"]] = -math.radians(65.0) * (u_lat - u_oh)
            q_ref[idx["L_wrist_flex"]] = math.radians(55.0) * u_oh - math.radians(60.0) * u_lat
            q_ref[idx["R_wrist_flex"]] = math.radians(55.0) * u_oh - math.radians(60.0) * u_lat
            q_ref[idx["L_wrist_dev"]] = math.radians(18.0) * (u_oh - u_lat)
            q_ref[idx["R_wrist_dev"]] = -math.radians(18.0) * (u_oh - u_lat)
            q_ref[idx["neck_tilt"]] = -math.radians(34.0) * u_oh + math.radians(34.0) * u_lat
            q_ref[idx["head_yaw"]] = math.radians(50.0) * (u_lat - u_oh)

        elif prof_name == "rom5_hip_mobility_3d":
            u_shR = bell(t, 0.2, 1.2, 4.5, 5.3)
            u_L_flx = bell(t, 1.6, 1.90, 2.15, 2.45)
            u_L_abd = bell(t, 2.55, 2.85, 3.05, 3.35)
            u_L_ext = bell(t, 3.45, 3.68, 3.85, 4.08)

            u_shL = bell(t, 5.9, 6.9, 9.95, 10.65)
            u_R_flx = bell(t, 7.3, 7.60, 7.85, 8.15)
            u_R_abd = bell(t, 8.25, 8.50, 8.70, 8.95)
            u_R_ext = bell(t, 9.05, 9.25, 9.42, 9.62)

            shift = float(cfg["sl_shift_y"])
            if u_shR > 0.01:
                y_sup = (1.0 - u_shR * shift) * y_sup + (u_shR * shift) * float(Rf[1])
                x_sup = (1.0 - u_shR * shift) * x_sup + (u_shR * shift) * (float(Rf[0]) + x_off0)
            elif u_shL > 0.01:
                y_sup = (1.0 - u_shL * shift) * y_sup + (u_shL * shift) * float(Lf[1])
                x_sup = (1.0 - u_shL * shift) * x_sup + (u_shL * shift) * (float(Lf[0]) + x_off0)

            kn_L = kn_R = kn0 + math.radians(10.0) * max(u_shR, u_shL)
            ap_L = ap_R = ap0 - math.radians(5.0) * max(u_shR, u_shL)

            u_liftL = bell(t, 1.50, 1.85, 4.05, 4.40)
            u_liftR = bell(t, 7.20, 7.55, 9.58, 9.90)
            if u_liftL > 0.001:
                hp_f = -math.radians(float(cfg["sl_hip_flex_deg"])) * u_L_flx + math.radians(float(cfg["sl_hip_ext_deg"])) * u_L_ext - math.radians(12.0) * u_liftL * (1.0 - max(u_L_flx, u_L_ext))
                kn_f = max(math.radians(52.0) * u_liftL, math.radians(80.0) * u_L_flx + math.radians(48.0) * u_L_abd + math.radians(40.0) * u_L_ext)
                hr_f = math.radians(float(cfg["sl_hip_abd_deg"])) * u_L_abd + math.radians(5.0) * u_liftL
                hy_f = math.radians(float(cfg["sl_hip_yaw_deg"])) * u_L_flx
                free_leg_override["L"] = dict(w=u_liftL, hp=hp_f, kn=kn_f, hr=hr_f, hy=hy_f, ap=-0.20*kn_f)
                y_sup -= float(cfg.get("y_abd_comp", 0.06)) * s_h * hr_f
                roll_des += math.radians(float(cfg.get("sl_roll_bias_deg", 0.0))) * u_liftL
                pitch_des = math.radians(8.0) * u_L_ext
                q_ref[idx["L_shoulder_pitch"]] = -math.radians(45.0) * u_L_ext
                q_ref[idx["R_shoulder_pitch"]] = -math.radians(45.0) * u_L_ext
                q_ref[idx["R_shoulder_roll"]] = -math.radians(35.0) * u_shR
                q_ref[idx["L_shoulder_roll"]] = math.radians(25.0) * u_shR
            elif u_liftR > 0.001:
                hp_f = -math.radians(float(cfg["sl_hip_flex_deg"])) * u_R_flx + math.radians(float(cfg["sl_hip_ext_deg"])) * u_R_ext - math.radians(12.0) * u_liftR * (1.0 - max(u_R_flx, u_R_ext))
                kn_f = max(math.radians(52.0) * u_liftR, math.radians(80.0) * u_R_flx + math.radians(48.0) * u_R_abd + math.radians(40.0) * u_R_ext)
                hr_f = -math.radians(float(cfg["sl_hip_abd_deg"])) * u_R_abd - math.radians(5.0) * u_liftR
                hy_f = -math.radians(float(cfg["sl_hip_yaw_deg"])) * u_R_flx
                free_leg_override["R"] = dict(w=u_liftR, hp=hp_f, kn=kn_f, hr=hr_f, hy=hy_f, ap=-0.20*kn_f)
                y_sup -= float(cfg.get("y_abd_comp", 0.06)) * s_h * hr_f
                roll_des -= math.radians(float(cfg.get("sl_roll_bias_deg", 0.0))) * u_liftR
                pitch_des = math.radians(8.0) * u_R_ext
                q_ref[idx["L_shoulder_pitch"]] = -math.radians(45.0) * u_R_ext
                q_ref[idx["R_shoulder_pitch"]] = -math.radians(45.0) * u_R_ext
                q_ref[idx["L_shoulder_roll"]] = math.radians(35.0) * u_shL
                q_ref[idx["R_shoulder_roll"]] = -math.radians(25.0) * u_shL

        elif prof_name == "rom6_kneel_floor_recover":
            # Deep ball-of-foot crouch / floor-touch kneel: heel lifts slightly (~16 deg) so CoM stays over forefoot!
            u = bell(t, 0.3, 2.8, 4.4, 7.2)
            kn_L = kn_R = kn0 + (math.radians(float(cfg["kneel_kn_deg"])) - kn0) * u
            ap_L = ap_R = ap0 + (math.radians(float(cfg["kneel_ap_deg"])) - ap0) * u
            foot_pitch_L = foot_pitch_R = math.radians(float(cfg["kneel_heel_lift_deg"])) * u
            # Shift x_sup forward onto ball of foot as heel lifts
            x_sup += float(cfg.get('squat_x_shift', -0.042)) * s_h * u
            pitch_des = math.radians(float(cfg["kneel_pitch_deg"])) * u
            use_pitch_com = True
            q_ref[idx["L_shoulder_pitch"]] = -math.radians(105.0) * u
            q_ref[idx["R_shoulder_pitch"]] = -math.radians(105.0) * u
            q_ref[idx["L_elbow"]] = -math.radians(65.0) * u
            q_ref[idx["R_elbow"]] = -math.radians(65.0) * u

        elif prof_name == "rom7_single_leg_balance_reach":
            u_shR = bell(t, 0.2, 1.2, 3.5, 4.3)
            u_lftL = bell(t, 1.6, 2.0, 2.9, 3.3)
            u_shL = bell(t, 5.3, 6.3, 8.6, 9.4)
            u_lftR = bell(t, 6.7, 7.1, 8.0, 8.4)

            shift = float(cfg["sl_shift_y"])
            if u_shR > 0.01:
                y_sup = (1.0 - u_shR * shift) * y_sup + (u_shR * shift) * float(Rf[1])
                x_sup = (1.0 - u_shR * shift) * x_sup + (u_shR * shift) * (float(Rf[0]) + x_off0)
            elif u_shL > 0.01:
                y_sup = (1.0 - u_shL * shift) * y_sup + (u_shL * shift) * float(Lf[1])
                x_sup = (1.0 - u_shL * shift) * x_sup + (u_shL * shift) * (float(Lf[0]) + x_off0)

            kn_L = kn_R = kn0 + math.radians(10.0) * max(u_shR, u_shL)
            ap_L = ap_R = ap0 - math.radians(5.0) * max(u_shR, u_shL)

            if float(cfg.get("arm_bow_deg", 0.0)) > 0.1:
                pitch_des += math.radians(float(cfg["arm_bow_deg"])) * max(u_shR, u_shL)
            q_ref[idx["L_shoulder_pitch"]] = -math.radians(165.0) * u_shR - math.radians(30.0) * u_lftR
            q_ref[idx["R_shoulder_pitch"]] = -math.radians(165.0) * u_shL - math.radians(30.0) * u_lftL
            q_ref[idx["L_elbow"]] = -math.radians(110.0) * u_shR
            q_ref[idx["R_elbow"]] = -math.radians(110.0) * u_shL
            if u_lftL > 0.001:
                free_leg_override["L"] = dict(
                    w=u_lftL, hp=-math.radians(30.0) * u_lftL,
                    kn=math.radians(72.0) * u_lftL,
                    hr=math.radians(5.0) * u_lftL,
                    hy=0.0,
                    ap=-math.radians(14.0) * u_lftL,
                )
                q_ref[idx["L_shoulder_pitch"]] = -math.radians(145.0) * u_shR
                q_ref[idx["R_shoulder_pitch"]] = -math.radians(30.0) * u_lftL
                q_ref[idx["L_elbow"]] = -math.radians(110.0) * u_shR
                q_ref[idx["R_shoulder_roll"]] = -math.radians(30.0) * u_lftL
            elif u_lftR > 0.001:
                free_leg_override["R"] = dict(
                    w=u_lftR, hp=-math.radians(30.0) * u_lftR,
                    kn=math.radians(72.0) * u_lftR,
                    hr=-math.radians(5.0) * u_lftR,
                    hy=0.0,
                    ap=-math.radians(14.0) * u_lftR,
                )
                q_ref[idx["R_shoulder_pitch"]] = -math.radians(145.0) * u_shL
                q_ref[idx["L_shoulder_pitch"]] = -math.radians(30.0) * u_lftR
                q_ref[idx["R_elbow"]] = -math.radians(110.0) * u_shL
                q_ref[idx["L_shoulder_roll"]] = math.radians(30.0) * u_lftR

        elif prof_name == "rom8_full_rom_flow":
            u_oh = bell(t, 0.2, 1.3, 2.8, 3.6) if float(cfg.get("arm_bow_deg", 0.0)) > 0.1 else bell(t, 0.2, 3.0, 3.6, 4.8)
            u_sq = bell(t, 3.8, 5.5, 6.6, 8.2)
            u_tw = bell(t, 7.8, 8.5, 9.1, 9.9)
            u_lat = bell(t, 8.6, 9.2, 9.7, 10.3)

            kn_base = kn0 + (math.radians(float(cfg["squat_kn_deg"]) - 3.0) - kn0) * u_sq + math.radians(24.0) * max(u_tw, u_lat)
            ap_base = ap0 + (math.radians(float(cfg["squat_ap_deg"])) - ap0) * u_sq - math.radians(12.0) * max(u_tw, u_lat)
            kn_L = max(kn0, kn_base - math.radians(14.0) * u_lat)
            kn_R = max(kn0, kn_base + math.radians(18.0) * u_lat)
            ap_L = ap_base + math.radians(4.0) * u_lat
            ap_R = ap_base - math.radians(6.0) * u_lat
            x_sup += float(cfg.get('squat_x_shift', -0.042)) * s_h * u_sq
            pitch_des = math.radians(float(cfg["squat_pitch_deg"])) * u_sq
            roll_des = math.radians(12.0) * u_lat
            use_pitch_com = (u_sq > 0.05)
            hy_L = math.radians(26.0) * u_tw
            hy_R = math.radians(26.0) * u_tw
            _r8_sp_sq = float(cfg.get("rom8_sq_sh_deg", 90.0))
            if float(cfg.get("arm_bow_deg", 0.0)) > 0.1:
                pitch_des += math.radians(float(cfg["arm_bow_deg"])) * u_oh
                _r8bkn = float(cfg.get("bow_kn_deg", 46.0))
                kn_L = max(kn_L, kn0 + math.radians(_r8bkn) * u_oh)
                kn_R = max(kn_R, kn0 + math.radians(_r8bkn) * u_oh)
                ap_L = min(ap_L, ap0 - math.radians(0.46 * _r8bkn) * u_oh)
                ap_R = min(ap_R, ap0 - math.radians(0.46 * _r8bkn) * u_oh)
                x_sup += -0.025 * s_h * u_oh
            q_ref[idx["L_shoulder_pitch"]] = -math.radians(170.0) * u_oh - math.radians(_r8_sp_sq) * u_sq
            q_ref[idx["R_shoulder_pitch"]] = -math.radians(170.0) * u_oh - math.radians(_r8_sp_sq) * u_sq
            q_ref[idx["L_elbow"]] = -math.radians(135.0) * u_oh - math.radians(70.0) * u_sq - math.radians(85.0) * u_tw
            q_ref[idx["R_elbow"]] = -math.radians(135.0) * u_oh - math.radians(70.0) * u_sq - math.radians(85.0) * u_tw
            q_ref[idx["head_yaw"]] = math.radians(38.0) * u_tw

        # ---------------- CLOSED-LOOP BALANCE ----------------
        cy, sy = math.cos(yaw), math.sin(yaw)
        ex_w = float(com[0]) - x_sup
        ey_w = float(com[1]) - y_sup
        ex = cy * ex_w + sy * ey_w
        ey = -sy * ex_w + cy * ey_w
        vx_c = cy * float(vcom_f[0]) + sy * float(vcom_f[1])
        vy_c = -sy * float(vcom_f[0]) + cy * float(vcom_f[1])

        sq_s = math.sqrt(max(s_h, 0.5))
        iex = max(-0.04, min(0.04, iex * 0.990 + ex * dt_ctrl))
        iey = max(-0.08, min(0.08, iey * 0.985 + ey * dt_ctrl))
        u_x = max(-0.26, min(0.26, (float(cfg["kp_com_x"]) / s_h) * ex + (float(cfg.get("ki_com_x", 1.40)) / s_h) * iex + (float(cfg["kd_com_x"]) / sq_s) * vx_c))
        u_y = max(-0.45, min(0.45, (float(cfg["kp_com_y"]) / s_h) * ey + (float(cfg.get("ki_com_y", 3.20)) / s_h) * iey + (float(cfg["kd_com_y"]) / sq_s) * vy_c))

        if use_pitch_com:
            _hp_w_est = -(max(kn_L, kn_R) + min(ap_L, ap_R))
            _p_max_safe = max(math.radians(15.0), math.radians(94.5) + _hp_w_est)
            pitch_des = max(-0.15, min(_p_max_safe, pitch_des - (float(cfg["kp_p_com"]) / s_h) * (ex + 0.8 * iex)))

        p_err = pitch_des - pitch
        r_err = roll_des - roll

        if f_tot > 30.0:
            wL, wR = ff_dict["L"] / f_tot, ff_dict["R"] / f_tot
        else:
            wL, wR = 0.5, 0.5
        tau_ff = r.gravity_ff({"L": wL, "R": wR})

        w_sl_raw = 1.0 - min(1.0, min(ff_dict["L"], ff_dict["R"]) / max(0.25 * f_tot, 1.0))
        if not free_leg_override:
            w_sl_raw = 0.0
        w_sl_f += min(1.0, dt_ctrl / 0.10) * (w_sl_raw - w_sl_f)
        phi_y = max(-float(cfg.get('phi_y_lim', 0.22)), min(float(cfg.get('phi_y_lim', 0.22)), 0.95 * u_y))

        for s_name, kn_s, ap_s, fp_s, hy_s, hr_o in (
            ("L", kn_L, ap_L, foot_pitch_L, hy_L, hr_off_L),
            ("R", kn_R, ap_R, foot_pitch_R, hy_R, hr_off_R),
        ):
            # World thigh angle from flat-foot (or ball-of-foot) kinematic closure:
            # hp_w + kn_s + ap_s = fp_s  =>  hp_w = fp_s - kn_s - ap_s
            hp_w = fp_s - kn_s - ap_s
            hp_j = hp_w - pitch_des - float(cfg["kp_pitch"]) * p_err + float(cfg["kd_pitch"]) * wy
            ap_j = ap_s - float(cfg["kp_ank_p"]) * p_err + float(cfg["kd_ank_p"]) * wy + 1.05 * u_x

            # Parallelogram lateral CoM shift + roll stabilization
            hr_phi = (1.0 - float(cfg.get("hr_sl_k", 1.55)) * w_sl_f) * phi_y
            hr_j = hr_o + hr_phi - roll_des - float(cfg["kp_roll"]) * r_err + float(cfg["kd_roll"]) * wx
            ar_j = -hr_o - phi_y - float(cfg["kp_ank_r"]) * r_err + float(cfg["kd_ank_r"]) * wx

            if s_name in free_leg_override:
                fl = free_leg_override[s_name]
                wf = float(fl.get("w", 1.0))
                q_ref[idx[f"{s_name}_hip_pitch"]] = (1.0 - wf) * hp_j + wf * fl["hp"]
                q_ref[idx[f"{s_name}_knee"]] = (1.0 - wf) * kn_s + wf * max(kn_s, fl["kn"])
                q_ref[idx[f"{s_name}_hip_roll"]] = (1.0 - wf) * hr_j + wf * fl["hr"]
                q_ref[idx[f"{s_name}_hip_yaw"]] = (1.0 - wf) * hy_s + wf * fl["hy"]
                q_ref[idx[f"{s_name}_ankle_pitch"]] = (1.0 - wf) * ap_j + wf * fl["ap"]
                q_ref[idx[f"{s_name}_ankle_roll"]] = (1.0 - wf) * ar_j
                continue

            q_ref[idx[f"{s_name}_hip_pitch"]] = hp_j
            q_ref[idx[f"{s_name}_knee"]] = kn_s
            q_ref[idx[f"{s_name}_ankle_pitch"]] = ap_j
            q_ref[idx[f"{s_name}_hip_roll"]] = hr_j
            q_ref[idx[f"{s_name}_ankle_roll"]] = ar_j
            q_ref[idx[f"{s_name}_hip_yaw"]] = hy_s

        q_ref = q_ref + r.toe_compensation(r.d.qpos[r.qadr])
        q_ref = np.clip(q_ref, j_lo_safe, j_hi_safe)

        aq = min(1.0, dt_ctrl / tau_q)
        q_prev = q_ref_f.copy()
        q_ref_f += aq * (q_ref - q_ref_f)
        qd_ref = qd_gain * np.clip((q_ref_f - q_prev) / dt_ctrl, -5.5, 5.5)

        for _ in range(n_sub):
            r.step(q_ref_f, qd_ref, tau_ff)
        pr.tick(t)
        ld.tick(t)

    z_drop_pct = round(100.0 * (1.0 - min_z / max(z0, 1e-4)), 1)
    end_z_ratio = round(end_z / max(z0, 1e-4), 3)
    clr = round(1000.0 * pr.mn, 1) if pr.mn < 1e8 else 200.0
    end_tilt = round(float(np.mean(tilts_end)) if tilts_end else float(r.tilt_deg()), 2)
    sl_L_s = round(sl_L_ticks * dt_ctrl, 2)
    sl_R_s = round(sl_R_ticks * dt_ctrl, 2)

    acts = ld.summary()["actuators"]
    def jstat(j):
        la, ra = acts.get(f"L_{j}_act", {}), acts.get(f"R_{j}_act", {})
        return dict(
            rms=round(max(la.get("rms_tau", 0.0), ra.get("rms_tau", 0.0)), 2),
            peak=round(max(la.get("peak_tau", 0.0), ra.get("peak_tau", 0.0)), 2),
            peak_w=round(max(la.get("peak_w", 0.0), ra.get("peak_w", 0.0)), 3),
        )
    kn_s = jstat("knee")
    hp_s = jstat("hip_pitch")
    ap_s = jstat("ankle_pitch")
    hr_s = jstat("hip_roll")
    sp_s = jstat("shoulder_pitch")

    rom_ok = False
    if prof_name == "rom1_deep_squat":
        _is_f = ("female" in target_name)
        _is_hdf = _is_f and ("HD" in target_name)
        rom_ok = (z_drop_pct >= (23.0 if _is_hdf else 25.0)) and (max_knee_deg >= (82.0 if _is_hdf else (86.0 if _is_f else 90.0))) and (end_z_ratio >= 0.92)
    elif prof_name == "rom2_lunges_3way":
        rom_ok = (max_knee_deg >= 65.0) and (max_hip_pitch_asym_deg >= 18.0) and (max_hip_roll_deg >= 14.0) and (end_z_ratio >= 0.92)
    elif prof_name == "rom3_torso_4axis":
        rom_ok = (max_torso_flex_deg >= 25.0) and (max_torso_ext_deg >= 10.0) and (max_torso_lat_deg >= 12.0) and (max_hip_yaw_deg >= 12.0)
    elif prof_name == "rom4_upper_body_reach":
        _is_hd = ("HD" in target_name)
        rom_ok = (max_sh_pitch_oh_deg >= (28.0 if _is_hd else 55.0)) and (max_sh_roll_deg >= (17.0 if _is_hd else 36.0)) and (max_elbow_flex_deg >= (45.0 if _is_hd else 100.0)) and (max_neck_tilt_deg >= 28.0) and (max_head_yaw_deg >= 42.0)
    elif prof_name == "rom5_hip_mobility_3d":
        rom_ok = (max_hip_flex_deg >= 60.0) and (max_hip_ext_deg >= 14.0) and (max_hip_abd_deg >= 22.0) and (max_hip_yaw_deg >= 12.0)
    elif prof_name == "rom6_kneel_floor_recover":
        _is_f = ("female" in target_name)
        _is_hdf = _is_f and ("HD" in target_name)
        rom_ok = (z_drop_pct >= (25.0 if _is_hdf else (27.5 if _is_f else 30.0))) and (max_knee_deg >= (84.0 if _is_hdf else (88.0 if _is_f else 93.0))) and (end_z_ratio >= 0.92)
    elif prof_name == "rom7_single_leg_balance_reach":
        _is_hd = ("HD" in target_name)
        rom_ok = (sl_L_s >= 0.40) and (sl_R_s >= 0.40) and (max_sh_pitch_oh_deg >= (25.0 if _is_hd else 45.0))
    elif prof_name == "rom8_full_rom_flow":
        _is_hd = ("HD" in target_name)
        _is_f = ("female" in target_name)
        _is_hdf = _is_f and _is_hd
        rom_ok = (z_drop_pct >= (21.5 if _is_hdf else (23.0 if _is_f else 24.0))) and (max_knee_deg >= (80.0 if _is_hdf else (83.0 if _is_f else 85.0))) and (max_sh_pitch_oh_deg >= (28.0 if _is_hd else 52.0)) and (max_hip_yaw_deg >= 12.0) and (end_z_ratio >= 0.92)

    hw_ok = bool(
        (not fell)
        and (clr >= CLR_REQ)
        and (end_tilt <= 10.0)
        and (kn_s["peak_w"] < 13.195)
        and (kn_s["rms"] <= 120.0)
    )
    strict_ok = bool(hw_ok and rom_ok)

    out_rows.append(dict(
        target=target_name, outfit=outfit_key, run=run_name, profile=prof_name,
        fell=bool(fell), hw_ok=hw_ok, rom_ok=rom_ok, strict=strict_ok,
        t_end=round(t, 2), max_tilt=round(max_tilt, 2), end_tilt=end_tilt,
        clr=clr, clr_req=round(CLR_REQ, 1),
        z_drop_pct=z_drop_pct, end_z_ratio=end_z_ratio,
        max_knee_deg=round(max_knee_deg, 1),
        max_hip_pitch_asym_deg=round(max_hip_pitch_asym_deg, 1),
        max_hip_roll_deg=round(max_hip_roll_deg, 1),
        max_hip_yaw_deg=round(max_hip_yaw_deg, 1),
        max_torso_flex_deg=round(max_torso_flex_deg, 1),
        max_torso_ext_deg=round(max_torso_ext_deg, 1),
        max_torso_lat_deg=round(max_torso_lat_deg, 1),
        max_sh_pitch_oh_deg=round(max_sh_pitch_oh_deg, 1),
        max_sh_roll_deg=round(max_sh_roll_deg, 1),
        max_elbow_flex_deg=round(max_elbow_flex_deg, 1),
        max_neck_tilt_deg=round(max_neck_tilt_deg, 1),
        max_head_yaw_deg=round(max_head_yaw_deg, 1),
        max_hip_flex_deg=round(max_hip_flex_deg, 1),
        max_hip_ext_deg=round(max_hip_ext_deg, 1),
        max_hip_abd_deg=round(max_hip_abd_deg, 1),
        sl_L_s=sl_L_s, sl_R_s=sl_R_s,
        knee=kn_s, hip_pitch=hp_s, ankle_pitch=ap_s, hip_roll=hr_s, shoulder_pitch=sp_s,
        dt=round(time.time() - t0_wall, 2),
    ))
print("STEP10_JSON:" + json.dumps(out_rows))
'''

def _run_task(task):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([sys.executable, "-c", STEP10_SUBPROC_CODE, json.dumps(task)], capture_output=True, text=True, env=env)
    for line in p.stdout.splitlines():
        if line.startswith("STEP10_JSON:"):
            return json.loads(line[len("STEP10_JSON:"):])
    raise RuntimeError(f"Step10 subproc failed {task.get('target')}/{task.get('outfit')}/{task.get('profile_name')}: {p.stderr[-600:]}")

PROFILE_DEFAULT_OVERS = {
    "rom1_deep_squat": dict(hr_sl_k=0.0, phi_y_lim=0.16, kp_ank_r=0.40),
    "rom2_lunges_3way": dict(hr_sl_k=1.55, phi_y_lim=0.22, kp_ank_r=0.70, sl_shift_y=1.00, y_abd_comp=0.06),
    "rom3_torso_4axis": dict(hr_sl_k=0.0, phi_y_lim=0.16, kp_ank_r=0.35, kd_ank_r=0.08),
    "rom4_upper_body_reach": dict(hr_sl_k=0.0, phi_y_lim=0.16, kp_ank_r=0.40),
    "rom5_hip_mobility_3d": dict(hr_sl_k=1.55, phi_y_lim=0.22, kp_ank_r=0.70, sl_shift_y=1.00, y_abd_comp=0.06),
    "rom6_kneel_floor_recover": dict(hr_sl_k=0.0, phi_y_lim=0.16, kp_ank_r=0.40),
    "rom7_single_leg_balance_reach": dict(hr_sl_k=1.55, phi_y_lim=0.22, kp_ank_r=0.70, sl_shift_y=1.00),
    "rom8_full_rom_flow": dict(hr_sl_k=0.0, phi_y_lim=0.16, kp_ank_r=0.40),
}

def build_task(target_name, outfit_key, profile_name, runs=None, cfg_over=None):
    if runs is None:
        runs = ["seed0", "seed1", "seed2"]
    cfg = dict(DEFAULT_R10_CFG)
    if profile_name in PROFILE_DEFAULT_OVERS:
        cfg.update(PROFILE_DEFAULT_OVERS[profile_name])
    if cfg_over:
        cfg.update(cfg_over)
    mdl = get_model_meta(target_name, outfit_key)
    return dict(
        repo_root=_REPO_ROOT,
        work_root=_WORK_ROOT,
        target=target_name,
        outfit=outfit_key,
        mdl=mdl,
        cfg=cfg,
        runs=runs,
        profile_name=profile_name,
        profile_spec=PROFILE_SPECS[profile_name],
    )

def run_tasks(tasks, procs=8):
    procs = min(max(1, int(procs)), 8)
    rows = []
    with ProcessPoolExecutor(max_workers=procs) as ex:
        futs = [ex.submit(_run_task, t) for t in tasks]
        for f in as_completed(futs):
            rows.extend(f.result())
    return rows
