#!/usr/bin/env python3
"""Build the two-robot Unit-1 boxing scene.
Physics rig = chrome T-800 kinematic tree (human_t800.xml, read-only) + Unit-1 sim masses/inertias (by body name,
from six_foot_L_ref_step12_sim.xml) + collision geoms fitted to the T-800 visual surfaces + torque motors.
Because physics and visual share the identical kinematic tree, simulated qpos replays 1:1 on the chrome rigs."""
import os, json, copy
import xml.etree.ElementTree as ET
import numpy as np, mujoco

VIS = "/workspace/unit1_step11_work/terminator_human_render/human_t800.xml"
SIM = "/workspace/unit1_step12_mocap/sim_xml/six_foot_L_ref_step12_sim.xml"
OUT = "/workspace/unit1_boxing_match"
os.makedirs(OUT, exist_ok=True)

ms = mujoco.MjModel.from_xml_path(SIM)
mass = {}; ipos = {}; iner = {}
for i in range(1, ms.nbody):
    n = mujoco.mj_id2name(ms, mujoco.mjtObj.mjOBJ_BODY, i)
    mass[n] = float(ms.body_mass[i]); ipos[n] = ms.body_ipos[i].copy(); iner[n] = ms.body_inertia[i].copy()
jlim = {}; jdamp = {}; jarm = {}
for j in range(ms.njnt):
    n = mujoco.mj_id2name(ms, mujoco.mjtObj.mjOBJ_JOINT, j)
    jlim[n] = ms.jnt_range[j].copy(); jdamp[n] = float(ms.dof_damping[ms.jnt_dofadr[j]]); jarm[n] = float(ms.dof_armature[ms.jnt_dofadr[j]])
BASE_TAU = {}
for a in range(ms.nu):
    n = mujoco.mj_id2name(ms, mujoco.mjtObj.mjOBJ_ACTUATOR, a).replace("_act", "")
    BASE_TAU[n] = float(ms.actuator_forcerange[a, 1])

# collision geoms per body (body frame), fitted to T-800 visual extents measured from human_t800.xml
COL = {
    "pelvis": [("box", "torso", "0 0 0.30", "0.105 0.17 0.30"), ("box", "hips", "0 0 0.0", "0.10 0.16 0.06")],
    "head": [("box", "skull", "0.0 0 0.185", "0.10 0.085 0.12")],
    "L_thigh": [("capsule", "thigh", None, "0.07", "-0.0 0.02 -0.06  0.0 0.02 -0.40")],
    "R_thigh": [("capsule", "thigh", None, "0.07", "-0.0 -0.02 -0.06  0.0 -0.02 -0.40")],
    "L_shank": [("capsule", "shank", None, "0.055", "0.03 0 -0.03  0.03 0 -0.36")],
    "R_shank": [("capsule", "shank", None, "0.055", "0.03 0 -0.03  0.03 0 -0.36")],
    "L_foot": [("box", "sole", "0.04 0.004 -0.036", "0.12 0.062 0.034")],
    "R_foot": [("box", "sole", "0.04 -0.004 -0.036", "0.12 0.062 0.034")],
    "L_upper_arm": [("capsule", "uarm", None, "0.045", "0 0.01 -0.05  0 0.01 -0.28")],
    "R_upper_arm": [("capsule", "uarm", None, "0.045", "0 -0.01 -0.05  0 -0.01 -0.28")],
    "L_forearm": [("capsule", "farm", None, "0.042", "0 0.02 -0.03  0 0.02 -0.17")],
    "R_forearm": [("capsule", "farm", None, "0.042", "0 -0.02 -0.03  0 -0.02 -0.17")],
    "L_hand": [("sphere", "fist", "0.012 -0.03 -0.10", "0.045")],
    "R_hand": [("sphere", "fist", "0.012 0.03 -0.10", "0.045")],
}
GLOVE_R = 0.072

