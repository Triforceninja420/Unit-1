"""Sim fidelity upgrades 1-8 for the Unit-1 MuJoCo sim (Jade, 2026-12-11; Craig's voice call ~5:20 PM PT; branch
sim-fidelity-2026-12-11; branch deleted 2026-12-11, content on main). docs/sim/SIM_FIDELITY_UPGRADES.md has the values, sources and what is an ESTIMATE.

Everything here is OPT-IN: build_model.py, harness.py and the pass-8 walks of record are unchanged. A model gets the
upgrades through convert() (MJCF side: 1 friction, 2 kneel pad + soft contact, 4 joint frictionloss, 7 pad stiffness) and a
Robot through install() (servo side: 3 motor model, 4 backlash + viscous loss). 5 domain randomization runs only on the
practice sets (guard: assert_practice). 6 (hand tendon) is a parameter block, INACTIVE until a hand sim exists. 8
(hardware-in-the-loop) is sim/mujoco/hil.py, a scaffold with no hardware calls.

  1  friction       per-surface static friction from the UF EML2322L table (soft rubber 0.85 concrete / 0.95 wood, hard
                    rubber 0.60 / 0.70), replacing build_model's 1.0 on every geom; floor geom set below every robot value so
                    MuJoCo's max() rule picks the robot surface's pair value; configurable per surface and per floor
  2  kneel pad      silicone pad over the front RSU motor bays at M, HD-M, L, HD (Craig 4:21 PM PT pick A); soft contact
                    (solref / solimp from skin modulus and thickness) on shins, forearms and the pad
  3  motor model    MotorModel on JAD-101's realistic curves (sim/torque_budget_realistic.py, docs/optimization/
                    TORQUE_BUDGET_REALISTIC_2026-12-11.md): torque at speed from the published graphs / load points,
                    efficiency, continuous ratings and winding limits -> first-order winding temperature with derating;
                    hip rotor inertia x ratio^2 as armature
  4  joint losses   gear backlash (datasheet arcmin), Coulomb frictionloss and viscous loss on knees and hips, and on the
                    RSU ankle when the model has it (meta ankle == "rsu_j6248p")
  5  randomization  friction, mass, motor strength, command latency, pad stiffness; refuses HOLD, FRESH, FLOOR_EVAL,
                    FLOOR_EVAL9, STAND_EVAL9 and FLOOR_EVAL10 by name AND by content
  6  hand tendon    tendon stretch + sheath friction (capstan) block, HANDS.md line 114, JAD-101 ranges; INACTIVE (no hand sim)
  7  pad stiffness  Dragon Skin 10 modulus from Shore 10A (Gent's relation, 0.41 MPa; TDS 100 % modulus 22 psi), damping
                    ratio 1.0 kept (no published loss factor: TBD); measured-value slots for the fabricator's tests
All numbers are sim ESTIMATES unless a source is given. No MuJoCo import at module level (CI has no MuJoCo).

Usage:
  python3 sim/mujoco/fidelity.py --convert IN.xml SIZE OUT.xml          write the upgraded model (+ .meta.json)
  python3 sim/mujoco/fidelity.py --practice [--procs 2] [--budget-min 30] practice-only before / after / re-tune
                                                                           (needs the pass-8 runner files, PASS8_WORK)
"""
import copy
import hashlib
import json
import math
import os
import random
import sys
import xml.etree.ElementTree as ET

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SIZES = ("S", "HD-S", "M", "HD-M", "L", "HD")
ARCMIN = math.pi / (180.0 * 60.0)

# ============================================================================== 1  friction
# UF EML2322L "Friction Coefficient Summary Table" (static), https://web.mae.ufl.edu/designlab/Class%20Projects/Background%20Information/Friction%20coefficients.htm
# DTU outsole thesis: L. Jakobsen (2023), Elastomer Friction - Fundamental and Footwear Research, PhD thesis, DTU Construct,
# https://backend.orbit.dtu.dk/ws/portalfiles/portal/331584111/PhD_Thesis_Lasse_Jakobsen.pdf : outsole friction is
# "much affected by the counter surface, contaminants and sliding velocity" (RU / PU / TPU each best somewhere) -> the
# value is a per-surface, per-floor setting here, and upgrade 5 randomizes it. Dry, clean floors only (no contaminants).
FRICTION_TABLE = {
    "soft_rubber": {"concrete": 0.85, "wood": 0.95},
    "hard_rubber": {"concrete": 0.60, "wood": 0.70},
}
FRICTION_SOURCE = "UF EML2322L friction table (static, dry); DTU Jakobsen 2023 thesis for the surface dependence"
# robot surface -> material class (ESTIMATE, Jade's call for Craig's review): silicone soles, toes and the kneel pad are soft
# rubber; skin over a printed shell (shins, forearms, everything else) is the conservative hard-rubber row
SURFACE_MATERIAL = {"sole": "soft_rubber", "toe": "soft_rubber", "kneel_pad": "soft_rubber",
                    "shin": "hard_rubber", "forearm": "hard_rubber", "other": "hard_rubber"}
FLOOR_SURFACE = "concrete"
FLOOR_GEOM_MU = 0.30           # below every robot value: MuJoCo combines two geoms' friction with max(), so the pair value
                               # is the robot surface's; the floor-friction runs (x mu, absolute mu floors) scale every geom
TORSIONAL, ROLLING = 0.005, 0.0001   # build_model.py defaults, unchanged


def surface_of(geom_name):
    g = geom_name or ""
    if "_kneel_pad" in g:
        return "kneel_pad"
    if "_sole_" in g or g.endswith("_foot_col0"):
        return "sole"
    if "_toe" in g:
        return "toe"
    if "_shank_col" in g:
        return "shin"
    if "_forearm_col" in g:
        return "forearm"
    return "other"


def friction_for(surface, floor=FLOOR_SURFACE, overrides=None):
    """Static friction of robot surface 'surface' on floor 'floor' (overrides: {surface: mu} or {(surface, floor): mu})."""
    ov = overrides or {}
    if (surface, floor) in ov:
        return float(ov[(surface, floor)])
    if surface in ov:
        return float(ov[surface])
    return FRICTION_TABLE[SURFACE_MATERIAL[surface]][floor]


# ============================================================================== 2 + 7  soft contact, kneel pad, pad stiffness
# Dragon Skin 10: Shore 10A, 100 % modulus 22 psi = 0.152 MPa (Smooth-On TDS, https://www.smooth-on.com/tb/files/DRAGON_SKIN_SERIES_TB.pdf).
# Young's modulus from Shore A by Gent's relation E = 0.0981 (56 + 7.62336 S) / (0.137505 (254 - 2.54 S)) MPa -> 0.41 MPa at
# S = 10 (literature ESTIMATE; it agrees with walk_mode_model.EST silicone_E_mpa = 0.4 used for the soles).
def gent_E_mpa(shore_a):
    return 0.0981 * (56.0 + 7.62336 * shore_a) / (0.137505 * (254.0 - 2.54 * shore_a))


