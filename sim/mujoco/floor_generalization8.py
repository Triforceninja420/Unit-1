"""Floor generalization test (pass 8; docs/sim/FLOOR_GENERALIZATION.md; sim ESTIMATES). Runs each size's walk of
record (tuned controller settings from pass 6 or pass 7, not learned checkpoints) on floors it was never tuned on:

  friction   absolute floor sliding friction mu (baseline floor mu = 1.0; the tuning set saw x0.7, the held-out set x0.6)
  slope_up / slope_down   incline in the walking direction, degrees
  tilt       lateral (cross-slope) tilt, degrees, floor falling to the robot's right
  soft       softer floor contact: floor geom solref time constant (baseline 0.02 s, MuJoCo default)

Slopes and tilts rotate gravity in the floor frame (equivalent to an inclined infinite plane). The controller stays
blind to them: its static feed-forward uses a fixed -9.81 z vector and the runner restores nominal gravity around its
inverse-dynamics call. Every floor level runs the pass-7 tuning set (seed 0 + the 8 PERT8 perturbations) on top of the
floor change; a run passes if it holds with >= 20 mm stage clearance. Speed is the gait4 steady-window CoM speed; a fall
counts as 0 m/s."""
import math

import numpy as np

G = 9.80665
MU0 = 1.0
SOLREF0 = 0.02

FAMILIES = {
    "friction": [("mu0.8", 0.8), ("mu0.6", 0.6), ("mu0.5", 0.5), ("mu0.4", 0.4), ("mu0.3", 0.3)],
    "slope_up": [("up0.5", 0.5), ("up1", 1.0), ("up2", 2.0), ("up4", 4.0), ("up6", 6.0)],
    "slope_down": [("down0.5", 0.5), ("down1", 1.0), ("down2", 2.0), ("down4", 4.0), ("down6", 6.0)],
    "tilt": [("tilt0.5", 0.5), ("tilt1", 1.0), ("tilt2", 2.0), ("tilt4", 4.0), ("tilt6", 6.0)],
    "soft": [("solref0.04", 0.04), ("solref0.08", 0.08)],
}
CLIFF_STEP_DROP = 0.40     # > 40 % speed drop between neighbouring levels
NEAR_ZERO_PASS = 1 / 9     # pass rate at or below this counts as collapsed
OVERFIT_RATIO = 0.50       # speed below 50 % of baseline on any unseen floor


def gravity_for(family, level):
    """Gravity vector in the floor frame. Walking is +x; y is the robot's left."""
    a = math.radians(level)
    if family == "slope_up":
        return np.array([-G * math.sin(a), 0.0, -G * math.cos(a)])
    if family == "slope_down":
        return np.array([G * math.sin(a), 0.0, -G * math.cos(a)])
    if family == "tilt":
        return np.array([0.0, -G * math.sin(a), -G * math.cos(a)])
    return np.array([0.0, 0.0, -G])


def apply_floor(m, floor, floor_id=None):
    """floor: None (baseline) or (family, level). Mutates the MjModel in place. floor_id: floor geom id (looked up by
    name when None)."""
    if not floor:
        return m
    fam, lv = floor
    if fam == "friction":
        # MuJoCo takes the max of the two geoms' friction, so scale every geom (same way as the PERT8 mu runs)
        m.geom_friction[:, 0] *= lv / MU0
    elif fam in ("slope_up", "slope_down", "tilt"):
        m.opt.gravity[:] = gravity_for(fam, lv)
    elif fam == "soft":
        if floor_id is None:
            import mujoco
            floor_id = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, "floor")
        m.geom_solref[floor_id, 0] = lv
    else:
        raise ValueError(fam)
    return m


def summarize(runs, clear_mm=20.0):
    """runs: list of dicts (fell, sp, clear_mm) -> mean speed (falls 0), min speed (pass-7 metric: 0 unless all pass),
    pass count, fall count."""
    ok = [(not r["fell"]) and r.get("clear_mm") is not None and r["clear_mm"] >= clear_mm for r in runs]
    sp = [0.0 if r["fell"] else max(0.0, float(r["sp"])) for r in runs]
    n = sum(ok)
    return dict(mean_m_s=round(float(np.mean(sp)), 4) if sp else 0.0,
                min_m_s=round(min(sp), 4) if (sp and n == len(runs)) else 0.0,
                passed=n, falls=sum(1 for r in runs if r["fell"]), of=len(runs))


def classify(base, levels):
    """base: baseline summary; levels: summaries in increasing severity. -> (label, reason, ratios)."""
    b = base["mean_m_s"]
    ratios = [round(lv["mean_m_s"] / b, 3) if b > 0 else 0.0 for lv in levels]
    prev_v, prev_p = b, base["passed"] / base["of"]
    for i, lv in enumerate(levels):
        v, p = lv["mean_m_s"], lv["passed"] / lv["of"]
        if prev_v > 0 and (prev_v - v) / prev_v > CLIFF_STEP_DROP:
            return "cliff", f"speed drop {100 * (prev_v - v) / prev_v:.0f} % into level {i + 1}", ratios
        if p <= NEAR_ZERO_PASS + 1e-9 and prev_p > 0.5:
            return "cliff", f"pass rate {lv['passed']}/{lv['of']} at level {i + 1}", ratios
        prev_v, prev_p = v, p
    return "graceful", "", ratios


