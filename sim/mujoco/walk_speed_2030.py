"""Walk speed toward 1.2-1.4 m/s in sim (Jade, 2026-12-11; docs/sim/WALK_SPEED_1P2_1P4.md). MuJoCo sim ESTIMATES.

Craig's go, 5:03 PM PT Dec 11 2026: the 1.2-1.4 m/s walking work, in sim.

Two actuator sets, applied as an OVERRIDE LAYER on a built walk-mode robot (build_model.py / walk_mode_model.py are not touched):
- "current": the walk-mode model of record as built (clrfull_<size>: MX-64AT hip pitch, XM540-W270-T hip roll, AK45-10 knee,
  STS3250 + 2.5:1 ankle pitch, STS3250 ankle roll), i.e. the honest ceiling with today's limits.
- "2030": a clearly labeled HYPOTHETICAL 2030-class set. Hip pitch, hip roll and knee get the per-size 1.4 m/s requirement of
  docs/optimization/ACTUATOR_SIZING_1P4_2026-12-11.md section 6 (peak torque, speed, power), never below the AK45-10 class
  minimum of record (MASTER_SPEC section 9). The ankle gets the approved 2 x DM-J6248P RSU numbers of the same doc (pitch peak and
  speed, roll peak) as a STAND-IN until the RSU ankle lands in build_model.py (JAD-94). Not a part pick; no mass change.
- "2030_kh": 2030 hips and knee only, interim ankle unchanged (shows what the ankle alone costs).

Motor law (harness.Robot.servo_tau, unchanged): |tau| <= stall x (1 - |qd| / w0) when motoring. line_for() picks stall = the
required peak torque and the no-load speed w0 so that the line still delivers the required power at the required speed:
stall x (1 - w / w0) x w >= P  ->  w0 = w / (1 - P / (w x stall)). Gains (kp, kv) stay as built by default (kp_follow=False):
the controller is identical wherever it was not saturated; only the clip moves (Jade's call).

Data hygiene: run_walk() accepts only the selection runs (eval_sets8.ROBUST + TUNE) on the flat floor or a FLOOR_TUNE practice
floor. HOLD, FRESH, FLOOR_EVAL and the new frozen floor set are refused (assert_practice); nothing here was tuned on them.

Pass rule (pass-8 strict): no fall (harness fall, or the feet carry < 30 % of the weight for 0.1 s), 3.0 s stand after the last
step, end trunk tilt <= 10 deg (mean of the last 20 ticks), stage clearance >= 20 mm. Speed = CoM x travel over the gait4
steady window (touchdown n_ramp .. n_steps - 2) / time; 0 on a fail.

python3 walk_speed_2030.py --size HD --act 2030 --gait '{"L": 0.2, "T": 0.22}' [--pv '{"seed": 1}']
Needs MuJoCo (not in CI) only for run_walk; the tables, line_for, actuator_set and the guards import without it."""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

SIZES = ["S", "HD-S", "M", "HD-M", "L", "HD"]
SCALE = {"S": 1.0, "HD-S": 1.075, "M": 1.15, "HD-M": 1.225, "L": 1.3, "HD": 1.3}
LEG_M = {"S": 0.220, "HD-S": 0.2365, "M": 0.253, "HD-M": 0.2695, "L": 0.286, "HD": 0.286}   # 2 x link_mm of the walk-mode models
MODELS_DIR = os.environ.get("UNIT1_MODELS8", "/workspace/walkctl/models8")
STAND_S = 3.0
END_TILT_DEG = 10.0
CLEAR_MM = 20.0
LABEL_2030 = "HYPOTHETICAL 2030-class actuators (sim ESTIMATE; set to the 1.4 m/s requirement, not a part)"

