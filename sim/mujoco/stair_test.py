"""Stair test for all six sizes (Jade, 2026-12-11; docs/sim/STAIR_TEST.md; MuJoCo sim ESTIMATES).

Closes the "no stair geometry in the model" gap of docs/sim/SIM_STEP5.md and OPEN_FLAGS A13: a scaled residential stair
flight (up and down) is added to the walk-mode model of a size as extra world geoms, a footstep list that puts the feet on
the treads is run with the pass-8 walk controller of record (picks.walk.<size>.A of results/walk_mode_pass8_results.json,
unchanged: no stair-aware planner, no terrain height in the foot targets), and a strict pass rule scores the run.

Geometry (section GEOMETRY): the IRC residential limits (2021 IRC R311.7.5.1 riser max 7 3/4 in = 196.85 mm, R311.7.5.2 tread
min 10 in = 254 mm) scaled by H / 1740 mm (the Froude factor of docs/mechanical/GAIT_GAP_PROPOSAL.md, 1740 mm = the human
reference height), with the tread never shorter than the sole + a margin. Flight = N_RISERS risers, a long top (up) or
bottom (down) landing, a level run-in at the start.

Footsteps: the pass-8 planner of record (feas8.plan with the pick's own gait genes, n_steps = n_ramp + N_RISERS + 1) walks straight
at the flight with the pick's controller. It is blind to the stairs: no terrain height in the foot targets, no riser-aware
swing, no stride matched to the tread. A control run of the same footsteps on the plain floor (direction "flat") shows what part
of a result is the stairs and what is the short walk.

Pass rule (STRICT, the pass-8 style): no fall (harness fall, or the feet carry < 30 % of the weight for 0.1 s); every tread
1..N is loaded by a foot, both feet end together on the top (up) / bottom (down) landing, and every loaded stance has the whole
sole inside one tread (overhang <= OVERHANG_TOL_MM, no foot loaded on two levels); a 3.0 s stand after the last step; end trunk
tilt <= 10 deg (mean of the last 20 ticks); stage clearance >= 20 mm.

Frozen split (section SETS): PRACTICE (12 variants of rise x, tread margin, friction) may be run and used; HELDOUT (12 other
variants) is frozen by HELDOUT_SHA256 below and is NEVER run or tuned on: run(...) refuses it unless
STAIR_HELDOUT_ONE_SHOT=1 is set in the environment, and a test fails if the held-out constants, the geometry constants or the
rule change.

python3 stair_test.py --size S --dir up --set practice --out x.json [--models-dir /workspace/walkctl/models8] [--jobs 4]
Needs MuJoCo (not in CI) only for the runs; everything above (geometry, sets, digest, scene, rule) imports without it."""
import argparse, hashlib, inspect, json, math, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

# ----------------------------------------------------------------------------------------------------- GEOMETRY
SIZES = ["S", "HD-S", "M", "HD-M", "L", "HD"]
H_MM = {"S": 449.0, "HD-S": 483.0, "M": 516.0, "HD-M": 550.0, "L": 584.0, "HD": 584.0}      # meta H_mm of the walk-mode models
LEG_MM = {"S": 220.0, "HD-S": 236.5, "M": 253.0, "HD-M": 269.5, "L": 286.0, "HD": 286.0}     # 2 x link_mm (thigh + shank)
FOOT_MM = {"S": 68.248, "HD-S": 73.416, "M": 78.432, "HD-M": 83.6, "L": 88.768, "HD": 88.768}  # meta foot_length_mm
SCALE = {"S": 1.0, "HD-S": 1.075, "M": 1.15, "HD-M": 1.225, "L": 1.3, "HD": 1.3}
H_HUMAN_MM = 1740.0
IRC_RISE_MAX_MM = 196.85     # 7 3/4 in, 2021 IRC R311.7.5.1 (max riser height)
IRC_TREAD_MIN_MM = 254.0     # 10 in, 2021 IRC R311.7.5.2 (min tread depth)
N_RISERS = 4                 # risers per flight (Jade's call)
LANDING_FEET = 4.0           # top / bottom landing depth beyond the last riser face, in foot lengths
DEFAULT_MARGIN_MM = 20.0     # tread depth = sole length + margin
OVERHANG_TOL_MM = 1.0
CLEAR_MM = 20.0              # stage clearance, as pass 8
END_TILT_DEG = 10.0
STAND_S = 3.0
LOAD_FRAC = 0.05             # a foot counts as loaded on a level above this share of the weight
WIDTH_M = 1.0                # lateral width of the flight (m)


