"""T-800 athletic showcase: the approved original kinematic mocap transition arc.

Recovered from game_char_mocap/render_game_char_loco.py (approved showcase renderer):
same selected LAFAN1 cycles (unit1_game_char_v4_ref.npz is identical to them), same
phase-aligned smootherstep blend tree, Catmull-Rom / slerp sampling, forward travel
with the pelvis-x residual, and the same foot-locking floor grounding.

Change for the demo: the arc now runs idle -> walk 3 MPH -> power walk 6 MPH ->
jog 12 MPH -> sprint 18 MPH -> back down to idle. The clips were captured slower
(walk 1.09, power walk 1.76, jog 3.09, sprint 4.47 m/s). Each clip's cadence is
scaled by demo_speed / clip_speed and its fore-aft leg swing is scaled about the
clip mean by the same ratio, so the stride length grows with the speed and a
planted foot stays fixed on the ground. Lateral and vertical motion, root height
and root orientation stay as captured.

Locomotion here is kinematic mocap playback, not physics.
"""
from __future__ import annotations

import base64
import io
import os

import numpy as np
import mujoco

from mocap_locomotion import _load_npz, catmull, q_slerp, smooth1d


def load_showcase_npz(path):
    """Load a showcase trajectory; the repo stores it as base64 text (path + '.b64')."""
    if os.path.isfile(path):
        return np.load(path)
    with open(path + ".b64", "r", encoding="ascii") as f:
        return np.load(io.BytesIO(base64.b64decode(f.read())))


def load_t800_model(xml_path=None):
    """Load the T-800 display model; its PNG textures are stored as base64 text ('.png.b64')."""
    here = os.path.dirname(os.path.abspath(__file__))
    xml_path = xml_path or os.path.join(here, "assets", "t800", "human_t800.xml")
    base = os.path.dirname(xml_path)
    pngs = ["chrome_stan.png", "floor_t2_studio.png"]
    if all(os.path.isfile(os.path.join(base, n)) for n in pngs):
        return mujoco.MjModel.from_xml_path(xml_path)
    assets = {}
    for root, _, files in os.walk(base):
        for name in files:
            full = os.path.join(root, name)
            rel = os.path.relpath(full, base).replace(os.sep, "/")
            if name.endswith(".b64"):
                with open(full, "r", encoding="ascii") as f:
                    assets[rel[:-4]] = base64.b64decode(f.read())
            elif not name.endswith(".png"):
                with open(full, "rb") as f:
                    assets[rel] = f.read()
    with open(xml_path, "r", encoding="utf-8") as f:
        return mujoco.MjModel.from_xml_string(f.read(), assets)

NP = 64
GROUND = 0.001
FLIGHT = 0.022
FPS = 60.0
MPH = 2.2369362920544

ORDER = ["idle", "walk", "power_walk", "jog", "sprint"]
LABEL = {"idle": "IDLE", "walk": "WALK", "power_walk": "POWER WALK", "jog": "JOG", "sprint": "SPRINT"}
DEMO_SPEED = {  # m/s
    "idle": 0.0,
    "walk": 3.0 / MPH,
    "power_walk": 6.0 / MPH,
    "jog": 12.0 / MPH,
    "sprint": 18.0 / MPH,
}
CLIP_SPEED = {"walk": 1.092039, "power_walk": 1.7565676, "jog": 3.0854173, "sprint": 4.465989}

KEYS = [
    (0.0, "idle"), (1.4, "idle"),
    (3.0, "walk"), (4.8, "walk"),
    (6.0, "power_walk"), (7.4, "power_walk"),
    (8.6, "jog"), (10.0, "jog"),
    (11.3, "sprint"), (13.8, "sprint"),
    (15.0, "jog"), (15.9, "power_walk"), (16.7, "walk"), (17.4, "walk"),
    (18.0, "idle"),
]