# docs/optimization/ACTUATOR_SIZING_1P4_2026-12-11.md section 6, 1.4 m/s column: (peak N m, speed rad/s, power W), paper ESTIMATES
# Re-read from docs/optimization/ACTUATOR_SIZING_1P4_2026-12-11.md after the AK45-10 hip pitch mass (+254 g per robot, OPEN_FLAGS E114,
# ESTIMATE): +0.1-0.2 N.m and +0-1 W per row; the earlier rows were S hip_pitch (9.0, 15.4, 35) ... HD knee (16.2, 19.3, 78)
REQ_1P4 = {
    "S":    dict(hip_pitch=(9.1, 15.4, 35), hip_roll=(8.8, 3.7, 8), knee=(12.0, 23.2, 70)),
    "HD-S": dict(hip_pitch=(10.3, 14.8, 38), hip_roll=(9.9, 3.5, 9), knee=(13.1, 22.0, 72)),
    "M":    dict(hip_pitch=(10.8, 14.3, 39), hip_roll=(10.5, 3.3, 9), knee=(13.6, 21.0, 71)),
    "HD-M": dict(hip_pitch=(12.6, 13.8, 43), hip_roll=(12.1, 3.1, 9), knee=(15.3, 20.1, 77)),
    "L":    dict(hip_pitch=(12.8, 13.4, 43), hip_roll=(12.5, 3.0, 9), knee=(15.3, 19.3, 74)),
    "HD":   dict(hip_pitch=(13.8, 13.4, 46), hip_roll=(13.3, 3.0, 10), knee=(16.3, 19.3, 79)),
}
# Same doc, "2 x DM-J6248P RSU (target)" rows: pitch peak N m, pitch speed rad/s, roll peak N m (roll speed not given: pitch speed used)
RSU_ANKLE = {"S": (39.4, 15.8, 34.3), "HD-S": (43.5, 14.9, 36.8), "M": (47.5, 14.1, 39.3),
             "HD-M": (51.6, 13.4, 41.9), "L": (55.2, 12.8, 44.1), "HD": (55.2, 12.8, 44.1)}
AK45_FLOOR = (7.0, 150.0 * 22.2 / 24.0 * 2 * math.pi / 60.0)   # AK45-10 class minimum: 7 N m peak, 14.53 rad/s at 22.2 V (servos.py)
ACT_SETS = ("current", "2030", "2030_kh")
HELD_OUT_NAMES = ("HOLD", "FRESH", "FLOOR_EVAL", "FROZEN")


def line_for(T, w, P):
    """(stall N m, no-load rad/s) of a linear torque-speed line with peak T that still gives power P at speed w."""
    f = P / max(w * T, 1e-9)
    w0 = w / (1.0 - f) if f < 0.9 else 10.0 * w
    return float(T), float(w0)


def actuator_set(size, name):
    """{joint group: (stall, w0)} that the override sets; {} for 'current' (model of record unchanged)."""
    if name == "current":
        return {}
    if name not in ACT_SETS:
        raise ValueError(name)
    out = {}
    for j, (T, w, P) in REQ_1P4[size].items():
        st, w0 = line_for(T, w, P)
        out[j] = (max(st, AK45_FLOOR[0]), max(w0, AK45_FLOOR[1]))
    if name == "2030":
        tp, wp, tr = RSU_ANKLE[size]
        out["ankle_pitch"] = (tp, wp)
        out["ankle_roll"] = (tr, wp)
    return out


CTRL_VIEWS = ("full", "rate", "plant")


