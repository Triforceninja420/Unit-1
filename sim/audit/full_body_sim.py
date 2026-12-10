"""Unit-1 whole-body audit, Part 3 (full body) sim runner: the DCM walking controller on main AS-IS (dcm_walk.py,
dcm_walk_params.json; nothing here changes it), stock STS3250 ankle at every size (the approved spec), mid mass,
realistic sensing, seed 0. Sim ESTIMATES (MuJoCo), no hardware data.

Runs per size: quiet standing 30 s, slow walk (10 steps), 90 deg turn, arm swing (16 / 23 / 36 deg p2p), push recovery
(largest pelvis velocity kick survived standing, no step: forward, backward, sideways). For every run: peak and RMS
torque per joint group against the servo stall and continuous ratings (sim/mujoco/servos.py), the ZMP (measured CoP)
margin inside the support hull (5th percentile), and fall / lost-support.

    python3 sim/audit/full_body_sim.py --size S --out runs/full_S.json      (needs MuJoCo and the built unit1_<size>.xml)
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.join(HERE, "..", "mujoco")
sys.path.insert(0, SIM)

GROUPS = ("hip_yaw", "hip_roll", "hip_pitch", "knee", "ankle_pitch", "ankle_roll", "shoulder_pitch", "shoulder_roll",
          "shoulder_yaw", "elbow")


def load_table(r, log):
    """Per joint group: peak |tau| and RMS |tau| (worst side), stall and continuous ratings, fractions."""
    import servos as SV
    tau = np.abs(np.asarray(log["tau"]))
    out = {}
    for j in GROUPS:
        ii = [r.idx[f"{s}_{j}"] for s in "LR"]
        a = r.acts[ii[0]]
        sv = SV.SERVOS.get(a.get("servo", ""), {})
        stall = float(r.stall[ii[0]])
        cont = float(sv.get("cont_nm", 0.0)) or None
        pk = float(tau[:, ii].max())
        rms = float(max(np.sqrt((tau[:, i] ** 2).mean()) for i in ii))
        out[j] = dict(servo=a.get("servo"), peak_nm=pk, rms_nm=rms, stall_nm=stall, cont_nm=cont,
                      peak_frac_stall=pk / stall, rms_frac_cont=(rms / cont) if cont else None)
    return out


def zmp_tracker(r, marg):
    import mujoco
    from walk_margins import hull_margin
    m, d = r.m, r.d
    mg = float(m.body_subtreemass[1]) * 9.81
    feet = set(r.foot_col)
    f6 = np.zeros(6)

    def tick(t):
        pts, cop, tot = [], np.zeros(2), 0.0
        for i in range(d.ncon):
            cc = d.contact[i]
            for gg in (cc.geom1, cc.geom2):
                if gg in feet:
                    mujoco.mj_contactForce(m, d, i, f6)
                    cop += f6[0] * cc.pos[:2]
                    tot += f6[0]
                    Rg, hs = d.geom_xmat[gg].reshape(3, 3), m.geom_size[gg]
                    pts += [(d.geom_xpos[gg] + Rg @ np.array([sx * hs[0], sy * hs[1], 0.0]))[:2] for sx in (-1, 1) for sy in (-1, 1)]
        if tot >= 0.3 * mg and len(pts) >= 3:
            marg.append(hull_margin(np.array(pts), cop / tot))
    return tick


def _marg(marg):
    return dict(zmp_margin_p5_mm=1000.0 * float(np.percentile(marg, 5)) if marg else None,
                zmp_margin_median_mm=1000.0 * float(np.median(marg)) if marg else None)


def stand(size, p, T=30.0):
    import dcm_basic as B
    import dcm_walk as DW
    import metrics
    c = B.ctrl_for(p, "stand")
    r = B.make(size, "mid", None, c.get("kv"))
    W = DW.Walker(r, c, seed=B.SEED)
    W.settle()
    marg = []
    log, fell = W.run([], t_start=0.0, t_end=T, on_tick=zmp_tracker(r, marg))
    s = metrics.cop_sway(log["cop"][100:], 0.01)
    s.update(fell=bool(fell), load=load_table(r, log), **_marg(marg))
    return s


def move(size, p, kind):
    import dcm_basic as B
    import dcm_walk as DW
    g = p[kind]
    c = B.ctrl_for(p, kind)
    r = B.make(size, "mid", None, c.get("kv"))
    W = DW.Walker(r, c, seed=B.SEED)
    W.settle()
    st = (B.straight_steps(r, 10, g["L"], g["t_ss"], g["t_ds"]) if kind == "walk"
          else B.turn_steps(r, g["n"], 90.0, g["t_ss"], g["t_ds"]))
    marg = []
    log, fell = W.run(st, t_start=c.get("tstart", 0.6), on_tick=zmp_tracker(r, marg))
    w = B.walk_metrics(W, log, fell, c.get("tstart", 0.6))
    yaw = np.degrees(np.unwrap(np.asarray(log["yaw"])))
    w.update(step_length_m=g.get("L"), t_ss=g["t_ss"], t_ds=g["t_ds"], n=g.get("n"),
             yaw_deg=float(yaw[-1] - yaw[0]), turn_duration_s=float(g.get("n", 0) * (g["t_ss"] + g["t_ds"])),
             load=load_table(r, log), **_marg(marg))
    return w


def arm_swing(size, p, T=8.0):
    import dcm_basic as B
    import dcm_walk as DW
    import metrics
    r0 = B.make(size, "mid", None)
    freq = 0.9 * math.sqrt(1740.0 / r0.meta["H_mm"])
    out = dict(freq_hz=freq)
    for p2p in (16.0, 23.0, 36.0):
        c = B.ctrl_for(p, "stand")
        r = B.make(size, "mid", None, c.get("kv"))
        W = DW.Walker(r, c, seed=B.SEED)
        W.settle()
        A = math.radians(p2p / 2)
        log, fell = W.run([], t_start=0.0, t_end=T, arm_fn=lambda t: {
            "L_shoulder_pitch": A * math.sin(2 * math.pi * freq * t), "R_shoulder_pitch": -A * math.sin(2 * math.pi * freq * t)})
        a = metrics.amplitude(np.asarray(log["q"])[:, r.idx["R_shoulder_pitch"]], log["t"])
        a.update(commanded_p2p_deg=p2p, fell=bool(fell), load=load_table(r, log))
        out[f"{int(p2p)}deg"] = a
    return out


def push_ok(size, p, axis, dv):
    import dcm_basic as B
    import dcm_walk as DW
    c = B.ctrl_for(p, "stand")
    r = B.make(size, "mid", None, c.get("kv"))
    W = DW.Walker(r, c, seed=B.SEED)
    W.settle()
    done = [False]

    def tick(t):
        if not done[0] and t >= 0.5:
            r.d.qvel[axis] += dv
            done[0] = True
    log, fell = W.run([], t_start=0.0, t_end=3.0, on_tick=tick)
    return not (bool(fell) or B.lost_support(r, log)), float(r.m.body_subtreemass[1])


def push(size, p, axis, sign, hi=0.6, iters=7):
    lo, M = 0.0, None
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        ok, M = push_ok(size, p, axis, sign * mid)
        lo, hi = (mid, hi) if ok else (lo, mid)
    return dict(dv_m_s=lo, impulse_ns=lo * M, mass_kg=M, resolution_m_s=0.6 / 2 ** iters)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", default="S")
    ap.add_argument("--only", default="")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    p = json.load(open(os.path.join(SIM, "dcm_walk_params.json")))["sizes"][a.size]
    want = [x for x in a.only.split(",") if x]
    out = dict(size=a.size, ankle="stock", mass_case="mid", controller="dcm_walk.py on main, dcm_walk_params.json as-is")
    jobs = [("quiet_standing", lambda: stand(a.size, p)), ("slow_walk", lambda: move(a.size, p, "walk")),
            ("turn_90", lambda: move(a.size, p, "turn")), ("arm_swing", lambda: arm_swing(a.size, p)),
            ("push_forward", lambda: push(a.size, p, 0, 1)), ("push_backward", lambda: push(a.size, p, 0, -1)),
            ("push_sideways", lambda: push(a.size, p, 1, 1))]
    for name, fn in jobs:
        if want and name not in want:
            continue
        out[name] = fn()
        json.dump(out, open(a.out, "w"), indent=1, default=float)
        print(name, "done", flush=True)


if __name__ == "__main__":
    main()
