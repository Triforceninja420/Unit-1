"""Unit-1 whole-body audit, Part 2 (lower body) sim probe: squat depth held with the DCM controller's stand mode on main
AS-IS (dcm_walk.py, dcm_walk_params.json), using only its existing knee_nom setting (the stance knee flexion that sets the
pelvis height; z_ramp sets the lowering time). Stock STS3250 ankle, mid mass, realistic sensing, seed 0. A depth counts
when the robot holds 4 s without a fall or lost foot support; reports the measured knee flexion, peak / RMS torque per
joint group against stall / continuous, and the ZMP margin. Sim ESTIMATES.

    python3 sim/audit/lower_body_sim.py --size S --out runs/squat_S.json
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "mujoco"))
sys.path.insert(0, HERE)
import full_body_sim as FB  # noqa: E402

KNEES = (20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120, 130)


def hold(size, p, knee, T=6.0, ramp=2.0):
    import dcm_basic as B
    import dcm_walk as DW
    c = B.ctrl_for(p, "stand")
    c.update(knee_nom=float(knee), knee_min=0.0, z_ramp=ramp)
    r = B.make(size, "mid", None, c.get("kv"))
    W = DW.Walker(r, c, seed=B.SEED)
    W.settle()
    marg = []
    log, fell = W.run([], t_start=0.0, t_end=T, on_tick=FB.zmp_tracker(r, marg))
    fell = bool(fell) or B.lost_support(r, log)
    q = np.asarray(log["q"])
    kn = np.degrees(np.abs(q[-100:, r.idx["L_knee"]])).mean() if len(q) > 100 else 0.0
    an = np.degrees(q[:, r.idx["L_ankle_pitch"]])
    hp = np.degrees(q[:, r.idx["L_hip_pitch"]])
    return dict(knee_cmd_deg=knee, fell=fell, knee_meas_deg=float(kn), ankle_pitch_range_deg=(float(an.min()), float(an.max())),
                ankle_stop_deg=(float(np.degrees(r.lo[r.idx["L_ankle_pitch"]])), float(np.degrees(r.hi[r.idx["L_ankle_pitch"]]))),
                hip_pitch_range_deg=(float(hp.min()), float(hp.max())), load=FB.load_table(r, log), **FB._marg(marg))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", default="S")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    p = json.load(open(os.path.join(HERE, "..", "mujoco", "dcm_walk_params.json")))["sizes"][a.size]
    out = dict(size=a.size, tried=[], deepest=None)
    for k in KNEES:
        res = hold(a.size, p, k)
        out["tried"].append(res)
        print(a.size, k, res["fell"], round(res["knee_meas_deg"], 1), flush=True)
        if res["fell"]:
            break
        out["deepest"] = res
        json.dump(out, open(a.out, "w"), indent=1, default=float)
    json.dump(out, open(a.out, "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