def scale_factor(size):
    return H_MM[size] / H_HUMAN_MM


def geometry(size, rise_x=1.0, margin_mm=DEFAULT_MARGIN_MM, direction="up"):
    """Per-size stair numbers in mm. rise = IRC max riser x H / 1740 x rise_x; tread = sole length + margin (the IRC tread
    scaled by H / 1740 is shorter than the sole at every size, see tread_scaled_irc_mm)."""
    f = scale_factor(size)
    rise = round(IRC_RISE_MAX_MM * f * rise_x, 1)
    tread = round(FOOT_MM[size] + margin_mm, 1)
    return dict(size=size, dir=direction, n_risers=N_RISERS, rise_mm=rise, tread_mm=tread, tread_scaled_irc_mm=round(IRC_TREAD_MIN_MM * f, 1),
                foot_mm=FOOT_MM[size], rise_over_leg=round(rise / LEG_MM[size], 3), flight_height_mm=round(rise * N_RISERS, 1),
                scale=round(f, 4), rise_x=rise_x, margin_mm=margin_mm)


def human_rise_over_leg():
    """Reference ratio: IRC max riser / human leg length (0.53 H, Winter 1991 segment lengths) - 0.213."""
    return IRC_RISE_MAX_MM / (0.53 * H_HUMAN_MM)


def full_size_geometry(size):
    """Unscaled IRC stair (rise 196.85, tread 254) as an analytic stretch row; never simulated."""
    return dict(size=size, rise_mm=IRC_RISE_MAX_MM, tread_mm=IRC_TREAD_MIN_MM, rise_over_leg=round(IRC_RISE_MAX_MM / LEG_MM[size], 3))


# ----------------------------------------------------------------------------------------------------- SETS
# variant = (name, dict(rise_x, margin_mm, mu)): rise x = multiple of the size's scaled IRC riser, margin = tread depth minus
# sole length (mm), mu = floor + tread sliding friction, absolute (baseline floor 1.0, as floor_generalization8).
PRACTICE = [("p01_nominal", dict(rise_x=1.0, margin_mm=20.0, mu=1.0)),
            ("p02_rise0.5", dict(rise_x=0.5, margin_mm=20.0, mu=1.0)),
            ("p03_rise0.75", dict(rise_x=0.75, margin_mm=20.0, mu=1.0)),
            ("p04_rise1.25", dict(rise_x=1.25, margin_mm=20.0, mu=1.0)),
            ("p05_margin10", dict(rise_x=1.0, margin_mm=10.0, mu=1.0)),
            ("p06_margin30", dict(rise_x=1.0, margin_mm=30.0, mu=1.0)),
            ("p07_margin40", dict(rise_x=1.0, margin_mm=40.0, mu=1.0)),
            ("p08_mu0.7", dict(rise_x=1.0, margin_mm=20.0, mu=0.7)),
            ("p09_mu0.5", dict(rise_x=1.0, margin_mm=20.0, mu=0.5)),
            ("p10_rise0.75_margin30_mu0.7", dict(rise_x=0.75, margin_mm=30.0, mu=0.7)),
            ("p11_rise1.25_margin30_mu0.7", dict(rise_x=1.25, margin_mm=30.0, mu=0.7)),
            ("p12_rise0.5_margin10_mu0.5", dict(rise_x=0.5, margin_mm=10.0, mu=0.5))]
HELDOUT_RNG_SEED = 20261211
# 12 variants drawn once from random.Random(HELDOUT_RNG_SEED): rise_x 0.4-1.5, margin 8-45 mm, mu 0.4-1.0. Written out as
# constants so the set is frozen (draw_heldout() regenerates them, a test checks the constants match). NOT RUN, NOT TUNED ON.
HELDOUT = [("h01", dict(rise_x=0.93, margin_mm=12.0, mu=0.57)), ("h02", dict(rise_x=0.84, margin_mm=23.0, mu=0.89)),
           ("h03", dict(rise_x=0.63, margin_mm=30.0, mu=0.52)), ("h04", dict(rise_x=0.64, margin_mm=35.0, mu=0.6)),
           ("h05", dict(rise_x=1.43, margin_mm=26.0, mu=0.49)), ("h06", dict(rise_x=1.12, margin_mm=40.0, mu=0.45)),
           ("h07", dict(rise_x=0.69, margin_mm=37.0, mu=0.89)), ("h08", dict(rise_x=0.45, margin_mm=18.0, mu=0.89)),
           ("h09", dict(rise_x=1.2, margin_mm=43.0, mu=0.49)), ("h10", dict(rise_x=1.1, margin_mm=14.0, mu=0.69)),
           ("h11", dict(rise_x=0.92, margin_mm=36.0, mu=0.66)), ("h12", dict(rise_x=1.4, margin_mm=16.0, mu=0.6))]
