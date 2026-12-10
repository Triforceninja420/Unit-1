"""AK45-10 knee flexion-stop pad (JAD-65, checklist item 45): the generated doc block is current, the closed-form proud height
agrees with a brute-force scan of the real yoke shape, the pad meets the JOINT_STOPS bumper rule (first contact at soft + 2 deg,
rigid at soft + 5 deg, at least 2 mm thick, at most 50 % compression), the pocket keeps clear of the motor bore, the bay and the
cable channel, and the CAD renders clean (when openscad exists) with numbers equal to the generator's."""
import math
import os
import re
import shutil
import subprocess
import sys

import pytest

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "bom"))
import knee_pad as K  # noqa: E402


def read(rel):
    return open(os.path.join(ROOT, rel), encoding="utf-8").read()


def test_generated_block_is_current():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "bom", "knee_pad.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


@pytest.mark.parametrize("n", K.ORDER)
def test_proud_height_matches_the_brute_force_scan(n):
    g = K.geo(n)
    assert 1.4 < g["p"] < 1.6
    assert abs(K.corner_gap(g, K.PHI_B) - g["p"]) < 1e-9
    assert abs(-K.top_gap(g, 140.0) - g["p"]) < 0.02                  # the face lands 'p' into the pad's free surface
    assert abs(K.top_gap(g, 137.0)) < 0.03                              # first contact at 137 deg = soft + 2
    assert 136.9 < K.first_contact_deg(g) < 137.1


@pytest.mark.parametrize("n", K.ORDER)
def test_pad_is_clear_until_the_bumper_angle(n):
    g = K.geo(n)
    for th in (-5.0, 0.0, 60.0, 120.0, 130.0, 135.0, 136.0):
        assert K.top_gap(g, th, nsamp=12) > 0.4, (n, th)
    assert K.top_gap(g, 135.0) > 0.9                                    # the seated-crouch soft stop does not load the pad


@pytest.mark.parametrize("n", K.ORDER)
def test_bumper_rule_and_pocket_clearances(n):
    g = K.geo(n)
    assert g["t"] >= 2.0 and g["p"] / g["t"] <= 0.45 + 1e-9 and g["depth"] >= 1.9
    assert g["x0"] >= 1.5 + 3.0 and g["x1"] <= 50.2 - 3.0 + 1e-9 and g["x1"] - g["x0"] >= 20
    # pocket floor, nearest corner to the axis, stays 2 mm outside the motor bore
    assert math.hypot(g["ya"], g["zfloor"]) >= g["bore"] / 2 + 2.0
    # the pad sits distal of the lightening bay and its key holes keep 2 mm from the neck's front cable channel (6 mm deep)
    s, k = K.AK_V[n]
    pin_y, yt = 100.0 * s, g["Rb"] + 12.0 * s
    bay_end = -pin_y + 15.0 * s + min(62.1, pin_y - yt - 3.0 - 15.0 * s)
    assert g["yb"] > bay_end
    assert g["zfloor"] + 1.5 < g["h"] - 6.0 - 2.0
    assert g["nkey"] == 3


def test_stats_are_sane():
    for n in K.ORDER:
        q = K.pad_stats(K.geo(n))
        assert 1.0 < q["mass"] < 2.5 and 0.5 < q["pocket_mass"] < 1.5
        assert abs(q["E"] - 3 * 22 * 0.00689476 / 1.75) < 1e-9
        assert 150 < q["f7"] < 260


def _render(args, out):
    r = subprocess.run(["openscad", "--hardwarnings"] + args + ["-o", out, os.path.join(ROOT, "cad", "knee_pad.scad")], capture_output=True, text=True)
    return r


@pytest.mark.skipif(shutil.which("openscad") is None, reason="openscad not installed")
@pytest.mark.parametrize("n", K.ORDER)
def test_cad_renders_and_echo_matches(n, tmp_path):
    for part in ("femur", "pad"):
        r = _render(["-D", 'variant="%s"' % n, "-D", 'part="%s"' % part], str(tmp_path / (part + ".stl")))
        assert r.returncode == 0, r.stderr[-800:]
        assert "WARNING" not in r.stderr
    m = re.search(r'KNEE_PAD (\S+) s0=(\S+) s1=(\S+) p=(\S+) t=(\S+) depth=(\S+) ya=(\S+) yb=(\S+) x0=(\S+) x1=(\S+) nkey=(\d+)', r.stderr)
    assert m and m.group(1) == n
    g = K.geo(n)
    for key, val in zip(("s0", "s1", "p", "t", "depth", "ya", "yb", "x0", "x1"), m.groups()[1:10]):
        assert abs(float(val) - g[key]) < 2e-3, (n, key, val, g[key])
    assert int(m.group(11)) == g["nkey"]


@pytest.mark.skipif(shutil.which("openscad") is None, reason="openscad not installed")
def test_assembly_renders_at_the_hard_stop(tmp_path):
    r = _render(["-D", 'variant="S"', "-D", 'part="assembly"', "-D", "knee=140"], str(tmp_path / "a.stl"))
    assert r.returncode == 0, r.stderr[-800:]
    assert "WARNING" not in r.stderr


def test_doc_states_the_rule_and_the_limits():
    d = read("docs/mechanical/KNEE_PAD.md")
    for frag in ("137°", "135°", "140°", "JOINT_STOPS.md", "Jade's calls for Craig's review", "For the fabricator", "TBD until the tibia is drawn", "ESTIMATE"):
        assert frag in d, frag
