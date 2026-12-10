"""Intermediate-tier tests for Unit-1 (size M by default): comfortable-speed walking, a 90 deg walking turn, squat depth,
rise from a squat (the sit-to-stand proxy), bend toward the floor, and single-leg stance. Scripted controllers only (no
learning), built on the Basic-tier primitives (basic_tier.py, gait.py). The tier's movement list is Jade's call for
Craig's review (docs/mechanical/GAIT_GAP_PROPOSAL.md names bending to the floor and sit-to-stand as Intermediate movements; stairs
need stair geometry in the MJCF, which does not exist: reported as NOT RUN, not as a pass).

Usage:  python intermediate_tier.py [--size M] [--mass-case mid] [--out intermediate_results.json] [--only squat,rise] [--smoke]
Writes intermediate_results.json and intermediate_results.md (robot value against the size-scaled human bar of baselines.py).
Craig's rules: run only what is asked, stop and report on a failure; no tier is re-run to improve a number. --smoke
shortens every test to prove the script runs (its numbers are not results and are not written to the results files)."""
import argparse
import json
import math
import os

import numpy as np

import basic_tier as B
import gait
import metrics
from baselines import INTERMEDIATE
from harness import Robot
from sensors import Sensors

HERE = os.path.dirname(os.path.abspath(__file__))
H_HUMAN_MM = 1740.0
CTRL = dict(B.CTRL, feedback=1.0)          # CoM feedback on the pelvis target (as forward_reach); ESTIMATE, not tuned for these tests
FAST = dict(t_ss=0.40, t_ds=0.20, lift=0.025, zmp_fwd=0.01, half_width=0.03, ank=(6.0, 0.0))   # ESTIMATE, from the Basic grid; not tuned


def _run(r, pl, extra=None, ctrl=None):
    if B.MODE == "balance":   # step 5: the step 2 balance controller in the loop (basic_tier.run); the legacy ankle gains do not apply
        kw = dict(feedback=(ctrl or CTRL).get("feedback", 0.0)) if ctrl is None else {}
        return B.run(r, pl, Sensors(r, seed=B.SEED), extra=extra, **kw)
    return gait.execute(r, pl, sens=Sensors(r, seed=B.SEED), extra=extra, **(ctrl or CTRL))


def knee_flex_deg(r, log):
    q = np.asarray(log["q"])
    return np.degrees(0.5 * (q[:, r.idx["L_knee"]] + q[:, r.idx["R_knee"]]))


def knee_torque_per_kg(r, log, i0=0, i1=None):
    """Peak |servo torque| of the two knees (N.m) divided by the model mass (kg), over log rows i0:i1. The servo torque is
    the commanded current-limited torque (log['tau'] = d.ctrl), not a joint reaction; the knee assist spring is not in it."""
    tau = np.abs(np.asarray(log["tau"])[i0:i1])
    if tau.size == 0:
        return float("nan"), float("nan")
    k = [r.idx["L_knee"], r.idx["R_knee"]]
    peak = float(tau[:, k].max())
    return peak, peak / float(r.meta["total_mass_kg_input"])


def comfortable_walk(r, smoke=False):
    """Ten steps at a faster cadence than Basic (0.6 s per step, 0.05 m): start, walk, stop."""
    L, n = 0.05, (4 if smoke else 10)
    if B.MODE == "balance":   # step 5: the size's walk_study.py setting (the fastest walk that completes), same as the Basic slow walk
        return B.slow_walk(r, L=L, n=n)
    B.settle(r)
    pl = gait.plan(r, B.walk_steps(r, n, L, FAST["half_width"]), FAST["t_ss"], FAST["t_ds"], lift=FAST["lift"], zmp_fwd=FAST["zmp_fwd"])
    log, fell = _run(r, pl, ctrl=dict(B.CTRL, ank=FAST["ank"]))
    w = metrics.walk(log, pl, fell)
    w.update(step_length_m=L, planned_speed_m_s=L / (FAST["t_ss"] + FAST["t_ds"]), froude_leg_m=B.leg_length(r),
             load=metrics.torque_load(r, log))
    return w


