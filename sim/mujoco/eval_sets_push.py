"""Backward-push practice set (Jade, Craig 6:13 PM PT Dec 11 2026, pick 2a of docs/sim/HEEL_STUDY.md): NEW seeds, frozen BEFORE
the first run, for the practice-only backward-push test of sim/mujoco/push_study.py.

This is a PRACTICE set, not a validation set. It is disjoint from every earlier set: the pass-8 sets (seeds 0-10 and the
HOLD / FRESH runs), RUNS9 / STAND_EVAL9 (seeds 200-299), FLOOR_EVAL10 (300-399). STAND_EVAL9 and every other held-out set are
never imported as run sets and never run.

  RUNS_PUSH      10 new perturbation runs: sim seeds drawn without replacement from 400-499, knee spring x0.975-1.025,
                 floor friction 0.55-0.95, added pelvis mass 0-6 % (the RUNS9 recipe), random.Random(RNG_SEED_PUSH).
  PUSH_LEVELS    backward impulse in m/s of body speed (0 = no-push control): 0.0, 0.10, 0.15, 0.20. Direction 180 deg (-x, straight
                 back), 0.1 s long, applied to the pelvis 0.8 s after the last planned landing (the practice push of
                 docs/sim/L_STANDING_ANALYSIS.md, backward only).
  PUSH_EPISODES  RUNS_PUSH x PUSH_LEVELS = 40 episodes per size and heel length.
The seed list and the whole set have sha256 digests that the doc records."""
import hashlib
import json
import math
import random

RNG_SEED_PUSH = 20261214
PUSH_LEVELS = (0.0, 0.10, 0.15, 0.20)
PUSH_DUR_S = 0.1
PUSH_DELAY_S = 0.8
PUSH_ANG_DEG = 180.0
N_RUNS = 10


def draw_runs_push(n=N_RUNS, seed=RNG_SEED_PUSH):
    rng = random.Random(seed)
    seeds = rng.sample(range(400, 500), n)
    out = []
    for i in range(n):
        out.append((f"pr_{i + 1}", dict(seed=seeds[i], k=round(rng.uniform(0.975, 1.025), 3),
                                        mu=round(rng.uniform(0.55, 0.95), 3), dm=round(rng.uniform(0.0, 0.06), 3))))
    return out


RUNS_PUSH = [("pr_1", dict(seed=411, k=1.016, mu=0.574, dm=0.033)),
             ("pr_2", dict(seed=439, k=1.021, mu=0.596, dm=0.037)),
             ("pr_3", dict(seed=443, k=1.021, mu=0.563, dm=0.024)),
             ("pr_4", dict(seed=409, k=1.014, mu=0.618, dm=0.011)),
             ("pr_5", dict(seed=404, k=1.009, mu=0.901, dm=0.031)),
             ("pr_6", dict(seed=430, k=1.006, mu=0.853, dm=0.057)),
             ("pr_7", dict(seed=421, k=1.008, mu=0.777, dm=0.007)),
             ("pr_8", dict(seed=487, k=0.998, mu=0.827, dm=0.044)),
             ("pr_9", dict(seed=410, k=1.018, mu=0.886, dm=0.018)),
             ("pr_10", dict(seed=438, k=1.021, mu=0.933, dm=0.023))]


def push_episodes():
    """(name, perturbation dict, push dict or None) for every run x level; level 0.0 = no push."""
    out = []
    for rn, pv in RUNS_PUSH:
        for dv in PUSH_LEVELS:
            p = None if dv == 0.0 else dict(dv=dv, ang_deg=PUSH_ANG_DEG, dur=PUSH_DUR_S, delay=PUSH_DELAY_S)
            out.append((f"{rn}+back{dv:.2f}", pv, p))
    return out


def push_force(p, mass_kg):
    """Horizontal force (N, world x forward / y left) giving the episode's dv over its duration."""
    a = math.radians(p["ang_deg"])
    f = mass_kg * p["dv"] / p["dur"]
    return [f * math.cos(a), f * math.sin(a)]


def seeds_digest():
    return hashlib.sha256(json.dumps([pv["seed"] for _, pv in RUNS_PUSH]).encode()).hexdigest()


def digest_push():
    s = json.dumps(dict(RNG_SEED_PUSH=RNG_SEED_PUSH, RUNS_PUSH=RUNS_PUSH, PUSH_LEVELS=PUSH_LEVELS, PUSH_EPISODES=push_episodes()),
                   sort_keys=True)
    return hashlib.sha256(s.encode()).hexdigest()
