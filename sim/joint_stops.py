"""Unit-1 joint stops: hard (physical) and soft (firmware) stops for the joints that used AAOS stand-in ranges.

    python sim/joint_stops.py --size M            print the table
    python sim/joint_stops.py --size M --write    write docs/mechanical/joint_stops/joint_stops_<size>.json (and the inertia-based impact
                                                  estimates when the MuJoCo package is importable)

Joints: hip pitch / roll / yaw, ankle pitch / roll, shoulder pitch / roll / yaw, elbow, forearm roll, wrist flex /
deviation, neck tilt, head yaw. The knee (cad/femur_knee.scad, 0-135 deg), toes (cad/toe_joint.scad) and hands
(cad/finger_joint.scad, firmware/include/hand_config.h) already have CAD stops and are not changed here.

Method (planar, the same point-sampled signed-distance sweep as sim/unit1_sim.py): each joint is swept in its plane of
motion with the neighbouring joints at zero; the moving link and the parent obstacles are rectangles taken from the
committed CAD where it is drawn (femur bar and the AK45-10 knee block of cad/ak45_knee_lib.scad, knee-assist anchor,
pelvis bay with its hip relief, forefoot, palm, servo envelopes) and from the sim layout (cad/dock.scad body ratios via sim/mujoco/build_model.py) where it is not.
Two clearances are checked at every angle: bare frame >= 0.5 mm (docs/overview/DIMENSION_SHEET.md section 4a, Formlabs) and
skin-on: both skins (3 mm Standard, Craig-approved; 5 mm Heavy at HD, HD-S, HD-M) may touch and compress to half their
thickness (Dragon Skin 10, Shore 10A; Jade's call), i.e. bare-geometry clearance >= one skin thickness.

Stop rule (Jade's call for Craig's review, docs/DECISIONS.md):
  soft  = firmware limit  = min(target, skin-on contact, bare contact - 5)
  bumper first contact    = soft + 2 deg
  hard  = rigid stop      = soft + 5 deg      (the 5 deg buffer of sim/unit1_sim.py ANGLE_BUFFER_DEG)
Undrawn clevis joints (elbow, wrist, ankle) report the setback the undrawn bracket must have so the hard stop is
reachable (same requirement form as the knee's 31.5 mm in docs/sim/SIM_RESULTS.md section 4).
Pose-dependent clashes (leg vs leg, arm vs torso when another joint moves) are firmware coupled limits, not hard stops.

Craig's decisions 2026-12-10, 12:15 AM PT (docs/DECISIONS.md): shoulder pivot moved out so the hanging arm clears the bay side
(SH_REST_AIR), front-bottom bay edge relieved for hip flexion (HIP_RELIEF, sized by --design to the bay contents), neck raised
so the head clears the bay and the shoulder line (neck_rise(), computed from the bay height), elbow 150 deg with the long forearm tongue,
skins may compress to half their thickness at a soft limit.
    python sim/joint_stops.py --design            re-derive HIP_RELIEF and HIP_RELIEF_120 (slow) and print them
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

BARE_GAP = 0.5          # mm, docs/overview/DIMENSION_SHEET.md 4a
SKIN_COMPRESS = 0.5     # skin-on limit: the two skins may touch and compress to half (Dragon Skin 10, Shore 10A; Jade's call)
SKIN = 3.0              # mm, body skin (docs/overview/SCALE.md, Craig-approved 3 mm body / 5 mm load patches)
BUFFER = ANGLE_BUFFER_DEG   # 5 deg, soft -> hard
BUMPER_FIRST = 2.0      # deg past soft where the elastomer is first touched
STEP = 0.25             # deg sweep step
# Craig 2026-12-10 12:15 AM PT, decision 1 (move the shoulder pivot out): with the arm hanging straight down the two skins keep
# this much air between them, i.e. bare gap = 2 x skin + SH_REST_AIR (Jade's call for Craig's review)
SH_REST_AIR = 1.0
# decision 2 (relieve the bay's front-bottom edge): the relief's inner face keeps the bay wall (2 k mm) plus this clearance to
# every content box (Formlabs 0.5 mm, docs/overview/DIMENSION_SHEET.md 4a); contents are not moved (Craig's rule)
RELIEF_KEEP = 0.5
SOLE_MIN = 6.0          # mm x s, thinnest foot floor under the ankle knuckle (ESTIMATE, Jade's call)

# AAOS stand-in targets (sim/mujoco/build_model.py ROM, docs/overview/SCALE.md cites goniometer.io)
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


def sdf_poly(p, poly):
    """Signed distance from points p to a convex polygon (vertices counter-clockwise); positive outside."""
    P = np.asarray(poly, float)
    d = np.full(len(p), np.inf)
    inside = np.ones(len(p), bool)
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        e, w = b - a, p - a
        if e @ e < 1e-18:
            continue
        t = np.clip((w @ e) / (e @ e), 0.0, 1.0)
        d = np.minimum(d, np.hypot(w[:, 0] - t * e[0], w[:, 1] - t * e[1]))
        inside &= (e[0] * w[:, 1] - e[1] * w[:, 0]) >= 0
    return np.where(inside, -d, d)


def sdf_any(p, o):
    return sdf_poly(p, o["poly"]) if isinstance(o, dict) else sdf_box(p, o)


def clearance(child, obstacles):
    if not obstacles:
        return math.inf
    return float(min(np.min(sdf_any(child, o)) for o in obstacles))


def arc_pts(r, a0, a1, c=(0.0, 0.0), step=1.0):
    """Points on a circle arc of radius r from angle a0 to a1 (deg, from +a toward +b), centre c."""
    t = np.radians(np.arange(a0, a1 + 1e-9, step))
    return np.c_[c[0] + r * np.cos(t), c[1] + r * np.sin(t)]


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
# HD-S / HD-M (Craig adopted them 2026-12-09 11:58 PM PT; in sim/variants.py since c3cab91) are not yet rows of
# cad/pelvis_bay.scad, so their core-set bay height is carried here (HD-S 123.1 mm with the 6S1P pack, docs/electrical/POWER_6S.md and
# SIZE_LADDER_PROPOSAL.md section 11.3; HD-M 145.0 mm = the 6S2P Nexus on end, core6(); was 131.5 mm with the 4S pack).
EXTRA_SIZES = {"HD-S": dict(s=1.075, wall_k=1.5, H=483, bay_h=123.1, skin="Heavy"),
               "HD-M": dict(s=1.225, wall_k=1.5, H=550, bay_h=145.0, skin="Heavy")}   # 6S core sets (bom/pelvis_packaging.py core6, Craig 3:27 AM PT): HD-S 123.1, HD-M 145.0 (was 131.5, 4S)
SIZES = ["S", "HD-S", "M", "HD-M", "L", "HD"]
# skin per class: Standard = the Craig-approved 3 mm body skin; Heavy = 5.0 mm (sim/variants.py SKIN_CLASSES)
SKIN_BY_CLASS = {"Standard": 3.0, "Heavy": V.SKIN_CLASSES["Heavy"]}

# Craig 2026-12-10 decision 2: hip relief on the bay's front-bottom edge, over each thigh's strip (from the bay's side wall
# inward to the thigh's inner face + one skin). [face angle from horizontal (deg), depth along the floor cx, height up the
# front face cz] (mm, on the OUTER shell). Sized by `--design` (design_relief): the deepest cut whose inner face keeps the bay
# wall + RELIEF_KEEP to every content box of cad/pelvis_bay.scad, at the face angle that gives the most hip flexion.
HIP_RELIEF = {"S": (30.0, 1.0, 0.58), "HD-S": (10.0, 4.32, 0.76), "M": (20.0, 7.31, 2.66), "HD-M": (10.0, 7.2, 1.27),
              "L": (35.0, 10.46, 7.32), "HD": (0.0, 0.0, 0.0)}        # HD: no relief that fits the contents gains anything
# What 120 deg of hip flexion would need (smallest cut area; --design), for the design question to Craig. 3:27 AM PT: at S and M the pack is in the rear pod,
# so it is no longer a conflict (S 8.99 mm, M 7.85 mm before); the relief cuts are unchanged.
# Conflict lists re-derived with bay_contents() synced to cad/pelvis_bay.scad at 87ce509 (HD-S 6S1P pack and its flat stack on the pack,
# HD-M on-end column, L / HD decks beside the pack); the 120 deg relief cuts themselves are unchanged. Part of the change predates the sync:
# the unmodified code already gave pack 15.41 / 11.01 / 16.88 at HD-M / L / HD (--design), from the 6S2P Nexus on end (48 deep) drawn in cd12899.
HIP_RELIEF_120 = {
    "S": dict(relief=[55.0, 24.57, 35.09], conflicts=[["TinyBMS", 17.79], ["converter decks", 19.02]]),
    "HD-S": dict(relief=[45.0, 39.36, 39.36], conflicts=[["pack", 16.78], ["TinyBMS", 23.47]]),
    "M": dict(relief=[35.0, 32.68, 22.88], conflicts=[["TinyBMS", 14.01], ["converter decks", 11.86]]),
    "HD-M": dict(relief=[30.0, 50.89, 29.38], conflicts=[["pack", 15.41], ["TinyBMS", 19.66], ["converter decks", 18.32]]),
    "L": dict(relief=[35.0, 41.19, 28.84], conflicts=[["pack", 11.01], ["TinyBMS", 15.88], ["converter decks", 10.72]]),
    "HD": dict(relief=[30.0, 56.46, 32.6], conflicts=[["pack", 16.88], ["TinyBMS", 21.13], ["converter decks", 16.63]])}
# Craig 2026-12-10 decision 3: the neck-tilt axis is raised above its old place (25 mm over the shoulder line) by the smallest
# rise (0.5 mm steps) that gives the 45 deg AAOS flexion and extension against the higher of the shoulder line and the bay
# top (design_neck, computed in layout() so it follows the bay height in cad/pelvis_bay.scad). The head keeps its size, so the
# standing height grows by the same amount. With the 6S core-set bay heights (3:27 AM PT, bom/pelvis_packaging.py core6): S 0.0,
# HD-S 9.5, M 0.0, HD-M 14.5, L 3.5, HD 6.5 mm (4S bay heights of 1:15 AM PT: S 42.0, HD-S 9.5, M 17.0, HD-M 1.5, L 1.0, HD 3.0 mm).


def size_row(size):
    v = dict(V.VARIANTS[size]) if size in V.VARIANTS else dict(EXTRA_SIZES[size])
    bays = pelvis_bay_rows()
    v["bay_h"] = bays[size]["bay_h"] if size in bays else EXTRA_SIZES[size]["bay_h"]
    return v


def ak45_knee(s, k, size):
    """AK45-10 knee block envelope (cad/ak45_knee_lib.scad formulas; femur frame: x along the knee axis, motor medial at
    small x; z front-back). Returns the sagittal radii and the plan-view boxes as (x0, x1, half depth)."""
    wall = 3.4 * s * k                      # ak_wall
    Rb = 53.5 / 2 + wall                    # ak_Rb: cup radius (block depth 2 Rb)
    rin = Rb + 1.0
    rout = rin + 6.0 * s                    # yoke stop bridge outer radius
    bd = 22.0 * s * (1 + (k - 1) / 2)       # ak_bd
    xmed = 45.2 + 5.0                       # motor length + floor plate
    bw = 41.2 + 2 * wall                    # ak_bw
    st2 = size != "S"
    hub_l = 10.5 if st2 else 6.5
    xd2 = xmed + 4.25
    xd1 = (xd2 + 9.0 if st2 else xmed + hub_l + 0.5) + (5.3 if size == "S" else 0.0)   # S +5.3 mm lateral (Craig 5:42 PM PT)
    xcb = xd1 + 6.0
    tc = 4.0 * s * k
    tube_x1 = xcb + tc + 2.0
    pin = 7.938 if size in ("S", "M") else 9.525
    rhub = max(27.0 / 2 + 5.0, 0.5 * bd + 2.0)
    yjoin = rout + 10.0 * s
    xc = xmed - bw / 2                      # bar centre line
    plan = [(1.5, xmed, Rb), (xmed - bw, xmed, bd / 2), (-tc, xcb + tc, rhub), (45.7, tube_x1, pin / 2)]
    return dict(Rb=Rb, rin=rin, rout=rout, rhub=rhub, yjoin=yjoin, xc=xc, width=tube_x1 + tc, bd=bd,
                plan=[(x0 - xc, x1 - xc, hz) for x0, x1, hz in plan])


def layout(size):
    v = size_row(size)
    s, k, H = v["s"], v["wall_k"], float(v["H"])
    bay = dict(bay_h=v["bay_h"])
    g = dict(size=size, s=s, wall_k=k, H=H, skin=SKIN_BY_CLASS[v["skin"]])
    g["L"] = 110.0 * s
    g["hip_w"] = 0.191 * H
    g["hip_y"] = g["hip_w"] / 2
    g["torso_h"] = 0.288 * H
    g["torso_d"] = 70.0 * s
    g["hip_h"] = 0.530 * H
    g["ankle_h"] = g["hip_h"] - 2 * g["L"]
    g["foot_l"] = 0.152 * H
    g["heel"] = 0.20 * g["foot_l"]
    g["toe_len"] = TJ["big_toe_len"] * s
    g["foot_w"] = (FF["big_toe_w"] + 4 * FF["lesser_toe_w"] + 6 * FF["forefoot_arm"] + 10 * FF["part_clearance"]) * s   # forefoot.scad width budget
    # femur (cad/ak45_knee_lib.scad ak_femur: the AK45-10 knee block is the applied knee since 3de78cb; same bar section as
    # cad/unit1_master.scad)
    g["bone_w"] = (DX["mx64_w"] + 2 * DX["dxl_clearance"]) + 2 * 3.4 * s * k
    g["bone_d"] = 22.0 * s * (1 + (k - 1) / 2)
    g["knee"] = ak45_knee(s, k, size)
    # tibia / upper arm / forearm bar: old-femur section 31 x 22 x s (build_model.py)
    g["bar_w"], g["bar_d"] = 31.0 * s, 22.0 * s
    g["p_ext"] = 10.0 * s                       # hip axis 10 s beyond the femur's hip end (110 s link, knee axis 100 s from it)
    # pelvis bay (cad/pelvis_bay.scad): outer shell
    wall = 2.0 * k
    g["bay_wall"] = wall
    g["bay_x"] = 35.0 * s + wall
    g["bay_y"] = g["hip_y"] + wall
    g["bay_h"] = bay["bay_h"]
    # hip pitch axis below the bay's outer floor: MX-64 half width + pocket wall + clearance (ESTIMATE, Jade's call)
    g["hip_drop"] = DX["mx64_w"] / 2 + DX["dxl_wall"] + DX["dxl_clearance"]
    g["bay_top"] = g["hip_drop"] + wall + g["bay_h"]
    g["relief"] = HIP_RELIEF.get(size, (55.0, 0.0, 0.0))
    # knee-assist anchor on the femur's front face (cad/knee_assist.scad anchor_l x anchor_h; kept with the AK45 block, whose
    # stage-1 spring runs up the femur: position ESTIMATE)
    g["anchor_h"] = KA["anchor_h"]
    g["anchor_u"] = (g["L"] - (KA["spring_len"] + 14.0) - 14.0, g["L"] - 14.0)
    # shoulder (Craig 2026-12-10 decision 1): the old joint was at 0.259 H / 2 (cad/dock.scad ratio via build_model.py);
    # the pivot moves out until the hanging upper arm clears the bay side by 2 x skin + SH_REST_AIR
    g["sh_y0"] = 0.259 * H / 2
    g["sh_y"] = max(g["sh_y0"], g["bay_y"] + g["bar_w"] / 2 + 2 * g["skin"] + SH_REST_AIR)
    g["sh_out"] = g["sh_y"] - g["sh_y0"]
    # head (build_model.py ESTIMATE): neck axis 25 mm above the shoulder line, box 0.11 H deep x 0.086 H wide; Craig
    # 2026-12-10 decision 3 raises the neck axis by neck_rise() with the head unchanged, so standing height = H + rise
    g["neck_z0"] = g["torso_h"] + 25.0
    g["head_d"], g["head_w"] = 0.11 * H, 0.086 * H
    g["head_h"] = (H - g["hip_h"]) - g["neck_z0"]
    g["neck_rise"] = neck_rise(g)
    g["neck_z"] = g["neck_z0"] + g["neck_rise"]
    g["H_standing"] = H + g["neck_rise"]
    g["palm_d"] = PA["palm_d"] * s
    g["palm_w"] = (PA["n_fingers"] * PA["finger_w"] + (PA["n_fingers"] - 1) * PA["finger_gap"]) * s
    g["palm_len"] = PA["palm_len"] * s
    return g


def bay_poly(g, relief=None):
    """Hip-pitch plane (x forward, z up, hip pitch axis at 0) outline of the bay's outer shell, with the front-bottom relief."""
    X, z0, z1 = g["bay_x"], g["hip_drop"], g["bay_top"]
    _, cx, cz = g["relief"] if relief is None else relief
    if cx <= 0 or cz <= 0:
        return (-X, X, z0, z1)
    return {"poly": [(-X, z0), (X - cx, z0), (X, z0 + cz), (X, z1), (-X, z1)]}


