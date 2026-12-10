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
    for k in ["Variants", "Knee sim", "E-stop", "PROPOSED", "Craig-approved"]:
        assert k in s, k
    assert "CI paths" in read("docs/POLISH_NOTES.md")
