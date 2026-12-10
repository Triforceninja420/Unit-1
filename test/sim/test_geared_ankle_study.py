"""Geared-ankle study and tier revalidation runner (sim/mujoco/geared_ankle_study.py, tier_revalidation.py, docs/mechanical/GEARED_ANKLE_STUDY.md).
The simulation itself needs mujoco (not installed in CI); these tests cover the numbers, the gating logic with injected fake tier
runners (no simulation), the soft-limit reader and that the document is the generator's output for the saved results."""
import json
import os
import sys

import pytest

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
SIM = os.path.join(ROOT, "sim", "mujoco")
sys.path.insert(0, SIM)
sys.path.insert(0, os.path.join(ROOT, "bom"))
import geared_ankle_study as G  # noqa: E402
import tier_revalidation as T  # noqa: E402


def test_scripts_compile():
    for f in ("geared_ankle_study.py", "tier_revalidation.py"):
        compile(open(os.path.join(SIM, f), encoding="utf-8").read(), f, "exec")


def test_stage_numbers_are_the_ideal_ones_of_decisions_md():
    stall, cont = G.ratings("geared", 1.0)
    assert abs(stall - 12.26) < 0.01 and abs(cont - 3.92) < 0.01
    assert (round(G.IDEAL_STALL, 2), round(G.IDEAL_CONT, 2)) == (12.26, 3.92)
    stall95, cont95 = G.ratings("geared", 0.95)
    assert abs(stall95 - 11.65) < 0.01 and abs(cont95 - 3.73) < 0.01
    assert G.ratings("stock") == (4.903, 1.569)
    txt = open(os.path.join(ROOT, "docs", "DECISIONS.md"), encoding="utf-8").read()
    assert "12.26 / 3.92 N·m" in txt


def test_swing_end_bars_match_the_bar_script():
    import swing_speed_bar as B
    assert [round(B.bar(n)) for n in B.ORDER] == [770, 742, 718, 695, 675, 675]
    assert [T.SWING_END_BAR[n] for n in T.SIZES] == [770, 742, 718, 695, 675, 675]
    assert [G.SWING_END_BAR[n] for n in G.SIZES] == [770, 742, 718, 695, 675, 675]


def test_soft_limits_are_read_from_the_json_files():
    for sz in T.SIZES:
        lim = T.soft_limits(sz)
        rows = json.load(open(os.path.join(ROOT, "docs", "mechanical", "joint_stops", f"joint_stops_{sz}.json")))["rows"]
        hip = [r for r in rows if r["joint"] == "hip_pitch" and r["sign"] == -1][0]
        assert lim["hip_pitch"][0] == -float(hip["soft"])
        assert all(lo < hi for lo, hi in lim.values())


def test_soft_limits_follow_a_changed_file(tmp_path):
    (tmp_path / "docs" / "mechanical" / "joint_stops").mkdir(parents=True)
    rows = [dict(joint="hip_pitch", sign=-1, soft=77.0), dict(joint="hip_pitch", sign=1, soft=33.0), dict(joint="x", sign=1, soft=None)]
    (tmp_path / "docs" / "mechanical" / "joint_stops" / "joint_stops_S.json").write_text(json.dumps(dict(rows=rows)))
    assert T.soft_limits("S", root=str(tmp_path)) == {"hip_pitch": (-77.0, 33.0)}


def test_model_mismatch_is_reported():
    assert T.model_mismatches("S", {"hip_pitch": (-92.0, 30.0)}, {"L_hip_pitch": (-92.0, 30.0)}) == []
    bad = T.model_mismatches("S", {"hip_pitch": (-92.0, 30.0)}, {"L_hip_pitch": (-97.0, 30.0)})
    assert bad and bad[0][0] == "hip_pitch"


ALL_BASIC = {n: True for n in T.BASIC_GATED}
ALL_INTER = {n: True for n in T.INTERMEDIATE_ALL}


def fakes(basic, inter=None, knee=700.0, log=None, chall=None):
    log = [] if log is None else log

    def rb(size):
        log.append("basic")
        return dict(verdicts=basic, knee_speed_peaks_deg_s=[knee], fails=0)

    def ri(size):
        log.append("intermediate")
        return dict(verdicts=inter, fails=0)

    def rc(size):
        log.append("challenging")
        return dict(note="fake")
    return (rb, ri, rc), log


def test_gate_basic_failure_stops_everything_else():
    runners, log = fakes(dict(ALL_BASIC, slow_walk=False), ALL_INTER)
    rec = T.run_gated("HD-M", *runners)
    assert log == ["basic"] and not rec["basic"]["passed"]
    assert rec["intermediate"]["status"] == "NOT RUN" and rec["challenging"]["status"] == "NOT RUN"
    assert "slow_walk" in rec["basic"]["movements_not_passed"]


def test_gate_missing_or_none_basic_verdict_is_not_a_pass():
    v = dict(ALL_BASIC)
    v["quiet_standing"] = None
    runners, log = fakes(v, ALL_INTER)
    T.run_gated("S", *runners)
    assert log == ["basic"]
    v2 = dict(ALL_BASIC)
    del v2["arm_swing"]
    runners, log = fakes(v2, ALL_INTER)
    T.run_gated("S", *runners)
    assert log == ["basic"]


def test_gate_weight_shift_has_no_baseline_and_is_not_counted():
    runners, log = fakes(dict(ALL_BASIC, weight_shift=None), ALL_INTER, knee=800.0)
    rec = T.run_gated("S", *runners)
    assert rec["basic"]["passed"] and log == ["basic", "intermediate", "challenging"]


