"""Unit-1 joint stops: hard (physical) and soft (firmware) stops for the joints that used AAOS stand-in ranges.

    python sim/joint_stops.py --size M            print the table
    python sim/joint_stops.py --size M --write    write docs/joint_stops_<size>.json (and the inertia-based impact
                                                  estimates when the MuJoCo package is importable)

Joints: hip pitch / roll / yaw, ankle pitch / roll, shoulder pitch / roll / yaw, elbow, forearm roll, wrist flex /
deviation, neck tilt, head yaw. The knee (cad/femur_knee.scad, 0-135 deg), toes (cad/toe_joint.scad) and hands
(cad/finger_joint.scad, firmware/include/hand_config.h) already have CAD stops and are not changed here.

Method (planar, the same point-sampled signed-distance sweep as sim/unit1_sim.py): each joint is swept in its plane of
motion with the neighbouring joints at zero; the moving link and the parent obstacles are rectangles taken from the
committed CAD where it is drawn (femur bar and knee servo, knee-assist anchor, pelvis bay, forefoot, palm, servo
envelopes) and from the sim layout (cad/dock.scad body ratios via sim/mujoco/build_model.py) where it is not.
Two clearances are checked at every angle: bare frame >= 0.5 mm (docs/DIMENSION_SHEET.md section 4a, Formlabs) and
skin-on: both skins (3 mm Standard, Craig-approved; 5 mm Heavy at HD, HD-S, HD-M) may touch and compress to half their
thickness (Dragon Skin 10, Shore 10A; Jade's call), i.e. bare-geometry clearance >= one skin thickness.

Stop rule (Jade's call for Craig's review, docs/DECISIONS.md):
  soft  = firmware limit  = min(target, skin-on contact, bare contact - 5)
  bumper first contact    = soft + 2 deg
  hard  = rigid stop      = soft + 5 deg      (the 5 deg buffer of sim/unit1_sim.py ANGLE_BUFFER_DEG)
Undrawn clevis joints (elbow, wrist, ankle) report the setback the undrawn bracket must have so the hard stop is
reachable (same requirement form as the knee's 31.5 mm in docs/SIM_RESULTS.md section 4).
Pose-dependent clashes (leg vs leg, arm vs torso when another joint moves) are firmware coupled limits, not hard stops.
Every layout number that is not in the CAD is labelled ESTIMATE in LAYOUT_NOTES.
"""
import argparse
import json
import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "mujoco"))
import variants as V  # noqa: E402
from servos import SERVOS  # noqa: E402
from unit1_sim import scad_params, ANGLE_BUFFER_DEG  # noqa: E402

FK = scad_params("femur_knee.scad")
TJ = scad_params("toe_joint.scad")
FF = scad_params("forefoot.scad")
PA = scad_params("palm.scad")
KA = scad_params("knee_assist.scad")
DX = scad_params("dxl_servos.scad")

BARE_GAP = 0.5          # mm, docs/DIMENSION_SHEET.md 4a
SKIN_COMPRESS = 0.5     # skin-on limit: the two skins may touch and compress to half (Dragon Skin 10, Shore 10A; Jade's call)
SKIN = 3.0              # mm, body skin (docs/SCALE.md, Craig-approved 3 mm body / 5 mm load patches)
BUFFER = ANGLE_BUFFER_DEG   # 5 deg, soft -> hard
BUMPER_FIRST = 2.0      # deg past soft where the elastomer is first touched
STEP = 0.25             # deg sweep step
SOLE_MIN = 6.0          # mm x s, thinnest foot floor under the ankle knuckle (ESTIMATE, Jade's call)

# AAOS stand-in targets (sim/mujoco/build_model.py ROM, docs/SCALE.md cites goniometer.io)
AAOS = dict(hip_flex=120, hip_ext=30, hip_abd=45, hip_add=30, hip_rot=45, ankle_dorsi=20, ankle_plantar=50,
            ankle_inv=35, ankle_ev=15, sh_flex=180, sh_ext=60, sh_abd=180, sh_add=40, sh_er=90, sh_ir=70, elbow_flex=150,
            pron=80, sup=80, wrist_flex=80, wrist_ext=70, radial=20, ulnar=30, neck_flex=45, neck_ext=45, neck_rot=60)

LAYOUT_NOTES = []


def note(tag, text):
    LAYOUT_NOTES.append((tag, text))


def pelvis_bay_rows():
    src = open(os.path.join(REPO, "cad", "pelvis_bay.scad"), encoding="utf-8").read()
    m = re.search(r"VARIANTS\s*=\s*\[(.*?)\];", src, re.S)
    rows = re.findall(r'\["([\w-]+)",\s*([\d.]+),\s*([\d.]+),\s*([\d.]+),\s*([\d.]+)\]', m.group(1))
    return {r[0]: dict(s=float(r[1]), H=float(r[2]), wall_k=float(r[3]), bay_h=float(r[4])) for r in rows}


# ------------------------------------------------------------------ geometry helpers (2D, mm, degrees)
def rect_pts(a0, a1, b0, b1, step=0.25):
    a = np.arange(a0, a1 + 1e-9, step)
    b = np.arange(b0, b1 + 1e-9, step)
    return np.vstack([np.c_[a, np.full_like(a, b0)], np.c_[a, np.full_like(a, b1)],
                      np.c_[np.full_like(b, a0), b], np.c_[np.full_like(b, a1), b]])


def rotate(p, deg, c=(0.0, 0.0)):
    t = math.radians(deg)
    q = np.asarray(p, float) - c
    return np.c_[q[:, 0] * math.cos(t) - q[:, 1] * math.sin(t), q[:, 0] * math.sin(t) + q[:, 1] * math.cos(t)] + c


def sdf_box(p, box):
    """Signed distance from points p to an axis-aligned rectangle (a0, a1, b0, b1); positive outside."""
    a0, a1, b0, b1 = box
    ca, cb, ha, hb = (a0 + a1) / 2, (b0 + b1) / 2, (a1 - a0) / 2, (b1 - b0) / 2
    d = np.abs(p - (ca, cb)) - (ha, hb)
    out = np.hypot(np.maximum(d[:, 0], 0), np.maximum(d[:, 1], 0))
    return out + np.minimum(np.maximum(d[:, 0], d[:, 1]), 0)


