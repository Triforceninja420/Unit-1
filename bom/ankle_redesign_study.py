"""Ankle redesign study, all six sizes (Craig 2026-12-10 5:42 AM PT, audit pick 1: "Open the design" - more ankle pitch torque
and dorsiflexion past 20 deg). STUDY ONLY: no stop, actuator, CAD or mass-model value is changed by this file. The stock STS3250
ankle and the 20 deg dorsiflexion stop stay the approved spec until Craig picks (docs/mechanical/ANKLE_REDESIGN_STUDY.md section 6).

Run:  python3 bom/ankle_redesign_study.py           print the tables
      python3 bom/ankle_redesign_study.py --write   write docs/mechanical/ANKLE_REDESIGN_STUDY.md and sim/audit/ankle_redesign_results.json
      python3 bom/ankle_redesign_study.py --check   exit 1 if the doc is stale

Every actuator figure comes from sim/mujoco/servos.py (manufacturer datasheets, URL on each entry) or docs/mechanical/ANKLE_STAGE.md (the
2.5:1 stage); the dorsiflexion geometry from bom/ankle_dorsi_stage.py and docs/mechanical/ANKLE_JOINT.md section 13 (CAD bisection); the
mass and centre of mass from bom/mass_gaps.py (complete design, high mass). Anything without a source is TBD. ESTIMATES throughout.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(ROOT, "sim"), os.path.join(ROOT, "sim", "mujoco")]
import mass_gaps as G  # noqa: E402
import sim_mass as SM  # noqa: E402
import ankle_joint as AJ  # noqa: E402
from servos import SERVOS  # noqa: E402

DOC = os.path.join(ROOT, "docs", "mechanical", "ANKLE_REDESIGN_STUDY.md")
OUT = os.path.join(ROOT, "sim", "audit", "ankle_redesign_results.json")
SIZES = ("S", "HD-S", "M", "HD-M", "L", "HD")
H_MM = {"S": 449, "HD-S": 483, "M": 516, "HD-M": 550, "L": 584, "HD": 584}
GRAV = 9.81
CAP_KG = G.CAP_KG

# MTP (toe) axis ahead of the ankle pitch axis, mm, and the sim (mid-mass) total, kg. Measured in the MuJoCo models built from
# main (sim/mujoco/build_model.py --size X): xanchor(L_toe1).x - xanchor(L_ankle_pitch).x, and body_subtreemass[0].
# The walking job's S figure (docs/sim/WALKING_CONTROLLER.md, heel lift) is 12.72 kg x 9.81 x 0.0406 m = 5.07 N.m.
MTP_DX_MM = {"S": 40.6, "HD-S": 43.7, "M": 46.6, "HD-M": 49.7, "L": 52.8, "HD": 52.8}
SIM_MID_KG = {"S": 12.800, "HD-S": 14.306, "M": 13.952, "HD-M": 16.058, "L": 15.499, "HD": 16.771}

# Human references (sourced)
HUMAN_PF_WALK_NM_KG = 1.6     # peak plantarflexion moment in walking, Winter (as cited in "Dynamic Biomechanics of the Normal Foot and Ankle")
HUMAN_PF_WALK_URL = "https://www.skiersynergy.com/images/pages/Docs/documents/Dynamic%20Biomechanics%20of%20the%20Foot.pdf"
HUMAN_PF_ESSENTIAL_NM_KG = 1.9  # max ankle moment over the essential daily movements, Grimmer et al. 2020 (PMC7805781)
HUMAN_REQ_URL = "https://pmc.ncbi.nlm.nih.gov/articles/PMC7805781/"
HUMAN_DORSI_WALK_DEG = (13.9, 15.0)   # max dorsiflexion walking at 1.1 / 0.8 m/s (Frontiers Bioeng 2024, doi 10.3389/fbioe.2024.1348977, Table 2)
HUMAN_DORSI_WALK_URL = "https://www.frontiersin.org/journals/bioengineering-and-biotechnology/articles/10.3389/fbioe.2024.1348977/full"
HUMAN_DORSI_CLINICAL_DEG = (10, 20)   # clinical dorsiflexion range, Brockett & Chapman 2016 (PMC4994968); AAOS 20 (sim/audit/human_ref.py)
HUMAN_DORSI_URL = "https://pmc.ncbi.nlm.nih.gov/articles/PMC4994968/"
MARGIN = 1.20                 # Jade's call for Craig's review: stall >= 1.2 x the single-support heel-rise torque (dynamics, supply sag)

# Dorsiflexion geometry (bom/ankle_dorsi_stage.py and docs/mechanical/ANKLE_JOINT.md section 13.1; CAD bisection, ESTIMATES)
DORSI_CLEAR = {"S": 33.0, "HD-S": 32.0, "M": 31.0, "HD-M": 30.5, "L": 29.5, "HD": 29.5}      # last clear as built, deg
RIGID_OVER = 4.34                                                                             # rigid (crushed-bumper) stop above the contact stop, deg
CROSSBAR_OK = {"S": 31.1, "HD-S": 30.2, "M": 29.4, "HD-M": 28.6, "L": 27.8, "HD": 27.8}     # crossbar keeps its 1.0 mm margin up to, deg
TOE_SPRING_N_AT_20, TOE_SPRING_N_PER_DEG, TOE_SPRING_LIMIT_N = 59.81, 0.628, 72.0
PLATE_TOP_RISE_MM = {20: 0.0, 30: 3.25, 35: 4.71, 40: 6.05}                                   # P plate top rise for a 1.0 mm end wall
CROSSBAR_RISE_MM = {30: (0.0, 1.3), 35: (2.3, 4.6)}                                            # S -> L/HD, ANKLE_JOINT.md 13.1 table
SQUAT_KNEE_AT = {20: (60, 65), 30: (85, 85), 35: (95, 95)}                                    # deepest static squat, knee deg (GEARED_ANKLE_STUDY.md 6b)
SQUAT_90_NEEDS = {"S": 31.5, "HD-S": 32.0, "M": 31.5, "HD-M": 32.5, "L": 31.5, "HD": 32.0}     # GEARED_ANKLE_STUDY.md section 6

STS = SERVOS["STS3250"]
# Foot skin (Jade's call for Craig's review, 2026-12-10 6:05 AM PT, from Craig's "thick enough to be like a person"): silicone thickness
# matches human plantar soft tissue scaled by k = H / 1740: heel pad about 18 mm, forefoot and toe sole about 10 mm, top of the foot
# about 3-5 mm (4 mm used). ESTIMATES (human values not re-sourced here). Density 1.07 g/cm3 (Dragon Skin 10, docs/parts/COMPONENT_DATA.md).
SKIN_HUMAN_MM = dict(heel=18.0, forefoot=10.0, top=4.0)
SKIN_RHO = 1.07e-3            # g/mm3
HEEL_SHARE = 0.30             # rear share of the sole under the heel pad (ESTIMATE)
# sim/mujoco/unit1_<size>.meta.json: foot length and width, ankle height (ground to ankle axis), leg link (shank length), mm
FOOT_L = {"S": 68.248, "HD-S": 73.416, "M": 78.432, "HD-M": 83.6, "L": 88.768, "HD": 88.768}
FOOT_W = {"S": 48.0, "HD-S": 51.6, "M": 55.2, "HD-M": 58.8, "L": 62.4, "HD": 62.4}
ANKLE_H = {"S": 17.97, "HD-S": 19.49, "M": 20.48, "HD-M": 22.0, "L": 23.52, "HD": 23.52}
SHANK_MM = {"S": 110.0, "HD-S": 118.25, "M": 126.5, "HD-M": 134.75, "L": 143.0, "HD": 143.0}


def foot_skin(n):
    """Per-foot silicone skin: thicknesses (mm), mass (g), and swing inertia about the knee (kg.m2, point mass at the shank end)."""
    k = H_MM[n] / 1740.0
    t = {x: v * k for x, v in SKIN_HUMAN_MM.items()}
    L, W, h = FOOT_L[n], FOOT_W[n], ANKLE_H[n]
    vol = HEEL_SHARE * L * W * t["heel"] + (1 - HEEL_SHARE) * L * W * t["forefoot"] + (L * W + 2 * (L + W) * h) * t["top"]
    g = vol * SKIN_RHO
    return dict(size=n, k=k, heel_mm=t["heel"], forefoot_mm=t["forefoot"], top_mm=t["top"], mass_g=g,
                knee_inertia_kgm2=g / 1000.0 * (SHANK_MM[n] / 1000.0) ** 2)


STAGE = dict(N=2.5, eta=0.95, mass_g=187.0)    # docs/mechanical/ANKLE_STAGE.md section 2 (stage mass per servo ESTIMATE)


def _opt(key, label, stall, cont, rpm, servo_g, extra_g, fit, source):
    return dict(key=key, label=label, stall_nm=stall, cont_nm=cont, noload_deg_s=rpm * 6.0, dm_per_ankle_g=servo_g - STS["mass_g"] + extra_g,
                fit=fit, source=source)


def options():
    xm, mx, xh, ak = SERVOS["XM540-W270-T"], SERVOS["MX-64AT"], SERVOS["XH540-W150-T"], SERVOS["AK45-10"]
    N, eta = STAGE["N"], STAGE["eta"]
    return [
        _opt("stock", "A. Stock STS3250 direct (approved spec)", STS["stall_nm"], STS["cont_nm"], STS["noload_rpm"], STS["mass_g"], 0.0,
             "as drawn", "sim/mujoco/servos.py STS3250 (Feetech 12 V spec)"),
        _opt("stage", "B. 2.5:1 spur stage on the pitch STS3250 (roll stays direct)", STS["stall_nm"] * N * eta, STS["cont_nm"] * N * eta,
             STS["noload_rpm"] / N, STS["mass_g"], STAGE["mass_g"],
             "fits no size as drawn (docs/mechanical/ANKLE_JOINT.md 13.2: 99 mm envelope vs 61.2-68.4 mm foot, 1.4-4.1 mm below the sole, crossbar +2.2-2.3 mm); worst at S/HD-S/M",
             "docs/mechanical/ANKLE_STAGE.md section 2 (eta 0.95 ESTIMATE, 187 g per stage ESTIMATE)"),
        _opt("xm540", "C. XM540-W270-T class direct on pitch", xm["stall_nm"], xm["cont_nm"], xm["noload_rpm"], xm["mass_g"], 0.0,
             "no CAD: 33.5 x 58.5 x 44 mm case vs 45.22 x 24.72 x 35 (STS3250); new fork and cradle at every size (TBD)",
             "sim/mujoco/servos.py XM540-W270-T (ROBOTIS e-Manual, 11.5 V interpolated; continuous = 20 % of stall ESTIMATE)"),
        _opt("mx64", "D. MX-64AT direct on pitch", mx["stall_nm"], mx["cont_nm"], mx["noload_rpm"], mx["mass_g"], 0.0,
             "no CAD: 40.2 x 61.1 x 41 mm case", "sim/mujoco/servos.py MX-64AT"),
        _opt("xh540", "E. XH540-W150-T direct on pitch", xh["stall_nm"], xh["cont_nm"], xh["noload_rpm"], xh["mass_g"], 0.0,
             "no CAD: X540 case as C", "sim/mujoco/servos.py XH540-W150-T"),
        _opt("ak45", "F. AK45-10 on pitch", ak["stall_nm"], ak["cont_nm"], ak["noload_rpm"], ak["mass_g"], 0.0,
             "no CAD: 53 x 53 x 43 mm pancake, CAN + 22.2 V feed to the foot (TBD)", "sim/mujoco/servos.py AK45-10 (7 N.m peak, 2.5 rated)"),
    ]


def size_row(n, opt):
    """Per-size result of one option: torque need with the option's mass added, margins, mass and CoM deltas."""
    lo, hiw = G.complete_kg(n)
    cxw, czw, _ = G.com(n)["complete"]
    # Since Craig's 6:31 AM PT A1 the two pitch stages are in final() (sim/sim_mass.py PITCH_STAGE_G). This study compares options against
    # the STOCK ankle, so the stages are taken back out here (at the pitch servo height, x = 0 from the ankle axis), as when it was written.
    st = SM.pitch_stage_net_g(n) / 1000.0
    zst = AJ.layout(n)["h_p"] - AJ.layout(n)["ankle_h_sim"]
    hi0 = hiw - st
    cx0, cz0 = cxw * hiw / hi0, (czw * hiw - st * zst) / hi0
    # the hybrid foot's silicone skin, both feet, at the sole (z = -ankle height, x = 0 from the ankle axis); ESTIMATE, may overlap the
    # body skin line of the budget, which has no separate foot share (counted here, conservative)
    sk = 2 * foot_skin(n)["mass_g"] / 1000.0
    hi = hi0 + sk
    cx, cz = cx0 * hi0 / hi, (cz0 * hi0 - sk * ANKLE_H[n]) / hi
    dm = 2 * opt["dm_per_ankle_g"] / 1000.0                 # both ankles, kg
    M = hi + dm
    dx = MTP_DX_MM[n] / 1000.0
    need = M * GRAV * dx                                    # single-support heel rise: whole robot over the toe line (conservative: foot mass included)
    need_sim = SIM_MID_KG[n] * GRAV * dx
    k = H_MM[n] / 1740.0
    human = HUMAN_PF_WALK_NM_KG * M * k                     # Winter 1.6 N.m/kg, scaled: torque x mass ratio x k = 1.6 x M x k
    # added mass at the ankle axis (x = 0, z = 0 from the ankle axis; ESTIMATE): the CoM moves toward the ankle
    ncx, ncz = cx * hi / M, cz * hi / M
    return dict(size=n, mass_high_kg=M, foot_skin_g=sk * 1000.0, dm_robot_g=dm * 1000.0, cap_margin_kg=CAP_KG - M, heel_rise_nm=need, heel_rise_sim_mid_nm=need_sim,
                human_pushoff_nm=human, stall_over_heel_rise=opt["stall_nm"] / need, stall_over_human=opt["stall_nm"] / human,
                cont_over_heel_rise=opt["cont_nm"] / need, meets_target=opt["stall_nm"] >= MARGIN * need,
                com_dx_mm=ncx - cx, com_dz_mm=ncz - cz, com_x_mm=ncx, com_z_mm=ncz)


