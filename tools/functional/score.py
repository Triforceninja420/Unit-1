#!/usr/bin/env python3
"""Unit-1 two-score tool: percent BUILDABLE and percent FUNCTIONAL (Jaden, 2026-12-13, Craig 3:23 AM PT). Both target 100 %. ESTIMATES.

Usage: score.py REPO_PATH --build NAME [--json] [--write-spec FILE]
  NAME is a key of BUILDS below (main | planned) or a path to a build-evidence JSON with the same fields.

PERCENT BUILDABLE = parts exist AND assemble.
  1. tools/buildability/buildability.py compute() on REPO_PATH (slot map + overrides; buildable = class a + b over applicable).
  2. Assembly gate: every position listed in the build's 'assembly_open' (open clash / overhang from a fit check, or a sim
     envelope gap under 62.67 mm) moves from buildable to not buildable until the fix is drawn and re-checked.
  pct_buildable = (buildable - assembly_open positions that were counted buildable) / applicable.

PERCENT FUNCTIONAL = meets a human-level spec per joint/limb at the target mass (SPEC['target_mass_kg']).
  Items score pass 1 / partial 0.5 / fail 0. Per-joint items (torque peak, torque continuous, speed, range of motion) weigh 1;
  whole-body tasks (walk, grip, reach, push recovery, push-up) weigh 3. pct_functional = 100 * sum(w * s) / sum(w).
  Rules per item kind:
    torque_peak  actuator peak >= need -> pass; >= 0.5 x need -> partial; else fail
    torque_cont  actuator continuous >= max(human need, the build's sim RMS 'sim_rms') -> pass; >= 0.5 x need -> partial; else fail
    speed        actuator no-load at the 54.6 V bus >= 1.3 x human peak joint speed -> pass; >= 1.0 x -> partial; else fail
    rom          joint range (deg, total arc) >= human functional arc -> pass; >= 0.75 x -> partial; else fail
    walk         sim median speed >= 0.95 x 1.4 m/s with >= 17/19 practice battery -> pass; >= 1.0 m/s with >= 17/19 -> partial
    grip         power grip >= 400 N -> pass; >= 200 N -> partial; not measured or less -> fail
    reach        arm reach >= 0.95 x human AND 5 kg pick miss <= 50 mm -> pass; one of the two -> partial
    push_recovery recovered backward push dv >= 0.5 m/s -> pass; >= 0.25 m/s -> partial; untested or less -> fail
    push_up      every push-up joint: peak >= 1.2 x need and continuous >= 0.7 x need -> pass; all peaks >= need -> partial
Human needs that scale with mass use need_per_kg x target mass. Sources are in SPEC (each item 'src')."""
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
G = 9.81
SPEC = {
 "target_mass_kg": 108.5, "height_m": 1.83,
 "sources": {
  "winter": "Winter DA, Biomechanics and Motor Control of Human Movement, 4th ed., Wiley 2009, appendix A gait data (sagittal moments ~1 N.m/kg hip/knee, ~1.6 N.m/kg ankle at natural-fast cadence; peak joint speeds) https://doi.org/10.1002/9780470549148",
  "fukuchi": "Fukuchi CA, Fukuchi RK, Duarte M. A public dataset of overground and treadmill walking kinematics and kinetics in healthy individuals. PeerJ 2018;6:e4640 https://peerj.com/articles/4640/",
  "bohannon": "Bohannon RW, Williams Andrews A. Normal walking speed: a descriptive meta-analysis. Physiotherapy 2011;97:182-189 (about 1.4 m/s adults) https://pubmed.ncbi.nlm.nih.gov/21820535/",
  "harbo": "Harbo T, Brincks J, Andersen H. Maximal isokinetic and isometric muscle strength of major muscle groups related to age, body mass, height, and sex in 178 healthy subjects. Eur J Appl Physiol 2012;112:267-275 https://pubmed.ncbi.nlm.nih.gov/21503702/ (arm values used are rounded adult-male isometric figures, ESTIMATE)",
  "mathiowetz": "Mathiowetz V et al. Grip and pinch strength: normative data for adults. Arch Phys Med Rehabil 1985;66:69-74 (men 20-29 power grip 538 +- 97 N; repo docs/mechanical/HANDS.md) https://pubmed.ncbi.nlm.nih.gov/3970590/",
  "ebben": "Ebben WP et al. Kinetic analysis of several variations of push-ups. J Strength Cond Res 2011;25:2891-2894 (69 % body weight on the hands up, 75 % down) https://pubmed.ncbi.nlm.nih.gov/21873902/",
  "morrey": "Morrey BF et al. A biomechanical study of normal functional elbow motion. J Bone Joint Surg Am 1981;63:872-877 (functional arc 30-130 deg) https://pubmed.ncbi.nlm.nih.gov/7240327/",
  "soucie": "Soucie JM et al. Range of motion measurements: reference values. Haemophilia 2011;17:500-507 https://pubmed.ncbi.nlm.nih.gov/21070485/",
  "drillis": "Drillis R, Contini R, Bluestein M. Body segment parameters. Artif Limbs 1964;8:44-66 (upper arm 0.186 H, forearm 0.146 H, hand 0.108 H; reach to grip about 0.39 H)",
  "hsiao": "Hsiao ET, Robinovitch SN. Biomechanical influences on balance recovery by stepping. J Biomech 1999;32:1099-1106 https://pubmed.ncbi.nlm.nih.gov/10476848/ (push recovery target dv 0.5 m/s is an ESTIMATE mapping of their lean-release thresholds)"},
 "joints": {
  "hip_pitch":     {"peak_per_kg": 1.1, "cont_per_kg": 0.45, "speed_rad_s": 4.5, "arc_deg": 120, "src": "winter,fukuchi,soucie"},
  "hip_roll":      {"peak_per_kg": 1.0, "cont_per_kg": 0.5, "speed_rad_s": 2.0, "arc_deg": 45, "src": "winter,soucie"},
  "knee":          {"peak_per_kg": 1.0, "cont_per_kg": 0.4, "speed_rad_s": 7.0, "arc_deg": 120, "src": "winter,fukuchi,soucie"},
  "ankle_pitch":   {"peak_per_kg": 1.6, "cont_per_kg": 0.6, "speed_rad_s": 5.5, "arc_deg": 45, "src": "winter,fukuchi,soucie"},
  "shoulder_pitch":{"peak_nm": 70, "cont_nm": 35, "speed_rad_s": 3.0, "arc_deg": 150, "src": "harbo,soucie"},
  "shoulder_roll": {"peak_nm": 65, "cont_nm": 32.5, "speed_rad_s": 3.0, "arc_deg": 120, "src": "harbo,soucie"},
  "shoulder_yaw":  {"peak_nm": 45, "cont_nm": 22.5, "speed_rad_s": 3.0, "arc_deg": 120, "src": "harbo,soucie"},
  "elbow":         {"peak_nm": 75, "cont_nm": 37.5, "speed_rad_s": 3.0, "arc_deg": 100, "src": "harbo,morrey"},
  "wrist_flex":    {"peak_nm": 15, "cont_nm": 7.5, "speed_rad_s": 3.0, "arc_deg": 100, "src": "harbo,soucie"}},
 "tasks": {"walk_mps": 1.4, "battery_min": 17, "grip_pass_n": 400, "grip_partial_n": 200, "reach_m": 0.39 * 1.83, "pick_kg": 5.0,
           "pick_miss_mm": 50.0, "push_dv_pass": 0.5, "push_dv_partial": 0.25, "pushup_bw_frac": 0.75,
           "pushup_arms": {"shoulder_pitch": 0.34, "shoulder_roll": 0.17, "elbow": 0.15},
           "pushup_note": "per-arm force 0.75 x m g / 2; moment arms (m) at the bottom: upper arm 0.186 H for shoulder flexion, half that for roll (about 30 deg abduction), 0.15 m forearm offset at the elbow (ESTIMATE statics)"}}