def thigh_parts(g):
    """Thigh in the hip-pitch plane (x forward, z up, hanging along -z): femur bar, AK45 cup, extension lug, assist anchor."""
    kn = g["knee"]
    hd, u0, L = g["bone_d"] / 2, g["p_ext"], g["L"]
    step = math.degrees(0.25 / kn["Rb"])
    parts = dict(bar=rect_pts(-hd, hd, -L, -u0),
                 cup=arc_pts(kn["Rb"], 0.0, 360.0, (0.0, -L), step),
                 # extension lug on the cup (ak_extlug2d: radius Rb - 1 .. rout - 0.5, front-distal, 25-40 deg off the shank axis)
                 lug=np.vstack([arc_pts(kn["rout"] - 0.5, -90.0 + 25.0, -90.0 + 40.0, (0.0, -L), 0.5),
                                arc_pts(kn["Rb"] - 1.0, -90.0 + 25.0, -90.0 + 40.0, (0.0, -L), 0.5)]),
                 anchor=rect_pts(hd, hd + g["anchor_h"], -g["anchor_u"][1], -g["anchor_u"][0]))
    return parts


def yoke_pts(g):
    """AK45 yoke (shank side) in the shank frame at knee 0: cheek hub disc, strip to the tibia joint, stop bridge ring
    (taken as the full rout circle: conservative envelope)."""
    kn = g["knee"]
    h = kn["bd"] / 2
    step = math.degrees(0.25 / kn["rout"])
    return np.vstack([arc_pts(kn["rout"], 0.0, 360.0, (0.0, 0.0), step), rect_pts(-h, h, -kn["yjoin"], 0.0)])


