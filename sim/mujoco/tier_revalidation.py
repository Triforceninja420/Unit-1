"""Tier revalidation runner for Unit-1 (a NEW script; it imports basic_tier.py, basic_report.py, intermediate_tier.py and
challenging_tier.py and changes none of them). All numbers it produces are SIM ESTIMATES.

What it does, per size, in order:
  1. reads the soft limits from docs/mechanical/joint_stops/joint_stops_<size>.json at run time and checks the built model (unit1_<size>.xml) carries
     exactly those joint ranges (the model is built from the same file; a stale model stops the run: rebuild with
     build_model.py, or pass --build);
  2. Basic tier (the six movements of basic_tier.py, pass / fail by basic_report.py) with the walk setting of --walk-json;
  3. the swing-end knee speed bar, 770 / 742 / 718 / 695 / 675 / 675 deg/s at S / HD-S / M / HD-M / L / HD (Craig 2026-12-10
     12:10 AM PT; bom/swing_speed_bar.py), against the peak knee speed measured in the Basic walk and turn;
  4. Intermediate tier (intermediate_tier.py, six movements, stairs NOT RUN) ONLY IF Basic passes;
  5. Challenging tier (running check, vertical jump, jumping jack) ONLY IF Intermediate passes.

Gate (Craig's rule, applied strictly): a tier runs only when the tier before it has passed. Basic passes when every movement that has a
bar passes (quiet standing, slow walk, turn in place, forward reach, arm swing; weight shift has no baseline: TBD, not counted) AND
the swing-end knee speed bar is met. Intermediate passes when all six movements pass (a movement with no verdict counts as not
passed; stairs are NOT RUN and are listed as such, never as a pass). A gated tier that does not run is written as NOT RUN with the
reason, never as a pass and never with a number. This is stricter than challenging_tier.gate_open() (3 or more Basic failures park
the tier); the stricter rule is Jade's call for Craig's OK (the bar and the gate wording come from the brief).

    python sim/mujoco/tier_revalidation.py --sizes S,HD-S,M,HD-M,L,HD --out DIR [--ankle stock|geared] [--walk-json walk_study.json] [--build]
    python sim/mujoco/tier_revalidation.py --plan          (prints the plan and the limits, simulates nothing)

Outputs in --out: tier_revalidation.json, tier_revalidation.md, and per size basic_results_<size>.json / .md, basic_verdicts_<size>.json,
intermediate_results_<size>.json / .md (only when run). Files in sim/mujoco are not touched."""
import argparse
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
SIZES = ("S", "HD-S", "M", "HD-M", "L", "HD")
SWING_END_BAR = dict(zip(SIZES, (770, 742, 718, 695, 675, 675)))     # deg/s
BASIC_GATED = ("quiet_standing", "slow_walk", "turn_in_place_90", "forward_reach", "arm_swing")   # weight_shift: no baseline (TBD)
INTERMEDIATE_ALL = ("comfortable_walk", "walking_turn_90", "squat_depth", "rise_from_squat", "bend_to_floor", "single_leg_stance")
TOL_DEG = 0.01


def soft_limits(size, root=ROOT):
    """{joint (left side): (min_deg, max_deg)} from docs/mechanical/joint_stops/joint_stops_<size>.json: each row has a joint, a sign (-1: the soft limit is
    the minimum, +1: the maximum) and its soft angle in degrees. Read at call time, never cached."""
    path = os.path.join(root, "docs", "mechanical", "joint_stops", f"joint_stops_{size}.json")
    rows = json.load(open(path, encoding="utf-8")).get("rows", [])
    out = {}
    for r in rows:
        j, sg, soft = r.get("joint"), r.get("sign"), r.get("soft")
        if j is None or sg not in (-1, 1) or soft is None:
            continue
        lo, hi = out.get(j, (None, None))
        out[j] = (-float(soft), hi) if sg < 0 else (lo, float(soft))
    return {j: v for j, v in out.items() if None not in v}


def model_mismatches(size, limits, model_ranges_deg):
    """Joints whose range in the built model differs from the soft limit (model_ranges_deg: {'L_hip_pitch': (lo, hi)} in degrees)."""
    bad = []
    for j, (lo, hi) in sorted(limits.items()):
        got = model_ranges_deg.get("L_" + j)
        if got is None:
            continue    # a joint the model does not carry (or one that is only on the right side)
        if abs(got[0] - lo) > TOL_DEG or abs(got[1] - hi) > TOL_DEG:
            bad.append((j, (lo, hi), tuple(got)))
    return bad


def basic_passes(verdicts):
    """(passed, [names that did not pass]). A missing or None verdict of a gated movement is NOT a pass."""
    bad = [n for n in BASIC_GATED if verdicts.get(n) is not True]
    return (not bad), bad


def intermediate_passes(verdicts):
    bad = [n for n in INTERMEDIATE_ALL if verdicts.get(n) is not True]
    return (not bad), bad