def clearance(child, obstacles):
    if not obstacles:
        return math.inf
    return float(min(np.min(sdf_box(child, o)) for o in obstacles))


def sweep(child, obstacles, sign, max_deg, need, centre=(0.0, 0.0)):
    """First angle (deg, >= 0) in direction sign where clearance < need; None if none up to max_deg."""
    for th in np.arange(0.0, max_deg + 1e-9, STEP):
        if clearance(rotate(child, sign * th, centre), obstacles) < need - 1e-9:
            return float(th)
    return None


def limits(target, bare, skin):
    """Apply the stop rule. bare / skin = first angle with bare gap < 0.5 mm / skin overlap (None = no contact)."""
    cand = [(target, "target (AAOS human range)")]
    if skin is not None:
        cand.append((skin, "skin-on contact"))
    if bare is not None:
        cand.append((bare - BUFFER, "bare-frame contact - 5 deg"))
    soft, why = min(cand, key=lambda c: c[0])
    soft = math.floor(soft * 2 + 1e-9) / 2          # 0.5 deg grid, rounded toward safe
    return dict(soft=soft, bumper=soft + BUMPER_FIRST, hard=soft + BUFFER, bare_contact=bare, skin_contact=skin,
                target=target, binding=why)


def clevis_setback(h_prox, p_ext, child_box_fn, angles, need, e_max=120.0):
    """Smallest setback e (0.25 mm steps) for which a child built by child_box_fn(e) keeps clearance >= need
    against the parent bar end (|a| <= h_prox, b >= -p_ext) at every angle up to each signed angle in angles."""
    parent = [(-h_prox, h_prox, -p_ext, 1000.0)]
    for e in np.arange(0.0, e_max, 0.25):
        child = child_box_fn(e)
        ok = True
        for ang in angles:
            sign = 1 if ang > 0 else -1
            c = sweep(child, parent, sign, abs(ang), need)
            if c is not None:
                ok = False
                break
        if ok:
            return float(e)
    return None


# ------------------------------------------------------------------ size layout
# HD-S / HD-M (docs/SIZE_LADDER_PROPOSAL.md, Craig-approved sizes): not in sim/variants.py or cad/pelvis_bay.scad yet, so
# their s, H, wall_k and core-set bay height are copied here (bay: HD-S 123.1 mm with the 6S1P pack, docs/POWER_6S.md and
# SIZE_LADDER_PROPOSAL.md section 11.3; HD-M 131.5 mm, section 10).
EXTRA_SIZES = {"HD-S": dict(s=1.075, wall_k=1.5, H=483, bay_h=123.1, skin="Heavy"),
               "HD-M": dict(s=1.225, wall_k=1.5, H=550, bay_h=131.5, skin="Heavy")}
SIZES = ["S", "HD-S", "M", "HD-M", "L", "HD"]
# skin per class: Standard = the Craig-approved 3 mm body skin; Heavy = 5.0 mm (sim/variants.py SKIN_CLASSES)
SKIN_BY_CLASS = {"Standard": 3.0, "Heavy": V.SKIN_CLASSES["Heavy"]}


def size_row(size):
    if size in V.VARIANTS:
        v = dict(V.VARIANTS[size])
        v["bay_h"] = pelvis_bay_rows()[size]["bay_h"]
        return v
    return dict(EXTRA_SIZES[size])


def layout(size):
    v = size_row(size)
    s, k, H = v["s"], v["wall_k"], float(v["H"])
    bay = dict(bay_h=v["bay_h"])
    g = dict(size=size, s=s, wall_k=k, H=H, skin=SKIN_BY_CLASS[v["skin"]])
    g["L"] = 110.0 * s
    g["hip_w"] = 0.191 * H
    g["hip_y"] = g["hip_w"] / 2
    g["sh_y"] = 0.259 * H / 2
    g["torso_h"] = 0.288 * H
    g["torso_d"] = 70.0 * s
    g["hip_h"] = 0.530 * H
    g["ankle_h"] = g["hip_h"] - 2 * g["L"]
    g["foot_l"] = 0.152 * H
    g["heel"] = 0.20 * g["foot_l"]
    g["toe_len"] = TJ["big_toe_len"] * s
    g["foot_w"] = (FF["big_toe_w"] + 4 * FF["lesser_toe_w"] + 6 * FF["forefoot_arm"] + 10 * FF["part_clearance"]) * s   # forefoot.scad width budget
    # femur (cad/unit1_master.scad)
    g["bone_w"] = (DX["mx64_w"] + 2 * DX["dxl_clearance"]) + 2 * 3.4 * s * k
    g["bone_d"] = 22.0 * s * (1 + (k - 1) / 2)
    # tibia / upper arm / forearm bar: old-femur section 31 x 22 x s (build_model.py)
    g["bar_w"], g["bar_d"] = 31.0 * s, 22.0 * s
    g["p_ext"] = 10.0 * s                       # pivot 10 s from the bar end (femur_knee.scad / unit1_master.scad)
    # pelvis bay (cad/pelvis_bay.scad): outer shell
    wall = 2.0 * k
    g["bay_wall"] = wall
    g["bay_x"] = 35.0 * s + wall
    g["bay_y"] = g["hip_y"] + wall
    g["bay_h"] = bay["bay_h"]
    # hip pitch axis below the bay's outer floor: MX-64 half width + pocket wall + clearance (ESTIMATE, Jade's call)
    g["hip_drop"] = DX["mx64_w"] / 2 + DX["dxl_wall"] + DX["dxl_clearance"]
    g["bay_top"] = g["hip_drop"] + wall + g["bay_h"]
    # knee servo (XH540, X540 case) proud of the femur's posterior face
    g["knee_srv_proud"] = DX["xm540_d"] - FK["servo_pocket_d"]
    g["knee_srv_u"] = (g["p_ext"] + 15.0 * s, g["p_ext"] + 15.0 * s + (FK["servo_body_l"] + 2 * FK["servo_clearance"]))
    # knee-assist anchor on the femur's front face (cad/knee_assist.scad anchor_l x anchor_h)
    g["anchor_h"] = KA["anchor_h"]
    g["anchor_u"] = (g["L"] - (KA["spring_len"] + 14.0) - 14.0, g["L"] - 14.0)
    # head (build_model.py ESTIMATE): neck axis 25 mm above the shoulder line, box 0.11 H deep x 0.086 H wide
    g["neck_z"] = g["torso_h"] + 25.0
    g["head_d"], g["head_w"] = 0.11 * H, 0.086 * H
    g["head_h"] = (H - g["hip_h"]) - g["neck_z"]
    g["palm_d"] = PA["palm_d"] * s
    g["palm_w"] = (PA["n_fingers"] * PA["finger_w"] + (PA["n_fingers"] - 1) * PA["finger_gap"]) * s
    g["palm_len"] = PA["palm_len"] * s
    return g