def ease(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * t * (t * (6 * t - 15) + 10)


def blend_weights(t):
    if t <= KEYS[0][0]:
        return {s: float(s == KEYS[0][1]) for s in ORDER}
    for (t0, s0), (t1, s1) in zip(KEYS[:-1], KEYS[1:]):
        if t0 <= t <= t1:
            a = float(ease((t - t0) / max(t1 - t0, 1e-9)))
            return {s: (1 - a) * float(s == s0) + a * float(s == s1) for s in ORDER}
    return {s: float(s == KEYS[-1][1]) for s in ORDER}


class ShowcaseRig:
    def __init__(self):
        here = os.path.dirname(os.path.abspath(__file__))
        self.model = load_t800_model()
        self.data = mujoco.MjData(self.model)
        lib = _load_npz(os.path.join(here, "assets", "mocap", "unit1_game_char_v4_ref.npz"))
        self.clips = {}
        for mode in ORDER:
            q = np.asarray(lib[f"{mode}_qpos"], dtype=np.float64)
            if mode == "idle":
                self.clips[mode] = dict(q=q, f=0.0, v=0.0, xres=np.zeros(NP))
                continue
            dx = float(q[-1, 0] - q[0, 0] + np.mean(np.diff(q[:, 0])))
            ph = np.arange(NP) / NP
            self.clips[mode] = dict(q=q, f=1.0 / float(lib[f"{mode}_dur"][0]), v=dx / float(lib[f"{mode}_dur"][0]),
                                    xres=q[:, 0] - q[0, 0] - ph * dx)
        bn = lambda g: mujoco.mj_id2name(self.model, mujoco.mjtObj.mjOBJ_BODY, int(self.model.geom_bodyid[g])) or ""
        self.left_g = [g for g in range(self.model.ngeom) if self.model.geom_bodyid[g] != 0 and bn(g).startswith("L") and ("foot" in bn(g) or "toe" in bn(g))]
        self.right_g = [g for g in range(self.model.ngeom) if self.model.geom_bodyid[g] != 0 and bn(g).startswith("R") and ("foot" in bn(g) or "toe" in bn(g))]
        self.all_g = [g for g in range(self.model.ngeom) if self.model.geom_bodyid[g] != 0]
        self.foot_body = {s: mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, f"{s}_foot") for s in "LR"}
        # phase alignment: left foot furthest forward ~ heel strike, aligned to the walk
        refs = {}
        for mode in ORDER:
            if mode == "idle":
                refs[mode] = 0
                continue
            rel = []
            for x in self.clips[mode]["q"]:
                self.data.qpos[:] = x
                mujoco.mj_kinematics(self.model, self.data)
                rel.append(self.data.xpos[self.foot_body["L"], 0] - self.data.xpos[mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "pelvis"), 0])
            refs[mode] = int(np.argmax(rel))
        self.shift = {m: (0 if m == "idle" else (refs[m] - refs["walk"]) % NP) for m in ORDER}

    def geom_low(self, gi):
        m, d = self.model, self.data
        t = m.geom_type[gi]; c = d.geom_xpos[gi]; R = d.geom_xmat[gi].reshape(3, 3); s = m.geom_size[gi]
        if t == mujoco.mjtGeom.mjGEOM_SPHERE:
            return float(c[2] - s[0])
        if t == mujoco.mjtGeom.mjGEOM_MESH:
            i = m.geom_dataid[gi]
            v = m.mesh_vert[m.mesh_vertadr[i]:m.mesh_vertadr[i] + m.mesh_vertnum[i]]
            return float((v @ R.T + c)[:, 2].min())
        if t == mujoco.mjtGeom.mjGEOM_ELLIPSOID:
            return float(c[2] - np.linalg.norm(R[2, :] * s))
        ax = R[:, 2]
        if t in (mujoco.mjtGeom.mjGEOM_CAPSULE, mujoco.mjtGeom.mjGEOM_CYLINDER):
            return float(c[2] - abs(ax[2]) * s[1] - s[0] * np.sqrt(max(0.0, 1 - ax[2] ** 2)))
        if t == mujoco.mjtGeom.mjGEOM_BOX:
            return float(c[2] - (abs(R[2, 0]) * s[0] + abs(R[2, 1]) * s[1] + abs(R[2, 2]) * s[2]))
        return float(c[2] - m.geom_rbound[gi])

    def lows(self, q):
        self.data.qpos[:] = q
        mujoco.mj_kinematics(self.model, self.data)
        return (min(self.geom_low(g) for g in self.left_g), min(self.geom_low(g) for g in self.right_g),
                min(self.geom_low(g) for g in self.all_g))

    def sample(self, mode, phase, stride_scale):
        c = self.clips[mode]
        q = c["q"]
        u = ((phase % 1.0) * NP + self.shift[mode]) % NP
        i1 = int(np.floor(u)); t = u - i1
        i0 = (i1 - 1) % NP; i2 = (i1 + 1) % NP; i3 = (i1 + 2) % NP
        out = np.zeros(45)
        for j in [1, 2] + list(range(7, 45)):
            out[j] = catmull(q[i0, j], q[i1, j], q[i2, j], q[i3, j], t)
        qa = q[i1, 3:7] / np.linalg.norm(q[i1, 3:7]); qb = q[i2, 3:7] / np.linalg.norm(q[i2, 3:7])
        out[3:7] = q_slerp(qa, qb, t)
        xr = catmull(c["xres"][i0], c["xres"][i1], c["xres"][i2], c["xres"][i3], t)
        if abs(stride_scale - 1.0) > 1e-9:
            # scale fore-aft swing about each joint's cycle mean: hips, knees, ankles
            for j in (9, 10, 11, 27, 28, 29):
                mean = float(np.mean(q[:, j]))
                out[j] = mean + (out[j] - mean) * stride_scale
        return out, float(xr)


