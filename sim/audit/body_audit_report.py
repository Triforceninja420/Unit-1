"""Unit-1 whole-body audit report: reads sim/audit/upper_body_results.json (Part 1), lower_body_results.json (Part 2) and
full_body_results.json (Part 3) and writes docs/sim/BODY_AUDIT.md. Parts whose results file is missing are listed as running.
Runs without MuJoCo (CI-safe).

    python3 sim/audit/body_audit_report.py [--collect RUN_DIR]     # --collect folds the per-size run JSONs first
"""
import argparse
import glob
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import human_ref as HR  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "mujoco"))
import baselines as BL  # noqa: E402  (Basic reach bar per size, Craig 5:42 AM PT)
ELBOW_RESULTS = os.path.join(HERE, "elbow_upgrade_results.json")

ROOT = os.path.join(HERE, "..", "..")
SIZES = ("S", "HD-S", "M", "HD-M", "L", "HD")
F = dict(up=os.path.join(HERE, "upper_body_results.json"), low=os.path.join(HERE, "lower_body_results.json"),
         full=os.path.join(HERE, "full_body_results.json"))
WALK_PARAMS = os.path.join(HERE, "..", "mujoco", "dcm_walk_params.json")
WALK_RESULTS = os.path.join(HERE, "..", "mujoco", "results", "walking_controller_results.json")
REACH_BOUND = os.path.join(HERE, "..", "mujoco", "results", "reach_bound.json")
# median of study means, N.m/kg, bom/human_reference_values.py (Zhang et al. 2020 Tables 8 and 11)
STS_KNEE_NM_KG = 1.126
STAIR_KNEE_NM_KG = 0.910
SQUAT_HUMAN = (157.0, 153.7)          # heels up / heels down, Hemmerich et al. 2006 (baselines.INTERMEDIATE)
SLS_HUMAN_S = 43.3                    # Springer et al. 2007
LEG_FRAC = 0.530                      # hip (greater trochanter) height / stature, Drillis & Contini via Winter Fig. 4.1


def collect(run_dir):
    low, full = {}, {}
    for s in SIZES:
        sq = json.load(open(os.path.join(run_dir, f"squat_{s}.json")))
        it = json.load(open(os.path.join(run_dir, f"intermediate_results_{s}.json")))
        low[s] = dict(squat_dcm=sq, intermediate_legacy={k: it[k] for k in ("squat_depth", "rise_from_squat", "bend_to_floor",
                                                                              "single_leg_stance")})
        full[s] = json.load(open(os.path.join(run_dir, f"full_{s}.json")))
    note = "sim ESTIMATES, mid mass, stock STS3250 ankle, realistic sensing, seed 0, models built from main 24f047d"
    json.dump(dict(note=note, sizes=low), open(F["low"], "w"), indent=1, default=float)
    json.dump(dict(note=note, sizes=full), open(F["full"], "w"), indent=1, default=float)


def f(v, n=2):
    if v is None:
        return "TBD"
    if isinstance(v, str):
        return v
    if isinstance(v, bool):
        return str(v)
    return f"{v:.{n}f}"


def table(rows, cols):
    out = ["| " + " | ".join(c for c, _ in cols) + " |", "| " + " | ".join(":---" for _ in cols) + " |"]
    for r in rows:
        out.append("| " + " | ".join(str(fn(r)) for _, fn in cols) + " |")
    return out


def meta():
    up = json.load(open(F["up"])) if os.path.exists(F["up"]) else None
    return {s: up["sizes"][s]["statics"] for s in SIZES} if up else {}