PAD = dict(
    shore_a=10.0, E_mpa=round(gent_E_mpa(10.0), 3), tds_100pct_modulus_mpa=0.152,
    dampratio=1.0,                  # MuJoCo default (critical). Dragon Skin 10 publishes no loss factor: TBD, measure (section 7)
    alpha=8.0,                      # contact time constant x sqrt(N/m): walk_mode_model.EST pad_alpha (calibrated sink)
    bottom_out=0.6,                 # solimp width = 60 % of the silicone thickness (as the soles' rigid inner sole)
    min_timeconst_s=0.002,          # 2 x the 1 ms timestep (MuJoCo stability rule)
)
# measured-value slots (upgrade 7, "For the fabricator" procedure in the doc): K in N/m for the stated patch, damping ratio
MEASURED_PAD = {"sole_heel": None, "sole_fore": None, "kneel_pad": None, "shin_skin": None, "forearm_skin": None}
SKIN_MM = {"Standard": 3.4, "Heavy": 5.0}                       # sim/variants.py skin classes (walk_mode_model.EST note)
SKIN_CLASS = {"S": "Standard", "HD-S": "Heavy", "M": "Standard", "HD-M": "Heavy", "L": "Standard", "HD": "Heavy"}
SOFT_PATCH_LEN_MM = 30.0          # contact patch length along a shin / forearm (ESTIMATE)
KNEEL_PAD_SIZES = SIZES                          # Craig 4:21 PM PT pick A at M-HD; pick 2 (5:50 PM PT) adds S and HD-S
# Lower-bay raise (Craig 6:14 PM PT pick 1): mm the LOWER front bay (and its pad) sits higher than the drawn chain, per size.
# Set from the measured walking clearance of the pad (docs/sim/SIM_FIDELITY_UPGRADES.md section 2b); 0 = as drawn.
# RETIRED by Craig's 7:20 PM PT pick (kneel pad option 1): the lower bay alone could only rise 6.5-11.5 mm (bay gap >= 2 mm) against the 28-59 mm the
# swing clearance asks for. It is kept at 0 and the whole front stack (both bays) rises instead: sim/mujoco/stack_raise.py STACK_RAISE_MM.
RAISE_LOWER_MM = {"S": 0.0, "HD-S": 0.0, "M": 0.0, "HD-M": 0.0, "L": 0.0, "HD": 0.0}
RAISE_LOWER_MM_6_14PM = {"S": 11.5, "HD-S": 10.0, "M": 7.0, "HD-M": 6.5, "L": 10.0, "HD": 9.5}   # the 6:14 PM PT pick (history; branch sim-fidelity-2026-12-11)
KNEEL_PAD = dict(thickness_mm=10.0,             # ESTIMATE: the pad is not sized in any spec (TBD, for the fabricator)
                 overhang_mm=2.0,               # past each bay face (ESTIMATE)
                 motor_od_mm=76.0,              # DM-J6248P-2EC housing OD (rsu_ankle.py cradle shell)
                 half_width_mm=34.25,           # bay half length: crank plane 37.25 mm - 1 mm - half the 4 mm crank
                 density_g_cm3=1.07)            # Dragon Skin 10 specific gravity (TDS)


def contact_timeconst(E_mpa, area_m2, thick_m, alpha=PAD["alpha"]):
    """walk_mode_model.hybrid_foot mapping: K = E A / t (N/m) -> MuJoCo solref time constant alpha / sqrt(K)."""
    K = E_mpa * 1e6 * area_m2 / thick_m
    return max(PAD["min_timeconst_s"], alpha / math.sqrt(K)), K


def soft_contact(size, half_width_m, thick_mm=None, length_mm=SOFT_PATCH_LEN_MM, measured=None):
    """(solref, solimp, K) for a skin-covered segment: skin modulus and thickness ESTIMATES (or a measured K)."""
    t = (thick_mm if thick_mm is not None else SKIN_MM[SKIN_CLASS[size]]) / 1000.0
    A = 2 * half_width_m * length_mm / 1000.0
    tc, K = contact_timeconst(PAD["E_mpa"], A, t)
    zeta = PAD["dampratio"]
    if measured:
        K = float(measured["K_n_per_m"])
        tc = max(PAD["min_timeconst_s"], PAD["alpha"] / math.sqrt(K))
        zeta = float(measured.get("dampratio", zeta))
    width = PAD["bottom_out"] * t
    return f"{tc:.6g} {zeta:.6g}", f"0.9 0.95 {width:.6g} 0.5 2", K


def kneel_pads(n, raise_mm=None, stack_mm=None):
    """Kneel pad boxes over the front faces of the two RSU bays, in the U (ankle) frame, mm: [(x_c, z_c, hx, hy, hz)];
    index 0 = upper bay, 1 = lower bay. Both bays rise by stack_mm (default stack_raise.STACK_RAISE_MM[n], Craig 7:20 PM PT); the lower
    bay alone rises by raise_mm more (default RAISE_LOWER_MM[n], retired = 0)."""
    import rsu_ankle as RA
    import stack_raise as SRz
    sz = SRz.STACK_RAISE_MM[n] if stack_mm is None else stack_mm
    t = KNEEL_PAD["thickness_mm"]
    r = KNEEL_PAD["motor_od_mm"] / 2
    rz = RAISE_LOWER_MM[n] if raise_mm is None else raise_mm
    out = []
    for k, ch in enumerate(RA.chains(n, 1, RA.CRANK_T)):
        out.append((ch["xc"] + r + t / 2, ch["zc"] + sz + (rz if k == 1 else 0.0), t / 2, KNEEL_PAD["half_width_mm"], r + KNEEL_PAD["overhang_mm"]))
    return out


# ============================================================================== 3  motor model
# Wired to JAD-101 (Craig 5:14 PM PT; on main e3c796b / 27a7f22 / e1f12db): sim/torque_budget_realistic.py MOT, rpm_at / t_at_speed
# (published ROBOTIS performance graphs at 11.5 V, CubeMars AK45-10 load points, DAMIAO curve), eff_at, continuous ratings,
# winding limits, rotor inertia, derate() with its T_AMB 35 C and sleeve x1.5 thermal resistance. Doc:
# docs/optimization/TORQUE_BUDGET_REALISTIC_2026-12-11.md. Actuators it does not cover (XM430-W350-T hip yaw, STS3250 serial ankle,
# arms) keep the straight line. The fallback block (_PH) is used only if that script is missing.
TORQUE_BUDGET_DOC = os.path.join(ROOT, "docs", "optimization", "TORQUE_BUDGET_REALISTIC_2026-12-11.md")
TORQUE_BUDGET_PY = os.path.join(ROOT, "sim", "torque_budget_realistic.py")
TB_KEY = {"MX-64AT": "MX-64AT", "XM540-W270-T": "XM540-W270-T", "AK45-10": "AK45-10", "DM-J6248P-2EC": "J6248P"}
TAU_TH_S = 300.0       # winding thermal time constant (ESTIMATE: no maker publishes it; TBD for the fabricator, BENCH)
DERATE_SPAN_C = 20.0   # linear torque derating over the last 20 C below the winding limit (ESTIMATE, firmware-style foldback)
_PH = dict(curve_exp=1.0, current_limit_frac=1.0, t_amb_c=25.0, t_limit_c=100.0, cont_nm=None, placeholder=True)
_TB = []


def load_torque_budget():
    """The JAD-101 namespace (sim/torque_budget_realistic.py) or None if it is not in the tree."""
    if _TB:
        return _TB[0]
    if not os.path.exists(TORQUE_BUDGET_PY):
        return None
    import runpy
    ns = runpy.run_path(TORQUE_BUDGET_PY, run_name="torque_budget_for_fidelity")
    _TB.append(ns)
    return ns


def tb_motor(servo):
    tb = load_torque_budget()
    if tb is None or servo not in TB_KEY:
        return None
    return tb, TB_KEY[servo]


def reflected_armature(servo):
    """Rotor inertia x ratio^2 from JAD-101 (kg m^2), or None."""
    t = tb_motor(servo)
    if not t:
        return None
    m = t[0]["MOT"][t[1]]
    return None if m.get("j_rotor") is None else float(m["j_rotor"]) * float(m["ratio"]) ** 2


