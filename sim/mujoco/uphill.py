"""Uphill 1 deg fix (JAD-99, Jade, Dec 11 2026; docs/sim/UPHILL_FIX.md). Craig's go: 5:03 PM PT Dec 11 2026.

Controller option on top of the pass-8 walks of record (sim/mujoco/dcm_walk.py Walker params, unchanged code):
  slope estimate  the robot stands UP_EST_S after the settle; slope = encoder (flat-foot) pelvis attitude minus the
                  gravity-referenced IMU attitude, averaged (estimate_slope). The IMU bias is calibrated on a level
                  floor at bring-up; RES_BIAS_DEG residual remains. The controller never reads the true slope.
  options (all opt-in, UP_DEFAULT = off = pass 8 exactly):
    up_lean      CoM lean feed-forward: the commanded CoM moves uphill by up_lean x z_c x tan(pitch_hat) (com_off),
                 ramped in over up_ramp s from the start of the pre-walk stand and held through the stop
    up_trunk     trunk pitch forward by up_trunk x pitch_hat
    up_step      step-length adaptation: planned stride x max(UP_STEP_MIN, 1 - up_step x pitch_hat_deg)
    up_stab_gait stabilizer gain during the gait (pass-8 stab_gait) used when |pitch_hat| >= up_dead_deg
  Everything switches on only when |pitch_hat| >= up_dead_deg (so the level-floor walk is unchanged).

Practice floors (Craig's data rule: tune only on practice slopes). No earlier set has an uphill 1 deg practice floor:
FLOOR_TUNE has 0.25 / 0.75 / 1.5 deg, FLOOR_EVAL's up1 level (ROBUST runs at 1.0 deg) and FLOOR_EVAL10 are held out,
like HOLD and FRESH. PRACTICE_UP1 (tuning) and PRACTICE_UP1_CHECK (practice check, never searched) are uphill
1.0 deg floors with walk perturbations drawn from random.Random(UP_RNG_SEED): controller seed in 700-799 (disjoint from
0-10, 100-199, 200-299, 300-399 and 500-599 used elsewhere), knee spring x0.975-1.025, friction x0.6-1.0, added
pelvis mass 0-6 %. Floor format as eval_sets8.slope_episodes. All results are MuJoCo sim ESTIMATES."""
import hashlib
import json
import math
import random

import numpy as np

UP_RNG_SEED = 20261219
UP_SEEDS = (700, 800)
UP_DEG = 1.0
N_TUNE, N_CHECK = 12, 12
RES_BIAS_DEG = 0.25      # deg, residual IMU bias after a level-floor calibration, per axis, ESTIMATE
UP_EST_S = 0.3           # s, standing hold after the settle used for the estimate (second half averaged)
UP_STEP_MIN = 0.6
UP_DEFAULT = dict(up_lean=0.0, up_trunk=0.0, up_step=0.0, up_stab_gait=None, up_ramp=0.4, up_dead_deg=0.35)
# The shared pick (JAD-99, chosen on PRACTICE_UP1 only, one setting for all six sizes; docs/sim/UPHILL_FIX.md section 4).
# Superseded as the gain set by UP_PICK_BY_SIZE (Craig 6:42 PM PT: per-size lean for now).
# pitch_hat over-reads a 1.0 deg floor as about 2.1-3.1 deg (the heel pads compress, so the body leans back further than
# the floor), so the gains act on that estimate, not on the true slope; the dead band keeps it off on level floors.
UP_PICK = dict(up_lean=0.5, up_step=0.2, up_trunk=2.0, up_dead_deg=0.8)
# Per-size lean = the gain set used when the plan is enabled (Craig 6:42 PM PT, pick 1). The plan itself stays
# opt-in and OFF by default (pick 2): nothing applies it unless a caller passes opts / calls slope_aware_plan.
# (JAD-99 5:50 PM PT pass; chosen on PRACTICE_UP1 only, N = 12 per size; confirmed once on PRACTICE_UP1_CHECK).
# Only the CoM-lean gain differs: it is knife-edge at S and HD-M (0.75 holds 11 / 12 and 12 / 12 on the tuning floors, 0.5 holds
# 8 / 12 and 1 / 12), while 0.5 is best at HD-S, M and HD. L fails every setting tried and keeps the shared pick.
UP_PICK_BY_SIZE = {s: dict(UP_PICK, up_lean=lean) for s, lean in
                   (("S", 0.75), ("HD-S", 0.5), ("M", 0.5), ("HD-M", 0.75), ("L", 0.5), ("HD", 0.5))}


