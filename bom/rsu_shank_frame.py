#!/usr/bin/env python3
"""Shank frame reserved for the parallel RSU ankle (HARD requirement, Craig 2026-12-11 3:04 PM PT).

The frame is sized so two DAMIAO DM-J6248P-2EC (Ø76 x 62.5 mm, axis along y) bolt in with no frame redesign, while the drawn
serial STS3250 ankle stays the interim placeholder actuator on an adapter. Craig's earlier pick 2 stands: the knee-to-ankle
distance is not lengthened. This script tries every motor-centre position in the sagittal plane, per size, and keeps the ones
that clear:
  K1  the AK45-10 knee yoke (rout circle + the strip of half-width bd/2 down to yjoin, sim/joint_stops.py yoke_pts), 2 mm;
  K2  the thigh (sim/joint_stops.py thigh_parts) through knee flexion 0..135 deg (Craig-approved range), one skin thickness
      bare (both skins compressed to half, the repo's skin-on rule);
  K3  the foot block over the +-25 x +-25 deg workspace and the ground (foot flat; relative pitch -15..+25 deg, roll +-25 deg)
      with the skin on and 5 mm air (Jade's call);
  K4  the U-joint cross and shank clevis (circle of 15 s mm around U, ESTIMATE), 2 mm;
  K5  the other motor (2 mm).
Each motor drives its own chain: crank in the vertical x-z plane, pin at |y| = the crank plane outside the motor, rod down to a
lug on the foot ahead of U (both lugs ahead of U, else pitch and roll are not separable). The crank ratio rc / a is raised
until the speed corner of bom/parallel_ankle_rsu.py is met at every pose; torque, transmission angle and crank swing are then
checked on the +-25 x +-25 deg grid with the exact IK. ESTIMATE throughout; geometry only, no stress check.

Run: python3 bom/rsu_shank_frame.py [--md] [--scad]   (--scad prints cad/rsu_shank_frame_data.scad)
"""
import functools
import math
import os
import runpy
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
P = runpy.run_path(os.path.join(HERE, "parallel_ankle_rsu.py"), run_name="parallel_ankle_rsu_for_frame")
JS, W, ACT, ORDER = P["JS"], P["W"], P["ACT"], P["ORDER"]
M = ACT["J6248P"]
GRID = P["GRID"]

# ---- envelope reservation (Jade's calls for Craig's review; mm) -------------------------------------------------------------
CRADLE = 3.0                         # printed cradle wall round the motor (as bom/parallel_ankle_rsu.py rsu_lumps)
R_ENV = M["od"] / 2 + CRADLE         # 41.0: reserved radius in the sagittal plane
W_ENV = M["h"] / 2 + CRADLE          # 34.25: reserved half-length along the motor axis (y)
CRANK_GAP, CRANK_T = 1.0, P["CRANK_T"]
Y_PIN = W_ENV + CRANK_GAP + CRANK_T / 2   # 38.25: crank plane, outside the cradle
CLR = 2.0                            # internal clearance (yoke, U cross, other motor)
AIR = 5.0                            # air under the skin-on motor at the worst ground pose
R_U = 15.0                           # x s: U cross + shank clevis keep-out round U (ESTIMATE)
KNEE_MAX = 135                       # deg, Craig-approved knee range 0..135
GROUND_PITCH = (-15, 25)             # relative pitch range with the foot flat on the ground (stance), Jade's call
XR = 260.0                           # search half-width ahead of / behind U, mm
STEP = 2.0                           # search grid, mm (results good to +-2 mm)
A_MIN = 6.0                          # smallest lug lever (rod-end boss), mm (ESTIMATE)
X_REAR, X_FRONT = 24.0, 30.0         # a motor centre this far behind / ahead of U still drives a lug >= A_MIN at rc/a up to 5
C_LUG = 0.0                          # lug height below U: level with U (Jade's call; at the study's 9.5 mm a short lever loses
                                     # c sin 25 deg of its arm in plantarflexion)