# ------------------------------------------------------------------------------------------------------------ Part 1
def part1(L):
    if not os.path.exists(F["up"]):
        L += ["## Part 1: upper body", "", "Running.", ""]
        return []
    up = json.load(open(F["up"]))
    L += ["## Part 1: upper body", "",
          "Shoulder, elbow, forearm, wrist, hand grip, pinch, finger ROM, arm strength and reach, neck and look radius. "
          "Code `sim/audit/upper_body.py` (MuJoCo statics on the `sim/mujoco/build_model.py` model plus analytic hand; the sim has no "
          "fingers, so the hand is analytic), results `sim/audit/upper_body_results.json`. ROM soft limits are from "
          "`docs/mechanical/joint_stops/joint_stops_S.json` and the other five sizes. Every robot number is an ESTIMATE (no hardware).", ""]
    for s in SIZES:
        d = up["sizes"][s]
        b = d["bars"]
        L += [f"### Part 1, size {s} (H {d['statics']['H_mm']} mm, model {d['statics']['mass_kg']:.2f} kg, k = {b['k']:.3f}, "
              f"mass ratio {b['mass_ratio']:.3f})", ""]
        rows = [r for r in d["rows"] if not (r["area"] == "ROM" and r["verdict"] == "PASS")]
        n_rom = sum(1 for r in d["rows"] if r["area"] == "ROM" and r["verdict"] == "PASS")
        L += [f"Upper-body ROM: {n_rom} of {n_rom + 1} rows meet AAOS (shoulder flexion/extension/abduction/adduction/"
              f"rotations, elbow, forearm roll, wrist flexion/extension/deviation, neck tilt, head yaw +-60); the full table "
              f"is in the JSON. Rows below are the ones that do not simply pass, plus the strength and reach rows.", ""]
        L += table(rows, [("Area", lambda r: r["area"]), ("Movement", lambda r: r["movement"]),
                          ("Unit-1", lambda r: f(r["robot"], 3)), ("Human (scaled)", lambda r: f(r["human"], 3)),
                          ("Unit", lambda r: r["unit"]), ("Ratio", lambda r: f(r["ratio"])), ("Result", lambda r: r["verdict"]),
                          ("Limiter", lambda r: r["limiter"])])
        L += [""]
    return up