def walking_turn_90(r, smoke=False):
    """90 deg turn in two step pairs of 45 deg (fewer, faster steps than the Basic turn): duration is the planned time."""
    if B.MODE == "balance":   # step 5: 45 deg step pairs with the walk_study.py setting of this size
        import walk_study as W
        o = B.walk_setting(r.meta["size"])
        n = 2 * (1 if smoke else 2)
        w = W.walk(r.meta["size"], r.meta["mass_case"], 0.0, o["t_ss"], o["t_ds"], seed=B.SEED, n=n, yaw_step=math.radians(45.0), zin=o["zin"], damp=o["damp"])
        w.update(achieved_yaw_deg=w["yaw_deg"], planned_steps=n, planned_duration_s=float(n * (o["t_ss"] + o["t_ds"])))
        return w
    B.settle(r)
    n = 2 * (1 if smoke else 2)
    steps = B.walk_steps(r, n, 0.0, FAST["half_width"], yaw_step=math.radians(45.0))
    pl = gait.plan(r, steps, FAST["t_ss"], FAST["t_ds"], lift=FAST["lift"], zmp_fwd=FAST["zmp_fwd"])
    log, fell = _run(r, pl, ctrl=dict(B.CTRL, ank=FAST["ank"]))
    w = metrics.walk(log, pl, fell)
    yaw = np.degrees(np.unwrap(np.asarray(log["yaw"])))
    w.update(achieved_yaw_deg=float(yaw[-1] - yaw[0]), planned_steps=n, planned_duration_s=float(n * (FAST["t_ss"] + FAST["t_ds"])),
             load=metrics.torque_load(r, log))
    return w


def _pelvis_drop_plan(r, T, drop_fn):
    """Hold plan with the pelvis lowered by drop_fn(t) metres; the IK finds hips, knees and ankles with the feet fixed."""
    pl = gait.hold_plan(r, T)
    pl["pel_z"] = np.array([pl["pel_z"] - drop_fn(t) for t in pl["t"]])
    return pl


def squat_depth(r, smoke=False):
    """Lower the pelvis in 3 s, hold 2 s, rise in 3 s; raise the drop until a fall or the knee hits its limit.
    Reports the largest knee flexion held 2 s without falling, and the knee torque per kg at that depth."""
    hi = float(r.hi[r.idx["L_knee"]])
    # knee_limit_deg set up front so the report shows the model limit even when the first drop falls (it printed "nan")
    best = dict(knee_flex_deg=0.0, drop_m=0.0, knee_limit_deg=math.degrees(hi))
    for drop in (np.arange(0.04, 0.30, 0.04) if not smoke else (0.04,)):
        B.settle(r)
        T = 8.0 if not smoke else 2.0
        t1, t2 = (3.0, 5.0) if not smoke else (0.7, 1.4)
        pl = _pelvis_drop_plan(r, T, lambda t, d=drop: d * (min(t, t1) / t1 if t < t2 else max(0.0, 1 - (t - t2) / t1)))
        log, fell = _run(r, pl)
        if fell:
            best["fell_at_drop_m"] = float(drop)
            break
        t = np.asarray(log["t"]) - log["t"][0]
        sel = (t >= t1 + 0.1) & (t <= t2)
        fl = knee_flex_deg(r, log)[sel].max() if sel.any() else 0.0
        pk, pkg = knee_torque_per_kg(r, log)
        best = dict(knee_flex_deg=float(fl), drop_m=float(drop), peak_knee_torque_nm=pk, peak_knee_torque_nm_per_kg=pkg,
                    load=metrics.torque_load(r, log), knee_limit_deg=math.degrees(hi))
        if fl >= math.degrees(hi) - 2.0:
            break
    return best


def rise_from_squat(r, smoke=False):
    """Sit-to-stand proxy (no chair in the model): from a held squat (the deepest drop that held in squat_depth, or 0.12 m)
    the pelvis rises to standing in T_rise seconds, from slow to fast; reports the fastest rise that completes without a
    fall and the knee torque per kg in it. A chair seat would add contact and a hands-free start; not modelled."""
    out = dict(fastest_rise_s=None, tried={})
    drop = 0.12
    for T_rise in ((4.0, 3.0, 2.0, 1.5, 1.1, 0.8) if not smoke else (1.0,)):
        B.settle(r)
        hold = 2.0 if not smoke else 0.5
        down = 2.0 if not smoke else 0.5
        T = down + hold + T_rise + 1.0

        def dfn(t):
            if t < down:
                return drop * t / down
            if t < down + hold:
                return drop
            return drop * max(0.0, 1 - (t - down - hold) / T_rise)
        log, fell = _run(r, _pelvis_drop_plan(r, T, dfn))
        t = np.asarray(log["t"]) - log["t"][0]
        i0 = int(np.searchsorted(t, down + hold))
        pk, pkg = knee_torque_per_kg(r, log, i0)
        sat = metrics.torque_load(r, log)["continuous_saturation"]
        out["tried"][str(T_rise)] = dict(fell=bool(fell), peak_knee_torque_nm=pk, peak_knee_torque_nm_per_kg=pkg, saturated=bool(sat))
        if fell:
            break
        out["fastest_rise_s"] = T_rise
        out["peak_knee_torque_nm_per_kg"] = pkg
    return out


