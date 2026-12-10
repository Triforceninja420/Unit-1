"""Static upper bound on the Basic forward reach (docs/WALKING_CONTROLLER.md section 5).

Kinematic search on the model (no dynamics, no controller): both feet flat where they stand, the pelvis pitched
forward by the lean (the trunk is rigid on the pelvis), both arms horizontal (shoulder flexion 90 deg + lean, the
best a hand can do for forward travel), the pelvis height and fore-aft position free. A pose counts when
  * every joint is inside its range (ankle dorsiflexion stop 20 deg, knee 0-135 deg, hip pitch as built) and the IK
    closes on both feet (< 1 mm, < 1 deg);
  * the pelvis tilt is under 45 deg (harness.Robot.fallen's tilt limit, the same fall test basic_tier.py uses);
  * the whole-body CoM is over the support: behind the front edge of the most forward foot / toe collision box
    (GENEROUS: the real CoP limit is lower, and the ankle torque needed to put the CoP there is not checked).
Reach = forward travel of the right hand from the standing, arms-raised pose (the reach test's start).
Prints and returns the best reach per size; the bar is 0.424 x H / 1740 m (basic_report.py).
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from harness import Robot  # noqa: E402


def roty(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def bound(size, mass_case="mid", xml=None, max_lean_deg=45.0):
    r = Robot(size, mass_case, xml=xml) if xml else Robot(size, mass_case)
    r.reset_stand()
    pel0, R0, feet0, com0 = r.stand_kinematics()
    m = r.m
    front = max(float(r.d.geom_xpos[g][0] + (np.abs(r.d.geom_xmat[g].reshape(3, 3)) @ m.geom_size[g])[0]) for g in r.foot_col)
    hand = r.body("R_hand")
    tg = [(f"{s}_foot", r.leg_joints(s), feet0[s][0].copy(), feet0[s][1].copy(), np.zeros(3)) for s in "LR"]

    def pose(px, pz, lean):
        q = r.q_stand.copy()
        for s in "LR":
            q[r.idx[f"{s}_shoulder_pitch"]] = -(math.pi / 2 + lean)
        P = np.array([px, pel0[1], pz])
        R = R0 @ roty(lean)
        q = r.ik(P, R, q, tg, iters=60)
        r._set_kin(P, R, q)
        ok = all(np.linalg.norm(r.k.xpos[r.body(f"{s}_foot")] - feet0[s][0]) < 1e-3 for s in "LR")
        return q, ok, r.k.subtree_com[1].copy(), r.k.xpos[hand].copy()

    _, ok0, c0, h0 = pose(pel0[0], pel0[2], 0.0)
    best = dict(reach_m=0.0)
    leg = 2.0 * r.meta["link_mm"] / 1000.0
    for lean_deg in np.arange(0.0, max_lean_deg, 2.5):
        lean = math.radians(lean_deg)
        for dz in np.linspace(0.0, -0.45 * leg, 10):
            pz = pel0[2] + 0.02 * leg + dz
            # pelvis x: the CoM on the support front edge (bisection on the monotone CoM x(px))
            lo, hi = pel0[0] - 0.8 * leg, pel0[0] + 0.5 * leg
            for _ in range(25):
                mid = 0.5 * (lo + hi)
                _, ok, c, h = pose(mid, pz, lean)
                if c[0] > front:
                    hi = mid
                else:
                    lo = mid
            q, ok, c, h = pose(lo, pz, lean)
            if not ok or c[0] > front + 1e-4:
                continue
            reach = float(h[0] - h0[0])
            if reach > best["reach_m"]:
                best = dict(reach_m=reach, lean_deg=float(lean_deg), pelvis_dz_m=float(pz - pel0[2]),
                            pelvis_dx_m=float(lo - pel0[0]), com_x_over_front_edge_m=float(c[0] - front),
                            knee_deg=float(math.degrees(q[r.idx["L_knee"]])),
                            ankle_deg=float(math.degrees(q[r.idx["L_ankle_pitch"]])))
    H = r.meta["H_mm"]
    best.update(size=size, H_mm=H, max_lean_deg=max_lean_deg, bar_m=0.424 * H / 1740.0, support_front_edge_ahead_of_ankle_m=float(front - feet0["L"][0][0]))
    best["passes_bar"] = best["reach_m"] >= best["bar_m"]
    return best


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    sizes = args or ["S", "HD-S", "M", "HD-M", "L", "HD"]
    out = {}
    for s in sizes:
        out[s] = dict(tilt_limit_45=bound(s), no_tilt_limit=bound(s, max_lean_deg=80.0))
        print(s, json.dumps(out[s]), flush=True)
    if "--write" in sys.argv:
        json.dump(out, open(os.path.join(HERE, "reach_bound.json"), "w"), indent=1)
