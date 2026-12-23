"""Roadmap Step 10 full human range of motion: invariants of the saved 720-cell config, the verified
2,160-run summary and the controller library (no MuJoCo run needed). All numbers are simulation ESTIMATES."""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
S10 = os.path.join(ROOT, "sim", "mujoco", "step10_10764_full_rom")

TARGETS = ["six_foot_L_ref", "FS-S-male", "FS-S-female", "FS-HD-S-male", "FS-HD-S-female", "FS-M-male",
           "FS-M-female", "FS-HD-M-male", "FS-HD-M-female", "FS-L-male", "FS-L-female", "FS-HD-L-male",
           "FS-HD-L-female"]
UNISEX = ["bare", "tier1", "tier2", "tier3", "mix_heavy_top_flipflops", "mix_light_top_boots"]
WOMEN = ["mini_skirt_heels", "wedding_dress_train"]
PROFILES = ["rom1_deep_squat", "rom2_lunges_3way", "rom3_torso_4axis", "rom4_upper_body_reach",
            "rom5_hip_mobility_3d", "rom6_kneel_floor_recover", "rom7_single_leg_balance_reach",
            "rom8_full_rom_flow"]


def load(rel):
    with open(os.path.join(S10, rel), encoding="utf-8") as f:
        return json.load(f)


def expected_cells():
    out = set()
    for t in TARGETS:
        for o in UNISEX + (WOMEN if "female" in t else []):
            for p in PROFILES:
                out.add("%s|%s|%s" % (t, o, p))
    return out


def test_final_cfg_has_exactly_the_720_valid_cells():
    cfg = load("results/step10_final_cfg.json")
    assert len(cfg) == 720
    assert set(cfg) == expected_cells()
    assert all(isinstance(v, dict) for v in cfg.values())


def test_summary_is_2160_of_2160_with_zero_errors():
    s = load("results/step10_verify_2160_summary.json")
    assert s["total_cells"] == 720 and s["total_runs"] == 2160
    assert s["upright"] == 2160 and s["strict"] == 2160 and s["errors"] == 0
    assert s["seeds"] == ["seed0", "seed1", "seed2"]
    for seed, g in s["by_seed"].items():
        assert g["runs"] == 720 and g["upright"] == 720 and g["strict"] == 720, seed
    for name, n in (("by_profile", 8), ("by_outfit", 8), ("by_target", 13)):
        assert len(s[name]) == n
        assert sum(g["runs"] for g in s[name].values()) == 2160
        for k, g in s[name].items():
            assert g["upright"] == g["runs"] and g["strict"] == g["runs"] and g["errors"] == 0, (name, k)


def test_summary_respects_hardware_limits():
    o = load("results/step10_verify_2160_summary.json")["overall"]
    assert o["knee_rms_max"] <= 120.0
    assert o["knee_speed_max"] < 13.195
    assert o["end_tilt_max"] <= 10.0
    assert o["clr_margin_min"] >= 0.0


def test_scoring_thresholds_unchanged():
    src = open(os.path.join(S10, "step10_lib.py"), encoding="utf-8").read()
    assert 'kn_s["peak_w"] < 13.195' in src
    assert 'kn_s["rms"] <= 120.0' in src
    assert "end_tilt <= 10.0" in src
    assert "strict_ok = bool(hw_ok and rom_ok)" in src
    assert "held-out refused" in src


def test_controller_does_not_branch_on_seed_names():
    src = open(os.path.join(S10, "step10_lib.py"), encoding="utf-8").read()
    code = "\n".join(l for l in src.split("\n") if not l.lstrip().startswith("#"))
    # run_name may only select the practice perturbation and label the output row
    uses = [l.strip() for l in code.split("\n") if "run_name" in l]
    assert uses == ["for run_name in runs:", "pv = dict(flat[run_name])",] or all(
        u.startswith(("for run_name", "pv = dict(flat[run_name])")) or "run=run_name" in u for u in uses), uses
    assert not re.search(r"[\"']seed[0-9][\"']\s*(==|in|!=)", code)
    assert not re.search(r"(==|in)\s*[\[(]?\s*[\"']seed[0-9]", code)


def test_verifier_caps_workers_at_8():
    src = open(os.path.join(S10, "scripts", "verify_step10_2160.py"), encoding="utf-8").read()
    assert "min(max(1, a.procs), 8)" in src
    lib = open(os.path.join(S10, "step10_lib.py"), encoding="utf-8").read()
    assert "procs = min(max(1, int(procs)), 8)" in lib
