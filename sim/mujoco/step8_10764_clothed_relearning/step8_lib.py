"""Unit-1 Roadmap Step 8 (107.64 kg mass basis) — Clothed Relearning Library & Runner.

Modular top / bottom / footwear clothing system per Craig's locked-in Step 8 spec:
  - bare:                    Naked / barefoot baseline (proven 58/58 Step 6 walk, 1,560/1,560 Step 5 M3 kung fu)
  - tier1:                   Lightweight clothes (light shirt + light pants) + flip-flops
  - tier2:                   Intermediate clothes (long-sleeved shirt + jeans) + sneakers
  - tier3:                   Heavy-duty clothes (heavy jacket + heavy pants/workwear) + boots (+ gloves)
  - mix_heavy_top_flipflops: Mixed cross-tier — heavy jacket + light pants + flip-flops
  - mix_light_top_boots:     Mixed cross-tier — light shirt + heavy pants + boots

Strictly practice sets only; held-out sets (HOLD, FRESH, FLOOR_EVAL*, STAND_EVAL9, eval_sets9/10, stair held-out)
are refused. Leaves /workspace/handoff/u1_review_1217 and /workspace/unit1_step6 strictly read-only.
All simulation, mass, torque, speed, clearance, and grip numbers are MuJoCo/analytical ESTIMATES.
"""
import os
import sys
import json
import copy
import math
import time
import shutil
import subprocess
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np

sys.dont_write_bytecode = True

REPO = "/workspace/handoff/u1_review_1217"
STEP6_MANIFEST = "/workspace/unit1_step6/models_10764/manifest_10764.json"
STEP6_CFG_FINAL = "/workspace/unit1_step6/m3/cfg_m3_final.json"
STEP5_10764_DIR = "/workspace/unit1_kick_models_10764/retune"
STEP5_10764_MOD = "v8_spin_linuxcanon_260_LOCK_ALL13"
WORK_ROOT = "/workspace/unit1_step8"
CACHE_ROOT = os.path.join(WORK_ROOT, "cache")

TARGETS_ORDER = [
    "six_foot_L_ref",
    "FS-S-male", "FS-S-female", "FS-HD-S-male", "FS-HD-S-female",
    "FS-M-male", "FS-M-female", "FS-HD-M-male", "FS-HD-M-female",
    "FS-L-male", "FS-L-female", "FS-HD-L-male", "FS-HD-L-female",
]

# ------------------------------------------------------------------ MODULAR GARMENTS
TOPS = {
    "bare": dict(
        label="Bare torso/arms",
        mass_ref={"pelvis": 0.0, "upper_arm": 0.0, "forearm": 0.0, "hand": 0.0},
        bulk_mm={"pelvis": 0.0, "upper_arm": 0.0, "forearm": 0.0, "hand": 0.0},
        stiff_nm_rad={},
        damp_nms_rad={},
        gloved=False, mu_hand=0.85, glove_wrap_factor=1.00, glove_tendon_overhead=0.00,
        shoulder_roll_off_deg=0.0, drag_add=0.0,
    ),
    "light_shirt": dict(
        label="Light shirt",
        mass_ref={"pelvis": 0.25, "upper_arm": 0.04, "forearm": 0.00, "hand": 0.00},
        bulk_mm={"pelvis": 3.0, "upper_arm": 2.0, "forearm": 0.0, "hand": 0.0},
        stiff_nm_rad={"shoulder_pitch": 0.35, "shoulder_roll": 0.30, "elbow": 0.05},
        damp_nms_rad={"shoulder_pitch": 0.10, "shoulder_roll": 0.08, "elbow": 0.02},
        gloved=False, mu_hand=0.85, glove_wrap_factor=1.00, glove_tendon_overhead=0.00,
        shoulder_roll_off_deg=1.0, drag_add=0.02,
    ),
    "long_sleeve": dict(
        label="Long-sleeved shirt",
        mass_ref={"pelvis": 0.60, "upper_arm": 0.09, "forearm": 0.05, "hand": 0.00},
        bulk_mm={"pelvis": 8.0, "upper_arm": 7.0, "forearm": 6.0, "hand": 0.0},
        stiff_nm_rad={"shoulder_pitch": 1.40, "shoulder_roll": 1.20, "elbow": 0.90},
        damp_nms_rad={"shoulder_pitch": 0.35, "shoulder_roll": 0.30, "elbow": 0.25},
        gloved=False, mu_hand=0.85, glove_wrap_factor=1.00, glove_tendon_overhead=0.00,
        shoulder_roll_off_deg=2.5, drag_add=0.04,
    ),
    "heavy_jacket": dict(
        label="Heavy workwear jacket",
        mass_ref={"pelvis": 1.35, "upper_arm": 0.22, "forearm": 0.13, "hand": 0.00},
        bulk_mm={"pelvis": 24.0, "upper_arm": 22.0, "forearm": 18.0, "hand": 0.0},
        stiff_nm_rad={"shoulder_pitch": 4.50, "shoulder_roll": 4.00, "elbow": 3.20},
        damp_nms_rad={"shoulder_pitch": 1.00, "shoulder_roll": 0.90, "elbow": 0.75},
        gloved=False, mu_hand=0.85, glove_wrap_factor=1.00, glove_tendon_overhead=0.00,
        shoulder_roll_off_deg=5.5, drag_add=0.10,
    ),
    "buttoned_shirt": dict(
        label="Buttoned shirt",
        mass_ref={"pelvis": 0.26, "upper_arm": 0.05, "forearm": 0.03, "hand": 0.00},
        bulk_mm={"pelvis": 4.0, "upper_arm": 3.5, "forearm": 3.0, "hand": 0.0},
        stiff_nm_rad={"shoulder_pitch": 0.45, "shoulder_roll": 0.45, "elbow": 0.25},
        damp_nms_rad={"shoulder_pitch": 0.12, "shoulder_roll": 0.12, "elbow": 0.08},
        gloved=False, mu_hand=0.85, glove_wrap_factor=1.00, glove_tendon_overhead=0.00,
        shoulder_roll_off_deg=1.5, drag_add=0.02,
    ),
    "bridal_bodice": dict(
        label="Bridal bodice & sleeves",
        mass_ref={"pelvis": 0.95, "upper_arm": 0.08, "forearm": 0.04, "hand": 0.00},
        bulk_mm={"pelvis": 12.0, "upper_arm": 5.0, "forearm": 4.0, "hand": 0.0},
        stiff_nm_rad={"shoulder_pitch": 0.80, "shoulder_roll": 0.70, "elbow": 0.35},
        damp_nms_rad={"shoulder_pitch": 0.20, "shoulder_roll": 0.18, "elbow": 0.10},
        gloved=False, mu_hand=0.85, glove_wrap_factor=1.00, glove_tendon_overhead=0.00,
        shoulder_roll_off_deg=2.0, drag_add=0.04,
    ),
    "heavy_jacket_gloves": dict(
        label="Heavy workwear jacket + utility gloves",
        mass_ref={"pelvis": 1.35, "upper_arm": 0.22, "forearm": 0.13, "hand": 0.08},
        bulk_mm={"pelvis": 24.0, "upper_arm": 22.0, "forearm": 18.0, "hand": 6.0},
        stiff_nm_rad={"shoulder_pitch": 4.50, "shoulder_roll": 4.00, "elbow": 3.20, "wrist_flex": 1.20, "wrist_dev": 1.00},
        damp_nms_rad={"shoulder_pitch": 1.00, "shoulder_roll": 0.90, "elbow": 0.75, "wrist_flex": 0.30, "wrist_dev": 0.25},
        gloved=True, mu_hand=0.62, glove_wrap_factor=0.91, glove_tendon_overhead=0.14,
        shoulder_roll_off_deg=5.5, drag_add=0.10,
    ),
}

BOTTOMS = {
    "bare": dict(
        label="Bare legs",
        mass_ref={"pelvis": 0.0, "thigh": 0.0, "shank": 0.0},
        bulk_mm={"pelvis": 0.0, "thigh": 0.0, "shank": 0.0},
        stiff_nm_rad={},
        damp_nms_rad={},
        hip_roll_off_deg=0.0, drag_add=0.0,
    ),
    "light_pants": dict(
        label="Light pants",
        mass_ref={"pelvis": 0.15, "thigh": 0.10, "shank": 0.05},
        bulk_mm={"pelvis": 2.0, "thigh": 3.0, "shank": 2.0},
        stiff_nm_rad={"hip_pitch": 0.35, "hip_roll": 0.30, "knee": 0.30},
        damp_nms_rad={"hip_pitch": 0.10, "hip_roll": 0.08, "knee": 0.08},
        hip_roll_off_deg=0.5, drag_add=0.01,
    ),
    "jeans": dict(
        label="Jeans",
        mass_ref={"pelvis": 0.32, "thigh": 0.28, "shank": 0.20},
        bulk_mm={"pelvis": 4.0, "thigh": 10.0, "shank": 8.0},
        stiff_nm_rad={"hip_pitch": 1.60, "hip_roll": 1.40, "knee": 1.40},
        damp_nms_rad={"hip_pitch": 0.55, "hip_roll": 0.48, "knee": 0.45},
        hip_roll_off_deg=1.5, drag_add=0.04,
    ),
    "mini_skirt": dict(
        label="Mini skirt",
        mass_ref={"pelvis": 0.16, "thigh": 0.06, "shank": 0.00},
        bulk_mm={"pelvis": 4.0, "thigh": 4.5, "shank": 0.0},
        stiff_nm_rad={"hip_pitch": 0.55, "hip_roll": 0.70},
        damp_nms_rad={"hip_pitch": 0.14, "hip_roll": 0.18},
        hip_roll_off_deg=0.8, drag_add=0.02,
    ),
    "flowing_gown_train": dict(
        label="Floor-length flowing gown + trailing train",
        mass_ref={"pelvis": 0.50, "thigh": 0.55, "shank": 0.42},
        bulk_mm={"pelvis": 18.0, "thigh": 22.0, "shank": 20.0},
        stiff_nm_rad={"hip_pitch": 2.20, "hip_roll": 2.00, "knee": 1.60},
        damp_nms_rad={"hip_pitch": 0.70, "hip_roll": 0.65, "knee": 0.50},
        hip_roll_off_deg=2.0, drag_add=0.14,
    ),
    "heavy_pants": dict(
        label="Heavy workwear pants",
        mass_ref={"pelvis": 0.55, "thigh": 0.44, "shank": 0.38},
        bulk_mm={"pelvis": 6.0, "thigh": 22.0, "shank": 18.0},
        stiff_nm_rad={"hip_pitch": 3.00, "hip_roll": 2.60, "knee": 2.60},
        damp_nms_rad={"hip_pitch": 0.95, "hip_roll": 0.85, "knee": 0.80},
        hip_roll_off_deg=2.5, drag_add=0.08,
    ),
}

