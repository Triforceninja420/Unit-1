"""Challenging-tier tests for Unit-1 (size M by default): running (an analytic torque and range check, not a simulation:
the ZMP planner has no flight phase), a countermovement vertical jump and a jumping jack (scripted, open loop, in the
MuJoCo model). The tier's movement list is Jade's call for Craig's review (Craig, 2026-12-09: running and acrobatics such as
jumping jacks).

GATE (Craig, 22:21 PT, basic_report.py): 3 or more Basic failures park this tier. The script reads basic_verdicts.json and
refuses to run when fails >= 3; --override-gate is for a smoke test of the script only (nothing is written with it) or for a run
Craig has asked for after the gate. Basic is at 4 of 6 failing in the committed basic_verdicts.json, so this tier is parked.

Usage:  python challenging_tier.py [--size M] [--mass-case mid] [--out challenging_results.json] [--smoke --override-gate]"""
import argparse
import json
import math
import os
import sys

import numpy as np

import basic_tier as B
import gait
import metrics
from baselines import CHALLENGING
from harness import Robot
from sensors import Sensors

HERE = os.path.dirname(os.path.abspath(__file__))
H_HUMAN_MM = 1740.0
sys.path.insert(0, os.path.join(HERE, "..", "..", "bom"))
import human_reference_values as HR  # noqa: E402


def gate_open():
    """True when fewer than 3 Basic movements fail (basic_verdicts.json written by basic_report.py)."""
    p = os.path.join(HERE, "results", "basic_verdicts.json")
    if not os.path.exists(p):
        return False, "no basic_verdicts.json: run basic_tier.py and basic_report.py first"
    fails = json.load(open(p))["fails"]
    return fails < 3, f"{fails} Basic failures (gate: 3 or more park the Challenging tier)"


def run_feasibility(r):
    """Running needs the median human knee extension moment per kg x k x mass at the knee, and a swing flexion the knee range can
    reach. Compares them with the knee servo's stall torque and range in the model (ESTIMATE: the sim knee is the model's servo
    entry, not the AK45-10 peak of 7 N.m unless servos.py carries it)."""
    k = r.meta["H_mm"] / H_HUMAN_MM
    mass = float(r.meta["total_mass_kg_input"])
    b = CHALLENGING["run_knee_moment"]
    need = b["value"] * k * mass
    stall = float(r.stall[r.idx["L_knee"]])
    flex_need = CHALLENGING["run_knee_flexion"]["value"]
    flex_max = math.degrees(float(r.hi[r.idx["L_knee"]]))
    return dict(required_peak_knee_nm=need, knee_stall_nm=stall, torque_ratio=stall / need, torque_ok=bool(stall >= need),
                required_swing_flexion_deg=flex_need, knee_limit_deg=flex_max, range_ok=bool(flex_max >= flex_need),
                k=k, mass_kg=mass, analytic=True)


def vertical_jump(r, smoke=False):
    """Crouch (pelvis down 0.10 m in 1.5 s), hold 0.5 s, then the pelvis target rises 0.14 m in 0.25 s (past the stance height, so
    the legs must extend at servo speed). Flight = both feet at zero normal force; height from flight time, h = g t^2 / 8."""
    B.settle(r)
    down, hold, up = (1.5, 0.5, 0.25) if not smoke else (0.4, 0.2, 0.25)
    T = down + hold + up + 1.5
    pl = gait.hold_plan(r, T)
    z0 = pl["pel_z"]
    dz = np.zeros(len(pl["t"]))
    for i, t in enumerate(pl["t"]):
        dz[i] = (-0.10 * t / down if t < down else -0.10 if t < down + hold else
                 -0.10 + 0.24 * min(1.0, (t - down - hold) / up))
    pl["pel_z"] = z0 + dz
    log, fell = gait.execute(r, pl, sens=Sensors(r, seed=B.SEED), **dict(B.CTRL, feedback=1.0))
    ff = np.asarray(log["ff"])
    air = (ff[:, 0] + ff[:, 1]) < 1e-3
    t = np.asarray(log["t"])
    flight = float(air.sum() * (t[1] - t[0])) if len(t) > 1 else 0.0
    return dict(fell=bool(fell), flight_s=flight, jump_height_m=9.81 * flight ** 2 / 8.0, load=metrics.torque_load(r, log))


def jumping_jack(r, freq=1.0, cycles=4, smoke=False):
    """Standing, both arms abduct to 120 deg (shoulder roll) and both hips abduct 15 deg (hip roll) in time with a sinusoid at
    freq Hz, open loop; no feet leave the floor (a stepping jack is not planned). Reports falls, the largest tilt and the
    achieved shoulder-roll amplitude. The cadence is not sourced (TBD)."""
    B.settle(r)
    T = (cycles / freq) + 1.0 if not smoke else 1.5
    pl = gait.hold_plan(r, T)

    def extra(i, q):
        t = i * 0.01
        a = 0.5 - 0.5 * math.cos(2 * math.pi * freq * t) if t > 0.0 else 0.0
        for s, sg in (("L", 1.0), ("R", -1.0)):
            q[r.idx[f"{s}_shoulder_roll"]] = sg * math.radians(120.0) * a * -1.0
            q[r.idx[f"{s}_hip_roll"]] += sg * math.radians(15.0) * a * -1.0
        return q
    log, fell = gait.execute(r, pl, sens=Sensors(r, seed=B.SEED), extra=extra, **dict(B.CTRL, feedback=1.0))
    j = r.idx["R_shoulder_roll"]
    amp = metrics.amplitude(np.asarray(log["q"])[:, j], log["t"])
    amp.update(fell=bool(fell), max_tilt_deg=float(np.max(log["tilt"])), commanded_deg=120.0, freq_hz=freq, load=metrics.torque_load(r, log))
    return amp


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", default="M")
    ap.add_argument("--mass-case", default="mid")
    ap.add_argument("--out", default=os.path.join(HERE, "results", "challenging_results.json"))
    ap.add_argument("--override-gate", action="store_true")
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    ok, why = gate_open()
    print("gate:", why)
    if not ok and not a.override_gate:
        print("Challenging tier is PARKED by Craig's gate; nothing was run. (--override-gate only with Craig's go-ahead or for a smoke test.)")
        return 3
    r = Robot(a.size, a.mass_case)
    res = dict(size=a.size, mass_case=a.mass_case, gate=why, gate_overridden=(not ok), run=run_feasibility(r))
    for name, fn in (("vertical_jump", vertical_jump), ("jumping_jack", jumping_jack)):
        res[name] = fn(r, smoke=a.smoke)
        print(name, "done", flush=True)
    if a.smoke or not ok and not a.override_gate:
        print(json.dumps({k: v for k, v in res.items() if k != "load"} if False else res, default=float)[:600])
        return 0
    json.dump(res, open(a.out, "w"), indent=1, default=float)
    print(json.dumps({k: v for k, v in res.items() if k != "load"} if False else res, default=float)[:600])
    return 0


if __name__ == "__main__":
    sys.exit(main())
