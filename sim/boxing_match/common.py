import numpy as np, mujoco, json
SCENE = "/workspace/unit1_boxing_match/boxing_scene_physics.xml"
SPEC = json.load(open("/workspace/unit1_step12_mocap/sim_xml/rig_spec_v4_upgraded_arms.json"))
JN = [n.replace("_act", "") for n in SPEC["actuator_names"]]

class Robot:
    def __init__(self, m, prefix):
        self.m = m; self.p = prefix
        self.qadr = np.array([m.jnt_qposadr[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, prefix + n)] for n in JN])
        self.vadr = np.array([m.jnt_dofadr[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, prefix + n)] for n in JN])
        self.act = np.array([mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_ACTUATOR, prefix + n + "_act") for n in JN])
        self.root_q = m.jnt_qposadr[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, prefix + "root")]
        self.root_v = m.jnt_dofadr[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, prefix + "root")]
        self.pelvis = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, prefix + "pelvis")
        self.lim = m.actuator_forcerange[self.act, 1].copy()
        self.bodies = {mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_BODY, b): b for b in range(m.nbody) if (mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_BODY, b) or "").startswith(prefix)}
        self.geoms = {mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, g): g for g in range(m.ngeom) if (mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, g) or "").startswith(prefix)}

def idx(n): return JN.index(n)
