"""Effect of the lengthened forearm on the standing arm swing and the forward reach (docs/mechanical/ARM_WRIST.md section 5).

Builds each size twice into a scratch directory (build_model.FOREARM_LONG False = the old 110 s forearm, True = bom/arm_wrist.py forearm_link()) and runs
basic_tier.forward_reach and basic_tier.arm_swing on both with the balance controller. Nothing in the repository is rewritten (no saved verdicts, no xml).

    python3 sim/mujoco/forearm_effect.py [--sizes S,HD-S,...] [--tmp /tmp/forearm_effect]     (about 20 s per run, 12 runs)
"""
import argparse
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_model as BM  # noqa: E402
import basic_tier as BT  # noqa: E402

SIZES = ["S", "HD-S", "M", "HD-M", "L", "HD"]


def run(size, long_, tmp):
    out = os.path.join(tmp, "new" if long_ else "old")
    os.makedirs(out, exist_ok=True)
    BM.FOREARM_LONG = long_
    argv = sys.argv
    sys.argv = ["build_model.py", "--size", size, "--out", out]
    try:
        BM.main()
    finally:
        sys.argv = argv
    BT.MODE = "balance"
    r = BT.Robot(size, "mid", xml=os.path.join(out, f"unit1_{size}.xml"))
    reach, swing = BT.forward_reach(r), BT.arm_swing(r)["36deg"]
    return dict(reach_mm=1000 * reach["reach_m"], lean_deg=reach["hip_flex_deg"], swing_p2p_deg=swing["p2p_deg"], swing_peak_deg_s=swing["peak_vel_deg_s"],
                fell=bool(swing["fell"]), max_tilt_deg=swing["max_tilt_deg"],
                shoulder_pitch_peak_frac_stall=swing["load"]["per_joint"]["R_shoulder_pitch"]["peak_frac_stall"], mass_kg=r.meta["total_mass_kg_input"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sizes", default=",".join(SIZES))
    ap.add_argument("--tmp", default=None)
    a = ap.parse_args()
    tmp = a.tmp or tempfile.mkdtemp(prefix="forearm_effect_")
    print("| Size | Reach old → new (mm, at lean deg) | Swing p2p old → new (deg) | Swing peak velocity old → new (deg/s) | Shoulder pitch peak, fraction of stall, old → new | Model mass (kg) |")
    print("| :--- | :--- | :--- | :--- | :--- | :--- |")
    for n in a.sizes.split(","):
        o, w = run(n, False, tmp), run(n, True, tmp)
        print(f"| {n} | {o['reach_mm']:.1f} ({o['lean_deg']:.0f}°) → {w['reach_mm']:.1f} ({w['lean_deg']:.0f}°) | {o['swing_p2p_deg']:.1f} → {w['swing_p2p_deg']:.1f} | "
              f"{o['swing_peak_deg_s']:.0f} → {w['swing_peak_deg_s']:.0f} | {o['shoulder_pitch_peak_frac_stall']:.3f} → {w['shoulder_pitch_peak_frac_stall']:.3f} | {o['mass_kg']:.3f} → {w['mass_kg']:.3f} |", flush=True)


if __name__ == "__main__":
    main()
