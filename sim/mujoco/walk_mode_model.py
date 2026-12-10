"""Walk-mode model (Craig, 5:38 AM PT): the generated stock model plus every approved articulation item that is parked for
hardware (docs/DECISIONS.md 2026-12-10 4:05 AM PT), added on top so the stock results stay reproducible.

    python3 walk_mode_model.py --base <folder with unit1_<size>.xml> --out <folder> [--size S]

The base model is build_model.py's (masses from bom final()). Added, each switchable with --skip <item>:
  waist    waist yaw +-45 deg, XM430-W350-T (item 2), at the torso floor
  spine    spine pitch (forward / back only), AK45-10 with a spring assist (item 3); the pod split (item 4): the lower half
           (battery, heavy parts) stays in the pelvis, the upper half (lighter electronics) rides the chest
  hip120   hip flexion range to 120 deg (item 1, with the HIP_RELIEF_120 cuts)
  head80   head yaw +-80 deg (item 5)
  neckroll neck side bend +-30 deg, STS3215 (item 6)
  ankle40  ankle roll axis re-clocked to 40 deg oblique (item 7)
  kneetwist passive +-15 deg knee twist, elastomer / torsion stage (item 8)
  girdle   shoulder girdle per side: MX-64AT elevation + XM430-W350-T protraction (item 10)
Foot option (--foot hybrid, Craig 5:54 AM PT; --foot flat = the current plate): a curved keel sole (heel and forefoot
rockers as cylinders tangent to a flat mid-patch for standing), a wider forefoot, a passive windlass toe (spring hinge at the
toe line whose stiffness rises as the toe dorsiflexes: a linear spring plus a soft range stop), and a silicone skin
(softer sole contact, added thickness and mass). Every hybrid-foot number is an ESTIMATE (thickness and mass TBD).
Finger splay (item 9) is not modelled: the hands are single bodies in the base model (no fingers), so it has no effect here.

Every added mass, the waist height, the spine range, the spine spring and the knee-twist stiffness are ESTIMATES (the
4:05 AM PT entry says mass, torque and fit numbers for these items are not worked); servo torque and speed are copied
from the same servo's entry in the base model's actuator table."""
import argparse, copy, json, math, os
import xml.etree.ElementTree as ET

ITEMS = ("waist", "spine", "hip120", "head80", "neckroll", "ankle40", "kneetwist", "girdle")
# ESTIMATES (kg): servo masses from the part classes already in the repo model where available
EST = dict(
    waist_ring_kg=0.050,          # hollow bearing ring (fabricator's pick, TBD)
    xm430_kg=0.082,               # XM430-W350-T (repo hip-yaw figure, DECISIONS 9:38 PM)
    ak45_kg=0.260,                # AK45-10 motor without the knee block (ESTIMATE)
    mx64_kg=0.126,                # MX-64AT (ESTIMATE)
    sts3215_kg=0.055,             # STS3215 (the base model's neck-servo lump)
    knee_twist_kg=0.020,          # elastomer / torsion stage per knee (ESTIMATE)
    upper_pod_kg=0.398,           # upper pod half: ESP32-S3 + IMU + signal wiring 170, SBC 28, speakers 50, drivers/mounts 150 g
    waist_frac=0.40,              # waist joint at this fraction of the torso height above the hip axis (ESTIMATE)
    spine_range_deg=(-30.0, 30.0),  # forward / back (ESTIMATE; range not set in the 4:05 AM PT entry)
    spine_spring_frac=0.5,        # spring assist carries this share of the upper body's gravity moment per rad (ESTIMATE)
    knee_twist_k_nm_rad=2.0,      # passive twist stiffness (ESTIMATE)
    knee_twist_d=0.05,
    # hybrid foot (ESTIMATES)
    rocker_radius_frac=1.1,       # rocker radius / sole length (heel and forefoot cylinders)
    mid_patch_frac=0.5,           # flat mid-patch length / sole length
    forefoot_width_scale=1.25,    # forefoot rocker and toe contact width vs the plate
    windlass_k_nm_rad=0.05,       # toe hinge spring, per toe, at S scale (x s^3)
    windlass_stop_deg=35.0,       # toe dorsiflexion where the soft stop starts (stiffening)
    skin_mm=3.0,                  # silicone skin thickness (TBD)
    skin_kg_per_foot=0.015,       # silicone skin mass (TBD)
    skin_solref=(0.012, 1.0),     # softer contact than the default 0.02 timeconst? (MuJoCo solref; ESTIMATE)
    ankle_oblique_deg=40.0,
)


def _f(s):
    return [float(x) for x in s.split()]


