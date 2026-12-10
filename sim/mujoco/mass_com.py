"""Whole-robot mass and centre of mass at the standing stance, before and after the sim-mass fix (sim/sim_mass.py).

    python sim/mujoco/mass_com.py [--case high] [--out sim/mujoco/results/mass_com.json]

For each size builds the model twice (build_model.AK45_MASS False = the previous bom/mass_budget.py final() only, True = final() + the
AK45-10 knee block with the pod and knee blocks placed), stands it at the config.h stance and reports the total mass and the CoM
relative to the mean ankle axis (x forward, z up, mm). Needs mujoco (not installed in CI; the JSON is the record).
All values are sim ESTIMATES."""
import argparse
import json
import os
import sys
import subprocess
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import harness as H  # noqa: E402


def one(size, case, ak45):
    with tempfile.TemporaryDirectory() as td:
        cmd = [sys.executable, os.path.join(HERE, "build_model.py"), "--size", size, "--mass-case", case, "--out", td]
        if not ak45:
            cmd.append("--no-ak45-mass")
        subprocess.run(cmd, check=True, capture_output=True)
        r = H.Robot(size, case, xml=os.path.join(td, f"unit1_{size}{'' if case == 'mid' else '_' + case}.xml"))
        r.reset_stand()
        m, d = r.m, r.d
        com = r.com()
        ank = np.mean([d.xpos[r.body(f"{s}_ankle")] for s in ("L", "R")], axis=0)
        pel = d.xpos[r.body("pelvis")]
        bm = r.meta["body_mass_kg"]
        return dict(mass_kg=float(m.body_subtreemass[1]), com_x_from_ankle_mm=float((com[0] - ank[0]) * 1000), com_z_from_ankle_mm=float((com[2] - ank[2]) * 1000),
                    com_x_from_pelvis_mm=float((com[0] - pel[0]) * 1000), com_z_from_pelvis_mm=float((com[2] - pel[2]) * 1000),
                    pelvis_kg=bm["pelvis"], thigh_kg=bm["L_thigh"], shank_kg=bm["L_shank"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", default="high")
    ap.add_argument("--out", default=os.path.join(HERE, "results", "mass_com.json"))
    a = ap.parse_args()
    out = {}
    for n in ("S", "HD-S", "M", "HD-M", "L", "HD"):
        old, new = one(n, a.case, False), one(n, a.case, True)
        out[n] = dict(before=old, after=new, d_mass_kg=new["mass_kg"] - old["mass_kg"], d_com_x_mm=new["com_x_from_ankle_mm"] - old["com_x_from_ankle_mm"],
                      d_com_z_mm=new["com_z_from_ankle_mm"] - old["com_z_from_ankle_mm"])
        print(n, f"mass {old['mass_kg']:.3f} -> {new['mass_kg']:.3f} kg; CoM from ankle x {old['com_x_from_ankle_mm']:.1f} -> {new['com_x_from_ankle_mm']:.1f} mm, "
              f"z {old['com_z_from_ankle_mm']:.1f} -> {new['com_z_from_ankle_mm']:.1f} mm")
    json.dump(dict(case=a.case, sizes=out), open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
