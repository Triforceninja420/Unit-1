"""Floor generalization test helpers (sim/mujoco/floor_generalization8.py, docs/sim/FLOOR_GENERALIZATION.md). No MuJoCo."""
import math
import os
import sys
import types

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "sim", "mujoco"))
import floor_generalization8 as F8  # noqa: E402


def stub():
    return types.SimpleNamespace(geom_friction=np.ones((3, 3)), geom_solref=np.tile([0.02, 1.0], (3, 1)),
                                 opt=types.SimpleNamespace(gravity=np.array([0.0, 0.0, -F8.G])))


def test_gravity_keeps_magnitude_and_direction():
    for fam in ("slope_up", "slope_down", "tilt"):
        for a in (0.5, 2.0, 6.0):
            g = F8.gravity_for(fam, a)
            assert abs(np.linalg.norm(g) - F8.G) < 1e-9
            assert abs(math.degrees(math.acos(-g[2] / F8.G)) - a) < 1e-9
    assert F8.gravity_for("slope_up", 4)[0] < 0 < F8.gravity_for("slope_down", 4)[0]   # uphill pulls back
    assert F8.gravity_for("tilt", 4)[1] < 0                                             # falls to the right


def test_apply_floor():
    m = stub(); F8.apply_floor(m, ("friction", 0.4))
    assert np.allclose(m.geom_friction[:, 0], 0.4) and np.allclose(m.geom_friction[:, 1], 1.0)
    m = stub(); F8.apply_floor(m, ("slope_up", 2.0))
    assert np.allclose(m.opt.gravity, F8.gravity_for("slope_up", 2.0))
    m = stub(); F8.apply_floor(m, ("soft", 0.08), floor_id=0)
    assert m.geom_solref[0, 0] == 0.08 and m.geom_solref[1, 0] == 0.02
    m = stub(); F8.apply_floor(m, None)
    assert np.allclose(m.geom_friction, 1.0)


def test_summarize_falls_count_zero():
    runs = [dict(fell=False, sp=0.3, clear_mm=40.0), dict(fell=True, sp=0.2, clear_mm=50.0),
            dict(fell=False, sp=0.2, clear_mm=10.0)]
    s = F8.summarize(runs)
    assert s["mean_m_s"] == round((0.3 + 0 + 0.2) / 3, 4) and s["passed"] == 1 and s["falls"] == 1 and s["min_m_s"] == 0.0
    s = F8.summarize(runs[:1])
    assert s["min_m_s"] == 0.3 and s["passed"] == 1


def lv(v, p, n=9):
    return dict(mean_m_s=v, passed=p, of=n, falls=n - p, min_m_s=0.0)


def test_classify_and_flags():
    base = lv(0.30, 9)
    assert F8.classify(base, [lv(0.29, 9), lv(0.26, 8), lv(0.22, 7)])[0] == "graceful"
    lab, why, ratios = F8.classify(base, [lv(0.29, 9), lv(0.10, 3)])
    assert lab == "cliff" and "level 2" in why and ratios == [0.967, 0.333]
    assert F8.classify(base, [lv(0.28, 9), lv(0.25, 1)])[0] == "cliff"          # pass rate collapses
    fl = F8.overfit_flags(base, {"tilt": [("tilt2", lv(0.20, 9)), ("tilt4", lv(0.12, 4))]})
    assert fl == [("tilt", "tilt4", 0.4)]
    assert all(len(v) >= 2 for v in F8.FAMILIES.values())
