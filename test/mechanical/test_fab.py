"""Phase 5: FAB_GUIDE present with the dock, dock SCAD table matches the variants, variant sim sane."""
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "sim"))
import unit1_sim as S  # noqa: E402
import variants as V  # noqa: E402


def test_fab_guide_sections():
    t = open(os.path.join(ROOT, "docs", "build", "FAB_GUIDE.md"), encoding="utf-8").read()
    for h in ["## 1. Pick a variant", "## 2. Printers and materials", "## 3. Machined and cut metal parts", "## 4. Servo list",
              "## 5. Assembly order", "## 6. Skin-on thermals", "## 7. Printable charging dock (`cad/dock.scad`)"]:
        assert h in t, h
    assert "kill switch on the main feed" in t
    assert "knee_assist.scad" in t and "tendon_takeup.scad" in t


def test_dock_variants_match():
    src = open(os.path.join(ROOT, "cad", "dock.scad"), encoding="utf-8").read()
    rows = dict((n, int(h)) for n, h in re.findall(r'\["([\w-]+)",\s*(\d+)\]', src))
    assert {n: h for n, h in rows.items() if n in V.VARIANTS} == {n: v["H"] for n, v in V.VARIANTS.items()}
    assert rows.get("HD-S") == 483 and rows.get("HD-M") == 550                # adopted 11:58 PM PT: 449 mm x s rounded


def test_pin_stress_matches_approved_pin():
    # approved knee pin: about 75 MPa at 263 N (3 x 8.95 kg) on a 27 mm span (SCALE.md)
    assert abs(S.pin_stress(7.9375, 4.6355, 2.4, 3 * 8.95 * S.G, 27.0) - 75) < 1.0


def test_l_knee_pin_is_three_eighths_inch():
    # Craig 2026-12-09 10:59 PM PT: L knee pin 5/16 -> 3/8 in (9.525 / 6.223 mm), same as HD
    assert V.VARIANTS["L"]["pin"] == V.VARIANTS["HD"]["pin"] == (9.525, 6.223)
    assert V.VARIANTS["S"]["pin"] == V.VARIANTS["M"]["pin"] == (7.9375, 4.6355)
    scad = open(os.path.join(ROOT, "cad", "unit1_master.scad"), encoding="utf-8").read()
    assert re.search(r'\["L",\s*1\.30,\s*1\.0,\s*9\.525,\s*6\.223,\s*584\]', scad)
    assist = open(os.path.join(ROOT, "cad", "knee_assist.scad"), encoding="utf-8").read()
    assert 'variant == "L"' in assist and "9.525" in assist
    L = V.VARIANTS["L"]
    assert S.pin_stress(*L["pin"], 2.4, 3 * 8.95 * S.G, 27.0) < S.pin_stress(7.9375, 4.6355, 2.4, 3 * 8.95 * S.G, 27.0)


def test_fab_thermal_table_matches_sim():
    t = open(os.path.join(ROOT, "docs", "build", "FAB_GUIDE.md"), encoding="utf-8").read()
    for n in V.VARIANTS:
        r = S.variant_rows(n, *V.total_kg(n))
        rows, need = r["hi"]["pcm"]
        rows_lo, need_lo = r["lo"]["pcm"]
        assert f"{rows[0]['minutes']:.1f}–{rows_lo[0]['minutes']:.1f} min" in t, n
        assert f"{r['hi']['runtime']:.1f}–{r['lo']['runtime']:.1f} min" in t, n


def test_knee_assist_and_takeup_scad_match_sim():
    src = open(os.path.join(ROOT, "cad", "knee_assist.scad"), encoding="utf-8").read()
    assert "drum_r     = 0.4 * bone_depth" in src
    for n in V.VARIANTS:
        v = V.VARIANTS[n]
        assert abs(S.drum_radius_mm(n) - 0.4 * 22.0 * v["s"] * (1 + (v["wall_k"] - 1) / 2)) < 1e-9
    tk = open(os.path.join(ROOT, "cad", "tendon_takeup.scad"), encoding="utf-8").read()
    assert f"stroke      = {S.TAKEUP_STROKE_MM:.1f};" in tk


def test_gait_gap_fit_lowering_and_release_are_documented():
    doc = open(os.path.join(ROOT, "docs", "mechanical", "GAIT_GAP_PROPOSAL.md"), encoding="utf-8").read()
    for h in ("## 13. Fit check", "## 14. Power loss", "## 15. Stage-2 spring release", "## 16. Craig's 10:59 PM PT decisions"):
        assert h in doc, h
    assert "does NOT fit" in doc and "-28.50" in doc.replace("−", "-")
    scad = open(os.path.join(ROOT, "cad", "knee_assist.scad"), encoding="utf-8").read()
    for name in ("module keeper()", "module gate()", "release_deg   = 100.0", 'part == "assembly_release"'):
        assert name in scad, name
    bom = open(os.path.join(ROOT, "bom", "build_bom.py"), encoding="utf-8").read()
    assert "Knee second assist spring" in bom and "release keeper" in bom and "Controlled-lowering reserve" in bom
    # the AK60-6 swap must not have touched the BOM
    assert "AK60" not in bom
    # engagement angles: M 60, L 56, HD 52
    assert 'engage_deg = (variant == "HD") ? 52.0 : (variant == "L") ? 56.0 : 60.0' in scad
