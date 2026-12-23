"""Roadmap Step 11 acrobatics: invariants of the saved 104-cell config, the verified
312-run practice summary, and the controller library (no MuJoCo run needed).
All numbers are simulation ESTIMATES."""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
S11 = os.path.join(ROOT, "sim", "mujoco", "step11_10764_acrobatics")

TARGETS = [
    "six_foot_L_ref",
    "FS-S-male", "FS-S-female", "FS-HD-S-male", "FS-HD-S-female",
    "FS-M-male", "FS-M-female", "FS-HD-M-male", "FS-HD-M-female",
    "FS-L-male", "FS-L-female", "FS-HD-L-male", "FS-HD-L-female",
]
PROFILES = [
    "acro1_vertical_tuck_jump",
    "acro2_straddle_jump",
    "acro3_aerial_spin_jump",
    "acro4_broad_leap",
    "acro5_single_backflip_360",
    "acro6_single_frontflip_360",
    "acro7_double_backflip_720",
    "acro8_triple_backflip_1080",
]
TIER_A = PROFILES[:4]
TIER_B = PROFILES[4:]


def load(rel):
    with open(os.path.join(S11, rel), encoding="utf-8") as f:
        return json.load(f)


def test_final_cfg_covers_all_104_cells():
    cfg = load("results/step11_final_cfg.json")
    assert set(cfg.keys()) == set(PROFILES)
    total = 0
    for p in PROFILES:
        assert set(cfg[p].keys()) == set(TARGETS), p
        for t in TARGETS:
            assert isinstance(cfg[p][t], dict)
            total += 1
    assert total == 104


def test_summary_covers_all_312_practice_runs_only():
    s = load("results/step11_verify_312_summary.json")
    assert s["total_cells"] == 104
    assert s["total_runs"] == 312
    assert s["seeds"] == ["seed0", "seed1", "seed2"]
    assert s["ref_target_strict"] == 24
    assert s["ref_target_runs"] == 24
    assert set(s["by_profile"].keys()) == set(PROFILES)
    assert set(s["by_target"].keys()) == set(TARGETS)
    assert sum(g["runs"] for g in s["by_profile"].values()) == 312
    assert sum(g["runs"] for g in s["by_target"].values()) == 312


def test_tier_a_strict_runs_respect_stock_blite_limits():
    s = load("results/step11_verify_312_summary.json")
    for p in TIER_A:
        g = s["by_profile"][p]
        if g["strict"] > 0:
            assert g["strict_knee_rms_max"] <= 120.0, p
            assert g["strict_knee_speed_max"] < 13.195, p
            assert g["strict_end_tilt_max"] <= 10.0, p
            assert g["strict_nfc_max"] == 0, p


def test_controller_has_no_seed_or_run_id_branching():
    src = open(os.path.join(S11, "step11_lib.py"), encoding="utf-8").read()
    m = re.search(r"STEP11_SUBPROC_CODE\s*=\s*r?'''(.*?)'''", src, flags=re.S)
    assert m, "STEP11_SUBPROC_CODE not found"
    body = m.group(1)
    # Anti-held-out guard must be present
    assert "HELD = {E.key(p) for _, p in E.HOLD + E.FRESH}" in body
    # No seed or run-ID branching or alternate held-out sets
    for bad in ("seed0", "seed1", "seed2", "FLOOR_EVAL", "STAND_EVAL9", "eval_sets9", "eval_sets10"):
        assert bad not in body, f"Forbidden token {bad} in controller body"
