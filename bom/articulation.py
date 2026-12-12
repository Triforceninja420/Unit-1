#!/usr/bin/env python3
"""Full articulation, the nine remaining joints (JAD-83; Craig 2026-12-10 ~3:45 PM PT "get the full articulated skeleton started").
Sizing math, added mass and skin numbers for the docs under docs/articulation/ (each doc has a generated block written here).

Every number is an ESTIMATE unless a source is named on its line. The concepts are the ones Craig approved at 4:05 AM PT on
2026-12-10 (docs/DECISIONS.md, "later-phase articulation"); this script sizes them. Model inputs are a SNAPSHOT of
sim/mujoco/build_model.py (high mass case) and bom/mass_gaps.py complete_kg() at main c41ccce (2026-12-10 3:40 PM PT), so the
generated blocks do not move when another job changes the mass model; re-snapshot when the model changes (docs/articulation/ARTICULATION_OVERVIEW.md).

  python bom/articulation.py            print every block
  python bom/articulation.py --write    write the blocks into the docs/articulation/*.md that exist, and docs/articulation/articulation.json
  python bom/articulation.py --check    exit 1 if a block or the JSON is stale
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "sim", "mujoco"))
import servos as SV  # noqa: E402  (sourced servo data, no heavy imports)

DOCDIR = os.path.join(ROOT, "docs", "articulation")
JSON_OUT = os.path.join(DOCDIR, "articulation.json")
SIZES = ["S", "HD-S", "M", "HD-M", "L", "HD"]
G = 9.80665
CAP_KG = 40.82        # Craig 2026-12-10 3:02 PM PT (90 lb), docs/DECISIONS.md
CEILING_KG = 68.04    # Craig's absolute ceiling, 150 lb (2026-12-10, relayed with this job); articulation must stay under it
WALL_K = {"HD": 1.5, "HD-S": 1.5, "HD-M": 1.5}
RESIN = 1.20          # g/cm3, Formlabs Tough 2000 (docs/overview/SYSTEMS_SPEC.md section 14 d)
SILICONE = 1.07       # g/cm3, Dragon Skin 10 (Smooth-On TDS)

# ---- snapshot of sim/mujoco/build_model.py build(size, "high") and bom/mass_gaps.py complete_kg(), main c41ccce --------------
# mm and g. arm = one side: shoulder_pitch, shoulder_roll, upper_arm, forearm, wrist_a, wrist_b, hand bodies.
# leg = one side: hip_yaw, hip_roll, thigh, shank, ankle, foot bodies. torso_env = pelvis/torso box (depth x, width y, height z).
SNAP = {
    "S":    dict(s=1.0, H=449, L=110.0, FL=146.25, torso_h=129.31, torso_env=(70.0, 85.76, 129.31), sh_w=116.29, hip_w=85.76,
                 arm=(255.8, 181.8, 261.6, 147.2, 32.3, 32.3, 97.7), leg=(308.9, 267.0, 661.8, 501.8, 294.5, 85.1),
                 head=212.2, neck=27.9, head_env=(49.39, 38.61, 56.72), hand_env=(10.0, 51.0, 87.0), neck_z=154.31,
                 pelvis=7716.0, pelvis_skin=89.8, complete=(12.934, 15.665)),
    "HD-S": dict(s=1.075, H=483, L=118.25, FL=154.75, torso_h=139.10, torso_env=(75.25, 92.25, 139.10), sh_w=125.10, hip_w=92.25,
                 arm=(252.8, 179.7, 354.2, 268.3, 34.1, 34.1, 129.4), leg=None,
                 head=227.5, neck=27.4, head_env=(53.13, 41.54, 62.91), hand_env=(10.75, 54.82, 93.52), neck_z=164.10,
                 pelvis=None, pelvis_skin=152.7, complete=(14.132, 16.607)),
    "M":    dict(s=1.15, H=516, L=126.5, FL=153.75, torso_h=148.61, torso_env=(80.5, 98.56, 148.61), sh_w=133.64, hip_w=98.56,
                 arm=(260.1, 184.9, 322.8, 208.2, 33.0, 33.0, 147.8), leg=None,
                 head=225.6, neck=28.2, head_env=(56.76, 44.38, 68.91), hand_env=(11.5, 58.65, 100.05), neck_z=173.61,
                 pelvis=None, pelvis_skin=123.8, complete=(13.957, 16.809)),
    "HD-M": dict(s=1.225, H=550, L=134.75, FL=162.25, torso_h=158.40, torso_env=(85.75, 105.05, 158.40), sh_w=142.45, hip_w=105.05,
                 arm=(254.6, 181.0, 442.2, 353.8, 34.5, 34.5, 187.9), leg=None,
                 head=245.0, neck=27.6, head_env=(60.5, 47.3, 75.1), hand_env=(12.25, 62.48, 106.58), neck_z=183.40,
                 pelvis=None, pelvis_skin=205.4, complete=(15.793, 18.503)),
    "L":    dict(s=1.3, H=584, L=143.0, FL=161.25, torso_h=168.19, torso_env=(91.0, 111.54, 168.19), sh_w=151.26, hip_w=111.54,
                 arm=(261.5, 185.9, 391.6, 272.1, 33.3, 33.3, 211.0), leg=(315.8, 272.9, 813.7, 679.4, 306.1, 172.2),
                 head=239.1, neck=28.5, head_env=(64.24, 50.22, 81.29), hand_env=(13.0, 66.3, 113.1), neck_z=193.19,
                 pelvis=8910.7, pelvis_skin=163.9, complete=(15.234, 17.937)),
    "HD":   dict(s=1.3, H=584, L=143.0, FL=166.0, torso_h=168.19, torso_env=(91.0, 111.54, 168.19), sh_w=151.26, hip_w=111.54,
                 arm=(253.9, 180.4, 489.4, 397.5, 34.6, 34.6, 221.7), leg=None,
                 head=253.7, neck=28.0, head_env=(64.24, 50.22, 81.29), hand_env=(13.0, 66.3, 113.1), neck_z=193.19,
                 pelvis=None, pelvis_skin=235.2, complete=(16.459, 19.290)),
}
TORSO_D_OVERRIDE = {"S": 116.0, "HD-S": 87.5}   # accepted S torso depth with the second series contactor (bom/mass_gaps.py TORSO_D)
CLASS_T_MM = {"S": 3.4, "M": 3.4, "L": 3.4, "HD-S": 5.0, "HD-M": 5.0, "HD": 5.0}   # sim/mujoco/walk_mode_model.py skin classes
# full silicone body (primary configuration, Craig 3:29 PM PT): human soft-tissue layer per segment at 1740 mm, scaled by H
# (sim/mujoco/walk_mode_model.py HUMAN_LAYER_MM, ESTIMATE) and its sleeve model: E 0.2 MPa, half the fill stretches,
# pleated / slack sleeve = 10 % of the tight-tube stiffness inside its range (walk_mode_model.py EST)
HUMAN_LAYER_MM = {"trunk": 25.0, "thigh": 20.0, "shank": 10.0, "upper_arm": 15.0, "forearm": 8.0, "hand": 4.0, "head": 6.0, "neck": 6.0}
SKIN_E = 0.2e6
FILL_SHARE = 0.5
PLEAT_K = 0.10
NECK_K = 0.05      # the neck sleeve is a slack band (fold-out allowance), half the pleated residual: the tight tube cannot be turned by the head yaw (Jade's call)

# ---- printed-part volumes rendered from the new CAD (openscad --hardwarnings, STL volume; cm3; update when the CAD changes)
CAD_CM3 = {
    "spine_yaw":   {"S": 23.06, "HD-S": 25.28, "M": 22.42, "HD-M": 37.52, "L": 32.46, "HD": 44.89},   # cad/spine.scad part="printed_yaw"
    "spine_pitch": {"S": 29.22, "HD-S": 48.52, "M": 39.69, "HD-M": 72.14, "L": 57.61, "HD": 86.41},   # cad/spine.scad part="printed_pitch"
    "splay_finger_hs1": 1.36 + 0.59,   # cad/finger_splay.scad socket + yoke, per finger at hand scale 1 (x s^3 per size)
    "wrist_stage": {"HD-M": 0.61, "L": 0.52, "HD": 0.61},   # cad/arm_articulation.scad part="wrist_stage_printed" (12 T + 18 T + bracket), per wrist
}

# ---- Craig's picks of 2026-12-10, 5:04 PM PT (docs/DECISIONS.md; all ten bracketed recommendations approved) ----------------
WAIST_K = {"S": 0.075}   # pick 3: looser waist band at S, 7.5 % residual instead of PLEAT_K (bench B60 confirms; 3:1 if B60 fails)
WRIST_STAGE = {"HD-M": 1.5, "L": 1.5, "HD": 1.5}   # pick 6: 1.5:1 wrist-flex stage (12 T : 18 T, module 0.5)
WRIST_STAGE_HW_G = 3.0   # per wrist: two MR63 bearings, 2 mm shaft, screws (ESTIMATE)
# Craig 5:23 PM PT pick 11 (S, HD-S, M): each long finger's DIP coupled to its PIP (one servo, ratio DIP:PIP 0.9 so both reach the
# AAOS 90 / 100 deg together; Jade's call), 4 servos fewer per hand; the splay servos into the upper arm. Only one STS3032 fits per upper
# arm at these sizes (arm_pack), so the four splay servos become one per arm driving all four fingers through a fan linkage (coupled
# splay; Craig approved 5:40 PM PT, pick 13). HD-M, L and HD keep the full count (20 per hand) in the chest.
# Hand baseline (Craig 2026-12-11 4:30 PM PT, hand picks 1c, 2a, 3a, 4a, 5a, 6b, 7a, 8a; docs/mechanical/HAND_DESIGN.md section 11):
# tendon drive with the actuators in the chest pack; 3 mm spools with 4.0 s / 3.5 s mm MCP / PIP pulleys (pick 4a); a power-flexor class
# (STS3215 class meets it; the part is for the fabricator) on each long finger's MCP, 4 per hand (pick 3a).
HAND_SPOOL_MM, HAND_MCP_PULLEY_S_MM, HAND_PIP_PULLEY_S_MM = 3.0, 4.0, 3.5
HAND_PULLEY_G = 5 * 1.0                   # larger MCP / PIP pulleys, 1.0 g extra print per finger, 5 fingers per hand (ESTIMATE, bom/hands.py PULLEY_G)
POWER_FLEXORS = 8                        # 4 long fingers x 2 hands
COUPLED = ("S", "HD-S", "M")
DIP_PIP_RATIO = 0.9
COUPLER_G = 1.0          # per finger: printed coupler link / crossed tendon and pin (ESTIMATE)
SPLAY_FAN_G = 4.0        # per arm: fan whiffletree and its four lines (ESTIMATE)
HDS_HIP_ACCEPTED = 105.0  # Craig 5:23 PM PT pick 12: 105 deg at HD-S only (size-specific limit); revisit flag E74 if chores return
HAND_NODE = dict(g=10.0, cm3=10.0)   # pick 7: one ESP32-S3 hand node per hand, bus B IDs 82 / 83 (docs/mechanical/HANDS.md section 6; ESTIMATE)
# pick 1: build order = Craig's 4:05 AM PT ranking (docs/DECISIONS.md); chest servos stop being added at the first item that fails the re-check
RANKING = ["8 hip flexion 120", "9 head turn 80", "4 neck side bend", "3 subtalar ankle", "7 knee twist", "2 hands and wrists",
           "6 spine bending", "1 spine rotation", "5 shoulder girdle"]
CHEST_ITEMS = ("2 hands and wrists", "6 spine bending", "1 spine rotation", "5 shoulder girdle")
# packaging re-check allowances (Jade's calls, ESTIMATES): tendon-driven hand servos packed at 2 x body volume (spools, sheath exits,
# the docs/overview/SCALE.md 50 % fill), other servos 1.3 x (brackets, horns); structure and wiring 20 % of the space; the upper pod
# contents (SBC 166 cm3, 90 at S, plus three boards 30 + 40 + 30 cm3)
PACK_HAND, PACK_OTHER, STRUCT_WIRING = 2.0, 1.3, 0.20
# Craig 5:35 PM PT 2026-12-11, chest-packing picks 1 and 2 (docs/OPEN_FLAGS.md HN8): the hand-baseline chest (pick 3a power flexors) is re-checked at tighter
# packing levers with a staggered layout by size. BOTH LEVERS ARE UNMEASURED ESTIMATES: a bench pack (B71) and a 3D layout (E72) check them, for the fabricator.
PACK_HAND_LEVER, STRUCT_LEVER = 1.5, 0.15      # chest hand servos x 1.5 (was 2.0), structure and wiring 15 % of the space (was 20 %)
PACK_ARM = 2.0                                 # arm compartments keep the screen's 2.0 x (same spool and sheath exits; no bench for a tighter number)
HDS_TORSO_EXTRA_MM = 12.25                     # pick 2 then HN9: HD-S torso 75.25 -> 87.5 mm deep (+11.6 mm at 5:35 PM PT = 86.85 mm; Craig approved 6:08 PM PT 87.5 mm, pod flush = the pod rule of docs/mechanical/TORSO_SHELL.md td_rule), levers on
# staggered layout by size (pick 1): STS3032 hand servos moved to each upper arm, and MCP power flexors moved to the pelvis bay (M). No forearm slots.
STAGGER = {"S": dict(upper=0, pelvis=0), "HD-S": dict(upper=0, pelvis=0), "M": dict(upper=0, pelvis=4),
           "HD-M": dict(upper=2, pelvis=0), "L": dict(upper=3, pelvis=0), "HD": dict(upper=2, pelvis=0)}
POD_UPPER_CM3 = {n: (90.0 if n == "S" else 166.0) + 30.0 + 40.0 + 30.0 for n in ["S", "HD-S", "M", "HD-M", "L", "HD"]}
# pick 10: HD-S pack against the rear wall (cad/pelvis_bay.scad hds_pack_back = 1); hip flexion from sim/joint_stops.py design_relief()
# with the pack moved (the TinyBMS and decks taken as moved by Craig's earlier concept); 120 deg needs the pack 23.7 mm back
HDS_PACK = dict(pack_g=450.0, back_mm=13.575, decks_g=12 * 15.0, decks_back_mm=4.725, deck_tray_g=8.0, hip_soft_moved=105.0, need_mm=23.7)

# ---- human references (sourced; angles unchanged by scale) -------------------------------------------------------------------
REF = dict(
    trunk_rot_va=30.0,     # thoracolumbar rotation each side, VA 38 CFR 4.71a reference (physio-pedia ROM normative values, Table 2)
    trunk_flex_va=90.0, trunk_ext_va=30.0, trunk_side_va=30.0,   # same table
    cerv_rot_va=80.0, cerv_side=45.0,     # cervical rotation 80 each side (VA, same table); lateral flexion 45 (AAOS and VA)
    # standing body rotation to a 150 deg target (Suzuki et al. 2018, J Phys Ther Sci 30(8), PMC6110212, Table 2, n = 22):
    turn150=dict(eye=23.7, craniocervical=51.7, thoracolumbar=32.7, pelvis=42.0),
    turn90=dict(eye=18.2, craniocervical=33.4, thoracolumbar=10.5, pelvis=27.9),
    hip_flex=120.0,        # AAOS (Botman et al. supplementary table, as sim/audit/human_ref.py)
    hip_rot=45.0,          # AAOS internal / external rotation
    subtalar_inv=35.0, subtalar_ev=15.0,  # AAOS (sim/audit/human_ref.py); Milgrom et al. 1985 Foot Ankle 6(3): mean inversion 32 deg
    subtalar_incl=41.0, subtalar_dev=23.0,  # Isman & Inman 1969 Bull Prosthet Res 10:97: axis 41 +-9 deg to horizontal, 23 +-11 deg medial
    knee_rot_er=45.0, knee_rot_ir=25.0,      # Zarins, Rowe, Harris & Watkins, "Rotational motion of the knee", Am J Sports Med 1983 11(3), PMID 6869656; 30-90 deg flexion
    knee_rot_er5=23.0, knee_rot_ir5=10.0,    # same paper, at 5 deg of flexion
    scap_elev=37.74, scap_dep=8.39,          # Hallaceli & Gunal 2002, Arch Orthop Trauma Surg 122:99 (n = 30, goniometer)
    scap_protraction_range=51.0,             # max scapular retraction-protraction range about the vertical axis, J Shoulder Elbow Surg 2008;17:936-942
    mcp_abd=25.0,                            # finger MCP abduction, MSD Manual normal values (via physio-pedia goniometry page)
    thumb_cmc_abd=70.0,                      # AAOS (cad/finger_joint.scad thumb_cmc_abd)
    key_pinch_n=(26.4 * 4.4482216, 17.7 * 4.4482216),   # men, women, 20-29 y right hand (Mathiowetz 1985, sim/audit/human_ref.py)
    head_rot_speed=4.0,    # rad/s, average peak of fast goal-directed axial head turns (IRCOBI 2023 short communication, 8 men)
    head_sag_speed=2.75,   # rad/s, the same study's sagittal 2.5-3 rad/s (stand-in for side bend: no lateral value found)
    trunk_iso=(30.0, 60.0, 120.0),  # deg/s, isokinetic axial-rotation test speeds in healthy men (PMC3996988): the speed band people work in
    m_human=84.1,          # kg, CDC FastStats adult mean (sim/audit/human_ref.py)
)

# ---- design inputs (Jade's calls for Craig's review unless marked Craig) -----------------------------------------------------
D = dict(
    waist_frac=0.40,       # waist joint at 0.40 torso height above the hip axis (sim/mujoco/walk_mode_model.py waist_frac)
    yaw_rom=45.0,          # Craig 4:05 AM PT: +-45 at the waist, plus hip yaw +-45 = +-90
    yaw_speed=90.0,        # deg/s peak, inside the 30-120 deg/s isokinetic band (ESTIMATE)
    yaw_ratio=2.5,         # XM430 pinion to the ring gear on the hollow bearing (Jade's call: 2:1 left S short of continuous torque at 45 deg)
    pitch_flex=45.0, pitch_ext=20.0,   # spine bend range (Jade's call; human 90 / 30, the hips give the rest)
    pitch_speed=90.0,
    pitch_spring="balanced",  # spring rate set per size so the bare and the skin-on holds at full flexion are equal (Jade's call; see spine_pitch())
    side_rom=20.0,         # spine side bend OPTION only (Craig 4:05 AM PT: no side bend)
    side_ratio=2.0,
    neck_roll_rom=30.0,    # Craig 4:05 AM PT
    neck_roll_speed=math.degrees(REF["head_sag_speed"]),
    head_yaw_rom=80.0,     # Craig 4:05 AM PT
    head_yaw_speed=math.degrees(REF["head_rot_speed"]),
    girdle_elev=(30.0, 8.0),   # elevation up / depression down (human 37.7 / 8.4)
    girdle_prot=25.0,          # protraction / retraction each way (human range 51 total)
    girdle_speed=90.0,
    girdle_pivot_y_frac=0.20,  # elevation and protraction pivots at 0.20 shoulder width from the midline (clavicle root; ESTIMATE)
    girdle_ratio=3.0,          # MX-64AT elevation through a 3:1 stage (Jade's call: 2:1 could not hold the arm out level continuously at most sizes)
    girdle_spring=0.6,         # elevation spring carries 0.6 of the hanging-arm moment (Jade's call)
    knee_twist=15.0,           # Craig 4:05 AM PT, passive
    knee_twist_k=3.0,          # N.m/rad: the hip-yaw XM430 continuous torque gives the full 15 deg (Jade's call)
    subtalar_axis=40.0,        # Craig 4:05 AM PT: ankle roll re-clocked ~40 deg oblique
    subtalar_lever=1.3,        # push-rod lever ratio servo horn : hinge lever 1 : 1.3 (Jade's call; recovers 1 / cos 40)
    splay=20.0,                # finger splay away from the middle-finger line, 0 to 20 (Jade's call; human 25)
    splay_speed=200.0,
    sheath_eff=(0.5, 0.7),     # tendon efficiency at the finger, docs/overview/SCALE.md (3 kgf at the spool, 1.5-2.1 kgf at the finger)
    spool_r=5.0,               # mm, docs/overview/SCALE.md
    opp_drum_r=6.0,            # mm, today's opposition drum (docs/mechanical/HANDS.md section 10)
    opp_drum_r_new=10.0,       # mm, key-pinch drum (Jade's call)
    thumb_pad_lever=45.0,      # mm at S x s: opposition axis to the thumb pad in a key pinch (thumb_len 30 + 20 + 16, part flexed; ESTIMATE)
    hip_flex_soft={"S": 103.0, "HD-S": 96.0, "M": 101.0, "HD-M": 92.5, "L": 98.0, "HD": 91.0},  # joint-stop soft limits today
    ankle_dorsi_soft=28.0, knee_flex=135.0,
)

XM430 = SV.SERVOS["XM430-W350-T"]
MX64 = SV.SERVOS["MX-64AT"]
AK45 = SV.SERVOS["AK45-10"]
STS3215 = SV.SERVOS["STS3215"]
STS3032 = SV.SERVOS["STS3032"]
STS3250 = SV.SERVOS["STS3250"]


def out_of(sv, ratio=1.0, eff=0.95):
    """(stall N.m, continuous N.m, no-load deg/s) at the joint through a stage."""
    e = eff if ratio != 1.0 else 1.0
    return sv["stall_nm"] * ratio * e, sv["cont_nm"] * ratio * e, sv["noload_rpm"] * 6.0 / ratio


def minjerk(theta_deg, w_peak_deg):
    """Minimum-jerk move of theta at a peak speed: (duration s, peak accel rad/s^2) (Flash and Hogan 1985 closed form)."""
    th = math.radians(theta_deg)
    T = 1.875 * th / math.radians(w_peak_deg)
    return T, 5.7735 * th / T ** 2


def sleeve(n, seg, half_w_mm, half_d_mm, aspect):
    """Full-body sleeve over a joint (walk_mode_model.py model): radius r (m), layer t (m), tight bend / twist k (N.m/rad),
    fill thickness (mm)."""
    t_cls = CLASS_T_MM[n] / 1000.0
    t_h = HUMAN_LAYER_MM[seg] / 1000.0 * SNAP[n]["H"] / 1740.0
    w_, d_ = half_w_mm / 1000.0, half_d_mm / 1000.0
    A = math.sqrt(w_ ** 2 + (d_ / aspect) ** 2)
    B = aspect * A
    fill = (A - w_ + B - d_) / 2
    r = math.sqrt(A * B)
    t = max(t_cls, t_h) + FILL_SHARE * fill
    kb = SKIN_E * math.pi * r ** 2 * t / 2
    kt = SKIN_E / 3 * math.pi * r ** 2 * t
    return dict(r_mm=r * 1000, t_mm=t * 1000, fill_mm=fill * 1000, k_bend=kb, k_twist=kt,
                perim_mm=2 * math.pi * r * 1000)


def pleat_g(perim_mm, allowance_mm, t_mm):
    """Extra skin for a pleat or slack band: perimeter x fold allowance x layer, Dragon Skin 10 (ESTIMATE)."""
    return perim_mm * allowance_mm * t_mm / 1000.0 * SILICONE


def torso_dims(n):
    d, w, h = SNAP[n]["torso_env"]
    return TORSO_D_OVERRIDE.get(n, d), w, h


# ================================================================================================= chest (everything above the waist)
def chest(n):
    v = SNAP[n]
    s = v["s"]
    d, w, h = torso_dims(n)
    zw = D["waist_frac"] * h
    arms = 2 * sum(v["arm"])
    head = v["head"] + v["neck"] + 55.0 + 20.0      # head + neck link + neck-tilt STS3215 + the new neck-roll STS3032
    pack = 32 * 20.0 + 8 * 20.0                     # 30 finger + 2 opposition STS3032 today, + 8 splay STS3032 (item 2)
    upper_pod = 398.0                               # Craig 4:05 AM PT pod split: upper half (walk_mode_model.py upper_pod_kg)
    shell = 0.6 * v["pelvis_skin"] + 0.6 * 0.15 * (v["pelvis"] or 0) if v["pelvis"] else 0.6 * v["pelvis_skin"]
    girdle = 2 * (MX64["mass_g"] + XM430["mass_g"])
    items = [  # (g, z above the waist mm, radius from the yaw axis mm)
        (arms, h - zw, v["sh_w"] / 2),     # hanging arms act at the shoulder pivots (the shoulder keeps them hanging as the chest bends)
        (girdle, h - zw - 10.0 * s, D["girdle_pivot_y_frac"] * v["sh_w"]),
        (head, v["neck_z"] + v["head_env"][2] / 2 - zw, 0.0),
        (pack, 0.6 * h - zw, d / 4),
        (upper_pod, 0.75 * h - zw, d / 4),
        (shell, 0.5 * (h - zw), 0.35 * math.hypot(d, w)),
    ]
    m = sum(i[0] for i in items)
    zc = sum(i[0] * i[1] for i in items) / m
    Iz = sum(i[0] * i[2] ** 2 for i in items) * 1e-9 + (pack + upper_pod) * 1e-9 * (d ** 2 + w ** 2) / 12
    return dict(m_g=m, zc_mm=zc, Iz=Iz, zw_mm=zw, items=items)


def spine_yaw(n):
    c = chest(n)
    d, w, h = torso_dims(n)
    sl = sleeve(n, "trunk", w / 2, d / 2, 0.70)
    T, a = minjerk(D["yaw_rom"], D["yaw_speed"])
    th = math.radians(D["yaw_rom"])
    tau_skin_tight = sl["k_twist"] * th
    tau_skin = WAIST_K.get(n, PLEAT_K) * tau_skin_tight
    I = c["Iz"] + 1e-9 * AK45["mass_g"] * (25.0 * SNAP[n]["s"]) ** 2
    tau_in = I * a
    need_peak = tau_in + tau_skin
    stall, cont, w0 = out_of(XM430, D["yaw_ratio"])
    w_load = w0 * (1 - need_peak / stall)
    # pelvis turn on planted feet: both hip yaws move the pelvis + chest (+-45 deg); the pelvis box adds its own inertia
    pel = SNAP[n]["pelvis"] or 0.0
    I_up = c["Iz"] + 1e-9 * max(pel, 6000.0) * (d ** 2 + w ** 2) / 12
    hip_need = 0.5 * I_up * a + PLEAT_K * sleeve(n, "thigh", 0.5 * 31 * SNAP[n]["s"] / 2 + 11, 22 * SNAP[n]["s"] / 2 + 11, 1.0)["k_twist"] * th
    hs, hc, hw = out_of(XM430)
    return dict(chest_kg=c["m_g"] / 1000, zc_mm=c["zc_mm"], Iz=I, T_s=T, alpha=a, tau_inertia=tau_in, tau_skin_tight=tau_skin_tight,
                tau_skin=tau_skin, need_peak=need_peak, stall=stall, cont=cont, noload=w0, loaded=w_load,
                margin_stall=stall / need_peak, margin_cont=cont / tau_skin, hip_need=hip_need, hip_stall=hs, hip_margin=hs / hip_need,
                sleeve=sl, pleat_mm=sl["r_mm"] * th, total_rot=D["yaw_rom"] + REF["hip_rot"])


def _bend_holds(grav_f, skin_f, grav_e, skin_e, k_th_f, k_th_e):
    """Static holds at full flexion / extension, bare chassis and skin-on. Gravity drives the bend; the skin sleeve and the
    spring restore toward 0, so they cancel part of gravity (sign kept)."""
    return dict(bare_f=grav_f - k_th_f, skin_f=grav_f - skin_f - k_th_f, bare_e=grav_e - k_th_e, skin_e=grav_e - skin_e - k_th_e)


def spine_pitch(n):
    c = chest(n)
    d, w, h = torso_dims(n)
    sl = sleeve(n, "trunk", w / 2, d / 2, 0.70)
    m = c["m_g"] / 1000
    r = c["zc_mm"] / 1000
    thf, the = math.radians(D["pitch_flex"]), math.radians(D["pitch_ext"])
    grav_f, grav_e = m * G * r * math.sin(thf), m * G * r * math.sin(the)
    skin_f, skin_e = PLEAT_K * sl["k_bend"] * thf, PLEAT_K * sl["k_bend"] * the
    k_s = max(0.0, grav_f - skin_f / 2) / thf          # balanced spring: |bare| = |skin-on| at full flexion
    hd = _bend_holds(grav_f, skin_f, grav_e, skin_e, k_s * thf, k_s * the)
    hold = max(abs(x) for x in hd.values())
    h0 = _bend_holds(grav_f, skin_f, grav_e, skin_e, 0.0, 0.0)
    hold0 = max(abs(x) for x in h0.values())
    Iy = m * r ** 2 + c["Iz"] * 0.5
    T, a = minjerk(D["pitch_flex"], D["pitch_speed"])
    peak, peak0 = hold + Iy * a, hold0 + Iy * a
    stall, cont, w0 = out_of(AK45)   # AK45-10 is 10:1 inside; direct at the spine
    # side-bend OPTION (not in the baseline): MX-64AT through 2:1, +-20 deg, the same chest, no spring
    ths = math.radians(D["side_rom"])
    sgrav = m * G * r * math.sin(ths)
    sskin = PLEAT_K * sl["k_bend"] * ths
    sneed = max(sgrav, abs(sgrav - sskin))
    ss, sc, sw = out_of(MX64, D["side_ratio"])
    return dict(m_kg=m, r_mm=r * 1000, grav=grav_f, grav_e=grav_e, k_spring=k_s, spring=k_s * thf, skin_tight=sl["k_bend"] * thf, skin=skin_f,
                holds=hd, hold=hold, hold_nospring=hold0, peak=peak, peak_nospring=peak0, stall=stall, cont=cont, noload=w0,
                m_hold=cont / max(hold, 1e-9), m_peak=stall / peak, m_nospring=stall / peak0,
                side_grav=sgrav, side_skin=sskin, side_need=sneed, side_stall=ss, side_cont=sc,
                side_m_cont=sc / sneed, side_noload=sw, pleat_front_mm=sl["r_mm"] * thf, pleat_back_mm=sl["r_mm"] * the)


# ================================================================================================= hands
def hands(n):
    v = SNAP[n]
    s = v["s"]
    out = {}
    lever = D["thumb_pad_lever"] * s / 1000
    for key, sv, drum in (("today", STS3032, D["opp_drum_r"]), ("sts3032_10mm", STS3032, D["opp_drum_r_new"]),
                          ("sts3215_10mm", STS3215, D["opp_drum_r_new"])):
        tens_r = sv["cont_nm"] / (D["spool_r"] / 1000)
        tens_s = sv["stall_nm"] / (D["spool_r"] / 1000)
        f = [tens * e * drum / 1000 / lever for tens in (tens_r, tens_s) for e in D["sheath_eff"]]
        out[key] = dict(rated_n=(f[0], f[1]), stall_n=(f[2], f[3]), tendon_stall_n=tens_s,
                        joint_speed=sv["noload_rpm"] * 6.0 * D["spool_r"] / drum)
    target = sum(REF["key_pinch_n"]) / 2 * (v["complete"][1] / REF["m_human"])
    # wrist flex holding the hand level (skin-on, full body hand layer)
    hd, hw, hl = v["hand_env"]
    t_h = HUMAN_LAYER_MM["hand"] * v["H"] / 1740.0
    fill_g = 2 * (hd * hw + hw * hl + hd * hl) * t_h / 1000 * SILICONE
    m_hand_prev = v["arm"][6] + fill_g + 6 * 1.5 + 5 + 3 + 4 * CAD_CM3["splay_finger_hs1"] * RESIN * s ** 3
    m_hand = m_hand_prev + HAND_PULLEY_G     # baseline since 2026-12-11 4:30 PM PT: the larger MCP / PIP pulleys (pick 4a)
    tau_w = m_hand / 1000 * G * hl / 2 / 1000
    ratio = WRIST_STAGE.get(n, 1.0)
    cont = STS3032["cont_nm"] * (ratio * 0.95 if ratio > 1 else 1.0)
    payload = max(0.0, (cont - tau_w) / (G * 0.75 * hl / 1000)) * 1000
    payload_prev = max(0.0, (cont - m_hand_prev / 1000 * G * hl / 2 / 1000) / (G * 0.75 * hl / 1000)) * 1000
    # splay: adjacent-finger web skin stretch at 20 deg (bend sleeve over a finger, hand layer)
    gap = 1.0
    return dict(pinch=out, target_n=target, hand_g=m_hand, hand_prev_g=m_hand_prev, payload_prev_g=payload_prev,
                spool_mm=HAND_SPOOL_MM, mcp_pulley_mm=HAND_MCP_PULLEY_S_MM * s, pip_pulley_mm=HAND_PIP_PULLEY_S_MM * s, fill_g=fill_g, wrist_tau=tau_w, wrist_frac=tau_w / cont, wrist_ratio=ratio,
                wrist_frac_unstaged=tau_w / STS3032["cont_nm"], wrist_noload=STS3032["noload_rpm"] * 6.0 / ratio,
                payload_g=payload, splay_tip_open_mm=(sum([24.0, 15.0, 12.0]) * s) * math.sin(math.radians(D["splay"])),
                gap_mm=gap)


# ================================================================================================= legs
def subtalar(n):
    a = math.radians(D["subtalar_axis"])
    u = (math.cos(a), 0.0, math.sin(a))

    def rot(v_, th):
        c, s_ = math.cos(th), math.sin(th)
        ux, uy, uz = u
        x, y, z = v_
        dot = ux * x + uy * y + uz * z
        cr = (uy * z - uz * y, uz * x - ux * z, ux * y - uy * x)
        return tuple(v_[i] * c + cr[i] * s_ + u[i] * dot * (1 - c) for i in range(3))

    def frontal(th):
        y = rot((0, 1, 0), th)
        return math.degrees(math.atan2(y[2], y[1])), math.degrees(math.atan2(-y[0], y[1]))

    def need(target):
        lo, hi = 0.0, math.radians(89)
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if frontal(mid)[0] < target else (lo, mid)
        return math.degrees(lo)

    inv_axis = need(REF["subtalar_inv"])
    ev_axis = need(REF["subtalar_ev"])
    stall, cont, w0 = out_of(STS3250, D["subtalar_lever"], 0.95)
    # frontal-plane moment the roll axis can resist: tau_axis x cos(axis) (the rest of the axis torque is yaw)
    box_z_flat = 24.72
    box_z_tilt = 35.0 * math.sin(a) + 24.72 * math.cos(a)
    return dict(frontal_at_35=frontal(math.radians(35))[0], adduction_at_35=frontal(math.radians(35))[1], inv_axis=inv_axis,
                ev_axis=ev_axis, frontal_factor=math.cos(a), stall_axis=stall, frontal_stall=stall * math.cos(a),
                stock_frontal_stall=STS3250["stall_nm"], noload=w0, tilt_rise_mm=box_z_tilt - box_z_flat)


def knee_twist(n):
    v = SNAP[n]
    s = v["s"]
    th = math.radians(D["knee_twist"])
    sl = sleeve(n, "shank", 31 * s / 2, 22 * s / 2, 0.9)
    tau_k = D["knee_twist_k"] * th
    hs, hc, hw = out_of(XM430)
    L_free = 20.0 * s
    return dict(k=D["knee_twist_k"], tau_at_stop=tau_k, hip_cont=hc, hip_stall=hs, skin_tight=sl["k_twist"] * th,
                skin=PLEAT_K * sl["k_twist"] * th, shear=sl["r_mm"] * th / L_free, sleeve=sl,
                pleat_mm=sl["r_mm"] * th, stop_deg=D["knee_twist"] + 2.0)


def squat(n, hip_limit):
    """Planar squat with feet flat: deepest hip height (mm) and knee flexion with the whole-body CoM inside the middle 80 % of
    the foot, ankle dorsiflexion <= 28 deg (soft limit), knee <= 135 deg, hip flexion <= hip_limit (ESTIMATE model)."""
    v = SNAP[n]
    s = v["s"]
    L = v["L"]
    foot_l = 0.152 * v["H"]
    lo, hi = -0.2 * foot_l + 0.1 * foot_l, 0.8 * foot_l - 0.1 * foot_l
    m_sh = 2 * (0.50 * s ** 3 * 1000 * 0 + 1)  # placeholder weights replaced below
    leg = SNAP["S"]["leg"] if v["leg"] is None else v["leg"]
    k = s ** 3 if v["leg"] is None else 1.0
    m_shank = 2 * (leg[3] + leg[4]) * k
    m_thigh = 2 * (leg[0] + leg[1] + leg[2]) * k
    m_up = v["complete"][1] * 1000 - m_shank - m_thigh - 2 * leg[5] * k
    r_up = 0.45 * v["torso_h"]
    best = None
    for kq in range(0, 136, 1):
        for b in range(0, int(D["ankle_dorsi_soft"]) + 1):
            be = math.radians(b)
            kn = (L * math.sin(be), L * math.cos(be))
            thg = math.radians(kq) - be
            hip = (kn[0] - L * math.sin(thg), kn[1] + L * math.cos(thg))
            lam_max = hip_limit - math.degrees(thg)
            if lam_max < 0:
                continue
            for lam in range(0, int(lam_max) + 1, 1):
                la = math.radians(lam)
                up = (hip[0] + r_up * math.sin(la), hip[1] + r_up * math.cos(la))
                cx = (m_shank * kn[0] / 2 + m_thigh * (kn[0] + hip[0]) / 2 + m_up * up[0]) / (m_shank + m_thigh + m_up)
                if lo <= cx <= hi:
                    if best is None or hip[1] < best[0]:
                        best = (hip[1], kq, b, lam, math.degrees(thg) + lam)
                    break
    stand = 2 * L
    return dict(hip_h=best[0], frac=best[0] / stand, knee=best[1], dorsi=best[2], lean=best[3], hip_flex=best[4])


def hip120(n):
    a = squat(n, D["hip_flex_soft"][n])
    b = squat(n, REF["hip_flex"])
    s = SNAP[n]["s"]
    sl = sleeve(n, "thigh", 31 * s / 2 + 0, 22 * s / 2 + 0, 1.0)
    return dict(today=a, at120=b, pleat_today=sl["r_mm"] * math.radians(D["hip_flex_soft"][n]), pleat_120=sl["r_mm"] * math.radians(120),
                fill_mm=sl["fill_mm"])


# ================================================================================================= neck, head, girdle
def neck(n):
    v = SNAP[n]
    m = (v["head"] + 0.0) / 1000
    zc = (v["head_env"][2] / 2 + 12.0 * v["s"]) / 1000   # roll axis 12 mm x s below the head-yaw stage (ESTIMATE)
    th = math.radians(D["neck_roll_rom"])
    grav = m * G * zc * math.sin(th)
    hd, hw, hh = v["head_env"]
    I = m * (zc ** 2 + (hw / 1000) ** 2 / 12 + (hh / 1000) ** 2 / 12)
    T, a = minjerk(D["neck_roll_rom"], D["neck_roll_speed"])
    sl = sleeve(n, "neck", 15.0 * v["s"], 15.0 * v["s"], 1.0)
    skin = NECK_K * sl["k_bend"] * th
    static = max(grav, abs(grav - skin))     # bare: gravity alone; skin-on: the sleeve restores against gravity
    need = static + I * a
    out = {}
    for nm, sv in (("STS3032", STS3032), ("STS3215", STS3215)):
        out[nm] = dict(rated_margin=sv["cont_nm"] / static, stall_margin=sv["stall_nm"] / need, noload=sv["noload_rpm"] * 6)
    # head yaw to +-80
    Iz = m * ((hd / 1000) ** 2 + (hw / 1000) ** 2) / 12
    Ty, ay = minjerk(D["head_yaw_rom"], D["head_yaw_speed"])
    thy = math.radians(D["head_yaw_rom"])
    skin_y_tight = sl["k_twist"] * thy
    need_y = Iz * ay + NECK_K * skin_y_tight
    L_free = 25.0 * v["s"]
    # neck tilt STS3215 now also carries the roll stage (+20 g STS3032 + 6 g x s^3 bracket) one stage up
    tilt_add = (20.0 + 6.0 * v["s"] ** 3) / 1000 * G * (12.5 * v["s"]) / 1000
    return dict(m_kg=m, zc_mm=zc * 1000, grav=grav, skin=skin, static=static, need=need, yaw_hold=NECK_K * skin_y_tight, servos=out, pick="STS3032" if out["STS3032"]["rated_margin"] >= 2.0 else "STS3215",
                yaw_need=need_y, yaw_skin_tight=skin_y_tight, yaw_stall_margin=STS3032["stall_nm"] / need_y,
                yaw_speed_need=D["head_yaw_speed"], yaw_noload=STS3032["noload_rpm"] * 6, shear=sl["r_mm"] * thy / L_free,
                loop_mm=8.0 * v["s"] * math.radians(2 * D["head_yaw_rom"]) + 10.0, tilt_add=tilt_add, sleeve=sl,
                roll_pleat_mm=sl["r_mm"] * th, yaw_pleat_mm=sl["r_mm"] * thy)


def girdle(n):
    v = SNAP[n]
    s = v["s"]
    arm_kg = sum(v["arm"]) / 1000
    arm_fill = 0.0
    for seg, L_, bw in (("upper_arm", v["L"], 31 * s), ("forearm", v["FL"], 31 * s)):
        t_h = HUMAN_LAYER_MM[seg] * v["H"] / 1740.0
        arm_fill += math.pi * bw * L_ * t_h / 1000 * SILICONE
    m = arm_kg + arm_fill / 1000 + XM430["mass_g"] / 1000 * 0.5
    lever_hang = (0.5 - D["girdle_pivot_y_frac"]) * v["sh_w"] / 1000
    arm_len = (v["L"] + v["FL"] + v["hand_env"][2]) / 1000
    hang = m * G * lever_hang
    abducted = m * G * (lever_hang + 0.45 * arm_len)
    spring = D["girdle_spring"] * hang
    stall, cont, w0 = out_of(MX64, D["girdle_ratio"])
    T, a = minjerk(D["girdle_elev"][0], D["girdle_speed"])
    I = m * (lever_hang + 0.45 * arm_len) ** 2
    peak = abducted - spring + I * a
    ps, pc, pw = out_of(XM430)
    Ip = m * (lever_hang ** 2) + m * (0.45 * arm_len) ** 2 * 0.0
    Tp, ap = minjerk(D["girdle_prot"], D["girdle_speed"])
    sl = sleeve(n, "upper_arm", 31 * s / 2 + 8, 31 * s / 2 + 8, 1.0)
    return dict(arm_kg=m, lever_mm=lever_hang * 1000, hang=hang, abducted=abducted, spring=spring, hold_hang=hang - spring,
                hold_abd=abducted - spring, peak=peak, stall=stall, cont=cont, noload=w0, m_hang=cont / (hang - spring),
                m_abd_cont=cont / (abducted - spring), m_peak=stall / peak, prot_need=Ip * ap + 0.05, prot_stall=ps, prot_noload=pw,
                rise_mm=lever_hang * 1000 * math.sin(math.radians(D["girdle_elev"][0])),
                fwd_mm=lever_hang * 1000 * math.sin(math.radians(D["girdle_prot"])), pleat_mm=sl["r_mm"] * math.radians(D["girdle_elev"][0]))


# ================================================================================================= mass
def added_g(n):
    """Added mass per item (g, per robot). ESTIMATES; servo masses from sim/mujoco/servos.py."""
    v = SNAP[n]
    s = v["s"]
    wk = WALL_K.get(n, 1.0)
    d, w, h = torso_dims(n)
    # skin pleat / slack material at the new joints (full body, perimeter x fold allowance x layer)
    sy = spine_yaw(n)
    sp = spine_pitch(n)
    kt = knee_twist(n)
    hp = hip120(n)
    nk = neck(n)
    gd = girdle(n)
    sl_t = sy["sleeve"]
    out = {}
    ring_od = 0.70 * min(d, w)
    flange = 2 * math.pi / 4 * (ring_od ** 2 - (24.0 * s) ** 2) * 4.0 * s * wk / 1000 * RESIN
    out["1 spine rotation"] = dict(servo=XM430["mass_g"], bearing_ring=50.0 * s ** 2, resin=CAD_CM3["spine_yaw"][n] * RESIN + 6.0 * s ** 3,
                                   harness_loop=15.0 * s, fasteners=8.0 * s, skin_pleat=pleat_g(sl_t["perim_mm"], sy["pleat_mm"] * 0.5, sl_t["t_mm"]),
                                   pod_split=40.0)
    hn = hands(n)
    hc = hand_count(n)
    out["2 hands and wrists"] = dict(splay_servos=hc["splay"] * STS3032["mass_g"], key_pinch_servo_swap=2 * (STS3215["mass_g"] - STS3032["mass_g"]),
                                     sheaths_lines=hc["splay"] * (2.58 + 2.75) * s + (2 * SPLAY_FAN_G if n in COUPLED else 0.0),
                                     dip_coupling=(8 * (COUPLER_G - STS3032["mass_g"] - (2.58 + 2.75) * s) if n in COUPLED else 0.0), splay_yokes=8 * CAD_CM3["splay_finger_hs1"] * RESIN * s ** 3, touch_sensing=2 * (6 * 1.5 + 5 + 3),
                                     hand_nodes=2 * HAND_NODE["g"],
                                     wrist_stage=(2 * (CAD_CM3["wrist_stage"][n] * RESIN + WRIST_STAGE_HW_G) if n in WRIST_STAGE else 0.0),
                                     skin_web=2 * 4 * pleat_g(2 * 10 * s, hn["splay_tip_open_mm"] * 0.3, HUMAN_LAYER_MM["hand"] * v["H"] / 1740),
                                     mcp_power_flexor_swap=POWER_FLEXORS * (STS3215["mass_g"] - STS3032["mass_g"]),   # hand pick 3a, +280 g per robot
                                     larger_mcp_pip_pulleys=2 * HAND_PULLEY_G)                                          # hand pick 4a, +10 g per robot
    out["3 subtalar ankle"] = dict(hinge_linkage=2 * 18.0 * s ** 3 * wk ** 0.5, heel_base_change=2 * 6.0 * s ** 3)
    out["4 neck side bend"] = dict(servo=STS3032["mass_g"] if nk["pick"] == "STS3032" else STS3215["mass_g"], bracket=6.0 * s ** 3 * wk,
                                   cable=3.0, skin_pleat=pleat_g(nk["sleeve"]["perim_mm"], nk["roll_pleat_mm"] * 0.5, nk["sleeve"]["t_mm"]))
    out["5 shoulder girdle"] = dict(servos=2 * (MX64["mass_g"] + XM430["mass_g"]), clavicle_links=2 * 30.0 * s ** 3 * wk,
                                    bearings_stage=2 * 18.0 * s ** 2, spring=2 * 10.0 * s ** 2, cable_ext=2 * 10.0 * s,
                                    skin_pleat=2 * pleat_g(gd and sleeve(n, "upper_arm", 31 * s / 2 + 8, 31 * s / 2 + 8, 1.0)["perim_mm"], gd["pleat_mm"] * 0.5,
                                                           sleeve(n, "upper_arm", 31 * s / 2 + 8, 31 * s / 2 + 8, 1.0)["t_mm"]))
    out["6 spine bending"] = dict(ak45=AK45["mass_g"], yoke_resin=CAD_CM3["spine_pitch"][n] * RESIN, spring_assist=25.0 * s ** 3,
                                  feed_can=12.0 * s, skin_pleat=pleat_g(sl_t["perim_mm"] * 0.5, sp["pleat_front_mm"] * 0.5, sl_t["t_mm"]))
    disc = 2 * math.pi * ((14.0 * s) ** 2 - (4.0 * s) ** 2) * 3.0 * s * wk / 1000 * RESIN
    out["7 knee twist"] = dict(discs=2 * disc, elastomer=2 * 6 * (4.0 * s) * (4.0 * s) * (3.0 * s) / 1000 * 1.1, pin_bearing=2 * 8.0 * s,
                               skin_pleat=2 * pleat_g(kt["sleeve"]["perim_mm"], kt["pleat_mm"] * 0.5, kt["sleeve"]["t_mm"]))
    out["8 hip flexion 120"] = dict(relief_resin=-2.0 * s ** 3, relocation_cable=(25.0 * s if n in ("HD-M", "L", "HD") else 0.0),
                                    deck_tray=(HDS_PACK["deck_tray_g"] if n == "HD-S" else 0.0),
                                    skin_pleat=2 * pleat_g(hp_perim(n), (hp["pleat_120"] - hp["pleat_today"]) * 0.5, sleeve(n, "thigh", 31 * s / 2, 22 * s / 2, 1.0)["t_mm"]))
    out["9 head turn 80"] = dict(cable_loop=2.0, skin_slack=pleat_g(nk["sleeve"]["perim_mm"], 0.3 * (nk["yaw_pleat_mm"]), nk["sleeve"]["t_mm"]) * 0.5)
    for k_, v_ in out.items():
        v_["total"] = sum(x for kk, x in v_.items() if kk != "total")
    opt = dict(side_bend=MX64["mass_g"] + 20.0 * s ** 3 * wk + 8.0 * s)
    return out, opt


def hp_perim(n):
    s = SNAP[n]["s"]
    return sleeve(n, "thigh", 31 * s / 2, 22 * s / 2, 1.0)["perim_mm"]


def totals(n):
    a, opt = added_g(n)
    add = sum(v["total"] for v in a.values()) / 1000
    lo, hi = SNAP[n]["complete"]
    return dict(base=(lo, hi), added=add, new=(lo + add, hi + add), cap_margin=CAP_KG - (hi + add), ceiling_margin=CEILING_KG - (hi + add),
                side_opt=opt["side_bend"] / 1000)


# ================================================================================================= render
def f(x, p=2):
    return f"{x:.{p}f}"


def tbl(head, rows):
    o = ["| " + " | ".join(head) + " |", "| " + " | ".join([":---"] + ["---:"] * (len(head) - 1)) + " |"]
    o += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(o)


def block_overview():
    L = []
    L.append("Added mass per item, g per robot (ESTIMATES; servo masses from `sim/mujoco/servos.py`, everything else a labelled estimate in `bom/articulation.py`).\n")
    keys = list(added_g("S")[0].keys())
    L.append(tbl(["Item"] + SIZES, [[k] + [f(added_g(n)[0][k]["total"], 0) for n in SIZES] for k in keys]
                 + [["**All nine**"] + [f"**{totals(n)['added'] * 1000:.0f}**" for n in SIZES]]))
    L.append("\nNew totals against Craig's 40.82 kg (90 lb) cap and his 68.04 kg (150 lb) ceiling. Base = `bom/mass_gaps.py` complete low / high at main c41ccce (snapshot).\n")
    rows = []
    for n in SIZES:
        t = totals(n)
        rows.append([n, f"{t['base'][0]:.2f} / {t['base'][1]:.2f}", f(t["added"]), f"{t['new'][0]:.2f} / {t['new'][1]:.2f}",
                     f(t["cap_margin"]), f(t["ceiling_margin"]), f(t["side_opt"], 3)])
    L.append(tbl(["Size", "Base kg (low / high)", "Added kg", "New kg (low / high)", "Margin to 40.82 kg", "Margin to 68.04 kg", "Spine side-bend option, +kg"], rows))
    return "\n".join(L)


def block_breakdown():
    L = ["Where each item's grams come from (g per robot; component names as in `bom/articulation.py` `added_g()`):\n"]
    a = {n: added_g(n)[0] for n in SIZES}
    for k in a["S"]:
        comps = [c for c in a["S"][k] if c != "total"]
        L.append(f"- **{k}:** " + "; ".join(f"{c.replace('_', ' ')} " + " / ".join(f"{a[n][k][c]:.0f}" for n in SIZES) for c in comps) + " (S / HD-S / M / HD-M / L / HD)")
    return "\n".join(L)


def block_spine():
    L = ["**Waist yaw (item 1): XM430-W350-T through a 2.5:1 pinion and ring gear on a hollow bearing, at 0.40 of the torso height above the hip axis.** Chest = everything above the waist after the pod split (ESTIMATE lumping in `chest()`).\n"]
    rows = []
    for n in SIZES:
        y = spine_yaw(n)
        rows.append([n, f(y["chest_kg"]), f(y["zc_mm"], 1), f(y["Iz"] * 1e4, 3), f(y["T_s"], 2), f(y["tau_inertia"], 3), f(y["tau_skin_tight"], 2), f(y["tau_skin"], 3),
                     f(y["need_peak"], 3), f"{y['stall']:.2f} / {y['cont']:.2f}", f(y["margin_stall"], 1), f(y["loaded"], 0), f(y["hip_need"], 3), f(y["hip_margin"], 1)])
    L.append(tbl(["Size", "Chest kg", "Chest CoM above waist mm", "Yaw inertia 1e-4 kg.m2", "45° move s", "Inertia N.m", "Skin twist at 45°, tight N.m", "Pleated N.m",
                  "Peak need N.m", "Stall / cont at joint N.m", "Stall margin", "Loaded speed deg/s", "Hip yaw need (pelvis turn) N.m", "Hip yaw stall margin"], rows))
    L.append("\n**Spine bend (item 6): CubeMars AK45-10 direct at the spine, flexion 45° / extension 20°, with a balanced torsion-spring assist.** Gravity drives the bend; the pleated trunk sleeve and the spring pull back toward upright, so they cancel part of it. The spring rate is set per size so the bare-chassis and the skin-on holds at full flexion are equal (zero where the skin alone already balances gravity).\n")
    rows = []
    for n in SIZES:
        p = spine_pitch(n)
        hd = p["holds"]
        rows.append([n, f(p["grav"], 2), f(p["skin_tight"], 1), f(p["skin"], 2), f(p["k_spring"], 2), f"{hd['bare_f']:+.2f} / {hd['skin_f']:+.2f}", f"{hd['bare_e']:+.2f} / {hd['skin_e']:+.2f}",
                     f(p["hold"], 2), f(p["m_hold"], 1), f(p["peak"], 2), f(p["m_peak"], 1), f(p["hold_nospring"], 2), f(p["pleat_front_mm"], 1), f(p["pleat_back_mm"], 1)])
    L.append(tbl(["Size", "Chest gravity at 45° N.m", "Skin bend, tight sleeve N.m", "Pleated N.m", "Spring N.m/rad", "Hold at 45° flex, bare / skin-on N.m", "Hold at 20° ext, bare / skin-on N.m",
                  "Worst hold N.m", "Rated 2.5 N.m / hold", "Peak N.m", "Stall 7 N.m / peak", "Worst hold without spring N.m", "Front pleat allowance mm", "Back pleat allowance mm"], rows))
    L.append("\n**Side-bend OPTION (not in the baseline; Craig said no side bend at 4:05 AM PT): MX-64AT through 2:1, ±20°.**\n")
    rows = []
    for n in SIZES:
        p = spine_pitch(n)
        rows.append([n, f(p["side_grav"], 2), f(p["side_skin"], 2), f(p["side_need"], 2), f"{p['side_stall']:.2f} / {p['side_cont']:.2f}", f(p["side_m_cont"], 2), f(p["side_noload"], 0)])
    L.append(tbl(["Size", "Gravity at 20° N.m", "Skin (pleated) N.m", "Hold N.m", "Stall / cont N.m", "Cont / hold", "No-load deg/s"], rows))
    return "\n".join(L)


def block_hands():
    L = ["**Key pinch force at the thumb pad, N (rated – stall, at sheath efficiency 0.5 – 0.7), against the size-scaled human key pinch** (Mathiowetz 1985 men / women mean x robot mass / 84.1 kg, the repo's force rule).\n"]
    rows = []
    for n in SIZES:
        h = hands(n)
        p = h["pinch"]
        rows.append([n, f(h["target_n"], 1)] + [f"{p[k]['rated_n'][0]:.1f}–{p[k]['rated_n'][1]:.1f} / {p[k]['stall_n'][0]:.1f}–{p[k]['stall_n'][1]:.1f}" for k in ("today", "sts3032_10mm", "sts3215_10mm")]
                    + [f(p["sts3215_10mm"]["tendon_stall_n"], 0), f(p["sts3215_10mm"]["joint_speed"], 0)])
    L.append(tbl(["Size", "Target N", "Today: STS3032, 6 mm drum (rated / stall)", "STS3032, 10 mm drum", "STS3215, 10 mm drum (recommended)", "STS3215 tendon at stall N", "Joint no-load deg/s"], rows))
    L.append("\n**Wrist flexion holding the hand level with the full-body hand layer (STS3032, rated 0.147 N.m).**\n")
    rows = []
    for n in SIZES:
        h = hands(n)
        rows.append([n, f(h["hand_g"], 0), f(h["fill_g"], 0), f(h["wrist_tau"], 3), f(100 * h["wrist_frac_unstaged"], 0) + " %",
                     (f"{h['wrist_ratio']:.1f}:1" if h["wrist_ratio"] > 1 else "none"), f(100 * h["wrist_frac"], 0) + " %", f(h["wrist_noload"], 0),
                     f(h["payload_g"], 0), f(h["splay_tip_open_mm"], 1)])
    L.append(tbl(["Size", "Hand g (with splay yokes and sensors)", "of which hand layer g", "Wrist torque N.m", "of the STS3032 rating", "Stage (Craig pick 6)",
                  "of the rating at the stage (x ratio x 0.95)", "Wrist no-load deg/s", "Payload left at rated, g (at 0.75 hand length)", "Fingertip opening at 20° splay mm"], rows))
    L.append(f"\n**Where the hand actuators sit (Craig 5:35 PM PT, picks 1 and 2; chest tables in CHEST_AND_ARMS.md, numbers in HAND_DESIGN.md section 11 and Table 7).** Chest pack, except four power flexors in the pelvis bay at M and {STAGGER['HD-M']['upper']} / {STAGGER['L']['upper']} / {STAGGER['HD']['upper']} STS3032 per upper arm at HD-M / L / HD; no forearm slots. The wrist payload and pinch figures above are unchanged by it.")
    return "\n".join(L)


def block_legs():
    L = ["**Subtalar (item 3): the ankle roll axis re-clocked to 40° oblique (Craig 4:05 AM PT), driven through a 1 : 1.3 push-rod lever.**\n"]
    rows = []
    for n in SIZES:
        t = subtalar(n)
        rows.append([n, f(t["frontal_at_35"], 1), f(t["adduction_at_35"], 1), f(t["inv_axis"], 1), f(t["ev_axis"], 1), f(t["stock_frontal_stall"], 2), f(t["frontal_stall"], 2), f(t["noload"], 0), f(t["tilt_rise_mm"], 1)])
    L.append(tbl(["Size", "Frontal roll at 35° about the axis", "Adduction (toe-in) at 35°", "Axis angle for 35° inversion", "Axis angle for 15° eversion", "Stock frontal stall N.m",
                  "Re-clocked frontal stall N.m (lever)", "No-load deg/s", "Height gain if the servo were tilted in place mm"], rows))
    L.append("\n**Knee twist (item 7): passive ±15°, torsion stage k = 3.0 N.m/rad, hard stop at ±17°.**\n")
    rows = []
    for n in SIZES:
        k = knee_twist(n)
        rows.append([n, f(k["tau_at_stop"], 2), f"{k['hip_stall']:.2f} / {k['hip_cont']:.2f}", f(k["skin_tight"], 3), f(k["skin"], 3), f(k["shear"], 2), f(k["pleat_mm"], 1)])
    L.append(tbl(["Size", "Torque at 15° N.m", "Hip yaw stall / cont N.m", "Skin twist tight N.m", "Pleated N.m", "Tight-sleeve shear strain", "Pleat allowance mm"], rows))
    L.append("\n**Hip flexion (item 8): deepest flat-foot squat, today's soft limit vs 120° (planar CoM model, ESTIMATE; CoM in the middle 80 % of the foot, dorsiflexion ≤ 28°, knee ≤ 135°).**\n")
    rows = []
    for n in SIZES:
        h = hip120(n)
        a, b = h["today"], h["at120"]
        rows.append([n, f(D["hip_flex_soft"][n], 1), f"{a['hip_h']:.0f} ({100 * a['frac']:.0f} %)", f"{a['knee']} / {a['dorsi']} / {a['hip_flex']:.0f}",
                     f"{b['hip_h']:.0f} ({100 * b['frac']:.0f} %)", f"{b['knee']} / {b['dorsi']} / {b['hip_flex']:.0f}", f(a["hip_h"] - b["hip_h"], 0), f(h["pleat_120"], 1)])
    L.append(tbl(["Size", "Soft limit today °", "Deepest hip height today mm (of standing)", "Knee / dorsi / hip flex used °", "At 120° mm", "Knee / dorsi / hip flex used °", "Extra depth mm", "Hip pleat allowance at 120° mm"], rows))
    return "\n".join(L)


def block_upper():
    L = ["**Neck side bend (item 4): ±30° roll stage between the neck tilt and the head yaw; head-load check (Craig: STS3032 if it passes, else STS3215; pass = rated torque ≥ 2 x the static need).**\n"]
    rows = []
    for n in SIZES:
        k = neck(n)
        rows.append([n, f(k["m_kg"] * 1000, 0), f(k["grav"], 4), f(k["skin"], 4), f(k["static"], 4), f(k["need"], 4), f(k["servos"]["STS3032"]["rated_margin"], 2), f(k["servos"]["STS3032"]["stall_margin"], 1), k["pick"], f(k["tilt_add"], 4)])
    L.append(tbl(["Size", "Head g", "Gravity at 30° N.m", "Skin (slack band) N.m", "Static need N.m (worst of bare, skin-on)", "Peak need N.m", "STS3032 rated / static", "STS3032 stall / peak", "Pick", "Added neck-tilt load N.m"], rows))
    L.append("\n**Head turn (item 9): ±80° on the existing STS3032 head yaw.**\n")
    rows = []
    for n in SIZES:
        k = neck(n)
        rows.append([n, f(k["yaw_need"], 4), f(k["yaw_hold"], 4), f(STS3032["cont_nm"] / k["yaw_hold"], 2), f(k["yaw_skin_tight"], 3), f(k["yaw_stall_margin"], 1), f(k["yaw_speed_need"], 0), f(k["yaw_noload"], 0), f(k["shear"], 2), f(k["yaw_pleat_mm"], 1), f(k["loop_mm"], 0)])
    L.append(tbl(["Size", "Peak need N.m (slack band)", "Hold at 80° N.m", "Rated / hold", "Skin twist at 80°, tight sleeve N.m", "Stall / peak", "Speed need deg/s", "No-load deg/s", "Tight-sleeve shear", "Slack allowance mm", "Cable loop extra mm"], rows))
    L.append("\n**Shoulder girdle (item 5), per side: MX-64AT elevation through 3:1 with a spring carrying 0.6 of the hanging-arm moment; XM430-W350-T protraction direct.**\n")
    rows = []
    for n in SIZES:
        g_ = girdle(n)
        rows.append([n, f(g_["arm_kg"], 2), f(g_["lever_mm"], 1), f(g_["hold_hang"], 2), f(g_["hold_abd"], 2), f"{g_['stall']:.2f} / {g_['cont']:.2f}", f(g_["m_hang"], 1), f(g_["m_abd_cont"], 2),
                     f(g_["m_peak"], 1), f(g_["prot_need"], 3), f(g_["rise_mm"], 1), f(g_["fwd_mm"], 1)])
    L.append(tbl(["Size", "Arm kg (skin-on)", "Lever mm", "Hold, arm hanging N.m", "Hold, arm out level N.m", "Elev stall / cont N.m", "Cont / hang", "Cont / arm out", "Stall / peak", "Protraction need N.m",
                  "Shoulder rise at 30° mm", "Shoulder forward at 25° mm"], rows))
    return "\n".join(L)


def chest_fill(n):
    """Servo-body volume above the waist against the chest volume above the waist (cm3). Bodies only: no structure, wiring,
    upper pod half or skin. The AK45-10 as a 53 x 43 mm cylinder; the others as boxes from sim/mujoco/servos.py."""
    d, w, h = torso_dims(n)
    chest = d * w * h * (1 - D["waist_frac"]) / 1000
    box = lambda sv: sv["dims_mm"][0] * sv["dims_mm"][1] * sv["dims_mm"][2] / 1000
    new = dict(ak45=math.pi * 26.5 ** 2 * 43.0 / 1000, girdle=2 * (box(MX64) + box(XM430)), splay=8 * box(STS3032),
               key_pinch_swap=2 * (box(STS3215) - box(STS3032)))
    today = 32 * box(STS3032)
    tot = sum(new.values()) + today
    return dict(chest=chest, new=sum(new.values()), parts=new, today=today, frac=tot / chest)


# ================================================================================================= round 2: chest and arms (Craig's picks 1, 2, 7, 10)
def _box(sv):
    return sv["dims_mm"][0] * sv["dims_mm"][1] * sv["dims_mm"][2] / 1000


AK45_CM3 = math.pi * 26.5 ** 2 * 43.0 / 1000


def hand_count(n):
    """Hand servos (both hands): today 32 (15 + opposition per hand); full articulation adds 4 splay per hand. Pick 11 at S, HD-S, M:
    DIP coupled to PIP (-4 per hand) and one coupled-splay servo per hand, in the upper arm."""
    if n in COUPLED:
        return dict(chest=32 - 8, splay=2, splay_where="upper arm, 1 per arm, fan linkage", total=32 - 8 + 2, per_hand_bus=(32 - 8 + 2) // 2)
    return dict(chest=32 + 8, splay=8, splay_where="chest, 4 per hand", total=40, per_hand_bus=20)


def bus_load(n):
    """Pick 7 bus per hand: SYNC WRITE bytes = 8 + 8 per servo (docs/mechanical/HANDS.md section 6: 20 servos 168 bytes), 1 Mbaud
    -> 0.01 ms per byte; limit 3.7 ms (B16)."""
    k = hand_count(n)["per_hand_bus"]
    b = 8 + 8 * k
    return dict(servos=k, bytes=b, ms=b * 0.01, limit_ms=3.7)


def arm_pack(n):
    """Pick 1 study: could the 40 hand servos (20 per hand) sit in the upper arms? Upper-arm bar inner section and free length
    (between the shoulder-yaw XM430 and the elbow pivot zone), STS3032 that fit (cad/arm_articulation.scad part="upper_arm_pack"),
    and what a full move would do to the arm (hypothetical: it does not fit)."""
    v = SNAP[n]
    s, wk, L, FL = v["s"], WALL_K.get(n, 1.0), v["L"], v["FL"]
    inner = (31 * s - 4 * wk, 22 * s - 4 * wk)
    free = L - 20 * s - XM430["dims_mm"][1]
    fit_x = inner[0] >= STS3032["dims_mm"][0] + 1 and inner[1] >= STS3032["dims_mm"][1] + 1
    n_fit = int(free // (STS3032["dims_mm"][2] + 1.0)) if fit_x else 0
    fits_3215 = inner[0] >= STS3215["dims_mm"][1] + 1 and inner[1] >= STS3215["dims_mm"][2] + 1
    layer = HUMAN_LAYER_MM["upper_arm"] * v["H"] / 1740
    # hypothetical move: 20 STS3032 + spools per arm at mid upper arm
    add = 20 * STS3032["mass_g"] + 20 * 1.75 * s
    sp, sr, ua, fa, wa, wb, hd = v["arm"]
    hl = v["hand_env"][2]
    segs = [(ua, L / 2), (fa, L + FL / 2), (wa + wb, L + FL), (hd, L + FL + hl / 2)]
    tau_out = sum(m * r for m, r in segs) * 1e-6 * G
    I_sw = sum(m * r ** 2 for m, r in segs) * 1e-9
    d_tau = add * (L / 2) * 1e-6 * G
    d_I = add * (L / 2) ** 2 * 1e-9
    one = STS3032["mass_g"] + SPLAY_FAN_G   # pick 11: the coupled-splay servo per arm at S, HD-S, M
    return dict(one_g=one, d_tau_one=one * (L / 2) * 1e-6 * G, d_tau_one_frac=one * (L / 2) / sum(m * r for m, r in segs),
                inner=inner, free_mm=free, n_fit=n_fit, need=20, fits_sts3215=fits_3215, layer_mm=layer, add_g=add,
                tau_out=tau_out, d_tau=d_tau, d_tau_frac=d_tau / tau_out, I_swing=I_sw, d_I_frac=d_I / I_sw)


def packing(n, built, hand_parts="full", move_hands=False, pitch="AK45-10", pack_hand=None, struct=None, depth=None):
    """Pick 1 re-check (cm3): servo envelopes (hand servos x PACK_HAND, others x PACK_OTHER) + the upper pod contents + the hand
    nodes + STRUCT_WIRING of the space, against the whole torso, or against the chest above the waist (0.60 of the torso height)
    once the waist rotation splits the torso. ESTIMATE volume screen; a 3D layout re-check is open (docs/OPEN_FLAGS.md E72)."""
    d, w, h = torso_dims(n)
    d = d if depth is None else depth
    ph = PACK_HAND if pack_hand is None else pack_hand
    sw = STRUCT_WIRING if struct is None else struct
    split = "1 spine rotation" in built
    space = d * w * h / 1000 * ((1 - D["waist_frac"]) if split else 1.0)
    c = {}
    hc = hand_count(n)
    hb = "2 hands and wrists" in built
    cpl = hb and n in COUPLED and hand_parts != "sensors"
    if not move_hands:
        c["hand servos today (32 STS3032)" if not cpl else "hand servos, DIP coupled (24 STS3032)"] = (24 if cpl else 32) * _box(STS3032) * ph
    if hb:
        if hand_parts == "full" and not move_hands and n not in COUPLED:
            c["8 splay STS3032"] = 8 * _box(STS3032) * ph
        if hand_parts in ("full", "no splay") and not move_hands:
            c["2 key-pinch STS3215 swaps"] = 2 * (_box(STS3215) - _box(STS3032)) * ph
        if hand_parts in ("full", "no swap"):
            c["2 hand nodes"] = 2 * HAND_NODE["cm3"]
    if "6 spine bending" in built:
        c["spine pitch " + pitch] = (AK45_CM3 if pitch == "AK45-10" else _box(MX64)) * PACK_OTHER
    if "1 spine rotation" in built:
        c["waist XM430"] = _box(XM430) * PACK_OTHER
    if "5 shoulder girdle" in built:
        c["girdle 2 MX-64AT + 2 XM430"] = 2 * (_box(MX64) + _box(XM430)) * PACK_OTHER
    c["upper pod contents"] = POD_UPPER_CM3[n]
    c["structure and wiring"] = sw * space
    tot = sum(c.values())
    return dict(space=space, split=split, parts=c, total=tot, frac=tot / space)


def _rank_depth(n):
    """The pick 1 build ranking is a screen decision Craig approved at the torso depth of that day; the HD-S deepening (pick 2 and HN9) is not fed back into it."""
    d = torso_dims(n)[0]
    return d - HDS_TORSO_EXTRA_MM if n == "HD-S" else d


def build(n):
    """Pick 1: walk Craig's ranking; non-chest items are built; at the first chest item that fails the re-check (fill > 100 %),
    build only what of it fits (hands: sensors, then the key-pinch swaps) and stop adding chest servos."""
    built, steps, parts, stopped = [], [], "full", None
    for k in RANKING:
        if k not in CHEST_ITEMS:
            built.append(k)
            continue
        if stopped:
            steps.append((k, None, "waits"))
            continue
        trial = packing(n, built + [k], depth=_rank_depth(n))
        if trial["frac"] <= 1.0:
            built.append(k)
            steps.append((k, trial["frac"], "built"))
            continue
        if k == "2 hands and wrists":
            for hp in (("no swap", "sensors") if n in COUPLED else ("no splay", "sensors")):
                tr = packing(n, built + [k], hand_parts=hp, depth=_rank_depth(n))
                if tr["frac"] <= 1.0 or hp == "sensors":
                    built.append(k)
                    parts = hp
                    steps.append((k, trial["frac"], f"partial: {hp} ({100 * tr['frac']:.0f} %)"))
                    break
        else:
            steps.append((k, trial["frac"], "fails, waits"))
        stopped = k
    today = packing(n, [k for k in RANKING if k not in CHEST_ITEMS], depth=_rank_depth(n))
    return dict(built=built, hand_parts=parts, steps=steps, today=today, final=packing(n, built, hand_parts=parts, depth=_rank_depth(n)), stopped=stopped)


def power_flexor_cm3(packed=True):
    """Hand pick 3a: 8 long-finger MCP servos go from the STS3032 body to the STS3215-class body, cm3 per robot (249 cm3 of body;
    x PACK_HAND = 2.0 for the packed envelope the re-check uses for hand servos)."""
    v = POWER_FLEXORS * (_box(STS3215) - _box(STS3032))
    return v * PACK_HAND if packed else v


def chest_with_flexors(n):
    """The as-built chest (build(n)) plus the pick 3a power flexors, on the re-check screen basis (hand servos 2.0 x, structure 20 %) at the real torso depth
    (HD-S: the pick 2 torso), and again at the packing levers (1.5 x, 15 %; Craig 5:35 PM PT, UNMEASURED). The build ranking of pick 1 is left as approved."""
    b = build(n)
    fin = packing(n, b["built"], hand_parts=b["hand_parts"])
    tot = fin["total"] + power_flexor_cm3(True)
    lev = packing(n, b["built"], hand_parts=b["hand_parts"], pack_hand=PACK_HAND_LEVER, struct=STRUCT_LEVER)
    lev_tot = lev["total"] + power_flexor_cm3(False) * PACK_HAND_LEVER
    return dict(space=fin["space"], before=fin["frac"], packed_cm3=power_flexor_cm3(True), body_cm3=power_flexor_cm3(False),
                after=tot / fin["space"], over_cm3=max(0.0, tot - fin["space"]), mass_g=POWER_FLEXORS * (STS3215["mass_g"] - STS3032["mass_g"]),
                lever_after=lev_tot / lev["space"], lever_over_cm3=max(0.0, lev_tot - lev["space"]))


def _abreast(w, d):
    """STS3032 per cross-section slice, orientation search, 1 mm gaps."""
    sv = STS3032["dims_mm"]
    return max(int((w + 1) // (a + 1)) * int((d + 1) // (b + 1)) for a, b in ((sv[0], sv[1]), (sv[1], sv[0])))


def upper_arm_slots(n):
    """STS3032 slots per upper arm: geometry (abreast x in line, 1 mm gaps) against the PACK_ARM fill rule, less the coupled-splay fan servo at S, HD-S, M.
    The STS3215 (24.7 x 35.0 x 45.2 mm) fits no arm bar, so only STS3032 servos can move."""
    a = arm_pack(n)
    w, d = a["inner"]
    gross = w * d * a["free_mm"] / 1000.0
    geo = int(a["free_mm"] // (STS3032["dims_mm"][2] + 1.0)) * _abreast(w, d)
    fill = int(gross // (PACK_ARM * _box(STS3032)))
    used = 1 if n in COUPLED else 0
    return dict(gross=gross, geo=geo, fill=fill, used=used, free=max(0, min(geo, fill) - used))


def stagger_layout(n):
    """Picks 1 and 2 (Craig 5:35 PM PT 2026-12-11): the as-built chest of the pick 1 ranking plus the pick 3a power flexors at the packing levers, then the
    staggered layout of STAGGER (flexors to the pelvis bay at M, STS3032 servos to the upper arms at HD-M, L, HD). Returns the fill of every compartment, the
    arm inertia change per arm and the CoM change. ESTIMATES (volume screen; levers unmeasured, 3D layout E72)."""
    import arm_wrist as W
    import full_articulation_timeline as T
    st = STAGGER[n]
    b = build(n)
    ph = PACK_HAND_LEVER
    lev = packing(n, b["built"], hand_parts=b["hand_parts"], pack_hand=ph, struct=STRUCT_LEVER)
    scr = packing(n, b["built"], hand_parts=b["hand_parts"])
    b3, b15 = _box(STS3032), _box(STS3215)
    k_up, k_pel = st["upper"], st["pelvis"]
    chest_lever = lev["total"] + POWER_FLEXORS * (b15 - b3) * ph
    chest = chest_lever - k_pel * b15 * ph - 2 * k_up * b3 * ph          # a flexor moved out takes its body and the STS3032 slot it replaced
    pel_free = T.bay_free(n)[0] + T.band_free(n)["free"]
    ua = upper_arm_slots(n)
    r = W.row(n)
    fa = W.forearm(n)
    fa_gross = r["in_w"] * r["in_d"] / 1000.0 * fa["free"]
    s = SNAP[n]["s"]
    th = SNAP[n]["torso_h"]
    m_servo = STS3032["mass_g"] + 1.75 * s                                 # arm_pack(): servo plus spool and bracket
    ap = arm_pack(n)
    r_mm = 10 * s + XM430["dims_mm"][1] + ap["free_mm"] / 2.0               # centre of the free zone below the shoulder axis
    m_arm = k_up * m_servo
    d_I = m_arm * 1e-3 * ((r_mm * 1e-3) ** 2 + (ap["free_mm"] * 1e-3) ** 2 / 12.0)
    d_mr = m_arm * 1e-3 * r_mm * 1e-3
    mg = SNAP[n]["complete"][1] * 1000.0
    dz_arm = 2 * m_arm * (r_mm - 0.3 * th)                                  # g mm down: from the chest centroid (0.3 of the torso height below the top) to the slot
    dz_pel = k_pel * STS3215["mass_g"] * 0.6 * th                           # chest centroid to the pelvis bay: 0.6 of the torso height (ESTIMATE)
    return dict(n=n, k_up=k_up, k_pel=k_pel, space=lev["space"], space_screen=scr["space"],
                chest_screen=(scr["total"] + power_flexor_cm3(True)) / scr["space"], chest_lever=chest_lever / lev["space"], chest=chest / lev["space"],
                pel_free=pel_free, pel_cm3=k_pel * b15 * ph, pel_fill=(k_pel * b15 * ph / pel_free if k_pel else 0.0),
                ua_gross=ua["gross"], ua_slots=ua, ua_fill=(ua["used"] + k_up) * PACK_ARM * b3 / ua["gross"], ua_ok=k_up <= ua["free"],
                fa_gross=fa_gross, fa_fill=3 * b3 * PACK_OTHER / fa_gross,
                m_arm_g=m_arm, d_I=d_I, I_arm=ap["I_swing"], d_I_frac=d_I / ap["I_swing"], d_mr=d_mr, mr_arm=ap["tau_out"] / G, r_mm=r_mm,
                d_com_mm=-(dz_arm + dz_pel) / mg, sheath_g=2 * k_pel * th * 5.2 / 1000.0,
                over_cm3=max(0.0, chest - lev["space"]))


def hds_torso():
    """Pick 2 (option 1): the HD-S torso depth and the shell and skin it adds (ESTIMATE, +-30 %; the S method of bom/torso_shell.py delta_s())."""
    sys.path.insert(0, HERE)
    import torso_shell as TS
    g = TS.geo("HD-S")
    old = SNAP["HD-S"]["torso_env"][0]
    dd = HDS_TORSO_EXTRA_MM
    area = 2 * g["Ht"] * dd + g["W"] * dd
    shell_g = area * TS.WALL_MM * g["k"] / 1000.0 * TS.RESIN
    skin_g = area * g["skin"] / 1000.0 * TS.SKIN_G_CM3
    return dict(old=old, new=old + dd, dd=dd, area=area, shell_g=shell_g, skin_g=skin_g, tot_g=shell_g + skin_g, rule=TS.td_rule("HD-S"))


def block_flexors():
    L = ["\n**Chest pack with the hand baseline (Craig's hand picks, 2026-12-11 4:30 PM PT; packing picks 5:35 PM PT).** Pick 3a puts a power-flexor class (STS3215 class; the part is for the fabricator) "
         f"on each long finger's MCP: {POWER_FLEXORS} servos per robot, +{POWER_FLEXORS * (STS3215['mass_g'] - STS3032['mass_g']):.0f} g and "
         f"+{power_flexor_cm3(False):.0f} cm³ of servo body (+{power_flexor_cm3(True):.0f} cm³ packed at the re-check's 2 × hand-servo factor). "
         "Fill below is the as-built chest of the table above plus that packed volume; the pick 1 build ranking is left as approved (it is run at the torso depth Craig approved before the HD-S pick 2 deepening).\n"]
    rows = []
    for n in SIZES:
        c = chest_with_flexors(n)
        tb = totals_built(n)
        rows.append([n, f(c["space"], 0), f"{100 * c['before']:.0f} %", f"{100 * c['after']:.0f} %", f(c["over_cm3"], 0),
                     f"{tb['new'][1]:.2f}", f(tb["cap_margin"]), "over 100 %" if c["after"] > 1.0 else "fits"])
    L.append(tbl(["Size", "Space cm³ (HD-S at the pick 2 torso)", "Built fill before pick 3a", "Built fill with pick 3a (screen: hand servos 2.0 ×, structure 20 %)", "Over the space, cm³", "New kg high (with picks 3a, 4a)",
                  "Margin to 40.82 kg", "Chest volume budget, screen basis"], rows))
    L.append(f"\n**Packing levers and staggered layout (Craig 5:35 PM PT, picks 1 and 2; HN8 resolved pending merge).** Hand servos packed at {PACK_HAND_LEVER} × (was {PACK_HAND}) and structure and wiring "
             f"{100 * STRUCT_LEVER:.0f} % of the space (was {100 * STRUCT_WIRING:.0f} %): **UNMEASURED ESTIMATES**, to be checked by a bench pack (B71) and a 3D layout (E72), for the fabricator. "
             f"Layout by size: S levers only; HD-S levers and the +{HDS_TORSO_EXTRA_MM} mm torso; M four power flexors in the pelvis bay; HD-M, L and HD two, three and two STS3032 per upper arm; "
             f"no forearm slots. Arm compartments keep the screen's {PACK_ARM} ×; the forearm column is the three wrist and roll servos at 1.3 ×, unchanged.\n")
    rows = []
    for n in SIZES:
        s = stagger_layout(n)
        rows.append([n, f(s["space"], 0), f"{100 * s['chest_screen']:.1f} %", f"{100 * s['chest_lever']:.1f} %", f"{s['k_pel']} flexors / {s['k_up']} per arm",
                     f"{100 * s['chest']:.1f} %", (f"{100 * s['pel_fill']:.0f} % of {s['pel_free']:.0f} cm³" if s["k_pel"] else "-"),
                     f"{100 * s['ua_fill']:.0f} % of {s['ua_gross']:.1f} cm³", f"{100 * s['fa_fill']:.0f} % of {s['fa_gross']:.1f} cm³",
                     (f"+{s['m_arm_g']:.0f} g, +{s['d_I'] * 1e3:.2f}e-3 kg·m² (+{100 * s['d_I_frac']:.1f} %)" if s["k_up"] else "none"),
                     f"{s['d_com_mm']:+.2f} mm" + (f", +{s['sheath_g']:.1f} g sheath" if s["k_pel"] else "")])
    L.append(tbl(["Size", "Chest space cm³", "Chest, screen 2.0 ×", "Chest, levers", "Moved out of the chest", "Chest, staggered", "Pelvis bay", "Upper arm", "Forearm",
                  "Added per arm, shoulder inertia", "CoM height change (ESTIMATE)"], rows))
    h = hds_torso()
    L.append(f"\n**HD-S torso (pick 2, then HN9).** Craig approved 87.5 mm, pod flush, at 6:08 PM PT (it was +11.6 mm, 86.85 mm, at 5:35 PM PT). Depth {h['old']:.2f} → {h['new']:.2f} mm (+{h['dd']:.2f}); shell +{h['shell_g']:.0f} g and skin +{h['skin_g']:.0f} g = **+{h['tot_g']:.0f} g** (±30 %, the S method of "
             f"`bom/torso_shell.py`). The pod rule of `docs/mechanical/TORSO_SHELL.md` (torso depth ≥ pod depth) gives {h['rule']:.1f} mm: the picked depth meets it ({h['new'] - h['rule']:+.2f} mm).")
    return "\n".join(L)


def hand_parts_g(a2, parts):
    keep = dict(full=list(a2), **{"no splay": ["key_pinch_servo_swap", "touch_sensing", "wrist_stage"], "sensors": ["touch_sensing", "wrist_stage"],
                                  "no swap": [k for k in a2 if k != "key_pinch_servo_swap"]})[parts]
    return sum(v for k, v in a2.items() if k != "total" and k in keep)


def totals_built(n):
    a, _ = added_g(n)
    b = build(n)
    g = 0.0
    for k in b["built"]:
        g += hand_parts_g(a[k], b["hand_parts"]) if k == "2 hands and wrists" else a[k]["total"]
    lo, hi = SNAP[n]["complete"]
    add = g / 1000
    return dict(added=add, new=(lo + add, hi + add), cap_margin=CAP_KG - (hi + add), ceiling_margin=CEILING_KG - (hi + add))


def hds_pack():
    m = SNAP["HD-S"]["complete"][1] * 1000
    mom = HDS_PACK["pack_g"] * HDS_PACK["back_mm"] + HDS_PACK["decks_g"] * HDS_PACK["decks_back_mm"]
    return dict(com_back_mm=mom / m, short_mm=HDS_PACK["need_mm"] - HDS_PACK["back_mm"], **HDS_PACK)


def block_chest2():
    L = ["**Packaging re-check (pick 1), volumes in cm³ (ESTIMATES).** Hand servos at 2 × their body volume, other servos at 1.3 ×, the upper pod contents, the hand nodes, and 20 % of the space for structure and wiring. The space is the whole torso until the waist rotation is built, then the chest above the waist (0.60 of the torso height).\n"]
    rows = []
    for n in SIZES:
        t0 = packing(n, [])
        hands_full = packing(n, ["2 hands and wrists"])
        all9 = packing(n, RANKING)
        all9m = packing(n, RANKING, move_hands=True)
        mx = packing(n, ["2 hands and wrists", "6 spine bending"], pitch="MX-64AT")
        ak = packing(n, ["2 hands and wrists", "6 spine bending"])
        rows.append([n, f(t0["space"], 0), f"{100 * t0['frac']:.0f} %", f"{100 * hands_full['frac']:.0f} %", f"{100 * ak['frac']:.0f} % / {100 * mx['frac']:.0f} %",
                     f"{100 * all9['frac']:.0f} %", f"{100 * all9m['frac']:.0f} %"])
    L.append(tbl(["Size", "Torso volume", "Today", "+ hands (full; S, HD-S, M with pick 11)", "+ spine bend: AK45-10 / MX-64AT 3:1", "All nine (chest above the waist)", "All nine, 40 hand servos moved out"], rows))
    L.append("\n**Build per size in Craig's ranking order** (hip 120, head 80, neck bend, ankle, knee twist, hands, spine bend, spine rotation, girdle). The five non-chest items are built at every size; the chest items in order until one fails.\n")
    rows = []
    for n in SIZES:
        b = build(n)
        st = {k: (s_, fr) for k, fr, s_ in b["steps"]}
        cell = lambda k: (st[k][0] + (f" ({100 * st[k][1]:.0f} %)" if st[k][1] is not None and st[k][0] in ("built", "fails, waits") else ""))  # noqa: E731
        rows.append([n, f"{100 * b['today']['frac']:.0f} %", cell("2 hands and wrists"), cell("6 spine bending"), cell("1 spine rotation"), cell("5 shoulder girdle"),
                     f"{100 * b['final']['frac']:.0f} %"])
    L.append(tbl(["Size", "Today (non-chest items add no chest volume)", "Hands", "Spine bend (AK45-10)", "Spine rotation", "Shoulder girdle", "Built fill"], rows))
    L.append("\n**Mass as built** (the items above; hands partial where marked) against Craig's 40.82 kg (90 lb) cap and his 68.04 kg (150 lb) ceiling; all nine for reference.\n")
    rows = []
    for n in SIZES:
        tb, ta = totals_built(n), totals(n)
        rows.append([n, f(tb["added"]), f"{tb['new'][0]:.2f} / {tb['new'][1]:.2f}", f(tb["cap_margin"]), f(tb["ceiling_margin"]), f(ta["added"]), f"{ta['new'][1]:.2f}", f(ta["cap_margin"])])
    L.append(tbl(["Size", "Added as built kg", "New kg (low / high)", "Margin to 40.82 kg", "Margin to 68.04 kg", "All nine: added kg", "All nine: high kg", "All nine: margin to 40.82 kg"], rows))
    return "\n".join(L)


def block_arms():
    L = ["**Upper-arm pack (pick 1 study): STS3032 that fit inside the upper-arm bar** (`cad/arm_articulation.scad` part `upper_arm_pack`; bar 31 s × 22 s, wall 2 × wall factor, free length = upper arm − 2 × 10 s pivot zones − the 46.5 mm shoulder-yaw XM430). A full move needs 20 per arm.\n"]
    rows = []
    for n in SIZES:
        a = arm_pack(n)
        rows.append([n, f"{a['inner'][0]:.1f} × {a['inner'][1]:.1f}", f(a["free_mm"], 1), str(a["n_fit"]), "no" if not a["fits_sts3215"] else "yes", f(a["layer_mm"], 1),
                     f(a["add_g"], 0), f"+{a['d_tau']:.2f} N·m (+{100 * a['d_tau_frac']:.0f} %)", f"+{100 * a['d_I_frac']:.0f} %"])
    L.append(tbl(["Size", "Bar inner mm", "Free length mm", "STS3032 that fit", "STS3215 fits", "Human-outline layer mm", "Hypothetical move: g per arm",
                  "Shoulder arm-out torque", "Arm swing inertia"], rows))
    L.append("\n**Hand servos and the bus per hand (picks 7 and 11).** S, HD-S and M: DIP coupled to PIP on the four long fingers and one coupled-splay servo per arm in the upper arm; HD-M, L and HD: the full count. Hand-bus SYNC WRITE = 8 + 8 bytes per servo at 1 Mbaud against B16's 3.7 ms.\n")
    rows = []
    for n in SIZES:
        hc, bl, a = hand_count(n), bus_load(n), arm_pack(n)
        rows.append([n, str(hc["chest"]), f"{hc['splay']} ({hc['splay_where']})", str(hc["total"]), f"{bl['servos']} servos, {bl['bytes']} bytes, {bl['ms']:.2f} ms",
                     (f"+{a['one_g']:.0f} g, +{a['d_tau_one']:.3f} N·m (+{100 * a['d_tau_one_frac']:.1f} %)" if n in COUPLED else "none")])
    L.append(tbl(["Size", "Hand servos in the chest (both hands)", "Splay servos", "Hand servos total", "Each hand bus", "Upper-arm splay servo: mass and shoulder arm-out torque per arm"], rows))
    h = hds_pack()
    L.append(f"\n**HD-S pack (pick 10).** Against the rear wall the 6S1P pack moves back {h['back_mm']:.3f} mm and the converter stack on it {h['decks_back_mm']:.3f} mm "
             f"(1 mm to the rear top bosses; it overhangs the pack front by {h['back_mm'] - h['decks_back_mm']:.2f} mm, deck tray {h['deck_tray_g']:.0f} g). Robot CoM moves back "
             f"{h['com_back_mm']:.2f} mm at the high HD-S mass. Hip flexion reaches {h['hip_soft_moved']:.0f}° (today 96°); 120° needs the pack {h['need_mm']:.1f} mm back, "
             f"{h['short_mm']:.1f} mm more than the bay has. Craig accepted {HDS_HIP_ACCEPTED:.0f}° at HD-S only (5:23 PM PT, pick 12; revisit flag E74).")
    st = {n: stagger_layout(n) for n in SIZES}
    L.append("\n**Hand actuator placement (Craig 5:35 PM PT, picks 1 and 2; tables in CHEST_AND_ARMS.md).** Hand servos and power flexors stay in the chest pack except: M four power flexors in the pelvis bay; HD-M, L, HD " + " / ".join(str(STAGGER[n]["upper"]) for n in ("HD-M", "L", "HD")) + " STS3032 per upper arm (no forearm slots). Chest fill after the placement, S / HD-S / M / HD-M / L / HD: " + " / ".join(f"{100 * st[n]['chest']:.1f} %" for n in SIZES) + " (ESTIMATES; packing levers " + f"{PACK_HAND_LEVER} × and {100 * STRUCT_LEVER:.0f} % unmeasured, for the fabricator to bench).")
    return "\n".join(L)


def block_chest():
    L = ["**Chest packaging (servo bodies only, cm³).** Chest = torso depth × width × the 0.60 of the torso height above the waist.\n"]
    rows = []
    for n in SIZES:
        c = chest_fill(n)
        p = c["parts"]
        rows.append([n, f(c["chest"], 0), f(p["ak45"], 0), f(p["girdle"], 0), f(p["splay"], 0), f(p["key_pinch_swap"], 0), f(c["today"], 0), f(100 * c["frac"], 0) + " %"])
    L.append(tbl(["Size", "Chest volume", "AK45-10", "Girdle (2 MX-64AT + 2 XM430)", "8 splay STS3032", "2 STS3215 swaps", "Today's 32 hand STS3032", "Servo bodies / chest"], rows))
    return "\n".join(L)


BLOCKS = {
    "ARTICULATION_OVERVIEW.md": lambda: block_overview() + "\n\n" + block_breakdown() + "\n\n" + block_chest() + "\n" + block_flexors(),
    "CHEST_AND_ARMS.md": lambda: block_chest2() + "\n" + block_flexors() + "\n\n" + block_arms(),
    "SPINE.md": block_spine,
    "HANDS_WRISTS.md": block_hands,
    "LEGS.md": block_legs,
    "NECK_HEAD_GIRDLE.md": block_upper,
}


def results():
    out = dict(snapshot="main c41ccce, sim/mujoco/build_model.py high case + bom/mass_gaps.py complete_kg()", cap_kg=CAP_KG, ceiling_kg=CEILING_KG, sizes={})
    for n in SIZES:
        a, opt = added_g(n)
        t = totals(n)
        out["sizes"][n] = dict(added_g={k: round(v["total"], 1) for k, v in a.items()}, added_kg=round(t["added"], 3),
                               new_kg=[round(x, 3) for x in t["new"]], cap_margin_kg=round(t["cap_margin"], 3), ceiling_margin_kg=round(t["ceiling_margin"], 3),
                               side_bend_option_kg=round(t["side_opt"], 3), neck_roll_servo=neck(n)["pick"],
                               chest_servo_fill=round(chest_fill(n)["frac"], 3),
                               built=build(n)["built"], hand_parts=build(n)["hand_parts"], built_fill=round(build(n)["final"]["frac"], 3),
                               built_added_kg=round(totals_built(n)["added"], 3), built_new_kg=[round(x, 3) for x in totals_built(n)["new"]],
                               built_cap_margin_kg=round(totals_built(n)["cap_margin"], 3), upper_arm_sts3032_fit=arm_pack(n)["n_fit"],
                               hand_servos=hand_count(n)["total"], hand_servos_chest=hand_count(n)["chest"], hand_bus_ms=round(bus_load(n)["ms"], 2),
                               wrist_ratio=hands(n)["wrist_ratio"], wrist_frac=round(hands(n)["wrist_frac"], 3), waist_margin_cont=round(spine_yaw(n)["margin_cont"], 3))
    return out


def markers(name):
    return (f"<!-- articulation.py BEGIN {name} (generated by bom/articulation.py; do not edit by hand) -->", f"<!-- articulation.py END {name} -->")


def apply(text, name, body):
    b, e = markers(name)
    if b not in text or e not in text:
        return None
    i, j = text.index(b) + len(b), text.index(e)
    return text[:i] + "\n\n" + body + "\n\n" + text[j:]


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    stale = []
    for name, fn in BLOCKS.items():
        p = os.path.join(DOCDIR, name)
        body = fn()
        if mode not in ("--write", "--check"):
            print(f"## {name}\n\n{body}\n")
            continue
        if not os.path.exists(p):
            continue
        old = open(p, encoding="utf-8").read()
        new = apply(old, name, body)
        if new is None:
            stale.append(name + " (markers missing)")
            continue
        if new != old:
            if mode == "--write":
                open(p, "w", encoding="utf-8").write(new)
            else:
                stale.append(name)
    js = json.dumps(results(), indent=1) + "\n"
    if mode == "--write":
        os.makedirs(os.path.dirname(JSON_OUT), exist_ok=True)
        open(JSON_OUT, "w", encoding="utf-8").write(js)
    elif mode == "--check":
        if os.path.exists(JSON_OUT) and open(JSON_OUT, encoding="utf-8").read() != js:
            stale.append("articulation.json")
        if stale:
            print("stale:", ", ".join(stale))
            sys.exit(1)
        print("articulation blocks up to date")


if __name__ == "__main__":
    main()
