"""Speed controller v1 (sim/mujoco/speed_ctrl.py, docs/sim/SPEED_CONTROLLER.md): speed profile, footstep MPC constraints, the
backward-recursion DCM offsets, the plan_fn contract and the grounded-run switch. No MuJoCo needed (CI has none)."""
import math
import os
import sys

import pytest

np = pytest.importorskip("numpy")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "sim", "mujoco"))
import speed_ctrl as S  # noqa: E402
import walk_speed_2030 as W  # noqa: E402


def test_profile_ramps_holds_and_stops():
    v, n_up = S.v_profile(dict(S.MPC_DEFAULT, v_target=0.6, accel=0.2, n_hold=3, n_down=2))
    assert v[:n_up] == pytest.approx([0.2, 0.4, 0.6])
    assert v[n_up:n_up + 3] == [0.6] * 3
    assert v[-1] < v[-2] < 0.6


def test_mpc_respects_limits():
    leg = W.LEG_M["M"]
    m = dict(S.MPC_DEFAULT, v_target=1.2, accel=0.1, n_hold=4)
    st, w0 = W.actuator_set("M", "2030")["hip_pitch"]
    vsw = w0 * leg * m["swing_frac"]
    seq, n_up = S.mpc_steps(m, leg, math.sqrt(9.80665 / 0.3), 1.15, vsw)
    Lp = m["l0"] * leg
    for L, T, tds, v in seq:
        assert L <= m["lmax"] * leg + 1e-9 and m["t_min"] - 1e-9 <= T <= m["t_max"] + 1e-9
        assert abs(L - Lp) <= m["dl_max"] * leg + 1e-9
        assert m["swing_peak"] * 2 * L / (T - tds) <= vsw + 1e-9
        Lp = L


def test_dcm_offsets_rest_and_forward():
    w = math.sqrt(9.80665 / 0.3)
    off = S.dcm_offsets([(0.1, 0.2, 0.02, 0.5)] * 5 + [(0.0, 0.2, 0.02, 0.0)], w)
    assert off[-1] == pytest.approx(0.0)
    assert all(o > 0 for o in off[:-1])


def test_plan_fn_contract_and_run_mode():
    fn = S.make_plan_fn("HD-M", dict(v_target=1.2))
    steps, info = fn(0.3, 0.05, {}, 1.225)
    assert steps[-1]["dxy"][0] == 0.0 and all(k in info for k in ("n_ramp", "T_steady", "v_plan", "L_steady"))
    assert S.froude(1.2, W.LEG_M["HD-M"]) > S.FR_RUN        # grounded-run mode is on at 1.2 m/s for HD-M (Craig pick 1)
    assert S.froude(0.5, W.LEG_M["HD-M"]) < S.FR_RUN
    assert "HYPOTHETICAL" in S.LABEL