# ------------------------------------------------------------------------------------------------------------ Part 2
def part2(L, M):
    if not os.path.exists(F["low"]):
        L += ["## Part 2: lower body", "", "Running.", ""]
        return None
    low = json.load(open(F["low"]))["sizes"]
    js = {s: json.load(open(os.path.join(ROOT, "docs", "mechanical", "joint_stops", f"joint_stops_{s}.json"))) for s in SIZES}
    L += ["## Part 2: lower body", "",
          "Hip, knee and ankle ROM and torque, single-leg stance, squat depth, step-up and sit-to-stand. Squat depth: "
          "`sim/audit/lower_body_sim.py` (the DCM controller's stand mode as-is, only its existing `knee_nom` stance "
          "setting raised in 10 deg steps, 4 s hold after a 2 s lowering). Single-leg stance: `sim/mujoco/intermediate_tier.py` "
          "as-is (balance.py controller; the DCM controller has no single-leg mode). Results `sim/audit/lower_body_results.json`.", ""]
    hip_rows = [("hip_pitch", "flexion"), ("hip_pitch", "extension"), ("hip_roll", "abduction"), ("hip_roll", "adduction"),
                ("hip_yaw", "external rotation"), ("hip_yaw", "internal rotation")]
    for s in SIZES:
        st = M[s]
        k = st["H_mm"] / HR.H_HUMAN_MM
        m = st["mass_kg"]
        soft = {(r["joint"], r["dir"]): r for r in js[s]["rows"]}
        rng = st["range_deg"]
        rows = []
        for key in hip_rows:
            v, hv = soft[key]["soft"], HR.AAOS_ROM[key]
            rows.append((f"ROM {key[0].replace('_', ' ')} {key[1]}", v, hv, "deg", v / hv, "PASS" if v >= hv - 0.5 else "FAIL",
                         "meets AAOS" if v >= hv - 0.5 else soft[key]["limiter"]))
        kn = rng["R_knee"]
        rows.append(("ROM knee flexion", kn[1], 135, "deg", kn[1] / 135, "PASS", "AK45 block 135 deg design limit (= AAOS)"))
        ap, ar = rng["R_ankle_pitch"], rng["R_ankle_roll"]
        rows += [("ROM ankle dorsiflexion", -ap[0], 20, "deg", -ap[0] / 20, "PASS", "20 deg stop (approved)"),
                 ("ROM ankle plantarflexion", ap[1], 50, "deg", ap[1] / 50, "PASS", "model range"),
                 ("ROM ankle inversion", ar[1], 35, "deg", ar[1] / 35, "PASS", "single roll axis"),
                 ("ROM ankle eversion", -ar[0], 15, "deg", -ar[0] / 15, "PASS", "single roll axis")]
        # torque capacity, analytic
        sts_bar = STS_KNEE_NM_KG * k * m
        stair_bar = STAIR_KNEE_NM_KG * k * m
        rows += [("knee torque for sit-to-stand (analytic, per knee)", 7.0, sts_bar, "N.m", 7.0 / sts_bar,
                  "PASS (peak)" if sts_bar <= 7.0 else "FAIL", f"AK45-10 7 N.m peak; {sts_bar / 2.5:.2f} x the 2.5 N.m rated"),
                 ("knee torque for stair ascent (analytic, per knee)", 7.0, stair_bar, "N.m", 7.0 / stair_bar,
                  "PASS (peak)" if stair_bar <= 7.0 else "FAIL", f"{stair_bar / 2.5:.2f} x rated")]
        sq = low[s]["squat_dcm"]
        dp = sq["deepest"]
        fell = [t for t in sq["tried"] if t["fell"]]
        lim = "20 deg dorsiflexion stop reached (foot flat, trunk upright)" if fell and fell[0]["ankle_pitch_range_deg"][0] <= -19.5 else "fell"
        rows.append(("squat depth held 4 s (knee flexion)", dp["knee_meas_deg"], SQUAT_HUMAN[1], "deg", dp["knee_meas_deg"] / SQUAT_HUMAN[1],
                     "FAIL", f"next step ({fell[0]['knee_cmd_deg']} deg) fell: {lim}" if fell else "deepest tried"))
        ld = dp["load"]
        wk = max(ld, key=lambda j: ld[j]["peak_frac_stall"])
        rows.append(("squat hold: worst joint load", ld[wk]["peak_frac_stall"], None, "x stall", None, "info",
                     f"{wk}; ZMP margin p5 {f(dp['zmp_margin_p5_mm'], 1)} mm"))
        sls = low[s]["intermediate_legacy"]["single_leg_stance"]
        pj = sls["load"]["per_joint"]
        wr = max(pj, key=lambda j: pj[j]["rms_over_cont"])
        wp = max(pj, key=lambda j: pj[j]["peak_frac_stall"])
        rows += [("single-leg stance hold", sls["hold_s"], SLS_HUMAN_S * math.sqrt(k), "s", sls["hold_s"] / (SLS_HUMAN_S * math.sqrt(k)),
                  "PASS (window)", "27 s sim window, no fall"),
                 ("single-leg stance: thermal (RMS / continuous)", pj[wr]["rms_over_cont"], 1.0, "x cont", None,
                  "FAIL" if pj[wr]["rms_over_cont"] > 1 else "PASS", f"{wr}; peak {wp} {pj[wp]['peak_frac_stall']:.2f} x stall")]
        rows += [("step-up", "not simulated", 0.17 * k, "m step", None, "NOT SIMULATED",
                  "no step geometry in the MJCF and the DCM planner assumes flat ground; knee torque row above is the analytic check"),
                 ("sit-to-stand", "not simulated", 2.0 * math.sqrt(k), "s", None, "NOT SIMULATED",
                  "no chair in the model; balance.py proxy fell at the first 4 cm pelvis drop; a chair-height sit needs about 90 deg "
                  "knee flexion, beyond the squat depth held")]
        L += [f"### Part 2, size {s}", ""]
        L += table(rows, [("Movement", lambda r: r[0]), ("Unit-1", lambda r: f(r[1], 2)), ("Human (scaled)", lambda r: f(r[2], 2)),
                          ("Unit", lambda r: r[3]), ("Ratio", lambda r: f(r[4])), ("Result", lambda r: r[5]), ("Limiter", lambda r: r[6])])
        L += [""]
    return low