def bend_to_floor(r, smoke=False):
    """Hip flexion with the arms hanging and the knees bent 20 deg more, in 5 deg steps, CoM held over the feet by feedback.
    Reports the largest hip flexion held 2 s without a fall and the lowest hand height above the floor."""
    hand = r.body("R_hand")
    best = dict(hip_flex_deg=0.0, hand_height_m=None)
    for lean in (np.arange(10.0, 121.0, 10.0) if not smoke else (10.0,)):
        B.settle(r)
        T = 5.0 if not smoke else 1.5
        tr = 2.0 if not smoke else 0.5

        def extra(i, q, lean=lean):
            f = min(1.0, max(0.0, (i * 0.01 - 0.5) / tr))
            for s in "LR":
                q[r.idx[f"{s}_hip_pitch"]] += -math.radians(lean) * f
                q[r.idx[f"{s}_knee"]] += math.radians(20.0) * f
            return q
        log, fell = _run(r, gait.hold_plan(r, T), extra=extra)
        if fell:
            best["fell_at_hip_flex_deg"] = float(lean)
            break
        best = dict(hip_flex_deg=float(lean), hand_height_m=float(r.d.xpos[hand][2]), load=metrics.torque_load(r, log))
    return best


def single_leg_stance(r, smoke=False):
    """Shift the CoM over the left foot in 2 s, lift the right foot (hip and knee flexion), hold; the result is the time
    from the lift until a fall or the end of the 30 s window (the human test caps at 45 s: Springer 2007 used 45 s)."""
    B.settle(r)
    _, _, feet0, com0 = r.stand_kinematics()
    dy = feet0["L"][0][1] - com0[1]
    T = 30.0 if not smoke else 3.0
    ts = 2.0 if not smoke else 0.5
    tl = 3.0 if not smoke else 1.0
    pl = gait.hold_plan(r, T, lambda t: com0[:2] + np.array([0.0, dy * min(1.0, t / ts)]))

    def extra(i, q):
        f = min(1.0, max(0.0, (i * 0.01 - tl) / 1.0))
        q[r.idx["R_hip_pitch"]] += -math.radians(25.0) * f
        q[r.idx["R_knee"]] += math.radians(50.0) * f
        return q
    log, fell = _run(r, pl, extra=extra)
    t = np.asarray(log["t"]) - log["t"][0]
    hold = float(t[-1] - tl) if fell else float(T - tl)
    return dict(fell=bool(fell), hold_s=max(hold, 0.0), window_s=float(T - tl), capped=not fell,
                load=metrics.torque_load(r, log))


TESTS = (("comfortable_walk", comfortable_walk), ("walking_turn_90", walking_turn_90), ("squat_depth", squat_depth),
         ("rise_from_squat", rise_from_squat), ("bend_to_floor", bend_to_floor), ("single_leg_stance", single_leg_stance))


