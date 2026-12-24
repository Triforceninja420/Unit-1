import numpy as np, mujoco
from common import *
from ik import arm_ik
from choreo import leg_ik

def quat_yaw_pitch(yaw, pitch):
    # pitch > 0 = forward lean (rotation about body +y? check)
    cy, sy = np.cos(yaw / 2), np.sin(yaw / 2)
    cp, sp = np.cos(pitch / 2), np.sin(pitch / 2)  # positive pitch = forward lean
    # q = qyaw * qpitch
    return np.array([cy * cp, -sy * sp, cy * sp, sy * cp])

class Poser:
    def __init__(self, m, d, R, yaw0):
        self.m = m; self.d = d; self.R = R; self.yaw0 = yaw0
        self.warm = {}
        self.good = {}
        self.guard_seed = {}
    def set(self, pelvis_xy, pelvis_z, yaw_rel, pitch, feet, gloves, extra=None):
        """feet: dict L/R -> (fx, fy) in heading frame relative to pelvis nominal? we'll use world.
        Simpler: feet and gloves given in world coordinates."""
        d = self.d; R = self.R; m = self.m
        yaw = self.yaw0 + yaw_rel
        rq = R.root_q
        d.qpos[rq:rq + 2] = pelvis_xy
        d.qpos[rq + 2] = pelvis_z
        d.qpos[rq + 3:rq + 7] = quat_yaw_pitch(yaw, pitch)
        c, s = np.cos(yaw), np.sin(yaw)
        # legs
        for side in "LR":
            fw = np.asarray(feet[side], float)  # world xy of ankle
            rel = fw - np.asarray(pelvis_xy)
            fx = c * rel[0] + s * rel[1]  # heading frame forward
            fy = -s * rel[0] + c * rel[1]
            hip, knee, ankle = leg_ik(0.0, pelvis_z, fx, 0.07, pitch)
            d.qpos[R.qadr[idx(f"{side}_hip_pitch")]] = hip
            d.qpos[R.qadr[idx(f"{side}_knee")]] = knee
            d.qpos[R.qadr[idx(f"{side}_ankle_pitch")]] = ankle
            # lateral: hip roll to place foot at fy. small
            lat = fy - (0.104 if side == "L" else -0.104)
            # hip roll sign: positive roll moves left? set later
            d.qpos[R.qadr[idx(f"{side}_hip_roll")]] = 0.0
            d.qpos[R.qadr[idx(f"{side}_ankle_roll")]] = 0.0
            d.qpos[R.qadr[idx(f"{side}_hip_yaw")]] = 0.0
        mujoco.mj_kinematics(m, d)
        for side in "LR":
            gw = np.asarray(gloves[side], float)
            q0 = self.warm.get(side)
            q, err = arm_ik(m, d, R, side, gw, q_init=q0, iters=40)
            # Reject IK branch flips (shoulder roll/pitch jumping toward joint limits),
            # which drop the glove out of guard and look like arm flailing.
            flipped = (err > 0.06) or (abs(q[1]) > 1.4) or (q0 is not None and np.max(np.abs(q - q0)) > 1.2)
            if flipped or (q0 is None and err > 0.08):
                seeds = []
                if side in self.guard_seed:
                    seeds.append(self.guard_seed[side])
                if side in self.good:
                    seeds.append(self.good[side])
                if q0 is not None:
                    seeds.append(q0)
                best = (err, q)
                for sd in seeds:
                    q2, err2 = arm_ik(m, d, R, side, gw, q_init=sd, iters=50)
                    jump = np.max(np.abs(q2 - sd))
                    if err2 + 1e-4 < best[0]:
                        best = (err2, q2)
                # restore best into qpos
                names = [f"{side}_shoulder_pitch", f"{side}_shoulder_roll", f"{side}_shoulder_yaw", f"{side}_elbow", f"{side}_forearm_roll", f"{side}_wrist_flex"]
                for n, v in zip(names, best[1]):
                    d.qpos[R.qadr[idx(n)]] = v
                q, err = best[1], best[0]
            self.warm[side] = q
            if err < 0.06 and abs(q[1]) < 1.3:
                self.good[side] = q.copy()
                if side not in self.guard_seed and q[3] < -1.2:
                    self.guard_seed[side] = q.copy()
        if extra:
            for k, v in extra.items():
                d.qpos[R.qadr[idx(k)]] = v
        return d.qpos[R.root_q:R.root_q + 7 + 0].copy(), d.qpos[R.qadr].copy()