class MotorModel:
    """Vectorized over a robot's actuators. limit(qd): available |torque| when motoring = min(model stall, the JAD-101 curve
    torque at |qd|) x thermal derating (straight line stall x (1 - |qd| / w0) where JAD-101 has no curve); update(tau, qd, dt):
    winding temperature, copper loss ~ (tau / continuous)^2 sized so the continuous torque settles at the winding limit at the
    rated 25 C ambient with JAD-101's sleeve factor; efficiency(tau): JAD-101 eff_at."""

    def __init__(self, servos, stall, w0, grid=64):
        self.servos = list(servos)
        self.stall = np.asarray(stall, float)
        self.w0 = np.asarray(w0, float)
        n = len(self.servos)
        self.tb = [tb_motor(s) for s in self.servos]
        self.placeholder = not any(self.tb)
        tb = load_torque_budget()
        self.t_amb = np.full(n, tb["T_AMB"] if tb else _PH["t_amb_c"])
        self.t_rated_amb = tb["T_RATED_AMB"] if tb else 25.0
        self.sleeve = tb["SLEEVE_RTH"] if tb else 1.0
        self.t_lim = np.array([t[0]["MOT"][t[1]]["t_limit"] if t else _PH["t_limit_c"] for t in self.tb], float)
        self.cont = np.array([t[0]["MOT"][t[1]]["cont"] if t else np.nan for t in self.tb], float)
        self.T = self.t_amb.copy()
        # tabulate the published curves once (|qd| grid up to each no-load speed)
        self.wg, self.tg = [], []
        for t in self.tb:
            if t:
                ns, key = t
                wn = ns["w_nl"](key)
                w = np.linspace(0.0, wn, grid)
                self.wg.append(w); self.tg.append(np.array([ns["t_at_speed"](key, x) for x in w]))
            else:
                self.wg.append(None); self.tg.append(None)

    def derate(self):
        f = (self.t_lim - self.T) / DERATE_SPAN_C
        return np.clip(f, 0.0, 1.0)

    def curve(self, qd):
        a = np.abs(np.asarray(qd, float))
        out = self.stall * np.clip(1.0 - a / self.w0, 0.0, 1.0)
        for i, (w, t) in enumerate(zip(self.wg, self.tg)):
            if w is not None:
                out[i] = min(self.stall[i], float(np.interp(a[i], w, t, right=0.0)))
        return out

    def limit(self, qd):
        return self.curve(qd) * self.derate()

    def update(self, tau, qd, dt):
        x = np.where(np.isnan(self.cont), 0.0, (np.asarray(tau, float) / np.where(np.isnan(self.cont), 1.0, self.cont)) ** 2)
        rise = x * (self.t_lim - self.t_rated_amb) * self.sleeve
        self.T += dt * (rise - (self.T - self.t_amb)) / TAU_TH_S
        return self.T

    def efficiency(self, tau):
        out = np.full(len(self.servos), np.nan)
        for i, t in enumerate(self.tb):
            if t:
                e = t[0]["eff_at"](t[1], abs(float(np.asarray(tau)[i])))
                out[i] = np.nan if e is None else e
        return out


# ============================================================================== 4  backlash, frictionloss, viscous loss
# backlash: ROBOTIS e-Manual MX-64 20 arcmin (https://docs.robotis.com/docs/dxl/model_reference/mx_series/mx-64/), XM540-W270
# 15 arcmin (https://docs.robotis.com/docs/dxl/model_reference/x_series/xm_series/xm540-w270/), AK45-10 18 arcmin (CubeMars
# listing via RobotShop); XM430-W350 and DM-J6248P-2EC: ESTIMATE (not fetched / not published). frictionloss (Coulomb, N m)
# 2 % of stall and viscous 0.005 x stall N m s/rad: ESTIMATES (TBD from the fabricator's bench, BENCH_PROCEDURES B20).
JOINT_LOSS = {
    "knee": dict(servo="AK45-10", backlash_arcmin=18.0, src="CubeMars listing", fl_frac=0.02, visc_frac=0.005),
    "hip_pitch": dict(servo="MX-64AT", backlash_arcmin=20.0, src="ROBOTIS e-Manual", fl_frac=0.02, visc_frac=0.005),
    "hip_roll": dict(servo="XM540-W270-T", backlash_arcmin=15.0, src="ROBOTIS e-Manual", fl_frac=0.02, visc_frac=0.005),
    "hip_yaw": dict(servo="XM430-W350-T", backlash_arcmin=15.0, src="ESTIMATE (= XM540)", fl_frac=0.02, visc_frac=0.005),
    "ankle_pitch": dict(servo="DM-J6248P-2EC", backlash_arcmin=18.0, src="ESTIMATE (= AK45 class)", fl_frac=0.02, visc_frac=0.005, rsu_only=True),
    "ankle_roll": dict(servo="DM-J6248P-2EC", backlash_arcmin=18.0, src="ESTIMATE (= AK45 class)", fl_frac=0.02, visc_frac=0.005, rsu_only=True),
}


def joint_group(jname):
    j = jname[2:] if jname[:2] in ("L_", "R_") else jname
    return j if j in JOINT_LOSS else None


def loss_for(jname, stall_nm, rsu):
    g = joint_group(jname)
    if g is None:
        return None
    L = JOINT_LOSS[g]
    if L.get("rsu_only") and not rsu:
        return None
    return dict(backlash_rad=L["backlash_arcmin"] * ARCMIN, frictionloss=L["fl_frac"] * stall_nm, damping=L["visc_frac"] * stall_nm)


# ============================================================================== 5  domain randomization (practice only)
DR_RANGES = dict(friction=(0.85, 1.15), mass=(0.95, 1.05), motor=(0.90, 1.10), cmd_delay_s=(0.004, 0.010), pad_k=(0.7, 1.3))
HELD_OUT_NAMES = ("HOLD", "FRESH", "FLOOR_EVAL", "FLOOR_EVAL9", "STAND_EVAL9", "FLOOR_EVAL10")


class HeldOutError(RuntimeError):
    pass


def _norm_floor(fl):
    if fl is None:
        return None
    if isinstance(fl, list):
        return tuple(_norm_floor(x) for x in fl)
    a, b = fl
    return (a, tuple(float(x) for x in b) if isinstance(b, (list, tuple)) else round(float(b), 6))


def held_out_index():
    """Names, run keys and floors of every held-out set; read from the frozen set modules."""
    sys.path.insert(0, HERE)
    import eval_sets8 as E8
    names, runs, floors = set(), set(), set()
    for nm, pv in E8.HOLD + E8.FRESH:
        names.add(nm); runs.add(E8.key(pv))
    for nm, fl in E8.FLOOR_EVAL:
        names.add("floor_eval:" + nm); floors.add(_norm_floor(fl))
    try:
        import eval_sets9 as E9
        for nm, pv in E9.RUNS9:
            names.add(nm); runs.add(E8.key(pv))
    except ImportError:
        pass
    try:
        import eval_sets10 as E10
        for nm, pv, fl in E10.FLOOR_EVAL10:
            names.add(nm); runs.add(E8.key(pv)); floors.add(_norm_floor(fl))
    except ImportError:
        pass
    return names, runs, floors


def assert_practice(set_name, episodes=()):
    """Raise HeldOutError if a set is held out by name or if any episode (name, pv[, floor]) matches a held-out run or floor.
    Called by every randomization and tuning entry point in this module."""
    up = str(set_name).upper()
    if up in HELD_OUT_NAMES or any(h in up.replace(",", "+").split("+") for h in HELD_OUT_NAMES):
        raise HeldOutError(f"{set_name} is a held-out set: no randomization or tuning on it (one-shot validation only on Craig's say-so)")
    sys.path.insert(0, HERE)
    import eval_sets8 as E8
    names, runs, floors = held_out_index()
    for ep in episodes:
        nm, pv = ep[0], ep[1]
        fl = ep[2] if len(ep) > 2 else None
        if nm in names or E8.key(pv) in runs:
            raise HeldOutError(f"episode {nm} {pv} is a held-out run")
        if fl is not None and _norm_floor(fl) in floors:
            raise HeldOutError(f"episode {nm} floor {fl} is a held-out floor")
    return True


def practice_episodes():
    """The practice sets: ROBUST + TUNE on the level floor, and FLOOR_TUNE x seed0. (group, name, pv, floor)."""
    sys.path.insert(0, HERE)
    import eval_sets8 as E8
    eps = [("robust", n, dict(pv), None) for n, pv in E8.ROBUST] + [("tune", n, dict(pv), None) for n, pv in E8.TUNE]
    eps += [("floor:" + f, "seed0", dict(seed=0), fl) for f, fl in E8.FLOOR_TUNE]
    assert_practice("PRACTICE", [(n, pv, fl) for _, n, pv, fl in eps])
    return eps


