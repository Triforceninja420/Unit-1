"""Walk pass 8: feasibility-limited footstep planner (Jade, 2026-12-11; docs/sim/WALK_MODE_PASS8.md). Sim ESTIMATES.

Pass 7 showed the big sizes realise only 55-76 % of the planned speed: the feet land 30-45 % short of the planned
stride because the commanded DCM runs ahead of what the rated servos can follow (hip roll and knee at their torque
limit 22-32 % of the time at HD, L, HD-M), and the capture-point step adjustment then shortens every step.

This planner wraps gait4.plan with two feasibility limits, so the reference asks only for what the servos can realise:
- v_cap (m/s): the planned speed of every full step is capped; a step whose L / T exceeds it gets a longer period
  (T = L / v_cap), i.e. stride and period are limited together, not just one of them;
- w_s: step-width scale on the lateral foot offset (smaller lateral DCM swing per step = less hip-roll torque).
Both default to off (v_cap None, w_s 1.0), which reproduces gait4.plan exactly.
The calibration helper fits v_cap from a measured realised speed and a target tracking share."""
import math

import gait4 as G4

FEAS_DEFAULT = dict(v_cap=None, w_s=1.0)
W_S_RANGE = (0.75, 1.1)


def plan(z_c, half_width, P=None, scale=1.0):
    """gait4.plan with the feasibility limits; returns (steps, info) with info['v_plan'] the capped planned speed."""
    P = dict(FEAS_DEFAULT, **(P or {}))
    w_s = min(max(float(P["w_s"]), W_S_RANGE[0]), W_S_RANGE[1])
    steps, info = G4.plan(z_c, half_width * w_s, P, scale)
    v_cap = P["v_cap"]
    if v_cap:
        t_ds = float(P.get("t_ds", G4.PLAN_DEFAULT["t_ds"]))
        Ls, Ts = [], []
        for st in steps:
            L = abs(st["dxy"][0])
            T = st["t_ss"] + st["t_ds"]
            if L > 0 and L / T > v_cap:
                T = L / v_cap
                st["t_ss"] = round(T - st["t_ds"], 4)
            Ls.append(L); Ts.append(st["t_ss"] + st["t_ds"])
        if len(steps) > 1:                 # the closing step keeps the last period
            steps[-1]["t_ss"] = round(Ts[-2] - steps[-1]["t_ds"], 4)
            Ts[-1] = Ts[-2]
        nr = info["n_ramp"]
        steady = list(zip(Ls[nr:-1], Ts[nr:-1])) or [(Ls[0], Ts[0])]
        Lss, Tss = steady[-1]
        info = dict(info, T_steady=Tss, v_plan=Lss / Tss, b_steady=G4.dcm_offset(Lss, Tss, info["w"]), v_cap=v_cap, t_ds=t_ds)
    info["w_s"] = w_s
    return steps, info


def v_cap_for(v_realised, tracking_target=0.95):
    """The planned-speed cap that a walk realising v_realised would track at tracking_target."""
    return v_realised / max(tracking_target, 1e-6)


def peak_swing_speed_factor(swing_shape):
    """Peak / mean swing-foot speed: 1.875 for minimum-jerk (shape 0), 1 / (1 - a) for the trapezoid with fraction a."""
    a = float(swing_shape)
    return 1.875 if a <= 0 else 1.0 / (1.0 - min(a, 0.5))