DIRECTIONS = ("up", "down")


def draw_heldout(n=12, seed=HELDOUT_RNG_SEED):
    rng = random.Random(seed)
    return [(f"h{i + 1:02d}", dict(rise_x=round(rng.uniform(0.4, 1.5), 2), margin_mm=float(round(rng.uniform(8.0, 45.0))),
                                  mu=round(rng.uniform(0.4, 1.0), 2))) for i in range(n)]


def key(pv):
    return tuple(sorted(pv.items()))


def digest(sets=None):
    """sha256 over the held-out variants, the directions, the geometry constants and the pass rule."""
    sets = sets if sets is not None else HELDOUT
    s = json.dumps(dict(HELDOUT=sets, DIRECTIONS=DIRECTIONS, H_MM=H_MM, FOOT_MM=FOOT_MM, LEG_MM=LEG_MM, H_HUMAN_MM=H_HUMAN_MM,
                        IRC=[IRC_RISE_MAX_MM, IRC_TREAD_MIN_MM], N_RISERS=N_RISERS, LANDING_FEET=LANDING_FEET,
                        OVERHANG_TOL_MM=OVERHANG_TOL_MM, CLEAR_MM=CLEAR_MM, END_TILT_DEG=END_TILT_DEG, STAND_S=STAND_S,
                        LOAD_FRAC=LOAD_FRAC, RULE=" ".join(inspect.getsource(stair_pass).split())), sort_keys=True)
    return hashlib.sha256(s.encode()).hexdigest()


HELDOUT_SHA256 = "98832c32a4bc08a51bca4b96048a6b49e95ca248ec9491d83e68375f5f95a263"      # frozen at the commit that adds this file; never edit (tests check it)


def variant_sets():
    return dict(practice=PRACTICE, heldout=HELDOUT)


# ----------------------------------------------------------------------------------------------------- RULE
def stair_pass(res):
    """res: one run's dict (fell, end_tilt_deg, clear_mm, levels_visited, top_both, n_risers, overhang_mm, straddle_ticks, stand_s,
    stood). -> dict of the parts + 'strict'. on_treads: every tread 1..N was loaded by a foot, both feet were loaded together on the
    top (up) / bottom (down) landing, and every loaded stance had the whole sole inside one tread (no overhang, no straddle)."""
    parts = dict(
        no_fall=not res.get("fell", True),
        on_treads=(res.get("levels_visited", 0) >= res.get("n_risers", N_RISERS) and bool(res.get("top_both", False))
                   and res.get("overhang_mm", 1e9) <= OVERHANG_TOL_MM and res.get("straddle_ticks", 1) == 0),
        stand_3s=bool(res.get("stood", False)) and res.get("stand_s", 0.0) >= STAND_S - 1e-9,
        end_tilt=res.get("end_tilt_deg", 99.0) <= END_TILT_DEG,
        clearance=res.get("clear_mm") is not None and res["clear_mm"] >= CLEAR_MM)
    parts["strict"] = all(parts.values())
    return parts


def failure_mode(res):
    """One label per run, for the baseline table (the first rule that fails, in the order: fall, climb, tread fit, tilt, clearance)."""
    if res.get("err"):
        return "error"
    if res.get("strict"):
        return "pass"
    if res.get("fell"):
        return "fell on the flight" if res.get("levels_visited", 0) > 0 else "fell at the first riser"
    if res.get("levels_visited", 0) < res.get("n_risers", N_RISERS) or not res.get("top_both"):
        return "did not reach the top (stalled)"
    if res.get("overhang_mm", 0) > OVERHANG_TOL_MM or res.get("straddle_ticks", 0):
        return "foot overhangs a tread"
    if not res.get("end_tilt", True):
        return "end tilt > 10 deg"
    return "stage clearance < 20 mm"


