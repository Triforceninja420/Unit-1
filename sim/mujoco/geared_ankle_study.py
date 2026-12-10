"""Geared-ankle walking study and dorsiflexion sensitivity (a NEW study; it imports the existing walking sim and controller
and changes none of their files, none of the design files).

Why: the step 5 audit found walking is ankle-torque limited at every size (stock STS3250 pitch peaks 4.7-6.0 N.m against its
4.903 N.m stall at HD-M, L and HD, RMS 2.38-2.61 N.m against 1.569 rated; docs/sim/SIM_STEP5.md), and the 2.5:1 stage of
docs/mechanical/ANKLE_STAGE.md (12.26 N.m stall, 3.92 N.m continuous ideal; 3.14 rad/s no-load; +0.374 kg per leg) has never been run in
walking. Separately squat and bend-to-floor fail at every size at the ankle's -20 deg dorsiflexion stop.

Two parts, both SIM ESTIMATES (MuJoCo 1 ms, realistic sensing, balance controller of balance.py, gait of walk_study.py):

  basic   Basic tier (basic_tier.py, all six movements) with the ankle actuator swapped for the geared stage. The model is the
          one build_model.py already builds with --ankle geared (stall, no-load speed, reflected inertia, backlash and
          the 2 x 187 g per leg stage mass come from servos.py / ANKLE_STAGE.md). The gait setting is searched again for the
          geared model (walk_study.py as written, run as a subprocess, then re-validated here) because the stock setting was
          tuned for the stock ankle. Loads are measured on the validation runs (seeds 0-2, mid and high mass).
  dorsi   Squat (intermediate_tier.squat_depth) and bend to the floor (intermediate_tier.bend_to_floor) with the ankle
          dorsiflexion stop opened from the design's 20 deg to 30 and 35 deg (and 60 deg as a diagnostic that finds the minimum
          needed). Sensitivity only: the model's joint range is edited in memory after the model is loaded; no design file,
          model file or joint-stop JSON is changed.

    python sim/mujoco/geared_ankle_study.py basic --size HD-M --walk-json walk_geared.json --out DIR [--tag geared]
    python sim/mujoco/geared_ankle_study.py loads --size HD-M --walk-json walk_geared.json --out DIR
    python sim/mujoco/geared_ankle_study.py dorsi --size HD-M --out DIR --tag geared
    python sim/mujoco/geared_ankle_study.py report --results sim/mujoco/results/geared_ankle_results.json

The tree must hold the matching models (build_model.py --ankle geared --stage-eff 1.0 for the 12.26 / 3.92 N.m ideal numbers,
--stage-eff 0.95 for the efficiency-included 11.65 / 3.73 N.m, --ankle stock for the control)."""
import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SIZES = ("S", "HD-S", "M", "HD-M", "L", "HD")
SWING_END_BAR = dict(zip(SIZES, (770, 742, 718, 695, 675, 675)))   # deg/s, Craig 2026-12-10 12:10 AM PT (bom/swing_speed_bar.py)
H_HUMAN_MM = 1740.0
SIZE_H_MM = {"S": 449, "HD-S": 483, "M": 516, "HD-M": 550, "L": 584, "HD": 584}   # model height, mm (unit1_<size>.meta.json H_mm; checked by the test)
# Dorsiflexion the ankle CAD can allow, per size, copied from docs/DECISIONS.md "2026-12-10, about 2 AM PT - Ankle: dorsiflexion headroom"
# (bom/ankle_dorsi_stage.py, CAD bisection; the plug keep-out that limits the range is an ESTIMATE there).
CAD_DORSI_MECH_MAX_DEG = {"S": 27.5, "HD-S": 25.0, "M": 27.0, "HD-M": 24.5, "L": 26.5, "HD": 24.0}
CAD_DORSI_SAFE_STOP_DEG = {"S": 23.1, "HD-S": 20.6, "M": 22.6, "HD-M": 20.1, "L": 22.1, "HD": 20.0}
STOPS_DEG = (20.0, 30.0, 35.0, 60.0)    # 20 = the design stop (control), 30 / 35 = the asked sensitivity, 60 = diagnostic
KNEE_PEAK_NM, KNEE_RATED_NM = 7.0, 2.5   # AK45-10, servos.py
STS3250_STALL, STS3250_RATED = 4.903, 1.569
GEAR_RATIO = 2.5
# the ideal numbers the audit brief quotes (docs/DECISIONS.md around line 545): stall and continuous x 2.5, efficiency 1.0
IDEAL_STALL, IDEAL_CONT = 12.26, 3.92


def ratings(ankle, eff=1.0):
    """(stall, continuous) N.m at the ankle joint for the model that was built."""
    if ankle == "stock":
        return STS3250_STALL, STS3250_RATED
    return STS3250_STALL * GEAR_RATIO * eff, STS3250_RATED * GEAR_RATIO * eff


class Recorder:
    """Wraps gait.execute (imported, not edited) to keep the logs of every run the tier functions make."""

    def __init__(self):
        import gait
        self.gait, self.orig, self.runs = gait, gait.execute, []
        outer = self

        def wrapped(*a, **k):
            out = outer.orig(*a, **k)
            outer.runs.append(out)
            return out
        gait.execute = wrapped

    def close(self):
        self.gait.execute = self.orig


def _names(size, case="mid"):
    meta = json.load(open(os.path.join(HERE, f"unit1_{size}{'' if case == 'mid' else '_' + case}.meta.json")))
    return [a["joint"] for a in meta["actuators"]], meta


def walk_loads(size, setting, cases=("mid", "high"), seeds=(0, 1, 2)):
    """Re-run one walk setting (the six validation runs of walk_study.py) and measure the loads the walk study does not
    keep: ankle and knee peak and RMS, peak joint speed, per leg. Returns one dict per run and the worst over runs."""
    import numpy as np
    import walk_study as W
    rec = Recorder()
    rows = []
    try:
        for case in cases:
            names, meta = _names(size, case)
            idx = {n: i for i, n in enumerate(names)}
            for sd in seeds:
                n0 = len(rec.runs)
                w = W.walk(size, case, setting["frac"], setting["t_ss"], setting["t_ds"], seed=sd, zin=setting["zin"], damp=setting["damp"])
                log = rec.runs[n0][0]
                tau = np.asarray(log["tau"])
                qd = np.asarray(log["qd"])
                t = np.asarray(log["t"]) - log["t"][0]
                sel = t >= 1.0
                ap = [idx[f"{s}_ankle_pitch"] for s in "LR"]
                ar = [idx[f"{s}_ankle_roll"] for s in "LR"]
                kn = [idx[f"{s}_knee"] for s in "LR"]
                rms = lambda cols: float(np.sqrt((tau[sel][:, cols] ** 2).mean(0)).max())   # noqa: E731
                rows.append(dict(
                    size=size, case=case, seed=sd, fell=bool(w["fell"]), completed_steps=int(w["completed_steps"]),
                    planned_steps=int(w["planned_steps"]), speed_m_s=float(w["mean_speed_m_s"]), mass_kg=float(w["mass_kg"]),
                    H_mm=float(w["H_mm"]), ankle_pitch_peak=float(np.abs(tau[sel][:, ap]).max()), ankle_pitch_rms=rms(ap),
                    ankle_roll_peak=float(np.abs(tau[sel][:, ar]).max()), ankle_roll_rms=rms(ar),
                    ankle_pitch_speed_peak_rad_s=float(np.abs(qd[sel][:, ap]).max()),
                    knee_peak=float(np.abs(tau[sel][:, kn]).max()), knee_rms=rms(kn),
                    knee_speed_peak_deg_s=float(np.degrees(np.abs(qd[:, kn]).max()))))
    finally:
        rec.close()
    worst = {}
    for k in ("ankle_pitch_peak", "ankle_pitch_rms", "ankle_roll_peak", "ankle_roll_rms", "ankle_pitch_speed_peak_rad_s", "knee_peak", "knee_rms", "knee_speed_peak_deg_s", "mass_kg"):
        worst[k] = max(r[k] for r in rows)
    done = [r for r in rows if not r["fell"] and r["completed_steps"] == r["planned_steps"]]
    worst["runs_completed"] = f"{len(done)} of {len(rows)}"
    worst["speed_min_m_s"] = min((r["speed_m_s"] for r in done), default=0.0)
    worst["speed_mean_m_s"] = float(sum(r["speed_m_s"] for r in done) / len(done)) if done else 0.0
    worst["H_mm"] = rows[0]["H_mm"]
    return dict(rows=rows, worst=worst)


def slow_walk_bar(H_mm):
    return 0.95 * math.sqrt(H_mm / H_HUMAN_MM)


def basic(size, walk_json, out, mass_case="mid"):
    """The Basic tier of basic_tier.py (six movements) with this tree's model, the gait setting of walk_json for this size.
    Results go to `out` (basic_results_<size>.json / .md, basic_verdicts_<size>.json); the files in sim/mujoco are not touched."""
    import basic_report
    import basic_tier as B
    from harness import Robot
    os.makedirs(out, exist_ok=True)
    res_all = json.load(open(walk_json))["result"]
    setting = res_all.get(size)
    used = "walk_json"
    if setting is None:   # no setting completed all six runs: fall back to the repo's stock setting, and say so
        setting = json.load(open(os.path.join(HERE, "results", "walk_study.json")))["result"][size]
        used = "walk_study.json (stock setting; the geared search found no setting that completed six runs)"
    B.MODE = "balance"
    B.walk_setting = lambda sz: setting
    r = Robot(size, mass_case)
    res = dict(size=size, mass_case=mass_case, controller="balance.py + walk setting of " + used, walk_setting=setting)
    for name, fn in (("quiet_standing", B.quiet_standing), ("weight_shift", B.weight_shift), ("slow_walk", B.slow_walk),
                     ("turn_in_place_90", B.turn_in_place), ("forward_reach", B.forward_reach), ("arm_swing", B.arm_swing)):
        res[name] = fn(r)
        print(size, name, "done", flush=True)
    src = os.path.join(out, f"basic_results_{size}.json")
    json.dump(res, open(src, "w"), indent=1, default=float)
    # basic_report writes next to its HERE and reads the model meta from there: point it at `out`
    meta_src = os.path.join(HERE, f"unit1_{size}.meta.json")
    meta_dst = os.path.join(out, f"unit1_{size}.meta.json")
    if os.path.lexists(meta_dst):
        os.remove(meta_dst)
    os.symlink(meta_src, meta_dst)
    basic_report.HERE = out
    basic_report.main(os.path.basename(src))
    return res


def _bend_flat(r, smoke=False):
    """intermediate_tier.bend_to_floor with ONE change: the ankle reference follows the hip and knee so the foot stays flat
    (q_ankle = -(q_hip + q_knee), the model's flat-foot rule). The original scripts the hip and knee only, leaves the ankle at
    its stance angle and so tips the robot over its ankle whatever the stop. A NEW function here; the original is untouched."""
    import numpy as np
    import basic_tier as B
    import gait
    import intermediate_tier as IM
    import metrics
    hand = r.body("R_hand")
    best = dict(hip_flex_deg=0.0, hand_height_m=None)
    for lean in np.arange(10.0, 121.0, 10.0):
        B.settle(r)

        def extra(i, q, lean=lean):
            f = min(1.0, max(0.0, (i * 0.01 - 0.5) / 2.0))
            for s in "LR":
                ih, ik, ia = r.idx[f"{s}_hip_pitch"], r.idx[f"{s}_knee"], r.idx[f"{s}_ankle_pitch"]
                q[ih] += -math.radians(lean) * f
                q[ik] += math.radians(20.0) * f
                qh = max(q[ih], r.lo[ih])
                q[ia] = -(qh + min(q[ik], r.hi[ik]))
            return q
        log, fell = IM._run(r, gait.hold_plan(r, 5.0), extra=extra)
        if fell:
            best["fell_at_hip_flex_deg"] = float(lean)
            break
        best = dict(hip_flex_deg=float(lean), hand_height_m=float(r.d.xpos[hand][2]))
    return best