def draw_randomization(set_name, ep_name, seed=20261211):
    """Deterministic per-episode draw (refuses held-out sets)."""
    assert_practice(set_name)
    h = int(hashlib.sha256(f"{seed}:{set_name}:{ep_name}".encode()).hexdigest()[:12], 16)
    rng = random.Random(h)
    return {k: round(rng.uniform(*v), 4) for k, v in DR_RANGES.items()}


def apply_randomization(r, draw, pad_geoms=None):
    """Apply one draw to a Robot (MjModel + servo strength). Latency: returns the command delay for sensors.CMD_DELAY_S."""
    import mujoco
    m = r.m
    m.geom_friction[:, 0] *= draw["friction"]
    m.body_mass[1:] *= draw["mass"]
    m.body_inertia[1:] *= draw["mass"]
    r.stall = r.stall * draw["motor"]
    for g in (pad_geoms or []):
        m.geom_solref[g, 0] = max(PAD["min_timeconst_s"], m.geom_solref[g, 0] / math.sqrt(draw["pad_k"]))
    mujoco.mj_setConst(m, r.d)
    return draw["cmd_delay_s"]


# ============================================================================== 6  hand tendon (gated, inactive)
# docs/mechanical/HANDS.md line 114 (section 8 item 3): "Sheath friction and hysteresis are not modeled (firmware/NOTES.md)".
HAND_TENDON = dict(
    active=False, reason="no MuJoCo hand sim exists (gate); do not invent one",
    sheath_mu=(0.05, 0.10),      # UHMWPE line in a PTFE sheath, ESTIMATE (sim/torque_budget_realistic.py MU_SHEATH, JAD-101)
    wrap_deg=(410.0, 515.0),     # total sheath bend chest-to-finger, neutral / worst arm pose, ESTIMATE (JAD-101 WRAP_NOM / WRAP_WORST)
    line_E_gpa=(30.0, 60.0),     # effective braided UHMWPE modulus, ESTIMATE (JAD-101 LINE_E_GPA)
    hysteresis_n=None,           # TBD (bench, for the fabricator)
)


def hand_sim_exists():
    return any(os.path.exists(os.path.join(HERE, f)) for f in ("hand_sim.py", "hand_model.py"))


def tendon_tip_force(spool_n, wrap_rad, mu):
    """Capstan law: fingertip-side tension = spool tension x exp(-mu x wrap) (pulling). Pure function, no sim."""
    return spool_n * math.exp(-mu * wrap_rad)


def tendon_stretch_mm(tension_n, k_n_per_mm):
    """Series tendon + sheath stretch (lost spool travel) at a tension."""
    return tension_n / k_n_per_mm


def install_hand_tendon(r):
    if not (HAND_TENDON["active"] and hand_sim_exists()):
        raise NotImplementedError("upgrade 6 is gated: " + HAND_TENDON["reason"])


# ============================================================================== MJCF conversion (1, 2, 4, 7)
DEFAULT_CFG = dict(friction=True, floor=FLOOR_SURFACE, friction_overrides=None, soft=True, kneel_pad=True, joint_loss=True)


def convert(xml_in, n, xml_out, cfg=None):
    cfg = dict(DEFAULT_CFG, **(cfg or {}))
    tree = ET.parse(xml_in)
    rt = tree.getroot()
    meta = json.load(open(xml_in.replace(".xml", ".meta.json")))
    rsu = meta.get("ankle") == "rsu_j6248p"
    rep = dict(friction={}, soft={}, kneel_pad=[], joint_loss={})
    for gm in rt.iter("geom"):
        nm = gm.get("name", "")
        if nm == "floor":
            if cfg["friction"]:
                gm.set("friction", f"{FLOOR_GEOM_MU} {TORSIONAL} {ROLLING}")
            continue
        if gm.get("contype") == "0":
            continue
        s = surface_of(nm)
        if cfg["friction"]:
            mu = friction_for(s, cfg["floor"], cfg["friction_overrides"])
            gm.set("friction", f"{mu:.6g} {TORSIONAL} {ROLLING}")
            rep["friction"][s] = mu
        if cfg["soft"] and s in ("shin", "forearm"):
            hy = float(gm.get("size").split()[1])
            sr, si, K = soft_contact(n, hy, measured=MEASURED_PAD.get(f"{s}_skin"))
            gm.set("solref", sr); gm.set("solimp", si)
            rep["soft"][s] = dict(solref=sr, solimp=si, K_n_per_m=round(K))
    if cfg["kneel_pad"] and n in KNEEL_PAD_SIZES:
        bodies = {b.get("name"): b for b in rt.iter("body")}
        for side in "LR":
            L_m = -float(bodies[f"{side}_ankle"].get("pos").split()[2])
            sh = bodies[f"{side}_shank"]
            for k, (x, z, hx, hy, hz) in enumerate(kneel_pads(n)):
                A = (2 * hy / 1000) * (2 * hz / 1000)
                tc, K = contact_timeconst(PAD["E_mpa"], A, KNEEL_PAD["thickness_mm"] / 1000)
                if MEASURED_PAD.get("kneel_pad"):
                    K = float(MEASURED_PAD["kneel_pad"]["K_n_per_m"]); tc = max(PAD["min_timeconst_s"], PAD["alpha"] / math.sqrt(K))
                mass = KNEEL_PAD["density_g_cm3"] * (2 * hx) * (2 * hy) * (2 * hz) / 1000.0 / 1000.0
                mu = friction_for("kneel_pad", cfg["floor"], cfg["friction_overrides"])
                e = ET.Element("geom", dict(name=f"{side}_kneel_pad{k}", type="box", size=f"{hx / 1000:.6g} {hy / 1000:.6g} {hz / 1000:.6g}",
                                            pos=f"{x / 1000:.6g} 0 {-L_m + z / 1000:.6g}", mass=f"{mass:.6g}",
                                            friction=f"{mu:.6g} {TORSIONAL} {ROLLING}", solref=f"{tc:.6g} {PAD['dampratio']:.6g}",
                                            solimp=f"0.9 0.95 {PAD['bottom_out'] * KNEEL_PAD['thickness_mm'] / 1000:.6g} 0.5 2",
                                            rgba="0.9 0.5 0.2 0.8"))
                sh.append(e)
                if side == "L":
                    rep["kneel_pad"].append(dict(geom=f"*_kneel_pad{k}", pos_mm=[round(x, 1), round(z, 1)], half_mm=[hx, hy, hz],
                                                 mass_g=round(mass * 1000, 1), solref=e.get("solref"), K_n_per_m=round(K)))
    if cfg["joint_loss"]:
        stall = {a["joint"]: a["stall_nm"] for a in meta["actuators"]}
        servo = {a["joint"]: a["servo"] for a in meta["actuators"]}
        for j in rt.iter("joint"):
            L = loss_for(j.get("name", ""), stall.get(j.get("name"), 0.0), rsu)
            if L:
                j.set("frictionloss", f"{L['frictionloss']:.6g}")
                srv = servo.get(j.get("name"))
                ja = reflected_armature(srv) if srv in ("MX-64AT", "XM540-W270-T") else None
                if ja and float(j.get("armature", "0") or 0) == 0.0:
                    j.set("armature", f"{ja:.6g}")          # upgrade 3: JAD-101 rotor inertia x ratio^2 (hips; knees / ankles already carry it)
                    L = dict(L, armature=ja)
                rep["joint_loss"][j.get("name")] = {k: round(v, 6) for k, v in L.items()}
        for a in rt.iter("motor"):
            jn = a.get("joint", "")
            if jn in rep["joint_loss"]:       # room for the passive viscous term added outside the servo clip (install)
                s_ = stall[jn] * 1.25
                a.set("ctrlrange", f"{-s_:.6g} {s_:.6g}")
    tree.write(xml_out)
    meta["fidelity"] = dict(cfg=cfg, report=rep, rsu=rsu, motor_placeholder=load_torque_budget() is None,
                            doc="docs/sim/SIM_FIDELITY_UPGRADES.md", sources=FRICTION_SOURCE)
    json.dump(meta, open(xml_out.replace(".xml", ".meta.json"), "w"), indent=1, default=str)
    return meta["fidelity"]


