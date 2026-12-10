"""Intermediate and Challenging tier scripts (sim/mujoco): the baselines carry sources, the scripts compile, the Challenging
gate parks the tier at 3 or more Basic failures, and the report logic scores a synthetic result as the doc says. The
simulation itself needs mujoco (not installed in CI): those tests are skipped there."""
import json
import os
import sys

import pytest

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
SIM = os.path.join(ROOT, "sim", "mujoco")
sys.path.insert(0, SIM)
sys.path.insert(0, os.path.join(ROOT, "bom"))
import baselines as BL  # noqa: E402
import human_reference_values as HR  # noqa: E402


def test_every_baseline_has_a_source_and_unsourced_values_are_tbd():
    for tier in (BL.INTERMEDIATE, BL.CHALLENGING):
        for name, b in tier.items():
            assert b["source"] and b["metric"], name
            if b["value"] is None:
                assert "TBD" in b["source"], name


def test_baselines_agree_with_the_human_reference_values():
    m = HR.knee_moment_summary()
    assert abs(BL.CHALLENGING["run_knee_moment"]["value"] - round(m["running, peak E (2.0-3.5 m/s)"]["median"], 3)) < 1e-9
    assert BL.INTERMEDIATE["squat_depth"]["extra"]["knee_njt_nm_kg"] == HR.SQUAT_KNEE_NJT
    assert BL.INTERMEDIATE["single_leg_stance"]["value"] == HR.UNIPEDAL_EYES_OPEN_18_39_S
    assert BL.INTERMEDIATE["rise_from_squat"]["value"] == HR.STS_YOUNG_MAX_S
    assert BL.INTERMEDIATE["comfortable_walk"]["value"] == 1.36 and BL.BASIC["slow_walk"]["value"] == round(0.7 * 1.36, 2)
    assert BL.CHALLENGING["run_knee_flexion"]["value"] == 85.0 and BL.CHALLENGING["run_knee_flexion"]["extra"]["at_5ms"] == 129.0


def test_scripts_compile():
    for f in ("intermediate_tier.py", "challenging_tier.py"):
        compile(open(os.path.join(SIM, f), encoding="utf-8").read(), f, "exec")


def test_gate_parks_the_challenging_tier_while_basic_fails_three_or_more():
    v = json.load(open(os.path.join(SIM, "results", "basic_verdicts.json")))
    mj = pytest.importorskip("mujoco")
    assert mj is not None
    import challenging_tier as C
    ok, why = C.gate_open()
    assert ok == (v["fails"] < 3) and str(v["fails"]) in why


def test_intermediate_report_scores_a_synthetic_result():
    pytest.importorskip("mujoco")
    import intermediate_tier as I
    meta = dict(H_mm=516.0, total_mass_kg_input=13.68)
    res = dict(size="M", mass_case="mid",
               comfortable_walk=dict(fell=False, completed_steps=10, planned_steps=10, mean_speed_m_s=0.9),
               walking_turn_90=dict(fell=False, achieved_yaw_deg=90.0, planned_duration_s=0.5),
               squat_depth=dict(knee_flex_deg=135.0, knee_limit_deg=135.0, peak_knee_torque_nm_per_kg=0.2),
               rise_from_squat=dict(fastest_rise_s=1.1, tried={}),
               bend_to_floor=dict(hip_flex_deg=90.0, hand_height_m=0.1),
               single_leg_stance=dict(fell=False, hold_s=27.0, window_s=27.0, capped=True))
    md, verd = I.report(res, meta)
    k = 516.0 / 1740.0
    v = verd["verdicts"]
    assert v["comfortable_walk"] is (0.9 >= 1.36 * k ** 0.5) and v["comfortable_walk"] is True
    assert v["walking_turn_90"] is (0.5 <= 1.46 * k ** 0.5)
    assert v["squat_depth"] is False                      # 135 deg against the 157 deg human value (the flagged ROM gap)
    assert v["rise_from_squat"] is (1.1 <= 2.0 * k ** 0.5) and v["rise_from_squat"] is False
    assert v["bend_to_floor"] is False and v["single_leg_stance"] is True
    assert verd["fails"] == 3 and "NOT RUN" in md and "Stairs" in md
