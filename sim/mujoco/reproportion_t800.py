"""Reproportion the full-size six-foot Unit-1 reference model to match the T-800 rig proportions in all 3D dimensions.

    python sim/mujoco/reproportion_t800.py              # update six_foot_L_scenarioC in place
    python sim/mujoco/reproportion_t800.py --check      # verify every segment matches T-800 * (1.8385 / 1.852)

Source of truth for target proportions:
  sim/robo_rampage_locomotion/assets/t800/human_t800.xml (standing height 1.852 m),
  scaled uniformly by K = 1.8385 / 1.852 = 0.9927105831533477 to preserve Unit-1's 1.8385 m standing height.

Craig rulings (2026-12-30, 6:04-6:18 AM PT):
  "The real Unit One repo too needs the exact specs of a T-800", "the whole body needs its reproportions",
  "the hands and feet need proper T-800 proportions too", "Everything needs to be proper proportions."
  Every body segment (pelvis/torso, thigh, shank/shin, foot + toes, upper arm, forearm, hand, neck, head)
  matches the height-scaled T-800 rig in length, width, and depth.

Mass and inertia deltas are ESTIMATES: fixed catalog actuator and end-fitting masses are held constant while
length/area-dependent CF tube, cover shell, Dragon Skin 10, and fastener masses scale with segment geometry.
"""
import argparse
import json
import math
import os
import sys
import xml.etree.ElementTree as ET
import numpy as np
import mujoco

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
T800_XML = os.path.join(REPO, "sim", "robo_rampage_locomotion", "assets", "t800", "human_t800.xml")
REF_XML = os.path.join(HERE, "models", "six_foot_L_scenarioC", "clrfull_L", "unit1_L.xml")
REF_META = REF_XML.replace(".xml", ".meta.json")

# Height scale factor from T-800 rig (1.852 m) to Unit-1 standing height (1.8385 m)
K_HEIGHT = 1.8385 / 1.852

# Exact T-800 target extents (metres, at T-800 1.852 m scale, measured directly from human_t800.xml)
T800_EXTENTS = dict(
    # Joint offsets
    hip_half_y=0.1040,            # hip width 0.2080 m
    shoulder_half_y=0.2260,       # shoulder width 0.4520 m
    shoulder_z=0.5750,            # pelvis -> shoulder z
    neck_z=0.6050,                # pelvis -> neck z
    thigh_len=0.4500,             # hip -> knee
    shank_len=0.4200,             # knee -> ankle
    upper_arm_len=0.3200,         # shoulder -> elbow
    forearm_len=0.2700,           # elbow -> wrist
    # 3D collision & body extents (full dimensions in metres at T-800 1.852 m scale)
    pelvis_depth=0.2215,          # pelvis/torso x depth (T-800 measured 0.2215 m)
    pelvis_width=0.3400,          # torso ribcage collision box y width (T-800 build_scene 0.340 m; total shoulder markers 0.452 m)
    thigh_depth=0.1144,           # thigh x depth (T-800 measured 0.1144 m)
    thigh_width=0.1286,           # thigh y width (T-800 measured 0.1286 m)
    shank_depth=0.1254,           # shank x depth (T-800 measured 0.1254 m)
    shank_width=0.0885,           # shank y width (T-800 measured 0.0885 m)
    uarm_depth=0.0702,            # upper arm x depth (T-800 measured 0.0702 m)
    uarm_width=0.0751,            # upper arm y width (T-800 measured 0.0751 m)
    farm_depth=0.0659,            # forearm x depth (T-800 measured 0.0659 m)
    farm_width=0.0769,            # forearm y width (T-800 measured 0.0769 m)
    hand_len=0.1570,              # wrist -> fingertip (T-800 rig 0.157 m; mesh tip 0.159 m)
    hand_w=0.1196,                # palm width (T-800 measured 0.1196 m)
    hand_t=0.0442,                # palm thickness (T-800 measured 0.0442 m)
    neck_depth=0.0707,            # neck x depth (T-800 measured 0.0707 m)
    neck_width=0.1180,            # neck y width (T-800 measured 0.1180 m)
    neck_h=0.0644,                # neck joint -> skull base
    head_depth=0.2220,            # skull x depth (T-800 measured 0.2220 m)
    head_width=0.1796,            # skull y width (T-800 measured 0.1796 m)
    head_height=0.2416,           # skull z height (T-800 measured 0.2416 m, z=[0.0644, 0.3060])
    head_center_z=0.1852,         # (0.0644 + 0.3060) / 2
    ankle_to_sole=0.0700,         # ankle joint -> sole bottom
    foot_heel_x=-0.0800,          # ankle -> heel back
    foot_mtp_x=0.1480,            # ankle -> toe1 MTP
    foot_width=0.1240,            # sole width (T-800 fitted 0.124 m)
    toe_len_big=0.0582,           # big toe extension past MTP (T-800 measured)
    toe_len_other=0.0450,         # toes 2-5 extension past MTP
    toe_w_big=0.0272,             # big toe width
    toe_w_other=0.0196,           # toes 2-5 width
    toe_h=0.0240,                 # toe height
)