def apply_actuators(r, size, name, kp_follow=False, ctrl="full", alpha=1.0):
    """Override the leg actuator limits in place; returns {group: (old (stall, w0), new (stall, w0))}.

    The physical clip (servo torque-speed line and the MJCF ctrlrange) always takes the new limits. What the CONTROLLER sees
    (the torque-aware layer's rate limit vf x w0, error clamp ef x stall / kp and governor, the PI anti-windup, the walker's
    ankle CoP budget) is set by ctrl:
      "full"  - the controller sees the new stall and w0 (as if the motors were swapped and the firmware updated);
      "rate"  - it sees the new w0 but the old stall (rate limit lifted, torque-side clamps as tuned);
      "plant" - it sees the old numbers (only the plant changes: same controller, more headroom).
    kp_follow scales kp with the stall ratio (the walk-mode models build kp = 20 x stall).
    alpha in (0, 1] blends the limits from the model of record (0) to the target set (1): the continuation used to carry a
    tuned controller across to the 2030 set (results are reported at alpha = 1 only)."""
    import numpy as np
    if ctrl not in CTRL_VIEWS:
        raise ValueError(ctrl)
    sets = actuator_set(size, name)
    m = r.m
    done = {}
    phys_st, phys_w0 = r.stall.copy(), r.w0.copy()
    for i, n in enumerate(r.names):
        if n[:2] not in ("L_", "R_") or n[2:] not in sets:
            continue
        g = n[2:]
        st, w0 = sets[g]
        old = (float(r.stall[i]), float(r.w0[i]))
        st, w0 = old[0] + alpha * (st - old[0]), old[1] + alpha * (w0 - old[1])
        if kp_follow:
            r.kp[i] *= st / old[0]
        phys_st[i], phys_w0[i] = st, w0
        if ctrl == "full":
            r.stall[i], r.w0[i] = st, w0
        elif ctrl == "rate":
            r.w0[i] = w0
        for a in range(m.nu):
            if m.actuator_trnid[a, 0] == r.jid[n]:
                m.actuator_ctrlrange[a] = (-st, st)
        done[g] = (old, (st, w0))
    r.stall_phys, r.w0_phys = phys_st, phys_w0
    if done:
        _install_plant_clip(r)
    return done


def _install_plant_clip(r):
    """The pass-8 honest servo law (stair_test._make_robot.servo_tau) with the clip on r.stall_phys / r.w0_phys; the PI anti-windup
    keeps the controller's r.stall. Saturation stats use the physical stall."""
    import numpy as np
    m = r.m

    def servo_tau(q_ref, qd_ref=None):
        d = r.d
        q = d.qpos[r.qadr]; qd = d.qvel[r.vadr]
        if qd_ref is None:
            qd_ref = np.zeros_like(q)
        e = q_ref - q
        if r.backlash.any():
            hb = 0.5 * r.backlash; e = e - np.clip(e, -hb, hb)
        ki = r.kp * r.ki_ratio
        r.integ = np.clip(r.integ + e * m.opt.timestep, -0.5 * r.stall / np.maximum(ki, 1e-9), 0.5 * r.stall / np.maximum(ki, 1e-9))
        tau = r.kp * e + ki * r.integ + r.kv * qd_ref + r.tau_ff
        tau = tau - r._hmask * r.kv * qd
        r.tau_cmd = tau.copy()
        motoring = tau * qd > 0
        lim = np.where(motoring, r.stall_phys * np.clip(1 - np.abs(qd) / r.w0_phys, 0, 1), r.stall_phys)
        out = np.clip(tau, -lim, lim)
        r.tau_net = out - (1.0 - r._hmask) * r.kv * qd
        sat = np.abs(out) >= 0.99 * r.stall_phys
        r.sat_run = np.where(sat, r.sat_run + m.opt.timestep, 0)
        r.sat_time = np.maximum(r.sat_time, r.sat_run)
        return out
    r.servo_tau = servo_tau


def assert_practice(pv=None, floor=None):
    """Refuse anything held out. pv must be one of eval_sets8.ROBUST + TUNE; floor None (flat) or a FLOOR_TUNE level."""
    import eval_sets8 as E
    if pv is not None:
        ok = {E.key(p) for _, p in E.selection_sets()}
        bad = {E.key(p) for _, p in E.HOLD + E.FRESH}
        k = E.key(pv)
        if k in bad or k not in ok:
            raise ValueError(f"run {pv} is not a practice (ROBUST + TUNE) run: held-out sets are never run here")
    if floor is not None:
        if floor in [f for _, f in E.FLOOR_EVAL] or floor not in [f for _, f in E.FLOOR_TUNE]:
            raise ValueError(f"floor {floor} is not a FLOOR_TUNE practice floor")
    return True


