"""docs/POWER_DIST_FIT_OPTIONS.md is research only: no pick, needs Craig's OK, BOM unchanged (needs-OK 1a)."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "bom"))
sys.path.insert(0, os.path.join(ROOT, "sim"))
import power_dist_study as D   # noqa: E402
import pelvis_packaging as P   # noqa: E402


def test_doc_is_research_only_and_block_is_current():
    txt = open(os.path.join(ROOT, "docs", "POWER_DIST_FIT_OPTIONS.md"), encoding="utf-8").read()
    assert "research only, no pick" in txt and "needs Craig's OK" in txt and "BOM unchanged" in txt
    assert "Pick A, B, C or none" in txt
    assert D.main(["--check"]) == 0
    bom = open(os.path.join(ROOT, "docs", "BOM.md"), encoding="utf-8").read()
    assert "GV200MAB-1" in bom and "Blue Sea 5028" in bom      # nothing replaced in the BOM
    dec = open(os.path.join(ROOT, "docs", "DECISIONS.md"), encoding="utf-8").read()
    assert "POWER_DIST_FIT_OPTIONS.md" in dec


def test_pick_is_a_call_for_review_and_bom_totals_unchanged():
    txt = open(os.path.join(ROOT, "docs", "POWER_DIST_FIT_OPTIONS.md"), encoding="utf-8").read()
    assert "Jade's call for Craig's review" in txt and "rear electronics pod" in txt
    assert [round(D.pod(n)["depth"]) for n in D.SIZES] == [84, 70, 63, 63, 83, 66]
    bom = open(os.path.join(ROOT, "docs", "BOM.md"), encoding="utf-8").read()
    assert bom.count("Pending Craig review, not in totals") >= 3
    spec = open(os.path.join(ROOT, "docs", "BOM.md"), encoding="utf-8").read()
    assert "EV100AAANA" in spec


def test_free_volumes_and_demands():
    free = {n: D.torso_free(n)[1] for n in D.SIZES}
    assert round(free["S"]) == -155 and round(free["M"]) == 391 and round(free["L"]) == 219 == round(free["HD"])
    assert round(free["HD-S"]) == 101 and round(free["HD-M"]) == 727
    assert round(5 * D.box(D.BLOCK5028)) == 1508 and round(D.box(D.GV200)) == 327
    # every option's 1a set is smaller than today's 1,835 cm3, and no option fits any torso (the finding of the page)
    bd = D.board()
    for k, (_, parts) in D.SETS.items():
        one_a = D.tot(parts)[0] + bd["vol"]
        assert one_a < 1835
        for n in D.SIZES:
            assert one_a + D.SENSORS + D.CS_ELEC > D.torso_free(n)[1], (k, n)
    assert abs(D.width_mm(20.0, 4) - 3.1) < 0.1 and abs(D.width_mm(117.9, 4) - 35.5) < 0.5   # IPC-2221, 20 C rise
    assert D.N_IN + D.N_OUT == 30


def test_generator_cli():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "bom", "power_dist_study.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout
