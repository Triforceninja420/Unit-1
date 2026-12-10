"""bom/ankle_dorsi_stage.py, cad/ankle_joint.scad and docs/mechanical/ANKLE_JOINT.md section 13 agree."""
import os
import re
import runpy

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
K = runpy.run_path(os.path.join(ROOT, "bom", "ankle_dorsi_stage.py"), run_name="ankle_dorsi_stage_module")


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


SCAD = read("cad/ankle_joint.scad")
DOC = read("docs/mechanical/ANKLE_JOINT.md")


def test_scad_dorsi_clear_table_matches_the_script():
    m = re.search(r"dorsi_clear = (.*?);", SCAD)
    assert m
    expr = m.group(1)
    for n, v in K["DORSI_CLEAR"].items():
        if n != "HD":
            assert re.search(r'variant == "%s" \? %s :' % (re.escape(n), re.escape(repr(v))), expr), n
    assert expr.rstrip().endswith(repr(K["DORSI_CLEAR"]["HD"]))
    assert re.search(r"^dorsi_relief_deg = %d;" % K["RELIEF_DEG"], SCAD, re.M)
    assert all(K["DORSI_CLEAR"][n] > K["DORSI_CLEAR_DRAWN"][n] for n in K["ORDER"])


def test_the_stop_is_craigs_30_deg_and_the_study_keeps_its_20_deg_reference():
    # Craig 2026-12-10 6:31 AM PT (ankle pick A3): the drawn stop moved to 30 deg; this study stays measured against the 20 deg drawing
    assert re.search(r"^dorsi_deg\s*=\s*30\.0;", SCAD, re.M)
    assert K["DORSI"] == 20.0
    assert re.search(r'^stage_mode = "off";', SCAD, re.M)


def test_scad_stage_box_matches_the_stage_doc():
    assert re.search(r"st_x = 73; st_y = 55; st_z = 66\.6; st_cd = 35;", SCAD)
    assert K["STAGE_BOX"] == (73.0, 55.0, 66.6)
    assert re.search(r"^stage_ok = true;", SCAD, re.M)   # all six sizes


def test_dorsi_ordering_and_costs():
    assert K["rigid_offset"]() > 4.3 and K["rigid_offset"]() < 4.4
    for n in K["ORDER"]:
        d = K["dorsi_costs"](n)
        assert K["DORSI_CLEAR"][n] < K["DORSI_HIT"][n]
        assert 20.0 <= d["safe"] <= d["clear"] - K["rigid_offset"]() + 1e-9 or d["safe"] == 20.0
        assert d["bold"] > d["safe"] - 1e-9 or d["safe"] == 20.0
        assert d["plate_raise"] <= d["bold_plate_raise"] + 1e-9
        assert d["force_hi"] <= K["F_DESIGN"]
        assert abs(d["rate_n_per_deg"] - 0.628) < 0.001
    assert K["crossbar_rise"](20.0, "S") == 0.0 and K["crossbar_rise"](45.0, "HD") > 12
    assert K["beyond"](45.0)["force_hi"] > K["F_DESIGN"] > K["beyond"](35.0)["force_hi"]     # the toe spring passes 72 N between 35 and 45 deg
    assert abs(K["pocket_wall"](20.0) - 0.96) < 0.01     # the drawn end wall at the 20 deg stop
    assert K["pocket_wall"](22.9) < 0


def test_stage_numbers():
    for n in K["ORDER"]:
        e = K["stage_effect"](n)
        assert e["g_ankle"] == 374.0 and e["g_robot"] == 748.0
        assert e["inertia_ratio"] > 2.0
        assert e["width"] > e["foot_w"]
        assert K["stage_effect"](n, True)["g_ankle"] == 674.0
        assert K["STAGE_CAD"][n]["heel"] < 0.2


def test_doc_section_13_tables_match_the_script():
    sec = DOC[DOC.index("## 13."):]
    for n in K["ORDER"]:
        d = K["dorsi_costs"](n)
        row = re.search(r"^\| %s \| %.1f° \| \*\*%.1f°\*\* \| %.1f° \| \*\*%.1f°\*\* \| \+%.1f° \|$" % (re.escape(n), K["DORSI_CLEAR_DRAWN"][n], d["clear"], d["hit"], d["safe"], d["extra"]), sec, re.M)
        assert row, n
    for n in K["ORDER"]:
        e = K["stage_effect"](n)
        assert re.search(r"^\| %s \| \+374 g \(\+748 g\) \| \+674 g \(\+1348 g\) \| ×%.2f " % (n, e["inertia_ratio"]), sec, re.M), n