def run(size):
    global SKIN
    LAYOUT_NOTES.clear()
    g = layout(size)
    SKIN = g["skin"]
    note("hip_drop", f"hip pitch axis {g['hip_drop']:.1f} mm below the pelvis bay's outer floor (MX-64 half width "
         f"{DX['mx64_w'] / 2:.1f} + pocket wall {DX['dxl_wall']:.1f} + clearance {DX['dxl_clearance']:.1f}): ESTIMATE / Jade's call; "
         "the hip-to-pelvis interface is not drawn (cad/hip_block.scad, cad/pelvis_bay.scad)")
    note("bay_top", f"bay outer top then sits {g['bay_top']:.1f} mm above the hip pitch axis vs the {g['torso_h']:.1f} mm shoulder line "
         f"({g['bay_top'] - g['torso_h']:+.1f} mm)")
    note("thigh_y", f"thigh {g['bone_w']:.2f} mm wide centred on the hip joint (y {g['hip_y']:.2f}); its inner "
         f"{g['bay_y'] - (g['hip_y'] - g['bone_w'] / 2):.1f} mm lies under the bay (the bay is the obstacle for hip pitch)")
    note("knee_servo", f"knee XH540 stands {g['knee_srv_proud']:.1f} mm proud of the femur's POSTERIOR face (ESTIMATE: the "
         "knee-assist anchor is on the front face, cad/knee_assist.scad)")
    note("anchor", f"knee-assist anchor {KA["anchor_h"]:.0f} mm proud on the front face, u {g['anchor_u'][0]:.1f}-{g['anchor_u'][1]:.1f} mm "
         "from the hip axis (position ESTIMATE)")
    note("bars", f"tibia, upper arm and forearm: {g['bar_w']:.2f} x {g['bar_d']:.2f} mm bar (build_model.py, old-femur section x s); "
         f"pivot {g['p_ext']:.2f} mm from the bar end as at the knee")
    note("elbow_servo", "elbow STS3215 proud on the upper arm's posterior (extensor) face: ESTIMATE / Jade's call")
    note("head", f"head box {g['head_d']:.1f} deep x {g['head_w']:.1f} wide from the neck-tilt axis {g['neck_z']:.1f} mm above "
         "the hip axis (build_model.py ESTIMATE; head not drawn)")
    note("shoulder", f"shoulder joint at y {g['sh_y']:.2f} mm (0.259 H / 2), z {g['torso_h']:.1f} mm (0.288 H); upper-arm bar "
         f"setback {g['p_ext']:.2f} mm from the roll axis (ESTIMATE, as the femur)")
    rows = []
    bare, skin = BARE_GAP, SKIN_COMPRESS * 2 * SKIN   # bare-geometry clearance needed: 0.5 mm bare; skin-on = both skins at 50 % compression
    # ---------------- hip pitch: (x fwd, z up), thigh hangs along -z, flexion = +rotation
    hb_bay = [(-g["bay_x"], g["bay_x"], g["hip_drop"], g["bay_top"])]
    hd, u0, u1 = g["bone_d"] / 2, g["p_ext"], g["p_ext"] + g["L"]
    thigh = np.vstack([rect_pts(-hd, hd, -u1, -u0),
                       rect_pts(-hd - g["knee_srv_proud"], -hd, -g["knee_srv_u"][1], -g["knee_srv_u"][0]),
                       rect_pts(hd, hd + g["anchor_h"], -g["anchor_u"][1], -g["anchor_u"][0])])
    fl_b, fl_s = sweep(thigh, hb_bay, +1, 150, bare), sweep(thigh, hb_bay, +1, 150, skin)
    ex_b, ex_s = sweep(thigh, hb_bay, -1, 80, bare), sweep(thigh, hb_bay, -1, 80, skin)
    # squat / kneel: knee at 90 and 135 deg (shank folds back; tibia bar from 31.5 mm to L, + foot block)
    def leg(knee):
        sd = g["bar_d"] / 2
        sh = rect_pts(-sd, sd, -g["L"], -31.5 * g["s"])
        foot = rect_pts(-g["heel"], g["foot_l"] - g["heel"], -g["L"] - g["ankle_h"], -g["L"])
        lower = rotate(np.vstack([sh, foot]), -knee)          # knee flexion folds the shank backward
        return np.vstack([thigh, lower + (0.0, -g["L"])])
    sq90 = sweep(leg(90.0), hb_bay, +1, 150, skin)
    sq135 = sweep(leg(135.0), hb_bay, +1, 150, skin)
    r = limits(AAOS["hip_flex"], fl_b, fl_s)
    r.update(joint="hip_pitch", dir="flexion", sign=-1, servo="MX-64AT", limiter="thigh front face vs pelvis bay front-bottom edge",
             extra=dict(skin_contact_knee90=sq90, skin_contact_knee135=sq135))
    rows.append(r)
    r = limits(AAOS["hip_ext"], ex_b, ex_s)
    r.update(joint="hip_pitch", dir="extension", sign=+1, servo="MX-64AT", limiter="knee servo (posterior) vs pelvis bay rear-bottom edge")
    rows.append(r)
    # ---------------- hip roll: (y lateral, z up) about the hip joint, left leg; abduction = +rotation
    hw = g["bone_w"] / 2
    thigh_c = rect_pts(-hw, hw, -u1, -u0)
    bay_c = [(-g["bay_y"] - g["hip_y"], g["bay_y"] - g["hip_y"], g["hip_drop"], g["bay_top"])]
    ab_b, ab_s = sweep(thigh_c, bay_c, +1, 90, bare), sweep(thigh_c, bay_c, +1, 90, skin)
    ad_b, ad_s = sweep(thigh_c, bay_c, -1, 60, bare), sweep(thigh_c, bay_c, -1, 60, skin)
    other = [(-g["hip_y"] * 2 - hw, -g["hip_y"] * 2 + hw, -u1, -u0)]
    ad_leg_b, ad_leg_s = sweep(thigh_c, other, -1, 60, bare), sweep(thigh_c, other, -1, 60, skin)
    r = limits(AAOS["hip_abd"], ab_b, ab_s)
    r.update(joint="hip_roll", dir="abduction", sign=+1, servo="XM540-W270-T", limiter="none in the chain (thigh top passes below the bay)")
    rows.append(r)
    r = limits(AAOS["hip_add"], ad_b, ad_s)
    r.update(joint="hip_roll", dir="adduction", sign=-1, servo="XM540-W270-T", limiter="none in the chain; the other leg is a firmware coupled limit",
             extra=dict(other_leg_bare=ad_leg_b, other_leg_skin=ad_leg_s))
    rows.append(r)
    # ---------------- hip yaw: plan view; thigh section + knee servo vs the other thigh (coupled only)
    sec = np.vstack([rect_pts(-hd, hd, -hw, hw), rect_pts(-hd - g["knee_srv_proud"], -hd, -17.25, 17.25)])
    rad = float(np.max(np.hypot(sec[:, 0], sec[:, 1])))
    yaw_gap = 2 * g["hip_y"] - 2 * rad
    for d_ in ("external", "internal"):
        r = limits(AAOS["hip_rot"], None, None)
        r.update(joint="hip_yaw", dir=d_ + " rotation", sign=+1 if d_ == "external" else -1, servo="XM430-W350-T",
                 limiter="none (thigh top is below the bay); Dynamixel cable service loop sized to the hard stop",
                 extra=dict(swept_radius_mm=rad, gap_between_swept_thighs_mm=yaw_gap))
        rows.append(r)
    # ---------------- ankle: NOT set here. Per the parent's 11:46 PM PT steer, the ankle stops (20 deg up / 50 deg down,
    # stock and 2.5:1) are drawn by the separate ankle CAD job; this study only references them (docs/JOINT_STOPS.md).
    note("ankle", "ankle pitch / roll stops are owned by the separate ankle CAD job (20 deg up / 50 deg down); not set here")
    # ---------------- shoulder roll: (y lateral, z up) about (sh_y, torso_h); abduction = +rotation
    bw = g["bar_w"] / 2
    arm_c = rect_pts(-bw, bw, -(g["p_ext"] + g["L"]), -g["p_ext"])
    torso_c = [(-g["bay_y"] - g["sh_y"], g["bay_y"] - g["sh_y"], g["hip_drop"] - g["torso_h"], max(g["torso_h"], g["bay_top"]) - g["torso_h"])]
    gap0 = clearance(arm_c, torso_c)
    def min_abd(need):
        for th in np.arange(0.0, 90.0, STEP):
            if clearance(rotate(arm_c, th), torso_c) >= need - 1e-9:
                return float(th)
        return None
    abd_b, abd_s = min_abd(bare), min_abd(skin)
    head_c = [(-g["head_w"] / 2 - g["sh_y"], g["head_w"] / 2 - g["sh_y"], g["neck_z"] - g["torso_h"], g["neck_z"] - g["torso_h"] + g["head_h"])]
    abd_head_b = sweep(rotate(arm_c, 0.0), head_c, +1, 190, bare)
    abd_head_s = sweep(rotate(arm_c, 0.0), head_c, +1, 190, skin)
    r = limits(AAOS["sh_abd"], abd_head_b, abd_head_s)
    r.update(joint="shoulder_roll", dir="abduction", sign=+1, servo="MX-64AT", limiter="head box (ESTIMATE) at full abduction")
    rows.append(r)
    r = limits(AAOS["sh_add"], None, None)
    r.update(joint="shoulder_roll", dir="adduction", sign=-1, servo="MX-64AT",
             limiter="torso / pelvis-bay side: coupled limit (arm must be abducted or pitched clear first)",
             extra=dict(gap_at_roll0_bare_mm=gap0, min_abduction_bare=abd_b, min_abduction_skin=abd_s,
                        torso_half_width_for_roll0_bare=g["sh_y"] - bw - BARE_GAP, torso_half_width_for_roll0_skin=g["sh_y"] - bw - 2 * SKIN))
    rows.append(r)
    # ---------------- shoulder pitch: (x, z) at y sh_y; once the arm clears the torso in y (coupled limit above) nothing
    # in the chain is in its plane; the head is 26+ mm medial of the arm
    head_gap_y = (g["sh_y"] - bw) - g["head_w"] / 2
    for d_, tgt, sg in (("flexion", AAOS["sh_flex"], -1), ("extension", AAOS["sh_ext"], +1)):
        r = limits(tgt, None, None)
        r.update(joint="shoulder_pitch", dir=d_, sign=sg, servo="MX-64AT",
                 limiter="target; nothing in its plane once the arm is clear of the torso (coupled limit)",
                 extra=dict(head_gap_y_mm=head_gap_y))
        rows.append(r)
    for d_, tgt, sg in (("external rotation", AAOS["sh_er"], +1), ("internal rotation", AAOS["sh_ir"], -1)):
        r = limits(tgt, None, None)
        r.update(joint="shoulder_yaw", dir=d_, sign=sg, servo="XM430-W350-T",
                 limiter="target; forearm vs torso when the elbow is bent is a coupled limit; cable and sheath loop sized to the hard stop")
        rows.append(r)
    # ---------------- elbow: centred bars, repo method; flexion = child folds forward
    hb = g["bar_d"] / 2
    el_ang = [AAOS["elbow_flex"] + BUFFER]
    # in this clevis frame the child lies along +a from the pivot; rotate the parent instead: parent along -a
    def clevis_bar(h_prox, p_ext, h_dist, need, ang):
        parent = [(-1000.0, p_ext, -h_prox, h_prox)]
        for e in np.arange(p_ext, 150.0, 0.25):
            child = rect_pts(e, e + 80.0, -h_dist, h_dist)
            if sweep(child, parent, +1, ang, need) is None:
                return float(e)
        return None
    e_el_b = clevis_bar(hb, g["p_ext"], hb, bare, el_ang[0])
    e_el_s = clevis_bar(hb, g["p_ext"], hb, skin, el_ang[0])
    def contact(e, h_prox, p_ext, h_dist, need):
        return sweep(rect_pts(e, e + 80.0, -h_dist, h_dist), [(-1000.0, p_ext, -h_prox, h_prox)], +1, 179, need)
    e_knee = 31.5 * g["s"]
    alt_b, alt_s = contact(e_knee, hb, g["p_ext"], hb, bare), contact(e_knee, hb, g["p_ext"], hb, skin)
    r = limits(AAOS["elbow_flex"], None, None)
    r.update(joint="elbow", dir="flexion", sign=-1, servo="STS3215", limiter="target; forearm near face setback (undrawn forearm)",
             extra=dict(setback_bare=e_el_b, setback_skin=e_el_s, knee_style_setback=e_knee, contact_bare_at_knee_setback=alt_b, contact_skin_at_knee_setback=alt_s))
    rows.append(r)
    r = dict(soft=0.0, bumper=BUMPER_FIRST, hard=BUFFER, target=0.0, bare_contact=None, skin_contact=None, binding="target (no hyperextension)",
             joint="elbow", dir="extension (hyperextension)", sign=+1, servo="STS3215", limiter="stop lug only (bars are collinear at 0)")
    rows.append(r)
    for d_, tgt, sg in (("pronation", AAOS["pron"], -1), ("supination", AAOS["sup"], +1)):
        r = limits(tgt, None, None)
        r.update(joint="forearm_roll", dir=d_, sign=sg, servo="STS3032",
                 limiter="target; 30-sheath bundle twist across the roll (helical service length TBD on the bench)")
        rows.append(r)
    # ---------------- wrist: palm near face (wrist face) setback; flex plane uses bar depth / palm depth, dev plane bar width / palm width
    wf = [max(AAOS["wrist_flex"], AAOS["wrist_ext"]) + BUFFER]
    e_wf_b = clevis_bar(hb, g["p_ext"], g["palm_d"] / 2, bare, wf[0])
    e_wf_s = clevis_bar(hb, g["p_ext"], g["palm_d"] / 2, skin, wf[0])
    wd = max(AAOS["radial"], AAOS["ulnar"]) + BUFFER
    e_wd_b = clevis_bar(bw, g["p_ext"], g["palm_w"] / 2, bare, wd)
    e_wd_s = clevis_bar(bw, g["p_ext"], g["palm_w"] / 2, skin, wd)
    for jn, d_, tgt, sg, ex in (("wrist_flex", "flexion", AAOS["wrist_flex"], -1, dict(setback_bare=e_wf_b, setback_skin=e_wf_s)),
                                ("wrist_flex", "extension", AAOS["wrist_ext"], +1, dict(setback_bare=e_wf_b, setback_skin=e_wf_s)),
                                ("wrist_dev", "radial", AAOS["radial"], +1, dict(setback_bare=e_wd_b, setback_skin=e_wd_s)),
                                ("wrist_dev", "ulnar", AAOS["ulnar"], -1, dict(setback_bare=e_wd_b, setback_skin=e_wd_s))):
        r = limits(tgt, None, None)
        r.update(joint=jn, dir=d_, sign=sg, servo="STS3032", limiter="target; palm wrist-face setback (undrawn wrist bracket); 30-sheath bend",
                 extra=ex)
        rows.append(r)
    # ---------------- neck tilt: (x, z) about the neck axis; flexion = face down = -rotation
    head = rect_pts(-g["head_d"] / 2, g["head_d"] / 2, 0.0, g["head_h"])
    tor = [(-g["bay_x"], g["bay_x"], -1000.0, g["torso_h"] - g["neck_z"])]
    bayt = [(-g["bay_x"], g["bay_x"], -1000.0, g["bay_top"] - g["neck_z"])]
    nf_b, nf_s = sweep(head, tor, -1, 90, bare), sweep(head, tor, -1, 90, skin)
    ne_b, ne_s = sweep(head, tor, +1, 90, bare), sweep(head, tor, +1, 90, skin)
    nfbay_s = sweep(head, bayt, -1, 90, skin) if g["bay_top"] > g["torso_h"] else None
    r = limits(AAOS["neck_flex"], nf_b, nf_s)
    r.update(joint="neck_tilt", dir="flexion", sign=+1, servo="STS3215", limiter="head chin edge vs torso top (shoulder line)",
             extra=dict(skin_contact_if_bay_overruns=nfbay_s))
    rows.append(r)
    r = limits(AAOS["neck_ext"], ne_b, ne_s)
    r.update(joint="neck_tilt", dir="extension", sign=-1, servo="STS3215", limiter="head back edge vs torso top (shoulder line)")
    rows.append(r)
    for d_, sg in (("left", +1), ("right", -1)):
        r = limits(AAOS["neck_rot"], None, None)
        r.update(joint="head_yaw", dir=d_, sign=sg, servo="STS3032", limiter="target; head turns above the neck, nothing in its plane; eye / camera cable loop")
        rows.append(r)
    return dict(size=size, layout=g, rows=rows, notes=list(LAYOUT_NOTES))