ACT = {  # part ratings: peak / continuous N.m at the joint, no-load rad/s at the 54.6 V bus (repo slot map / parts list; ESTIMATE)
 "X15-450": (450, 145, 74.5 * 0.76 * 2 * math.pi / 60), "EC-A13720": (400, 120, 126 * 2 * math.pi / 60), "RS04": (120, 40, 200 * 2 * math.pi / 60),
 "RS03": (60, 20, 195 * 2 * math.pi / 60), "RS06": (36, 11, 480 * 2 * math.pi / 60), "RS05": (5.5, 1.8, 480 * 2 * math.pi / 60),
 "RS00": (14, 5, 315 * 2 * math.pi / 60), "X10-P20-200-E": (170, 60, 10.5), "CUSTOM-SP-640": (640, 170, 6.5), "CUSTOM-HR-675": (675, 218, 3.9), "X12-320": (320, 85, 125 * 2 * math.pi / 60), "X8-90": (90, 25, 130 * 2 * math.pi / 60)}
ROM = {"hip_pitch": 128, "hip_roll": 75, "knee": 135, "ankle_pitch": 80, "shoulder_pitch": 240, "shoulder_roll": 220, "shoulder_yaw": 160,
       "elbow": 150, "wrist_flex": 150}   # deg, model unit1_L.xml joint ranges (m109_rollyaw model; the swaps do not change ranges)