def swing_bar_check(size, knee_speed_peaks_deg_s):
    """Peak knee speed measured in the Basic walk and turn against the swing-end bar of the size."""
    bar = SWING_END_BAR[size]
    peak = max(knee_speed_peaks_deg_s) if knee_speed_peaks_deg_s else 0.0
    return dict(bar_deg_s=bar, measured_peak_deg_s=float(peak), met=bool(peak >= bar))


def not_run(reason):
    return dict(status="NOT RUN", reason=reason)


def run_gated(size, run_basic, run_intermediate, run_challenging, swing_gate=True):
    """The gating logic, with the three tier runners injected (callables size -> dict; run_basic returns
    dict(verdicts=..., knee_speed_peaks_deg_s=[...]); the others return dict(verdicts=...) or any dict for Challenging).
    Returns the record for one size. A runner is called only when its gate is open."""
    rec = dict(size=size, swing_end_bar_deg_s=SWING_END_BAR[size])
    b = run_basic(size)
    rec["basic"] = dict(status="RUN", **b)
    ok, bad = basic_passes(b["verdicts"])
    sw = swing_bar_check(size, b.get("knee_speed_peaks_deg_s", []))
    rec["basic"]["swing_end_bar"] = sw
    rec["basic"]["movements_not_passed"] = bad
    rec["basic"]["passed"] = bool(ok and (sw["met"] or not swing_gate))
    if not rec["basic"]["passed"]:
        why = "Basic did not pass (" + (", ".join(bad) if bad else "movements pass") + ("; swing-end speed bar not met" if swing_gate and not sw["met"] else "") + ")"
        rec["intermediate"] = not_run(why + ": Craig's rule runs Intermediate only if Basic passes")
        rec["challenging"] = not_run("Intermediate did not run (" + why + ")")
        return rec
    i = run_intermediate(size)
    rec["intermediate"] = dict(status="RUN", **i)
    iok, ibad = intermediate_passes(i["verdicts"])
    rec["intermediate"]["movements_not_passed"] = ibad
    rec["intermediate"]["passed"] = bool(iok)
    rec["intermediate"]["stairs"] = "NOT RUN (no stair geometry in the model)"
    if not iok:
        rec["challenging"] = not_run("Intermediate did not pass (" + ", ".join(ibad) + "): Craig's rule runs Challenging only if Intermediate passes")
        return rec
    rec["challenging"] = dict(status="RUN", **run_challenging(size))
    return rec


# --------------------------------------------------------------------------- the real runners (need mujoco)
def _model_ranges(size, mass_case="mid"):
    from harness import Robot
    import math as m
    r = Robot(size, mass_case)
    return {n: (m.degrees(float(r.lo[i])), m.degrees(float(r.hi[i]))) for n, i in r.idx.items()}, r


def check_limits(size):
    lim = soft_limits(size)
    ranges, _ = _model_ranges(size)
    return lim, model_mismatches(size, lim, ranges)


def make_runners(out, walk_json, mass_case="mid"):
    import basic_report
    import basic_tier as B
    import intermediate_tier as IM
    import challenging_tier as C
    from harness import Robot
    os.makedirs(out, exist_ok=True)
    wj = json.load(open(walk_json))["result"]

    def run_basic(size):
        B.MODE = "balance"
        setting = wj.get(size)
        if setting is None:
            raise SystemExit(f"{walk_json} has no completed walk setting for {size}; run walk_study.py first")
        B.walk_setting = lambda sz, s=setting: s
        r = Robot(size, mass_case)
        res = dict(size=size, mass_case=mass_case, controller="balance.py + walk setting", walk_setting=setting)
        for name, fn in (("quiet_standing", B.quiet_standing), ("weight_shift", B.weight_shift), ("slow_walk", B.slow_walk),
                         ("turn_in_place_90", B.turn_in_place), ("forward_reach", B.forward_reach), ("arm_swing", B.arm_swing)):
            res[name] = fn(r)
            print(size, "basic", name, "done", flush=True)
        src = os.path.join(out, f"basic_results_{size}.json")
        json.dump(res, open(src, "w"), indent=1, default=float)
        link = os.path.join(out, f"unit1_{size}.meta.json")
        if os.path.lexists(link):
            os.remove(link)
        os.symlink(os.path.join(HERE, f"unit1_{size}.meta.json"), link)
        basic_report.HERE = out
        basic_report.main(os.path.basename(src))
        v = json.load(open(os.path.join(out, f"basic_verdicts_{size}.json")))
        peaks = [res["slow_walk"].get("knee_vel_peak_deg_s", 0.0), res["turn_in_place_90"].get("knee_vel_peak_deg_s", 0.0)]
        return dict(verdicts=v["verdicts"], fails=v["fails"], knee_speed_peaks_deg_s=peaks)

    def run_intermediate(size):
        B.MODE = "balance"
        r = Robot(size, mass_case)
        res = dict(size=size, mass_case=mass_case, controller="balance.py + walk setting")
        for name, fn in IM.TESTS:
            res[name] = fn(r)
            print(size, "intermediate", name, "done", flush=True)
        md, verd = IM.report(res, r.meta)
        json.dump(res, open(os.path.join(out, f"intermediate_results_{size}.json"), "w"), indent=1, default=float)
        open(os.path.join(out, f"intermediate_results_{size}.md"), "w").write(md)
        return dict(verdicts=verd["verdicts"], fails=verd["fails"])

    def run_challenging(size):
        B.MODE = "balance"
        r = Robot(size, mass_case)
        res = dict(size=size, run=C.run_feasibility(r), vertical_jump=C.vertical_jump(r), jumping_jack=C.jumping_jack(r))
        json.dump(res, open(os.path.join(out, f"challenging_results_{size}.json"), "w"), indent=1, default=float)
        return dict(results_file=f"challenging_results_{size}.json", run_feasibility=res["run"])
    return run_basic, run_intermediate, run_challenging