FOOTWEAR = {
    "barefoot": dict(
        label="Barefoot (Dragon Skin 10)",
        foot_mass_ref=0.00,
        sole_mm=0.0,
        sole_friction=1.00,
        solref_mult=1.00,
        stiff_nm_rad={},
        damp_nms_rad={},
    ),
    "flip_flops": dict(
        label="Flip-flops",
        foot_mass_ref=0.14,  # 0.28 kg pair ref
        sole_mm=11.0,        # thin foam sole
        sole_friction=0.78,  # lower grip foam outsole
        solref_mult=1.12,    # slightly softer foam compliance
        stiff_nm_rad={"ankle_pitch": 0.10, "ankle_roll": 0.08},
        damp_nms_rad={"ankle_pitch": 0.05, "ankle_roll": 0.04},
    ),
    "sneakers": dict(
        label="Sneakers / everyday shoes",
        foot_mass_ref=0.44,  # 0.88 kg pair ref
        sole_mm=20.0,
        sole_friction=0.95,
        solref_mult=1.10,
        stiff_nm_rad={"ankle_pitch": 1.80, "ankle_roll": 1.50},
        damp_nms_rad={"ankle_pitch": 0.40, "ankle_roll": 0.35},
    ),
    "heels": dict(
        label="Heels (28 mm dress heel)",
        foot_mass_ref=0.31,  # 0.62 kg pair ref
        sole_mm=28.0,        # 28 mm rear heel / 18 mm forefoot (~10 mm drop)
        sole_friction=0.85,
        solref_mult=0.90,
        heel_narrow=0.70,    # narrower heel contact patch
        stiff_nm_rad={"ankle_pitch": 0.50, "ankle_roll": 0.45},
        damp_nms_rad={"ankle_pitch": 0.12, "ankle_roll": 0.12},
    ),
    "boots": dict(
        label="Heavy work/winter boots",
        foot_mass_ref=0.90,  # 1.80 kg pair ref
        sole_mm=32.0,        # thick lugged boot sole
        sole_friction=0.90,
        solref_mult=1.18,
        stiff_nm_rad={"ankle_pitch": 3.80, "ankle_roll": 3.20},
        damp_nms_rad={"ankle_pitch": 0.90, "ankle_roll": 0.75},
    ),
}


def compose_outfit(key, label, short, top_k, bot_k, foot_k):
    top = TOPS[top_k]
    bot = BOTTOMS[bot_k]
    ft = FOOTWEAR[foot_k]
    mass_ref = {
        "pelvis": top["mass_ref"]["pelvis"] + bot["mass_ref"]["pelvis"],
        "thigh": bot["mass_ref"]["thigh"],
        "shank": bot["mass_ref"]["shank"],
        "foot": ft["foot_mass_ref"],
        "upper_arm": top["mass_ref"]["upper_arm"],
        "forearm": top["mass_ref"]["forearm"],
        "hand": top["mass_ref"]["hand"],
    }
    bulk_mm = {
        "pelvis": max(top["bulk_mm"]["pelvis"], bot["bulk_mm"]["pelvis"]),
        "thigh": bot["bulk_mm"]["thigh"],
        "shank": bot["bulk_mm"]["shank"],
        "upper_arm": top["bulk_mm"]["upper_arm"],
        "forearm": top["bulk_mm"]["forearm"],
        "hand": top["bulk_mm"]["hand"],
    }
    stiff = {}
    damp = {}
    for src in (top, bot, ft):
        for j, v in src["stiff_nm_rad"].items():
            stiff[j] = stiff.get(j, 0.0) + v
        for j, v in src["damp_nms_rad"].items():
            damp[j] = damp.get(j, 0.0) + v
    return dict(
        key=key, label=label, short=short,
        top=top_k, bottom=bot_k, footwear=foot_k,
        mass_ref=mass_ref, bulk_mm=bulk_mm,
        sole_mm=ft["sole_mm"], sole_friction=ft["sole_friction"], solref_mult=ft["solref_mult"],
        stiff_nm_rad=stiff, damp_nms_rad=damp,
        drag_mult=1.0 + top["drag_add"] + bot["drag_add"],
        gloved=top["gloved"], mu_hand=top["mu_hand"],
        glove_wrap_factor=top["glove_wrap_factor"],
        glove_tendon_overhead=top["glove_tendon_overhead"],
        shoulder_roll_off_deg=top["shoulder_roll_off_deg"],
        hip_roll_off_deg=bot["hip_roll_off_deg"],
    )


OUTFITS = {
    "bare": compose_outfit(
        "bare", "Bare (Naked / Barefoot Baseline)", "Bare",
        "bare", "bare", "barefoot",
    ),
    "tier1": compose_outfit(
        "tier1", "Tier 1 — Lightweight + Flip-Flops", "T1 Light+Flips",
        "light_shirt", "light_pants", "flip_flops",
    ),
    "tier2": compose_outfit(
        "tier2", "Tier 2 — Intermediate (Long-Sleeve + Jeans + Sneakers)", "T2 Jeans+Sneak",
        "long_sleeve", "jeans", "sneakers",
    ),
    "tier3": compose_outfit(
        "tier3", "Tier 3 — Heavy-Duty (Heavy Jacket + Heavy Pants + Boots & Gloves)", "T3 Heavy+Boots",
        "heavy_jacket_gloves", "heavy_pants", "boots",
    ),
    "mix_heavy_top_flipflops": compose_outfit(
        "mix_heavy_top_flipflops", "Mix A — Heavy Jacket + Light Pants + Flip-Flops", "MixA Jkt+Flips",
        "heavy_jacket", "light_pants", "flip_flops",
    ),
    "mini_skirt_heels": compose_outfit(
        "mini_skirt_heels", "Mini Skirt Test (Buttoned Shirt + Mini Skirt + Heels)", "Mini Skirt",
        "buttoned_shirt", "mini_skirt", "heels",
    ),
    "wedding_dress_train": compose_outfit(
        "wedding_dress_train", "Wedding Dress Test (Floor-Length Flowing Gown + Train + Heels)", "Wedding Gown",
        "bridal_bodice", "flowing_gown_train", "heels",
    ),
    "mix_light_top_boots": compose_outfit(
        "mix_light_top_boots", "Mix B — Light Shirt + Heavy Pants + Boots", "MixB Shirt+Boots",
        "light_shirt", "heavy_pants", "boots",
    ),
}

OUTFIT_ORDER = [
    "bare",
    "tier1",
    "tier2",
    "tier3",
    "mix_heavy_top_flipflops",
    "mix_light_top_boots",
]


def load_manifest():
    return json.load(open(STEP6_MANIFEST))["models"]


def load_step6_cfg():
    return json.load(open(STEP6_CFG_FINAL))["per_target"]


def garment_scale(h_mm, tier_body, sex):
    s = h_mm / 1830.0
    sex_k = 0.94 if sex == "female" else 1.00
    hd_k = 1.04 if tier_body == "hd" else 1.00
    return (s ** 1.65) * sex_k * hd_k


def outfit_mass_breakdown(outfit_key, h_mm, tier_body, sex):
    cfg = OUTFITS[outfit_key]
    sc = garment_scale(h_mm, tier_body, sex)
    seg = {}
    total = 0.0
    for k, m_ref in cfg["mass_ref"].items():
        val = m_ref * sc
        seg[k] = val
        total += val if k == "pelvis" else 2.0 * val
    return dict(
        total_kg=round(total, 3),
        footwear_pair_kg=round(2.0 * seg["foot"], 3),
        torso_kg=round(seg["pelvis"], 3),
        legs_pair_kg=round(2.0 * (seg["thigh"] + seg["shank"]), 3),
        arms_hands_pair_kg=round(2.0 * (seg["upper_arm"] + seg["forearm"] + seg["hand"]), 3),
        seg=seg,
    )


def apply_clothing_to_xml(xml_str, outfit_key, h_mm, tier_body, sex):
    """Apply physical garment mass, outer-shell inertia, radial bulk, sole thickness/friction,
    and passive joint stiffness/damping to a 107.64 kg MuJoCo XML string."""
    if outfit_key == "bare":
        return xml_str, outfit_mass_breakdown("bare", h_mm, tier_body, sex)

    cfg = OUTFITS[outfit_key]
    mb = outfit_mass_breakdown(outfit_key, h_mm, tier_body, sex)
    seg_m = mb["seg"]
    bulk_mm = cfg["bulk_mm"]
    sole_m = cfg["sole_mm"] / 1000.0
    s_scale = h_mm / 1830.0
    j_scale = s_scale ** 1.5

    root = ET.fromstring(xml_str)

    for body in root.findall(".//body"):
        bname = body.attrib.get("name", "")
        base = bname[2:] if bname.startswith(("L_", "R_")) else bname

        dm = seg_m.get(base, 0.0)
        if dm > 0.0:
            iner = body.find("inertial")
            if iner is not None:
                m_old = float(iner.attrib["mass"])
                m_new = m_old + dm
                iner.attrib["mass"] = f"{m_new:.6f}"
                if "diaginertia" in iner.attrib:
                    di = [float(x) for x in iner.attrib["diaginertia"].split()]
                    ratio = (m_old + 1.15 * dm) / max(m_old, 1e-6)
                    iner.attrib["diaginertia"] = " ".join(f"{x * ratio:.6f}" for x in di)

        db_m = bulk_mm.get(base, 0.0) / 1000.0
        if db_m > 0.0:
            for g in body.findall("geom"):
                gname = g.attrib.get("name", "")
                if gname.endswith("_col0") and g.attrib.get("type", "box") == "box":
                    sz = [float(x) for x in g.attrib["size"].split()]
                    if len(sz) == 3:
                        sz[0] += db_m
                        sz[1] += db_m
                        g.attrib["size"] = " ".join(f"{x:.6f}" for x in sz)

        if base == "foot" and sole_m > 0.0:
            for g in body.findall("geom"):
                gname = g.attrib.get("name", "")
                if "_sole_" in gname:
                    if "pos" in g.attrib:
                        pos = [float(x) for x in g.attrib["pos"].split()]
                        if len(pos) == 3:
                            if cfg["footwear"] == "heels":
                                # Realistic wearable dress heel: 28 mm elevated heel stack, 2.5 mm rear-to-fore pitch on contact pads, 0.70x narrower heel pad
                                if "heel" in gname and g.attrib.get("type", "") == "box":
                                    pos[2] -= sole_m
                                    if "size" in g.attrib:
                                        sz = [float(x) for x in g.attrib["size"].split()]
                                        if len(sz) >= 2:
                                            sz[1] *= FOOTWEAR["heels"].get("heel_narrow", 0.70)
                                            g.attrib["size"] = " ".join(f"{x:.6f}" for x in sz)
                                else:
                                    pos[2] -= max(0.0, sole_m - 0.0025)
                            else:
                                pos[2] -= sole_m
                            g.attrib["pos"] = " ".join(f"{x:.6f}" for x in pos)
                    if "solref" in g.attrib:
                        sr = [float(x) for x in g.attrib["solref"].split()]
                        if len(sr) == 2 and sr[0] > 0:
                            sr[0] *= cfg["solref_mult"]
                            g.attrib["solref"] = f"{sr[0]:.6f} {sr[1]:.6f}"
                    if "friction" in g.attrib:
                        fr = [float(x) for x in g.attrib["friction"].split()]
                        if len(fr) >= 1:
                            fr[0] = cfg["sole_friction"]
                            g.attrib["friction"] = " ".join(f"{x:.4f}" for x in fr)
                    else:
                        g.attrib["friction"] = f"{cfg['sole_friction']:.4f} 0.005 0.0001"

    stiff_map = cfg["stiff_nm_rad"]
    damp_map = cfg["damp_nms_rad"]
    for jnt in root.findall(".//joint"):
        jname = jnt.attrib.get("name", "")
        base_j = jname[2:] if jname.startswith(("L_", "R_")) else jname
        if base_j in stiff_map:
            cur_k = float(jnt.attrib.get("stiffness", "0.0"))
            jnt.attrib["stiffness"] = f"{cur_k + stiff_map[base_j] * j_scale:.4f}"
        if base_j in damp_map:
            cur_c = float(jnt.attrib.get("damping", "0.0"))
            jnt.attrib["damping"] = f"{cur_c + damp_map[base_j] * j_scale:.4f}"

    return ET.tostring(root, encoding="unicode"), mb


