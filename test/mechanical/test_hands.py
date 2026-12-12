"""Hand design study (docs/mechanical/HAND_DESIGN.md, bom/hands.py): generated block, sourced catalog numbers and the study's claims."""
import os
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "bom"))
import hands as H  # noqa: E402


def test_generated_block_is_current():
    assert subprocess.run([sys.executable, os.path.join(ROOT, "bom", "hands.py"), "--check"]).returncode == 0


def test_catalog_numbers_match_the_datasheets():
    x = H.ACT["XL330-M288-T"]
    assert (x["mass_g"], x["stall"], x["rpm"], x["dims"]) == (18.0, 0.60, 123.0, (20.0, 34.0, 26.0))
    p = H.ACT["Pololu 3070"]
    assert (p["mass_g"], p["rpm"], p["dims"]) == (10.5, 33.0, (10.0, 12.0, 28.5))
    assert abs(p["stall"] - 11.0 * 0.0980665) < 1e-9 and abs(p["cont"] - 2.2 * 0.0980665) < 1e-9
    q = H.ACT["Pololu 2358"]
    assert (q["mass_g"], q["rpm"]) == (1.25, 500.0) and abs(q["stall"] - 8 * 0.00706155) < 1e-9


def test_swinging_finger_mass_is_under_100_g():
    for n in H.SIZES:
        for scheme in ("today", "rec", "dd"):
            assert H.per_finger(n, scheme)["swing"] < 100.0, (n, scheme)


def test_recommended_grip_against_the_targets():
    for n in H.SIZES:
        t = H.targets(n)
        o = H.option(n, "T2")
        assert 4 * o["cont"][1] >= t["knife"]                   # knife grip met at the rated torque, high sheath efficiency
        assert H.pin_limited(n)["hand_n"] < t["ms_m"]           # mass-scaled men's grip not reached under the pin limit
        assert 4 * H.option(n, "T4")["stall"][1] < 1.5 * t["lit_m"]
        assert H.option(n, "T4")["line_n"] > H.pin_double_shear_n()   # the literal-grip actuator overloads the pin


def test_leash_release_is_below_slip_and_tip():
    for n in H.SIZES:
        t = H.targets(n)
        assert t["release"] < t["slip"] < H.LEASH_N["median_at_least"] and t["release"] < t["tip"]


def test_direct_drive_costs_wrist_payload_and_inertia():
    for n in H.SIZES:
        dd = H.hand_delta_g(n, "dd")
        assert dd > 80.0
        assert H.arm(n, dd)["I"] > 1.15 * H.arm(n)["I"]
        assert H.wrist_payload(n, dd) < H.wrist_payload(n, 5 * H.PULLEY_G)
    assert not any(H.dd_fit(n)["dip_in_middle"] for n in H.SIZES)


def test_comb_caps_are_far_below_iso_ts_15066():
    assert H.SCALP_FORCE_CAP_N <= 0.05 * H.ISO["forehead_fs"]
    assert H.SCALP_FORCE_CAP_N / H.COMB_CONTACT_CM2 <= 0.2 * H.ISO["temple_ps"]
    assert H.COMB_PULL_CAP_N >= H.COMB_GF["wet"][0] * 9.80665 / 1000 * 0.9


import articulation as AR  # noqa: E402


def test_picks_are_marked_decided_in_the_doc():
    doc = open(os.path.join(ROOT, "docs", "mechanical", "HAND_DESIGN.md"), encoding="utf-8").read()
    assert "**Decided: 1c, 2a, 3a, 4a, 5a, 6b, 7a, 8a.**" in doc
    assert doc.count("DECIDED") == 9          # the summary line plus one mark per pick


