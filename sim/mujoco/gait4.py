"""Walk pass 4 gait planner (Jade, 2026-12-10; retired/docs/sim/WALK_MODE_PASS4.md). No hardware change. Every number is a sim ESTIMATE.

It sits on top of the DCM walker (dcm_walk.Walker) and plans the footstep list, so the walker's DCM law, capture-point
stepping and admittance stabiliser stay as they are. What it adds:

  1. Stride ramp. The step length grows from l0_frac x L to L over n_ramp steps (a person starts with short steps), so a
     long steady stride is reached without asking the first step for the whole DCM swing. The last step closes the feet.
  2. Energy-aware step timing (LIPM / DCM). For a periodic LIPM gait with step length L and step period T, the DCM sits
     b = L / (e^{w T} - 1) ahead of the stance foot at each step (Englsberger 2015; Khadiv 2016). The planner holds b at
     a target offset (gene b_off, a fraction of the foot length the ankle can cover), so each step's period is
     T = ln(1 + L / b) / w: longer steps take longer, but less than in proportion, so the speed rises with the stride.
     T is split into single support T - t_ds and double support t_ds, clipped to [t_min, t_max].
  3. Human gait features, taken from dcm_walk.DEFAULT and switched on as a set: heel strike (strike_deg, flat_t), the
     heel-to-toe ZMP roll (roll), heel rise and toe-off about the toe (MTP) axis on the articulated toes and ball pad
     (heel_deg, heel_t, heel_pre, heel_dx, push_deg), pelvic rotation (pelvis_yaw_deg), arm counter-swing (arm_amp_deg,
     elbow_deg) and trunk counter-rotation (torso_yaw_deg). HUMAN_ON gives the starting values; the search tunes them.

Imports without MuJoCo (CI tests the planner)."""
import math

G = 9.80665

# starting values of the human-gait features (ESTIMATES, Jade's call); scaled by size where lengths are involved
HUMAN_ON = dict(strike_deg=6.0, strike_ph=0.6, flat_t=0.08, roll=[-0.008, 0.02], heel_deg=12.0, heel_t=0.12,
                heel_pre=0.02, heel_dx=0.02, heel_ret=0.3, push_deg=6.0, clear_deg=4.0, pelvis_yaw_deg=3.0,
                arm_amp_deg=10.0, elbow_deg=15.0, torso_yaw_deg=3.0)

PLAN_DEFAULT = dict(L=0.10, l0_frac=0.5, n_ramp=4, b_off=0.03, t_ds=0.05, t_min=0.16, t_max=0.42, n_steps=14)


def step_period(L, b, w):
    """LIPM step period that keeps the DCM offset at b for step length L: T = ln(1 + L / b) / w."""
    return math.log(1.0 + max(L, 0.0) / max(b, 1e-4)) / w


def dcm_offset(L, T, w):
    """Inverse: DCM offset ahead of the stance foot for a periodic LIPM gait, b = L / (e^{w T} - 1)."""
    return L / max(math.exp(w * T) - 1.0, 1e-9)


def plan(z_c, half_width, P=None, scale=1.0):
    """Footstep list for dcm_walk.Walker.run: [dict(side, dxy, yaw, t_ss, t_ds)], dxy relative to the other foot.
    z_c: CoM height (m), half_width: lateral foot offset (m), scale: size scale for b_off. Returns (steps, info)."""
    P = dict(PLAN_DEFAULT, **(P or {}))
    w = math.sqrt(G / z_c)
    n, nr = int(P["n_steps"]), max(int(P["n_ramp"]), 1)
    b = P["b_off"] * scale
    steps, side, Ls, Ts = [], "L", [], []
    for k in range(n):
        if k == n - 1:
            L = 0.0                                              # closing step: feet together
        else:
            f = min(1.0, P["l0_frac"] + (1.0 - P["l0_frac"]) * k / nr)
            L = P["L"] * f
        T = step_period(L, b, w) if L > 0 else (Ts[-1] if Ts else P["t_min"] + P["t_ds"])
        T = min(max(T, P["t_min"] + P["t_ds"]), P["t_max"] + P["t_ds"])
        steps.append(dict(side=side, dxy=(L, half_width if side == "L" else -half_width), yaw=0.0,
                          t_ss=round(T - P["t_ds"], 4), t_ds=round(P["t_ds"], 4)))
        Ls.append(L); Ts.append(T)
        side = "R" if side == "L" else "L"
    steady = [(L, T) for L, T in zip(Ls[nr:-1], Ts[nr:-1])] or [(Ls[0], Ts[0])]
    Lss, Tss = steady[-1]
    info = dict(w=w, b=b, L_steady=Lss, T_steady=Tss, v_plan=Lss / Tss, b_steady=dcm_offset(Lss, Tss, w), n_ramp=nr)
    return steps, info


def steady_window(n_steps, n_ramp):
    """Touchdown indices (into Walker.events) of the steady part: after the ramp, before the closing step."""
    return min(n_ramp, n_steps - 3), n_steps - 2