def frame(n):
    g = P["geo"](n)
    j = JS["layout"](n)
    kn = j["knee"]
    s = g["s"]
    zk = g["knee"] - g["h_u"]                    # knee axis above U
    tp = JS["thigh_parts"](j)
    thigh = (np.vstack(list(tp.values())) + (0.0, j["L"]))[::4]   # ~1 mm point spacing      # knee at origin, thigh along +z at 0 deg
    K = P["K"]["params"](n)
    return dict(g=g, j=j, s=s, zk=zk, rout=kn["rout"], h=kn["bd"] / 2, yjoin=kn["yjoin"], width=kn["width"], thigh=thigh,
                skin=j["skin"], h_u=g["h_u"], heel=0.2 * g["foot_l"], fl=g["foot_l"], fw=P["A"]["layout"](n)["foot_w_new"],
                z_deck=K["z_deck"], r_u=R_U * s)


def _rect_sd(px, pz, x0, x1, z0, z1):
    cx, cz, hx, hz = (x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) / 2, (z1 - z0) / 2
    dx, dz = np.abs(px - cx) - hx, np.abs(pz - cz) - hz
    return np.hypot(np.maximum(dx, 0), np.maximum(dz, 0)) + np.minimum(np.maximum(dx, dz), 0)


def _rot(th, ph):
    return np.array(P["_rot"](th, ph))


@functools.lru_cache(maxsize=None)
def single_ok(n, dL=0, xr=170.0):
    """Grid of motor centres (x, z above U, mm; STEP grid) and, per centre, whether K1, K3, K4 hold and the largest knee
    flexion (deg) the thigh allows (K2). dL lengthens the knee-to-ankle distance (knee moved up, foot unchanged)."""
    F = dict(frame(n))
    F["zk"] += dL
    xs = np.arange(-xr, xr + 1e-9, STEP)
    zs = np.arange(-10.0, F["zk"] + 20.0 + 1e-9, STEP)
    X, Z = np.meshgrid(xs, zs)
    X, Z = X.ravel(), Z.ravel()
    ok = np.ones(X.shape, bool)
    # K1 knee yoke
    ok &= np.hypot(X, Z - F["zk"]) >= F["rout"] + CLR + R_ENV
    ok &= _rect_sd(X, Z, -F["h"], F["h"], F["zk"] - F["yjoin"], F["zk"]) >= CLR + R_ENV
    # K4 U cross
    ok &= np.hypot(X, Z) >= F["r_u"] + CLR + R_ENV
    # K3 foot block and ground (analytic extremes of the skin-on cylinder in the foot frame)
    r, w = R_ENV + F["skin"], W_ENV + F["skin"]
    for th_d in range(-25, 26, 5):
        for ph_d in range(-25, 26, 5):
            Rm = _rot(math.radians(th_d), math.radians(ph_d)).T      # shank -> foot
            zr, xr = Rm[2], Rm[0]
            zc = zr[0] * X + zr[2] * Z
            xc = xr[0] * X + xr[2] * Z
            zlow = zc - r * math.hypot(zr[0], zr[2]) - w * abs(zr[1])
            xlo = xc - r * math.hypot(xr[0], xr[2]) - w * abs(xr[1])
            xhi = xc + r * math.hypot(xr[0], xr[2]) + w * abs(xr[1])
            over_foot = (xhi > -F["heel"]) & (xlo < F["fl"] - F["heel"])
            ok &= ~over_foot | (zlow >= F["z_deck"] - F["h_u"] + CLR)
            if GROUND_PITCH[0] <= th_d <= GROUND_PITCH[1]:
                ok &= zlow >= -F["h_u"] + AIR
    # K2 thigh: largest flexion with clearance >= one skin (both skins at half)
    need = R_ENV + F["skin"]
    kmax = np.full(X.shape, float(KNEE_MAX))
    alive = ok.copy()
    for k in range(0, KNEE_MAX + 1):
        t = math.radians(k)
        c, s_ = math.cos(t), math.sin(t)
        tx = F["thigh"][:, 0] * c - F["thigh"][:, 1] * s_
        tz = F["thigh"][:, 0] * s_ + F["thigh"][:, 1] * c + F["zk"]
        idx = np.where(alive)[0]
        if not len(idx):
            break
        dmin = np.full(len(idx), 1e9)
        for i0 in range(0, len(idx), 2000):
            ii = idx[i0:i0 + 2000]
            dmin[i0:i0 + 2000] = np.hypot(X[ii, None] - tx[None, :], Z[ii, None] - tz[None, :]).min(axis=1)
        hit = idx[dmin < need]
        kmax[hit] = k - 1
        alive[hit] = False
    return dict(X=X, Z=Z, ok=ok, kmax=kmax, F=F)