# ----------------------------------------------------------------------------------------------------- SCENE
def levels(g, x_face1, x_end=None):
    """Flight levels: level 0 = the start floor (x < x_face1, z 0); level k = tread k, z = +-k x rise (up / down), x from its
    riser face to the next face (the last level runs LANDING_FEET sole lengths past its face). -> list of dict(k, x0, x1, z)."""
    rise, tread, foot = g["rise_mm"] / 1000.0, g["tread_mm"] / 1000.0, g["foot_mm"] / 1000.0
    sgn = 1.0 if g["dir"] == "up" else -1.0
    out = [dict(k=0, x0=-1e3, x1=x_face1, z=0.0)]
    for k in range(1, g["n_risers"] + 1):
        x0 = x_face1 + (k - 1) * tread
        x1 = x0 + tread if k < g["n_risers"] else max(x0 + tread + LANDING_FEET * foot, x_end or 0.0)
        out.append(dict(k=k, x0=x0, x1=x1, z=sgn * k * rise))
    return out


def scene_geoms(g, x_face1, x_end=None):
    """The box geoms of the flight as dicts (name, pos, half sizes), solid blocks down to a common base. Level 0 is the stock
    floor plane for an up flight; for a down flight it is a platform box (the plane is removed)."""
    lv = levels(g, x_face1, x_end)
    depth = 0.05
    geoms = []
    if g["dir"] == "down":
        base = lv[-1]["z"] - 0.05
        x0 = -0.6
        geoms.append(dict(name="stair_level0", pos=(0.5 * (x0 + lv[0]["x1"]), 0.0, 0.5 * (0.0 + base)),
                          half=(0.5 * (lv[0]["x1"] - x0), 0.5 * WIDTH_M, 0.5 * (0.0 - base))))
    for L in lv[1:]:
        if g["dir"] == "up":
            zlo, zhi = -depth, L["z"]
        else:
            zlo, zhi = lv[-1]["z"] - 0.05, L["z"]
        geoms.append(dict(name=f"stair_level{L['k']}", pos=(0.5 * (L["x0"] + L["x1"]), 0.0, 0.5 * (zlo + zhi)),
                          half=(0.5 * (L["x1"] - L["x0"]), 0.5 * WIDTH_M, 0.5 * (zhi - zlo))))
    return geoms


def scene_xml(xml_text, g, x_face1, x_end=None):
    """Model XML with the flight added (string edit, no MuJoCo needed). Up: the plane 'floor' stays and the treads are boxes on
    it. Down: the plane is replaced by the level-0 platform box. Box geoms use the floor's contype / conaffinity (1 / 2) and
    its friction (the robot geoms are 2 / 1)."""
    import re
    if g["dir"] == "flat":
        return xml_text                      # control: the same footsteps on the plain floor, no flight
    geoms = scene_geoms(g, x_face1, x_end)
    boxes = "".join(
        f'    <geom name="{b["name"]}" type="box" pos="{b["pos"][0]:.6f} {b["pos"][1]:.6f} {b["pos"][2]:.6f}" '
        f'size="{b["half"][0]:.6f} {b["half"][1]:.6f} {b["half"][2]:.6f}" contype="1" conaffinity="2" rgba="0.62 0.55 0.45 1" />\n'
        for b in geoms)
    pat = re.compile(r'(<geom name="floor"[^>]*?/>)')
    mt = pat.search(xml_text)
    if not mt:
        raise ValueError("floor geom not found in the model XML")
    if g["dir"] == "down":
        return xml_text[:mt.start()] + "\n" + boxes.lstrip() + xml_text[mt.end():]
    return xml_text[:mt.end()] + "\n" + boxes + xml_text[mt.end():]


def plan_steps(g, entry, z_c, half_width, c0):
    """Footstep list of the pass-8 planner of record (feas8.plan: stride ramp, energy-aware timing, the pick's v_cap) with its
    steady step length set to the tread depth, so that after the n_ramp ramp steps on the start floor each step lands one tread
    ahead of the other foot (alternating, step-over-step), and the closing step brings the trailing foot to the last tread.
    c0 = start sole-centre x (m). -> (steps for Walker.run (dxy form), x_face1 of riser 1, sole-centre x of every landing)."""
    import feas8
    P = dict(entry["g"])
    nr = max(int(P.get("n_ramp", 4)), 1)
    P["n_steps"] = nr + g["n_risers"] + 1
    steps, info = feas8.plan(z_c, half_width, P, SCALE[g["size"]])
    cs, c = [], c0
    for st in steps:
        c += st["dxy"][0]
        cs.append(c)
    x_face1 = cs[nr] - 0.5 * g["tread_mm"] / 1000.0          # landing nr (0-based) = the centre of tread 1
    return steps, info, x_face1, cs


