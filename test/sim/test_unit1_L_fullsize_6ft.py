"""Six-foot full-size L paper model (sim/unit1_L_fullsize_6ft.json): the file loads, carries the 1830/584 scale factor, and its
base matches the six-foot-owned frozen small-L snapshot sim/unit1_L_fullsize_6ft_base.json (no import of the small-scale variants module; decoupling D1)."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PATH = os.path.join(ROOT, "sim", "unit1_L_fullsize_6ft.json")
BASE = os.path.join(ROOT, "sim", "unit1_L_fullsize_6ft_base.json")


def load(p=PATH):
    with open(p) as f:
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


def test_base_matches_frozen_snapshot():
    d, b = load(), load(BASE)
    assert b["size"] == d["base_model"]["size"] == "L"
    assert b["H_mm"] == d["base_model"]["H_mm"] == 584
    assert b["s"] == d["base_model"]["s"] == 1.30
    assert b["standing_mm"] == d["base_model"]["standing_mm"]
    k = d["scale_factor"]
    assert abs(k - 1830 / b["H_mm"]) < 1e-12
    assert abs(d["clearance"]["scaled_mm"] - b["clearance_rule_mm"] * k) < 1e-9
    assert abs(d["mass_kg"]["total_with_full_skin"] - b["mass_full_kg"] * k ** 3) < 0.01


def test_no_small_scale_import():
    src = open(os.path.abspath(__file__)).read()
    assert ("import " + "variants") not in src
