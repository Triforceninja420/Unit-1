"""Phase 3 sim: results doc is current, budget closes, and key physics stays sane."""
import os
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "sim"))

import budget as B  # noqa: E402
import unit1_sim as S  # noqa: E402


def test_results_doc_is_current():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "sim", "run_sim.py"), "--check"])
    assert r.returncode == 0, "docs/SIM_RESULTS.md is stale: run python sim/run_sim.py"


def test_budget_under_limit_and_matches_spec():
    lo, hi = B.total_kg()
    assert 0 < lo < hi < 15.0
    assert round(lo * 1000) == 7167 and round(hi * 1000) == 8788
    assert B.stall_current(12) == 57.4 and round(B.stall_current(6), 1) == 67.5


def test_knee_torque_model():
    # free-body model exceeds the commit-C model; one leg more than two
    for m in (3.24, 7.17, 8.79):
        assert S.knee_torque(m, S.STANCE_FLEX, 2) > S.knee_torque_C(m, S.STANCE_FLEX, 2)
        assert S.knee_torque(m, S.STANCE_FLEX, 1) > S.knee_torque(m, S.STANCE_FLEX, 2)
    assert abs(S.knee_torque(3.24, S.STANCE_FLEX, 2) - 6.60) < 0.01


def test_hold_duty_rule():
    assert S.hold_duty(10.0, 12.24) == 1.0
    assert abs(S.hold_duty(24.48, 12.24) - 0.25) < 1e-9


def test_segments_clear():
    assert all(r["ok"] for r in S.segment_rows())
