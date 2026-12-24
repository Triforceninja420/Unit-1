#!/usr/bin/env python3
"""Generate reference qpos for the PD-tracked boxing choreography (kinematic reference only)."""
import numpy as np, mujoco, json
from common import *
from posegen import Poser
from choreo import Track, mj_smooth

FPS = 50
DUR = 22.0
N = int(DUR * FPS) + 1
TS = np.arange(N) / FPS

m = mujoco.MjModel.from_xml_path(SCENE)
d = mujoco.MjData(m)
RR = Robot(m, "red_"); BB = Robot(m, "blue_")

# ---------- stance definitions (world coordinates) ----------
def stance(corner):
    if corner == "red":
        px, py = -0.43, 0.03
        feet = {"L": np.array([-0.25, 0.15]), "R": np.array([-0.58, -0.11])}
        guard = {"L": np.array([-0.10, 0.12, 1.47]), "R": np.array([-0.17, -0.07, 1.45])}
    else:
        px, py = 0.43, -0.03
        feet = {"L": np.array([0.25, -0.15]), "R": np.array([0.58, 0.11])}
        guard = {"L": np.array([0.10, -0.12, 1.47]), "R": np.array([0.17, 0.07, 1.45])}
    return dict(px=px, py=py, pz=0.90, yaw=0.0, pitch=0.10, feet=feet, guard=guard)

S = {"red": stance("red"), "blue": stance("blue")}

def mirror_x(v):
    v = np.array(v, float); v[0] = -v[0]; return v

# Each robot: tracks for pelvis (px,py,pz,yaw,pitch), feet L/R (x,y,lift), gloves L/R (x,y,z), head (neck_tilt, head_yaw)
class Fighter:
    def __init__(self, corner):
        self.c = corner
        s = S[corner]
        self.pel = Track(5); self.pel.add(0, [s["px"], s["py"], s["pz"], 0, s["pitch"]])
        self.feet = {k: Track(3) for k in "LR"}
        for k in "LR":
            self.feet[k].add(0, [s["feet"][k][0], s["feet"][k][1], 0])
        self.gl = {k: Track(3) for k in "LR"}
        for k in "LR":
            self.gl[k].add(0, s["guard"][k])
        self.head = Track(2); self.head.add(0, [0.05, 0])
        self.events = []  # punch events (t_start, t_land, t_end, side, kind, target)
    def guard(self, side):
        return S[self.c]["guard"][side].copy()

RED = Fighter("red"); BLUE = Fighter("blue")

def bounce(F, t0, t1, amp=0.018, period=0.55):
    # add small vertical bounce samples
    t = t0
    k = 0
    while t < t1:
        p = F.pel(t)
        p[2] = S[F.c]["pz"] - amp * (0.5 - 0.5 * np.cos(2 * np.pi * (t - t0) / period)) * 2 * 0.5 - 0.0
        # simpler: sinusoidal dip
        p[2] = S[F.c]["pz"] - amp * (1 - np.cos(2 * np.pi * (t - t0) / period)) / 2
        F.pel.add(t, p)
        t += period / 4
        k += 1

# Punch primitives -----------------------------------------------------------
# A punch: coil (glove pulls back slightly, pelvis yaw winds), extend, recover.
def punch(A, D, t0, side, kind, target, dur_ext=0.22, dur_coil=0.20, dur_rec=0.30, yaw_coil=0.0, yaw_ext=0.0, lean=0.0, label=""):
    """A throws, side L/R. target: world glove target at extension."""
    g0 = A.gl[side](t0)
    # coil
    coil = g0.copy()
    back = -1 if A.c == "red" else 1
    coil[0] += back * 0.06
    coil[2] -= 0.03
    A.gl[side].add(t0 + dur_coil * 0.6, coil)
    p = A.pel(t0 + dur_coil * 0.6); p[3] = yaw_coil
    A.pel.add(t0 + dur_coil * 0.6, p)
    # extension
    tl = t0 + dur_coil + dur_ext
    A.gl[side].add(tl, target)
    p = A.pel(tl); p[3] = yaw_ext; p[4] = S[A.c]["pitch"] + lean
    # weight shift forward slightly
    fwd = 1 if A.c == "red" else -1
    p[0] = S[A.c]["px"] + fwd * 0.03
    A.pel.add(tl, p)
    # recover
    tr = tl + dur_rec
    A.gl[side].add(tr, A.guard(side))
    p = A.pel(tr); p[3] = 0; p[4] = S[A.c]["pitch"]; p[0] = S[A.c]["px"]
    A.pel.add(tr, p)
    A.events.append(dict(t0=t0, t_land=tl, t_end=tr, side=side, kind=kind, target=list(map(float, target)), label=label, who=A.c))
    return tl, tr

