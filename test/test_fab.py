"""Phase 5: FAB_GUIDE present with the dock, dock SCAD table matches the variants, variant sim sane."""
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "sim"))
import unit1_sim as S  # noqa: E402
import variants as V  # noqa: E402


def test_fab_guide_sections():
    t = open(os.path.join(ROOT, "docs", "FAB_GUIDE.md"), encoding="utf-8").read()
    for h in ["## 1. Pick a variant", "## 2. Printers and materials", "## 3. Machined and cut metal parts", "## 4. Servo list",
              "## 5. Assembly order", "## 6. Skin-on thermals", "## 7. Printable charging dock (`cad/dock.scad`)"]:
        assert h in t, h
    assert "kill switch on the main feed" in t
    assert "knee_assist.scad" in t and "tendon_takeup.scad" in t


def test_dock_variants_match():
    src = open(os.path.join(ROOT, "cad", "dock.scad"), encoding="utf-8").read()
    rows = dict((n, int(h)) for n, h in re.findall(r'\["(\w+)",\s*(\d+)\]', src))
    assert rows == {n: v["H"] for n, v in V.VARIANTS.items()}


def test_pin_stress_matches_approved_pin():
    # approved knee pin: about 75 MPa at 263 N (3 x 8.95 kg) on a 27 mm span (SCALE.md)
    assert abs(S.pin_stress(7.9375, 4.6355, 2.4, 3 * 8.95 * S.G, 27.0) - 75) < 1.0


def test_fab_thermal_table_matches_sim():
    t = open(os.path.join(ROOT, "docs", "FAB_GUIDE.md"), encoding="utf-8").read()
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
