#!/usr/bin/env python3
"""Unit-1 video-game-character KINEMATIC MOCAP locomotion showcase (NOT physics simulation).

Plays back / blends the retargeted LAFAN1 human mocap cycles from unit1_loco_v3.npz
(read-only copy) on the T-800 display rig human_t800.xml (loaded read-only; lighting /
floor grid edits are in memory only).

Outputs (renders/): walk, sprint, full transition x side + 3/4 view, 30 fps H.264.
QA (qa/): metrics json + keyframe/transition strips.
"""
import os, sys, json, subprocess, hashlib
os.environ.setdefault("MUJOCO_GL", "egl")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np, mujoco
from PIL import Image, ImageDraw, ImageFont

HERE = "/workspace/unit1_step11_work/game_char_mocap"
SRC = os.path.join(HERE, "src")
QA = os.path.join(HERE, "qa")
REND = os.path.join(HERE, "renders")
os.makedirs(QA, exist_ok=True); os.makedirs(REND, exist_ok=True)
XML = "/workspace/unit1_step11_work/terminator_human_render/human_t800.xml"
PROTECTED = {XML: "eab1018e58791fcd16bbf05980dca6c5",
             "/workspace/unit1_step11_work/movie_moves_upgrade/t800_flying_jump_kick.mp4": "312fc94b97344f75ee7f7faa10bd80d6"}
md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()

W, H, FPS = 1280, 720, 30
DT = 1.0 / FPS
FD = "/usr/share/fonts/truetype/dejavu/"
F = lambda s, b=True: ImageFont.truetype(FD + ("DejaVuSans-Bold.ttf" if b else "DejaVuSans.ttf"), s)
GROUND = 0.001

m = mujoco.MjModel.from_xml_path(XML)
d = mujoco.MjData(m)
LIGHT0 = m.light_pos.copy()
FLOOR_G = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, "floor")
m.geom_size[FLOOR_G, 0] = 150.0; m.geom_size[FLOOR_G, 1] = 150.0
m.mat_reflectance[int(m.geom_matid[FLOOR_G])] = 0.16

# ---------------- brighter studio lighting (in memory only) ----------------
m.vis.headlight.ambient[:] = [0.30, 0.31, 0.34]
m.vis.headlight.diffuse[:] = [0.42, 0.43, 0.46]
m.vis.headlight.specular[:] = [0.5, 0.5, 0.55]
for li in range(m.nlight):
    m.light_diffuse[li] = np.clip(m.light_diffuse[li] * 1.25 + 0.08, 0, 1)

def paint_floor_grid(spacing_m=0.5, floor_half=22.0, texrepeat=12.0):
    mid = int(m.geom_matid[FLOOR_G])
    tid = int([x for x in np.asarray(m.mat_texid[mid]).ravel() if x >= 0][0])
    w, h, c = int(m.tex_width[tid]), int(m.tex_height[tid]), int(m.tex_nchannel[tid])
    a0 = int(m.tex_adr[tid])
    tex = m.tex_data[a0:a0 + w * h * c].reshape(h, w, c)
    px_per_m = w / (2.0 * floor_half / texrepeat)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    def line_mask(step, width):
        def dl(v):
            r = np.mod(v, step); return np.minimum(r, step - r)
        return np.clip(width - np.minimum(dl(xx + 0.5), dl(yy + 0.5)), 0.0, 1.0)
    minor = line_mask(spacing_m * px_per_m, 1.3)
    major = line_mask(1.0 * px_per_m, 2.2)
    base = tex[..., :3].astype(np.float64) * 1.25 + 6.0
    col_minor = np.array([95.0, 108.0, 128.0]); col_major = np.array([150.0, 165.0, 190.0])
    out = base * (1 - 0.75 * minor[..., None]) + col_minor * (0.75 * minor[..., None])
    out = out * (1 - 0.9 * major[..., None]) + col_major * (0.9 * major[..., None])
    tex[..., :3] = np.clip(out, 0, 255).astype(np.uint8)
paint_floor_grid()

