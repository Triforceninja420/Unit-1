"""Heels-up squat mode (Craig, 5:42 AM PT: squat goes controller-first). Stand-mode DCM controller with both heels raised
about the toe line, the CoM moved over the forefoot and the pelvis lowered, optionally with a trunk lean; hold 2 s.

    python3 squat_mode.py --size S --xml-dir <folder> [--knee-spring 1.5] --out squat_S.json

Reports the deepest knee flexion held 2 s without a fall (harness fall or feet under 30 % of the weight for 0.1 s) against
the 29 deg the flat-foot squat reaches (docs/sim/BODY_AUDIT.md item 3), with the ankle / knee / hip loads at that depth.
Why heels up: with the foot flat the stance ankle sits at the 20 deg dorsiflexion stop after about 1 cm of drop; raising the
heel turns the shank forward without dorsiflexing the ankle. Double support shares the weight, so the forefoot moment per
ankle is about half of the single-support heel-rise figure (estimate). Sim ESTIMATE; needs MuJoCo."""
import argparse, itertools, json, math, os, sys
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dcm_basic as B  # noqa: E402
import dcm_walk as DW  # noqa: E402

FLAT_SQUAT_DEG = 29.0


def one(args):
    size, xml_dir, kneeT, heel_deg, drop, lean_deg, co_frac = args
    p = json.load(open(os.path.join(HERE, "dcm_walk_params.json")))["sizes"][size]
    c = B.ctrl_for(p, "stand")
    r = B.make(size, "mid", xml_dir, c.get("kv"))
    if kneeT is not None:
        DW.set_knee_spring(r, kneeT)
    g0 = r.foot_col[0]
    mtp_x = float(r.m.body_pos[r.body("L_toe1")][0])
    t0, t1, t2 = 0.5, 3.5, 5.5
    ramp = lambda t: DW.min_jerk(float(np.clip((t - t0) / (t1 - t0), 0.0, 1.0)))
    c["heel_both"] = lambda t: math.radians(heel_deg) * ramp(t)
    c["z_drop"] = lambda t: drop * ramp(t)
    c["trunk_pitch"] = lambda t: math.radians(lean_deg) * ramp(t)
    c["com_off"] = lambda t: co_frac * mtp_x * ramp(t)
    W = DW.Walker(r, c, seed=0)
    W.settle()
    log, fell = W.run([], t_start=0.0, t_end=t2)
    ff = np.array(log["ff"]).sum(1)
    mg = float(r.m.body_subtreemass[1]) * 9.80665
    low = ff < 0.3 * mg
    run_ = 0
    for x in low:
        run_ = run_ + 1 if x else 0
        if run_ >= 10:
            fell = True
            break
    t = np.asarray(log["t"]) - log["t"][0]
    q = np.asarray(log["q"])
    tau = np.asarray(log["tau"])
    sel = (t >= t1 + 0.1) & (t <= t2)
    kn = math.degrees(float(q[sel][:, r.idx["L_knee"]].min())) if sel.any() else 0.0
    loads = {j: round(float(np.abs(tau[sel][:, [r.idx[f"L_{j}"], r.idx[f"R_{j}"]]]).max() / r.stall[r.idx[f"L_{j}"]]), 2) if sel.any() else None
             for j in ("ankle_pitch", "knee", "hip_pitch", "hip_roll")}
    return dict(heel_deg=heel_deg, drop_m=drop, lean_deg=lean_deg, com_off_frac=co_frac, fell=bool(fell),
                knee_flex_deg=round(kn, 1), hip_flex_deg=round(-math.degrees(float(q[sel][:, r.idx["L_hip_pitch"]].max())), 1) if sel.any() else None,
                ankle_deg=round(math.degrees(float(q[sel][:, r.idx["L_ankle_pitch"]].mean())), 1) if sel.any() else None,
                peak_over_stall=loads)


def sweep(size, xml_dir, kneeT=None, procs=8):
    sc = json.load(open(os.path.join(xml_dir, f"unit1_{size}.meta.json")))["s"]
    grid = list(itertools.product([0.0, 10.0, 20.0, 30.0, 40.0], [d * sc for d in (0.01, 0.02, 0.03, 0.05, 0.08, 0.12)],
                                  [0.0, 15.0, 30.0], [0.0, 0.5, 1.0]))
    with Pool(procs) as P:
        res = P.map(one, [(size, xml_dir, kneeT) + g for g in grid])
    ok = [e for e in res if not e["fell"]]
    best = max(ok, key=lambda e: e["knee_flex_deg"]) if ok else None
    flat = [e for e in ok if e["heel_deg"] == 0.0]
    best_flat = max(flat, key=lambda e: e["knee_flex_deg"]) if flat else None
    return dict(size=size, xml_dir=xml_dir, knee_spring_nm=kneeT, flat_squat_ref_deg=FLAT_SQUAT_DEG, best=best,
                best_flat_this_controller=best_flat, n_tried=len(res), n_held=len(ok))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", default="S")
    ap.add_argument("--xml-dir", required=True)
    ap.add_argument("--knee-spring", type=float, default=None)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    o = sweep(a.size, a.xml_dir, a.knee_spring)
    json.dump(o, open(a.out, "w"), indent=1)
    print(json.dumps({k: o[k] for k in ("size", "best", "best_flat_this_controller", "n_held")}))
