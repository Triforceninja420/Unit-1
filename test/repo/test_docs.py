"""Doc consistency: the systems spec exists, is linked, and the mass budget closes under the cap (bom/mass_budget.py CAP_KG)."""
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "bom"))
import mass_budget as MB  # noqa: E402


def read(rel):
    return open(os.path.join(ROOT, rel), encoding="utf-8").read()


def test_systems_spec_present_and_linked():
    spec = read("docs/overview/SYSTEMS_SPEC.md")
    assert "Conflicts with locked specs" in spec
    assert "SYSTEMS_SPEC.md" in read("README.md")
    assert "SYSTEMS_SPEC.md" in read("docs/overview/SCALE.md")


def test_two_rails_and_no_later_addon_wording():
    for rel in ["README.md", "docs/overview/DESIGN.md", "docs/overview/SCALE.md", "docs/overview/DIMENSION_SHEET.md", "docs/electrical/pinout.md"]:
        txt = read(rel)
        assert "later add-on" not in txt, rel
        assert "6.0–7.4 V rail" not in txt.replace("no separate 6.0–7.4 V rail", ""), rel


def test_mass_budget_fits_limit():
    """Totals in SYSTEMS_SPEC.md section 5 must stay under the cap (40.82 kg / 90 lb since Craig 3:02 PM PT 2026-12-10)."""
    spec = read("docs/overview/SYSTEMS_SPEC.md")
    row = [l for l in spec.splitlines() if l.startswith("| **Total**")][0]
    nums = [float(x.replace(",", "")) for x in re.findall(r"\*\*([\d,]+)\*\*", row)]
    assert len(nums) == 2 and nums[0] < nums[1] < MB.CAP_KG * 1000


def test_systems_spec_has_craigs_nine_sections():
    spec = read("docs/overview/SYSTEMS_SPEC.md")
    for head in ["## 1. Charging dock", "## 2. Thermal", "## 3. Skin mount", "## 4. Eyeballs", "## 5. Battery",
                 "## 6. Brain", "## 7. Jaw / lip-sync", "## 8. Emergency stop", "## 9. Voice"]:
        assert head in spec, head
    for phrase in ["IR beacon", "Battery at X percent. Returning to dock.", "Charging complete. Standing by.",
                   "thermal paste", "carbon fiber", "steel discs", "hemispheres", "iris", "pupil", "beat",
                   "TRAVEL", "failover", "companion app", "syllables", "Chest-cavity speaker array",
                   "printable dock design", "independent of firmware"]:
        assert phrase in spec, phrase
    conflicts = spec[spec.index("## 14. Conflicts"):]
    for item in "abcdefg":
        assert f"\n| {item} |" in conflicts, item