# ---------------- geometry helpers ----------------
def geom_low(gi):
    t = m.geom_type[gi]; c = d.geom_xpos[gi]; R = d.geom_xmat[gi].reshape(3, 3); s = m.geom_size[gi]
    if t == mujoco.mjtGeom.mjGEOM_SPHERE: return float(c[2] - s[0])
    if t == mujoco.mjtGeom.mjGEOM_MESH:
        i = m.geom_dataid[gi]; v = m.mesh_vert[m.mesh_vertadr[i]:m.mesh_vertadr[i] + m.mesh_vertnum[i]]
        return float((v @ R.T + c)[:, 2].min())
    if t == mujoco.mjtGeom.mjGEOM_ELLIPSOID: return float(c[2] - np.linalg.norm(R[2, :] * s))
    ax = R[:, 2]
    if t in (mujoco.mjtGeom.mjGEOM_CAPSULE, mujoco.mjtGeom.mjGEOM_CYLINDER):
        return float(c[2] - abs(ax[2]) * s[1] - s[0] * np.sqrt(max(0.0, 1 - ax[2] ** 2)))
    if t == mujoco.mjtGeom.mjGEOM_BOX:
        return float(c[2] - (abs(R[2, 0]) * s[0] + abs(R[2, 1]) * s[1] + abs(R[2, 2]) * s[2]))
    return float(c[2] - m.geom_rbound[gi])

bname = lambda gi: m.body(int(m.geom_bodyid[gi])).name
LEFT_G = [g for g in range(m.ngeom) if m.geom_bodyid[g] != 0 and bname(g).startswith("L") and ("foot" in bname(g) or "toe" in bname(g))]
RIGHT_G = [g for g in range(m.ngeom) if m.geom_bodyid[g] != 0 and bname(g).startswith("R") and ("foot" in bname(g) or "toe" in bname(g))]
ALL_G = [g for g in range(m.ngeom) if m.geom_bodyid[g] != 0]
BID = lambda n: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, n)
B_PEL, B_HEAD = BID("pelvis"), BID("head")
B_LF, B_RF, B_LH, B_RH = BID("L_foot"), BID("R_foot"), BID("L_hand"), BID("R_hand")

def fk_feet(q):
    d.qpos[:] = q; mujoco.mj_forward(m, d)
    return min(geom_low(g) for g in LEFT_G), min(geom_low(g) for g in RIGHT_G), min(geom_low(g) for g in ALL_G)

# ---------------- mocap library ----------------
LIB = np.load(os.path.join(SRC, "unit1_loco_v3.npz"), allow_pickle=True)
LQ = LIB["qpos"].astype(np.float64)
PR = LIB["phase_rates"].astype(np.float64) * 50.0   # cycles / s
VC = LIB["v_clips"].astype(np.float64)
NP = 64

# chosen clips (see clip selection notes in report)
SEL = {
    "idle":       (0, 0),
    "walk":       (1, 0),   # walk1_subject2 1.09 m/s, flat-foot 95%, pelvis bounce 2.8 cm
    "power_walk": (2, 0),   # walk1_subject1 1.76 m/s
    "jog":        (3, 6),   # sprint1_subject2 3.09 m/s (jog)
    "sprint":     (4, 4),   # sprint1_subject2 4.47 m/s, 17 deg lean
}
CLIP_NAMES = {
    "idle": "synthetic_stand", "walk": "walk1_subject2.bvh [2002:2037]",
    "power_walk": "walk1_subject1.bvh [2946:2977]", "jog": "sprint1_subject2.bvh [239:260]",
    "sprint": "sprint1_subject2.bvh [3584:3601]",
}
ORDER = ["idle", "walk", "power_walk", "jog", "sprint"]

def build_cycle(name):
    mi, k = SEL[name]
    q = LQ[mi, k].copy()
    if name == "idle":
        return dict(q=q, dx=0.0, f=0.0, v=0.0, xres=np.zeros(NP), shift=0)
    dx = float(q[-1, 0] - q[0, 0] + np.mean(np.diff(q[:, 0])))
    ph = np.arange(NP) / NP
    xres = q[:, 0] - q[0, 0] - ph * dx
    # cyclic phase alignment: put LEFT heel-strike (left foot lowest & forward) at phase 0.
    # Find phase where left foot is lowest and use minimum; shift so that index -> 0.
    Lz = np.array([fk_feet(x)[0] for x in q])
    # left heel strike ~ first frame of left stance plateau: use argmin of L foot within the cycle
    # Use left-foot forward-most point as the reference event instead (robust): argmax L_foot rel x
    rel = []
    for x in q:
        d.qpos[:] = x; mujoco.mj_forward(m, d)
        rel.append(d.xpos[B_LF, 0] - d.xpos[B_PEL, 0])
    ref = int(np.argmax(rel))  # left foot furthest forward ~ heel strike
    return dict(q=q, dx=dx, f=float(PR[mi, k]), v=float(VC[mi, k]), xres=xres, ref=ref)

