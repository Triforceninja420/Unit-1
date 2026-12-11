"""Evaluation sets for the HD turn fix and walk pass 8 (Jade, 2026-12-11; docs/sim/HD_TURN_FIX.md, docs/sim/WALK_MODE_PASS8.md).

Fixed and committed BEFORE any tuning, so that no search or pick ever sees a held-out run (closes OPEN_FLAGS B21 f):

- ROBUST: seed 0 + the 8 robustness runs of passes 3-7 (seeds 1-4, knee x0.99 / x1.01, friction x0.7, mass +3 %).
  Used in the search loop, as before.
- TUNE: a separate tuning disturbance set, near the held-out conditions but never equal to them (new seeds 7-10,
  mass +4 / +6 %, friction x0.65 / x0.55, knee x0.985 / x1.015, one combined run). Search and picks use ROBUST + TUNE only.
- HOLD: the 6 held-out runs of passes 3-7 (seeds 5, 6, knee x0.98 / x1.02, friction x0.6, mass +5 %). Evaluated once,
  at the end. Never used to pick.
- FRESH: a never-used held-out set: 8 combined draws (sim seed, knee spring, floor friction, added pelvis mass) from
  random.Random(20261211), seed in 100-199, knee 0.97-1.03, friction 0.56-0.78, mass 0-6 %. Written out below as
  constants so the set is frozen; evaluated once, at the end.

Each run is a dict of perturbation keys as in the walk runner: seed (controller noise seed), k (knee spring factor),
mu (floor friction factor), dm (added pelvis mass as a share of the total mass).

FLOOR_TUNE / FLOOR_EVAL (added 1:40 PM PT, before the stabilizer was tuned): intermediate practice floors and the
clean floor-test levels; never overlapping.

TURN pass rule (stricter than passes 3-7, from the HD turn diagnosis): the turn holds, yaws >= 85 deg, keeps >= 20 mm
stage clearance, fits the turn-time bar, AND the robot then stands for TURN_HOLD_S after the last planned step with the
trunk tilt under END_TILT_DEG at the end. The old 1.5 s window let a slow post-turn fall count as a pass.
All results built on these sets are MuJoCo sim ESTIMATES."""
import hashlib
import json
import math
import random

ROBUST = [("seed0", dict(seed=0)), ("seed1", dict(seed=1)), ("seed2", dict(seed=2)), ("seed3", dict(seed=3)), ("seed4", dict(seed=4)),
          ("knee_x0.99", dict(k=0.99)), ("knee_x1.01", dict(k=1.01)), ("friction_x0.7", dict(mu=0.7)), ("mass_+3pct", dict(dm=0.03))]
TUNE = [("seed7", dict(seed=7)), ("seed8", dict(seed=8)), ("seed9", dict(seed=9)),
        ("mass_+4pct", dict(dm=0.04)), ("mass_+6pct", dict(dm=0.06)),
        ("friction_x0.65", dict(mu=0.65)), ("friction_x0.55", dict(mu=0.55)),
        ("knee_x0.985", dict(k=0.985)), ("knee_x1.015", dict(k=1.015)),
        ("seed10_mass_+2pct_friction_x0.75", dict(seed=10, dm=0.02, mu=0.75))]
HOLD = [("seed5", dict(seed=5)), ("seed6", dict(seed=6)), ("knee_x0.98", dict(k=0.98)), ("knee_x1.02", dict(k=1.02)),
        ("friction_x0.6", dict(mu=0.6)), ("mass_+5pct", dict(dm=0.05))]
FRESH_RNG_SEED = 20261211
FRESH = [("fresh1", dict(seed=161, k=0.979, mu=0.624, dm=0.044)), ("fresh2", dict(seed=180, k=0.995, mu=0.741, dm=0.013)),
         ("fresh3", dict(seed=177, k=1.019, mu=0.666, dm=0.055)), ("fresh4", dict(seed=191, k=0.99, mu=0.767, dm=0.03)),
         ("fresh5", dict(seed=118, k=1.025, mu=0.707, dm=0.045)), ("fresh6", dict(seed=138, k=0.986, mu=0.733, dm=0.049)),
         ("fresh7", dict(seed=106, k=0.991, mu=0.726, dm=0.018)), ("fresh8", dict(seed=122, k=1.026, mu=0.591, dm=0.038))]
# Floors (Craig 1:32 PM PT): the stabilizer is tuned on intermediate floors only; the exact floor-test levels of
# docs/sim/FLOOR_GENERALIZATION.md (floor_generalization8.FAMILIES) are a clean evaluation, run once at the end.
# (family, level) as in floor_generalization8.apply_floor: friction = absolute mu, slopes / tilt in degrees.
FLOOR_TUNE = [("up0.25", ("slope_up", 0.25)), ("up0.75", ("slope_up", 0.75)), ("up1.5", ("slope_up", 1.5)),
              ("down0.25", ("slope_down", 0.25)), ("down0.75", ("slope_down", 0.75)), ("down1.5", ("slope_down", 1.5)),
              ("tilt0.25", ("tilt", 0.25)), ("tilt0.75", ("tilt", 0.75)), ("tilt1.5", ("tilt", 1.5)),
              ("mu0.45", ("friction", 0.45)), ("mu0.35", ("friction", 0.35))]
