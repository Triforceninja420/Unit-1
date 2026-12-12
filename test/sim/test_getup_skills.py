"""Get-up skill set (docs/sim/GETUP_SKILLS.md, sim/getup_skills.py): the generated block is current, the state graph reaches STAND from every
fall end pose, the knee numbers match FALL_RECOVERY.md section 5.3, and the pinned ratings and flags hold. Paper estimates only: no held-out set is read."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "sim"))
import getup_skills as G  # noqa: E402

KNEE90 = {"S": 5.9, "HD-S": 7.2, "M": 7.7, "HD-M": 9.6, "L": 10.1, "HD": 10.8}      # FALL_RECOVERY.md section 5.3
KNEE120 = {"S": 7.3, "HD-S": 8.8, "M": 9.4, "HD-M": 11.7, "L": 12.4, "HD": 13.3}


def test_generated_block_current():
    assert G.main(["--check"]) == 0


def test_knee_matches_fall_recovery_table():
    for n in G.ORDER:
        assert abs(G.stage_needs(n, G.stage_defs(n)["4c"][1])["knee"] - KNEE90[n]) < 0.06
        assert abs(G.stage_needs(n, G.stage_defs(n)["9"][1])["knee"] - KNEE120[n]) < 0.06


def test_graph_reaches_stand():
    ids = set(G.stage_defs("S"))
    for f, t, sk, sids, sup in G.EDGES:
        assert set(sids) <= ids
    for pose in G.FALL_END_POSES:
        assert "STAND" in G.reachable(pose, assisted=False), pose
    for node in G.NODES:
        if node != "STAND":
            assert "STAND" in G.reachable(node, assisted=True), node
    assert {"PRONE", "SUPINE", "SIDE", "SEATED_FLOOR", "KNEEL2"} <= set(G.FALL_END_POSES)


def test_every_skill_has_stages_and_a_name():
    for k in G.KEYS:
        assert k in G.SKILL_STAGES and k in G.NAMES and set(G.SKILL_STAGES[k]) <= set(G.stage_defs("S"))


def test_ankle_never_limits_and_rail_grip_inside_rating():
    for n in G.ORDER:
        for sid in G.stage_defs(n):
            r = G.ratios(n, G.eval_stage(n, sid)["need"])
            assert r["ankle_pitch"] < 0.2 and r["ankle_roll"] < 0.2
        assert G.eval_stage(n, "11")["need"]["hand_N"] <= G.GRIP_CONT


def test_pinned_ratings():
    R = G.full_ratings()
    lv = lambda n, k: G.rate(R[n][k])
    assert [lv(n, "3b") for n in G.ORDER] == ["feasible"] * 3 + ["marginal"] * 3
    assert [lv(n, "8") for n in G.ORDER] == ["feasible"] * 4 + ["marginal"] * 2
    assert [lv(n, "9") for n in G.ORDER] == ["infeasible"] + ["marginal"] * 5      # S has no momentum route
    assert G.MOMENTUM == ("HD-S", "M", "HD-M", "L", "HD")
    assert G.skill_stages("S", "4")[-1] == "4d" and G.skill_stages("HD-S", "4")[-1] == "4c"
    assert G.eval_stage("HD-S", "4d")["level"] == 0 and G.eval_stage("HD-S", "4d")["need"]["knee"] < G.KNEE_PEAK
    assert abs(G.eval_stage("HD-S", "4c")["need"]["knee"] - 7.2) < 0.06
    assert lv("S", "4") == "feasible" and lv("HD", "5") == "infeasible" and lv("HD", "6") == "infeasible"
    assert all(R["HD-S"][k]["level"] <= 1 for k in ("3a", "3b", "4", "8", "9", "11"))      # HD-S: marginal at worst


def test_chair_height_monotonic():
    for n in G.ORDER:
        assert G.min_seat_hL(n, 0.25) < G.min_seat_hL(n, 0.0)


def test_no_held_out_set_used():
    src = open(os.path.join(ROOT, "sim", "getup_skills.py"), encoding="utf-8").read()
    assert "eval_sets" not in src and "results/" not in src and "import json" not in src


def test_flags_and_doc_links_present():
    flags = open(os.path.join(ROOT, "docs", "OPEN_FLAGS.md"), encoding="utf-8").read()
    doc = open(os.path.join(ROOT, "docs", "sim", "GETUP_SKILLS.md"), encoding="utf-8").read()
    for f in ("B26", "B27", "B28", "B29"):
        assert "| %s |" % f in flags and f in doc