def test_baseline_is_in_articulation_hands():
    assert (AR.HAND_SPOOL_MM, AR.HAND_MCP_PULLEY_S_MM, AR.HAND_PIP_PULLEY_S_MM) == (H.SPOOL_NEW, H.R_MCP_NEW, H.R_PIP_NEW)
    for n in H.SIZES:
        h = AR.hands(n)
        assert h["spool_mm"] == 3.0
        assert abs(h["hand_g"] - h["hand_prev_g"] - 5.0) < 1e-9
        assert abs(h["payload_g"] - H.wrist_payload(n, 5 * H.PULLEY_G)) < 1e-6, n
        a = AR.added_g(n)[0]["2 hands and wrists"]
        assert a["mcp_power_flexor_swap"] == 280.0 and a["larger_mcp_pip_pulleys"] == 10.0


def test_chest_pack_budget_with_the_power_flexors():
    assert abs(AR.power_flexor_cm3(False) - 249.0) < 0.5
    assert abs(AR.power_flexor_cm3(True) - 2 * AR.power_flexor_cm3(False)) < 1e-9
    assert H.chest_delta_g("S") == 280.0
    for n in AR.SIZES:
        c = AR.chest_with_flexors(n)
        assert c["after"] > 1.0, n                      # the chest volume budget is broken at every size (HN8)
        assert c["before"] <= 1.0, n                    # it held before pick 3a
        assert AR.totals_built(n)["new"][1] < AR.CAP_KG  # the mass cap is not broken


def test_packing_picks_resolve_the_chest_budget():
    """Craig 5:35 PM PT picks 1 and 2 (HN8): levers 1.5 x and 15 % (UNMEASURED), staggered layout by size, HD-S torso 87.5 mm (pod flush, Craig 6:08 PM PT; +11.6 mm at 5:35 PM PT); every compartment at or under 100 %."""
    assert (AR.PACK_HAND_LEVER, AR.STRUCT_LEVER, AR.HDS_TORSO_EXTRA_MM, AR.PACK_ARM) == (1.5, 0.15, 12.25, 2.0)
    assert AR.STAGGER == {"S": dict(upper=0, pelvis=0), "HD-S": dict(upper=0, pelvis=0), "M": dict(upper=0, pelvis=4),
                          "HD-M": dict(upper=2, pelvis=0), "L": dict(upper=3, pelvis=0), "HD": dict(upper=2, pelvis=0)}   # no forearm slots
    assert abs(AR.torso_dims("HD-S")[0] - 87.5) < 1e-9
    want = {"S": 99.5, "HD-S": 99.3, "M": 93.8, "HD-M": 98.0, "L": 90.2, "HD": 91.6}
    for n in AR.SIZES:
        s = AR.stagger_layout(n)
        assert abs(100 * s["chest"] - want[n]) < 0.06, n
        assert s["chest"] <= 1.0 and s["over_cm3"] == 0.0, n                    # the chest holds at every size (HD-S with 0.4 cm3 to spare: no margin)
        assert s["ua_ok"] and s["ua_fill"] <= 1.0 and s["fa_fill"] <= 1.0, n    # the arm compartments hold
        assert s["pel_fill"] <= 1.0, n
        assert AR.chest_with_flexors(n)["after"] > 1.0, n                       # on the old screen basis the chest is still over (the levers are what clear it)
        assert s["d_I_frac"] < 0.015 or s["k_up"] == 0, n                       # upper-arm servos add at most 1.3 % shoulder inertia, none at the elbow
    assert abs(AR.stagger_layout("M")["pel_fill"] - 0.91) < 0.01 and AR.stagger_layout("M")["pel_free"] > 250.0
    assert [AR.upper_arm_slots(n)["free"] for n in AR.SIZES] == [0, 0, 0, 2, 3, 2]
    assert AR.build("HD-S")["hand_parts"] == "no swap"                          # the pick 1 build ranking is left as approved (run at the pre-pick-2 torso depth)
    h = AR.hds_torso()
    assert abs(h["tot_g"] - 44.2) < 0.1 and h["rule"] == 87.5 and abs(h["new"] - 87.5) < 1e-9
