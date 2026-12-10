"""AK45-10 deep knee block study (bom/ak45_study.py, docs/mechanical/AK45_DEEP_KNEE_PROPOSAL.md, cad/knee_block_ak45.scad)."""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, "bom"), os.path.join(ROOT, "sim")]
import ak45_study as A  # noqa: E402
import mass_budget as MB  # noqa: E402


def test_doc_block_matches_script():
    txt = open(A.DOC).read()
    a, b = txt.index(A.BEGIN), txt.index(A.END) + len(A.END)
    assert txt[a:b] == A.render(), "run python bom/ak45_study.py --write"


def test_speed_meets_target_at_the_cut():
    for n in A.ORDER:
        load = A.swing_base(n) + A.t1(n, 68.0)
        dps = A.ak45_rpm(load, 18.0) * 6.0
        assert dps >= A.target(n), n


def test_mass_under_cap():
    for n in A.ORDER:
        assert A.mass_new(n)[1] < MB.CAP_KG, n


def test_cad_table_six_sizes():
    src = open(os.path.join(ROOT, "cad", "knee_block_ak45.scad")).read()
    names = re.findall(r'^\s*\["([A-Z-]+)",', src, re.M)
    assert names == A.ORDER
    assert set(A.CAD) == set(A.ORDER)
    for n in A.ORDER:
        assert 60.0 <= A.CAD[n]["depth"] <= 67.0, n
