"""Realistic torque budget for Unit-1 at a literal 1.4 m/s (and 1.2 m/s): Craig, 2026-12-11 5:14 PM PT, "upgrade the Unit-1 torque math
from ideal transmission efficiency to realistic numbers".

Report: docs/optimization/TORQUE_BUDGET_REALISTIC_2026-12-11.md (its tables sit between the GENERATED markers and are written by this script).

Craig approved all five picks of the report at 2026-12-11, 5:49 PM PT (branch torque-picks-2026-12-11): speed under load as the sizing rule, the rotor term added
straight onto the peak for screening, the J6248P RSU kept with a 2030 ankle pitch requirement (R9), the knife grip as a short-duty squeeze, and a
tendon stretch limit of 5 mm or less (R6).

Baseline: sim/actuator_sizing_literal.py (the 1.4 m/s requirement per size and joint, unchanged here) compared each part against ideal
figures: datasheet stall torque, a straight torque-speed line from stall to no-load and power = stall x no-load / 4. This pass replaces the
available side with the makers' measured or published curves, and adds two terms to the required side:

  available  - the torque-speed curve the maker publishes (ROBOTIS performance graphs, CubeMars load points, DAMIAO rated point), with the
               speed under load at the bus voltage, the curve's real maximum torque and its real maximum power; for the parallel ankle the
               rod-end / U-joint linkage efficiency on top of the pose factors of bom/parallel_ankle_rsu.py; the continuous rating derated for
               ambient and the silicone sleeve.
  required   - the sizing script's torque, plus the torque to accelerate the reflected rotor inertia (J_rotor x N^2) at the gait's peak
               joint acceleration. The acceleration comes from the sizing script's own trajectory: each joint sweeps its range in
               frac x stride with a half-sine velocity (sim/walk_speed_requirements.py human_w), so alpha_peak = pi x w_peak / t_move.
  hands      - the tendon line from the chest pack: capstan friction in the PTFE sheaths, the palm channel and the MCP pulley pin, the
               extensor preload, line stretch, and the thermal derating of the STS3215-class power flexor in the chest pack.

Every number carries a label: D = datasheet (URL in the report section 2), C = calculated here from D numbers, E = estimate (reason given).
The report never invents a datasheet value; anything not published is an E with its reasoning.

    python3 sim/torque_budget_realistic.py            # print the tables
    python3 sim/torque_budget_realistic.py --write    # rewrite the generated block of the report
    python3 sim/torque_budget_realistic.py --check    # fail if the report's generated block is stale
"""
import math
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for _p in (os.path.join(ROOT, "bom"), os.path.join(HERE, "mujoco"), HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import actuator_sizing_literal as A  # noqa: E402  (the 1.4 m/s requirement and the old, ideal shortfall)

W, SV, RSU = A.W, A.SV, A.RSU
HANDS = runpy.run_path(os.path.join(ROOT, "bom", "hands.py"), run_name="hands_for_torque_budget")

REPORT = os.path.join(ROOT, "docs", "optimization", "TORQUE_BUDGET_REALISTIC_2026-12-11.md")
BEGIN, END = "<!-- BEGIN GENERATED (sim/torque_budget_realistic.py --write) -->", "<!-- END GENERATED -->"
SIZES = A.SIZES
RPM = 2 * math.pi / 60
V_BUS, V_DXL, V_HAND = 22.2, 11.5, 6.0     # 6S nominal (rules file); 12 V branch setpoint (servos.py RAIL_12); hand rail 6 V (hands.py)

# ---- thermal assumptions (E) -------------------------------------------------------------------------------------------------------
T_RATED_AMB = 25.0     # C, ambient at which the continuous ratings are taken (E: Feetech states a 25 +- 5 C test room; CubeMars, DAMIAO and
                       # ROBOTIS do not state one, so the same is assumed)
T_AMB = 35.0           # C, design ambient around the actuators: warm room / summer outdoors, and inside the skin or chest pack (E)
SLEEVE_RTH = 1.5       # x thermal resistance to ambient under the full silicone sleeve or in the over-full chest pack (E: 2-5 mm silicone
                       # at about 0.2 W/m K over the case; docs/thermal/KNEE_THERMAL.md treats the knee under the skin the same way)


def derate(t_limit):
    """Continuous-torque derating k (C from the E above): copper loss ~ T^2, allowed loss ~ (T_limit - T_amb) / R_th, so
    k = sqrt((T_limit - T_AMB) / (T_limit - T_RATED_AMB) / SLEEVE_RTH)."""
    return math.sqrt((t_limit - T_AMB) / (t_limit - T_RATED_AMB) / SLEEVE_RTH)


def interp(x, pts):
    """Piecewise-linear y(x) through sorted (x, y) points, linear extrapolation past both ends."""
    if x <= pts[0][0]:
        (x0, y0), (x1, y1) = pts[0], pts[1]
    elif x >= pts[-1][0]:
        (x0, y0), (x1, y1) = pts[-2], pts[-1]
    else:
        i = next(k for k in range(1, len(pts)) if pts[k][0] >= x)
        (x0, y0), (x1, y1) = pts[i - 1], pts[i]
    return y0 + (y1 - y0) * (x - x0) / (x1 - x0)


# ---- motors: published data (D), what is derived from it (C) and what had to be estimated (E) -----------------------------------
def _dxl(name, curve12, eff12, i12, stall_111, stall_12, nl_111, nl_12, ratio, t_max12, src):
    """Dynamixel at the 11.5 V branch. curve12: (N m, rpm) read off the e-Manual performance graph (D, graph read-off, about +-0.1 N m and
    +-1.5 rpm; the graph does not print its voltage, 12.0 V, the recommended voltage, is assumed: E). Moved to 11.5 V by the e-Manual
    no-load speed difference (speed) and the stall-torque ratio (torque), both linear interpolations of the 11.1 / 12.0 V spec rows (C)."""
    nl115 = nl_111 + (nl_12 - nl_111) * (V_DXL - 11.1) / 0.9
    st115 = stall_111 + (stall_12 - stall_111) * (V_DXL - 11.1) / 0.9
    k_t = st115 / stall_12
    dv = nl115 - nl_12
    pts = [(t * k_t, r + dv) for t, r in curve12]
    nl0 = interp(0.0, pts)
    return dict(name=name, kind="curve", pts=pts, t_max=t_max12 * k_t, stall_spec=st115, nl_rpm=nl0, ratio=ratio,
                eff=[(t * k_t, e) for t, e in eff12], i_pts=i12, cont=0.20 * st115, t_limit=80.0, src=src,
                j_rotor=1.0e-7)   # coreless rotor inertia not published: 1.0 g cm^2 (E, the repo's STS3250 coreless value, servos.py)


MOT = {}
# ROBOTIS MX-64AT: e-Manual spec table (D) and performance graph (D, read-off). Coreless Maxon motor, 200:1.
MOT["MX-64AT"] = _dxl("ROBOTIS MX-64AT", curve12=[(0.15, 64.2), (1.20, 50.5), (2.17, 36.5), (2.88, 25.1)],
                      eff12=[(0.15, 28.0), (0.75, 49.9), (1.50, 41.0), (2.17, 34.0), (2.88, 24.0)], i12=[(0.15, 0.22), (2.88, 2.58)],
                      stall_111=5.5, stall_12=6.0, nl_111=58.0, nl_12=63.0, ratio=200.0, t_max12=2.88, src="emanual-mx64")
# ROBOTIS XM540-W270-T: e-Manual spec table (D) and performance graph (D, read-off). Coreless, 272.5:1.
MOT["XM540-W270-T"] = _dxl("ROBOTIS XM540-W270-T",
                           curve12=[(0.4, 28.8), (1.0, 27.5), (2.2, 24.5), (3.0, 22.4), (4.0, 19.4), (5.0, 16.0), (5.95, 12.8),
                                    (7.0, 8.4), (8.0, 4.2), (8.6, 2.2)],
                           eff12=[(0.4, 28.0), (2.2, 46.0), (4.0, 41.0), (5.95, 36.5), (7.0, 22.0), (8.6, 5.0)], i12=[(0.4, 0.25), (8.6, 4.05)],
                           stall_111=10.0, stall_12=10.6, nl_111=28.0, nl_12=30.0, ratio=272.5, t_max12=8.6, src="emanual-xm540")
# CubeMars AK45-10 V3.0 KV75 (D: product page electrical table and its "temperature rise curve" load points at 24 V).
AK45_PTS24 = [(0.0, 150.0), (2.0, 130.0), (2.5, 120.0), (3.0, 110.0)]       # N m, rpm at 24 V (D: no-load and the three load points)
AK45_BUS24 = {2.0: 1.68, 2.5: 1.94, 3.0: 2.32}                                # A bus current at those points (D)
MOT["AK45-10"] = dict(name="CubeMars AK45-10 V3.0 KV75", kind="ak45", t_max=7.0, rated=2.5, cont=2.5, ratio=10.0, j_rotor=157.33e-7,
                      kt=0.127, i_rated=1.9, i_peak=5.0, r_phase=2.2, p_cont=39.0, t_limit=100.0, src="cubemars-ak45")
# DAMIAO DM-J6248P-2EC (D: AIFITLAB / actuatorlist pages quoting the DAMIAO manual V1.4): 97 / 30 N m, 60 rpm no-load and 40 rpm rated
# at 24 V, 11.3 / 38.7 A phase, 7 A rated supply current at 24 V, 0.17 ohm phase, 48:1. Rotor inertia not published (E, repo).
MOT["J6248P"] = dict(name="DAMIAO DM-J6248P-2EC", kind="damiao", t_max=97.0, rated=30.0, cont=30.0, nl24=60.0, rated_rpm24=40.0,
                     i_rated=11.3, i_peak=38.7, i_sup_rated24=7.0, r_ph=0.17, ratio=48.0, j_rotor=RSU["ACT"]["J6248P"]["j_rotor"],
                     t_limit=100.0, src="damiao-j6248p")
# DAMIAO DM-J8006-2EC V1.1 (D: AIFITLAB page): 20 / 8 N m, 190 rpm no-load at 24 V (the page's second "390 RPM@24V" is read as the 48 V
# figure: E), 120 rpm rated, 9 / 21 A, 0.4 ohm, 6:1. Reference only (Craig's 4:21 PM PT call put the J6248P at S and HD-S).
MOT["J8006"] = dict(name="DAMIAO DM-J8006-2EC V1.1", kind="damiao", t_max=20.0, rated=8.0, cont=8.0, nl24=190.0, rated_rpm24=120.0,
                    i_rated=9.0, i_peak=21.0, i_sup_rated24=None, r_ph=0.4, ratio=6.0, j_rotor=None, t_limit=100.0, src="damiao-j8006")
# Feetech STS3215 (D: Feetech spec PDF A/0 2020-04-10, the 6 V column the repo uses): 16.5 kg cm stall, 42 rpm, 130 mA no-load,
# 2 A stall, 4 kg cm rated at 500 mA, 2.5 ohm, Kt 8 kg cm/A, 1/345, operating -20..60 C.
KGCM = 0.0980665
MOT["STS3215"] = dict(name="Feetech STS3215 (6 V)", kind="line", t_max=16.5 * KGCM, cont=4.0 * KGCM, nl_rpm=42.0, i_nl=0.13, i_stall=2.0,
                      i_rated=0.5, ratio=345.0, t_limit=70.0, src="feetech-sts3215")
# 70 C: the STS series' default temperature-protection register value (E; the PDF states only the -20..60 C operating range)


def damiao_rpm(m, T, V=V_BUS):
    """DAMIAO curve (E, conservative hybrid): up to the rated torque, the straight line through the published no-load and rated points;
    above it, the resistive droop slope (C) = R_phase / (k_e x k_t,out), with k_e from the no-load speed at V_bus / sqrt(3) and
    k_t,out = rated torque / rated phase current. Moved to V by the no-load speed (linear in voltage, DAMIAO)."""
    nl = m["nl24"] * V / 24.0
    drop_r = m["nl24"] - m["rated_rpm24"]
    if T <= m["rated"]:
        return nl - drop_r * T / m["rated"]
    ke = (24.0 / math.sqrt(3)) / m["nl24"]           # V per output rpm
    kt = m["rated"] / m["i_rated"]                   # N m per phase A at the output
    slope = m["r_ph"] / ke / kt                      # rpm per N m above the rated point
    return nl - drop_r - slope * (T - m["rated"])


def ak45_rpm(T, V=V_BUS):
    """AK45-10 speed under load (D points; E extrapolation): the CubeMars load points at 24 V, extrapolated above 3 N m at their own
    20 rpm per N m (C check: R_phase / (k_e x k_t,out) = 2.2 / (0.0924 x 1.14) = 20.9 rpm per N m with a 0.90 gear efficiency, E);
    moved to V by the no-load speed (150 rpm x V / 24)."""
    return interp(T, AK45_PTS24) - 150.0 + 150.0 * V / 24.0


def rpm_at(key, T):
    m = MOT[key]
    if m["kind"] == "curve":
        return interp(T, m["pts"])
    if m["kind"] == "ak45":
        return ak45_rpm(T)
    if m["kind"] == "damiao":
        return damiao_rpm(m, T)
    return m["nl_rpm"] * (1 - T / m["t_max"])        # Feetech: straight line between the two published points (D)


def w_nl(key):
    return max(0.0, rpm_at(key, 0.0)) * RPM


def p_max(key):
    """Largest mechanical output power on the curve within 0..t_max (C), W."""
    m = MOT[key]
    best = 0.0
    for i in range(1, 401):
        T = m["t_max"] * i / 400
        best = max(best, T * max(0.0, rpm_at(key, T)) * RPM)
    return best


def t_at_speed(key, w):
    """Torque available at output speed w (rad/s) on the curve (C), clipped to 0..t_max."""
    m = MOT[key]
    if w >= w_nl(key):
        return 0.0
    lo, hi = 0.0, m["t_max"]
    if rpm_at(key, hi) * RPM >= w:
        return hi
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if rpm_at(key, mid) * RPM >= w else (lo, mid)
    return lo


def eff_at(key, T):
    """Overall efficiency (electrical in -> output shaft) at torque T (D / C): ROBOTIS graph efficiency; AK45-10 from its load points
    (P_out / (24 V x bus current)); DAMIAO and Feetech only at their rated point (C)."""
    m = MOT[key]
    if m["kind"] == "curve":
        return interp(min(max(T, m["eff"][0][0]), m["eff"][-1][0]), m["eff"]) / 100.0
    if m["kind"] == "ak45":
        pts = [(t, t * interp(t, AK45_PTS24) * RPM / (24.0 * i)) for t, i in sorted(AK45_BUS24.items())]
        return interp(min(max(T, 2.0), 3.0), pts)
    if m["kind"] == "damiao" and m.get("i_sup_rated24"):
        return m["rated"] * m["rated_rpm24"] * RPM / (24.0 * m["i_sup_rated24"])
    if m["kind"] == "line":
        w = m["nl_rpm"] * (1 - m["cont"] / m["t_max"]) * RPM
        return m["cont"] * w / (V_HAND * m["i_rated"])
    return None


# ---- transmission and duty assumptions (E) ------------------------------------------------------------------------------------------
ETA_LINK = 0.92        # RSU ankle linkage: two rod ends and the ankle U-joint, plain spherical bearings (E: about 0.97-0.98 per joint
                       # at mu 0.1 on 3-4 mm balls; the pose factors kp / kr / vp of bom/parallel_ankle_rsu.py are ideal kinematics)
CORNER = 0.25          # fraction of the peak torque the joint still carries at its peak speed (E: in human swing the hip and knee carry
                       # about 20-30 % of their stance peak at peak speed; the ankle's push-off torque falls to that by toe-off)
JOINT_KEY = {"hip_pitch": "MX-64AT", "hip_roll": "XM540-W270-T", "knee": "AK45-10"}


def t_move(n, g, j):
    """Time the joint takes for its range in the sizing trajectory (C): frac x stride, robot time = human time x sqrt(leg ratio)."""
    deg, frac = W.gait(g)["rom"][j]
    return frac * W.gait(g)["stride_s"] * math.sqrt(A.r_ratio(n))


def alpha_peak(n, g, j, w_req):
    """Peak joint acceleration (C): half-sine velocity of peak w (without the 1.25 swing headroom) over t_move -> pi w / t."""
    return math.pi * (w_req / A.HEADROOM) / t_move(n, g, j)


_CACHE = {}


def _cached(key, fn):
    if key not in _CACHE:
        _CACHE[key] = fn()
    return _CACHE[key]


def options(n):
    """Rows per joint: (label, motor key, transmission). transmission: None (direct) or dict for the RSU pair."""
    rc, sw = _cached(("crank", n), lambda: RSU["size_crank"](n, "J6248P"))
    out = {"hip_pitch": [("MX-64AT (drawn)", "MX-64AT", None), ("AK45-10 (screening minimum)", "AK45-10", None)],
           "hip_roll": [("XM540-W270-T (drawn)", "XM540-W270-T", None), ("AK45-10 (screening minimum)", "AK45-10", None)],
           "knee": [("AK45-10", "AK45-10", None)],
           "ankle_pitch": [("2 x J6248P RSU", "J6248P", dict(k=sw["kp"], v=sw["vp"], axis="pitch"))],
           "ankle_roll": [("2 x J6248P RSU", "J6248P", dict(k=sw["kr"], v=sw["vr"], axis="roll"))]}
    return out


def j_reflected(key, tr):
    """Reflected rotor inertia at the joint, kg m^2 (C from D or E rotor inertia): J_rotor x N^2; for the RSU pair 2 x that / v^2
    (v = joint speed per motor output speed at the worst pose)."""
    m = MOT[key]
    if m.get("j_rotor") is None:
        return None
    j = m["j_rotor"] * m["ratio"] ** 2
    return 2 * j / tr["v"] ** 2 if tr else j


def evaluate(n, v, j, label, key, tr, corner=CORNER, eta_link=ETA_LINK, j_scale=1.0, inertia=True):
    g = A.gait_robot(n, v)
    q = _cached(("req", n, v), lambda: A.req(n, g))[j]
    m = MOT[key]
    kT = (tr["k"] * eta_link) if tr else 1.0
    kv = tr["v"] if tr else 1.0
    T_av = m["t_max"] * kT
    w0 = w_nl(key) * kv
    P_av = p_max(key) * (tr["k"] * tr["v"] * eta_link if tr else 1.0)
    J = j_reflected(key, tr)
    if q["w"] is not None and J is not None and inertia:
        a = alpha_peak(n, g, j, q["w"])
        T_in = J * j_scale * a
        frac = W.gait(g)["rom"][j][1]
        rms_in = T_in / math.sqrt(2) * math.sqrt(min(1.0, 2 * frac))
    else:
        a, T_in, rms_in = None, 0.0, 0.0
    T_tot = q["T"] + T_in
    f = dict(T=T_tot / T_av)
    if q["w"] is not None:
        f["w"] = q["w"] / w0 if w0 > 0 else float("inf")
        f["P"] = q["P"] / P_av
        tc_motor = corner * T_tot / kT
        w_c = (max(0.0, rpm_at(key, min(tc_motor, m["t_max"]))) * RPM * kv) if tc_motor <= m["t_max"] else 0.0
        f["c"] = q["w"] / w_c if w_c > 0 else float("inf")
    gov = max(f, key=lambda k: f[k])
    k_th = derate(m["t_limit"])
    cont = m["cont"] * kT * k_th
    rms = math.sqrt(q["rms"] ** 2 + rms_in ** 2)
    old = A.factors(q, next(a_ for a_ in _cached(("act", n), lambda: A.actuators(n))[j] if _match(a_["label"], key)))
    return dict(n=n, v=v, j=j, label=label, key=key, T_req=q["T"], T_in=T_in, T_tot=T_tot, alpha=a, J=J, w_req=q["w"], P_req=q["P"],
                T_av=T_av, w0=w0, P_av=P_av, f=f, short=f[gov], gov=gov, rms=rms, rms_load=q["rms"], cont=cont, k_th=k_th,
                th=rms / cont, old_short=old["short"], old_rms=old["rms"], eff=eff_at(key, q["rms"] / kT if tr else q["rms"]))


def _match(label, key):
    return {"MX-64AT": "MX-64AT", "XM540-W270-T": "XM540", "AK45-10": "AK45-10", "J6248P": "J6248P"}[key] in label


def build():
    o = dict(rows={}, hands={})
    for v in (1.4, 1.2):
        o["rows"][v] = []
        for n in SIZES:
            for j, opts in options(n).items():
                for label, key, tr in opts:
                    o["rows"][v].append(evaluate(n, v, j, label, key, tr))
    for n in SIZES:
        o["hands"][n] = hand(n)
    return o


# ---- hands: tendon line from the chest pack ----------------------------------------------------------------------------------------
MU_SHEATH = (0.05, 0.10)    # UHMWPE line in a PTFE sheath (E; the same range bom/hands.py ETA 0.5-0.7 came from, docs/overview/SCALE.md)
WRAP_NOM = 410.0            # deg of total sheath bend, chest to finger, arm in the neutral pose (E, docs/overview/SCALE.md, as bom/hands.py)
WRAP_WORST = 515.0          # deg with the elbow flexed 60 deg and the wrist flexed 45 deg more than neutral (E, arm pose)
MU_CHANNEL, WRAP_CHANNEL = 0.20, 30.0   # line on printed resin in the palm channel, deg of turn (E)
MU_PIN = 0.15               # MCP pulley turning on the 13 RW pin, printed bore on 304 (E)
PRELOAD_N = 2.0             # extensor line preload that the flexor works against (E, to keep the antagonist line seated)
LINE_D_MM, LINE_FILL = 0.6, 0.6         # 0.5-0.8 mm braided UHMWPE line (repo: generic, not sourced), braid fill factor (E)
LINE_E_GPA = (30.0, 60.0)   # effective modulus of a braided UHMWPE line (E: the fiber is about 100-130 GPa per DSM, a braid's helix and
                            # bedding-in bring the line to roughly a quarter to a half of that)
CHEST_RUN_M, HAND_RUN_M = 0.15, 0.08    # line outside the arm sheath: chest-pack run, and in the palm and finger at S x s (E)
KNIFE_N = 42.8              # HAND_DESIGN Table 1, the knife power-grip need (cucumber high end, x2 safety, mu 0.5)


# Craig approved 2026-12-11, 5:49 PM PT: pick 4 (the knife grip is a short-duty squeeze) and pick 5 (tendon stretch limit).
STRETCH_LIMIT_MM = 5.0


def hand(n):
    g = HANDS["geo"](n)
    s = g["s"]
    o = HANDS["option"](n, "T2")
    lever = HANDS["CONTACT_FRAC"] * g["finger_l"] / 1000
    eta_repo = HANDS["ETA"]
    # finger force per unit line efficiency (C): bom/hands.py force at eta = 1
    f1_cont = (o["cont"][0] / eta_repo[0], o["cont"][1] / eta_repo[1])
    f1_stall = (o["stall"][0] / eta_repo[0], o["stall"][1] / eta_repo[1])
    pin_r = HANDS["PIN_OD"] / 2
    r_mcp = HANDS["R_MCP_NEW"] * s
    eta_pin = 1 - MU_PIN * 2 * pin_r / r_mcp                  # pin friction torque over the pulley torque, line wrapped ~180 deg (C)
    eta_ch = math.exp(-MU_CHANNEL * math.radians(WRAP_CHANNEL))
    eta_lo = math.exp(-MU_SHEATH[1] * math.radians(WRAP_WORST)) * eta_ch * eta_pin
    eta_hi = math.exp(-MU_SHEATH[0] * math.radians(WRAP_NOM)) * eta_ch * eta_pin
    pre = 4 * PRELOAD_N * (sum(HANDS["CH_OFF"]) / 2 * s / 1000) / lever     # hand force lost to the 4 extensor preloads (C)
    k_th = derate(MOT["STS3215"]["t_limit"])
    cont = (4 * f1_cont[0] * eta_lo * k_th - pre, 4 * f1_cont[1] * eta_hi * k_th - pre)
    stall = (4 * f1_stall[0] * eta_lo - pre, 4 * f1_stall[1] * eta_hi - pre)
    pin = HANDS["pin_limited"](n)["hand_n"]
    squeeze = (min(stall[0], pin), min(stall[1], pin))
    old_cont = (4 * o["cont"][0], 4 * o["cont"][1])
    # line stretch at the continuous line tension (C from E modulus): delta = T L / (E A)
    t_line = MOT["STS3215"]["cont"] / (HANDS["SPOOL_NEW"] / 1000)
    L = CHEST_RUN_M + HANDS["SHEATH_M_S"] * s + HAND_RUN_M * s
    area = math.pi / 4 * (LINE_D_MM / 1000) ** 2 * LINE_FILL
    dl = [t_line * L / (e * 1e9 * area) * 1000 for e in LINE_E_GPA]          # mm, in LINE_E_GPA order (30 GPa: more stretch, 60 GPa: less)
    spool_deg = [math.degrees(d / HANDS["SPOOL_NEW"]) for d in dl]
    hyst = (1 / eta_hi ** 2, 1 / eta_lo ** 2)                                # back-driven / driven force ratio through the sheath (C)
    return dict(s=s, eta=(eta_lo, eta_hi), eta_repo=eta_repo, eta_pin=eta_pin, k_th=k_th, cont=cont, old_cont=old_cont, stall=stall,
                squeeze=squeeze, pin=pin, t_line=t_line, L=L, dl=dl, spool_deg=spool_deg, hyst=hyst, pre=pre,
                knife_old=old_cont[1] >= KNIFE_N, knife_new=cont[0] >= KNIFE_N, knife_new_hi=cont[1] >= KNIFE_N,
                ea_need_kN=t_line * L / (STRETCH_LIMIT_MM / 1000) / 1000,  # line stiffness EA for the 5 mm stretch limit (pick 5)
                knife_squeeze=squeeze[0] >= KNIFE_N)


# ---- report -------------------------------------------------------------------------------------------------------------------------
JN = {"hip_pitch": "Hip pitch", "hip_roll": "Hip roll", "knee": "Knee", "ankle_pitch": "Ankle pitch", "ankle_roll": "Ankle roll"}
GOV = dict(T="peak torque", w="no-load speed", P="power", c="speed under load")


def fx(x):
    """Factor as text; 'over' = the torque carried at peak speed is above the curve's maximum torque (no speed at all)."""
    return ">9.99 (over)" if x == float("inf") else "%.2f" % x


def pf(x):
    return "PASS" if x <= 1.0 + 1e-9 else "**FAIL**"


def status_change(r):
    old_ok, new_ok = r["old_short"] <= 1.0 + 1e-9, r["short"] <= 1.0 + 1e-9
    if old_ok and not new_ok:
        return "**FLAG: pass -> fail**"
    if not old_ok and new_ok:
        return "fail -> pass"
    return "unchanged (%s)" % ("pass" if new_ok else "fail")


def th_change(r):
    old_ok, new_ok = r["old_rms"] <= 1.0 + 1e-9, r["th"] <= 1.0 + 1e-9
    if old_ok and not new_ok:
        return "**FLAG: pass -> fail**"
    return "unchanged (%s)" % ("pass" if new_ok else "fail")


def knee_e86(o):
    """Revised 2030 knee requirement at the motor output (C), per size at 1.4 m/s."""
    out = {}
    for r in o["rows"][1.4]:
        if r["j"] != "knee":
            continue
        out[r["n"]] = dict(T_load=r["T_req"], T_peak=r["T_tot"], rated=r["rms"] / derate(100.0), rms=r["rms"], w=r["w_req"],
                           P=r["P_req"], w_corner=r["w_req"], T_corner=CORNER * r["T_tot"], J=r["J"], short=r["short"], gov=r["gov"],
                           old=r["old_short"], f=r["f"])
    return out


def ankle_2030(o):
    """2030 ankle pitch requirement at the joint, 1.4 m/s (C; pick 3, Craig approved 2026-12-11 5:49 PM PT): the J6248P RSU stays.
    Peak = sizing torque + the reflected-rotor torque at the joint (E rotor inertia); speed = required joint speed, to be met while
    carrying 25 % of that peak; power = the sizing script's power capability; continuous = the derated rating the ankle RMS needs."""
    out = {}
    for r in o["rows"][1.4]:
        if r["j"] == "ankle_pitch" and r["key"] == "J6248P":
            k = derate(MOT["J6248P"]["t_limit"])
            out[r["n"]] = dict(T_load=r["T_req"], T_in=r["T_in"], T_peak=r["T_tot"], w=r["w_req"], T_corner=CORNER * r["T_tot"],
                               P=r["P_req"], rms=r["rms"], rated=r["rms"] / k, J=r["J"], short=r["short"], old=r["old_short"])
    return out


def md(o):
    L = []
    A_ = L.append
    rows14 = o["rows"][1.4]
    A_("**R0. Summary at a literal 1.4 m/s: ideal shortfall (the 4:20 PM PT tables) -> realistic shortfall, per joint, actuator and size.** "
       "Shortfall = the largest of the factors (C): peak torque (sizing torque + reflected-rotor torque) / curve maximum torque; required / "
       "no-load speed at the bus voltage; required / curve maximum power; required speed / speed the curve gives at the torque carried at peak "
       "speed (%d %% of peak, E). Above 1.00 the actuator cannot do it. Bold = the status changed." % round(100 * CORNER))
    A_("")
    A_("| Joint / actuator | " + " | ".join(SIZES) + " |")
    A_("|---|" + "---|" * len(SIZES))
    keys = []
    for r in rows14:
        if (r["j"], r["label"]) not in keys:
            keys.append((r["j"], r["label"]))
    for j, lab in keys:
        cells = []
        for n in SIZES:
            r = next(x for x in rows14 if x["n"] == n and x["j"] == j and x["label"] == lab)
            ch = (r["old_short"] <= 1.0 + 1e-9) != (r["short"] <= 1.0 + 1e-9)
            c = "%.2f -> %s" % (r["old_short"], fx(r["short"]))
            cells.append("**%s**" % c if ch else c)
        A_("| %s: %s | %s |" % (JN[j], lab, " | ".join(cells)))
    A_("")
    A_("**R1. Per size and joint at 1.4 m/s (drawn / approved actuators).** Required: sizing torque from sim/actuator_sizing_literal.py (C) + "
       "reflected-rotor torque J x alpha (C; J is D for the AK45-10, E for the others) = total; speed and power as the sizing script (C). "
       "Available: curve maximum torque (D / E), no-load speed at the bus (D / C), curve maximum power (C); RSU rows include the pose factors "
       "and the %.2f linkage efficiency (E). Ratio = the realistic shortfall and the factor that sets it." % ETA_LINK)
    A_("")
    A_("| Size | Joint | Actuator | Required N m (sizing + rotor = total) | Available N m | Speed rad/s req / no-load | Power W req / max | Ratio (sets it) | Peak status | Old ratio (ideal) | What changed |")
    A_("|---|---|---|---|---|---|---|---|---|---|---|")
    for r in rows14:
        if "screening" in r["label"]:
            continue
        sp = "-" if r["w_req"] is None else "%.1f / %.1f" % (r["w_req"], r["w0"])
        pw = "-" if r["w_req"] is None else "%.0f / %.0f" % (r["P_req"], r["P_av"])
        A_("| %s | %s | %s | %.1f + %.1f = %.1f | %.1f | %s | %s | x%s (%s) | %s | x%.2f | %s |" % (
            r["n"], JN[r["j"]], r["label"], r["T_req"], r["T_in"], r["T_tot"], r["T_av"], sp, pw, fx(r["short"]), GOV[r["gov"]], pf(r["short"]),
            r["old_short"], status_change(r)))
    A_("")
    A_("**R2. Continuous duty at 1.4 m/s (thermal).** RMS torque over the gait (C: the sizing script's RMS model, E, plus the RMS of the "
       "rotor torque over the joint's motion duty) against the continuous rating (D for the AK45-10, J6248P; E = 20 %% of stall for the "
       "Dynamixels, servos.py) x the derating k (C from E: %.0f C ambient, ratings at %.0f C, sleeve x%.1f thermal resistance; winding / "
       "protection limit 100 C for CubeMars and DAMIAO, 80 C for Dynamixel). Old = the 4:20 PM PT RMS factor (no derating, no rotor). "
       "Efficiency = electrical in -> shaft at the RMS torque (D / C)." % (T_AMB, T_RATED_AMB, SLEEVE_RTH))
    A_("")
    A_("| Size | Joint | Actuator | RMS N m (load, total) | Continuous N m (rating x k = derated) | Thermal ratio | Status | Old RMS ratio | Efficiency at RMS | What changed |")
    A_("|---|---|---|---|---|---|---|---|---|---|")
    for r in rows14:
        if "screening" in r["label"]:
            continue
        m = MOT[r["key"]]
        tr_k = r["cont"] / (m["cont"] * r["k_th"])
        A_("| %s | %s | %s | %.1f, %.1f | %.2f x %.2f = %.2f | x%.2f | %s | x%.2f | %s | %s |" % (
            r["n"], JN[r["j"]], r["label"], r["rms_load"], r["rms"], m["cont"] * tr_k, r["k_th"], r["cont"], r["th"], pf(r["th"]),
            r["old_rms"], "-" if r["eff"] is None else "%.0f %%" % (100 * r["eff"]), th_change(r)))
    A_("")
    A_("**R3. Reflected rotor inertia and the acceleration term at 1.4 m/s (C).** alpha = pi x w_peak / t_move from the sizing trajectory "
       "(w_peak without the 1.25 headroom). Rotor inertia: AK45-10 157.33 g cm^2 (D); MX-64AT and XM540-W270-T 1.0 g cm^2 (E, coreless, "
       "not published); J6248P %.0f g cm^2 (E, repo: the AK45-10's scaled by the diameter ratio^4, +-50 %%), reflected through the worst-pose "
       "speed ratio of the RSU (2 x J N^2 / v^2)." % (RSU["ACT"]["J6248P"]["j_rotor"] * 1e7))
    A_("")
    A_("| Size | Hip pitch MX-64AT: J kg m^2 / alpha rad/s^2 / N m | Hip roll XM540: J / alpha / N m | Knee AK45-10: J / alpha / N m | Ankle pitch 2 x J6248P: J / alpha / N m |")
    A_("|---|---|---|---|---|")
    for n in SIZES:
        cells = []
        for j, lab in (("hip_pitch", "MX-64AT (drawn)"), ("hip_roll", "XM540-W270-T (drawn)"), ("knee", "AK45-10"), ("ankle_pitch", "2 x J6248P RSU")):
            r = next(x for x in rows14 if x["n"] == n and x["j"] == j and x["label"] == lab)
            cells.append("%.4f / %.0f / %.1f" % (r["J"], r["alpha"], r["T_in"]))
        A_("| %s | %s |" % (n, " | ".join(cells)))
    A_("")
    A_("**R4. Ankle pitch sensitivity (2 x J6248P RSU, 1.4 m/s): realistic shortfall with one assumption changed at a time (C).**")
    A_("")
    A_("| Size | Base | Rotor term off | Rotor J x 0.5 | Speed-under-load check at 0 % of peak (no-load) | Linkage efficiency 1.00 | All four optimistic |")
    A_("|---|---|---|---|---|---|---|")
    for n in SIZES:
        lab, key, tr = options(n)["ankle_pitch"][0]
        cs = [evaluate(n, 1.4, "ankle_pitch", lab, key, tr),
              evaluate(n, 1.4, "ankle_pitch", lab, key, tr, inertia=False),
              evaluate(n, 1.4, "ankle_pitch", lab, key, tr, j_scale=0.5),
              evaluate(n, 1.4, "ankle_pitch", lab, key, tr, corner=0.0),
              evaluate(n, 1.4, "ankle_pitch", lab, key, tr, eta_link=1.0),
              evaluate(n, 1.4, "ankle_pitch", lab, key, tr, inertia=False, corner=0.0, eta_link=1.0)]
        A_("| %s | %s |" % (n, " | ".join("x%.2f (%s)" % (c["short"], GOV[c["gov"]]) for c in cs)))
    A_("")
    A_("**R5. Literal 1.2 m/s: ideal -> realistic shortfall (C).** Same method.")
    A_("")
    A_("| Joint / actuator | " + " | ".join(SIZES) + " |")
    A_("|---|" + "---|" * len(SIZES))
    for j, lab in keys:
        cells = []
        for n in SIZES:
            r = next(x for x in o["rows"][1.2] if x["n"] == n and x["j"] == j and x["label"] == lab)
            ch = (r["old_short"] <= 1.0 + 1e-9) != (r["short"] <= 1.0 + 1e-9)
            c = "%.2f -> %s" % (r["old_short"], fx(r["short"]))
            cells.append("**%s**" % c if ch else c)
        A_("| %s: %s | %s |" % (JN[j], lab, " | ".join(cells)))
    A_("")
    A_("**R6. Hands: net power grip per hand with the tendon losses (STS3215-class power flexor, 3 mm spool, 4.0 s mm MCP pulley).** "
       "Line efficiency (C from E) = sheath capstan exp(-mu theta) (mu %.2f-%.2f; %.0f deg neutral arm, %.0f deg worst pose) x palm channel "
       "(mu %.2f over %.0f deg) x MCP pin friction (mu %.2f, pin r %.2f mm on the %.1f s mm pulley); minus the four extensor preloads (%.0f N "
       "each, E). Continuous also x the chest-pack derating k = %.2f (C from E: 70 C protection, %.0f C ambient, x%.1f). Old = HAND_DESIGN "
       "(sheath 0.5-0.7 only, no derating). Knife need %.1f N (HAND_DESIGN Table 1)." % (
           MU_SHEATH[0], MU_SHEATH[1], WRAP_NOM, WRAP_WORST, MU_CHANNEL, WRAP_CHANNEL, MU_PIN, HANDS["PIN_OD"] / 2, HANDS["R_MCP_NEW"],
           PRELOAD_N, derate(70.0), T_AMB, SLEEVE_RTH, KNIFE_N))
    A_("")
    A_("| Size | Line efficiency (worst, best) | Old continuous N | New continuous N | Knife grip at continuous (before pick 4) | Short squeeze N (pin cap %.0f N); knife as a short squeeze (pick 4) | Line stretch at %.0f N, mm (E 60 / 30 GPa) | Spool turn taken by stretch, deg | Sheath hysteresis (back-driven / driven force) | Line EA needed for the %.0f mm stretch limit, kN (pick 5) |" % (
        o["hands"]["S"]["pin"], o["hands"]["S"]["t_line"], STRETCH_LIMIT_MM))
    A_("|---|---|---|---|---|---|---|---|---|---|")
    for n in SIZES:
        h = o["hands"][n]
        kn = "PASS" if h["knife_new"] else ("**FAIL** (passes only at the best line, %.0f N)" % h["cont"][1] if h["knife_new_hi"] else "**FAIL**")
        if h["knife_old"] and not h["knife_new"]:
            kn += ", **FLAG: pass -> fail**"
        A_("| %s | %.2f, %.2f | %.0f-%.0f | %.0f-%.0f | %s (was %s) | %.0f-%.0f; knife %s | %.1f-%.1f | %.0f-%.0f | x%.1f-%.1f | %.1f |" % (
            n, h["eta"][0], h["eta"][1], h["old_cont"][0], h["old_cont"][1], h["cont"][0], h["cont"][1], kn,
            "pass, marginal at the worst line" if h["knife_old"] else "fail", h["squeeze"][0], h["squeeze"][1], "PASS" if h["knife_squeeze"] else "**FAIL**",
            h["dl"][1], h["dl"][0], h["spool_deg"][1], h["spool_deg"][0],
            h["hyst"][0], h["hyst"][1], h["ea_need_kN"]))
    A_("")
    e86 = knee_e86(o)
    A_("**R7. Revised 2030 knee requirement at the motor output, 1.4 m/s (E86; C).** Peak = sizing torque + the rotor term at the AK45-10's "
       "reflected inertia (0.0157 kg m^2: a 2030 knee motor with less reflected inertia needs less); continuous = the rating needed at 25 C "
       "for the RMS torque under the sleeve at 35 C (RMS / k, k = %.2f); speed = peak joint speed with the 1.25 headroom, to be met **under "
       "load** at %d %% of the peak torque, not at no-load; power = the sizing script's power capability." % (derate(100.0), round(100 * CORNER)))
    A_("")
    A_("| Size | Peak N m (load + rotor = total) | Continuous rating N m (RMS) | Speed rad/s at %.0f %% torque | Power W | AK45-10 realistic shortfall (sets it) | Was (ideal) |" % (100 * CORNER))
    A_("|---|---|---|---|---|---|---|")
    for n, k in e86.items():
        A_("| %s | %.1f + %.1f = %.1f | %.1f (%.1f) | %.1f at %.1f N m | %.0f | x%.2f (%s) | x%.2f |" % (
            n, k["T_load"], k["T_peak"] - k["T_load"], k["T_peak"], k["rated"], k["rms"], k["w"], k["T_corner"], k["P"], k["short"],
            GOV[k["gov"]], k["old"]))
    A_("")
    A_("**R8. The actuators' realistic figures used above (at the bus voltage; label per row).**")
    A_("")
    A_("| Actuator | Bus V | Max torque N m (ideal -> realistic) | No-load rad/s | Max power W (ideal stall x no-load / 4 -> curve) | Speed at rated / max torque rad/s | Continuous N m (k) | Efficiency at the rated / RMS point |")
    A_("|---|---|---|---|---|---|---|---|")
    ideal = {"MX-64AT": (SV.SERVOS["MX-64AT"]["stall_nm"], SV.SERVOS["MX-64AT"]["noload_rpm"] * RPM),
             "XM540-W270-T": (SV.SERVOS["XM540-W270-T"]["stall_nm"], SV.SERVOS["XM540-W270-T"]["noload_rpm"] * RPM),
             "AK45-10": (7.0, 150.0 * V_BUS / 24 * RPM), "J6248P": (97.0, RSU["ACT"]["J6248P"]["w0"]),
             "J8006": (20.0, 190.0 * V_BUS / 24 * RPM), "STS3215": (16.5 * KGCM, 42.0 * RPM)}
    vb = {"MX-64AT": V_DXL, "XM540-W270-T": V_DXL, "AK45-10": V_BUS, "J6248P": V_BUS, "J8006": V_BUS, "STS3215": V_HAND}
    for key, (ti, wi) in ideal.items():
        m = MOT[key]
        tr_ = m.get("rated", m["cont"])
        e = eff_at(key, tr_)
        A_("| %s | %.1f | %.2f -> %.2f | %.2f | %.0f -> %.0f | %.2f / %.2f | %.2f (k %.2f) | %s |" % (
            m["name"], vb[key], ti, m["t_max"], w_nl(key), ti * wi / 4, p_max(key), max(0.0, rpm_at(key, tr_)) * RPM,
            max(0.0, rpm_at(key, m["t_max"])) * RPM, m["cont"], derate(m["t_limit"]), "-" if e is None else "%.0f %%" % (100 * e)))
    A_("")
    an = ankle_2030(o)
    A_("**R9. 2030 ankle pitch requirement at the joint, 1.4 m/s (E100; C; pick 3, Craig approved 2026-12-11 5:49 PM PT: keep the J6248P RSU and "
       "record the gap).** Peak = the sizing torque + the reflected-rotor torque at the joint (E rotor inertia of the J6248P: a 2030 ankle actuator "
       "with less reflected inertia needs less); speed = the required joint speed (peak joint speed x 1.25), to be met **under load** while carrying "
       "%d %% of that peak; power = the sizing script's power capability; continuous = the rating needed at 25 C for the ankle RMS under the sleeve "
       "at 35 C (RMS / k, k = %.2f). J6248P pair realistic shortfall from R1, for comparison." % (round(100 * CORNER), derate(MOT["J6248P"]["t_limit"])))
    A_("")
    A_("| Size | Peak N m (sizing + rotor = total) | Speed rad/s at %.0f %% of peak | Power W | Continuous rating N m (RMS) | Joint rotor inertia kg m^2 | J6248P pair realistic shortfall (was ideal) |" % (100 * CORNER))
    A_("|---|---|---|---|---|---|---|")
    for n, a in an.items():
        A_("| %s | %.1f + %.1f = %.1f | %.1f at %.1f N m | %.0f | %.1f (%.1f) | %.3f | x%.2f (x%.2f) |" % (
            n, a["T_load"], a["T_in"], a["T_peak"], a["w"], a["T_corner"], a["P"], a["rated"], a["rms"], a["J"], a["short"], a["old"]))
    return "\n".join(L)


def render_report(text, block):
    a, b = text.index(BEGIN), text.index(END)
    return text[:a] + BEGIN + "\n\n" + block + "\n\n" + text[b:]


def main(argv):
    block = md(build())
    if "--write" in argv:
        text = open(REPORT, encoding="utf-8").read()
        open(REPORT, "w", encoding="utf-8").write(render_report(text, block))
    if "--check" in argv:
        text = open(REPORT, encoding="utf-8").read()
        if render_report(text, block) != text:
            print("stale: run python3 sim/torque_budget_realistic.py --write")
            return 1
        print("ok")
        return 0
    print(block)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
