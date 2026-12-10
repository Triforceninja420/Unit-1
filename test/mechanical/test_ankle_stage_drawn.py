"""The 2.5:1 ankle pitch stage drawn beside the ankle (Craig 2026-12-10 7:53 AM PT, D9; docs/mechanical/ANKLE_JOINT.md section 15):
the SCAD draws it by default, bom/ankle_joint.py carries its stack, width and mass, and the mass model adds the drawn growth."""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "bom"))
sys.path.insert(0, os.path.join(ROOT, "sim"))

import ankle_joint as AJ  # noqa: E402
import sim_mass as SM  # noqa: E402
import mass_budget as MB  # noqa: E402


def _read(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return f.read()


def test_scad_draws_the_stage_by_default():
    src = _read("cad/ankle_joint.scad")
    assert re.search(r"^stage_on = true;", src, re.M)
    assert 'stage_mode = "off";' in src                       # the old keep-out stays off
    for part in ("check_stage_roll", "check_stage_fork", "check_stage_cradle", "check_gear_P", "check_ground", "sg_plates"):
        assert f'part == "{part}"' in src, part
    m = re.search(r"sg_cd = ([\d.]+); sg_zin = (\d+); sg_zout = (\d+); sg_m = ([\d.]+); sg_face = ([\d.]+); sg_pt = ([\d.]+); sg_gap = ([\d.]+);", src)
    cd, zin, zout, mod, face, pt, gap = map(float, m.groups())
    assert (zout / zin) == 2.5 and abs(mod * (zin + zout) / 2 - cd) < 1e-9          # 2.5:1, the 35 mm centre distance
    assert (cd, face, pt, gap) == (AJ.SG_CD, AJ.SG_FACE, AJ.SG_PT, AJ.SG_GAP)


def test_stack_clears_the_roll_servo_and_the_foot_edge():
    for n in AJ.ORDER:
        L = AJ.layout(n)
        assert L["y_S0"] > AJ.SV_LONG and L["y_S0"] > L["foot_lat"]         # the stage sits outboard of R's lateral end and the foot edge
        assert L["y_S0"] < L["y_Sg"] < L["y_So"] < L["y_fh0"] < L["y_fh1"]
        assert abs(L["width_added"] - 36.67) < 0.01, n                       # the same lateral growth at every size
        assert 28.0 < L["lat_over_foot"] < 35.0, n


def test_drawn_stage_mass_and_the_model():
    for n in AJ.ORDER:
        g = AJ.d9_stage_g(n)
        assert 195.0 < g["total"] < 205.0, n                                  # 187 g estimate + heavier plates + adapter
        d = AJ.d9_delta_g(n)
        assert d["fork"] > 0 and d["cradle"] > 0 and d["stage"] > 0, n
        assert abs(SM.d9_net_g(n) - 2 * d["total"]) < 1e-9
        items = SM.ankle_items(n)[0]
        stage = [i for i in items if "2.5:1 stage" in i[1]]
        assert len(stage) == 2 and abs(sum(i[2] for i in stage) - g["total"]) < 1e-9
        assert {i[0] for i in stage} == {"shank", "ankle"}                    # output gear with the fork, the rest on the cradle
        assert SM.total_kg(n)[1] < MB.CAP_KG - 7.5, n
        assert AJ.RENDERED_D9[n]["heel_base"][0] == AJ.RENDERED_WING[n][0]    # the heel base is unchanged by D9


def test_docs_record_the_redraw():
    doc = _read("docs/mechanical/ANKLE_JOINT.md")
    assert "## 15." in doc and "7:53 AM PT" in doc
    assert "D9" in _read("docs/DECISIONS.md") and "E36" in _read("docs/OPEN_FLAGS.md") and "E37" in _read("docs/OPEN_FLAGS.md")
