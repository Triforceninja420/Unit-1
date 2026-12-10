"""Pelvis-bay packaging check with the selected parts (bom/pelvis_packaging.py; Craig's 10:40 PM PT M decision)."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "bom"), os.path.join(ROOT, "sim")]
import pelvis_packaging as P  # noqa: E402
import variants as V   # noqa: E402


def test_block_current():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "bom", "pelvis_packaging.py"), "--check"])
    assert r.returncode == 0, "run python bom/pelvis_packaging.py --write"


def test_m_moves_to_pelvis():
    assert set(V.PELVIS_AT) == {"S", "M"}
    g, lo, hi, fl, fh = P.torso_fill("M")
    assert round(g) == 1599 and (round(fl), round(fh)) == (72, 76)


def test_m_footprint_and_fit():
    W, D = P.footprint("M")
    assert (round(W, 1), round(D, 1)) == (98.6, 80.5)
    assert P.fit_height(P.RAPID[1], W, D) == 136.0          # Rapid only on end
    assert P.fit_height(P.NEXUS[1], W, D) == 71.0           # Nexus lies flat
    assert P.fit_height(P.COMMON[0][1], W, D) > P.trunk("M")["torso_h"]   # BMS taller than the torso
    assert round(P.core("M")["h"]) == 142 and round(P.core("M")["mass"]) == 1142


def test_selected_set_overfills_every_torso():
    for n in V.VARIANTS:
        assert P.real_torso(n)[3] > 100


def test_com_drop_m():
    c = P.com_shift("M", P.core("M")["h"])
    assert 3.0 < c["dz"] < 3.6


def test_bms_fit_options_is_a_proposal():
    txt = open(os.path.join(ROOT, "docs", "BMS_FIT_OPTIONS.md"), encoding="utf-8").read()
    assert "needs Craig's OK" in txt and "no BOM change" in txt
    # option A board (95 x 65 x 9 mm) stands on edge in the free slot of every bay (cad/pelvis_bay.scad layout)
    for n in ("S", "M", "L"):
        W, D = P.footprint(n)
        used = 1 + 44 + 2 + 12.1 + 2 + 12.1 if n in V.PELVIS_AT else 1 + 93
        assert W - used - 1 > 9.0 and D >= 65 and P.core(n)["h"] - 6 >= 95
