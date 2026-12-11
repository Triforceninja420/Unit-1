#!/usr/bin/env python3
"""Parallel RSU ankle with two DAMIAO actuators on the shank (docs/mechanical/PARALLEL_ANKLE_RSU.md).

Craig's brief (2026-12-11, 12:46 PM PT): two actuators mounted proximally on the shank near the knee drive the foot through
revolute-spherical-universal (RSU) chains; rods moving together pitch the foot, rods in opposition roll it (inversion-eversion),
with no actuator mass at the foot. Primary actuator DAMIAO DM-J6248P-2EC, heavy-duty option DM-J10010-2EC, workspace +-25 deg
pitch and +-25 deg roll combined. Compared with the drawn serial ankle (STS3250 pitch through the 2.5:1 stage, STS3250 roll
direct; bom/ankle_joint.py, docs/mechanical/ANKLE_STAGE.md).

Design study only. Actuator selection and every part pick are for the fabricator (OPEN_FLAGS E79). Every number not quoted
from a datasheet is an ESTIMATE (formula level); nothing is drawn, built or measured.

Kinematics (per ankle, foot frame at the universal joint U, x forward, y lateral, z up): each actuator axis lies along y,
its crank swings in the x-z plane and is horizontal at neutral, with the crank pin straight above a foot lug at
(a, +-b, -c), so both rods are vertical at neutral. Exact inverse kinematics per pose (crank angle on the branch nearest
neutral), numerical Jacobian J = d(alpha)/d(pitch, roll); motor torque = J^-T x joint torque. Pitch = Ry (positive =
plantarflexion, toe down), roll = Rx (positive = eversion, lateral edge up).

    python3 bom/parallel_ankle_rsu.py          # print the tables
"""
import functools
import math
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for p in (os.path.join(ROOT, "sim"), os.path.join(ROOT, "sim", "mujoco"), HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
A = runpy.run_path(os.path.join(HERE, "ankle_joint.py"), run_name="ankle_joint_for_rsu")
K = runpy.run_path(os.path.join(HERE, "ankle_linkage_study.py"), run_name="ankle_linkage_for_rsu")
W = runpy.run_path(os.path.join(ROOT, "sim", "walk_speed_requirements.py"), run_name="walk_req_for_rsu")
JS = runpy.run_path(os.path.join(ROOT, "sim", "joint_stops.py"), run_name="joint_stops_for_rsu")
ORDER, VARIANTS = A["ORDER"], A["VARIANTS"]

# ---- actuators: datasheet figures (sources in the doc, section 2) -----------------------------------------------------------
V_NOM, V_FLOOR, V_CUT, V_FULL = 22.2, 20.0, 18.0, 25.2   # 6S nominal (rules file); J6248P minimum operating; repo BMS cut; full
ACT = {
    # mass_g: manual V1.4 (660 g; the product page / 2025 selection manual print about 628 g). w0 at 24 V, scaled linearly to
    # the bus (DAMIAO: max speed proportional to VBUS) -> ESTIMATE at 22.2 V. kt_out = rated torque / rated phase current.
    "J6248P": dict(name="DAMIAO DM-J6248P-2EC", peak=97.0, rated=30.0, mass_g=660.0, mass_alt_g=628.0, od=76.0, h=62.5,
                   ratio=48.0, rpm24=60.0, rated_rpm24=40.0, i_ph_rated=11.3, i_ph_peak=38.7, i_sup_peak24=16.0,
                   r_ll=0.17, v_min=20.0, v_rated=24.0, price_usd=265.0, enc="2 x 16-bit magnetic, single-turn",
                   bus="CAN FD, 5 Mbps max"),
    "J10010": dict(name="DAMIAO DM-J10010-2EC", peak=150.0, rated=40.0, mass_g=1485.0, mass_alt_g=1485.0, od=120.0, h=62.0,
                   ratio=10.0, rpm24=75.0, rated_rpm24=50.0, i_ph_rated=18.4, i_ph_peak=80.2, i_sup_peak24=None,
                   r_ll=0.125, v_min=15.0, v_rated=48.0, price_usd=355.0, enc="2 x 14-bit magnetic, single-turn",
                   bus="CAN 1 Mbps (CAN FD per the 2025 selection manual)"),
}
for _a in ACT.values():
    _a["w0"] = _a["rpm24"] * V_NOM / 24.0 * 2 * math.pi / 60      # rad/s at 22.2 V, ESTIMATE
    _a["kt_out"] = _a["rated"] / _a["i_ph_rated"]                # N m per phase amp at the output
# Rotor inertia is not published for either DAMIAO motor. ESTIMATE: the AK45-10's published 157.33 g cm^2 (Ø53 mm,
# docs/mechanical/AK45_KNEE_BLOCK.md) scaled by (outer diameter ratio)^4; good to perhaps +-50 %.
AK45_ROTOR, AK45_OD = 157.33e-7, 53.0
ACT["J6248P"]["j_rotor"] = AK45_ROTOR * (76.0 / AK45_OD) ** 4
ACT["J10010"]["j_rotor"] = AK45_ROTOR * (112.0 / AK45_OD) ** 4
# Serial (drawn) ankle: STS3250 at the repo's 12 V figures (sim/mujoco/servos.py), pitch through the 2.5:1 stage (eta 0.95)
STS = dict(stall=4.903325, cont=1.569064, w0=75.0 * 2 * math.pi / 60, mass_g=74.5, j_out=1.0e-7 * 345 ** 2)
SERIAL = dict(pitch_peak=11.645, pitch_cont=3.727, pitch_w0=STS["w0"] / 2.5, pitch_j=STS["j_out"] * 2.5 ** 2 + 3.6e-5,
              roll_peak=STS["stall"], roll_cont=STS["cont"], roll_w0=STS["w0"], roll_j=STS["j_out"],
              stops=dict(pitch=(-30, 50), roll=(-35, 15)))

# ---- geometry (Jade's calls for Craig's review; mm) ---------------------------------------------------------------------------
A_K, B_K = 22.0, 16.0        # foot lug forward of U and half-spread, x s (inside the 0.8 x foot length ahead of U and 24 s half width)
C_LUG = 9.5                  # lug below U (as the earlier linkage study)
CRANK_T = 6.0                # crank plate thickness each side (ESTIMATE)
YOKE_CLR = 2.0               # clearance under the AK45-10 knee yoke
U_EARS = 10.0                # U-joint ears and shank clevis above U before the motor may start (ESTIMATE)
WS = 25                      # workspace half range, deg (Craig)
GRID = list(range(-WS, WS + 1, 5))
MU_MIN, MU_MAX = 30.0, 150.0  # rod-to-crank transmission angle window (design rule, ESTIMATE; stricter than the 20..160 of the STS study)
ALPHA_MAX = 80.0
# ---- requirement inputs -------------------------------------------------------------------------------------------------------
MARGIN = W["DESIGN_MARGIN"]   # 1.2, the repo's margin
HEADROOM = W["SWING_HEADROOM"]  # 1.25 no-load speed over peak joint speed
V_TARGET = (1.2, 1.4)         # Craig's normal walk, literal robot speed (docs/MASTER_SPEC.md)
# Lu/Chen-type %BW x LL peaks (NTU stair study, 10 adults, Table 2): level walk / stair ascent / stair descent
PCT = dict(pf_walk=18.31, pf_ascent=19.58, pf_descent=16.41, pf_descent_early=12.77, inv_max=1.91, ev_max=0.78)
RUN_PF = 2.94                 # N m/kg, Schache 2011 at 3.50 m/s (sim/walk_speed_requirements.py GAITS["run"])
G = 9.81
CAP_KG, CEILING_KG = 40.82, 68.04   # Craig: under 90 lb, absolute ceiling 150 lb
AMP_DEG = 5.0                 # bandwidth amplitude
K_END = 1.0e7                 # N/m, rod-end radial stiffness (ESTIMATE, generic spherical rod end; not sourced)
E_AL, SY_AL, RHO_AL = 69e9, 276e6, 2.70   # 6061-T6 (MatWeb): E, yield, g/cm3
RESIN = A["RESIN"]


def geo(n):
    s, wk, H = VARIANTS[n]
    P = K["params"](n)
    L = A["layout"](n)
    yjoin = JS["ak45_knee"](s, wk, n)["yjoin"]
    return dict(s=s, wk=wk, H=H, h_u=P["h_u"], knee=L["knee_h"], hip=L["knee_h"] + 110.0 * s, yjoin=yjoin, foot_l=L["foot_l"],
                fork_w=L["width"], a=A_K * s, b=B_K * s, c=C_LUG, h_p=L["h_p"], h_r=L["h_r"], z_if=L["z_if"])


def placement(n, act):
    """Crank-axis height above U: as near the knee as the AK45-10 yoke allows, and the lowest height that clears the foot."""
    g, R = geo(n), ACT[act]["od"] / 2
    z_knee = g["knee"] - g["yjoin"] - YOKE_CLR - R - g["h_u"]
    z_min = R + U_EARS + g["a"] * math.sin(math.radians(WS))
    band = (g["knee"] - g["yjoin"] - YOKE_CLR) - (g["h_u"] + U_EARS + g["a"] * math.sin(math.radians(WS)))
    return dict(z_knee=z_knee, z_min=z_min, z_c=max(z_knee, z_min), short=max(0.0, z_min - z_knee), band=band, R=R)


def _rot(th, ph):
    ct, st, cp, sp = math.cos(th), math.sin(th), math.cos(ph), math.sin(ph)
    ry = ((ct, 0, st), (0, 1, 0), (-st, 0, ct))
    rx = ((1, 0, 0), (0, cp, -sp), (0, sp, cp))
    return tuple(tuple(sum(ry[i][k] * rx[k][j] for k in range(3)) for j in range(3)) for i in range(3))


def _mv(m, v):
    return tuple(sum(m[i][k] * v[k] for k in range(3)) for i in range(3))


def chain(n, act, rc):
    g, pl = geo(n), placement(n, act)
    return dict(a=g["a"], b=g["b"], c=g["c"], rc=rc, zc=pl["z_c"], xc=g["a"] - rc, L=pl["z_c"] + g["c"])


def crank_angles(C, th, ph):
    R = _rot(th, ph)
    out = []
    for sg in (1, -1):
        Ap = _mv(R, (C["a"], sg * C["b"], -C["c"]))
        dx, dy, dz = Ap[0] - C["xc"], Ap[1] - sg * C["b"], Ap[2] - C["zc"]
        Kq = (C["rc"] ** 2 + dx * dx + dy * dy + dz * dz - C["L"] ** 2) / (2 * C["rc"])
        rho = math.hypot(dx, dz)
        if abs(Kq) > rho:
            return None
        psi, d = math.atan2(dz, dx), math.acos(Kq / rho)
        cands = [((x + math.pi) % (2 * math.pi)) - math.pi for x in (psi + d, psi - d)]
        out.append(min(cands, key=abs))
    return out


def transmission(C, th, ph, al):
    """Rod-to-crank angle (deg) for both chains."""
    R = _rot(th, ph)
    mus = []
    for sg, a_ in zip((1, -1), al):
        Ap = _mv(R, (C["a"], sg * C["b"], -C["c"]))
        cr = (C["rc"] * math.cos(a_), 0.0, C["rc"] * math.sin(a_))
        B = (C["xc"] + cr[0], sg * C["b"], C["zc"] + cr[2])
        rod = tuple(Ap[i] - B[i] for i in range(3))
        cm = sum(cr[i] * rod[i] for i in range(3)) / (C["rc"] * math.sqrt(sum(x * x for x in rod)))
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
    return ((cols[0][0], cols[1][0]), (cols[0][1], cols[1][1]))   # J[i][j] = d alpha_i / d q_j


def _inv2(M):
    d = M[0][0] * M[1][1] - M[0][1] * M[1][0]
    return ((M[1][1] / d, -M[0][1] / d), (-M[1][0] / d, M[0][0] / d)), d


def motor_torques(J, tp, tr):
    """Motor torques for joint torques (pitch tp, roll tr): t = J^-T tau."""
    Ji, _ = _inv2(J)
    return [Ji[0][i] * tp + Ji[1][i] * tr for i in range(2)]


def sweep(n, act, rc):
    """All poses of the +-25 x +-25 deg grid: reach, transmission, singularity margin, worst-case capabilities (per unit motor torque/speed)."""
    C = chain(n, act, rc)
    J0 = jacobian(C, 0.0, 0.0)
    _, d0 = _inv2(J0)
    res = dict(C=C, poses=0, reached=0, missing=[], mu=(180.0, 0.0), swing=0.0, det_ratio=1e9, kp=1e9, kr=1e9, vp=1e9, vr=1e9)
    for th_d in GRID:
        for ph_d in GRID:
            res["poses"] += 1
            th, ph = math.radians(th_d), math.radians(ph_d)
            al = crank_angles(C, th, ph)
            if al is None:
                res["missing"].append((th_d, ph_d))
                continue
            mu = transmission(C, th, ph, al)
            sw = max(abs(math.degrees(x)) for x in al)
            J = jacobian(C, th, ph)
            if J is None or min(mu) < MU_MIN or max(mu) > MU_MAX or sw > ALPHA_MAX:
                res["missing"].append((th_d, ph_d))
                continue
            Ji, d = _inv2(J)
            res["reached"] += 1
            res["mu"] = (min(res["mu"][0], min(mu)), max(res["mu"][1], max(mu)))
            res["swing"] = max(res["swing"], sw)
            res["det_ratio"] = min(res["det_ratio"], abs(d / d0))
            res["kp"] = min(res["kp"], 1 / max(abs(Ji[0][0]), abs(Ji[0][1])))   # pitch torque per unit motor torque
            res["kr"] = min(res["kr"], 1 / max(abs(Ji[1][0]), abs(Ji[1][1])))
            res["vp"] = min(res["vp"], 1 / max(abs(J[0][0]), abs(J[1][0])))      # joint speed per unit motor speed
            res["vr"] = min(res["vr"], 1 / max(abs(J[0][1]), abs(J[1][1])))
    Ji0, _ = _inv2(J0)
    res["kp0"], res["kr0"] = 1 / max(abs(Ji0[0][0]), abs(Ji0[0][1])), 1 / max(abs(Ji0[1][0]), abs(Ji0[1][1]))
    res["vp0"] = 1 / max(abs(J0[0][0]), abs(J0[1][0]))
    return res


def combined_use(n, act, rc, tp, tr):
    """Largest motor torque over the reached grid for pitch tp and roll tr applied together (all four sign pairs), N m."""
    C = chain(n, act, rc)
    worst = 0.0
    for th_d in GRID:
        for ph_d in GRID:
            th, ph = math.radians(th_d), math.radians(ph_d)
            if crank_angles(C, th, ph) is None:
                continue
            J = jacobian(C, th, ph)
            if J is None:
                continue
            for sp in (1, -1):
                for sr in (1, -1):
                    worst = max(worst, max(abs(t) for t in motor_torques(J, sp * tp, sr * tr)))
    return worst


# ---- requirements --------------------------------------------------------------------------------------------------------------
def sim_peaks(n):
    """Largest non-fallen ankle pitch / roll peak torque of the step-5 ankle margin runs (N m, sim ESTIMATE)."""
    import json
    rows = json.load(open(os.path.join(ROOT, "sim", "mujoco", "results", "ankle_margin.json")))["rows"]
    r = [x for x in rows if x["size"] == n and not x["fell"] and x.get("ankle", "default") == "default"]
    return max(x["pitch_peak"] for x in r), max(x["roll_peak"] for x in r)


def bridge(v_h):
    """Human gait between the fast walk (1.75 m/s) and the run (3.50 m/s) of sim/walk_speed_requirements.py, linear in speed.
    ESTIMATE: no human data set covers 1.75-3.50 m/s as one gait; Unit-1's literal 1.2-1.4 m/s lands there (Froude)."""
    fw, rn = W["GAITS"]["fastwalk"], W["GAITS"]["run"]
    u = max(0.0, min(1.0, (v_h - fw["v_h"]) / (rn["v_h"] - fw["v_h"])))
    lin = lambda x, y: x + u * (y - x)
    return dict(u=u, M=lin(fw["M"]["ankle_pitch"], rn["M"]["ankle_pitch"]), stride=lin(fw["stride_s"], rn["stride_s"]),
                rom=lin(fw["rom"]["ankle_pitch"][0], rn["rom"]["ankle_pitch"][0]), frac=lin(fw["rom"]["ankle_pitch"][1], rn["rom"]["ankle_pitch"][1]),
                P=lin(fw["P"]["ankle_pitch"], rn["P"]["ankle_pitch"]))


def requirement(n, m_kg, v=1.4):
    l_r = W["leg_mm"](n) / 1000.0
    r = l_r * 1000.0 / W["L_H_MM"]
    v_h = v / math.sqrt(r)
    b = bridge(v_h)
    w_h = math.pi / 2 * math.radians(b["rom"]) / (b["frac"] * b["stride"])
    w_r = w_h / math.sqrt(r)
    pp, rp = sim_peaks(n)
    mgl = m_kg * G * l_r
    walk_pf = b["M"] * m_kg * r * MARGIN
    stairs = PCT["pf_ascent"] / 100 * mgl * MARGIN
    roll_h = PCT["inv_max"] / 100 * mgl * MARGIN
    return dict(l_r=l_r, Fr=v * v / (G * l_r), v_h=v_h, u=b["u"], M_kg=b["M"], walk_pf=walk_pf, stairs=stairs,
                walk_pf_lo=1.6 * m_kg * r * MARGIN, pitch=max(walk_pf, stairs, pp * MARGIN), roll=max(roll_h, rp * MARGIN),
                roll_human=roll_h, sim_pitch=pp, sim_roll=rp, w_req=w_r, w_need=HEADROOM * w_r,
                P_mech=b["P"] * m_kg * math.sqrt(r) * MARGIN)


# ---- sizing the crank ------------------------------------------------------------------------------------------------------------
def size_crank(n, act):
    """Smallest crank radius (0.5 mm steps) that meets the pitch speed corner (no-load joint speed >= 1.25 x peak demand at
    1.4 m/s) at every reached pose, with the whole +-25 x +-25 grid reached inside the transmission and swing rules."""
    req = requirement(n, W["mass0"](n, "full"))
    a = geo(n)["a"]
    rc = 0.5 * a
    while rc < 6 * a:
        sw = sweep(n, act, rc)
        if sw["reached"] == sw["poses"] and ACT[act]["w0"] * sw["vp"] >= req["w_need"]:
            return rc, sw
        rc += 0.5
    return None, None


def rod_size(F, L_mm):
    """Solid 6061 rod diameter (0.5 mm steps): Euler (pinned) >= 2 x F and stress <= yield / 2."""
    d = 3.0
    while True:
        I = math.pi * (d / 1000) ** 4 / 64
        Pcr = math.pi ** 2 * E_AL * I / (L_mm / 1000) ** 2
        if Pcr >= 2 * F and F / (math.pi * (d / 2000) ** 2) <= SY_AL / 2:
            return d
        d += 0.5


def rsu_lumps(n, act, rc, sw):
    """Per ankle lumps (g, height above ground mm). Foot-side parts from the earlier linkage concept (ankle_linkage_study.py) are
    reused at their sizes: they were sized for STS3250 loads and must be re-checked for these rod forces (flag)."""
    g, C, M = geo(n), sw["C"], ACT[act]
    z_m = g["h_u"] + C["zc"]
    F = M["peak"] / (rc / 1000)                         # rod force with one motor at peak, N
    d = rod_size(F, C["L"])
    rod_g = 2 * RHO_AL * math.pi * (d / 20) ** 2 * C["L"] / 10
    end_g = 4 * (12.0 if act == "J6248P" else 15.0)      # rod ends for 2-3 kN (GUESS, generic M5-M6 class; not sourced)
    crank_g = 2 * RHO_AL * (rc + 15.0) * 18.0 * CRANK_T / 1000
    shell = (math.pi * M["od"] * M["h"] + 2 * math.pi * M["od"] ** 2 / 4) * 3.0 * 0.6 / 1000 * RESIN   # printed motor cradle, 3 mm
    old = K["linkage_mass"](n)
    lumps = {
        "2 x %s" % M["name"]: (2 * M["mass_g"], z_m),
        "2 x motor cradle (printed, ESTIMATE)": (2 * shell, z_m),
        "2 x crank (6061, ESTIMATE)": (crank_g, z_m),
        "2 x rod (6061, d %.1f mm)" % d: (rod_g, g["h_u"] + 0.5 * (C["zc"] - C["c"])),
        "2 x upper rod end (GUESS)": (end_g / 2, z_m),
        "2 x lower rod end (GUESS)": (end_g / 2, g["h_u"] - C["c"]),
        "foot base": old["foot base"],
        "cross + bearings + stubs": old["cross + bearings + stubs"],
        "shank clevis": old["shank clevis"],
        "stops + fasteners": old["stops + fasteners"],
    }
    return lumps, dict(F=F, d=d)


def serial_lumps(n):
    L = A["layout"](n)
    lumps = dict(K["direct_lumps"](n))
    lumps["2.5:1 pitch stage"] = (A["d9_stage_g"](n)["total"], L["h_p"])
    return lumps


AT_FOOT = ("foot base", "cross + bearings + stubs", "2 x lower rod end (GUESS)", "heel_base", "heel base")


def masses(lumps, g):
    tot = sum(m for m, _ in lumps.values())
    ankle_level = sum(m for m, z in lumps.values() if z <= g["z_if"] + 1e-6)       # below the drawn shank interface plane
    hip = g["hip"]
    I_hip = sum(m / 1000 * ((hip - z) / 1000) ** 2 for m, z in lumps.values())
    I_knee = sum(m / 1000 * ((g["knee"] - z) / 1000) ** 2 for m, z in lumps.values())
    return dict(total=tot, ankle_level=ankle_level, shank=tot - ankle_level, I_hip=I_hip, I_knee=I_knee)


def foot_moved(lumps, serial):
    """Mass that moves with the foot in pitch (g): serial = everything below the pitch axis (cradle, heel base, roll servo,
    half the hardware, the stage's fixed half is on the cradle -> counted); RSU = foot base, the U cross and the lower rod ends."""
    if serial:
        keys = [k for k in lumps if k not in ("fork",)]
        return sum(lumps[k][0] for k in keys) - 74.5 - 0.5 * lumps["hardware"][0] - 0.5 * lumps["2.5:1 pitch stage"][0]
    return sum(lumps[k][0] for k in ("foot base", "cross + bearings + stubs", "2 x lower rod end (GUESS)"))


def leg_inertia0(n):
    """Whole-leg inertia about the hip today, kg m^2 (ESTIMATE): skin-on leg mass x (0.560 x leg length)^2 (Winter's total-leg
    radius of gyration about the proximal end)."""
    return W["SKIN"][n]["full"]["leg_kg"] * (0.560 * W["leg_mm"](n) / 1000) ** 2


def bandwidth_rsu(n, act, rc, sw, d_rod):
    M, g, C = ACT[act], geo(n), sw["C"]
    amp = math.radians(AMP_DEG)
    k_out = 1 / sw["vp0"]                      # motor rad per joint rad, pitch, at neutral (= a / rc)
    J_out = M["j_rotor"] * M["ratio"] ** 2
    J_joint = 2 * J_out * k_out ** 2           # both motors reflected to the pitch axis
    T_joint = M["peak"] * sw["kp0"]            # pitch torque at neutral with both motors at peak
    f_speed = M["w0"] * sw["vp"] / amp / (2 * math.pi)
    f_torque = math.sqrt(T_joint / (J_joint * amp)) / (2 * math.pi)
    k_rod = E_AL * math.pi * (d_rod / 2000) ** 2 / (C["L"] / 1000)
    k_ser = 1 / (1 / k_rod + 2 / K_END)
    K_pitch = 2 * k_ser * (g["a"] / 1000) ** 2
    f_struct = math.sqrt(K_pitch / J_joint) / (2 * math.pi)
    return dict(J_joint=J_joint, f_speed=f_speed, f_torque=f_torque, f_struct=f_struct, K=K_pitch,
                f=min(f_speed, f_torque, f_struct))


def bandwidth_serial():
    amp = math.radians(AMP_DEG)
    out = {}
    for ax in ("pitch", "roll"):
        w0, T, J = SERIAL[ax + "_w0"], SERIAL[ax + "_peak"], SERIAL[ax + "_j"]
        fs, ft = w0 / amp / (2 * math.pi), math.sqrt(T / (J * amp)) / (2 * math.pi)
        out[ax] = dict(f_speed=fs, f_torque=ft, f=min(fs, ft))
    return out


def battery(n, act, rc, req):
    """DC draw per robot (A) at 22.2 V and at the 20.0 V floor: (a) datasheet bound, 4 motors at the peak supply current
    (J6248P: 16 A at 24 V scaled by power; J10010: none published, the repo's convention phase current = DC bound);
    (b) the push-off estimate: one stance ankle at the scaled peak ankle power plus copper loss at the pitch demand, the swing
    ankle at 10 % (ESTIMATE), drive efficiency 0.90."""
    M = ACT[act]
    if M["i_sup_peak24"]:
        bound = 4 * M["i_sup_peak24"] * 24.0 / V_NOM
        bound_floor = 4 * M["i_sup_peak24"] * 24.0 / V_FLOOR
    else:
        bound = bound_floor = 4 * M["i_ph_peak"]
    tm = combined_use(n, act, rc, req["pitch"], 0.0)
    i = tm / M["kt_out"]
    p_cu = 2 * 1.5 * i * i * M["r_ll"]
    p = (req["P_mech"] + p_cu) / 0.90 * 1.10
    return dict(bound=bound, bound_floor=bound_floor, i_ph=i, p_cu=p_cu, P=p, I=p / V_NOM, I_floor=p / V_FLOOR, tm=tm)


def envelope(n, act, rc):
    """Two motors per shank, axes along y: (width, depth, height) of three layouts against the budgets (mm). Depth includes the
    crank: the motor centre sits rc behind the crank pin, which is above the lug at x = a. Budgets: width = the drawn ankle's
    fork width (the shank's width today), depth = the foot length (Jade's packaging rule: the shank no deeper than the foot is
    long), height = the band between the AK45-10 yoke and the foot keep-out. ESTIMATE, envelopes only."""
    M, g, pl = ACT[act], geo(n), placement(n, act)
    D, Hm, R = M["od"], M["h"], M["od"] / 2
    x_lo, x_hi = g["a"] - rc - R, max(g["a"] + 5.0, g["a"] - rc + R)
    span = x_hi - x_lo
    lay = {"side by side (coaxial)": (2 * Hm + 2 * CRANK_T + 3, span, D),
           "fore-aft (staggered)": (Hm + 2 * CRANK_T, span + D + 3, D),
           "stacked (one above the other)": (Hm + 2 * CRANK_T, span, 2 * D + 3)}
    bud = (g["fork_w"], g["foot_l"], pl["band"])
    over = {k: tuple(round(v[i] - bud[i], 1) for i in range(3)) for k, v in lay.items()}
    heel = -0.2 * g["foot_l"]
    return dict(layouts=lay, budget=bud, over=over, behind_heel=heel - x_lo, x=(x_lo, x_hi))


@functools.lru_cache(maxsize=None)
def option(n, act):
    rc, sw = size_crank(n, act)
    g = geo(n)
    lumps, rod = rsu_lumps(n, act, rc, sw)
    ms, ser = masses(lumps, g), masses(serial_lumps(n), g)
    d_robot = 2 * (ms["total"] - ser["total"]) / 1000
    m_new = W["mass0"](n, "full") + d_robot
    req = requirement(n, m_new)
    M = ACT[act]
    use = combined_use(n, act, rc, req["pitch"], req["roll"])
    bw = bandwidth_rsu(n, act, rc, sw, rod["d"])
    return dict(rc=rc, sw=sw, lumps=lumps, rod=rod, m=ms, ser=ser, d_robot=d_robot, m_new=m_new, req=req,
                use=use, use_peak=use / M["peak"], use_rated=use / M["rated"],
                pitch_peak0=M["peak"] * sw["kp0"], roll_peak0=M["peak"] * sw["kr0"],
                pitch_peak_min=M["peak"] * sw["kp"], roll_peak_min=M["peak"] * sw["kr"],
                v_pitch_min=M["w0"] * sw["vp"], v_roll_min=M["w0"] * sw["vr"],
                foot=foot_moved(lumps, False), foot_ser=foot_moved(serial_lumps(n), True),
                I0=leg_inertia0(n), bw=bw, bat=battery(n, act, rc, req), env=envelope(n, act, rc), pl=placement(n, act),
                cap_margin=CAP_KG - m_new, price=2 * 2 * M["price_usd"])


@functools.lru_cache(maxsize=None)
def serial_check(n):
    req = requirement(n, W["mass0"](n, "full"))
    ser = masses(serial_lumps(n), geo(n))
    reach = sum(1 for p in GRID for r in GRID if SERIAL["stops"]["pitch"][0] <= p <= SERIAL["stops"]["pitch"][1]
                and SERIAL["stops"]["roll"][0] <= r <= SERIAL["stops"]["roll"][1])
    return dict(req=req, m=ser, reach=reach, poses=len(GRID) ** 2,
                pitch_ok=SERIAL["pitch_peak"] >= req["pitch"], roll_ok=SERIAL["roll_peak"] >= req["roll"],
                speed_ok=SERIAL["pitch_w0"] >= req["w_need"], foot=foot_moved(serial_lumps(n), True))


# DAMIAO 2025 selection manual (motor selection table, 24 V figures): name: (rated N m, peak N m, no-load rpm at 24 V, mass g, OD x height mm)
CATALOGUE = {
    "DM-J3507-2EC": (0.8, 3.0, 460.0, 150.0, "46 x 37.9"),
    "DM-J4310-2EC V1.1": (3.0, 7.0, 200.0, 300.0, "57 x 46"),
    "DM-J4340-2EC": (9.0, 27.0, 52.5, 362.0, "57 x 53.3"),
    "DM-J4340P-2EC": (9.0, 27.0, 52.5, 375.0, "57 x 56.5"),
    "DM-J6006-2EC": (4.0, 11.0, 226.0, 335.0, "76 x 36.5"),
    "DM-J6248P-2EC": (30.0, 97.0, 60.0, 628.0, "76 x 62.5"),
    "DM-J8006-2EC V1.1": (8.0, 20.0, 194.2, 559.0, "96 x 40"),
    "DM-J8009-2EC": (20.0, 40.0, 168.0, 896.0, "98 x 61.7"),
    "DM-J10010-2EC": (40.0, 150.0, 75.0, 1485.0, "112 x 62 (120 max)"),
    "DM-J10010L-2EC": (40.0, 120.0, 100.0, 1375.0, "120 x 53"),
}


def need_product():
    """Per-motor peak torque x no-load speed (N m x rad/s at 22.2 V) the pair needs, from the J6248P solution: it meets the speed
    corner exactly, so the product it actually uses is use x peak x w0. The crank ratio can trade one for the other (ESTIMATE:
    holds while the crank stays in the swing and transmission rules)."""
    M = ACT["J6248P"]
    return {n: option(n, "J6248P")["use_peak"] * M["peak"] * M["w0"] for n in ORDER}


def f1(x):
    return "%.1f" % x


def f2(x):
    return "%.2f" % x


def report():
    """The markdown tables of docs/mechanical/PARALLEL_ANKLE_RSU.md (the test checks they are in the doc verbatim)."""
    T = {}
    rows = ["| Size | Skin-on mass today (kg) | Leg length (mm) | Froude number at 1.4 m/s | Human-equivalent speed (m/s) | Pitch: 1.4 m/s walk (N m) | Pitch: stairs (N m) | Pitch: sim balance peak x 1.2 (N m) | **Pitch requirement (N m)** | **Roll requirement (N m)** | Peak joint speed x 1.25 (rad/s) |",
            "|---|---|---|---|---|---|---|---|---|---|---|"]
    for n in ORDER:
        m = W["mass0"](n, "full")
        r = requirement(n, m)
        rows.append("| %s | %s | %s | %s | %s | %s | %s | %s | **%s** | **%s** | %s |" % (n, f2(m), f1(r["l_r"] * 1000), f2(r["Fr"]), f2(r["v_h"]), f1(r["walk_pf"]),
                    f1(r["stairs"]), f2(r["sim_pitch"] * MARGIN), f1(r["pitch"]), f2(r["roll"]), f1(r["w_need"])))
    T["req"] = "\n".join(rows)
    for act in ACT:
        rows = ["| Size | Crank radius (mm) | Rod length (mm) | Lug a / b (mm) | Poses reached | Transmission angle (deg) | Crank swing (deg) | det J, worst / neutral | Pitch peak, neutral / worst (N m) | Roll peak, neutral / worst (N m) | Pitch speed, worst (rad/s) | Motor use, pitch + roll together (% of peak / of rated) |",
                "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for n in ORDER:
            o = option(n, act)
            C, sw = o["sw"]["C"], o["sw"]
            rows.append("| %s | %s | %s | %s / %s | %d / %d | %.0f to %.0f | %.0f | %s | %s / %s | %s / %s | %s | %.0f / %.0f |" % (
                n, f1(o["rc"]), f1(C["L"]), f1(C["a"]), f1(C["b"]), sw["reached"], sw["poses"], sw["mu"][0], sw["mu"][1], sw["swing"],
                f2(sw["det_ratio"]), f1(o["pitch_peak0"]), f1(o["pitch_peak_min"]), f1(o["roll_peak0"]), f1(o["roll_peak_min"]),
                f1(o["v_pitch_min"]), 100 * o["use_peak"], 100 * o["use_rated"]))
        T["geo_" + act] = "\n".join(rows)
    rows = ["| Size | Option | Per ankle (g) | Actuator centre height above the ground (mm) | Moves with the foot (g) | Robot change vs serial (kg) | Robot skin-on (kg) | Under the 40.82 kg cap by (kg) | Leg inertia about the hip, change (%) |",
            "|---|---|---|---|---|---|---|---|---|"]
    for n in ORDER:
        c = serial_check(n)
        g = geo(n)
        rows.append("| %s | serial STS3250 (drawn + 2.5:1 stage) | %.0f | %.0f (pitch axis) | %.0f | 0 | %s | %s | 0 |" % (
            n, c["m"]["total"], g["h_p"], c["foot"], f2(W["mass0"](n, "full")), f2(CAP_KG - W["mass0"](n, "full"))))
        for act in ACT:
            o = option(n, act)
            dI = 2 * (o["m"]["I_hip"] - o["ser"]["I_hip"]) / (2 * o["I0"]) * 100
            rows.append("| %s | RSU, 2 x %s | %.0f | %.0f | %.0f | +%s | %s | %s | %+.0f |" % (
                n, act, o["m"]["total"], g["h_u"] + o["sw"]["C"]["zc"], o["foot"], f2(o["d_robot"]), f2(o["m_new"]), f2(o["cap_margin"]), dI))
    T["mass"] = "\n".join(rows)
    bs = bandwidth_serial()
    rows = ["| Size | Serial: pitch / roll (Hz) | J6248P RSU: speed / torque / linkage mode (Hz) | J6248P RSU (Hz) | J10010 RSU: speed / torque / linkage mode (Hz) | J10010 RSU (Hz) |",
            "|---|---|---|---|---|---|"]
    for n in ORDER:
        a, b = option(n, "J6248P")["bw"], option(n, "J10010")["bw"]
        rows.append("| %s | %s / %s | %s / %s / %s | **%s** | %s / %s / %s | **%s** |" % (
            n, f1(bs["pitch"]["f"]), f1(bs["roll"]["f"]), f1(a["f_speed"]), f1(a["f_torque"]), f1(a["f_struct"]), f1(a["f"]),
            f1(b["f_speed"]), f1(b["f_torque"]), f1(b["f_struct"]), f1(b["f"])))
    T["bw"] = "\n".join(rows)
    rows = ["| Size | Option | Pitch torque meets the requirement | Roll torque meets | Pitch speed meets (22.2 V) | +-25 x +-25 deg poses | Mass at the foot (g) | Bandwidth, ESTIMATE (Hz) |",
            "|---|---|---|---|---|---|---|---|"]
    for n in ORDER:
        c = serial_check(n)
        rows.append("| %s | serial STS3250 | %s (%s vs %s N m) | %s (%s vs %s) | %s (%s vs %s rad/s) | %d / %d | %.0f | %s pitch, %s roll |" % (
            n, "yes" if c["pitch_ok"] else "**no**", f1(SERIAL["pitch_peak"]), f1(c["req"]["pitch"]), "yes" if c["roll_ok"] else "**no**",
            f2(SERIAL["roll_peak"]), f2(c["req"]["roll"]), "yes" if c["speed_ok"] else "**no**", f2(SERIAL["pitch_w0"]), f1(c["req"]["w_need"]),
            c["reach"], c["poses"], c["foot"], f1(bs["pitch"]["f"]), f1(bs["roll"]["f"])))
        for act in ACT:
            o = option(n, act)
            rows.append("| %s | RSU 2 x %s | yes (%.0f %% of peak) | yes | yes (%s vs %s) | %d / %d | %.0f | %s |" % (
                n, act, 100 * o["use_peak"], f1(o["v_pitch_min"]), f1(o["req"]["w_need"]), o["sw"]["reached"], o["sw"]["poses"], o["foot"], f1(o["bw"]["f"])))
    T["cmp"] = "\n".join(rows)
    rows = ["| Size | Actuator | Height band for the motors (mm) | Motor height needed (mm) | Shank short by (mm) | Motor body behind the heel (mm) | Width over the fork, side by side / fore-aft or stacked (mm) | Depth over the foot length, side by side (mm) |",
            "|---|---|---|---|---|---|---|---|"]
    for n in ORDER:
        for act in ACT:
            o = option(n, act)
            e, pl = o["env"], o["pl"]
            rows.append("| %s | %s | %s | %s | **%s** | %s | %s / %s | %s |" % (
                n, act, f1(pl["band"]), f1(ACT[act]["od"]), f1(pl["short"] if pl["band"] >= 0 else pl["short"]), f1(e["behind_heel"]),
                f1(e["over"]["side by side (coaxial)"][0]), f1(e["over"]["stacked (one above the other)"][0]), f1(e["over"]["side by side (coaxial)"][1])))
    T["pack"] = "\n".join(rows)
    rows = ["| Size | Option | Push-off estimate per robot, 22.2 V / 20.0 V (A) | Datasheet bound, 4 motors, 22.2 V / 20.0 V (A) |", "|---|---|---|---|"]
    for n in ORDER:
        for act in ACT:
            b = option(n, act)["bat"]
            rows.append("| %s | %s | %s / %s | %.0f / %.0f |" % (n, act, f1(b["I"]), f1(b["I_floor"]), b["bound"], b["bound_floor"]))
    T["bat"] = "\n".join(rows)
    need = need_product()
    rows = ["| DAMIAO model | Rated / peak (N m) | No-load at 24 V (rpm) | Mass (g) | OD x height (mm) | Peak x no-load speed at 22.2 V (N m rad/s) | Against the largest need (%s) |" % f1(max(need.values())),
            "|---|---|---|---|---|---|---|"]
    for k, (ra, pk, rpm, mg, dim) in CATALOGUE.items():
        prod = pk * rpm * V_NOM / 24.0 * 2 * math.pi / 60
        rows.append("| %s | %s / %s | %s | %.0f | %s | %s | %s |" % (k, ra, pk, rpm, mg, dim, f1(prod), "x%.2f" % (prod / max(need.values()))))
    T["cat"] = "\n".join(rows)
    return T


def main():
    if "--md" in sys.argv:
        for k, v in report().items():
            print("<!-- %s -->" % k)
            print(v + "\n")
        return
    print("Requirement per ankle at 1.4 m/s (literal), stairs and the sim balance peaks, skin-on mass today (ESTIMATE)")
    for n in ORDER:
        r = requirement(n, W["mass0"](n, "full"))
        print("%-5s m %.2f kg  Fr %.2f  v_h %.2f  pitch %.1f (walk %.1f, stairs %.1f, sim %.2fx1.2)  roll %.2f  w_need %.1f rad/s"
              % (n, W["mass0"](n, "full"), r["Fr"], r["v_h"], r["pitch"], r["walk_pf"], r["stairs"], r["sim_pitch"], r["roll"], r["w_need"]))
    for act in ACT:
        print("\n" + ACT[act]["name"])
        for n in ORDER:
            o = option(n, act)
            print("%-5s rc %.1f  reach %d/%d  mu %.0f-%.0f  det %.2f  pitch %.1f/%.1f  roll %.1f/%.1f  use %.0f%% pk  v %.1f  "
                  "dM %.2f kg  foot %.0f vs %.0f g  bw %.1f Hz  I %.0f A  short %.1f mm  swing %.0f  heel+%.0f  env %s"
                  % (n, o["rc"], o["sw"]["reached"], o["sw"]["poses"], o["sw"]["mu"][0], o["sw"]["mu"][1], o["sw"]["det_ratio"],
                     o["pitch_peak0"], o["pitch_peak_min"], o["roll_peak0"], o["roll_peak_min"], 100 * o["use_peak"],
                     o["v_pitch_min"], o["d_robot"], o["foot"], o["foot_ser"], o["bw"]["f"], o["bat"]["I"], o["pl"]["short"], o["sw"]["swing"], o["env"]["behind_heel"],
                     min(o["env"]["over"].values(), key=lambda t: sum(max(0, x) for x in t))))
    print("\nSerial STS3250:")
    for n in ORDER:
        c = serial_check(n)
        print(n, c["pitch_ok"], c["roll_ok"], c["speed_ok"], c["reach"], c["poses"], round(c["m"]["total"], 1), round(c["foot"], 1))
    print(bandwidth_serial())


if __name__ == "__main__":
    main()