CYC = {n: build_cycle(n) for n in ORDER}

def catmull(p0, p1, p2, p3, t):
    t2 = t * t; t3 = t2 * t
    return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)

def q_slerp(a, b, t):
    dot = float(np.dot(a, b))
    if dot < 0: b = -b; dot = -dot
    if dot > 0.9995:
        r = a + t * (b - a); return r / np.linalg.norm(r)
    th = np.arccos(np.clip(dot, -1, 1))
    return (np.sin((1 - t) * th) * a + np.sin(t * th) * b) / np.sin(th)

def sample_cycle(name, phase, shift=0):
    """Sample a cycle at cyclic 'phase' (cycles), with cyclic index offset 'shift' for alignment."""
    c = CYC[name]; q = c["q"]
    u = ((phase % 1.0) * NP + shift) % NP
    i1 = int(np.floor(u)); t = u - i1
    i0 = (i1 - 1) % NP; i2 = (i1 + 1) % NP; i3 = (i1 + 2) % NP
    out = np.zeros(45)
    for j in list(range(1, 3)) + list(range(7, 45)):
        out[j] = catmull(q[i0, j], q[i1, j], q[i2, j], q[i3, j], t)
    qa = q[i1, 3:7] / np.linalg.norm(q[i1, 3:7]); qb = q[i2, 3:7] / np.linalg.norm(q[i2, 3:7])
    out[3:7] = q_slerp(qa, qb, t)
    xr = catmull(c["xres"][i0], c["xres"][i1], c["xres"][i2], c["xres"][i3], t)
    return out, float(xr)

# phase alignment offsets: align each clip's left-foot-forward event to the walk's event
REF_WALK = CYC["walk"]["ref"]
for n in ORDER:
    if n == "idle": CYC[n]["shift"] = 0; continue
    CYC[n]["shift"] = (CYC[n]["ref"] - REF_WALK) % NP

def ease(t):
    t = np.clip(t, 0.0, 1.0); return t * t * t * (t * (6 * t - 15) + 10)  # smootherstep

# ---------------- timeline / blend tree ----------------
def blend_weights(keys, t):
    """keys: list of (time, dict state->weight). smootherstep between keys."""
    if t <= keys[0][0]: return {s: keys[0][1].get(s, 0.0) for s in ORDER}
    for (t0, w0), (t1, w1) in zip(keys[:-1], keys[1:]):
        if t0 <= t <= t1:
            a = ease((t - t0) / max(t1 - t0, 1e-9))
            out = {}
            for s in ORDER:
                out[s] = (1 - a) * w0.get(s, 0.0) + a * w1.get(s, 0.0)
            return out
    return {s: keys[-1][1].get(s, 0.0) for s in ORDER}

def one(s): return {s: 1.0}

SEQUENCES = {
    # seamless loops: durations are integer multiples of the cycle
    "walk": dict(dur=None, cycles=8, keys=[(0.0, one("walk"))], loop=True),
    "sprint": dict(dur=None, cycles=12, keys=[(0.0, one("sprint"))], loop=True),
    "transition": dict(dur=18.0, loop=False, keys=[
        (0.0, one("idle")),
        (1.4, one("idle")),
        (3.0, one("walk")),
        (4.8, one("walk")),
        (6.0, one("power_walk")),
        (7.4, one("power_walk")),
        (8.6, one("jog")),
        (10.0, one("jog")),
        (11.3, one("sprint")),
        (13.8, one("sprint")),
        (15.0, one("jog")),          # controlled decel
        (15.9, one("power_walk")),
        (16.7, one("walk")),
        (17.4, one("walk")),
        (18.0, one("idle")),
    ]),
}

LABEL = {"idle": "IDLE", "walk": "WALK", "power_walk": "POWER WALK", "jog": "JOG", "sprint": "SPRINT"}