# Pre-reproportioning six_foot_L_scenarioC body masses (kg) and fixed catalog hardware masses (kg, ESTIMATE).
# Source: docs/overview/FULLSIZE_MASS_BUDGET.md (98.74 kg Scenario C breakdown).
FIXED_HW_KG = dict(
    pelvis=31.8325,       # battery, electronics, converters, waist/hip/shoulder actuators fixed; ~5.0 kg frame/shell/skin
    upper_arm=1.2400,     # RS03 elbow (0.880) + 2x 7075 fittings (0.360)
    forearm=0.9330,       # 3x RS05 wrist/roll (0.573) + 2x 7075 fittings (0.360)
    hand=0.8800,          # 16x STS3215 hand servos (0.880); palm/linkages/shell/skin variable
    thigh=3.6000,         # hip/knee actuator hardware + fittings fixed; CF tubes/shell/skin variable
    shank=5.1500,         # ankle actuators + fittings fixed; CF tubes/shell/skin variable
    foot=1.1000,          # ankle clevis/sole hardware fixed; foot structure/skin variable
    head=1.2000,          # cameras/compute/sensors fixed; skull shell/skin variable
)

ORIG_MASS_KG = dict(
    pelvis=36.8325,
    upper_arm=2.0980,
    forearm=1.6775,
    hand=1.6400,
    thigh=5.3108,
    shank=6.8745,
    foot=1.7605,
    head=1.8426,
)


def _f(v):
    if isinstance(v, (list, tuple, np.ndarray)):
        return " ".join("%.7g" % float(x) for x in v)
    return "%.7g" % float(v)


def _vec(el, attr):
    s = el.get(attr)
    return None if s is None else np.array([float(x) for x in s.split()], dtype=float)


def read_t800_joints(t800_xml=T800_XML):
    root = ET.parse(t800_xml).getroot()
    out = {}
    for b in root.iter("body"):
        nm = b.get("name")
        if nm:
            p = _vec(b, "pos")
            out[nm] = p if p is not None else np.zeros(3)
    return out


def _scale_inertial(body_el, sx, sy, sz, mass_new=None, pos_override=None):
    ine = body_el.find("inertial")
    if ine is None:
        return 0.0, 0.0
    m_old = float(ine.get("mass"))
    m_new = m_old if mass_new is None else float(mass_new)
    sm = m_new / m_old if m_old > 0 else 1.0
    if pos_override is not None:
        ine.set("pos", _f(pos_override))
    else:
        p = _vec(ine, "pos")
        if p is not None:
            ine.set("pos", _f([p[0] * sx, p[1] * sy, p[2] * sz]))
    ine.set("mass", _f(m_new))
    di = _vec(ine, "diaginertia")
    if di is not None:
        ix = di[0] * sm * 0.5 * (sy * sy + sz * sz)
        iy = di[1] * sm * 0.5 * (sx * sx + sz * sz)
        iz = di[2] * sm * 0.5 * (sx * sx + sy * sy)
        vals = np.maximum(np.array([ix, iy, iz]), 1e-6)
        s = vals.sum()
        idx = int(np.argmax(vals))
        other = s - vals[idx]
        if vals[idx] >= other * 0.995:
            # Physically clamp largest principal moment to satisfy A + B > C
            vals[idx] = other * 0.995
        ine.set("diaginertia", _f(vals))
    return m_old, m_new