def dorsi_case(size, stop_deg, test, mass_case="mid"):
    """One squat / rise / bend run set with the ankle-pitch dorsiflexion stop at stop_deg. test: squat, rise, bend (the original
    tier function) or bend_flat (the same with the foot kept flat). Returns how far it got, the dorsiflexion the last completed
    run used, and the hip flexion actually reached (the hip's own stop clips the scripted lean)."""
    import numpy as np
    import basic_tier as B
    import intermediate_tier as IM
    from baselines import INTERMEDIATE
    from harness import Robot
    B.MODE = "balance"
    r = Robot(size, mass_case)
    for s in "LR":
        j = r.idx[f"{s}_ankle_pitch"]
        r.lo[j] = -math.radians(stop_deg)
        r.m.jnt_range[r.jid[f"{s}_ankle_pitch"], 0] = -math.radians(stop_deg)
    rec = Recorder()
    try:
        fn = dict(squat=IM.squat_depth, rise=IM.rise_from_squat, bend=IM.bend_to_floor, bend_flat=_bend_flat)[test]
        out = fn(r)
        runs = rec.runs
    finally:
        rec.close()
    names = r.names
    ia = [names.index(f"{s}_ankle_pitch") for s in "LR"]
    ik = [names.index(f"{s}_knee") for s in "LR"]
    ih = [names.index(f"{s}_hip_pitch") for s in "LR"]
    per_run = []
    for log, fell in runs:
        q = np.asarray(log["q"])
        per_run.append(dict(fell=bool(fell), min_ankle_pitch_deg=float(np.degrees(q[:, ia].min())),
                            max_knee_flex_deg=float(np.degrees(q[:, ik].max())), max_hip_flex_deg=float(-np.degrees(q[:, ih].min())),
                            ankle_peak_torque_nm=float(np.abs(np.asarray(log["tau"])[:, ia]).max())))
    out = {k: v for k, v in out.items() if k != "load"} if isinstance(out, dict) else out   # per-joint load tables are large
    good = [p for p in per_run if not p["fell"]]
    last = good[-1] if good else None
    bad = [p for p in per_run if p["fell"]]
    knee_lim = math.degrees(float(r.hi[r.idx["L_knee"]]))
    res = dict(size=size, test=test, stop_deg=stop_deg, result=out, runs=per_run, knee_limit_deg=knee_lim,
               hip_limit_deg=-math.degrees(float(r.lo[r.idx["L_hip_pitch"]])),
               fell_run_dorsiflexion_deg=(-bad[0]["min_ankle_pitch_deg"] if bad else None),
               fell_run_knee_flex_deg=(bad[0]["max_knee_flex_deg"] if bad else None),
               dorsiflexion_used_deg=(-last["min_ankle_pitch_deg"] if last else None),
               hip_flex_reached_deg=(last["max_hip_flex_deg"] if last else None),
               at_stop=bool(last and -last["min_ankle_pitch_deg"] >= stop_deg - 1.0))
    if test == "squat":
        res["reached"], res["target"] = float(out.get("knee_flex_deg", 0.0)), knee_lim - 2.0
        res["complete"] = bool(res["reached"] >= res["target"])
    elif test == "rise":
        k = r.meta["H_mm"] / H_HUMAN_MM
        res["reached"] = out.get("fastest_rise_s")
        res["target"] = INTERMEDIATE["rise_from_squat"]["value"] * math.sqrt(k)
        res["complete"] = bool(res["reached"] is not None and res["reached"] <= res["target"])
    else:
        res["reached"], res["target"] = float(out.get("hip_flex_deg", 0.0)), 120.0
        res["complete"] = bool(res["reached"] >= res["target"])
    return res


def _static_setup(size, mass_case="mid"):
    import numpy as np
    import mujoco
    import balance as B
    from harness import Robot
    r = Robot(size, mass_case)
    m = r.m
    g0 = r.foot_col[0]
    heel, mtp = float(m.geom_pos[g0][0] - m.geom_size[g0][0]), float(m.geom_pos[g0][0] + m.geom_size[g0][0])
    return r, heel, mtp, B.MARGIN


def _com_x_over_ankle(r, p, q_hip, q_knee, q_ankle):
    """Sagittal static pose, both legs alike, arms hanging, every other joint at zero. Pelvis pitched p rad (+ = trunk leaning
    forward), hip / knee / ankle pitch angles as given (the model's convention: the three sum to -p for a flat foot). Returns the
    CoM x relative to the ankle axis (m, + forward) and the flat-foot residual (rad)."""
    import numpy as np
    import mujoco
    d = r.k
    d.qpos[:] = 0.0
    d.qpos[3:7] = [math.cos(p / 2), 0.0, math.sin(p / 2), 0.0]
    for s in "LR":
        d.qpos[r.qadr[r.idx[f"{s}_hip_pitch"]]] = q_hip
        d.qpos[r.qadr[r.idx[f"{s}_knee"]]] = q_knee
        d.qpos[r.qadr[r.idx[f"{s}_ankle_pitch"]]] = q_ankle
    mujoco.mj_kinematics(r.m, d)
    mujoco.mj_comPos(r.m, d)
    com = d.subtree_com[1]
    ank = d.xpos[r.body("L_foot")]
    Rf = d.xmat[r.body("L_foot")].reshape(3, 3)
    foot_pitch = math.atan2(-Rf[2, 0], Rf[0, 0])
    return float(com[0] - ank[0]), float(foot_pitch)


def static_min_dorsiflexion(size, test, knee_deg=None, hip_flex_deg=None, mass_case="mid", hip_free=False, hip_limit_deg=None):
    """GEOMETRY / STATIC-BALANCE estimate (not a dynamic sim run): the smallest ankle dorsiflexion a (deg, foot flat) at which the
    whole-body CoM can sit over the foot with the pose given, with the balance controller's own support-box margin
    (heel + 0.125 span to MTP - 0.125 span; balance.py MARGIN 0.25) and the model's hip range.
      squat: knee flexion knee_deg, pelvis free to move back and the trunk free to lean (hip within its soft range), arms hanging.
      bend : hip flexion hip_flex_deg (total, from the straight leg) and the stance knee + 20 deg as intermediate_tier.bend_to_floor,
             trunk lean follows from the flat foot (p = h - k + a).
    hip_free=True ignores the hip's soft range (a hypothetical: what the ankle would need if the hip could flex as far as the pose asks).
    Returns dict(min_deg or None, ...); None = no ankle angle up to 70 deg works (or the pose is outside the joint range)."""
    import numpy as np
    r, heel, mtp, margin = _static_setup(size, mass_case)
    span = mtp - heel
    lo, hi = heel + margin * span * 0.5, mtp - margin * span * 0.5
    hip_lo, hip_hi = float(r.lo[r.idx["L_hip_pitch"]]), float(r.hi[r.idx["L_hip_pitch"]])
    if hip_limit_deg is not None:
        hip_lo = -math.radians(hip_limit_deg)
    knee_hi = float(r.hi[r.idx["L_knee"]])
    best = dict(min_deg=None, min_deg_no_margin=None)
    k_stance = float(r.q_stand[r.idx["L_knee"]])
    for a_deg in np.arange(0.0, 70.01, 0.5):
        qa = -math.radians(a_deg)
        if test == "squat":
            qk = math.radians(knee_deg)
            if qk > knee_hi + 1e-9:
                return dict(min_deg=None, min_deg_no_margin=None, note="knee beyond its range")
            ok = ok2 = False
            for p_deg in np.arange(-20.0, 95.01, 1.0):
                p = math.radians(p_deg)
                qh = -(p + qk + qa)
                if not hip_free and not (hip_lo - 1e-9 <= qh <= hip_hi + 1e-9):
                    continue
                cx, _ = _com_x_over_ankle(r, p, qh, qk, qa)
                ok2 = ok2 or (heel <= cx <= mtp)
                if lo <= cx <= hi:
                    ok = True
                    break
        else:
            qk = k_stance + math.radians(20.0)
            qh = -math.radians(hip_flex_deg)
            p = -(qh + qk + qa)
            if not hip_free and not (hip_lo - 1e-9 <= qh <= hip_hi + 1e-9):
                return dict(min_deg=None, min_deg_no_margin=None, note="hip flexion beyond its range")
            cx, _ = _com_x_over_ankle(r, p, qh, qk, qa)
            ok, ok2 = (lo <= cx <= hi), (heel <= cx <= mtp)
        if ok and best["min_deg"] is None:
            best["min_deg"] = float(a_deg)
        if ok2 and best["min_deg_no_margin"] is None:
            best["min_deg_no_margin"] = float(a_deg)
        if best["min_deg"] is not None and best["min_deg_no_margin"] is not None:
            break
    best.update(support_x_mm=[heel * 1000, mtp * 1000], margin_box_mm=[lo * 1000, hi * 1000], hip_range_deg=[math.degrees(hip_lo), math.degrees(hip_hi)])
    return best


def best_pose(size, test, stop_deg, knee_deg=None, hip_flex_deg=None, mass_case="mid"):
    """A statically balanced pose for the test with the ankle dorsiflexion at most stop_deg: of the feasible (ankle, trunk lean)
    pairs the one whose CoM sits closest to the middle of the balance controller's support box. None when none is feasible.
    Returns dict(a_deg, p_deg, q_hip, q_knee, q_ankle) (radians for the q's), same pose for both legs."""
    import numpy as np
    r, heel, mtp, margin = _static_setup(size, mass_case)
    span = mtp - heel
    lo, hi = heel + margin * span * 0.5, mtp - margin * span * 0.5
    mid = 0.5 * (lo + hi)
    hip_lo, hip_hi = float(r.lo[r.idx["L_hip_pitch"]]), float(r.hi[r.idx["L_hip_pitch"]])
    best = None
    for a_deg in np.arange(0.0, stop_deg - 1.0 + 1e-9, 0.5):    # 1 deg inside the stop, so the stop is not the thing held
        qa = -math.radians(a_deg)
        if test == "squat":
            qk = math.radians(knee_deg)
            ps = np.arange(-20.0, 95.01, 1.0)
        else:
            qk = float(r.q_stand[r.idx["L_knee"]]) + math.radians(20.0)
            ps = [None]
        for p_deg in ps:
            if test == "squat":
                p = math.radians(p_deg)
                qh = -(p + qk + qa)
            else:
                qh = -math.radians(hip_flex_deg)
                p = -(qh + qk + qa)
            if not (hip_lo - 1e-9 <= qh <= hip_hi + 1e-9):
                continue
            cx, _ = _com_x_over_ankle(r, p, qh, qk, qa)
            if lo <= cx <= hi:
                sc = abs(cx - mid)
                if best is None or sc < best[0]:
                    best = (sc, dict(a_deg=float(a_deg), p_deg=float(math.degrees(p)), q_hip=qh, q_knee=qk, q_ankle=qa, com_x_mm=cx * 1000))
    return None if best is None else best[1]


