"""Pelvis-bay packaging check with the selected parts (bom/pelvis_packaging.py; Craig's 10:40 PM PT M decision)."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, "bom"), os.path.join(ROOT, "sim")]
import pelvis_packaging as P  # noqa: E402
import variants as V   # noqa: E402


def test_block_current():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "bom", "pelvis_packaging.py"), "--check"])
    assert r.returncode == 0, "run python bom/pelvis_packaging.py --write"


def test_m_moves_to_pelvis():
    assert {"S", "M"} <= set(V.PELVIS_AT) <= {"S", "M", "HD-S", "HD-M"}      # HD-S and HD-M join once they are in V.VARIANTS (adopted 11:58 PM PT)
    g, lo, hi, fl, fh = P.torso_fill("M")
    assert round(g) == 1599 and (round(fl), round(fh)) == (72, 76)


def test_m_footprint_and_fit():
    W, D = P.footprint("M")
    assert (round(W, 1), round(D, 1)) == (98.6, 80.5)
    assert P.fit_height(P.RAPID[1], W, D) == 136.0          # Rapid only on end
    assert P.fit_height(P.NEXUS[1], W, D) == 71.0           # Nexus lies flat
    assert P.fit_height(P.DALY[1], W, D) > P.trunk("M")["torso_h"]     # the replaced DALY was taller than the torso
    assert round(P.core("M")["h"]) == 142 and round(P.core("M")["mass"]) == 1239   # TinyBMS (97 g) stands in the slot: no extra height


def test_selected_set_overfills_every_torso():
    for n in V.VARIANTS:
        assert P.real_torso(n)[3] > 100


def test_com_drop_m():
    c = P.com_shift("M", P.core("M")["h"])
    assert 3.0 < c["dz"] < 3.6


def test_bms_fit_options_is_a_proposal():
    txt = open(os.path.join(ROOT, "docs", "electrical", "BMS_FIT_OPTIONS.md"), encoding="utf-8").read()
    assert "Craig chose option A" in txt and "11:11 PM PT" in txt
    # option A board (95 x 65 x 9 mm) stands on edge in the free slot of every bay (cad/pelvis_bay.scad layout)
    for n in ("S", "M", "L", "HD"):
        W, D = P.footprint(n)
        ok, spare = P.slot_check(n, P.core(n)["h"])
        assert ok and spare > 2.0, n
    assert [round(P.core(n)["h"]) for n in ("S", "M", "L", "HD")] == [150, 142, 117, 117]    # the board adds no height
    ok, sp = P.slot_check("HD-M", 117.0)
    assert ok and abs(sp - 1.05) < 0.02                  # HD-M: 10.05 mm slot, about 1.1 mm to spare
    assert P.slot_check("HD-S", 117.0)[0]
    assert P.TINY[1] == (95.0, 65.0, 9.0) and P.TINY[3] == 97
