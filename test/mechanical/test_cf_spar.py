"""Optional CF spar inserts in the HD-family femur bar (JAD-65, checklist item 46): the generated doc block is current, the slots
clear the bay, the wire tunnel and the faces, the transformed-section stiffness gain and masses are in range, and the CAD renders
clean (when openscad exists) with numbers equal to the generator's; the wall_k 1.0 sizes are refused by the render's asserts."""
import os
import re
import shutil
import subprocess
import sys

import pytest

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "bom"))
import cf_spar as C  # noqa: E402


def read(rel):
    return open(os.path.join(ROOT, rel), encoding="utf-8").read()


def test_generated_block_is_current():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "bom", "cf_spar.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


@pytest.mark.parametrize("n", C.ORDER)
def test_slots_clear_everything(n):
    g = C.geo(n)
    assert g["wall"] >= 5.4 and g["beside"] >= 2.0
    for xs in g["xs"]:
        lo, hi = xs - g["slot_t"] / 2, xs + g["slot_t"] / 2
        wall_lo = g["xb0"] if xs < g["xc"] else g["xmed"] - g["wall"]
        assert lo >= wall_lo + 2.0 - 1e-9 and hi <= wall_lo + g["wall"] - 2.0 + 1e-9                          # inside its wall, 2 mm resin each side
        assert hi < g["xc"] - g["bay_w"] / 2 or lo > g["xc"] + g["bay_w"] / 2                                   # outside the bay
        assert abs(xs - g["xc"]) - g["slot_t"] / 2 > g["tunnel"] / 2                                            # outside the wire tunnel
    back, front = g["z0"]
    assert back >= -g["h"] + 1.5 - 1e-9 and front + g["slot_w"] <= g["h"] - 1.5 + 1e-9 and front - (back + g["slot_w"]) > 2.0
    assert g["len"] > 40 and g["pin_y"] - g["len"] > g["yt"] + 8.0 - 1e-9                                       # closes 8 mm short of the neck rounding


def test_stiffness_gain_and_mass():
    for n in C.ORDER:
        g = C.geo(n)
        s = C.section(g)
        gain_x = s["cf"]["ei_x"] / s["plain"]["ei_x"]
        gain_z = s["cf"]["ei_z"] / s["plain"]["ei_z"]
        assert 4.0 < gain_x < 9.0 and 4.0 < gain_z < 9.0, (n, gain_x, gain_z)
        assert s["plain"]["sig_r"] < 5.0 and s["cf"]["sig_r"] < s["plain"]["sig_r"] / 5            # strength is not the issue at 7 N.m
        m = C.masses(g, s)
        assert abs(m["cf_g"] - m["resin_g"]) < 0.5 and 3.0 < m["cf_g"] < 5.0


def test_bom_quantity_is_the_drawn_one():
    assert C.bom_qty_m() == 0.564
    assert 8 * C.geo("HD")["len"] / 1000.0 < 1.0                                                              # one 1 m bar is enough


def _render(variant, part, out):
    return subprocess.run(["openscad", "--hardwarnings", "-D", 'variant="%s"' % variant, "-D", 'part="%s"' % part, "-o", out, os.path.join(ROOT, "cad", "cf_spar.scad")],
                          capture_output=True, text=True)


@pytest.mark.skipif(shutil.which("openscad") is None, reason="openscad not installed")
@pytest.mark.parametrize("n", C.ORDER)
def test_cad_renders_and_echo_matches(n, tmp_path):
    for part in ("femur", "strips"):
        r = _render(n, part, str(tmp_path / (part + ".stl")))
        assert r.returncode == 0, r.stderr[-800:]
        assert "WARNING" not in r.stderr
    m = re.search(r"CF_SPAR (\S+) wall=(\S+) bw=(\S+) bd=(\S+) pin_y=(\S+) yt=(\S+) len=(\S+) xslot=\[(\S+), (\S+)\] z0=\[(\S+), (\S+)\] resin_beside=(\S+)", subprocess.run(
        ["openscad", "--hardwarnings", "-D", 'variant="%s"' % n, "-D", 'part="femur"', "-o", str(tmp_path / "f2.stl"), os.path.join(ROOT, "cad", "cf_spar.scad")], capture_output=True, text=True).stderr)
    assert m and m.group(1) == n
    g = C.geo(n)
    vals = [float(x.rstrip(",\"")) for x in m.groups()[1:]]
    exp = [g["wall"], g["bw"], g["bd"], g["pin_y"], g["yt"], g["len"], g["xs"][0], g["xs"][1], g["z0"][0], g["z0"][1], g["beside"]]
    for a, b in zip(vals, exp):
        assert abs(a - b) < 2e-3, (n, a, b)


@pytest.mark.skipif(shutil.which("openscad") is None, reason="openscad not installed")
@pytest.mark.parametrize("n", ["S", "M", "L"])
def test_thin_wall_sizes_are_refused(n, tmp_path):
    r = _render(n, "femur", str(tmp_path / "x.stl"))
    assert r.returncode != 0 and "wall_k 1.5" in r.stderr


def test_doc_states_the_option_and_the_limits():
    d = read("docs/mechanical/CF_SPAR_INSERTS.md")
    for frag in ("OPTION", "not in any total", "Jade's calls for Craig's review", "For the fabricator", "TBD", "ESTIMATE", "Notify me when this product is available", "1,800 MPa", "140 GPa"):
        assert frag in d, frag
