"""PD-tracked dynamic boxing choreography generator (NOT an autonomous RL policy).
Builds reference joint trajectories for Red and Blue corner Unit-1 robots in their own heading frames."""
import numpy as np, mujoco
from common import *
from ik import arm_ik

L1 = 0.45; L2 = 0.42

def leg_ik(px, pz, fx, fz, pitch):
    """Sagittal 2-link leg IK. px,pz pelvis pos in heading frame; fx,fz ankle-joint target; pitch = pelvis pitch (+= forward lean).
    Returns hip_pitch, knee, ankle_pitch (foot flat on ground)."""
    # hip joint is at pelvis origin (thigh body at hip)
    dx = fx - px; dz = fz - pz
    D = np.hypot(dx, dz)
    D = min(D, L1 + L2 - 1e-4)
    # knee
    ck = (D * D - L1 * L1 - L2 * L2) / (2 * L1 * L2)
    knee = np.arccos(np.clip(ck, -1, 1))
    # angle of hip->ankle from downward vertical, positive forward
    phi = np.arctan2(dx, -dz)
    a = np.arctan2(L2 * np.sin(knee), L1 + L2 * np.cos(knee))
    thigh = phi + a  # thigh angle from vertical, positive = thigh swings backward? check sign
    # hip pitch positive swings foot backward => thigh angle backward positive. Use convention found empirically: positive hip pitch moves foot back.
    hip = thigh - pitch
    # foot flat: foot pitch = hip + knee + ankle + pelvis pitch = 0
    ankle = -(hip + knee + pitch)
    return hip, knee, ankle

def mj_smooth(u):
    u = np.clip(u, 0, 1)
    return u * u * u * (10 - 15 * u + 6 * u * u)

class Track:
    """Piecewise minimum-jerk keyframes. keys: list of (t, value ndarray)."""
    def __init__(self, dim):
        self.dim = dim; self.keys = []
    def add(self, t, v):
        self.keys.append((float(t), np.asarray(v, float).copy()))
    def __call__(self, t):
        ks = sorted(self.keys, key=lambda kv: kv[0])
        if t <= ks[0][0]: return ks[0][1].copy()
        if t >= ks[-1][0]: return ks[-1][1].copy()
        for i in range(len(ks) - 1):
            t0, v0 = ks[i]; t1, v1 = ks[i + 1]
            if t0 <= t <= t1:
                u = mj_smooth((t - t0) / max(t1 - t0, 1e-9))
                return v0 + (v1 - v0) * u
        return ks[-1][1].copy()


def leg_ik(px, pz, fx, fz, pitch):
    dx = fx - px; dz = fz - pz
    D = min(np.hypot(dx, dz), L1 + L2 - 1e-4)
    ck = (D * D - L1 * L1 - L2 * L2) / (2 * L1 * L2)
    knee = np.arccos(np.clip(ck, -1, 1))
    alpha = np.arctan2(-dx, -dz)
    beta = np.arctan2(L2 * np.sin(knee), L1 + L2 * np.cos(knee))
    hip = alpha - beta - pitch
    ankle = -(hip + knee + pitch)
    return hip, knee, ankle
