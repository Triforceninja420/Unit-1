"""Basic-tier tests for Unit-1 (size M by default): quiet standing, weight shifts, slow walking with start/stop,
turning in place 90 deg, forward reach, slow arm swing. Scripted controllers only (no learning).

Usage:  python basic_tier.py [--size M] [--mass-case mid] [--out basic_results.json]
Writes basic_results.json and basic_results.md (table vs the cited human baselines in baselines.py)."""
import argparse
import json
import math
import os

import numpy as np

import gait
import metrics
from baselines import BASIC
from harness import Robot, rotz
from sensors import Sensors

HERE = os.path.dirname(os.path.abspath(__file__))
# controller settings used by every test (all ESTIMATE, tuned in sim; see README)
CTRL = dict(feedback=0.0, posture=0.0, ank=(2.0, 0.0), ank_roll=(0.0, 0.0), gff=1.0)   # ank 2 rad/m: lowest sway at kp_rad 0.05 (scratch study)
# walking: from a grid over ankle gains, timing, ZMP offset, step width and step length (scratch runs, kv 0.03);
# 0.03 m steps at 0.6 s single / 0.3 s double support was the fastest setting that finished; 0.04 m and up fell
SEED = 0   # sensor-noise seed (sensors.py)
MODE = "legacy"   # module default (other scripts import this file as written); main() defaults to "balance". step 5: "balance" = step 2 balance.py in the loop + the walk_study.py gait; "legacy" = the step 1 scripted controller
DAMP = None        # balance D-gain set override (None = SIZE_DAMPING)


def run(r, pl, sens, **kw):
    """gait.execute with the controller of the chosen MODE (balance: DCM / ankle / toe / hip controller on measured signals)."""
    if MODE == "balance":
        import balance as B
        c = dict(feedback=0.0, posture=0.0, ank=(0.0, 0.0), ank_roll=(0.0, 0.0), gff=1.0)
        c.update(kw)
        return gait.execute(r, pl, sens=sens, bal=B.Balance(r, None, damping=DAMP), **c)
    return gait.execute(r, pl, sens=sens, **dict(CTRL, **kw))
WALK = dict(t_ss=0.6, t_ds=0.3, lift=0.02, zmp_fwd=0.01, half_width=0.03, ank=(6.0, 0.0))


def settle(r, n=300):
    """Drop onto the floor and hold the stance with the static gravity feed-forward (50 / 50) and the toe sheath
    compensation, as the firmware would before the balance controller starts (avoids a start-up torque step)."""
    if MODE == "balance":
        import balance as B
        B.apply_gains(r, DAMP, toe_soft=1.0)   # standing D-gain set before settle (as standing_check.py)
    r.reset_stand()
    q = r.q_stand + r.toe_compensation(r.q_stand)
    ff = None
    for k in range(n):
        if k % 10 == 0:
            ff = r.gravity_ff({"L": 0.5, "R": 0.5})
        r.step(q, None, ff)


def leg_length(r):
    """Hip-joint height above the floor in the stance pose (Froude length)."""
    k = r.d
    return float(k.xanchor[r.jid["L_hip_pitch"]][2])


def quiet_standing(r, T=30.0):
    settle(r)
    pl = gait.hold_plan(r, T)
    log, fell = run(r, pl, Sensors(r, seed=SEED))
    s = metrics.cop_sway(log["cop"][int(1.0 / 0.01):], 0.01)   # skip the first second
    s.update(fell=bool(fell), duration_s=float(log["t"][-1] - log["t"][0]), load=metrics.torque_load(r, log))
    return s


def weight_shift(r, cycles=3, period=4.0):
    """Lateral and then fore-aft sinusoidal CoM shifts; the amplitude is raised until the robot falls or a foot
    unloads past 95 %. Reports the largest amplitude held for all cycles, as a fraction of the half stance width
    (lateral) and of the foot length ahead of / behind the stance CoM (fore-aft)."""
    out = {}
    pel0, R0, feet0, com0 = None, None, None, None
    for axis, amps in (("lateral", np.arange(0.01, 0.061, 0.005)), ("fore_aft", np.arange(0.005, 0.051, 0.005))):
        best = 0.0
        for a in amps:
            settle(r)
            _, _, feet0, com0 = r.stand_kinematics()
            T = cycles * period + 1.0

            def com_fn(t, a=a):
                ph = 0.5 - 0.5 * math.cos(2 * math.pi * min(t, cycles * period) / period) if axis == "fore_aft" else math.sin(2 * math.pi * min(t, cycles * period) / period)
                off = np.array([a * ph, 0.0]) if axis == "fore_aft" else np.array([0.0, a * ph])
                return com0[:2] + off
            pl = gait.hold_plan(r, T, com_fn)
            log, fell = run(r, pl, Sensors(r, seed=SEED))
            if fell:
                break
            best = float(a)
            load = metrics.torque_load(r, log)
        half_w = abs(feet0["L"][0][1] - feet0["R"][0][1]) / 2
        out[axis] = dict(max_amp_m=best, frac_of_half_width=best / half_w if axis == "lateral" else None,
                         fell_at_next=True if best < amps[-1] else False, load=load if best else None)
    return out


