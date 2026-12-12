"""Walk pass 7: per-size stride-timing re-search with the robust test in the loop (retired/docs/sim/WALK_MODE_PASS7.md; sim
ESTIMATES). Gene space, mutation and score on top of a walk entry (keys g gait4 planner genes, p walker parameters).

Genes, searched jointly per size:
  step period   gait4 DCM offset b_off (T = ln(1 + L/b)/w: larger b, shorter period) and the period floor t_min
  double support  t_ds (s)
  swing timing  walker land_ph (swing phase at touchdown) and swing_shape (0 = min-jerk, a > 0 trapezoidal velocity)
  step length   gait4 L (m), within LMIN..LMAX x the start stride
Score: every candidate runs seed 0 and the 8 robustness perturbations (rated-torque model, torque-aware layer on); a run
counts only if it holds with >= 20 mm stage clearance. Robust candidates (all 9 runs) rank first, then by the minimum
steady speed over the runs."""
import copy
import math

import numpy as np

RANGES = dict(b_off=(0.010, 0.060), t_min=(0.12, 0.30), t_ds=(0.015, 0.09), land_ph=(0.80, 1.00), swing_shape=(0.0, 0.45))
LMIN, LMAX = 0.75, 1.6       # step length range, x the start stride
GENES = ("b_off", "t_min", "t_ds", "land_ph", "swing_shape", "L")


def genes(e):
    g, p = e["g"], e["p"]
    return dict(b_off=g["b_off"], t_min=g["t_min"], t_ds=g["t_ds"], land_ph=p.get("land_ph", 0.85),
                swing_shape=p.get("swing_shape", 0.0), L=g["L"])


def with_genes(e, x, L0):
    """Copy of e with gene dict x applied (values clipped to RANGES; L to LMIN..LMAX x L0)."""
    e = copy.deepcopy(e)
    g, p = e["g"], e["p"]
    for k in ("b_off", "t_min", "t_ds"):
        if k in x:
            g[k] = round(float(np.clip(x[k], *RANGES[k])), 4)
    for k in ("land_ph", "swing_shape"):
        if k in x:
            p[k] = round(float(np.clip(x[k], *RANGES[k])), 4)
    if "L" in x:
        g["L"] = round(float(np.clip(x["L"], LMIN * L0, LMAX * L0)), 4)
    return e


def mutate(rng, e, L0, rate=0.5):
    """Log-normal steps on b_off and L, Gaussian steps on the rest; at least one gene changes."""
    x = genes(e)
    keys = [k for k in GENES if rng.random() < rate] or [rng.choice(GENES)]
    for k in keys:
        if k in ("b_off", "L"):
            x[k] *= math.exp(rng.gauss(0.0, 0.10 if k == "b_off" else 0.06))
        elif k == "swing_shape":
            x[k] = 0.0 if rng.random() < 0.15 else x[k] + rng.gauss(0.0, 0.06)
        else:
            lo, hi = RANGES[k]
            x[k] += rng.gauss(0.0, 0.08 * (hi - lo))
    return with_genes(e, x, L0)


def score(runs, clear_mm=20.0):
    """runs: list of dicts with fell, sp, clear_mm. -> (score, n_ok, robust, min_speed)."""
    ok = [(not r["fell"]) and r.get("clear_mm") is not None and r["clear_mm"] >= clear_mm for r in runs]
    n = sum(ok)
    robust = n == len(runs)
    v = min(r["sp"] for r in runs) if robust else 0.0
    return (3.0 if robust else 0.0) + n / len(runs) + 4.0 * v, n, robust, v