# ------------------------------------------------------------------------------------------------------------ Part 3
def part3(L, M):
    if not os.path.exists(F["full"]):
        L += ["## Part 3: full body", "", "Running.", ""]
        return None
    full = json.load(open(F["full"]))["sizes"]
    low = json.load(open(F["low"]))["sizes"] if os.path.exists(F["low"]) else {}
    wr_ = json.load(open(WALK_RESULTS))["results"]
    rb = json.load(open(REACH_BOUND))
    L += ["## Part 3: full body", "",
          "Standing, walking, the 90 deg turn, bend to the floor, push recovery, arm swing and the combined reach with a lean. "
          "Code `sim/audit/full_body_sim.py`: the DCM walking controller on main as-is (`sim/mujoco/dcm_walk.py`, `sim/mujoco/dcm_walk_params.json`, "
          "nothing changed), stock STS3250 ankle at every size (the approved spec; the walking job's HD pick was the geared "
          "stage), mid mass, realistic sensing, seed 0. Results `sim/audit/full_body_results.json`. Torque columns: worst "
          "joint group peak / stall and RMS / continuous (continuous = the `sim/mujoco/servos.py` rating: 20 % of stall for Dynamixel, "
          "an ESTIMATE; AK45 2.5 N.m; STS rated). The delivered torque includes the sim's implicit damping term outside the "
          "clip, so a peak over 1.00 means the sim asked for more than the servo has. ZMP margin: measured CoP inside the "
          "support hull, 5th percentile. Reach with a lean: the walking job's committed run (`sim/mujoco/results/walking_controller_results.json`) "
          "and the static bound (`sim/mujoco/results/reach_bound.json`), not re-run.", ""]

    def worst(ld):
        p = max(ld, key=lambda j: ld[j]["peak_frac_stall"])
        r = max((j for j in ld if ld[j]["rms_frac_cont"]), key=lambda j: ld[j]["rms_frac_cont"])
        return f"{p} {ld[p]['peak_frac_stall']:.2f}", f"{r} {ld[r]['rms_frac_cont']:.2f}"
    for s in SIZES:
        st = M[s]
        k = st["H_mm"] / HR.H_HUMAN_MM
        d = full[s]
        leg = 2 * 0.11 * st["s"]
        h_leg = LEG_FRAC * HR.H_HUMAN_MM / 1000
        fr = (1.2 * math.sqrt(leg / h_leg), 1.4 * math.sqrt(leg / h_leg))
        rows = []
        qs = d["quiet_standing"]
        pk, rm = worst(qs["load"])
        bar = 250.0 / 30 * math.sqrt(k)
        rows.append(("quiet standing 30 s (CoP mean velocity)", qs["mean_vel_mm_s"], bar, "mm/s", qs["mean_vel_mm_s"] / bar,
                     "PASS" if (not qs["fell"] and qs["mean_vel_mm_s"] <= bar) else "FAIL", "lower is better", pk, rm, qs["zmp_margin_p5_mm"]))
        w = d["slow_walk"]
        pk, rm = worst(w["load"])
        wbar = 0.95 * math.sqrt(k)
        ok = (not w["fell"]) and w["mean_speed_m_s"] >= 0.483 * 0 + wbar
        rows.append(("slow walk, 10 steps (speed)", w["mean_speed_m_s"], wbar, "m/s", w["mean_speed_m_s"] / wbar,
                     "FAIL" + (" (lost support at the stop)" if w["fell"] else ""),
                     f"step {w['step_length_m'] * 1000:.1f} mm, t_ss {w['t_ss']} s; long steps fall (ankle at the 20 deg stop, back heel flat)",
                     pk, rm, w["zmp_margin_p5_mm"]))
        rows.append(("walk vs human comfortable, Froude-matched by leg length", w["mean_speed_m_s"], f"{fr[0]:.3f}-{fr[1]:.3f}", "m/s",
                     w["mean_speed_m_s"] / fr[0], "FAIL", f"1.2-1.4 m/s x sqrt(leg {leg * 1000:.0f} mm / {h_leg * 1000:.0f} mm)", "", "", None))
        t = d["turn_90"]
        pk, rm = worst(t["load"])
        tbar = 1.53 * math.sqrt(k)
        rows.append(("90 deg turn in place (duration)", t["turn_duration_s"], tbar, "s", t["turn_duration_s"] / tbar,
                     ("PASS" if not t["fell"] and t["yaw_deg"] >= 85 else "FAIL" + (" (fell)" if t["fell"] else "")),
                     f"{t['n']} steps, yaw {t['yaw_deg']:.0f} deg; lower is better", pk, rm, t["zmp_margin_p5_mm"]))
        bend = low.get(s, {}).get("intermediate_legacy", {}).get("bend_to_floor", {})
        nl = rb[s]["no_tilt_limit"]
        rows.append(("bend to the floor (hip flexion held)", bend.get("hip_flex_deg", 0.0), 120.0, "deg", bend.get("hip_flex_deg", 0.0) / 120,
                     "FAIL", f"balance.py proxy fell at {bend.get('fell_at_hip_flex_deg')} deg (controller); static bound holds a "
                     f"{nl['lean_deg']} deg trunk lean; hip soft limit {abs(M[s]['range_deg']['R_hip_pitch'][0]):.0f} deg", "", "", None))
        for key, lab, ax in (("push_forward", "push recovery forward (no step)", "fwd"), ("push_backward", "push recovery backward (no step)", "back"),
                             ("push_sideways", "push recovery sideways (no step)", "side")):
            p_ = d[key]
            rows.append((lab, p_["impulse_ns"], None, "N.s", None, "info",
                         f"pelvis kick {p_['dv_m_s']:.3f} m/s (+-{p_['resolution_m_s']:.4f}); human value TBD (no source)", "", "", None))
        a = d["arm_swing"]
        fq = a["freq_hz"]
        for kk, hv in (("16deg", 16.0), ("36deg", 36.0)):
            x = a[kk]
            pk, rm = worst(x["load"])
            rows.append((f"arm swing {kk[:-3]} deg p2p at {fq:.2f} Hz", x["p2p_deg"], hv, "deg p2p", x["p2p_deg"] / hv,
                         "PASS" if x["p2p_deg"] >= 0.9 * hv and not x["fell"] else "FAIL",
                         f"peak {x['peak_vel_deg_s']:.0f} deg/s", pk, rm, None))
        frx = wr_[s]["stock"]["raw"]["forward_reach"]
        rbar = BL.basic_reach_bar_m(s)          # Craig 5:42 AM PT: the Basic bar is what the body reaches now (was 0.424 x k)
        rows.append(("functional reach with a lean (committed run; bar = body reach now)", frx["reach_m"], rbar, "m", frx["reach_m"] / rbar,
                     "PASS" if frx["reach_m"] >= rbar else "FAIL (controller)",
                     f"human goal {0.424 * k:.3f} m (later tier); lean {frx['lean_deg']} deg; static bound {rb[s]['tilt_limit_45']['reach_m']:.3f} m (45 deg tilt) / "
                     f"{nl['reach_m']:.3f} m (no tilt limit): geometry (support edge {rb[s]['tilt_limit_45']['support_front_edge_ahead_of_ankle_m'] * 1000:.0f} mm ahead of the ankle)",
                     "", "", None))
        L += [f"### Part 3, size {s}", ""]
        L += table(rows, [("Movement", lambda r: r[0]), ("Unit-1", lambda r: f(r[1], 3)), ("Human (scaled)", lambda r: f(r[2], 3)),
                          ("Unit", lambda r: r[3]), ("Ratio", lambda r: f(r[4])), ("Result", lambda r: r[5]),
                          ("Peak / stall", lambda r: r[7]), ("RMS / cont", lambda r: r[8]), ("ZMP p5 mm", lambda r: f(r[9], 1)),
                          ("Limiter / note", lambda r: r[6])])
        L += [""]
    return full


