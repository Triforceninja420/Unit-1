"""Static upper bound on the Basic forward reach (docs/sim/WALKING_CONTROLLER.md section 5).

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


STALL_NM = {"ankle_pitch": 4.90, "knee": 7.0, "hip_pitch": 5.72}   # STS3250 (x 2.5 geared), AK45-10 peak, MX-64 stall


def hip_lean(size, mass_case="mid", xml=None, geared=False, max_lean_deg=90.0, step_deg=2.5):
    """Hip-lean reach check (Craig 5:06 AM PT): the same static search as bound(), the lean taken up to the hip pitch
    range (the model's soft limit) and the shoulder range (arms horizontal needs shoulder flexion 90 deg + lean), with
    the balance caps that a real stand adds: the CoM over the support (front edge of the foot / toe boxes) AND the
    static ankle torque within stall (both ankles share m g (x_com - x_ankle); x 2.5 with the geared stage), and the
    static hip pitch and knee torques (harness gravity feed-forward, weight split evenly) within stall.
    Returns the best reach with the pelvis tilt <= 45 deg (the harness fall test used by the reach test) and without
    that cap, each with the constraint that binds."""
    r = Robot(size, mass_case, xml=xml) if xml else Robot(size, mass_case)
    r.reset_stand()
    pel0, R0, feet0, com0 = r.stand_kinematics()
    m = r.m
    mg = float(m.body_subtreemass[1]) * 9.81
    front = max(float(r.d.geom_xpos[g][0] + (np.abs(r.d.geom_xmat[g].reshape(3, 3)) @ m.geom_size[g])[0]) for g in r.foot_col)
    ankle_x = float(feet0["L"][0][0])
    ank = STALL_NM["ankle_pitch"] * (2.5 if geared else 1.0)
    cap_ankle = ankle_x + 2.0 * ank / mg
    cap = min(front, cap_ankle)
    cap_name = "CoM at the foot front edge" if front <= cap_ankle else "ankle stall torque (CoM ahead of the ankle)"
    hand = r.body("R_hand")
    tg = [(f"{s}_foot", r.leg_joints(s), feet0[s][0].copy(), feet0[s][1].copy(), np.zeros(3)) for s in "LR"]
    ih, isp = r.idx["L_hip_pitch"], r.idx["L_shoulder_pitch"]

    def pose(px, pz, lean):
        q = r.q_stand.copy()
        for s in "LR":
            q[r.idx[f"{s}_shoulder_pitch"]] = max(-(math.pi / 2 + lean), r.lo[isp])
        P = np.array([px, pel0[1], pz])
        R = R0 @ roty(lean)
        q = r.ik(P, R, q, tg, iters=60)
        r._set_kin(P, R, q)
        ok = all(np.linalg.norm(r.k.xpos[r.body(f"{s}_foot")] - feet0[s][0]) < 1e-3 for s in "LR")
        return q, ok, r.k.subtree_com[1].copy(), r.k.xpos[hand].copy()

    _, _, _, h0 = pose(pel0[0], pel0[2], 0.0)
    leg = 2.0 * r.meta["link_mm"] / 1000.0
    hip_lim = -math.degrees(r.lo[ih])
    out = {"tilt_le_45": dict(reach_m=0.0), "no_tilt_cap": dict(reach_m=0.0)}
    rejected = {}
    for lean_deg in np.arange(0.0, max_lean_deg + 1e-9, step_deg):
        lean = math.radians(lean_deg)
        if math.pi / 2 + lean > -r.lo[isp] + 1e-9:
            rejected[float(lean_deg)] = "shoulder range (arms no longer horizontal)"
            break
        best_l, why = None, "IK (hip pitch range or leg reach)"
        for dz in np.linspace(0.0, -0.45 * leg, 10):
            pz = pel0[2] + 0.02 * leg + dz
            lo, hi = pel0[0] - 0.8 * leg, pel0[0] + 0.5 * leg
            for _ in range(25):
                mid = 0.5 * (lo + hi)
                _, ok, c, h = pose(mid, pz, lean)
                if c[0] > cap:
                    hi = mid
                else:
                    lo = mid
            q, ok, c, h = pose(lo, pz, lean)
            if not ok or c[0] > cap + 1e-4:
                continue
            ff = r.gravity_ff({"L": 0.5, "R": 0.5}, data=r.k)
            over = [j for j in ("hip_pitch", "knee") if abs(ff[r.idx["L_" + j]]) > STALL_NM[j]]
            if over:
                why = f"static {over[0].replace('_', ' ')} torque over stall"
                continue
            reach = float(h[0] - h0[0])
            if best_l is None or reach > best_l["reach_m"]:
                best_l = dict(reach_m=reach, lean_deg=float(lean_deg), hip_flex_deg=float(-math.degrees(q[ih])),
                              hip_limit_deg=hip_lim, pelvis_dz_m=float(pz - pel0[2]), pelvis_dx_m=float(lo - pel0[0]),
                              com_ahead_of_ankle_m=float(c[0] - ankle_x),
                              static_nm={j: float(abs(ff[r.idx["L_" + j]])) for j in ("hip_pitch", "knee", "ankle_pitch")})
        if best_l is None:
            rejected[float(lean_deg)] = why
            continue
        for k, lim in (("tilt_le_45", 45.0), ("no_tilt_cap", 1e9)):
            if lean_deg <= lim and best_l["reach_m"] > out[k]["reach_m"]:
                out[k] = best_l
    H = r.meta["H_mm"]
    bar = 0.424 * H / 1740.0
    for k in out:
        out[k].update(bar_m=bar, passes_bar=out[k]["reach_m"] >= bar)
    out.update(size=size, geared=geared, balance_cap=cap_name, cap_ahead_of_ankle_m=cap - ankle_x,
               front_edge_ahead_of_ankle_m=front - ankle_x, ankle_stall_cap_ahead_of_ankle_m=cap_ankle - ankle_x,
               leans_rejected=rejected)
    return out


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    sizes = args or ["S", "HD-S", "M", "HD-M", "L", "HD"]
    out = {}
    for s in ([] if "--hip-lean" in sys.argv else sizes):
        out[s] = dict(tilt_limit_45=bound(s), no_tilt_limit=bound(s, max_lean_deg=80.0))
        print(s, json.dumps(out[s]), flush=True)
    if "--hip-lean" in sys.argv:
        # per-size ankle from walking_controller_results.json (HD: geared stage); model folders via --xml-dir=<dir>
        # and --xml-dir-geared=<dir> (unit1_<size>.xml inside)
        kw = dict(a.split("=", 1) for a in sys.argv[1:] if a.startswith(("--xml", "--out=")))
        pick = json.load(open(os.path.join(HERE, "results", "walking_controller_results.json")))["pick"]
        hl = {}
        for s in sizes:
            g = pick[s]["ankle"] == "geared"
            d = kw.get("--xml-dir-geared" if g else "--xml-dir")
            hl[s] = hip_lean(s, xml=os.path.join(d, f"unit1_{s}.xml") if d else None, geared=g)
            print(s, json.dumps(hl[s]), flush=True)
        json.dump(hl, open(kw.get("--out", os.path.join(HERE, "results", "hip_lean_reach.json")), "w"), indent=1)
        sys.exit(0)
    if "--write" in sys.argv:
        json.dump(out, open(os.path.join(HERE, "results", "reach_bound.json"), "w"), indent=1)
