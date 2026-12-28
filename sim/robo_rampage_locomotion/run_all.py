"""T-800 gait showcase: approved mocap transition arc driven through MuJoCo physics.

  python sim/robo_rampage_locomotion/run_all.py
  python sim/robo_rampage_locomotion/run_all.py --headless

One continuous sequence from the approved showcase renderer:
idle -> walk 3 MPH -> power walk 6 MPH -> jog 12 MPH -> sprint 18 MPH -> slow back down to idle.

Physics: MuJoCo integrates gravity and foot-ground contact. The joints are PD
actuators tracking the mocap pose. Pelvis facing and forward travel are assisted
toward the mocap, and a compliant vertical spring toward the mocap pelvis height
keeps the jog and sprint from launching. After the sim, the pose is lifted only
when the visual sole is below the floor, because the collision foot sits above
the visual sole.
"""
from __future__ import annotations

import argparse
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from run_sprint import MPH_PER_MPS, Playback  # noqa: E402
from showcase import FPS, LABEL, ShowcaseRig, build_transition, lock_feet, load_showcase_npz  # noqa: E402
from physics_track import track  # noqa: E402


TARGET = {"walk": 3, "power_walk": 6, "jog": 12, "sprint": 18}


def gait_text(state, speed):
    if state == "idle":
        return "IDLE"
    note = "mocap walk" if state == "walk" else "assisted MuJoCo physics tracking mocap"
    return (f"{LABEL.get(state, state.upper())}   {speed * MPH_PER_MPS:4.1f} MPH   (aiming for {TARGET[state]} MPH)\n"
            f"speed measured from the planted foot; {note}")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--headless", action="store_true", help="print results without opening the viewer")
    p.add_argument("--seconds", type=float, default=6.0, help="unused; kept for compatibility")
    p.add_argument("--jumps", action="store_true", help="play the jump showcase instead of the running showcase")
    args = p.parse_args(argv)

    rig = ShowcaseRig()
    z = load_showcase_npz(os.path.join(HERE, "assets", "showcase_physics.npz"))
    P, V, S = z["P"], z["v"], [str(x) for x in z["states"]]
    print("T-800 gait showcase", flush=True)
    for st in ("walk", "power_walk", "jog", "sprint"):
        idx = [i for i in range(len(P)) if S[i] == st]
        print(f"  {LABEL[st]:10s} {float(np.median(V[idx])) * MPH_PER_MPS:5.2f} MPH", flush=True)
    J = load_showcase_npz(os.path.join(HERE, "assets", "showcase_jumps.npz"))
    FT = 0.3048
    for key, name in (("stand", "MAX STANDING HIGH JUMP"), ("run", "MAX SPRINT JUMP")):
        print(f"  {name:13s} height {J[key + '_H'].max() / FT:5.2f} ft  distance {J[key + '_D'].max() / FT:5.2f} ft", flush=True)
    if not args.headless:
        pb = Playback()
        if not args.jumps:
            labels = [gait_text(S[i], float(V[i])) for i in range(len(P))]
            pb.begin(rig.model, "showcase", 1.0, 1.0 / FPS, follow=True, labels=labels)
            pb.clips[-1]["frames"].extend(q.copy() for q in P)
        for key, name in ((("stand", "MAX STANDING HIGH JUMP"), ("run", "MAX SPRINT JUMP")) if args.jumps else ()):
            Q, H, D = J[key + "_P"], J[key + "_H"], J[key + "_D"]
            a, b = (int(v) for v in J[key + "_air"])
            hmax, dmax = float(H.max()), float(D.max())
            lead = f"launched at {float(J['run_speed'][0]) * MPH_PER_MPS:.1f} MPH" if key == "run" else "from a standstill"
            jl = []
            sp = np.r_[np.diff(Q[:, 0]), np.diff(Q[-2:, 0])] * FPS * MPH_PER_MPS
            for i in range(len(Q)):
                peak = float(H[:i + 1].max()) if i <= b else hmax
                head = f"{name}   {lead}" if key == "stand" else f"{name}   {sp[i]:4.1f} MPH" + ("   back into the sprint" if i > b else "")
                jl.append(f"{head}\nheight {peak / FT:4.1f} ft   distance {float(D[i]) / FT:4.1f} ft\n"
                          f"best: {hmax / FT:.1f} ft high, {dmax / FT:.1f} ft long   (MuJoCo leg push-off and gravity)")
            pb.begin(rig.model, name, 1.0, 1.0 / FPS, follow=True, labels=jl)
            pb.clips[-1]["frames"].extend(q.copy() for q in Q)
            pb.clips[-1]["jump"] = {"height": hmax, "dist": dmax, "x0": float(Q[a, 0])}
        pb.play()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