def synth_sequence(name):
    S = SEQUENCES[name]
    if S["loop"]:
        cyc = CYC[name]
        dur = S["cycles"] / cyc["f"]
    else:
        dur = S["dur"]
    n = int(round(dur * FPS))
    if S["loop"]:
        n = int(round(dur * FPS))  # frames [0, n) ; frame n == frame 0 exactly
    else:
        n = n + 1
    ts = np.arange(n) * DT
    Q = np.zeros((n, 45)); states = []; speeds = np.zeros(n); phases = np.zeros(n)
    phase = 0.0
    x = 0.0
    xres_prev = None
    W_hist = []
    for i, t in enumerate(ts):
        w = blend_weights(S["keys"], t)
        tot = sum(w.values()); w = {k: v / tot for k, v in w.items()}
        W_hist.append(w)
        loco = sum(w[s] for s in ORDER if s != "idle")
        f_loco = sum(w[s] * CYC[s]["f"] for s in ORDER if s != "idle") / max(loco, 1e-9)
        v = sum(w[s] * CYC[s]["v"] for s in ORDER)
        # pose blend (phase aligned)
        poses = []; xrs = []; wts = []
        for s in ORDER:
            if w[s] <= 1e-6: continue
            if s == "idle":
                poses.append(CYC[s]["q"][0].copy()); xrs.append(0.0)
            else:
                p, xr = sample_cycle(s, phase, CYC[s]["shift"])
                poses.append(p); xrs.append(xr)
            wts.append(w[s])
        wts = np.array(wts) / sum(wts)
        out = np.zeros(45)
        for p, ww in zip(poses, wts):
            out[1] += ww * p[1]; out[2] += ww * p[2]; out[7:] += ww * p[7:]
        # quaternion blend: iterative slerp
        qq = poses[0][3:7].copy(); acc = wts[0]
        for p, ww in zip(poses[1:], wts[1:]):
            qq = q_slerp(qq, p[3:7], ww / (acc + ww)); acc += ww
        out[3:7] = qq / np.linalg.norm(qq)
        xr = float(np.dot(wts, xrs))
        if i > 0:
            x += v * DT + (xr - xres_prev)
        xres_prev = xr
        out[0] = x
        Q[i] = out
        phases[i] = phase
        speeds[i] = v
        phase += f_loco * DT if loco > 0.02 else 0.0
    # idle breathing: subtle pelvis / shoulder motion while idle weight is high
    for i, t in enumerate(ts):
        wi = W_hist[i].get("idle", 0.0)
        if wi > 0:
            br = np.sin(2 * np.pi * t / 3.6)
            Q[i, 2] += wi * 0.0035 * br
            Q[i, 18] += wi * np.deg2rad(0.8) * br
            Q[i, 36] += wi * np.deg2rad(0.8) * br
    return dict(name=name, T=ts, Q=Q, W=W_hist, v=speeds, phase=phases, loop=S["loop"])

# ---------------- ground contact / foot locking ----------------
def foot_heights(Q):
    L = np.zeros(len(Q)); R = np.zeros(len(Q)); A = np.zeros(len(Q))
    for i, q in enumerate(Q):
        L[i], R[i], A[i] = fk_feet(q)
    return L, R, A

def smooth1d(x, sig):
    r = int(3 * sig)
    if r == 0: return x
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sig) ** 2); k /= k.sum()
    return np.convolve(np.pad(x, (r, r), mode="edge"), k, mode="valid")

def lock_feet(seq):
    Q = seq["Q"].copy()
    L, R, A = foot_heights(Q)
    mn = np.minimum(L, R)
    # reference stance level: robust low percentile of the lowest-foot curve over grounded frames
    stance = float(np.percentile(mn, 8))
    clear = mn - stance                        # clearance of lowest foot above its stance level
    FLIGHT = 0.022
    grounded = clear < FLIGHT
    # per-frame offset that puts the lowest foot at GROUND when grounded
    off_contact = GROUND - mn
    # flight frames: hold the offset from the neighbouring contacts (interp), preserving airtime
    off = off_contact.copy()
    idx = np.where(grounded)[0]
    if len(idx) == 0:
        off[:] = GROUND - stance
    else:
        for i in range(len(Q)):
            if grounded[i]: continue
            prev = idx[idx < i]; nxt = idx[idx > i]
            if len(prev) == 0 and len(nxt) == 0: off[i] = GROUND - stance
            elif len(prev) == 0: off[i] = off_contact[nxt[0]]
            elif len(nxt) == 0: off[i] = off_contact[prev[-1]]
            else:
                a, b = prev[-1], nxt[0]; wv = (i - a) / (b - a)
                off[i] = (1 - wv) * off_contact[a] + wv * off_contact[b]
    off_s = smooth1d(off, 1.2)
    # keep contact frames exact after smoothing (blend back where grounded), then re-smooth lightly
    off_s = np.where(grounded, 0.5 * off_s + 0.5 * off_contact, off_s)
    off_s = smooth1d(off_s, 0.8)
    Q[:, 2] += off_s
    # safety: never below ground for ANY geom
    L2, R2, A2 = foot_heights(Q)
    pen = A2 < 0.0
    Q[pen, 2] += -A2[pen] + GROUND
    L3, R3, A3 = foot_heights(Q)
    st = dict(raw_min_foot_z=round(float(mn.min()), 4), raw_frames_below_zero=int((A < 0).sum()),
              final_min_foot_z=round(float(np.minimum(L3, R3).min()), 4),
              final_max_lowest_foot_z=round(float(np.minimum(L3, R3).max()), 4),
              final_min_any_geom_z=round(float(A3.min()), 4),
              final_frames_below_zero=int((A3 < -1e-6).sum()),
              flight_frames=int((~grounded).sum()), stance_ref_raw=round(stance, 4))
    # grounded-walk contact check: lowest foot height stats on grounded frames
    gm = grounded
    st["grounded_lowest_foot_mean"] = round(float(np.minimum(L3, R3)[gm].mean()), 4)
    st["grounded_lowest_foot_max"] = round(float(np.minimum(L3, R3)[gm].max()), 4)
    return Q, st, (L3, R3, A3)

