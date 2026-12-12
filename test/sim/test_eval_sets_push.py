"""Practice backward-push set (sim/mujoco/eval_sets_push.py), frozen before its first run."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "sim", "mujoco"))
import eval_sets8 as E8  # noqa: E402
import eval_sets9 as E9  # noqa: E402
import eval_sets10 as E10  # noqa: E402
import eval_sets_push as P  # noqa: E402

FROZEN_SEEDS_SHA256 = "69eaea244444c0468d3c6fffd29268b54a67dfb226869142979126f5803cf330"
FROZEN_SET_SHA256 = "17f68191f075d1109bce8beddd650e259388e4c2df1f0d766bb5e03d1dca4f4c"


def test_constants_match_draw():
    assert P.draw_runs_push() == P.RUNS_PUSH


def test_seeds_new_and_disjoint_from_every_earlier_set():
    used = E8.ROBUST + E8.TUNE + E8.HOLD + E8.FRESH + E9.RUNS9
    old_seeds = {pv.get("seed", 0) for _, pv in used}
    old_keys = {E8.key(pv) for _, pv in used}
    seeds = [pv["seed"] for _, pv in P.RUNS_PUSH]
    assert len(seeds) == len(set(seeds)) == 10
    assert all(400 <= s < 500 for s in seeds) and not old_seeds & set(seeds)
    assert not old_keys & {E8.key(pv) for _, pv in P.RUNS_PUSH}
    assert not set(seeds) & set(range(300, 400))


def test_episodes_backward_only():
    eps = P.push_episodes()
    assert len(eps) == 40 and len({n for n, _, _ in eps}) == 40
    assert sum(p is None for _, _, p in eps) == 10
    for _, _, p in eps:
        assert p is None or (p["ang_deg"] == 180.0 and p["dv"] in (0.10, 0.15, 0.20) and p["dur"] == 0.1 and p["delay"] == 0.8)
    fx, fy = P.push_force(dict(dv=0.1, ang_deg=180.0, dur=0.1, delay=0.8), 20.0)
    assert abs(fx + 20.0) < 1e-9 and abs(fy) < 1e-9


def test_digests_frozen():
    assert P.seeds_digest() == FROZEN_SEEDS_SHA256
    assert P.digest_push() == FROZEN_SET_SHA256