# ----------------------------------------------------------------------------------------------------- RUNNER (MuJoCo)
def _load_entry(size, results_path=None):
    p = results_path or os.path.join(HERE, "results", "walk_mode_pass8_results.json")
    d = json.load(open(p))
    return d["picks"]["walk"][size]["A"], d


def _make_robot(size, xml, entry, mu=1.0):
    """Robot with the pass-8 walk-mode servo law (rated-torque 'honest' servo, thigh spring, knee spring of the pick, leg D gains,
    torque-aware layer), as the pass-8 runner (walk8 / w3), then the friction factor on every geom."""
    import numpy as np, mujoco
    import harness, dcm_walk as DW
    r = harness.Robot(size, "mid", xml=xml)
    DW.add_thigh_spring(r)
    r._honest = True
    groups = ("hip_yaw", "hip_roll", "hip_pitch", "knee", "ankle_pitch", "ankle_roll")
    ix = [i for i, n in enumerate(r.names) if n[:2] in ("L_", "R_") and any(n.endswith(g_) for g_ in groups)]
    r._hmask = np.zeros(len(r.names)); r._hmask[ix] = 1.0
    r.tau_cmd = np.zeros(len(r.names))
    m = r.m
    r._damp0 = m.dof_damping.copy()
    for i in ix:
        m.dof_damping[r.vadr[i]] = 0.0

    def servo_tau(q_ref, qd_ref=None):
        d = r.d
        q = d.qpos[r.qadr]; qd = d.qvel[r.vadr]
        if qd_ref is None:
            qd_ref = np.zeros_like(q)
        e = q_ref - q
        if r.backlash.any():
            hb = 0.5 * r.backlash; e = e - np.clip(e, -hb, hb)
        ki = r.kp * r.ki_ratio
        r.integ = np.clip(r.integ + e * m.opt.timestep, -0.5 * r.stall / np.maximum(ki, 1e-9), 0.5 * r.stall / np.maximum(ki, 1e-9))
        tau = r.kp * e + ki * r.integ + r.kv * qd_ref + r.tau_ff
        tau = tau - r._hmask * r.kv * qd
        r.tau_cmd = tau.copy()
        motoring = tau * qd > 0
        lim = np.where(motoring, r.stall * np.clip(1 - np.abs(qd) / r.w0, 0, 1), r.stall)
        out = np.clip(tau, -lim, lim)
        r.tau_net = out - (1.0 - r._hmask) * r.kv * qd
        sat = np.abs(out) >= 0.99 * r.stall
        r.sat_run = np.where(sat, r.sat_run + m.opt.timestep, 0)
        r.sat_time = np.maximum(r.sat_time, r.sat_run)
        return out
    r.servo_tau = servo_tau
    for s in "LR":                                     # knee spring of the pick
        j = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, f"{s}_knee")
        m.jnt_stiffness[j] *= (entry["kneeT"] / 0.95) if m.jnt_stiffness[j] > 0 else 0
    DW.set_leg_damping(r, entry["p"].get("kv", {}))
    kpm = entry["p"].get("kp_mult") or {}
    for i, n in enumerate(r.names):
        for g_, f in kpm.items():
            if n[:2] in ("L_", "R_") and n.endswith(g_):
                r.kp[i] *= f
    if entry["p"].get("tac") is not None:
        import torque5
        torque5.install(r, entry["p"]["tac"])
    for i in ix:
        m.dof_damping[r.vadr[i]] = 0.0
    if mu != 1.0:
        m.geom_friction[:, 0] *= mu
    return r


def _foot_extent(m, d, geoms):
    """World x extent (min, max) of the sole collision geoms (AABB of each geom's local box)."""
    import numpy as np
    lo, hi = 1e9, -1e9
    for g_ in geoms:
        c = d.geom_xpos[g_] + d.geom_xmat[g_].reshape(3, 3) @ m.geom_aabb[g_][:3]
        e = np.abs(d.geom_xmat[g_].reshape(3, 3)) @ m.geom_aabb[g_][3:]
        lo, hi = min(lo, c[0] - e[0]), max(hi, c[0] + e[0])
    return lo, hi


