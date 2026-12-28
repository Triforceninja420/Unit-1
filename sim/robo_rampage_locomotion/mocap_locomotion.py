"""Original approved kinematic mocap locomotion for the standalone Robo Rampage sims.

Reproduces the playback in the approved showcase renderer
(game_char_mocap/render_game_char_loco.py) on the same approved v0.2.7 clips
(unit1_game_char_v4_ref.npz, identical to the renderer's selected unit1_loco_v3 cycles):

  - Catmull-Rom interpolation of pelvis y/z and joints, slerp of the clip's own root
    quaternion (root height and orientation exactly as captured)
  - root x advances at the clip speed plus the clip's pelvis-x residual
  - foot locking: per-frame vertical offset that puts the lowest foot sole at 1 mm
    while grounded; flight frames interpolate the neighbouring contact offsets so
    airtime is preserved; smoothed, then a safety lift so no geom goes below ground

Speed: the demo runs walk 2.65 m/s, jog 5.36 m/s and sprint 8.05 m/s (18 MPH).
The clips were captured at walk 1.092, jog 3.085 and sprint 4.466 m/s. To travel at
the demo speed without skating, the clip is played faster in time by
demo_speed / clip_speed (cadence and root travel scale together, poses unchanged).

This is kinematic mocap playback, not a physics simulation.
"""
from __future__ import annotations

import base64
import io
import math
import os

import numpy as np
import mujoco

NP = 64
GROUND = 0.001
FLIGHT = 0.022
CLIPS = {"walk": 1.092039, "jog": 3.0854173, "sprint": 4.465989}


def _load_npz(path_no_ext: str):
    if os.path.exists(path_no_ext):
        return np.load(path_no_ext)
    b64 = path_no_ext + ".b64"
    if os.path.exists(b64):
        with open(b64, "r") as f:
            return np.load(io.BytesIO(base64.b64decode(f.read())))
    raise FileNotFoundError(path_no_ext)


def catmull(p0, p1, p2, p3, t):
    t2 = t * t
    t3 = t2 * t
    return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)


def q_slerp(a, b, t):
    dot = float(np.dot(a, b))
    if dot < 0:
        b = -b
        dot = -dot
    if dot > 0.9995:
        r = a + t * (b - a)
        return r / np.linalg.norm(r)
    th = np.arccos(np.clip(dot, -1, 1))
    return (np.sin((1 - t) * th) * a + np.sin(t * th) * b) / np.sin(th)


def smooth1d(x, sig, loop=True):
    r = int(3 * sig)
    if r == 0:
        return x
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sig) ** 2)
    k /= k.sum()
    if loop:
        return np.convolve(np.concatenate([x[-r:], x, x[:r]]), k, mode="valid")
    return np.convolve(np.pad(x, (r, r), mode="edge"), k, mode="valid")