FLOOR_EVAL = [("mu0.5", ("friction", 0.5)), ("mu0.4", ("friction", 0.4)), ("mu0.3", ("friction", 0.3)),
              ("up0.5", ("slope_up", 0.5)), ("up1", ("slope_up", 1.0)), ("down0.5", ("slope_down", 0.5)),
              ("down1", ("slope_down", 1.0)), ("tilt0.5", ("tilt", 0.5)), ("tilt1", ("tilt", 1.0))]
# Randomized-slope training (Craig 2:07 PM PT): every tuning episode of variant B is one ROBUST + TUNE run on a floor
# whose pitch (up / down) and lateral tilt are drawn uniformly from +-range deg (fixed seed per range), friction
# optionally uniform in SLOPE_MU. The +-2 deg range spans the 0.5 / 1 deg FLOOR_EVAL angles: those evaluation episodes
# are unseen, but their angles are in-distribution. FLOOR_EVAL, HOLD and FRESH stay fixed and are never tuned on.
SLOPE_SEED = 20261212
SLOPE_RANGES = (2.0, 3.0, 4.0)
SLOPE_MU = (0.45, 1.0)
TURN_HOLD_S = 3.0
END_TILT_DEG = 10.0
CLEAR_MM = 20.0


def draw_fresh(n=8, seed=FRESH_RNG_SEED):
    """Regenerates FRESH from its RNG seed (the test checks the constants match)."""
    rng = random.Random(seed)
    out = []
    for i in range(n):
        out.append((f"fresh{i + 1}", dict(seed=rng.randint(100, 199), k=round(rng.uniform(0.97, 1.03), 3),
                                          mu=round(rng.uniform(0.56, 0.78), 3), dm=round(rng.uniform(0.0, 0.06), 3))))
    return out


def key(pv):
    """Canonical form of one run, for overlap checks."""
    return tuple(sorted({"seed": 0, "k": 1.0, "mu": 1.0, "dm": 0.0, **pv}.items()))


def digest():
    """sha256 of all four sets, recorded in the results so a later change to a set is visible."""
    s = json.dumps(dict(ROBUST=ROBUST, TUNE=TUNE, HOLD=HOLD, FRESH=FRESH, TURN_HOLD_S=TURN_HOLD_S, END_TILT_DEG=END_TILT_DEG,
                        FLOOR_TUNE=FLOOR_TUNE, FLOOR_EVAL=FLOOR_EVAL, SLOPE_SEED=SLOPE_SEED, SLOPE_RANGES=SLOPE_RANGES,
                        SLOPE_MU=SLOPE_MU), sort_keys=True)
    return hashlib.sha256(s.encode()).hexdigest()


def selection_sets():
    """The only runs a search or a pick may use."""
    return ROBUST + TUNE


def validation_sets():
    """Evaluated once, after the pick is frozen."""
    return dict(HOLD=HOLD, FRESH=FRESH)


def slope_episodes(rng_deg, with_mu=True, seed=SLOPE_SEED):
    """One randomized floor per ROBUST + TUNE run: (name, pv, floor) with floor = ("grav2", (pitch_deg, tilt_deg)) or,
    with_mu, a list [("grav2", ...), ("mu_abs", mu)]. pitch > 0 = uphill, tilt > 0 = left side up (as FLOOR_EVAL tilt)."""
    rng = random.Random(seed + int(round(10 * rng_deg)))
    out = []
    for n, pv in selection_sets():
        pi, ti = round(rng.uniform(-rng_deg, rng_deg), 3), round(rng.uniform(-rng_deg, rng_deg), 3)
        mu = round(rng.uniform(*SLOPE_MU), 3)
        fl = [("grav2", (pi, ti))] + ([("mu_abs", mu)] if with_mu else [])
        out.append((f"{n}@p{pi:+.2f}t{ti:+.2f}" + (f"mu{mu:.2f}" if with_mu else ""), pv, fl))
    return out


def gravity_slope(pitch_deg, tilt_deg, g=9.80665):
    """Gravity in the floor frame for a combined pitch / tilt floor (walking is +x, y left), matching
    floor_generalization8.gravity_for for the single-axis cases."""
    a, b = math.radians(pitch_deg), math.radians(tilt_deg)
    v = [-math.sin(a) * math.cos(b), -math.sin(b), -math.cos(a) * math.cos(b)]
    return [g * x for x in v]


def floor_sets():
    """FLOOR_TUNE may be used to tune; FLOOR_EVAL only for the one-shot evaluation."""
    return dict(FLOOR_TUNE=FLOOR_TUNE, FLOOR_EVAL=FLOOR_EVAL)


if __name__ == "__main__":
    print(digest())
    for n, s in (("ROBUST", ROBUST), ("TUNE", TUNE), ("HOLD", HOLD), ("FRESH", FRESH)):
        print(n, len(s), [x[0] for x in s])