# ============================================================================== Robot side (3, 4)
def apply_controller_caps(r, mm):
    """Craig 6:14 PM PT pick 2: the controller sees the motor model's real caps. In place (the walker, the torque layer and the
    servo law hold r.stall / r.w0 by reference): stall -> the curve torque at zero speed (MX-64AT 2.75, XM540 8.33, AK45-10 7.0 N m;
    actuators JAD-101 has no curve for keep their rating), no-load speed -> the curve's (never raised). kp / kv are the servos'
    own registers and stay. Returns {joint: (old, new)} for the report."""
    cap = mm.curve(np.zeros(len(r.names)))
    rep = {}
    for i, jn in enumerate(r.names):
        if mm.tb[i]:
            if cap[i] < r.stall[i] - 1e-9:
                rep[jn] = (float(r.stall[i]), float(cap[i]))
                r.stall[i] = cap[i]
            r.w0[i] = min(float(r.w0[i]), float(mm.tb[i][0]["w_nl"](mm.tb[i][1])))
    mm.stall = r.stall
    return rep


def install(r, motor=True, joint_loss=True, ctrl_caps=False):
    """Wrap robot r's servo law (call after the runner's own servo install): backlash dead band and viscous loss on knees /
    hips (and the RSU ankle), and the motor model clip + winding temperature."""
    rsu = r.meta.get("ankle") == "rsu_j6248p"
    visc = np.zeros(len(r.names))
    if joint_loss:
        bl = np.array(r.backlash, float)
        for i, jn in enumerate(r.names):
            L = loss_for(jn, float(r.stall[i]), rsu)
            if L:
                bl[i] = max(bl[i], L["backlash_rad"])
                visc[i] = L["damping"]
        r.backlash = bl
    mm = MotorModel([a["servo"] for a in r.acts], r.stall, r.w0) if motor else None
    r.motor_model = mm
    r.ctrl_caps = apply_controller_caps(r, mm) if (mm is not None and ctrl_caps) else {}
    inner = r.servo_tau
    dt = r.m.opt.timestep

    def servo_tau(q_ref, qd_ref=None):
        out = np.array(inner(q_ref, qd_ref), dtype=float)
        qd = r.d.qvel[r.vadr]
        new = out
        if mm is not None:
            mm.stall = r.stall
            lim = np.where(out * qd > 0, mm.limit(qd), r.stall * mm.derate())     # braking: rated stall (as harness.py)
            src = out
            if ctrl_caps and getattr(r, "tau_cmd", None) is not None:
                # the runner's own line (stall x (1 - |qd| / w0)) is more conservative than the published graph: re-clip the
                # unclipped command to the graph so the plant follows the motor model, not the line
                src = np.asarray(r.tau_cmd, float)
                lim = np.where(src * qd > 0, mm.limit(qd), r.stall * mm.derate())
            new = np.clip(src, -lim, lim)
            mm.update(new, qd, dt)
        new = new - visc * qd
        if hasattr(r, "tau_net"):
            r.tau_net = r.tau_net + (new - out)
        return new
    r.servo_tau = servo_tau
    return r


# ============================================================================== practice runner (before / after / re-tune)
PASS8_WORK = os.environ.get("PASS8_WORK", "/workspace/jad74p8/work")
PASS8_MODELS = os.environ.get("PASS8_MODELS", "/workspace/walkctl/models8")
FID_MODELS = os.environ.get("FID_MODELS", "/workspace/jad103/work/models_fid")
RESULTS = os.path.join(HERE, "results", "sim_fidelity_practice.json")
RETUNE_KEYS = ("adm_lim", "adm_tau", "k_xi", "ankle_budget", "hip_d", "e_max")
_PAD_HITS = [0, 0]


def _pick(n):
    PK = json.load(open(os.path.join(HERE, "results", "walk_mode_pass8_results.json")))["picks"]["walk"][n]["A"]
    return dict(g=dict(PK["g"]), p=dict(PK["p"]), kneeT=PK["kneeT"])


def retune_candidates(n, k, seed=20261211):
    """k local perturbations of the pass-8 pick (x U(0.85, 1.15) on RETUNE_KEYS, g.t_min x U(0.95, 1.05)). Practice only."""
    assert_practice("PRACTICE")
    rng = random.Random(seed + SIZES.index(n))
    base = _pick(n)
    out = []
    for i in range(k):
        e = copy.deepcopy(base)
        for kk in RETUNE_KEYS:
            v = e["p"].get(kk)
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                e["p"][kk] = v * rng.uniform(0.85, 1.15)
            elif isinstance(v, list):
                e["p"][kk] = [x * rng.uniform(0.85, 1.15) for x in v]
        e["g"]["t_min"] = e["g"]["t_min"] * rng.uniform(0.95, 1.05)
        out.append(e)
    return out


def _job(a):
    n, variant, grp, name, pv, fl, pick = a
    sys.path.insert(0, HERE)
    sys.path.insert(0, PASS8_WORK)
    import walk8, w3, w4, feas8, sensors          # noqa: E401  (pass-8 runner files)
    import mujoco
    if not hasattr(w3, "_fid_orig"):
        w3._fid_orig = (w3.MODELS, w3.install_servo)
        sensors._fid_delay0 = sensors.CMD_DELAY_S
    w3.MODELS, w3.install_servo = w3._fid_orig
    sensors.CMD_DELAY_S = sensors._fid_delay0
    fid = not variant.startswith("base")
    dr = variant.endswith("_dr")
    caps = variant.startswith("cap")                       # capn / capp / capv (+ _rt): the controller sees the motor model's caps
    padm = variant.startswith("capp") or variant.startswith("fid_pad")
    virt = variant.startswith("capv")                      # nopad model + non-colliding virtual pads (clearance measurement); caps on
    if fid:
        w3.MODELS = os.path.join(FID_MODELS, "virt" if virt else ("pad" if padm else "nopad"))
        def inst(r, _o=w3._fid_orig[1]):
            _o(r); install(r, ctrl_caps=caps)
        w3.install_servo = inst
    _PAD_HITS[0] = _PAD_HITS[1] = 0

    hook = None
    if os.environ.get("FID_HOOK"):                          # "module:Class": Class().attach(r) in pre, .result() into out["hook"]
        import importlib
        hmod, hcls = os.environ["FID_HOOK"].split(":")
        hook = getattr(importlib.import_module(hmod), hcls)()

    def pre(r, e):
        if hook is not None:
            hook.attach(r, e)
        gname = lambda g: mujoco.mj_id2name(r.m, mujoco.mjtObj.mjOBJ_GEOM, g) or ""
        pads = [g for g in range(r.m.ngeom) if "kneel_pad" in gname(g)]
        if dr:
            soft = [g for g in range(r.m.ngeom) if gname(g) != "floor" and surface_of(gname(g)) in ("sole", "toe", "kneel_pad", "shin", "forearm")]
            draw = draw_randomization("PRACTICE", f"{grp}/{name}")
            sensors.CMD_DELAY_S = apply_randomization(r, draw, soft)
        if pads:
            st = r.step
            ps = set(pads)
            fl_id = mujoco.mj_name2id(r.m, mujoco.mjtObj.mjOBJ_GEOM, "floor")
            def step(*aa, **kk):
                st(*aa, **kk)
                d = r.d
                hit = fl = False
                for c in range(d.ncon):
                    g1, g2 = d.contact[c].geom1, d.contact[c].geom2
                    if g1 in ps or g2 in ps:
                        hit = True
                        if g1 == fl_id or g2 == fl_id:
                            fl = True
                            break
                _PAD_HITS[0] += hit
                _PAD_HITS[1] += fl
            r.step = step
    def hw_for(r, e):
        """Planned stance width: the model's, or at least e["stk"]["width_min_m"] after the w_s factor (Craig 7:55 PM PT, stack width)."""
        hw = w4.half_width(r)
        wmin = (e.get("stk") or {}).get("width_min_m")
        if wmin:
            lo, hi = getattr(feas8, "W_S_RANGE", (0.75, 1.1))
            ws = min(max(float(e["g"].get("w_s", 1.0)), lo), hi)
            hw = max(hw, float(wmin) / ws)
        return hw
    fn = lambda r, e: feas8.plan(float(r.com()[2]), hw_for(r, e), e["g"], w4.SCALE[n])
    res = walk8.safe(n, pick or _pick(n), dict(pv), t_end=3.0, steps_fn=fn, floor=tuple(fl) if fl else None, pre=pre)
    out = {k: res.get(k) for k in ("fell", "sp", "v_plan", "clear_mm", "end_tilt_deg", "lim_pct", "err")}
    out["pad_contact_steps"] = _PAD_HITS[0]               # steps with any pad contact (floor, other leg, own body)
    out["pad_floor_steps"] = _PAD_HITS[1]                 # steps with a pad-floor contact
    if hook is not None:
        out["hook"] = hook.result()
    return a[:4], out


