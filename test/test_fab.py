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


def test_dock_variants_match():
    src = open(os.path.join(ROOT, "cad", "dock.scad"), encoding="utf-8").read()
    rows = dict((n, int(h)) for n, h in re.findall(r'\["(\w+)",\s*(\d+)\]', src))
    assert rows == {n: v["H"] for n, v in V.VARIANTS.items()}


def test_pin_stress_matches_approved_pin():
    # approved knee pin: about 74 MPa at 259 N on a 27 mm span (SCALE.md)
    assert abs(S.pin_stress(7.9375, 4.6355, 2.4, 3 * 8.79 * S.G, 27.0) - 74) < 1.0


def test_variant_knee_trend():
    m = [S.variant_rows(n, *V.total_kg(n))["hi"]["knee1"]["stall_margin"] for n in V.VARIANTS]
    assert m[0] > 1.5 and m[3] < 1.0 and m == sorted(m, reverse=True)
