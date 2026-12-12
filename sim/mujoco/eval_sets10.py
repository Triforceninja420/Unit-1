"""Fresh frozen floor evaluation set FLOOR_EVAL10 (Jade, Craig 4:26 PM PT Dec 11 2026; docs/sim/STABILIZER_IN_GAIT.md).

eval_sets8.FLOOR_EVAL was consumed by the pass-8 one-shot validation (val8b), and eval_sets9.FLOOR_EVAL9 is reserved
for the standing-stability pass. FLOOR_EVAL10 is a new one-shot floor set, frozen and committed BEFORE the in-gait
stabilizer search, and NEVER run by any controller until Craig asks for the one-shot validation.

Unseen floor conditions, in the spirit of docs/sim/FLOOR_GENERALIZATION.md, drawn from random.Random(RNG_SEED10):
  friction   absolute floor mu 0.32-0.58 (level floor)                                    4 episodes
  up         uphill pitch 0.3-1.4 deg                                                     4
  down       downhill pitch 0.3-1.4 deg                                                   4
  tiltL      lateral tilt, left side up, 0.3-1.4 deg                                      3
  tiltR      lateral tilt, right side up, 0.3-1.4 deg (a direction no earlier set uses)  3
  diag       combined pitch and tilt, each 0.3-1.4 deg, random signs                      6
  combo      pitch and tilt as diag + low friction mu 0.32-0.58                           8
Every angle stays >= 0.05 deg away from the FLOOR_TUNE / FLOOR_EVAL levels (0.25, 0.5, 0.75, 1, 1.5 deg) and every mu
>= 0.01 away from theirs (0.3, 0.35, 0.4, 0.45, 0.5, 0.6, 0.8). Each episode gets its own walk perturbation: controller
seed in 300-399 (disjoint from every earlier set: 0-10, 100-199, 200-299), knee spring x0.975-1.025, added pelvis mass
0-6 %. Floor format as eval_sets8.slope_episodes: [("grav2", (pitch_deg, tilt_deg))] (+ [("mu_abs", mu)]);
pitch > 0 = uphill, tilt > 0 = left side up. 32 episodes per size.
The ±2 deg randomized-slope training of pass 8 variant B spans these angles (in-distribution, unseen episodes); the
variant-A walks of record never trained on slopes. All results built on this set are MuJoCo sim ESTIMATES."""
import hashlib
import json
import os
import random

RNG_SEED10 = 20261215
NAME = "FLOOR_EVAL10"
OLD_DEG = (0.25, 0.5, 0.75, 1.0, 1.5)
OLD_MU = (0.3, 0.35, 0.4, 0.45, 0.5, 0.6, 0.8)
DEG = (0.3, 1.4)
MU = (0.32, 0.58)
PLAN = (("friction", 4), ("up", 4), ("down", 4), ("tiltL", 3), ("tiltR", 3), ("diag", 6), ("combo", 8))
JSON_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "floor_eval10.json")


def _deg(rng):
    while True:
        a = round(rng.uniform(*DEG), 3)
        if all(abs(a - o) >= 0.05 for o in OLD_DEG):
            return a


def _mu(rng):
    while True:
        m = round(rng.uniform(*MU), 3)
        if all(abs(m - o) >= 0.01 for o in OLD_MU):
            return m


def draw_floor_eval10(seed=RNG_SEED10):
    rng = random.Random(seed)
    seeds = rng.sample(range(300, 400), sum(n for _, n in PLAN))
    out = []
    i = 0
    for kind, n in PLAN:
        for j in range(n):
            if kind == "friction":
                fl = [("mu_abs", _mu(rng))]
            elif kind == "up":
                fl = [("grav2", (_deg(rng), 0.0))]
            elif kind == "down":
                fl = [("grav2", (-_deg(rng), 0.0))]
            elif kind == "tiltL":
                fl = [("grav2", (0.0, _deg(rng)))]
            elif kind == "tiltR":
                fl = [("grav2", (0.0, -_deg(rng)))]
            else:
                p = _deg(rng) * rng.choice((-1, 1))
                t = _deg(rng) * rng.choice((-1, 1))
                fl = [("grav2", (p, t))] + ([("mu_abs", _mu(rng))] if kind == "combo" else [])
            pv = dict(seed=seeds[i], k=round(rng.uniform(0.975, 1.025), 3), dm=round(rng.uniform(0.0, 0.06), 3))
            out.append((f"f10_{kind}{j + 1}", pv, fl))
            i += 1
    return out


FLOOR_EVAL10 = draw_floor_eval10()


def as_json(eps=None):
    eps = FLOOR_EVAL10 if eps is None else eps
    return dict(name=NAME, rng_seed=RNG_SEED10, n=len(eps), status="frozen, never run; one-shot validation only when Craig asks",
                note="MuJoCo sim ESTIMATE set definition; floor = list of (grav2, (pitch_deg, tilt_deg)) and/or (mu_abs, mu)",
                episodes=[dict(name=n, pv=pv, floor=[[f, list(v) if isinstance(v, tuple) else v] for f, v in fl]) for n, pv, fl in eps])


def dumps(eps=None):
    return json.dumps(as_json(eps), indent=1, sort_keys=True) + "\n"


def digest10():
    return hashlib.sha256(dumps().encode()).hexdigest()


if __name__ == "__main__":
    with open(JSON_PATH, "w") as f:
        f.write(dumps())
    print(NAME, len(FLOOR_EVAL10), digest10())