def bay_contents(g):
    """Content boxes of cad/pelvis_bay.scad that sit in a thigh's strip, projected on the hip-pitch plane as
    (name, x_front_face, z_bottom) in hip-plane coordinates. Jade's call: the bay's +Y end faces forward (the file gives no
    front; +Y is the end with the larger converter gap). Synced to the CAD on main at 87ce509 (Craig's 4:19 AM PT calls): all six
    sizes are drawn there. Packs: S and M none (6S1P in the rear pod; the Rapid footprint only keeps the decks where they were),
    HD-S the 6S1P build (hds_pack, 67.65 x 46.1 x 73.15), HD-M, L and HD the Nexus 6S2P on end (72 x 48 x 139). Converter decks:
    S, M, L and HD two decks side by side beside the pack on the floor (deck_gap_x 2; 1.344 at L and HD, the TinyBMS slot widening);
    HD-M all 12 converters in one 12.1 mm column, 3 along Y (22.9 each) x 4 levels, 2 mm off the rear wall, on the floor;
    HD-S a 2 x 2 x 3 stack (33 across x 22.9 deep each) on top of the pack, centred on it."""
    size, s, wall = g["size"], g["s"], g["bay_wall"]
    W, D = g["hip_w"], 70.0 * s
    PB = scad_params("pelvis_bay.scad")
    drawn = size in pelvis_bay_rows()
    pack = {"HD-S": PB["hds_pack"]}.get(size, PB["nexus"] if size in ("L", "HD", "HD-M") else None)
    ref = pack if pack is not None else PB["rapid"]   # what the decks sit beside (S, M: the empty Rapid footprint)
    deck_gap_x = 1.344 if size in ("L", "HD") else 2.0   # cad/pelvis_bay.scad deck_gap_x (ternary, not read by scad_params)
    tdk, tiny = PB["tdk"], PB["tiny"]
    strip = g["bone_w"] / 2 + g["skin"]              # strip inner edge, from the side wall's inner face
    def in_strip(x0, x1):                            # x in pelvis_bay.scad frame (-W/2 .. W/2)
        return (not drawn) or x0 < -W / 2 + strip or x1 > W / 2 - strip
    out = []
    def add(name, x0, x1, y1, z0):
        # Jade's call: the 5 mm under the contents that stand on the floor is their mounting zone (pack strap plate and floor
        # bosses, not drawn), so a content that starts at 5 mm is taken down to the inner floor
        if in_strip(x0, x1):
            out.append((name, g["bay_x"] - wall - (D / 2 - y1), g["hip_drop"] + wall + (0.0 if z0 <= 5.0 else z0)))
    if pack is not None:
        add("pack", -W / 2 + 1, -W / 2 + 1 + pack[0], pack[1] / 2, 5.0)
    add("TinyBMS", W / 2 - 1 - tiny[0], W / 2 - 1, tiny[1] / 2, 5.0)
    if size == "HD-M":
        x0 = -W / 2 + 1 + ref[0] + 2
        add("converter decks", x0, x0 + 12.1, -D / 2 + 2 + 3 * 22.9 + 2 * PB["gap"], 5.0)
    elif size == "HD-S":
        sx0 = -W / 2 + 1 + (pack[0] - (2 * 33.0 + PB["gap"])) / 2
        add("converter decks", sx0, sx0 + 2 * 33.0 + PB["gap"], (2 * 22.9 + PB["gap"]) / 2, 5.0 + pack[2] + 2)
    else:
        x0 = -W / 2 + 1 + ref[0] + 2
        add("converter decks", x0, x0 + 2 * tdk[0] + deck_gap_x, -D / 2 + 2 + 2 * tdk[1] + PB["gap"], 5.0)
    return out


