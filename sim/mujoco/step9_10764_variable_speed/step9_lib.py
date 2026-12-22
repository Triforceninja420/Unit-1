"""Unit-1 Roadmap Step 9 — Full Variable-Speed Locomotion Ladder Library (107.64 kg basis, Linux-canonical MuJoCo).

Covers all 5 speed tiers (Normal Walk -> Fast Walk -> Jog -> Run -> Full Sprint) PLUS smooth multi-tier speed
transitions (accelerate up through the ladder and decelerate back down to a controlled stop), across all 13
full-size targets and every Step 8 clothing outfit (including flip-flops, sneakers, boots, mini skirt + heels,
and wedding gown + train).

All simulation metrics are MuJoCo simulation ESTIMATES. Held-out eval sets (HOLD, FRESH, FLOOR_EVAL*, eval_sets9/10,
stair held-out) are strictly untouched and refused. Zero seed-name or run-ID branching; observable live motion states only.
"""
import os, sys, math, time, json, copy, subprocess
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np

PORTABLE_ROOT = os.environ.get("STEP9_PORTABLE_ROOT", "")
if PORTABLE_ROOT:
    _fc = os.path.join(PORTABLE_ROOT, "fcntl_shim")
    if os.path.isdir(_fc) and _fc not in sys.path:
        sys.path.insert(0, _fc)
STEP8_DIR = os.path.join(PORTABLE_ROOT, "step8") if PORTABLE_ROOT else "/workspace/unit1_step9/repo/sim/mujoco/step8_10764_clothed_relearning"
HANDOFF_DIR = "/workspace/handoff/u1_review_1217"
if STEP8_DIR not in sys.path:
    sys.path.insert(0, STEP8_DIR)
import step8_lib as S8
if PORTABLE_ROOT:
    S8.WORK_ROOT = PORTABLE_ROOT
    S8.CACHE_ROOT = os.path.join(PORTABLE_ROOT, "cache")
    S8.STEP6_MANIFEST = os.path.join(PORTABLE_ROOT, "models_10764", "manifest_10764.json")
    S8.STEP6_CFG_FINAL = os.path.join(PORTABLE_ROOT, "cfg_m3_final.json")

TARGETS_13 = list(S8.TARGETS_ORDER)
FEMALE_TARGETS = [t for t in TARGETS_13 if "female" in t]
OUTFITS_UNISEX = list(S8.OUTFIT_ORDER)  # bare, tier1 (flip-flops), tier2, tier3, mix_heavy_top_flipflops, mix_light_top_boots
OUTFITS_WOMEN = ["mini_skirt_heels", "wedding_dress_train"]
ALL_OUTFITS = OUTFITS_UNISEX + OUTFITS_WOMEN

# Default unified variable-speed controller parameters (observable live motion states only)
DEFAULT_V9_CFG = dict(
    # Servo damping & smoothing (within honest rated torque-speed curve)
    kv_scale=0.68,
    tau_q=0.018,
    qd_gain=0.22,
    # Cadence & duty factor schedule vs Froude-scaled speed v_n
    f0=1.28,
    fk=0.26,
    f_max=2.45,
    b0=0.56,
    bk=0.058,
    b_min=0.33,
    # Forward propulsion & Raibert foot placement
    x_bias=-0.022,
    k_half=0.50,
    kvx_acc=0.14,
    kvx_brk=0.34,
    xv_min=0.12,
    sw_err=0.85,
    k_hp_prop=145.0,
    k_ap_prop=80.0,
    k_pc=1.15,
    # Pitch, roll, yaw attitude & SLIP bounce
    p_k=2.6,
    p_max=14.0,
    kp_p=0.55,
    kd_p=0.11,
    kp_r=0.75,
    kd_r=0.11,
    kp_y=0.95,
    kd_y=0.13,
    kvy_scale=1.10,
    k_roll_lat=0.60,
    adduct_0=0.025,
    adduct_k=0.009,
    adduct_max=0.058,
    crouch_0=0.032,
    crouch_k=0.016,
    lift_0=0.072,
    lift_k=0.048,
    kz_slip=1.25,
    dz_slip=0.09,
    extra_z_k=0.50,
    push_0=4.0,
    push_k=6.5,
    # Acceleration / deceleration ramp rates (m/s^2, Froude-scaled)
    accel=1.35,
    decel=1.50,
    # Clothed feedforward & footwear trims
    ff_stiff=1.0,
    ff_damp=0.5,
    heel_ank_rad=0.0,
    hip_pitch_rad=0.0,
    hip_roll_rad=0.0,
    # Optional arm counter-swing scaling
    arm_k=1.0,
)

