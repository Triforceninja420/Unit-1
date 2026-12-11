"""Walk pass 8: committed evaluation sets (sim/mujoco/eval_sets8.py), the feasibility-limited planner (sim/mujoco/feas8.py) and the dcm_walk stabilizer / stop-fix defaults."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "sim", "mujoco"))
import eval_sets8 as E  # noqa: E402


def test_sets_disjoint():
    sel = {E.key(pv) for _, pv in E.selection_sets()}
    for name, s in E.validation_sets().items():
        assert not sel & {E.key(pv) for _, pv in s}, name
    assert not {E.key(pv) for _, pv in E.HOLD} & {E.key(pv) for _, pv in E.FRESH}


def test_seeds_disjoint():
    sel = {pv.get("seed", 0) for _, pv in E.selection_sets()}
    for s in E.validation_sets().values():
        assert not sel & {pv.get("seed", 0) for _, pv in s if "seed" in pv}


def test_fresh_matches_its_draw():
    assert E.draw_fresh() == E.FRESH


def test_sizes_and_names_unique():
    assert (len(E.ROBUST), len(E.TUNE), len(E.HOLD), len(E.FRESH)) == (9, 10, 6, 8)
    names = [n for s in (E.ROBUST, E.TUNE, E.HOLD, E.FRESH) for n, _ in s]
    assert len(names) == len(set(names))


def test_digest_stable():
    assert E.digest() == E.digest() and len(E.digest()) == 64


def test_floor_sets_disjoint_and_match_floor_test():
    import floor_generalization8 as F8
    tune = {f for _, f in E.FLOOR_TUNE}
    ev = {f for _, f in E.FLOOR_EVAL}
    assert not tune & ev
    fam = {(k, lv) for k, levels in F8.FAMILIES.items() for _, lv in levels}
    assert ev <= fam
    assert not tune & fam


def test_slope_episodes_reproducible_and_in_range():
    import floor_generalization8 as F8
    for r in E.SLOPE_RANGES:
        a, b = E.slope_episodes(r), E.slope_episodes(r)
        assert a == b and len(a) == len(E.selection_sets())
        for name, pv, fl in a:
            (k, (p, t)), (k2, mu) = fl
            assert k == "grav2" and abs(p) <= r and abs(t) <= r and k2 == "mu_abs" and E.SLOPE_MU[0] <= mu <= E.SLOPE_MU[1]
    for fam, sgn in (("slope_up", 1), ("slope_down", -1)):
        assert all(abs(x - y) < 1e-9 for x, y in zip(E.gravity_slope(sgn * 1.0, 0.0), F8.gravity_for(fam, 1.0)))
    assert all(abs(x - y) < 1e-9 for x, y in zip(E.gravity_slope(0.0, 1.0), F8.gravity_for("tilt", 1.0)))


# ---- walk pass 8 feasibility-limited planner (sim/mujoco/feas8.py) and the dcm_walk stabilizer / stop-fix defaults
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "sim", "mujoco"))
import feas8  # noqa: E402
import gait4 as G4  # noqa: E402

G = dict(L=0.0878, l0_frac=0.303, n_ramp=3, b_off=0.0218, t_ds=0.0205, t_min=0.2136, t_max=0.42, n_steps=14)


def test_off_reproduces_gait4():
    a = G4.plan(0.62, 0.05, G, 1.3)
    b = feas8.plan(0.62, 0.05, G, 1.3)
    assert a[0] == b[0]
    assert abs(a[1]["v_plan"] - b[1]["v_plan"]) < 1e-12


def test_v_cap_limits_every_step():
    st, info = feas8.plan(0.62, 0.05, dict(G, v_cap=0.25), 1.3)
    for s in st[:-1]:
        L = abs(s["dxy"][0])
        assert L / (s["t_ss"] + s["t_ds"]) <= 0.25 + 1e-3
    assert info["v_plan"] <= 0.25 + 1e-3
    assert st[-1]["dxy"][0] == 0.0


def test_width_scale_and_clip():
    st, _ = feas8.plan(0.62, 0.05, dict(G, w_s=0.9), 1.3)
    assert abs(abs(st[0]["dxy"][1]) - 0.045) < 1e-9
    st, info = feas8.plan(0.62, 0.05, dict(G, w_s=0.1), 1.3)
    assert info["w_s"] == feas8.W_S_RANGE[0]


def test_helpers():
    assert abs(feas8.v_cap_for(0.19, 0.95) - 0.2) < 1e-9
    assert feas8.peak_swing_speed_factor(0.0) == 1.875
    assert abs(feas8.peak_swing_speed_factor(0.25) - 4 / 3) < 1e-9


def test_stabilizer_off_by_default_and_gravity_frame():
    """Walk pass 8 continuous stabilizer (docs/sim/WALK_MODE_PASS8.md): off unless stab=True; zero gains by default."""
    import numpy as np
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "sim", "mujoco"))
    import dcm_walk as DW
    D = DW.DEFAULT
    assert D["stab"] is False and D["stab_est"] is False
    assert tuple(D["stab_k_ank"]) == (0.0, 0.0) and tuple(D["stab_k_hip"]) == (0.0, 0.0) and D["stab_ki"] == 0.0
    assert D["stab_imu"] == 0.0 and D["stab_gait"] == 1.0
    assert not any(k in D for k in ("stop_fb", "stop_k_adm", "stop_adm_lim", "stop_k_xi"))   # old stop-balance folded into stab_*
    # the three stop fixes (Craig 2:06 PM PT) are opt-in and off by default
    assert D["rec_step"] is False and D["crouch_dz"] == 0.0 and D["pre_ank_deg"] == 0.0 and D["pre_hip_deg"] == 0.0
    # IMU model: on a level floor the gravity frame is the identity; on a slope it maps gravity onto -z
    assert np.allclose(DW._grav_frame([0, 0, -9.81]), np.eye(3))
    a = np.radians(1.0)
    g = np.array([-9.81 * np.sin(a), 0.0, -9.81 * np.cos(a)])
    R = DW._grav_frame(g)
    assert np.allclose(R @ (g / 9.81), [0, 0, -1], atol=1e-9) and np.allclose(R @ R.T, np.eye(3), atol=1e-12)
