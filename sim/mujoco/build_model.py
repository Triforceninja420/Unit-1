"""Generate the Unit-1 MuJoCo model (milestone 1: dynamic standing sim) from the repo's values.

    python sim/mujoco/build_model.py [--size M] [--mass-case low|mid|high] [--out DIR]

writes  unit1_<size>.xml   (MJCF)   and   unit1_<size>.meta.json  (mass accounting, servo table, ESTIMATE / TBD list).

Sources read from the repo at run time (nothing re-typed unless marked ESTIMATE / TBD):
  sim/variants.py            size table (s, H, femur volume), mass lines (budget), skin mass
  sim/budget.py              resin density, per-line masses
  cad/femur_knee.scad, cad/forefoot.scad, cad/toe_joint.scad, cad/palm.scad, cad/finger_joint.scad
                             bar section, servo pocket, foot / hand dimensions
  cad/dock.scad              body ratios (hip width 0.191 H, shoulder width 0.259 H, foot length 0.152 H,
                             hip height 0.530 H, shoulder height 0.818 H; Drillis & Contini via Winter, as cited there)
  firmware/include/config.h  stance target per size (x = -15 mm x s, y per size)
  docs/overview/SYSTEMS_SPEC.md       post-switch harness copper range per size
  cad/hip_block.scad, cad/shoulder_block.scad
                             rendered with openscad when available (block volumes); otherwise the repo's numbers
Servo limits: sim/mujoco/servos.py (manufacturer URLs). Joint ranges: AAOS human ROM, the table docs/overview/SCALE.md cites
(https://goniometer.io/rom-chart.pdf). Those are PLACEHOLDERS, not the robot's mechanical limits (not in the repo): TBD.

Conventions: MJCF in metres / kg / radians. +x forward, +y robot-left, +z up (docs/overview/DIMENSION_SHEET.md).
Joint sign (right-hand rule about the axis): hip / shoulder / elbow / knee / ankle / neck pitch axes are +y, so a
positive angle swings a hanging limb BACKWARD; flexion is therefore negative for hip, shoulder, elbow, neck and wrist
and positive for the knee (shank folds back) and ankle plantarflexion.
"""
import argparse
import json
import math
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "sim"))
sys.path.insert(0, HERE)
import budget as B  # noqa: E402
import variants as V  # noqa: E402
import servos as SV  # noqa: E402
import sim_mass as SM  # noqa: E402  (the sim's mass: bom/mass_budget.py final() + the AK45-10 knee block)
import size_ladder as SL  # noqa: E402
sys.path.insert(0, os.path.join(REPO, "bom"))
import arm_wrist as AW  # noqa: E402  (forearm link per size)
from servos import SERVOS  # noqa: E402

SL.register(V)      # HD-S and HD-M (proposal rows, sim only; sim/variants.py is not edited)

G = 9.80665
MM = 1e-3
ESTIMATES = []   # (id, text) every non-repo, non-manufacturer number


def est(tag, text):
    ESTIMATES.append((tag, text))


# --------------------------------------------------------------------------- repo readers
def scad_params(fname):
    out = {}
    for line in open(os.path.join(REPO, "cad", fname), encoding="utf-8"):
        code = line.split("//")[0]
        if not re.match(r"^[A-Za-z_]", code):
            continue
        for m in re.finditer(r"([A-Za-z_]\w*)\s*=\s*(-?[\d.]+|\[[\d.,\s-]*\])\s*;", code):
            v = m.group(2)
            out[m.group(1)] = float(v) if not v.startswith("[") else [float(x) for x in v[1:-1].split(",")]
    return out