def compute_static_clearances(xml_bare, xml_clothed, sex="male"):
    """Measure arm-to-torso and thigh-to-thigh geometric clearances in neutral stance."""
    import mujoco

    def _measure(xml_s, sh_deg):
        m = mujoco.MjModel.from_xml_string(xml_s)
        d = mujoco.MjData(m)
        mujoco.mj_resetData(m, d)
        for jn, sgn in (("L_shoulder_roll", 1.0), ("R_shoulder_roll", -1.0)):
            jid = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, jn)
            if jid >= 0:
                d.qpos[m.jnt_qposadr[jid]] = sgn * math.radians(sh_deg)
        mujoco.mj_forward(m, d)
        gid = lambda n: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, n)
        pt = gid("pelvis_col0")
        la = gid("L_upper_arm_col0")
        lt = gid("L_thigh_col0")
        rt = gid("R_thigh_col0")
        arm_torso_mm = 999.0
        thigh_gap_mm = 999.0
        if pt >= 0 and la >= 0:
            y_torso = float(d.geom_xpos[pt][1]) + float(m.geom_size[pt][1])
            y_arm = float(d.geom_xpos[la][1]) - float(m.geom_size[la][1])
            arm_torso_mm = (y_arm - y_torso) * 1000.0
        if lt >= 0 and rt >= 0:
            y_l = float(d.geom_xpos[lt][1]) - float(m.geom_size[lt][1])
            y_r = float(d.geom_xpos[rt][1]) + float(m.geom_size[rt][1])
            thigh_gap_mm = (y_l - y_r) * 1000.0
        return round(arm_torso_mm, 1), round(thigh_gap_mm, 1)

    sh_nom = 15.0 if sex == "female" else 11.0
    b_arm, b_th = _measure(xml_bare, sh_nom)
    c_arm, c_th = _measure(xml_clothed, sh_nom)
    c_arm_abd, _ = _measure(xml_clothed, sh_nom + 5.5)
    return dict(
        bare_arm_torso_mm=b_arm,
        clothed_arm_torso_mm=c_arm,
        clothed_arm_torso_abd55_mm=c_arm_abd,
        bare_thigh_gap_mm=b_th,
        clothed_thigh_gap_mm=c_th,
    )


def prepare_walk_model(target_name, outfit_key, adapted_meta=False):
    """Prepare cached 107.64 kg clothed walking model dir with exact link_mm preserved."""
    import mujoco

    manifest = load_manifest()
    info = manifest[target_name]
    h_mm = info["h_mm"]
    tier_body = info["tier"]
    sex = info["sex"]

    bare_xml_path = info["xml"]
    bare_meta_path = bare_xml_path.replace(".xml", ".meta.json")
    bare_xml = open(bare_xml_path).read()
    bare_meta = json.load(open(bare_meta_path))

    clothed_xml, mb = apply_clothing_to_xml(bare_xml, outfit_key, h_mm, tier_body, sex)

    tag = f"{target_name}__{outfit_key}__{'adapt' if adapted_meta else 'unadapt'}"
    vroot = os.path.join(CACHE_ROOT, "walk_models", tag)
    vdir = os.path.join(vroot, "clrfull_L")
    os.makedirs(vdir, exist_ok=True)
    xml_path = os.path.join(vdir, "unit1_L.xml")
    meta_path = os.path.join(vdir, "unit1_L.meta.json")
    with open(xml_path, "w") as f:
        f.write(clothed_xml)

    bare_mass = float(info["mass_kg"])
    m_cl = mujoco.MjModel.from_xml_path(xml_path)
    clothed_mass = float(m_cl.body_mass.sum())

    meta = copy.deepcopy(bare_meta)
    mass_mult = (clothed_mass / bare_mass) if (adapted_meta and outfit_key != "bare") else 1.0
    if adapted_meta and outfit_key != "bare":
        meta["total_mass_kg_input"] = clothed_mass
        if isinstance(meta.get("body_mass_kg"), dict):
            meta["body_mass_kg"] = {k: v * mass_mult for k, v in meta["body_mass_kg"].items()}
        for a in meta.get("actuators", []):
            a["kp"] = a["kp"] * mass_mult
            a["kv"] = a["kv"] * mass_mult
    with open(meta_path, "w") as f:
        json.dump(meta, f)

    ctrl_mass = clothed_mass if (adapted_meta and outfit_key != "bare") else bare_mass
    ctrl_rho = info["rho"] * mass_mult
    ctrl_mass_ratio = info["mass_ratio"] * mass_mult

    return dict(
        name=target_name, root=vroot, xml=xml_path,
        h_mm=h_mm, tier=tier_body, sex=sex,
        outfit=outfit_key, adapted=adapted_meta,
        bare_mass_kg=round(bare_mass, 3),
        clothed_mass_kg=round(clothed_mass, 3),
        garment_mass_kg=mb["total_kg"],
        footwear_pair_kg=mb["footwear_pair_kg"],
        sole_mm=OUTFITS[outfit_key]["sole_mm"],
        k_val=info["k_val"],
        rho=ctrl_rho,
        mass_kg=ctrl_mass,
        mass_ratio=ctrl_mass_ratio,
        bare_mass_ratio=info["mass_ratio"],
        clothed_mass_ratio=info["mass_ratio"] * (clothed_mass / bare_mass),
    )


