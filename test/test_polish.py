"""Phase 6: README gallery points at real files, docs it links exist, spec sheet present."""
import os
import re

ROOT = os.path.join(os.path.dirname(__file__), "..")


def read(rel):
    return open(os.path.join(ROOT, rel), encoding="utf-8").read()


def test_gallery_images_exist():
    imgs = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", read("README.md"))
    assert len(imgs) == 5
    for p in imgs:
        assert os.path.exists(os.path.join(ROOT, p)), p


def test_linked_docs_exist():
    for p in re.findall(r"`((?:docs|cad|sim)/[\w./]+\.(?:md|scad|py))`", read("README.md")):
        assert os.path.exists(os.path.join(ROOT, p)), p


def test_spec_sheet_and_notes():
    s = read("docs/SPEC_SHEET.md")
    for k in ["Variants", "Knee sim", "E-stop", "Stance", "Craig-approved"]:
        assert k in s, k
    assert "CI paths" in read("docs/POLISH_NOTES.md")


def test_no_stale_status_wording():
    import glob
    files = ["README.md"] + sorted(glob.glob(os.path.join(ROOT, "docs", "*.md")))
    for f in files:
        rel = os.path.relpath(f, ROOT) if os.path.isabs(f) else f
        if rel.endswith("POLISH_NOTES.md") or rel.endswith("DECISIONS.md"):
            continue
        txt = read(rel)
        assert "PROPOSED" not in txt.replace("PROPOSED until", ""), rel
        assert "needs Craig sign-off" not in txt, rel


def test_flagged_for_review_section():
    t = read("docs/POLISH_NOTES.md")
    assert "## Flagged for review — could be improved" in t
    for k in ["8.6 mm", "2.13–14.06 mm", "1,158–1,208", "MX-64 hole pattern", "Hand-placed docking", "3× knee pin"]:
        assert k in t, k


def test_flagged_bom_items_present():
    t = read("docs/POLISH_NOTES.md")
    for k in ["Converter paralleling", "adjustable converter", "Blue Sea 5025", "dev-kit input", "ESP32-CAM", "one conductor"]:
        assert k in t, k


def test_pinout_has_no_unspecced_nodes():
    t = read("docs/pinout.md")
    assert "Left eye:" not in t and "0x022" in t  # the removal note names the old IDs once
    assert "CAN to the Orin" not in t