def move_glove(F, side, t, pos):
    F.gl[side].add(t, pos)

# ================= CHOREOGRAPHY =================
# settle
for F in (RED, BLUE):
    bounce(F, 0.2, 2.2)

# 1) Red jab to Blue guard  (lead left)
# Blue guard glove position approx
tl, tr = punch(RED, BLUE, 2.4, "L", "jab", [0.20, -0.10, 1.47], label="red_jab_guard")
# blue guard absorbs: glove stays
bounce(RED, tr + 0.1, 3.6); bounce(BLUE, 3.0, 3.6)

# 2) Red cross to Blue head/guard
tl, tr = punch(RED, BLUE, 3.8, "R", "cross", [0.27, 0.02, 1.55], yaw_coil=-0.18, yaw_ext=0.28, lean=0.05, label="red_cross_head")
# blue slips right after? slip during cross: move blue head by pelvis lateral
p = BLUE.pel(4.05); 
BLUE.pel.add(4.15, [p[0], p[1] - 0.06, p[2] - 0.02, 0.0, p[4] + 0.05])
BLUE.pel.add(4.55, [S["blue"]["px"], S["blue"]["py"], S["blue"]["pz"], 0, S["blue"]["pitch"]])

# 3) Blue left hook to Red head
tl, tr = punch(BLUE, RED, 4.9, "L", "hook", [-0.26, 0.06, 1.56], dur_ext=0.26, yaw_coil=0.25, yaw_ext=-0.30, lean=0.03, label="blue_hook_head")
# hook path: arc outward then in. insert mid key
BLUE.gl["L"].add(4.9 + 0.20 + 0.13, [0.02, -0.34, 1.52])

# 4) Blue body shot (right) to Red torso
tl, tr = punch(BLUE, RED, 6.3, "R", "body", [-0.24, 0.02, 1.12], dur_ext=0.24, yaw_coil=0.15, yaw_ext=-0.25, lean=0.10, label="blue_body_torso")
# red dips guard? 

# 5) footwork reset / circle 7.6-9.4
for F in (RED, BLUE):
    bounce(F, 7.6, 9.2)

# 6) rapid exchange 9.4 - 12.6
tl, tr = punch(RED, BLUE, 9.4, "L", "jab", [0.22, -0.08, 1.48], dur_ext=0.16, dur_coil=0.14, dur_rec=0.20, label="red_jab2")
tl, tr = punch(RED, BLUE, 10.0, "R", "cross", [0.27, 0.00, 1.54], dur_ext=0.18, dur_coil=0.14, dur_rec=0.22, yaw_coil=-0.15, yaw_ext=0.25, lean=0.04, label="red_cross2")
tl, tr = punch(BLUE, RED, 10.6, "L", "jab", [-0.22, 0.08, 1.48], dur_ext=0.16, dur_coil=0.14, dur_rec=0.20, label="blue_jab")
tl, tr = punch(BLUE, RED, 11.2, "R", "cross", [-0.27, 0.00, 1.54], dur_ext=0.18, dur_coil=0.14, dur_rec=0.22, yaw_coil=0.15, yaw_ext=-0.25, lean=0.04, label="blue_cross")
tl, tr = punch(RED, BLUE, 11.8, "L", "hook", [0.25, -0.04, 1.55], dur_ext=0.22, dur_coil=0.16, dur_rec=0.24, yaw_coil=-0.2, yaw_ext=0.25, label="red_hook")
# hook arc removed: wide outward key flipped the left-arm IK and dropped the guard

for F in (RED, BLUE):
    bounce(F, 12.8, 14.6)

