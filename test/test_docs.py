"""Doc consistency: the systems spec exists, is linked, and the 15 kg budget closes."""
import os
import re

ROOT = os.path.join(os.path.dirname(__file__), "..")


def read(rel):
    return open(os.path.join(ROOT, rel), encoding="utf-8").read()


def test_systems_spec_present_and_linked():
    spec = read("docs/SYSTEMS_SPEC.md")
    assert "Conflicts with locked specs" in spec
    assert "SYSTEMS_SPEC.md" in read("README.md")
    assert "SYSTEMS_SPEC.md" in read("docs/SCALE.md")


def test_two_rails_and_no_later_addon_wording():
    for rel in ["README.md", "docs/DESIGN.md", "docs/SCALE.md", "docs/DIMENSION_SHEET.md", "docs/pinout.md"]:
        txt = read(rel)
        assert "later add-on" not in txt, rel
        assert "6.0–7.4 V rail" not in txt.replace("no separate 6.0–7.4 V rail", ""), rel


def test_mass_budget_fits_limit():
    """Totals in SYSTEMS_SPEC.md section 5 must stay under the 15 kg limit."""
    spec = read("docs/SYSTEMS_SPEC.md")
    row = [l for l in spec.splitlines() if l.startswith("| **Total**")][0]
    nums = [float(x.replace(",", "")) for x in re.findall(r"\*\*([\d,]+)\*\*", row)]
    assert len(nums) == 2 and nums[0] < nums[1] < 15000
