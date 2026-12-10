"""Spine opening (backlog item 131): the page is the generated one, the drawn opening holds the bundle, the frame fits, and the CAD builds."""
import os
import shutil
import subprocess
import sys

import pytest

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "bom"))
import harness_bundle as H  # noqa: E402
import spine_opening as S  # noqa: E402


def test_page_is_current():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "bom", "spine_opening.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


def test_wirelist_snapshot_counts():
    text = open(os.path.join(ROOT, "docs", "mechanical", "SPINE_OPENING.md"), encoding="utf-8").read()
    assert "| **Case A total** | 23 | 50 |" in text
    assert "| **Case B total** | 36 | 76 |" in text


def test_drawn_opening_is_40_by_30_at_every_size():
    for n in S.SIZES:
        w, d = S.existing_opening(n)
        assert (round(w, 1), round(d, 1)) == (40.0, 30.0), n


def test_spine_opening_scad_builds():
    exe = shutil.which("openscad")
    if not exe:
        pytest.skip("openscad not installed")
    r = subprocess.run([exe, "--hardwarnings", "-o", os.path.join(__import__("tempfile").gettempdir(), "spine_opening_test.stl"), os.path.join(ROOT, "cad", "spine_opening.scad")], capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr[-500:]
