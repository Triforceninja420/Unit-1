"""Front-stack raise (Craig 7:20 PM PT, kneel pad option 1): move BOTH front RSU bays up the shank by a per-size amount
so the kneel pads clear the floor in walking. Jade, 2026-12-11. Everything here is a sim / geometry ESTIMATE.

What it does, with no edit to rsu_ankle.py or bom/rsu_shank_frame.py (owned by the RSU branch):
  * raised_chains(n, s)   the two RSU chains of size n with both bay centres z + s (mm, along the shank axis, U frame) and the rod
                          length recomputed from the unchanged lug on the foot (the knee-to-ankle length is NOT changed);
  * raised(n, s)          context manager that swaps rsu_ankle.chains, so rsu_ankle.grid_worst / JGrid / shank_lumps follow;
  * frame_check(n, pts)   the repo's bay keep-outs K1 knee yoke, K2 thigh through knee flexion 0..135 deg, K3 foot and ground,
                          K4 U cross, evaluated at given bay centres (bom/rsu_shank_frame.single_ok, point form);
  * knock_on(n, s)        per-size table row: bay gap, rod length, worst-pose pitch / roll, reach and transmission angle,
                          K1-K4, CoM shift, mass moved.
"""
import contextlib
import math
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import numpy as np                                   # noqa: E402
import rsu_ankle as RA                               # noqa: E402

_CHAINS = RA.chains                                  # the as-drawn front stack (cad/rsu_shank_frame_data.scad, 4 mm cranks)
SIZES = RA.SIZES
OD_MM = 76.0                                         # DM-J6248P-2EC housing OD
# Per-size raise of BOTH bays, mm up the shank (Jade's call for Craig's review, ESTIMATES): the amount at which both kneel pads keep >= 5 mm
# over the floor through the walks that hold up, from the virtual-pad measurement (results/stack_raise_clearance.json); L takes HD's value and
# HD-S takes S's (no held-up gait to measure at HD-S and L). Craig's "about 40 mm" is STACK_RAISE_40_MM; it does not clear (doc, section 2c).
STACK_RAISE_CLEAR_MM = {"S": 94.0, "HD-S": 94.0, "M": 132.0, "HD-M": 64.0, "L": 56.0, "HD": 56.0}   # 7:20 PM PT study (doc 2c)
# Craig 7:55 PM PT (kneel pad option 3): stack as drawn at S, HD-S and M; HD-M, L and HD raised by their clearing amounts;
# the swing knee is capped instead (stack_raise_sim.retune).
STACK_RAISE_MM = {"S": 0.0, "HD-S": 0.0, "M": 0.0, "HD-M": 64.0, "L": 56.0, "HD": 56.0}
STACK_RAISE_40_MM = {n: 40.0 for n in SIZES}
_NS = []


def frame_ns():
    """bom/rsu_shank_frame.py namespace (the repo's K1-K5 keep-out checks)."""
    if not _NS:
        _NS.append(runpy.run_path(os.path.join(ROOT, "bom", "rsu_shank_frame.py"), run_name="rsu_shank_frame_for_stack_raise"))
    return _NS[0]


def raised_chains(n, s, side=1, crank_t=RA.CRANK_T, s_lower_extra=0.0):
    """As-drawn chains with both bay centres s mm higher (lower bay s + s_lower_extra); lug unchanged, so the rod gets longer."""
    out = []
    for k, ch in enumerate(_CHAINS(n, side, crank_t)):
        c = dict(ch)
        c["zc"] = ch["zc"] + s + (s_lower_extra if k == 1 else 0.0)
        lug = (c["a"], c["yl"], -c["c"])
        pin = (c["xc"] + c["d"] * c["rc"], c["yp"], c["zc"])
        c["L"] = math.dist(lug, pin)
        out.append(c)
    return out


@contextlib.contextmanager
def raised(n, s, s_lower_extra=0.0):
    """rsu_ankle.chains returns the raised chains for size n inside the block (grid_worst, JGrid, shank_lumps follow)."""
    saved = RA.chains

    def chains(nn, side=1, crank_t=RA.CRANK_T):
        return raised_chains(nn, s, side, crank_t, s_lower_extra) if nn == n else _CHAINS(nn, side, crank_t)
    RA.chains = chains
    try:
        yield
    finally:
        RA.chains = saved


def bay_gap(n, s=0.0, s_lower_extra=0.0):
    """Centre distance minus the 76 mm OD (bare motors) and minus the 82 mm cradle envelope, mm, between the two bays."""
    up, lo = raised_chains(n, s, 1, RA.CRANK_T, s_lower_extra)
    d = math.hypot(up["xc"] - lo["xc"], up["zc"] - lo["zc"])
    return d - OD_MM, d - (OD_MM + 6.0)