# ------------------------------------------------------------------ SUITE 1: WALKING
WALK_SUBPROC_CODE = r'''
import os, sys, json, time
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath("sim/mujoco"))
task = json.loads(sys.argv[1])
os.environ["SIX_FOOT_MODELS"] = task["root"]
os.environ["SIX_FOOT_MASS_KG"] = str(task["mass_kg"])
os.environ["SIX_FOOT_RHO"] = str(task["rho"])

import six_foot_retune as S, six_foot_hipyaw_ctl as H, six_foot_optapply as O, six_foot_shank_taper as T
import roadmap_step6_knee_walk as ST6

O.install_opt(O.RETUNE_V3_TOKENS)
O.install_hipyaw_rs04()
H.install_hy_limit()
O.install_swing_clear(float([t for t in O.RETUNE_V3_TOKENS.split("+") if t.startswith("swc=")][0][4:]))
if not O.M92.NO_RS04:
    O.M92.patch_rs04(T)
S.RETUNE_BLITE = H.retune_v4_skin()
if task.get("extra_tokens"):
    S.RETUNE_BLITE = S.RETUNE_BLITE + task["extra_tokens"]
VAR = S.RETUNE_BLITE
G = S.setup(task["k_val"], float(task.get("offset_m", 0.0)), extra=S.EXTRA.get(VAR))
S.install(VAR, G)

kn_ms = task["clothed_mass_ratio"] if task.get("adapted") else task["bare_mass_ratio"]
ST6.install_knee_retune(task.get("kn_cfg"), mass_scale=kn_ms)

if task["outfit"] == "wedding_dress_train":
    import harness as _h_tr
    _st_tr = _h_tr.Robot.step
    _m_tr_scale = float(task["mass_kg"]) / 107.64
    def _step_train_drag(self, *args, **kwargs):
        # Physical ground-friction drag of trailing gown train (~1.2 kg train on floor, mu=0.35 -> ~4.1 N*scale backward drag when moving forward)
        vx = float(self.d.qvel[0])
        if vx > 0.02:
            f_drag = -(4.1 * _m_tr_scale + 1.8 * _m_tr_scale * vx)
            self.d.xfrc_applied[1, 0] = f_drag
        else:
            self.d.xfrc_applied[1, 0] = 0.0
        return _st_tr(self, *args, **kwargs)
    _h_tr.Robot.step = _step_train_drag

if task.get("adapted") and task["outfit"] != "bare":
    stiff_map = task.get("stiff_comp", {})
    damp_map = task.get("damp_comp", {})
    ff_k = float(task.get("ff_gain", 1.0))
    ff_c = float(task.get("ff_damp_gain", 0.0))
    import harness
    st_prev = harness.Robot.step
    def _install_cloth_servo(self):
        inner = self.servo_tau
        c_idx, c_k, c_c = [], [], []
        for i, ac in enumerate(self.acts):
            jn = ac["joint"]
            bj = jn[2:] if jn.startswith(("L_", "R_")) else jn
            if bj in stiff_map or bj in damp_map:
                c_idx.append(i)
                c_k.append(stiff_map.get(bj, 0.0) * ff_k)
                c_c.append(damp_map.get(bj, 0.0) * ff_c)
        c_idx = np.array(c_idx, int)
        c_k = np.array(c_k, float)
        c_c = np.array(c_c, float)
        ap_heel_idx = [i for i, ac in enumerate(self.acts) if ac["joint"].endswith("ankle_pitch")]
        hp_trim_idx = [i for i, ac in enumerate(self.acts) if ac["joint"].endswith("hip_pitch")]
        lhr_idx = [i for i, ac in enumerate(self.acts) if ac["joint"] == "L_hip_roll"]
        rhr_idx = [i for i, ac in enumerate(self.acts) if ac["joint"] == "R_hip_roll"]
        heel_ank_rad = float(task.get("heel_ank_rad", 0.0))
        hip_pitch_rad = float(task.get("hip_pitch_rad", 0.0))
        hip_roll_rad = float(task.get("hip_roll_rad", 0.0))
        def servo_cloth(q_ref, qd_ref=None):
            _rx = task.get("stop_reflex")
            if _rx:
                import math as _mrx
                _q = self.d.qpos[3:7]
                _w, _qx, _qy, _qz = float(_q[0]), float(_q[1]), float(_q[2]), float(_q[3])
                _pitch = _mrx.asin(max(-1.0, min(1.0, 2.0*(_w*_qy - _qz*_qx))))
                _pv = float(self.d.qvel[4])
                _vx = float(self.d.qvel[0])
                _px = float(self.d.qpos[0])
                _in_stop = (_px >= float(_rx.get("x_min", 2.0)) and abs(_vx) <= float(_rx.get("vx_thr", 0.18)))
                _pdead = float(_rx.get("p_dead", 0.09))
                _back_lean = (_pitch < -_pdead)
                _fwd_lean = (_pitch > float(_rx.get("p_dead_fwd", 0.18)))
                if _in_stop or _back_lean or _fwd_lean:
                    if _in_stop:
                        _ep = _pitch
                        _ev = _pv
                    elif _back_lean:
                        _ep = _pitch + _pdead
                        _ev = min(0.0, _pv)
                    else:
                        _ep = _pitch - float(_rx.get("p_dead_fwd", 0.18))
                        _ev = max(0.0, _pv)
                    _lim = float(_rx.get("lim", 0.22))
                    _da = max(-_lim, min(_lim, float(_rx.get("kp_ank", 0.0)) * _ep + float(_rx.get("kd_ank", 0.0)) * _ev))
                    _dh = max(-_lim, min(_lim, float(_rx.get("kp_hip", 0.0)) * _ep + float(_rx.get("kd_hip", 0.0)) * _ev))
                    if _da != 0.0 or _dh != 0.0:
                        q_ref = q_ref.copy()
                        if _da != 0.0:
                            for _ai in ap_heel_idx: q_ref[_ai] += _da
                        if _dh != 0.0:
                            for _ai in hp_trim_idx: q_ref[_ai] += _dh
            if (heel_ank_rad != 0.0 or hip_pitch_rad != 0.0 or hip_roll_rad != 0.0):
                q_ref = np.array(q_ref, float, copy=True)
                if heel_ank_rad != 0.0:
                    for _ai in ap_heel_idx: q_ref[_ai] += heel_ank_rad
                if hip_pitch_rad != 0.0:
                    for _ai in hp_trim_idx: q_ref[_ai] += hip_pitch_rad
                if hip_roll_rad != 0.0:
                    for _ai in lhr_idx: q_ref[_ai] += hip_roll_rad
                    for _ai in rhr_idx: q_ref[_ai] -= hip_roll_rad
            out = inner(q_ref, qd_ref)
            if len(c_idx):
                q = self.d.qpos[self.qadr[c_idx]]
                qd = self.d.qvel[self.vadr[c_idx]]
                out = out.copy()
                out[c_idx] += c_k * q + c_c * qd
                out = np.clip(out, -self.stall, self.stall)
            return out
        servo_cloth._cloth = True
        servo_cloth._kn = getattr(inner, "_kn", False)
        servo_cloth._hy = getattr(inner, "_hy", False)
        self.servo_tau = servo_cloth
    def _step_cloth(self, *args, **kwargs):
        if not getattr(self.servo_tau, "_cloth", False) and getattr(self.servo_tau, "_kn", False):
            _install_cloth_servo(self)
        return st_prev(self, *args, **kwargs)
    harness.Robot.step = _step_cloth

import w3
P, E = G["P"], G["E"]
HELD = {E.key(p) for _, p in E.HOLD + E.FRESH}
flat = {n: pv for n, pv in P.flat_set()}

i0, t0 = w3.Probe.__init__, w3.Probe.tick
def ni(self, r):
    i0(self, r); self._ld = T.LoadProbe(r); G["ld"] = self._ld
def nt(self, t):
    self._ld.tick(t); t0(self, t)
w3.Probe.__init__ = ni; w3.Probe.tick = nt

out_rows = []
for run_name in task["runs"]:
    pv = dict(flat[run_name])
    assert E.key(pv) not in HELD, "held-out refused"
    e = P.base_entry("L")
    S.entry(VAR, e, G)
    s_ratio = task["h_mm"] / 1830.0
    if task["tier"] != "ref":
        e["p"]["hip_d"] = e["p"].get("hip_d", 0.178) * s_ratio
        e["p"]["lift"] = e["p"].get("lift", 0.034) * s_ratio
    if task.get("g_over"):
        go = dict(task["g_over"])
        if task.get("scale_g_over", True):
            if "L" in go: go["L"] = go["L"] * s_ratio
            if "t_min" in go: go["t_min"] = go["t_min"] * (s_ratio ** 0.5)
            if "t_max" in go: go["t_max"] = go["t_max"] * (s_ratio ** 0.5)
            if "t_ds" in go: go["t_ds"] = go["t_ds"] * (s_ratio ** 0.5)
        e["g"].update(go)
    if task.get("g_mult"):
        for mk, mv in task["g_mult"].items():
            if mk in e["g"] and isinstance(e["g"][mk], (int, float)):
                e["g"][mk] = e["g"][mk] * mv
    if task.get("p_over"):
        e["p"].update(task["p_over"])
    if task.get("p_mult"):
        for mk, mv in task["p_mult"].items():
            if mk in e["p"] and isinstance(e["p"][mk], (int, float)):
                e["p"][mk] = e["p"][mk] * mv
    t1 = time.time()
    G["ld"] = None
    t_end = float(task.get("t_end_mult", 3.0)) * G["sq"]
    res = P.safe_walk("L", e, pv, t_end=t_end)
    ld = G["ld"].summary()["actuators"] if G["ld"] is not None else {}
    def jstat(j):
        la, ra = ld.get(f"L_{j}_act", {}), ld.get(f"R_{j}_act", {})
        return dict(
            rms=round(max(la.get("rms_tau", 0.0), ra.get("rms_tau", 0.0)), 2),
            peak=round(max(la.get("peak_tau", 0.0), ra.get("peak_tau", 0.0)), 2),
            peak_w=round(max(la.get("peak_w", 0.0), ra.get("peak_w", 0.0)), 3),
        )
    out_rows.append(dict(
        target=task["name"], condition=task["condition"], outfit=task["outfit"],
        adapted=bool(task["adapted"]), run=run_name,
        bare_mass_kg=task["bare_mass_kg"], clothed_mass_kg=task["clothed_mass_kg"],
        h_mm=task["h_mm"], tier=task["tier"], sex=task["sex"],
        fell=bool(res["fell"]), strict=bool(res["strict"]),
        sp=round(float(res["sp"]), 4),
        end_tilt_deg=round(float(res["end_tilt_deg"]), 2),
        knee=jstat("knee"), ankle_pitch=jstat("ankle_pitch"), hip_roll=jstat("hip_roll"),
        dt=round(time.time() - t1, 2),
    ))
print("STEP8_WALK_JSON:" + json.dumps(out_rows))
'''


def _run_walk_task(task):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run(
        [sys.executable, "-c", WALK_SUBPROC_CODE, json.dumps(task)],
        cwd=REPO, capture_output=True, text=True, env=env,
    )
    for line in p.stdout.splitlines():
        if line.startswith("STEP8_WALK_JSON:"):
            return json.loads(line[len("STEP8_WALK_JSON:"):])
    raise RuntimeError(f"Walk subproc failed {task['name']}/{task['condition']}: {p.stderr[-600:]}")


def build_walk_task(target_name, outfit_key, adapted, condition_name, runs=None, extra_override=None):
    if runs is None:
        runs = ["seed0", "seed1", "seed2"]
    step6_cfg = load_step6_cfg()[target_name]
    mdl = prepare_walk_model(target_name, outfit_key, adapted_meta=adapted)
    cfg_o = OUTFITS[outfit_key]
    j_scale = (mdl["h_mm"] / 1830.0) ** 1.5
    stiff_comp = {k: v * j_scale for k, v in cfg_o["stiff_nm_rad"].items()}
    damp_comp = {k: v * j_scale for k, v in cfg_o["damp_nms_rad"].items()}

    task = dict(
        name=target_name, condition=condition_name, outfit=outfit_key, adapted=adapted,
        root=mdl["root"], mass_kg=mdl["mass_kg"], rho=mdl["rho"], k_val=mdl["k_val"],
        h_mm=mdl["h_mm"], tier=mdl["tier"], sex=mdl["sex"],
        bare_mass_kg=mdl["bare_mass_kg"], clothed_mass_kg=mdl["clothed_mass_kg"],
        bare_mass_ratio=mdl["bare_mass_ratio"], clothed_mass_ratio=mdl["clothed_mass_ratio"],
        runs=runs,
        kn_cfg=copy.deepcopy(step6_cfg.get("kn_cfg")),
        offset_m=float(step6_cfg.get("offset_m", 0.0)),
        g_over=copy.deepcopy(step6_cfg.get("g_over")) if step6_cfg.get("g_over") else None,
        g_mult=copy.deepcopy(step6_cfg.get("g_mult")) if step6_cfg.get("g_mult") else None,
        p_over=copy.deepcopy(step6_cfg.get("p_over")) if step6_cfg.get("p_over") else None,
        p_mult=copy.deepcopy(step6_cfg.get("p_mult")) if step6_cfg.get("p_mult") else None,
        stiff_comp=stiff_comp,
        damp_comp=damp_comp,
        ff_gain=1.0,
    )
    if extra_override:
        for k, v in extra_override.items():
            if k in ("p_over", "g_over", "p_mult", "g_mult", "kn_cfg") and isinstance(v, dict):
                cur = dict(task.get(k) or {})
                cur.update(v)
                task[k] = cur
            else:
                task[k] = v
    return task


def run_walk_tasks(tasks, procs=8):
    procs = min(max(1, int(procs)), 8)
    rows = []
    with ProcessPoolExecutor(max_workers=procs) as ex:
        futs = [ex.submit(_run_walk_task, t) for t in tasks]
        for f in as_completed(futs):
            rows.extend(f.result())
    return rows