# red shifts weight/pelvis forward before the finish without stepping
for tt, dx in ((14.2, 0.0), (14.8, 0.05), (15.3, 0.09)):
    p = RED.pel(tt); p[0] = S["red"]["px"] + dx; RED.pel.add(tt, p)

# 7) decisive Red right cross 15.0
tl, tr = punch(RED, BLUE, 15.0, "R", "cross", [0.62, -0.08, 1.60], dur_coil=0.38, dur_ext=0.26, dur_rec=0.50, yaw_coil=-0.30, yaw_ext=0.38, lean=0.28, label="red_finish_cross")
# red loads rear foot: slight crouch during coil
p = RED.pel(15.2); p[2] = S["red"]["pz"] - 0.035; RED.pel.add(15.2, p)

# Blue reaction: head snap, stagger back, buckle, fall backward
# starts at impact ~15.62
BLUE.events.append(dict(t0=16.10, kind="knockdown", who="blue", label="blue_knockdown"))
# stagger
BLUE.pel.add(16.25, [0.50, -0.03, 0.84, 0.0, -0.05])
BLUE.pel.add(16.80, [0.62, -0.02, 0.80, 0.05, -0.22])
BLUE.pel.add(17.50, [0.78, 0.00, 0.66, 0.05, -0.45])
BLUE.pel.add(18.30, [0.95, 0.02, 0.42, 0.05, -0.95])
BLUE.pel.add(19.30, [1.10, 0.03, 0.22, 0.05, -1.35])
BLUE.pel.add(20.50, [1.15, 0.03, 0.18, 0.05, -1.50])
BLUE.pel.add(22.0, [1.15, 0.03, 0.18, 0.05, -1.50])
# blue arms drop
for side, pos in (("L", [0.95, -0.30, 0.45]), ("R", [0.95, 0.30, 0.45])):
    BLUE.gl[side].add(16.90, BLUE.guard(side) + np.array([0.15, 0, -0.15]))
    BLUE.gl[side].add(18.70, pos)
    BLUE.gl[side].add(22.0, [1.05, pos[1], 0.30])
# blue feet step back
BLUE.feet["R"].add(16.70, [0.61, 0.11, 0])
BLUE.feet["R"].add(17.05, [0.80, 0.12, 0.06])
BLUE.feet["R"].add(17.40, [0.95, 0.12, 0])
BLUE.feet["L"].add(17.40, [0.25, -0.15, 0])
BLUE.feet["L"].add(17.80, [0.55, -0.16, 0.05])
BLUE.feet["L"].add(18.20, [0.80, -0.16, 0])

# red holds guard after finish, slight bounce
RED.pel.add(16.4, [S["red"]["px"], S["red"]["py"], S["red"]["pz"], 0, S["red"]["pitch"]])
bounce(RED, 17.0, 21.5)

# ================= sample & IK =================
def sample(F, t):
    pel = F.pel(t)
    feet = {k: F.feet[k](t) for k in "LR"}
    gl = {k: F.gl[k](t) for k in "LR"}
    hd = F.head(t)
    return pel, feet, gl, hd

posers = {"red": Poser(m, d, RR, 0.0), "blue": Poser(m, d, BB, np.pi)}
robots = {"red": RR, "blue": BB}
Q = np.zeros((N, m.nq))
for i, t in enumerate(TS):
    d.qpos[:] = m.qpos0
    for c in ("red", "blue"):
        F = RED if c == "red" else BLUE
        pel, feet, gl, hd = sample(F, t)
        fw = {k: feet[k][:2] for k in "LR"}
        posers[c].set([pel[0], pel[1]], pel[2], pel[3], pel[4], fw, gl)
        R = robots[c]
        # foot lift: raise ankle by increasing? skip if lift small; apply by shifting ankle pitch? ignore small lifts for now
        d.qpos[R.qadr[idx("neck_tilt")]] = hd[0]
        d.qpos[R.qadr[idx("head_yaw")]] = hd[1]
    Q[i] = d.qpos
np.savez_compressed("/workspace/unit1_boxing_match/choreo_ref.npz", qpos=Q, t=TS, fps=FPS,
                    red_events=json.dumps(RED.events), blue_events=json.dumps(BLUE.events))
print("saved", Q.shape)