# ------------------------------------------------------------------ stop hardware and impact estimates
# Lug radius on the stop ring, by servo class (Jade's call; the ring clamps under the horn, so it does not scale with s).
LUG_R = {"MX-64AT": 18.0, "XM540-W270-T": 18.0, "XM430-W350-T": 16.0, "STS3250": 14.0, "STS3250 (stock or 2.5:1 stage)": 14.0,
         "STS3215": 14.0, "STS3032": 10.0}
APPROACH_CAP = 0.30    # firmware speed cap in the last 10 deg before a soft limit, fraction of no-load speed (Jade's call)
LUG_D = {18.0: 5.0, 16.0: 5.0, 14.0: 4.0, 10.0: 3.0}       # steel dowel lug diameter by lug radius (Jade's call; part pick: fabricator)
FENCE_H = {18.0: 6.0, 16.0: 6.0, 14.0: 5.0, 10.0: 4.0}     # fence height, mm
ANKLE_STAGE = 2.5      # 2.5:1 ankle stage: FAILED Craig's condition, option only (stock STS3250 stays); kept for the option rows, docs/ANKLE_STAGE.md
MJ_JOINT = {"hip_pitch": "L_hip_pitch", "hip_roll": "L_hip_roll", "hip_yaw": "L_hip_yaw", "ankle_pitch": "L_ankle_pitch",
            "ankle_roll": "L_ankle_roll", "shoulder_pitch": "L_shoulder_pitch", "shoulder_roll": "L_shoulder_roll",
            "shoulder_yaw": "L_shoulder_yaw", "elbow": "L_elbow", "forearm_roll": "L_forearm_roll", "wrist_flex": "L_wrist_flex",
            "wrist_dev": "L_wrist_dev", "neck_tilt": "neck_tilt", "head_yaw": "head_yaw"}


