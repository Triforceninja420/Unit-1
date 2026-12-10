"""Regenerative braking on the 6S bus (docs/electrical/REGEN_BRAKING.md, bom/regen_study.py): the generated block is fresh; the clamp covers the bound; D1 stays blocking."""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "bom"))
sys.path.insert(0, os.path.join(ROOT, "sim"))
sys.path.insert(0, os.path.join(ROOT, "sim", "mujoco"))


def _read(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return f.read()


def test_block_is_fresh():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "bom", "regen_study.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_clamp_covers_the_bound_and_stays_under_the_driver_limit():
    import regen_study as R
    assert R.V_OFF < R.V_ON < R.V_DRV_MAX
    for n in R.ORDER:
        t = R.two_knees(n)
        ex = t["bound"] - R.leg_sink(True)
        assert ex > 0
        assert R.V_ON ** 2 / R.R_CLAMP >= ex, n          # clamp power at its turn-on voltage covers the excess
        assert R.V_ON + R.overshoot_v(ex) < R.V_DRV_MAX, n


def test_commanded_motions_stay_under_the_standing_sink():
    import regen_study as R
    for n in R.ORDER:
        t = R.two_knees(n)
        assert t["lower"] < R.leg_sink(True), n            # controlled lowering never lifts the bus
        assert t["fast"] < R.leg_sink(True), n
        assert t["walk"] < R.leg_sink(False), n
        assert t["walk"] > R.leg_sink(True), n             # the walking weight acceptance does exceed idle: the clamp is for it


def test_pack_would_not_accept_regen_at_full_charge():
    import regen_study as R
    for n in R.ORDER:
        r = R.pack_side(n, R.two_knees(n)["bound"] - R.leg_sink(True))
        assert r["cell"] > 4.20, n                         # above the P50B charge limit, so D1 must block


def test_pulse_rating_and_dock_ovp_trip():
    import regen_study as R
    import dock_study as DS
    assert R.OVC_V == DS.OVC_V == 26.2
    assert R.V_ON < R.OVC_V + 0.2


def test_doc_requires_a_blocking_d1_and_the_bench_item():
    d = _read("docs/electrical/REGEN_BRAKING.md")
    assert "D1 stays reverse-blocking" in d and "B42" in d
    assert "Jade's call for Craig's review" in d and "For the fabricator" in d
    b = _read("docs/BENCH_PROCEDURES.md")
    assert re.search(r"^### B42\.", b, re.M)
    assert "| B42 |" in b
