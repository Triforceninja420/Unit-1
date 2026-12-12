"""Standing-stability pass (L focus, Craig 4:11 PM PT Dec 11 2026): fresh one-shot evaluation sets, frozen BEFORE any
standing / floor tuning of the next pass (Jade; same procedure as ed3fa39 for eval_sets8).

eval_sets8.FLOOR_EVAL was consumed once by the pass-8 validation (val8b, FLOOR_EVAL x ROBUST). The next one-shot check
uses these instead:
  FLOOR_EVAL9  same nine floor levels as FLOOR_EVAL (mu 0.5/0.4/0.3, up/down/tilt 0.5 and 1 deg) x nine NEW perturbation
               runs (RUNS9: new walk seeds 200-299, knee spring, friction and mass multipliers) = 81 episodes.
  STAND_EVAL9  post-stop push episodes: each RUNS9 run + one push drawn here (horizontal impulse dv 0.08-0.25 m/s of
               body speed, any direction, 0.1 s, 0.6-1.4 s after the last landing) = 18 episodes.
Tuning may use only eval_sets8.ROBUST + TUNE, FLOOR_TUNE, slope_episodes and practice pushes on ROBUST + TUNE. Nothing
in this file is tuned on or inspected run-by-run before the one-shot check."""
import hashlib
import json
import math
import random

import eval_sets8 as E8

RNG_SEED9 = 20261213
FLOOR_LEVELS9 = [lv for _, lv in E8.FLOOR_EVAL]


def draw_runs9(n=9, seed=RNG_SEED9):
    rng = random.Random(seed)
    seeds = rng.sample(range(200, 300), n)
    out = []
    for i in range(n):
        out.append((f"r9_{i + 1}", dict(seed=seeds[i], k=round(rng.uniform(0.975, 1.025), 3),
                                        mu=round(rng.uniform(0.55, 0.95), 3), dm=round(rng.uniform(0.0, 0.06), 3))))
    return out


def draw_pushes9(n=18, seed=RNG_SEED9 + 1):
    rng = random.Random(seed)
    out = []
    for i in range(n):
        out.append(dict(dv=round(rng.uniform(0.08, 0.25), 3), ang_deg=round(rng.uniform(-180.0, 180.0), 1),
                        dur=0.1, delay=round(rng.uniform(0.6, 1.4), 2)))
    return out


RUNS9 = [("r9_1", dict(seed=236, k=0.992, mu=0.634, dm=0.047)), ("r9_2", dict(seed=245, k=0.981, mu=0.554, dm=0.003)),
         ("r9_3", dict(seed=267, k=0.98, mu=0.828, dm=0.053)), ("r9_4", dict(seed=260, k=0.986, mu=0.915, dm=0.002)),
         ("r9_5", dict(seed=275, k=1.014, mu=0.577, dm=0.001)), ("r9_6", dict(seed=299, k=1.016, mu=0.869, dm=0.025)),
         ("r9_7", dict(seed=259, k=0.992, mu=0.641, dm=0.001)), ("r9_8", dict(seed=215, k=0.985, mu=0.634, dm=0.007)),
         ("r9_9", dict(seed=202, k=1.023, mu=0.557, dm=0.004))]
PUSHES9 = [dict(dv=0.096, ang_deg=-56.8, dur=0.1, delay=1.31), dict(dv=0.121, ang_deg=165.3, dur=0.1, delay=1.15),
           dict(dv=0.131, ang_deg=19.6, dur=0.1, delay=1.12), dict(dv=0.084, ang_deg=-137.6, dur=0.1, delay=1.09),
           dict(dv=0.203, ang_deg=25.9, dur=0.1, delay=1.01), dict(dv=0.111, ang_deg=-156.2, dur=0.1, delay=0.68),
           dict(dv=0.085, ang_deg=102.5, dur=0.1, delay=1.39), dict(dv=0.216, ang_deg=-157.8, dur=0.1, delay=1.38),
           dict(dv=0.117, ang_deg=-108.3, dur=0.1, delay=1.11), dict(dv=0.133, ang_deg=142.4, dur=0.1, delay=1.09),
           dict(dv=0.117, ang_deg=-113.2, dur=0.1, delay=1.12), dict(dv=0.089, ang_deg=-70.6, dur=0.1, delay=1.29),
           dict(dv=0.115, ang_deg=67.7, dur=0.1, delay=0.87), dict(dv=0.11, ang_deg=-107.9, dur=0.1, delay=1.16),
           dict(dv=0.149, ang_deg=93.6, dur=0.1, delay=0.7), dict(dv=0.125, ang_deg=-129.3, dur=0.1, delay=0.89),
           dict(dv=0.184, ang_deg=46.2, dur=0.1, delay=1.11), dict(dv=0.203, ang_deg=13.3, dur=0.1, delay=0.87)]

FLOOR_EVAL9 = [(f"{fn}@{rn}", pv, fl) for fn, fl in E8.FLOOR_EVAL for rn, pv in RUNS9]


def stand_eval9():
    P = PUSHES9
    return [(f"{RUNS9[i % len(RUNS9)][0]}+push{i + 1}", RUNS9[i % len(RUNS9)][1], p) for i, p in enumerate(P)]


def push_force(p, mass_kg):
    """Horizontal force (N, world x forward / y left) giving the episode's dv over its duration."""
    a = math.radians(p["ang_deg"])
    f = mass_kg * p["dv"] / p["dur"]
    return [f * math.cos(a), f * math.sin(a)]


def digest9():
    s = json.dumps(dict(RNG_SEED9=RNG_SEED9, RUNS9=RUNS9, FLOOR_EVAL9=FLOOR_EVAL9, STAND_EVAL9=stand_eval9(),
                        END_TILT_DEG=E8.END_TILT_DEG, TURN_HOLD_S=E8.TURN_HOLD_S), sort_keys=True)
    return hashlib.sha256(s.encode()).hexdigest()