def joint_inertia(size):
    """Subtree inertia (kg m2) about each joint axis at the zero pose of the MuJoCo model (mid mass case), or None."""
    try:
        import mujoco
        import subprocess
        import tempfile
    except ImportError:
        return None
    if size not in V.VARIANTS:
        return None      # build_model.py has no HD-S / HD-M row yet
    d = tempfile.mkdtemp(prefix="jstops_")
    subprocess.run([sys.executable, os.path.join(HERE, "mujoco", "build_model.py"), "--size", size, "--out", d], check=True, capture_output=True)
    m = mujoco.MjModel.from_xml_path(os.path.join(d, f"unit1_{size}.xml"))
    dd = mujoco.MjData(m)
    mujoco.mj_forward(m, dd)
    out = {}
    for key, jn in MJ_JOINT.items():
        j = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, jn)
        b0 = m.jnt_bodyid[j]
        a = dd.xaxis[j] / np.linalg.norm(dd.xaxis[j])
        p0 = dd.xanchor[j]
        tot = 0.0
        for i in range(m.nbody):
            k = i
            while k not in (0, b0):
                k = m.body_parentid[k]
            if k != b0:
                continue
            R = dd.ximat[i].reshape(3, 3)
            tot += float(a @ (R @ np.diag(m.body_inertia[i]) @ R.T) @ a)
            r = dd.xipos[i] - p0
            rp = r - (r @ a) * a
            tot += float(m.body_mass[i] * (rp @ rp))
        out[key] = tot
    return out