def spring_need(n, heel_off_deg=10.0, stop_deg=30.0):
    """Option G: stock STS3250 plus a parallel plantarflexion spring engaged from 0 deg dorsiflexion. Spring torque needed at heel-off
    (ankle at heel_off_deg dorsiflexion; human walking peaks at 13.9-15.0 deg) to reach the 1.2 x target, and what the same spring
    pushes back with at the dorsiflexion stop (the motor must hold that in a squat)."""
    r = size_row(n, options()[0])
    t_need = MARGIN * r["heel_rise_nm"] - STS["stall_nm"]
    kspr = t_need / heel_off_deg
    return dict(size=n, spring_nm_at_heel_off=t_need, k_nm_per_deg=kspr, spring_nm_at_stop=kspr * stop_deg,
                motor_holds_stop=kspr * stop_deg <= STS["stall_nm"], toe_spring_nm_per_deg=0.0075)


def dorsi_rows():
    out = []
    for d in (20.0, 25.0, 30.0, 32.5):
        row = dict(stop_deg=d, soft_deg=d - 2.0, rigid_deg=d + RIGID_OVER, toe_spring_n=TOE_SPRING_N_AT_20 + TOE_SPRING_N_PER_DEG * (d - 20.0))
        row["rigid_clear_as_built"] = {n: row["rigid_deg"] <= DORSI_CLEAR[n] for n in SIZES}
        row["crossbar_must_follow"] = {n: d > CROSSBAR_OK[n] or row["rigid_deg"] > DORSI_CLEAR[n] for n in SIZES}
        row["squat90_ok"] = {n: d >= SQUAT_90_NEEDS[n] for n in SIZES}
        out.append(row)
    return out