def run_one(size, direction, variant, models_dir, results_path=None, workdir="/tmp/stair_test"):
    """One flight. Returns the result dict (see stair_pass)."""
    import numpy as np, mujoco
    import dcm_walk as DW, feas8
    entry, _ = _load_entry(size, results_path)
    src = os.path.join(models_dir, f"clrfull_{size}", f"unit1_{size}.xml")
    # 1. stance geometry on the plain model: foot x extent relative to the ankle origin, foot spacing
    r0 = _make_robot(size, src, entry)
    W0 = DW.Walker(r0, entry["p"]); W0.settle()
    m0, d0 = r0.m, r0.d
    _, _, feet0, _ = r0.stand_kinematics()
    sole = {s: [g_ for b in r0.foot_bodies[s] for g_ in range(m0.ngeom) if m0.geom_bodyid[g_] == b and m0.geom_contype[g_] & 2] for s in "LR"}
    lo, hi = _foot_extent(m0, d0, sole["L"])
    ax = float(feet0["L"][0][0])
    heel_rel, toe_rel = lo - ax, hi - ax
    foot_c_rel = 0.5 * (heel_rel + toe_rel)
    # 2. scene
    g = geometry(size, variant["rise_x"], variant["margin_mm"], direction)       # direction "flat" = control: no flight
    hw0 = abs(float(feet0["L"][0][1]) - float(feet0["R"][0][1]))
    steps, info, x_face1, cs = plan_steps(g, entry, float(r0.com()[2]), hw0, ax + foot_c_rel)
    os.makedirs(workdir, exist_ok=True)
    tag = f"{size}_{direction}_{os.getpid()}"
    d_ = os.path.join(workdir, tag); os.makedirs(d_, exist_ok=True)
    xml = os.path.join(d_, f"unit1_{size}.xml")
    x_end = cs[-1] + 2.0 * g["foot_mm"] / 1000.0
    open(xml, "w").write(scene_xml(open(src).read(), g, x_face1, x_end))
    open(xml.replace(".xml", ".meta.json"), "w").write(open(src.replace(".xml", ".meta.json")).read())
    r = _make_robot(size, xml, entry, mu=variant["mu"])
    m, d = r.m, r.d
    lv = levels(g, x_face1, x_end)
    gid = lambda n: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, n)
    level_of = {0: 0} if direction != "down" else {gid("stair_level0"): 0}      # geom id -> level (up: level 0 = the stock floor plane, id 0)
    for L in (lv[1:] if direction != "flat" else []):
        level_of[gid(f"stair_level{L['k']}")] = L["k"]
    side_of = {b: s for s in "LR" for b in r.foot_bodies[s]}
    sole_ids = {s: [g_ for b in r.foot_bodies[s] for g_ in range(m.ngeom) if m.geom_bodyid[g_] == b and m.geom_contype[g_] & 2] for s in "LR"}
    mg = float(m.body_subtreemass[1]) * 9.80665
    W = DW.Walker(r, entry["p"], seed=0); W.settle()
    # 3. footsteps: planned on the plain model above (same stand pose, so the same numbers)
    t_ss = round(info["T_steady"] - float(entry["g"].get("t_ds", 0.05)), 4)
    # 4. probes
    f6 = np.zeros(6)
    tilts = []
    stage = {s: [g_ for g_ in (gid(f"{s}_stage_gear"), gid(f"{s}_stage_plates")) if g_ >= 0] for s in "LR"}
    other = {}
    for s in "LR":
        o = "R" if s == "L" else "L"
        other[s] = [g_ for g_ in range(m.ngeom) if (mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_BODY, m.geom_bodyid[g_]) or "").startswith(o + "_")
                    and any(k in (mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_BODY, m.geom_bodyid[g_]) or "") for k in ("foot", "toe", "shank", "ankle"))
                    and ((mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, g_) or "").endswith("_struct") or "_col" in (mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, g_) or "")
                         or "_sole_" in (mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, g_) or "") or "_stage_" in (mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, g_) or ""))]
    acc = dict(n=0, clear=1e9, both=set(), seen=set(), over=-1e9, straddle=0, riser_ticks=0, leg_ticks=0, max_level=0, first_riser_t=None, t_first_both=None)
    ft = np.zeros(6)

    def tick(t):
        acc["n"] += 1
        tilts.append(float(r.tilt_deg()))
        load = {s: {} for s in "LR"}
        for i in range(d.ncon):
            c = d.contact[i]
            a, b = c.geom1, c.geom2
            sg, og = (a, b) if a in level_of else ((b, a) if b in level_of else (None, None))
            if sg is None:
                continue
            bd = m.geom_bodyid[og]
            mujoco.mj_contactForce(m, d, i, f6)
            fn = abs(float(f6[0]))
            nz = abs(float(c.frame[2]))
            if bd in side_of:
                if nz >= 0.7:
                    s = side_of[bd]
                    load[s][level_of[sg]] = load[s].get(level_of[sg], 0.0) + fn
                elif fn > 0.5:
                    acc["riser_ticks"] += 1
                    if acc["first_riser_t"] is None:
                        acc["first_riser_t"] = round(t, 3)
            elif fn > 0.5:
                acc["leg_ticks"] += 1                       # shin, knee, pelvis or any non-foot body on the flight
        lv_both = None
        for s in "LR":
            ks = [k for k, f in load[s].items() if f >= LOAD_FRAC * mg]
            if len(ks) > 1:
                acc["straddle"] += 1
            if ks:
                lo_, hi_ = _foot_extent(m, d, sole_ids[s])
                k = max(ks, key=lambda k_: load[s][k_])
                L = lv[k]
                over = max(L["x0"] - lo_, hi_ - L["x1"]) * 1000.0
                acc["over"] = max(acc["over"], over)
        kl = {s: {k for k, f in load[s].items() if f >= LOAD_FRAC * mg} for s in "LR"}
        for k in kl["L"] & kl["R"]:
            acc["both"].add(k)
        acc["seen"] |= kl["L"] | kl["R"]
        if kl["L"] or kl["R"]:
            acc["max_level"] = max(acc["max_level"], max(kl["L"] | kl["R"]))
        if acc["n"] % 4 == 0 and d.qpos[2] > -9 and acc["clear"] > -1e8:
            if d.xmat[1].reshape(3, 3)[2, 2] > math.cos(math.radians(30)):
                for s in "LR":
                    for g1 in stage[s]:
                        for g2 in other[s]:
                            acc["clear"] = min(acc["clear"], mujoco.mj_geomDistance(m, d, g1, g2, 0.2, ft))

    err = None
    try:
        log, fell = W.run(steps, t_start=entry["p"].get("tstart", 0.4), t_end=STAND_S, on_tick=tick)
        ff = np.array(log["ff"]).sum(1)
        lost, run_ = False, 0
        for x in ff < 0.3 * mg:
            run_ = run_ + 1 if x else 0
            if run_ >= 10:
                lost = True
        fell = bool(fell) or lost
        t_end = float(log["t"][-1]) if len(log["t"]) else 0.0
    except Exception as ex:                                   # a numerical blow-up counts as a fall
        import traceback
        if os.environ.get("STAIR_DEBUG"):
            traceback.print_exc()
        fell, err, t_end = True, str(ex)[:160], 0.0
    levels_visited = 0
    while (levels_visited + 1) in acc["seen"]:
        levels_visited += 1
    et = round(float(np.mean(tilts[-20:])) if tilts else 99.0, 1)
    res = dict(size=size, dir=direction, fell=bool(fell), levels_visited=levels_visited, top_both=bool(g["n_risers"] in acc["both"]), n_risers=g["n_risers"], max_level_reached=int(acc["max_level"]),
               overhang_mm=round(acc["over"], 1) if acc["over"] > -1e8 else None, straddle_ticks=int(acc["straddle"]),
               riser_contact_ticks=int(acc["riser_ticks"]), first_riser_contact_s=acc["first_riser_t"], leg_contact_ticks=int(acc["leg_ticks"]),
               end_tilt_deg=et, end_tilt_ok=et <= END_TILT_DEG, clear_mm=round(1000 * acc["clear"], 1) if acc["clear"] < 1e8 else None,
               stand_s=STAND_S if (not fell and t_end > 0) else 0.0, stood=bool(not fell), t_end_s=round(t_end, 2), t_ss=t_ss, rise_mm=g["rise_mm"],
               tread_mm=g["tread_mm"], mu=variant["mu"], swing_lift_mm=round(1000 * entry["p"]["lift"] * SCALE[size], 1))
    if res["overhang_mm"] is None or direction == "flat":
        res["overhang_mm"] = 1e9 if direction != "flat" else None       # no foot ever loaded the flight / no flight in the control
    if err:
        res["err"] = err
    res.update(stair_pass(res))
    if direction == "flat":
        res["strict"] = bool(res["no_fall"] and res["stand_3s"] and res["end_tilt"] and res["clearance"])
    res["mode"] = failure_mode(res) if direction != "flat" else ("pass" if res["strict"] else "fail")
    return res


