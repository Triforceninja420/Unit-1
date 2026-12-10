"""Pelvis bay envelope (cad/pelvis_bay.scad), all six sizes: Craig's 4:19 AM PT calls (TinyBMS slot about 1.0 mm spare at L and HD;
HD-S and HD-M drawn with their current packs). The CAD is rendered with openscad --hardwarnings and its echoes are checked."""
import os
import re
import shutil
import subprocess

import pytest

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
SCAD = os.path.join(ROOT, "cad", "pelvis_bay.scad")
SIZES = ["S", "HD-S", "M", "HD-M", "L", "HD"]
pytestmark = pytest.mark.skipif(shutil.which("openscad") is None, reason="openscad missing")

# slot width and spare after the 9 mm TinyBMS (mm), from the CAD echoes
SLOT = {"S": (11.559, 2.559), "HD-S": (22.603, 13.603), "M": (24.356, 15.356), "HD-M": (14.95, 5.95),
        "L": (10.0, 1.0), "HD": (10.0, 1.0)}
BAY_H = {"S": 106.0, "HD-S": 123.1, "M": 106.0, "HD-M": 145.0, "L": 145.0, "HD": 145.0}


def echoes(size, part="assembly"):
    r = subprocess.run(["openscad", "--hardwarnings", "-D", f'variant="{size}"', "-D", f'part="{part}"',
                        "-o", os.path.join("/tmp", f"pelvis_bay_test_{size}_{part}.stl"), SCAD],
                       capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stderr[-800:]
    assert "WARNING" not in r.stderr and "ERROR" not in r.stderr, r.stderr[-800:]
    return r.stderr


@pytest.mark.parametrize("size", SIZES)
def test_slot_and_bay_height(size):
    out = echoes(size)
    m = re.search(r"TinyBMS slot ([\d.]+) mm, spare ([\d.]+) mm", out)
    assert m, out
    assert (round(float(m.group(1)), 3), round(float(m.group(2)), 3)) == SLOT[size], (size, m.groups())
    m = re.search(r"inner [\d.]+ x [\d.]+ x ([\d.]+) mm", out)
    assert float(m.group(1)) == BAY_H[size], (size, m.group(1))


@pytest.mark.parametrize("size", SIZES)
def test_hip_relief_keeps_every_content(size):
    out = echoes(size)
    m = re.search(r"hip-relief keep \(wall-less, >= 0.5\): pack ([\d.e+]+), TinyBMS ([\d.e+]+), converter decks ([\d.e+]+)", out)
    assert m, out
    for v in m.groups():
        assert float(v) >= 0.5, (size, m.groups())


def test_hd_sizes_draw_their_current_packs():
    assert "pack 6S1P build 67.65 x 46.1 x 73.15 (drawn); decks top" in echoes("HD-S")
    assert "pack Nexus 6S2P on end (drawn); decks tandem" in echoes("HD-M")
    for size in ("L", "HD"):
        assert "pack Nexus 6S2P on end (drawn); decks beside" in echoes(size)
    for size in ("S", "M"):
        assert "pack in the rear pod (6S1P)" in echoes(size)


def test_bay_part_renders_at_every_size():
    for size in SIZES:
        echoes(size, "bay")
