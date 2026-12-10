"""Checks for the whole-body audit (sim/audit, docs/sim/BODY_AUDIT.md). Runs without MuJoCo: it reads the committed results."""
import json
import math
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
AUD = os.path.join(ROOT, "sim", "audit")
sys.path.insert(0, AUD)

import human_ref as HR  # noqa: E402
import upper_body as UB  # noqa: E402

SIZES = ("S", "HD-S", "M", "HD-M", "L", "HD")


def _load(name):
    return json.load(open(os.path.join(AUD, name)))


def test_human_reference_values():
    assert abs(HR.M_HUMAN_KG - 84.1) < 0.1
    assert HR.AAOS_ROM[("knee", "flexion")] == 135
    assert HR.AAOS_ROM[("hip_pitch", "flexion")] == 120
    assert HR.VF_H_BINOC_DEG == 200 and HR.VF_V_DEG == 135


def test_camera_fov_from_diagonal():
    h, v = UB.cam_hv()
    assert abs(h - 51.5) < 0.1 and abs(v - 39.8) < 0.1
    d = 2 * math.degrees(math.atan(math.hypot(math.tan(math.radians(h / 2)), math.tan(math.radians(v / 2)))))
    assert abs(d - UB.CAM_DIAG_DEG) < 0.01


def test_hand_bounds_ordered():
    for eta in UB.SHEATH_ETA:
        h = UB.hand(eta)
        for tag in ("cap", "stall"):
            assert 0 < h[tag]["grip_lo_n"] < h[tag]["grip_hi_n"]
            assert 0 < h[tag]["tip_pinch_lo_n"] < h[tag]["tip_pinch_hi_n"]
        assert abs(h["stall"]["tendon_n"] / h["cap"]["tendon_n"] - 3.0) < 1e-9


def test_results_cover_all_sizes():
    up = _load("upper_body_results.json")
    low, full = _load("lower_body_results.json")["sizes"], _load("full_body_results.json")["sizes"]
    for s in SIZES:
        assert s in up["sizes"] and s in low and s in full
        for k in ("quiet_standing", "slow_walk", "turn_90", "arm_swing", "push_forward", "push_backward", "push_sideways"):
            assert k in full[s]
        assert low[s]["squat_dcm"]["deepest"] is not None
        rows = up["sizes"][s]["rows"]
        assert any(r["area"] == "Look" for r in rows) and any(r["area"] == "Hand" for r in rows)


def test_no_faked_passes():
    full = _load("full_body_results.json")["sizes"]
    for s in SIZES:
        w = full[s]["slow_walk"]
        bar = 0.95 * math.sqrt(full_H(s) / HR.H_HUMAN_MM)
        assert w["mean_speed_m_s"] < bar          # the walk fails the slow-walk bar at every size (no pass claimed)


def full_H(s):
    return _load("upper_body_results.json")["sizes"][s]["statics"]["H_mm"]


def test_doc_has_three_parts_and_readme_row():
    doc = open(os.path.join(ROOT, "docs", "sim", "BODY_AUDIT.md")).read()
    for p in ("## Part 1: upper body", "## Part 2: lower body", "## Part 3: full body", "## Ranked body issues",
              "## Scorecard at a glance"):
        assert p in doc
    for s in SIZES:
        for n in (1, 2, 3):
            assert f"### Part {n}, size {s}" in doc
    assert "NOT SIMULATED" in doc
    assert "docs/sim/BODY_AUDIT.md" in open(os.path.join(ROOT, "README.md")).read()