def gait_plan(entry, gait):
    """The pick's planner genes with a speed gait on top. gait keys: L (steady step m), T (step period s, sets t_min = t_max),
    t_ds, b_off, n_ramp, n_steps, l0_frac. v_cap is lifted when L / T is set."""
    g = dict(entry["g"])
    gait = dict(gait or {})
    if "T" in gait:
        T = float(gait.pop("T"))
        t_ds = float(gait.get("t_ds", g.get("t_ds", 0.05)))
        g["t_min"] = g["t_max"] = round(T - t_ds, 4)
        g["v_cap"] = None
    g.update(gait)
    return g


def _robot(size, entry, act, pv, floor, kp_follow, p_over, ctrl="full", alpha=1.0):
    import mujoco
    import dcm_walk as DW
    import stair_test as ST
    import floor_generalization8 as FG
    src = os.path.join(MODELS_DIR, f"clrfull_{size}", f"unit1_{size}.xml")
    e = dict(entry, kneeT=entry["kneeT"] * pv.get("k", 1.0), p=dict(entry["p"], **(p_over or {})))
    r = ST._make_robot(size, src, e, mu=pv.get("mu", 1.0))
    if pv.get("dm"):
        pid = mujoco.mj_name2id(r.m, mujoco.mjtObj.mjOBJ_BODY, "pelvis")
        r.m.body_mass[pid] += pv["dm"] * float(r.m.body_subtreemass[1])
    if floor:
        FG.apply_floor(r.m, floor)
    ov = apply_actuators(r, size, act, kp_follow, ctrl, alpha)
    return r, e, ov


def load_pick(size, results_path=None):
    p = results_path or os.path.join(HERE, "results", "walk_mode_pass8_results.json")
    return json.load(open(p))["picks"]["walk"][size]["A"]


def joint_use(r, log, k0, k1):
    """Per leg joint group over ticks k0..k1: peak |tau| / stall, peak |qd| / w0, peak motoring power / (stall w0 / 4),
    share of ticks at the speed-reduced torque limit (> 97 %)."""
    import numpy as np
    tau = np.array(log["tau"])[k0:k1]; qd = np.array(log["qd"])[k0:k1]
    out = {}
    for g in ("hip_roll", "hip_pitch", "knee", "ankle_pitch", "ankle_roll"):
        ii = [r.idx[f"L_{g}"], r.idx[f"R_{g}"]]
        stv, w0v = getattr(r, "stall_phys", r.stall), getattr(r, "w0_phys", r.w0)
        st, w0 = float(stv[ii[0]]), float(w0v[ii[0]])
        t, v = tau[:, ii], qd[:, ii]
        mot = t * v > 0
        av = st * np.clip(1 - np.abs(v) / w0, 0, 1)
        u = np.where(mot, np.abs(t) / np.maximum(av, 1e-6), np.abs(t) / st)
        pw = np.where(mot, np.abs(t * v), 0.0)
        out[g] = dict(stall_nm=round(st, 2), w0_rad_s=round(w0, 2), peak_nm=round(float(np.abs(t).max()), 2),
                      peak_rad_s=round(float(np.abs(v).max()), 2), peak_w=round(float(pw.max()), 1),
                      torque_use=round(float(np.abs(t).max() / st), 2), speed_use=round(float(np.abs(v).max() / w0), 2),
                      power_use=round(float(pw.max() / (st * w0 / 4.0)), 2), at_limit=round(float((u > 0.97).mean()), 3))
    return out


def binding(use):
    """The joint group with the highest time at its torque-speed limit (ties: highest peak torque use)."""
    return max(use, key=lambda g: (use[g]["at_limit"], use[g]["torque_use"])) if use else None