# ---------------- metrics ----------------
def corr(a, b):
    if np.std(a) < 1e-6 or np.std(b) < 1e-6: return 0.0
    return float(np.corrcoef(a, b)[0, 1])

def metrics(seq, Q, feet, mask=None):
    T = seq["T"]; dt = DT
    idx = np.arange(len(Q)) if mask is None else np.where(mask)[0]
    Qs = Q[idx]
    pel = []; lf = []; rf = []; lh = []; rh = []; hp = []
    for q in Qs:
        d.qpos[:] = q; mujoco.mj_forward(m, d)
        p = d.xpos[B_PEL].copy(); pel.append(p)
        lf.append(d.xpos[B_LF] - p); rf.append(d.xpos[B_RF] - p)
        lh.append(d.xpos[B_LH] - p); rh.append(d.xpos[B_RH] - p)
        hp.append(np.degrees(np.arcsin(np.clip(d.xmat[B_HEAD].reshape(3, 3)[2, 0], -1, 1))))
    pel = np.array(pel); lf = np.array(lf); rf = np.array(rf); lh = np.array(lh); rh = np.array(rh)
    J = Qs[:, 7:]
    dq = np.abs(np.diff(J, axis=0)) if len(J) > 1 else np.zeros(1)
    vel = np.gradient(J, dt, axis=0); acc = np.gradient(vel, dt, axis=0); jerk = np.gradient(acc, dt, axis=0)
    L, R, A = feet
    Ls, Rs = L[idx], R[idx]
    hipL = np.degrees(Qs[:, 9]); hipR = np.degrees(Qs[:, 27])
    return dict(
        n=int(len(Qs)),
        pelvis_z_bounce_cm=round(100 * float(np.ptp(Qs[:, 2])), 2),
        pelvis_z_bounce_robust_cm=round(100 * float(np.percentile(Qs[:, 2], 98) - np.percentile(Qs[:, 2], 2)), 2),
        max_frame_joint_delta_deg=round(float(np.degrees(dq.max())), 3),
        p99_frame_joint_delta_deg=round(float(np.degrees(np.percentile(dq, 99))), 3),
        max_joint_jerk_deg_s3=round(float(np.degrees(np.abs(jerk).max())), 1),
        rms_joint_jerk_deg_s3=round(float(np.degrees(np.sqrt(np.mean(jerk ** 2)))), 1),
        contralateral_Lhand_vs_Rfoot_x=round(corr(lh[:, 0], rf[:, 0]), 3),
        contralateral_Rhand_vs_Lfoot_x=round(corr(rh[:, 0], lf[:, 0]), 3),
        alternating_feet_rel_x_corr=round(corr(lf[:, 0], rf[:, 0]), 3),
        L_hand_swing_m=round(float(np.ptp(lh[:, 0])), 3), R_hand_swing_m=round(float(np.ptp(rh[:, 0])), 3),
        hip_pitch_L_range_deg=[round(float(hipL.min()), 1), round(float(hipL.max()), 1)],
        hip_pitch_R_range_deg=[round(float(hipR.min()), 1), round(float(hipR.max()), 1)],
        hip_extension_back_L_deg=round(float(-hipL.min()), 1), hip_extension_back_R_deg=round(float(-hipR.min()), 1),
        hip_flexion_fwd_L_deg=round(float(hipL.max()), 1), hip_flexion_fwd_R_deg=round(float(hipR.max()), 1),
        knee_L_range_deg=[round(float(np.degrees(Qs[:, 10].min())), 1), round(float(np.degrees(Qs[:, 10].max())), 1)],
        knee_R_range_deg=[round(float(np.degrees(Qs[:, 28].min())), 1), round(float(np.degrees(Qs[:, 28].max())), 1)],
        foot_z_L=[round(float(Ls.min()), 4), round(float(Ls.max()), 4)],
        foot_z_R=[round(float(Rs.min()), 4), round(float(Rs.max()), 4)],
        mean_speed_m_s=round(float(np.mean(seq["v"][idx])), 3),
    )