def draw_practice(seed=UP_RNG_SEED, n=N_TUNE + N_CHECK):
    rng = random.Random(seed)
    seeds = rng.sample(range(*UP_SEEDS), n)
    out = []
    for i in range(n):
        pv = dict(seed=seeds[i], k=round(rng.uniform(0.975, 1.025), 3), mu=round(rng.uniform(0.6, 1.0), 3),
                  dm=round(rng.uniform(0.0, 0.06), 3))
        out.append((f"up1p_{i + 1}", pv, [("grav2", (UP_DEG, 0.0))]))
    return out


_ALL = draw_practice()
PRACTICE_UP1 = _ALL[:N_TUNE]
PRACTICE_UP1_CHECK = _ALL[N_TUNE:]


def digest():
    s = json.dumps(dict(UP_RNG_SEED=UP_RNG_SEED, PRACTICE_UP1=PRACTICE_UP1, PRACTICE_UP1_CHECK=PRACTICE_UP1_CHECK), sort_keys=True)
    return hashlib.sha256(s.encode()).hexdigest()


def estimate_slope(r, q_hold, seconds=UP_EST_S, seed=0, res_bias_deg=RES_BIAS_DEG, noise_deg=None):
    """Hold the stand pose for the given seconds and estimate the floor (pitch, roll) in rad as the difference between
    the encoder (flat-foot kinematic) pelvis attitude and the gravity-referenced IMU attitude, averaged over the hold.
    The IMU model is sensors.py's with its static bias calibrated out on a level floor at bring-up (Jade's call): a
    residual bias uniform in +-res_bias_deg per axis (fixed per seed, ESTIMATE) plus sensors.IMU_NOISE_DEG white noise.
    pitch > 0 = uphill in +x. The true gravity vector is used only by the physics and by the IMU model itself."""
    import mujoco
    import sensors as SN
    from dcm_walk import _grav_frame
    m, d = r.m, r.d
    # Non-invasive: the hold runs on a snapshot of the physics and of the robot's array state, restored afterwards, so the
    # walk that follows starts from exactly the state it would have had without the estimate (the walk's own pre-walk stand,
    # tstart 0.4-0.6 s, is longer than UP_EST_S, so the window fits inside it in time; the plan is applied from t = 0 here).
    d_save = mujoco.MjData(m)
    mujoco.mj_copyData(d_save, m, d)
    arrs = {k: v.copy() for k, v in r.__dict__.items() if isinstance(v, np.ndarray)}
    rng = np.random.default_rng(10_000 + int(seed))
    b = np.radians(rng.uniform(-res_bias_deg, res_bias_deg, 2))
    nz = math.radians(SN.IMU_NOISE_DEG if noise_deg is None else noise_deg)
    te = SN.TiltEstimator(r)
    n = max(1, int(round(seconds / m.opt.timestep)))
    acc = np.zeros(2)
    k = 0
    for i in range(n):
        ff = r.gravity_ff({"L": 0.5, "R": 0.5})
        r.step(q_hold, None, ff)
        if i < n // 2:
            continue                                   # first half: let the hold settle
        e = rng.normal(0.0, nz, 2) + b
        Ri = _grav_frame(m.opt.gravity / np.linalg.norm(m.opt.gravity)) @ d.xmat[1].reshape(3, 3) @ SN._rx(e[0]) @ SN._ry(e[1])
        a_imu = np.array([math.atan2(Ri[2, 1], Ri[2, 2]), math.atan2(-Ri[2, 0], math.hypot(Ri[2, 1], Ri[2, 2]))])
        a_kin = te.kin_tilt(r.encoder_pos(), "L", 0.0)
        acc += a_kin - a_imu
        k += 1
    roll, pitch = acc / max(k, 1)
    mujoco.mj_copyData(d, m, d_save)
    for k_, v_ in arrs.items():
        getattr(r, k_)[...] = v_
    return float(pitch), float(-roll)


