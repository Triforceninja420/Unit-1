"""Margins of the DCM walking controller (docs/sim/WALKING_CONTROLLER.md, tightening pass): per run, the peak delivered
torque as a fraction of the limit, the ZMP (measured CoP) margin inside the support polygon, and the standing
fall-recovery margin (largest pelvis velocity kick survived without a step). Sim ESTIMATES.

    python3 walk_margins.py --sizes HD-M,L,HD --xml-mid <dir> --xml-high <dir> [--xml-geared-mid <dir> ...]
                            [--params dcm_walk_params.json] --out margins.json
"""
import argparse
import json
import os

import numpy as np

import dcm_basic as B
import dcm_walk as DW

HERE = os.path.dirname(os.path.abspath(__file__))
# limits: ankle pitch stall (STS3250, x 2.5 with the geared stage), knee AK45-10 peak, hip pitch MX-64 stall,
# hip roll XM540 stall (sim/mujoco/servos.py ratings)
LIMITS_NM = {"ankle_pitch": 4.90, "knee": 7.0, "hip_pitch": 5.72, "hip_roll": 10.27}


def hull_margin(P, q):
    """Signed distance (m) from q to the edge of the convex hull of points P (positive inside)."""
    P = P[np.lexsort((P[:, 1], P[:, 0]))]

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in P[::-1]:
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    H = lo[:-1] + up[:-1]
    dm = np.inf
    for i in range(len(H)):
        a, b = H[i], H[(i + 1) % len(H)]
        e = b - a
        n = np.array([-e[1], e[0]]) / max(np.linalg.norm(e), 1e-9)
        dm = min(dm, float(np.dot(q - a, n)))
    return dm


def run(size, p, move, xml_dir, mass="mid", geared=False):
    """Walk (10 steps) or 90 deg turn with the settings p; returns holds, speed / duration, peaks and ZMP margin."""
    import mujoco
    g = p[move]
    c = B.ctrl_for(p, move)
    r = B.make(size, mass, xml_dir, c.get("kv"))
    W = DW.Walker(r, c, seed=B.SEED)
    W.settle()
    st = (B.straight_steps(r, 10, g["L"], g["t_ss"], g["t_ds"]) if move == "walk"
          else B.turn_steps(r, g["n"], 90.0, g["t_ss"], g["t_ds"]))
    m, d = r.m, r.d
    mg = float(m.body_subtreemass[1]) * 9.81
    feet = set(r.foot_col)
    marg, f6 = [], np.zeros(6)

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
    log, fell = W.run(st, t_start=c.get("tstart", 0.6), on_tick=tick)
    w = B.walk_metrics(W, log, fell, c.get("tstart", 0.6))
    tau = np.abs(np.asarray(log["tau"]))
    peak = {}
    for j, lim in LIMITS_NM.items():
        ii = [r.idx[f"{s}_{j}"] for s in "LR"]
        peak[j] = float(tau[:, ii].max() / (lim * (2.5 if (geared and j == "ankle_pitch") else 1.0)))
    yaw = np.degrees(np.unwrap(np.asarray(log["yaw"])))
    return dict(fell=w["fell"], speed=0.0 if w["fell"] else w["mean_speed_m_s"], yaw=float(yaw[-1] - yaw[0]),
                dur=float(g.get("n", 0) * (g["t_ss"] + g["t_ds"])), t_ss=g["t_ss"], t_ds=g["t_ds"], peak_frac=peak,
                zmp_margin_p5_mm=1000.0 * float(np.percentile(marg, 5)) if marg else None,
                zmp_margin_min_mm=1000.0 * float(np.min(marg)) if marg else None)


def push_survived(size, p, xml_dir, mass, dv):
    c = B.ctrl_for(p, "stand")
    r = B.make(size, mass, xml_dir, c.get("kv"))
    W = DW.Walker(r, c, seed=B.SEED)
    W.settle()
    done = [False]

    def tick(t):
        if not done[0] and t >= 0.5:
            r.d.qvel[0] += dv
            done[0] = True
    log, fell = W.run([], t_start=0.0, t_end=3.0, on_tick=tick)
    return not (bool(fell) or B.lost_support(r, log))


def push_margin(size, p, xml_dir, mass, sign, hi=0.6, iters=7):
    """Largest pelvis velocity kick (m/s, bisection to hi / 2^iters) survived standing, no step."""
    lo = 0.0
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        if push_survived(size, p, xml_dir, mass, sign * mid):
            lo = mid
        else:
            hi = mid
    return lo


def margins(size, p, xml_dir, mass, geared=False):
    return dict(walk=run(size, p, "walk", xml_dir, mass, geared), turn=run(size, p, "turn", xml_dir, mass, geared),
                push_fwd=push_margin(size, p, xml_dir, mass, 1), push_back=push_margin(size, p, xml_dir, mass, -1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sizes", default="HD-M,L,HD")
    ap.add_argument("--params", default=os.path.join(HERE, "dcm_walk_params.json"))
    ap.add_argument("--results", default=os.path.join(HERE, "results", "walking_controller_results.json"), help="for the ankle pick")
    ap.add_argument("--xml-mid", required=True)
    ap.add_argument("--xml-high", required=True)
    ap.add_argument("--xml-geared-mid", default=None)
    ap.add_argument("--xml-geared-high", default=None)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    P = json.load(open(a.params))["sizes"]
    pick = json.load(open(a.results))["pick"]
    out = {}
    for s in a.sizes.split(","):
        p, geared = P[s], pick[s]["ankle"] == "geared"
        if geared and "geared" in p:
            p = dict(p, **p["geared"])
        out[s] = {}
        for mass, xm, xg in (("mid", a.xml_mid, a.xml_geared_mid), ("high", a.xml_high, a.xml_geared_high)):
            out[s][mass] = margins(s, p, xg if geared else xm, mass, geared)
            print(s, mass, "done", flush=True)
    json.dump(out, open(a.out, "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