def pose_path(size, test, stop_deg, target, n=8):
    """Statically balanced poses from near the stance to the target (knee flexion for the squat, hip flexion for the bend), each
    with dorsiflexion within the stop. None if any pose on the way has no balanced solution within the stop."""
    import numpy as np
    r, _, _, _ = _static_setup(size)
    start = (math.degrees(float(r.q_stand[r.idx["L_knee"]])) if test == "squat" else math.degrees(-float(r.q_stand[r.idx["L_hip_pitch"]])))
    out = []
    for v in np.linspace(start, target, n + 1)[1:]:
        p = best_pose(size, test, stop_deg, knee_deg=float(v)) if test == "squat" else best_pose(size, "bend", stop_deg, hip_flex_deg=float(v))
        if p is None:
            return None
        out.append(p)
    return out


def pose_run(size, stop_deg, path, t_down=3.0, t_hold=2.0, t_up=None, mass_case="mid"):
    """Dynamic check of a statically balanced pose (sim, balance controller in the loop): the leg joints are driven from the stance
    to the pose over t_down seconds (cosine ramp), held t_hold s, then (if t_up) driven back in t_up s. The ankle stop is set to
    stop_deg in memory. Returns dict(fell, knee_flex_deg, dorsiflexion_deg, hip_flex_deg, ankle_peak_nm)."""
    import numpy as np
    import basic_tier as B
    import gait
    import intermediate_tier as IM
    from harness import Robot
    B.MODE = "balance"
    r = Robot(size, mass_case)
    for s in "LR":
        r.lo[r.idx[f"{s}_ankle_pitch"]] = -math.radians(stop_deg)
        r.m.jnt_range[r.jid[f"{s}_ankle_pitch"], 0] = -math.radians(stop_deg)
    B.settle(r)
    T = 0.5 + t_down + t_hold + (t_up or 0.0) + 1.0
    q0 = {k: float(r.q_stand[r.idx[f"L_{k}"]]) for k in ("hip_pitch", "knee", "ankle_pitch")}
    path = path if isinstance(path, list) else [path]
    # the path: stance, then the statically balanced poses in order (a CoM-aware route, not a straight line in joint space)
    wp = [q0] + [dict(hip_pitch=p["q_hip"], knee=p["q_knee"], ankle_pitch=p["q_ankle"]) for p in path]

    def frac(t):
        t -= 0.5
        if t <= 0:
            return 0.0
        if t < t_down:
            return 0.5 - 0.5 * math.cos(math.pi * t / t_down)
        if t < t_down + t_hold or not t_up:
            return 1.0
        u = (t - t_down - t_hold) / t_up
        return 1.0 if u <= 0 else (0.5 + 0.5 * math.cos(math.pi * min(u, 1.0)))

    def extra(i, q):
        f = frac(i * 0.01) * (len(wp) - 1)
        j = min(int(f), len(wp) - 2)
        u = f - j
        for s in "LR":
            for k in q0:
                q[r.idx[f"{s}_{k}"]] = wp[j][k] + u * (wp[j + 1][k] - wp[j][k])
        return q
    rec = Recorder()
    try:
        log, fell = IM._run(r, gait.hold_plan(r, T), extra=extra)
    finally:
        rec.close()
    q = np.asarray(log["q"])
    ia, ik, ih = (r.idx[f"L_{k}"] for k in ("ankle_pitch", "knee", "hip_pitch"))
    return dict(fell=bool(fell), knee_flex_deg=float(np.degrees(q[:, ik].max())), dorsiflexion_deg=float(-np.degrees(q[:, ia].min())),
                hip_flex_deg=float(-np.degrees(q[:, ih].min())), ankle_peak_nm=float(np.abs(np.asarray(log["tau"])[:, [ia, r.idx["R_ankle_pitch"]]]).max()),
                duration_s=float(log["t"][-1] - log["t"][0]), planned_s=T)


def pose_study(size, stop_deg):
    """Per stop: the deepest squat (knee flexion, 5 deg steps from 40) whose statically balanced pose exists with dorsiflexion within
    the stop AND that the sim holds 2 s; the largest hip flexion of the bend (hip stop or 120, 5 deg steps) the same way; the fastest
    rise (4 / 3 / 2 / 1.5 / 1.1 / 0.8 s) from the squat pose of 90 deg knee flexion (or the deepest if less)."""
    from baselines import INTERMEDIATE
    import numpy as np
    r, _, _, _ = _static_setup(size)
    knee_lim = math.degrees(float(r.hi[r.idx["L_knee"]]))
    hip_lim = -math.degrees(float(r.lo[r.idx["L_hip_pitch"]]))
    out = dict(size=size, stop_deg=stop_deg, squat=dict(static_max_knee_deg=None, held_knee_deg=None), bend=dict(static_max_hip_deg=None, held_hip_deg=None),
               rise=dict(from_knee_deg=None, fastest_s=None, tried={}))
    for k in np.arange(knee_lim - 2.0, 39.0, -5.0):
        pose = pose_path(size, "squat", stop_deg, float(k))
        if pose is None:
            continue
        if out["squat"]["static_max_knee_deg"] is None:
            out["squat"]["static_max_knee_deg"] = float(k)
        res = pose_run(size, stop_deg, pose)
        out["squat"].setdefault("runs", []).append(dict(target_knee_deg=float(k), pose=pose[-1], **res))
        if not res["fell"]:
            out["squat"]["held_knee_deg"] = float(k)
            break
    for h in np.arange(min(120.0, hip_lim), 9.0, -5.0):
        pose = pose_path(size, "bend", stop_deg, float(h))
        if pose is None:
            continue
        if out["bend"]["static_max_hip_deg"] is None:
            out["bend"]["static_max_hip_deg"] = float(h)
        res = pose_run(size, stop_deg, pose, t_hold=2.0)
        out["bend"].setdefault("runs", []).append(dict(target_hip_flex_deg=float(h), pose=pose[-1], **res))
        if not res["fell"]:
            out["bend"]["held_hip_deg"] = float(h)
            break
    kr = min(90.0, out["squat"]["held_knee_deg"] or 0.0)
    if kr >= 40.0:
        pose = pose_path(size, "squat", stop_deg, kr)
        out["rise"]["from_knee_deg"] = kr
        for T_up in (4.0, 3.0, 2.0, 1.5, 1.1, 0.8):
            res = pose_run(size, stop_deg, pose, t_down=2.0, t_hold=1.0, t_up=T_up)
            out["rise"]["tried"][str(T_up)] = res
            if res["fell"]:
                break
            out["rise"]["fastest_s"] = T_up
    k_ = r.meta["H_mm"] / H_HUMAN_MM
    out["rise"]["bar_s"] = INTERMEDIATE["rise_from_squat"]["value"] * math.sqrt(k_)
    out["knee_limit_deg"], out["hip_limit_deg"] = knee_lim, hip_lim
    return out


def static_table(size):
    """Static minimum dorsiflexion for the squat at knee flexion 90 / 120 / the model's knee limit, and for the bend at the hip's
    soft limit and at the 120 deg bar (hypothetical: the hip stop is 92 deg or so)."""
    r, _, _, _ = _static_setup(size)
    hip_lim = -math.degrees(float(r.lo[r.idx["L_hip_pitch"]]))
    knee_lim = math.degrees(float(r.hi[r.idx["L_knee"]]))
    out = dict(size=size, hip_flexion_limit_deg=hip_lim, knee_limit_deg=knee_lim, squat={}, squat_hip_free={}, bend={}, bend_hip_free={}, squat_vs_hip_limit={})
    for hl in (hip_lim, 100.0, 110.0, 120.0, 130.0):
        out["squat_vs_hip_limit"][f"{hl:.0f}"] = static_min_dorsiflexion(size, "squat", knee_deg=knee_lim, hip_limit_deg=hl)["min_deg"]
    for k in (90.0, 120.0, knee_lim):
        out["squat"][f"{k:.0f}"] = static_min_dorsiflexion(size, "squat", knee_deg=k)
        out["squat_hip_free"][f"{k:.0f}"] = static_min_dorsiflexion(size, "squat", knee_deg=k, hip_free=True)
    for h in (hip_lim, 120.0):
        out["bend"][f"{h:.0f}"] = static_min_dorsiflexion(size, "bend", hip_flex_deg=h)
        out["bend_hip_free"][f"{h:.0f}"] = static_min_dorsiflexion(size, "bend", hip_flex_deg=h, hip_free=True)
    return out


def squat_depth_table(size):
    """Static minimum dorsiflexion (hip as built, margin criterion) for the squat at knee flexion 40..135 deg in 5 deg steps, so the
    deepest squat a given stop allows can be read off. Geometry, not a sim run."""
    out = {}
    for k in range(40, 136, 5):
        out[str(k)] = static_min_dorsiflexion(size, "squat", knee_deg=float(k))["min_deg"]
    return dict(size=size, min_deg_by_knee=out)


def dorsi(size, out_dir, tag, stops=STOPS_DEG):
    os.makedirs(out_dir, exist_ok=True)
    rows = []
    for test in ("squat", "rise", "bend", "bend_flat"):
        for st in stops:
            rows.append(dorsi_case(size, st, test))
            print(size, test, st, rows[-1]["reached"], rows[-1]["complete"], flush=True)
    out = dict(size=size, tag=tag, runs=rows, static=static_table(size), pose=[pose_study(size, st) for st in stops])
    json.dump(out, open(os.path.join(out_dir, f"dorsi_{tag}_{size}.json"), "w"), indent=1, default=float)
    return rows


# --------------------------------------------------------------------------- report (reads the saved results, simulates nothing)
_BUNDLES = {}


def _j(results_dir, name):
    """One saved result by file name. results_dir is a directory of the files or the single bundle file (`bundle` command)
    that packs the same files into one json, keyed by file name (the committed form: one file instead of seventy)."""
    if str(results_dir).endswith(".json"):
        if results_dir not in _BUNDLES:
            _BUNDLES[results_dir] = json.load(open(results_dir, encoding="utf-8"))
        return _BUNDLES[results_dir].get(name)
    p = os.path.join(results_dir, name)
    return json.load(open(p)) if os.path.exists(p) else None


def bundle(results_dir, out_path):
    """Pack every result file of results_dir into one compact json (keys = file names)."""
    d = {f: json.load(open(os.path.join(results_dir, f))) for f in sorted(os.listdir(results_dir)) if f.endswith(".json")}
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(d, fh, separators=(",", ":"))
    return len(d)


def _f(x, nd=2, dash="n/a"):
    return dash if x is None else f"{x:.{nd}f}"


def _yn(v):
    return "pass" if v is True else ("FAIL" if v is False else "no verdict")


def _walk_row(res, loads, stall, cont, size):
    """One table row of the walking comparison from the walk_study result and the re-measured loads of its six runs."""
    if res is None:
        return None
    w = loads["worst"] if loads else None
    bar = slow_walk_bar(res["H_mm"])
    return dict(speed=res["speed_m_s"], bar=bar, met=res["speed_m_s"] >= bar, partial=res.get("partial"), setting=res,
                runs=(w["runs_completed"] if w else None),
                pk=(w["ankle_pitch_peak"] if w else res["ankle_pitch_peak"]), rms=(w["ankle_pitch_rms"] if w else res["ankle_pitch_rms"]),
                kpk=(w["knee_peak"] if w else res["knee_peak"]), krms=(w["knee_rms"] if w else None),
                kv=(w["knee_speed_peak_deg_s"] if w else res["knee_vel_peak_deg_s"]), qd=(w["ankle_pitch_speed_peak_rad_s"] if w else None),
                mass=(w["mass_kg"] if w else None), stall=stall, cont=cont)