# ---- generalised two-chain RSU (per-chain geometry) -------------------------------------------------------------------------
def chains(n, m1, m2, k):
    """Two chains from motor centres m = (x, z above U) and the crank ratio k = rc / a. Chain 1 on +y, chain 2 on -y. The pin
    sits straight above its lug at neutral (rod vertical in the x-z view, inclined in y from the crank plane to the lug)."""
    g = P["geo"](n)
    out = []
    for (xm, zm), sg in ((m1, 1), (m2, -1)):
        if xm < 0:
            if k <= 1:
                return None
            d, a = 1.0, -xm / (k - 1)       # crank points forward to the pin
        else:
            d, a = -1.0, xm / (1 + k)       # crank points back to the pin
        if a < A_MIN or a > 0.8 * g["foot_l"] - 5:
            return None
        rc = abs(xm - a)
        lug = (a, sg * g["b"], -C_LUG)
        pin = (xm + d * rc, sg * Y_PIN, zm)
        out.append(dict(a=a, yl=sg * g["b"], c=C_LUG, xc=xm, zc=zm, yp=sg * Y_PIN, rc=rc, d=d, L=math.dist(lug, pin)))
    return out


def crank_angles(C, th, ph):
    R = P["_rot"](th, ph)
    out = []
    for ch in C:
        Ap = P["_mv"](R, (ch["a"], ch["yl"], -ch["c"]))
        dx, dy, dz = ch["d"] * (Ap[0] - ch["xc"]), Ap[1] - ch["yp"], Ap[2] - ch["zc"]
        Kq = (ch["rc"] ** 2 + dx * dx + dy * dy + dz * dz - ch["L"] ** 2) / (2 * ch["rc"])
        rho = math.hypot(dx, dz)
        if abs(Kq) > rho:
            return None
        psi, dd = math.atan2(dz, dx), math.acos(Kq / rho)
        cands = [((x + math.pi) % (2 * math.pi)) - math.pi for x in (psi + dd, psi - dd)]
        out.append(min(cands, key=abs))
    return out


def transmission(C, th, ph, al):
    R = P["_rot"](th, ph)
    mus = []
    for ch, a_ in zip(C, al):
        Ap = P["_mv"](R, (ch["a"], ch["yl"], -ch["c"]))
        cr = (ch["d"] * ch["rc"] * math.cos(a_), 0.0, ch["rc"] * math.sin(a_))
        B = (ch["xc"] + cr[0], ch["yp"], ch["zc"] + cr[2])
        rod = tuple(Ap[i] - B[i] for i in range(3))
        cm = sum(cr[i] * rod[i] for i in range(3)) / (ch["rc"] * math.sqrt(sum(x * x for x in rod)))
        mus.append(math.degrees(math.acos(max(-1.0, min(1.0, cm)))))
    return mus


def jacobian(C, th, ph):
    e = 1e-6
    cols = []
    for dt, dp in ((e, 0.0), (0.0, e)):
        a1, a0 = crank_angles(C, th + dt, ph + dp), crank_angles(C, th - dt, ph - dp)
        if a1 is None or a0 is None:
            return None
        cols.append([(a1[i] - a0[i]) / (2 * e) for i in range(2)])
    return ((cols[0][0], cols[1][0]), (cols[0][1], cols[1][1]))