def report(res, meta):
    """Pass/fail of each movement against the size-scaled human bar (the rule of basic_report.py): lengths x k, speeds and times
    x sqrt(k), angles unchanged, torque per kg x k (k = H_robot / 1740 mm)."""
    k = meta["H_mm"] / H_HUMAN_MM
    V = math.sqrt(k)
    rows, verdicts = [], {}

    def row(name, metric, robot, bar, unit, higher, note=""):
        if bar is None or robot is None:
            rows.append((name, metric, robot, bar, "TBD", unit, note))
            return None
        ok = robot >= bar if higher else robot <= bar
        rows.append((name, metric, robot, bar, "PASS" if ok else "FAIL", unit, note))
        return ok

    w = res["comfortable_walk"]
    b = INTERMEDIATE["comfortable_walk"]
    ok = row("Comfortable walk", "mean speed", w["mean_speed_m_s"], b["value"] * V, "m/s", True,
             f"fell after {w['completed_steps']} of {w['planned_steps']} steps" if w["fell"] else "completed with stop")
    verdicts["comfortable_walk"] = False if w["fell"] else ok
    t = res["walking_turn_90"]
    b = INTERMEDIATE["walking_turn_90"]
    done = (not t["fell"]) and abs(t["achieved_yaw_deg"]) >= 85
    ok = row("Walking turn 90°", "duration", t["planned_duration_s"] if done else None, b["value"] * V, "s", False,
             f"achieved {t['achieved_yaw_deg']:.0f}°" + (" then fell" if t["fell"] else ""))
    verdicts["walking_turn_90"] = False if not done else ok
    s = res["squat_depth"]
    b = INTERMEDIATE["squat_depth"]
    ok = row("Squat", "knee flexion held 2 s", s["knee_flex_deg"], b["value"], "°", True, f"knee limit {s.get('knee_limit_deg', float('nan')):.0f}° (design ROM 135° against 154–157° human: Craig's OK pending)")
    verdicts["squat_depth"] = ok
    if "peak_knee_torque_nm_per_kg" in s:
        row("", "peak knee servo torque per kg", s["peak_knee_torque_nm_per_kg"], None, "N.m/kg", False,
            f"information: human squat knee {b['extra']['knee_njt_nm_kg'][0]} N.m/kg x k = {b['extra']['knee_njt_nm_kg'][0] * k:.3f}")
    u = res["rise_from_squat"]
    b = INTERMEDIATE["rise_from_squat"]
    ok = row("Rise from squat (STS proxy)", "fastest completed rise", u["fastest_rise_s"], b["value"] * V, "s", False, "human: young adults rise in under 2 s")
    verdicts["rise_from_squat"] = False if u["fastest_rise_s"] is None else ok
    g = res["bend_to_floor"]
    b = INTERMEDIATE["bend_to_floor"]
    ok = row("Bend to the floor", "hip flexion held", g["hip_flex_deg"], b["value"], "°", True, "AAOS hip flexion 120° (angles unchanged)")
    verdicts["bend_to_floor"] = ok
    row("", "hand height above floor", g.get("hand_height_m"), None, "m", False, "information; no sourced human value (TBD)")
    l = res["single_leg_stance"]
    b = INTERMEDIATE["single_leg_stance"]
    ok = row("Single-leg stance", "hold time", l["hold_s"], b["value"] * V, "s", True, "fell" if l["fell"] else "no fall in the window")
    verdicts["single_leg_stance"] = False if l["fell"] else (None if l["window_s"] < b["value"] * V else ok)
    rows.append(("Stairs", "step up / down", None, None, "NOT RUN", "", "needs stair geometry in the MJCF (does not exist)"))
    fails = sum(1 for v in verdicts.values() if v is False)
    lines = [f"# Intermediate tier, size {res['size']} ({res['mass_case']} mass, {meta.get('total_mass_kg_input', 0):.2f} kg model)", "",
             f"Pass/fail against the size-scaled human bar (k = H_r/H_h = {meta['H_mm']:.0f}/{H_HUMAN_MM:.0f} = {k:.3f}); sources in baselines.py.", "",
             "| Movement | Metric | Robot | Scaled bar | Result | Unit | Note |", "| :--- | :--- | ---: | ---: | :--- | :--- | :--- |"]
    fmt = lambda x: "" if x is None else (f"{x:.3g}" if isinstance(x, float) else str(x))
    for n, m_, rb, bar, rs, unit, note in rows:
        lines.append(f"| {n} | {m_} | {fmt(rb)} | {fmt(bar)} | {rs} | {unit} | {note} |")
    lines += ["", f"Movements failing the scaled bar: {fails} of {len(verdicts)}."]
    return "\n".join(lines) + "\n", dict(verdicts=verdicts, fails=fails)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", default="M")
    ap.add_argument("--mass-case", default="mid")
    ap.add_argument("--out", default=os.path.join(HERE, "results", "intermediate_results.json"))
    ap.add_argument("--only", default="")
    ap.add_argument("--controller", default="balance", choices=("balance", "legacy"), help="step 5: balance.py in the loop (default) or the step 1 scripted controller")
    ap.add_argument("--smoke", action="store_true", help="short runs that only prove the script executes; nothing is written")
    a = ap.parse_args()
    B.MODE = a.controller
    r = Robot(a.size, a.mass_case)
    res = dict(size=a.size, mass_case=a.mass_case, controller=dict(CTRL=CTRL, FAST=FAST) if a.controller == "legacy" else "balance.py + walk_study.py settings")
    want = [x for x in a.only.split(",") if x]
    for name, fn in TESTS:
        if want and name not in want:
            continue
        res[name] = fn(r, smoke=a.smoke)
        print(name, "done", flush=True)
    if a.smoke or want:
        print(json.dumps({k: v for k, v in res.items() if k in dict(TESTS)}, default=float)[:4000])
        return
    md, verd = report(res, r.meta)
    json.dump(res, open(a.out, "w"), indent=1, default=float)
    json.dump(verd, open(a.out.replace("results", "verdicts"), "w"), indent=1)
    open(a.out.replace(".json", ".md"), "w").write(md)
    print(md)


if __name__ == "__main__":
    main()