def relief_keep(g, relief):
    """Smallest wall-less distance (mm) from the relief's outer face to a content box's front-bottom corner: >= RELIEF_KEEP means
    the shell keeps its wall plus RELIEF_KEEP over every content box. inf if no relief."""
    if relief[1] <= 0:
        return math.inf
    return min([relief_keep_one(g, relief, xf, zb) for _, xf, zb in bay_contents(g)] or [math.inf])


def neck_contacts(g, head):
    """Neck tilt contacts (flexion bare, skin, extension bare, skin) of the head box against the higher of the shoulder line and
    the bay top (Craig 2026-12-10: the head must clear the bay too)."""
    top = max(g["torso_h"], g["bay_top"]) - g["neck_z"]
    ob = [(-g["bay_x"], g["bay_x"], -1000.0, top)]
    sk = SKIN_COMPRESS * 2 * g["skin"]
    return (sweep(head, ob, -1, 90, BARE_GAP), sweep(head, ob, -1, 90, sk), sweep(head, ob, +1, 90, BARE_GAP), sweep(head, ob, +1, 90, sk))


def head_box(g):
    return rect_pts(-g["head_d"] / 2, g["head_d"] / 2, 0.0, g["head_h"])


def design_neck(size):
    return layout(size)["neck_rise"]


def neck_rise(g):
    """Smallest neck rise (0.5 mm steps) for which flexion and extension both reach the 45 deg target (skin-on contact >= 45,
    bare contact >= 50)."""
    head = head_box(g)
    def ok(rise):
        c = neck_contacts(dict(g, neck_z=g["neck_z0"] + rise), head)
        tgt = (AAOS["neck_flex"], AAOS["neck_flex"], AAOS["neck_ext"], AAOS["neck_ext"])
        need = (tgt[0] + BUFFER, tgt[1], tgt[2] + BUFFER, tgt[3])
        return all(x is None or x >= n for x, n in zip(c, need))
    lo, hi = 0.0, 200.0
    if ok(0.0):
        return 0.0
    while hi - lo > 0.5:
        mid = math.floor((lo + hi) / 2 * 2) / 2
        if mid <= lo:
            mid = lo + 0.5
        (hi, lo) = (mid, lo) if ok(mid) else (hi, mid)
    return hi


def hip_flex_soft(g, relief):
    thigh = np.vstack(list(thigh_parts(g).values()) + [yoke_pts(g) + (0.0, -g["L"])])
    ob = [bay_poly(g, relief)]
    return limits(AAOS["hip_flex"], sweep(thigh, ob, +1, 150, BARE_GAP), sweep(thigh, ob, +1, 150, SKIN_COMPRESS * 2 * g["skin"]))["soft"]


def design_relief(size, angles=range(10, 80, 5)):
    """(applied, for_120): applied = at each face angle the deepest relief (0.25 mm steps of depth normal to the face) that keeps
    relief_keep >= RELIEF_KEEP and stays inside the bay's outer floor and front face, then the angle with the most hip flexion
    (ties: the smaller cut). for_120 = the smallest-area relief that reaches 120 deg, with the content it would cut into."""
    g = layout(size)
    X, z0, z1 = g["bay_x"], g["hip_drop"], g["bay_top"]
    best, b120 = None, None
    for ang in angles:
        t = math.radians(ang)
        legs = lambda d: (round(d / math.sin(t), 2), round(d / math.cos(t), 2))   # noqa: E731
        d = 0.0
        while True:
            cx, cz = legs(d + 0.25)
            if cx > 2 * X or cz > z1 - z0 or relief_keep(g, (ang, cx, cz)) < RELIEF_KEEP:
                break
            d += 0.25
        rel = (float(ang), *legs(d)) if d > 0 else (float(ang), 0.0, 0.0)
        soft = hip_flex_soft(g, rel)
        if best is None or soft > best[0] or (soft == best[0] and rel[1] * rel[2] < best[1][1] * best[1][2]):
            best = (soft, rel)
        lo, hi = 0.0, min(2 * X * math.sin(t), (z1 - z0) * math.cos(t))
        if hip_flex_soft(g, (ang, *legs(hi))) < AAOS["hip_flex"]:
            continue
        while hi - lo > 0.25:
            mid = (lo + hi) / 2
            lo, hi = (lo, mid) if hip_flex_soft(g, (ang, *legs(mid))) >= AAOS["hip_flex"] else (mid, hi)
        rel = (float(ang), *legs(hi))
        if b120 is None or rel[1] * rel[2] < b120[1] * b120[2]:
            b120 = rel
    if best[0] <= hip_flex_soft(g, (0.0, 0.0, 0.0)):
        best = (best[0], (0.0, 0.0, 0.0))       # nothing that fits the contents gains any flexion: no relief
    out120 = None
    if b120 is not None:
        conflicts = []
        for n, xf, zb in bay_contents(g):
            k = relief_keep_one(g, b120, xf, zb)
            if k < RELIEF_KEEP:      # mm short of wall + RELIEF_KEEP over that content's front-bottom corner
                conflicts.append([n, round(RELIEF_KEEP - k, 2)])
        out120 = dict(relief=list(b120), conflicts=conflicts)
    return best[1], out120