def _job(a):
    size, direction, name, variant, models_dir, results_path = a
    try:
        r = run_one(size, direction, variant, models_dir, results_path)
    except Exception as ex:
        r = dict(size=size, dir=direction, err=str(ex)[:200], fell=True, strict=False, mode="error")
    r["variant"] = name
    return r


def run_set(set_name, sizes, dirs, models_dir, results_path=None, jobs=4):
    if set_name == "heldout" and os.environ.get("STAIR_HELDOUT_ONE_SHOT") != "1":
        raise SystemExit("heldout is frozen: not run, not tuned on (docs/sim/STAIR_TEST.md). One-shot only with STAIR_HELDOUT_ONE_SHOT=1.")
    if set_name == "heldout" and digest() != HELDOUT_SHA256:
        raise SystemExit("heldout set / geometry / rule no longer match HELDOUT_SHA256")
    vs = variant_sets()[set_name]
    args = [(s, dr, n, v, models_dir, results_path) for s in sizes for dr in dirs if dr != "flat" for n, v in vs]
    if "flat" in dirs or (set_name == "practice" and len(dirs) == 2):          # the control: the same footsteps, no flight (nominal variant)
        args += [(s, "flat", vs[0][0], vs[0][1], models_dir, results_path) for s in sizes]
    if jobs > 1:
        from multiprocessing import Pool
        with Pool(jobs) as P:
            return P.map(_job, args)
    return [_job(a) for a in args]


