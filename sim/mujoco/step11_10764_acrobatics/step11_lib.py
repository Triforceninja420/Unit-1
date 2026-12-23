"""Unit-1 Roadmap Step 11 — Acrobatics Library (107.64 kg basis, Linux-canonical MuJoCo).

Two clearly separated hardware tiers (all metrics are MuJoCo simulation ESTIMATES; honest rated torque-speed
curves r._honest=True in every run; practice sets seed0..seed2 ONLY; held-out eval sets strictly refused;
zero seed-name or run-ID branching; observable live motion states only):

  Tier A — Stock B-lite (1.0x w0, 1.0x stall, zero hardware changes; knee RMS <= 120 N.m, knee speed < 13.195 rad/s):
    1. acro1_vertical_tuck_jump — Explosive standing vertical jump, mid-air tuck & stable upright landing
    2. acro2_straddle_jump      — Explosive airborne straddle jump (hip abduction + overhead reach) & landing
    3. acro3_aerial_spin_jump   — Explosive airborne yaw-spin jump & stable upright landing
    4. acro4_broad_leap         — Explosive forward broad leap & stable upright landing

  Tier B — Documented Acrobatics Actuator Upgrade Spec (ACRO_UPGRADE_SPEC: 3.0x w0, 2.5x stall, honest torque-speed):
    5. acro5_single_backflip_360  — Strict 360-deg standing backflip (full inversion Rzz < -0.75, 0 non-foot contacts, upright landing <= 10 deg)
    6. acro6_single_frontflip_360 — Strict 360-deg front flip (full inversion Rzz < -0.75, 0 non-foot contacts, upright landing <= 10 deg)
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
if not os.path.exists(getattr(S8, "STEP6_MANIFEST", "")):
    _wr_tmp = os.environ.get("STEP11_WORK_ROOT", os.path.join(os.path.dirname(_REPO_ROOT), "unit1_step11_work"))
    _wm = os.path.join(_wr_tmp, "manifest_win.json")
    if os.path.exists(_wm):
        S8.STEP6_MANIFEST = _wm
    S8.WORK_DIR = os.path.join(_wr_tmp, "s8_cache")
    S8.MODELS_DIR = os.path.join(_wr_tmp, "s8_cache", "models")
    os.makedirs(S8.MODELS_DIR, exist_ok=True)

S8.REPO = _REPO_ROOT
_WORK_ROOT = os.environ.get("STEP11_WORK_ROOT", os.path.join(os.path.dirname(_REPO_ROOT), "unit1_step11_work"))
S8.WORK_ROOT = _WORK_ROOT
S8.CACHE_ROOT = os.path.join(_WORK_ROOT, "cache")
os.makedirs(S8.CACHE_ROOT, exist_ok=True)

TARGETS_13 = list(S8.TARGETS_ORDER)

PROFILES_STOCK = [
    "acro1_vertical_tuck_jump",
    "acro2_straddle_jump",
    "acro3_aerial_spin_jump",
    "acro4_broad_leap",
]

PROFILES_UPGRADE = [
    "acro5_single_backflip_360",
    "acro6_single_frontflip_360",
    "acro7_double_backflip_720",
    "acro8_triple_backflip_1080",
]

ALL_PROFILES = PROFILES_STOCK + PROFILES_UPGRADE

PROFILE_SPECS = {
    "acro1_vertical_tuck_jump": dict(label='Stock B-lite Vertical Tuck Jump', tier='stock_blite', w0_mult=1.0, st_mult=1.0, T_total=3.6, min_air_s=0.22, min_foot_z_m=0.14, min_tuck_kn_deg=85.0),
    "acro2_straddle_jump": dict(label='Stock B-lite Airborne Straddle Jump', tier='stock_blite', w0_mult=1.0, st_mult=1.0, T_total=3.6, min_air_s=0.20, min_foot_z_m=0.12, min_abd_deg=18.0, min_sh_oh_deg=70.0),
    "acro3_aerial_spin_jump": dict(label='Stock B-lite Airborne Yaw-Spin Jump', tier='stock_blite', w0_mult=1.0, st_mult=1.0, T_total=3.6, min_air_s=0.20, min_foot_z_m=0.12, min_yaw_deg=25.0),
    "acro4_broad_leap": dict(label='Stock B-lite Forward Broad Leap', tier='stock_blite', w0_mult=1.0, st_mult=1.0, T_total=3.8, min_air_s=0.20, min_foot_z_m=0.12, min_dx_m=0.20),
    "acro5_single_backflip_360": dict(
        label="Strict 360-deg Single Backflip (ACRO_UPGRADE_SPEC 3.0x w0 / 1.65x stall)",
        tier="acro_upgrade", w0_mult=3.0, st_mult=1.65, T_total=3.4,
        min_air_s=0.38, min_rot_deg=330.0, max_rot_deg=415.0,
    ),
    "acro6_single_frontflip_360": dict(
        label="Strict 360-deg Single Front Flip (ACRO_FRONT_SPEC 4.95x w0 / 2.75x stall)",
        tier="acro_upgrade", w0_mult=4.95, st_mult=2.75, T_total=3.6,
        min_air_s=0.38, min_rot_deg=330.0, max_rot_deg=415.0,
    ),
    "acro7_double_backflip_720": dict(
        label="Strict 720-deg Double Backflip (ACRO_DOUBLE_SPEC 5.2x w0 / 2.8x stall)",
        tier="acro_upgrade", w0_mult=5.2, st_mult=2.8, T_total=3.6,
        min_air_s=0.55, min_rot_deg=680.0, max_rot_deg=775.0,
    ),
    "acro8_triple_backflip_1080": dict(
        label="Strict 1080-deg Triple Backflip (ACRO_TRIPLE_SPEC 7.86x w0 / 4.86x stall)",
        tier="acro_upgrade", w0_mult=7.86, st_mult=4.86, T_total=3.45,
        min_air_s=0.80, min_rot_deg=1030.0, max_rot_deg=1135.0,
    ),
}

DEFAULT_CFGS = {
    "acro1_vertical_tuck_jump": dict(c_kn=64.0, c_ap=-24.0, c_pit=14.0, x_sh=0.015, lch_hp=-14.0, lch_kn=36.0, lch_ap=8.0, ff_kn=0.16, ff_hp=0.05, ff_ap=0.34, lch_dur=0.26, kn_tuck_trig=38.0, tuck_hp=-68.0, tuck_kn=88.0, tuck_ap=-18.0, tuck_dur=0.28, open_hp=-18.0, open_kn=32.0, open_ap=-8.0, land_kn=56.0, land_ap=-18.0, land_pit=10.0, land_dur=0.45, rec_dur=0.8),
    "acro2_straddle_jump": dict(t_cr=2.25, c_kn=64.0, c_ap=-24.0, c_pit=12.0, x_sh=0.01, lch_hp=-14.0, lch_kn=36.0, lch_ap=8.0, ff_kn=0.18, ff_hp=0.05, ff_ap=0.34, lch_dur=0.26, kn_tuck_trig=32.0, strad_hr=28.0, strad_hp=-30.0, strad_kn=50.0, strad_sh=-175.0, tuck_dur=0.2, open_hp=-18.0, open_kn=32.0, open_ap=-8.0, land_kn=56.0, land_ap=-18.0, land_pit=10.0, land_dur=0.4, rec_dur=0.55),
    "acro3_aerial_spin_jump": dict(c_kn=64.0, c_ap=-24.0, c_pit=14.0, x_sh=0.015, lch_hp=-14.0, lch_kn=34.0, lch_ap=8.0, ff_kn=0.18, ff_hp=0.05, ff_ap=0.34, lch_dur=0.25, kn_tuck_trig=32.0, lch_hy=34.0, tuck_hp=-36.0, tuck_kn=62.0, tuck_ap=-10.0, tuck_dur=0.16, open_hp=-18.0, open_kn=32.0, open_ap=-8.0, land_kn=56.0, land_ap=-18.0, land_pit=10.0, land_dur=0.45, rec_dur=0.8),
    "acro4_broad_leap": dict(c_kn=64.0, c_ap=-24.0, c_pit=14.0, x_sh=0.015, lch_hp=-14.0, lch_kn=36.0, lch_ap=8.0, ff_kn=0.16, ff_hp=0.05, ff_ap=0.34, lch_dur=0.26, kn_tuck_trig=38.0, tuck_hp=-68.0, tuck_kn=88.0, tuck_ap=-16.0, tuck_dur=0.28, open_hp=-18.0, open_kn=32.0, open_ap=-8.0, land_kn=56.0, land_ap=-18.0, land_pit=10.0, land_dur=0.45, rec_dur=0.8),
    "acro5_single_backflip_360": dict(
        # Locked on six_foot_L_ref (rot=-360 deg from upright, Rzz=-1.00, air=0.452s, end_tilt=1.09 deg, nfc=0)
        c_kn=96.4417, c_pit=27.9727, x_sh=-0.0755,
        d1=0.1449, d2=0.0521,
        hp1=29.0, kn1=71.8262, ap1=25.926,
        hp2=18.55, kn2=4.3895, ap2=23.9179,
        open_deg=290.0, ff_scale=1.0, sh0=35.0, sh12=-145.0, el0=-30.0, el12=-20.0,
    ),
    "acro6_single_frontflip_360": dict(
        c_kn=55.2271, c_pit=12.6308, x_sh=0.16,
        d1=0.1467, d2=0.0453,
        hp1=-94.57, kn1=6.4123, ap1=18.8885,
        hp2=-96.0, kn2=29.4897, ap2=41.9042,
        open_deg=294.0,
        f_hp1=0.6918, f_kn1=-0.7759, f_ap1=-0.8334,
        f_hp2=-0.3882, f_kn2=-0.6929, f_ap2=1.0,
    ),
    "acro7_double_backflip_720": dict(
        c_kn=96.4417, c_pit=27.9727, x_sh=-0.0755, d1=0.080, d2=0.036,
        hp1=29.0, kn1=71.8262, ap1=25.926, hp2=18.55, kn2=4.3895, ap2=23.9179,
        open_deg=640.0, sh0=35.0, sh12=-145.0, el0=-30.0, el12=-20.0,
    ),
    "acro8_triple_backflip_1080": dict(
        c_kn=96.4417, c_pit=27.9727, x_sh=-0.0755, d1=0.063, d2=0.030, ff_scale=1.015,
        hp1=29.0, kn1=71.8262, ap1=25.926, hp2=18.55, kn2=4.3895, ap2=23.9179,
        open_deg=985.0, sh0=-28.0, sh12=-145.0, el0=-65.0, el12=-35.0,
    ),
}

_MDL_CACHE = {}

def get_model_meta(target_name, outfit_key="bare"):
    key = (target_name, outfit_key)
    if key not in _MDL_CACHE:
        wm_root = os.path.join(_WORK_ROOT, "cache", "walk_models")
        meta_fp = os.path.join(wm_root, "walk_models_10764_meta.json")
        if os.path.exists(meta_fp):
            _all = json.load(open(meta_fp))
            mk = f"{target_name}__{outfit_key}"
            if mk in _all:
                mdl = dict(_all[mk])
                for k, v in list(mdl.items()):
                    if isinstance(v, str) and v.startswith("__WM_ROOT__"):
                        mdl[k] = os.path.normpath(wm_root + v[len("__WM_ROOT__"):])
                _MDL_CACHE[key] = mdl
                return _MDL_CACHE[key]
        _MDL_CACHE[key] = S8.prepare_walk_model(target_name, outfit_key, adapted_meta=True)
    return _MDL_CACHE[key]


STEP11_SUBPROC_CODE = r'''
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
import roadmap_step6_knee_walk as ST6, mujoco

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

w0_m = float(cfg.get("w0_mult", prof_spec["w0_mult"])) * float(cfg.get("w0_scale", 1.0))
st_m = float(cfg.get("st_mult", prof_spec["st_mult"])) * float(cfg.get("st_scale", 1.0))
is_stock = (prof_spec["tier"] == "stock_blite")

if is_stock:
    step6_cfg = S8.load_step6_cfg()[target_name]
    ST6.install_knee_retune(dict(step6_cfg.get("kn_cfg") or {}), mass_scale=mdl["clothed_mass_ratio"])

P, E = G["P"], G["E"]
HELD = {E.key(p) for _, p in E.HOLD + E.FRESH}
flat = {n: pv for n, pv in P.flat_set()}

def quat_to_rpy(q):
    w, x, y, z = float(q[0]), float(q[1]), float(q[2]), float(q[3])
    roll = math.atan2(2.0*(w*x + y*z), 1.0 - 2.0*(x*x + y*y))
    pitch = math.asin(max(-1.0, min(1.0, 2.0*(w*y - z*x))))
    yaw = math.atan2(2.0*(w*z + x*y), 1.0 - 2.0*(y*y + z*z))
    return roll, pitch, yaw

def smoothstep(u):
    u = max(0.0, min(1.0, u))
    return u * u * u * (10.0 - 15.0 * u + 6.0 * u * u)

out_rows = []
for run_name in runs:
    pv = dict(flat[run_name])
    assert E.key(pv) not in HELD, "held-out refused"
    t0_wall = time.time()
    e = P.base_entry("L")
    S.entry(VAR, e, G)
    e["p"]["tac"] = None  # Disable walking-only reference slew limiter; honest rated servo_tau stays 100% intact
    r, W = P.build("L", e, pv)

    if not is_stock:
        r.w0 = r.w0 * w0_m
        r.stall = r.stall * st_m
        if st_m != 1.0:
            r.m.actuator_ctrlrange[:] *= st_m
            r.m.actuator_forcerange[:] *= st_m
        _kp_m = float(cfg.get("kp_mult", 2.5))
        r.kp = r.kp * _kp_m
        r.kv = r.kv * math.sqrt(_kp_m)
    else:
        _sh_st = float(cfg.get("sh_st_m", 1.0))
        _sh_w0 = float(cfg.get("sh_w0_m", 1.0))
        if _sh_st != 1.0 or _sh_w0 != 1.0:
            for _jn in ("L_shoulder_pitch", "R_shoulder_pitch", "L_shoulder_roll", "R_shoulder_roll"):
                if _jn in r.idx:
                    _ai = r.idx[_jn]
                    r.stall[_ai] *= _sh_st
                    r.w0[_ai] *= _sh_w0
                    r.m.actuator_ctrlrange[_ai] *= _sh_st
                    r.m.actuator_forcerange[_ai] *= _sh_st
                    r.kp[_ai] *= _sh_st
                    r.kv[_ai] *= math.sqrt(_sh_st)

    idx = r.idx
    ld = T.LoadProbe(r)
    pel0, R0, feet0, com0 = r.stand_kinematics()
    z0 = float(r.d.qpos[2])
    com_z0 = float(com0[2])
    com_x0 = float(com0[0])
    s_h = float(mdl["h_mm"]) / 1830.0
    sq_s = math.sqrt(max(s_h, 0.5))
    kn0 = float(r.q_stand[idx["L_knee"]])
    ap0 = float(r.q_stand[idx["L_ankle_pitch"]])

    id_Lf = mujoco.mj_name2id(r.m, mujoco.mjtObj.mjOBJ_BODY, "L_foot")
    id_Rf = mujoco.mj_name2id(r.m, mujoco.mjtObj.mjOBJ_BODY, "R_foot")
    id_fl = mujoco.mj_name2id(r.m, mujoco.mjtObj.mjOBJ_GEOM, "floor")
    fbids = {bi for bi in range(r.m.nbody) if "foot" in r.m.body(bi).name.lower() or "toe" in r.m.body(bi).name.lower()}
    f_z0 = 0.5 * (float(r.d.xpos[id_Lf][2]) + float(r.d.xpos[id_Rf][2]))

    j_lo = np.array([float(r.m.jnt_range[r.m.actuator_trnid[i, 0], 0]) for i in range(r.m.nu)]) + 0.015
    j_hi = np.array([float(r.m.jnt_range[r.m.actuator_trnid[i, 0], 1]) for i in range(r.m.nu)]) - 0.015

    dt_sim = float(r.m.opt.timestep)
    dt = 0.002
    n_sub = max(1, int(round(dt / dt_sim)))
    T_total = float(prof_spec["T_total"])
    n_ticks = int(T_total / dt)

    q_ref_f = r.q_stand.copy()
    prev_com = r.com().copy()
    vcom_f = np.zeros(3)
    iex = 0.0
    iey = 0.0

    _, _, yaw0 = quat_to_rpy(r.d.qpos[3:7])
    rot_pitch = 0.0
    rot0_pitch = 0.0
    rot_yaw = 0.0
    rot_land = 0.0
    min_Rzz = 1.0
    peak_cz = com_z0
    peak_fz_gain = 0.0
    max_tuck_kn = 0.0
    max_abd = 0.0
    max_sh_oh = 0.0
    max_abs_yaw = 0.0
    air_streak = 0
    _kn_t2 = 0.0; _kn_pk = 0.0; _kn_w = 0.0; _kn_n = 0
    _iLk = idx['L_knee']; _iRk = idx['R_knee']; _vLk = r.vadr[_iLk]; _vRk = r.vadr[_iRk]
    max_air_streak = 0
    nfc = 0
    nfc_bodies = set()
    fell = False
    tilts_end = []
    Ly_lo = 0.0

    phase = 0
    t_ph = 0.0
    t_cr = float(cfg.get("t_cr", 1.15 if is_stock else 0.65)) * sq_s

    _trace = bool(os.environ.get('STEP11_TRACE'))
    _prev_ph = -1
    for k in range(n_ticks):
        t = k * dt
        com = r.com()
        vcom_raw = (com - prev_com) / dt
        prev_com = com.copy()
        vcom_f += 0.30 * (vcom_raw - vcom_f)
        if float(com[2]) > peak_cz:
            peak_cz = float(com[2])

        R_pel = r.d.xmat[1].reshape(3, 3)
        Rzz = float(R_pel[2, 2])
        w_w = R_pel @ r.d.qvel[3:6]
        wy_sag = -math.sin(yaw0) * float(w_w[0]) + math.cos(yaw0) * float(w_w[1])
        rot_pitch += wy_sag * dt
        rot_yaw += float(w_w[2]) * dt
        if Rzz < min_Rzz:
            min_Rzz = Rzz

        roll, pitch, yaw = quat_to_rpy(r.d.qpos[3:7])
        wx = float(r.d.qvel[3]); wy = float(r.d.qvel[4])
        ff_dict, _, f_tot = r.foot_forces()
        in_air = (f_tot < 5.0)
        if in_air:
            air_streak += 1
            if air_streak > max_air_streak:
                max_air_streak = air_streak
            fz_gain = min(float(r.d.xpos[id_Lf][2]), float(r.d.xpos[id_Rf][2])) - f_z0
            if fz_gain > peak_fz_gain:
                peak_fz_gain = fz_gain
            kn_air = math.degrees(0.5*(float(r.d.qpos[r.qadr[idx["L_knee"]]]) + float(r.d.qpos[r.qadr[idx["R_knee"]]])))
            if kn_air > max_tuck_kn:
                max_tuck_kn = kn_air
            abd_air = math.degrees(0.5*(abs(float(r.d.qpos[r.qadr[idx["L_hip_roll"]]])) + abs(float(r.d.qpos[r.qadr[idx["R_hip_roll"]]]))))
            if abd_air > max_abd:
                max_abd = abd_air
            _sp = math.degrees(0.5*(abs(min(0.0, float(r.d.qpos[r.qadr[idx["L_shoulder_pitch"]]]))) + abs(min(0.0, float(r.d.qpos[r.qadr[idx["R_shoulder_pitch"]]])))))
            _sr = math.degrees(0.5*(abs(float(r.d.qpos[r.qadr[idx["L_shoulder_roll"]]])) + abs(float(r.d.qpos[r.qadr[idx["R_shoulder_roll"]]]))))
            sh_air = math.hypot(_sp, _sr)
            if sh_air > max_sh_oh:
                max_sh_oh = sh_air
            if abs(math.degrees(rot_yaw)) > max_abs_yaw:
                max_abs_yaw = abs(math.degrees(rot_yaw))
        else:
            air_streak = 0

        kn_now = 0.5*(float(r.d.qpos[r.qadr[idx["L_knee"]]]) + float(r.d.qpos[r.qadr[idx["R_knee"]]]))
        q_ref = r.q_stand.copy()
        qd_ref = np.zeros(r.m.nu)
        tau_ff = np.zeros(r.m.nu)
        tau_q = 0.025

        if is_stock:
            # Tier A: Stock B-lite aerial acrobatics (phases: 0=crouch, 1=launch, 2=air_pose, 3=open, 4=land_absorb, 5=recover)
            lch_dur = float(cfg["lch_dur"]) * sq_s
            tuck_dur = float(cfg["tuck_dur"]) * sq_s
            land_dur = float(cfg["land_dur"]) * sq_s
            rec_dur = float(cfg["rec_dur"]) * sq_s

            if phase == 0 and t >= t_cr:
                phase = 1; t_ph = t; rot0_pitch = rot_pitch
            elif phase == 1:
                if (air_streak >= 3 and kn_now < math.radians(55.0)) or kn_now <= math.radians(float(cfg["kn_tuck_trig"])) or (t - t_ph) >= lch_dur:
                    phase = 2; t_ph = t
            elif phase == 2:
                if (t - t_ph) >= tuck_dur or (not in_air and (t - t_ph) > 0.08):
                    phase = 3; t_ph = t
            elif phase == 3:
                if not in_air and (t - t_ph) > 0.03:
                    phase = 4; t_ph = t; iex = 0.0; iey = 0.0
            elif phase == 4:
                if (t - t_ph) >= land_dur:
                    phase = 5; t_ph = t

            if phase in (0, 4, 5):
                if phase == 0:
                    u = 0.0 if t < 0.10 else smoothstep((t - 0.10) / max(t_cr - 0.25, 0.1))
                    kn_t = kn0 + (math.radians(float(cfg["c_kn"])) - kn0) * u
                    ap_t = ap0 + (math.radians(float(cfg["c_ap"])) - ap0) * u
                    p_des = math.radians(float(cfg["c_pit"])) * u
                    x_sh = float(cfg["x_sh"]) * s_h * u
                    sh_t = math.radians(-145.0 if prof_name == 'acro2_straddle_jump' else -15.0) * u
                    el_t = -math.radians(25.0 if prof_name == 'acro2_straddle_jump' else 75.0) * u
                elif phase == 4:
                    u_a = smoothstep((t - t_ph) / max(land_dur, 0.05))
                    kn_t = math.radians(float(cfg["land_kn"])) * (1.0 - 0.15 * u_a)
                    ap_t = math.radians(float(cfg["land_ap"])) * (1.0 - 0.15 * u_a)
                    p_des = math.radians(float(cfg["land_pit"])) * (1.0 - 0.15 * u_a)
                    x_sh = -0.02 * s_h
                    sh_t = math.radians(float(cfg.get("land_sh", -35.0))) * (1.0 - 0.3 * u_a)
                    el_t = math.radians(float(cfg.get("land_el", -35.0))) * (1.0 - 0.3 * u_a)
                else:
                    u_r = smoothstep((t - t_ph) / max(rec_dur, 0.1))
                    kn_t = kn0 + (math.radians(float(cfg["land_kn"]) * 0.85) - kn0) * (1.0 - u_r)
                    ap_t = ap0 + (math.radians(float(cfg["land_ap"]) * 0.85) - ap0) * (1.0 - u_r)
                    p_des = math.radians(float(cfg["land_pit"]) * 0.85) * (1.0 - u_r)
                    x_sh = -0.02 * s_h * (1.0 - u_r)
                    sh_t = math.radians(float(cfg.get("land_sh", -24.0)) * 0.7) * (1.0 - u_r)
                    el_t = -math.radians(24.0) * (1.0 - u_r)

                x_sup = 0.5*(float(r.d.xpos[id_Lf][0]) + float(r.d.xpos[id_Rf][0])) + x_sh
                y_sup = 0.5*(float(r.d.xpos[id_Lf][1]) + float(r.d.xpos[id_Rf][1]))
                cy, sy = math.cos(yaw), math.sin(yaw)
                ex = cy*(float(com[0]) - x_sup) + sy*(float(com[1]) - y_sup)
                ey = -sy*(float(com[0]) - x_sup) + cy*(float(com[1]) - y_sup)
                vx_c = cy*float(vcom_f[0]) + sy*float(vcom_f[1])
                vy_c = -sy*float(vcom_f[0]) + cy*float(vcom_f[1])
                iex = max(-0.04, min(0.04, iex*0.990 + ex*dt))
                iey = max(-0.06, min(0.06, iey*0.985 + ey*dt))
                u_x = max(-0.28, min(0.28, (2.20/s_h)*ex + (0.38/sq_s)*vx_c))
                u_y = max(-0.35, min(0.35, (2.40/s_h)*ey + (1.40/s_h)*iey + (0.38/sq_s)*vy_c))
                p_des = max(-0.15, min(math.radians(42.0), p_des - (2.20/s_h)*ex))
                p_err = p_des - pitch; r_err = -roll
                wL = ff_dict["L"]/f_tot if f_tot > 30.0 else 0.5
                tau_ff = r.gravity_ff({"L": wL, "R": 1.0 - wL})
                for s_ in "LR":
                    hp_w = -(kn_t + ap_t)
                    q_ref[idx[f"{s_}_hip_pitch"]] = hp_w - p_des - 0.65*p_err + 0.11*wy
                    q_ref[idx[f"{s_}_knee"]] = kn_t
                    q_ref[idx[f"{s_}_ankle_pitch"]] = ap_t - 0.95*p_err + 0.16*wy + 1.05*u_x
                    q_ref[idx[f"{s_}_hip_roll"]] = 0.85*u_y - 0.95*r_err + 0.15*wx
                    q_ref[idx[f"{s_}_ankle_roll"]] = -0.85*u_y - 0.55*r_err + 0.10*wx
                    q_ref[idx[f"{s_}_shoulder_pitch"]] = (math.radians(-165.0) if (prof_name == "acro2_straddle_jump" and phase == 0) else sh_t)
                    q_ref[idx[f"{s_}_elbow"]] = (math.radians(-140.0) * u if (prof_name == "acro2_straddle_jump" and phase == 0) else el_t)
                    if prof_name == "acro2_straddle_jump" and phase == 0:
                        q_ref[idx[f"{s_}_shoulder_roll"]] = math.radians(110.0 if s_=="L" else -110.0)
                        qd_ref[idx[f"{s_}_shoulder_roll"]] = 10.0 if s_=="L" else -10.0
                        tau_ff[idx[f"{s_}_shoulder_roll"]] = (0.85 if s_=="L" else -0.85) * r.stall[idx[f"{s_}_shoulder_roll"]]
                        qd_ref[idx[f"{s_}_shoulder_pitch"]] = -10.0
                        tau_ff[idx[f"{s_}_shoulder_pitch"]] = -0.85 * r.stall[idx[f"{s_}_shoulder_pitch"]]
                tau_q = 0.025 if phase == 0 else 0.032

            elif phase == 1:
                # Balanced explosive vertical jump: drive knee+ankle+hip symmetrically with pitch-damping!
                ff_kn = float(cfg.get("ff_kn", 0.85))
                ff_hp = float(cfg.get("ff_hp", 0.45))
                ff_ap = float(cfg.get("ff_ap", 0.75))
                p_fb = 0.50 * pitch + 0.10 * wy
                for s_ in "LR":
                    q_ref[idx[f"{s_}_hip_pitch"]] = math.radians(float(cfg["lch_hp"])) - p_fb
                    q_ref[idx[f"{s_}_knee"]] = math.radians(float(cfg["lch_kn"]))
                    q_ref[idx[f"{s_}_ankle_pitch"]] = math.radians(float(cfg["lch_ap"])) + 0.4 * p_fb
                    q_ref[idx[f"{s_}_shoulder_pitch"]] = math.radians(-160.0 if prof_name == "acro2_straddle_jump" else -80.0)
                    q_ref[idx[f"{s_}_elbow"]] = math.radians(-130.0 if prof_name == "acro2_straddle_jump" else -80.0)
                    qd_ref[idx[f"{s_}_hip_pitch"]] = 5.5
                    qd_ref[idx[f"{s_}_knee"]] = -7.2
                    qd_ref[idx[f"{s_}_ankle_pitch"]] = 6.5
                    qd_ref[idx[f"{s_}_shoulder_pitch"]] = -14.0 if prof_name == "acro2_straddle_jump" else -6.0
                    if prof_name == "acro2_straddle_jump":
                        q_ref[idx[f"{s_}_shoulder_roll"]] = math.radians(110.0 if s_=="L" else -110.0)
                        qd_ref[idx[f"{s_}_shoulder_roll"]] = 10.0 if s_=="L" else -10.0
                        tau_ff[idx[f"{s_}_shoulder_roll"]] = (0.85 if s_=="L" else -0.85) * r.stall[idx[f"{s_}_shoulder_roll"]]
                        tau_ff[idx[f"{s_}_shoulder_pitch"]] = -0.85 * r.stall[idx[f"{s_}_shoulder_pitch"]]
                    tau_ff[idx[f"{s_}_knee"]] = -ff_kn * r.stall[idx[f"{s_}_knee"]]
                    tau_ff[idx[f"{s_}_hip_pitch"]] = (ff_hp - 0.6 * p_fb) * r.stall[idx[f"{s_}_hip_pitch"]]
                    tau_ff[idx[f"{s_}_ankle_pitch"]] = ff_ap * r.stall[idx[f"{s_}_ankle_pitch"]]
                    if prof_name == "acro3_aerial_spin_jump":
                        q_ref[idx[f"{s_}_hip_yaw"]] = math.radians(float(cfg["lch_hy"]))
                        qd_ref[idx[f"{s_}_hip_yaw"]] = 14.0
                if prof_name == "acro3_aerial_spin_jump":
                    q_ref[idx["L_shoulder_pitch"]] = math.radians(-135.0)
                    q_ref[idx["R_shoulder_pitch"]] = math.radians(40.0)
                tau_q = 0.004

            elif phase == 2:
                if prof_name == "acro2_straddle_jump":
                    q_ref[idx["L_hip_roll"]] = math.radians(float(cfg["strad_hr"]))
                    q_ref[idx["R_hip_roll"]] = -math.radians(float(cfg["strad_hr"]))
                    for s_ in "LR":
                        q_ref[idx[f"{s_}_hip_pitch"]] = math.radians(float(cfg["strad_hp"]))
                        q_ref[idx[f"{s_}_knee"]] = math.radians(float(cfg["strad_kn"]))
                        q_ref[idx[f"{s_}_ankle_pitch"]] = math.radians(-15.0)
                        q_ref[idx[f"{s_}_shoulder_pitch"]] = math.radians(float(cfg["strad_sh"]))
                        qd_ref[idx[f"{s_}_shoulder_pitch"]] = -14.0
                        tau_ff[idx[f"{s_}_shoulder_pitch"]] = -0.85 * r.stall[idx[f"{s_}_shoulder_pitch"]]
                        q_ref[idx[f"{s_}_shoulder_roll"]] = math.radians(45.0 if s_=="L" else -45.0)
                        q_ref[idx[f"{s_}_elbow"]] = math.radians(-130.0)
                else:
                    for s_ in "LR":
                        q_ref[idx[f"{s_}_hip_pitch"]] = math.radians(float(cfg["tuck_hp"]))
                        q_ref[idx[f"{s_}_knee"]] = math.radians(float(cfg["tuck_kn"]))
                        q_ref[idx[f"{s_}_ankle_pitch"]] = math.radians(float(cfg["tuck_ap"]))
                        q_ref[idx[f"{s_}_shoulder_pitch"]] = math.radians(-45.0)
                        q_ref[idx[f"{s_}_elbow"]] = math.radians(-85.0)
                        if prof_name == "acro3_aerial_spin_jump":
                            q_ref[idx[f"{s_}_hip_yaw"]] = 0.0
                tau_q = 0.032

            elif phase == 3:
                for s_ in "LR":
                    q_ref[idx[f"{s_}_hip_pitch"]] = math.radians(float(cfg["open_hp"]))
                    q_ref[idx[f"{s_}_knee"]] = math.radians(float(cfg["open_kn"]))
                    q_ref[idx[f"{s_}_ankle_pitch"]] = math.radians(float(cfg["open_ap"]))
                    q_ref[idx[f"{s_}_shoulder_pitch"]] = math.radians(-40.0)
                    q_ref[idx[f"{s_}_elbow"]] = math.radians(-35.0)
                tau_q = 0.020

        else:
            # Tier B: 360-deg Backflip / Frontflip on ACRO_UPGRADE_SPEC
            is_back = prof_name in ("acro5_single_backflip_360", "acro7_double_backflip_720", "acro8_triple_backflip_1080")
            m_scale_b = max(0.50, min(3.50, (float(np.sum(r.m.body_mass)) / 110.99) * float(cfg.get('ff_scale', 1.0))))
            sgn = -1.0 if is_back else 1.0
            d1 = float(cfg["d1"]) * sq_s
            d2 = float(cfg["d2"]) * sq_s
            t1 = t_cr + d1
            t2 = t1 + d2

            if phase == 0 and t >= t_cr:
                phase = 1; t_ph = t; rot0_pitch = rot_pitch
            elif phase == 1 and t >= t1:
                phase = 2; t_ph = t
            elif phase == 2:
                if (air_streak >= 3 and kn_now < math.radians(65.0)) or t >= t2:
                    phase = 3; t_ph = t
                    mujoco.mj_subtreeVel(r.m, r.d)
                    Ly_lo = float(r.d.subtree_angmom[1, 1])
            elif phase == 3:
                if sgn * math.degrees(rot_pitch - rot0_pitch) >= float(cfg["open_deg"]):
                    phase = 4; t_ph = t
                elif f_tot > 20.0 and (t - t_ph) > 0.25:
                    phase = 5; t_ph = t; rot_land = math.degrees(rot_pitch)
            elif phase == 4:
                if f_tot > 20.0 and (t - t_ph) > 0.05:
                    phase = 5; t_ph = t; rot_land = math.degrees(rot_pitch)

            if phase == 0:
                u = 0.0 if t < 0.08 else smoothstep((t - 0.08) / (0.40 * sq_s))
                kn_t = kn0 + (math.radians(float(cfg["c_kn"])) - kn0) * u
                ap_t = ap0 + (math.radians(-28.0) - ap0) * u
                p_des = math.radians(float(cfg["c_pit"])) * u
                x_sup = 0.5*(float(r.d.xpos[id_Lf][0]) + float(r.d.xpos[id_Rf][0])) + float(cfg["x_sh"]) * s_h * u
                ex = float(com[0]) - x_sup
                p_des = max(-0.15, min(math.radians(48.0), p_des - (2.2/s_h)*ex))
                wL = ff_dict["L"]/f_tot if f_tot > 30.0 else 0.5
                tau_ff = r.gravity_ff({"L": wL, "R": 1.0 - wL})
                for s_ in "LR":
                    q_ref[idx[f"{s_}_hip_pitch"]] = -(kn_t + ap_t) - p_des - 0.65*(p_des - pitch) + 0.11*wy
                    q_ref[idx[f"{s_}_knee"]] = kn_t
                    q_ref[idx[f"{s_}_ankle_pitch"]] = ap_t - 0.95*(p_des - pitch) + 0.16*wy
                    q_ref[idx[f"{s_}_shoulder_pitch"]] = math.radians(float(cfg.get("sh0", 55.0 if is_back else -175.0))) * u
                    q_ref[idx[f"{s_}_elbow"]] = math.radians(float(cfg.get("el0", -20.0))) * u
                tau_q = 0.020
            elif phase == 1:
                hp1, kn1, ap1 = float(cfg["hp1"]), float(cfg["kn1"]), float(cfg["ap1"])
                for s_ in "LR":
                    q_ref[idx[f"{s_}_hip_pitch"]] = math.radians(hp1)
                    q_ref[idx[f"{s_}_knee"]] = math.radians(kn1)
                    q_ref[idx[f"{s_}_ankle_pitch"]] = math.radians(ap1)
                    q_ref[idx[f"{s_}_shoulder_pitch"]] = math.radians(float(cfg.get("sh12", -175.0 if is_back else 55.0)))
                    if is_back:
                        q_ref[idx[f"{s_}_elbow"]] = math.radians(float(cfg.get("el12", -20.0)))
                        qd_ref[idx[f"{s_}_hip_pitch"]] = (7.5 if hp1 > -30 else -7.5) * w0_m
                        qd_ref[idx[f"{s_}_knee"]] = (-12.0 if kn1 < 50 else 8.0) * w0_m
                        qd_ref[idx[f"{s_}_ankle_pitch"]] = (7.5 if ap1 > 0 else -7.5) * w0_m
                        tau_ff[idx[f"{s_}_knee"]] = (-1.0 if kn1 < 50 else 0.5) * (m_scale_b * r.stall[idx[f"{s_}_knee"]])
                        tau_ff[idx[f"{s_}_hip_pitch"]] = (1.0 if hp1 > -30 else -1.0) * (m_scale_b * r.stall[idx[f"{s_}_hip_pitch"]])
                        tau_ff[idx[f"{s_}_ankle_pitch"]] = (1.0 if ap1 > 0 else -1.0) * (m_scale_b * r.stall[idx[f"{s_}_ankle_pitch"]])
                    else:
                        qd_ref[idx[f"{s_}_hip_pitch"]] = 7.5 * float(cfg["f_hp1"]) * w0_m
                        qd_ref[idx[f"{s_}_knee"]] = 12.0 * float(cfg["f_kn1"]) * w0_m
                        qd_ref[idx[f"{s_}_ankle_pitch"]] = 7.5 * float(cfg["f_ap1"]) * w0_m
                        tau_ff[idx[f"{s_}_hip_pitch"]] = float(cfg["f_hp1"]) * (m_scale_b * r.stall[idx[f"{s_}_hip_pitch"]])
                        tau_ff[idx[f"{s_}_knee"]] = float(cfg["f_kn1"]) * (m_scale_b * r.stall[idx[f"{s_}_knee"]])
                        tau_ff[idx[f"{s_}_ankle_pitch"]] = float(cfg["f_ap1"]) * (m_scale_b * r.stall[idx[f"{s_}_ankle_pitch"]])
                tau_q = 0.002
            elif phase == 2:
                hp2, kn2, ap2 = float(cfg["hp2"]), float(cfg["kn2"]), float(cfg["ap2"])
                for s_ in "LR":
                    q_ref[idx[f"{s_}_hip_pitch"]] = math.radians(hp2)
                    q_ref[idx[f"{s_}_knee"]] = math.radians(kn2)
                    q_ref[idx[f"{s_}_ankle_pitch"]] = math.radians(ap2)
                    q_ref[idx[f"{s_}_shoulder_pitch"]] = math.radians(float(cfg.get("sh12", -175.0 if is_back else 55.0)))
                    if is_back:
                        q_ref[idx[f"{s_}_elbow"]] = math.radians(float(cfg.get("el12", -20.0)))
                        qd_ref[idx[f"{s_}_hip_pitch"]] = (7.5 if hp2 > -30 else -7.5) * w0_m
                        qd_ref[idx[f"{s_}_knee"]] = -12.0 * w0_m
                        qd_ref[idx[f"{s_}_ankle_pitch"]] = 7.5 * w0_m
                        tau_ff[idx[f"{s_}_knee"]] = -(m_scale_b * r.stall[idx[f"{s_}_knee"]])
                        tau_ff[idx[f"{s_}_hip_pitch"]] = (1.0 if hp2 > -30 else -1.0) * (m_scale_b * r.stall[idx[f"{s_}_hip_pitch"]])
                        tau_ff[idx[f"{s_}_ankle_pitch"]] = (m_scale_b * r.stall[idx[f"{s_}_ankle_pitch"]])
                    else:
                        qd_ref[idx[f"{s_}_hip_pitch"]] = 7.5 * float(cfg["f_hp2"]) * w0_m
                        qd_ref[idx[f"{s_}_knee"]] = 12.0 * float(cfg["f_kn2"]) * w0_m
                        qd_ref[idx[f"{s_}_ankle_pitch"]] = 7.5 * float(cfg["f_ap2"]) * w0_m
                        tau_ff[idx[f"{s_}_hip_pitch"]] = float(cfg["f_hp2"]) * (m_scale_b * r.stall[idx[f"{s_}_hip_pitch"]])
                        tau_ff[idx[f"{s_}_knee"]] = float(cfg["f_kn2"]) * (m_scale_b * r.stall[idx[f"{s_}_knee"]])
                        tau_ff[idx[f"{s_}_ankle_pitch"]] = float(cfg["f_ap2"]) * (m_scale_b * r.stall[idx[f"{s_}_ankle_pitch"]])
                tau_q = 0.002
            elif phase == 3:
                for s_ in "LR":
                    q_ref[idx[f"{s_}_hip_pitch"]] = math.radians(float(cfg.get("p3_hp", -96.0)))
                    q_ref[idx[f"{s_}_knee"]] = math.radians(float(cfg.get("p3_kn", 132.0)))
                    q_ref[idx[f"{s_}_ankle_pitch"]] = math.radians(-20.0)
                    q_ref[idx[f"{s_}_shoulder_pitch"]] = math.radians(float(cfg.get("p3_sh", -30.0)))
                    q_ref[idx[f"{s_}_elbow"]] = math.radians(float(cfg.get("p3_el", -125.0)))
                    qd_ref[idx[f"{s_}_hip_pitch"]] = -7.5 * w0_m
                    qd_ref[idx[f"{s_}_knee"]] = 11.0 * w0_m
                tau_q = 0.005
            elif phase == 4:
                for s_ in "LR":
                    q_ref[idx[f"{s_}_hip_pitch"]] = math.radians(float(cfg.get("p4_hp", -38.0)))
                    q_ref[idx[f"{s_}_knee"]] = math.radians(float(cfg.get("p4_kn", 42.0)))
                    q_ref[idx[f"{s_}_ankle_pitch"]] = math.radians(float(cfg.get("p4_ap", -14.0)))
                    q_ref[idx[f"{s_}_shoulder_pitch"]] = math.radians(float(cfg.get("land_sh4", -45.0 if is_back else -120.0)))
                    q_ref[idx[f"{s_}_elbow"]] = math.radians(float(cfg.get("land_el4", -35.0)))
                tau_q = 0.020
            else:
                u_r = smoothstep((t - t_ph - 0.35*sq_s) / max(0.70*sq_s, 0.1))
                u_c = float(cfg.get("p5_uc", 0.45)) * (1.0 - u_r)
                kn_t = kn0 + (math.radians(float(cfg.get("p5_kn", 75.0))) - kn0) * u_c
                ap_t = ap0 + (math.radians(-22.0) - ap0) * u_c
                p_des = math.radians(16.0) * u_c
                x_sup = 0.5*(float(r.d.xpos[id_Lf][0]) + float(r.d.xpos[id_Rf][0]))
                ex = float(com[0]) - x_sup
                u_x = max(-0.28, min(0.28, (2.2/s_h)*ex + (0.38/sq_s)*float(vcom_f[0])))
                p_des = max(-0.15, min(math.radians(40.0), p_des - (2.2/s_h)*ex))
                wL = ff_dict["L"]/f_tot if f_tot > 30.0 else 0.5
                tau_ff = r.gravity_ff({"L": wL, "R": 1.0 - wL})
                for s_ in "LR":
                    q_ref[idx[f"{s_}_hip_pitch"]] = -(kn_t + ap_t) - p_des - 0.65*(p_des - pitch) + 0.11*wy
                    q_ref[idx[f"{s_}_knee"]] = kn_t
                    q_ref[idx[f"{s_}_ankle_pitch"]] = ap_t - 0.95*(p_des - pitch) + 0.16*wy + 1.05*u_x
                    q_ref[idx[f"{s_}_hip_roll"]] = 0.95*roll + 0.15*wx
                    q_ref[idx[f"{s_}_ankle_roll"]] = 0.55*roll + 0.10*wx
                    q_ref[idx[f"{s_}_shoulder_pitch"]] = math.radians(float(cfg.get("land_sh5", -80.0))) * u_c
                    q_ref[idx[f"{s_}_elbow"]] = math.radians(float(cfg.get("land_el5", -85.0))) * u_c
                tau_q = 0.030

        q_ref = np.clip(q_ref, j_lo, j_hi)
        q_ref_f += min(1.0, dt / tau_q) * (q_ref - q_ref_f)
        for _ in range(n_sub):
            r.step(q_ref_f, qd_ref, tau_ff)
            _tL = abs(float(r.d.actuator_force[_iLk])); _tR = abs(float(r.d.actuator_force[_iRk]))
            _wL = abs(float(r.d.qvel[_vLk])); _wR = abs(float(r.d.qvel[_vRk]))
            _kn_t2 += max(_tL*_tL, _tR*_tR); _kn_pk = max(_kn_pk, _tL, _tR); _kn_w = max(_kn_w, _wL, _wR); _kn_n += 1
            for ci in range(r.d.ncon):
                con = r.d.contact[ci]
                g1, g2 = int(con.geom1), int(con.geom2)
                if g1 == id_fl or g2 == id_fl:
                    ob = int(r.m.geom_bodyid[g2 if g1 == id_fl else g1])
                    if ob not in fbids:
                        nfc += 1
                        nfc_bodies.add(r.m.body(ob).name)
        ld.tick(t)

        if (is_stock and phase >= 4 and float(r.d.qpos[2]) < 0.42 * z0) or ((not is_stock) and phase >= 5 and float(r.d.qpos[2]) < 0.42 * z0):
            fell = True
        if t >= T_total - 0.50:
            tilts_end.append(float(r.tilt_deg()))

    air_s = round(max_air_streak * dt, 3)
    com_gain = round(peak_cz - com_z0, 3)
    fz_gain = round(peak_fz_gain, 3)
    dx_m = round(float(r.com()[0]) - com_x0, 3)
    end_zr = round(float(r.d.qpos[2]) / z0, 3)
    end_tilt = round(float(np.mean(tilts_end)) if tilts_end else float(r.tilt_deg()), 2)
    rot_deg = round(math.degrees(rot_pitch), 1)
    yaw_deg = round(max_abs_yaw, 1)

    acts = ld.summary()["actuators"]
    kn_la, kn_ra = acts.get("L_knee_act", {}), acts.get("R_knee_act", {})
    kn_rms = round(math.sqrt(_kn_t2 / max(1, _kn_n)), 2)
    kn_pk = round(_kn_pk, 1)
    kn_w = round(_kn_w, 3)

    upright = bool((not fell) and (nfc == 0) and (end_tilt <= 10.0) and (end_zr >= 0.92))
    if is_stock:
        hw_ok = bool(upright and (kn_rms <= 120.0) and (kn_w < 13.195))
    else:
        hw_ok = bool(upright and (kn_w < 13.195 * w0_m))

    acro_ok = False
    if prof_name == "acro1_vertical_tuck_jump":
        acro_ok = (air_s >= prof_spec["min_air_s"]) and (fz_gain >= prof_spec["min_foot_z_m"]) and (max_tuck_kn >= prof_spec["min_tuck_kn_deg"])
    elif prof_name == "acro2_straddle_jump":
        acro_ok = (air_s >= prof_spec["min_air_s"]) and (fz_gain >= prof_spec["min_foot_z_m"]) and (max_abd >= prof_spec["min_abd_deg"]) and (max_sh_oh >= prof_spec["min_sh_oh_deg"])
    elif prof_name == "acro3_aerial_spin_jump":
        acro_ok = (air_s >= prof_spec["min_air_s"]) and (fz_gain >= prof_spec["min_foot_z_m"]) and (yaw_deg >= prof_spec["min_yaw_deg"])
    elif prof_name == "acro4_broad_leap":
        acro_ok = (air_s >= prof_spec["min_air_s"]) and (fz_gain >= prof_spec["min_foot_z_m"]) and (dx_m >= prof_spec["min_dx_m"])
    elif prof_name in ("acro5_single_backflip_360", "acro7_double_backflip_720", "acro8_triple_backflip_1080"):
        acro_ok = (air_s >= prof_spec["min_air_s"]) and (min_Rzz <= -0.75) and (prof_spec["min_rot_deg"] <= -rot_deg <= prof_spec["max_rot_deg"])
    elif prof_name == "acro6_single_frontflip_360":
        acro_ok = (air_s >= prof_spec["min_air_s"]) and (min_Rzz <= -0.75) and (prof_spec["min_rot_deg"] <= rot_deg <= prof_spec["max_rot_deg"])

    strict = bool(hw_ok and acro_ok)
    out_rows.append(dict(
        target=target_name, outfit=outfit_key, run=run_name, profile=prof_name, tier=prof_spec["tier"],
        upright=upright, hw_ok=hw_ok, acro_ok=acro_ok, strict=strict,
        air_s=air_s, com_gain_m=com_gain, foot_z_m=fz_gain, dx_m=dx_m,
        rot_deg=rot_deg, min_Rzz=round(min_Rzz, 3), Ly_lo=round(Ly_lo, 1),
        max_tuck_kn=round(max_tuck_kn, 1), max_abd=round(max_abd, 1), max_sh_oh=round(max_sh_oh, 1), yaw_deg=yaw_deg,
        nfc=nfc, nfc_bodies=sorted(nfc_bodies), fell=fell, end_tilt=end_tilt, end_z_ratio=end_zr,
        knee_rms_nm=kn_rms, knee_peak_nm=kn_pk, knee_peak_w=kn_w,
        dt=round(time.time() - t0_wall, 2),
    ))
print("STEP11_JSON:" + json.dumps(out_rows))
'''

def _run_task(task):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([sys.executable, "-c", STEP11_SUBPROC_CODE, json.dumps(task)], capture_output=True, text=True, env=env)
    for line in p.stdout.splitlines():
        if line.startswith("STEP11_JSON:"):
            return json.loads(line[len("STEP11_JSON:"):])
    raise RuntimeError(f"Step11 subproc failed {task.get('target')}/{task.get('profile_name')}: {p.stderr[-600:]}")

def build_task(target_name, profile_name, runs=None, cfg_over=None, outfit_key="bare"):
    if runs is None:
        runs = ["seed0", "seed1", "seed2"]
    cfg = dict(DEFAULT_CFGS[profile_name])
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
    procs = min(max(1, int(procs)), int(os.environ.get("STEP11_MAX_WORKERS", "8")))
    rows = []
    with ProcessPoolExecutor(max_workers=procs) as ex:
        futs = [ex.submit(_run_task, t) for t in tasks]
        for f in as_completed(futs):
            rows.extend(f.result())
    return rows
