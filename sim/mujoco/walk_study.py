"""Step 5 walking study: the fastest walk each size completes, measured (not planned), with the step 2 balance
controller in the loop, realistic sensing, stock STS3250 ankles and AK45-10 knees.

    python sim/mujoco/walk_study.py [--sizes S,HD-S,M,HD-M,L,HD] [--out walk_study] [--workers 8]

Gait: ZMP preview plan (gait.plan), 10 steps with start and stop, feet at the stance width (the old Basic-tier walk put
them at +/-30 mm, inside the stance, and fell after 2 steps), the pelvis lowered as the CoM moves sideways (as in the
step 3 one-leg plan, so the unloaded leg is never driven straight). Search: step length (fraction of the leg length
2 L) x timing (single / double support) at mid mass, seed 0; the fastest settings are then re-run at seeds 0, 1 and 2
at mid and high mass, and the reported speed is the fastest setting that completes all six runs without a fall.
Speed = CoM progress from the first lift-off to the last landing (metrics.walk). Froude-scaled human-equivalent speed =
v x sqrt(1740 mm / H) (basic_report.py scaling, Hof 1996), also in mph. All numbers are sim ESTIMATES."""
import argparse
import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SIZES = ("S", "HD-S", "M", "HD-M", "L", "HD")
H_HUMAN_MM = 1740.0
MPH = 2.236936
FRACS = (0.10, 0.15, 0.20, 0.25, 0.30)
ZINS = (0.0, 0.3)                 # single-support ZMP inset (fraction of the half stance width)
DAMPS = ((3.0, 1.0), (5.0, 1.0))  # walking D-gain set (roll, ankle pitch multipliers); standing uses SIZE_DAMPING
TIMING = ((0.6, 0.3), (0.5, 0.2), (0.4, 0.15), (0.3, 0.1))
N_STEPS = 10
STEP_FB = 0.0    # foot-placement feedback gain on the DCM error (gait.execute step_fb)
ZMP_IN = 0.0     # single-support ZMP inset, fraction of the half stance width


def lower(pl, com0, k=1.5):
    ys = pl["com"][:, 1] - com0[1]
    pl["pel_z"] = pl["pel_z"] - k * ys ** 2 / (2 * pl["pel_z"])