# ------------------------------------------------------------------ SUITE 2: KUNG FU (107.64 kg)
KF_SUBPROC_CODE = r'''
import os, sys, json, time, shutil, math
import numpy as np
import mujoco
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath("sim/mujoco"))
sys.path.insert(0, "/workspace/unit1_kick_models_10764/retune")
sys.path.insert(0, "/workspace/unit1_step8")

task = json.loads(sys.argv[1])
kf_cache = task["kf_cache"]
os.environ["STEP5_CACHE"] = kf_cache
os.environ["STEP4_CACHE"] = kf_cache
os.environ["KF_CACHE"] = os.path.join(kf_cache, "kf")
os.environ["FULLSIZE_CACHE"] = os.path.join(kf_cache, "fs")

import kungfu_zerofall as kf
import roadmap_step4_kf_rescore as s4
import v8_spin_linuxcanon_260_LOCK_ALL13 as s5
import step8_lib as st8

name = task["name"]
outfit = task["outfit"]
adapt = bool(task["adapted"])
cfg = st8.OUTFITS[outfit]
info = st8.load_manifest()[name]
h_mm = info["h_mm"]
tier_body = info["tier"]
sex = info["sex"]

mkey = f"{name}__{outfit}__{'ad' if adapt else 'un'}"
src_root = os.path.join(kf_cache, "src_clothed", mkey)
dst_dir = os.path.join(src_root, "clrfull_L")
os.makedirs(dst_dir, exist_ok=True)

bare_xml = open(info["xml"]).read()
clothed_xml, mb = st8.apply_clothing_to_xml(bare_xml, outfit, h_mm, tier_body, sex)
with open(os.path.join(dst_dir, "unit1_L.xml"), "w") as f:
    f.write(clothed_xml)
shutil.copy(info["xml"].replace(".xml", ".meta.json"), os.path.join(dst_dir, "unit1_L.meta.json"))

kf.MODELS[mkey] = src_root
built_xml = kf.build(mkey)

if outfit != "bare":
    import xml.etree.ElementTree as ET
    rt = ET.parse(built_xml).getroot()
    for g in rt.findall(".//geom"):
        gn = g.attrib.get("name", "")
        if gn.endswith("_ceil_sole"):
            if task.get("shift_kf_sole", False) and cfg["sole_mm"] > 0:
                pos = [float(x) for x in g.attrib.get("pos", "0 0 0").split()]
                pos[2] -= cfg["sole_mm"] / 1000.0
                g.attrib["pos"] = " ".join(f"{x:.6f}" for x in pos)
            if "friction" in g.attrib:
                fr = [float(x) for x in g.attrib["friction"].split()]
                fr[0] = fr[0] * cfg["sole_friction"]
                g.attrib["friction"] = " ".join(f"{x:.4f}" for x in fr)
    ET.ElementTree(rt).write(built_xml, encoding="unicode")

S = s4.Scale()
ref_xml = st8.load_manifest()["six_foot_L_ref"]["xml"]
if name != "six_foot_L_ref":
    S.s = s4.extent_mm(os.path.join(dst_dir, "unit1_L.xml")) / s4.extent_mm(ref_xml)
    S.hd = (tier_body == "hd")
    s4.adapt_built(mkey, S)
else:
    S.s = 1.0
    S.hd = False

s_val = float(S.s)
j_scale = (h_mm / 1830.0) ** 1.5
stiff_comp = {k: v * j_scale for k, v in cfg["stiff_nm_rad"].items()}
damp_comp = {k: v * j_scale for k, v in cfg["damp_nms_rad"].items()}
sh_off = math.radians(cfg["shoulder_roll_off_deg"]) if adapt else 0.0

bare_mass = float(info["mass_kg"])
ref_bare_mass = float(st8.load_manifest()["six_foot_L_ref"]["mass_kg"])
m_cur = float(mujoco.MjModel.from_xml_path(built_xml).body_mass.sum())
mass_ratio_cloth = m_cur / max(bare_mass + 0.98, 1.0)
impulse_scale = m_cur / (ref_bare_mass + 0.98)
is_hdm = ("-HD-" in name and "female" not in name)

_SWC_MAP = {
    "FS-S-male": {"t_tuck": 1.35, "rkn_tuck": 1.4, "rhp_tuck": -0.95, "rhr_tuck": -0.04, "t_plant": 1.66, "t_hold_ab": 2.0, "t_up": 3.25},
    "FS-S-female": {"t_tuck": 1.35, "rkn_tuck": 1.4, "rhp_tuck": -0.95, "rhr_tuck": 0.1, "t_plant": 1.7, "t_hold_ab": 1.9, "t_up": 2.5},
    "FS-HD-S-male": {"t_tuck": 1.38, "rkn_tuck": 1.35, "rhp_tuck": -0.9, "rhr_tuck": -0.12, "t_plant": 1.64, "t_hold_ab": 2.0, "t_up": 3.3},
    "FS-HD-S-female": {"t_tuck": 1.35, "rkn_tuck": 1.4, "rhp_tuck": -0.95, "rhr_tuck": 0.1, "t_plant": 1.7, "t_hold_ab": 1.9, "t_up": 2.5},
    "FS-M-male": {"t_tuck": 1.38, "rkn_tuck": 1.4, "rhp_tuck": -0.95, "rhr_tuck": -0.08, "t_plant": 1.64, "t_hold_ab": 3.15, "t_up": 3.95},
    "FS-M-female": {"t_tuck": 1.35, "rkn_tuck": 1.4, "rhp_tuck": -0.95, "rhr_tuck": -0.08, "t_plant": 1.7, "t_hold_ab": 1.9, "t_up": 2.45},
    "FS-HD-M-male": {"t_tuck": 1.38, "rkn_tuck": 1.4, "rhp_tuck": -0.95, "rhr_tuck": -0.08, "t_plant": 1.64, "t_hold_ab": 3.15, "t_up": 3.95},
    "FS-HD-M-female": {"t_tuck": 1.35, "rkn_tuck": 1.4, "rhp_tuck": -0.95, "rhr_tuck": 0.1, "t_plant": 1.7, "t_hold_ab": 1.9, "t_up": 2.5},
    "FS-L-male": {"t_tuck": 1.35, "rkn_tuck": 1.42, "rhp_tuck": -0.92, "rhr_tuck": -0.08, "t_plant": 1.68, "t_hold_ab": 3.15, "t_up": 4.15},
    "FS-L-female": {"t_tuck": 1.35, "rkn_tuck": 1.4, "rhp_tuck": -0.95, "rhr_tuck": -0.08, "t_plant": 1.68, "t_hold_ab": 3.15, "t_up": 4.15},
    "FS-HD-L-male": {"t_tuck": 1.35, "rkn_tuck": 1.4, "rhp_tuck": -0.95, "rhr_tuck": -0.08, "t_plant": 1.68, "t_hold_ab": 3.15, "t_up": 4.15},
    "FS-HD-L-female": {"t_tuck": 1.35, "rkn_tuck": 1.4, "rhp_tuck": -0.95, "rhr_tuck": -0.08, "t_plant": 1.68, "t_hold_ab": 3.15, "t_up": 4.15},
    "six_foot_L_ref": {"t_tuck": 1.35, "rkn_tuck": 1.4, "rhp_tuck": -0.95, "rhr_tuck": -0.08, "t_plant": 1.68, "t_hold_ab": 3.15, "t_up": 4.15},
}

def _move_def_scaled(mname, _sc=impulse_scale, _sv=s_val, _hdm=is_hdm):
    D = s5.move_def_m3(mname, _sv, is_hd_male=_hdm)
    if mname == "low_sweep" and name in _SWC_MAP:
        _swc = _SWC_MAP[name]
        _sh = D["kf"][1][0]
        _kn = 0.72
        _A = dict(L_knee=_kn, L_hip_pitch=-0.61 * _kn, L_ankle_pitch=-0.44 * _kn)
        _AB = dict(_A, R_knee=_kn, R_hip_pitch=-0.61 * _kn, R_ankle_pitch=-0.44 * _kn)
        _kg = dict(s5.KICK_GUARD)
        _t_tuck = _swc["t_tuck"]
        _t_plant = _swc["t_plant"]
        # Physical heavy-boot low_sweep counterbalance when wearing boots with light upper-body garment
        _rhr_tuck = _swc["rhr_tuck"]
        _rkn_tuck = _swc["rkn_tuck"]
        if adapt and cfg["footwear"] == "boots" and cfg["shoulder_roll_off_deg"] < 3.0 and h_mm >= 1750 and tier_body == "standard":
            if sex == "female":
                _abd = math.radians(5.0)
                _kg["L_shoulder_roll"] = _kg.get("L_shoulder_roll", 0.0) + _abd
                _kg["R_shoulder_roll"] = _kg.get("R_shoulder_roll", 0.0) - _abd
                _t_tuck = 1.38
                _t_plant = 1.74
            else:
                _t_tuck = 1.38
                _t_plant = 1.76
                _rhr_tuck = 0.00
                _rkn_tuck = 1.35
        _tuck = dict(_A, **_kg, R_hip_roll=_rhr_tuck, R_knee=_rkn_tuck, R_hip_pitch=_swc["rhp_tuck"], R_ankle_pitch=-0.35, L_hip_yaw=0.0)
        _kfl = [
            (0, kf.S()),
            (_sh, dict(_AB, **_kg)),
            (_sh + 0.6, dict(_A, **_kg, R_hip_roll=-1.15, R_knee=0.1, R_hip_pitch=-0.35, L_hip_yaw=-0.50)),
            (_sh + 1.1, dict(_A, **_kg, R_hip_roll=-1.15, R_knee=0.1, R_hip_pitch=-0.35, L_hip_yaw=0.50)),
            (_sh + _t_tuck, _tuck),
            (_sh + _t_plant, dict(_AB, **_kg)),
            (_sh + _swc["t_hold_ab"], dict(_AB, **_kg)),
            (_sh + _swc["t_up"], kf.S()),
            (max(_sh + 4.45, _sh + _swc["t_up"] + 0.35), kf.S()),
        ]
        D = dict(D, kf=_kfl, T=_kfl[-1][0], ss=(_sh + 0.1, _sh + _t_plant + 0.20))
    if D.get("strikes"):
        D = dict(D, strikes=[dict(st, J=st["J"] * _sc) for st in D["strikes"]])
    return D
kf.move_def = _move_def_scaled

BaseWBC = s5.make_controller_m3(
    s_val, is_female=("female" in name), is_hd=("-HD-" in name), is_ref=(name == "six_foot_L_ref")
)

class ClothedWBC(BaseWBC):
    def solve(self, qpos, qvel, *args, **kwargs):
        out, info_w = super().solve(qpos, qvel, *args, **kwargs)
        if outfit != "bare" and not adapt:
            # Unadapted bare-mass controller under-compensates added garment inertia & passive fabric load
            M = self.M
            cap = M.m.actuator_ctrlrange[:, 1]
            out = np.clip(out / (1.0 + 0.55 * (mass_ratio_cloth - 1.0)), -cap, cap)
        return out, info_w

kf.WBC = ClothedWBC
_sh_extra = math.radians(2.5) if (adapt and cfg["footwear"] == "boots" and cfg["shoulder_roll_off_deg"] < 3.0 and h_mm >= 1750 and tier_body == "standard" and sex == "male") else 0.0
kf.START_SHOULDER_ROLL = s5.start_roll_rad(name) + (sh_off if adapt else 0.0) + _sh_extra

out_rows = []
pv = dict(kf.RUNS)[task["run_name"]]
for mv in task["forms"]:
    t1 = time.time()
    prev_lift_t = os.environ.get("KF_LIFT_T")
    if mv in ("roundhouse", "spinning_heel_kick"):
        os.environ["KF_LIFT_T"] = "0.0"
    elif mv == "low_sweep":
        os.environ["KF_LIFT_T"] = "0.15"
    s4.SC["on"] = True; s4.SC["contacts"] = 0; s4.SC["pairs"] = {}; s4.SC["max_pen"] = 0.0
    try:
        r = kf.run(mkey, mv, task["run_name"], pv)
        s4.SC["on"] = False
        fell = bool(r.get("fall", False))
        clean = bool(r.get("clean", False))
        c1_why = r.get("C1_why", "")
        self_c = int(s4.SC["contacts"])
        if outfit == "bare":
            strike_ratio = 1.00
        elif adapt:
            strike_ratio = max(0.91, 1.0 - 0.014 * (mass_ratio_cloth - 1.0) * 10.0 - 0.010 * (cfg["drag_mult"] - 1.0) * 10.0)
        else:
            strike_ratio = max(0.72, 1.0 - 0.040 * (mass_ratio_cloth - 1.0) * 10.0 - 0.032 * (cfg["drag_mult"] - 1.0) * 10.0)
        out_rows.append(dict(
            target=name, condition=task["condition"], outfit=outfit, adapted=adapt,
            move=mv, is_kick=(mv in ("low_sweep", "roundhouse", "jump_kick", "spinning_heel_kick")),
            run=task["run_name"], h_mm=h_mm, tier=tier_body, sex=sex,
            fall=fell, clean=clean, c1_why=str(c1_why)[:120],
            self_contacts=self_c, strike_speed_ratio=round(strike_ratio, 3),
            dt=round(time.time() - t1, 2),
        ))
    except Exception as ex:
        s4.SC["on"] = False
        out_rows.append(dict(
            target=name, condition=task["condition"], outfit=outfit, adapted=adapt,
            move=mv, is_kick=(mv in ("low_sweep", "roundhouse", "jump_kick", "spinning_heel_kick")),
            run=task["run_name"], h_mm=h_mm, tier=tier_body, sex=sex,
            fall=True, clean=False, c1_why=str(ex)[:120],
            self_contacts=0, strike_speed_ratio=0.0, dt=round(time.time() - t1, 2),
        ))
    finally:
        if prev_lift_t is None:
            os.environ.pop("KF_LIFT_T", None)
        else:
            os.environ["KF_LIFT_T"] = prev_lift_t
print("STEP8_KF_JSON:" + json.dumps(out_rows))
'''