def test_gate_swing_end_bar_is_part_of_basic():
    runners, log = fakes(ALL_BASIC, ALL_INTER, knee=500.0)
    rec = T.run_gated("HD", *runners)               # bar 675
    assert log == ["basic"] and not rec["basic"]["swing_end_bar"]["met"] and rec["basic"]["movements_not_passed"] == []
    runners, log = fakes(ALL_BASIC, ALL_INTER, knee=500.0)
    rec = T.run_gated("HD", *runners, swing_gate=False)
    assert log == ["basic", "intermediate", "challenging"] and rec["basic"]["passed"]
    runners, log = fakes(ALL_BASIC, ALL_INTER, knee=675.0)
    assert T.run_gated("HD", *runners)["basic"]["swing_end_bar"]["met"]


def test_gate_intermediate_failure_stops_challenging():
    runners, log = fakes(ALL_BASIC, dict(ALL_INTER, squat_depth=False), knee=900.0)
    rec = T.run_gated("L", *runners)
    assert log == ["basic", "intermediate"] and rec["intermediate"]["status"] == "RUN" and not rec["intermediate"]["passed"]
    assert rec["challenging"]["status"] == "NOT RUN" and "squat_depth" in rec["challenging"]["reason"]
    runners, log = fakes(ALL_BASIC, dict(ALL_INTER, single_leg_stance=None), knee=900.0)
    T.run_gated("L", *runners)
    assert log == ["basic", "intermediate"]


def test_gate_all_pass_runs_all_three():
    runners, log = fakes(ALL_BASIC, ALL_INTER, knee=900.0)
    rec = T.run_gated("M", *runners)
    assert log == ["basic", "intermediate", "challenging"] and rec["challenging"]["status"] == "RUN"
    assert "NOT RUN" in rec["intermediate"]["stairs"]


def test_a_gated_tier_that_did_not_run_has_no_numbers():
    runners, _ = fakes(dict(ALL_BASIC, turn_in_place_90=False), ALL_INTER)
    rec = T.run_gated("S", *runners)
    assert set(rec["intermediate"]) == {"status", "reason"} and set(rec["challenging"]) == {"status", "reason"}


def test_plan_prints_without_mujoco(capsys, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["tier_revalidation.py", "--plan"])
    assert T.main() == 0
    assert "Intermediate (only if Basic passes)" in capsys.readouterr().out


# ----------------------------------------------------------------------------- the document and its results (no simulation)
RESULTS = os.path.join(SIM, "results", "geared_ankle_results.json")   # one bundle of the saved result files (`geared_ankle_study.py bundle`)


def test_document_is_the_generators_output_for_the_saved_results():
    doc = open(os.path.join(ROOT, "docs", "mechanical", "GEARED_ANKLE_STUDY.md"), encoding="utf-8").read()
    assert doc == G.report(RESULTS)


def test_document_labels_everything_as_estimates_and_changes_no_spec():
    doc = open(os.path.join(ROOT, "docs", "mechanical", "GEARED_ANKLE_STUDY.md"), encoding="utf-8").read()
    assert "sim ESTIMATES" in doc and "changes none of their files, no design file, no spec and no joint stop" in doc
    for h in ("## 4b. Craig's goal", "## 6. Minimum dorsiflexion stop per size", "## 8. Calls, open items, fabricator", "For the fabricator"):
        assert h in doc


def test_every_size_has_its_saved_results():
    for sz in G.SIZES:
        for f in (f"intermediate_stock_{sz}.json", f"dorsi_stock_{sz}.json", f"dorsi_geared_{sz}.json", f"probe_{sz}.json", f"depth_{sz}.json",
                  f"loads_stock_{sz}.json", f"loads_geared_{sz}.json", f"basic_stock_{sz}.json", f"basic_geared_{sz}.json", f"arm_scaled_geared_{sz}.json"):
            assert G._j(RESULTS, f) is not None, f


def test_the_doc_never_claims_a_pass_the_results_do_not_show():
    for sz in G.SIZES:
        b = G._j(RESULTS, f"basic_geared_{sz}.json")
        assert b["fails"] == sum(1 for v in b["verdicts"].values() if v is False)


def test_readme_has_a_row_for_the_doc():
    readme = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    assert "docs/mechanical/GEARED_ANKLE_STUDY.md" in readme and "tier_revalidation.py" in readme


def test_cad_dorsiflexion_limits_match_decisions_md():
    txt = open(os.path.join(ROOT, "docs", "DECISIONS.md"), encoding="utf-8").read()
    assert "S 27.5°, HD-S 25.0°, M 27.0°, HD-M 24.5°, L 26.5°, HD 24.0°" in txt
    assert "S 23.1°, HD-S 20.6°, M 22.6°, HD-M 20.1°, L 22.1°, HD 20.0°" in txt
    assert G.CAD_DORSI_MECH_MAX_DEG == {"S": 27.5, "HD-S": 25.0, "M": 27.0, "HD-M": 24.5, "L": 26.5, "HD": 24.0}
    assert G.CAD_DORSI_SAFE_STOP_DEG == {"S": 23.1, "HD-S": 20.6, "M": 22.6, "HD-M": 20.1, "L": 22.1, "HD": 20.0}


def test_size_heights_match_the_saved_walk_results():
    walk = G._j(RESULTS, "walk_geared.json")
    for sz, res in walk["result"].items():
        if res:
            assert res["H_mm"] == G.SIZE_H_MM[sz]