def strict(r):
    return (not r["fell"]) and r.get("clear_mm") is not None and r["clear_mm"] >= 20 and (r.get("end_tilt_deg") or 99) <= 10


# model sets: "nopad" = upgrades 1-4 + 7 without the kneel pad (the walking comparison); "pad" = the same plus the kneel
# pad at M, HD-M, L, HD (the approved design; its lower-bay pad is 21-34 mm off the floor standing, see the doc)
MODEL_CFGS = dict(nopad=dict(kneel_pad=False), pad=dict(kneel_pad=True))


def build_models(sizes=SIZES):
    out = {}
    for cname, cfg in MODEL_CFGS.items():
        for n in sizes:
            src = os.path.join(PASS8_MODELS, f"clrfull_{n}", f"unit1_{n}.xml")
            d = os.path.join(FID_MODELS, cname, f"clrfull_{n}")
            os.makedirs(d, exist_ok=True)
            out.setdefault(cname, {})[n] = convert(src, n, os.path.join(d, f"unit1_{n}.xml"), cfg)
    return out


def baseline_rows(path=os.path.join(HERE, "results", "parallel_ankle_sim.json")):
    """'Before': the serial pass-8 practice rows already on main (results/parallel_ankle_sim.json, same runner, same
    models, same practice episodes), so the baseline is not re-run (compute budget). Spot-checked in practice()."""
    d = json.load(open(path))
    return [dict(size=x["size"], variant="base", group=x["group"], run=x["run"],
                 **{k: x.get(k) for k in ("fell", "sp", "v_plan", "clear_mm", "end_tilt_deg", "lim_pct", "err")})
            for x in d["runs"] if x["model"] == "serial"]


def _agg(rows):
    st = [x for x in rows if x["group"] in ("robust", "tune")]
    fl = [x for x in rows if x["group"].startswith("floor:")]
    s0 = [x for x in rows if x["group"] == "robust" and x["run"] == "seed0"]
    return dict(level_strict=sum(map(strict, st)), level_n=len(st), floor_tune_strict=sum(map(strict, fl)), floor_tune_n=len(fl),
                practice_strict=sum(map(strict, st + fl)), practice_n=len(st + fl),
                seed0_speed_m_s=(s0[0]["sp"] if s0 else None), pad_contact_runs=sum(1 for x in rows if x.get("pad_contact_steps")))


def _score(rows):
    return (sum(map(strict, rows)), float(np.mean([0.0 if x["fell"] else float(x["sp"] or 0.0) for x in rows])) if rows else 0.0)


# episodes per variant (compute budget, about 20 runs / min on 2 workers on the shared box): fid = the full practice set;
# fid_dr = the level ROBUST + TUNE runs; fid_pad = the level ROBUST runs at M-HD (the kneel-pad floor-contact check)
VARIANT_EPS = dict(fid=lambda g: True, fid_dr=lambda g: g in ("robust", "tune"), fid_pad=lambda g: g == "robust")


def practice(sizes=SIZES, procs=2, budget_min=30.0, k_cand=2, save=RESULTS, variants=("fid", "fid_dr", "fid_pad"), resume=None):
    """Practice-only before / after / re-tune. Held-out sets are never built here (practice_episodes asserts it)."""
    import time
    from multiprocessing import Pool
    t0 = time.time()
    eps = practice_episodes()
    models = build_models(sizes)
    state = dict(what="Sim fidelity upgrades 1-7, practice sets only (ROBUST + TUNE level walk + stop + 3 s stand; FLOOR_TUNE x seed0), "
                      "pass-8 A picks, serial-ankle models of record. MuJoCo sim ESTIMATES.",
                 doc="docs/sim/SIM_FIDELITY_UPGRADES.md", rule="strict: no fall, end tilt <= 10 deg, clearance >= 20 mm",
                 motor_placeholder=load_torque_budget() is None,
                 models={c: {n: models[c][n]["report"] for n in sizes} for c in models},
                 dr_ranges=DR_RANGES, rows=[], sizes={}, retune={})

    done = set()
    if resume and os.path.exists(resume):
        old = json.load(open(resume))
        state["rows"] = [x for x in old["rows"] if x["variant"] not in ("base",)]
        done = {(x["size"], x["variant"], x["group"], x["run"]) for x in state["rows"]}
        state["resumed_from"] = os.path.basename(resume)

    def dump():
        json.dump(state, open(save, "w"), indent=1, sort_keys=True, default=float)

    def run(jobs, pool):
        out = []
        for a, r in pool.imap_unordered(_job, jobs, chunksize=1):
            row = dict(size=a[0], variant=a[1], group=a[2], run=a[3], **r)
            out.append(row)
            state["rows"].append(row)
            if len(state["rows"]) % 20 == 0:
                dump()
        dump()
        return out

    base = [x for x in baseline_rows() if x["size"] in sizes]
    state["rows"] += base
    state["baseline_source"] = "results/parallel_ankle_sim.json serial rows (not re-run); spot check below"
    with Pool(procs) as pool:
        run([(n, "base_check", "robust", "seed0", dict(seed=0), None, None) for n in sizes if (n, "base_check", "robust", "seed0") not in done], pool)
        spot = [x for x in state["rows"] if x["variant"] == "base_check"]
        state["baseline_spot_check"] = {x["size"]: dict(rerun_sp=x["sp"], stored_sp=next(b["sp"] for b in base if b["size"] == x["size"]
                                        and b["group"] == "robust" and b["run"] == "seed0")) for x in spot}
        jobs = []
        for v in variants:
            for n in sizes:
                if v.startswith("fid_pad") and n not in KNEEL_PAD_SIZES:
                    continue
                jobs += [(n, v, g, nm, pv, fl, None) for g, nm, pv, fl in eps if VARIANT_EPS[v](g) and (n, v, g, nm) not in done]
        run(jobs, pool)
        for n in sizes:
            state["sizes"][n] = {v: _agg([x for x in state["rows"] if x["size"] == n and x["variant"] == v]) for v in ("base",) + tuple(variants)
                                 if any(x["size"] == n and x["variant"] == v for x in state["rows"])}
        state["minutes_eval"] = round((time.time() - t0) / 60, 1)
        dump()
        # re-tune on the upgraded model (fid), practice subset: seeds 0-4 level + FLOOR_TUNE x seed0; bounded by budget_min
        sub = [e for e in eps if e[0].startswith("floor:") or e[1] in ("seed0", "seed1", "seed2")]
        subk = {(g, nm) for g, nm, _, _ in sub}
        best = {}
        for n in sizes:
            rows0 = [x for x in state["rows"] if x["size"] == n and x["variant"] == "fid" and (x["group"], x["run"]) in subk]
            best[n] = (_score(rows0), None, -1)
            state["retune"][n] = [dict(cand="pass-8 pick", strict=best[n][0][0], n=len(rows0), mean_sp=round(best[n][0][1], 4))]
        cands = {n: retune_candidates(n, k_cand) for n in sizes}
        for i in range(k_cand):
            if (time.time() - t0) / 60 > budget_min * 0.8:
                state["retune_stopped"] = f"compute budget: stopped before candidate {i}"
                break
            rr = run([(n, f"cand{i}", g, nm, pv, fl, cands[n][i]) for n in sizes for g, nm, pv, fl in sub], pool)
            for n in sizes:
                sc = _score([x for x in rr if x["size"] == n])
                state["retune"][n].append(dict(cand=i, strict=sc[0], n=len(sub), mean_sp=round(sc[1], 4)))
                if sc > best[n][0]:
                    best[n] = (sc, cands[n][i], i)
            dump()
        run([(n, "fid_rt", g, nm, pv, fl, best[n][1]) for n in sizes if best[n][1] is not None for g, nm, pv, fl in eps], pool)
        for n in sizes:
            st_ = state["sizes"][n]
            if best[n][1] is not None:
                st_["fid_rt"] = _agg([x for x in state["rows"] if x["size"] == n and x["variant"] == "fid_rt"])
                st_["fid_rt"]["cand"] = best[n][2]
                st_["fid_rt"]["pick"] = best[n][1]
            else:
                st_["fid_rt"] = dict(st_["fid"], cand=None, note="no candidate beat the pass-8 pick on the practice subset: pick kept")
    state["minutes"] = round((time.time() - t0) / 60, 1)
    dump()
    return state


