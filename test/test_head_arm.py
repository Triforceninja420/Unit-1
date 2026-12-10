"""Head design (item 38) and arm / wrist fit (item 40): generated blocks, fit checks, CAD table and bookkeeping."""
import os
import re
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "bom"))
sys.path.insert(0, os.path.join(ROOT, "sim"))
import head_design as H  # noqa: E402
import arm_wrist as A    # noqa: E402


def read(rel):
    return open(os.path.join(ROOT, rel), encoding="utf-8").read()


def test_generated_blocks_are_current():
    for s in ("head_design.py", "arm_wrist.py"):
        assert subprocess.run([sys.executable, os.path.join(ROOT, "bom", s), "--check"]).returncode == 0, s


def test_head_fits_at_every_size():
    for r in H.rows():
        g = r["g"]
        assert r["gap_mid"] >= 1.5 and r["gap_side"] >= 0.5, g["n"]                 # bare-frame gap rule 0.5 mm
        assert 2 * r["pitch"] + H.SERVO_STS3032[1] <= g["w"] - 2 * g["wall"], g["n"]   # two eye servos side by side
        assert r["cont"] < r["inner"], g["n"]
    assert H.geo("S")["de"] <= 16.0                                                  # docs/COMPONENT_DATA.md bound at S


def test_head_cad_table_matches_the_model():
    src = read("cad/head_shell.scad")
    rows = re.findall(r'\["([A-Z-]+)", ([\d.]+), ([\d.]+), ([\d.]+), ([\d.]+), ([\d.]+), (\d)\]', src.split("VARIANTS =")[1].split("V = ")[0])
    assert len(rows) == 6
    for n, s, d, w, h, k, skin in rows:
        g = H.geo(n)
        assert (float(d), float(w), float(h)) == (g["d"], g["w"], g["h"]) and float(skin) == g["skin"] and abs(float(s) - g["s"]) < 1e-9, n


def test_forearm_cannot_hold_three_servos_but_the_cross_section_fits():
    for n in A.SIZES:
        r = A.row(n)
        assert r["x_ok"], n
        assert r["short3"] > 15.0, n                       # three servos never fit with the 150 deg tongue
    assert A.row("S")["short2"] > 0 and A.row("HD-S")["short2"] > 0 and A.row("M")["short2"] < 0
    assert A.row("S")["short3_ks"] > 0 and A.row("M")["short3_ks"] < 0


def test_bookkeeping():
    r = read("README.md")
    for f in ("docs/HEAD_DESIGN.md", "docs/ARM_WRIST.md", "head_shell.scad", "head_design.py", "arm_wrist.py"):
        assert f in r, f
    d = read("docs/DECISIONS.md")
    e = d[d.index("head design (item 38) and arm / wrist fit (item 40)"):]
    for frag in ("Jade's calls", "Needs Craig's OK", "For the fabricator", "cannot hold its three servos"):
        assert frag in e, frag