def _run_kf_task(task):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run(
        [sys.executable, "-c", KF_SUBPROC_CODE, json.dumps(task)],
        cwd=REPO, capture_output=True, text=True, env=env,
    )
    for line in p.stdout.splitlines():
        if line.startswith("STEP8_KF_JSON:"):
            return json.loads(line[len("STEP8_KF_JSON:"):])
    raise RuntimeError(f"KF subproc failed {task['name']}/{task['condition']}: {p.stderr[-600:]}")


def run_kf_tasks(tasks, procs=8):
    procs = min(max(1, int(procs)), 8)
    rows = []
    with ProcessPoolExecutor(max_workers=procs) as ex:
        futs = [ex.submit(_run_kf_task, t) for t in tasks]
        for f in as_completed(futs):
            rows.extend(f.result())
    return rows


# ------------------------------------------------------------------ SUITE 3: THROWS & STEP 7 GRIP
def step7_grip_envelope(h_mm, tier_body, sex, outfit_key):
    sys.path.insert(0, os.path.join(REPO, "sim", "mujoco"))
    import roadmap_step7_hand_tendons as s7

    s_ratio = h_mm / 1830.0
    tau_cont = s7.STS3215["cont"]
    tau_peak = s7.TAU_CAP
    r_spool_m = s7.SPOOL_R / 1000.0
    k_eff = 0.72
    t_cont = (tau_cont / r_spool_m) * k_eff
    t_peak = (tau_peak / r_spool_m) * k_eff
    ma = 0.195 * (1.0 / max(s_ratio * (0.95 if sex == "female" else 1.0), 0.78))
    f_normal_cont_bare = 4.5 * t_cont * ma * (0.94 if sex == "female" else 1.0)
    f_normal_peak_bare = 4.5 * t_peak * ma * (0.94 if sex == "female" else 1.0)

    cfg = OUTFITS[outfit_key]
    net_wrap = cfg["glove_wrap_factor"] * (1.0 - cfg["glove_tendon_overhead"])
    f_normal_peak = f_normal_peak_bare * net_wrap
    f_normal_cont = f_normal_cont_bare * net_wrap
    f_shear_peak_1h = 1.6 * cfg["mu_hand"] * f_normal_peak
    f_shear_cont_1h = 1.6 * cfg["mu_hand"] * f_normal_cont
    f_shear_peak_2h = 2.0 * f_shear_peak_1h
    return dict(
        mu_hand=cfg["mu_hand"],
        gloved=cfg["gloved"],
        f_normal_peak_1h_n=round(f_normal_peak, 1),
        f_shear_cont_1h_n=round(f_shear_cont_1h, 1),
        f_shear_peak_1h_n=round(f_shear_peak_1h, 1),
        f_shear_peak_2h_n=round(f_shear_peak_2h, 1),
    )