def build_transition(rig: ShowcaseRig, stride_gain: dict | None = None, fps: float = FPS):
    dt = 1.0 / fps
    n = int(round(18.0 * fps)) + 1
    ts = np.arange(n) * dt
    Q = np.zeros((n, 45)); speeds = np.zeros(n); W = []
    phase = 0.0; x = 0.0; xr_prev = None
    gain = stride_gain or {}
    for i, t in enumerate(ts):
        w = blend_weights(float(t))
        W.append(w)
        loco = sum(w[s] for s in ORDER if s != "idle")
        v = sum(w[s] * DEMO_SPEED[s] for s in ORDER)
        f_loco = sum(w[s] * rig.clips[s]["f"] * (DEMO_SPEED[s] / CLIP_SPEED[s]) for s in ORDER if s != "idle") / max(loco, 1e-9)
        poses = []; xrs = []; wts = []
        for s in ORDER:
            if w[s] <= 1e-6:
                continue
            if s == "idle":
                poses.append(rig.clips[s]["q"][0].copy()); xrs.append(0.0)
            else:
                k = gain.get(s, 1.0)  # 1.0 = captured stride shape; cadence carries the speed
                # stride scale relative to the captured stride; cap keeps joints in range
                p, xr = rig.sample(s, phase, k)
                poses.append(p); xrs.append(xr)
            wts.append(w[s])
        wts = np.array(wts) / sum(wts)
        out = np.zeros(45)
        for p, ww in zip(poses, wts):
            out[1] += ww * p[1]; out[2] += ww * p[2]; out[7:] += ww * p[7:]
        qq = poses[0][3:7].copy(); acc = wts[0]
        for p, ww in zip(poses[1:], wts[1:]):
            qq = q_slerp(qq, p[3:7], ww / (acc + ww)); acc += ww
        out[3:7] = qq / np.linalg.norm(qq)
        xr = float(np.dot(wts, xrs))
        if i > 0:
            x += v * dt + (xr - xr_prev)
        xr_prev = xr
        out[0] = x
        Q[i] = out
        speeds[i] = v
        phase += f_loco * dt if loco > 0.02 else 0.0
    for i, t in enumerate(ts):
        wi = W[i].get("idle", 0.0)
        if wi > 0:
            br = np.sin(2 * np.pi * t / 3.6)
            Q[i, 2] += wi * 0.0035 * br
            Q[i, 18] += wi * np.deg2rad(0.8) * br
            Q[i, 36] += wi * np.deg2rad(0.8) * br
    states = [max(ORDER, key=lambda s: w.get(s, 0)) for w in W]
    return dict(T=ts, Q=Q, v=speeds, W=W, states=states, fps=fps)


def lock_feet(rig: ShowcaseRig, Q, fps=FPS):
    """Original renderer foot locking (edge smoothing, sequence is not a loop)."""
    Q = Q.copy()
    n = len(Q)
    L = np.zeros(n); R = np.zeros(n); A = np.zeros(n)
    for i, q in enumerate(Q):
        L[i], R[i], A[i] = rig.lows(q)
    mn = np.minimum(L, R)
    stance = float(np.percentile(mn, 8))
    grounded = (mn - stance) < FLIGHT
    off_contact = GROUND - mn
    off = off_contact.copy()
    idx = np.where(grounded)[0]
    if len(idx) == 0:
        off[:] = GROUND - stance
    else:
        for i in range(n):
            if grounded[i]:
                continue
            prev = idx[idx < i]; nxt = idx[idx > i]
            if len(prev) == 0 and len(nxt) == 0:
                off[i] = GROUND - stance
            elif len(prev) == 0:
                off[i] = off_contact[nxt[0]]
            elif len(nxt) == 0:
                off[i] = off_contact[prev[-1]]
            else:
                a, b = prev[-1], nxt[0]
                wv = (i - a) / (b - a)
                off[i] = (1 - wv) * off_contact[a] + wv * off_contact[b]
    k = fps / 30.0
    off_s = smooth1d(off, 1.2 * k, loop=False)
    off_s = np.where(grounded, 0.5 * off_s + 0.5 * off_contact, off_s)
    off_s = smooth1d(off_s, 0.8 * k, loop=False)
    Q[:, 2] += off_s
    for i in range(n):
        a = rig.lows(Q[i])[2]
        if a < 0.0:
            Q[i, 2] += -a + GROUND
    lows = np.array([rig.lows(q) for q in Q])
    return Q, grounded, lows