def robot_tree(prefix, corner_rgba, glove_rgba, band_rgba):
    root = ET.parse(VIS).getroot()
    wb = root.find("worldbody")
    pelvis = [b for b in wb.findall("body") if b.get("name") == "pelvis"][0]
    pelvis = copy.deepcopy(pelvis)
    # strip visual-only attributes that we keep; set masses
    for b in pelvis.iter("body"):
        n = b.get("name")
        ine = b.find("inertial")
        m = mass[n]
        # scale inertia by segment length ratio roughly: keep sim inertia (same order), ensure >0
        ii = np.maximum(iner[n], 1e-5)
        ip = ipos[n].copy()
        ine.set("mass", f"{m:.5f}")
        ine.set("pos", " ".join(f"{x:.5f}" for x in ip))
        ine.set("diaginertia", " ".join(f"{x:.6f}" for x in ii))
        if "quat" in ine.attrib: del ine.attrib["quat"]
    for j in pelvis.iter("joint"):
        n = j.get("name")
        if n in jlim and n != "root":
            j.set("range", f"{jlim[n][0]:.4f} {jlim[n][1]:.4f}")
            j.set("limited", "true")
        d = jdamp.get(n, 0.0)
        if "toe" in n: d = max(d, 0.5)
        j.set("damping", f"{max(d, 0.3):.3f}")
        j.set("armature", f"{max(jarm.get(n, 0.0), 0.02):.4f}")
    # prefix names
    for el in pelvis.iter():
        if "name" in el.attrib:
            el.set("name", prefix + el.get("name"))
    # collision geoms
    for b in pelvis.iter("body"):
        n = b.get("name")[len(prefix):]
        for c in COL.get(n, []):
            g = ET.SubElement(b, "geom")
            g.set("type", c[0]); g.set("name", prefix + "col_" + n + "_" + c[1])
            if c[0] == "capsule":
                g.set("fromto", c[4]); g.set("size", c[3])
            else:
                g.set("pos", c[2]); g.set("size", c[3])
            g.set("contype", "0"); g.set("conaffinity", "0")  # set later per robot
            g.set("group", "3"); g.set("rgba", "1 0.5 0 0.0")
            g.set("mass", "0")
            g.set("friction", "1.0 0.005 0.0001")
            if c[1] == "sole":
                g.set("friction", os.environ.get("FOOT_FRICTION","1.2") + " 0.01 0.001")
                g.set("condim", "4")
        if n in ("L_hand", "R_hand"):
            # boxing glove visual + collision
            sgn = 1 if n.startswith("L") else -1
            g = ET.SubElement(b, "geom")
            g.set("type", "sphere"); g.set("name", prefix + "glove_" + n[0])
            g.set("pos", f"0.02 {0.0*sgn} -0.105"); g.set("size", f"{GLOVE_R}")
            g.set("contype", "0"); g.set("conaffinity", "0")
            g.set("group", "1"); g.set("rgba", glove_rgba)
            g.set("mass", "0.35")
            g.set("friction", "0.8 0.005 0.0001")
            g.set("solref", "0.02 1")
    return pelvis

def set_contact(pelvis, prefix, contype, conaff):
    for g in pelvis.iter("geom"):
        nm = g.get("name", "")
        if nm.startswith(prefix + "col_") or nm.startswith(prefix + "glove_"):
            g.set("contype", str(contype)); g.set("conaffinity", str(conaff))

def add_accents(pelvis, prefix, rgba):
    # shoulder bands and waist band (visual only)
    for side, y in (("L", 0.226), ("R", -0.226)):
        b = [x for x in pelvis.iter("body") if x.get("name") == prefix + f"{side}_upper_arm"][0]
        g = ET.SubElement(b, "geom")
        g.set("type", "cylinder"); g.set("name", prefix + f"band_sh_{side}")
        g.set("pos", f"0 {0.012 if side=='L' else -0.012} -0.075"); g.set("size", "0.05 0.018")
        g.set("rgba", rgba); g.set("contype", "0"); g.set("conaffinity", "0"); g.set("group", "1"); g.set("mass", "0")
    g = ET.SubElement(pelvis, "geom")
    g.set("type", "cylinder"); g.set("name", prefix + "band_waist")
    g.set("pos", "0 0 0.035"); g.set("size", "0.125 0.012")
    g.set("rgba", rgba); g.set("contype", "0"); g.set("conaffinity", "0"); g.set("group", "1"); g.set("mass", "0")

RED = dict(glove="0.75 0.06 0.08 1", accent="0.95 0.12 0.12 1")
BLUE = dict(glove="0.08 0.22 0.85 1", accent="0.15 0.45 1.0 1")

