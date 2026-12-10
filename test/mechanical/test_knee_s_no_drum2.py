"""S has no stage 2: the stage-2 drum module must draw nothing there (the constant 0.72 cm3 'tibia-side' overlap of the 155 deg study)."""
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "sim"))
import ak45_knee as K  # noqa: E402


def lib():
    return open(os.path.join(ROOT, "cad", "ak45_knee_lib.scad"), encoding="utf-8").read()


def test_stage2_flag_is_off_only_at_s():
    assert re.search(r'ak_st2\s*=\s*variant != "S";', lib())


def test_drum2_module_is_guarded_by_stage2():
    t = lib()
    body = t[t.index("module ak_drum2()"):]
    body = body[:body.index("// ---------- motor envelope")]
    assert "if (ak_st2) {" in body


def test_sim_masses_agree_s_has_no_drum2():
    assert K.CAD["S"]["drum2"] == 0.0
    for n in ("HD-S", "M", "HD-M", "L", "HD"):
        assert K.CAD[n]["drum2"] > 0.0, n