def impacts(res, inertia):
    """Stop-load estimates per row (ESTIMATE): stall torque into the stop and a no-load-speed run-away into the bumper."""
    for r in res["rows"]:
        name = r["servo"].split(" (")[0]
        sv = SERVOS[name]
        stages = [("stock", 1.0)] + ([("2.5:1", ANKLE_STAGE)] if r["joint"].startswith("ankle") else [])
        rl = LUG_R[r["servo"]] / 1000.0
        dth = math.radians(r["hard"] - r["bumper"])
        out = []
        for lab, n in stages:
            tau = sv["stall_nm"] * n
            w = sv["noload_rpm"] * 2 * math.pi / 60 / n
            I = None if inertia is None else inertia.get(r["joint"])
            ke = None if I is None else 0.5 * I * w * w
            f_stall = tau / rl
            f_peak = None if ke is None else f_stall + 2 * ke / (rl * dth)
            ke_c = None if ke is None else ke * APPROACH_CAP ** 2
            f_cap = None if ke is None else f_stall + 2 * ke_c / (rl * dth)
            out.append(dict(stage=lab, ke_capped_mj=None if ke_c is None else ke_c * 1000, f_peak_capped_n=f_cap, stall_nm=tau, noload_rad_s=w, inertia_kgm2=I, ke_mj=None if ke is None else ke * 1000,
                            bumper_energy_mj=None if ke is None else (ke + tau * dth) * 1000, f_stall_n=f_stall, f_peak_n=f_peak,
                            lug_r_mm=rl * 1000))
        r["impact"] = out


def scad_data(results):
    """cad/joint_stops_data.scad from the per-size results: one stop row per joint (hi = + direction in the sim's sign
    convention, left side; the right side mirrors roll / yaw / deviation; lo = - direction, magnitudes) and the
    context numbers for the hip-pitch / shoulder-roll context renders."""
    L_ = ["// GENERATED by sim/joint_stops.py --scad from docs/joint_stops_<size>.json (do not edit by hand). Units: deg, mm.",
          "// JS_TABLE row: [size, s, wall_k, rows, ctx]",
          "//   rows: [joint, hi name, hi soft, hi bumper, hi hard, lo name, lo soft, lo bumper, lo hard, lug radius, dowel dia, fence height]",
          "//   ctx:  [bay_x, bay_y, hip_drop, bay_top, hip_y, bone_w, bone_d, L, p_ext, knee servo proud, u0, u1, anchor h, u0, u1,",
          "//          sh_y, torso_h, bar_w, bar_d, skin, shoulder minimum abduction (bare)]",
          "JS_TABLE = ["]
    for res in results:
        g = res["layout"]
        by = {}
        for r in res["rows"]:
            by.setdefault(r["joint"], {})[r["sign"]] = r
        L_.append(f'  ["{res["size"]}", {g["s"]}, {g["wall_k"]}, [')
        for j, d in by.items():
            hi, lo = d[+1], d[-1]
            rl = LUG_R[hi["servo"]]
            L_.append(f'    ["{j}", "{hi["dir"]}", {hi["soft"]:g}, {hi["bumper"]:g}, {hi["hard"]:g}, "{lo["dir"]}", {lo["soft"]:g}, {lo["bumper"]:g}, '
                      f'{lo["hard"]:g}, {rl:g}, {LUG_D[rl]:g}, {FENCE_H[rl]:g}],')
        abd = [r for r in res["rows"] if r["joint"] == "shoulder_roll" and r["dir"] == "adduction"][0]["extra"]["min_abduction_bare"]
        ctx = [g["bay_x"], g["bay_y"], g["hip_drop"], g["bay_top"], g["hip_y"], g["bone_w"], g["bone_d"], g["L"], g["p_ext"],
               g["knee_srv_proud"], g["knee_srv_u"][0], g["knee_srv_u"][1], g["anchor_h"], g["anchor_u"][0], g["anchor_u"][1],
               g["sh_y"], g["torso_h"], g["bar_w"], g["bar_d"], g["skin"], abd]
        L_.append("   ], [" + ", ".join(f"{x:.3f}" for x in ctx) + "]],")
    L_.append("];")
    return "\n".join(L_) + "\n"