def stance_steps(r, n, L, yaw_step=0.0):
    """Alternating steps at the stance width; the last step closes the feet together."""
    import harness
    _, _, feet, _ = r.stand_kinematics()
    hw = 0.5 * abs(feet["L"][0][1] - feet["R"][0][1])
    yc = 0.5 * (feet["L"][0][1] + feet["R"][0][1])
    x = {s: feet[s][0][0] for s in "LR"}
    steps, side = [], "L"
    for k in range(n):
        o = "R" if side == "L" else "L"
        if yaw_step:
            yaw = yaw_step * (k // 2 + 1) if side == "L" else yaw_step * (k // 2 + 1)
            p = harness.rotz(yaw)[:2, :2] @ np.array([0.0, hw if side == "L" else -hw])
            steps.append((side, feet["L"][0][0] + p[0], yc + p[1], yaw))
        else:
            x[side] = (x[o] + L) if k < n - 1 else x[o]
            steps.append((side, x[side], yc + (hw if side == "L" else -hw), 0.0))
        side = o
    return steps


def walk(size, case, frac, t_ss, t_ds, seed=0, n=N_STEPS, yaw_step=0.0, toe=None, zin=ZMP_IN, kfb=STEP_FB, damp=None):
    import balance as B
    import basic_tier as bt
    import gait
    import metrics
    import sensors as SN
    from harness import Robot
    r = Robot(size, case) if toe is None else Robot(xml=os.path.join(HERE, f"unit1_{size}{'' if case == 'mid' else '_' + case}{toe}.xml"))
    dmp = None if damp is None else dict(roll=float(damp[0]), ankle_pitch=float(damp[1]))
    B.apply_gains(r, dmp, toe_soft=1.0)
    bt.settle(r)
    bal = B.Balance(r, None, damping=dmp)
    pel0, R0, feet0, com0 = r.stand_kinematics()
    leg = 2 * r.meta["link_mm"] / 1000.0
    L = frac * leg
    lift = 0.08 * leg
    hw = 0.5 * abs(feet0["L"][0][1] - feet0["R"][0][1])
    pl = gait.plan(r, stance_steps(r, n, L, yaw_step), t_ss, t_ds, lift=lift, zmp_fwd=0.01 * r.meta["s"], zmp_in=zin * hw)
    lower(pl, com0)
    log, fell = gait.execute(r, pl, sens=SN.Sensors(r, seed=seed), bal=bal, feedback=0.0, posture=0.0, ank=(0, 0),
                             ank_roll=(0, 0), gff=1.0, step_fb=kfb, step_lim=(0.25 * r.meta["foot_length_mm"] / 1000.0, 0.5 * hw))
    w = metrics.walk(log, pl, fell)
    tau = np.abs(np.asarray(log["tau"]))
    ia = [r.idx[f"{s}_ankle_{j}"] for s in "LR" for j in ("pitch", "roll")]
    ik = [r.idx[f"{s}_knee"] for s in "LR"]
    t = np.asarray(log["t"]) - log["t"][0]
    sel = t >= 1.0
    yaw = np.degrees(np.unwrap(np.asarray(log["yaw"])))
    w.update(zin=zin, damp=list(damp) if damp else None, size=size, case=case, frac=frac, step_m=L, t_ss=t_ss, t_ds=t_ds, seed=seed, H_mm=r.meta["H_mm"],
             leg_m=leg, planned_speed_m_s=L / (t_ss + t_ds), yaw_deg=float(yaw[-1] - yaw[0]),
             ankle_pitch_peak=float(tau[sel][:, ia[0::2]].max()), ankle_roll_peak=float(tau[sel][:, ia[1::2]].max()),
             ankle_pitch_rms=float(np.sqrt((np.asarray(log["tau"])[sel][:, ia[0::2]] ** 2).mean(0)).max()),
             ankle_roll_rms=float(np.sqrt((np.asarray(log["tau"])[sel][:, ia[1::2]] ** 2).mean(0)).max()),
             knee_peak=float(tau[sel][:, ik].max()), knee_vel_peak_deg_s=float(np.degrees(np.abs(np.asarray(log["qd"])[:, ik]).max())),
             mass_kg=float(r.m.body_subtreemass[1]))
    return w


def _job(a):
    return walk(*a)


def human_equiv(v, H_mm):
    return v * math.sqrt(H_HUMAN_MM / H_mm)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sizes", default=",".join(SIZES))
    ap.add_argument("--out", default=os.path.join(HERE, "results", "walk_study"))
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--from-json", action="store_true", help="re-summarize the saved grid and validation runs (no simulation)")
    a = ap.parse_args()
    sizes = a.sizes.split(",")
    if a.from_json:
        saved = json.load(open(a.out + ".json"))
        g, v = saved["grid"], saved["validation"]
        for o in g + v:
            o["damp"] = tuple(o["damp"]) if o.get("damp") else o.get("damp")
        grid = []
    grid = [(sz, "mid", f, ts, td, 0, N_STEPS, 0.0, None, z, STEP_FB, dm) for sz in sizes for f in FRACS for ts, td in TIMING
            for z in ZINS for dm in DAMPS]
    with ProcessPoolExecutor(a.workers) as ex:
        if a.from_json:
            pass
        else:
            g = list(ex.map(_job, grid))
        cand = {}
        for o in ([] if a.from_json else g):
            if not o["fell"] and o["completed_steps"] == N_STEPS:
                cand.setdefault(o["size"], []).append(o)
        val = []
        for sz in sizes:
            best = sorted(cand.get(sz, []), key=lambda o: -o["mean_speed_m_s"])[:4]
            val += [(sz, c, o["frac"], o["t_ss"], o["t_ds"], sd, N_STEPS, 0.0, None, o["zin"], STEP_FB, tuple(o["damp"]))
                    for o in best for c in ("mid", "high") for sd in (0, 1, 2)]
        if not a.from_json:
            v = list(ex.map(_job, val))
    res = {}
    for sz in sizes:
        groups = {}
        for o in v:
            if o["size"] == sz:
                groups.setdefault((o["frac"], o["t_ss"], o["t_ds"], o["zin"], tuple(o["damp"])), []).append(o)
        ok = [(k, os_) for k, os_ in groups.items() if all(not o["fell"] and o["completed_steps"] == N_STEPS for o in os_)]
        if ok:
            k, os_ = max(ok, key=lambda kv: min(o["mean_speed_m_s"] for o in kv[1]))
            vmin = min(o["mean_speed_m_s"] for o in os_)
            res[sz] = dict(frac=k[0], t_ss=k[1], t_ds=k[2], zin=k[3], damp=list(k[4]), step_m=os_[0]["step_m"], speed_m_s=vmin,
                           speed_mean_m_s=float(np.mean([o["mean_speed_m_s"] for o in os_])), H_mm=os_[0]["H_mm"],
                           human_equiv_m_s=human_equiv(vmin, os_[0]["H_mm"]), human_equiv_mph=human_equiv(vmin, os_[0]["H_mm"]) * MPH,
                           froude=vmin / math.sqrt(9.81 * os_[0]["leg_m"]),
                           ankle_pitch_peak=max(o["ankle_pitch_peak"] for o in os_), ankle_roll_peak=max(o["ankle_roll_peak"] for o in os_),
                           ankle_pitch_rms=max(o["ankle_pitch_rms"] for o in os_), ankle_roll_rms=max(o["ankle_roll_rms"] for o in os_),
                           knee_peak=max(o["knee_peak"] for o in os_), knee_vel_peak_deg_s=max(o["knee_vel_peak_deg_s"] for o in os_))
        else:   # no setting completed all six runs: report the one with the most completed runs (partial), speed of those runs
            best = max(groups.items(), key=lambda kv: (sum(1 for o in kv[1] if not o["fell"] and o["completed_steps"] == N_STEPS),
                                                       sum(o["mean_speed_m_s"] for o in kv[1] if not o["fell"] and o["completed_steps"] == N_STEPS)),
                       default=None)
            done = [o for o in best[1] if not o["fell"] and o["completed_steps"] == N_STEPS] if best else []
            if done:
                k, os_ = best[0], done
                vmin = min(o["mean_speed_m_s"] for o in os_)
                res[sz] = dict(frac=k[0], t_ss=k[1], t_ds=k[2], zin=k[3], damp=list(k[4]), step_m=os_[0]["step_m"], speed_m_s=vmin,
                               speed_mean_m_s=float(np.mean([o["mean_speed_m_s"] for o in os_])), H_mm=os_[0]["H_mm"],
                               human_equiv_m_s=human_equiv(vmin, os_[0]["H_mm"]), human_equiv_mph=human_equiv(vmin, os_[0]["H_mm"]) * MPH,
                               froude=vmin / math.sqrt(9.81 * os_[0]["leg_m"]), partial=f"{len(done)} of {len(best[1])} runs completed",
                               ankle_pitch_peak=max(o["ankle_pitch_peak"] for o in os_), ankle_roll_peak=max(o["ankle_roll_peak"] for o in os_),
                               ankle_pitch_rms=max(o["ankle_pitch_rms"] for o in os_), ankle_roll_rms=max(o["ankle_roll_rms"] for o in os_),
                               knee_peak=max(o["knee_peak"] for o in os_), knee_vel_peak_deg_s=max(o["knee_vel_peak_deg_s"] for o in os_))
            else:
                res[sz] = None
    json.dump(dict(grid=g, validation=v, result=res), open(a.out + ".json", "w"), indent=1, default=float)
    md = ["# Step 5 walking speed per size (generated by walk_study.py)", "",
          "Measured CoM speed (first lift-off to last landing) of the fastest setting that completed 10 steps with start "
          "and stop at seeds 0, 1, 2 and mid and high mass (the slowest of the six runs is reported). Human-equivalent = "
          "Froude scaling v x sqrt(1740 / H). Stock STS3250 ankles, AK45-10 knees (applied stage-1 springs), realistic sensing. Sim ESTIMATES.", "",
          "| Size | H mm | Step (m, × leg) | Single / double support (s), ZMP inset, D set | Speed m/s (min / mean) | Human-equivalent m/s | Human-equivalent mph | Froude | Ankle pitch peak / RMS N·m | Ankle roll peak / RMS N·m | Knee peak N·m | Knee speed peak °/s |",
          "| :--- | ---: | :--- | :--- | :--- | ---: | ---: | ---: | :--- | :--- | ---: | ---: |"]
    for sz in sizes:
        o = res[sz]
        if o is None:
            md.append(f"| {sz} | | no setting completed all six runs | | 0 | 0 | 0 | | | | | |")
            continue
        md.append(f"| {sz}{' (PARTIAL: ' + o['partial'] + ')' if o.get('partial') else ''} | {o['H_mm']:.0f} | {o['step_m']:.3f} ({o['frac']:.2f}) | {o['t_ss']} / {o['t_ds']}, {o['zin']}, {tuple(o['damp'])} | {o['speed_m_s']:.3f} / {o['speed_mean_m_s']:.3f} | "
                  f"{o['human_equiv_m_s']:.2f} | {o['human_equiv_mph']:.2f} | {o['froude']:.3f} | {o['ankle_pitch_peak']:.2f} / {o['ankle_pitch_rms']:.2f} | "
                  f"{o['ankle_roll_peak']:.2f} / {o['ankle_roll_rms']:.2f} | {o['knee_peak']:.2f} | {o['knee_vel_peak_deg_s']:.0f} |")
    md += ["", "Search grid (mid mass, seed 0): completed / planned steps and measured speed.", "",
           "| Size | Step × leg | t_ss / t_ds | ZMP inset | D set | Steps | Fell | Speed m/s |", "| :--- | ---: | :--- | ---: | :--- | ---: | :--- | ---: |"]
    for o in g:
        md.append(f"| {o['size']} | {o['frac']:.2f} | {o['t_ss']} / {o['t_ds']} | {o['zin']} | {tuple(o['damp'])} | {o['completed_steps']} | {'yes' if o['fell'] else 'no'} | {o['mean_speed_m_s']:.3f} |")
    open(a.out + ".md", "w").write("\n".join(md) + "\n")
    print("\n".join(md[:14]))


if __name__ == "__main__":
    main()