def run_walk(size, act="current", gait=None, p_over=None, pv=None, floor=None, kp_follow=False, entry=None, clear=True, ctrl="full", alpha=1.0, plan_fn=None):
    """One practice walk. -> dict(strict, fell, sp (m/s, 0 on a fail), sp_raw, v_plan, end_tilt_deg, clear_mm, use, binding)."""
    import numpy as np, mujoco
    import dcm_walk as DW, feas8, gait4 as G4
    pv = dict(pv or dict(seed=0))
    assert_practice(pv, floor)
    entry = entry or load_pick(size)
    entry = dict(entry, g=gait_plan(entry, gait))
    r, e, ov = _robot(size, entry, act, pv, floor, kp_follow, p_over, ctrl, alpha)
    m, d = r.m, r.d
    W = DW.Walker(r, e["p"], seed=pv.get("seed", 0)); W.settle()
    _, _, feet0, _ = r.stand_kinematics()
    hw = abs(float(feet0["L"][0][1]) - float(feet0["R"][0][1]))
    if plan_fn is None:
        steps, info = feas8.plan(float(r.com()[2]), hw, e["g"], SCALE[size])
    else:                                   # an external footstep planner (speed_ctrl.py): same contract as feas8.plan
        steps, info = plan_fn(float(r.com()[2]), hw, e["g"], SCALE[size])
    mg = float(m.body_subtreemass[1]) * 9.80665
    tilts, acc = [], dict(n=0, clear=1e9)
    gid = lambda n: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, n)
    stage = {s: [g_ for g_ in (gid(f"{s}_stage_gear"), gid(f"{s}_stage_plates")) if g_ >= 0] for s in "LR"}
    bn = lambda g_: mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_BODY, m.geom_bodyid[g_]) or ""
    gn = lambda g_: mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, g_) or ""
    other = {s: [g_ for g_ in range(m.ngeom) if bn(g_).startswith(("R" if s == "L" else "L") + "_")
                 and any(k in bn(g_) for k in ("foot", "toe", "shank", "ankle"))
                 and (gn(g_).endswith("_struct") or "_col" in gn(g_) or "_sole_" in gn(g_) or "_stage_" in gn(g_))] for s in "LR"}
    ft = np.zeros(6)

    def tick(t):
        acc["n"] += 1
        tilts.append(float(r.tilt_deg()))
        if clear and acc["n"] % 4 == 0 and d.xmat[1].reshape(3, 3)[2, 2] > math.cos(math.radians(30)):
            for s in "LR":
                for g1 in stage[s]:
                    for g2 in other[s]:
                        acc["clear"] = min(acc["clear"], mujoco.mj_geomDistance(m, d, g1, g2, 0.2, ft))
    err = None
    try:
        log, fell = W.run(steps, t_start=e["p"].get("tstart", 0.4), t_end=STAND_S, on_tick=tick)
        ff = np.array(log["ff"]).sum(1)
        run_ = 0
        for x in ff < 0.3 * mg:
            run_ = run_ + 1 if x else 0
            if run_ >= 10:
                fell = True
    except Exception as ex:                       # a numerical blow-up counts as a fall
        fell, err, log = True, str(ex)[:160], None
    et = round(float(np.mean(tilts[-20:])) if tilts else 99.0, 1)
    out = dict(size=size, act=act, ctrl=ctrl, alpha=alpha, kp_follow=bool(kp_follow), pv=pv, floor=floor, fell=bool(fell), end_tilt_deg=et, v_plan=round(float(info["v_plan"]), 4),
               L=round(float(info.get("L_steady", e["g"]["L"])), 4), T=round(float(info["T_steady"]), 4), n_steps=len(steps),
               clear_mm=round(1000 * acc["clear"], 1) if acc["clear"] < 1e8 else None, overrides=ov, sp_raw=0.0, use={}, binding=None)
    if err:
        out["err"] = err
    if log is not None and len(log["t"]):
        tl = np.array(log["t"]); com = np.array(log["com"])
        lands = [ev[0] for ev in W.events if ev[2] == "land"]
        i0, i1 = G4.steady_window(len(steps), info["n_ramp"])
        if len(lands) > i1:
            a, b = int(np.searchsorted(tl, lands[i0])), int(min(np.searchsorted(tl, lands[i1]), len(tl) - 1))
            if b > a:
                out["sp_raw"] = round(float((com[b, 0] - com[a, 0]) / (tl[b] - tl[a])), 4)
                out["use"] = joint_use(r, log, a, b)
                out["binding"] = binding(out["use"])
    cl_ok = (not clear) or (out["clear_mm"] is not None and out["clear_mm"] >= CLEAR_MM)
    out["strict"] = bool((not out["fell"]) and et <= END_TILT_DEG and cl_ok and out["sp_raw"] > 0)
    out["sp"] = out["sp_raw"] if out["strict"] else 0.0
    return out

