"""Two-score tool (tools/functional/score.py): formula and baseline checks (Jaden, 2026-12-13)."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools", "functional"))
import score as SC

def test_weights_and_range():
    pf, items = SC.functional(SC.BUILDS["main"])
    assert 0.0 <= pf <= 100.0
    assert sum(1 for i in items if i[0].startswith("task.")) == 5
    assert all(i[1] == 3 for i in items if i[0].startswith("task."))
    assert all(i[2] in (0.0, 0.5, 1.0) for i in items)

def test_perfect_build_is_100():
    b = dict(SC.BUILDS["planned"], walk={"median_mps": 1.4, "battery_pass": 19}, grip_n=540, pick_miss_mm=10, push_dv=0.6)
    b["acts"] = {j: "X15-450" for j in SC.SPEC["joints"]}
    old = SC.ACT["X15-450"]; SC.ACT["X15-450"] = (1000, 500, 50.0)
    try: assert SC.functional(b)[0] == 100.0
    finally: SC.ACT["X15-450"] = old

def test_main_buildable_matches_tool():
    r = SC.buildable(ROOT, SC.BUILDS["main"])
    assert r["pct_parts_exist"] == r["pct_buildable"] and r["assembly_gate"] == 0 and not r["problems"]

def test_assembly_gate_moves_positions():
    b = dict(SC.BUILDS["main"], assembly_open={"S01": 2})
    r = SC.buildable(ROOT, b)
    assert r["assembly_gate"] == 2 and r["buildable"] == r["parts_exist"] - 2

def test_shoulder_swap_raises_functional():
    assert SC.functional(SC.BUILDS["planned"])[0] > SC.functional(SC.BUILDS["main"])[0]