def state_label(w, t, seqname):
    s = max(ORDER, key=lambda k: w.get(k, 0))
    if seqname == "transition":
        loco_prev = None
    return LABEL[s]

# ---------------- rendering ----------------
VIEWS = {"side": dict(azimuth=90.0, elevation=-5.0, distance=4.3),
         "3q": dict(azimuth=128.0, elevation=-9.0, distance=4.7)}

def cam_setup(view):
    cam = mujoco.MjvCamera(); cam.type = mujoco.mjtCamera.mjCAMERA_FREE
    V = VIEWS[view]; cam.azimuth = V["azimuth"]; cam.elevation = V["elevation"]; cam.distance = V["distance"]
    return cam

def follow_lights(px, py):
    for li in range(m.nlight):
        m.light_pos[li, 0] = LIGHT0[li, 0] + px
        m.light_pos[li, 1] = LIGHT0[li, 1] + py

def project(scene, p):
    # project world point using camera from scene (approx via GL camera matrices)
    cams = scene.camera
    pos = np.array([(cams[0].pos + cams[1].pos) / 2.0])[0]
    fwd = np.array([(cams[0].forward + cams[1].forward) / 2.0])[0]
    up = np.array([(cams[0].up + cams[1].up) / 2.0])[0]
    right = np.cross(fwd, up)
    v = p - pos
    z = np.dot(v, fwd)
    if z <= 1e-6: return None
    # frustum
    fr = cams[0].frustum_near
    top = cams[0].frustum_top; bot = cams[0].frustum_bottom
    hh = (top - bot) / 2.0
    aspect = W / H
    yc = np.dot(v, up) / z * fr / hh
    xc = np.dot(v, right) / z * fr / (hh * aspect)
    return (W / 2) * (1 + xc), (H / 2) * (1 - yc) - (top + bot) / (top - bot) * 0

def draw_meter_markers(im, scene):
    dr = ImageDraw.Draw(im, "RGBA")
    f = F(15)
    # markers every 1 m along y = -1.1 (near side) projected to screen, only if on screen
    return im

