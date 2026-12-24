import numpy as np, mujoco
from common import *

ARM = {s: [f"{s}_shoulder_pitch", f"{s}_shoulder_roll", f"{s}_shoulder_yaw", f"{s}_elbow", f"{s}_forearm_roll", f"{s}_wrist_flex"] for s in "LR"}

def arm_ik(m, d, R, side, target, q_init=None, iters=60, reg=None):
    """Solve arm joints so the glove center reaches world target. Works on d.qpos in place (returns joint values)."""
    names = ARM[side]
    qa = [R.qadr[idx(n)] for n in names]
    va = [R.vadr[idx(n)] for n in names]
    gid = R.geoms[R.p + "glove_" + side]
    jids = [mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, R.p + n) for n in names]
    lo = np.array([m.jnt_range[j, 0] for j in jids]); hi = np.array([m.jnt_range[j, 1] for j in jids])
    if q_init is not None:
        for a, v in zip(qa, q_init): d.qpos[a] = v
    qref = np.array([d.qpos[a] for a in qa])
    jacp = np.zeros((3, m.nv))
    for it in range(iters):
        mujoco.mj_kinematics(m, d); mujoco.mj_comPos(m, d)
        err = target - d.geom_xpos[gid]
        if np.linalg.norm(err) < 1e-4: break
        mujoco.mj_jacGeom(m, d, jacp, None, gid)
        J = jacp[:, va]
        lam = 1e-3
        dq = J.T @ np.linalg.solve(J @ J.T + lam * np.eye(3), err)
        # nullspace: pull forearm roll / wrist toward 0, keep elbow bent
        q = np.array([d.qpos[a] for a in qa])
        Jn = np.linalg.pinv(J)
        null = np.eye(len(qa)) - Jn @ J
        pref = -0.05 * (q - qref)
        dq = dq + null @ pref
        q = np.clip(q + np.clip(dq, -0.3, 0.3), lo, hi)
        for a, v in zip(qa, q): d.qpos[a] = v
    mujoco.mj_kinematics(m, d)
    return np.array([d.qpos[a] for a in qa]), np.linalg.norm(target - d.geom_xpos[gid])