LEGS = {"hip_pitch": "X15-450", "hip_roll": "X15-450", "knee": "EC-A13720", "ankle_pitch": "X15-450"}
BUILDS = {
 "main": {"desc": "main 29dc44b: PR #89 X12-320 shoulder pitch, X8-90 elbow, RS06 roll, RS05 yaw, RETUNE_OPT; 106.11 kg",
          "mass_kg": 106.11, "acts": dict(LEGS, shoulder_pitch="X12-320", shoulder_roll="RS06", shoulder_yaw="RS05", elbow="X8-90", wrist_flex="RS00"),
          "walk": {"median_mps": 0.626, "battery_pass": 8, "src": "gait/SUMMARY.md 106.11 kg before (RETUNE_OPT)"},
          "sim_rms": {"hip_roll": 149.4}, "sim_rms_src": "DECISIONS: X15-450 hip roll RMS 149.4 N.m worst run vs 145 continuous (PR #54 gains)",
          "grip_n": None, "grip_src": "no measured or modelled grip force; docs/overview/SCALE.md: grip force is not a V1 claim; the sim hand has no finger joints",
          "reach_m": 0.79, "pick_miss_mm": 393.0, "reach_src": "model shoulder-to-hand about 0.79 m (0.186+0.146+0.108 H x 1.83 = 0.805 m class); pickup sim 5 kg miss 393 mm (shoulder roll spec)",
          "push_dv": None, "push_src": "no six-foot push-recovery sim on record (push_study.json covers small sizes only)",
          "assembly_open": {}},
 "planned": {"desc": "main + shoulder roll RS04 (S08) + shoulder yaw RS03 (S09) patches + RETUNE_PR89; 109.26 kg",
          "mass_kg": 109.26, "acts": dict(LEGS, shoulder_pitch="X12-320", shoulder_roll="RS04", shoulder_yaw="RS03", elbow="X8-90", wrist_flex="RS00"),
          "walk": {"median_mps": 0.665, "battery_pass": 16, "src": "gait/SUMMARY.md 109.26 kg after (RETUNE_PR89 + arm walking limits): 16/19, median 0.665 m/s of passing runs (gait/r3/m109_hr65_armw.jsonl)"},
          "sim_rms": {"hip_roll": 158.0}, "sim_rms_src": "hip roll X15-450 RMS 152-158 N.m vs 145 continuous (gait / mass batteries, RETUNE_PR89)",
          "grip_n": None, "grip_src": "as main",
          "reach_m": 0.79, "pick_miss_mm": 49.4, "reach_src": "yaw spec sim: RS04 roll + RS03 yaw, 5 kg miss 49.4 mm",
          "push_dv": None, "push_src": "as main",
          "assembly_open": {"S08": 2, "S09": 2}, "assembly_src": "fit/FIT_CHECK.md: RS04 bolt circle overhangs BR-SHR plate B 4.6 mm; RS03 yaw clashes the roll body (BR-SRY redraw)"}}

def grade(v, need, part=0.5):
    if v is None: return 0.0
    return 1.0 if v >= need else (0.5 if v >= part * need else 0.0)