DOC = os.path.join(REPO, "docs", "JOINT_STOPS.md")
BEGIN, END = "<!-- JOINT_STOPS:BEGIN (generated by sim/joint_stops.py --doc) -->", "<!-- JOINT_STOPS:END -->"
NICE = {"hip_pitch": "Hip pitch", "hip_roll": "Hip roll", "hip_yaw": "Hip yaw", "shoulder_pitch": "Shoulder pitch",
        "shoulder_roll": "Shoulder roll", "shoulder_yaw": "Shoulder yaw", "elbow": "Elbow", "forearm_roll": "Forearm roll",
        "wrist_flex": "Wrist flex", "wrist_dev": "Wrist deviation", "neck_tilt": "Neck tilt", "head_yaw": "Head yaw"}
FW = {"hip_pitch": "HIP_PITCH", "hip_roll": "HIP_ROLL", "hip_yaw": "HIP_YAW", "shoulder_pitch": "SHOULDER_PITCH",
      "shoulder_roll": "SHOULDER_ROLL", "shoulder_yaw": "SHOULDER_YAW", "elbow": "ELBOW", "forearm_roll": "FOREARM_ROLL",
      "wrist_flex": "WRIST_FLEX", "wrist_dev": "WRIST_DEV", "neck_tilt": "NECK_TILT", "head_yaw": "HEAD_YAW"}


def ex(r, k):
    return (r.get("extra") or {}).get(k)