def report_md(records, limits, ankle, walk_json):
    ok = lambda v: "pass" if v is True else ("FAIL" if v is False else "no verdict")   # noqa: E731
    md = ["# Tier revalidation (generated by sim/mujoco/tier_revalidation.py; SIM ESTIMATES)", "",
          f"Ankle model: {ankle}. Walk setting file: {os.path.basename(walk_json)}. Gate: Intermediate runs only if Basic passes, Challenging only if "
          "Intermediate passes (Craig's rule); a tier that did not run says NOT RUN and has no numbers.", "",
          "| Size | Basic passed | Basic movements not passed | Swing-end knee speed, measured / bar °/s | Intermediate | Challenging |",
          "| :--- | :--- | :--- | :--- | :--- | :--- |"]
    for r in records:
        b = r["basic"]
        sw = b["swing_end_bar"]
        i, c = r["intermediate"], r["challenging"]
        md.append(f"| {r['size']} | {'yes' if b['passed'] else 'NO'} | {', '.join(b['movements_not_passed']) or 'none'} | {sw['measured_peak_deg_s']:.0f} / {sw['bar_deg_s']} "
                  f"({'met' if sw['met'] else 'not met'}) | {i['status'] if i['status'] == 'NOT RUN' else ('pass' if i['passed'] else 'FAIL: ' + ', '.join(i['movements_not_passed']))} | "
                  f"{c['status']} |")
    md += ["", "Soft limits read from docs/mechanical/joint_stops/joint_stops_<size>.json (degrees, left side):", ""]
    for sz, lim in limits.items():
        md.append(f"- {sz}: " + ", ".join(f"{j} {lo:g}..{hi:g}" for j, (lo, hi) in sorted(lim.items())))
    return "\n".join(md) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sizes", default=",".join(SIZES))
    ap.add_argument("--out", default=os.path.join(HERE, "tier_revalidation_out"))
    ap.add_argument("--walk-json", default=os.path.join(HERE, "results", "walk_study.json"))
    ap.add_argument("--ankle", default="stock", choices=["stock", "geared"], help="label only: which ankle model the built unit1_<size>.xml files carry")
    ap.add_argument("--build", action="store_true", help="rebuild each model with build_model.py first (stock, or --ankle geared with --stage-eff)")
    ap.add_argument("--stage-eff", type=float, default=1.0)
    ap.add_argument("--no-swing-gate", action="store_true", help="report the swing-end speed bar but do not make it part of the Basic gate")
    ap.add_argument("--plan", action="store_true", help="print the soft limits and the plan, simulate nothing")
    a = ap.parse_args()
    sizes = a.sizes.split(",")
    limits = {sz: soft_limits(sz) for sz in sizes}
    if a.plan:
        for sz in sizes:
            print(sz, "swing-end bar", SWING_END_BAR[sz], "deg/s;", len(limits[sz]), "soft limits from docs/mechanical/joint_stops/joint_stops_%s.json" % sz)
        print("gate: Basic -> Intermediate (only if Basic passes) -> Challenging (only if Intermediate passes)")
        return 0
    if a.build:
        for sz in sizes:
            cmd = [sys.executable, os.path.join(HERE, "build_model.py"), "--size", sz, "--ankle", "stock" if a.ankle == "stock" else "geared"]
            if a.ankle == "geared":
                cmd += ["--stage-eff", str(a.stage_eff)]
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
    for sz in sizes:
        lim, bad = check_limits(sz)
        if bad:
            raise SystemExit(f"{sz}: the built model differs from docs/mechanical/joint_stops/joint_stops_{sz}.json: {bad}. Rebuild with build_model.py (or pass --build).")
    runners = make_runners(a.out, a.walk_json)
    records = [run_gated(sz, *runners, swing_gate=not a.no_swing_gate) for sz in sizes]
    os.makedirs(a.out, exist_ok=True)
    json.dump(dict(ankle=a.ankle, walk_json=os.path.basename(a.walk_json), swing_end_bar=SWING_END_BAR, soft_limits=limits, records=records),
              open(os.path.join(a.out, "tier_revalidation.json"), "w"), indent=1, default=float)
    md = report_md(records, limits, a.ankle, a.walk_json)
    open(os.path.join(a.out, "tier_revalidation.md"), "w").write(md)
    print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