def sweep(C, tp, tr, mot=None):
    """+-25 x +-25 deg grid: reach, transmission angle, crank swing, singularity margin, worst pitch speed (rad/s at 22.2 V)
    and the largest motor torque with pitch tp and roll tr together (N m, all four sign pairs)."""
    mot = mot or M
    res = dict(poses=0, reached=0, mu=(180.0, 0.0), swing=0.0, vp=1e9, use=0.0, det=1e9, kp=1e9, kr=1e9)
    _, d0 = P["_inv2"](jacobian(C, 0.0, 0.0))
    for th_d in GRID:
        for ph_d in GRID:
            res["poses"] += 1
            th, ph = math.radians(th_d), math.radians(ph_d)
            al = crank_angles(C, th, ph)
            if al is None:
                continue
            mu = transmission(C, th, ph, al)
            sw = max(abs(math.degrees(x)) for x in al)
            J = jacobian(C, th, ph)
            if J is None or min(mu) < P["MU_MIN"] or max(mu) > P["MU_MAX"] or sw > P["ALPHA_MAX"]:
                continue
            Ji, d = P["_inv2"](J)
            res["kp"] = min(res["kp"], mot["peak"] / max(abs(Ji[0][0]), abs(Ji[0][1])))   # pitch torque, both motors at peak
            res["kr"] = min(res["kr"], mot["peak"] / max(abs(Ji[1][0]), abs(Ji[1][1])))
            res["reached"] += 1
            res["mu"] = (min(res["mu"][0], min(mu)), max(res["mu"][1], max(mu)))
            res["swing"] = max(res["swing"], sw)
            res["det"] = min(res["det"], abs(d / d0))
            res["vp"] = min(res["vp"], mot["w0"] / max(abs(J[0][0]), abs(J[1][0])))
            for sp in (1, -1):
                for sr in (1, -1):
                    res["use"] = max(res["use"], max(abs(t) for t in P["motor_torques"](J, sp * tp, sr * tr)))
    return res


def size_ratio(n, m1, m2, req, mot=None, speed_x=1.0):
    """Smallest crank ratio rc / a (0.05 steps from 0.5) that reaches the whole grid and meets speed_x x the speed corner."""
    k = 0.5
    while k < 8.0:
        C = chains(n, m1, m2, k)
        if C:
            sw = sweep(C, req["pitch"], req["roll"], mot)
            if sw["reached"] == sw["poses"] and sw["vp"] >= speed_x * req["w_need"]:
                return k, C, sw
        k = round(k + 0.05, 2)
    return None, None, None


# ---- layouts ---------------------------------------------------------------------------------------------------------------
def _pts(S, mask):
    i = np.where(mask)[0]
    return S["X"][i], S["Z"][i], S["kmax"][i]


@functools.lru_cache(maxsize=None)
def today(n):
    """Inside today's knee-to-ankle length, for this instance's motor (axis along y): the on-axis band (bom/parallel_ankle_rsu.py
    placement), the calf position nearest the shank and the knee flexion it leaves, and the front-stack pairs (both motors
    ahead of the shin, inside the full 0-135 deg knee range, clear of each other), shallowest first."""
    S = single_ok(n, 0, XR)
    F = S["F"]
    toe = F["fl"] - F["heel"]
    out = dict(band=P["placement"](n, "J6248P")["band"], bay_h=2 * R_ENV, toe=toe, zk=F["zk"], width=F["width"])
    out["short"] = 2 * R_ENV - out["band"]
    x, z, km = _pts(S, S["ok"] & (S["X"] < 0))
    j = int(np.argmax(x + 1e-3 * km)) if len(x) else None
    out["calf"] = None if j is None else dict(x=float(x[j]), z=float(z[j]), kmax=float(km[j]), behind=float(R_ENV - x[j]))
    x, z, km = _pts(S, S["ok"] & (S["X"] >= 0) & (S["kmax"] >= KNEE_MAX))
    pairs = []
    for i in range(len(x)):
        sep = np.hypot(x - x[i], z - z[i]) >= 2 * R_ENV + CLR
        sep &= (x > x[i]) | ((x == x[i]) & (z > z[i]))
        if sep.any():
            far = np.maximum(x[sep], x[i])
            for j in np.argsort(far)[:3]:
                pairs.append((float(far[j] + R_ENV), (float(x[i]), float(z[i])), (float(x[sep][j]), float(z[sep][j]))))
    pairs.sort()
    out["front_pairs"] = pairs[:40]
    return out