def overfit_flags(base, fam_levels):
    """fam_levels: {family: [(name, summary), ...]} -> list of (family, level name, ratio) below OVERFIT_RATIO."""
    b = base["mean_m_s"]
    out = []
    for fam, lv in fam_levels.items():
        for name, s in lv:
            r = s["mean_m_s"] / b if b > 0 else 0.0
            if r < OVERFIT_RATIO:
                out.append((fam, name, round(r, 3)))
    return out


# ---------------------------------------------------------------- balance fixes (Craig, 12:43 PM PT Dec 11)
# Sim-only controller additions, applied by the floor runner on top of the walk of record (sim ESTIMATES):
#   width   lateral footstep offset x WIDTH_MULT (bigger support polygon)
#   lean    IMU-style gravity estimate -> whole-body lean into the slope / tilt: CoM shifted uphill of the feet by
#           LEAN_GAIN x z_c x tan(estimated slope) in both axes (the walker's whole-body IK is given the shifted pelvis,
#           so the ankles and hips carry it), plus a sagittal torso pitch of TORSO_GAIN x the estimated slope
#   crouch  lower walking CoM (stance knee flexion + CROUCH_KNEE_DEG) and stronger active ankle roll
#           (inversion / eversion): lateral ankle-roll gain x ANK_ROLL_GAIN_MULT, clip ANK_ROLL_LIM_DEG
# The estimate never reads the true slope: it low-passes the pelvis accelerometer specific force (finite-difference
# pelvis acceleration minus gravity, white noise ACC_NOISE), expressed in the floor frame through the walker's attitude.
# Values picked on HD-M seed-0 probes (Jade's call for Craig's review): torso pitch gain 1.0 and an ankle-lean settle
# both made seed-0 walks fall (kept at 0); lean gain 1.5 / 2.0 fell at 1 deg; crouch +6 / +12 deg fell on the level
# floor, +4 held; ankle-roll gain x1.25 / x1.5 with +2 / +4 deg crouch fell on the level floor, so the gain stays x1.0
# and only the clip opens (5 -> 10 deg).
FIXES = {"width": dict(WIDTH_MULT=1.3),
         "lean": dict(LEAN_GAIN=1.0, TORSO_GAIN=0.0, SETTLE_GAIN=0.0, SETTLE_MS=100, LEAN_MAX_DEG=8.0),
         "crouch": dict(CROUCH_KNEE_DEG=4.0, ANK_ROLL_GAIN_MULT=1.0, ANK_ROLL_LIM_DEG=10.0)}
FIX_FAMILIES = ("friction", "slope_up", "slope_down", "tilt")
# standing slope estimate: after the stock 0.3 s settle the stand pose is held 0.1 s more while the accelerometer is
# sampled every 10 ms (tau 0.03 s); the estimate is then frozen for the walk (a walking update with tau 0.3 or 3 s
# read the gait accelerations as 2-9 deg of slope on the level floor in HD-M probes)
ACC_NOISE = 0.05     # m/s^2 rms per sample (estimate, accelerometer class noise)
EST_TAU = 0.3        # s, low-pass time constant


class GravityEstimator:
    """Low-passed accelerometer gravity direction in the floor frame (IMU-style, no knowledge of the true slope).
    update(f_floor, dt): f_floor = measured specific force (a - g) in the floor frame. g_hat = -LPF(f)."""

    def __init__(self, tau=EST_TAU, noise=ACC_NOISE, rng=None):
        self.tau, self.noise, self.rng = tau, noise, rng
        self.f = None

    def update(self, f_floor, dt):
        f = np.asarray(f_floor, float)
        if self.noise and self.rng is not None:
            f = f + self.rng.normal(0.0, self.noise, 3)
        if self.f is None:
            self.f = f.copy()
        else:
            a = dt / (self.tau + dt)
            self.f = self.f + a * (f - self.f)
        return self.g_hat()

    def g_hat(self):
        return -self.f if self.f is not None else np.array([0.0, 0.0, -G])

    def slope(self):
        """(pitch, roll) of gravity in the floor frame, rad: pitch > 0 uphill (gravity pulls back), roll > 0 floor
        falling to the right (gravity pulls right)."""
        g = self.g_hat()
        return math.atan2(-g[0], -g[2]), math.atan2(-g[1], -g[2])


def lean_offset(slope, z_c, gain=1.0, max_deg=8.0):
    """CoM shift (dx, dy) in the floor frame that puts the CoM over the support along gravity: uphill / to the high
    side by gain x z_c x tan(angle), angle clipped to +-max_deg."""
    lim = math.radians(max_deg)
    p, r = (float(np.clip(a, -lim, lim)) for a in slope)
    return np.array([gain * z_c * math.tan(p), gain * z_c * math.tan(r)])


def widen_steps(steps, mult):
    """Copy of a gait4 footstep list with each step's lateral offset to the other foot x mult."""
    out = []
    for s in steps:
        s = dict(s)
        if "dxy" in s:
            s["dxy"] = (s["dxy"][0], s["dxy"][1] * mult)
        out.append(s)
    return out
