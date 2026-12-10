"""XH540-W150-T knee + spring assist: standing at the config.h stance vs the option-I trimmed stance
(docs/mechanical/GAIT_GAP_PROPOSAL.md s9.4-9.5), mid and high mass cases, every size. Models go to a temp dir.
Writes knee_stance_study.json (knee / ankle pitch % of stall, RMS/continuous, pass)."""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
import stand_test  # noqa: E402


def main():
    out = []
    tmp = tempfile.mkdtemp(prefix="unit1_kss_", dir=os.path.join(HERE, "..", "..", "scratch") if os.path.isdir(os.path.join(HERE, "..", "..", "scratch")) else None)
    for size in ("S", "M", "L", "HD"):
        for stance in ("config", "trim"):
            for mc in ("mid", "high"):
                tag = f"_{stance}"
                subprocess.run([sys.executable, os.path.join(HERE, "build_model.py"), "--size", size, "--mass-case", mc,
                                "--stance", stance, "--out", tmp, "--tag", tag], check=True, capture_output=True)
                suffix = "" if mc == "mid" else f"_{mc}"
                xml = os.path.join(tmp, f"unit1_{size}{suffix}{tag}.xml")
                meta = json.load(open(xml.replace(".xml", ".meta.json")))
                r = stand_test.run(size, mc, 10.0, xml=xml)
                g = {x["group"]: x for x in r["groups"]}
                row = dict(size=size, stance=stance, mass_case=mc, mass_kg=r["model_mass_kg"],
                           knee_flex_deg=meta["stance"]["knee_flex_deg"], stood=r["pass"], drift_max_pct=r["drift_max_pct"],
                           knee_pct_stall=g["knee"]["max_pct_stall"], knee_rms_over_cont=g["knee"]["rms_over_cont"],
                           ankle_pct_stall=g["ankle_pitch"]["max_pct_stall"], ankle_rms_over_cont=g["ankle_pitch"]["rms_over_cont"],
                           com_ahead_of_ankle_mm=r["com_offset_from_ankle_axis_x_mm"])
                out.append(row)
                print(row, flush=True)
    json.dump(out, open(os.path.join(HERE, "results", "knee_stance_study.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