def frame_check(n, pts, knee_max=None):
    """K1 knee yoke, K2 thigh through knee flexion, K3 foot block and ground, K4 U cross for bay centres pts = [(x, z above U)] (mm).
    Same maths as bom/rsu_shank_frame.single_ok (which tabulates a 2 mm grid), evaluated at the given points.
    Returns one dict per point: k1, k3, k4 (bool), k2_max_flex_deg (largest knee flexion with the thigh >= one skin away, capped at
    the approved 135), k2_min_margin_mm (min over 0..135 deg of thigh distance - (bay envelope radius + skin)), k1_margin_mm."""
    ns = frame_ns()
    F = ns["frame"](n)
    CLR, R_ENV, W_ENV, AIR = ns["CLR"], ns["R_ENV"], ns["W_ENV"], ns["AIR"]
    KNEE = ns["KNEE_MAX"] if knee_max is None else knee_max
    _rect_sd, _rot = ns["_rect_sd"], ns["_rot"]
    X = np.array([p[0] for p in pts], float)
    Z = np.array([p[1] for p in pts], float)
    k1m = np.minimum(np.hypot(X, Z - F["zk"]) - (F["rout"] + CLR + R_ENV),
                     _rect_sd(X, Z, -F["h"], F["h"], F["zk"] - F["yjoin"], F["zk"]) - (CLR + R_ENV))
    k4 = np.hypot(X, Z) >= F["r_u"] + CLR + R_ENV
    k3 = np.ones(X.shape, bool)
    r, w = R_ENV + F["skin"], W_ENV + F["skin"]
    for th_d in range(-25, 26, 5):
        for ph_d in range(-25, 26, 5):
            Rm = _rot(math.radians(th_d), math.radians(ph_d)).T
            zr, xr = Rm[2], Rm[0]
            zc = zr[0] * X + zr[2] * Z
            xc = xr[0] * X + xr[2] * Z
            zlow = zc - r * math.hypot(zr[0], zr[2]) - w * abs(zr[1])
            xlo = xc - r * math.hypot(xr[0], xr[2]) - w * abs(xr[1])
            xhi = xc + r * math.hypot(xr[0], xr[2]) + w * abs(xr[1])
            over_foot = (xhi > -F["heel"]) & (xlo < F["fl"] - F["heel"])
            k3 &= ~over_foot | (zlow >= F["z_deck"] - F["h_u"] + CLR)
            if ns["GROUND_PITCH"][0] <= th_d <= ns["GROUND_PITCH"][1]:
                k3 &= zlow >= -F["h_u"] + AIR
    need = R_ENV + F["skin"]
    kmax = np.full(X.shape, float(KNEE))
    alive = np.ones(X.shape, bool)
    margin = np.full(X.shape, 1e9)
    for k in range(0, KNEE + 1):
        t = math.radians(k)
        c, s_ = math.cos(t), math.sin(t)
        tx = F["thigh"][:, 0] * c - F["thigh"][:, 1] * s_
        tz = F["thigh"][:, 0] * s_ + F["thigh"][:, 1] * c + F["zk"]
        dmin = np.hypot(X[:, None] - tx[None, :], Z[:, None] - tz[None, :]).min(axis=1)
        margin = np.minimum(margin, dmin - need)
        hit = alive & (dmin < need)
        kmax[hit] = k - 1
        alive &= ~hit
    return [dict(x=float(X[i]), z=float(Z[i]), k1=bool(k1m[i] >= 0), k1_margin_mm=float(k1m[i]), k2_max_flex_deg=int(kmax[i]),
                 k2_min_margin_mm=float(margin[i]), k3=bool(k3[i]), k4=bool(k4[i]), knee_to_u_mm=float(F["zk"])) for i in range(len(X))]


def knock_on(n, s, s_lower_extra=0.0, robot_kg=None):
    """Everything the raise changes at size n for a raise s of BOTH bays (mm): all ESTIMATES from the repo's own geometry."""
    ns = frame_ns()
    base = _CHAINS(n, 1, RA.CRANK_T)
    with raised(n, s, s_lower_extra):
        C = RA.chains(n, 1, RA.CRANK_T)
        w = RA.grid_worst(n)
        try:
            RA.JGrid(n)
            reach_grid = True
        except ValueError:
            reach_grid = False
        lumps = RA.shank_lumps(n)
    lumps0 = RA.shank_lumps(n)
    req = ns["P"]["option"](n, "J6248P")["req"]
    sw = ns["sweep"](C, req["pitch"], req["roll"], ns["M"])
    sw0 = ns["sweep"](base, req["pitch"], req["roll"], ns["M"])
    g, g0 = bay_gap(n, s, s_lower_extra), bay_gap(n, 0.0)
    fc = frame_check(n, [(c["xc"], c["zc"]) for c in C])
    fc0 = frame_check(n, [(c["xc"], c["zc"]) for c in base])
    m_g = sum(x[1] for x in lumps)
    dmz = sum(x[1] * x[2][1] for x in lumps) - sum(x[1] * x[2][1] for x in lumps0)      # g mm per ankle
    dm = m_g - sum(x[1] for x in lumps0)
    out = dict(size=n, raise_mm=s, lower_extra_mm=s_lower_extra,
               bay_centres=[(c["xc"], c["zc"]) for c in C], gap_bare_mm=g[0], gap_cradle_mm=g[1], gap0_bare_mm=g0[0],
               rod_mm=[c["L"] for c in C], rod0_mm=[c["L"] for c in base],
               pitch_nm=w["pitch_nm"], roll_nm=w["roll_nm"], pitch_rad_s=w["pitch_rad_s"],
               reach=(sw["reached"], sw["poses"]), reach0=(sw0["reached"], sw0["poses"]), jgrid_ok=reach_grid,
               mu_deg=sw["mu"], mu0_deg=sw0["mu"], swing_deg=sw["swing"], use_nm=sw["use"], use0_nm=sw0["use"],
               vp=sw["vp"], vp0=sw0["vp"], w_need=req["w_need"],
               k=[dict(upper_or_lower=("upper", "lower")[i], **fc[i]) for i in range(2)],
               k0=[dict(upper_or_lower=("upper", "lower")[i], **fc0[i]) for i in range(2)],
               knee_to_u_mm=fc[0]["knee_to_u_mm"],
               rsu_mass_per_ankle_g=m_g, rsu_mass_added_per_ankle_g=dm, rsu_dmoment_g_mm=dmz)
    if robot_kg:
        out["com_z_shift_mm"] = 2 * dmz / 1000.0 / robot_kg      # both legs, the bays and rods only (pads are added by the caller)
    return out
