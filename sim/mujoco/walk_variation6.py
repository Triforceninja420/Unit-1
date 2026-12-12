"""Walk pass 6 controller variation study (retired/docs/sim/WALK_MODE_PASS6.md): the variant definitions and how each one changes
a pass-5 walk entry (sim ESTIMATES). Baseline: the pass-5 full-skin walks of record
(sim/mujoco/results/walk_mode_pass5_results.json, rated-torque servo model, torque-aware layer sim/mujoco/torque5.py on).

Three families, one knob at a time against the baseline:
  timing  step period (gait4 b_off: T = ln(1 + L/b)/w, so a larger b gives a shorter period; t_min), double support (t_ds),
          swing timing (walker land_ph, swing_shape)
  split   hip-knee sagittal torque split s: hip pitch servo P gain and torque budget (torque5 ef) x s, knee x 1/s
          ('budget_' variants change the torque budget only)
  arm     arm-swing coupling: gain (x the entry's arm_amp_deg) and phase lag (deg of the gait cycle, 2 steps)
Evaluation (per size and variant): seed 0, the 8 robustness perturbations and the 6 held-out perturbations of walk passes
3-5, 14-step walks, 20 mm stage-clearance rule. Results: sim/mujoco/results/walk_mode_pass6_results.json.
"""
import copy

import numpy as np

VARS = {"baseline": {}}
VARS.update({
    "timing:period_x0.77": dict(b_off=1.3), "timing:period_x1.3": dict(b_off=0.77),
    "timing:period_short_tmin-0.02": dict(b_off=1.3, t_min=-0.02),
    "timing:ds+0.02": dict(t_ds=0.02), "timing:ds+0.04": dict(t_ds=0.04),
    "timing:land_ph0.9": dict(land_ph=0.9), "timing:swing_minjerk": dict(swing_shape=0.0),
    "timing:swing_trap0.45": dict(swing_shape=0.45)})
VARS.update({f"timing:period_b{m}": dict(b_off=m) for m in (0.87, 0.93, 1.08, 1.15)})
VARS["timing:tmin-0.01"] = dict(t_min=-0.01)
VARS.update({f"split:s{s}": dict(split=s) for s in (0.6, 0.8, 0.9, 1.1, 1.25, 1.6)})
VARS.update({f"split:budget_s{s}": dict(split_budget=s) for s in (0.7, 1.4)})
VARS.update({f"arm:gain{g}": dict(arm_gain=g) for g in (0.0, 0.5, 0.75, 1.25, 1.5, 2.0)})
VARS.update({f"arm:lag{p}": dict(arm_lag=p) for p in (20, 45, 90, 180, 270, 340)})
FAMILIES = ("timing", "split", "arm")


def family(name):
    return name.split(":")[0]


def apply_var(e, v):
    """A copy of walk entry e (keys g, p, kneeT) with variation v applied; e['arm_lag'] carries the arm phase lag (deg)."""
    e = copy.deepcopy(e)
    g, p = e["g"], e["p"]
    if "b_off" in v:
        g["b_off"] = round(g["b_off"] * v["b_off"], 4)
    if "t_min" in v:
        g["t_min"] = round(max(0.10, g["t_min"] + v["t_min"]), 3)
    if "t_ds" in v:
        g["t_ds"] = round(g["t_ds"] + v["t_ds"], 3)
    for k in ("land_ph", "swing_shape"):
        if k in v:
            p[k] = v[k]
    for key, gain in (("split", True), ("split_budget", False)):
        if key in v:
            s = v[key]
            t = dict(p["tac"])
            if gain:
                k = dict(p.get("kp_mult") or {})
                k["hip_pitch"] = k.get("hip_pitch", 1.0) * s
                k["knee"] = k.get("knee", 1.0) / s
                p["kp_mult"] = k
            t["hip_pitch"] = dict(ef=t["ef"] * s)
            t["knee"] = dict(ef=t["ef"] / s)
            p["tac"] = t
    if "arm_gain" in v:
        p["arm_amp_deg"] = p.get("arm_amp_deg", 0.0) * v["arm_gain"]
    e["arm_lag"] = v.get("arm_lag", 0)
    return e


def lag_seconds(lag_deg, step_period_s):
    """Arm phase lag in seconds: the gait cycle is two steps."""
    return lag_deg / 360.0 * 2.0 * step_period_s


def install_arm_lag(r, lag_s):
    """Delay the shoulder-pitch swing (offset from the stand pose) and its velocity feed-forward by lag_s on a
    harness.Robot-like object (r.step, r.idx, r.q_stand, r.m.opt.timestep)."""
    ii = [r.idx[f"{s}_shoulder_pitch"] for s in "LR"]
    q0 = np.asarray(r.q_stand)[ii].copy()
    n = max(1, int(round(lag_s / r.m.opt.timestep)))
    buf, vbuf = [], []
    inner = r.step

    def step(q_ref, qd_ref=None, tau_ff=None):
        q_ref = np.array(q_ref, float)
        buf.append(q_ref[ii] - q0)
        q_ref[ii] = q0 + (buf[-n - 1] if len(buf) > n else 0.0)
        if qd_ref is not None:
            qd_ref = np.array(qd_ref, float)
            vbuf.append(qd_ref[ii].copy())
            qd_ref[ii] = vbuf[-n - 1] if len(vbuf) > n else 0.0
            if len(vbuf) > n + 2:
                del vbuf[0]
        if len(buf) > n + 2:
            del buf[0]
        inner(q_ref, qd_ref, tau_ff)
    r.step = step
    return r