def _ramp(t, T):
    s = min(1.0, max(0.0, t / max(T, 1e-6)))
    return s * s * s * (10 - 15 * s + 6 * s * s)


def apply(p, g, pitch_hat, z_c, opts=None):
    """Return (p, g) copies with the slope-aware plan applied for the estimated pitch (rad, > 0 uphill).
    UPHILL ONLY: off below up_dead_deg and for any downhill estimate (a negative pitch would lengthen the steps)."""
    o = dict(UP_DEFAULT, **(opts or {}))
    p, g = dict(p), dict(g)
    if math.degrees(pitch_hat) < o["up_dead_deg"]:
        return p, g
    if o["up_lean"]:
        dx = o["up_lean"] * z_c * math.tan(pitch_hat)
        base = p.get("com_off")
        T = o["up_ramp"]
        p["com_off"] = (lambda t, dx=dx, T=T, base=base: dx * _ramp(t, T) + (base(t) if base else 0.0))
    if o["up_trunk"]:
        tp = p.get("trunk_pitch", 0.0)
        if callable(tp):
            p["trunk_pitch"] = (lambda t, tp=tp, k=o["up_trunk"] * pitch_hat: tp(t) + k)
        else:
            p["trunk_pitch"] = float(tp) + o["up_trunk"] * pitch_hat
    if o["up_step"]:
        f = max(UP_STEP_MIN, 1.0 - o["up_step"] * math.degrees(pitch_hat))
        g["L"] = float(g["L"]) * f
    if o["up_stab_gait"] is not None and p.get("stab"):
        p["stab_gait"] = float(o["up_stab_gait"])
    return p, g


def slope_aware_plan(r, q_hold, p, g, opts=None, seed=0):
    """THE ENTRY POINT for other jobs (e.g. the RSU tuning job). Call after Walker(...).settle() and before the walk:
        p2, g2, est = uphill.slope_aware_plan(robot, q_hold, entry['p'], entry['g'], seed=walk_seed)   # opts=None: per-size UP_PICK_BY_SIZE
        walker.P = dict(dcm_walk.DEFAULT, **p2); steps from feas8.plan(..., g2, ...)
    q_hold = r.q_stand + r.toe_compensation(r.q_stand). Holds the stand UP_EST_S, estimates the floor pitch from the encoder
    attitude minus the gravity-referenced IMU (est = (pitch, roll) rad), then applies the plan: trunk lean, CoM (hip) shift
    uphill and step shortening, all driven by the estimate, none by the true slope.
    IMU CALIBRATION ASSUMPTION (Jade's call): sensors.py gives the IMU a static 1.5 deg bias per axis, larger than the slope.
    The estimate assumes it is calibrated out on a level floor at bring-up, leaving +-RES_BIAS_DEG (0.25 deg, ESTIMATE).
    Without that calibration the estimate is unusable (bench item for the fabricator). Returns copies; inputs untouched."""
    est = estimate_slope(r, q_hold, seed=seed)
    if opts is None:
        opts = UP_PICK_BY_SIZE.get(r.meta.get("size"), UP_PICK)
    p2, g2 = apply(p, g, est[0], float(r.com()[2]), opts)
    return p2, g2, est