def relief_keep_one(g, relief, xf, zb):
    ang, cx, cz = relief
    X, z0 = g["bay_x"], g["hip_drop"]
    a, b = np.array([X - cx, z0]), np.array([X, z0 + cz])
    n = np.array([-(b - a)[1], (b - a)[0]]) / np.hypot(*(b - a))
    return float(n @ (np.array([xf, zb]) - a)) - g["bay_wall"]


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
    kn = g["knee"]
    note("knee_block", f"AK45-10 knee block (cad/ak45_knee_lib.scad, applied knee): cup radius {kn['Rb']:.2f} mm (block depth "
         f"{2 * kn['Rb']:.2f}), yoke bridge radius {kn['rout']:.2f} (taken as a full circle), knee width {kn['width']:.2f} mm, "
         f"{-kn['plan'][2][0]:.2f} mm medial / {kn['plan'][3][1]:.2f} mm lateral of the bar centre; the XH540 that stood proud of the "
         "femur's back face is gone")
    rl = g["relief"]
    note("hip_relief", f"bay front-bottom relief over each thigh strip: {rl[1]:.1f} mm along the floor x {rl[2]:.1f} mm up the "
         f"front face ({rl[0]:g} deg face; Craig 2026-12-10 decision 2; sized to the bay contents by --design)")
    note("neck_rise", f"neck axis raised {g['neck_rise']:.1f} mm (Craig 2026-12-10 decision 3); head unchanged, standing height "
         f"{g['H']:.0f} -> {g['H_standing']:.1f} mm")
    note("shoulder_out", f"shoulder pivot moved out {g['sh_out']:.2f} mm per side (Craig 2026-12-10 decision 1): pivots "
         f"{2 * g['sh_y0']:.2f} -> {2 * g['sh_y']:.2f} mm apart; hanging-arm bare gap to the bay side {2 * g['skin'] + SH_REST_AIR:.1f} mm")
    note("anchor", f"knee-assist anchor {KA["anchor_h"]:.0f} mm proud on the front face, u {g['anchor_u'][0]:.1f}-{g['anchor_u'][1]:.1f} mm "
         "from the hip axis (position ESTIMATE)")
    note("bars", f"tibia, upper arm and forearm: {g['bar_w']:.2f} x {g['bar_d']:.2f} mm bar (build_model.py, old-femur section x s); "
         f"pivot {g['p_ext']:.2f} mm from the bar end as at the knee")
    note("elbow_servo", "elbow STS3215 proud on the upper arm's posterior (extensor) face: ESTIMATE / Jade's call")
    note("head", f"head box {g['head_d']:.1f} deep x {g['head_w']:.1f} wide from the neck-tilt axis {g['neck_z']:.1f} mm above "
         "the hip axis (build_model.py ESTIMATE; head not drawn)")
    note("shoulder", f"shoulder joint at y {g['sh_y']:.2f} mm (0.259 H / 2 + {g['sh_out']:.2f}), z {g['torso_h']:.1f} mm (0.288 H); upper-arm bar "
         f"setback {g['p_ext']:.2f} mm from the roll axis (ESTIMATE, as the femur)")
    rows = []
    bare, skin = BARE_GAP, SKIN_COMPRESS * 2 * SKIN   # bare-geometry clearance needed: 0.5 mm bare; skin-on = both skins at 50 % compression
    # ---------------- hip pitch: (x fwd, z up), thigh hangs along -z, flexion = +rotation
    hb_bay = [bay_poly(g)]
    hd, u0, u1 = g["bone_d"] / 2, g["p_ext"], g["L"]
    tp = thigh_parts(g)
    yk = yoke_pts(g)
    thigh = np.vstack(list(tp.values()) + [yk + (0.0, -g["L"])])
    fl_b, fl_s = sweep(thigh, hb_bay, +1, 150, bare), sweep(thigh, hb_bay, +1, 150, skin)
    ex_b, ex_s = sweep(thigh, hb_bay, -1, 80, bare), sweep(thigh, hb_bay, -1, 80, skin)
    def binding_part(sign, first, mx):
        if first is None:
            return "none"
        parts = dict(tp, yoke=yk + (0.0, -g["L"]))
        hits = {n: sweep(p_, hb_bay, sign, mx, bare) for n, p_ in parts.items()}
        hits = {n: a for n, a in hits.items() if a is not None}
        return min(hits, key=hits.get) if hits else "none"
    names = dict(bar="femur bar front face", cup="AK45 knee cup", lug="knee extension lug", anchor="knee-assist anchor", yoke="knee yoke")
    # squat / kneel: knee at 90 and 135 deg (shank folds back; yoke + tibia bar from 31.5 mm to L, + foot block)
    def leg(knee):
        sd = g["bar_d"] / 2
        sh = rect_pts(-sd, sd, -g["L"], -31.5 * g["s"])
        foot = rect_pts(-g["heel"], g["foot_l"] - g["heel"], -g["L"] - g["ankle_h"], -g["L"])
        lower = rotate(np.vstack([sh, foot, yk]), -knee)          # knee flexion folds the shank backward
        return np.vstack(list(tp.values()) + [lower + (0.0, -g["L"])])
    sq90 = sweep(leg(90.0), hb_bay, +1, 150, skin)
    sq135 = sweep(leg(135.0), hb_bay, +1, 150, skin)
    no_rel = [bay_poly(g, (0.0, 0.0, 0.0))]
    r = limits(AAOS["hip_flex"], fl_b, fl_s)
    bp = binding_part(+1, fl_b, 150)
    r.update(joint="hip_pitch", dir="flexion", sign=-1, servo="MX-64AT",
             limiter=f"{names.get(bp, bp)} vs pelvis bay front-bottom edge (relieved {rl[1]:.1f} x {rl[2]:.1f} mm)" if rl[1] > 0 else
             f"{names.get(bp, bp)} vs pelvis bay front-bottom edge",
             extra=dict(skin_contact_knee90=sq90, skin_contact_knee135=sq135, relief=list(rl),
                        relief_keep_mm=(None if math.isinf(relief_keep(g, rl)) else relief_keep(g, rl)), bare_no_relief=sweep(thigh, no_rel, +1, 150, bare),
                        skin_no_relief=sweep(thigh, no_rel, +1, 150, skin),
                        relief_for_120=HIP_RELIEF_120.get(size)))
    rows.append(r)
    r = limits(AAOS["hip_ext"], ex_b, ex_s)
    bp = binding_part(-1, ex_b, 80)
    r.update(joint="hip_pitch", dir="extension", sign=+1, servo="MX-64AT",
             limiter=(f"{dict(names, bar='femur bar back face').get(bp, bp)} vs pelvis bay rear-bottom edge" if bp != "none" else
                      "target; no thigh part meets the bay to 80 deg (the XH540 that stood proud of the femur's back face is gone with the AK45 block)"))
    rows.append(r)
    # ---------------- hip roll: (y lateral, z up) about the hip joint, left leg; abduction = +rotation
    hw = g["bone_w"] / 2
    thigh_c = rect_pts(-hw, hw, -u1, -u0)
    bay_c = [(-g["bay_y"] - g["hip_y"], g["bay_y"] - g["hip_y"], g["hip_drop"], g["bay_top"])]
    ab_b, ab_s = sweep(thigh_c, bay_c, +1, 90, bare), sweep(thigh_c, bay_c, +1, 90, skin)
    ad_b, ad_s = sweep(thigh_c, bay_c, -1, 60, bare), sweep(thigh_c, bay_c, -1, 60, skin)
    # the other leg, with both AK45 knee blocks (medial reach of the cup / yoke at the knee, coronal plane, left leg +y)
    med = -min(b[0] for b in kn["plan"])
    lat = max(b[1] for b in kn["plan"])
    def coronal(sgn):          # sgn +1 = left leg seen from the front, lateral = +y; medial edge at -med
        return np.vstack([rect_pts(-hw, hw, -u1, -u0),
                          rect_pts(-med if sgn > 0 else -lat, lat if sgn > 0 else med, -g["L"] - kn["rout"], -g["L"] + kn["Rb"])])
    # the other leg as its two parts (bar, knee block) so the gap above the knee is not filled
    ob = [(-2 * g["hip_y"] - hw, -2 * g["hip_y"] + hw, -u1, -u0),
          (-2 * g["hip_y"] - lat, -2 * g["hip_y"] + med, -g["L"] - kn["rout"], -g["L"] + kn["Rb"])]
    ad_leg_b, ad_leg_s = sweep(coronal(+1), ob, -1, 60, bare), sweep(coronal(+1), ob, -1, 60, skin)
    knee_gap0 = 2 * g["hip_y"] - 2 * med
    r = limits(AAOS["hip_abd"], ab_b, ab_s)
    r.update(joint="hip_roll", dir="abduction", sign=+1, servo="XM540-W270-T", limiter="none in the chain (thigh top passes below the bay)")
    rows.append(r)
    r = limits(AAOS["hip_add"], ad_b, ad_s)
    r.update(joint="hip_roll", dir="adduction", sign=-1, servo="XM540-W270-T", limiter="none in the chain; the other leg (AK45 knee blocks) is a firmware coupled limit",
             extra=dict(other_leg_bare=ad_leg_b, other_leg_skin=ad_leg_s, knee_gap_at_zero_mm=knee_gap0))
    rows.append(r)
    # ---------------- hip yaw: plan view at the knee (AK45 cup, yoke cheeks, tube) vs the other leg (coupled only).
    # Plan frame: a = lateral (+ = away from the midline), b = forward; yaw axis through the femur bar centre (ESTIMATE).
    sec = np.vstack([rect_pts(x0, x1, -hz, hz) for x0, x1, hz in kn["plan"]])
    rad = float(np.max(np.hypot(sec[:, 0], sec[:, 1])))
    yaw_gap = 2 * g["hip_y"] - 2 * rad
    reach = max(float(np.max(-rotate(sec, th)[:, 0])) for th in np.arange(-AAOS["hip_rot"] - BUFFER, AAOS["hip_rot"] + BUFFER + 1e-9, STEP))
    yaw_knee_gap = 2 * g["hip_y"] - 2 * reach
    for d_ in ("external", "internal"):
        r = limits(AAOS["hip_rot"], None, None)
        r.update(joint="hip_yaw", dir=d_ + " rotation", sign=+1 if d_ == "external" else -1, servo="XM430-W350-T",
                 limiter="none (thigh top is below the bay); knee blocks vs each other is a coupled limit; Dynamixel cable service loop sized to the hard stop",
                 extra=dict(swept_radius_mm=rad, gap_between_swept_thighs_mm=yaw_gap, knee_medial_reach_mm=reach,
                            knee_gap_both_at_hard_stop_mm=yaw_knee_gap))
        rows.append(r)
    # ---------------- ankle: NOT set here. Per the parent's 11:46 PM PT steer, the ankle stops are drawn by the separate ankle CAD job;
    # this study only references them (docs/mechanical/ANKLE_JOINT.md section 3). Dorsiflexion 30 deg / soft 28: Craig 2026-12-10 6:31 AM PT (A3).
    note("ankle", "ankle pitch / roll stops are owned by the ankle CAD job (docs/mechanical/ANKLE_JOINT.md section 3: bumper contact 30 deg up "
         "(Craig 6:31 AM PT, A3; was 20) / 50 deg down, roll 35 deg inversion / 15 deg eversion; firmware soft limits 28 / 48 and 33 / 13 deg, "
         "firmware/include/joint_limits.h ANKLE_PITCH_SOFT_DEG / ANKLE_ROLL_SOFT_DEG); not set here")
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
    head = head_box(g)
    nf_b, nf_s, ne_b, ne_s = neck_contacts(g, head)
    top = "bay top" if g["bay_top"] > g["torso_h"] else "torso top (shoulder line)"
    n0 = dict(g, neck_z=g["neck_z0"])
    nf0_s = neck_contacts(n0, head)[1]
    r = limits(AAOS["neck_flex"], nf_b, nf_s)
    r.update(joint="neck_tilt", dir="flexion", sign=+1, servo="STS3215", limiter=f"head chin edge vs {top} (neck raised {g['neck_rise']:.1f} mm)",
             extra=dict(neck_rise_mm=g["neck_rise"], skin_contact_before_rise=nf0_s, H_standing_mm=g["H_standing"]))
    rows.append(r)
    r = limits(AAOS["neck_ext"], ne_b, ne_s)
    r.update(joint="neck_tilt", dir="extension", sign=-1, servo="STS3215", limiter=f"head back edge vs {top} (neck raised {g['neck_rise']:.1f} mm)")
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
ANKLE_STAGE = 2.5      # 2.5:1 ankle stage: FAILED Craig's condition, option only (stock STS3250 stays); kept for the option rows, docs/mechanical/ANKLE_STAGE.md
MJ_JOINT = {"hip_pitch": "L_hip_pitch", "hip_roll": "L_hip_roll", "hip_yaw": "L_hip_yaw", "ankle_pitch": "L_ankle_pitch",
            "ankle_roll": "L_ankle_roll", "shoulder_pitch": "L_shoulder_pitch", "shoulder_roll": "L_shoulder_roll",
            "shoulder_yaw": "L_shoulder_yaw", "elbow": "L_elbow", "forearm_roll": "L_forearm_roll", "wrist_flex": "L_wrist_flex",
            "wrist_dev": "L_wrist_dev", "neck_tilt": "neck_tilt", "head_yaw": "head_yaw"}


