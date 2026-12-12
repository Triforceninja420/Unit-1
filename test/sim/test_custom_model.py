"""The "custom model" entry (sim/custom_model.json): Unit-1 with custom 2035-spec leg motors (Jade, 2026-12-12, Craig's 4:37 AM PT request).
It is its own model entry, not a size: it must stay out of sim/variants.py VARIANTS, and its cost note must not claim "buildable now".
Paper model only; no simulation is run here."""
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "sim"))
PATH = os.path.join(ROOT, "sim", "custom_model.json")
SIZES = ["S", "HD-S", "M", "HD-M", "L", "HD"]


@pytest.fixture(scope="module")
def model():
    with open(PATH, encoding="utf-8") as f:
        return json.load(f)


def test_entry_and_references(model):
    import variants
    assert model["name"] == "custom model"
    assert model["base_sizes_reference"]["order"] == SIZES
    assert set(SIZES) == set(variants.VARIANTS), "size table changed: re-check the custom model"
    assert "custom model" not in variants.VARIANTS and "custom_model" not in variants.VARIANTS
    assert "same_as_main" in model and "controller" in model["same_as_main"] and "skin" in model["same_as_main"]


def test_joint_specs_have_all_six_sizes(model):
    js = model["joint_specs_2035"]
    for joint, key in [("knee", "peak_Nm"), ("ankle_pitch", "peak_Nm_incl_rotor_term"), ("ankle_roll", "peak_Nm"),
                       ("hip_pitch", "peak_Nm"), ("hip_roll", "peak_Nm")]:
        assert list(js[joint][key]) == SIZES
        assert all(v > 0 for v in js[joint][key].values())
        assert js[joint]["source"]
    assert js["knee"]["peak_Nm"]["S"] == 12.7 and js["knee"]["peak_Nm"]["HD"] == 16.8      # E86 / ROADMAP
    assert js["ankle_pitch"]["peak_Nm_incl_rotor_term"]["L"] == 41.2                       # E100 / ROADMAP
    assert js["hip_pitch"]["peak_Nm"]["HD"] == 13.8 and js["hip_roll"]["peak_Nm"]["HD"] == 13.3
    assert js["ankle_pitch"]["minimum_supply_voltage_V"] == 18.0                          # E83 pick
    for joint in ("knee", "ankle_pitch", "hip_pitch", "hip_roll"):
        w0 = js[joint]["no_load_speed_rad_s_derived"]
        assert all(w0[s] > 0 for s in SIZES)


def test_interpretation_notes_recorded(model):
    text = " ".join(model["interpretation_notes"])
    assert "AK45-10" in text and "2035-SPEC knee" in text and "1.4" in text


def _unit(q, direct=2464.65, nre=1620.0, up=1.28):
    return (direct + nre / q) * up


def _robots(n, rounded):
    f = (lambda x: round(x)) if rounded else (lambda x: x)
    return 6 * f(_unit(2 * n)) + 4 * f(_unit(4 * n))


def test_source_estimate_recompute(model):
    est = model["build_cost"]["source_estimate_note"]
    assert "NOT THE DISPLAYED COST" in est["label"]
    m = est["recompute_method"]["page_inputs"]
    assert (m["direct_unit_assumption_usd"], m["base_lot_NRE_usd"], m["uplift"]) == (2464.65, 1620.0, 1.28)
    # the page's own shown values: 2 units = 4,192 each
    assert round(_unit(2)) == 4192
    for key, n in [("per_robot_5_robot_batch_usd", 5), ("per_robot_10_robot_batch_usd", 10), ("single_robot_prototype_set_usd", 1)]:
        assert est[key]["page_rounded_unit_prices"] == _robots(n, True)
        assert est[key]["unrounded_arithmetic"] == pytest.approx(_robots(n, False), abs=1e-5)
    bc = model["build_cost"]
    assert sum(v for k, v in bc["motors_per_robot"].items() if k != "total") == bc["motors_per_robot"]["total"] == 10


def test_companion_software_track(model):
    sw = model["companion_software_track"]
    assert sw["file"] == "docs/sim/CUSTOM_MODEL_SOFTWARE_TRACK.md" and "CONTINGENT" in sw["status"]
    assert "no implementation" in sw["status"]
    path = os.path.join(ROOT, sw["file"])
    assert os.path.exists(path)
    text = open(path, encoding="utf-8").read()
    assert "CONTINGENT" in text and "no implementation" in text.lower()


def test_build_cost_is_the_30k_reference_price(model):
    bc = model["build_cost"]
    assert bc["label"] == "ROUGH GUESS, NOT A QUOTE"
    assert bc["value_usd_per_robot"] == 30000
    assert bc["display"] == "$30,000 per robot (ROUGH GUESS; no vendor quote exists)"
    assert bc["provenance"] == "Craig ruling 2026-12-12 4:51 AM: $30,000 reference price."
    ruling = "Craig ruling 2026-12-12 4:48 AM: custom motors treated as orderable now; buildable today."
    assert bc["note"].startswith(ruling) and model["buildability"]["ruling"] == ruling
    assert "$30,000 per robot reference price (ROUGH GUESS)" in bc["note"]
    assert "no real vendor quote exists" in bc["note"] and "not computed from a vendor page" in bc["note"]
    assert "No real vendor quote exists" in model["buildability"]["caveat"]
    # the computed page estimates live only in the labeled provenance field, never in the displayed cost
    shown = json.dumps({k: v for k, v in bc.items() if k != "source_estimate_note"})
    for figure in ("33,204", "32,376", "39,844", "33,206", "32,376.96", "about 33", "63k"):
        assert figure not in shown, figure
    est = bc["source_estimate_note"]
    assert est["per_robot_range_usd"]["low"] != bc["value_usd_per_robot"]


def test_budget_bands(model):
    b = model["build_cost"]["budget_bands"]
    assert (b["under_usd"], b["over_usd"]) == (15000, 20000)
    assert "over $20,000" in b["estimate_lands_in"]
    assert model["build_cost"]["value_usd_per_robot"] > b["over_usd"]
