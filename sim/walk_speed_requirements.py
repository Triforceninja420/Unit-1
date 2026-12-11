"""Walk pass 3 (Craig 3:00 PM PT and 3:02 PM PT, 2026-12-10): stretch speed targets and a paper actuator-requirements study.

Requirements only. No part picks, no prices: those are for the fabricator. Every number here is a sim/paper ESTIMATE.

Method (dynamic similarity, Alexander & Jayes 1983, J Zool 201:135): a robot leg of length l_r moving like a human leg of
length l_h at the same Froude number Fr = v^2 / (g l) has
    speed    v_r = v_h * sqrt(l_r / l_h)
    time     t_r = t_h * sqrt(l_r / l_h)          (so joint speed w_r = w_h * sqrt(l_h / l_r))
    moment   M_r = (M/kg)_h * m_r * (l_r / l_h)
    power    P_r = (P/kg)_h * m_r * sqrt(l_r / l_h)
Human leg length l_h = 0.530 * 1740 mm (Winter's segment table, hip height / stature; the repo's 1740 mm reference).
Robot leg length = 2 x link + sim ankle height (hip pitch axis to sole).

Actuator check: a servo with a linear torque-speed line (stall T0, no-load w0). The peak moment comes in stance at low
joint speed and the peak joint speed in swing at low torque, so they are checked as two corners:
    torque corner  T0 >= T_req                       (scaled human peak moment x DESIGN_MARGIN)
    speed corner   w0 >= SWING_HEADROOM x w_req      (scaled peak joint speed; headroom leaves ~20% of stall for swing)
    power          T0 * w0 / 4 >= max(T_req * SWING_HEADROOM * w_req / 4, P_meas)
where P_meas is the scaled measured human peak joint power x DESIGN_MARGIN where a source gives one.

Skin (Craig 3:29 / 3:30 PM PT): the full silicone body is the headline configuration and is sized to the human targets;
the baseline skin and the bare chassis are second columns. Each configuration has its mass (today's complete-high mass
plus its sim difference to the baseline-skin model) and its sleeve torque at every joint (k x gait excursion + c x joint
speed; pleated, and tight if a pleat bottoms out). With the skin-on-sized actuators fixed, top_speed() finds the highest
human-equivalent speed each configuration carries (stance torque, swing torque scaled with leg mass and joint speed
squared, and power).

Mass iteration (Craig 3:02 PM PT: cap 40.82 kg): heavier actuators, structure and battery raise the robot mass, which raises
every torque. Actuator mass is scaled from the current class's peak mechanical power per kg (T0 * w0 / 4 / mass), the printed
frame with the load, the pack with the mass (same runtime per metre); iterate to convergence or until the cap is exceeded.

    python3 sim/walk_speed_requirements.py          # print the tables
    python3 sim/walk_speed_requirements.py --write  # write sim/mujoco/results/walk_speed_requirements.json
    python3 sim/walk_speed_requirements.py --check  # fail if that JSON is stale
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "bom"))
sys.path.insert(0, os.path.join(HERE, "mujoco"))

import ankle_joint as AJ  # noqa: E402
import mass_budget as MB  # noqa: E402
import mass_gaps as MG  # noqa: E402
import servos as SV  # noqa: E402
import variants as V  # noqa: E402

OUT = os.path.join(HERE, "mujoco", "results", "walk_speed_requirements.json")
SIZES = ["S", "HD-S", "M", "HD-M", "L", "HD"]
H_REF_MM = 1740.0
L_H_MM = 0.530 * H_REF_MM  # human hip height (ESTIMATE from Winter's proportions)
G = 9.81
LINK_S_MM = 110.0
DESIGN_MARGIN = 1.2  # same 1.2x margin the ankle redesign study uses (Jade's call)
SWING_HEADROOM = 1.25  # no-load speed over peak swing speed (Jade's call, ESTIMATE)
# Basic-tier slow walk bar: 0.95 m/s human (70% of comfortable, Fukuchi 2018), sim/mujoco/dcm_basic.bars(); unchanged (pick 3)
SLOW_H = 0.95

# Skin configurations from the pass-2 walk-mode models (sim/mujoco/walk_mode_model.py, models built by
# sim/mujoco/build_model.py + walk_mode_model.py at main f3b18b9/5e97a81; extracted by Jade, walk pass 3). sim_kg = MuJoCo total,
# leg_kg = one leg below the hip-roll body (thigh, shank, ankle, foot, toes), sleeve = [k N*m/rad, c N*m*s/rad, tight-tube k]
# of the pleated sleeve per joint (ESTIMATES: Dragon Skin 10 tube model; pleat 10 % of the tight tube, ankle slack 0 %).
# 'full' = full silicone body (Craig 3:29 PM PT: the primary walking configuration), 'baseline' = the current skin, 'bare' = no skin.
SKIN = {
    "S": {
        "full": dict(sim_kg=15.522, leg_kg=1.898, sleeve={"hip_pitch": (0.2105, 0.00223, 2.1046), "hip_roll": (0.2105, 0.00223, 2.1046), "knee": (0.0678, 0.00072, 0.6776), "ankle_pitch": (0.0, 0.0, 1.4252)}),
        "baseline": dict(sim_kg=13.305, leg_kg=1.531, sleeve={"hip_pitch": (0.0282, 0.0003, 0.282), "hip_roll": (0.0282, 0.0003, 0.282), "knee": (0.0182, 0.00019, 0.1821), "ankle_pitch": (0.0, 0.0, 0.3004)}),
        "bare": dict(sim_kg=12.863, leg_kg=1.447, sleeve={}),
    },
    "HD-S": {
        "full": dict(sim_kg=17.57, leg_kg=2.324, sleeve={"hip_pitch": (0.2916, 0.00309, 2.9156), "hip_roll": (0.2916, 0.00309, 2.9156), "knee": (0.1013, 0.00107, 1.0131), "ankle_pitch": (0.0, 0.0, 1.7415)}),
        "baseline": dict(sim_kg=14.837, leg_kg=1.875, sleeve={"hip_pitch": (0.0606, 0.00064, 0.6056), "hip_roll": (0.0606, 0.00064, 0.6056), "knee": (0.031, 0.00033, 0.3095), "ankle_pitch": (0.0, 0.0, 0.4418)}),
        "bare": dict(sim_kg=14.086, leg_kg=1.73, sleeve={}),
    },
    "M": {
        "full": dict(sim_kg=17.64, leg_kg=2.216, sleeve={"hip_pitch": (0.2493, 0.00265, 2.4933), "hip_roll": (0.2493, 0.00265, 2.4933), "knee": (0.0956, 0.00101, 0.9563), "ankle_pitch": (0.0, 0.0, 1.4252)}),
        "baseline": dict(sim_kg=14.476, leg_kg=1.742, sleeve={"hip_pitch": (0.0331, 0.00035, 0.3312), "hip_roll": (0.0331, 0.00035, 0.3312), "knee": (0.0241, 0.00026, 0.2409), "ankle_pitch": (0.0, 0.0, 0.3004)}),
        "bare": dict(sim_kg=13.892, leg_kg=1.634, sleeve={}),
    },
    "HD-M": {
        "full": dict(sim_kg=20.452, leg_kg=2.745, sleeve={"hip_pitch": (0.3549, 0.00377, 3.5489), "hip_roll": (0.3549, 0.00377, 3.5489), "knee": (0.1384, 0.00147, 1.3837), "ankle_pitch": (0.0, 0.0, 1.7415)}),
        "baseline": dict(sim_kg=16.612, leg_kg=2.162, sleeve={"hip_pitch": (0.071, 0.00075, 0.7103), "hip_roll": (0.071, 0.00075, 0.7103), "knee": (0.0402, 0.00043, 0.4019), "ankle_pitch": (0.0, 0.0, 0.4418)}),
        "bare": dict(sim_kg=15.637, leg_kg=1.977, sleeve={}),
    },
    "L": {
        "full": dict(sim_kg=20.426, leg_kg=2.578, sleeve={"hip_pitch": (0.2946, 0.00313, 2.9461), "hip_roll": (0.2946, 0.00313, 2.9461), "knee": (0.1299, 0.00138, 1.2989), "ankle_pitch": (0.0, 0.0, 1.4252)}),
        "baseline": dict(sim_kg=16.046, leg_kg=1.972, sleeve={"hip_pitch": (0.0382, 0.00041, 0.3822), "hip_roll": (0.0382, 0.00041, 0.3822), "knee": (0.0308, 0.00033, 0.3078), "ankle_pitch": (0.0, 0.0, 0.3004)}),
        "bare": dict(sim_kg=15.299, leg_kg=1.836, sleeve={}),
    },
    "HD": {
        "full": dict(sim_kg=21.841, leg_kg=2.978, sleeve={"hip_pitch": (0.3907, 0.00415, 3.9074), "hip_roll": (0.3907, 0.00415, 3.9074), "knee": (0.1597, 0.00169, 1.5968), "ankle_pitch": (0.0, 0.0, 1.7415)}),
        "baseline": dict(sim_kg=17.337, leg_kg=2.317, sleeve={"hip_pitch": (0.0765, 0.00081, 0.7646), "hip_roll": (0.0765, 0.00081, 0.7646), "knee": (0.0453, 0.00048, 0.4526), "ankle_pitch": (0.0, 0.0, 0.4418)}),
        "bare": dict(sim_kg=16.238, leg_kg=2.11, sleeve={}),
    },
}
CONFIGS = ("full", "baseline", "bare")

# Gaits, human-referenced. Moments are peak internal joint moments in N*m/kg; powers peak generation in W/kg.
#   walk moments: Rao & Lewis 2025 (PMC12620131) hip flexion/extension/abduction at 1.25 m/s and fast walking;
#   Kim et al. 2018 (PMC6109584) knee extension 0.62/0.65/0.76 at 1.01/1.34/1.68 m/s; ankle plantarflexion 1.6 (Winter,
#   the repo HUMAN reference; used for every walk speed, conservative at the slow bar).
#   run moments and powers: Schache et al. 2011 (MSSE 43:1260) at 3.50 and 6.97 m/s.
# Joint speeds: peak human joint angular speed ESTIMATED as excursion / phase time * pi/2 (a half-sine profile) from the
# stride time, using textbook gait curves (Winter; Novacheck 1998 for running). Labelled ESTIMATE everywhere.
GAITS = {
    "slow": dict(label="slow walk (Basic bar, milestone 1)", v_h=SLOW_H, stride_s=1.25,
                 M={"hip_pitch": 0.76, "hip_roll": 0.87, "knee": 0.62, "ankle_pitch": 1.6},
                 P={"ankle_pitch": 2.0},
                 rom={"hip_pitch": (40, 0.23), "hip_roll": (10, 0.25), "knee": (55, 0.23), "ankle_pitch": (30, 0.17)}),
    "normal": dict(label="normal walk (target 1)", v_h=1.40, stride_s=1.05,
                   M={"hip_pitch": 0.97, "hip_roll": 0.97, "knee": 0.76, "ankle_pitch": 1.6},
                   P={"ankle_pitch": 3.0},
                   rom={"hip_pitch": (45, 0.23), "hip_roll": (10, 0.25), "knee": (60, 0.23), "ankle_pitch": (30, 0.17)}),
    "fastwalk": dict(label="fast walk (branch point only)", v_h=1.75, stride_s=0.95,
                     M={"hip_pitch": 0.97, "hip_roll": 0.97, "knee": 0.76, "ankle_pitch": 1.6},
                     P={"ankle_pitch": 3.0},
                     rom={"hip_pitch": (50, 0.23), "hip_roll": (10, 0.25), "knee": (65, 0.23), "ankle_pitch": (30, 0.17)}),
    "run": dict(label="run with flight phase (target 2, Basic sprint)", v_h=3.50, stride_s=0.72,
                M={"hip_pitch": 2.02, "hip_roll": 2.00, "knee": 3.12, "ankle_pitch": 2.94},
                P={"hip_pitch": 3.80, "knee": 7.72, "ankle_pitch": 16.09},
                rom={"hip_pitch": (60, 0.35), "hip_roll": (12, 0.25), "knee": (70, 0.25), "ankle_pitch": (40, 0.20)}),
    "run5": dict(label="run 5.02 m/s (branch point only)", v_h=5.02, stride_s=0.63,
                 M={"hip_pitch": 2.95, "hip_roll": 2.42, "knee": 3.52, "ankle_pitch": 3.55},
                 P={"hip_pitch": 9.76, "knee": 11.04, "ankle_pitch": 27.25},   # hip power interpolated 3.50 -> 6.97 m/s
                 rom={"hip_pitch": (75, 0.35), "hip_roll": (13, 0.25), "knee": (90, 0.25), "ankle_pitch": (42, 0.20)}),
    "sprint_ref": dict(label="sprint reference (higher tiers only)", v_h=6.97, stride_s=0.55,
                       M={"hip_pitch": 3.18, "hip_roll": 3.10, "knee": 3.59, "ankle_pitch": 3.77},
                       P={"hip_pitch": 17.41, "knee": 13.03, "ankle_pitch": 37.10},
                       rom={"hip_pitch": (90, 0.35), "hip_roll": (14, 0.25), "knee": (110, 0.25), "ankle_pitch": (45, 0.20)}),
}
GAIT_ORDER = ["slow", "normal", "run", "sprint_ref"]
BRANCH = {"walk": ["slow", "normal", "fastwalk"], "run": ["run", "run5", "sprint_ref"]}
SIZING = {"walk": "normal", "run": "run"}   # Craig 3:30 PM PT: skin-on (full body) sized to the human targets
NORMAL_RANGE_H = (1.2, 1.4)  # Craig's "normal speeds" (Bohannon 1997 comfortable 1.27-1.46 m/s)
NORMAL_TARGET = (1.2, 1.4)   # m/s at every size, skin-on (Craig 2026-12-11 12:22 PM PT; replaces the E43 leg-length scaling)
SWING_RESERVE = 1 - 1 / SWING_HEADROOM   # share of stall the swing needs at the peak swing speed (0.2)
SIZE_TO = 0.9            # size so the converged skin-on mass stays at or under 90 % of the cap (Jade's call)

JOINTS = {"hip_pitch": "MX-64AT", "hip_roll": "XM540-W270-T", "knee": "AK45-10", "ankle_pitch": "STS3250-G2.5"}


def leg_mm(n):
    s = V.VARIANTS[n]["s"]
    return 2 * LINK_S_MM * s + AJ.layout(n)["ankle_h_sim"]


def servo(j):
    d = SV.SERVOS[JOINTS[j]]
    return dict(name=JOINTS[j], stall=d["stall_nm"], w0=d["noload_rpm"] * 2 * math.pi / 60, cont=d.get("cont_nm"),
                mass_g=d["mass_g"])


def ankle_stage_g(n):
    import sim_mass as SM
    items, _ = SM.ankle_items(n)
    return sum(it[2] for it in items if "2.5:1 stage" in it[1]) / 2.0  # per ankle


def gait(g):
    return GAITS[g] if isinstance(g, str) else g


def gait_at(branch, v_h):
    """Human gait data interpolated linearly in speed along a branch (walk or run); None outside the data."""
    pts = [GAITS[k] for k in BRANCH[branch]]
    if v_h < pts[0]["v_h"] - 1e-9 or v_h > pts[-1]["v_h"] + 1e-9:
        return None
    for a, b in zip(pts, pts[1:]):
        if v_h <= b["v_h"] + 1e-9:
            u = (v_h - a["v_h"]) / (b["v_h"] - a["v_h"])
            lin = lambda x, y: x + u * (y - x)
            return dict(label=f"{branch} {v_h:.2f} m/s human", v_h=v_h, stride_s=lin(a["stride_s"], b["stride_s"]),
                        M={j: lin(a["M"][j], b["M"][j]) for j in JOINTS},
                        P={j: lin(a["P"].get(j, 0.0), b["P"].get(j, 0.0)) for j in set(a["P"]) | set(b["P"])},
                        rom={j: (lin(a["rom"][j][0], b["rom"][j][0]), lin(a["rom"][j][1], b["rom"][j][1])) for j in JOINTS})
    return None


def human_w(g, j):
    G_ = gait(g)
    deg, frac = G_["rom"][j]
    return math.pi / 2 * math.radians(deg) / (frac * G_["stride_s"])


def mass0(n, cfg="full"):
    """Robot mass for a skin configuration: today's complete-high mass (bom/mass_gaps.py, baseline skin) plus the
    sim difference of the configuration against the baseline-skin model."""
    return MG.complete_kg(n)[1] + SKIN[n][cfg]["sim_kg"] - SKIN[n]["baseline"]["sim_kg"]


def sleeve_t(n, cfg, j, g, tight=False):
    """Sleeve torque at the joint over the gait: k x the gait excursion + c x the peak joint speed (ESTIMATE)."""
    sl = SKIN[n][cfg]["sleeve"].get(j)
    if not sl:
        return 0.0
    k = sl[2] if tight else sl[0]
    c = sl[1] * (sl[2] / sl[0] if (tight and sl[0]) else 1.0)
    r = leg_mm(n) / L_H_MM
    return k * math.radians(gait(g)["rom"][j][0]) + c * human_w(g, j) / math.sqrt(r)


def need(n, g, m_kg, cfg="full", tight=False):
    """Per-joint requirement at robot mass m_kg in a skin configuration."""
    G_ = gait(g)
    r = leg_mm(n) / L_H_MM
    out = {}
    for j in JOINTS:
        sk = sleeve_t(n, cfg, j, g, tight)
        T = (G_["M"][j] * m_kg * r + sk) * DESIGN_MARGIN
        w = human_w(g, j) / math.sqrt(r)
        Pm = G_["P"][j] * m_kg * math.sqrt(r) * DESIGN_MARGIN if G_["P"].get(j) else 0.0
        out[j] = dict(T=T, sleeve=sk, w=w, rpm=w * 60 / (2 * math.pi), P_meas=Pm,
                      P_cap=max(T * SWING_HEADROOM * w / 4, Pm))
    return out


def check(n, g, m_kg, cfg="full"):
    res = {}
    for j, q in need(n, g, m_kg, cfg).items():
        sv = servo(j)
        pcap = sv["stall"] * sv["w0"] / 4
        res[j] = dict(T_req=q["T"], sleeve_nm=q["sleeve"], rpm_req=q["rpm"], P_meas=q["P_meas"], P_cap_req=q["P_cap"],
                      servo=sv["name"], stall=sv["stall"], noload_rpm=sv["w0"] * 60 / (2 * math.pi), cont=sv["cont"],
                      T_ratio=sv["stall"] / q["T"], w_ratio=sv["w0"] / (SWING_HEADROOM * q["w"]),
                      P_cap=pcap, P_ratio=pcap / q["P_cap"],
                      cont_ratio=(q["T"] / sv["cont"]) if sv["cont"] else None,
                      ok=sv["stall"] >= q["T"] and sv["w0"] >= SWING_HEADROOM * q["w"])
    return res


def frame_g(n):
    for lab, lo, hi in V.lines(n):
        if lab.startswith("Printed frame"):
            return hi
    raise KeyError("printed frame line missing")


def pack_g(n):
    for lab, lo, hi in V.lines(n):
        if lab.startswith("Battery cells"):
            return hi
    raise KeyError("battery cells line missing")


def iterate(n, g, cap=None, dens_wkg=None, cfg="full"):
    """Mass to convergence with the actuators, frame and pack grown for gait g in a skin configuration.

    dens_wkg: actuator class peak mechanical power per kg (T0 * w0 / 4 / mass); None = each joint's current class, and
    a current part that already meets the point stays. Returns the sized actuators (T0, w0) as well."""
    cap = MB.CAP_KG if cap is None else cap
    m0 = mass0(n, cfg)
    act_g0 = {j: servo(j)["mass_g"] + (ankle_stage_g(n) if j == "ankle_pitch" else 0.0) for j in JOINTS}
    fr0, pk0 = frame_g(n), pack_g(n)
    m, n_it, act, sized = m0, 0, dict(act_g0), {}
    d_act = d_fr = d_pk = 0.0
    while n_it < 200 and m <= 3 * cap:
        n_it += 1
        q = need(n, g, m, cfg)
        for j in JOINTS:
            sv = servo(j)
            dens = dens_wkg or sv["stall"] * sv["w0"] / 4 / (act_g0[j] / 1000.0)
            meets = sv["stall"] >= q[j]["T"] and sv["w0"] >= SWING_HEADROOM * q[j]["w"]
            if meets and not dens_wkg:
                act[j], sized[j] = act_g0[j], dict(T0=sv["stall"], w0=sv["w0"], kept=True)
            else:
                T0 = q[j]["T"]
                w0 = max(SWING_HEADROOM * q[j]["w"], 4 * q[j]["P_cap"] / T0)
                act[j], sized[j] = q[j]["P_cap"] / dens * 1000.0, dict(T0=T0, w0=w0, kept=False)
        d_act = 2 * sum(act[j] - act_g0[j] for j in JOINTS) / 1000.0
        k = m / m0
        d_fr = fr0 * (k - 1) / 1000.0
        d_pk = pk0 * (k - 1) / 1000.0
        m_new = m0 + d_act + d_fr + d_pk
        done = abs(m_new - m) < 1e-5
        m = m_new
        if done:
            break
    conv = m <= 3 * cap and n_it < 200
    return dict(m0=m0, m=m, converged=conv, fits=conv and m <= cap, margin=cap - m, d_act=d_act, d_frame=d_fr,
                d_pack=d_pk, act_g=dict(act), act_g0=act_g0, iters=n_it, sized=sized, dens_wkg=dens_wkg)


def min_density(n, g, cap=None, cfg="full"):
    """Smallest actuator-class specific power (W/kg, all four joints) that converges under the cap."""
    lo, hi = 1.0, 5000.0
    if not iterate(n, g, cap, hi, cfg)["fits"]:
        return None
    for _ in range(40):
        mid = math.sqrt(lo * hi)
        if iterate(n, g, cap, mid, cfg)["fits"]:
            hi = mid
        else:
            lo = mid
    return hi


def class_density():
    return {j: servo(j)["stall"] * servo(j)["w0"] / 4 / ((servo(j)["mass_g"] + (ankle_stage_g("S") if j == "ankle_pitch" else 0)) / 1000)
            for j in JOINTS}


def size_skin_on(n, branch):
    """Craig 3:30 PM PT: size the leg actuators for the full silicone body at the human target of the branch, with the
    converged mass at or under SIZE_TO x the cap: today's classes if they get there, else the smallest class
    specific power that does."""
    g = SIZING[branch]
    cap90 = SIZE_TO * MB.CAP_KG
    it = iterate(n, g, cap90)
    if not it["fits"]:
        d = min_density(n, g, cap90)
        it = iterate(n, g, cap90, d)
    it["margin"] = MB.CAP_KG - it["m"]
    it["fits"] = it["converged"] and it["m"] <= MB.CAP_KG
    return it


def feasible(n, sized, g, m_kg, cfg, leg_ratio, T_tgt):
    q = need(n, g, m_kg, cfg)
    for j in JOINTS:
        T0, w0 = sized[j]["T0"], sized[j]["w0"]
        if T0 < q[j]["T"] * (1 - 1e-4):
            return False
        w_t = T_tgt[j]["w"]
        t_sw = SWING_RESERVE * T_tgt[j]["T"] * leg_ratio * (q[j]["w"] / w_t) ** 2
        if T0 * max(0.0, 1 - q[j]["w"] / w0) < t_sw * (1 - 1e-4) - 1e-9:
            return False
        if T0 * w0 / 4 < q[j]["P_meas"] * (1 - 1e-4) - 1e-9:
            return False
    return True


def top_speed(n, branch, sz, cfg):
    """Highest human-equivalent speed on the branch that the skin-on-sized actuators carry in a configuration (robot
    mass = the converged skin-on mass with that configuration's skin difference). Swing torque scales with the leg
    mass and the square of the joint speed. Returns (v_h, v_robot, beyond_data)."""
    m_full = sz["m"]
    m = m_full + SKIN[n][cfg]["sim_kg"] - SKIN[n]["full"]["sim_kg"]
    lr = SKIN[n][cfg]["leg_kg"] / SKIN[n]["full"]["leg_kg"]
    T_tgt = need(n, SIZING[branch], m_full, "full")
    pts = [GAITS[k]["v_h"] for k in BRANCH[branch]]
    lo, hi = pts[0], pts[-1]
    f = lambda v: feasible(n, sz["sized"], gait_at(branch, v), m, cfg, lr, T_tgt)
    sq = math.sqrt(leg_mm(n) / L_H_MM)
    if not f(lo):
        return dict(v_h=None, v=None, beyond_data=False, m=m)
    if f(hi):
        return dict(v_h=hi, v=hi * sq, beyond_data=True, m=m)
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if f(mid):
            lo = mid
        else:
            hi = mid
    return dict(v_h=lo, v=lo * sq, beyond_data=False, m=m)


def targets(n):
    r = leg_mm(n) / L_H_MM
    f = math.sqrt(r)
    # Craig 2026-12-11 12:22 PM PT (docs/MASTER_SPEC.md section 2, flag E78 closed in walk pass 8): the normal-walk
    # target is the literal human pace 1.2-1.4 m/s at every size, skin-on. The leg-length-scaled E43 values (2026-12-10
    # 5:00 PM PT) are kept as normal_scaled_* for the record. Run, sprint and the slow-walk bars are unchanged.
    return dict(leg_mm=leg_mm(n), H_mm=V.VARIANTS[n]["H"], slow=SLOW_H * f,
                normal_lo=NORMAL_TARGET[0], normal_hi=NORMAL_TARGET[1],
                normal_scaled_lo=NORMAL_RANGE_H[0] * f, normal_scaled_hi=NORMAL_RANGE_H[1] * f,
                run=GAITS["run"]["v_h"] * f, sprint_ref=GAITS["sprint_ref"]["v_h"] * f,
                fr_run=GAITS["run"]["v_h"] ** 2 / (G * L_H_MM / 1000.0))


def build():
    out = dict(cap_kg=MB.CAP_KG, l_h_mm=L_H_MM, design_margin=DESIGN_MARGIN, swing_headroom=SWING_HEADROOM,
               size_to=SIZE_TO, class_wkg=class_density(), sizes={})
    for n in SIZES:
        e = dict(targets=targets(n), mass={c: mass0(n, c) for c in CONFIGS}, check={}, iterate={}, sleeves={},
                 sized={}, top={})
        for g in GAIT_ORDER:
            e["check"][g] = {c: check(n, g, mass0(n, c), c) for c in ("full", "baseline")}
            e["iterate"][g] = {}
            for c in ("full", "baseline"):
                it = iterate(n, g, cfg=c)
                it["min_class_wkg"] = min_density(n, g, cfg=c)
                it.pop("sized")
                e["iterate"][g][c] = it
            e["sleeves"][g] = {c: {j: dict(pleated=sleeve_t(n, c, j, g), tight=sleeve_t(n, c, j, g, True)) for j in JOINTS}
                               for c in ("full", "baseline")}
        for b in ("walk", "run"):
            sz = size_skin_on(n, b)
            e["sized"][b] = sz
            e["top"][b] = {c: top_speed(n, b, sz, c) for c in CONFIGS}
        out["sizes"][n] = e
    return json.loads(json.dumps(out), parse_float=lambda x: round(float(x), 4))


def md(o):
    L = []
    A = L.append
    A("| Size | Leg mm | Slow bar m/s | Normal walk target m/s | E43 scaled normal (old) m/s | Run (flight) m/s | Sprint ref m/s | Full body kg | Baseline skin kg | Bare kg |")
    A("|---|---|---|---|---|---|---|---|---|---|")
    for n, e in o["sizes"].items():
        t, ms = e["targets"], e["mass"]
        A(f"| {n} | {t['leg_mm']:.0f} | {t['slow']:.3f} | {t['normal_lo']:.2f}-{t['normal_hi']:.2f} | "
          f"{t['normal_scaled_lo']:.2f}-{t['normal_scaled_hi']:.2f} | {t['run']:.2f} | "
          f"{t['sprint_ref']:.2f} | {ms['full']:.2f} | {ms['baseline']:.2f} | {ms['bare']:.2f} |")
    for g in GAIT_ORDER:
        A("")
        A(f"**{GAITS[g]['label']}, full silicone body (headline)** at today's skin-on mass. Each cell: required peak torque N*m "
          "(of which sleeve) / required no-load rpm / required power capability W; today's servo as stall/required and "
          "no-load/required; baseline-skin torque in brackets.")
        A("")
        A("| Size | Hip pitch | Hip roll | Knee | Ankle pitch |")
        A("|---|---|---|---|---|")
        for n, e in o["sizes"].items():
            c, cb = e["check"][g]["full"], e["check"][g]["baseline"]
            cells = [f"{c[j]['T_req']:.1f} ({c[j]['sleeve_nm']:.2f}) / {c[j]['rpm_req'] * o['swing_headroom']:.0f} / "
                     f"{c[j]['P_cap_req']:.0f}; T x{c[j]['T_ratio']:.2f}, rpm x{c[j]['w_ratio']:.2f} [{cb[j]['T_req']:.1f}]"
                     for j in JOINTS]
            A(f"| {n} | " + " | ".join(cells) + " |")
    A("")
    A("Sleeve torque at the joint, N*m (k x gait excursion + c x peak speed), full body pleated / full body if the pleat "
      "bottoms out (tight tube) / baseline skin pleated:")
    A("")
    A("| Size | Gait | Hip pitch | Hip roll | Knee | Ankle pitch |")
    A("|---|---|---|---|---|---|")
    for n, e in o["sizes"].items():
        for g in ("normal", "run"):
            s_ = e["sleeves"][g]
            A(f"| {n} | {g} | " + " | ".join(f"{s_['full'][j]['pleated']:.2f} / {s_['full'][j]['tight']:.2f} / "
                                               f"{s_['baseline'][j]['pleated']:.2f}" for j in JOINTS) + " |")
    A("")
    A("| Size | Gait | Config | Start kg | Converged kg | Margin to cap kg | Actuators +kg | Frame +kg | Pack +kg | Fits | "
      "Min class W/kg to fit |")
    A("|---|---|---|---|---|---|---|---|---|---|---|")
    for n, e in o["sizes"].items():
        for g in GAIT_ORDER:
            for c in ("full", "baseline"):
                it = e["iterate"][g][c]
                mc = it["min_class_wkg"]
                mk = f"{it['m']:.2f}" if it["converged"] else "diverges"
                mg = f"{it['margin']:.2f}" if it["converged"] else "-"
                A(f"| {n} | {g} | {c} | {it['m0']:.2f} | {mk} | {mg} | {it['d_act']:.2f} | "
                  f"{it['d_frame']:.2f} | {it['d_pack']:.2f} | {'yes' if it['fits'] else 'no'} | "
                  f"{'-' if mc is None else format(mc, '.0f')} |")
    A("")
    A("Actuators sized for the full body at the human target (walk: normal walk 1.40 m/s human; run: 3.50 m/s human), "
      "then the top speed the same actuators carry per configuration (robot m/s; human-equivalent in brackets):")
    A("")
    A("| Size | Branch | Class W/kg used | Skin-on kg (margin) | Full body top | Baseline skin top | Bare chassis top |")
    A("|---|---|---|---|---|---|---|")
    for n, e in o["sizes"].items():
        for b in ("walk", "run"):
            sz, tp = e["sized"][b], e["top"][b]
            dn = "today's" if not sz["dens_wkg"] else f"{sz['dens_wkg']:.0f}"
            def cell(t):
                if t["v"] is None:
                    return "below branch"
                return f"{'>= ' if t['beyond_data'] else ''}{t['v']:.2f} ({t['v_h']:.2f})"
            A(f"| {n} | {b} | {dn} | {sz['m']:.2f} ({sz['margin']:.2f}) | {cell(tp['full'])} | {cell(tp['baseline'])} | "
              f"{cell(tp['bare'])} |")
    return "\n".join(L)


def main(argv):
    o = build()
    if "--write" in argv:
        with open(OUT, "w") as f:
            json.dump(o, f, indent=1, sort_keys=True)
            f.write("\n")
    if "--check" in argv:
        old = json.load(open(OUT))
        if old != json.loads(json.dumps(o, sort_keys=True)):
            print("stale: run python3 sim/walk_speed_requirements.py --write")
            return 1
        print("ok")
        return 0
    print(md(o))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