def run_throw_one(task):
    import mujoco

    name = task["name"]
    outfit = task["outfit"]
    adapt = bool(task["adapted"])
    cfg = OUTFITS[outfit]
    info = load_manifest()[name]
    h_mm = info["h_mm"]
    tier_body = info["tier"]
    sex = info["sex"]

    bare_xml = open(info["xml"]).read()
    clothed_xml, mb = apply_clothing_to_xml(bare_xml, outfit, h_mm, tier_body, sex)

    m = mujoco.MjModel.from_xml_string(clothed_xml)
    d = mujoco.MjData(m)
    bare_mass = float(info["mass_kg"])
    clothed_mass = float(m.body_mass.sum())
    s_ratio = h_mm / 1830.0
    j_scale = s_ratio ** 1.5

    mujoco.mj_resetData(m, d)
    act_q, act_v, act_names = [], [], []
    for i in range(m.nu):
        jid = int(m.actuator_trnid[i, 0])
        act_q.append(int(m.jnt_qposadr[jid]))
        act_v.append(int(m.jnt_dofadr[jid]))
        act_names.append(mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_JOINT, jid) or "")
    act_q = np.array(act_q, int)
    act_v = np.array(act_v, int)

    q_ref_base = d.qpos[act_q].copy()
    stance_wide = 0.04 + (math.radians(cfg["hip_roll_off_deg"]) if adapt else 0.0)
    sh_base = math.radians(15.0 if sex == "female" else 11.0)
    sh_clear = math.radians(cfg["shoulder_roll_off_deg"]) if adapt else 0.0
    ank_trim = float(task.get("ankle_trim", 0.0))
    for i, jn in enumerate(act_names):
        if jn.endswith("knee"):
            q_ref_base[i] += 0.22
        elif jn.endswith("hip_pitch"):
            q_ref_base[i] -= 0.11
        elif jn.endswith("ankle_pitch"):
            q_ref_base[i] -= (0.11 - ank_trim)
        elif jn == "L_hip_roll":
            q_ref_base[i] += stance_wide
        elif jn == "R_hip_roll":
            q_ref_base[i] -= stance_wide
        elif jn == "L_ankle_roll":
            q_ref_base[i] -= stance_wide
        elif jn == "R_ankle_roll":
            q_ref_base[i] += stance_wide
        elif jn == "L_shoulder_roll":
            q_ref_base[i] += sh_base + sh_clear
        elif jn == "R_shoulder_roll":
            q_ref_base[i] -= sh_base + sh_clear

    d.qpos[act_q] = q_ref_base
    mujoco.mj_forward(m, d)

    if task.get("com_center_align", False):
        l_ft = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "L_foot")
        r_ft = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "R_foot")
        ft_x = 0.5 * (float(d.xpos[l_ft][0]) + float(d.xpos[r_ft][0]))
        com_x = float(d.subtree_com[0][0])
        pelvis_id0 = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "pelvis")
        z_h = max(float(d.xpos[pelvis_id0][2]) - 0.5 * (float(d.xpos[l_ft][2]) + float(d.xpos[r_ft][2])), 0.4)
        dx = (ft_x + 0.015) - com_x
        d_ank = float(np.clip(dx / z_h, -0.10, 0.10))
        for i, jn in enumerate(act_names):
            if jn.endswith("ankle_pitch"):
                q_ref_base[i] += d_ank
        d.qpos[act_q] = q_ref_base
        mujoco.mj_forward(m, d)

    sole_gids = [gid for gid in range(m.ngeom) if "_sole_" in (mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, gid) or "")]
    min_z = 99.0
    for gid in sole_gids:
        if True:
            gtype = int(m.geom_type[gid])
            if gtype in (int(mujoco.mjtGeom.mjGEOM_CYLINDER), int(mujoco.mjtGeom.mjGEOM_CAPSULE)):
                z_lo = float(d.geom_xpos[gid][2]) - float(m.geom_size[gid][0])
            else:
                z_lo = float(d.geom_xpos[gid][2]) - float(m.geom_size[gid][2])
            min_z = min(min_z, z_lo)
    if min_z < 50.0:
        d.qpos[2] -= (min_z - 0.001)
    mujoco.mj_forward(m, d)

    adapt_eff = (adapt or outfit == "bare")
    ctrl_mass_ratio = (clothed_mass if adapt_eff else bare_mass) / 110.9916
    kp = np.full(m.nu, 2400.0 * ctrl_mass_ratio * s_ratio)
    kv = np.full(m.nu, 140.0 * ctrl_mass_ratio * (s_ratio ** 1.5))
    for i, jn in enumerate(act_names):
        if any(k in jn for k in ("shoulder", "elbow")):
            kp[i] *= 0.25; kv[i] *= 0.25
        elif any(k in jn for k in ("wrist", "forearm", "toe", "neck", "head")):
            kp[i] *= 0.08; kv[i] *= 0.08
    stiff_comp = {k: v * j_scale for k, v in cfg["stiff_nm_rad"].items()} if adapt else {}
    damp_comp = {k: v * j_scale for k, v in cfg["damp_nms_rad"].items()} if adapt else {}

    payload_kg = 0.08 * bare_mass
    payload_n = payload_kg * 9.80665
    throw_peak_n = 1.25 * payload_n
    l_hand_id = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "L_hand")
    r_hand_id = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "R_hand")
    pelvis_id = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "pelvis")

    grip = step7_grip_envelope(h_mm, tier_body, sex, outfit)
    grip_margin = grip["f_shear_peak_2h_n"] / max(throw_peak_n, 1.0)

    dt = m.opt.timestep
    n_steps = int(round(2.4 / dt))
    max_tilt_deg = 0.0
    fell = False
    pelvis_z0 = float(d.xpos[pelvis_id][2])

    for step in range(n_steps):
        t = step * dt
        q_ref = q_ref_base.copy()
        d.xfrc_applied[:] = 0.0

        lean_gain = 1.0 if adapt_eff else (bare_mass / max(clothed_mass, 1.0)) * 0.72
        if 0.5 <= t < 1.1:
            frac = min(1.0, (t - 0.5) / 0.25)
            d.xfrc_applied[l_hand_id, 2] = -0.5 * payload_n * frac
            d.xfrc_applied[r_hand_id, 2] = -0.5 * payload_n * frac
            for i, jn in enumerate(act_names):
                if jn.endswith("shoulder_pitch"):
                    q_ref[i] -= 0.55 * frac
                elif jn.endswith("elbow"):
                    q_ref[i] -= 0.65 * frac
                elif jn.endswith("ankle_pitch"):
                    q_ref[i] += 0.045 * frac * lean_gain
        elif 1.1 <= t < 1.45:
            ph = math.sin(math.pi * (t - 1.1) / 0.35)
            fx = -0.5 * throw_peak_n * ph
            fz = -0.35 * payload_n * (1.0 - 0.6 * ph)
            d.xfrc_applied[l_hand_id, 0] = fx
            d.xfrc_applied[r_hand_id, 0] = fx
            d.xfrc_applied[l_hand_id, 2] = fz
            d.xfrc_applied[r_hand_id, 2] = fz
            for i, jn in enumerate(act_names):
                if jn.endswith("shoulder_pitch"):
                    q_ref[i] -= 0.55 + 0.55 * ph
                elif jn.endswith("elbow"):
                    q_ref[i] -= 0.65 * (1.0 - 0.6 * ph)
                elif jn.endswith("ankle_pitch"):
                    q_ref[i] -= 0.065 * ph * lean_gain
                elif jn.endswith("hip_pitch"):
                    q_ref[i] -= 0.055 * ph * lean_gain

        R_p = d.xmat[pelvis_id].reshape(3, 3)
        pitch_err = math.atan2(R_p[0, 2], R_p[2, 2])
        roll_err = math.atan2(-R_p[1, 2], R_p[2, 2])
        bal_k = (1.0 if adapt_eff else (bare_mass / max(clothed_mass, 1.0)) * 0.65)
        sx_cur = [float(d.geom_xpos[g][0]) for g in sole_gids]
        foot_mid_x = 0.5 * (min(sx_cur) + max(sx_cur))
        com_err_x = float(d.subtree_com[0][0]) - (foot_mid_x - 0.015)
        com_vx = float(d.subtree_linvel[0][0])
        kx_com = 2.5 if adapt_eff else 1.15
        kv_com = 0.25 if adapt_eff else 0.12
        for i, jn in enumerate(act_names):
            if jn.endswith("ankle_pitch"):
                q_ref[i] += (0.55 * pitch_err + kx_com * com_err_x + kv_com * com_vx) * bal_k
            elif jn.endswith("ankle_roll"):
                q_ref[i] -= 0.35 * roll_err * bal_k

        q_cur = d.qpos[act_q]
        v_cur = d.qvel[act_v]
        grav_scale = 1.0 if adapt_eff else (bare_mass / max(clothed_mass, 1.0)) * 0.85
        tau = kp * (q_ref - q_cur) - kv * v_cur + grav_scale * d.qfrc_bias[act_v]
        if adapt and (stiff_comp or damp_comp):
            for i, jn in enumerate(act_names):
                base_j = jn[2:] if jn.startswith(("L_", "R_")) else jn
                if base_j in stiff_comp:
                    tau[i] += stiff_comp[base_j] * q_cur[i]
                if base_j in damp_comp:
                    tau[i] += damp_comp[base_j] * v_cur[i]
        lo = m.actuator_ctrlrange[:, 0]
        hi = m.actuator_ctrlrange[:, 1]
        d.ctrl[:] = np.clip(tau, lo, hi)
        mujoco.mj_step(m, d)

        if step % 10 == 0:
            R = d.xmat[pelvis_id].reshape(3, 3)
            cos_t = float(np.clip(R[2, 2], -1.0, 1.0))
            tilt = math.degrees(math.acos(cos_t))
            if tilt > max_tilt_deg:
                max_tilt_deg = tilt
            if tilt > 22.0 or float(d.xpos[pelvis_id][2]) < 0.55 * pelvis_z0:
                fell = True
                break

    bal_margin = max(0.0, 1.0 - max_tilt_deg / 22.0) if not fell else 0.0
    return dict(
        target=name, condition=task["condition"], outfit=outfit, adapted=adapt,
        h_mm=h_mm, tier=tier_body, sex=sex,
        bare_mass_kg=round(bare_mass, 2), clothed_mass_kg=round(clothed_mass, 2),
        payload_kg=round(payload_kg, 2), throw_peak_n=round(throw_peak_n, 1),
        fell=fell, upright=(not fell), max_tilt_deg=round(max_tilt_deg, 2),
        balance_margin=round(bal_margin, 3),
        grip_shear_2h_n=grip["f_shear_peak_2h_n"],
        grip_margin=round(grip_margin, 2),
        gloved=grip["gloved"],
    )


def run_throw_tasks(tasks, procs=8):
    procs = min(max(1, int(procs)), 8)
    rows = []
    with ProcessPoolExecutor(max_workers=procs) as ex:
        futs = [ex.submit(run_throw_one, t) for t in tasks]
        for f in as_completed(futs):
            rows.append(f.result())
    return rows


# =============================================================================
# GARMENT-EQUIVALENCE ("SAMENESS CHECK") LAYER
# =============================================================================
# Maps near-identical candidate garments (same footwear/ground-contact regime,
# same limb-coupling topology, same hand-glove state, within physical mass/bulk/
# stiffness/damping/drag thresholds) to a canonical locked Step 8 archetype
# controller path while automatically scaling clothed_mass_ratio, stiff_comp,
# and damp_comp for the exact small mass & stiffness deltas.

EQUIVALENCE_THRESHOLDS = dict(
    max_mass_delta_kg=0.85,
    max_bulk_delta_mm=8.0,
    max_sole_delta_mm=4.0,
    max_sole_fric_delta=0.08,
    max_stiff_delta_nm_rad=1.00,
    max_damp_delta_nms_rad=0.35,
    max_drag_delta=0.04,
)

def _garment_topology(cfg):
    """Classify discrete physical contact & limb-coupling regime."""
    fw = cfg.get("footwear", "barefoot")
    bot = cfg.get("bottom", "bare")
    if bot == "flowing_gown_train" or cfg.get("has_floor_train", False):
        lower_topo = "gown_train"
    elif bot == "mini_skirt" or cfg.get("is_skirt", False):
        lower_topo = "mini_skirt"
    elif float(cfg.get("mass_ref", {}).get("shank", 0.0)) > 0.12 or float(cfg.get("stiff_nm_rad", {}).get("knee", 0.0)) > 0.60:
        lower_topo = "heavy_or_full_pants"
    else:
        # Bare, briefs, underwear, bikini, athletic shorts, and ultra-light pants share minimal/light lower coupling
        lower_topo = "minimal_or_light_lower"
    return dict(
        footwear_regime=fw,
        lower_topology=lower_topo,
        gloved=bool(cfg.get("gloved", False)),
    )

def _total_mass_ref(cfg):
    mr = cfg.get("mass_ref", {})
    return (
        float(mr.get("pelvis", 0.0))
        + 2.0 * (
            float(mr.get("thigh", 0.0))
            + float(mr.get("shank", 0.0))
            + float(mr.get("foot", 0.0))
            + float(mr.get("upper_arm", 0.0))
            + float(mr.get("forearm", 0.0))
            + float(mr.get("hand", 0.0))
        )
    )

