"""Phase 3 sim: results doc is current, budget closes, and key physics stays sane."""
import os
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "sim"))

import budget as B  # noqa: E402
sys.path.insert(0, os.path.join(ROOT, "bom"))
import mass_budget as MB  # noqa: E402
import unit1_sim as S  # noqa: E402


def test_results_doc_is_current():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "sim", "run_sim.py"), "--check"])
    assert r.returncode == 0, "docs/sim/SIM_RESULTS.md is stale: run python sim/run_sim.py"


def test_budget_under_limit_and_matches_spec():
    lo, hi = B.total_kg()
    assert 0 < lo < hi < MB.CAP_KG
    assert round(lo * 1000) == 7254 and round(hi * 1000) == 8950
    assert B.stall_current(12) == 57.4 and round(B.stall_current(6), 1) == 67.5


def test_knee_torque_model():
    # free-body model exceeds the commit-C model; one leg more than two
    for m in (3.24, 7.25, 8.95):
        assert S.knee_torque(m, S.STANCE_FLEX_OLD, 2) > S.knee_torque_C(m, S.STANCE_FLEX_OLD, 2)
        assert S.knee_torque(m, S.STANCE_FLEX, 1) > S.knee_torque(m, S.STANCE_FLEX, 2)
    assert abs(S.knee_torque(3.24, S.STANCE_FLEX_OLD, 2) - 6.60) < 0.01


def test_hold_duty_rule():
    assert S.hold_duty(10.0, 12.24) == 1.0
    assert abs(S.hold_duty(24.48, 12.24) - 0.25) < 1e-9


def test_segments_clear():
    assert all(r["ok"] for r in S.segment_rows())


def test_stance_matches_firmware():
    cfg = open(os.path.join(ROOT, "firmware", "include", "config.h"), encoding="utf-8").read()
    import re
    x = float(re.search(r"STANCE_X_MM\s*=\s*(-?[\d.]+)f", cfg).group(1))
    y = float(re.search(r"STANCE_Y_MM\s*=\s*(-?[\d.]+)f", cfg).group(1))
    assert (-x, -y) == (S.STANCE_X, S.STANCE_Y)
    assert S.STANCE_FLEX <= S.STANCE_CAP_DEG < S.STANCE_FLEX_OLD


def test_knee_fix_passes_at_every_size():
    import variants as V
    for n in V.VARIANTS:
        r = S.variant_rows(n, *V.total_kg(n))
        assert r["flex"] <= 30.0
        for tag in ("lo", "hi"):
            assert r[tag]["knee1"]["stall_margin"] >= 1.5, (n, tag)      # one leg within stall
            assert r[tag]["knee2"]["cont_margin"] >= 1.0, (n, tag)       # two-leg stand is continuous
            assert not r[tag]["mx106_needed"], (n, tag)


def test_knee_spring_assist():
    sp = S.knee_spring(8.8)
    assert abs(sp["assist"] - 0.25 * 12.24) < 1e-9
    assert abs(sp["torque"](S.STANCE_FLEX) - sp["assist"]) < 1e-9
    assert sp["t135"] > sp["t0"] > 0


def test_takeup_springs_cover_every_loop():
    rows = S.takeup_rows()
    assert len(rows) == 8 and all(r["ok"] for r in rows)
    assert max(r["e_pp"] for r in rows) <= S.TAKEUP_STROKE_MM