# ----------------------------------------------------------------------------------------------------- DRIVERS (practice only)
def _job(a):
    kw = dict(a)
    try:
        o = run_walk(**kw)
    except Exception as ex:
        o = dict(kw, strict=False, fell=True, sp=0.0, sp_raw=0.0, err=str(ex)[:200], use={}, binding=None)
    o["tag"] = kw.get("gait")
    return o


def pool_map(jobs, n=2):
    from multiprocessing import Pool
    with Pool(n) as p:
        return p.map(_job, jobs, chunksize=1)


def practice_runs(which="robust"):
    """'seed0', 'robust' (eval_sets8.ROBUST, 9) or 'select' (ROBUST + TUNE, 19). Never a held-out set."""
    import eval_sets8 as E
    if which == "seed0":
        return [("seed0", dict(seed=0))]
    return list(E.ROBUST) if which == "robust" else list(E.selection_sets())


def ladder_grid(entry, l_f=(1.0, 1.2, 1.4, 1.7, 2.0), t_f=(1.0, 0.9, 0.8)):
    """Speed ladder around a pick: steady step L x l_f, step period (pick's T_steady) x t_f, v_cap lifted."""
    import feas8
    g = entry["g"]
    T0 = float(g["t_min"]) + float(g["t_ds"])
    if g.get("v_cap"):
        T0 = max(T0, float(g["L"]) / float(g["v_cap"]))
    return [dict(L=round(float(g["L"]) * lf, 4), T=round(T0 * tf, 4)) for lf in l_f for tf in t_f]


def summarize(runs):
    """-> passes, of, min speed (0 unless all pass: the pass-8 metric), mean speed (fails 0), seed-0 speed."""
    n = sum(1 for r in runs if r["strict"])
    sp = [r["sp"] for r in runs]
    return dict(passes=n, of=len(runs), min_m_s=round(min(sp), 4) if n == len(runs) and runs else 0.0,
                mean_m_s=round(sum(sp) / max(len(sp), 1), 4))

# Gait genes for the speed search (ranges are relative to the size scale where marked *s): (key, lo, hi, where)
GENES = [("L", 0.05, 0.26, "g*s"), ("T", 0.15, 0.34, "g"), ("t_ds", 0.01, 0.05, "g"), ("n_ramp", 3, 8, "gi"),
         ("lift", 0.02, 0.05, "p*s"), ("swing_shape", 0.0, 0.3, "p"), ("step_gain", 0.6, 1.6, "p"), ("k_xi", 0.8, 2.5, "p"),
         ("lean_per_mps", 0.0, 10.0, "p"), ("e_max", 0.005, 0.03, "p"), ("swing_knee_deg", 10.0, 40.0, "p"),
         ("push_deg", 0.0, 8.0, "p"), ("stab_gait", 0.0, 1.0, "p"), ("tac_ef", 0.5, 2.0, "tac"), ("tac_vf", 0.4, 3.0, "tac"),
         ("kp_hip_roll", 0.5, 1.5, "kp"), ("kp_hip_pitch", 0.5, 1.5, "kp"), ("kp_knee", 0.5, 1.5, "kp"), ("kp_ankle_pitch", 0.4, 1.5, "kp"),
         ("kv_hip_roll", 0.3, 4.0, "kv"), ("kv_hip_pitch", 0.3, 2.0, "kv"), ("kv_knee", 0.3, 2.0, "kv"), ("kv_ankle_pitch", 0.3, 2.0, "kv")]