def joint_inertia(size):
    """Subtree inertia (kg m2) about each joint axis at the zero pose of the MuJoCo model (mid mass case), or None, and the
    mass source read from the model's meta file. build_model.py runs with its default mass model, which places the AK45-10
    knee block, the drawn ankles and the rear pod from sim/sim_mass.py and reconciles the total to sim/sim_mass.py
    total_kg (never --no-ak45-mass, the old XH540-era knee mass that docs/sim/SIM_MASS.md says made the leg inertias low)."""
    try:
        import json
        import mujoco
        import subprocess
        import tempfile
    except ImportError:
        return None, None
    if size not in V.VARIANTS:
        return None, None      # build_model.py has no HD-S / HD-M row yet
    d = tempfile.mkdtemp(prefix="jstops_")
    subprocess.run([sys.executable, os.path.join(HERE, "mujoco", "build_model.py"), "--size", size, "--out", d], check=True, capture_output=True)
    m = mujoco.MjModel.from_xml_path(os.path.join(d, f"unit1_{size}.xml"))
    dd = mujoco.MjData(m)
    mujoco.mj_forward(m, dd)
    meta = json.load(open(os.path.join(d, f"unit1_{size}.meta.json")))
    budget = meta.get("mass_budget") or {}
    src = dict(model="sim/mujoco/build_model.py, default mass model (AK45-10 knee block, drawn ankles and rear pod from sim/sim_mass.py)",
               mass_case=meta.get("mass_case", "mid"), total_mass_kg=round(float(meta["total_mass_kg_input"]), 3),
               sim_mass_total_kg=budget.get("final_kg"), knee_net_g=budget.get("knee_net_g"))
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
    return out, src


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
    L_ = ["// GENERATED by sim/joint_stops.py --scad from docs/mechanical/joint_stops/joint_stops_<size>.json (do not edit by hand). Units: deg, mm.",
          "// JS_TABLE row: [size, s, wall_k, rows, ctx]",
          "//   rows: [joint, hi name, hi soft, hi bumper, hi hard, lo name, lo soft, lo bumper, lo hard, lug radius, dowel dia, fence height]",
          "//   ctx:  [bay_x, bay_y, hip_drop, bay_top, hip_y, bone_w, bone_d, L, p_ext, AK45 cup radius, yoke bridge radius,",
          "//          hip relief cx, anchor h, u0, u1, sh_y, torso_h, bar_w, bar_d, skin, shoulder minimum abduction (bare),",
          "//          hip relief cz, old sh_y (0.259 H / 2), neck_z, head_d, head_h]",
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
               g["knee"]["Rb"], g["knee"]["rout"], g["relief"][1], g["anchor_h"], g["anchor_u"][0], g["anchor_u"][1],
               g["sh_y"], g["torso_h"], g["bar_w"], g["bar_d"], g["skin"], abd or 0.0,
               g["relief"][2], g["sh_y0"], g["neck_z"], g["head_d"], g["head_h"]]
        L_.append("   ], [" + ", ".join(f"{x:.3f}" for x in ctx) + "]],")
    L_.append("];")
    return "\n".join(L_) + "\n"


