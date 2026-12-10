"""6S power system (docs/POWER_6S.md, bom/power_6s.py): the generated block is fresh and the key numbers hold."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "bom"))
sys.path.insert(0, os.path.join(ROOT, "sim"))


def test_block_is_fresh():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "bom", "power_6s.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_window_inside_the_ak45_driver_range():
    import power_6s as P6
    assert P6.AK_VIN[0] <= P6.V_FLOOR and P6.V_FULL <= P6.AK_VIN[1]
    assert P6.AK_VIN[0] <= P6.V_CELL_MIN


def test_bound_and_hds_cell_checks():
    import power_6s as P6
    assert abs(P6.bound6()[2] - 91.2) < 0.1 and abs(P6.bound6(5.0)[2] - 81.2) < 0.1
    h = P6.hds()
    assert abs(h["new"]["h"] - 123.1) < 0.1 and h["new"]["h"] < h["new"]["torso_h"]
    assert h["mass"][1] < P6.CAP_KG
    assert h["rms"] < P6.P50B_CONT_A and h["peak"] < P6.P50B_CONT_A
    assert 1.2 * h["peak"] > P6.P50B_CONT_A            # the stated shortfall against the 1.20 x rule
    assert h["sus"] > P6.P50B_CONT_A and h["bound"] > P6.P50B_CONT_A
