"""Head design (item 38) and arm / wrist fit (item 40): generated blocks, fit checks, CAD table and bookkeeping."""
import os
import re
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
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
    assert H.geo("S")["de"] <= 16.0                                                  # docs/parts/COMPONENT_DATA.md bound at S


def test_head_cad_table_matches_the_model():
    src = read("cad/head_shell.scad")
    rows = re.findall(r'\["([A-Z-]+)", ([\d.]+), ([\d.]+), ([\d.]+), ([\d.]+), ([\d.]+), (\d)\]', src.split("VARIANTS =")[1].split("V = ")[0])
    assert len(rows) == 6
    for n, s, d, w, h, k, skin in rows:
        g = H.geo(n)
        assert (float(d), float(w), float(h)) == (g["d"], g["w"], g["h"]) and float(skin) == g["skin"] and abs(float(s) - g["s"]) < 1e-9, n


def test_forearm_at_the_old_link_cannot_hold_three_servos_but_the_cross_section_fits():
    # the "before" of Craig's 2:53 AM PT 2026-12-10 decision: the joint-stop layout link (110 s mm) is unchanged
    for n in A.SIZES:
        r = A.row(n)
        assert r["x_ok"], n
        assert r["short3"] > 15.0, n                       # three servos never fit with the 150 deg tongue at the old link
    assert A.row("S")["short2"] > 0 and A.row("HD-S")["short2"] > 0 and A.row("M")["short2"] < 0
    assert A.row("S")["short3_ks"] > 0 and A.row("M")["short3_ks"] < 0


def test_lengthened_forearm_holds_the_three_servos_with_the_150_deg_elbow():
    want = {"S": 146.25, "HD-S": 154.75, "M": 153.75, "HD-M": 162.25, "L": 161.25, "HD": 166.0}     # Craig 2:53 AM PT: lengthen the forearm
    for n in A.SIZES:
        f = A.forearm(n)
        assert abs(f["new"] - want[n]) < 1e-9, n
        assert abs(f["short"]) < 1e-9 and abs(f["free"] - A.row(n)["need3"]) < 1e-9, n   # exactly the 89.5 mm stack, no margin
        assert 12.0 < f["grow_pct"] < 33.5, n                                              # the sweep's 13-33 % estimate
        assert abs(f["old"] - A.row(n)["L"]) < 1e-9 and f["new"] > f["old"], n
        assert abs(f["reach_new"] - f["reach_old"] - f["grow"]) < 1e-6, n                             # the upper arm is unchanged


def test_forearm_cad_table_matches_the_numbers():
    src = read("cad/forearm.scad")
    rows = re.findall(r'\["([A-Z-]+)",\s+([\d.]+),\s+([\d.]+),\s+([\d.]+),\s+([\d.]+),\s+([\d.]+),\s+([\d.]+),\s+([\d.]+)\]', src.split("VARIANTS =")[1].split("V = ")[0])
    assert len(rows) == 6
    for n, s, k, bw, bd, tongue, fl, old in rows:
        r, f = A.row(n), A.forearm(n)
        assert abs(float(bw) - r["bw"]) < 1e-3 and abs(float(bd) - r["bd"]) < 1e-3, n
        assert abs(float(k) - r["wall"] / A.WALL_MM) < 1e-9, n
        assert abs(float(tongue) - r["ss"]) < 1e-9 and abs(float(fl) - f["new"]) < 1e-9 and abs(float(old) - f["old"]) < 0.005, n


def test_forearm_mass_estimate_and_cap():
    import mass_budget as M
    for n in A.SIZES:
        pr, sk, sh, tot = A.mass_extra_g(n)
        assert min(pr, sk, sh) > 0 and abs(tot - (pr + sk + sh)) < 1e-9, n
        assert 50.0 < tot < 150.0, n                       # 58.6 to 137.2 g per robot (ESTIMATES)
        assert M.final(n)[1] + tot / 1000.0 < M.CAP_KG - 5.0, n   # the cap is not in question (headroom 9 kg and more)


def test_arm_torque_margins_at_s_stay_above_1_5():
    m = A.torque_margins_s()
    assert m["sh_new"] > m["sh_old"] and m["el_new"] > m["el_old"]
    assert m["sh_margin"] > 1.5 and m["el_margin"] > 1.5     # about 2.0x and 1.8x (ESTIMATE, S only)


def test_bookkeeping():
    r = read("README.md")
    for f in ("docs/mechanical/HEAD_DESIGN.md", "docs/mechanical/ARM_WRIST.md", "head_shell.scad", "head_design.py", "arm_wrist.py", "forearm.scad", "forearm_effect.py"):
        assert f in r, f
    d = read("docs/DECISIONS.md")
    e = d[d.index("head design (item 38) and arm / wrist fit (item 40)"):]
    for frag in ("Jade's calls", "Needs Craig's OK", "For the fabricator", "cannot hold its three servos"):
        assert frag in e, frag