def results():
    opts = options()
    return dict(
        note="ESTIMATES. Study only; no spec, stop, CAD or mass value changed. Complete-design high mass from bom/mass_gaps.py.",
        margin_target=MARGIN, sizes=list(SIZES),
        options=[dict(o, rows=[size_row(n, o) for n in SIZES]) for o in opts],
        spring=[spring_need(n) for n in SIZES], dorsi=dorsi_rows(), foot_skin=[foot_skin(n) for n in SIZES])


def f(x, d=2):
    return f"{x:.{d}f}"


def render(R):
    S = SIZES
    L = []
    w = L.append
    hdr = "| " + " | ".join(S) + " |"
    sep = "| :--- | " + " | ".join("---:" for _ in S) + " |"
    stock = R["options"][0]["rows"]
    w("# ANKLE_REDESIGN_STUDY.md — more ankle pitch torque and dorsiflexion past 20°, all six sizes (study; generated by `python3 bom/ankle_redesign_study.py --write`)")
    w("")
    w("Written 2026-12-10, about 6:20 AM PT (Jade), for Craig's 5:42 AM PT call on audit pick 1: \"Open the design\", assuming the hybrid foot of his 5:54 AM PT pick (section 1b). **Study only.** The stock STS3250 ankle, the 20° dorsiflexion stop and the per-size stage pick of `docs/sim/WALKING_CONTROLLER.md` (geared only at HD) stay the approved spec; nothing in CAD, firmware, the sim or the mass model is changed here. The real choices are the numbered picks of section 6. Every number is an **ESTIMATE** unless a source is named. Data: `sim/audit/ankle_redesign_results.json`.")
    w("")
    w("**Status, 2026-12-10, about 7:30 AM PT: Craig chose at 6:31 AM PT.** A1 (a): the 2.5:1 stage on the pitch servo at all six sizes, roll direct (option B below; this reverses his 5:06 AM PT call that kept S, HD-S and M stock). A2 (a): HD at 1.17x against the 1.20 target accepted, with the stage efficiency bench-tested first (`docs/BENCH_PROCEDURES.md` B44). A3 (b): a 30° dorsiflexion hard stop with a 28° firmware soft limit at all sizes. Applied in `cad/ankle_joint.scad`, `firmware/include/joint_limits.h`, the mass model (+374 g per robot) and the BOM; the stage is reserved but not yet drawn into the joint (`docs/mechanical/ANKLE_JOINT.md` section 14). The study text below is kept as written; its 20° figures are the reference it was written against.")
    w("")
    w("## 1. Targets")
    w("")
    w(f"- **Torque.** A single-support heel rise puts the whole robot over the toe (MTP) line, so the ankle pitch must hold M × g × (MTP ahead of the ankle axis). The walking job's S figure is 12.72 kg × 9.81 × 0.0406 m = 5.07 N·m against the 4.90 N·m STS3250 stall. This study uses the **complete-design high mass** (`bom/mass_gaps.py`, the real robot, not the sim's mid mass) and adds each option's own mass. Target (Jade's call for Craig's review): **stall ≥ {MARGIN:.2f} × the heel-rise torque**, for dynamics and supply sag. Information: a human's peak plantarflexion moment in walking is {HUMAN_PF_WALK_NM_KG} N·m/kg ([Winter, as cited]({HUMAN_PF_WALK_URL})); scaled to the robot that is 1.6 × M × k (k = H / 1740). The most demanding essential daily movement needs {HUMAN_PF_ESSENTIAL_NM_KG} N·m/kg ([Grimmer et al. 2020]({HUMAN_REQ_URL})).")
    w(f"- **Dorsiflexion.** Past 20° toward the human 20–30°: AAOS 20°, clinical 10–20° and up to 30° of sagittal range used in walking ([Brockett & Chapman 2016]({HUMAN_DORSI_URL})); walking itself peaks at {HUMAN_DORSI_WALK_DEG[0]}–{HUMAN_DORSI_WALK_DEG[1]}° ([Frontiers 2024]({HUMAN_DORSI_WALK_URL})). A static squat to 90° of knee needs 31.5–32.5° (`docs/mechanical/GEARED_ANKLE_STUDY.md` section 6).")
    w("")
    w("## 1b. The foot this study assumes (Craig, 5:53 and 5:54 AM PT)")
    w("")
    w("The skeletal foot is a **hybrid**: a curved carbon leaf-spring keel, a wide forefoot for lateral balance, and a **passive windlass toe joint** (a plantar cable tightens as the toes dorsiflex at push-off and stiffens the foot like an arch), inside a silicone doll-like foot skin anchored at the heel, midfoot and toes. Keel geometry and its mass are **TBD** (not drawn). The skin is sized as below and **its mass is counted in every torque, mass and CoM figure of this study**. What it changes here:")
    w("")
    w("- **Push-off torque: the requirement stands.** The windlass stiffens the foot between the heel and the toe line at push-off, so the foot acts as a rigid lever about the MTP line and the whole heel-rise moment M × g × (MTP ahead of the ankle) passes through the ankle pitch. The cable tension is internal to the foot and adds no ankle torque of its own; the toes are dorsiflexed by the body rolling over them, which the ankle drives. The MTP offsets below are the sim model's; the wide forefoot may move the toe line once the foot is drawn (TBD), and the torque scales with it.")
    w("- **Keel rollover: less dorsiflexion in walking.** A curved keel lets the shank roll forward over a moving contact point, so late-stance ankle dorsiflexion is lower than with a flat plate by about the keel's rollover angle (TBD until the keel radius is drawn). That eases the walking need (human walking peaks at 13.9–15.0°), not the squat: a heels-down squat sits on the flat of the heel, so the 31.5–32.5° static need for a 90° squat is unchanged.")
    w("- **Foot skin (Jade's call for Craig's review, from Craig's \"thick enough to be like a person\").** Silicone thickness matches human plantar soft tissue scaled by k = H / 1740: heel pad about 18 mm, forefoot and toe sole about 10 mm, top of the foot about 3-5 mm (4 mm used); density 1.07 g/cm³ (Dragon Skin 10, `docs/parts/COMPONENT_DATA.md`). Sole area from the sim foot (length × width, 30 % under the heel pad, ESTIMATE); top and sides from the foot outline and the ankle height. It may overlap the body skin line of the budget, which has no separate foot share; it is added here (conservative).")
    w("")
    w("| Foot skin, per foot | " + " | ".join(SIZES) + " |")
    w("| :--- | " + " | ".join("---:" for _ in SIZES) + " |")
    FS = [foot_skin(n) for n in SIZES]
    w("| Heel pad / forefoot sole / top, mm | " + " | ".join(f"{r['heel_mm']:.1f} / {r['forefoot_mm']:.1f} / {r['top_mm']:.1f}" for r in FS) + " |")
    w("| Mass, g (both feet: ×2) | " + " | ".join(f"{r['mass_g']:.1f}" for r in FS) + " |")
    w("| Swing inertia about the knee, ×10⁻⁶ kg·m² (point mass at the shank end) | " + " | ".join(f"{r['knee_inertia_kgm2'] * 1e6:.0f}" for r in FS) + " |")
    w("")
    w("- **Leaf-spring return.** The keel stores energy in mid-stance and returns some at push-off, a passive plantar assist inside the foot. Its size depends on the layup (TBD), so it is not counted toward the torque target; any return is extra margin.")
    w("")
    w("## 2. What the ankle has to deliver, per size (complete-design high mass, stock ankle)")
    w("")
    w("| Quantity | " + " | ".join(S) + " |")
    w(sep)
    w("| MTP axis ahead of the ankle pitch axis, mm (sim model) | " + " | ".join(f(MTP_DX_MM[n], 1) for n in S) + " |")
    w("| Complete design mass, high, plus both feet's silicone skin, kg | " + " | ".join(f(r["mass_high_kg"]) for r in stock) + " |")
    w("| Heel-rise torque, N·m (high mass) | " + " | ".join(f(r["heel_rise_nm"]) for r in stock) + " |")
    w("| Heel-rise torque, N·m (sim mid mass, as the walking job) | " + " | ".join(f(r["heel_rise_sim_mid_nm"]) for r in stock) + " |")
    w(f"| Target stall ({MARGIN:.2f} × heel rise), N·m | " + " | ".join(f(MARGIN * r["heel_rise_nm"]) for r in stock) + " |")
    w("| Human-scaled walking push-off (1.6 N·m/kg × M × k), N·m, information | " + " | ".join(f(r["human_pushoff_nm"]) for r in stock) + " |")
    w("| Stock STS3250 stall 4.90 N·m ÷ heel rise | " + " | ".join(f(r["stall_over_heel_rise"]) for r in stock) + " |")
    w("")
    w("**The stock ankle cannot lift the heel in single support at any size** (0.50–0.81 of the need at the high mass). The gap grows with size: the toe lever and the mass both grow, the servo does not.")
    w("")
    w("## 3. Torque options, pitch axis (roll stays the stock STS3250 direct drive)")
    w("")
    w("A series elastic element is not listed as a torque option: in series it stores and smooths energy but cannot raise the peak torque the servo delivers. A parallel push-off spring is option G (section 4).")
    w("")
    w("| Option | Stall N·m | Continuous N·m | No-load °/s | Mass per ankle vs stock, g | Fit | Source |")
    w("| :--- | ---: | ---: | ---: | ---: | :--- | :--- |")
    for o in R["options"]:
        w(f"| {o['label']} | {f(o['stall_nm'])} | {f(o['cont_nm'])} | {f(o['noload_deg_s'], 0)} | {o['dm_per_ankle_g']:+.1f} | {o['fit']} | {o['source']} |")
    w("")
    w(f"**Stall ÷ heel-rise torque, with each option's own mass added (target ≥ {MARGIN:.2f}; complete-design high mass)**")
    w("")
    w("| Option | " + " | ".join(S) + " | Meets the target at |")
    w(sep + " :--- |")
    for o in R["options"]:
        ok = [r["size"] for r in o["rows"] if r["meets_target"]]
        w(f"| {o['label']} | " + " | ".join(f(r["stall_over_heel_rise"]) for r in o["rows"]) + f" | {', '.join(ok) if ok else 'none'} |")
    w("")
    w("**Stall ÷ human-scaled walking push-off (information)**")
    w("")
    w("| Option | " + " | ".join(S) + " |")
    w(sep)
    for o in R["options"]:
        w(f"| {o['label']} | " + " | ".join(f(r["stall_over_human"]) for r in o["rows"]) + " |")
    w("")
    w(f"**Mass and centre of mass against the {CAP_KG:g} kg cap (both ankles; added mass placed at the ankle axis, ESTIMATE)**")
    w("")
    w("| Option | Quantity | " + " | ".join(S) + " |")
    w("| :--- | :--- | " + " | ".join("---:" for _ in S) + " |")
    for o in R["options"]:
        if o["key"] in ("stock",):
            continue
        w(f"| {o['label']} | mass added, g | " + " | ".join(f(r['dm_robot_g'], 0) for r in o["rows"]) + " |")
        w(f"|  | complete high mass, kg (margin to {CAP_KG:g}) | " + " | ".join(f"{f(r['mass_high_kg'])} ({f(r['cap_margin_kg'])})" for r in o["rows"]) + " |")
        w(f"|  | CoM shift from the ankle axis, x / z mm | " + " | ".join(f"{r['com_dx_mm']:+.2f} / {r['com_dz_mm']:+.1f}" for r in o["rows"]) + " |")
    w("")
    w("Reading: **B (the 2.5:1 stage) meets the target at S through L** (1.25–1.87×) and misses it only at HD (1.17×), where it still clears the heel rise itself. **C (XM540 class)** lifts the heel at every size but meets the target only at S, HD-S and M (1.04–1.15× at HD-M, L, HD), and needs an ankle drawn from scratch. D never lifts the heel; E and F lift it only at S (1.11, 1.12×). The mass is not a constraint: the heaviest case (B at HD) leaves about 8 kg under the cap. Both B and C lower the CoM by a few mm (mass added at the foot), which helps standing balance but adds swing inertia (B: ×2.15–2.50 at the knee for both stages, `docs/mechanical/ANKLE_JOINT.md` 13.2; pitch-only is about half the added mass).")
    w("")
    w("Speed: B and C both drop the ankle's no-load speed to about 175–180 °/s from 450 °/s. The walking job already ran the geared ankle at HD: it walked faster than stock (0.131 against 0.049 m/s, `docs/sim/WALKING_CONTROLLER.md`), so the speed loss did not limit the slow walk there. The walk speed need at the other sizes is TBD until a geared run exists there.")
    w("")
    w("## 4. Option G: stock servo plus a parallel push-off spring")
    w("")
    w("A spring engaged from 0° dorsiflexion adds plantarflexion torque in late stance (heel-off near 10° of dorsiflexion). It must supply the shortfall at heel-off, and the same spring then pushes back at the dorsiflexion stop, where the motor must hold it in a squat.")
    w("")
    w("| Quantity | " + " | ".join(S) + " |")
    w(sep)
    w("| Spring torque needed at 10° heel-off, N·m | " + " | ".join(f(r["spring_nm_at_heel_off"]) for r in R["spring"]) + " |")
    w("| Rate, N·m per degree | " + " | ".join(f(r["k_nm_per_deg"], 3) for r in R["spring"]) + " |")
    w("| Spring torque at a 30° stop, N·m (motor stall 4.90) | " + " | ".join(f(r["spring_nm_at_stop"]) for r in R["spring"]) + " |")
    w("| Motor can hold the 30° stop against it | " + " | ".join("yes" if r["motor_holds_stop"] else "no" for r in R["spring"]) + " |")
    w("")
    w("**G does not work alone:** the spring torque falls to zero as the heel rises (the ankle plantarflexes back through 0°), exactly when the push-off needs it, and a spring stiff enough for heel-off overpowers the motor at a deeper dorsiflexion stop at every size. It would need a clutch or latch (parts TBD, not in the repo data). The existing toe spring adds only 7.5 mN·m of plantar moment per degree (`docs/mechanical/ANKLE_JOINT.md` 13.1). Spring part selection would be for the fabricator.")
    w("")
    w("## 5. Dorsiflexion past 20°")
    w("")
    w("From the CAD bisection of `docs/mechanical/ANKLE_JOINT.md` section 13.1 (relieved medial arm, as built): the last clear angle is S 33.0, HD-S 32.0, M 31.0, HD-M 30.5, L 29.5, HD 29.5°; the rigid (crushed-bumper) stop sits 4.34° past the contact stop; with the crossbar raised by the `p_corner` rule nothing touches up to 69.5°.")
    w("")
    w("| Contact stop (soft limit 2° inside) | Rigid stop | Toe spring force at the stop (72 N design) | Rigid stop clear as built | Crossbar must rise | P plate top rise | Deepest static squat, knee ° | 90° squat reached |")
    w("| :--- | ---: | ---: | :--- | :--- | :--- | :--- | :--- |")
    for r in R["dorsi"]:
        d = r["stop_deg"]
        clear = [n for n in S if r["rigid_clear_as_built"][n]]
        follow = [n for n in S if r["crossbar_must_follow"][n]]
        plate = {20.0: "none (0.96 mm wall)", 25.0: "yes, under the 30° value (the wall is gone at about 22.8°; exact figure TBD in CAD)",
                 30.0: "3.25 mm", 32.5: "between 3.25 (30°) and 4.71 mm (35°), TBD in CAD"}[d]
        cb = {20.0: "no", 25.0: "no (margin holds to 27.8-31.1°)", 30.0: "0.0 (S) to 1.3 mm (L, HD); knee link shorter by the same",
              32.5: "between the 30° and 35° rows (S 0.0-2.3, L/HD 1.3-4.6 mm), TBD in CAD"}[d]
        sq = {20.0: "60-65", 25.0: "between 65 and 85 (not tabled)", 30.0: "85", 32.5: "about 90 (between the 30° and 35° rows)"}[d]
        sq90 = [n for n in S if r["squat90_ok"][n]]
        w(f"| {d:.1f}° ({r['soft_deg']:.1f}°) | {r['rigid_deg']:.2f}° | {r['toe_spring_n']:.1f} N | {', '.join(clear) if clear else 'none'} | {cb} | {plate} | {sq} | {', '.join(sq90) if sq90 else 'none'} |")
    w("")
    w("Reading: **25° fits every size with only the P plate top raised** (rigid stop clear as built everywhere, crossbar unchanged). **30° reaches the top of the human 20–30° range** with the plate top +3.25 mm and the crossbar following the stop (+0.0 to +1.3 mm, which the 2.5:1 stage's own +2.2–2.3 mm crossbar rise already covers if option B is taken); the toe spring stays under its 72 N design force (66.1 N). **32.5° is what a static 90° squat needs** (31.5–32.5°); it is beyond the human range and its plate and crossbar figures are not tabled (TBD in CAD). The squat is also controller-limited today (the heels-up squat mode is with the walking job, Craig's pick 3), so the stop is necessary for a deeper squat but not sufficient.")
    w("")
    w("## 6. Picks for Craig (design choices; recommendation in [brackets])")
    w("")
    w("1. **Ankle pitch torque.** (a) 2.5:1 stage on the pitch servo at all six sizes, roll stays direct (option B; reverses the 5:06 AM PT call that kept the stage off at S, HD-S and M, so the foot and sole are redrawn to take the stage envelope); (b) XM540-W270-T class direct on pitch at all sizes (option C; lighter, +181 g per robot against +374 g, but less margin and an ankle drawn from scratch); (c) stage at HD-M, L and HD only and keep the stock ankle at S, HD-S and M (the small sizes stay unable to heel-rise in single support); (d) keep the stock ankle and accept a lower slow-walk bar. **[(a) the 2.5:1 stage on pitch at all six sizes; the controller job retunes the ankle gains (×5.94 joint stiffness at the same register gain, `docs/mechanical/ANKLE_STAGE.md`).]**")
    w("2. **Margin at HD.** With option B the HD stall is 1.17 × the heel rise at the high mass (target 1.20; about 1.34 × at the sim mid mass without the stage mass). (a) Accept it (the heel rise itself is met); (b) a higher stage ratio at HD (gears not in the repo data: TBD). **[(a) accept, and bench A1 measures the real stage efficiency before anything changes.]**")
    w("3. **Dorsiflexion stop.** (a) 25° (plate top only; with the keel's rollover this likely covers walking); (b) 30° (plate top +3.25 mm, crossbar follows +0.0–1.3 mm); (c) 32.5° for a static 90° squat. The keel lowers the walking need but not the squat need, so the stop is set by the squat. **[(b) 30° contact stop, 28° soft limit, at all six sizes.]**")
    w("")
    w("If picks 1(a) and 3(b) are taken, the CAD job redraws the ankle (stage envelope, sole notch or higher mount, P plate top, crossbar), the sim job rebuilds the models with the stage on pitch and the new stop, and the controller job retunes; the joint-stop files change only then.")
    w("")
    w("## 7. For the fabricator (not Craig's items)")
    w("")
    w("- Stage parts (pinion, output gear, plates, tie posts, bearings) and their prices as in `docs/mechanical/ANKLE_STAGE.md` sections 5 and 9, if pick 1(a) is taken; bench A1 (stage efficiency) and A-J3 (horn radial load).")
    w("- If option C is chosen instead: the servo horn and idler drawings for the new case.")
    w("- If a push-off spring is ever revisited: spring part selection (none is specified here).")
    w("- The hybrid foot (Craig 5:54 AM PT): keel material and layup, the windlass plantar cable part, and the skin anchors' hardware.")
    w("")
    w("## 8. Reproduce")
    w("")
    w("```")
    w("python3 bom/ankle_redesign_study.py --write   # this doc and sim/audit/ankle_redesign_results.json")
    w("python3 sim/mujoco/build_model.py --size S    # the MTP offsets and sim masses typed in at the top of the script")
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