DOC = os.path.join(REPO, "docs", "mechanical", "JOINT_STOPS.md")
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
    row("Hip relief on the bay's front-bottom edge, along the floor x up the front face (mm; face angle)", lambda res: f"{res['layout']['relief'][1]:.1f} x {res['layout']['relief'][2]:.1f} ({res['layout']['relief'][0]:g}°)")
    row("Hip relief: least wall-less distance to a content corner (mm; ≥ 0.5 required)", lambda res: fmt(ex(find(res, 'hip_pitch', 'flexion'), 'relief_keep_mm'), 2))
    row("Hip flexion soft limit without / with the relief (deg)", lambda res: f"{limits(120, ex(find(res, 'hip_pitch', 'flexion'), 'bare_no_relief'), ex(find(res, 'hip_pitch', 'flexion'), 'skin_no_relief'))['soft']:g} / {find(res, 'hip_pitch', 'flexion')['soft']:g}")
    row("Relief that would give 120° (mm; face angle)", lambda res: (lambda r: "none found" if not r else f"{r['relief'][1]:.1f} x {r['relief'][2]:.1f} ({r['relief'][0]:g}°)")(ex(find(res, 'hip_pitch', 'flexion'), 'relief_for_120')))
    row("Contents that 120° relief would cut into (mm short of wall + 0.5)", lambda res: (lambda r: "TBD" if not r else (", ".join(f"{n} {d:.1f}" for n, d in r['conflicts']) or "none"))(ex(find(res, 'hip_pitch', 'flexion'), 'relief_for_120')))
    row("Hip flexion skin contact, knee 90° / 135° (deg)", lambda res: f"{fmt(ex(find(res, 'hip_pitch', 'flexion'), 'skin_contact_knee90'))} / {fmt(ex(find(res, 'hip_pitch', 'flexion'), 'skin_contact_knee135'))}")
    row("Hip adduction vs the other (straight) leg, bare / skin (deg): firmware coupled limit", lambda res: f"{fmt(ex(find(res, 'hip_roll', 'adduction'), 'other_leg_bare'))} / {fmt(ex(find(res, 'hip_roll', 'adduction'), 'other_leg_skin'))}")
    row("AK45 knee blocks: gap between the knees at hip roll 0, yaw 0 (mm, bare)", lambda res: f"{ex(find(res, 'hip_roll', 'adduction'), 'knee_gap_at_zero_mm'):.1f}")
    row("Hip yaw: AK45 knee swept radius about the yaw axis (mm); gap between full swept circles (mm; a bound the 50° hard stops cannot reach, it needs 156-161° of yaw, see HIP_YAW_CLEARANCE.md)", lambda res: f"{ex(find(res, 'hip_yaw', 'external rotation'), 'swept_radius_mm'):.1f}; {ex(find(res, 'hip_yaw', 'external rotation'), 'gap_between_swept_thighs_mm'):.1f}")
    row("Hip yaw: knee medial reach over ±50° (mm); reachable knee gap with both legs at the worst yaw, hip flexion 0 (mm, bare; negative = clash: coupled limit; flexed hips: HIP_YAW_CLEARANCE.md)", lambda res: f"{ex(find(res, 'hip_yaw', 'external rotation'), 'knee_medial_reach_mm'):.1f}; {ex(find(res, 'hip_yaw', 'external rotation'), 'knee_gap_both_at_hard_stop_mm'):.1f}")
    row("Shoulder pivots apart, old 0.259 H -> moved out (mm); per side", lambda res: f"{2 * res['layout']['sh_y0']:.2f} -> {2 * res['layout']['sh_y']:.2f}; +{res['layout']['sh_out']:.2f}")
    row("Shoulder: upper-arm gap to the torso / bay side at roll 0 (mm, bare; negative = overlap)", lambda res: f"{ex(find(res, 'shoulder_roll', 'adduction'), 'gap_at_roll0_bare_mm'):.2f}")
    row("Shoulder: minimum abduction to clear it, bare / skin (deg): firmware coupled limit", lambda res: f"{fmt(ex(find(res, 'shoulder_roll', 'adduction'), 'min_abduction_bare'), 2)} / {fmt(ex(find(res, 'shoulder_roll', 'adduction'), 'min_abduction_skin'), 2)}")
    row("Shoulder: torso half-width that lets the arm hang at roll 0, bare / skin (mm)", lambda res: f"{ex(find(res, 'shoulder_roll', 'adduction'), 'torso_half_width_for_roll0_bare'):.1f} / {ex(find(res, 'shoulder_roll', 'adduction'), 'torso_half_width_for_roll0_skin'):.1f}")
    row("Elbow: forearm near-face setback for 150° soft, bare / skin (mm)", lambda res: f"{fmt(ex(find(res, 'elbow', 'flexion'), 'setback_bare'), 2)} / {fmt(ex(find(res, 'elbow', 'flexion'), 'setback_skin'), 2)}")
    row("Elbow: contact with the knee-style setback 31.5 s, bare / skin (deg)", lambda res: f"{fmt(ex(find(res, 'elbow', 'flexion'), 'contact_bare_at_knee_setback'))} / {fmt(ex(find(res, 'elbow', 'flexion'), 'contact_skin_at_knee_setback'))}")
    row("Wrist flex: palm wrist-face setback, bare / skin (mm)", lambda res: f"{fmt(ex(find(res, 'wrist_flex', 'flexion'), 'setback_bare'), 2)} / {fmt(ex(find(res, 'wrist_flex', 'flexion'), 'setback_skin'), 2)}")
    row("Wrist deviation: palm wrist-face setback, bare / skin (mm)", lambda res: f"{fmt(ex(find(res, 'wrist_dev', 'radial'), 'setback_bare'), 2)} / {fmt(ex(find(res, 'wrist_dev', 'radial'), 'setback_skin'), 2)}")
    row("Neck: bay top above the shoulder line (mm)", lambda res: f"{res['layout']['bay_top'] - res['layout']['torso_h']:+.1f}")
    row("Neck flexion skin contact before the rise, bay included (deg)", lambda res: fmt(ex(find(res, 'neck_tilt', 'flexion'), 'skin_contact_before_rise')))
    row("Neck rise (mm); standing height H -> H + rise (mm)", lambda res: f"{res['layout']['neck_rise']:.1f}; {res['layout']['H']:.0f} -> {res['layout']['H_standing']:.1f}")
    o("")
    o("### 3.3 Stop loads (ESTIMATE)")
    o("")
    o("Stall = the servo's stall torque at the 11.5 V / 6 V rail (`sim/mujoco/servos.py`) pushing the dowel at the lug radius. "
      "Run-away = the joint arriving at no-load speed with the subtree inertia about its axis (MuJoCo model built by "
      "`sim/mujoco/build_model.py` with its default mass model, mid mass case, zero pose: that model places the AK45-10 knee block, "
      "the drawn ankles and the rear pod from `sim/sim_mass.py` and reconciles the total to `sim/sim_mass.py` `total_kg`, so the "
      "leg inertias carry the knee block and ankle mass that `docs/sim/SIM_MASS.md` found missing); "
      "the pad absorbs it over the 3° bumper arc (linear pad: peak = stall force + 2 KE / travel). Capped = the same with the firmware "
      "approach cap (30 % of no-load speed in the last 10° before a soft limit). All six sizes have a MuJoCo model row (HD-S and HD-M "
      "since they joined `sim/variants.py`).")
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
    w.extend(fw_lines(results))
    o("```")
    return "\n".join(w)