def doc_block(results):
    w = []
    o = w.append
    o("### 3.1 Stops per size (degrees; soft = firmware limit, bumper = first pad contact, hard = rigid stop)")
    o("")
    o("Bare = first angle with less than 0.5 mm bare-frame gap; skin = first angle where the two skins pass 50 % compression; "
      "\"none\" = no contact up to the sweep end (target + 30° or more). All values are estimates from the layout in section 2.")
    for res in results:
        g = res["layout"]
        o("")
        o(f"#### {res['size']} (s = {g['s']:g}, H = {g['H']:g} mm, wall_k = {g['wall_k']:g}, skin {g['skin']:g} mm)")
        o("")
        o("| Joint | Direction | Target | Soft | Bumper | Hard | Bare contact | Skin contact | Binding | Limiting factor |")
        o("| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- | :--- |")
        for r in res["rows"]:
            o(f"| {NICE[r['joint']]} | {r['dir']} | {r['target']:g} | **{r['soft']:g}** | {r['bumper']:g} | **{r['hard']:g}** | "
              f"{fmt(r['bare_contact'])} | {fmt(r['skin_contact'])} | {r['binding']} | {r['limiter']} |")
    o("")
    o("### 3.2 Requirements on undrawn brackets and coupled (pose-dependent) limits")
    o("")
    o("| Item | " + " | ".join(r["size"] for r in results) + " |")
    o("| :--- | " + " | ".join("---:" for _ in results) + " |")
    def row(label, fn):
        o(f"| {label} | " + " | ".join(fn(res) for res in results) + " |")
    def find(res, j, d):
        return [r for r in res["rows"] if r["joint"] == j and r["dir"] == d][0]
    row("Hip axis below the pelvis bay floor (mm)", lambda res: f"{res['layout']['hip_drop']:.1f}")
    row("Bay top above the hip axis vs shoulder line (mm)", lambda res: f"{res['layout']['bay_top']:.1f} / {res['layout']['torso_h']:.1f}")
    row("Hip flexion skin contact, knee 90° / 135° (deg)", lambda res: f"{fmt(ex(find(res, 'hip_pitch', 'flexion'), 'skin_contact_knee90'))} / {fmt(ex(find(res, 'hip_pitch', 'flexion'), 'skin_contact_knee135'))}")
    row("Hip adduction vs the other (straight) leg, bare / skin (deg): firmware coupled limit", lambda res: f"{fmt(ex(find(res, 'hip_roll', 'adduction'), 'other_leg_bare'))} / {fmt(ex(find(res, 'hip_roll', 'adduction'), 'other_leg_skin'))}")
    row("Hip yaw: gap between the two swept thighs (mm, bare)", lambda res: f"{ex(find(res, 'hip_yaw', 'external rotation'), 'gap_between_swept_thighs_mm'):.1f}")
    row("Shoulder: upper-arm gap to the torso / bay side at roll 0 (mm, bare; negative = overlap)", lambda res: f"{ex(find(res, 'shoulder_roll', 'adduction'), 'gap_at_roll0_bare_mm'):.2f}")
    row("Shoulder: minimum abduction to clear it, bare / skin (deg): firmware coupled limit", lambda res: f"{fmt(ex(find(res, 'shoulder_roll', 'adduction'), 'min_abduction_bare'), 2)} / {fmt(ex(find(res, 'shoulder_roll', 'adduction'), 'min_abduction_skin'), 2)}")
    row("Shoulder: torso half-width that lets the arm hang at roll 0, bare / skin (mm)", lambda res: f"{ex(find(res, 'shoulder_roll', 'adduction'), 'torso_half_width_for_roll0_bare'):.1f} / {ex(find(res, 'shoulder_roll', 'adduction'), 'torso_half_width_for_roll0_skin'):.1f}")
    row("Elbow: forearm near-face setback for 150° soft, bare / skin (mm)", lambda res: f"{fmt(ex(find(res, 'elbow', 'flexion'), 'setback_bare'), 2)} / {fmt(ex(find(res, 'elbow', 'flexion'), 'setback_skin'), 2)}")
    row("Elbow: contact with the knee-style setback 31.5 s, bare / skin (deg)", lambda res: f"{fmt(ex(find(res, 'elbow', 'flexion'), 'contact_bare_at_knee_setback'))} / {fmt(ex(find(res, 'elbow', 'flexion'), 'contact_skin_at_knee_setback'))}")
    row("Wrist flex: palm wrist-face setback, bare / skin (mm)", lambda res: f"{fmt(ex(find(res, 'wrist_flex', 'flexion'), 'setback_bare'), 2)} / {fmt(ex(find(res, 'wrist_flex', 'flexion'), 'setback_skin'), 2)}")
    row("Wrist deviation: palm wrist-face setback, bare / skin (mm)", lambda res: f"{fmt(ex(find(res, 'wrist_dev', 'radial'), 'setback_bare'), 2)} / {fmt(ex(find(res, 'wrist_dev', 'radial'), 'setback_skin'), 2)}")
    row("Neck flexion skin contact if the bay rises above the shoulder line (deg)", lambda res: fmt(ex(find(res, 'neck_tilt', 'flexion'), 'skin_contact_if_bay_overruns')))
    o("")
    o("### 3.3 Stop loads (ESTIMATE)")
    o("")
    o("Stall = the servo's stall torque at the 11.5 V / 6 V rail (`sim/mujoco/servos.py`) pushing the dowel at the lug radius. "
      "Run-away = the joint arriving at no-load speed with the subtree inertia about its axis (MuJoCo model, mid mass case, zero pose); "
      "the pad absorbs it over the 3° bumper arc (linear pad: peak = stall force + 2 KE / travel). Capped = the same with the firmware "
      "approach cap (30 % of no-load speed in the last 10° before a soft limit). HD-S and HD-M: no MuJoCo model row yet, run-away TBD.")
    for res in results:
        o("")
        o(f"#### {res['size']}")
        o("")
        o("| Joint | Servo | Lug r (mm) | Stall into stop (N) | Inertia (kg·m²) | Run-away KE (mJ) | Run-away peak (N) | Capped KE (mJ) | Capped peak (N) |")
        o("| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
        seen = set()
        for r in res["rows"]:
            if r["joint"] in seen:
                continue
            seen.add(r["joint"])
            for i in r["impact"]:
                nm = NICE[r["joint"]]
                o(f"| {nm} | {r['servo']} | {i['lug_r_mm']:g} | {i['f_stall_n']:.0f} | {fmt(i['inertia_kgm2'], 4)} | {fmt(i['ke_mj'])} | "
                  f"{fmt(i['f_peak_n'], 0)} | {fmt(i['ke_capped_mj'])} | {fmt(i['f_peak_capped_n'], 0)} |")
    o("")
    o("### 3.4 Firmware soft-limit constants (spec; not yet in `firmware/include/config.h`)")
    o("")
    o("Degrees, sim sign convention for the LEFT side (`sim/mujoco/build_model.py` header); the right side mirrors roll, yaw and "
      "deviation. `{min, max}` per joint, in the order S, HD-S, M, HD-M, L, HD.")
    o("")
    o("```cpp")
    o("// Unit-1 joint soft limits (docs/JOINT_STOPS.md section 3.4; generated). Hard stops are 5 deg beyond each value.")
    o("// index: 0 S, 1 HD-S, 2 M, 3 HD-M, 4 L, 5 HD")
    joints = []
    for r in results[0]["rows"]:
        if r["joint"] not in joints:
            joints.append(r["joint"])
    for j in joints:
        vals = []
        for res in results:
            rows = [r for r in res["rows"] if r["joint"] == j]
            mx = [r["soft"] for r in rows if r["sign"] > 0][0]
            mn = [r["soft"] for r in rows if r["sign"] < 0][0]
            vals.append(f"{{{-mn:.1f}f, {mx:.1f}f}}")
        o(f"constexpr float SOFT_{FW[j]}_DEG[6][2] = {{" + ", ".join(vals) + "};")
    o("constexpr float SOFT_APPROACH_ZONE_DEG = 10.0f;    // speed cap zone before each soft limit")
    o("constexpr float SOFT_APPROACH_SPEED_FRAC = 0.30f;  // of the servo's no-load speed")
    o("```")
    return "\n".join(w)


def splice(doc, block):
    i, j = doc.index(BEGIN) + len(BEGIN), doc.index(END)
    return doc[:i] + "\n" + block + "\n" + doc[j:]


def fmt(x, nd=1):
    return "none" if x is None else f"{x:.{nd}f}"


def table(res):
    out = ["| Joint | Direction | Target (AAOS) | Soft (firmware) | Bumper contact | Hard stop | Bare contact | Skin contact | Binding | Limiter |",
           "| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- | :--- |"]
    for r in res["rows"]:
        out.append(f"| {r['joint']} | {r['dir']} | {r['target']:g} | {r['soft']:g} | {r['bumper']:g} | {r['hard']:g} | "
                   f"{fmt(r['bare_contact'])} | {fmt(r['skin_contact'])} | {r['binding']} | {r['limiter']} |")
    return "\n".join(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", default="M", choices=SIZES)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--doc", action="store_true", help="rewrite the generated block in docs/JOINT_STOPS.md from the JSON files")
    ap.add_argument("--check", action="store_true", help="exit 1 if the generated block in docs/JOINT_STOPS.md is stale")
    ap.add_argument("--scad", action="store_true", help="regenerate cad/joint_stops_data.scad from the six JSON files")
    a = ap.parse_args()
    if a.doc or a.check:
        res_all = [json.load(open(os.path.join(REPO, "docs", f"joint_stops_{z}.json"))) for z in SIZES]
        cur = open(DOC, encoding="utf-8").read()
        new = splice(cur, doc_block(res_all))
        if a.check:
            sys.exit(0 if new == cur else 1)
        open(DOC, "w", encoding="utf-8").write(new)
        print("wrote", DOC)
        sys.exit(0)
    if a.scad:
        res_all = [json.load(open(os.path.join(REPO, "docs", f"joint_stops_{z}.json"))) for z in SIZES]
        open(os.path.join(REPO, "cad", "joint_stops_data.scad"), "w").write(scad_data(res_all))
        print("wrote cad/joint_stops_data.scad")
        sys.exit(0)
    res = run(a.size)
    impacts(res, joint_inertia(a.size))
    print(table(res))
    for r in res["rows"]:
        for i in r["impact"]:
            print(r["joint"], r["dir"], i["stage"], {k: (round(v, 3) if isinstance(v, float) else v) for k, v in i.items()})
    if a.write:
        res["layout_notes"] = res["notes"]
        json.dump(res, open(os.path.join(REPO, "docs", f"joint_stops_{a.size}.json"), "w"), indent=1)
        print("wrote", os.path.join("docs", f"joint_stops_{a.size}.json"))

    for r in res["rows"]:
        if r.get("extra"):
            print(r["joint"], r["dir"], {k: (round(v, 2) if isinstance(v, float) else v) for k, v in r["extra"].items()})
    for t, n in res.get("notes", res.get("layout_notes", [])):
        print("-", t, ":", n)