def build(path, arms="baseline"):
    vis_root = ET.parse(VIS).getroot()
    model = ET.Element("mujoco", model="unit1_boxing_match")
    ET.SubElement(model, "compiler", angle="radian")
    ET.SubElement(model, "option", timestep="0.001", integrator="implicitfast", cone="elliptic", impratio="10", gravity="0 0 -9.80665")
    # assets + visual from chrome rig
    for tag in ("visual", "asset"):
        e = vis_root.find(tag)
        if e is not None: model.append(copy.deepcopy(e))
    default = ET.SubElement(model, "default")
    wb = ET.SubElement(model, "worldbody")
    # lights: cool dramatic
    ET.SubElement(wb, "light", name="key", pos="0 -4 5", dir="0.1 0.6 -1", diffuse="0.75 0.80 0.92", specular="0.6 0.6 0.7", castshadow="true")
    ET.SubElement(wb, "light", name="fill", pos="3 3 4", dir="-0.5 -0.5 -1", diffuse="0.30 0.36 0.50", specular="0.2 0.2 0.3", castshadow="false")
    ET.SubElement(wb, "light", name="rim", pos="-3 2 3.5", dir="0.5 -0.4 -0.8", diffuse="0.35 0.40 0.55", specular="0.4 0.4 0.5", castshadow="false")
    # canvas
    ET.SubElement(wb, "geom", name="floor", type="plane", size="12 12 0.1", rgba="0.16 0.19 0.26 1", contype="1", conaffinity="6",
                  friction="" + os.environ.get("FOOT_FRICTION","1.2") + " 0.01 0.001", condim="4")
    # ring posts and ropes (visual; posts collide with nothing needed)
    R = 3.0
    corners = {"red": (-R, -R), "blue": (R, R), "n1": (R, -R), "n2": (-R, R)}
    for cn, (x, y) in corners.items():
        col = RED["accent"] if cn == "red" else BLUE["accent"] if cn == "blue" else "0.55 0.60 0.70 1"
        ET.SubElement(wb, "geom", name=f"post_{cn}", type="cylinder", pos=f"{x} {y} 0.75", size="0.07 0.75", rgba="0.12 0.13 0.16 1", contype="0", conaffinity="0")
        ET.SubElement(wb, "geom", name=f"posttop_{cn}", type="cylinder", pos=f"{x} {y} 1.52", size="0.085 0.05", rgba=col, contype="0", conaffinity="0")
        ET.SubElement(wb, "geom", name=f"postlight_{cn}", type="sphere", pos=f"{x} {y} 1.62", size="0.06", rgba=col, contype="0", conaffinity="0")
    rope_cols = ["0.75 0.12 0.14 1", "0.85 0.87 0.92 1", "0.12 0.30 0.85 1"]
    pts = [(-R, -R), (R, -R), (R, R), (-R, R)]
    for k, z in enumerate((0.50, 0.85, 1.20)):
        for s in range(4):
            (x0, y0), (x1, y1) = pts[s], pts[(s + 1) % 4]
            ET.SubElement(wb, "geom", name=f"rope_{k}_{s}", type="capsule", fromto=f"{x0} {y0} {z} {x1} {y1} {z}", size="0.018",
                          rgba=rope_cols[k], contype="0", conaffinity="0")
    # canvas corner accents
    ET.SubElement(wb, "geom", name="canvas_red", type="cylinder", pos=f"{-R+0.45} {-R+0.45} 0.002", size="0.28 0.002", rgba="0.55 0.08 0.10 1", contype="0", conaffinity="0")
    ET.SubElement(wb, "geom", name="canvas_blue", type="cylinder", pos=f"{R-0.45} {R-0.45} 0.002", size="0.28 0.002", rgba="0.08 0.18 0.55 1", contype="0", conaffinity="0")

    red = robot_tree("red_", RED["accent"], RED["glove"], RED["accent"])
    blue = robot_tree("blue_", BLUE["accent"], BLUE["glove"], BLUE["accent"])
    # red collides with floor(1) and blue(4): contype 2, conaff 1|4=5
    # blue collides with floor(1) and red(2): contype 4, conaff 1|2=3
    set_contact(red, "red_", 2, 5)
    set_contact(blue, "blue_", 4, 3)
    add_accents(red, "red_", RED["accent"])
    add_accents(blue, "blue_", BLUE["accent"])
    # placement: red at -x facing +x (yaw 0), blue at +x facing -x (yaw 180)
    red.set("pos", "-0.55 0 0.94")
    blue.set("pos", "0.55 0 0.94"); blue.set("quat", "0 0 0 1")
    wb.append(red); wb.append(blue)

    act = ET.SubElement(model, "actuator")
    spec = json.load(open("/workspace/unit1_step12_mocap/sim_xml/rig_spec_v4_upgraded_arms.json"))
    up = {n.replace("_act", ""): float(s) for n, s in zip(spec["actuator_names"], spec["stall"])}
    limits = {}
    for prefix in ("red_", "blue_"):
        for jn in BASE_TAU:
            lim = BASE_TAU[jn] if arms == "baseline" else up[jn]
            limits[jn] = lim
            ET.SubElement(act, "motor", name=prefix + jn + "_act", joint=prefix + jn, gear="1",
                          ctrlrange=f"{-lim} {lim}", forcerange=f"{-lim} {lim}")
    ET.ElementTree(model).write(path)
    return limits

if __name__ == "__main__":
    lim = build(os.path.join(OUT, "boxing_scene_physics.xml"), arms=os.environ.get("ARMS", "baseline"))
    m = mujoco.MjModel.from_xml_path(os.path.join(OUT, "boxing_scene_physics.xml"))
    print("nq", m.nq, "nv", m.nv, "nu", m.nu, "nbody", m.nbody, "ngeom", m.ngeom)
    for p in ("red_", "blue_"):
        b = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, p + "pelvis")
        print(p, "mass", m.body_subtreemass[b])
    print(json.dumps(lim))
