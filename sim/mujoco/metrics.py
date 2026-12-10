"""Metrics for the Unit-1 tier tests (all computed from gait.execute logs; SI units unless the name says otherwise)."""
import math

import numpy as np

CHI2_95_2DOF = 5.991   # 95 % prediction ellipse, 2 dof


def cop_sway(cop, dt):
    """CoP path length (mm), mean velocity (mm/s), 95 % ellipse area (mm^2), RMS (mm) of a (T,2) CoP series in m."""
    c = np.asarray(cop, float)
    c = c[~np.isnan(c).any(1)] * 1000.0
    path = float(np.sum(np.linalg.norm(np.diff(c, axis=0), axis=1)))
    cov = np.cov((c - c.mean(0)).T)
    area = float(math.pi * CHI2_95_2DOF * math.sqrt(max(np.linalg.det(cov), 0.0)))
    rms = float(np.sqrt(np.mean(np.sum((c - c.mean(0)) ** 2, 1))))
    return dict(path_mm=path, mean_vel_mm_s=path / (len(c) * dt), ellipse95_mm2=area, rms_mm=rms)


def torque_load(robot, log):
    """Peak |tau| / stall and RMS |tau| / continuous rating per actuator, and the longest saturation run (s)."""
    tau = np.abs(np.asarray(log["tau"]))
    peak = tau.max(0) / robot.stall
    cont = np.array([robot.meta["servos"][a["servo"]].get("cont_nm", np.nan) for a in robot.meta["actuators"]], float)
    rms = np.sqrt((tau ** 2).mean(0)) / cont
    out = {}
    for i, n in enumerate(robot.names):
        out[n] = dict(peak_frac_stall=float(peak[i]), rms_over_cont=float(rms[i]), sat_run_s=float(robot.sat_time[i]))
    worst = max(out, key=lambda n: out[n]["peak_frac_stall"])
    return dict(per_joint=out, worst_joint=worst, worst_peak_frac_stall=out[worst]["peak_frac_stall"],
                longest_sat_run_s=float(robot.sat_time.max()),
                continuous_saturation=bool(robot.sat_time.max() > 0.5))


def walk(log, pl, fell):
    """Distance, mean speed over the walking window, completed steps (landings before the fall)."""
    com = np.asarray(log["com"])
    t = np.asarray(log["t"])
    t_end = t[-1]
    t0 = t[0]
    landed = [e for e in pl["events"] if e[2] == "land" and e[0] + t0 <= t_end]
    lifts = [e for e in pl["events"] if e[2] == "lift"]
    d = float(np.linalg.norm(com[-1, :2] - com[0, :2]))
    if lifts and landed:
        ta, tb = lifts[0][0] + t0, landed[-1][0] + t0
        ia, ib = np.searchsorted(t, ta), min(np.searchsorted(t, tb), len(t) - 1)
        v = float((com[ib, 0] - com[ia, 0]) / max(tb - ta, 1e-6))
    else:
        v = 0.0
    return dict(fell=bool(fell), completed_steps=len(landed), planned_steps=len(lifts), com_distance_m=d,
                mean_speed_m_s=v, duration_s=float(t_end - t0))


def amplitude(series_rad, t):
    """Peak-to-peak (deg) over the last half of the series and peak |velocity| (deg/s)."""
    x = np.degrees(np.asarray(series_rad))
    t = np.asarray(t)
    h = len(x) // 2
    v = np.gradient(x, t)
    return dict(p2p_deg=float(x[h:].max() - x[h:].min()), peak_vel_deg_s=float(np.abs(v[h:]).max()))


def froude_speed(v, leg_len, g=9.81):
    return v / math.sqrt(g * leg_len)
