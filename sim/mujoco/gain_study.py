"""Standing gain study: servo-only standing hold (stand_test.run) vs the global stiffness setting kp = stall / kp_rad,
for each knee servo, and the knee-ankle interaction (knee kp scaled with the ankle near its threshold).
Rebuilds unit1_<size>.xml in place for each setting and restores the default model at the end."""
import json
import subprocess
import sys
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
import stand_test  # noqa: E402

STS3250_STALL = 4.903325


def build(size, knee, kp_rad):
    extra = ["--no-knee-assist"] if knee == "XM540-W270-T" else []      # pre-swap baseline had no modelled assist
    subprocess.run([PY, os.path.join(HERE, "build_model.py"), "--size", size, "--knee-servo", knee, "--kp-rad", str(kp_rad)] + extra,
                   check=True, capture_output=True)


def main(sizes=("M",)):
    out = []
    for size in sizes:
        for knee in ("XM540-W270-T", "XH540-W150-T"):
            for kp_rad in (0.05, 0.075, 0.10, 0.125, 0.15, 0.20, 0.25):
                build(size, knee, kp_rad)
                r = stand_test.run(size, "mid", 10.0)
                row = dict(size=size, knee=knee, kp_rad=kp_rad, ankle_kp_nm_rad=STS3250_STALL / kp_rad, stood=r["pass"],
                           drift_max_pct=r["drift_max_pct"], tilt_end_deg=r["upright_tilt_deg_end"],
                           knee_pct_stall=[g["max_pct_stall"] for g in r["groups"] if g["group"] == "knee"][0],
                           ankle_pct_stall=[g["max_pct_stall"] for g in r["groups"] if g["group"] == "ankle_pitch"][0])
                out.append(row)
                print(row, flush=True)
            # knee-ankle interaction at the ankle threshold region
            stood = [x["kp_rad"] for x in out if x.get("knee") == knee and x.get("size") == size and x.get("stood") and "knee_kp_scale" not in x]
            kp_edge = max(stood) if stood else 0.05
            build(size, knee, kp_edge)
            for ks in (0.5, 1.0, 2.0):
                r = stand_test.run(size, "mid", 10.0, kp_scale={"knee": ks})
                row = dict(size=size, knee=knee, kp_rad=kp_edge, knee_kp_scale=ks, stood=r["pass"], drift_max_pct=r["drift_max_pct"],
                           tilt_end_deg=r["upright_tilt_deg_end"])
                out.append(row)
                print(row, flush=True)
    for size in sizes:
        subprocess.run([PY, os.path.join(HERE, "build_model.py"), "--size", size], check=True, capture_output=True)
    json.dump(out, open(os.path.join(HERE, "results", "gain_study.json"), "w"), indent=1)


if __name__ == "__main__":
    main(tuple(sys.argv[1:]) or ("M",))