def hud(im, seqname, view, i, seq, Q, feet):
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
    w = seq["W"][i]
    s = max(ORDER, key=lambda k: w.get(k, 0))
    lab = LABEL[s]
    if seqname == "transition":
        # DECEL label while slowing down after sprint
        t = seq["T"][i]
        if 13.8 < t < 17.4 and s != "walk" or (13.8 < t < 16.7 and s == "walk" and seq["v"][i] < 1.6):
            lab = "DECEL"
        if 16.7 <= t < 17.4: lab = "WALK"
    title = {"walk": "Unit-1 Locomotion: WALK LOOP",
             "sprint": "Unit-1 Locomotion: SPRINT LOOP",
             "transition": "Unit-1 Locomotion: FULL TRANSITION"}[seqname]
    title += "  |  " + ("SIDE VIEW" if view == "side" else "3/4 VIEW")
    sub = "LAFAN1 human mocap  |  phase-aligned blend tree  |  foot locking"
    ft = F(24); fs = F(16, False)
    badge_w = dr.textlength("KINEMATIC MOCAP SHOWCASE (NOT PHYSICS SIM)", font=F(20)) + 28
    title_limit = (W - 20 - badge_w) - 16 - 34 - 30   # title box right edge stays >= 30 px left of the badge
    while ft.size > 10 and dr.textlength(title, font=ft) > title_limit: ft = F(ft.size - 1)
    while fs.size > 9 and dr.textlength(sub, font=fs) > title_limit: fs = F(fs.size - 1, False)
    tw = max(dr.textlength(title, font=ft), dr.textlength(sub, font=fs))
    box_r = 16 + tw + 34
    dr.rounded_rectangle([(16, 14), (box_r, 80)], radius=8, fill=(6, 8, 14, 215))
    dr.rectangle([(16, 20), (22, 74)], fill=(215, 38, 30, 255))
    dr.text((34, 18), title, fill=(244, 247, 252, 255), font=ft)
    dr.text((34, 52), sub, fill=(236, 170, 150, 255), font=fs)
    # badge
    badge = "KINEMATIC MOCAP SHOWCASE (NOT PHYSICS SIM)"
    fb = F(20); bw = dr.textlength(badge, font=fb)
    x1 = W - 20; x0 = x1 - bw - 28
    dr.rounded_rectangle([(x0, 14), (x1, 50)], radius=8, fill=(255, 196, 40, 235))
    dr.text((x0 + 14, 20), badge, fill=(20, 16, 4, 255), font=fb)
    # state pill under badge, right aligned
    st = f"{lab}   {seq['v'][i]:4.2f} m/s"
    fst = F(24); sw = dr.textlength(st, font=fst)
    sx1 = W - 20; sx0 = sx1 - sw - 28
    dr.rounded_rectangle([(sx0, 58), (sx1, 96)], radius=8, fill=(6, 8, 14, 215))
    dr.text((sx0 + 14, 62), st, fill=(120, 230, 255, 255), font=fst)
    # bottom-left info
    L, R, A = feet
    lines = [f"t = {seq['T'][i]:5.2f} s    x = {Q[i,0]:5.2f} m    lowest foot z = {min(L[i], R[i]):+.3f} m",
             "Kinematic mocap playback - not a MuJoCo physics/torque simulation"]
    fl = F(18); fl2 = F(15, False)
    wmax = max(dr.textlength(lines[0], font=fl), dr.textlength(lines[1], font=fl2))
    top = H - 16 - 56
    dr.rounded_rectangle([(16, top), (16 + wmax + 32, H - 12)], radius=8, fill=(6, 8, 14, 215))
    dr.text((30, top + 5), lines[0], fill=(255, 224, 120, 255), font=fl)
    dr.text((30, top + 31), lines[1], fill=(190, 200, 215, 255), font=fl2)
    return Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB"), lab

def render_frames(ren, seq, Q, feet, view, want_labels=True):
    cam = cam_setup(view)
    px = smooth1d(Q[:, 0], 3.0); py = smooth1d(Q[:, 1], 3.0)
    frames = []; labels = []
    for i in range(len(Q)):
        d.qpos[:] = Q[i]; mujoco.mj_forward(m, d)
        follow_lights(px[i], py[i])
        cam.lookat[:] = [px[i] + 0.10, py[i], 0.98]
        ren.update_scene(d, camera=cam)
        im = Image.fromarray(ren.render())
        im, lab = hud(im, seq["name"], view, i, seq, Q, feet)
        frames.append(im); labels.append(lab)
    m.light_pos[:] = LIGHT0
    return frames, labels

def write_mp4(frames, path):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-threads", "2", "-f", "rawvideo", "-vcodec", "rawvideo",
           "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-threads", "2", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for im in frames: p.stdin.write(np.asarray(im, dtype=np.uint8).tobytes())
    p.stdin.close(); assert p.wait() == 0, path