# Pre-prepare all walk models once in parent process to avoid cache race conditions
_MDL_CACHE = {}
def get_model_meta(target_name, outfit_key):
    key = (target_name, outfit_key)
    if key not in _MDL_CACHE:
        _MDL_CACHE[key] = S8.prepare_walk_model(target_name, outfit_key, adapted_meta=True)
    return _MDL_CACHE[key]


STEP9_SUBPROC_CODE = r'''
import os, sys, math, time, json
import numpy as np
sys.dont_write_bytecode = True
_pr = os.environ.get("STEP9_PORTABLE_ROOT", "")
if _pr:
    _fc = os.path.join(_pr, "fcntl_shim")
    if os.path.isdir(_fc): sys.path.insert(0, _fc)
    sys.path.insert(0, os.path.join(_pr, "handoff_sim_mujoco"))
    sys.path.insert(0, os.path.join(_pr, "step8"))
else:
    sys.path.insert(0, "/workspace/handoff/u1_review_1217/sim/mujoco")
    sys.path.insert(0, "/workspace/unit1_step9/repo/sim/mujoco/step8_10764_clothed_relearning")
import step8_lib as S8
if _pr:
    S8.WORK_ROOT = _pr
    S8.CACHE_ROOT = os.path.join(_pr, "cache")
    S8.STEP6_MANIFEST = os.path.join(_pr, "models_10764", "manifest_10764.json")
    S8.STEP6_CFG_FINAL = os.path.join(_pr, "cfg_m3_final.json")

task = json.loads(sys.argv[1])
target_name = task["target"]
outfit_key = task["outfit"]
mdl = task["mdl"]
cfg = task["cfg"]
runs = task["runs"]  # list of run names from eval_sets8 practice set (e.g. ["seed0", "seed1", "seed2"])
profile = task["profile"]  # dict(kind="tier"|"transition", ...)

os.environ["SIX_FOOT_MODELS"] = mdl["root"]
os.environ["SIX_FOOT_MASS_KG"] = str(mdl["mass_kg"])
os.environ["SIX_FOOT_RHO"] = str(mdl["rho"])
os.chdir(_pr if _pr else "/workspace/handoff/u1_review_1217")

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

# Wedding dress physical ground-friction train drag (identical to Step 8)
if outfit_key == "wedding_dress_train":
    import harness as _h_tr
    _st_tr = _h_tr.Robot.step
    _m_tr_scale = float(mdl["mass_kg"]) / 107.64
    def _step_train_drag(self, *args, **kwargs):
        vx = float(self.d.qvel[0])
        if vx > 0.02:
            self.d.xfrc_applied[1, 0] = -(4.1 * _m_tr_scale + 1.8 * _m_tr_scale * vx)
        else:
            self.d.xfrc_applied[1, 0] = 0.0
        return _st_tr(self, *args, **kwargs)
    _h_tr.Robot.step = _step_train_drag

# Clothed joint stiffness/damping feedforward compensation (identical to Step 8)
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

import w3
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

def leg_ik_world(dx, dz, L1, L2, knee_min=0.12, knee_max=2.15):
    r_min = 0.15
    r_max = (L1 + L2) * math.cos(knee_min * 0.5)
    rad = math.sqrt(max(dx*dx + dz*dz, 1e-6))
    if rad > r_max:
        sc = r_max / rad; dx *= sc; dz *= sc; rad = r_max
    elif rad < r_min:
        sc = r_min / rad; dx *= sc; dz *= sc; rad = r_min
    cos_k = max(-1.0, min(1.0, (rad*rad - L1*L1 - L2*L2) / (2.0*L1*L2)))
    knee = max(knee_min, min(knee_max, math.acos(cos_k)))
    alpha = math.atan2(dx, dz)
    cos_b = max(-1.0, min(1.0, (L1*L1 + rad*rad - L2*L2) / (2.0*L1*rad)))
    beta = math.acos(cos_b)
    hp_world = -(alpha + beta)
    return hp_world, knee

def eval_v_goal(t, prof, sq_s):
    if prof["kind"] == "tier":
        vt = float(prof["v_target"]) * (sq_s if prof.get("froude_scale", True) else 1.0)
        T = float(prof.get("T_total", 9.0))
        if t < 0.30: return 0.0
        if t < T - 2.8: return vt
        return 0.0
    elif prof["kind"] == "transition":
        # Smooth piecewise-constant goals (filtered by accel/decel ramp): [(t_end, v_ref), ...]
        sc = sq_s if prof.get("froude_scale", True) else 1.0
        for t_end, vr in prof["segments"]:
            if t < t_end:
                return float(vr) * sc
        return 0.0
    return 0.0

out_rows = []
for run_name in runs:
    pv = dict(flat[run_name])
    assert E.key(pv) not in HELD, "held-out refused"
    t0_wall = time.time()
    e = P.base_entry("L")
    S.entry(VAR, e, G)
    r, W = P.build("L", e, pv)

    # Apply servo damping scale for dynamic locomotion (inside honest rated curve)
    kv_scale = float(cfg.get("kv_scale", 0.68))
    kp_scale = float(cfg.get("kp_scale", 1.0))
    for jn in ("hip_pitch", "hip_roll", "ankle_pitch", "ankle_roll"):
        for s_ in "LR":
            r.kv[r.idx[f"{s_}_{jn}"]] *= kv_scale
            r.kp[r.idx[f"{s_}_{jn}"]] *= kp_scale

    pr = w3.Probe(r)
    ld = T.LoadProbe(r)
    pel0, R0, feet0, com0 = r.stand_kinematics()
    z0 = float(r.d.qpos[2])
    zc = float(com0[2])
    omega = math.sqrt(9.81 / max(zc, 0.3))
    L_link = float(r.meta["link_mm"]) / 1000.0
    M = float(r.m.body_subtreemass[1])
    s_h = float(mdl["h_mm"]) / 1830.0
    sq_s = math.sqrt(s_h)

    hp0 = float(r.q_stand[r.idx["L_hip_pitch"]])
    kn0 = float(r.q_stand[r.idx["L_knee"]])
    ap0 = float(r.q_stand[r.idx["L_ankle_pitch"]])
    dx_stand = L_link * math.sin(-hp0) + L_link * math.sin(-hp0 - kn0)
    dz_stand = L_link * math.cos(-hp0) + L_link * math.cos(-hp0 - kn0)

    idx = r.idx
    dt_sim = float(r.m.opt.timestep)
    dt_ctrl = 0.005
    n_sub = max(1, int(round(dt_ctrl / dt_sim)))

    T_total = float(profile.get("T_total", 9.0))
    n_ticks = int(T_total / dt_ctrl)

    phase = 0.0
    vx_f, vy_f, vz_f = 0.0, 0.0, 0.0
    v_cmd = 0.0
    pitch_ref = 0.0
    q_ref_f = r.q_stand.copy()
    fell = False
    max_tilt = 0.0
    tilts_end = []
    vx_log, t_log = [], []
    trace_rows = []
    trace_rows = []
    flight_ticks, air_ticks = 0, 0

    dx_st_cur = {"L": dx_stand, "R": dx_stand}
    hr_st_cur = {"L": 0.0, "R": 0.0}
    touched = {"L": True, "R": True}
    was_stance = {"L": True, "R": True}

    accel_rate = float(cfg.get("accel", 1.35)) * sq_s
    decel_rate = float(cfg.get("decel", 1.50)) * sq_s
    tau_q = float(cfg.get("tau_q", 0.018))
    qd_gain = float(cfg.get("qd_gain", 0.22))

    for k in range(n_ticks):
        t = k * dt_ctrl
        roll, pitch, yaw = quat_to_rpy(r.d.qpos[3:7])
        cy, sy = math.cos(yaw), math.sin(yaw)
        vx_w, vy_w, vz_w = float(r.d.qvel[0]), float(r.d.qvel[1]), float(r.d.qvel[2])
        vx = cy * vx_w + sy * vy_w
        vy = -sy * vx_w + cy * vy_w
        vz = vz_w
        af = min(1.0, dt_ctrl / 0.025)
        vx_f += af * (vx - vx_f)
        vy_f += af * (vy - vy_f)
        vz_f += af * (vz - vz_f)
        wx, wy, wz = float(r.d.qvel[3]), float(r.d.qvel[4]), float(r.d.qvel[5])

        v_goal = eval_v_goal(t, profile, sq_s)
        if v_goal > v_cmd:
            if pitch < math.radians(16.0):
                v_cmd = min(v_goal, v_cmd + accel_rate * dt_ctrl)
        elif v_goal < v_cmd:
            v_cmd = min(v_cmd, max(v_goal, vx_f + 0.20))
            v_cmd = max(v_goal, v_cmd - decel_rate * dt_ctrl)

        tilt = float(r.tilt_deg())
        if tilt > max_tilt: max_tilt = tilt
        if t >= T_total - 0.5:
            tilts_end.append(tilt)
        if r.d.qpos[2] < 0.48 * z0 or tilt > 55.0:
            fell = True
            break

        v_eff = max(0.0, 0.55 * v_cmd + 0.45 * max(0.0, vx_f))
        v_n = v_eff / max(sq_s, 0.5)
        p_stop = math.radians(float(cfg.get("pitch_stop_deg", 6.3)))
        v_thr = float(cfg.get("stand_v_thr", 0.10))
        moving = (v_cmd > 0.04) or (abs(vx_f) > v_thr) or (abs(vy_f) > v_thr + 0.04) or (abs(pitch) > p_stop) or (abs(roll) > p_stop)

        if not moving:
            f_cyc = 0.0
            beta = 1.0
        else:
            f_cyc = (cfg["f0"] + cfg["fk"] * v_n) / sq_s
            f_cyc = max(1.15 / sq_s, min(cfg["f_max"] / sq_s, f_cyc))
            beta = max(cfg["b_min"], min(0.56, cfg["b0"] - cfg["bk"] * v_n))

        phase = (phase + f_cyc * dt_ctrl) % 1.0
        T_st = (beta / f_cyc) if f_cyc > 0.1 else 0.38

        ff_dict, _, f_tot = r.foot_forces()
        if cfg.get("_trace") and (k % 25 == 0):
            trace_rows.append(dict(t=round(t,2), vx=round(vx_f,2), vy=round(vy_f,2), z=round(float(r.d.qpos[2]),3),
                                   p=round(math.degrees(pitch),1), rl=round(math.degrees(roll),1), yw=round(math.degrees(yaw),1),
                                   vc=round(v_cmd,2), fL=round(ff_dict['L'],0), fR=round(ff_dict['R'],0)))
        if v_n > 1.3 and 2.8 < t < T_total - 2.8:
            air_ticks += 1
            if f_tot < 25.0:
                flight_ticks += 1

        braking = (v_cmd < vx_f - 0.18)
        p_goal = math.radians(min(min(cfg["p_max"], 9.5), 0.6 + cfg["p_k"] * v_n)) if (moving and not braking) else math.radians(-1.5 if braking else 0.0)
        pitch_ref += min(1.0, dt_ctrl / 0.25) * (p_goal - pitch_ref)

        crouch_m = min(0.085, cfg["crouch_0"] + cfg["crouch_k"] * min(v_n, 3.0)) * s_h if moving else 0.0
        dz_nom = dz_stand - crouch_m

        q_ref = r.q_stand.copy()
        if f_tot > 30.0:
            wL, wR = ff_dict["L"] / f_tot, ff_dict["R"] / f_tot
        else:
            wL, wR = 0.0, 0.0
        tau_ff = r.gravity_ff({"L": wL, "R": wR})
        p_err = pitch_ref - pitch

        st_active = {}
        for s_name, ph_off in (("L", 0.0), ("R", 0.5)):
            ph = (phase - ph_off) % 1.0
            st_active[s_name] = (not moving) or (ph < beta)
        n_st = int(st_active["L"]) + int(st_active["R"])
        adduct_rad = min(cfg["adduct_max"], cfg["adduct_0"] + cfg["adduct_k"] * v_n)

        for s_name, ph_off, y_sign in (("L", 0.0, +1.0), ("R", 0.5, -1.0)):
            ph = (phase - ph_off) % 1.0
            in_st = st_active[s_name]
            fz_s = ff_dict[s_name]
            on_ground = fz_s > 35.0

            if not moving:
                q_ref[idx[f"{s_name}_hip_pitch"]] = hp0 - float(cfg.get("stand_kp_p", 0.55)) * p_err + float(cfg.get("stand_kd_p", 0.08)) * wy
                q_ref[idx[f"{s_name}_ankle_pitch"]] = ap0 - float(cfg.get("stand_kp_a", 0.90)) * p_err + float(cfg.get("stand_kd_a", 0.14)) * wy + float(cfg.get("stand_kv_a", 0.18)) * vx_f
                q_ref[idx[f"{s_name}_hip_roll"]] = float(cfg.get("stand_kp_r", 0.65)) * roll + float(cfg.get("stand_kd_r", 0.09)) * wx
                q_ref[idx[f"{s_name}_ankle_roll"]] = (float(cfg.get("stand_kp_r", 0.65)) + 0.05) * roll + float(cfg.get("stand_kd_r", 0.09)) * wx
                was_stance[s_name] = True; touched[s_name] = True
                continue

            q_hp = float(r.d.qpos[r.qadr[idx[f"{s_name}_hip_pitch"]]])
            q_kn = float(r.d.qpos[r.qadr[idx[f"{s_name}_knee"]]])
            th1 = -(q_hp + pitch)
            th2 = th1 - q_kn
            dx_meas = L_link * math.sin(th1) + L_link * math.sin(th2)

            kvx_acc = cfg["kvx_acc"] * sq_s
            kvx_brk = cfg["kvx_brk"] * sq_s
            ve = vx_f - v_cmd
            acc_gate = max(0.0, 1.0 - max(0.0, pitch - pitch_ref) / math.radians(7.5))
            x_v = max(-cfg["xv_min"] * s_h, kvx_acc * ve) * acc_gate if ve < 0 else min(0.38 * s_h, kvx_brk * ve)
            x_pc = cfg["k_pc"] * dz_nom * (pitch - 0.65 * pitch_ref) + 0.14 * dz_nom * wy
            if pitch > math.radians(10.0):
                x_pc += 1.6 * dz_nom * (pitch - math.radians(10.0))
            x_td = cfg["x_bias"] * s_h + cfg["k_half"] * vx_f * T_st + x_v + x_pc
            x_td = max(-0.36 * s_h, min(0.72 * s_h, x_td))

            if in_st:
                u = ph / max(beta, 1e-4)
                if not was_stance[s_name]:
                    dx_st_cur[s_name] = dx_meas
                    hr_st_cur[s_name] = float(r.d.qpos[r.qadr[idx[f"{s_name}_hip_roll"]]]) + roll
                    touched[s_name] = on_ground
                was_stance[s_name] = True

                if on_ground:
                    if not touched[s_name]:
                        dx_st_cur[s_name] = dx_meas
                        hr_st_cur[s_name] = float(r.d.qpos[r.qadr[idx[f"{s_name}_hip_roll"]]]) + roll
                        touched[s_name] = True
                    v_sweep = max(0.0, vx_f + cfg["sw_err"] * max(-1.2, min(1.8, v_cmd - vx_f)))
                    dx_st_cur[s_name] -= v_sweep * dt_ctrl
                    dx_st_cur[s_name] = max(-0.56 * s_h, min(0.64 * s_h, dx_st_cur[s_name]))
                    dx_leg = dx_st_cur[s_name]
                else:
                    dx_leg = x_td

                z_des = z0 - crouch_m + (0.015 + 0.024 * min(v_n, 4.5)) * s_h * max(0.0, (u - 0.35) / 0.65)
                z_err = z_des - float(r.d.qpos[2])
                if on_ground:
                    dz_leg = dz_nom + max(-0.10*s_h, min(0.14*s_h, cfg["kz_slip"] * z_err - cfg["dz_slip"] * vz_f))
                else:
                    dz_leg = dz_nom + 0.02 * s_h

                hp_w, kn = leg_ik_world(dx_leg, dz_leg, L_link, L_link, knee_min=0.12, knee_max=1.88)
                hp_j = hp_w - pitch_ref + max(-0.30, min(0.30, cfg["kd_p"] * wy - cfg["kp_p"] * p_err))
                push_deg = (cfg["push_0"] + cfg["push_k"] * min(v_n, 4.5)) * max(0.0, (u - 0.50) / 0.50) if (on_ground and not braking) else 0.0
                ap_j = -(hp_w + kn) + math.radians(push_deg)

                hr_j = hr_st_cur[s_name] * (1.0 - 0.5 * u) + max(-0.28, min(0.28, cfg["kd_r"] * wx + cfg["kp_r"] * roll))
                ar_j = -hr_st_cur[s_name] * (1.0 - 0.5 * u) + max(-0.24, min(0.24, 0.45 * roll + 0.06 * wx))

                q_ref[idx[f"{s_name}_hip_pitch"]] = hp_j
                q_ref[idx[f"{s_name}_knee"]] = kn
                q_ref[idx[f"{s_name}_ankle_pitch"]] = ap_j
                q_ref[idx[f"{s_name}_hip_roll"]] = hr_j
                q_ref[idx[f"{s_name}_ankle_roll"]] = ar_j
                q_ref[idx[f"{s_name}_hip_yaw"]] = max(-0.30, min(0.30, cfg["kp_y"] * yaw + cfg["kd_y"] * wz))

                if on_ground:
                    m_sc = M / 111.0
                    dv_p = max(-1.5, min(2.5, v_cmd - vx_f))
                    tau_ff[idx[f"{s_name}_hip_pitch"]] += cfg["k_hp_prop"] * dv_p * m_sc
                    tau_ff[idx[f"{s_name}_ankle_pitch"]] += cfg["k_ap_prop"] * max(0.0, dv_p) * u * m_sc
                    if beta < 0.50:
                        share = 1.0 / max(1, n_st)
                        extra_z = (0.52 / max(beta, 0.32) - 1.0) * M * 9.81 * share * math.sin(math.pi * u)
                        tau_ff[idx[f"{s_name}_knee"]] += -extra_z * L_link * math.sin(kn * 0.5) * cfg["extra_z_k"]
            else:
                was_stance[s_name] = False
                touched[s_name] = False
                u = (ph - beta) / max(1.0 - beta, 1e-4)
                T_sw = (1.0 - beta) / max(f_cyc, 0.5)
                retract_k = float(cfg.get("retract_k", 0.55))
                x_peak = x_td + retract_k * max(0.0, vx_f) * 0.18 * T_sw
                x_lo = -0.45 * max(vx_f, 0.0) * T_st
                x_lo = max(-0.56 * s_h, min(0.10 * s_h, x_lo))
                if u < 0.80:
                    u_xy = u / 0.80
                    s_u = u_xy * u_xy * u_xy * (10.0 - 15.0 * u_xy + 6.0 * u_xy * u_xy)
                    dx_leg = x_lo + (x_peak - x_lo) * s_u
                else:
                    u_r = (u - 0.80) / 0.20
                    dx_leg = x_peak - (x_peak - x_td) * u_r

                lift_h = (cfg["lift_0"] + cfg["lift_k"] * min(v_n, 4.5)) * s_h
                dz_leg = dz_nom - lift_h * math.sin(math.pi * min(1.0, u / 0.90))
                hp_w, kn = leg_ik_world(dx_leg, dz_leg, L_link, L_link, knee_min=0.16, knee_max=2.15)

                if on_ground and u < 0.25:
                    hp_j = hp_w - pitch_ref + max(-0.22, min(0.22, 0.09 * wy - 0.45 * p_err))
                    hy_j = max(-0.28, min(0.28, 0.80 * yaw + 0.10 * wz))
                else:
                    hp_j = hp_w - pitch
                    hy_j = 0.0
                ap_j = -(hp_w + kn) - math.radians(5.5 * math.sin(math.pi * u))

                kvy = cfg["kvy_scale"] / omega
                y_lat = 0.50 * vy_f * T_st + kvy * vy_f - cfg["k_roll_lat"] * dz_nom * roll - 0.08 * dz_nom * wx
                hr_w = -y_sign * adduct_rad + max(-0.32, min(0.32, y_lat / max(dz_nom, 0.4)))
                if y_sign > 0: hr_w = max(-0.08, hr_w)
                else:          hr_w = min(+0.08, hr_w)
                hr_j = hr_w - roll

                q_ref[idx[f"{s_name}_hip_pitch"]] = hp_j
                q_ref[idx[f"{s_name}_knee"]] = kn
                q_ref[idx[f"{s_name}_ankle_pitch"]] = ap_j
                q_ref[idx[f"{s_name}_hip_roll"]] = hr_j
                q_ref[idx[f"{s_name}_ankle_roll"]] = -hr_w
                q_ref[idx[f"{s_name}_hip_yaw"]] = hy_j

        # Counter-phase arm swing
        ak = float(cfg.get("arm_k", 1.0))
        arm_amp = math.radians(min(60.0, 12.0 + 12.0 * v_n)) * ak if moving else 0.0
        elb_ang = -math.radians(min(90.0, 18.0 + 16.0 * v_n)) if moving else -0.15
        arm_sig = math.sin(2.0 * math.pi * phase)
        q_ref[idx["L_shoulder_pitch"]] = +arm_amp * arm_sig
        q_ref[idx["R_shoulder_pitch"]] = -arm_amp * arm_sig
        q_ref[idx["L_elbow"]] = elb_ang
        q_ref[idx["R_elbow"]] = elb_ang
        q_ref[idx["L_shoulder_roll"]] = 0.12
        q_ref[idx["R_shoulder_roll"]] = -0.12

        q_ref = q_ref + r.toe_compensation(r.d.qpos[r.qadr])
        aq = min(1.0, dt_ctrl / tau_q)
        q_prev = q_ref_f.copy()
        q_ref_f += aq * (q_ref - q_ref_f)
        qd_ref = qd_gain * np.clip((q_ref_f - q_prev) / dt_ctrl, -6.5, 6.5)
        for _ in range(n_sub):
            r.step(q_ref_f, qd_ref, tau_ff)
        pr.tick(t)
        ld.tick(t)
        if k % 4 == 0:
            t_log.append(t); vx_log.append(vx)

    t_arr = np.array(t_log); vx_arr = np.array(vx_log)
    if profile["kind"] == "tier":
        mask = (t_arr >= 3.0) & (t_arr <= T_total - 2.8)
    else:
        mask = (t_arr >= 1.0) & (t_arr <= T_total - 1.5)
    v_mean = float(np.mean(vx_arr[mask])) if mask.any() else (float(np.mean(vx_arr)) if len(vx_arr) else 0.0)
    v_peak = float(np.max(vx_arr)) if len(vx_arr) else 0.0
    clr = round(1000.0 * pr.mn, 1) if pr.mn < 1e8 else 200.0
    end_tilt = round(float(np.mean(tilts_end)) if tilts_end else float(r.tilt_deg()), 2)
    acts = ld.summary()["actuators"]
    def jstat(j):
        la, ra = acts.get(f"L_{j}_act", {}), acts.get(f"R_{j}_act", {})
        return dict(
            rms=round(max(la.get("rms_tau", 0.0), ra.get("rms_tau", 0.0)), 2),
            peak=round(max(la.get("peak_tau", 0.0), ra.get("peak_tau", 0.0)), 2),
            peak_w=round(max(la.get("peak_w", 0.0), ra.get("peak_w", 0.0)), 3),
        )
    kn = jstat("knee"); hp = jstat("hip_pitch"); ap = jstat("ankle_pitch"); hr = jstat("hip_roll")
    strict_ok = bool(
        (not fell)
        and (clr >= CLR_REQ)
        and (end_tilt <= 10.0)
        and (kn["peak_w"] < 13.195)
        and (kn["rms"] <= 120.0)
    )
    out_rows.append(dict(
        target=target_name, outfit=outfit_key, run=run_name,
        tier_label=task.get("tier_label", ""),
        fell=bool(fell), strict=strict_ok,
        t_end=round(t, 2), v_mean=round(v_mean, 4), v_peak=round(v_peak, 4),
        v_mean_mph=round(v_mean * 2.23694, 2), v_peak_mph=round(v_peak * 2.23694, 2),
        max_tilt=round(max_tilt, 2), end_tilt=end_tilt,
        clr=clr, clr_req=round(CLR_REQ, 1),
        flight_pct=round(100.0 * flight_ticks / max(1, air_ticks), 1),
        knee=kn, hip_pitch=hp, ankle_pitch=ap, hip_roll=hr,
        dt=round(time.time() - t0_wall, 2),
        trace=trace_rows if cfg.get("_trace") else [],
    ))
print("STEP9_JSON:" + json.dumps(out_rows))
'''

def _run_task(task):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([sys.executable, "-c", STEP9_SUBPROC_CODE, json.dumps(task)], capture_output=True, text=True, env=env)
    for line in p.stdout.splitlines():
        if line.startswith("STEP9_JSON:"):
            return json.loads(line[len("STEP9_JSON:"):])
    raise RuntimeError(f"Step9 subproc failed {task.get('target')}/{task.get('outfit')}/{task.get('tier_label')}: {p.stderr[-500:]}")

def build_task(target_name, outfit_key, profile, tier_label="", runs=None, cfg_over=None):
    if runs is None:
        runs = ["seed0", "seed1", "seed2"]
    cfg = dict(DEFAULT_V9_CFG)
    if cfg_over:
        cfg.update(cfg_over)
    mdl = get_model_meta(target_name, outfit_key)
    return dict(target=target_name, outfit=outfit_key, mdl=mdl, cfg=cfg, runs=runs, profile=profile, tier_label=tier_label)

def run_tasks(tasks, procs=8):
    procs = min(max(1, int(procs)), 8)
    rows = []
    with ProcessPoolExecutor(max_workers=procs) as ex:
        futs = [ex.submit(_run_task, t) for t in tasks]
        for f in as_completed(futs):
            rows.extend(f.result())
    return rows
