"""Lifted-window model of the AK45-10 knee lowering (docs/overview/SYSTEMS_SPEC.md section 16.7): the NTC temperature
at the end of a lowering that starts at the fault trigger, per size and skin factor, and the trigger chosen so the
end stays at least 3 C under the driver board's 100 C maximum. ESTIMATES from the repo's own models:
  - knee torque along the lowering profile: bom/ak45_study.py (net_knee, high-end mass) with the applied stage 1 and
    the re-solved stage 2 of sim/ak45_knee.py,
  - NTC response: docs/thermal/KNEE_THERMAL.md's two-exponential fit (bom/knee_thermal.py), 40 C air inside the skin,
  - winding lead: the firmware's first-order model (22.8 K at 1.9 A, 70.5 s).
Profile: 30 deg/s to 90 deg, 2 s hold, 10 deg/s to 135 deg (firmware lowerProfileDeg). Window = from 30 deg.

Run: python bom/knee_lowering_window.py   (prints the tables used in SYSTEMS_SPEC 16.7)
"""
import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ak45_study as A  # noqa: E402


def _load(name, folder=HERE):
    s = importlib.util.spec_from_file_location(name, os.path.join(folder, name + ".py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def _load_sim(name):
    return _load(name, os.path.join(os.path.dirname(HERE), "sim"))


KT = _load("knee_thermal")
FITS = KT.fits()
LAW_A, LAW_C = KT.law(FITS)
W1, T1_MIN, T2_MIN = KT.shape(FITS)

KT_NM_PER_A = 1.1286     # firmware KT_MIT_NM_PER_A (SW 2.2)
DT_RATED_K = 22.8        # firmware TH_DT_RATED_K
TAU_S = 70.5             # firmware TH_TAU_S
I_RATED_A = 1.9
AIR_C = 40.0             # air inside the skin (KNEE_THERMAL.md headline)
LIFT_START_DEG = 30.0    # firmware LIFT_START_DEG
SKIN_K = (1.0, 1.5, 2.0)
DRIVER_BOARD_MAX_C = 100.0
MARGIN_C = 3.0
ONE_LEG_HOLD_NM = 3.0    # KNEE_THERMAL.md one-leg hold, upper value
SENSOR_STEP_C = 1.0      # the 0x29 temperature byte is a whole degree
DT = 0.002


def profile(start, t):
    mid = max(start, 90.0)
    ta = (90.0 - start) / 30.0 if start < 90.0 else 0.0
    th = ta + 2.0
    tb = th + (135.0 - mid) / 10.0
    if t < ta:
        return start + 30.0 * t, 30.0
    if t < th:
        return 90.0, 0.0
    if t < tb:
        return mid + 10.0 * (t - th), 10.0
    return 135.0, 0.0


# Stage-1 spring torque at the stance angle and the stage-2 rate come from sim/ak45_knee.py (the applied knee block,
# Craig's 12:47 AM PT picks: S 0.95, HD-S 0.95, M / HD-M / L / HD 1.15 N.m; stage 2 re-solved for them with
# ak45_study.solve_stage2: HD-S preload only, M 0.6, HD-M 8.4, L 13.6, HD 10.7 N/mm, S has no stage 2). Nothing is hardcoded here.
KB = _load_sim("ak45_knee")
SPRING_NM = dict(KB.TA_CRAIG)
SPRING_PREVIOUS = dict(KB.TA_PREVIOUS)     # 12:30 AM PT picks, replaced at 12:47 AM PT (for comparison only)


def size_case(n):
    """(high-end mass, stage-2 rate N/mm, stance angle) at the applied stage 1 (sim/ak45_knee.py)."""
    m = A.mass_new(n)[1]
    k2, _ = KB.stage2(n, KB.pick_ta(n))
    return m, (k2 or 0.0), A.SIZES[n]["stance"]


def torque_at(n, ang, m, k2):
    return max(0.0, A.net_knee(n, ang, m, k2, SPRING_NM[n]))


def end_temps(n, k, trigger_c, fast_part_zero=False):
    """NTC and winding estimate (C) at the end of the lowering that starts with the NTC at trigger_c.
    The state at the trigger: the fast and slow parts in the split of a steady hold (default), or all slow
    (fast_part_zero: the upper bound on the rise)."""
    m, k2, st = size_case(n)
    scale = W1 + (1 - W1) * k
    xf = 0.0 if fast_part_zero else W1 * (trigger_c - AIR_C) / scale
    xs = (trigger_c - AIR_C) - xf
    hold = max(ONE_LEG_HOLD_NM, A.knee_static(m, st, 1, n) - A.t1(n, st, SPRING_NM[n]))
    dT = DT_RATED_K * ((hold / KT_NM_PER_A) / I_RATED_A) ** 2   # lead of a one-leg hold
    t, peak = 0.0, trigger_c
    cur_ntc = trigger_c
    wind_peak = trigger_c + dT
    while True:
        ang, _ = profile(st, t)
        torque = torque_at(n, ang, m, k2)
        i = torque / KT_NM_PER_A
        dT += (DT_RATED_K * (i / I_RATED_A) ** 2 - dT) * (1 - math.exp(-DT / TAU_S))
        dinf = LAW_A * torque * torque + LAW_C
        xf += (W1 * dinf - xf) * (1 - math.exp(-DT / (T1_MIN * 60.0)))
        xs += ((1 - W1) * k * dinf - xs) * (1 - math.exp(-DT / (k * T2_MIN * 60.0)))
        cur_ntc = AIR_C + xf + xs
        peak = max(peak, cur_ntc)
        wind_peak = max(wind_peak, cur_ntc + dT)
        if ang >= 135.0 - 1e-9:
            break
        t += DT
    return cur_ntc, wind_peak


def worst_end(trigger_c, quant=0.0, fast_part_zero=False):
    """(worst end NTC, size, k) over the six sizes and the skin factors; quant is added to the trigger."""
    best = (-1e9, None, None)
    for n in A.ORDER:
        for k in SKIN_K:
            e, _ = end_temps(n, k, trigger_c + quant, fast_part_zero)
            if e > best[0]:
                best = (e, n, k)
    return best


def trigger_ok(trig, limit_c=DRIVER_BOARD_MAX_C - MARGIN_C):
    """True if the worst end NTC is <= limit_c, counting one sensor step above the trigger, in the model's split
    of the fast and slow parts AND in the all-slow upper bound."""
    return (worst_end(float(trig), SENSOR_STEP_C)[0] <= limit_c and
            worst_end(float(trig), SENSOR_STEP_C, True)[0] <= limit_c)


def pick_trigger(limit_c=DRIVER_BOARD_MAX_C - MARGIN_C):
    """Highest whole-degree trigger that satisfies trigger_ok."""
    for trig in range(95, 60, -1):
        if trigger_ok(trig, limit_c):
            return trig
    return None


# Hips, ankles and logic on the bus during a leg-only lowering, in watts: (total - knees) from the 12:23 AM PT table of
# docs/overview/SYSTEMS_SPEC.md 16.7 at 15.0 V (hold current at 11.5 V behind a 0.9 converter, GAIT_GAP_PROPOSAL 14.3) x 15 V.
OTHERS_W = {"S": 55.5, "HD-S": 61.5, "M": 60.0, "HD-M": 66.0, "L": 64.5, "HD": 69.0}
QUIET_STAND_A, WORST_REAL_A = 26.2, 51.6           # docs/electrical/POWER_6S.md at 18.0 V
PACK_LIMITS = {"S": (50.0, 60.0), "HD-S": (50.0, 60.0), "M": (50.0, 60.0),
               "HD-M": (66.7, 95.0), "L": (66.7, 95.0), "HD": (66.7, 95.0)}   # sustained (A at 18.0 V), latch (A)


def window_load(n):
    """(peak knee torque N.m, Iq A, peak electrical power of ONE knee W) over the lowering from the stance."""
    m, k2, st = size_case(n)
    t, tq_max, p_max = 0.0, 0.0, 0.0
    while True:
        ang, rate = profile(st, t)
        torque = torque_at(n, ang, m, k2)
        iq = torque / KT_NM_PER_A
        p = 1.5 * 2.2 * iq * iq + torque * math.radians(rate) + 1.0
        if ang >= LIFT_START_DEG:
            tq_max = max(tq_max, torque)
        p_max = max(p_max, p)
        if ang >= 135.0 - 1e-9:
            break
        t += 0.01
    return tq_max, tq_max / KT_NM_PER_A, p_max


def bus_amps(n, volts, extra_a=0.0, others=True):
    """Pack current at volts: both knees at their peak + hips/ankles/logic (others) + extra_a (loads that stay on)."""
    _, _, p = window_load(n)
    return (2 * p + (OTHERS_W[n] if others else 0.0)) / volts + extra_a


def one_leg_hold_nm(n):
    """Per-knee one-leg hold at the stance with the stage-1 spring (N.m): the static torque minus the spring."""
    m, _, st = size_case(n)
    return A.knee_static(m, st, 1, n) - A.t1(n, st, SPRING_NM[n])


def hold_times(tq, rest_c=80.0, fault_c=83.0):
    """Minutes from a 40 C start to the rest threshold and to the fault trigger, for a hold of tq N.m, per skin factor
    (None = the asymptote stays below)."""
    sh = (W1, T1_MIN, T2_MIN)
    return {k: (KT.time_to(rest_c, tq, k, AIR_C, LAW_A, LAW_C, sh), KT.time_to(fault_c, tq, k, AIR_C, LAW_A, LAW_C, sh))
            for k in SKIN_K}


def main():
    print("trigger  worst end (trigger+1 step)  size k | all-slow bound")
    for trig in range(95, 80, -1):
        e, n, k = worst_end(float(trig), SENSOR_STEP_C)
        b = worst_end(float(trig), SENSOR_STEP_C, True)
        print(trig, "%.1f %s k%.1f | %.1f %s k%.1f" % (e, n, k, b[0], b[1], b[2]))
    print("picked", pick_trigger())
    print("size  tq   Iq  | knees+others A at 18.0 V | +quiet stand | +worst real | limit(sustained/latch)")
    for n in A.ORDER:
        tq, iq, _ = window_load(n)
        a = bus_amps(n, 18.0)
        print(n, "%.2f %.2f | %.1f (knees only %.1f) | %.1f | %.1f | %s" % (
            tq, iq, a, bus_amps(n, 18.0, 0, False), a + QUIET_STAND_A, a + WORST_REAL_A, PACK_LIMITS[n]))
    print("one-leg holds with the spring (N.m), minutes to rest 80 / fault 83 at k = 1.0 / 1.5 / 2.0")
    for n in A.ORDER:
        tq = one_leg_hold_nm(n)
        print(n, "%.2f" % tq, {k: tuple(None if x is None else round(x, 1) for x in v) for k, v in hold_times(tq).items()})
    print("no spring, KNEE_THERMAL design holds 2.8 / 3.0:", [ {k: tuple(round(x, 2) for x in v) for k, v in hold_times(t).items()} for t in (2.8, 3.0)])
    f = pick_trigger()
    print("end temps at trigger", f)
    for n in A.ORDER:
        print(n, ["%.1f/%.1f(w%.0f)" % (end_temps(n, k, f)[0], end_temps(n, k, f + 1)[0], end_temps(n, k, f)[1]) for k in SKIN_K])


if __name__ == "__main__":
    main()