@functools.lru_cache(maxsize=None)
def front_stack(n):
    """The shallowest front-stack pair whose linkage reaches the grid, meets the speed corner and stays under the peak torque
    with pitch and roll together."""
    t = today(n)
    req = P["option"](n, "J6248P")["req"] if M["name"] == ACT["J6248P"]["name"] else small_motor(n, M["name"])["req"]
    F = frame(n)
    tried = set()
    for front, m1, m2 in t["front_pairs"]:
        key = (m1, m2)
        if key in tried:
            continue
        tried.add(key)
        hi, lo = (m1, m2) if m1[1] >= m2[1] else (m2, m1)
        k, C, sw = size_ratio(n, hi, lo, req, M)
        if k is not None and sw["use"] <= M["peak"]:
            return dict(hi=hi, lo=lo, k=k, C=C, sw=sw, req=req, front=front, over_toe=front + F["skin"] - t["toe"],
                        over_knee=hi[1] + R_ENV - F["zk"], width=2 * Y_PIN + CRANK_T, width_over=2 * Y_PIN + CRANK_T - F["width"],
                        rod_deg=[math.degrees(math.atan2(abs(c["yp"] - c["yl"]), c["L"])) for c in C])
        if len(tried) >= 12:
            break
    return None


# ---- the smaller DAMIAO for S and HD-S (Craig 3:37 PM / 3:55 PM PT) -----------------------------------------------------------
SMALL = ("DM-J4310-2EC V1.1", "DM-J4340-2EC", "DM-J4340P-2EC", "DM-J6006-2EC", "DM-J8006-2EC V1.1", "DM-J8009-2EC")
USE_MAX = 0.90                      # "with margin": motor torque <= 90 % of peak on top of the requirement's 1.2 (Jade's call)
SPEED_X = 1.0                       # the speed need already carries the repo's 1.25 headroom


def cat_motor(name):
    """A motor from the DAMIAO 2025 selection-manual table (bom/parallel_ankle_rsu.py CATALOGUE: rated / peak N m, no-load rpm
    at 24 V, mass g, OD x height mm). No-load speed scaled to 22.2 V as for the J6248P (ESTIMATE)."""
    ra, pk, rpm, mg, dim = P["CATALOGUE"][name]
    od, h = (float(x) for x in dim.split(" (")[0].split(" x "))
    return dict(name=name, rated=ra, peak=pk, rpm24=rpm, mass_g=mg, od=od, h=h, w0=rpm * P["V_NOM"] / 24.0 * 2 * math.pi / 60,
                vol=math.pi / 4 * od * od * h / 1000)


@functools.lru_cache(maxsize=None)
def small_motor(n, name):
    """Screen on the task-1 chain (lug a = 22 s ahead of U, 9.5 mm below, pin straight above, motor behind the pin, axis
    along y), smallest crank radius (0.5 mm) that reaches the grid and meets the speed corner, then torque with pitch and roll
    together. Requirement: the J6248P-pair robot's (heavier than any smaller pair, so conservative)."""
    g, mot = P["geo"](n), cat_motor(name)
    req = P["option"](n, "J6248P")["req"]
    a, b, c, zc = g["a"], g["b"], g["c"], 60.0
    rc, hit = 0.25 * a, None
    while rc <= 6 * a:
        C = [dict(a=a, yl=sg * b, c=c, xc=a - rc, zc=zc, yp=sg * b, rc=rc, d=1.0, L=zc + c) for sg in (1, -1)]
        sw = sweep(C, req["pitch"], req["roll"], mot)
        if sw["reached"] == sw["poses"] and sw["vp"] >= SPEED_X * req["w_need"]:
            hit = (rc, C, sw)
            break
        rc += 0.5
    out = dict(mot=mot, req=req, product=mot["peak"] * mot["w0"], rc=None, sw=None, use=None, ok=False, why=[])
    if not hit:
        out["why"].append("pitch speed (no crank reaches %.1f rad/s on the whole grid)" % req["w_need"])
        return out
    rc, C, sw = hit
    out.update(rc=rc, sw=sw, use=sw["use"] / mot["peak"])
    if sw["kp"] < req["pitch"]:
        out["why"].append("pitch torque (%.1f vs %.1f N m)" % (sw["kp"], req["pitch"]))
    if sw["kr"] < req["roll"]:
        out["why"].append("roll torque (%.2f vs %.2f N m)" % (sw["kr"], req["roll"]))
    if sw["use"] > USE_MAX * mot["peak"]:
        out["why"].append("pitch + roll together (%.0f %% of peak, limit %.0f %%)" % (100 * sw["use"] / mot["peak"], 100 * USE_MAX))
    out["ok"] = not out["why"]
    return out