def _s(v):
    return " ".join(f"{x:.6g}" for x in v)


def _box(name, size, pos, mass):
    return ET.Element("geom", dict(name=name, type="box", size=_s(size), pos=_s(pos), mass=f"{mass:.6g}", contype="0",
                                   conaffinity="0", group="3", rgba="0.2 0.8 0.4 0.3"))


def hybrid_foot(root, meta, added_kg):
    sc = meta["s"]
    bodies = {b.get("name"): b for b in root.iter("body")}
    for s in "LR":
        fb = bodies[f"{s}_foot"]
        col = next(g for g in fb.findall("geom") if g.get("name") == f"{s}_foot_col0")
        hs = _f(col.get("size"))
        ps = _f(col.get("pos"))
        a, w, h = hs
        cx, zb = ps[0], ps[2] - h
        skin = EST["skin_mm"] / 1000.0
        # the plate box stays as the controller's foot reference (no contact); the new sole carries the contact
        col.set("contype", "0")
        col.set("conaffinity", "0")
        sr = _s(EST["skin_solref"])
        L = 2 * a
        mid = EST["mid_patch_frac"] * L
        R = EST["rocker_radius_frac"] * L
        fb.append(ET.Element("geom", dict(name=f"{s}_sole_mid", type="box", size=_s([mid / 2, w, h / 2 + skin / 2]),
                                          pos=_s([cx, 0, zb - skin + h / 2 + skin / 2]), mass="1e-6", solref=sr)))
        for nm, x0, ww in (("heel", cx - mid / 2, w), ("fore", cx + mid / 2, w * EST["forefoot_width_scale"])):
            # cylinder along y, tangent to the sole plane at x0: rises toward the heel / toe ends (rocker)
            fb.append(ET.Element("geom", dict(name=f"{s}_sole_{nm}", type="cylinder", size=_s([R, ww]),
                                              pos=_s([x0, 0, zb - skin + R]), quat="0.707107 0.707107 0 0", mass="1e-6", solref=sr)))
        fb.append(_box(f"{s}_sole_skin_m0", [a, w, skin / 2], [cx, 0, zb - skin / 2], EST["skin_kg_per_foot"]))
        for t in range(1, 6):
            tb = bodies[f"{s}_toe{t}"]
            j = tb.find("joint")
            r = _f(j.get("range"))
            j.set("range", _s([-math.radians(EST["windlass_stop_deg"]), r[1]]))
            j.set("stiffness", f"{EST['windlass_k_nm_rad'] * sc ** 3:.6g}")
            j.set("solreflimit", "0.05 1")      # soft stop: the hinge stiffens past windlass_stop_deg
            for g in tb.findall("geom"):
                if g.get("name", "").endswith("_col0"):
                    gs = _f(g.get("size"))
                    gp = _f(g.get("pos"))
                    # wider, and the skin covers the toe pads too so they sit on the same sole plane
                    g.set("size", _s([gs[0], gs[1] * EST["forefoot_width_scale"], gs[2] + skin / 2]))
                    g.set("pos", _s([gp[0], gp[1], gp[2] - skin / 2]))
                    g.set("solref", sr)
    added_kg["silicone skin x2 (TBD)"] = 2 * EST["skin_kg_per_foot"]
    # passive toes: no servo position control (the windlass spring and the thigh toe spring act alone)
    for a_ in meta["actuators"]:
        if "_toe" in a_["joint"]:
            a_["kp"] = 0.0
            a_["kv"] = 0.0