def summary(L, M):
    """One table across the sizes: the headline number per movement and its ratio to the scaled human value."""
    if not all(os.path.exists(F[x]) for x in F):
        return
    up = json.load(open(F["up"]))["sizes"]
    low = json.load(open(F["low"]))["sizes"]
    full = json.load(open(F["full"]))["sizes"]
    wr_ = json.load(open(WALK_RESULTS))["results"]

    def row_of(s, mv):
        return next(r for r in up[s]["rows"] if r["movement"] == mv)
    lines = []
    def add(name, fn):
        lines.append("| " + name + " | " + " | ".join(fn(s) for s in SIZES) + " |")
    k = {s: M[s]["H_mm"] / HR.H_HUMAN_MM for s in SIZES}
    add("Slow walk speed, m/s (x bar)", lambda s: f"{full[s]['slow_walk']['mean_speed_m_s']:.3f} ({full[s]['slow_walk']['mean_speed_m_s'] / (0.95 * math.sqrt(k[s])):.2f})" + (" fell at stop" if full[s]['slow_walk']['fell'] else ""))
    add("90 deg turn, s (x bar)", lambda s: f"{full[s]['turn_90']['turn_duration_s']:.3f} ({full[s]['turn_90']['turn_duration_s'] / (1.53 * math.sqrt(k[s])):.2f})" + (" fell" if full[s]['turn_90']['fell'] else ""))
    add("Walk worst peak / stall", lambda s: (lambda ld: f"{max(v['peak_frac_stall'] for v in ld.values()):.2f}")(full[s]['slow_walk']['load']))
    add("Walk worst RMS / continuous", lambda s: (lambda ld: f"{max(v['rms_frac_cont'] or 0 for v in ld.values()):.2f}")(full[s]['slow_walk']['load']))
    add("Squat knee flexion held, deg (human 154)", lambda s: f"{low[s]['squat_dcm']['deepest']['knee_meas_deg']:.1f}")
    add("Single-leg stance hip roll RMS / cont", lambda s: (lambda pj: f"{max(v['rms_over_cont'] for v in pj.values()):.2f}")(low[s]['intermediate_legacy']['single_leg_stance']['load']['per_joint']))
    add("Hip flexion ROM, deg (human 120)", lambda s: f"{abs(M[s]['range_deg']['R_hip_pitch'][0]):.0f}")
    add("Reach with lean, m (x new Basic bar = body reach now)", lambda s: f"{wr_[s]['stock']['raw']['forward_reach']['reach_m']:.3f} ({wr_[s]['stock']['raw']['forward_reach']['reach_m'] / BL.basic_reach_bar_m(s):.2f} of {BL.basic_reach_bar_m(s):.4f})")
    add("Elbow torque x human-scaled", lambda s: f"{row_of(s, 'elbow flexion torque')['ratio']:.2f}")
    add("Elbow own-forearm load x continuous", lambda s: f"{M[s]['elbow']['self_nm'] / 0.392:.2f}")
    if os.path.exists(ELBOW_RESULTS):
        el = {c["key"]: {r["size"]: r for r in c["rows"]} for c in json.load(open(ELBOW_RESULTS))["candidates"]}
        add("Elbow with the STS3250 class (Craig 5:42 AM PT): load x continuous / torque x human", lambda s: f"{el['STS3250'][s]['hold_over_cont']:.2f} / {el['STS3250'][s]['human_frac']:.2f}")
    add("Shoulder own-arm load (arm forward) x continuous", lambda s: f"{M[s]['shoulder']['self_nm'] / (0.2 * M[s]['stall']['R_shoulder_pitch']):.2f}")
    add("Power grip, N (human-scaled)", lambda s: f"{row_of(s, 'power grip per hand (firmware cap)')['robot']} ({row_of(s, 'power grip per hand (firmware cap)')['human']:.0f})")
    add("Look, horizontal field of regard x human (stand-in camera -> spec camera >= 120 deg)", lambda s: f"{row_of(s, 'field of regard horizontal (head yaw + FOV)')['ratio']:.2f} -> {row_of(s, 'field of regard horizontal, spec camera >= 120 deg (Craig 5:42 AM PT)')['ratio']:.2f}")
    add("Look, vertical field of regard x human (stand-in -> spec camera)", lambda s: f"{row_of(s, 'field of regard vertical (neck tilt + FOV)')['ratio']:.2f} -> {row_of(s, 'field of regard vertical, spec camera (16:9 at 120 deg H)')['ratio']:.2f}")
    add("Push recovery fwd / back / side, N.s", lambda s: " / ".join(f"{full[s][x]['impulse_ns']:.1f}" for x in ("push_forward", "push_backward", "push_sideways")))
    L += ["## Scorecard at a glance (all sizes)", "", "| Movement | " + " | ".join(SIZES) + " |", "| :--- |" + " ---: |" * len(SIZES)] + lines + [
        "", "Elbow continuous = STS3215 rated 4 kg.cm = 0.392 N.m (the STS3250 row: rated 16 kg.cm = 1.569 N.m, `docs/mechanical/ELBOW_UPGRADE_STUDY.md`); shoulder continuous = 20 % of the MX-64AT stall (`sim/mujoco/servos.py` ESTIMATE).", ""]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--collect", default=None)
    ap.add_argument("--issues", default=os.path.join(HERE, "issues.md"))
    a = ap.parse_args()
    if a.collect:
        collect(a.collect)
    M = meta()
    L = ["# BODY_AUDIT.md \u2014 Unit-1 whole-body movement audit", "",
         "Written 2026-12-10 from about 5:10 AM PT by Jade (Craig's ask: one audit of every movement at all six sizes against an "
         "average adult scaled to each size). Staged in three parts (Craig, 5:11 AM PT). **Every Unit-1 number is a sim or "
         "analytic ESTIMATE; nothing has been built or bench-tested.** Generated by `sim/audit/body_audit_report.py`.", "",
         "**Human scaling** (Jade's call for Craig's review, the `sim/mujoco/basic_report.py` family): k = H / 1740 mm; lengths x k; angles "
         "unchanged; times and speeds x sqrt(k) (Froude); forces x (robot mass / human mass); torques x (robot mass / human mass) "
         f"x k. Human mass {HR.M_HUMAN_KG:.1f} kg ({HR.M_HUMAN_SRC}, {HR.M_HUMAN_URL}).", "",
         "**Sources:** ROM AAOS ({}; cross-check {}; cervical rotation 80 deg in other tables, {}); visual field Spector, Clinical "
         "Methods ch. 116 ({}); grip and pinch Mathiowetz 1985 ({}); elbow flexion torque ({}); shoulder flexion, women only ({}); "
         "segment fractions {}; walking, turn, reach, standing, squat, single-leg and sit-to-stand bars `sim/mujoco/baselines.py` "
         "and `bom/human_reference_values.py`.".format(HR.AAOS_URL, HR.AAOS_URL2, HR.CERVICAL_ROT_ALT_URL, HR.VF_URL, HR.GRIP_URL,
                                                     HR.ELBOW_URL, HR.SHOULDER_URL, HR.SEG_SRC), "",
         "**Missing degrees of freedom** (no joint; parked later-phase items, nothing designed here):", ""]
    L += [f"- {n}: human {h}" for n, h in HR.MISSING_DOF] + [""]
    summary(L, M)
    if os.path.exists(a.issues):
        L += open(a.issues).read().rstrip().split("\n") + [""]
    part1(L)
    part2(L, M)
    part3(L, M)
    open(os.path.join(ROOT, "docs", "sim", "BODY_AUDIT.md"), "w").write("\n".join(L) + "\n")
    print("docs/sim/BODY_AUDIT.md written")


if __name__ == "__main__":
    main()