def functional(b, spec=SPEC):
    m = spec["target_mass_kg"]; T = spec["tasks"]; items = []
    for j, s in spec["joints"].items():
        pk, ct, w0 = ACT[b["acts"][j]]
        npk = s.get("peak_nm", s.get("peak_per_kg", 0) * m); nct = s.get("cont_nm", s.get("cont_per_kg", 0) * m)
        nct = max(nct, b.get("sim_rms", {}).get(j, 0.0))   # the robot's own sim RMS also has to fit the continuous rating
        items.append((j + ".torque_peak", 1, grade(pk, npk), "%s %g vs %.0f N.m" % (b["acts"][j], pk, npk)))
        items.append((j + ".torque_cont", 1, grade(ct, nct), "%g vs %.0f N.m" % (ct, nct)))
        sp = 1.0 if w0 >= 1.3 * s["speed_rad_s"] else (0.5 if w0 >= s["speed_rad_s"] else 0.0)
        items.append((j + ".speed", 1, sp, "%.1f vs %.1f rad/s (x1.3 = %.1f)" % (w0, s["speed_rad_s"], 1.3 * s["speed_rad_s"])))
        items.append((j + ".rom", 1, grade(ROM[j], s["arc_deg"], 0.75), "%d vs %d deg" % (ROM[j], s["arc_deg"])))
    wk = b["walk"]; ok = wk["battery_pass"] >= T["battery_min"]
    ws = 1.0 if ok and wk["median_mps"] >= 0.95 * T["walk_mps"] else (0.5 if ok and wk["median_mps"] >= 1.0 else 0.0)
    items.append(("task.walk", 3, ws, "median %.3f m/s, battery %d/19 (need %.2f m/s, >= %d/19)" % (wk["median_mps"], wk["battery_pass"], 0.95 * T["walk_mps"], T["battery_min"])))
    g = b.get("grip_n"); gs = 0.0 if g is None else (1.0 if g >= T["grip_pass_n"] else (0.5 if g >= T["grip_partial_n"] else 0.0))
    items.append(("task.grip", 3, gs, "%s N (need %d)" % (g, T["grip_pass_n"])))
    a = b["reach_m"] >= 0.95 * T["reach_m"]; c = b["pick_miss_mm"] is not None and b["pick_miss_mm"] <= T["pick_miss_mm"]
    items.append(("task.reach", 3, 1.0 if a and c else (0.5 if a or c else 0.0), "reach %.2f m vs %.2f; 5 kg miss %s mm vs %g" % (b["reach_m"], 0.95 * T["reach_m"], b["pick_miss_mm"], T["pick_miss_mm"])))
    pdv = b.get("push_dv"); ps = 0.0 if pdv is None else (1.0 if pdv >= T["push_dv_pass"] else (0.5 if pdv >= T["push_dv_partial"] else 0.0))
    items.append(("task.push_recovery", 3, ps, "dv %s m/s (need %g)" % (pdv, T["push_dv_pass"])))
    F = T["pushup_bw_frac"] * b["mass_kg"] * G / 2; allp = allc = True; txt = []
    for j, arm in T["pushup_arms"].items():
        pk, ct, _ = ACT[b["acts"][j]]; need = F * arm
        allp &= pk >= 1.2 * need; allc &= ct >= 0.7 * need; txt.append("%s %g/%g vs %.0f" % (j, pk, ct, need))
    allpk = all(ACT[b["acts"][j]][0] >= F * arm for j, arm in T["pushup_arms"].items())
    items.append(("task.push_up", 3, 1.0 if allp and allc else (0.5 if allpk else 0.0), "per arm %.0f N; " % F + ", ".join(txt)))
    pct = 100.0 * sum(w * s for _, w, s, _ in items) / sum(w for _, w, _, _ in items)
    return round(pct, 2), items

def buildable(repo, b):
    sys.path.insert(0, os.path.join(repo, "tools", "buildability"))
    import buildability as B
    rows, res = B.compute(repo, os.path.join(repo, "tools", "buildability", "buildability_overrides.json"))
    cls = {r["id"]: r.get("cls", {}) for r in rows}
    delta = sum(b.get("slot_delta", {}).values())   # stage 3 steps: class changes not yet in the overrides (+ to buildable, - from it)
    gate = sum(min(n, cls.get(s, {}).get("a", 0) + cls.get(s, {}).get("b", 0)) for s, n in b.get("assembly_open", {}).items())
    pct = round(100.0 * (res["buildable"] + delta - gate) / res["applicable"], 2)
    return dict(pct_buildable=pct, pct_parts_exist=res["pct_applicable"], buildable=res["buildable"] + delta - gate, parts_exist=res["buildable"],
                assembly_gate=gate, applicable=res["applicable"], problems=res["problems"])

def score(repo, name):
    b = BUILDS[name] if name in BUILDS else json.load(open(name))
    bd = buildable(repo, b); pf, items = functional(b)
    return dict(build=name, desc=b.get("desc", ""), target_mass_kg=SPEC["target_mass_kg"], **bd, pct_functional=pf,
                items=[dict(item=i, weight=w, score=s, basis=t) for i, w, s, t in items])

def main():
    a = sys.argv[1:]
    if "--write-spec" in a:
        json.dump(dict(SPEC, actuators=ACT, rom_deg=ROM, builds=BUILDS), open(a[a.index("--write-spec") + 1], "w"), indent=1); print("spec written"); return
    if not a or a[0].startswith("--") or "--build" not in a: print(__doc__); sys.exit(2)
    r = score(a[0], a[a.index("--build") + 1])
    if "--json" in a: print(json.dumps(r, indent=1)); return
    print("build %s: %s" % (r["build"], r["desc"]))
    print("PCT BUILDABLE %.2f %% (%d/%d; parts exist %.2f %%, assembly gate -%d)   PCT FUNCTIONAL %.2f %%   (ESTIMATE)" % (
        r["pct_buildable"], r["buildable"], r["applicable"], r["pct_parts_exist"], r["assembly_gate"], r["pct_functional"]))
    for it in r["items"]: print("  %-28s w%d  %-4s  %s" % (it["item"], it["weight"], {1.0: "PASS", 0.5: "PART", 0.0: "FAIL"}[it["score"]], it["basis"]))

if __name__ == "__main__":
    main()