def report(results_dir, md_out=None):
    R = lambda n: _j(results_dir, n)   # noqa: E731
    walk = {t: R(f"walk_{t}.json") for t in ("stock", "geared", "g95")}
    ext = {t: R(f"ext_{t}.json") for t in ("stock", "geared")}
    sizes_main = ("HD-M", "L", "HD")
    md = []
    w = md.append
    w("# GEARED_ANKLE_STUDY.md — walking with the 2.5:1 ankle stage, and the dorsiflexion sensitivity (generated by `python sim/mujoco/geared_ankle_study.py report`)")
    w("")
    w("**Status: study result, 2026-12-10. All numbers are sim ESTIMATES** (MuJoCo 1 ms, realistic sensing, the step 2 balance controller, the `sim/mujoco/walk_study.py` gait, seeds 0-2, mid and high mass). "
      "Nothing is measured on hardware. The 2.5:1 stage is an **option** (`docs/mechanical/ANKLE_STAGE.md`); the stock STS3250 stays the design of record until Craig decides otherwise. "
      "This study imports the existing walking sim and controller and changes none of their files, no design file, no spec and no joint stop. "
      "Files: `sim/mujoco/geared_ankle_study.py` (this study), `sim/mujoco/tier_revalidation.py` (the gated tier runner), `sim/mujoco/results/geared_ankle_results.json` (the saved results, one bundle of the result files, this document is generated from).")
    w("")
    # ---------------------------------------------------------------- model numbers
    sg, cg = ratings("geared", 1.0)
    sg95, cg95 = ratings("geared", 0.95)
    w("## 1. The geared ankle as modelled")
    w("")
    w("| Quantity | Stock STS3250 | Geared STS3250 + 2.5:1 stage (ideal, η 1.0: the run below) | Geared with η 0.95 (sensitivity) |")
    w("| :--- | ---: | ---: | ---: |")
    w(f"| Stall N·m (joint) | {STS3250_STALL:.3f} | {sg:.2f} | {sg95:.2f} |")
    w(f"| Continuous (rated) N·m | {STS3250_RATED:.3f} | {cg:.2f} | {cg95:.2f} |")
    w(f"| No-load speed | 7.85 rad/s (75 rpm) | 3.14 rad/s (180 °/s) | 3.14 rad/s |")
    w("| Reflected rotor inertia at the joint | 0.0119 kg·m² (ESTIMATE, rotor 1.0 g·cm² × 345²) | 0.0744 kg·m² (the same rotor × 345² × 2.5², plus 3.6e-5 stage) | same |")
    w("| Gear play at the joint | 0.5° | 0.5° ÷ 2.5 + 0.30° = 0.50° | same |")
    w("| Added mass | 0 | 2 × 187 g per leg (+0.374 kg per leg, +0.748 kg per robot), ESTIMATE, placed on the shank | same |")
    w("")
    w("The torque-speed line is the model's linear one (stall to no-load), the servo position gains are unchanged (same joint stiffness), the model is the one `build_model.py --ankle geared` already builds. "
      "The brief quoted 12.26 / 3.92 N·m (`docs/DECISIONS.md`, ideal); `docs/mechanical/ANKLE_STAGE.md` section 2 carries 11.65 / 3.73 N·m with an assumed efficiency of 0.95, run here as the sensitivity.")
    w("")
    # ---------------------------------------------------------------- walking
    w("## 2. Basic-tier walking, stock against geared")
    w("")
    w("Gait setting: `sim/mujoco/walk_study.py` run again on each model (the same grid: step 0.10-0.30 of the leg length, four timings, two ZMP insets, two D-gain sets, mid mass, seed 0; then the best four settings at seeds 0-2 and mid and high mass), the fastest setting that completes all six runs, otherwise the one with the most completed runs (PARTIAL). "
      "Speed = the slowest completed run. Loads are re-measured on the six runs of that setting (peak and RMS of the delivered servo torque after the first second; the delivered torque includes the joint's damping, so a peak can read slightly above the nominal stall).")
    w("")
    w("| Size | Ankle | Slow-walk bar m/s | Speed m/s (slowest run) | Bar met | Runs completed | Ankle pitch peak N·m (÷ stall) | Ankle pitch RMS N·m (÷ rated) | Peak ankle speed rad/s (no-load) | Knee peak N·m (÷ 7.0 peak) | Knee RMS N·m (÷ 2.5 rated) | Knee speed peak °/s (swing-end bar) | Model mass kg (high) |")
    w("| :--- | :--- | ---: | ---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | ---: |")
    rows = {}
    for sz in SIZES:
        for tag, ank in (("stock", "stock"), ("geared", "geared")):
            wk = walk[tag]
            res = wk["result"].get(sz) if wk else None
            if res is None and not (wk and sz in wk["result"]):
                continue
            ld = _j(results_dir, f"loads_{tag}_{sz}.json")
            st, ct = ratings(ank, 1.0)
            row = _walk_row(res, ld, st, ct, sz)
            rows[(sz, tag)] = row
            if row is None:
                w(f"| {sz} | {tag} | {slow_walk_bar(SIZE_H_MM[sz]):.3f} | no setting completed all runs | NO | 0 | | | | | | | |")
                continue
            part = f" (PARTIAL: {row['partial']})" if row["partial"] else ""
            qd = f"{row['qd']:.2f} ({(7.854 if ank == 'stock' else 3.142)})" if row["qd"] is not None else "n/a"
            kr = f"{row['krms']:.2f} ({row['krms'] / KNEE_RATED_NM:.2f})" if row["krms"] is not None else "n/a"
            w(f"| {sz}{part} | {tag} | {row['bar']:.3f} | {row['speed']:.3f} | {'yes' if row['met'] else 'NO'} | {row['runs'] or '6 validation'} | "
              f"{row['pk']:.2f} ({row['pk'] / st:.2f}) | {row['rms']:.2f} ({row['rms'] / ct:.2f}) | {qd} | {row['kpk']:.2f} ({row['kpk'] / KNEE_PEAK_NM:.2f}) | {kr} | "
              f"{row['kv']:.0f} ({SWING_END_BAR[sz]}) | {(row['mass'] or 0):.2f} |")
    w("")
    w("Grid summary (mid mass, seed 0; how many of the searched settings completed ten steps, the fastest completed one, and the highest planned speed the grid contains):")
    w("")
    w("| Size | Stock: completed / searched | Stock fastest completed m/s | Geared: completed / searched | Geared fastest completed m/s | Planned-speed ceiling of the grid m/s | Slow-walk bar m/s |")
    w("| :--- | :--- | ---: | :--- | ---: | ---: | ---: |")
    for sz in SIZES:
        gs = {t: (walk[t]["grid_summary"].get(sz) if walk[t] else None) for t in ("stock", "geared")}
        if not gs["geared"] and not gs["stock"]:
            continue
        g_ = gs["geared"] or {}
        s_ = gs["stock"] or {}
        bar = [r_["bar"] for k_, r_ in rows.items() if k_[0] == sz and r_]
        w(f"| {sz} | {s_.get('completed', 'n/a')} / {s_.get('runs', 'n/a')} | {_f(s_.get('best_completed_grid_speed_m_s'), 3)} | {g_.get('completed', 'n/a')} / {g_.get('runs', 'n/a')} | "
          f"{_f(g_.get('best_completed_grid_speed_m_s'), 3)} | {_f(g_.get('planned_speed_ceiling_m_s'), 3)} | {_f(bar[0] if bar else None, 3)} |")
    w("")
    # extended grid
    w("Wider search (exploratory, `geared_ankle_study.py ext`): the grid above tops out at a planned 0.20-0.21 m/s, below the bar at every size, so it cannot show what a stronger ankle allows. "
      "The same search was run again with steps of 0.30-0.60 of the leg length and timings down to 0.25 / 0.10 s:")
    w("")
    w("| Size | Stock: settings completing 10 steps / searched | Geared: settings completing 10 steps / searched |")
    w("| :--- | :--- | :--- |")
    for sz in sizes_main:
        e = {t: (ext[t]["grid_summary"].get(sz) if ext[t] else None) for t in ("stock", "geared")}
        w(f"| {sz} | {(str(e['stock']['completed']) + ' / ' + str(e['stock']['runs'])) if e['stock'] else 'not run'} | {(str(e['geared']['completed']) + ' / ' + str(e['geared']['runs'])) if e['geared'] else 'not run'} |")
    w("")
    # Basic checks
    w("## 3. Basic tier, pass / fail per check")
    w("")
    w("Geared: `sim/mujoco/basic_tier.py` as written (quiet standing, weight shift, slow walk with start and stop, 90° turn in place, forward reach, arm swing), the walk and turn use the geared setting of section 2, mid mass, seed 0; pass / fail by `sim/mujoco/basic_report.py` against the size-scaled human bars. "
      "Stock: the committed `docs/sim/SIM_STEP5.md` run (stock ankle).")
    w("")
    w("| Size | Ankle | Quiet standing | Slow walk | Turn in place 90° | Forward reach | Arm swing | Failures (of 6; weight shift has no baseline) | Slow-walk speed m/s (bar) | Turn: achieved ° | Forward reach m |")
    w("| :--- | :--- | :--- | :--- | :--- | :--- | :--- | ---: | :--- | :--- | :--- |")
    basic = {}
    for sz in SIZES:
        for tag in ("stock", "geared"):
            b = _j(results_dir, f"basic_{tag}_{sz}.json")
            if not b:
                continue
            basic[(sz, tag)] = b
            v = b["verdicts"]
            w(f"| {sz} | {tag} | {_yn(v['quiet_standing'])} | {_yn(v['slow_walk'])} | {_yn(v['turn_in_place_90'])} | {_yn(v['forward_reach'])} | {_yn(v['arm_swing'])} | {b['fails']} | "
              f"{_f(b.get('slow_walk_speed_m_s'), 3)} ({_f(b.get('slow_walk_bar_m_s'), 3)}) | {_f(b.get('turn_achieved_deg'), 0)} | {_f(b.get('reach_m'), 3)} |")
    w("")
    # verdict
    w("## 4. Verdict per size: does the geared stage clearly improve Basic walking?")
    w("")
    w("Rule used (Jade's call for Craig's review): **clear improvement** = the geared model completes all six validation runs at a speed at least 1.25 × the stock model's slowest speed, "
      "or it passes more Basic checks than the stock model. Otherwise the verdict is **not shown**; a size where the geared model also meets the slow-walk bar would be **passes**.")
    w("")
    w("| Size | Stock speed m/s | Geared speed m/s | Ratio | Geared runs completed | Basic failures stock → geared | Bar met | Verdict |")
    w("| :--- | ---: | ---: | ---: | :--- | :--- | :--- | :--- |")
    verdicts = {}
    for sz in SIZES:
        a_, b_ = rows.get((sz, "stock")), rows.get((sz, "geared"))
        if b_ is None:
            continue
        ratio = (b_["speed"] / a_["speed"]) if a_ and a_["speed"] else None
        complete = not b_["partial"]
        fs, fg = (basic.get((sz, "stock")) or {}).get("fails"), (basic.get((sz, "geared")) or {}).get("fails")
        better = (fg is not None and fs is not None and fg < fs) or (complete and ratio is not None and ratio >= 1.25)
        verdict = "passes the bar" if b_["met"] else ("clear improvement, bar still missed" if better else "NOT shown: no clear improvement")
        verdicts[sz] = verdict
        w(f"| {sz} | {_f(a_['speed'] if a_ else None, 3)} | {b_['speed']:.3f} | {_f(ratio, 2)} | {b_['runs'] or ('PARTIAL: ' + b_['partial'] if b_['partial'] else '6 of 6')} | {fs if fs is not None else 'n/a'} → {fg if fg is not None else 'n/a'} | {'yes' if b_['met'] else 'NO'} | **{verdict}** |")
    w("")
    nclear = sum(1 for v in verdicts.values() if v.startswith("clear") or v.startswith("passes"))
    nbar = sum(1 for (k_, t_), r_ in rows.items() if t_ == "geared" and r_ and r_["met"])
    w(f"**Result: {nclear} of {len(verdicts)} sizes show a clear improvement from the geared stage; the slow-walk bar is met at {nbar} of {len(verdicts)} sizes.** "
      "The numbers behind it are in sections 2 and 3. The geared run uses the controller gains and the gait search tuned for the stock ankle (the brief asked for the existing controller as is); a controller re-tuned for the stage's 6.25 × reflected inertia and 0.4 × speed limit might do better, and that is not tried here.")
    w("")
    g95 = walk["g95"]
    if g95:
        w("Efficiency sensitivity (η 0.95: 11.65 N·m stall, 3.73 N·m rated), the same search:")
        w("")
        w("| Size | Speed m/s (η 1.0) | Speed m/s (η 0.95) | η 0.95 runs completed |")
        w("| :--- | ---: | ---: | :--- |")
        for sz in sizes_main:
            a_ = rows.get((sz, "geared"))
            r95 = g95["result"].get(sz)
            w(f"| {sz} | {_f(a_['speed'] if a_ else None, 3)} | {_f(r95['speed_m_s'] if r95 else None, 3)} | {('PARTIAL: ' + r95['partial']) if r95 and r95.get('partial') else ('6 of 6' if r95 else 'none')} |")
        w("")
    # ---------------------------------------------------------------- Craig's goal: full Basic at every size
    w("## 4b. Craig's goal (2:04 AM PT): the full Basic tier passes at every size")
    w("")
    w("Hard requirement; Intermediate and Challenging as far as possible. This section asks, per size, what it takes to pass all six Basic movements with the geared stage and the dorsiflexion stop, what that costs, and what blocks it. "
      "Sources: sections 2-3 (the geared Basic run), the actuator probe below, and the stock Intermediate run of `docs/sim/SIM_STEP5.md`.")
    w("")
    w("**Actuator probe** (`geared_ankle_study.py probe`; all six sizes, geared model, mid mass, seed 0; three gaits of increasing speed): the same gaits are run with the ankle stall × 10 and its speed back at 7.85 rad/s (A), plus hip roll × 3 (B), plus hip pitch and knee × 3 (C). "
      "Torque caps only; the servo gains are unchanged. A gait counts as completed when all ten steps finish without a fall.")
    w("")
    w("| Size | Gaits tried (frac × leg, support s) | As modelled (geared) | A: ankle × 10 and 7.85 rad/s | B: A + hip roll × 3 | C: B + hip pitch and knee × 3 |")
    w("| :--- | :--- | :--- | :--- | :--- | :--- |")
    probes = {sz: _j(results_dir, f"probe_{sz}.json") for sz in SIZES}
    for sz in SIZES:
        p = probes[sz]
        if not p:
            continue
        gl = "; ".join(f"{g['frac']:.2f} × leg, {g['t_ss']}/{g['t_ds']}" for g in p["gaits"])
        cells = []
        for name, rows_ in p["variants"].items():
            cells.append("; ".join(f"{r_['frac']:.2f}: " + ("10 steps" if (not r_["fell"] and r_["completed_steps"] >= 10) else f"fell after {r_['completed_steps']}") for r_ in rows_))
        w(f"| {sz} | {gl} | " + " | ".join(cells) + " |")
    w("")
    w("Per size, geared stage, against the six Basic movements (bar = the size-scaled human bar of `sim/mujoco/basic_report.py`; measured = the geared sim run of section 3):")
    w("")
    w("| Size | Basic failures with the stage | Slow walk m/s (bar) | Turn in place 90°: result (bar) | Forward reach m (bar) | Passes with the stage | Next limiting factor |")
    w("| :--- | ---: | :--- | :--- | :--- | :--- | :--- |")
    for sz in SIZES:
        b = basic.get((sz, "geared"))
        if not b:
            continue
        v = b["verdicts"]
        p = probes.get(sz)
        any_fast = bool(p) and any(any((not r_["fell"]) and r_["completed_steps"] >= 10 and r_["frac"] >= 0.3 for r_ in rr) for n_, rr in p["variants"].items())
        reasons = []
        if v["slow_walk"] is False:
            reasons.append("gait and balance controller: no faster gait completes" + ("" if not p else (", even with the actuator limits raised (probe)" if not any_fast else "; with raised limits a faster gait completes (probe)")))
        if v["forward_reach"] is False:
            reasons.append("forward reach: posture and controller (4c), not the ankle")
        if v["turn_in_place_90"] is False:
            reasons.append("turn: duration (4c)")
        if v["arm_swing"] is False:
            reasons.append("arm swing: the script's fixed swing frequency (4c)")
        tb = _j(results_dir, f"basic_geared_{sz}.json")
        w(f"| {sz} | {b['fails']} | {_f(b.get('slow_walk_speed_m_s'), 3)} ({_f(b.get('slow_walk_bar_m_s'), 3)}) | {_f(b.get('turn_achieved_deg'), 0)}° done{', fell' if b.get('turn_fell') else ''} ({'FAIL' if v['turn_in_place_90'] is False else 'pass'}) | "
          f"{_f(b.get('reach_m'), 3)} ({'FAIL' if v['forward_reach'] is False else 'pass'}) | {'all six' if b['fails'] == 0 else 'NO'} | {'; '.join(reasons) or 'n/a'} |")
    w("")
    w("**What it takes, and what does not help.** With the 2.5:1 stage the geared model fails the same movements as the stock one (section 3); the stage does not turn any failing movement into a pass at any size. "
      "The probe shows why: with the ankle torque raised tenfold and its speed restored, with the hip roll and then the hip pitch and knee at three times their torque, the faster gaits still fall, so **the blocker is the walking gait and balance controller in the sim (a ZMP preview gait with ankle-strategy balance), not an actuator rating.** "
      "The forward reach stays at 0.04-0.05 m with a pelvis lean of up to 35-45° (section 4c), so it is a posture and controller limit too. "
      "**Arm swing** fails at S, HD-S and M only because `sim/mujoco/basic_tier.py` swings at a fixed 0.9 Hz while the bar scales with size; at the Froude-scaled frequency it passes at all six sizes (section 4c), so that one needs a test-definition decision from Craig (the swing frequency scales with size), not hardware. "
      "**Turn in place** and **slow walk** are gait and controller limits: the fastest 90° turn that did not fall is in section 4c, and no walking gait faster than about 0.15 m/s completed all ten steps (bar 0.48-0.55 m/s). "
      "Passing Basic at every size therefore needs a new walking controller and gait (faster steps with lateral and sagittal balance, a turn in one or two steps, a reach that moves the pelvis back as the trunk leans), a job for the walking-sim work, **not a stage ratio or a stop angle**. "
      "The stage ratio was only run at 2.5:1 (η 1.0 and 0.95); the probe indicates other ratios would not change this.")
    w("")
    w("## 4c. What blocks each failing Basic movement (extra runs, geared model)")
    w("")
    w("**Arm swing** (`geared_ankle_study.py arm`): `basic_tier.arm_swing` is run unchanged, but at the Froude-scaled frequency 0.9 Hz × sqrt(1740 / H) instead of the fixed 0.9 Hz. `sim/mujoco/basic_report.py` scales the peak-velocity bar by sqrt(1740 / H) while the script swings at a fixed 0.9 Hz and 36° peak to peak (peak velocity π × 0.9 × 36 = 102°/s), so the small sizes fail the bar (105-112 °/s) by script definition, not by arm hardware. Best swing that did not fall:")
    w("")
    w("| Size | Swing frequency Hz | Range p2p ° (bar 16) | Peak velocity °/s (bar) | Passes both bars |")
    w("| :--- | ---: | ---: | ---: | :--- |")
    for sz in SIZES:
        a_ = _j(results_dir, f"arm_scaled_geared_{sz}.json")
        if a_:
            w(f"| {sz} | {_f(a_['freq_hz'], 2)} | {_f(a_['best_p2p_deg'], 1)} | {_f(a_['peak_vel_deg_s'], 0)} ({_f(a_['bar_velocity_deg_s'], 0)}) | {'yes' if a_['passes'] else 'NO'} |")
    w("")
    w("**Turn in place and forward reach** (`geared_ankle_study.py explore`, exploratory, not a tier test): 90° turns by stepping in place with 22.5° or 45° per step and shorter timings, and a reach with a pelvis lean (hip flexion on both legs, CoM feedback on), geared model, mid mass, seed 0. "
      "Turn bar = 1.53 s × sqrt(H / 1740); reach bar = 0.424 m × H / 1740.")
    w("")
    w("| Size | Fastest 90° turn that did not fall (achieved ≥ 85°) s | Turn bar s | Turns with 45° per step | Largest reach with a lean m | Reach bar m | Lean at which it fell |")
    w("| :--- | ---: | ---: | :--- | ---: | ---: | :--- |")
    bests = []
    for sz in SIZES:
        e = _j(results_dir, f"explore_geared_{sz}.json")
        if not e:
            continue
        H = SIZE_H_MM[sz]
        okt = [t for t in e["turns"] if not t.get("fell", True) and t.get("yaw_deg", 0) >= 85]
        best = min(okt, key=lambda t: t["duration_s"]) if okt else None
        t45 = [t for t in e["turns"] if t["yaw_step_deg"] == 45.0 and not t.get("fell", True)]
        t45s = (f"fastest without a fall {min(t['duration_s'] for t in t45):.2f} s" if t45 else "every timing fell")
        rr = [r_ for r_ in e["reach"] if not r_["fell"]]
        fl = [r_["lean_deg"] for r_ in e["reach"] if r_["fell"]]
        if best:
            bests.append(best["duration_s"])
        w(f"| {sz} | {_f(best['duration_s'], 2) if best else 'none'} | {1.53 * math.sqrt(H / H_HUMAN_MM):.2f} | {t45s} | {_f(max(r_['reach_m'] for r_ in rr), 3) if rr else 'n/a'} | {0.424 * H / H_HUMAN_MM:.3f} | {fl[0] if fl else 'did not fall'}° |")
    w("")
    w(f"Reading: the turn bar is 0.8-0.9 s for a 90° turn, about two large steps in under a second. The fastest 90° turn that did not fall is {min(bests):.2f} s at the best size and {max(bests):.2f} s at the slowest, about {min(bests) / 0.9:.1f} × the bar or more, and the shorter timings fall at most sizes (HD: every timing fell), so the turn is a gait and controller limit. "
      "The reach with a lean stays at 0.04-0.05 m against bars of 0.11-0.14 m and falls once the lean passes 35-45°; the balance controller pulls the pelvis back, so the reach pose needs a different balance strategy, not more ankle torque.")
    w("")
    _rs = [rows[(z, "stock")]["rms"] / ratings("stock", 1.0)[1] for z in SIZES if rows.get((z, "stock"))]
    _rg = [rows[(z, "geared")]["rms"] / ratings("geared", 1.0)[1] for z in SIZES if rows.get((z, "geared"))]
    thermal = (f"ankle RMS torque ÷ rated in the slow walk: stock {min(_rs):.2f}-{max(_rs):.2f}, geared {min(_rg):.2f}-{max(_rg):.2f} (the stage lowers the duty against its rating; the stock ankle is over its rating at the sizes where this reads above 1.00)" if _rs and _rg else "no thermal data")
    w("Cost of adopting the stage and the stop, if Craig adopts them anyway (they do not pass Basic by themselves): "
      "mass **+0.374 kg per leg, +0.748 kg per robot** (ESTIMATE, 2 × 187 g per leg, `docs/mechanical/ANKLE_STAGE.md`; far under the 27.2 kg cap); "
      "ankle speed **180 °/s no-load against 450 °/s** (the stage is slower; the gait peaks use up to the speeds in section 2's table); "
      "**thermal: no ankle thermal model exists (TBD); proxy, "+thermal+"** (the stage's rated torque is 2.5 × higher, so the same torque runs cooler, while its peaks reach the numbers shown); "
      "the dorsiflexion stop the squat needs is in section 6 (51.5-53° for the full 135° squat with the hip stop as built); parts cost per `docs/mechanical/ANKLE_STAGE.md` (sourced $266.78 per robot plus TBD custom parts).")
    w("")
    w("**Intermediate and Challenging with this configuration:** not run. Craig's rule gates them on Basic, which does not pass at any size (`sim/mujoco/tier_revalidation.py` writes NOT RUN with the reason). "
      "For reference, the last run (stock ankle, `docs/sim/SIM_STEP5.md`, committed) passed one of six Intermediate movements (one-leg stance) at every size; "
      "Challenging was never run; its analytic running check needs the knee moment below (the AK45-10 peak is 7.0 N·m):")
    w("")
    w("| Size | Intermediate passes (stock, SIM_STEP5) | Running knee moment needed N·m (median human × scale × mass, ESTIMATE) | Against 7.0 N·m peak |")
    w("| :--- | :--- | ---: | :--- |")
    try:
        from baselines import CHALLENGING
        mv = CHALLENGING["run_knee_moment"]["value"]
    except Exception:   # pragma: no cover
        mv = None
    for sz in SIZES:
        iv = _j(results_dir, f"intermediate_stock_{sz}.json")
        wk = walk["stock"] or walk["geared"]
        mass = None
        if wk:
            ms = [o["mass_kg"] for o in wk["validation"] if o["size"] == sz and o["case"] == "mid"]
            hh = [o["H_mm"] for o in wk["validation"] if o["size"] == sz]
            mass = ms[0] if ms else None
            Hmm = hh[0] if hh else None
        if iv is None or mass is None or mv is None:
            continue
        need = mv * (Hmm / H_HUMAN_MM) * mass
        npass = sum(1 for k_, x_ in iv["verdicts"].items() if x_ is True)
        w(f"| {sz} | {npass} of {len(iv['verdicts'])} ({', '.join(k_ for k_, x_ in iv['verdicts'].items() if x_ is True) or 'none'}) | {need:.1f} | {'over' if need > KNEE_PEAK_NM else 'within'} (ratio {KNEE_PEAK_NM / need:.2f}) |")
    w("")
    # ---------------------------------------------------------------- dorsiflexion
    w("## 5. Dorsiflexion stop sensitivity: squat, rise from squat and bend to the floor")
    w("")
    w("Sensitivity only: the ankle-pitch dorsiflexion stop is opened in memory from the design's 20° to 30° and 35° (and 60° as a diagnostic); no file is changed. "
      "Three kinds of result, because the first one alone does not isolate the stop:")
    w("")
    w("1. **The tier tests as written** (`sim/mujoco/intermediate_tier.py` squat, rise, bend; mid mass, balance controller). Plus `bend_flat`, the same bend with the ankle commanded to keep the foot flat, because the original scripts the hip and knee and leaves the ankle at its stance angle.")
    w("2. **A static geometry estimate** (CoM over the foot with the balance controller's own support margin, arms hanging, both legs alike, the model's hip and knee ranges): the smallest ankle dorsiflexion at which the pose can be held at all. This is geometry, not a sim run.")
    w("3. **A sim check of statically balanced poses** (a CoM-aware route from the stance to the pose, held 2 s with the balance controller in the loop).")
    w("")
    for tag in ("stock", "geared"):
        data = {sz: _j(results_dir, f"dorsi_{tag}_{sz}.json") for sz in SIZES}
        if not any(data.values()):
            continue
        w(f"### 5.{1 if tag == 'stock' else 2} Tier tests as written, {tag} ankle")
        w("")
        w("Squat = deepest knee flexion held 2 s (target: the knee limit minus 2°, 133°; the human bar of 154-157° is above the 135° knee stop at every stop); rise = fastest completed rise from a 0.12 m squat (bar in the last column); bend = hip flexion held (bar 120°; `lean` of the script, the hip's own soft limit is 91-102.5°); "
          "'ankle used' = the dorsiflexion of the last completed run, 'at stop' = it reached the stop.")
        w("")
        w("| Size | Stop ° | Squat knee ° held | Squat done | Squat ankle used ° | Rise fastest s (bar) | Bend hip ° | Bend flat-foot hip ° | Bend flat-foot ankle used ° |")
        w("| :--- | ---: | ---: | :--- | :--- | :--- | ---: | ---: | :--- |")
        for sz in SIZES:
            d = data[sz]
            if not d:
                continue
            by = {(r_["test"], r_["stop_deg"]): r_ for r_ in d["runs"]}
            for st in STOPS_DEG:
                sq, ri, be, bf = (by.get((t_, st)) for t_ in ("squat", "rise", "bend", "bend_flat"))
                w(f"| {sz} | {st:.0f}{' (design)' if st == 20 else (' (diagnostic)' if st == 60 else '')} | {_f(sq['reached'], 0)} | {'yes' if sq['complete'] else 'no'} | {_f(sq['dorsiflexion_used_deg'], 1)}{' (at stop)' if sq['at_stop'] else ''} | "
                  f"{_f(ri['reached'], 1) if ri['reached'] is not None else 'none'} ({ri['target']:.2f}) | {_f(be['reached'], 0)} | {_f(bf['reached'], 0)} | {_f(bf['dorsiflexion_used_deg'], 1)}{' (at stop)' if bf['at_stop'] else ''} |")
        w("")
    # static
    w("### 5.3 Static geometry: the dorsiflexion the pose itself needs")
    w("")
    w("Smallest ankle dorsiflexion (°, foot flat) at which a whole-body static balance exists, with the balance controller's support margin (raw heel-to-MTP edges in brackets). "
      "**Squat**: knee flexion 90°, 120° and the knee limit (135°), trunk free to lean, pelvis free to move back, hip within its soft stop ('hip as built') or without a hip limit ('hip free'). "
      "**Bend**: hip flexion at the hip's soft stop, knees at the stance flexion + 20° as in the tier script (120° is beyond every size's hip stop).")
    w("")
    w("| Size | Hip stop ° | Squat 90°, hip as built | Squat 120°, hip as built | Squat 135°, hip as built | Squat 135°, hip free | Bend at the hip stop |")
    w("| :--- | ---: | :--- | :--- | :--- | :--- | :--- |")
    st_any = {}
    for sz in SIZES:
        d = _j(results_dir, f"dorsi_stock_{sz}.json") or _j(results_dir, f"dorsi_geared_{sz}.json")
        if not d:
            continue
        t = d["static"]
        st_any[sz] = t
        kl = f"{t['knee_limit_deg']:.0f}"
        hk = f"{t['hip_flexion_limit_deg']:.0f}"
        cell = lambda o: "none up to 70°" if o["min_deg"] is None else f"{o['min_deg']:.1f} ({o['min_deg_no_margin']:.1f})"   # noqa: E731
        w(f"| {sz} | {t['hip_flexion_limit_deg']:.1f} | {cell(t['squat']['90'])} | {cell(t['squat']['120'])} | {cell(t['squat'][kl])} | {cell(t['squat_hip_free'][kl])} | {cell(t['bend'][hk])} |")
    w("")
    w("What the 135° squat needs from the ankle depends strongly on the hip stop (minimum dorsiflexion, °, at the 135° knee limit, margin criterion):")
    w("")
    w("| Size | Hip stop as built | Hip stop 100° | 110° | 120° | 130° |")
    w("| :--- | :--- | :--- | :--- | :--- | :--- |")
    for sz in SIZES:
        t = st_any.get(sz)
        if not t:
            continue
        v = t["squat_vs_hip_limit"]
        ks = list(v)
        w(f"| {sz} | {_f(v[ks[0]], 1)} (at {ks[0]}°) | " + " | ".join(_f(v[k_], 1) for k_ in ks[1:]) + " |")
    w("")
    # pose
    w("### 5.4 Statically balanced poses held in the sim")
    w("")
    w("For each stop: the deepest squat (knee flexion, 5° steps) whose balanced pose exists within the stop (static) and the deepest the sim holds 2 s (held); the same for the bend (hip flexion); and the fastest rise from a 90° (or the deepest held) squat pose, against the rise bar. "
      "A joint-space route driven by `extra`, the balance controller in the loop; the held numbers are limited by this route and the controller as well as by the stop, so they are lower bounds of what the stop allows.")
    w("")
    for tag in ("stock", "geared"):
        data = {sz: _j(results_dir, f"dorsi_{tag}_{sz}.json") for sz in SIZES}
        if not any(data.values()):
            continue
        w(f"{tag} ankle:")
        w("")
        w("| Size | Stop ° | Squat knee ° static max / held | Bend hip ° static max / held | Rise from knee ° | Rise fastest s (bar) |")
        w("| :--- | ---: | :--- | :--- | :--- | :--- |")
        for sz in SIZES:
            d = data[sz]
            if not d:
                continue
            for p in d["pose"]:
                sq, be, ri = p["squat"], p["bend"], p["rise"]
                w(f"| {sz} | {p['stop_deg']:.0f} | {_f(sq['static_max_knee_deg'], 0, 'none')} / {_f(sq['held_knee_deg'], 0, 'none')} | {_f(be['static_max_hip_deg'], 0, 'none')} / {_f(be['held_hip_deg'], 0, 'none')} | "
                  f"{_f(ri['from_knee_deg'], 0, 'n/a')} | {_f(ri['fastest_s'], 1, 'none')} ({ri['bar_s']:.2f}) |")
        w("")
    # ---------------------------------------------------------------- summary and calls
    w("## 6. Minimum dorsiflexion stop per size (summary of section 5)")
    w("")
    w("The angle the pose itself needs (static geometry, margin criterion, hip as built), and what the sim showed. 'Soft stop' means the soft limit: `docs/mechanical/ANKLE_JOINT.md` puts the soft limits 2° inside the mechanical travel, so the travel is about 2° more.")
    w("")
    w("| Size | Squat to 90° knee | Squat to the 135° knee limit | Same, if the hip stop were 120° | Bend to the hip stop | Squat passes at any stop in the sim | Rise passes at any stop in the sim | Bend passes at any stop in the sim |")
    w("| :--- | ---: | ---: | ---: | ---: | :--- | :--- | :--- |")
    for sz in SIZES:
        t = st_any.get(sz)
        d = _j(results_dir, f"dorsi_stock_{sz}.json")
        if not t or not d:
            continue
        kl, hk = f"{t['knee_limit_deg']:.0f}", f"{t['hip_flexion_limit_deg']:.0f}"
        v120 = t["squat_vs_hip_limit"].get("120")
        any_ = lambda test: any(r_["complete"] for r_ in d["runs"] if r_["test"] == test)   # noqa: E731
        bend_ok = any(r_["complete"] for r_ in d["runs"] if r_["test"] in ("bend", "bend_flat"))
        w(f"| {sz} | {_f(t['squat']['90']['min_deg'], 1)}° | {_f(t['squat'][kl]['min_deg'], 1)}° | {_f(v120, 1)}° | {_f(t['bend'][hk]['min_deg'], 1)}° | "
          f"{'yes' if any_('squat') else 'no'} | {'yes' if any_('rise') else 'no'} | {'yes' if bend_ok else 'no'} |")
    w("")
    w("Reading, from the data above:")
    w("")
    w("- **No stop from 20° to 60° makes the tier squat, rise or bend pass at any size, with either ankle.** The squat bar is the human 154-157° of knee flexion and the knee stop is 135°; "
      "the bend bar is 120° of hip flexion and the hip soft stop is 91-102.5° (`docs/mechanical/joint_stops/joint_stops_<size>.json`), so those two cannot pass whatever the ankle does. "
      "The rise bar is a time; the sim's fastest completed rise is in sections 5.1-5.4.")
    w("- The ankle stop does matter for how deep the squat can go: 20° limits it (the as-written test falls in the first 4 cm of pelvis drop at every size, as in `docs/sim/SIM_STEP5.md`); 30° and 35° let it go on (sections 5.1-5.4 give how far).")
    w("- **The hip stop and the ankle stop trade off.** A 135° squat needs about 51.5-53° of dorsiflexion with the hip stopped at 91-102.5°, about 43-46° with a 120° hip, and only about 22-24° if the hip were free to flex as far as the pose asks (section 5.3). "
      "A design that wants the full squat should look at the hip stop (skin-contact limited) as well as the ankle.")
    w("- The bend is not ankle-limited in the static sense: at the hip stop it needs only about 5-10° of dorsiflexion. The as-written test falls at its first step with the ankle well inside its stop (it leaves the ankle at the stance angle, section 5.1 `bend` against `bend_flat`).")
    w("")
    w("### 6b. Against what the ankle CAD can allow")
    w("")
    w("`docs/DECISIONS.md` (2 AM PT ankle entry, `bom/ankle_dorsi_stage.py`, CAD bisection; the keep-out is an ESTIMATE there) gives, per size, the last clear angle of the drawn ankle (mechanical maximum) and the contact stop that keeps the rigid stop clear (safe stop). "
      "The deepest squat each stop allows is read from the static table (stock ankle, hip as built, margin criterion, 5° steps of knee flexion; geometry, not a sim run; the knee angle is the deepest grid value that still balances at the stop itself; section 5.4 keeps its pose 1° inside the stop and steps down from 133°, so its static maxima read about 2° lower).")
    w("")
    w("| Size | CAD mechanical max ° | CAD safe stop ° | Deepest squat (knee °) at the design 20° | at the safe stop | at the mechanical max | at 30° | at 35° | Needed for 90° squat | Needed for full 135° squat | Needed for bend (hip stop) |")
    w("| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for sz in SIZES:
        dp = _j(results_dir, f"depth_{sz}.json")
        t = st_any.get(sz)
        if not dp or not t:
            continue
        tab = {int(k_): v_ for k_, v_ in dp["min_deg_by_knee"].items() if v_ is not None}
        def deepest(stop, tab=tab):
            ok = [k_ for k_, v_ in tab.items() if v_ <= stop + 1e-9]
            return f"{max(ok)}" if ok else "< 40"
        kl, hk = f"{t['knee_limit_deg']:.0f}", f"{t['hip_flexion_limit_deg']:.0f}"
        w(f"| {sz} | {CAD_DORSI_MECH_MAX_DEG[sz]} | {CAD_DORSI_SAFE_STOP_DEG[sz]} | {deepest(20.0)} | {deepest(CAD_DORSI_SAFE_STOP_DEG[sz])} | {deepest(CAD_DORSI_MECH_MAX_DEG[sz])} | {deepest(30.0)} | {deepest(35.0)} | "
          f"{_f(t['squat']['90']['min_deg'], 1)}° | {_f(t['squat'][kl]['min_deg'], 1)}° | {_f(t['bend'][hk]['min_deg'], 1)}° |")
    w("")
    w("Reading: the drawn ankle can reach 24.0-27.5° at most, below the 30° and 35° of this sensitivity at every size, and the safe stops are 20.0-23.1° (HD 20.0°: no room). A 90° squat needs 31.5-32.5°, so **the CAD cannot allow a 90° squat at any size**; the deepest squat is the knee angle in the table (70-80° of knee flexion at the mechanical maximum, 60-65° at the design's 20°). "
      "The bend to the hip stop needs only 5.0-9.5°, which the design's 20° already covers. **A new stop above the CAD maximum needs the fork medial arm relieved or the plug zone redrawn (CAD job); a spec of 31.5-32.5° for a 90° squat is the number to design toward if Craig wants that squat, and 51.5-53° for the full 135° one (or a freer hip stop, section 6).**")
    w("")
    w("## 7. Tier revalidation runner (`sim/mujoco/tier_revalidation.py`)")
    w("")
    w("A new script that imports the existing tier code and changes none of it. Per size it (1) reads the soft limits from `docs/mechanical/joint_stops/joint_stops_<size>.json` at run time and stops if the built model's joint ranges differ (`--build` rebuilds the models first); "
      "(2) runs the Basic tier and applies the **swing-end knee speed bar 770 / 742 / 718 / 695 / 675 / 675 °/s** (S / HD-S / M / HD-M / L / HD; `bom/swing_speed_bar.py`) to the peak knee speed of the Basic walk and turn; "
      "(3) runs Intermediate **only if Basic passes**; (4) runs Challenging **only if Intermediate passes** (Craig's rule). A tier that did not run is written as NOT RUN with the reason and no numbers. "
      "`python sim/mujoco/tier_revalidation.py --plan` prints the limits and the plan without simulating; `--ankle geared` labels a run on geared models; `--walk-json` names the gait settings (from `sim/mujoco/walk_study.py`) to use. "
      "`test/sim/test_geared_ankle_study.py` checks the gating logic with injected fake tier runners (no simulation).")
    w("")
    w("Gate wording (Jade's call for Craig's OK, the conservative option): Basic passes when quiet standing, slow walk, turn in place, forward reach and arm swing all pass (weight shift has no baseline: TBD, not counted) **and** the swing-end speed bar is met; Intermediate passes when all six of its movements pass (a movement with no verdict is not a pass; stairs stay NOT RUN). "
      "This is stricter than `challenging_tier.gate_open()` (3 or more Basic failures park Challenging). `--no-swing-gate` reports the swing-end bar without gating on it.")
    w("")
    tr = [(sz, _j(results_dir, f"tier_{tag}_{sz}.json")) for tag in ("geared",) for sz in SIZES]
    tr = [(sz, d) for sz, d in tr if d]
    if tr:
        w("Runs of the runner on the geared models (Basic, gated; the gated tiers were not run because Basic did not pass):")
        w("")
        w("| Size | Basic passed | Not passed | Swing-end knee speed measured / bar °/s | Intermediate | Challenging |")
        w("| :--- | :--- | :--- | :--- | :--- | :--- |")
        for sz, d in tr:
            r_ = d["records"][0]
            b_ = r_["basic"]
            w(f"| {sz} | {'yes' if b_['passed'] else 'NO'} | {', '.join(b_['movements_not_passed']) or 'none'} | {b_['swing_end_bar']['measured_peak_deg_s']:.0f} / {b_['swing_end_bar']['bar_deg_s']} | "
              f"{r_['intermediate']['status']} | {r_['challenging']['status']} |")
        w("")
    w("## 8. Calls, open items, fabricator")
    w("")
    w("**Jade's calls for Craig's review:** (1) the geared run is the ideal stage (η 1.0: 12.26 / 3.92 N·m) as the brief specified, with η 0.95 as the sensitivity; (2) the gait search is run again for each model because the stock setting was tuned for the stock ankle; "
      "(3) the improvement rule of section 4; (4) the gate wording of section 7 (stricter than the old Challenging gate); (5) the static-geometry and held-pose analyses of 5.3-5.4 are added because the tier tests as written do not isolate the stop; "
      "(6) `bend_flat`, `squat` and `rise` results are reported for the stock ankle (the design of record) and for the geared one.")
    w("")
    w("**Needs Craig's OK (conservative option taken):** any change of the ankle stop. This document changes no spec: the stop stays at 20° and the stock STS3250 stays, until Craig decides. "
      "Section 6 gives the stop each pose needs, and the hip stop it depends on.")
    w("")
    w("**Not shown / limits:** the geared stage is judged with the controller tuned for the stock ankle; the walk and the tier tests are scripted, so a failing run says the script and controller failed, not that no controller could do it; "
      "the static CoM analysis uses the model's masses (ESTIMATES) with arms hanging; stairs are NOT RUN (no stair geometry); hand and ankle bench data do not exist.")
    w("")
    w("**For the fabricator:** nothing to order or build from this study. If the geared stage is adopted, `docs/mechanical/ANKLE_STAGE.md` lists the parts as TBD and its 52 mm gear does not fit the drawn ankle (`docs/mechanical/ANKLE_JOINT.md`); the CAD and BOM jobs own that change.")
    return "\n".join(md) + "\n"


def cmd_ext(a):
    """walk_study.py's own search and validation, run with a wider grid (longer steps, faster timing) in memory. Exploratory:
    the standard grid tops out at a planned 0.2 m/s, below the slow-walk bar at every size, so it cannot show what a stronger
    ankle allows. Output has the same format as walk_study.json."""
    import walk_study as W
    W.FRACS = (0.30, 0.40, 0.50, 0.60)
    W.TIMING = ((0.4, 0.15), (0.3, 0.1), (0.25, 0.1))
    sys.argv = ["walk_study.py", "--sizes", a.size, "--out", a.out, "--workers", str(a.workers)]
    W.main()


def cmd_collect(a):
    """Merge walk_study.py outputs (--inputs a.json,b.json) into one compact file: the per-size result, the validation runs and a
    summary of the search grid (how many settings completed, the fastest completed grid speed, the planned-speed ceiling)."""
    res, val, summ = {}, [], {}
    for p in a.inputs.split(","):
        d = json.load(open(p))
        res.update({k: v for k, v in d["result"].items()})
        val += d["validation"]
        for sz in {o["size"] for o in d["grid"]}:
            g = [o for o in d["grid"] if o["size"] == sz]
            ok = [o for o in g if not o["fell"] and o["completed_steps"] == 10]
            summ[sz] = dict(runs=len(g), completed=len(ok), best_completed_grid_speed_m_s=max((o["mean_speed_m_s"] for o in ok), default=None),
                            planned_speed_ceiling_m_s=max(o["planned_speed_m_s"] for o in g),
                            fell=sum(1 for o in g if o["fell"]))
    os.makedirs(a.out, exist_ok=True)
    json.dump(dict(tag=a.tag, result=res, validation=val, grid_summary=summ), open(os.path.join(a.out, f"{a.kind}_{a.tag}.json"), "w"), indent=1, default=float)


def arm_swing_scaled(size, mass_case="mid"):
    """Arm swing (basic_tier.arm_swing, unchanged) at the Froude-scaled frequency 0.9 Hz x sqrt(1740 / H) instead of the fixed 0.9 Hz.
    basic_report scales the peak-velocity bar by sqrt(1740 / H) but the script swings at a fixed 0.9 Hz and 36 deg peak to peak, so its
    peak velocity (pi x 0.9 x 36 = 102 deg/s) cannot meet the bar at S, HD-S and M (bar 105-112 deg/s). Returns the same fields plus
    the bar and whether the scaled swing meets both bars (range 16 deg, velocity)."""
    import basic_tier as B
    from harness import Robot
    B.MODE = "balance"
    r = Robot(size, mass_case)
    k = r.meta["H_mm"] / H_HUMAN_MM
    f = 0.9 / math.sqrt(k)
    res = B.arm_swing(r, freq=f)
    best = max((v for v in res.values() if not v["fell"]), key=lambda v: v["p2p_deg"], default=None)
    bar_v = 57.0 / math.sqrt(k)
    return dict(size=size, freq_hz=f, bar_velocity_deg_s=bar_v, best_p2p_deg=(best["p2p_deg"] if best else None),
                peak_vel_deg_s=(best["peak_vel_deg_s"] if best else None),
                passes=bool(best and best["p2p_deg"] >= 16.0 and best["peak_vel_deg_s"] >= bar_v), runs={k_: {a: b for a, b in v.items() if a != "load"} for k_, v in res.items()})


def turn_reach_probe(size):
    """Exploratory, not a tier test: (1) 90 deg in-place turns by stepping with larger yaw per step and shorter timings (walk_study.walk,
    zero forward step), (2) a forward reach with a pelvis lean (hip flexion on both legs) and CoM feedback on, in balance mode.
    Answers 'what blocks the turn and reach bars' with measured numbers."""
    import basic_tier as B, gait, walk_study as W
    from harness import Robot
    from sensors import Sensors
    B.MODE = "balance"
    turns = []
    for ts, td in ((0.5, 0.2), (0.4, 0.15), (0.3, 0.1), (0.25, 0.1), (0.25, 0.08), (0.2, 0.08)):
        for n, yaw in ((4, 22.5), (4, 45.0)):
            try:
                w = W.walk(size, "mid", 0.0, ts, td, seed=0, n=n, yaw_step=math.radians(yaw), zin=0.3, damp=(5.0, 1.0))
                turns.append(dict(t_step=ts, t_dsp=td, steps=n, yaw_step_deg=yaw, fell=bool(w["fell"]), yaw_deg=float(w["yaw_deg"]), duration_s=n * (ts + td)))
            except Exception as e:  # keep the probe going
                turns.append(dict(t_step=ts, t_dsp=td, steps=n, yaw_step_deg=yaw, error=str(e)))
    reach = []
    r = Robot(size, "mid")
    hand = r.body("R_hand")
    for lean in range(0, 65, 5):
        B.settle(r)
        start = [None]
        def arm_fn(t):
            a = -math.pi / 2 * min(1.0, t / 1.0)
            return {"L": a, "R": a}
        def ex(i, q, lean=lean):
            if i == 100:
                start[0] = r.d.xpos[hand].copy()
            f = min(1.0, max(0.0, (i * 0.01 - 1.0) / 1.0))
            for sd in "LR":
                q[r.idx[f"{sd}_hip_pitch"]] += -math.radians(lean) * f
            return q
        log, fell = B.run(r, gait.hold_plan(r, 4.0, arm_fn=arm_fn), Sensors(r, seed=0), extra=ex, feedback=1.0)
        if fell or start[0] is None:
            reach.append(dict(lean_deg=lean, fell=True))
            break
        reach.append(dict(lean_deg=lean, fell=False, reach_m=float(r.d.xpos[hand][0] - start[0][0])))
    return dict(size=size, turns=turns, reach=reach)


def probe(size, out_dir):
    """DIAGNOSTIC: is the walking limit the actuators or the gait and controller? Faster gaits than the search completes (planned
    0.12-0.4 m/s) are run on the geared model with actuator limits raised in the model's meta file (restored afterwards): (A) ankle
    stall x10 and no-load speed 7.85 rad/s (the stock servo's), (B) A plus hip roll x3, (C) B plus hip pitch and knee x3. The meta
    file is edited and restored in place: run it only in a tree no other job is reading. Torque caps only change; gains do not."""
    import walk_study as W
    suffix = {"mid": "", "high": "_high"}
    paths = {c: os.path.join(HERE, f"unit1_{size}{suffix[c]}.meta.json") for c in suffix}
    base = {c: open(p).read() for c, p in paths.items()}

    def setmeta(f):
        for c, p in paths.items():
            d = json.loads(base[c])
            for a in d["actuators"]:
                f(a)
            open(p, "w").write(json.dumps(d))
    def ankle_free(a):
        if "ankle_pitch" in a["joint"] or "ankle_roll" in a["joint"]:
            a["stall_nm"] *= 10.0
            a["noload_rad_s"] = 75.0 * 2 * math.pi / 60

    def A(a):
        ankle_free(a)

    def B(a):
        ankle_free(a)
        if "hip_roll" in a["joint"]:
            a["stall_nm"] *= 3.0

    def C(a):
        B(a)
        if "hip_pitch" in a["joint"] or a["joint"].endswith("knee"):
            a["stall_nm"] *= 3.0
    gaits = ((0.20, 0.5, 0.2), (0.30, 0.4, 0.15), (0.40, 0.3, 0.1))
    out = dict(size=size, gaits=[dict(frac=g[0], t_ss=g[1], t_ds=g[2]) for g in gaits], variants={})
    try:
        for name, f in (("as_modelled", lambda a: None), ("A ankle stall x10 and 7.85 rad/s", A), ("B = A + hip roll x3", B), ("C = B + hip pitch and knee x3", C)):
            setmeta(f)
            rows = []
            for fr, ts, td in gaits:
                w = W.walk(size, "mid", fr, ts, td, seed=0, zin=0.3, damp=(5.0, 1.0))
                rows.append(dict(frac=fr, t_ss=ts, t_ds=td, fell=bool(w["fell"]), completed_steps=int(w["completed_steps"]),
                                 planned_speed_m_s=float(w["planned_speed_m_s"]), measured_speed_m_s=float(w["mean_speed_m_s"])))
            out["variants"][name] = rows
    finally:
        for c, p in paths.items():
            open(p, "w").write(base[c])
    os.makedirs(out_dir, exist_ok=True)
    json.dump(out, open(os.path.join(out_dir, f"probe_{size}.json"), "w"), indent=1)
    return out


def cmd_collect_basic(a):
    """Compact per-size Basic results (verdicts and the numbers the report prints) from basic_results_<size>.json /
    basic_verdicts_<size>.json in --src; --tag names the output basic_<tag>_<size>.json."""
    import math as m
    for sz in a.sizes.split(","):
        v = json.load(open(os.path.join(a.src, f"basic_verdicts_{sz}.json")))
        rp = os.path.join(a.src, f"basic_results_{sz}.json")
        out = dict(size=sz, tag=a.tag, verdicts=v["verdicts"], fails=v["fails"])
        if os.path.exists(rp):   # the committed stock run keeps only the verdicts and a markdown table, not the per-size json
            res = json.load(open(rp))
            sw, tu, fr = res["slow_walk"], res["turn_in_place_90"], res["forward_reach"]
            meta = json.load(open(os.path.join(HERE, f"unit1_{sz}.meta.json")))
            out.update(slow_walk_speed_m_s=sw["mean_speed_m_s"], slow_walk_fell=sw["fell"], slow_walk_bar_m_s=slow_walk_bar(meta["H_mm"]),
                       turn_achieved_deg=tu.get("achieved_yaw_deg"), turn_fell=tu["fell"], reach_m=fr["reach_m"])
        os.makedirs(a.out, exist_ok=True)
        json.dump(out, open(os.path.join(a.out, f"basic_{a.tag}_{sz}.json"), "w"), indent=1, default=float)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    pb = sub.add_parser("collect-basic")
    pb.add_argument("--src", required=True)
    pb.add_argument("--out", required=True)
    pb.add_argument("--tag", required=True)
    pb.add_argument("--sizes", required=True)
    pc = sub.add_parser("collect")
    pc.add_argument("--inputs", required=True)
    pc.add_argument("--out", required=True)
    pc.add_argument("--tag", required=True)
    pc.add_argument("--kind", default="walk", choices=["walk", "ext"])
    for n in ("basic", "loads", "dorsi", "ext", "probe", "arm", "explore", "depth"):
        p = sub.add_parser(n)
        p.add_argument("--size", required=True)
        p.add_argument("--out", required=True)
        p.add_argument("--walk-json", default=os.path.join(HERE, "results", "walk_study.json"))
        p.add_argument("--tag", default="geared")
        p.add_argument("--workers", type=int, default=4)
    pk = sub.add_parser("bundle")
    pk.add_argument("--src", required=True, help="directory of result files")
    pk.add_argument("--results", required=True, help="bundle file to write")
    p = sub.add_parser("report")
    p.add_argument("--results", default=os.path.join(HERE, "results", "geared_ankle_results.json"))
    p.add_argument("--md", default=os.path.join(HERE, "..", "..", "docs", "mechanical", "GEARED_ANKLE_STUDY.md"))
    a = ap.parse_args()
    if a.cmd == "collect-basic":
        cmd_collect_basic(a)
    elif a.cmd == "collect":
        cmd_collect(a)
    elif a.cmd == "basic":
        basic(a.size, a.walk_json, a.out)
    elif a.cmd == "loads":
        setting = json.load(open(a.walk_json))["result"][a.size]
        os.makedirs(a.out, exist_ok=True)
        out = walk_loads(a.size, setting)
        out["setting"] = setting
        json.dump(out, open(os.path.join(a.out, f"loads_{a.tag}_{a.size}.json"), "w"), indent=1, default=float)
        print(json.dumps(out["worst"], indent=1))
    elif a.cmd == "dorsi":
        dorsi(a.size, a.out, a.tag)
    elif a.cmd == "ext":
        cmd_ext(a)
    elif a.cmd == "bundle":
        print(bundle(a.src, a.results), "files packed into", a.results)
    elif a.cmd == "depth":
        os.makedirs(a.out, exist_ok=True)
        json.dump(squat_depth_table(a.size), open(os.path.join(a.out, f"depth_{a.size}.json"), "w"), indent=1, default=float)
        print(a.size, "done")
    elif a.cmd == "explore":
        os.makedirs(a.out, exist_ok=True)
        o = turn_reach_probe(a.size)
        json.dump(o, open(os.path.join(a.out, f"explore_{a.tag}_{a.size}.json"), "w"), indent=1, default=float)
        print(a.size, "done")
    elif a.cmd == "arm":
        os.makedirs(a.out, exist_ok=True)
        o = arm_swing_scaled(a.size)
        json.dump(o, open(os.path.join(a.out, f"arm_scaled_{a.tag}_{a.size}.json"), "w"), indent=1, default=float)
        print(json.dumps({k: v for k, v in o.items() if k != "runs"}))
    elif a.cmd == "probe":
        print(json.dumps(probe(a.size, a.out), indent=1))
    else:
        open(a.md, "w", encoding="utf-8").write(report(a.results))


if __name__ == "__main__":
    main()