# ============================================================================== capped re-tune (Craig 6:14 PM PT pick 2)
CAPS_RESULTS = os.path.join(HERE, "results", "sim_fidelity_caps_practice.json")
RETUNE_KEYS2 = ("adm_lim", "adm_tau", "k_xi", "ankle_budget", "hip_d", "e_max", "freeze", "clear_deg", "heel_deg", "k_adm")


def retune_candidates2(n, k, seed=20261211):
    """k perturbations of the pass-8 pick, practice only. Candidate i: RETUNE_KEYS2 x U(0.8, 1.2) and, because the real caps
    (hip pitch 2.75 N m) make the pass-8 gaits too violent, a slow-down that grows with i: g.t_min x (1 + 0.05 i) x U(0.97, 1.03)
    (longer steps in time, less hip acceleration) and g.L x (1 - 0.03 i) x U(0.97, 1.03) (shorter steps). i = 0 is a pure local move."""
    assert_practice("PRACTICE")
    rng = random.Random(seed + 100 + SIZES.index(n))
    base = _pick(n)
    out = []
    for i in range(k):
        e = copy.deepcopy(base)
        for kk in RETUNE_KEYS2:
            v = e["p"].get(kk)
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                e["p"][kk] = v * rng.uniform(0.8, 1.2)
            elif isinstance(v, list):
                e["p"][kk] = [x * rng.uniform(0.8, 1.2) for x in v]
        e["g"]["t_min"] = min(0.9 * e["g"].get("t_max", 0.42), e["g"]["t_min"] * (1 + 0.05 * i) * rng.uniform(0.97, 1.03))
        e["g"]["L"] = e["g"]["L"] * (1 - 0.03 * i) * rng.uniform(0.97, 1.03)
        out.append(e)
    return out


def practice_caps(sizes=SIZES, procs=2, budget_min=40.0, rounds=5, save=CAPS_RESULTS, resume=None):
    """Stages: A capn (pass-8 picks, caps, no pad) full practice set; B capp (raised pad, collision on) ROBUST level runs;
    C re-tune rounds on capn (8-run practice subset per size); D the winners on the full practice set (capn_rt) and ROBUST (capp_rt).
    Practice sets only; every stage saves as it goes."""
    import time
    from multiprocessing import Pool
    t0 = time.time()
    eps = practice_episodes()
    build_models(sizes)
    state = dict(what="Sim fidelity: controller sees the JAD-101 caps (hip pitch 2.75, hip roll 8.33 N m), lower bay raised, kneel pad at all six sizes; "
                      "practice sets only. MuJoCo sim ESTIMATES.", doc="docs/sim/SIM_FIDELITY_UPGRADES.md", raise_lower_mm=dict(RAISE_LOWER_MM),
                 rows=[], retune={}, picks={}, sizes={})
    done = set()
    if resume and os.path.exists(resume):
        old = json.load(open(resume))
        state.update({k: old[k] for k in ("retune", "picks", "retune_stopped") if k in old})
        state["rows"] = old["rows"]
        done = {(x["size"], x["variant"], x["group"], x["run"]) for x in state["rows"]}

    def dump():
        json.dump(state, open(save, "w"), indent=1, sort_keys=True, default=float)

    def run(jobs, pool):
        jobs = [j for j in jobs if (j[0], j[1], j[2], j[3]) not in done]
        out = []
        for a, r in pool.imap_unordered(_job, jobs, chunksize=1):
            row = dict(size=a[0], variant=a[1], group=a[2], run=a[3], **r)
            out.append(row); state["rows"].append(row); done.add((a[0], a[1], a[2], a[3]))
            if len(state["rows"]) % 12 == 0:
                dump()
        dump()
        return out

    sub = [e for e in eps if (e[0].startswith("floor:") and e[1] == "seed0" and e[0][6:] in ("up0.75", "down0.75", "tilt0.75", "mu0.45", "mu0.35"))
           or e[1] in ("seed0", "seed1", "seed2")]
    subk = {(g, nm) for g, nm, _, _ in sub}
    robust = [e for e in eps if e[0] == "robust"]
    mins = lambda: (time.time() - t0) / 60
    with Pool(procs) as pool:
        run([(n, "capn", g, nm, pv, fl, None) for n in sizes for g, nm, pv, fl in eps], pool)
        state["minutes_A"] = round(mins(), 1)
        run([(n, "capp", g, nm, pv, fl, None) for n in sizes for g, nm, pv, fl in robust], pool)
        state["minutes_B"] = round(mins(), 1)
        cands = {n: retune_candidates2(n, rounds) for n in sizes}
        screen = [e for e in sub if e[1] in ("seed0", "seed1") and e[0] == "robust"]
        base_sub = {}
        for n in sizes:
            rows0 = [x for x in state["rows"] if x["size"] == n and x["variant"] == "capn" and (x["group"], x["run"]) in subk]
            base_sub[n] = _score(rows0)
            state["retune"][n] = [dict(cand="pass-8 pick", strict=base_sub[n][0], n=len(rows0), mean_sp=round(base_sub[n][1], 4))]
        # C1: screen every candidate on seeds 0 and 1 (level), 4 candidates per batch, until the budget
        i = 0
        while i < rounds:
            if mins() > budget_min * 0.45:
                state["retune_stopped"] = f"compute budget: screened {i} of {rounds} candidates"
                break
            for ii in range(i, min(i + 4, rounds)):
                run([(n, f"capn_s{ii}", g, nm, pv, fl, cands[n][ii]) for n in sizes for g, nm, pv, fl in screen], pool)
            i += 4
        nscr = min(i, rounds)
        # C2: the two best screened candidates per size on the full 8-run practice subset (the screened runs are reused)
        best = {n: (base_sub[n], None, -1) for n in sizes}
        top = {}
        for n in sizes:
            sc = []
            for ii in range(nscr):
                R_ = [x for x in state["rows"] if x["size"] == n and x["variant"] == f"capn_s{ii}"]
                sc.append((_score(R_), ii))
            sc.sort(reverse=True)
            top[n] = [ii for _, ii in sc[:2]]
            for sc_, ii in sc:
                state["retune"][n].append(dict(cand=ii, screen_strict=sc_[0], screen_n=len(screen), mean_sp=round(sc_[1], 4)))
        run([(n, f"capn_s{ii}", g, nm, pv, fl, cands[n][ii]) for n in sizes for ii in top[n] for g, nm, pv, fl in sub], pool)
        for n in sizes:
            for ii in top[n]:
                sc = _score([x for x in state["rows"] if x["size"] == n and x["variant"] == f"capn_s{ii}" and (x["group"], x["run"]) in subk])
                state["retune"][n].append(dict(cand=ii, strict=sc[0], n=len(sub), mean_sp=round(sc[1], 4)))
                if sc > best[n][0]:
                    best[n] = (sc, cands[n][ii], ii)
        dump()
        state["minutes_C"] = round(mins(), 1)
        for n in sizes:
            state["picks"][n] = dict(cand=best[n][2], pick=best[n][1])
        run([(n, "capn_rt", g, nm, pv, fl, best[n][1]) for n in sizes if best[n][1] is not None for g, nm, pv, fl in eps], pool)
        run([(n, "capp_rt", g, nm, pv, fl, best[n][1]) for n in sizes if best[n][1] is not None for g, nm, pv, fl in robust], pool)
    state["minutes"] = round(mins(), 1)
    dump()
    return state