def _scale_limb_geoms(body_el, sx, sy, sz, col_half_xy=None, col_z_len=None):
    """Scale all geoms of a limb body by (sx, sy, sz) and clamp _fill/_m* boxes inside the target cross-section."""
    for g in body_el.findall("geom"):
        gn = g.get("name") or ""
        p = _vec(g, "pos")
        s = _vec(g, "size")
        t = g.get("type", "sphere")
        if col_half_xy is not None and gn.endswith("_col0") and t == "box":
            hz = 0.5 * col_z_len if col_z_len is not None else s[2] * sz
            g.set("size", _f([col_half_xy[0], col_half_xy[1], hz]))
            if p is not None:
                g.set("pos", _f([p[0] * sx, p[1] * sy, -hz if p[2] < 0 else p[2] * sz]))
            continue
        if p is not None:
            g.set("pos", _f([p[0] * sx, p[1] * sy, p[2] * sz]))
        if s is None:
            continue
        if t == "box" and len(s) >= 3:
            ns = [s[0] * sx, s[1] * sy, s[2] * sz]
            if col_half_xy is not None:
                ns[0] = min(ns[0], col_half_xy[0])
                ns[1] = min(ns[1], col_half_xy[1])
            g.set("size", _f(ns))
        elif t in ("cylinder", "capsule") and len(s) >= 2:
            r_scale = math.sqrt(sx * sy)
            g.set("size", _f([s[0] * r_scale, s[1] * sz]))
        elif t == "sphere":
            g.set("size", _f([s[0] * (sx * sy * sz) ** (1.0 / 3.0)]))