def genes_of(entry, size):
    """The pick's values of GENES (the search start)."""
    g, p = entry["g"], entry["p"]
    s = SCALE[size]
    T0 = float(g["t_min"]) + float(g["t_ds"])
    if g.get("v_cap"):
        T0 = max(T0, float(g["L"]) / float(g["v_cap"]))
    x = dict(L=float(g["L"]) / s, T=T0, t_ds=float(g["t_ds"]), n_ramp=int(g["n_ramp"]))
    for k, lo, hi, w in GENES:
        if w.startswith("p") and k in p:
            x[k] = float(p[k]) / (s if w == "p*s" else 1.0)
    x["tac_ef"] = float((p.get("tac") or {}).get("ef", 1.0)); x["tac_vf"] = float((p.get("tac") or {}).get("vf", 0.6))
    for j in ("hip_roll", "hip_pitch", "knee", "ankle_pitch"):
        x["kp_" + j] = float((p.get("kp_mult") or {}).get(j, 1.0))
        x["kv_" + j] = float((p.get("kv") or {}).get(j, 1.0))
    for k, lo, hi, w in GENES:
        x.setdefault(k, 0.5 * (lo + hi))
    return x


def decode(x, entry, size, n_steps=18):
    """genes -> (gait, p_over) for run_walk."""
    s = SCALE[size]
    gait = dict(L=round(x["L"] * s, 4), T=round(x["T"], 4), t_ds=round(x["t_ds"], 4), n_ramp=int(round(x["n_ramp"])), n_steps=n_steps)
    p = entry["p"]
    po = {}
    for k, lo, hi, w in GENES:
        if w in ("p", "p*s"):
            po[k] = x[k] * (s if w == "p*s" else 1.0)
    tac = dict(p.get("tac") or {}); tac["ef"] = x["tac_ef"]; tac["vf"] = x["tac_vf"]
    po["tac"] = tac
    kpm = dict(p.get("kp_mult") or {})
    for j in ("hip_roll", "hip_pitch", "knee", "ankle_pitch"):
        kpm[j] = x["kp_" + j]
    po["kp_mult"] = kpm
    kv = dict(p.get("kv") or {})
    for j in ("hip_roll", "hip_pitch", "knee", "ankle_pitch"):
        kv[j] = x["kv_" + j]
    po["kv"] = kv
    return gait, po


def mutate(x, rng, sigma, v_target=None, size="HD"):
    y = dict(x)
    for k, lo, hi, w in GENES:
        if rng.random() < 0.5:
            v = y[k] + rng.gauss(0, sigma * (hi - lo))
            y[k] = min(max(v, lo), hi)
    if v_target:                             # keep the planned speed L / T near v_target (step length or cadence moves)
        L = y["L"] * SCALE[size]
        if rng.random() < 0.5:
            y["T"] = min(max(L / v_target, 0.15), 0.34); y["L"] = v_target * y["T"] / SCALE[size]
        else:
            y["L"] = min(max(v_target * y["T"] / SCALE[size], 0.05), 0.26); y["T"] = min(max(y["L"] * SCALE[size] / v_target, 0.15), 0.34)
    return y


SCREEN = [("seed0", dict(seed=0)), ("seed1", dict(seed=1)), ("friction_x0.7", dict(mu=0.7))]


def score(runs):
    """Robust-first: passes dominate, then the minimum realised speed, then the mean."""
    n = sum(1 for r in runs if r["strict"])
    sp = [r["sp"] for r in runs]
    return n + (min(sp) if n == len(runs) else 0.0) + 0.1 * sum(sp) / len(sp)