def walk_steps(r, n, L, half_width, yaw_step=0.0):
    _, _, feet, _ = r.stand_kinematics()
    x = {s: feet[s][0][0] for s in "LR"}
    steps, side, yaw = [], "L", 0.0
    for k in range(n):
        o = "R" if side == "L" else "L"
        if yaw_step:
            yaw = yaw_step * (k // 2 + 1)
            p = rotz(yaw)[:2, :2] @ np.array([feet[side][0][0] - feet["L"][0][0] * 0, half_width if side == "L" else -half_width])
            steps.append((side, p[0], p[1], yaw))
        else:
            x[side] = (x[o] + L) if k < n - 1 else x[o]
            steps.append((side, x[side], half_width if side == "L" else -half_width, 0.0))
        side = o
    return steps


def walk_setting(size):
    """The size's walk_study.py result (fastest setting that completed all validation runs)."""
    return json.load(open(os.path.join(HERE, "results", "walk_study.json")))["result"][size]


def slow_walk(r, L=0.03, n=10):
    if MODE == "balance":
        import walk_study as W
        o = walk_setting(r.meta["size"])
        w = W.walk(r.meta["size"], r.meta["mass_case"], o["frac"], o["t_ss"], o["t_ds"], seed=SEED, n=n, zin=o["zin"], damp=o["damp"])
        w.update(peak_knee_vel_deg_s=w["knee_vel_peak_deg_s"], planned_speed_m_s=w["planned_speed_m_s"], setting=o,
                 froude_leg_m=w["leg_m"], froude_planned=w["planned_speed_m_s"] / math.sqrt(9.81 * w["leg_m"]))
        return w
    settle(r)
    pl = gait.plan(r, walk_steps(r, n, L, WALK["half_width"]), WALK["t_ss"], WALK["t_ds"], lift=WALK["lift"],
                   zmp_fwd=WALK["zmp_fwd"])
    log, fell = gait.execute(r, pl, sens=Sensors(r, seed=SEED), **dict(CTRL, ank=WALK["ank"]))
    w = metrics.walk(log, pl, fell)
    qd = np.abs(np.asarray(log["qd"]))
    w["peak_knee_vel_deg_s"] = float(np.degrees(max(qd[:, r.idx["L_knee"]].max(), qd[:, r.idx["R_knee"]].max())))
    w.update(step_length_m=L, cadence_steps_min=60.0 / (WALK["t_ss"] + WALK["t_ds"]),
             planned_speed_m_s=L / (WALK["t_ss"] + WALK["t_ds"]), load=metrics.torque_load(r, log),
             froude_leg_m=leg_length(r))
    w["froude_planned"] = metrics.froude_speed(w["planned_speed_m_s"], w["froude_leg_m"])
    return w


def turn_in_place(r, total_deg=90.0, per_pair_deg=22.5):
    if MODE == "balance":
        import walk_study as W
        o = walk_setting(r.meta["size"])
        n = int(round(total_deg / per_pair_deg)) * 2
        w = W.walk(r.meta["size"], r.meta["mass_case"], 0.0, o["t_ss"], o["t_ds"], seed=SEED, n=n, yaw_step=math.radians(per_pair_deg),
                   zin=o["zin"], damp=o["damp"])
        w.update(achieved_yaw_deg=w["yaw_deg"], planned_yaw_deg=total_deg, planned_steps=n, planned_duration_s=float(n * (o["t_ss"] + o["t_ds"])))
        return w
    settle(r)
    n = int(round(total_deg / per_pair_deg)) * 2
    steps = walk_steps(r, n, 0.0, WALK["half_width"], yaw_step=math.radians(per_pair_deg))
    pl = gait.plan(r, steps, WALK["t_ss"], WALK["t_ds"], lift=WALK["lift"], zmp_fwd=WALK["zmp_fwd"])
    log, fell = gait.execute(r, pl, sens=Sensors(r, seed=SEED), **dict(CTRL, ank=WALK["ank"]))
    w = metrics.walk(log, pl, fell)
    yaw = np.degrees(np.unwrap(np.asarray(log["yaw"])))
    w.update(achieved_yaw_deg=float(yaw[-1] - yaw[0]), planned_yaw_deg=total_deg, planned_steps=n,
             planned_duration_s=float(n * (WALK["t_ss"] + WALK["t_ds"])), load=metrics.torque_load(r, log))
    return w


def forward_reach(r):
    """Functional-reach style: both arms raised to 90 deg shoulder flexion, then hip flexion is increased in steps
    while the CoM is held over the feet (pelvis shifted back by CoM feedback). Reach = forward travel of the hand
    from the arms-raised start, at the largest lean the robot holds for 2 s without falling or stepping."""
    hand = r.body("R_hand")
    best = dict(reach_m=0.0, hip_flex_deg=0.0)
    for lean in np.arange(0.0, 61.0, 5.0):
        settle(r)
        T = 4.0

        def arm_fn(t):
            a = -math.pi / 2 * min(1.0, t / 1.0)
            return {"L": a, "R": a}

        def extra(i, q, lean=lean):
            t = i * 0.01
            f = min(1.0, max(0.0, (t - 1.0) / 1.0))
            for s in "LR":
                q[r.idx[f"{s}_hip_pitch"]] += -math.radians(lean) * f
            return q
        pl = gait.hold_plan(r, T, arm_fn=arm_fn)
        start = None

        def ex2(i, q):
            nonlocal start
            if i == 100:
                start = r.d.xpos[hand].copy()
            return extra(i, q)
        ctrl = dict(CTRL, feedback=1.0)
        log, fell = run(r, pl, Sensors(r, seed=SEED), extra=ex2, feedback=(1.0 if MODE == 'legacy' else 0.0))
        if fell or start is None:
            break
        reach = float(r.d.xpos[hand][0] - start[0])
        if reach > best["reach_m"]:
            best = dict(reach_m=reach, hip_flex_deg=float(lean), load=metrics.torque_load(r, log))
    return best


ARM_SWING_HZ_HUMAN = 0.9    # human gait arm-swing frequency at H = 1740 mm


def arm_swing_freq(r):
    """Froude-scaled arm-swing frequency, 0.9 Hz x sqrt(1740 / H). basic_report.py scales the peak-velocity bar by the same
    sqrt(1740 / H), so a fixed 0.9 Hz failed S, HD-S and M by test definition (docs/mechanical/GEARED_ANKLE_STUDY.md 4c).
    Jade's call for Craig's review (docs/DECISIONS.md, open-flag sweep, 2026-12-10)."""
    return ARM_SWING_HZ_HUMAN * math.sqrt(1740.0 / float(r.meta["H_mm"]))


def arm_swing(r, freq=None, T=8.0):
    """Standing, both shoulders swung in antiphase (shoulder pitch sinusoid) at the human gait arm-swing frequency,
    Froude-scaled to the robot's height unless freq is given (freq=0.9 is the old fixed test);
    the commanded peak-to-peak is the 4 km/h human value (36 deg). Reports the achieved p2p and peak velocity."""
    if freq is None:
        freq = arm_swing_freq(r)
    out = {}
    for p2p in (16.0, 23.0, 36.0):
        settle(r)
        A = math.radians(p2p / 2)
        pl = gait.hold_plan(r, T, arm_fn=lambda t: {"L": A * math.sin(2 * math.pi * freq * t), "R": -A * math.sin(2 * math.pi * freq * t)})
        log, fell = run(r, pl, Sensors(r, seed=SEED))
        j = r.idx["R_shoulder_pitch"]
        a = metrics.amplitude(np.asarray(log["q"])[:, j], log["t"])
        a.update(commanded_p2p_deg=p2p, fell=bool(fell), max_tilt_deg=float(np.max(log["tilt"])),
                 load=metrics.torque_load(r, log))
        out[f"{int(p2p)}deg"] = a
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", default="M")
    ap.add_argument("--mass-case", default="mid")
    ap.add_argument("--out", default=os.path.join(HERE, "results", "basic_results.json"))
    ap.add_argument("--controller", default="balance", choices=("balance", "legacy"))
    a = ap.parse_args()
    globals()["MODE"] = a.controller
    r = Robot(a.size, a.mass_case)
    res = dict(size=a.size, mass_case=a.mass_case, controller=dict(CTRL, walk=WALK) if MODE == "legacy" else "balance.py + walk_study.py settings")
    for name, fn in (("quiet_standing", quiet_standing), ("weight_shift", weight_shift), ("slow_walk", slow_walk),
                     ("turn_in_place_90", turn_in_place), ("forward_reach", forward_reach), ("arm_swing", arm_swing)):
        res[name] = fn(r)
        print(name, "done", flush=True)
    json.dump(res, open(a.out, "w"), indent=1, default=float)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
