"""bom/parallel_ankle_rsu.py and docs/mechanical/PARALLEL_ANKLE_RSU.md agree; the RSU kinematics close; the datasheet figures are the cited ones."""
import math
import os
import runpy

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R = runpy.run_path(os.path.join(ROOT, "bom", "parallel_ankle_rsu.py"), run_name="parallel_ankle_rsu_module")
DOC = open(os.path.join(ROOT, "docs", "mechanical", "PARALLEL_ANKLE_RSU.md"), encoding="utf-8").read()


def test_datasheet_figures_are_the_cited_ones():
    a, b = R["ACT"]["J6248P"], R["ACT"]["J10010"]
    assert (a["peak"], a["rated"], a["mass_g"], a["mass_alt_g"], a["ratio"], a["rpm24"], a["od"], a["h"], a["v_min"]) == \
        (97.0, 30.0, 660.0, 628.0, 48.0, 60.0, 76.0, 62.5, 20.0)
    assert (b["peak"], b["rated"], b["mass_g"], b["ratio"], b["rpm24"], b["v_rated"]) == (150.0, 40.0, 1485.0, 10.0, 75.0, 48.0)
    assert abs(a["w0"] - 5.81) < 0.01 and abs(b["w0"] - 7.26) < 0.01   # 22.2 V scaling
    for k in ("97 N·m", "660 g", "628 g", "48:1", "$265.00", "$355.00", "$357", "20 V minimum"):
        assert k in DOC, k


def test_neutral_is_zero_crank_angle_and_the_ik_closes():
    for n in R["ORDER"]:
        for act in R["ACT"]:
            rc = R["option"](n, act)["rc"]
            C = R["chain"](n, act, rc)
            al = R["crank_angles"](C, 0.0, 0.0)
            assert max(abs(x) for x in al) < 1e-9
            for th, ph in ((25, 25), (-25, 25), (25, -25), (-25, -25), (10, -5)):
                t, p = math.radians(th), math.radians(ph)
                al = R["crank_angles"](C, t, p)
                Rm = R["_rot"](t, p)
                for sg, a_ in zip((1, -1), al):
                    lug = R["_mv"](Rm, (C["a"], sg * C["b"], -C["c"]))
                    pin = (C["xc"] + C["rc"] * math.cos(a_), sg * C["b"], C["zc"] + C["rc"] * math.sin(a_))
                    assert abs(math.dist(lug, pin) - C["L"]) < 1e-6, (n, act, th, ph)


def test_every_option_reaches_the_workspace_and_meets_the_requirement():
    for n in R["ORDER"]:
        for act in R["ACT"]:
            o = R["option"](n, act)
            assert o["sw"]["reached"] == o["sw"]["poses"] == 121
            assert o["v_pitch_min"] >= o["req"]["w_need"] - 0.05      # speed corner, sized at the requirement mass of today
            assert o["use_peak"] < 1.0
            assert o["foot"] < o["foot_ser"]
            assert o["cap_margin"] > 0
        assert R["option"](n, "J10010")["d_robot"] > R["option"](n, "J6248P")["d_robot"] > 0


def test_serial_fails_the_literal_walk_speed_and_eversion():
    for n in R["ORDER"]:
        c = R["serial_check"](n)
        assert not c["speed_ok"] and not c["pitch_ok"]
        assert c["reach"] == 99


def test_packaging_conflict_at_every_size():
    for n in R["ORDER"]:
        for act in R["ACT"]:
            o = R["option"](n, act)
            assert o["pl"]["short"] > 0
            assert all(v[0] > 0 or v[1] > 0 or v[2] > 0 for v in o["env"]["over"].values())


def test_doc_tables_match_the_script():
    for k, v in R["report"]().items():
        assert v in DOC, "table %s is stale: run python3 bom/parallel_ankle_rsu.py --md" % k


def test_doc_sections_and_owner_words():
    for k in ("E79", "For the fabricator", "Jade's call for Craig's review", "ESTIMATE", "## 9. Per-size recommendation"):
        assert k in DOC, k
    assert "best on the market" not in DOC.lower().replace('"best on the market"', "")
