"""Elbow upgrade study, all six sizes (Craig 2026-12-10 5:42 AM PT, audit pick 4: "Upgrade" the elbow to a stronger actuator class).
Picks the class from the actuators already in the repo's component data (sim/mujoco/servos.py, manufacturer datasheets) so the
elbow holds its own forearm continuously with margin, and reports the human-torque fraction, the payload, the shoulder knock-on,
and the mass and centre-of-mass change. The arm statics (own-forearm torque, lever, shoulder) are the whole-body audit's MuJoCo
statics (sim/audit/upper_body_results.json, docs/sim/BODY_AUDIT.md Part 1). ESTIMATES; Dynamixel continuous = 20 % of stall (ESTIMATE).

Run:  python3 bom/elbow_upgrade_study.py [--write | --check]   (docs/mechanical/ELBOW_UPGRADE_STUDY.md, sim/audit/elbow_upgrade_results.json)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(ROOT, "sim"), os.path.join(ROOT, "sim", "mujoco")]
import mass_gaps as G  # noqa: E402
from servos import SERVOS  # noqa: E402

DOC = os.path.join(ROOT, "docs", "mechanical", "ELBOW_UPGRADE_STUDY.md")
OUT = os.path.join(ROOT, "sim", "audit", "elbow_upgrade_results.json")
UB = os.path.join(ROOT, "sim", "audit", "upper_body_results.json")
SIZES = ("S", "HD-S", "M", "HD-M", "L", "HD")
GRAV = 9.81
MARGIN = 1.5            # Jade's call for Craig's review: continuous rating >= 1.5 x the own-forearm hold (forearm horizontal)
ANKLE_H_MM = {"S": 17.97, "HD-S": 19.49, "M": 20.48, "HD-M": 22.0, "L": 23.52, "HD": 23.52}   # sim/mujoco/unit1_<size>.meta.json ankle_height_mm
CANDIDATES = (          # (key, rail, fit note)
    ("STS3215", "6 V", "current part (Craig-approved t327u, docs/overview/SYSTEMS_SPEC.md section 10)"),
    ("STS3250", "12 V", "same case as the STS3215 (45.22 x 24.72 x 35 vs 45.2 x 24.7 x 35 mm): the drawn elbow pocket fits; double shaft"),
    ("XM430-W350-T", "12 V", "different case (28.5 x 46.5 x 34 mm): upper-arm pocket redrawn"),
    ("MX-64AT", "12 V", "different case (40.2 x 61.1 x 41 mm): upper-arm pocket redrawn"),
    ("XM540-W270-T", "12 V", "different case (33.5 x 58.5 x 44 mm): upper-arm pocket redrawn"),
)
PICK = "STS3250"


def statics():
    d = json.load(open(UB))["sizes"]
    return {n: dict(st=d[n]["statics"], bars=d[n]["bars"]) for n in SIZES}


def row(n, key, S):
    st, bars = S[n]["st"], S[n]["bars"]
    sv, base = SERVOS[key], SERVOS["STS3215"]
    hold = st["elbow"]["self_nm"]                      # own forearm + hand, forearm horizontal (servo on the upper arm: unchanged by the swap)
    lever = st["elbow"]["lever_m"]
    dm_arm = (sv["mass_g"] - base["mass_g"]) / 1000.0  # per arm, kg, at the elbow
    sh_hold = st["shoulder"]["self_nm"] + dm_arm * GRAV * st["upper_arm_m"]     # arm straight forward: the elbow servo sits at the upper-arm end
    sh_cont = SERVOS["MX-64AT"]["cont_nm"]
    # bom/mass_gaps.py already carries the picked STS3250 line (+39.0 g); the baseline here is the complete design without it
    ax, _az = G.com(n)["ankle_pelvis"]
    ex = -ax                                           # elbow (arm hanging) below the shoulder at pelvis x = 0, mm from the ankle axis
    ez = (st["shoulder_h_m"] - st["upper_arm_m"]) * 1000.0 - ANKLE_H_MM[n]
    m_pick = G.ELBOW_UPGRADE_G / 1000.0
    hi_w = G.complete_kg(n)[1]
    cxw, czw, _ = G.com(n)["complete"]
    hi = hi_w - m_pick
    cx, cz = (cxw * hi_w - m_pick * ex) / hi, (czw * hi_w - m_pick * ez) / hi
    dm = 2 * dm_arm
    M = hi + dm
    return dict(size=n, servo=key, stall_nm=sv["stall_nm"], cont_nm=sv["cont_nm"], hold_nm=hold, cont_over_hold=sv["cont_nm"] / hold,
                hold_over_cont=hold / sv["cont_nm"], meets_margin=sv["cont_nm"] >= MARGIN * hold,
                payload_stall_kg=max(0.0, (sv["stall_nm"] - hold) / (GRAV * lever)), payload_cont_kg=max(0.0, (sv["cont_nm"] - hold) / (GRAV * lever)),
                human_frac=sv["stall_nm"] / bars["elbow_bar_nm"], human_bar_nm=bars["elbow_bar_nm"],
                shoulder_hold_over_cont=sh_hold / sh_cont, shoulder_hold_over_cont_before=st["shoulder"]["self_nm"] / sh_cont,
                dm_robot_g=dm * 1000.0, mass_high_kg=M, cap_margin_kg=G.CAP_KG - M,
                com_dx_mm=(cx * hi + dm * ex) / M - cx, com_dz_mm=(cz * hi + dm * ez) / M - cz)


def results():
    S = statics()
    return dict(note="ESTIMATES. Arm statics from sim/audit/upper_body_results.json; mass from bom/mass_gaps.py (complete design, high).",
                margin=MARGIN, pick=PICK, candidates=[dict(key=k, rail=r, fit=f_, mass_g=SERVOS[k]["mass_g"], url=SERVOS[k]["url"],
                                                           rows=[row(n, k, S) for n in SIZES]) for k, r, f_ in CANDIDATES])


def f(x, d=2):
    return f"{x:.{d}f}"


def render(R):
    S = SIZES
    sep = "| :--- | " + " | ".join("---:" for _ in S) + " |"
    L = []
    w = L.append
    w("# ELBOW_UPGRADE_STUDY.md — a stronger elbow actuator class, all six sizes (generated by `python3 bom/elbow_upgrade_study.py --write`)")
    w("")
    w(f"Written 2026-12-10, about 6:30 AM PT (Jade), for Craig's 5:42 AM PT call on audit pick 4: \"Upgrade\". The class is picked from the actuators already in `sim/mujoco/servos.py` (manufacturer datasheets, URL on each entry); no new part is introduced. Target (Jade's call for Craig's review): the continuous rating holds the elbow's own forearm and hand, forearm horizontal, with at least **{MARGIN:.1f} ×** margin; then as much of the human-scaled elbow torque as the class gives. Arm statics: the audit's MuJoCo statics (`sim/audit/upper_body_results.json`). **ESTIMATES.**")
    w("")
    w("## 1. Candidates")
    w("")
    w("| Servo | Stall N·m | Continuous N·m | Mass g | Rail | Fit in the drawn elbow |")
    w("| :--- | ---: | ---: | ---: | :--- | :--- |")
    for c in R["candidates"]:
        sv = SERVOS[c["key"]]
        w(f"| {c['key']} | {f(sv['stall_nm'])} | {f(sv['cont_nm'])} | {sv['mass_g']:.1f} | {c['rail']} | {c['fit']} |")
    w("")
    w("## 2. Per size")
    w("")
    for title, key, fmt in (("Own-forearm hold ÷ continuous rating (forearm horizontal; under 1 holds, target ≤ %.2f)" % (1 / MARGIN), "hold_over_cont", 2),
                            ("Elbow stall ÷ human-scaled elbow torque", "human_frac", 2),
                            ("Payload at the grip, continuous, kg", "payload_cont_kg", 2),
                            ("Payload at the grip, stall, kg", "payload_stall_kg", 2),
                            ("Shoulder (MX-64AT) own-arm hold, arm forward ÷ continuous, with this elbow", "shoulder_hold_over_cont", 2),
                            ("Mass added per robot, g", "dm_robot_g", 1)):
        w(f"**{title}**")
        w("")
        w("| Servo | " + " | ".join(S) + " |")
        w(sep)
        for c in R["candidates"]:
            w(f"| {c['key']} | " + " | ".join(f(r[key], fmt) for r in c["rows"]) + " |")
        w("")
    pk = next(c for c in R["candidates"] if c["key"] == R["pick"])
    rows = pk["rows"]
    w("## 3. Result: STS3250 class")
    w("")
    w("| Quantity | " + " | ".join(S) + " |")
    w(sep)
    w("| Own-forearm hold, N·m | " + " | ".join(f(r["hold_nm"], 3) for r in rows) + " |")
    w("| STS3215 continuous margin (0.392 N·m ÷ hold), before | " + " | ".join(f(1 / next(c for c in R["candidates"] if c["key"] == "STS3215")["rows"][i]["hold_over_cont"]) for i, r in enumerate(rows)) + " |")
    w("| STS3250 continuous margin (1.569 N·m ÷ hold), after | " + " | ".join(f(r["cont_over_hold"]) for r in rows) + " |")
    w("| Human-scaled elbow torque, N·m | " + " | ".join(f(r["human_bar_nm"]) for r in rows) + " |")
    w("| STS3250 stall ÷ human-scaled | " + " | ".join(f(r["human_frac"]) for r in rows) + " |")
    w("| Shoulder hold ÷ continuous, before → after | " + " | ".join(f"{f(r['shoulder_hold_over_cont_before'])} → {f(r['shoulder_hold_over_cont'])}" for r in rows) + " |")
    w(f"| Complete high mass, kg (margin to {G.CAP_KG:g}) | " + " | ".join(f"{f(r['mass_high_kg'])} ({f(r['cap_margin_kg'])})" for r in rows) + " |")
    w("| CoM shift from the ankle axis, x / z mm | " + " | ".join(f"{r['com_dx_mm']:+.2f} / {r['com_dz_mm']:+.2f}" for r in rows) + " |")
    w("")
    w("**The STS3250 is the clear pick.** It is the only candidate that fits the drawn elbow pocket (the same Feetech case as the STS3215), it holds the forearm continuously with 1.69–4.03 × margin at every size (the STS3215 held it at 0.42–1.01 ×), and its stall reaches **1.13–1.93 × the human-scaled elbow torque** (was 0.37–0.64). It costs **+39.0 g per robot** (+19.5 g per elbow) and moves the CoM by a fraction of a millimetre. The XM430-W350-T is weaker and heavier; the MX-64AT and XM540 are stronger at stall but 80–110 g heavier per elbow and need a new upper-arm pocket. The shoulder's own-arm hold rises by about 0.02 N·m (+0.02 of its continuous rating at every size); the shoulder is a separate audit issue (pick 2, hold until bench-tested).")
    w("")
    w("**Applied (Jade's call for Craig's review, logged in `docs/DECISIONS.md`):** the +39.0 g is a line of the mass-gap layer (`bom/mass_gaps.py`, `docs/parts/MASS_GAPS.md`), the layer that carries decided items not yet in `final()`, so running sims keep their mass. **Not changed here, follow-ups for their owners:** the rail (the STS3250 is a 12 V part on a 6 V arm branch: the elbows move to a 12 V STS line, +2 × 4.2 A stall on the 12 V branch and −2 × 2.5 A on the 6 V arm branch, `docs/overview/SYSTEMS_SPEC.md` sections 10 and 11), the firmware servo map (`firmware/include/servo_map.h` IDs 57 and 64: `MODEL_STS3215` on `LINE_STS_B`), the sim model's elbow servo key (`sim/mujoco/build_model.py`, at the next model rebuild by the sim owner), and the BOM row (`bom/build_bom.py`).")
    w("")
    w("## 4. For the fabricator (not Craig's items)")
    w("")
    w("- The specific STS3250-class elbow part and vendor (the BOM row today is the STS3215 C001), and the 12 V harness run to the elbows. The horn spline and idler side must be checked on a sample against the elbow pocket.")
    w("")
    w("## 5. Reproduce")
    w("")
    w("```")
    w("python3 sim/audit/upper_body.py          # the arm statics (needs MuJoCo)")
    w("python3 bom/elbow_upgrade_study.py --write")
    w("```")
    return "\n".join(L) + "\n"


def main():
    R = results()
    txt = render(R)
    if "--check" in sys.argv:
        sys.exit(0 if os.path.exists(DOC) and open(DOC, encoding="utf-8").read() == txt else 1)
    if "--write" in sys.argv:
        open(DOC, "w", encoding="utf-8").write(txt)
        json.dump(R, open(OUT, "w"), indent=1)
    print(txt)


if __name__ == "__main__":
    main()