def fw_lines(results):
    w = ["// Unit-1 joint soft limits (docs/mechanical/JOINT_STOPS.md section 3.4; generated). Hard stops are 5 deg beyond each value.",
         "// index: 0 S, 1 HD-S, 2 M, 3 HD-M, 4 L, 5 HD"]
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
        w.append(f"constexpr float SOFT_{FW[j]}_DEG[6][2] = {{" + ", ".join(vals) + "};")
    w.append("constexpr float SOFT_APPROACH_ZONE_DEG = 10.0f;    // speed cap zone before each soft limit")
    w.append("constexpr float SOFT_APPROACH_SPEED_FRAC = 0.30f;  // of the servo's no-load speed")
    add = [[r for r in res["rows"] if r["joint"] == "hip_roll" and r["dir"] == "adduction"][0]["extra"] for res in results]
    w.append("// coupled limit: hip adduction with the other leg straight (AK45 knee blocks meet; skin-on, rounded down to 0.5 deg)")
    w.append("constexpr float COUPLED_HIP_ADD_OTHER_LEG_DEG[6] = {" +
             ", ".join(f"{math.floor(a['other_leg_skin'] * 2) / 2:.1f}f" for a in add) + "};")
    return w


FW_HEADER = os.path.join(REPO, "firmware", "include", "joint_limits.h")


def _fw_num(x):
    t = f"{x:.2f}".rstrip("0")
    return (t + "0" if t.endswith(".") else t) + "f"


def fw_header(results, current):
    """Update the number tables of the driver-layer header firmware/include/joint_limits.h (Drivers 5/8, b759d9a) in place:
    SOFT_DEG rows (one per joint, {min, max} per size), COUPLED_HIP_ADDUCTION_DEG and COUPLED_SHOULDER_MIN_ABDUCTION_DEG
    (skin column of section 3.2). The rest of that header (namespace, clamp, mirroring, approach cap) is left as it is.
    test/firmware/test_joint_limits.py checks the header against the docs/mechanical/JOINT_STOPS.md section 3.4 block and the section 3.2 rows."""
    if "namespace JointLimits" not in current or "SOFT_DEG[LJ_COUNT][SIZE_COUNT][2]" not in current:
        raise SystemExit("firmware/include/joint_limits.h is not the driver-layer header; not rewritten")
    joints = []
    for r in results[0]["rows"]:
        if r["joint"] not in joints:
            joints.append(r["joint"])
    out = current
    for j in joints:
        vals = []
        for res in results:
            rows = [r for r in res["rows"] if r["joint"] == j]
            mx = [r["soft"] for r in rows if r["sign"] > 0][0]
            mn = [r["soft"] for r in rows if r["sign"] < 0][0]
            vals.append("{" + _fw_num(-mn) + ", " + _fw_num(mx) + "}")
        pat = re.compile(r"^(\s*\{.*\},\s*// " + FW[j] + r")\s*$", re.M)
        if not pat.search(out):
            raise SystemExit(f"row {FW[j]} not found in firmware/include/joint_limits.h")
        out = pat.sub(lambda m: "    {" + ", ".join(vals) + "},  // " + FW[j], out, count=1)
    add = [[r for r in res["rows"] if r["joint"] == "hip_roll" and r["dir"] == "adduction"][0]["extra"] for res in results]
    hip = ", ".join(_fw_num(float(f"{a['other_leg_skin']:.1f}")) for a in add)
    out = re.sub(r"(COUPLED_HIP_ADDUCTION_DEG\[SIZE_COUNT\] = \{)[^}]*(\};)", lambda m: m.group(1) + hip + m.group(2), out)
    sh = [[r for r in res["rows"] if r["joint"] == "shoulder_roll" and r["dir"] == "adduction"][0]["extra"] for res in results]
    shv = ", ".join(_fw_num(a["min_abduction_skin"]) for a in sh)
    out = re.sub(r"(COUPLED_SHOULDER_MIN_ABDUCTION_DEG\[SIZE_COUNT\] = \{)[^}]*(\};)", lambda m: m.group(1) + shv + m.group(2), out)
    return out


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
    ap.add_argument("--doc", action="store_true", help="rewrite the generated block in docs/mechanical/JOINT_STOPS.md from the JSON files")
    ap.add_argument("--check", action="store_true", help="exit 1 if the generated block in docs/mechanical/JOINT_STOPS.md is stale")
    ap.add_argument("--scad", action="store_true", help="regenerate cad/joint_stops_data.scad from the six JSON files")
    ap.add_argument("--firmware", action="store_true", help="regenerate firmware/include/joint_limits.h from the six JSON files")
    ap.add_argument("--design", action="store_true", help="re-derive HIP_RELIEF and HIP_RELIEF_120 for every size (slow)")
    a = ap.parse_args()
    if a.design:
        for z in SIZES:
            rel, r120 = design_relief(z)
            print(f'    "{z}": neck {design_neck(z)} (computed in layout), relief {rel}, for 120: {r120}', flush=True)
        sys.exit(0)
    if a.doc or a.check:
        res_all = [json.load(open(os.path.join(REPO, "docs", "mechanical", "joint_stops", f"joint_stops_{z}.json"))) for z in SIZES]
        cur = open(DOC, encoding="utf-8").read()
        new = splice(cur, doc_block(res_all))
        if a.check:
            sys.exit(0 if new == cur else 1)
        open(DOC, "w", encoding="utf-8").write(new)
        print("wrote", DOC)
        sys.exit(0)
    if a.firmware:
        res_all = [json.load(open(os.path.join(REPO, "docs", "mechanical", "joint_stops", f"joint_stops_{z}.json"))) for z in SIZES]
        cur = open(FW_HEADER).read()
        new_ = fw_header(res_all, cur)
        if new_ != cur:
            open(FW_HEADER, "w").write(new_)
            print("updated firmware/include/joint_limits.h")
        else:
            print("firmware/include/joint_limits.h already current")
        pass
        sys.exit(0)
    if a.scad:
        res_all = [json.load(open(os.path.join(REPO, "docs", "mechanical", "joint_stops", f"joint_stops_{z}.json"))) for z in SIZES]
        open(os.path.join(REPO, "cad", "joint_stops_data.scad"), "w").write(scad_data(res_all))
        print("wrote cad/joint_stops_data.scad")
        sys.exit(0)
    res = run(a.size)
    inertia, isrc = joint_inertia(a.size)
    impacts(res, inertia)
    if isrc is not None:
        res["inertia_source"] = isrc
    print(table(res))
    for r in res["rows"]:
        for i in r["impact"]:
            print(r["joint"], r["dir"], i["stage"], {k: (round(v, 3) if isinstance(v, float) else v) for k, v in i.items()})
    if a.write:
        res["layout_notes"] = res["notes"]
        json.dump(res, open(os.path.join(REPO, "docs", "mechanical", "joint_stops", f"joint_stops_{a.size}.json"), "w"), indent=1)
        print("wrote", os.path.join("docs", "mechanical", "joint_stops", f"joint_stops_{a.size}.json"))

    for r in res["rows"]:
        if r.get("extra"):
            print(r["joint"], r["dir"], {k: (round(v, 2) if isinstance(v, float) else v) for k, v in r["extra"].items()})
    for t, n in res.get("notes", res.get("layout_notes", [])):
        print("-", t, ":", n)