def search(size, act="2030", v_levels=(0.35, 0.5, 0.7, 0.9, 1.05, 1.2, 1.3, 1.4), pop=6, gens=2, jobs=2, seed=1, ctrl="plant",
           start=None, log=None, save=None):
    """Speed curriculum: at each planned-speed level, pop candidates x gens generations, mutated from the best so far with
    L / T pinned near the level (the planner ask is raised toward 1.4 m/s; the realised speed is what is scored).
    Screened on SCREEN (3 ROBUST runs, flat floor). Practice only. -> list of per-level bests."""
    import random
    rng = random.Random(seed)
    entry = load_pick(size)
    best = dict(start or genes_of(entry, size))
    out = []
    for v in v_levels:
        lvl_best, lvl_score, lvl_runs = None, -1.0, None
        cand = [mutate(best, rng, 0.0, v, size)] + [mutate(best, rng, 0.15, v, size) for _ in range(pop - 1)]
        for gen in range(gens):
            jl = []
            for x in cand:
                gait, po = decode(x, entry, size)
                for _, pv in SCREEN:
                    jl.append(dict(size=size, act=act, gait=gait, p_over=po, pv=pv, ctrl=ctrl))
            res = pool_map(jl, jobs)
            for i, x in enumerate(cand):
                rr = res[i * len(SCREEN):(i + 1) * len(SCREEN)]
                sc = score(rr)
                if sc > lvl_score:
                    lvl_best, lvl_score, lvl_runs = x, sc, rr
            if log:
                print(size, act, v, gen, round(lvl_score, 3), [round(r["sp"], 3) for r in lvl_runs], flush=True, file=log)
            cand = [lvl_best] + [mutate(lvl_best, rng, 0.08 / (gen + 1), v if rng.random() < 0.7 else None, size) for _ in range(pop - 1)]
        out.append(dict(v_level=v, score=round(lvl_score, 4), genes=lvl_best,
                        screen=[dict(pv=r["pv"], strict=r["strict"], sp=r["sp"], binding=r.get("binding")) for r in lvl_runs]))
        if save:                              # progress to disk after every level (the box is loaded; runs get interrupted)
            with open(save, "a") as fh:
                fh.write(json.dumps(dict(size=size, act=act, ctrl=ctrl, **out[-1])) + "\n")
        if lvl_score >= len(SCREEN):          # all screen runs passed: climb from here
            best = lvl_best
        else:
            break
    return out


def search_cont(size, act="2030", alphas=(0.25, 0.5, 0.75, 1.0), pop=6, gens=2, jobs=2, seed=1, ctrl="plant", start=None, log=None, save=None):
    """Actuator continuation at the pick's own gait: retune the gains / gait genes at each alpha step from the last passing
    genes, so the knife-edge pass-8 controller is carried across to the 2030 set. -> (genes at the last passing alpha, alpha)."""
    import random
    rng = random.Random(seed)
    entry = load_pick(size)
    best = dict(start or genes_of(entry, size))
    reached = 0.0
    for a in alphas:
        lb, ls, lr = None, -1.0, None
        cand = [dict(best)] + [mutate(best, rng, 0.1, None, size) for _ in range(pop - 1)]
        for gen in range(gens):
            jl = []
            for x in cand:
                gait, po = decode(x, entry, size)
                for _, pv in SCREEN:
                    jl.append(dict(size=size, act=act, gait=gait, p_over=po, pv=pv, ctrl=ctrl, alpha=a))
            res = pool_map(jl, jobs)
            for i, x in enumerate(cand):
                rr = res[i * len(SCREEN):(i + 1) * len(SCREEN)]
                sc = score(rr)
                if sc > ls:
                    lb, ls, lr = x, sc, rr
            if log:
                print(size, act, "alpha", a, gen, round(ls, 3), [round(r["sp"], 3) for r in lr], flush=True, file=log)
            if ls >= len(SCREEN):
                break
            cand = [lb] + [mutate(lb, rng, 0.06, None, size) for _ in range(pop - 1)]
        if save:
            with open(save, "a") as fh:
                fh.write(json.dumps(dict(size=size, act=act, ctrl=ctrl, alpha=a, score=round(ls, 4), genes=lb,
                                         screen=[dict(pv=r["pv"], strict=r["strict"], sp=r["sp"]) for r in lr])) + "\n")
        if ls >= len(SCREEN) - 1:          # 2 of 3 screen runs: carry on (the next step retunes)
            best, reached = lb, a
        else:
            break
    return best, reached


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", default="HD"); ap.add_argument("--act", default="current", choices=ACT_SETS)
    ap.add_argument("--gait", default="{}"); ap.add_argument("--p", default="{}"); ap.add_argument("--pv", default='{"seed": 0}')
    a = ap.parse_args()
    o = run_walk(a.size, a.act, json.loads(a.gait), json.loads(a.p), json.loads(a.pv))
    print(json.dumps({k: o[k] for k in ("size", "act", "strict", "fell", "sp", "sp_raw", "v_plan", "end_tilt_deg", "clear_mm", "binding")}))
