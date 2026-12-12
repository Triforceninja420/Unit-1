"""Six-foot full-size L paper model (sim/unit1_L_fullsize_6ft.json): the file loads, carries the 1830/584 scale factor, and the small L is unchanged."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "sim"))
PATH = os.path.join(ROOT, "sim", "unit1_L_fullsize_6ft.json")


def load():
    with open(PATH) as f:
        return json.load(f)


def test_loads_and_label():
    d = load()
    assert d["label"] == "six-foot target (1830 mm), full-size L"
    assert d["actuators_assigned"] is None


def test_scale_factor():
    d = load()
    k = d["scale_factor"]
    assert abs(k - 1830 / 584) < 1e-12
    assert d["geometry_mm"]["H"] == 1830
    assert abs(d["clearance"]["scaled_mm"] - 20.0 * k) < 1e-9
    assert abs(d["scale_powers"]["k4_static_torque"] - k ** 4) < 1e-9


def test_small_L_untouched():
    import variants as V
    assert V.VARIANTS["L"]["H"] == 584 and V.VARIANTS["L"]["s"] == 1.30