def summarize(runs):
    out = {}
    for r in runs:
        k = (r["size"], r["dir"])
        o = out.setdefault(f"{k[0]}|{k[1]}", dict(n=0, strict=0, no_fall=0, on_treads=0, stand=0, tilt=0, modes={}, max_level=[]))
        o["n"] += 1
        o["strict"] += int(bool(r.get("strict")))
        o["no_fall"] += int(bool(r.get("no_fall")))
        o["on_treads"] += int(bool(r.get("on_treads")))
        o["stand"] += int(bool(r.get("stand_3s")))
        o["tilt"] += int(bool(r.get("end_tilt")))
        o["modes"][r.get("mode", "?")] = o["modes"].get(r.get("mode", "?"), 0) + 1
        o["max_level"].append(r.get("max_level_reached", 0))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", default="all")
    ap.add_argument("--dir", default="both", choices=["up", "down", "both", "flat"])
    ap.add_argument("--set", default="practice", choices=["practice", "heldout"])
    ap.add_argument("--models-dir", default=os.environ.get("UNIT1_MODELS8", "/workspace/walkctl/models8"))
    ap.add_argument("--results", default=None)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    sizes = SIZES if a.size == "all" else a.size.split(",")
    dirs = DIRECTIONS if a.dir == "both" else (a.dir,)       # "flat" = the control (no flight), practice nominal variant only
    runs = run_set(a.set, sizes, dirs, a.models_dir, a.results, a.jobs)
    pk = a.results or os.path.join(HERE, "results", "walk_mode_pass8_results.json")
    res = dict(what="Stair test baseline (pass-8 walk picks of record, no stair-aware planner); MuJoCo sim ESTIMATES.", set=a.set,
               picks_source="sim/mujoco/results/walk_mode_pass8_results.json (picks.walk.<size>.A, frozen_at %s)" % _load_entry("S", a.results)[1]["picks"]["frozen_at"],
               picks_file_sha256=hashlib.sha256(open(pk, "rb").read()).hexdigest(), models="walk-mode clrfull_<size> models (pass 8, stage-clearance envelope, full silicone body)",
               sets_digest=digest(), geometry={s: geometry(s) for s in SIZES}, full_size_irc={s: full_size_geometry(s) for s in SIZES}, rule=dict(strict="no fall, every tread loaded by a foot with the whole sole on it, both feet on the top / bottom landing, 3.0 s stand, end tilt <= 10 deg, clearance >= 20 mm"),
               summary=summarize(runs), runs=runs)
    if a.out:
        json.dump(res, open(a.out, "w"), indent=1, default=float)
    for k, v in res["summary"].items():
        print(k, v["strict"], "/", v["n"], v["modes"])


if __name__ == "__main__":
    main()