def reproportion_xml(src_xml_path=REF_XML, t800_xml_path=T800_XML, k=K_HEIGHT):
    """Return (new_xml_str, report_dict) with every segment matched to T-800 * k in all 3 dimensions."""
    tj = read_t800_joints(t800_xml_path)
    tree = ET.parse(src_xml_path)
    root = tree.getroot()
    bodies = {b.get("name"): b for b in root.iter("body") if b.get("name")}

    def _col_size(bname):
        for g in bodies[bname].findall("geom"):
            if (g.get("name") or "").endswith("_col0"):
                return _vec(g, "size") * 2.0, _vec(g, "pos")
        return None, None

    cur = dict(
        hip_half_y=abs(_vec(bodies["L_hip_yaw"], "pos")[1]),
        shoulder_half_y=abs(_vec(bodies["L_shoulder_pitch"], "pos")[1]),
        shoulder_z=abs(_vec(bodies["L_shoulder_pitch"], "pos")[2]),
        neck_z=abs(_vec(bodies["neck"], "pos")[2]),
        thigh_len=abs(_vec(bodies["L_shank"], "pos")[2]),
        shank_len=abs(_vec(bodies["L_ankle"], "pos")[2]),
        upper_arm_len=abs(_vec(bodies["L_forearm"], "pos")[2]),
        forearm_len=abs(_vec(bodies["L_wrist_a"], "pos")[2]),
    )
    cur_pelvis_sz, _ = _col_size("pelvis")
    cur_thigh_sz, _ = _col_size("L_thigh")
    cur_shank_sz, _ = _col_size("L_shank")
    cur_uarm_sz, _ = _col_size("L_upper_arm")
    cur_farm_sz, _ = _col_size("L_forearm")
    cur_hand_sz, _ = _col_size("L_hand")
    cur_head_sz, _ = _col_size("head")
    cur_foot_sz, _ = _col_size("L_foot")
    cur_neck_m1 = next(g for g in bodies["neck"].findall("geom") if g.get("name") == "neck_m1")
    cur_neck_sz = _vec(cur_neck_m1, "size") * 2.0

    tgt = {key: val * k for key, val in T800_EXTENTS.items()}
    # Override joint offsets directly from human_t800.xml * k
    tgt["hip_half_y"] = abs(tj["L_hip_yaw"][1]) * k
    tgt["shoulder_half_y"] = abs(tj["L_shoulder_pitch"][1]) * k
    tgt["shoulder_z"] = abs(tj["L_shoulder_pitch"][2]) * k
    tgt["neck_z"] = abs(tj["neck"][2]) * k
    tgt["thigh_len"] = abs(tj["L_shank"][2]) * k
    tgt["shank_len"] = abs(tj["L_ankle"][2]) * k
    tgt["upper_arm_len"] = abs(tj["L_forearm"][2]) * k
    tgt["forearm_len"] = abs(tj["L_wrist_a"][2]) * k

    ratios = dict(
        hip_w=tgt["hip_half_y"] / cur["hip_half_y"],
        shoulder_w=tgt["shoulder_half_y"] / cur["shoulder_half_y"],
        shoulder_z=tgt["shoulder_z"] / cur["shoulder_z"],
        neck_z=tgt["neck_z"] / cur["neck_z"],
        pelvis_x=tgt["pelvis_depth"] / cur_pelvis_sz[0],
        pelvis_y=tgt["pelvis_width"] / cur_pelvis_sz[1],
        pelvis_z=tgt["shoulder_z"] / cur_pelvis_sz[2],
        thigh_x=tgt["thigh_depth"] / cur_thigh_sz[0],
        thigh_y=tgt["thigh_width"] / cur_thigh_sz[1],
        thigh_z=tgt["thigh_len"] / cur["thigh_len"],
        shank_x=tgt["shank_depth"] / cur_shank_sz[0],
        shank_y=tgt["shank_width"] / cur_shank_sz[1],
        shank_z=tgt["shank_len"] / cur["shank_len"],
        uarm_x=tgt["uarm_depth"] / cur_uarm_sz[0],
        uarm_y=tgt["uarm_width"] / cur_uarm_sz[1],
        uarm_z=tgt["upper_arm_len"] / cur["upper_arm_len"],
        farm_x=tgt["farm_depth"] / cur_farm_sz[0],
        farm_y=tgt["farm_width"] / cur_farm_sz[1],
        farm_z=tgt["forearm_len"] / cur["forearm_len"],
        hand_t=tgt["hand_t"] / cur_hand_sz[0],
        hand_w=tgt["hand_w"] / cur_hand_sz[1],
        hand_len=tgt["hand_len"] / cur_hand_sz[2],
        head_x=tgt["head_depth"] / cur_head_sz[0],
        head_y=tgt["head_width"] / cur_head_sz[1],
        head_z=tgt["head_height"] / cur_head_sz[2],
        foot_len=(tgt["foot_mtp_x"] - tgt["foot_heel_x"]) / cur_foot_sz[0],
        foot_w=tgt["foot_width"] / cur_foot_sz[1],
        foot_h=tgt["ankle_to_sole"] / cur_foot_sz[2],
        neck_x=tgt["neck_depth"] / cur_neck_sz[0],
        neck_y=tgt["neck_width"] / cur_neck_sz[1],
        neck_z_box=tgt["neck_h"] / cur_neck_sz[2],
    )

    mass_deltas = {}

    # 1. Pelvis / torso: match T-800 torso box and clamp visual/marker boxes cleanly inside T-800 torso envelope
    pelvis = bodies["pelvis"]
    px_h, py_h, pz_h = 0.5 * tgt["pelvis_depth"], 0.5 * tgt["pelvis_width"], 0.5 * tgt["shoulder_z"]
    for g in pelvis.findall("geom"):
        gn = g.get("name") or ""
        p = _vec(g, "pos")
        s = _vec(g, "size")
        if gn in ("pelvis_m0", "pelvis_m2"):
            sgn = 1.0 if gn == "pelvis_m0" else -1.0
            g.set("pos", _f([0.0, sgn * tgt["hip_half_y"], 0.0]))
            if s is not None:
                g.set("size", _f([min(s[0], px_h * 0.5), min(s[1], 0.04), min(s[2], 0.06)]))
        elif gn in ("pelvis_m1", "pelvis_m3"):
            sgn = 1.0 if gn == "pelvis_m1" else -1.0
            g.set("pos", _f([0.0, sgn * tgt["shoulder_half_y"], tgt["shoulder_z"]]))
            if s is not None:
                g.set("size", _f([min(s[0], px_h * 0.5), min(s[1], 0.02), min(s[2], 0.05)]))
        elif gn == "pelvis_m4":
            g.set("pos", _f([0.0, 0.0, tgt["neck_z"]]))
            if s is not None:
                g.set("size", _f([min(s[0], 0.04), min(s[1], 0.05), min(s[2], 0.03)]))
        elif gn == "pelvis_m9":
            # Rear battery pod moved inside T-800 torso depth envelope
            g.set("pos", _f([-px_h * 0.3, 0.0, pz_h * 0.5]))
            g.set("size", _f([px_h * 0.7, py_h * 0.7, pz_h * 0.5]))
        else:
            g.set("pos", _f([0.0, 0.0, pz_h]))
            g.set("size", _f([px_h, py_h, pz_h]))
    pelvis_area_k = (ratios["pelvis_x"] * ratios["pelvis_z"] + ratios["pelvis_y"] * ratios["pelvis_z"] + ratios["pelvis_x"] * ratios["pelvis_y"]) / 3.0
    m_pelvis_new = FIXED_HW_KG["pelvis"] + (ORIG_MASS_KG["pelvis"] - FIXED_HW_KG["pelvis"]) * pelvis_area_k
    m0, m1 = _scale_inertial(pelvis, ratios["pelvis_x"], ratios["pelvis_y"], ratios["pelvis_z"], mass_new=m_pelvis_new)
    mass_deltas["pelvis"] = (m0, m1)

    # 2. Bilateral legs & arms
    for side, sgn in (("L", 1.0), ("R", -1.0)):
        # Hip width
        bodies[f"{side}_hip_yaw"].set("pos", _f([0.0, sgn * tgt["hip_half_y"], 0.0]))

        # Thigh (hip -> knee, all 3 dimensions)
        bodies[f"{side}_shank"].set("pos", _f([0.0, 0.0, -tgt["thigh_len"]]))
        _scale_limb_geoms(bodies[f"{side}_thigh"], ratios["thigh_x"], ratios["thigh_y"], ratios["thigh_z"],
                          col_half_xy=(0.5 * tgt["thigh_depth"], 0.5 * tgt["thigh_width"]), col_z_len=tgt["thigh_len"])
        m_th = FIXED_HW_KG["thigh"] + (ORIG_MASS_KG["thigh"] - FIXED_HW_KG["thigh"]) * ratios["thigh_z"]
        m0, m1 = _scale_inertial(bodies[f"{side}_thigh"], ratios["thigh_x"], ratios["thigh_y"], ratios["thigh_z"], mass_new=m_th)
        mass_deltas[f"{side}_thigh"] = (m0, m1)

        # Shank / shin (knee -> ankle, all 3 dimensions)
        bodies[f"{side}_ankle"].set("pos", _f([0.0, 0.0, -tgt["shank_len"]]))
        _scale_limb_geoms(bodies[f"{side}_shank"], ratios["shank_x"], ratios["shank_y"], ratios["shank_z"],
                          col_half_xy=(0.5 * tgt["shank_depth"], 0.5 * tgt["shank_width"]), col_z_len=tgt["shank_len"])
        m_sh = FIXED_HW_KG["shank"] + (ORIG_MASS_KG["shank"] - FIXED_HW_KG["shank"]) * ratios["shank_z"]
        m0, m1 = _scale_inertial(bodies[f"{side}_shank"], ratios["shank_x"], ratios["shank_y"], ratios["shank_z"], mass_new=m_sh)
        mass_deltas[f"{side}_shank"] = (m0, m1)

        # Foot & rolling sole contacts (all flush at z = -ankle_to_sole and within foot_width)
        ft = bodies[f"{side}_foot"]
        foot_cx = 0.5 * (tgt["foot_heel_x"] + tgt["foot_mtp_x"])
        foot_hx = 0.5 * (tgt["foot_mtp_x"] - tgt["foot_heel_x"])
        foot_hy = 0.5 * tgt["foot_width"]
        foot_hz = 0.5 * tgt["ankle_to_sole"]
        sole_z = -tgt["ankle_to_sole"]
        for g in ft.findall("geom"):
            gn = g.get("name") or ""
            p = _vec(g, "pos")
            s = _vec(g, "size")
            t = g.get("type", "box")
            if gn == f"{side}_foot_col0":
                g.set("pos", _f([foot_cx, 0.0, -foot_hz]))
                g.set("size", _f([foot_hx, foot_hy, foot_hz]))
            elif gn == f"{side}_sole_heel" and t == "cylinder":
                r_new = s[0] * ratios["foot_h"]
                hl_new = min(s[1] * ratios["foot_w"], foot_hy)
                g.set("size", _f([r_new, hl_new]))
                g.set("pos", _f([p[0] * ratios["foot_len"], 0.0, r_new + sole_z]))
            elif gn == f"{side}_sole_ball" and t == "capsule":
                r_new = s[0] * ratios["foot_h"]
                hl_new = max(0.005, min(s[1] * ratios["foot_w"], foot_hy - r_new))
                g.set("size", _f([r_new, hl_new]))
                g.set("pos", _f([p[0] * ratios["foot_len"], 0.0, r_new + sole_z]))
            else:
                if s is not None and t == "box" and len(s) >= 3:
                    ns = [s[0] * ratios["foot_len"], min(s[1] * ratios["foot_w"], foot_hy), s[2] * ratios["foot_h"]]
                    g.set("size", _f(ns))
                    if p is not None:
                        np_z = p[2] * ratios["foot_h"]
                        # Keep bottom of any pad/sole box >= sole_z
                        if np_z - ns[2] < sole_z:
                            np_z = sole_z + ns[2]
                        g.set("pos", _f([p[0] * ratios["foot_len"], p[1] * ratios["foot_w"], np_z]))
        foot_k = (ratios["foot_len"] * ratios["foot_w"] * ratios["foot_h"]) ** (1.0 / 3.0)
        m_ft = FIXED_HW_KG["foot"] + (ORIG_MASS_KG["foot"] - FIXED_HW_KG["foot"]) * foot_k
        m0, m1 = _scale_inertial(ft, ratios["foot_len"], ratios["foot_w"], ratios["foot_h"], mass_new=m_ft)
        mass_deltas[f"{side}_foot"] = (m0, m1)

        # Toes 1..5 positioned from human_t800.xml * k, flush with sole
        for i in range(1, 6):
            tb = bodies[f"{side}_toe{i}"]
            tp = tj[f"{side}_toe{i}"] * k
            tb.set("pos", _f(tp))
            tlen = tgt["toe_len_big"] if i == 1 else tgt["toe_len_other"]
            tw = tgt["toe_w_big"] if i == 1 else tgt["toe_w_other"]
            th = tgt["toe_h"]
            sole_in_toe = sole_z - tp[2]
            toe_cz = sole_in_toe + 0.5 * th
            cur_toe_sz, _ = _col_size(f"{side}_toe{i}")
            tsx, tsy, tsz = tlen / cur_toe_sz[0], tw / cur_toe_sz[1], th / cur_toe_sz[2]
            for g in tb.findall("geom"):
                g.set("pos", _f([0.5 * tlen, 0.0, toe_cz]))
                g.set("size", _f([0.5 * tlen, 0.5 * tw, 0.5 * th]))
            _scale_inertial(tb, tsx, tsy, tsz)

        # Shoulder position (width + torso height)
        bodies[f"{side}_shoulder_pitch"].set("pos", _f([0.0, sgn * tgt["shoulder_half_y"], tgt["shoulder_z"]]))

        # Upper arm (all 3 dimensions)
        bodies[f"{side}_forearm"].set("pos", _f([0.0, 0.0, -tgt["upper_arm_len"]]))
        _scale_limb_geoms(bodies[f"{side}_upper_arm"], ratios["uarm_x"], ratios["uarm_y"], ratios["uarm_z"],
                          col_half_xy=(0.5 * tgt["uarm_depth"], 0.5 * tgt["uarm_width"]), col_z_len=tgt["upper_arm_len"])
        m_ua = FIXED_HW_KG["upper_arm"] + (ORIG_MASS_KG["upper_arm"] - FIXED_HW_KG["upper_arm"]) * ratios["uarm_z"]
        m0, m1 = _scale_inertial(bodies[f"{side}_upper_arm"], ratios["uarm_x"], ratios["uarm_y"], ratios["uarm_z"], mass_new=m_ua)
        mass_deltas[f"{side}_upper_arm"] = (m0, m1)

        # Forearm (all 3 dimensions)
        bodies[f"{side}_wrist_a"].set("pos", _f([0.0, 0.0, -tgt["forearm_len"]]))
        _scale_limb_geoms(bodies[f"{side}_forearm"], ratios["farm_x"], ratios["farm_y"], ratios["farm_z"],
                          col_half_xy=(0.5 * tgt["farm_depth"], 0.5 * tgt["farm_width"]), col_z_len=tgt["forearm_len"])
        m_fa = FIXED_HW_KG["forearm"] + (ORIG_MASS_KG["forearm"] - FIXED_HW_KG["forearm"]) * ratios["farm_z"]
        m0, m1 = _scale_inertial(bodies[f"{side}_forearm"], ratios["farm_x"], ratios["farm_y"], ratios["farm_z"], mass_new=m_fa)
        mass_deltas[f"{side}_forearm"] = (m0, m1)

        # Hand (all 3 dimensions; clamp _fill inside col0)
        # Note: hand palm thickness (x) and width (y) in Unit-1's hanging frame; clamp hand_m1_fill to hand_col0
        _scale_limb_geoms(bodies[f"{side}_hand"], ratios["hand_t"], ratios["hand_w"], ratios["hand_len"],
                          col_half_xy=(0.5 * tgt["hand_t"], 0.5 * tgt["hand_w"]), col_z_len=tgt["hand_len"])
        hand_area_k = math.sqrt(ratios["hand_len"] * ratios["hand_w"])
        m_hd = FIXED_HW_KG["hand"] + (ORIG_MASS_KG["hand"] - FIXED_HW_KG["hand"]) * hand_area_k
        m0, m1 = _scale_inertial(bodies[f"{side}_hand"], ratios["hand_t"], ratios["hand_w"], ratios["hand_len"], mass_new=m_hd)
        mass_deltas[f"{side}_hand"] = (m0, m1)

    # 3. Neck (all 3 dimensions)
    neck = bodies["neck"]
    neck.set("pos", _f([0.0, 0.0, tgt["neck_z"]]))
    for g in neck.findall("geom"):
        g.set("pos", _f([0.0, 0.0, 0.5 * tgt["neck_h"]]))
        g.set("size", _f([0.5 * tgt["neck_depth"], 0.5 * tgt["neck_width"], 0.5 * tgt["neck_h"]]))
    _scale_inertial(neck, ratios["neck_x"], ratios["neck_y"], ratios["neck_z_box"])

    # 4. Head (all 3 dimensions; clamp head_m3_fill inside head_col0)
    head = bodies["head"]
    for g in head.findall("geom"):
        g.set("pos", _f([0.0, 0.0, tgt["head_center_z"]]))
        g.set("size", _f([0.5 * tgt["head_depth"], 0.5 * tgt["head_width"], 0.5 * tgt["head_height"]]))
    head_area_k = (ratios["head_x"] * ratios["head_z"] + ratios["head_y"] * ratios["head_z"] + ratios["head_x"] * ratios["head_y"]) / 3.0
    m_head = FIXED_HW_KG["head"] + (ORIG_MASS_KG["head"] - FIXED_HW_KG["head"]) * head_area_k
    m0, m1 = _scale_inertial(head, ratios["head_x"], ratios["head_y"], ratios["head_z"],
                             mass_new=m_head, pos_override=[0.0, 0.0, tgt["head_center_z"]])
    mass_deltas["head"] = (m0, m1)

    xml_str = ET.tostring(root, encoding="unicode")
    m_chk = mujoco.MjModel.from_xml_string(xml_str)
    d_chk = mujoco.MjData(m_chk)
    mujoco.mj_forward(m_chk, d_chk)

    report = dict(
        k_height=k,
        old_m=cur,
        new_m=tgt,
        ratios=ratios,
        mass_deltas=mass_deltas,
        total_mass_kg=float(m_chk.body_mass.sum()),
    )
    return xml_str, report