def strip(frames, labels, seq, times, path, cols=5, tw=384, th=216):
    rows = int(np.ceil(len(times) / cols))
    sheet = Image.new("RGB", (cols * tw, rows * th), (12, 14, 20))
    for k, t in enumerate(times):
        i = int(np.clip(round(t * FPS), 0, len(frames) - 1))
        sheet.paste(frames[i].resize((tw, th), Image.LANCZOS), ((k % cols) * tw, (k // cols) * th))
    sheet.save(path)

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "qa"
    ren = mujoco.Renderer(m, height=H, width=W)
    report = {"protected_md5_before": {p: md5(p) for p in PROTECTED}, "clips": {}, "sequences": {}}
    for n in ORDER:
        report["clips"][n] = dict(source=CLIP_NAMES[n], slot=list(SEL[n]), speed_m_s=round(CYC[n]["v"], 3),
                                  cycle_freq_hz=round(CYC[n]["f"], 3), cycle_len_m=round(CYC[n]["dx"], 3),
                                  align_shift=int(CYC[n]["shift"]), ref_phase_idx=int(CYC[n].get("ref", 0)))
    seqs = {}
    for name in ["walk", "sprint", "transition"]:
        seq = synth_sequence(name)
        Q, st, feet = lock_feet(seq)
        seq["Ql"] = Q; seq["feet"] = feet
        seqs[name] = seq
        info = dict(duration_s=round(float(seq["T"][-1] + (DT if seq["loop"] else 0)), 3), frames=len(Q),
                    distance_m=round(float(Q[-1, 0] - Q[0, 0]), 2), floor=st)
        if name == "transition":
            tt = seq["T"]
            info["metrics_all"] = metrics(seq, Q, feet)
            for lab, (a, b) in {"idle": (0.1, 1.3), "walk": (3.2, 4.7), "power_walk": (6.2, 7.3), "jog": (8.8, 9.9),
                                "sprint": (11.6, 13.7), "decel": (14.0, 16.6), "walk_end": (16.8, 17.3)}.items():
                msk = (tt >= a) & (tt <= b)
                if msk.sum() > 3: info["metrics_" + lab] = metrics(seq, Q, feet, msk)
            # transition continuity
            dq = np.abs(np.diff(Q[:, 7:], axis=0))
            info["max_frame_joint_delta_deg_overall"] = round(float(np.degrees(dq.max())), 3)
            vx = np.diff(Q[:, 0]) / DT
            info["root_dx_frame_max_m"] = round(float(np.abs(np.diff(Q[:, 0])).max()), 4)
            info["root_speed_jump_max_m_s"] = round(float(np.abs(np.diff(vx)).max()), 4)
        else:
            info["metrics"] = metrics(seq, Q, feet)
            # loop seam: compare last frame -> first frame
            seam = float(np.degrees(np.abs(Q[0, 7:] - Q[-1, 7:]).max()))
            step = float(np.degrees(np.abs(np.diff(Q[:, 7:], axis=0)).max()))
            info["loop_seam_joint_delta_deg"] = round(seam, 3)
            info["max_frame_joint_delta_deg"] = round(step, 3)
        report["sequences"][name] = info
        print(name, json.dumps(info)[:1500], flush=True)

    if mode in ("qa", "all"):
        for name in ["walk", "sprint", "transition"]:
            seq = seqs[name]
            fr, lab = render_frames(ren, seq, seq["Ql"], seq["feet"], "side")
            if name == "walk":
                ts = list(np.arange(0.3, 0.3 + 1.0 / CYC["walk"]["f"] + 1e-6, (1.0 / CYC["walk"]["f"]) / 15))[:15]
                strip(fr, lab, seq, ts, os.path.join(QA, "walk_strip.png"))
                # consecutive-frame strip at 10 fps over 1.5 s
                strip(fr, lab, seq, list(np.arange(1.0, 2.5, 0.1)), os.path.join(QA, "walk_consecutive_10fps.png"))
            elif name == "sprint":
                ts = list(np.arange(0.2, 0.2 + 1.0 / CYC["sprint"]["f"] + 1e-6, (1.0 / CYC["sprint"]["f"]) / 15))[:15]
                strip(fr, lab, seq, ts, os.path.join(QA, "sprint_strip.png"))
                strip(fr, lab, seq, list(np.arange(1.0, 2.0, 1 / 30)), os.path.join(QA, "sprint_consecutive_30fps.png"), cols=6)
            else:
                strip(fr, lab, seq, list(np.arange(0.0, 18.01, 0.6)), os.path.join(QA, "transition_strip.png"), cols=6)
                strip(fr, lab, seq, list(np.arange(1.2, 3.4, 0.1)), os.path.join(QA, "transition_idle_to_walk_10fps.png"), cols=6)
                strip(fr, lab, seq, list(np.arange(13.6, 18.01, 0.1)), os.path.join(QA, "transition_decel_10fps.png"), cols=6)
            fr3, _ = render_frames(ren, seq, seq["Ql"], seq["feet"], "3q")
            strip(fr3, lab, seq, list(np.linspace(0, seq["T"][-1], 10)), os.path.join(QA, f"{name}_3q_strip.png"), cols=5)
            if mode == "all":
                for view, frames in (("side", fr), ("3q", fr3)):
                    out = os.path.join(REND, f"unit1_game_char_{'full_transition' if name == 'transition' else name}_{view}.mp4")
                    write_mp4(frames, out)
                    print("wrote", out, flush=True)
            del fr, fr3
    report["protected_md5_after"] = {p: md5(p) for p in PROTECTED}
    report["protected_ok"] = all(report["protected_md5_after"][p] == v for p, v in PROTECTED.items())
    json.dump(report, open(os.path.join(QA, "qa_report.json"), "w"), indent=2)
    print("protected_ok", report["protected_ok"])

if __name__ == "__main__":
    main()
