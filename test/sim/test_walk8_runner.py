"""Pass-8 walk runner files now in the repo (OPEN_FLAGS E96, branch walk-runner-files-2026-12-11).

Checks that sim/mujoco/walk8.py and its chain w3 / w4 / stack / try1 import from the repo (not from a scratch folder),
that sim/mujoco/picks8.json holds the frozen pass-8 picks of results/walk_mode_pass8_results.json, and runs one short
practice walk (S, eval_sets8 ROBUST seed 0, flat floor, 1 process) when MuJoCo and the clrfull models are available.
No held-out set is read or run."""
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MJ = os.path.join(ROOT, "sim", "mujoco")
RUNNER = ("walk8", "w3", "w4", "stack", "try1")


def _real_mujoco():
    """Skip unless the real MuJoCo package is installed. CI installs only pytest and numpy, and once an earlier
    test puts sim/ on sys.path, `import mujoco` finds the sim/mujoco folder as a namespace package, so importorskip
    alone would not skip."""
    mj = pytest.importorskip("mujoco")
    if not hasattr(mj, "mj_rne") or not hasattr(mj, "MjModel"):
        pytest.skip("real MuJoCo not installed (sim/mujoco folder shadowing the package)")
    return mj


def _imp():
    if MJ not in sys.path:
        sys.path.insert(0, MJ)
    import walk8, w3, w4, stack, try1  # noqa: F401,E401
    return dict(walk8=walk8, w3=w3, w4=w4, stack=stack, try1=try1)


def test_runner_files_present_and_import_from_repo():
    _real_mujoco()
    mods = _imp()
    for name in RUNNER:
        assert os.path.dirname(os.path.abspath(mods[name].__file__)) == MJ, (name, mods[name].__file__)
    assert os.path.dirname(os.path.abspath(mods["stack"].DW.__file__)) == MJ
    assert os.path.isfile(os.path.join(MJ, "picks8.json"))


def test_picks8_matches_recorded_pass8_picks():
    pk = json.load(open(os.path.join(MJ, "picks8.json")))
    rec = json.load(open(os.path.join(MJ, "results", "walk_mode_pass8_results.json")))["picks"]
    assert pk["frozen_at"] == rec["frozen_at"]
    assert pk["turn"] == rec["turn"]
    assert set(pk["walk"]) == set(rec["walk"])
    for size, vs in pk["walk"].items():
        assert set(vs) == set(rec["walk"][size]), size
        for v, entry in vs.items():
            stripped = {k: x for k, x in entry.items() if k != "tune_min_flat_speed"}
            assert stripped == rec["walk"][size][v], (size, v)


def _models_dir():
    import w3
    return w3.MODELS


def test_short_practice_walk_runs():
    _real_mujoco()
    mods = _imp()
    walk8, w4 = mods["walk8"], mods["w4"]
    import feas8
    import eval_sets8 as E
    md = _models_dir()
    if not os.path.isfile(os.path.join(md, "clrfull_S", "unit1_S.xml")):
        pytest.skip("clrfull models not on this machine (E96 remainder)")
    pk = json.load(open(os.path.join(MJ, "picks8.json")))
    C = pk["walk"]["S"]["A"]
    e = dict(g=dict(C["g"]), p=dict(C["p"]), kneeT=C["kneeT"])
    fn = lambda r, ee: feas8.plan(float(r.com()[2]), w4.half_width(r), ee["g"], w4.SCALE["S"])
    name, pv = E.ROBUST[0]
    assert name == "seed0"
    res = walk8.safe("S", e, dict(pv), t_end=E.TURN_HOLD_S, steps_fn=fn, ank="clrfull")
    assert "err" not in res, res.get("err")
    assert set(("fell", "sp", "clear_mm", "end_tilt_deg")) <= set(res)
    # recorded practice behaviour of the pass-8 S pick on ROBUST seed 0 (sim ESTIMATE): walks without falling
    assert res["fell"] is False
    assert res["sp"] == pytest.approx(0.4166, abs=0.002)