def _perturb(base, rng, lo, hi, tmin_f, l_f):
    e = copy.deepcopy(base)
    for kk in RETUNE_KEYS2:
        v = e["p"].get(kk)
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            e["p"][kk] = v * rng.uniform(lo, hi)
        elif isinstance(v, list):
            e["p"][kk] = [x * rng.uniform(lo, hi) for x in v]
    e["g"]["t_min"] = min(0.9 * e["g"].get("t_max", 0.42), e["g"]["t_min"] * rng.uniform(*tmin_f))
    e["g"]["L"] = e["g"]["L"] * rng.uniform(*l_f)
    return e


def search_caps(resume, save, sizes=SIZES, procs=2, rounds=3, n_new=8, budget_min=28.0):
    """Wider capped re-tune (practice only), continuing sim_fidelity_caps_practice.json: per round and size, n_new/2 wide candidates
    (RETUNE_KEYS2 x U(0.75, 1.25), g.t_min x U(1.0, 1.6), g.L x U(0.55, 1.0)) and n_new/2 local moves around the size's current best
    (x U(0.92, 1.08)); screen on seeds 0-2 (level); the two best screens run the 8-run practice subset; a candidate becomes the size's
    best only if it beats it on that subset. Winners get the full practice set (capn_rt2) and the ROBUST runs with the pad (capp_rt2)."""
    import time
    from multiprocessing import Pool
    t0 = time.time()
    st = json.load(open(resume))
    eps = practice_episodes()
    build_models(sizes)
    done = {(x["size"], x["variant"], x["group"], x["run"]) for x in st["rows"]}
    sub = [e for e in eps if (e[0].startswith("floor:") and e[1] == "seed0" and e[0][6:] in ("up0.75", "down0.75", "tilt0.75", "mu0.45", "mu0.35"))
           or e[1] in ("seed0", "seed1", "seed2")]
    subk = {(g, nm) for g, nm, _, _ in sub}
    screen = [e for e in sub if e[0] == "robust"]
    robust = [e for e in eps if e[0] == "robust"]
    mins = lambda: (time.time() - t0) / 60

    def dump():
        json.dump(st, open(save, "w"), indent=1, sort_keys=True, default=float)

    def run(jobs, pool):
        jobs = [j for j in jobs if (j[0], j[1], j[2], j[3]) not in done]
        for a, r in pool.imap_unordered(_job, jobs, chunksize=1):
            st["rows"].append(dict(size=a[0], variant=a[1], group=a[2], run=a[3], **r))
            done.add((a[0], a[1], a[2], a[3]))
            if len(st["rows"]) % 12 == 0:
                dump()
        dump()

    score = lambda n, v, keys: _score([x for x in st["rows"] if x["size"] == n and x["variant"] == v and (x["group"], x["run"]) in keys])
    best, bestpick = {}, {}
    for n in sizes:
        b = st["picks"].get(n, {})
        bestpick[n] = b.get("pick") or _pick(n)
        v = f"capn_s{b['cand']}" if b.get("cand", -1) >= 0 else "capn"
        best[n] = score(n, v, subk)
    st.setdefault("search2", {})
    with Pool(procs) as pool:
        for rd in range(rounds):
            if mins() > budget_min * 0.8:
                st["search2_stopped"] = f"compute budget: stopped before round {rd}"
                break
            cs = {}
            for n in sizes:
                rng = random.Random(20261211 + 1000 * (rd + 1) + SIZES.index(n))
                base = _pick(n)
                cs[n] = [_perturb(base, rng, 0.75, 1.25, (1.0, 1.6), (0.55, 1.0)) for _ in range(n_new // 2)] + \
                        [_perturb(bestpick[n], rng, 0.92, 1.08, (0.96, 1.04), (0.96, 1.04)) for _ in range(n_new - n_new // 2)]
            run([(n, f"capn2_r{rd}c{k}", g, nm, pv, fl, cs[n][k]) for n in sizes for k in range(n_new) for g, nm, pv, fl in screen], pool)
            top = {}
            for n in sizes:
                sc = sorted(((score(n, f"capn2_r{rd}c{k}", subk), k) for k in range(n_new)), reverse=True)
                top[n] = [k for _, k in sc[:2]]
            run([(n, f"capn2_r{rd}c{k}", g, nm, pv, fl, cs[n][k]) for n in sizes for k in top[n] for g, nm, pv, fl in sub], pool)
            for n in sizes:
                for k in top[n]:
                    sc = score(n, f"capn2_r{rd}c{k}", subk)
                    st["search2"].setdefault(n, []).append(dict(round=rd, cand=k, strict=sc[0], n=len(sub), mean_sp=round(sc[1], 4)))
                    if sc > best[n]:
                        best[n], bestpick[n] = sc, cs[n][k]
                        st["picks"][n] = dict(cand=f"r{rd}c{k}", pick=bestpick[n])
            dump()
        st["minutes_search2"] = round(mins(), 1)
        run([(n, "capn_rt2", g, nm, pv, fl, bestpick[n]) for n in sizes for g, nm, pv, fl in eps], pool)
        run([(n, "capp_rt2", g, nm, pv, fl, bestpick[n]) for n in sizes for g, nm, pv, fl in robust], pool)
    st["minutes2"] = round(mins(), 1)
    dump()
    return st


if __name__ == "__main__":
    if "--convert" in sys.argv:
        i = sys.argv.index("--convert")
        print(json.dumps(convert(sys.argv[i + 1], sys.argv[i + 2], sys.argv[i + 3]), default=str)[:2000])
    elif "--search-caps" in sys.argv:
        a = sys.argv
        bud = float(a[a.index("--budget-min") + 1]) if "--budget-min" in a else 28.0
        rd = int(a[a.index("--rounds") + 1]) if "--rounds" in a else 3
        search_caps(os.environ["FID_RESUME"], os.environ.get("FID_RESULTS", CAPS_RESULTS), rounds=rd, budget_min=bud)
    elif "--practice-caps" in sys.argv:
        a = sys.argv
        bud = float(a[a.index("--budget-min") + 1]) if "--budget-min" in a else 40.0
        rd = int(a[a.index("--rounds") + 1]) if "--rounds" in a else 5
        s_ = practice_caps(procs=2, budget_min=bud, rounds=rd, save=os.environ.get("FID_RESULTS", CAPS_RESULTS), resume=os.environ.get("FID_RESUME"))
        print(json.dumps(s_["retune"]))
    elif "--practice" in sys.argv:
        a = sys.argv
        sz = a[a.index("--sizes") + 1].split(",") if "--sizes" in a else SIZES
        procs = int(a[a.index("--procs") + 1]) if "--procs" in a else 2
        bud = float(a[a.index("--budget-min") + 1]) if "--budget-min" in a else 30.0
        kc = int(a[a.index("--cands") + 1]) if "--cands" in a else 2
        out = os.environ.get("FID_RESULTS", RESULTS)
        s = practice(sz, procs=min(procs, 2), budget_min=bud, k_cand=kc, save=out, resume=os.environ.get("FID_RESUME"),
                     variants=tuple(os.environ.get("FID_VARIANTS", "fid,fid_dr,fid_pad").split(",")))
        print(json.dumps({n: {v: (x["practice_strict"], x["practice_n"]) for v, x in d.items()} for n, d in s["sizes"].items()}))
