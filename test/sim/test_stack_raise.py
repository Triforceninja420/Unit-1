"""Front-stack raise (Craig 7:20 PM PT, kneel pad option 1): geometry checks in sim/mujoco/stack_raise.py. Sim / geometry ESTIMATES."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sim", "mujoco"))
import fidelity as F          # noqa: E402
import rsu_ankle as RA        # noqa: E402
import stack_raise as SR      # noqa: E402


def test_raised_chains_move_both_bays_and_keep_the_lug():
    for n in SR.SIZES:
        base = RA.chains(n, 1)
        for s in (0.0, 40.0):
            new = SR.raised_chains(n, s)
            for b, c in zip(base, new):
                assert abs(c["zc"] - (b["zc"] + s)) < 1e-9 and c["xc"] == b["xc"]
                assert (c["a"], c["yl"], c["c"]) == (b["a"], b["yl"], b["c"])          # the lug on the foot does not move
                assert abs(c["L"] - math.dist((c["a"], c["yl"], -c["c"]), (c["xc"] + c["d"] * c["rc"], c["yp"], c["zc"]))) < 1e-9
            if s == 0.0:
                assert all(abs(b["L"] - c["L"]) < 1e-6 for b, c in zip(base, new))
            else:
                assert all(0.8 * s < c["L"] - b["L"] <= s + 1e-9 for b, c in zip(base, new))       # the rod grows with the raise


def test_context_manager_restores_chains_and_leaves_other_sizes_alone():
    orig = RA.chains
    with SR.raised("M", 40.0):
        assert RA.chains("M", 1)[0]["zc"] == orig("M", 1)[0]["zc"] + 40.0
        assert RA.chains("L", 1)[0]["zc"] == orig("L", 1)[0]["zc"]
    assert RA.chains is orig


def test_as_drawn_stack_passes_the_repo_keep_outs_and_the_knee_length_is_not_changed():
    for n in SR.SIZES:
        k0 = SR.knock_on(n, 0.0)
        for ch in k0["k"]:
            assert ch["k1"] and ch["k3"] and ch["k4"] and ch["k2_max_flex_deg"] == 135, n
        k = SR.knock_on(n, SR.STACK_RAISE_MM[n])
        assert k["knee_to_u_mm"] == k0["knee_to_u_mm"]                                 # knee-to-ankle length untouched
        assert k["gap_bare_mm"] == k0["gap0_bare_mm"] > 2.0                           # both bays move together: the bay gap is the drawn one


def test_chosen_raise_keeps_every_keep_out_and_the_linkage_reaches_the_grid():
    for n in SR.SIZES:
        s = SR.STACK_RAISE_MM[n]
        assert s > 0
        k = SR.knock_on(n, s)
        assert k["reach"] == (121, 121) and k["jgrid_ok"], n
        assert 30.0 < k["mu_deg"][0] and k["mu_deg"][1] < 150.0, n                     # transmission angle window
        for ch in k["k"]:
            assert ch["k1"] and ch["k3"] and ch["k4"] and ch["k2_max_flex_deg"] == 135, (n, s, ch)
        assert k["pitch_nm"] >= k["use0_nm"] * 0 + 30.0 and k["roll_nm"] >= 25.0


def test_small_sizes_lower_bay_hits_the_thigh_in_the_middle_of_the_range():
    """S and HD-S: a 40 mm stack raise puts the lower bay into the thigh's sweep (K2: 42 / 38 deg of knee flexion instead of 135)."""
    for n, flex in (("S", 42), ("HD-S", 38)):
        k = SR.knock_on(n, 40.0)
        assert k["k"][1]["k2_max_flex_deg"] == flex and not k["k"][1]["k1"]
    for n in ("M", "HD-M", "L", "HD"):
        assert all(c["k2_max_flex_deg"] == 135 for c in SR.knock_on(n, 40.0)["k"])


def test_kneel_pads_follow_the_stack_and_the_lower_bay_only_raise_is_retired():
    assert all(v == 0.0 for v in F.RAISE_LOWER_MM.values())
    for n in SR.SIZES:
        up, lo = RA.chains(n, 1)
        pads = F.kneel_pads(n)
        s = SR.STACK_RAISE_MM[n]
        assert abs(pads[0][1] - (up["zc"] + s)) < 1e-9 and abs(pads[1][1] - (lo["zc"] + s)) < 1e-9
        assert F.kneel_pads(n, stack_mm=0.0)[0][1] == up["zc"]