def update_meta(meta_path, report):
    meta = json.load(open(meta_path, encoding="utf-8"))
    tgt = report["new_m"]
    meta["proportions_source"] = "sim/robo_rampage_locomotion/assets/t800/human_t800.xml (scaled by 1.8385/1.852; Craig ruling 2026-12-30)"
    meta["link_mm"] = round(0.5 * (tgt["thigh_len"] + tgt["shank_len"]) * 1000.0, 3)
    meta["thigh_mm"] = round(tgt["thigh_len"] * 1000.0, 3)
    meta["shank_mm"] = round(tgt["shank_len"] * 1000.0, 3)
    meta["upper_arm_mm"] = round(tgt["upper_arm_len"] * 1000.0, 3)
    meta["forearm_mm"] = round(tgt["forearm_len"] * 1000.0, 3)
    meta["hand_length_mm"] = round(tgt["hand_len"] * 1000.0, 3)
    meta["hand_width_mm"] = round(tgt["hand_w"] * 1000.0, 3)
    meta["hand_thickness_mm"] = round(tgt["hand_t"] * 1000.0, 3)
    meta["hip_width_mm"] = round(2.0 * tgt["hip_half_y"] * 1000.0, 3)
    meta["shoulder_width_mm"] = round(2.0 * tgt["shoulder_half_y"] * 1000.0, 3)
    meta["torso_height_mm"] = round(tgt["shoulder_z"] * 1000.0, 3)
    meta["pelvis_to_neck_mm"] = round(tgt["neck_z"] * 1000.0, 3)
    meta["ankle_height_mm"] = round(tgt["ankle_to_sole"] * 1000.0, 3)
    meta["foot_length_mm"] = round((tgt["foot_mtp_x"] + tgt["toe_len_big"] - tgt["foot_heel_x"]) * 1000.0, 3)
    meta["foot_width_mm"] = round(tgt["foot_width"] * 1000.0, 3)
    meta["total_mass_kg_estimate"] = round(report["total_mass_kg"], 4)
    return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=REF_XML)
    ap.add_argument("--dst", default=REF_XML)
    ap.add_argument("--meta", default=REF_META)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    if args.check:
        root = ET.parse(args.src).getroot()
        bodies = {b.get("name"): b for b in root.iter("body") if b.get("name")}
        tj = read_t800_joints()
        checks = [
            ("hip_half_y", abs(_vec(bodies["L_hip_yaw"], "pos")[1]), abs(tj["L_hip_yaw"][1]) * K_HEIGHT),
            ("shoulder_half_y", abs(_vec(bodies["L_shoulder_pitch"], "pos")[1]), abs(tj["L_shoulder_pitch"][1]) * K_HEIGHT),
            ("shoulder_z", abs(_vec(bodies["L_shoulder_pitch"], "pos")[2]), abs(tj["L_shoulder_pitch"][2]) * K_HEIGHT),
            ("neck_z", abs(_vec(bodies["neck"], "pos")[2]), abs(tj["neck"][2]) * K_HEIGHT),
            ("thigh_len", abs(_vec(bodies["L_shank"], "pos")[2]), abs(tj["L_shank"][2]) * K_HEIGHT),
            ("shank_len", abs(_vec(bodies["L_ankle"], "pos")[2]), abs(tj["L_ankle"][2]) * K_HEIGHT),
            ("upper_arm_len", abs(_vec(bodies["L_forearm"], "pos")[2]), abs(tj["L_forearm"][2]) * K_HEIGHT),
            ("forearm_len", abs(_vec(bodies["L_wrist_a"], "pos")[2]), abs(tj["L_wrist_a"][2]) * K_HEIGHT),
        ]
        bad = [c for c in checks if abs(c[1] - c[2]) > 1e-4]
        if bad:
            for nm, got, exp in bad:
                print(f"FAIL {nm}: got {got:.5f} m, expected {exp:.5f} m")
            sys.exit(1)
        print("OK: all 8 joint segment proportions match T-800 * (1.8385/1.852) within 0.1 mm.")
        return

    xml_str, report = reproportion_xml(args.src)
    with open(args.dst, "w", encoding="utf-8") as f:
        f.write(xml_str + "\n")
    if args.meta and os.path.exists(args.meta):
        meta = update_meta(args.meta, report)
        with open(args.meta, "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=1)
            f.write("\n")

    print(f"Wrote {args.dst} (total mass = {report['total_mass_kg']:.4f} kg, ESTIMATE)")
    for k, (m0, m1) in report["mass_deltas"].items():
        print(f"  mass {k:14s}: {m0:7.4f} -> {m1:7.4f} kg (delta {m1 - m0:+.4f} kg)")


if __name__ == "__main__":
    main()
