"""Craig's 5:42 AM PT answers to the whole-body audit picks: the Basic reach bar (pick 5), the ankle redesign study (pick 1),
the elbow upgrade study and its mass-gap line (pick 4). Pure Python (no MuJoCo)."""
import json
import os
import runpy
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, "sim", "mujoco"), os.path.join(ROOT, "bom"), os.path.join(ROOT, "sim")]
import baselines as BL  # noqa: E402
import mass_gaps as G  # noqa: E402

SIZES = ("S", "HD-S", "M", "HD-M", "L", "HD")
A = runpy.run_path(os.path.join(ROOT, "bom", "ankle_redesign_study.py"), run_name="ankle_redesign_module")
E = runpy.run_path(os.path.join(ROOT, "bom", "elbow_upgrade_study.py"), run_name="elbow_upgrade_module")


def test_reach_bar_is_the_audit_static_bound():
    rb = json.load(open(os.path.join(ROOT, "sim", "mujoco", "results", "reach_bound.json")))
    for s in SIZES:
        bar = BL.basic_reach_bar_m(s)
        assert abs(bar - round(rb[s]["tilt_limit_45"]["reach_m"], 4)) < 1e-12, s
        assert 0.085 <= bar <= 0.095, s                       # Craig: about 0.085-0.095 m
        assert bar < 0.424 * {"S": 449, "HD-S": 483, "M": 516, "HD-M": 550, "L": 584, "HD": 584}[s] / 1740.0
    assert BL.BASIC["forward_reach"]["value"] == 0.424          # the human goal is kept for the later tier


def test_generated_docs_are_current():
    for f in ("ankle_redesign_study.py", "elbow_upgrade_study.py", "mass_gaps.py"):
        assert subprocess.run([sys.executable, os.path.join(ROOT, "bom", f), "--check"], capture_output=True).returncode == 0, f


def test_ankle_study_numbers():
    R = A["results"]()
    by = {o["key"]: o for o in R["options"]}
    for r in by["stock"]["rows"]:
        assert r["stall_over_heel_rise"] < 1.0, r["size"]       # the stock ankle cannot heel-rise in single support
    for r in by["stage"]["rows"]:
        assert r["stall_over_heel_rise"] > 1.0 and r["cap_margin_kg"] > 0, r["size"]
        assert abs(r["dm_robot_g"] - 374.0) < 1e-9
    assert abs(by["stage"]["stall_nm"] - 4.903325 * 2.5 * 0.95) < 1e-3
    s = {r["size"]: r for r in by["stock"]["rows"]}["S"]
    assert abs(s["heel_rise_sim_mid_nm"] - 5.10) < 0.02           # the walking job's 5.07 N.m used 12.72 kg
    assert not any(r["motor_holds_stop"] for r in R["spring"])   # a parallel spring alone fights the deeper stop
    d30 = next(r for r in R["dorsi"] if r["stop_deg"] == 30.0)
    assert d30["toe_spring_n"] < A["TOE_SPRING_LIMIT_N"]
    d25 = next(r for r in R["dorsi"] if r["stop_deg"] == 25.0)
    assert all(d25["rigid_clear_as_built"].values())


def test_elbow_pick_and_mass_line():
    R = E["results"]()
    pk = next(c for c in R["candidates"] if c["key"] == R["pick"])
    assert R["pick"] == "STS3250"
    for r in pk["rows"]:
        assert r["meets_margin"] and r["human_frac"] > 1.0, r["size"]
        assert abs(r["dm_robot_g"] - 39.0) < 1e-9
    old = next(c for c in R["candidates"] if c["key"] == "STS3215")
    assert max(r["hold_over_cont"] for r in old["rows"]) > 2.0
    assert G.ELBOW_UPGRADE_G == 39.0
    assert any(l[3] == "elbow" and l[1] == l[2] == 39.0 for l in G.lines("S"))
    for n in SIZES:
        assert G.complete_kg(n)[1] < G.CAP_KG