def pick_small():
    """Smallest-envelope catalogue model (volume of OD x height) that clears S and HD-S."""
    for name in sorted(SMALL, key=lambda k: cat_motor(k)["vol"]):
        if all(small_motor(n, name)["ok"] for n in ("S", "HD-S")):
            return name
    return None


@functools.lru_cache(maxsize=None)
def instance(name):
    """This module re-run with the bay sized for another catalogue motor (globals swapped; caches are per instance)."""
    G = runpy.run_path(os.path.abspath(__file__), run_name="rsu_shank_frame_" + name)["frame"].__globals__   # live globals
    mot = cat_motor(name)
    G["M"] = mot
    G["R_ENV"] = mot["od"] / 2 + CRADLE
    G["W_ENV"] = mot["h"] / 2 + CRADLE
    G["Y_PIN"] = G["W_ENV"] + CRANK_GAP + CRANK_T / 2
    return G


# ---- Craig's 3:55 PM PT call: the per-size plan ----------------------------------------------------------------------------------
SMALL_SIZES = ("S", "HD-S")


@functools.lru_cache(maxsize=None)
def plan(n):
    name = pick_small() if n in SMALL_SIZES else None
    G = instance(name) if name else globals()
    t, fs = G["today"](n), G["front_stack"](n)
    mot = G["M"]
    o = P["option"](n, "J6248P")
    out = dict(n=n, motor=mot["name"] if name else ACT["J6248P"]["name"], mot=mot, t=t, fs=fs, R=G["R_ENV"], W=G["W_ENV"],
               foot=o["foot"], foot_ser=o["foot_ser"], alt=None)
    if name:
        # why the smaller motor has no package here, and the J6248P front stack as the fall-back (Craig's pick)
        out["vert_h"] = mot["h"] + 2 * CRADLE
        pr = t["front_pairs"]
        out["geo_front"] = pr[0][0] if pr else None
        out["a_needed"] = (pr[0][2][0] if pr else float("nan")) / (1 + 1.0)      # lug lever for a 1:1 crank on the far motor
        out["a_max"] = 0.8 * P["geo"](n)["foot_l"] - 5
        out["alt"] = front_stack(n) if fs is None else None
    return out


def adapter_note(n):
    p = plan(n)
    return ("STS3250 serial ankle (cad/ankle_joint.scad) on a spacer to the frame's ankle interface; bays %.0f x %.0f mm empty" % (2 * p["R"], 2 * p["W"]))


# ---- tables -------------------------------------------------------------------------------------------------------------------
def f1(x):
    return "%.1f" % x


