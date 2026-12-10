"""Turn basic_results.json into basic_results.md: each Basic movement against the human baseline (baselines.py).
Pass/fail uses the size-scaled (dynamic-similarity) bar, Craig's decision 2026-12-09 22:26 PT; the absolute human
ratio is reported alongside for information. Scaling, with H_h = 1740 mm (the reference height the gait proposal uses)
and H_r the robot height: lengths x (H_r/H_h); speeds x sqrt(H_r/H_h); times x sqrt(H_r/H_h); angular velocities
x sqrt(H_h/H_r); angles unchanged (Froude similarity, Hof 1996)."""
import json
import math
import os

from baselines import BASIC, basic_reach_bar_m

HERE = os.path.dirname(os.path.abspath(__file__))
H_HUMAN_MM = 1740.0


def main(src="basic_results.json"):
    tag = "" if src == "basic_results.json" else "_" + os.path.basename(src).split(".")[0].replace("basic_results_", "")
    r = json.load(open(os.path.join(HERE, "results", src)))
    meta = json.load(open(os.path.join(HERE, f"unit1_{r['size']}.meta.json")))
    k = meta["H_mm"] / H_HUMAN_MM
    L, V, T, W = k, math.sqrt(k), math.sqrt(k), 1 / math.sqrt(k)
    rows = []

    def row(name, metric, robot, human_abs, scale, higher_better, unit, note=""):
        if human_abs is None:
            rows.append((name, metric, robot, None, None, None, "TBD", unit, note))
            return None
        bar = human_abs * scale
        ok = (robot >= bar) if higher_better else (robot <= bar)
        gap = robot - bar
        rows.append((name, metric, robot, bar, human_abs, robot / human_abs if human_abs else None, "PASS" if ok else "FAIL", unit, note))
        return ok

    q = r["quiet_standing"]
    b = BASIC["quiet_standing"]
    qs_ok = row("Quiet standing 30 s", "CoP mean velocity", q["mean_vel_mm_s"], b["extra"]["mean_velocity_mm_s"], V, False, "mm/s",
                "fell" if q["fell"] else "realistic sensing, seed 0")
    row("", "CoP 95 % ellipse area", q["ellipse95_mm2"], b["extra"]["ellipse_area_mm2"], L * L, False, "mm²")
    if q["fell"]:
        qs_ok = False
        rows[-2] = rows[-2][:6] + ("FAIL (fell)",) + rows[-2][7:]
    w = r["weight_shift"]
    rows.append(("Weight shift", "max lateral CoM shift held 3 cycles", w["lateral"]["max_amp_m"] * 1000, None, None, None, "TBD (no baseline)", "mm",
                 f"{(w['lateral']['frac_of_half_width'] or 0) * 100:.0f} % of half stance width"))
    rows.append(("", "max fore-aft CoM shift held 3 cycles", w["fore_aft"]["max_amp_m"] * 1000, None, None, None, "TBD (no baseline)", "mm", ""))
    s = r["slow_walk"]
    sw_ok = row("Slow walk, start/stop", "mean speed", s["mean_speed_m_s"], BASIC["slow_walk"]["value"], V, True, "m/s",
                f"fell after {s['completed_steps']} of {s['planned_steps']} steps" if s["fell"] else "completed with stop")
    if s["fell"]:
        sw_ok = False
    row("", "peak knee angular velocity", s.get("peak_knee_vel_deg_s", float("nan")), 292.7, W, True, "°/s",
        "human knee toe-off velocity 292.7 °/s (GAIT_GAP_PROPOSAL s2); information")
    t = r["turn_in_place_90"]
    done = (not t["fell"]) and abs(t["achieved_yaw_deg"]) >= 85
    tdur = t["planned_duration_s"] if done else float("inf")
    tr_ok = row("Turn in place 90°", "duration", tdur if done else 99.0, BASIC["turn_in_place_90"]["value"], T, False, "s",
                f"achieved {t['achieved_yaw_deg']:.0f}° then fell" if t["fell"] else f"{t['achieved_yaw_deg']:.0f}°")
    f = r["forward_reach"]
    # Basic reach bar = what the body reaches now, per size (Craig 5:42 AM PT 2026-12-10, baselines.BASIC_REACH_BAR_M); the human
    # 0.424 m x k is the later-tier goal and stays in the note
    fr_ok = row("Forward reach", "reach distance", f["reach_m"], basic_reach_bar_m(r["size"]), 1.0, True, "m",
                f"hip flexion {f['hip_flex_deg']:.0f}°; bar = body reach now (Craig 5:42 AM PT); human goal {BASIC['forward_reach']['value'] * L:.3f} m")
    a = r["arm_swing"]
    best = max((v for v in a.values() if not v["fell"]), key=lambda v: v["p2p_deg"], default=None)
    if best is None:
        as_ok = row("Slow arm swing 0.9 Hz", "range p2p", 0.0, 16.0, 1.0, True, "°", "fell at every amplitude")
    else:
        ok1 = row("Slow arm swing 0.9 Hz", "range p2p", best["p2p_deg"], 16.0, 1.0, True, "°", "standing, not walking")
        ok2 = row("", "peak angular velocity", best["peak_vel_deg_s"], 57.0, W, True, "°/s", "")
        as_ok = ok1 and ok2
    verdicts = dict(quiet_standing=qs_ok, weight_shift=None, slow_walk=sw_ok, turn_in_place_90=tr_ok, forward_reach=fr_ok, arm_swing=as_ok)
    fails = sum(1 for v in verdicts.values() if v is False)
    lines = [f"# Basic tier, size {r['size']} ({r['mass_case']} mass, {meta.get('total_mass_kg_input', 0):.2f} kg model)", "",
             f"Pass/fail against the size-scaled human bar (H_r/H_h = {meta['H_mm']:.0f}/{H_HUMAN_MM:.0f} = {k:.3f}); the absolute human value and the robot/absolute ratio are information.", "",
             "| Movement | Metric | Robot | Scaled bar (pass/fail) | Human absolute | Robot / absolute | Result | Unit | Note |",
             "| :--- | :--- | ---: | ---: | ---: | ---: | :--- | :--- | :--- |"]
    for n, m_, rb, bar, hum, ratio, res, unit, note in rows:
        fmt = lambda x: "" if x is None else (f"{x:.3g}" if isinstance(x, float) else str(x))
        lines.append(f"| {n} | {m_} | {fmt(rb)} | {fmt(bar)} | {fmt(hum)} | {fmt(ratio)} | {res} | {unit} | {note} |")
    lines += ["", f"Movements failing the scaled bar: {fails} of 6 (weight shift has no baseline: TBD).",
              "Gate (Craig, 22:21): 3 or more Basic failures park the Challenging tier." if fails >= 3 else "", "",
              "Sources: see baselines.py (each value with its citation)."]
    open(os.path.join(HERE, "results", f"basic_results{tag}.md"), "w").write("\n".join(lines) + "\n")
    json.dump(dict(verdicts=verdicts, fails=fails), open(os.path.join(HERE, "results", f"basic_verdicts{tag}.json"), "w"), indent=1)
    print("\n".join(lines))


if __name__ == "__main__":
    import sys
    main(*sys.argv[1:2])