def block_volume_cm3(part):
    """Volume of cad/unit1_master.scad part=hip_block|shoulder_block by rendering with openscad (cm3), or None."""
    try:
        import tempfile
        fd, stl = tempfile.mkstemp(suffix=f"_unit1_{part}.stl")   # unique per process (parallel builds raced on one path)
        os.close(fd)
        subprocess.run(["openscad", "--hardwarnings", "-D", f'part="{part}"', "-o", stl,
                        os.path.join(REPO, "cad", "unit1_master.scad")], check=True, capture_output=True, timeout=300)
        t = open(stl).read()
        os.remove(stl)
        v = [tuple(map(float, m)) for m in re.findall(r"vertex\s+(\S+)\s+(\S+)\s+(\S+)", t)]
        s = 0.0
        for i in range(0, len(v), 3):
            a, b, c = v[i:i + 3]
            s += (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6
        return abs(s) / 1000.0
    except Exception:   # openscad missing or failed: caller falls back to the repo's pre-switch number
        return None


# Straighter stance (candidate B): docs/mechanical/GAIT_GAP_PROPOSAL.md section 9.5 table on main after a82dfc9
# (flexion 25.0 / 20.0 / 15.5 / 14.5 deg; L moved from 16.0 deg / -282.5 mm to 15.5 deg / -282.7 mm when the L mass rose)
STANCE_TRIM_Y = {"S": -214.3, "M": -248.6, "L": -282.7, "HD": -283.0,
                 "HD-S": round(SL.stance_y("HD-S"), 1), "HD-M": round(SL.stance_y("HD-M"), 1)}   # 20.0 / 16.0 deg
STANCE_PREV_Y = {"S": -212.0, "M": -246.9, "L": -281.4, "HD": -282.2}   # the t331u stance (29.95 / 24 / 19 / 17 deg)
STANCE_MODE = "trim"   # Craig 2026-12-09 10:40 PM PT: the straighter option-I stance is the default


SOFT_JOINTS = ("hip_pitch", "hip_roll", "hip_yaw", "shoulder_roll", "shoulder_pitch", "shoulder_yaw", "elbow", "forearm_roll",
               "wrist_flex", "wrist_dev", "neck_tilt", "head_yaw")
MIRRORED = ("roll", "yaw", "dev")


def soft_limits(size):
    """{joint: (min_deg, max_deg)} for the LEFT side from docs/mechanical/joint_stops/joint_stops_<size>.json (joint-stops job; read when the
    model is built, since the values change between its commits), or {} when the file is missing."""
    f = os.path.join(REPO, "docs", "mechanical", "joint_stops", f"joint_stops_{size}.json")
    if not os.path.exists(f):
        return {}
    out = {}
    for r in json.load(open(f, encoding="utf-8")).get("rows", []):
        j, sg, soft = r.get("joint"), r.get("sign"), r.get("soft")
        if j not in SOFT_JOINTS or sg not in (-1, 1) or soft is None:
            continue
        lo, hi = out.get(j, (None, None))
        out[j] = (-float(soft), hi) if sg < 0 else (lo, float(soft))
    return {j: v for j, v in out.items() if None not in v}


def apply_soft_limits(size, bodies):
    """Joint ranges = the joint-stops soft limits where they exist (right side mirrors roll, yaw and deviation)."""
    lim = soft_limits(size)
    for b in bodies:
        jt = getattr(b, "joint", None)
        if not jt:
            continue
        n = jt["name"]
        side = n[:2] if n[:2] in ("L_", "R_") else ""
        key = n[len(side):]
        if key not in lim:
            continue
        lo, hi = lim[key]
        if side == "R_" and any(k in key for k in MIRRORED):
            lo, hi = -hi, -lo
        jt["lo"], jt["hi"] = lo, hi
    if lim:
        est("joint_stops", f"joint ranges for {', '.join(sorted(lim))} from docs/mechanical/joint_stops/joint_stops_{size}.json soft limits (read at build time)")


def stance_target(size, s):
    """(x, y) mm of the ankle relative to the hip from firmware/include/config.h (S) and its per-size comment, or the
    option-I trim (--stance trim)."""
    if STANCE_MODE == "trim":
        txt = open(os.path.join(REPO, "firmware", "include", "config.h"), encoding="utf-8").read()
        x = float(re.search(r"STANCE_X_MM\s*=\s*(-?[\d.]+)f", txt).group(1)) * s
        return x, STANCE_TRIM_Y[size]
    txt = open(os.path.join(REPO, "firmware", "include", "config.h"), encoding="utf-8").read()
    y = STANCE_PREV_Y[size]
    x = float(re.search(r"STANCE_X_MM\s*=\s*(-?[\d.]+)f", txt).group(1)) * s
    return x, y


def _mass_budget():
    """bom/mass_budget.py on main (bottom-up post-switch budget), or None on an older checkout."""
    path = os.path.join(REPO, "bom", "mass_budget.py")
    if not os.path.exists(path):
        return None
    import importlib.util
    sys.path.insert(0, os.path.join(REPO, "sim"))
    spec = importlib.util.spec_from_file_location("mass_budget", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    SL.register(V, mod)
    return mod


def switch_harness_g(size):
    """Post-switch harness copper (low, high) grams from docs/overview/SYSTEMS_SPEC.md section 12."""
    txt = open(os.path.join(REPO, "docs", "overview", "SYSTEMS_SPEC.md"), encoding="utf-8").read()
    m = re.search(r"about ([\d,]+)–([\d,]+) g at S, ([\d,]+)–([\d,]+) g at M and ([\d,]+)–([\d,]+) g at L and HD", txt)
    if m is None:   # main after 2598a0d: copper re-derived in bom/mass_budget.py (CU_S_G x s, insulation x 1.34 high)
        mb = _mass_budget()
        s = V.VARIANTS[size]["s"]
        return [mb.CU_S_G * s, mb.CU_S_G * mb.CU_INSUL_HIGH * s]
    g = [int(x.replace(",", "")) for x in m.groups()]
    if size not in ("S", "M", "L", "HD"):       # HD-S, HD-M: the bom/mass_budget.py rule (copper x s)
        mb = _mass_budget()
        s = V.VARIANTS[size]["s"]
        return [mb.CU_S_G * s, mb.CU_S_G * mb.CU_INSUL_HIGH * s]
    return {"S": g[0:2], "M": g[2:4], "L": g[4:6], "HD": g[4:6]}[size]


# --------------------------------------------------------------------------- AAOS ROM placeholders (deg)
# https://goniometer.io/rom-chart.pdf (the table docs/overview/SCALE.md cites). PLACEHOLDER limits, see module docstring.
ROM = dict(hip_flex=120, hip_ext=30, hip_abd=45, hip_add=30, hip_rot=45, knee_flex=135, ankle_dorsi=30, ankle_plantar=50,
           ankle_inv=35, ankle_ev=15, sh_flex=180, sh_ext=60, sh_abd=180, sh_add=40, sh_er=90, sh_ir=70, elbow_flex=150,
           pron=80, sup=80, wrist_flex=80, wrist_ext=70, radial=20, ulnar=30, neck_flex=45, neck_ext=45, neck_rot=60)


# --------------------------------------------------------------------------- model description
class Body:
    def __init__(self, name, pos_mm, parent=None, joint=None):
        self.name, self.pos, self.parent, self.joint = name, pos_mm, parent, joint
        self.struct_g = 0.0         # printed structure, grams
        self.items = []             # (label, grams, centre_mm (x,y,z), box dims_mm or None) non-colliding mass items
        self.col = []               # collision geoms: dict(type, size_mm, pos_mm, rgba)
        self.env = None             # envelope (dx, dy, dz) mm for the lumped / skin mass boxes
        self.env_c = (0, 0, 0)
        self.skin = True
        self.children = []
        if parent:
            parent.children.append(self)


STAGE_EFF = SV.STAGE_EFF                 # geared ankle stage efficiency (docs/mechanical/ANKLE_STAGE.md 0.95, ESTIMATE)
STAGE_BACKLASH_DEG = SV.STAGE_BACKLASH_DEG   # ESTIMATE until the stage doc
# Toe tendon routing (Craig 2026-12-10 ~12:09 AM PT: redesign to react against the shin, crossing the ankle, so the toes
# offload the ankle; design job: docs/mechanical/TOE_TENDON_REDESIGN.md). anchor "foot" = the current Bowden toes (sheath reacts on
# the foot: no ankle moment); "shin" = the sheath end is anchored on the shank r_ankle_mm behind the ankle axis, so a
# tendon tension T flexes the toes (T x channel) and adds T x r_ankle_mm of plantarflexion at the ankle. Optional series
# spring (N/mm, 0 = rigid) in the line. share = the fraction of the ankle's sagittal moment the controller routes through
# the tendons (0 = toes only as in step 2). All parameters are placeholders until the redesign lands.
TOE_TENDON = dict(anchor="foot", anchor_mm_above_ankle=None, r_ankle_mm=0.0, series_k_n_per_mm=0.0, share=0.0)
ANKLE = "ideal"   # ideal: STS3250 without inertia / backlash (steps 1-2); stock: + rotor inertia and 0.5 deg backlash; geared: STS3250 + 2.5:1 stage
AK45_MASS = True   # AK45-10 knee block mass and the rear pod placed explicitly, total = sim/sim_mass.py total_kg (False: the previous bom/mass_budget.py final() only)
FOREARM_LONG = True   # Craig 2026-12-10 2:53 AM PT: forearm lengthened to hold the three STS3032 (bom/arm_wrist.py forearm_link(), cad/forearm.scad); False: the old 110 s forearm
KNEE_SERVO = "AK45-10"   # Craig 2026-12-09 11:37 PM PT: AK45-10 V3.0 knees at all sizes (XH540-W150-T before); --knee-servo overrides
# Hip pitch of record: CubeMars AK45-10 at all sizes since 2026-12-11 9:59 PM PT (Jade's delegated pick, Craig delegated; docs/DECISIONS.md,
# pick A). The walk results on file (pass 8, SIM_FIDELITY_UPGRADES) were built with the MX-64AT: --hip-pitch-servo MX-64AT rebuilds them.
# Only the actuator (limits, kp, rotor armature) changes here; the hip block geometry (mxw()) and the masses stay as drawn until the hip
# block is redrawn for the AK45-10 (+0.254 kg per robot, ESTIMATE, not in the mass model yet).
HIP_PITCH_SERVO = "AK45-10"
ELBOW_SERVO = "STS3250"   # Craig 5:42 AM PT pick 4 "Upgrade" (docs/mechanical/ELBOW_UPGRADE_STUDY.md, STS3250 class, +39 g per robot); STS3215 before


def build(size, mass_case):
    v = V.VARIANTS[size]
    s, H = v["s"], v["H"]
    FK0 = scad_params("femur_knee.scad")
    L = FK0["bone_length"] * s                           # leg / arm link, mm (cad/unit1_master.scad base_link x s)
    pick = {"low": 0, "mid": 1, "high": 2}[mass_case]

    def rng(lo, hi):
        return lo if pick == 0 else hi if pick == 2 else 0.5 * (lo + hi)

    FK = scad_params("femur_knee.scad")
    FF = scad_params("forefoot.scad")
    TJ = scad_params("toe_joint.scad")
    PL = scad_params("palm.scad")
    FJ = scad_params("finger_joint.scad")

    # ---- anthropometric ratios (cad/dock.scad, Drillis & Contini via Winter, as cited in the repo)
    dock = open(os.path.join(REPO, "cad", "dock.scad"), encoding="utf-8").read()
    ratio = lambda k: float(re.search(rf"{k}\s*=\s*([\d.]+)\s*\*\s*H", dock).group(1))  # noqa: E731
    hip_w = ratio("hip_w") * H if re.search(r"hip_w\s*=", dock) else 0.191 * H
    foot_l = ratio("foot_l") * H
    hip_h = 0.530 * H          # dock.scad comment: hip height 0.530 H
    sh_h = 0.818 * H           # dock.scad comment: shoulder height 0.818 H
    sh_w = 0.259 * H           # docs/overview/SCALE.md: shoulder width 0.259 H
    torso_h = sh_h - hip_h     # = 0.288 H, docs/overview/SCALE.md
    torso_d = 70.0 * s         # docs/overview/SCALE.md: "assumed 70 mm depth" x s (variants.torso)
    ankle_h = hip_h - 2 * L    # ground to ankle axis with straight legs; = 0.039 H (Winter) to within 0.5 mm

    # ---- bar sections from the CAD
    spar_wall = 3.4 * s * v["wall_k"]                   # unit1_master.scad base_wall x s x wall_k
    bone_w = (FK["servo_body_w"] + 2 * FK["servo_clearance"]) + 2 * spar_wall
    bone_d = FK["bone_depth"] * s * (1 + (v["wall_k"] - 1) / 2)
    bar_w = 31.0 * s                                     # old-femur section 31 x 22 (femur_knee.scad comment; budget.py: tibia, arms = old femur)
    bar_d = 22.0 * s
    knee_pocket_y0 = 15.0 * s                            # unit1_master.scad pocket_y0 (from the hip end of the femur)
    knee_pocket_l = FK["servo_body_l"] + 2 * FK["servo_clearance"]   # 62.1 mm, femur_knee.scad

    # ---- foot / hand
    foot_w = (TJ["big_toe_w"] + 4 * TJ["lesser_toe_w"] + 6 * FF["forefoot_arm"] + 10 * FF["part_clearance"]) * s  # forefoot_w x s
    ankle_x_from_heel = 0.20 * foot_l
    est("foot.ankle_pos", f"ankle axis placed {ankle_x_from_heel:.1f} mm (0.20 x foot length) from the heel: ESTIMATE; heel / ankle interface not drawn in CAD")
    hand_w = (PL["n_fingers"] * PL["finger_w"] + (PL["n_fingers"] - 1) * PL["finger_gap"]) * s   # palm_w = 51 mm x s, palm.scad
    hand_l = (PL["palm_len"] + sum(FJ["finger_len"])) * s
    hand_t = max(PL["palm_d"], FJ["finger_d"][0]) * s

    # ---- stance (firmware/include/config.h)
    sx, sy = stance_target(size, s)
    r = math.hypot(sx, sy)
    flex = 2 * math.acos(r / (2 * L))
    # knee in front: thigh angle from vertical (forward positive) and shank angle (backward positive)
    mid = (sx / 2, sy / 2)
    h = math.sqrt(L * L - (r / 2) ** 2)
    perp = (-sy / r, sx / r)           # unit normal to hip->ankle, chosen with +x component (knee in front)
    if perp[0] < 0:
        perp = (-perp[0], -perp[1])
    knee = (mid[0] + h * perp[0], mid[1] + h * perp[1])
    thigh_fwd = math.atan2(knee[0], -knee[1])            # thigh swung forward of vertical
    shank_back = math.atan2(knee[0] - sx, knee[1] - sy)   # ankle behind the knee -> positive
    q_hip = -thigh_fwd                                   # +y axis: positive swings the limb backward
    q_knee = thigh_fwd + shank_back
    q_ank = -(q_hip + q_knee)                            # foot flat on the floor
    meta_toe = None
    stance = dict(x_mm=sx, y_mm=sy, knee_flex_deg=math.degrees(flex), hip_pitch_deg=math.degrees(q_hip),
                  knee_deg=math.degrees(q_knee), ankle_pitch_deg=math.degrees(q_ank), q_hip=q_hip, q_knee=q_knee, q_ankle=q_ank)

    # ================================================================= bodies
    pelvis = Body("pelvis", (0, 0, 0))
    bodies = [pelvis]

    def add(name, pos, parent, joint=None):
        b = Body(name, pos, parent, joint)
        bodies.append(b)
        return b

    def J(name, axis, lo, hi, servo, group, pos_in_parent=None):
        return dict(name=name, axis=axis, lo=lo, hi=hi, servo=servo, group=group, pos=pos_in_parent)

    yh = hip_w / 2
    ys = sh_w / 2
    for side, sg in (("L", 1), ("R", -1)):
        # --- leg
        hy = add(f"{side}_hip_yaw", (0, sg * yh, 0), pelvis, J(f"{side}_hip_yaw", (0, 0, 1), -ROM["hip_rot"], ROM["hip_rot"], "XM430-W350-T", "hip_yaw"))
        hr = add(f"{side}_hip_roll", (0, 0, 0), hy, J(f"{side}_hip_roll", (1, 0, 0), -(ROM["hip_add"] if sg > 0 else ROM["hip_abd"]),
                 (ROM["hip_abd"] if sg > 0 else ROM["hip_add"]), "XM540-W270-T", "hip_roll"))
        th = add(f"{side}_thigh", (0, 0, 0), hr, J(f"{side}_hip_pitch", (0, 1, 0), -ROM["hip_flex"], ROM["hip_ext"], HIP_PITCH_SERVO, "hip_pitch"))
        sk = add(f"{side}_shank", (0, 0, -L), th, J(f"{side}_knee", (0, 1, 0), 0, ROM["knee_flex"], KNEE_SERVO, "knee",
                 pos_in_parent=(0, 0, -(knee_pocket_y0 + knee_pocket_l / 2))))
        an = add(f"{side}_ankle", (0, 0, -L), sk, J(f"{side}_ankle_pitch", (0, 1, 0), -ROM["ankle_dorsi"], ROM["ankle_plantar"], "STS3250", "ankle_pitch"))
        ft = add(f"{side}_foot", (0, 0, 0), an, J(f"{side}_ankle_roll", (1, 0, 0), -(ROM["ankle_inv"] if sg > 0 else ROM["ankle_ev"]),
                 (ROM["ankle_ev"] if sg > 0 else ROM["ankle_inv"]), "STS3250", "ankle_roll"))
        toe_len = TJ["big_toe_len"] * s
        mtp_x = foot_l - ankle_x_from_heel - toe_len           # MTP axis, forward of the ankle (all 5 toe axes collinear, toe_joint.scad)
        mtp_z = -ankle_h + TJ["big_toe_d"] * s / 2
        # 5 toes per foot (10 per robot), each on its own MTP joint driven by one STS3032 through a tendon loop
        # (cad/forefoot.scad slot layout; big toe medial). ROM per toe from cad/toe_joint.scad (big 70 ext / 45 flex,
        # lesser 40 / 40). Positive angle = toe tip down (plantarflexion, +y axis), so ext is the negative bound.
        widths = [TJ["big_toe_w"]] + [TJ["lesser_toe_w"]] * 4
        lens = [TJ["big_toe_len"]] + [TJ["lesser_toe_len"]] * 4
        exts = [TJ["big_toe_mtp_ext"]] + [TJ["lesser_toe_mtp_ext"]] * 4
        flexs = [TJ["big_toe_mtp_flex"]] + [TJ["lesser_toe_mtp_flex"]] * 4
        xc, x0 = [], FF["forefoot_arm"]
        for w_ in widths:
            xc.append(x0 + w_ / 2 + FF["part_clearance"])
            x0 += w_ + 2 * FF["part_clearance"] + FF["forefoot_arm"]
        fw0 = x0                                               # = forefoot_w (unscaled)
        if side == "L":
            # tendon drive per toe (docs/overview/SCALE.md toe drive option B, tendon force check; firmware/NOTES.md sheath gap)
            sts = SERVOS["STS3032"]
            spool_r = 5.0                                       # mm, plain-spool design value (stepped spool radii not drawn: ESTIMATE)
            chan = TJ["tendon_row"] * TJ["big_toe_d"] * s       # mm, channel offset from the MTP axis (0.30 x toe depth, toe_joint.scad)
            mu, bend = 0.075, math.pi / 2                       # sheath friction: SCALE.md assumed mu 0.05-0.1 (midpoint), bend shin->forefoot 90 deg ESTIMATE
            eff = math.exp(-mu * bend)
            gap = 0.2                                           # mm line-vs-sheath lost motion per rad of sheath bend (firmware/NOTES.md SHEATH_GAP_MM)
            SERVOS["TOE1"] = dict(name="TOE1 (1 x STS3032 via tendon)", mass_g=0.0, dims_mm=(0, 0, 0),
                                  stall_nm=sts["stall_nm"] * chan / spool_r * eff, noload_rpm=sts["noload_rpm"] * spool_r / chan,
                                  cont_nm=sts["cont_nm"] * chan / spool_r * eff, rail_v=6.0, url=sts["url"],
                                  basis=f"STS3032 datasheet (4.5 kg.cm stall, 111 rpm, 1.5 kg.cm rated at 6 V) x channel {chan:.2f} mm / spool {spool_r} mm "
                                        f"x sheath efficiency exp(-{mu} x {bend:.2f} rad) = {eff:.3f}")
            meta_toe = dict(spool_r_mm=spool_r, channel_mm=chan, sheath_mu=mu, sheath_bend_rad=bend, efficiency=eff,
                            sheath_gap_mm=gap, coupling_rad_per_rad=gap / chan, tendon=dict(TOE_TENDON),
                            note="ankle pitch / roll bend the toe sheaths; each radian of bend shifts the line by the sheath gap, "
                                 "moving the toe by gap / channel rad per rad (toward extension: sign ESTIMATE, set by bench B4) "
                                 "unless the spool command is compensated with the measured ankle angles (as firmware/NOTES.md does for the hand)")
        for i in range(5):
            # big toe (i = 0) on the medial side: toward the midline, i.e. -y on the left foot (sg = +1) and +y on the right.
            # (Before Dec 10 2026 the sign was flipped and put the big toe on the lateral side; Jade, walk-mode round 3.)
            yi = sg * (xc[i] - fw0 / 2) * s
            tl = lens[i] * s
            toe = add(f"{side}_toe{i + 1}", (mtp_x, yi, mtp_z), ft, J(f"{side}_toe{i + 1}", (0, 1, 0), -exts[i], flexs[i], "TOE1", "toe"))
            toe.col = [dict(type="box", size=(tl / 2, widths[i] * s / 2, TJ["big_toe_d"] * s / 2), pos=(tl / 2, 0, 0))]
            toe.env, toe.env_c = (tl, widths[i] * s, TJ["big_toe_d"] * s), (tl / 2, 0, 0)
            toe.struct_g = 3.75 * s ** 3 * B.RESIN * widths[i] * lens[i] / (widths[0] * lens[0] + 4 * widths[1] * lens[1])
        # --- arm
        sp = add(f"{side}_shoulder_pitch", (0, sg * ys, torso_h), pelvis, J(f"{side}_shoulder_pitch", (0, 1, 0), -ROM["sh_flex"], ROM["sh_ext"], "MX-64AT", "shoulder_pitch"))
        sr = add(f"{side}_shoulder_roll", (0, 0, 0), sp, J(f"{side}_shoulder_roll", (1, 0, 0), -(ROM["sh_add"] if sg > 0 else ROM["sh_abd"]),
                 (ROM["sh_abd"] if sg > 0 else ROM["sh_add"]), "MX-64AT", "shoulder_roll"))
        ua = add(f"{side}_upper_arm", (0, 0, 0), sr, J(f"{side}_shoulder_yaw", (0, 0, 1),
                 -(ROM["sh_ir"] if sg > 0 else ROM["sh_er"]), (ROM["sh_er"] if sg > 0 else ROM["sh_ir"]), "XM430-W350-T", "shoulder_yaw"))
        # shoulder yaw about +z: on the left arm + turns the forearm outward (external rotation), on the right inward;
        # the range was the same on both sides, so the left was mirrored (joint-stops job flag; fixed step 5)
        FL = AW.forearm_link(size) if FOREARM_LONG else L          # forearm link, elbow pivot to wrist axis, mm (the upper arm stays L)
        fa = add(f"{side}_forearm", (0, 0, -L), ua, J(f"{side}_elbow", (0, 1, 0), -ROM["elbow_flex"], 0, ELBOW_SERVO, "elbow"))
        wa = add(f"{side}_wrist_a", (0, 0, -FL), fa, J(f"{side}_forearm_roll", (0, 0, 1), -ROM["pron"], ROM["sup"], "STS3032", "forearm_roll"))
        wb = add(f"{side}_wrist_b", (0, 0, 0), wa, J(f"{side}_wrist_flex", (0, 1, 0), -ROM["wrist_flex"], ROM["wrist_ext"], "STS3032", "wrist_flex"))
        hd = add(f"{side}_hand", (0, 0, 0), wb, J(f"{side}_wrist_dev", (1, 0, 0), -ROM["radial"] if sg < 0 else -ROM["ulnar"],
                 ROM["ulnar"] if sg < 0 else ROM["radial"], "STS3032", "wrist_dev"))
        # ---- geometry (collision envelopes, mm)
        th.col = [dict(type="box", size=(bone_d / 2, bone_w / 2, L / 2), pos=(0, 0, -L / 2))]
        th.env, th.env_c = (bone_d, bone_w, L), (0, 0, -L / 2)
        sk.col = [dict(type="box", size=(bar_d / 2, bar_w / 2, L / 2), pos=(0, 0, -L / 2))]
        sk.env, sk.env_c = (bar_d, bar_w, L), (0, 0, -L / 2)
        rear = foot_l - TJ["big_toe_len"] * s                  # heel to MTP axis
        ft.col = [dict(type="box", size=(rear / 2, foot_w / 2, ankle_h / 2),
                       pos=(rear / 2 - ankle_x_from_heel, 0, -ankle_h / 2))]
        ft.env, ft.env_c = (rear, foot_w, ankle_h), (rear / 2 - ankle_x_from_heel, 0, -ankle_h / 2)
        ua.col = [dict(type="box", size=(bar_d / 2, bar_w / 2, L / 2), pos=(0, 0, -L / 2))]
        ua.env, ua.env_c = (bar_d, bar_w, L), (0, 0, -L / 2)
        fa.col = [dict(type="box", size=(bar_d / 2, bar_w / 2, FL / 2), pos=(0, 0, -FL / 2))]
        fa.env, fa.env_c = (bar_d, bar_w, FL), (0, 0, -FL / 2)
        hd.col = [dict(type="box", size=(hand_t / 2, hand_w / 2, hand_l / 2), pos=(0, 0, -hand_l / 2))]
        hd.env, hd.env_c = (hand_t, hand_w, hand_l), (0, 0, -hand_l / 2)
        # printed structure
        fr = v["femur_cm3"] / V.BASE_FEMUR
        th.struct_g = v["femur_cm3"] * B.RESIN
        sk.struct_g = 40.53 * fr * B.RESIN
        ua.struct_g = 40.53 * fr * B.RESIN
        fa.struct_g = 40.53 * fr * B.RESIN * FL / L                  # printed bar at the budget's rate per mm (bom/arm_wrist.py mass_extra_g); skin and sheaths over the added length stay in the budget reconciliation
        ft.struct_g = 10.78 * s ** 3 * B.RESIN                       # forefoot (toes are their own body, one lumped MTP joint per foot)
        hd.struct_g = (19.13 + 27.26) * s ** 3 * B.RESIN              # palm + fingers (lumped)
        for b in (hy, hr, sp, sr):
            b.skin = False

    # ---- pelvis / torso
    torso_w = hip_w
    pelvis.col = [dict(type="box", size=(torso_d / 2, torso_w / 2, torso_h / 2), pos=(0, 0, torso_h / 2))]
    pelvis.env, pelvis.env_c = (torso_d, torso_w, torso_h), (0, 0, torso_h / 2)
    est("torso.box", f"torso collision / mass box {torso_d:.1f} x {torso_w:.1f} x {torso_h:.1f} mm: depth 70 x s (docs/overview/SCALE.md 'assumed'), width = hip width 0.191 H "
        "(shoulder width 0.259 H is wider; arms hang outside the box), pelvis height not drawn (TBD): ESTIMATE")
    # head: neck tilt (servo in torso) -> neck (head-yaw servo) -> head
    neck_z = torso_h + 25.0
    est("head.neck_z", "neck-tilt axis 25 mm above the shoulder line: ESTIMATE (head not drawn)")
    nk = add("neck", (0, 0, neck_z), pelvis, J("neck_tilt", (0, 1, 0), -ROM["neck_ext"], ROM["neck_flex"], "STS3215", "neck_tilt"))
    hdb = add("head", (0, 0, 0), nk, J("head_yaw", (0, 0, 1), -ROM["neck_rot"], ROM["neck_rot"], "STS3032", "head_yaw"))
    apply_soft_limits(size, bodies)
    head_top = H - hip_h                                   # top of head at H above ground
    head_h = head_top - neck_z
    head_d, head_w = 0.11 * H, 0.086 * H
    est("head.box", f"head box {head_d:.0f} x {head_w:.0f} x {head_h:.0f} mm (depth 0.11 H, width 0.086 H are my ESTIMATE; height to the top of H)")
    hdb.col = [dict(type="box", size=(head_d / 2, head_w / 2, head_h / 2), pos=(0, 0, head_h / 2))]
    hdb.env, hdb.env_c = (head_d, head_w, head_h), (0, 0, head_h / 2)
    nk.env, nk.env_c, nk.skin = (30.0, 30.0, 25.0), (0, 0, 12.5), False
    est("neck.box", "neck link carries only the head-yaw servo; 30 x 30 x 25 mm mass box ESTIMATE")

    # ---- small bodies still need a collision-free mass envelope
    for b in bodies:
        if b.env is None:
            if b.name.endswith(("hip_yaw", "hip_roll")):
                b.env, b.env_c = (mxw(), mxw(), 60.0), (0, 0, -20.0)
            elif b.name.endswith(("shoulder_pitch", "shoulder_roll")):
                b.env, b.env_c = (mxw(), mxw(), 60.0), (0, 0, -20.0)
            elif b.name.endswith("ankle"):
                b.env, b.env_c = (45.0, 25.0, 35.0), (0, 0, 0)
            elif b.name.endswith(("wrist_a", "wrist_b")):
                b.env, b.env_c = (23.2, 12.1, 28.5), (0, 0, 0)

    # ================================================================= servo assignment (servo goes on the joint's PARENT body)
    servo_tab = {}
    for b in bodies:
        if b.joint is None:
            continue
        if b.joint["servo"] == "TOE1":
            continue
        sv = SERVOS[b.joint["servo"]]   # (TOE1 skipped above: toe servos sit on the shin, mass added below)
        servo_tab.setdefault(b.joint["servo"], []).append(b.joint["name"])
        pos = b.joint["pos"] or (0, 0, 0)
        # servo origin: at the joint (bar-pocket for the knee); the parent frame has the joint at b.pos
        centre = tuple(b.pos[i] + pos[i] for i in range(3)) if b.joint["pos"] is None else pos
        w, hh, dd = sv["dims_mm"]
        b.parent.items.append((f"servo {sv['name']} ({b.joint['name']})", sv["mass_g"], centre, (dd, w, hh)))
    # extra servos that are not joints in this model
    toe_g = 5 * SERVOS["STS3032"]["mass_g"]
    for side in ("L", "R"):
        nm = f"{side}_shank"
        sh = next(b for b in bodies if b.name == nm)
        sh.items.append(("5 toe servos STS3032 (shin-mounted, tendon-driven toes)", toe_g, (0, 0, -L / 2), (12.1, 23.2, 28.5 * 5)))
    pelvis.items.append(("30 finger servos STS3032 (torso pack; fingers lumped into hands)", 30 * SERVOS["STS3032"]["mass_g"], (0, 0, torso_h * 0.6), None))
    hdb.items.append(("3 face servos STS3032 (2 eyes + jaw)", 3 * SERVOS["STS3032"]["mass_g"], (0, 0, head_h / 2), None))

    # printed hip / shoulder blocks: share of block mass over the 3 bodies of each cluster
    hipv = block_volume_cm3("hip_block")
    shv = block_volume_cm3("shoulder_block")
    if hipv is None or shv is None:
        hipv, shv = V.BLOCK_STACK_CM3, V.BLOCK_STACK_CM3
        est("blocks.fallback", "openscad not available: block volumes fall back to the repo's pre-switch 120.57 cm3")
    for side in ("L", "R"):
        for names, vol in (((f"{side}_hip_yaw", f"{side}_hip_roll", f"{side}_thigh"), hipv),
                           ((f"{side}_shoulder_pitch", f"{side}_shoulder_roll", f"{side}_upper_arm"), shv)):
            for n in names:
                b = next(x for x in bodies if x.name == n)
                b.struct_g += vol * B.RESIN / 3
    est("blocks.split", "each stacked servo block's printed mass is split equally over the three bodies it spans (the block is one part; "
        "its real mass centre is not drawn): ESTIMATE of allocation only; total mass is the repo's (volume x 1.20 g/cm3)")
    est("blocks.hip", f"hip block volume {hipv:.2f} cm3 rendered from the committed cad/hip_block.scad (132.5 mm stack after the switch); "
        f"shoulder block {shv:.2f} cm3. The repo's mass table still counts 4 x 120.57 cm3")

    # ================================================================= lumped mass lines (repo budget, post-switch)
    ls = {n: (lo, hi) for n, lo, hi in V.lines(size)}
    lump = {}
    lump["undrawn structure (pelvis, torso, heels, ankles)"] = rng(*ls["Undrawn structure (guess, x s^3 x wall factor)"])
    lump["torso servo pack mounts, drivers (guess)"] = rng(*ls["Torso servo pack (guess)"])
    lump["ESP32-S3, IMU, signal wiring"] = rng(*ls["ESP32-S3, IMU, signal wiring (guess)"])
    lump["converters, fuses, kill switch, BMS (pre-switch line)"] = rng(*ls["Converters, fuses, kill switch, BMS (guess)"])
    lump["switch: +2 converters 30 g, +2 cut-offs 56 g (SYSTEMS_SPEC s12)"] = 86.0
    lump["SBC module"] = ls["SBC module"][0]
    lump["PCM brick"] = ls["PCM brick"][0]
    lump["battery cells" + (" (+134 g Panther, L/HD)" if size in ("L", "HD") else "")] = rng(*ls["Battery cells"]) + (134.0 if size in ("L", "HD") else 0.0)
    lump["speakers etc. (torso half)"] = rng(*ls["Speakers, eye parts, IR, fan, dock contacts (guess)"]) * 0.5
    est("alloc.speakers", "half of the 'speakers, eye parts, IR, fan, dock contacts' line is put in the head, half in the torso: ESTIMATE")
    head_lump = rng(*ls["Speakers, eye parts, IR, fan, dock contacts (guess)"]) * 0.5
    harness = switch_harness_g(size)
    distributed = {
        "Bowden sheaths": ls["Bowden sheaths (x s)"][0],
        "tendon lines, pins, fasteners": rng(*ls["Tendon lines, pins, fasteners (guess, x s)"]),
        "harness copper (post-switch, SYSTEMS_SPEC s12)": rng(*harness),
        "aluminum heat spreaders": ls["Aluminum heat spreaders"][0],
        "skin snap magnets": ls["Skin snap magnets and discs"][0],
        "knee assist springs, cords, drums": rng(*ls["Knee assist springs, cords, drums x2 (guess)"]),
        "tendon take-up (stepped spools replace these after the switch: not re-estimated)": rng(*ls["Tendon take-up carriers and springs x40 (guess, x s)"]),
    }
    skin_g = ls["Skin"][0]
    est("alloc.distributed", "distributed lines (sheaths, tendon lines, harness, spreaders, snap magnets, knee spring, take-up) are spread over all bodies "
        "in proportion to servo + printed mass of each; skin in proportion to envelope surface area: ESTIMATE of allocation")
    est("alloc.undrawn", "undrawn structure line split 60 % torso / 40 % feet (heels, ankles): ESTIMATE")
    est("alloc.torso_items", "battery, PCM, SBC, converters, ESP32-S3, 30-servo finger pack are lumped at the torso box centre (0.5 x torso height; finger pack at 0.6): ESTIMATE of position")

    def area(b):
        dx, dy, dz = b.env
        return 2 * (dx * dy + dy * dz + dx * dz) / 1e6

    # torso items
    pelvis.lump = []
    torso_lump_g = sum(v_ for k, v_ in lump.items() if not k.startswith("undrawn")) + 0.6 * lump["undrawn structure (pelvis, torso, heels, ankles)"]
    pelvis.items.append(("torso electronics, battery, PCM, SBC (lumped, see meta)", torso_lump_g, (0, 0, torso_h * 0.5), None))
    feet = [b for b in bodies if b.name.endswith("_foot")]
    for f_ in feet:
        f_.items.append(("heel / ankle undrawn structure (40 % split)", 0.4 * lump["undrawn structure (pelvis, torso, heels, ankles)"] / 2, f_.env_c, None))
    hdb.items.append(("speakers etc. (head half)", head_lump, (0, 0, head_h / 2), None))

    # distributed + skin
    base_mass = {b.name: b.struct_g + sum(i[1] for i in b.items) for b in bodies}
    tot_base = sum(base_mass.values())
    tot_dist = sum(distributed.values())
    skin_bodies = [b for b in bodies if b.skin]
    tot_area = sum(area(b) for b in skin_bodies)
    for b in bodies:
        g = tot_dist * base_mass[b.name] / tot_base
        if g > 0:
            b.items.append(("distributed lines (sheaths, harness, spreaders, ...)", g, b.env_c, b.env))
        if b.skin:
            b.items.append(("skin (Dragon Skin 10, area-weighted)", skin_g * area(b) / tot_area, b.env_c, b.env))

    # ---- AK45-10 knee block and rear electronics pod, placed explicitly (sim/sim_mass.py; JAD sim-mass fix 2026-12-10).
    # Before this the model carried the XH540-era knee (165 g servo item, old femur) and put the whole difference to the budget
    # (rear pod, pack, dev kit, electronics, copper) into one torso lump at mid torso height.
    if AK45_MASS:
        thigh_items, shank_items = SM.knee_items(size)
        for side in ("L", "R"):
            thb = next(b for b in bodies if b.name == f"{side}_thigh")
            thb.struct_g -= v["femur_cm3"] * B.RESIN                       # the XH540-era femur (counted with the hip-block thirds above)
            thb.items = [i for i in thb.items if not i[0].endswith(f"({side}_knee)")]   # the 165 g XH540 servo item
            for lab, g_, y_up in thigh_items:
                thb.items.append((f"{lab} ({side} knee)", g_, (0, 0, -L + y_up), None))
            skb = next(b for b in bodies if b.name == f"{side}_shank")
            for lab, g_, y_dn in shank_items:
                skb.items.append((f"{lab} ({side} knee)", g_, (0, 0, -y_dn), None))
        gs = SM.knee_net_g(size)
        spring_can = rng(*SM.KNEE_SPRING_G) + rng(*SM.KNEE_CAN_G)
        for side in ("L", "R"):
            thb = next(b for b in bodies if b.name == f"{side}_thigh")
            thb.items.append((f"stage-1 spring, anchor, CAN transceiver and wire ({side} knee; GUESS, half of the pair)", spring_can / 2, (0, 0, -L + 40.0 * s), None))
        est("alloc.ak45", f"AK45-10 knee block (sim/ak45_knee.py rendered masses and centroids) replaces the XH540 servo item and the old femur: net "
            f"{gs[0]:.0f}-{gs[1]:.0f} g per robot with the spring / CAN GUESS lines (spring and CAN GUESS placed 40 mm x s above the axis: ESTIMATE); "
            "the knee ACTUATOR model (AK45-10: torque, speed, rotor inertia, stage-1 spring) is in the sim since step 5")
    if AK45_MASS:
        # drawn ankle joint (bom/ankle_joint.py): replaces the feet's 40 % share of the undrawn-structure guess and puts the ankle mass where
        # it is drawn (29.5-35.6 mm higher than the sim's lumping). Joint axes are NOT moved (pitch axis height pending Craig): masses only.
        a_items, a_servo_z = SM.ankle_items(size)
        # D9 (Craig 7:53 AM PT, docs/mechanical/ANKLE_JOINT.md 15.1): P's shaft sits SG_CD (35 mm) ahead of the pitch axis, turned end for end, so its body
        # centre moves SG_CD - (SV_L - 2 x SHAFT_FROM_END) = 7.78 mm forward; read from bom/ankle_joint.py, not hardcoded
        AJ = SM.AJ
        P_FWD_MM = AJ.SG_CD - (AJ.SV_L - 2.0 * AJ.SHAFT_FROM_END)
        for side, sg in (("L", 1), ("R", -1)):
            bd = {"shank": next(b for b in bodies if b.name == f"{side}_shank"), "ankle": next(b for b in bodies if b.name == f"{side}_ankle"),
                  "foot": next(b for b in bodies if b.name == f"{side}_foot")}
            bd["foot"].items = [i for i in bd["foot"].items if not i[0].startswith("heel / ankle undrawn structure")]
            for which, lab, g_, x_, y_, z_ in a_items:
                zz = z_ - L if which == "shank" else z_
                bd[which].items.append((f"{lab} ({side} ankle)", g_, (x_, sg * y_, zz), None))
            bd["shank"].items = [(i[0], i[1], (i[2][0] + P_FWD_MM, i[2][1], -L + a_servo_z["pitch"]), i[3]) if i[0].endswith(f"({side}_ankle_pitch)") else i for i in bd["shank"].items]
            bd["ankle"].items = [(i[0], i[1], (i[2][0], i[2][1], a_servo_z["roll"]), i[3]) if i[0].endswith(f"({side}_ankle_roll)") else i for i in bd["ankle"].items]
        est("alloc.ankle", "drawn ankle (bom/ankle_joint.py rendered centroids): fork on the shank, cradle + hardware on the pitch-to-roll body, heel base on the foot, "
            "both STS3250 moved to their drawn heights (pitch servo on the shank side, roll servo on the pitch-to-roll body), the pitch servo also "
            f"{P_FWD_MM:.2f} mm forward (D9, turned end for end beside the stage); replaces the feet's 40 % share of the undrawn-structure guess; "
            "the joint axes stay where they were (pitch axis height pending Craig): ESTIMATE of allocation")
        pod_lo, pod_hi = SM.pod_g(size)
        pg = SM.pod_geometry(size)
        pelvis.items.append(("rear electronics pod (GV200, 2 x EV100, fuse PCB, backup bank, shell, stop electronics)", rng(pod_lo, pod_hi),
                             (pg["x_mm"], 0, pg["z_mm"]), None))
        est("alloc.pod", f"rear pod {rng(pod_lo, pod_hi):.0f} g placed {-pg['x_mm']:.1f} mm aft of the torso mid-depth and {pg['z_mm']:.1f} mm above the hip axis "
            "(bom/power_dist_study.py convention, 375 cm3 bank; pod CAD not drawn: ESTIMATE)")

    # reconcile the total with the sim total (bom/mass_budget.py final() + the AK45-10 knee block, sim/sim_mass.py): the difference
    # (pack, electronics, dev kit, copper beyond what is placed above) is a torso lump (that hardware lives in the torso / pelvis)
    mb = _mass_budget()
    budget = None
    if mb is not None:
        b_lo, b_hi = mb.budget_final(size)
        lo, hi = SM.total_kg(size) if AK45_MASS else (b_lo, b_hi)
        # AK45-10 hip pitch (OPEN_FLAGS E114): sim_mass.total_kg() carries the +254 g per robot (2 x (262 - 135) g, ESTIMATE); the 262 g
        # servo item already sits in the hip_pitch joint geom. With --hip-pitch-servo MX-64AT (or no AK45 mass) the net is taken back out.
        hp = SM.hip_pitch_net_g(size)
        if AK45_MASS and HIP_PITCH_SERVO != "AK45-10":
            lo, hi = lo - hp[0] / 1000.0, hi - hp[1] / 1000.0
        if AK45_MASS and HIP_PITCH_SERVO == "AK45-10":
            est("alloc.hip_pitch_ak45", f"AK45-10 hip pitch (262 g each, vendor) replaces the 135 g MX-64AT: +{hp[0]:.0f} g per robot in the total "
                "(sim/sim_mass.py hip_pitch_net_g; ESTIMATE until the hip block is redrawn for the actuator, for the fabricator)")
        target_g = 1000 * {"low": lo, "high": hi, "mid": 0.5 * (lo + hi)}[mass_case]
        have_g = sum(b.struct_g + sum(i[1] for i in b.items) for b in bodies)
        pelvis.items.append(("budget reconciliation to bom/mass_budget.py final() (torso electrical hardware, pack, dev kit)",
                             target_g - have_g, (0, 0, torso_h * 0.5), None))
        budget = dict(final_kg=[lo, hi], budget_final_kg=[b_lo, b_hi], knee_net_g=list(SM.knee_net_g(size)) if AK45_MASS else None,
                      hip_pitch_net_g=list(SM.hip_pitch_net_g(size)) if (AK45_MASS and HIP_PITCH_SERVO == "AK45-10") else None,
                      target_g=target_g, before_g=have_g, delta_g=target_g - have_g)
        drop = SL.COM_DROP_MM.get(size, 0.0)
        if drop:   # core set in the pelvis: lower the torso electrical lump so the whole-robot CoM drops by `drop` mm
            it = pelvis.items
            k_ = next(i for i, x in enumerate(it) if x[0].startswith("torso electronics"))
            nm, g_, pos_, env_ = it[k_]
            it[k_] = (nm, g_, (pos_[0], pos_[1], pos_[2] - drop * target_g / g_), env_)
            est("alloc.pelvis_core", f"{size}: core set in the pelvis (Craig 2026-12-09 11:09 PM PT), torso electrical lump lowered "
                f"{drop * target_g / g_:.1f} mm for the {drop} mm whole-robot CoM drop of docs/overview/SIZE_LADDER_PROPOSAL.md section 10.1")
        est("alloc.budget", f"total reconciled to the sim total (bom/mass_budget.py final({size}) {b_lo:.2f}-{b_hi:.2f} kg + AK45-10 knee block, drawn ankles and AK45-10 hip pitch) = {lo:.2f}-{hi:.2f} kg ({mass_case}); "
            f"the {target_g - have_g:+.0f} g difference is placed as a torso lump at mid torso height: ESTIMATE placement")
    if ANKLE == "geared":   # pitch AND roll stages: the pitch stage is in the sim total since Craig's 6:31 AM PT pick A1 (sim/sim_mass.py
        # PITCH_STAGE_G), so only the roll stage is added on top here (before: both, which double-counted the pitch stage)
        for b in bodies:
            if b.name.endswith("_shank"):
                b.items.append(("ankle roll stage (docs/mechanical/ANKLE_STAGE.md; the pitch stage is in the sim total)", SV.STAGE_MASS_G, (0, 0, -0.85 * L), None))
        est("ankle_stage", f"geared ankle (pitch and roll): the pitch stage is in the sim total (sim/sim_mass.py); the roll stage, {SV.STAGE_MASS_G:.0f} g "
            "per leg at 0.85 L down the shank (ESTIMATE position), is added on top (an option row, not in the mass model)")
    elif ANKLE == "pitch_geared":
        est("ankle_stage", "Craig 6:31 AM PT ankle picks A1/A3: 2.5:1 stage on the ankle PITCH servo (roll direct, stock STS3250), 30 deg dorsiflexion "
            "hard stop, 28 deg firmware soft limit (firmware/include/joint_limits.h); the stage mass is in the sim total (sim/sim_mass.py)")
    meta = dict(size=size, s=s, H_mm=H, mass_case=mass_case, link_mm=L, mass_budget=budget, hip_width_mm=hip_w, shoulder_width_mm=sh_w,
                torso_height_mm=torso_h, ankle_height_mm=ankle_h, foot_length_mm=foot_l, foot_width_mm=foot_w,
                stance=stance, toe_drive=meta_toe, harness_g_range=harness, hip_block_cm3=hipv, shoulder_block_cm3=shv,
                lump_lines_g=lump, distributed_lines_g=distributed, skin_g=skin_g)
    return bodies, meta


def mxw():
    return SERVOS["MX-64AT"]["dims_mm"][0]


# --------------------------------------------------------------------------- MJCF writer
def fmt(v):
    return " ".join(f"{x:.6g}" for x in v)


def mm3(v):
    return tuple(x * MM for x in v)


# Knee spring assist re-sized for the XH540-W150-T: docs/mechanical/GAIT_GAP_PROPOSAL.md section 9.4 (option I, approved by Craig
# 2026-12-09 22:17 PT; read from the gait-gap working copy, not yet on main when this was written). Constant-radius
# cord drum, torque = r (F0 + k r theta) opposing flexion; k = 0.2 N/mm is the repo's ASSUMED rate (spring part TBD).
KNEE_ASSIST = {  # size: (drum radius mm, preload at a straight knee N)
    "S": (8.8, 39.4), "M": (10.1, 34.2), "L": (11.4, 30.3), "HD": (14.3, 24.0), **SL.KNEE_ASSIST}
KNEE_ASSIST_RATE_N_MM = 0.2
KNEE_ASSIST_ON = True


def ak45_stage1(size):
    """(drum radius mm, stage-1 torque at the stance N.m) of the applied AK45-10 block, read from sim/ak45_knee.py when the
    model is built (CAD drum radius, Jade's-call spring pick: 0.45 / 0.85 / 1.25 / 1.25 / 1.25 / 1.25 N.m at
    S / HD-S / M / HD-M / L / HD on main 00da7c0)."""
    sys.path.insert(0, os.path.join(REPO, "bom"))
    import ak45_knee as AKK
    return AKK.CAD[size]["r"], AKK.pick_ta(size)


def knee_spring_attr(meta, jname):
    """MuJoCo joint spring: tau = -stiffness (q - springref). With q = knee flexion (rad, +), r (F0 + k r q) gives
    stiffness = k r^2 and springref = -F0 / (k r). AK45-10 knee: stage 1 = ta at the stance flexion q_st, rising at
    k r^2, so springref = q_st - ta / (k r^2). Stage 2 (past the engagement angle) is not modelled (not reached here)."""
    if not (KNEE_ASSIST_ON and jname.endswith("_knee")):
        return ""
    if KNEE_SERVO == "AK45-10":
        r_mm, ta = ak45_stage1(meta["size"])
        r = r_mm / 1000.0
        k = KNEE_ASSIST_RATE_N_MM * 1000.0
        q_st = abs(meta["stance"]["q_knee"])
        return f' stiffness="{k * r * r:.6g}" springref="{q_st - ta / (k * r * r):.6g}"'
    r_mm, f0 = KNEE_ASSIST[meta["size"]]
    r = r_mm / 1000.0
    k = KNEE_ASSIST_RATE_N_MM * 1000.0
    return f' stiffness="{k * r * r:.6g}" springref="{-f0 / (k * r):.6g}"'


def write_mjcf(bodies, meta, path, kp_rad=0.10, kv_ratio=0.06, armature=0.0):
    out = []
    w = out.append
    w(f'<mujoco model="unit1_{meta["size"]}">')
    w("  <!-- GENERATED by sim/mujoco/build_model.py: do not edit. Metres, kg, radians. See unit1_*.meta.json for sources / ESTIMATEs. -->")
    w('  <compiler angle="radian" autolimits="true" inertiafromgeom="auto"/>')
    w('  <option timestep="0.001" integrator="implicitfast" cone="elliptic" impratio="10" gravity="0 0 -9.80665"/>')
    w("  <default>")
    w('    <geom contype="2" conaffinity="1" friction="1 0.005 0.0001" rgba="0.55 0.57 0.6 1"/>')
    w('    <joint damping="0.0"/>')
    w("  </default>")
    w("  <visual><global offwidth=\"1280\" offheight=\"960\"/><headlight ambient=\"0.4 0.4 0.4\"/></visual>")
    w("  <worldbody>")
    w('    <geom name="floor" type="plane" size="2 2 0.05" contype="1" conaffinity="2" rgba="0.82 0.82 0.80 1"/>')
    w('    <light pos="0.5 -1 2" dir="-0.2 0.4 -1" diffuse="0.8 0.8 0.8"/>')
    acts = []

    def emit(b, ind):
        pad = "  " * ind
        pos = mm3(b.pos)
        w(f'{pad}<body name="{b.name}" pos="{fmt(pos)}">')
        if b.name == "pelvis":
            w(f'{pad}  <freejoint name="root"/>')
        if b.joint:
            j = b.joint
            sv = SERVOS[j["servo"]]
            armature_ = armature + (SV.AK45_ARMATURE if j["servo"] == "AK45-10" else 0.0)
            stall = sv["stall_nm"]
            kp = stall / kp_rad
            backlash, enc_backlash, enc_ratio = 0.0, 0.0, 1.0
            skey = j["servo"]
            if j["group"] in ("ankle_pitch", "ankle_roll") and ANKLE != "ideal":
                # step 3: ankle actuator realism (rotor inertia, gear backlash); same output stiffness and damping in
                # both variants (the servo P / D registers are set so the closed-loop output impedance is unchanged)
                if ANKLE == "geared" or (ANKLE == "pitch_geared" and j["group"] == "ankle_pitch"):
                    skey = "STS3250-G2.5"
                    sv = SERVOS[skey]
                    n_ = sv["ratio"]
                    stall = sv["stall_nm"] * STAGE_EFF / SV.STAGE_EFF
                    armature_ = armature + SV.STS3250_OUT_ARMATURE * n_ ** 2 + SV.STAGE_ARMATURE
                    backlash = math.radians(SV.STS3250_BACKLASH_DEG / n_ + STAGE_BACKLASH_DEG)
                    enc_backlash = math.radians(STAGE_BACKLASH_DEG)
                    enc_ratio = n_
                else:
                    armature_ = armature + SV.STS3250_OUT_ARMATURE
                    backlash = math.radians(SV.STS3250_BACKLASH_DEG)
            # the servo's velocity feedback (kv) is written as implicit joint damping for numerical stability on the
            # light distal links; harness.py adds kv * qd_ref as feed-forward so tracking is unaffected
            w(f'{pad}  <joint name="{j["name"]}" type="hinge" axis="{fmt(j["axis"])}" range="{math.radians(j["lo"]):.6g} {math.radians(j["hi"]):.6g}" '
              f'armature="{armature_}" damping="{kp * kv_ratio:.6g}"{knee_spring_attr(meta, j["name"])}/>')
            acts.append((j["name"], skey, j["group"], stall, kp, kp * kv_ratio,
                         sv["noload_rpm"] * 2 * math.pi / 60, backlash, enc_backlash, enc_ratio))
        for k, g in enumerate(b.col):
            sz = mm3(g["size"])
            w(f'{pad}  <geom name="{b.name}_col{k}" type="box" size="{fmt(sz)}" pos="{fmt(mm3(g["pos"]))}" mass="1e-6"/>')
        # mass items (non-colliding)
        if b.struct_g > 0 and b.env:
            dx, dy, dz = b.env
            w(f'{pad}  <geom name="{b.name}_struct" type="box" size="{fmt(mm3((dx/2, dy/2, dz/2)))}" pos="{fmt(mm3(b.env_c))}" '
              f'mass="{b.struct_g/1000:.6g}" contype="0" conaffinity="0" group="3" rgba="0.3 0.5 0.8 0.3"/>')
        for n, (label, g, c, dims) in enumerate(b.items):
            d = dims if dims else (b.env or (20, 20, 20))
            d = tuple(min(max(x, 1.0), 400.0) for x in d)
            w(f'{pad}  <geom name="{b.name}_m{n}" type="box" size="{fmt(mm3((d[0]/2, d[1]/2, d[2]/2)))}" pos="{fmt(mm3(c))}" '
              f'mass="{g/1000:.6g}" contype="0" conaffinity="0" group="3" rgba="0.8 0.4 0.2 0.25"/>')
        for ch in b.children:
            emit(ch, ind + 1)
        w(f"{pad}</body>")

    pelvis = bodies[0]
    emit(pelvis, 2)
    w("  </worldbody>")
    w("  <actuator>")
    for name, sv, grp, stall, kp, kv, w0, *_ in acts:
        # torque motor; the PD law and the torque-speed limit are applied in harness.py (servo model)
        w(f'    <motor name="{name}_act" joint="{name}" gear="1" ctrlrange="{-stall:.6g} {stall:.6g}"/>')
    w("  </actuator>")
    w("</mujoco>")
    open(path, "w").write("\n".join(out) + "\n")
    return acts


def ankle_soft_limits():
    """The firmware ankle soft limits (firmware/include/joint_limits.h, Craig 6:31 AM PT pick A3), for the controller:
    meta ankle_soft_lo_deg is the dorsiflexion soft limit (negative), applied by dcm_walk.adopt_foot_pads."""
    src = open(os.path.join(HERE, "..", "..", "firmware", "include", "joint_limits.h"), encoding="utf-8").read()
    m = re.search(r"ANKLE_PITCH_SOFT_DEG\[2\]\s*=\s*\{\s*(-?[\d.]+)f?\s*,\s*(-?[\d.]+)f?\s*\}", src)
    if not m:
        return {}
    lo, hi = float(m.group(1)), float(m.group(2))
    return dict(ankle_soft_lo_deg=lo, ankle_soft_hi_deg=hi)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", default="M", choices=list(V.VARIANTS))
    ap.add_argument("--mass-case", default="mid", choices=["low", "mid", "high"])
    ap.add_argument("--out", default=HERE)
    ap.add_argument("--kp-rad", type=float, default=0.05, help="position error (rad) at which an actuator reaches stall torque: ESTIMATE gain")
    ap.add_argument("--kv-ratio", type=float, default=0.015, help="kv = kp x this (s): ESTIMATE damping; it is implicit joint damping outside the torque clip, so a large value caps joint speed at about stall/kv (0.12 capped every joint near 0.8 rad/s and made walking fail)")
    ap.add_argument("--armature", type=float, default=0.0)
    ap.add_argument("--no-knee-assist", action="store_true")
    ap.add_argument("--stance", default="trim", choices=["config", "trim"], help="config.h stance or the option-I trim (GAIT_GAP_PROPOSAL s9.5)")
    ap.add_argument("--tag", default="", help="suffix for the output file names (studies)")
    ap.add_argument("--knee-servo", default=KNEE_SERVO, choices=["AK45-10", "XH540-W150-T", "XM540-W270-T"])
    ap.add_argument("--hip-pitch-servo", default=HIP_PITCH_SERVO, choices=["AK45-10", "MX-64AT"],
                    help="hip pitch actuator (AK45-10 of record since 2026-12-11 9:59 PM PT; MX-64AT rebuilds the walk results on file)")
    ap.add_argument("--no-ak45-mass", action="store_true", help="previous mass model: bom/mass_budget.py final() only (XH540-era knee, whole difference in one torso lump)")
    ap.add_argument("--ankle", default="pitch_geared", choices=["ideal", "stock", "geared", "pitch_geared", "serial_sts3250", "rsu_j6248p"],
                    help="ankle actuator: ideal STS3250 (steps 1-2), stock STS3250 with rotor inertia and backlash, or geared STS3250 + 2.5:1 (step 3); "
                         "serial_sts3250 = pitch_geared (the pass-8 ankle); rsu_j6248p = the parallel DM-J6248P-2EC RSU ankle (sim/mujoco/rsu_ankle.py: "
                         "coupled J^-T limits, +-25 deg stops, reflected armature, motor mass on the shank; Craig 4:21 PM PT Dec 11)")
    ap.add_argument("--rsu-ratings", default="serial", choices=["serial", "rsu"],
                    help="rsu_j6248p only: the ankle ratings the controller reads from the meta (serial = firmware unchanged)")
    ap.add_argument("--stage-eff", type=float, default=SV.STAGE_EFF, help="geared ankle: stage efficiency (sensitivity)")
    ap.add_argument("--stage-backlash-deg", type=float, default=SV.STAGE_BACKLASH_DEG, help="geared ankle: stage backlash (sensitivity)")
    ap.add_argument("--toe-anchor", default="foot", choices=["foot", "shin"], help="toe tendon sheath anchor (shin = redesign, crosses the ankle)")
    ap.add_argument("--toe-r-ankle-mm", type=float, default=0.0, help="shin anchor: tendon moment arm about the ankle pitch axis (mm)")
    ap.add_argument("--toe-anchor-mm", type=float, default=None, help="shin anchor: anchor height above the ankle axis (mm; recorded)")
    ap.add_argument("--toe-series-k", type=float, default=0.0, help="series spring in each toe line (N/mm, 0 = rigid)")
    ap.add_argument("--toe-share", type=float, default=0.0, help="shin anchor: fraction of the ankle sagittal moment routed via the tendons")
    a = ap.parse_args()
    globals()["TOE_TENDON"] = dict(anchor=a.toe_anchor, anchor_mm_above_ankle=a.toe_anchor_mm, r_ankle_mm=a.toe_r_ankle_mm,
                                   series_k_n_per_mm=a.toe_series_k, share=a.toe_share)
    ankle_model = a.ankle
    globals()["ANKLE"] = "pitch_geared" if a.ankle in ("serial_sts3250", "rsu_j6248p") else a.ankle
    globals()["AK45_MASS"] = not a.no_ak45_mass
    globals()["STAGE_EFF"] = a.stage_eff
    globals()["STAGE_BACKLASH_DEG"] = a.stage_backlash_deg
    globals()["KNEE_SERVO"] = a.knee_servo
    globals()["HIP_PITCH_SERVO"] = a.hip_pitch_servo
    globals()["KNEE_ASSIST_ON"] = not a.no_knee_assist
    globals()["STANCE_MODE"] = a.stance
    bodies, meta = build(a.size, a.mass_case)
    suffix = "" if a.mass_case == "mid" else f"_{a.mass_case}"
    xml = os.path.join(a.out, f"unit1_{a.size}{suffix}{a.tag}.xml")
    acts = write_mjcf(bodies, meta, xml, a.kp_rad, a.kv_ratio, a.armature)
    est("gains", f"actuator kp = stall torque / {a.kp_rad} rad, kv = kp x {a.kv_ratio} s: ESTIMATE tuning, not servo firmware gains; torque-speed limit: linear DC-motor line from stall to no-load speed (harness.py), braking torque capped at stall: ESTIMATE of the curve shape")
    est("armature", f"joint armature (rotor inertia) {a.armature}: TBD, ROBOTIS publishes moment-of-inertia PDFs, not read")
    est("friction", "foot-floor friction coefficient 1.0 (MuJoCo default): ESTIMATE; sole material not selected")
    est("joint_limits", "joint ranges are the AAOS human normal ROM the repo cites (goniometer.io); the robot's real mechanical stops are not in the repo: TBD")
    est("fingers_toes", "fingers lumped into the hand body (no finger joints); 10 toes modelled (5 per foot, own MTP joint each, CAD ROM and widths / lengths from cad/toe_joint.scad and cad/forefoot.scad), driven by one STS3032 each through a tendon (TOE1 in servos.py: joint torque and speed through the 5 mm spool / 2.7 mm channel ratio, sheath friction ignored = optimistic); toe PIP / DIP not modelled (not used in V1 per the CAD); finger and toe servo mass sits in the torso pack and shanks as in the repo")
    if KNEE_ASSIST_ON and KNEE_SERVO == "AK45-10":
        r_mm, ta = ak45_stage1(a.size)
        est("knee_spring", f"AK45-10 knee stage-1 assist (sim/ak45_knee.py, read at build time): drum r {r_mm} mm, {ta} N.m at the stance "
            f"flexion, rate 0.2 N/mm ASSUMED (spring part TBD); stage 2 not modelled. Knee actuator AK45-10: 7 N.m peak, 2.5 N.m rated, "
            f"{SERVOS['AK45-10']['noload_rpm']:.1f} rpm no-load at 22.2 V (linear line, ESTIMATE), reflected rotor {SV.AK45_ARMATURE:.2e} kg.m^2")
    elif KNEE_ASSIST_ON:
        est("knee_spring", "knee spring assist modelled per docs/mechanical/GAIT_GAP_PROPOSAL.md section 9.4 (XH540 re-size): r (F0 + k r theta) with k = 0.2 N/mm ASSUMED (spring part TBD); 0.346 N.m at a straight knee, 0.371 N.m at 68 deg (M)")
    else:
        est("no_spring", "knee passive spring assist not modelled (--no-knee-assist): servo carries the whole load")
    est("self_collision", "no self-collision (robot geoms collide only with the floor)")
    est("servo_boxes", "servo mass boxes use datasheet W x H x D at the joint origin (knee: femur pocket position from CAD); orientation / offset from the true axis not drawn: ESTIMATE")
    est("neck", "neck tilt (STS3215, SYSTEMS_SPEC s10) and head yaw (STS3032) both modelled; head yaw is placed above neck tilt: ESTIMATE of order")
    meta.update(actuators=[dict(joint=n, servo=s_, group=g, stall_nm=st, kp=kp, kv=kv, noload_rad_s=w0, backlash_rad=bl,
                                enc_backlash_rad=ebl, enc_ratio=er) for n, s_, g, st, kp, kv, w0, bl, ebl, er in acts],
                ankle=ANKLE, **ankle_soft_limits(),
                servos=SERVOS, estimates=ESTIMATES, gains=dict(kp_rad=a.kp_rad, kv_ratio=a.kv_ratio, armature=a.armature))
    body_mass = {b.name: (b.struct_g + sum(i[1] for i in b.items)) / 1000 for b in bodies}
    meta["body_mass_kg"] = body_mass
    meta["total_mass_kg_input"] = sum(body_mass.values())
    json.dump(meta, open(xml.replace(".xml", ".meta.json"), "w"), indent=1, default=str)
    if ankle_model == "rsu_j6248p":   # the RSU ankle is a conversion of the serial two-hinge model (same file names)
        sys.path.insert(0, HERE)
        import rsu_ankle
        info = rsu_ankle.convert(xml, a.size, xml, ratings=a.rsu_ratings)
        print(f"  RSU ankle: +{info['added_kg']:.3f} kg, stops +-{rsu_ankle.STOP_DEG:.0f} deg; run with rsu_ankle.install(robot)")
    print(f"wrote {xml}\n  input mass total {meta['total_mass_kg_input']:.3f} kg ({a.mass_case}); {len(acts)} actuators")


if __name__ == "__main__":
    main()