class OriginalMocapLocomotion:
    """Approved kinematic mocap walk / jog / sprint with the renderer's foot locking."""

    def __init__(self, xml_path: str | None = None, mocap_path: str | None = None, fps: float = 60.0):
        here = os.path.dirname(os.path.abspath(__file__))
        xml_path = xml_path or os.path.join(here, "assets", "t800", "human_t800.xml")
        mocap_path = mocap_path or os.path.join(here, "assets", "mocap", "unit1_game_char_v4_ref.npz")
        self.model = mujoco.MjModel.from_xml_path(xml_path)
        self.data = mujoco.MjData(self.model)
        mujoco.mj_resetData(self.model, self.data)
        self.qpos0 = self.data.qpos.copy()
        lib = _load_npz(mocap_path)
        self.clips = {}
        for mode in ("walk", "jog", "sprint"):
            q = np.asarray(lib[f"{mode}_qpos"], dtype=np.float64)
            dur = float(lib[f"{mode}_dur"][0])
            dx = float(q[-1, 0] - q[0, 0] + np.mean(np.diff(q[:, 0])))
            ph = np.arange(NP) / NP
            xres = q[:, 0] - q[0, 0] - ph * dx
            self.clips[mode] = {"q": q, "dur": dur, "f": 1.0 / dur, "v": dx / dur, "xres": xres}
        bname = lambda gi: mujoco.mj_id2name(self.model, mujoco.mjtObj.mjOBJ_BODY, int(self.model.geom_bodyid[gi])) or ""
        self.left_g = [g for g in range(self.model.ngeom) if self.model.geom_bodyid[g] != 0 and bname(g).startswith("L") and ("foot" in bname(g) or "toe" in bname(g))]
        self.right_g = [g for g in range(self.model.ngeom) if self.model.geom_bodyid[g] != 0 and bname(g).startswith("R") and ("foot" in bname(g) or "toe" in bname(g))]
        self.all_g = [g for g in range(self.model.ngeom) if self.model.geom_bodyid[g] != 0]
        self.fps = float(fps)
        self._tables = {}
        self.mode = None
        self.speed = 0.0
        self.t = 0.0
        self.x = 0.0
        self.trips_triggered = 0
        self.pending_trip_reason = None

    # ---- geometry ----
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

    def foot_lows(self, q):
        self.data.qpos[:] = q
        mujoco.mj_kinematics(self.model, self.data)
        return (min(self.geom_low(g) for g in self.left_g),
                min(self.geom_low(g) for g in self.right_g),
                min(self.geom_low(g) for g in self.all_g))

    # ---- sampling (same as the renderer) ----
    def sample_cycle(self, mode, phase):
        c = self.clips[mode]
        q = c["q"]
        u = ((phase % 1.0) * NP) % NP
        i1 = int(np.floor(u)); t = u - i1
        i0 = (i1 - 1) % NP; i2 = (i1 + 1) % NP; i3 = (i1 + 2) % NP
        out = np.zeros(45)
        for j in [1, 2] + list(range(7, 45)):
            out[j] = catmull(q[i0, j], q[i1, j], q[i2, j], q[i3, j], t)
        qa = q[i1, 3:7] / np.linalg.norm(q[i1, 3:7])
        qb = q[i2, 3:7] / np.linalg.norm(q[i2, 3:7])
        out[3:7] = q_slerp(qa, qb, t)
        xr = catmull(c["xres"][i0], c["xres"][i1], c["xres"][i2], c["xres"][i3], t)
        return out, float(xr)

    def raw_cycle(self, mode, speed, fps):
        """Frames of one or more whole cycles at the playback rate, before foot locking."""
        c = self.clips[mode]
        scale = speed / c["v"] if speed > 0.05 else 1.0
        f_play = c["f"] * scale
        cycles = 1
        while abs(cycles * fps / f_play - round(cycles * fps / f_play)) > 1e-6 and cycles < 12:
            cycles += 1
        n = int(round(cycles * fps / f_play))
        dt = 1.0 / fps
        Q = np.zeros((n, 45))
        x = 0.0
        xr_prev = None
        phase = 0.0
        for i in range(n):
            out, xr = self.sample_cycle(mode, phase)
            if i > 0:
                x += speed * dt + (xr - xr_prev)
            xr_prev = xr
            out[0] = x
            Q[i] = out
            phase += f_play * dt
        return Q, scale, f_play

    def lock_feet(self, Q):
        n = len(Q)
        L = np.zeros(n); R = np.zeros(n); A = np.zeros(n)
        for i, q in enumerate(Q):
            L[i], R[i], A[i] = self.foot_lows(q)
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
                    off[i] = off_contact[nxt[0] - n] if False else off_contact[idx[-1]]
                elif len(nxt) == 0:
                    off[i] = off_contact[idx[0]]
                else:
                    a, b = prev[-1], nxt[0]
                    w = (i - a) / (b - a)
                    off[i] = (1 - w) * off_contact[a] + w * off_contact[b]
            # cyclic wrap for flight at the loop seam
            for i in range(n):
                if grounded[i]:
                    continue
                prev = idx[idx < i]; nxt = idx[idx > i]
                if len(prev) == 0 or len(nxt) == 0:
                    a = idx[-1]; b = idx[0]
                    span = (n - a) + b
                    dist = (i - a) % n
                    w = dist / max(span, 1)
                    off[i] = (1 - w) * off_contact[a] + w * off_contact[b]
        off_s = smooth1d(off, 1.2)
        off_s = np.where(grounded, 0.5 * off_s + 0.5 * off_contact, off_s)
        off_s = smooth1d(off_s, 0.8)
        Q = Q.copy()
        Q[:, 2] += off_s
        for i in range(n):
            a = self.foot_lows(Q[i])[2]
            if a < 0.0:
                Q[i, 2] += -a + GROUND
        grounded_out = grounded
        return Q, grounded_out

    def table(self, mode, speed):
        key = (mode, round(float(speed), 4))
        if key not in self._tables:
            Q, scale, f_play = self.raw_cycle(mode, speed, self.fps)
            Q, grounded = self.lock_feet(Q)
            self._tables[key] = {"Q": Q, "scale": scale, "f": f_play, "grounded": grounded}
        return self._tables[key]

    def cadence_hz(self, speed: float, mode: str | None = None) -> float:
        mode = mode or self.mode or "sprint"
        if mode not in self.clips:
            return 0.0
        c = self.clips[mode]
        return c["f"] * (speed / c["v"] if speed > 0.05 else 1.0)

    def reset(self, mode: str, speed: float):
        self.mode = mode
        self.speed = float(speed)
        self.t = 0.0
        self.x = 0.0

    def step(self, dt: float, move_speed: float, gait_mode: str):
        if gait_mode not in self.clips:
            gait_mode = "walk"
        if self.mode != gait_mode or abs(self.speed - move_speed) > 1e-9:
            self.reset(gait_mode, move_speed)
        tab = self.table(gait_mode, move_speed)
        Q = tab["Q"]
        n = len(Q)
        u = (self.t * self.fps) % n
        i0 = int(math.floor(u)) % n
        i1 = (i0 + 1) % n
        a = u - math.floor(u)
        q = (1 - a) * Q[i0] + a * Q[i1]
        # root quaternion: nlerp is fine between adjacent 60 Hz frames
        qa = Q[i0, 3:7]; qb = Q[i1, 3:7]
        q[3:7] = q_slerp(qa, qb, a)
        # unwrap x across the loop seam
        cycle_dx = Q[-1, 0] - Q[0, 0] + (Q[1, 0] - Q[0, 0])
        loops = math.floor(self.t * self.fps / n)
        x = q[0] + loops * cycle_dx
        q[0] = x
        self.data.qpos[:] = q
        self.data.qvel[:] = 0.0
        mujoco.mj_forward(self.model, self.data)
        self.t += dt
        return q