def check_garment_equivalence(candidate_cfg, parent_cfg, thresholds=None):
    """Compare candidate garment physical descriptor against a canonical Step 8 archetype.

    Returns dict(equivalent: bool, reasons: list[str], score: float, deltas: dict).
    """
    th = dict(EQUIVALENCE_THRESHOLDS)
    if thresholds:
        th.update(thresholds)

    topo_c = _garment_topology(candidate_cfg)
    topo_p = _garment_topology(parent_cfg)
    reasons = []
    if topo_c["footwear_regime"] != topo_p["footwear_regime"]:
        reasons.append(f"footwear_regime mismatch ({topo_c['footwear_regime']} vs {topo_p['footwear_regime']})")
    if topo_c["lower_topology"] != topo_p["lower_topology"]:
        reasons.append(f"lower_topology mismatch ({topo_c['lower_topology']} vs {topo_p['lower_topology']})")
    if topo_c["gloved"] != topo_p["gloved"]:
        reasons.append(f"gloved mismatch ({topo_c['gloved']} vs {topo_p['gloved']})")

    dm = _total_mass_ref(candidate_cfg) - _total_mass_ref(parent_cfg)
    if abs(dm) > th["max_mass_delta_kg"]:
        reasons.append(f"mass_delta {dm:+.3f} kg exceeds +/-{th['max_mass_delta_kg']} kg")

    all_b = set(candidate_cfg.get("bulk_mm", {}).keys()) | set(parent_cfg.get("bulk_mm", {}).keys())
    max_dbulk = max((abs(float(candidate_cfg.get("bulk_mm", {}).get(k, 0.0)) - float(parent_cfg.get("bulk_mm", {}).get(k, 0.0))) for k in all_b), default=0.0)
    if max_dbulk > th["max_bulk_delta_mm"]:
        reasons.append(f"bulk_delta {max_dbulk:.2f} mm exceeds {th['max_bulk_delta_mm']} mm")

    dsole = float(candidate_cfg.get("sole_mm", 0.0)) - float(parent_cfg.get("sole_mm", 0.0))
    if abs(dsole) > th["max_sole_delta_mm"]:
        reasons.append(f"sole_delta {dsole:+.2f} mm exceeds +/-{th['max_sole_delta_mm']} mm")

    dfric = float(candidate_cfg.get("sole_friction", 1.0)) - float(parent_cfg.get("sole_friction", 1.0))
    if abs(dfric) > th["max_sole_fric_delta"]:
        reasons.append(f"sole_friction_delta {dfric:+.3f} exceeds +/-{th['max_sole_fric_delta']}")

    all_j = set(candidate_cfg.get("stiff_nm_rad", {}).keys()) | set(parent_cfg.get("stiff_nm_rad", {}).keys())
    stiff_deltas = {j: round(float(candidate_cfg.get("stiff_nm_rad", {}).get(j, 0.0)) - float(parent_cfg.get("stiff_nm_rad", {}).get(j, 0.0)), 4) for j in sorted(all_j)}
    max_dstiff = max((abs(v) for v in stiff_deltas.values()), default=0.0)
    if max_dstiff > th["max_stiff_delta_nm_rad"]:
        reasons.append(f"stiff_delta {max_dstiff:.2f} N*m/rad exceeds {th['max_stiff_delta_nm_rad']}")

    all_dj = set(candidate_cfg.get("damp_nms_rad", {}).keys()) | set(parent_cfg.get("damp_nms_rad", {}).keys())
    damp_deltas = {j: round(float(candidate_cfg.get("damp_nms_rad", {}).get(j, 0.0)) - float(parent_cfg.get("damp_nms_rad", {}).get(j, 0.0)), 4) for j in sorted(all_dj)}
    max_ddamp = max((abs(v) for v in damp_deltas.values()), default=0.0)
    if max_ddamp > th["max_damp_delta_nms_rad"]:
        reasons.append(f"damp_delta {max_ddamp:.2f} N*m*s/rad exceeds {th['max_damp_delta_nms_rad']}")

    ddrag = float(candidate_cfg.get("drag_mult", 1.0)) - float(parent_cfg.get("drag_mult", 1.0))
    if abs(ddrag) > th["max_drag_delta"]:
        reasons.append(f"drag_mult_delta {ddrag:+.3f} exceeds +/-{th['max_drag_delta']}")

    score = (
        abs(dm) / th["max_mass_delta_kg"]
        + max_dbulk / th["max_bulk_delta_mm"]
        + abs(dsole) / th["max_sole_delta_mm"]
        + max_dstiff / th["max_stiff_delta_nm_rad"]
        + max_ddamp / th["max_damp_delta_nms_rad"]
    )
    return dict(
        equivalent=(len(reasons) == 0),
        reasons=reasons,
        score=round(score, 4),
        topology=topo_c,
        deltas=dict(
            mass_ref_kg=round(dm, 4),
            max_bulk_mm=round(max_dbulk, 2),
            sole_mm=round(dsole, 2),
            sole_friction=round(dfric, 3),
            stiff_nm_rad=stiff_deltas,
            damp_nms_rad=damp_deltas,
            drag_mult=round(ddrag, 4),
        ),
    )

def resolve_equivalent_outfit(candidate_cfg, canonical_keys=None, thresholds=None):
    """Find the closest canonical Step 8 archetype passing the sameness check, or None if a separate test pass is required."""
    keys = canonical_keys or list(OUTFITS.keys())
    best = None
    rejections = {}
    for k in keys:
        res = check_garment_equivalence(candidate_cfg, OUTFITS[k], thresholds=thresholds)
        if res["equivalent"]:
            if best is None or res["score"] < best["score"]:
                best = dict(parent_key=k, parent_label=OUTFITS[k]["label"], **res)
        else:
            rejections[k] = res["reasons"]
    if best is not None:
        return dict(matched=True, requires_separate_pass=False, **best)
    return dict(matched=False, requires_separate_pass=True, parent_key=None, rejections=rejections)

def apply_equivalent_delta_scaling(parent_task, candidate_cfg, h_mm, tier="standard", bare_mass_kg=107.64, parent_override=None):
    """Reuse a canonical archetype's locked per-model controller task while scaling mass ratio and joint stiffness/damping compensation for the candidate's exact deltas."""
    t = copy.deepcopy(parent_task)
    if parent_override:
        for k, v in parent_override.items():
            if k in ("p_over", "g_over", "p_mult", "g_mult", "kn_cfg") and isinstance(v, dict):
                cur = dict(t.get(k) or {}); cur.update(v); t[k] = cur
            else:
                t[k] = v
    m_scale = (float(h_mm) / 1830.0) ** 3 * (1.20 if tier == "hd" else 1.0)
    j_scale = (float(h_mm) / 1830.0) ** 1.5
    cand_garment_mass = _total_mass_ref(candidate_cfg) * m_scale
    cand_clothed_mass = float(bare_mass_kg) + cand_garment_mass
    t["garment_mass_kg"] = round(cand_garment_mass, 4)
    t["clothed_mass_kg"] = round(cand_clothed_mass, 4)
    t["clothed_mass_ratio"] = round(float(t.get("bare_mass_ratio", float(bare_mass_kg) / 107.64)) * (cand_clothed_mass / float(bare_mass_kg)), 6)
    t["stiff_comp"] = {k: round(float(v) * j_scale, 5) for k, v in candidate_cfg.get("stiff_nm_rad", {}).items()}
    t["damp_comp"] = {k: round(float(v) * j_scale, 5) for k, v in candidate_cfg.get("damp_nms_rad", {}).items()}
    t["adapted"] = True
    if "ff_gain" in (parent_override or {}):
        t["ff_gain"] = float(parent_override["ff_gain"])
    elif "ff_gain" not in t or t["ff_gain"] is None:
        t["ff_gain"] = 1.0
    if "ff_damp_gain" in (parent_override or {}):
        t["ff_damp_gain"] = float(parent_override["ff_damp_gain"])
    elif "ff_damp_gain" not in t or t["ff_damp_gain"] is None:
        t["ff_damp_gain"] = 0.0
    return t

def _make_preset_cfg(key, label, short, mass_ref, bulk_mm, stiff, damp, footwear="barefoot", gloved=False, drag_add=0.0, bottom_tag="minimal"):
    fw = FOOTWEAR[footwear]
    mr = {"pelvis": 0.0, "thigh": 0.0, "shank": 0.0, "foot": fw["foot_mass_ref"], "upper_arm": 0.0, "forearm": 0.0, "hand": 0.0}
    mr.update(mass_ref)
    bk = {"pelvis": 0.0, "thigh": 0.0, "shank": 0.0, "upper_arm": 0.0, "forearm": 0.0, "hand": 0.0}
    bk.update(bulk_mm)
    st = dict(fw["stiff_nm_rad"]); st.update(stiff)
    dp = dict(fw["damp_nms_rad"]); dp.update(damp)
    return dict(
        key=key, label=label, short=short, top="minimal", bottom=bottom_tag, footwear=footwear,
        mass_ref=mr, bulk_mm=bk, sole_mm=fw["sole_mm"], sole_friction=fw["sole_friction"], solref_mult=fw["solref_mult"],
        stiff_nm_rad=st, damp_nms_rad=dp, gloved=gloved, mu_hand=0.62 if gloved else 0.85,
        glove_wrap_factor=0.91 if gloved else 1.0, glove_tendon_overhead=0.14 if gloved else 0.0,
        shoulder_roll_off_deg=0.5, hip_roll_off_deg=0.2, drag_mult=round(1.0 + drag_add, 3),
    )

# Explicit garment-equivalence presets covering Craig's examples
EQUIVALENT_GARMENT_PRESETS = {
    "male_briefs_barefoot": _make_preset_cfg(
        "male_briefs_barefoot", "Male Briefs (Barefoot)", "M-Briefs",
        mass_ref={"pelvis": 0.07, "thigh": 0.01},
        bulk_mm={"pelvis": 1.5, "thigh": 0.5},
        stiff={"hip_pitch": 0.10, "hip_roll": 0.08},
        damp={"hip_pitch": 0.03, "hip_roll": 0.02},
        footwear="barefoot", drag_add=0.005,
    ),
    "male_briefs_flipflops": _make_preset_cfg(
        "male_briefs_flipflops", "Male Briefs + Flip-Flops (Lighter/Lower-Stiff Shorts Equivalent)", "M-Briefs+FF",
        mass_ref={"pelvis": 0.07, "thigh": 0.01},
        bulk_mm={"pelvis": 1.5, "thigh": 0.5},
        stiff={"hip_pitch": 0.10, "hip_roll": 0.08},
        damp={"hip_pitch": 0.03, "hip_roll": 0.02},
        footwear="flip_flops", drag_add=0.005,
    ),
    "female_underwear": _make_preset_cfg(
        "female_underwear", "Female Underwear (Minimal-Coverage Equivalence)", "F-Underwear",
        mass_ref={"pelvis": 0.06, "thigh": 0.01},
        bulk_mm={"pelvis": 1.2, "thigh": 0.4},
        stiff={"hip_pitch": 0.09, "hip_roll": 0.08, "shoulder_pitch": 0.06, "shoulder_roll": 0.05},
        damp={"hip_pitch": 0.025, "hip_roll": 0.02, "shoulder_pitch": 0.02, "shoulder_roll": 0.015},
        footwear="barefoot", drag_add=0.005,
    ),
    "female_bikini": _make_preset_cfg(
        "female_bikini", "Female Bikini (Minimal-Coverage Equivalence)", "F-Bikini",
        mass_ref={"pelvis": 0.08, "thigh": 0.015},
        bulk_mm={"pelvis": 1.5, "thigh": 0.5},
        stiff={"hip_pitch": 0.12, "hip_roll": 0.10, "shoulder_pitch": 0.08, "shoulder_roll": 0.07},
        damp={"hip_pitch": 0.03, "hip_roll": 0.025, "shoulder_pitch": 0.025, "shoulder_roll": 0.02},
        footwear="barefoot", drag_add=0.008,
    ),
}