def report():
    T = {}
    rows = ["| Size | Motor (Craig 3:55 PM PT) | Layout | Bay height needed, OD + 2 x 3 mm cradle (mm) | Shank band available today (mm) | Band conflict (mm) | Front stack: motor centres x, z from U (mm) | Front surface ahead of U / beyond the toes (mm) | Upper bay above the knee axis (mm) | Width over the cranks / vs the knee block (mm) | Pitch torque, worst pose vs need (N m) | Roll torque, worst pose vs need (N m) | Pitch speed, worst pose vs need (rad/s) | Motor use, pitch + roll together (% of peak) | Poses reached | Crank ratio rc/a, rc upper / lower (mm) | Mass at the foot, RSU / serial (g) | Placeholder |",
            "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for n in ORDER:
        p = plan(n)
        t, fs = p["t"], p["fs"]
        lay = "RSU front stack (both motors ahead of the shin, one above the other)"
        if fs is None:
            rows.append("| %s | %s | %s | %.0f (axis along y); %.0f axis vertical, bell-crank not analysed | %s | **+%s** (axis along y) / **+%s** (axis vertical) | **no fit**: shallowest clear pair puts the front surface %s mm ahead of U, and its far motor cannot be geared to the ~1:1 crank this motor needs (lug lever %s mm needed, %s mm on the foot) | - | - | - | - | - | - | - | - | - | %.0f / %.0f | STS3250 on adapter |" % (
                n, p["motor"], lay, 2 * p["R"], p["vert_h"], f1(t["band"]), f1(2 * p["R"] - t["band"]), f1(p["vert_h"] - t["band"]),
                f1(p["geo_front"]) if p["geo_front"] else "-", f1(p["a_needed"]), f1(p["a_max"]), p["foot"], p["foot_ser"]))
            fs = p["alt"]
            if fs is None:
                continue
            p = dict(p, motor="(fall-back) " + ACT["J6248P"]["name"], R=R_ENV, mot=M)
        sw, C, req = fs["sw"], fs["C"], fs["req"]
        rows.append("| %s | %s | %s | %.0f | %s | **+%s** (resolved by moving the bays ahead of the shin) | (%.0f, %.0f) / (%.0f, %.0f) | %s / **%s** | %s | %s / %+.1f | %s vs %s | %s vs %s | %s vs %s | %.0f | %d / %d | %.2f, %s / %s | %.0f / %.0f | STS3250 on adapter |" % (
            n, p["motor"], lay, 2 * p["R"], f1(t["band"]), f1(2 * p["R"] - t["band"]), fs["hi"][0], fs["hi"][1], fs["lo"][0], fs["lo"][1],
            f1(fs["front"]), f1(fs["over_toe"]), f1(fs["over_knee"]), f1(fs["width"]), fs["width_over"],
            f1(sw["kp"]), f1(req["pitch"]), f1(sw["kr"]), f1(req["roll"]), f1(sw["vp"]), f1(req["w_need"]),
            100 * sw["use"] / p["mot"]["peak"], sw["reached"], sw["poses"], fs["k"], f1(C[0]["rc"]), f1(C[1]["rc"]), p["foot"], p["foot_ser"]))
    T["plan"] = "\n".join(rows)
    rows = ["| DAMIAO model (2025 selection manual) | OD x height (mm) | Envelope volume (cm3) | Rated / peak (N m) | No-load at 24 V (rpm) | Mass (g) | S: clears? | HD-S: clears? | S: speed / torque use (rad/s, % of peak) | HD-S: speed / torque use |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    for name in sorted(SMALL + ("DM-J6248P-2EC",), key=lambda k: cat_motor(k)["vol"]):
        m = cat_motor(name)
        cells = []
        for n in SMALL_SIZES:
            o = small_motor(n, name)
            cells.append("yes" if o["ok"] else "**no**: " + "; ".join(o["why"]))
        sp = []
        for n in SMALL_SIZES:
            o = small_motor(n, name)
            sp.append("%s / %.0f" % (f1(o["sw"]["vp"]), 100 * o["use"]) if o["sw"] else "-")
        rows.append("| %s | %.0f x %s | %.0f | %s / %s | %s | %.0f | %s | %s | %s | %s |" % (
            name, m["od"], ("%.1f" % m["h"]).rstrip("0").rstrip("."), m["vol"], m["rated"], m["peak"], m["rpm24"], m["mass_g"], cells[0], cells[1], sp[0], sp[1]))
    T["small"] = "\n".join(rows)
    rows = ["| Size | Pitch: STS3250 + 2.5:1 vs need (N m) | Pitch speed vs need (rad/s) | Roll: STS3250 direct vs need (N m) | Pitch power product, have / need (N m rad/s) | Verdict |",
            "|---|---|---|---|---|---|"]
    S_ = P["SERIAL"]
    for n in SMALL_SIZES:
        c = P["serial_check"](n)
        r = c["req"]
        rows.append("| %s | %s vs %s | %s vs %s | %s vs %s | %s / %s | **fails pitch torque and speed**; roll passes |" % (
            n, f1(S_["pitch_peak"]), f1(r["pitch"]), f2(S_["pitch_w0"]), f1(r["w_need"]), f2(S_["roll_peak"]), f2(r["roll"]),
            f1(S_["pitch_peak"] * S_["pitch_w0"]), f1(r["pitch"] * r["w_need"])))
    T["serial"] = "\n".join(rows)
    return T


def f2(x):
    return "%.2f" % x


def scad():
    lines = ["// GENERATED by bom/rsu_shank_frame.py --scad (do not edit by hand). Units: mm. Frame: x forward, z up, origin at the",
             "// ankle U-joint centre; motor axes along y. Shank frame reservation for the parallel RSU ankle, HARD requirement",
             "// (Craig 2026-12-11 3:04 PM PT; motors and layout Craig 3:55 PM PT). The interim STS3250 serial ankle bolts to the",
             "// same frame through a spacer adapter; the bays stay empty (docs/mechanical/PARALLEL_ANKLE_RSU.md section 13).",
             "rsu_sizes      = [%s];" % ", ".join('"%s"' % n for n in ORDER)]
    P_ = {}
    for n in ORDER:
        p = plan(n)
        if p["fs"] is None and p["alt"] is not None:      # S, HD-S: the smaller motor has no package; reserve the J6248P fall-back
            p = dict(p, fs=p["alt"], motor="DAMIAO DM-J6248P-2EC (fall-back, pending Craig: E82)", R=R_ENV, W=W_ENV)
        P_[n] = p
    lines.append("rsu_motor      = [%s];" % ", ".join('"%s"' % P_[n]["motor"] for n in ORDER))
    lines.append("rsu_bay        = [%s];   // [diameter, length]: OD + 2 x 3 cradle, height + 2 x 3" % ", ".join("[%.1f, %.1f]" % (2 * P_[n]["R"], 2 * P_[n]["W"]) for n in ORDER))
    def cen(n, k):
        fs = P_[n]["fs"]
        return "[%.1f, %.1f]" % fs[k] if fs else "undef"
    lines.append("rsu_bay_upper  = [%s];   // centre [x, z]" % ", ".join(cen(n, "hi") for n in ORDER))
    lines.append("rsu_bay_lower  = [%s];" % ", ".join(cen(n, "lo") for n in ORDER))
    lines.append("rsu_crank_y    = [%s];   // |y| of the crank / upper rod-end planes" % ", ".join("%.2f" % (P_[n]["W"] + CRANK_GAP + CRANK_T / 2) for n in ORDER))
    lines.append("rsu_lug        = [%s];   // [a upper chain, a lower chain, |y|, below U]" % ", ".join(
        "[%.1f, %.1f, %.1f, %.1f]" % (P_[n]["fs"]["C"][0]["a"], P_[n]["fs"]["C"][1]["a"], abs(P_[n]["fs"]["C"][0]["yl"]), C_LUG) if P_[n]["fs"] else "undef" for n in ORDER))
    lines.append("rsu_crank_r    = [%s];   // [upper, lower]" % ", ".join(
        "[%.1f, %.1f]" % (P_[n]["fs"]["C"][0]["rc"], P_[n]["fs"]["C"][1]["rc"]) if P_[n]["fs"] else "undef" for n in ORDER))
    lines.append("rsu_band_today = [%s];   // on-axis band the old layout had (task 1); the bays do not use it" % ", ".join(f1(P_[n]["t"]["band"]) for n in ORDER))
    return "\n".join(lines) + "\n"


def main():
    if "--scad" in sys.argv:
        sys.stdout.write(scad())
        return
    if "--md" in sys.argv:
        for k, v in report().items():
            print("<!-- %s -->" % k)
            print(v + "\n")
        return
    print("smaller DAMIAO picked:", pick_small(), flush=True)
    for n in ORDER:
        p = plan(n)
        fs = p["fs"]
        print(n, p["motor"], "band", round(p["t"]["band"], 1), "bay", 2 * p["R"], "calf", p["t"]["calf"], flush=True)
        if fs:
            print("   hi", fs["hi"], "lo", fs["lo"], "k", fs["k"], "front", fs["front"], "toe+", round(fs["over_toe"], 1), "knee+", round(fs["over_knee"], 1),
                  "w over", round(fs["width_over"], 1), {k: (round(v, 1) if isinstance(v, float) else v) for k, v in fs["sw"].items()}, flush=True)
        else:
            print("   front stack: no fit", flush=True)


if __name__ == "__main__":
    main()
