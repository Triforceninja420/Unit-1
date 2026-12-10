"""Phase 4 size variants: master SCAD vs femur_knee.scad and sim/variants.py, generated SCALE block."""
import os
import re
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "test", "mechanical"))  # test_cad_consistency.params
sys.path.insert(0, os.path.join(ROOT, "sim"))
import variants as V  # noqa: E402
from test_cad_consistency import params  # noqa: E402


def test_master_base_equals_femur_knee():
    m, f = params("unit1_master.scad"), params("femur_knee.scad")
    assert m["base_link"] == f["bone_length"]
    assert 41.2 + 2 * m["base_wall"] == f["bone_width"]
    assert m["base_depth"] == f["bone_depth"]
    assert m["outer_radius"] == f["outer_radius"]
    assert m["base_tunnel"] == f["wire_tunnel_dia"]
    assert m["base_slot"] + 2 * m["base_arm"] == f["clevis_w"]
    assert m["servo_pocket_d"] == f["servo_pocket_d"]


def test_master_table_matches_sim():
    src = open(os.path.join(ROOT, "cad", "unit1_master.scad"), encoding="utf-8").read()
    rows = re.findall(r'\["([\w-]+)",\s*([\d.]+),\s*([\d.]+),\s*([\d.]+),\s*([\d.]+),\s*(\d+)\]', src)
    assert [r[0] for r in rows][:len(V.VARIANTS)] == list(V.VARIANTS)       # every sim variant is a master row, in order
    for n, s, k, od, idd, h in rows:
        if n not in V.VARIANTS:                                              # HD-S and HD-M rows (adopted 11:58 PM PT) until sim/variants.py has them
            assert n in ("HD-S", "HD-M"), n
            continue
        v = V.VARIANTS[n]
        assert (float(s), float(k), int(h)) == (v["s"], v["wall_k"], v["H"])
        assert (float(od), float(idd)) == v["pin"]
    assert V.VARIANTS["S"]["femur_cm3"] == V.BASE_FEMUR == 47.68


def test_scale_block_current():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "sim", "variants.py"), "--check"])
    assert r.returncode == 0, "run python sim/variants.py --write"


def test_variant_masses_and_checks():
    assert [round(x, 2) for x in V.total_kg("S")] == [7.25, 8.60]
    assert [round(x, 2) for x in V.total_kg("HD")] == [9.84, 11.75]
    assert all(V.total_kg(n)[1] < 15 for n in V.VARIANTS)
    g, lo, hi = V.torso("S")
    assert lo > g                       # S torso overfull
    assert V.widths("S")["blocks"] > V.widths("S")["hip"]
    assert V.widths("M")["blocks"] < V.widths("M")["hip"]
    assert round(V.skin_g(450, "Standard"), 1) == round(V.B.SKIN_G[0], 1)