def build(base_xml, out_xml, skip=(), foot="flat"):
    tree = ET.parse(base_xml)
    root = tree.getroot()
    meta = json.load(open(base_xml.replace(".xml", ".meta.json")))
    acts = meta["actuators"]
    act_of = {a["joint"]: a for a in acts}
    wb = root.find("worldbody")
    pel = wb.find("body[@name='pelvis']")
    bodies = {b.get("name"): b for b in root.iter("body")}
    joints = {j.get("name"): j for j in root.iter("joint")}
    actuator = root.find("actuator")
    added_kg = {}
    new_acts = []

    def add_act(jname, like, servo):
        a = copy.deepcopy(act_of[like])
        a["joint"] = jname
        a["servo"] = servo
        a["group"] = jname
        new_acts.append(a)
        ET.SubElement(actuator, "motor", dict(name=f"{jname}_act", joint=jname, gear="1",
                                             ctrlrange=f"{-a['stall_nm']:.6g} {a['stall_nm']:.6g}"))

    torso_h = meta["torso_height_mm"] / 1000.0
    if "waist" not in skip or "spine" not in skip:
        zw = EST["waist_frac"] * torso_h
        waist = ET.Element("body", dict(name="waist", pos=_s([0, 0, zw])))
        chest = waist
        if "waist" not in skip:
            ET.SubElement(waist, "joint", dict(name="waist_yaw", type="hinge", axis="0 0 1",
                                               range=_s([-math.pi / 4, math.pi / 4]), armature="0.0", damping=joints["L_hip_yaw"].get("damping")))
            waist.append(_box("waist_m0", [0.017, 0.014, 0.017], [0, 0, 0], EST["xm430_kg"] + EST["waist_ring_kg"]))
            added_kg["waist yaw XM430 + ring"] = EST["xm430_kg"] + EST["waist_ring_kg"]
        if "spine" not in skip:
            chest = ET.SubElement(waist, "body", dict(name="chest", pos="0 0 0"))
            sj = ET.SubElement(chest, "joint", dict(name="spine_pitch", type="hinge", axis="0 1 0",
                                                     range=_s([math.radians(v) for v in EST["spine_range_deg"]]),
                                                     armature="0.0", damping=joints["L_knee"].get("damping")))
            chest.append(_box("chest_m0", [0.0225, 0.0225, 0.010], [0, 0, 0], EST["ak45_kg"]))
            added_kg["spine pitch AK45-10"] = EST["ak45_kg"]
        # move the upper body under the chest: shoulders, neck / head, the shoulder and neck servo lumps of the pelvis
        for nm in ("L_shoulder_pitch", "R_shoulder_pitch", "neck"):
            b = bodies[nm]
            pel.remove(b)
            p = _f(b.get("pos"))
            b.set("pos", _s([p[0], p[1], p[2] - zw]))
            chest.append(b)
        for g in list(pel.findall("geom")):
            p = _f(g.get("pos", "0 0 0"))
            if g.get("name") in ("pelvis_m1", "pelvis_m3", "pelvis_m4"):
                pel.remove(g)
                g.set("pos", _s([p[0], p[1], p[2] - zw]))
                chest.append(g)
        # pod split: the upper half's electronics ride the chest, taken out of the pelvis's largest lump
        big = max((g for g in pel.findall("geom") if g.get("name", "").startswith("pelvis_m")), key=lambda g: float(g.get("mass")))
        big.set("mass", f"{float(big.get('mass')) - EST['upper_pod_kg']:.6g}")
        chest.append(_box("chest_pod_upper", [0.03, 0.04, 0.02], [0, 0, 0.5 * torso_h], EST["upper_pod_kg"]))
        pel.append(waist)
        if "waist" not in skip:
            add_act("waist_yaw", "L_hip_yaw", "XM430-W350-T")
        if "spine" not in skip:
            add_act("spine_pitch", "L_knee", "AK45-10")
    if "hip120" not in skip:
        for s in "LR":
            r = _f(joints[f"{s}_hip_pitch"].get("range"))
            joints[f"{s}_hip_pitch"].set("range", _s([-math.radians(120.0), r[1]]))
    if "head80" not in skip:
        joints["head_yaw"].set("range", _s([-math.radians(80.0), math.radians(80.0)]))
    if "neckroll" not in skip:
        neck, head = bodies["neck"], bodies["head"]
        neck.remove(head)
        nr = ET.SubElement(neck, "body", dict(name="neck_roll", pos="0 0 0"))
        ET.SubElement(nr, "joint", dict(name="neck_roll", type="hinge", axis="1 0 0", range=_s([-math.pi / 6, math.pi / 6]),
                                        armature="0.0", damping=joints["neck_tilt"].get("damping")))
        nr.append(_box("neck_roll_m0", [0.01425, 0.0116, 0.00605], [0, 0, 0], EST["sts3215_kg"]))
        nr.append(head)
        added_kg["neck roll STS3215"] = EST["sts3215_kg"]
        add_act("neck_roll", "neck_tilt", "STS3215")
    if "ankle40" not in skip:
        a = math.radians(EST["ankle_oblique_deg"])
        for s in "LR":
            joints[f"{s}_ankle_roll"].set("axis", _s([math.cos(a), 0.0, math.sin(a)]))
    if "kneetwist" not in skip:
        for s in "LR":
            sh = bodies[f"{s}_shank"]
            ank = bodies[f"{s}_ankle"]
            sh.remove(ank)
            kt = ET.SubElement(sh, "body", dict(name=f"{s}_knee_twist", pos="0 0 0"))
            ET.SubElement(kt, "joint", dict(name=f"{s}_knee_twist", type="hinge", axis="0 0 1",
                                            range=_s([-math.radians(15), math.radians(15)]), stiffness=f"{EST['knee_twist_k_nm_rad']}",
                                            damping=f"{EST['knee_twist_d']}", armature="0.0"))
            kt.append(_box(f"{s}_knee_twist_m0", [0.015, 0.015, 0.005], [0, 0, 0], EST["knee_twist_kg"]))
            kt.append(ank)
        added_kg["knee twist stages x2"] = 2 * EST["knee_twist_kg"]
    if "girdle" not in skip:
        for s in "LR":
            sp = bodies[f"{s}_shoulder_pitch"]
            parent = next(b for b in root.iter("body") if sp in list(b))
            parent.remove(sp)
            p = _f(sp.get("pos"))
            sg = 1.0 if s == "L" else -1.0
            med = [p[0], p[1] - sg * 0.02, p[2]]
            el = ET.SubElement(parent, "body", dict(name=f"{s}_girdle", pos=_s(med)))
            ET.SubElement(el, "joint", dict(name=f"{s}_shoulder_elev", type="hinge", axis=_s([sg, 0, 0]),
                                            range=_s([-math.radians(10), math.radians(30)]), armature="0.0",
                                            damping=joints["L_shoulder_pitch"].get("damping")))
            el.append(_box(f"{s}_girdle_m0", [0.017, 0.014, 0.017], [0, 0, 0], EST["mx64_kg"]))
            pr = ET.SubElement(el, "body", dict(name=f"{s}_girdle_prot", pos="0 0 0"))
            ET.SubElement(pr, "joint", dict(name=f"{s}_shoulder_prot", type="hinge", axis="0 0 1",
                                            range=_s([-math.radians(20), math.radians(20)]), armature="0.0",
                                            damping=joints["L_hip_yaw"].get("damping")))
            pr.append(_box(f"{s}_girdle_m1", [0.017, 0.014, 0.017], [0, 0, 0], EST["xm430_kg"]))
            sp.set("pos", _s([0, sg * 0.02, 0]))
            pr.append(sp)
            added_kg[f"{s} shoulder girdle MX-64 + XM430"] = EST["mx64_kg"] + EST["xm430_kg"]
        for s in "LR":
            add_act(f"{s}_shoulder_elev", "L_shoulder_pitch", "MX-64AT")
            add_act(f"{s}_shoulder_prot", "L_hip_yaw", "XM430-W350-T")
    meta = copy.deepcopy(meta)
    meta["actuators"] = copy.deepcopy(acts) + new_acts
    if foot == "hybrid":
        hybrid_foot(root, meta, added_kg)
    meta["walk_mode"] = dict(items=[i for i in ITEMS if i not in skip], foot=foot, added_kg=added_kg,
                             added_total_kg=sum(added_kg.values()), estimates=EST,
                             note="additive walk-mode model (walk_mode_model.py); stock model unchanged")
    os.makedirs(os.path.dirname(out_xml), exist_ok=True)
    os.makedirs(os.path.dirname(out_xml), exist_ok=True)
    tree.write(out_xml)
    if "spine" not in skip:
        # spring assist: carries spine_spring_frac of the upper body's gravity moment per rad about the spine axis
        import mujoco
        m = mujoco.MjModel.from_xml_path(out_xml)
        d = mujoco.MjData(m)
        mujoco.mj_forward(m, d)
        b = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "chest")
        mu = float(m.body_subtreemass[b])
        h = float(d.subtree_com[b][2] - d.xpos[b][2])
        k = EST["spine_spring_frac"] * mu * 9.80665 * h
        for j in root.iter("joint"):
            if j.get("name") == "spine_pitch":
                j.set("stiffness", f"{k:.6g}")
        tree.write(out_xml)
        meta["walk_mode"]["spine_spring_nm_per_rad"] = k
        meta["walk_mode"]["upper_body_kg"] = mu
    json.dump(meta, open(out_xml.replace(".xml", ".meta.json"), "w"), indent=1)
    return meta["walk_mode"]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--size", default=None)
    ap.add_argument("--skip", default="", help="comma list of items to leave out, or 'all'")
    ap.add_argument("--foot", default="flat", choices=["flat", "hybrid"])
    a = ap.parse_args()
    for s in ([a.size] if a.size else ["S", "HD-S", "M", "HD-M", "L", "HD"]):
        x = os.path.join(a.base, f"unit1_{s}.xml")
        if os.path.exists(x):
            sk = ITEMS if a.skip == "all" else tuple(t for t in a.skip.split(",") if t)
            print(s, build(x, os.path.join(a.out, f"unit1_{s}.xml"), sk, a.foot)["added_kg"])
