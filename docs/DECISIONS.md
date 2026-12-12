[... earlier output omitted: 2170 lines, 376153 characters dropped from the start ...]
**Jade's calls for Craig's review:** the stage mass split between the shank (output gear and shaft) and the pitch-to-roll body (plates, pinion, adapter, bearings) at the drawn positions; the drawn fork and cradle growth now added to `final()`; solid 6061 for the horn adapter; tie posts below the axis; a 2 mm gap between R's end and the inner plate.

**For the fabricator:** the drawn 6061 plates and tie posts, the output shaft that also carries the fork arm (clamp or key TBD), the 20.67 mm horn adapter, M3 bolts from the inner plate into the cradle crossbar (count TBD), fork, cradle and P-plate reprints (`docs/OPEN_FLAGS.md` C5, `docs/ANKLE_JOINT.md` section 15.6).


## 2026-12-10, about 10:50 AM PT — Walk mode pass 2 summary (Jade, for Craig's review; all numbers are MuJoCo sim ESTIMATES)

Pass 2 (commits 9868718 through the 15/n push; `docs/WALK_MODE_PASS2.md`, `sim/mujoco/walk_mode_pass2_results.json`) reran the whole walk on the adopted, drawn ankle (2.5:1 pitch stage, 30° hard stop, 28° soft limit, D9 stage beside the ankle, pitch servo +7.78 mm, slack ankle sleeve, big toe on the inside) with Craig's 7:21 AM PT foot picks as the defaults (logged in d9ca6b3, not repeated here). Every walk is scored on three sensor-noise seeds and rerun under 8 perturbations.

**Outcome.** No size reaches the Basic slow-walk bar. The default walk is 0.276–0.311 m/s, 52–57 % of the bar (S 0.276 of 0.483, HD-S 0.290 of 0.501, M 0.277 of 0.517, HD-M 0.297 of 0.534, L 0.311 of 0.550, HD 0.287 of 0.550). A longer-step search (step length up to 1.4×) raised the best to 0.277–0.320 m/s, 52–60 % of the bar, with S +0.013, HD-M +0.023 and L +0.006 m/s and no change at HD-S, M and HD; S and L got less robust. Robustness of the defaults is 6/8 to 8/8 (HD-S 8/8 and L 8/8; S, M, HD-M and HD 6/8), so most walks are fragile: they fall under a ±1 % knee spring change, 30 % less floor friction or +3 % body mass. The Basic 90° turn passes at all six sizes (3/3 seeds, under the bar, 34.7 mm or more of stage clearance in the ranked turn; L fastest 0.748 s at 28.9 mm or more).

**Findings.** The ball pad and oblique hinge did not add speed against a flat forefoot and square hinge (0 to +0.026 m/s, within noise except at S, no more robust); their gain was contact quality in pass 1, so Craig's pick stands. Bare against current skin is within ±0.025 m/s. The full silicone body costs 17–24 % of speed at HD-M, L and HD (+3.8 to +4.5 kg). The stock pitch actuator without the stage is slower at every size and the least robust (HD-S 3/8, M 4/8), which supports the 2.5:1 stage. The stage keeps 61–97 mm from the other leg in the walk and 34.7 mm or more in the ranked turns.

**Jade's calls for Craig's review:** the walk-mode defaults stay the pass-2 defaults; the long-step gaits are recorded as results only and are not adopted (S and L are less robust, HD-M's is the one candidate worth another look); the Basic bar is not lowered to fit the sim; the committed turn settings in `sim/mujoco/dcm_walk_params.json` are unchanged and the searched turn settings live in the results JSON only.

**Open (design picks, bracketed in `docs/WALK_MODE_PASS2.md` section 6):** next lever on the speed gap [controller first, a walker that plans steps against the actuator torque limits, then a torque-headroom study on knee, hip pitch and hip roll]; slow-walk bar [keep, report the gap]; L turn clearance [keep the stage, require 20 mm clearance in every turn and step search].

**Not regenerated, on purpose:** `sim/mujoco/mass_com.json` was not regenerated after the pitch servo moved 7.78 mm (CoM +0.06–0.08 mm), because doing so would stale the ankle job's `docs/ANKLE_REDESIGN_STUDY.md` check. A regenerated copy is in the walk job's work files only. For the repo-cleanup job: leave it as is unless the ankle study is rerun with it.

**For the fabricator:** nothing new from the sim. Bench testing of the walk on hardware is still a gap: every number here is a sim estimate.

## 2026-12-10, about 11:50 AM PT — Repository reorganisation into topic folders, and housekeeping (Jade's call for Craig's review)

Craig asked (5:18 AM PT) for every file to sit in a proper folder and subfolder. Done in one scripted commit (cafe0fa) by a one-shot workflow that applied the tested move list with `git mv`, rewrote the references, checked the staged tree against the tree tested on the box and ran the suite before committing; the workflow was then deleted.

**Moves (213):** 69 docs into `docs/overview/`, `docs/build/`, `docs/parts/`, `docs/mechanical/` (joint-stop JSON in `docs/mechanical/joint_stops/`), `docs/electrical/`, `docs/thermal/`, `docs/sim/` (with `BODY_AUDIT.md`, `WALK_MODE_FOOT_SKIN.md`, `WALK_MODE_PASS2.md`); 81 test files into `test/repo/`, `test/firmware/` (with the C++ harnesses and `arduino_stub/`), `test/mechanical/`, `test/electrical/`, `test/thermal/`, `test/sim/`, `test/parts/`; 58 saved MuJoCo results into `sim/mujoco/results/` (the scripts now write there by default; `sim/mujoco/dcm_walk_params.json` stays beside the code as an input); Craig's 5 concept renders into `docs/img/concept/`. `docs/DECISIONS.md`, `docs/OPEN_FLAGS.md`, `docs/BENCH_PROCEDURES.md`, `docs/archive/`, `docs/img/` (render folders), `cad/`, `bom/`, `firmware/`, `hardware/`, `tools/` and `.github/` did not move.

**References:** 2,906 path edits in 283 files (markdown links and backticked paths, literal `docs/...` and `sim/mujoco/...` strings, `os.path.join(..., "docs", ...)` and `os.path.join(HERE, "results", ...)` forms), ROOT depth in 61 moved tests, the C++ harness paths, and 5 hand-written fixes (a recursive doc lookup, a temp-dir path, a sibling import, the gallery caption pattern, the README layout). Generated pages rerun after the rewrite: `docs/parts/BOM.md`, `hardware/schematics/unit1_interconnect.net`, `docs/parts/print_manifest.json` (source hashes only; the SCAD comments changed, the measurements did not).

**This file is append-only, so older entries keep the old paths.** `docs/MOVED_FILES.md` maps every old path to the new one, and `test/repo/test_links.py` accepts an old path here only when that table lists it. New: folder READMEs (`docs/README.md`, `sim/README.md`, `sim/mujoco/results/README.md`, `test/README.md`, `bom/README.md`, `cad/README.md`, `hardware/README.md`), each listing every file of its folder; `test/repo/test_folder_readmes.py` keeps them complete (add a row when you add a file).

**Not moved, on purpose:** `cad/` subfolders and splitting `bom/` into core and studies (about 250 path edits across `sys.path` imports and OpenSCAD calls; a later phase if wanted).

**Housekeeping before the move (commits 1d3c229, 0864cd3, 9a7704b, 993e1ae):** `sim/mujoco/mass_com.json` regenerated after the D9 pitch-servo move (same as the walk job's candidate; CoM x +0.07–0.08 mm), with `docs/MASS_GAPS.md`, `docs/ANKLE_REDESIGN_STUDY.md` (its check had gone stale: one 0.01 mm rounding change at M) and `docs/CONTACTOR_FIT.md` regenerated from it. The print manifest was regenerated with OpenSCAD `--hardwarnings` (the D9 fork and cradle grew: S frame resin 1,296.5 to 1,324.3 cm³). The BOM resin had fallen below the drawn parts at S (1.648 L against 1.655 L), so the resin quantity now uses the measured ankle parts: 226.2 / 264.5 / 309.1 / 419.6 / 330.0 / 387.0 g per robot (S / M / L / HD / HD-S / HD-M). The pro-rata subtotals are now S $10,674.01, M $10,717.55, L $11,011.51, HD $11,140.59, HD-S $10,738.19 and HD-M $11,065.33, which is $5.22–$8.05 more. ESTIMATES.

**For other jobs:** write to the new paths (`docs/MOVED_FILES.md`). Anything that still writes `sim/mujoco/<result>.json` or `docs/<NAME>.md` will recreate a file at the old path.

## 2026-12-10, 2:51 PM PT — Walk mode pass 3 picks (Craig, approved on the voice call; logged by Jade about 3:10 PM PT)

Craig approved the three bracketed picks of `docs/sim/WALK_MODE_PASS2.md` section 6:

1. **Turn clearance at L:** keep the 2.5:1 gear stage where it is (D9 / E36). The 20 mm stage clearance is a **hard requirement** in every walk-mode turn and step search: a run that comes within 20 mm of the other leg counts as a failed run, not as a penalty. Re-verify L's 90° turn on the finished ankle and report the margin per size.
2. **Next speed lever:** a smarter walking controller in sim first, **no hardware change** in this pass: plan against the rated servo torque, robustness first. Then a short torque-headroom study for the knee, hip pitch and hip roll (what peak torque would reach the bar), on paper only, with any procurement in "For the fabricator".
3. **Slow-walk bar:** unchanged (S 0.483, HD-S 0.501, M 0.517, HD-M 0.534, L 0.550, HD 0.550 m/s; `sim/mujoco/dcm_basic.py` `bars()`, 0.95 √(H / 1740) m/s); walk speed is reported as a gap per size.

Results: docs/sim/WALK_MODE_PASS3.md (walk mode pass 3).

## 2026-12-10, 3:00 PM PT — Speed goal: normal walking and sprinting (Craig; logged by Jade about 3:10 PM PT)

Craig: "it has a slow march. It needs to be able to sprint and walk normal speeds." Scope kept: the slow-walk bar stays milestone 1, the controller comes first and this pass changes no hardware. Added to docs/sim/WALK_MODE_PASS3.md: stretch targets per size for a normal walk (human 1.2–1.4 m/s) and a run with a flight phase, both scaled to each size; how far the sim controller gets toward the normal walk; and a paper actuator-requirements study (peak torque, speed and power at hip pitch, hip roll, knee and ankle for the slow bar, the normal walk and the sprint, against the current servos' rated and stall figures, with the mass and heat implications). The target numbers and the scaling rule are **Jade's call for Craig's review**. The study sets requirements only; part choices and prices are for the fabricator.

## 2026-12-10, 3:02 PM PT — Mass cap raised to 40.82 kg (90 lb), all sizes (Craig; logged by Jade about 3:10 PM PT)

Craig: raise the mass cap from 27.2 kg to 90 lb for all sizes ("it's heavier but this thing is supposed to walk on its own anyway"). 90 lb = 40.823 kg, written **40.82 kg**. This replaces the 27.2 kg (60 lb) cap of 2026-12-09 10:22 PM PT, which replaced 15 kg (t320u).

**Margin to the new cap at the complete high end** (`docs/parts/MASS_GAPS.md` totals): S 15.67 → 25.15 kg, HD-S 16.61 → 24.21 kg, M 16.81 → 24.01 kg, HD-M 18.50 → 22.32 kg, L 17.94 → 22.88 kg, HD 19.29 → 21.53 kg (it was 11.53 / 10.59 / 10.39 / 8.70 / 9.26 / 7.91 kg under 27.2 kg). No size gets heavier from this entry; the robot is unchanged.

**Source of truth:** `bom/mass_budget.py` `CAP_KG = 40.82`. The other scripts that carried their own 27.2 (`bom/power_6s.py`, `sim/variants.py`, `bom/ak45_study.py`) and the generated labels now read that constant, and the generated pages are rerun from it. Older entries in this file and older study pages that quote 27.2 kg are records of their time.

**Not re-checked yet (`docs/OPEN_FLAGS.md` B16):** nothing in the structure, feet, ankle stops, knee or servo heat has been checked at a mass above the current estimates. The cap is a ceiling, not a design mass; any mass added toward it (stronger leg actuators, battery, structure) needs those re-checks first.

## 2026-12-10, 3:29 PM PT — Full silicone body is the primary walking configuration (Craig; logged by Jade about 3:45 PM PT)

Craig: the full silicone body (the "full" skin case of walk pass 2: the current skin plus a human-outline silicone fill, with pleated sleeves at the hips and knees and a slack ankle sleeve) is now the **primary configuration** for walking and for the normal-walk and sprint targets, in place of the baseline skin. Walk pass 3 reports the controller results, the normal-walk progress and the sprint and actuator requirements with the full body as the headline configuration and the baseline skin as a second column. The actuator study carries the full-body mass, the sleeve stiffness and damping at the hip, knee and ankle, and the sleeves' effect on joint range and torque, against the 40.82 kg cap. Full-body sim masses (pass-2 walk-mode models, ESTIMATE): S 15.52, HD-S 17.57, M 17.64, HD-M 20.45, L 20.43, HD 21.84 kg, which is +2.22 to +4.50 kg over the baseline-skin models. No approved spec changes with this entry (sizes, AK45-10 knees, 6S, pod, joint stops, ankle). Results: docs/sim/WALK_MODE_PASS3.md.

## 2026-12-10, 3:30 PM PT — Ultimate goal: skin-on moves like a normal person (Craig; logged by Jade about 3:45 PM PT)

Craig: with the skin on (the full silicone body), Unit-1 must move like a normal person, so the human normal-walk and sprint targets are set for the **skin-on** configuration. Skin off (bare chassis) is lighter, so with the same actuators it should go faster than those targets. Walk pass 3 therefore sizes the leg actuator requirements for the full body at the human targets (normal walk and a run with a flight phase, each scaled to the size) and reports the bare-chassis and baseline-skin top speeds that the same actuators would give as second columns. All of those are sim or paper ESTIMATES. The requirements set no part choice; part picks and prices are for the fabricator.

## 2026-12-10, about 4:45 PM PT — Walk pass 3 results recorded (Jade; for Craig's review)

Results of Craig's 2:51 PM PT picks, with the full silicone body as the headline (`docs/sim/WALK_MODE_PASS3.md`; every number a sim or paper ESTIMATE). **Pick 1:** the 2.5:1 ankle stage stays, and 20 mm stage clearance is a hard rule in every pass-3 turn and walk search. The baseline-skin pass-3 turns hold 8/8 robust at all six sizes with 39.5–50.2 mm (L: 0.790 s, 48.6 mm, +28.6 mm). On the full body, with its own turn settings, S, HD-S and M hold 8/8 and 6/6, HD-M 6/8, L 8/8 robust but 3/6 held-out at 36.7 mm (+16.7 mm), and HD has no full-body turn yet. **Pick 2:** the robust-first search holds 8/8 at most sizes, but no walk holds on the rated-torque servo model, so the goal (8/8 with the servos under stall) is not met. Full-body walks: 0.157–0.339 m/s, 30–68 % of the slow bar and 23–54 % of the low end of the normal-walk target. Virtual 2× actuators do not speed up the sim walk, so the gait planner is the limit. **Pick 3:** the slow bars are unchanged. The normal-walk (0.61–0.81 m/s) and run (1.78–2.03 m/s, with a flight phase) targets are Jade's call for Craig's review. The paper study sets requirements only; part choices are for the fabricator. No approved spec changed with this entry. Open items: `docs/OPEN_FLAGS.md` B17.

## 2026-12-10, about 3:45 PM PT — Full articulated skeleton started; 150 lb ceiling (Craig; logged by Jade, JAD-83, about 4:55 PM PT)

Craig: "We should get the full articulated skeleton started... the 9 articles we haven't done yet": spine rotation (torso about ±90° with the feet planted), fully articulated hands and wrists (key pinch and opposition first, tendon-driven, touch and force sensing), swiveling subtalar ankle (the D9 gear stage kept), neck side bend, shoulder girdle (shrug and reach), spine bending, knee twist, hip flexion to about 120° and head turn to about ±80°. The masculine and feminine variants are out of scope.

**Mass ceiling: 68.04 kg (150 lb)** (Craig). The 40.82 kg (90 lb) cap of 3:02 PM PT stands as the design cap; the full articulation must also stay under the 150 lb ceiling. Result (`bom/articulation.py`, ESTIMATES): all nine items add 2.01–2.61 kg per robot; complete high mass S 17.78, HD-S 18.61, M 18.87, HD-M 20.90, L 20.39, HD 21.90 kg, so 18.92–23.04 kg under the cap and 46.14–50.26 kg under the ceiling.

Design pages: `docs/articulation/ARTICULATION_OVERVIEW.md` (summary, totals, chest packaging, controller impact, picks) and the four detail pages beside it; CAD `cad/spine.scad`, `cad/finger_splay.scad`, `cad/leg_articulation.scad`, `cad/upper_articulation.scad`; bench B60–B69 in `docs/articulation/ARTICULATION_BENCH.md`; open items E60–E69 in `docs/OPEN_FLAGS.md`. Each joint follows Craig's 4:05 AM PT concept; no approved spec is changed (sizes, AK45-10 knees, 6S, pod, joint stops, stock STS3250 ankle).

**Jade's calls for Craig's review** (details in the overview, section 5): (1) waist yaw through 2.5:1 at 90 deg/s; (2) spine bend 45° flexion / 20° extension, spring balanced per size against the full-body sleeve; (3) **side bend left out of the baseline, as Craig said at 4:05 AM PT, although the brief listed it; it is sized as an option (MX-64AT 2:1, ±20°, +0.16–0.21 kg)**; (4) key pinch on an STS3215 opposition servo with a 10 mm drum, reacting on the index's 0° splay stop; (5) MEMS-barometer pad sensors with a palm hub on bus B (IDs 82 / 83 proposed), splay servo IDs 74–81 proposed; (6) splay 0–20°, middle ±10°, tendons crossing at the splay axis; (7) subtalar axis in the sagittal plane, servo flat, 1 : 1.3 push rod; (8) knee twist 3.0 N·m/rad, stops ±17°; (9) neck-roll pass rule rated ≥ 2 × static, neck sleeve as a slack band (the STS3032 passes at every size); (10) girdle 3:1 elevation, spring at 0.6 of the hanging moment, 30 / 8 / ±25°.

**Headline finding:** servo bodies alone fill 75 % (L, HD) to 133 % (HD-S) of the chest above the waist with all nine items, so the chest does not hold them as drawn at S, HD-S and M. Ten design picks for Craig are in the overview, section 6.

## 2026-12-10, 5:00 PM PT — "Walks like a normal person" means human gait scaled to Unit-1's leg length (Craig; logged by Jade about 5:05 PM PT)

Craig approved both bracketed picks of walk pass 3. **Speed targets (skin-on, full silicone body):** human gait scaled to each size's leg length by dynamic similarity (same Froude number v² / (g l), Alexander & Jayes 1983; human hip height 922 mm), as derived in `docs/sim/WALK_MODE_PASS3.md` section 5 and `sim/walk_speed_requirements.py` `targets()`:

| Size | Normal walk m/s (human 1.2–1.4) | Run with a flight phase m/s (human 3.5) | Sprint m/s, higher tiers only (human 6.97) |
|---|---|---|---|
| S | 0.61–0.71 | 1.78 | 3.54 |
| HD-S | 0.63–0.74 | 1.84 | 3.67 |
| M | 0.65–0.76 | 1.91 | 3.80 |
| HD-M | 0.67–0.79 | 1.97 | 3.92 |
| L | 0.70–0.81 | 2.03 | 4.04 |
| HD | 0.70–0.81 | 2.03 | 4.04 |

Across sizes: normal walk 0.61–0.81 m/s, run 1.78–2.03 m/s, sprint 3.54–4.04 m/s (higher tiers). **The literal human 1.2–1.4 m/s at Unit-1's size is rejected** (on Unit-1's 0.24–0.31 m legs it is Fr 0.47–0.84, a fast walk at or past the human walk-to-run transition near Fr 0.5; a human normal walk is Fr 0.16–0.22). **The bare-chassis column is kept:** the leg actuators are sized skin-on at these targets and the bare-chassis top speeds with the same actuators are reported beside them (paper ESTIMATE, walk pass 3 section 6.5: walk 0.75–0.86 m/s, run 1.86–2.14 m/s). The slow-walk bars stay as **milestone 1** (S 0.483, HD-S 0.501, M 0.517, HD-M 0.534, L 0.55, HD 0.55 m/s). Pinned by `test/sim/test_walk_speed_requirements.py`; listed in `docs/overview/SPEC_SHEET.md` and `docs/OPEN_FLAGS.md` E43. No approved hardware spec changed with this entry.

## 2026-12-10, 5:04 PM PT — Full articulation picks: all ten bracketed recommendations approved (Craig; logged by Jade, JAD-83)

Craig approved every bracketed pick of `docs/articulation/ARTICULATION_OVERVIEW.md` section 6 ("Okay lets do all the stuff in the brackets"), and Jade's calls of the 4:55 PM PT entry stand:

1. **Chest packaging:** build in Craig's ranking order (hip 120, head 80, neck bend, ankle, knee twist, hands, spine bend, spine rotation, girdle) and stop adding chest servos when the packaging re-check fails; study moving the 40 hand servos into the upper arms before the girdle and spine bend are built.
2. **Spine pitch:** keep the AK45-10; switch to an MX-64AT through 3:1 at S and HD-S only if the packaging re-check fails there.
3. **Waist at S:** a looser waist band (7.5 % residual stiffness instead of 10 %), confirmed on bench B60; 3:1 only if B60 fails.
4. **Spine side bend:** stays out; it remains a sized option only.
5. **Touch sensors in the hands:** yes. The chore roadmap (E31) overrides the "none may be added" line of `docs/mechanical/HANDS.md` section 8, which is updated.
6. **Wrist flexion at HD-M, L and HD:** a 1.5:1 stage on the wrist-flex STS3032.
7. **Hand servos:** a separate STS bus per hand.
8. **New soft limits approved as targets** (hip 120°, head yaw ±80°, subtalar, waist ±45°, spine −20 / +45°, neck roll ±30°, girdle, splay); the firmware changes after the bench.
9. **Knee twist:** lock pin in for walk mode.
10. **Hip 120 at HD-S:** move the battery pack back as well; check the CoM shift and the clearance.

Implementation and results: `docs/articulation/ARTICULATION_OVERVIEW.md` (picks marked resolved) and the pages beside it; open items E70 on in `docs/OPEN_FLAGS.md`; bench B70 on in `docs/articulation/ARTICULATION_BENCH.md`.

## 2026-12-10, 5:23 PM PT — Full articulation picks 11 and 12: coupled hands at S, HD-S and M; 105° hip flexion at HD-S (Craig; logged by Jade, JAD-83)

11. **Hand motors at S, HD-S and M:** move only the four finger-spread (splay) servos per arm into the upper arm, and couple each finger's two distal joints (DIP and PIP driven by one servo through a linkage or tendon) to cut the hand servo count. HD-M, L and HD keep the full servo count where it already fits.
12. **HD-S hip flexion:** accept 105° at HD-S only, as a size-specific limit (walking and running need far less; 120° only matters for deep squats). Revisit if chores return (`docs/OPEN_FLAGS.md` E74). The battery pack-back move stays as designed.

**Finding while implementing pick 11 (Jade's call for Craig's review):** only one STS3032 fits per upper arm at S, HD-S and M. The bar's free length is 43.5–57.0 mm against the 118 mm four splay servos need. So the four splay servos per arm become **one per arm in the upper arm, driving all four fingers' spread through a fan linkage** (coupled splay). The DIP couples to the PIP at 0.9 on the four long fingers; the thumb is unchanged. Hand servos at S, HD-S and M: 26 in all, 24 in the chest (32 today). The question to Craig is in `docs/articulation/ARTICULATION_OVERVIEW.md` section 6.

Results: `docs/articulation/CHEST_AND_ARMS.md`. No approved spec changed with this entry (sizes, AK45-10, 6S, pod, joint-stop numbers, stock STS3250 ankle, forearm lengths and standing height are unchanged; the HD-S limit applies after the bench, like the other new soft limits).

## 2026-12-10, 5:40 PM PT — Full articulation pick 13: one coupled-splay servo per arm at S, HD-S and M approved (Craig; logged by Jade, JAD-83)

13. **Coupled splay at S, HD-S and M:** Craig approved the drawn design for these sizes. One splay STS3032 sits in each upper arm and spreads all four fingers through the fan linkage (`cad/arm_articulation.scad` part `splay_fan`; index and little on the outer holes at full lever, ring on the inner hole at half lever, middle finger as the fixed reference). This replaces four splay servos per arm, which do not fit in the upper arm (43.5–57.0 mm free against 118 mm). With the 5:23 PM PT DIP coupling, these sizes have 26 hand servos, 24 of them in the chest. HD-M, L and HD are unchanged (full count). `docs/OPEN_FLAGS.md` E73 is closed; bench B71 remains. No approved spec changed.

## 2026-12-10, 5:42 PM PT — Design principle: upgradeable as smaller and lighter motors appear (Craig; logged by Jade, JAD-83)

Craig: the design should be upgradeable as smaller and lighter motors appear. This is a design principle, not a new pick. The full articulation keeps the places where a smaller actuator would pay off documented with the envelope it must fit: individual finger splay and uncoupled DIP at S, HD-S and M, the chest fill that holds spine rotation and the shoulder girdle back, and HD-S hip flexion to 120° (a shallower pack). These are in `docs/articulation/CHEST_AND_ARMS.md` section 7, "Upgrade path". No approved spec changed.

## 2026-12-10, about 7:15 PM PT — Walk pass 4 results recorded (Jade; for Craig's review)

Results of the 5:00 PM PT brief (`docs/sim/WALK_MODE_PASS4.md`; every number a sim ESTIMATE; no hardware or motor change). **Gait planner** (`sim/mujoco/gait4.py`): stride ramp, energy-aware LIPM step timing (T = ln(1 + L / b) / ω at a held DCM offset), heel strike, heel-to-toe roll, heel rise and toe-off on the articulated toes and ball pad, pelvic rotation, arm and trunk counter-swing, searched as a stride ladder with robust-first ranking and the 20 mm rule, 14-step walks. **Full silicone body (headline):** S 0.286, HD-S 0.339, M 0.381, HD-M 0.304, L 0.268, HD 0.289 m/s steady speed (49–74 % of the slow bar, 38–58 % of the low end of the normal walk), robust 7–8/8 and held-out 5–6/6 under the rule, faster than pass 3 at five sizes; baseline skin 0.260–0.352 m/s. No walk holds on the rated-torque servo model, so the goal "8/8 with the servos under stall" is still not met. **Turns:** the full-body L turn is now 8/8 and 6/6 (49.8 mm); HD has a full-body turn (8/8 robust, 5/6 held-out). **HD-M:** the pass-3 6.9 mm was in the post-walk standing hold, and the pass-4 HD-M walk keeps 67.7 mm. No approved spec changed with this entry. Open items: `docs/OPEN_FLAGS.md` B18.

## 2026-12-10, 11:17 PM PT — Walk pass 5 approved: a torque-aware controller inside the servo ratings (Craig; logged by Jade about 11:20 PM PT)

Craig approved the bracketed next step of walk pass 4 ("no use passing along unfinished work"): a torque-aware walking controller that tracks the gait plan more tightly while keeping every leg servo inside its rating. Goal, in order: (1) walks that hold 8/8 robust on the **rated-torque servo model** (the servo's own D term inside the torque–speed clip, so delivered torque never exceeds the rating), with the 20 mm stage-clearance rule, robust-first ranking, 14-step walks and the held-out checks kept; (2) then speed toward the slow-walk bar (milestone 1) and the normal-walk target (0.61–0.81 m/s across sizes, `docs/OPEN_FLAGS.md` E43). The full silicone body is the headline configuration and the baseline skin the second column; the full-body L and HD turns are re-verified under the new controller. If the rated torque cannot hold a walk at some size, walk pass 5 reports it and gives the minimum torque per joint and size as paper numbers only (part choices and prices are for the fabricator). No approved spec changes with this entry. Write-up: docs/sim/WALK_MODE_PASS5.md.

## 2026-12-11, about 1:45 AM PT — Walk pass 5 results recorded: walks hold on the rated-torque servo model (Jade; Jade's call for Craig's review where marked)

Write-up `docs/sim/WALK_MODE_PASS5.md`, results `sim/mujoco/results/walk_mode_pass5_results.json`, layer `sim/mujoco/torque5.py` (all sim ESTIMATES). With the torque-aware joint layer (reference rate limit, error clamp with damping priority, speed governor; delivered torque never above the rating) and a re-searched gait4 plan, every size holds **8/8 robust** on the rated-torque servo model with the 20 mm stage-clearance rule, full silicone body and baseline skin (held-out 4–6/6). Full body 0.188–0.384 m/s (34–77 % of the slow bar, 27–61 % of the normal-walk low end); baseline 0.244–0.390 m/s (44–78 %, 35–62 %). Full-body turns on the rated model: L 8/8 robust, 6/6 held-out (72.2 mm, 0.752 s); HD 7/8 robust, 2/6 held-out (61.5 mm, 0.670 s). No torque upgrade is needed to hold a walk at any size; a paper stall ×1.3–×2.0 sweep did not close the HD turn gap. **Jade's call for Craig's review (`docs/OPEN_FLAGS.md` E44):** the rated-torque model is the reference servo model for ranking walks from pass 5 on; the pass-2 model walks of record (pass 4) stay in their write-up for comparison. No approved spec changes.

## 2026-12-11, about 11:00 AM PT — Plan for full articulation at every size (Craig, "We should also plan in how long it will take to make all sizes fully articulated not just the larger sizes"; logged by Jade; Jade's call for Craig's review where marked)

Write-up: `docs/articulation/CHEST_AND_ARMS.md` section 7.1; numbers from `bom/full_articulation_timeline.py` (same volume screen as section 2; all ESTIMATES, nothing built or measured). No approved spec changed.

**Finding.** "Fully articulated" is planned as three stages per size: S1 (40 hand servos, key-pinch swaps, spine bend), S2 (+ spine rotation), S3 (+ shoulder girdle). Today only L and HD have S1. The chest fill with today's parts is S1 89–142 %, S2 140–233 % and S3 177 % (L, HD) to 298 % (HD-S). Bringing S3 to 100 % needs every chest actuator at 0.40 (L, HD), 0.30 (HD-M), 0.31 (S), 0.21 (M) and 0.13 (HD-S) of today's volume at the same torque. The sourced small and announced actuators do not do that: the XM335 finger servo (Feb 2026) is 1.8 × the STS3032's volume, the SCS0009 is 11 % smaller at half the torque, the Dynamixel-Q QC050 (expected Q1 2027, 48 V) is 9 % smaller than the AK45-10, and the RS00 is 1.7 × its volume. Small-servo torque density grew 4.2 / 5.7 / 12.7 % a year (slow / mid / fast, from sourced datapoints); the larger class has been flat since 2016.

**Estimated timeline (Jade's call).** With a bench-proved hand pack and a 15 % structure share (levers 2 and 3, count from 2027) S1 is designable now at S, M and HD-M. With the upper pod contents out of the chest (pick 2 below) S1 fits at every size and S2 at L and HD. S3 is not reached by 2032 on the slow trend; on the mid trend only L and HD (2032, pod out); on the fast trend L and HD 2029, HD-M 2030, S 2031, M 2032, HD-S about 2034 (pod out). ROBOTIS's January 2027 "larger and smaller actuators" (CEO, 4 Nov 2026; no models published) is the one item to re-check when specs appear.

**Picks for Craig** (recommendation in brackets, not yet answered): (1) plan in stages S1, S2, S3 per size and build each when it fits, S3 the long-term target at every size [yes]; (2) study moving the upper pod contents (190–266 cm³) out of the chest, layout study only, no spec change until it shows it fits and keeps the CoM low [yes]; (3) keep S, HD-S and M on the coupled hands until S1 passes B71 and E72 at that size [yes]. Procurement and part questions are under "For the fabricator" in section 8 of that page.

## 2026-12-11, about 12:45 PM PT — Walk pass 6 results recorded: controller variation study (Jade; Jade's call for Craig's review where marked)

Write-up `docs/sim/WALK_MODE_PASS6.md`, results `sim/mujoco/results/walk_mode_pass6_results.json`, variants `sim/mujoco/walk_variation6.py` (all sim ESTIMATES). Baseline: the pass-5 full-skin walks of record (rated-torque servo model, torque-aware layer on), rerun exactly (S 0.337, HD-S 0.384, M 0.317, HD-M 0.240, L 0.228, HD 0.188 m/s, all 8/8). Three families, one knob at a time, 33 variants × 6 sizes, seed 0 + 8 robustness + 6 held-out runs, 20 mm rule. **Stride timing moves the needle most** (mean +0.010 m/s over sizes): S +0.044 m/s (+12.9 %, 0.381 m/s, step period × 0.77, 8/8, held-out 6/6) and HD-M +0.011 m/s (+4.6 %, 0.251 m/s, period × 1.3, 8/8, held-out 5/6). The hip–knee torque split and the arm-swing coupling give no gain beyond noise (≤ +0.003 m/s) and mostly break 8/8. Torque-aware layer active on 61–73 % of control steps. **Jade's call for Craig's review:** the S and HD-M walks of record take the two timing settings above (software settings only); the other sizes keep the pass-5 walks. **Pick for Craig:** next walk-pass focus, [recommended: per-size re-search of the stride timing with the robust test in the loop] vs more split / arm tuning vs the HD turn first. No approved spec changes.

## 2026-12-11, 11:46 AM PT — Full articulation plan: Craig approved all three picks ("Yes to all 3"; logged by Jade)

Craig answered the three picks of the 2026-12-11 plan entry (`docs/articulation/CHEST_AND_ARMS.md` section 7.1) with "Yes to all 3":

1. **Three stages per size, each built when it fits, with stage 3 as the long-term target everywhere.** S1 = 40 hand servos, key-pinch swaps and spine bend; S2 = + spine rotation; S3 = + shoulder girdle.
2. **Run a layout study on moving the upper pod contents (190–266 cm³ on the section 2 screen) out of the chest.** A study only: no spec change unless it shows the contents fit and the CoM stays low. The pod split of the 4:05 AM PT entry stands until then. The study write-up follows in a separate commit (Jade, same day).
3. **S, HD-S and M stay on the coupled hands until S1 passes bench B71 and the 3D layout E72 at that size.**

No approved spec changed with this entry.

## 2026-12-11 — Pod relocation layout study at all six sizes (Jade; results for Craig's three picks)

Craig approved the study at 11:46 AM PT ("Yes to all 3"). Result, in `docs/articulation/POD_RELOCATION_STUDY.md` (volume arithmetic from existing CAD echoes and packing rules; ESTIMATES; no pod CAD exists):

- **Fits with no outline change at HD-M, L and HD.** The SBC and three boards (424 cm³ with the dev-kit SBC) go into the free pelvis-bay volume (86 / 211 cm³), the free lower-band volume (58 / 165 cm³) and the rear pod's unused depth (280 / 49 cm³ of pod growth, 8.6 and 1.5 mm into margins of 16.1 and 21.2 mm). CoM height about 2 mm lower (0.34–0.42 % of H, upper bound), 2.4–2.6 g of harness. Shell-basis fill with the pod out: S2 111 % (HD-M) and 96 % (L, HD) against 148 and 127 % with it in; S3 144 % and 124 %.
- **Does not fit at S, HD-S and M** without deepening the torso by 9.8, 17.2 and 6.5 mm (a spec change); the bay and band are almost full (S, HD-S). Nothing changes there, as Craig's pick 3 holds those sizes on the coupled hands.
- **The head, thighs, upper arms and the back were rejected** (the head box is smaller than the demand and raises the CoM).
- **New finding (E76):** on the torso-shell basis (shoulder-width box, PCM brick, speakers, fan, dev-kit SBC) built today is 102–112 % full, against 85–98 % on the section 2 screen. With the pod out and a bench-proved hand pack and 15 % structure share, S3 at L and HD needs k 0.94 (2027–2028 on the sourced trends), M 0.73, HD-M 0.77, S 0.68, HD-S 0.54. E77: no pod CAD.

Jade's calls for Craig's review: shell basis as the planning basis (screen kept as the conservative bound); PCM brick in the lower band after the waist split; waist stack 20 mm; centroids 0.00 / 0.20 / 0.15; harness 1 g/m per conductor; greedy placement bay, band, pod.

Picks for Craig (in the study, section 7): design the pod-out at HD-M, L and HD [yes]; leave S, HD-S, M as they are [yes]; confirm the PCM brick in the lower band [yes]. Not answered yet.

## 2026-12-11, 12:09 PM PT — Pod relocation study: Craig approved all three picks ("Yes to all brackets"; logged by Jade)

Craig answered the three picks of `docs/articulation/POD_RELOCATION_STUDY.md` section 7 with "Yes to all brackets":

1. **Pod-out is the stage-2 route at HD-M, L and HD, as design only.** The SBC and boards (the upper pod contents) go into the free pelvis-bay and lower-band volume and the rear pod's unused depth, with no outline change. Hardware waits for the pod CAD, the thermal check and the 3D layout.
2. **S, HD-S and M stay unchanged, with no relocation and no deeper torso.** They remain on the coupled hands under the 11:46 AM PT pick 3.
3. **The PCM brick goes in the lower band at every size after the waist split.**

No approved outline or other spec changed with this entry.

## 2026-12-11, 12:22 PM PT — Craig's confirmed specs: master spec created (Craig's decisions; logged by Jade)

Craig confirmed these specs for the Unit-1 docs ("Craig confirmed: update the Unit One repo docs to match these specs", 12:22 PM PT). They are recorded in `docs/MASTER_SPEC.md`, the single source of truth for Craig's current specs; the other docs point there.

1. **Normal walking speed target: 1.2–1.4 m/s (human pace)**, replacing the leg-length-scaled 0.61–0.81 m/s of the 5:00 PM PT entry of 2026-12-10 (E43), which had rejected the literal 1.2–1.4 m/s. Older walk passes measured against the old bar and are kept as history. The milestone-1 slow-walk bars (S 0.483, HD-S 0.501, M 0.517, HD-M 0.534, L and HD 0.55 m/s) are unchanged; they come from the Basic tier's 0.95 √(H / 1740), not from the old normal target. The run and sprint targets of E43 were not part of this confirmation.
2. **Ankles are 3-DOF: plantarflexion, dorsiflexion and inversion-eversion**, no longer a single STS3250 servo. Open question: the shared rules file said "stock STS3250 ankle" while the walk specs use the AK45-10 at every leg joint, so which actuator drives the ankle is unresolved (flag E79); actuator selection is parked for the fabricator. 3-DOF ankles add mass and volume not yet budgeted.
3. **Roadmap targets (Craig's targets, not estimates):** walking by 2030; full articulation by 2035; small sizes fully articulated by 2032; L and HD possibly by 2027. Set beside the paper estimates of `docs/articulation/CHEST_AND_ARMS.md` 7.1 and `docs/articulation/POD_RELOCATION_STUDY.md`.
4. **Chassis: under 90 lb (40.82 kg), absolute ceiling 150 lb (68.04 kg), 6S battery** (unchanged).
5. **Size lineup: S (small), HD-S (HD small), M (medium), HD-M (medium HD), L (large), HD.** Walk results are taken only from the latest committed pass docs (pass 6, 21d7351, until pass 7 lands).
6. **Daily parts sweep as a standing process:** a daily routine around 8 AM PT over six part categories, logged to /workspace/unit1_parts_watch/log.md and reported to Craig in chat.

## 2026-12-11, 12:55 PM PT — Walk pass 7: per-size stride-timing re-search, picks adopted (Jade)

Craig approved pass 7 at 11:48 AM PT ("Yeah run another pass"). Result, in `docs/sim/WALK_MODE_PASS7.md` (all numbers sim ESTIMATES; rated-torque model, full silicone body, torque-aware layer on):

- **Every size improves and holds 8/8 robust and 6/6 held-out** (36/36, up from 32/36): S 0.381 → 0.393, HD-S 0.386 → 0.401, M 0.317 → 0.339, HD-M 0.251 → 0.257, L 0.228 → 0.235, HD 0.188 → 0.193 m/s. Gains are +2 to +7 %; no size reaches its slow-walk bar (best 80 %, HD-S).
- **Timing is not the limit:** the limiter rate stays 60–74 % and tracking at HD, L and HD-M stays 55–76 %.
- **HD turn:** with the pass-7 HD swing timing and double support it holds 8/8 robust (was 7/8) and 4/6 held-out (was 2/6) in 0.606 s. No turn-controller rework.

Jade's calls for Craig's review: the pass-7 picks become the walks of record at all six sizes; the HD turn uses the pass-7 HD swing timing and double support (0.0205 s); the final pick is chosen on the held-out runs, flagged as a selection caveat (B21 f).

Open items are in OPEN_FLAGS B21. No approved spec changed with this entry.

## 2026-12-11, 1:05 PM PT — Parallel RSU ankle spec: DAMIAO J6248P and J10010 pairs against the serial STS3250 ankle (Jade's calls for Craig's review)

Craig's brief (12:46 PM PT) asked for a spec of a parallel ankle: two actuators on the shank near the knee driving the foot through RSU chains (rods together pitch the foot, rods opposed roll it), with the DAMIAO DM-J6248P-2EC as primary and the DM-J10010-2EC as the heavy-duty option for L and HD, a ±25° workspace, and a comparison with the serial STS3250 ankle. Result in `docs/mechanical/PARALLEL_ANKLE_RSU.md` (script `bom/parallel_ankle_rsu.py`; all numbers ESTIMATES except the cited datasheet figures):

- Datasheets checked: J6248P 97 N·m peak, 30 N·m rated, 48:1, 24 V rated (20 V minimum), 660 g (manual V1.4; 628 g on the product page), $265.00; J10010 150 / 40 N·m, 10:1, 48 V rated, 1,485 g, $355.00 today (Craig's $357 is the Foxtech listing).
- On paper the RSU chain works with either pair: all 121 poses of ±25° × ±25°, transmission angle 76–111°, and the 1.4 m/s, stair and balance requirements met. Mass moving with the foot falls from 258–312 g to 90–129 g, and the estimated bandwidth rises from 5.7 Hz (serial pitch) to 21.6–28.9 Hz.
- Neither pair fits Unit-1's shank at any size (E82), and the speed requirement, not torque, sizes the actuator (E84).

Jade's calls for Craig's review: the drawn serial STS3250 ankle stays the design of record at all six sizes; the RSU chain is proposed as the 3-DOF ankle's target architecture with the actuator TBD (for the fabricator, against the stated requirement); the J10010 is not recommended at any size; the RSU geometry (U-joint 10.5 mm above the deck, lugs 22 s mm forward and ±16 s mm to the side, crank sized to the speed corner) is a paper concept. Craig's design choices are listed in section 9 of the doc. No approved spec changed with this entry.

## 2026-12-11, 1:20 PM PT — Floor generalization test and balance fixes (Jade; Craig's requests of 12:38 and 12:43 PM PT)

Craig asked for the current best walk settings of HD-M, L, HD-S and S to be run on unseen floors, then for three balance fixes to be tried. Result in `docs/sim/FLOOR_GENERALIZATION.md` (sim ESTIMATES; pass-7 picks, rated-torque model, full silicone body):

- **No fixes.** Every size is an OVERFITTING RISK. 0/9 runs pass on the 1° uphill at all four sizes, and only S holds 0.5° uphill. No size passes 2° uphill or downhill. Slick floors are graceful only at HD-M.
- **Fixes** (wider stance x1.3; a lean into the slope from an accelerometer-style standing estimate; +4° crouch with the ankle-roll clip at 10°). None removes the cliff, and every size still falls at 0.5° or 1°. The lean alone helps HD-M uphill (0.5°: 0/9 to 9/9) and L downhill (0.5° and 1°: 0/9 to 8/9) but costs runs in other directions. All three combined break level walking.

Jade's calls for Craig's review:
- Slopes and tilt are modelled by rotating gravity, and the controller is kept blind to them.
- 0.5° and 1° levels were added.
- Fix values were picked on HD-M seed-0 probes only and not tuned per size: torso pitch gain 0, a frozen standing estimate, crouch +4° (+6° and +12° fell on the level floor), ankle-roll gain x1.0 with the clip opened to 10°.
- The lean drives the shift through the whole-body IK. The shared walker `sim/mujoco/dcm_walk.py` is not edited.
- The ankle-roll joint already exists in the sim model (4.90 N·m, 7.85 rad/s, the model's assumption; the real 3-DOF ankle is E79).
- The walks of record are unchanged. The proposed next step is a search with the unseen floors inside the loop.

Open items are in OPEN_FLAGS B22. No approved spec changed with this entry.

## 2026-12-11, 1:19 PM PT — Parallel RSU ankle: Craig confirmed all four design calls (Craig; logged by Jade)

Craig confirmed 2026-12-11 1:19 PM PT: yes to all four ankle design calls of `docs/mechanical/PARALLEL_ANKLE_RSU.md` section 9:

1. **The RSU parallel linkage is the target 3-DOF ankle layout.** The serial STS3250 ankle stays the design of record until a fitting motor exists.
2. **Do not lengthen the knee-to-ankle distance.** The approved link lengths stay.
3. **±25° roll is a parallel-ankle-only target.** The serial ankle keeps its −35°/+15° roll stops.
4. **"3-DOF" means plantarflexion, dorsiflexion and inversion-eversion on two axes (pitch and roll), with no ankle twist.**

Status: target layout chosen, no production motor yet, open until 2030-class parts arrive. The motor-fit blockers stay open (E82 shank fit, E83 J6248P voltage window on 6S, E84 no catalogue actuator meets the 1.2–1.4 m/s ankle and fits). Recorded in `docs/MASTER_SPEC.md` section 3 and `docs/OPEN_FLAGS.md` E79. The actuator pick stays for the fabricator.

## 2026-12-11, 3:50 PM PT — Walk pass 8: 3 s stand rule, stabilizer walks of record, flat tuning kept, normal-walk target in the sim (Jade; for Craig's review)

Walk pass 8 (`docs/sim/WALK_MODE_PASS8.md`, results `sim/mujoco/results/walk_mode_pass8_results.json`; all sim ESTIMATES). Craig's 1:12, 1:32, 2:06 and 2:07 PM PT briefs.

1. **Jade's call for Craig's review: the walk and turn pass rule now includes a 3 s stand after the last step** (no fall, end tilt ≤ 10°, ≥ 20 mm clearance). With it, the pass-7 walks of record hold S 19/19, HD-S 12/19, M 10/19, HD-M 2/19, L 0/19 and HD 7/19 tuning runs, and the pass-7 HD turn falls in 23/23 runs. The pass-3 to pass-7 counts used a 1.5 s window that ended before the post-stop collapse.
2. **Jade's call for Craig's review: the pass-8 variant-A picks (continuous stabilizer plus the stop fixes the search kept, tuned flat) become the walks of record for all six sizes.** Stand 17–19/19 at every size; held-out (first run) HD 13/14, L 11/14, HD-M 14/14, S 13/14, HD-S 6/14, M 12/14; speeds within −0.006 to +0.014 m/s of pass 7.
3. **Jade's call for Craig's review: flat tuning (A) is kept over randomized-slope tuning (B, ±2°).** B is worse on the stand, held-out and floor test at HD, L and HD-M, and no randomization range was stable.
4. **Normal-walk target 1.2–1.4 m/s in the sim** (Craig 2026-12-11 12:22 PM PT; flag E78 closed): `sim/walk_speed_requirements.py` `targets()` and `test/sim/test_walk_speed_requirements.py`, commit d323d2f. The milestone-1 slow-walk bars are unchanged. Conservative option, needs Craig's OK: the paper actuator-sizing tables are not re-run at a literal 1.4 m/s.
5. **Needs Craig's OK (conservative option taken): the HD turn is recorded as not passed** (3/23 strict with the stabilizer); no turn of record is changed.
6. The pre-load is implemented as the corrective pre-load against the backward post-stop tip (Jade's reading of "pre-load backward / toward the expected tip").

Open items: OPEN_FLAGS B23. No approved spec changed with this entry.


## 2026-12-11, 4:05 PM PT — Parallel DAMIAO ankle is a HARD requirement; per-size motors and layout (Craig 3:04, 3:37 and 3:55 PM PT)

`docs/mechanical/PARALLEL_ANKLE_RSU.md` sections 13–18, `bom/rsu_shank_frame.py`, `cad/rsu_shank_frame_data.scad` (generated); all geometry is ESTIMATE.

1. **Craig, 3:04 PM PT: the parallel DAMIAO ankle layout is a HARD requirement, not a target.** The shank frame is reserved for the DAMIAO motors now, so the 2030-class swap needs no frame redesign. The serial STS3250 stays the interim placeholder actuator on an adapter. This **supersedes the "target layout" status of pick 1 of 1:19 PM PT**. Picks 2 (no knee-to-ankle lengthening), 3 (±25° roll, parallel only) and 4 (pitch and roll on two axes, no twist) stand. The "76 mm height" is the J6248P's diameter (Ø76 × 62.5 mm), which is the vertical extent with the axis along y.
2. **Craig, 3:37 PM PT: check the serial first at S and HD-S.** The STS3250 fails pitch torque (11.6 vs 13.1 / 14.8 N·m) and pitch speed (3.14 vs 15.7 / 14.8 rad/s) at S and HD-S; roll passes. More reduction cannot fix both together, so the parallel ankle is needed there.
3. **Craig, 3:55 PM PT: M, HD-M, L and HD use the front-stacked DM-J6248P-2EC pair.** Both bays sit ahead of the shin, one above the other. **Resolved:** this fits the yoke, foot, ground and thigh checks through the full 0–135° knee range and meets the requirement (121/121 poses, 48–55 % of peak). Open items (picks A and C in section 18):
   - the bays stand 73.0–113.3 mm beyond the toes
   - kneeling on the shin bears on the bays
   - the width is +1.9 mm (M) and +0.6 mm (L) over the knee block
4. **Craig, 3:55 PM PT: S and HD-S use the smaller DAMIAO in the RSU layout. CONDITIONAL, not resolved.** The model is the DM-J8006-2EC V1.1, the smallest catalogue model that clears pitch torque, roll and pitch speed with margin at both sizes (70–71 % of peak). Its datasheet [m3]: 8 / 20 N·m rated / peak, 194.2 rpm no-load at 24 V, Ø96 × 40 mm, 559 g. **Pending a package that clears the S and HD-S shank:**
   - Its bay is 102 mm tall, 64.0 / 58.9 mm over the band (8.0 / 2.9 mm with the axis vertical and an unanalysed bell-crank).
   - Its front stack would need a 92–93 mm lug lever on a foot that allows 49.6 / 53.7 mm.
   - It is not a smaller envelope than the J6248P (Ø96 vs Ø76 mm).

   Until Craig answers pick B, the CAD data reserves the J6248P front stack at S and HD-S, which does fit (135 mm beyond the toes). Craig's rationale that the smaller motor "costs less than the custom Beetle Motor route" is recorded as his; no J8006 price was sourced.
5. **The STS3250 stays the interim stand-in on all six frames** (Craig, 3:55 PM PT). Interface (section 17):
   - the serial ankle keeps its drawn bolt pattern on a spacer adapter to the frame's ankle interface plane
   - the bays stay empty and reserved
   - capped 6S and CAN pairs are pre-routed to each bay (the J6248P uses an XT30(2+2) cable [m1])
   - the DAMIAO bay bolt circle is TBD for the fabricator
6. **Jade's calls for Craig's review:**
   - the bay is OD + 3 mm cradle wall all round
   - both lugs sit ahead of U, level with it
   - ground clearance is 5 mm with the skin on, over stance pitch −15° to +25°
   - the U keep-out is 15 s mm
   - "with margin" means ≤ 90 % of peak

Flags: OPEN_FLAGS E82 (per-size conflict table), E83 (J8006 24 V supply on 6S), E84. No other approved spec changed with this entry: the sizes, the mass cap, the AK45-10 knees, the knee range, 6S and the 3-DOF spec are unchanged.

## 2026-12-11, 4:06 PM PT — Foundational fall-recovery / get-up skills added to the walk pass 8 spec (Craig; spec logged by Jade)

Craig's brief of 4:06 PM PT adds a foundational fall-recovery / get-up skill set to the pass-8 spec, written in `docs/sim/FALL_RECOVERY.md` and linked from `docs/sim/WALK_MODE_PASS8.md` section 8. Spec and docs only: nothing was trained or tuned.

1. **Three reusable primitives:** fall cushioning (detection from the stabilizer's IMU-fused attitude and measured DCM; forward, backward and side contact postures; arm and leg compliance at impact), roll-over from supine to prone, and self-rise (knees → squat → stand). Chain: cushion → (roll-over if supine) → knees → squat → stand → hand-off to the 3 s stand check and the stabilizer.
2. **Ordering (Craig 4:06 PM PT):** these primitives are **prerequisites for any future sparring or dynamic-movement work** and are trained as foundational skills **before** any dynamic movement.
3. **Data hygiene:** practice falls, poses and seeds for training; held-out fall poses and seeds kept clean for one-shot validation, as in `sim/mujoco/eval_sets8.py`.
4. **Torque shortfall (hand-calculation ESTIMATE):** quasi-static squat-to-stand knee torque is over the AK45-10 peak (7.0 N·m) at every size except S at 90° knee flexion, and at all sizes at 120°; HD-M, L and HD need 1.4–1.9 × peak. Open in OPEN_FLAGS B24, with picks for Craig in the doc section 8.

Open items: OPEN_FLAGS B24. No approved spec changed with this entry.


## 2026-12-11, 4:35 PM PT — Hand design study: open questions and picks for Craig (Jade; for Craig's review)

Craig's brief of 3:57 PM PT: design the hands (grip strength, finger count, DOF per finger, actuator approach for fine motor control) for folding laundry, gripping a leash, holding a knife for cooking and, by 2040, hair-combing. Mass matters by the ankle logic. Compare tendon-driven and direct-drive fingers, with a target of human-comparable grip and sub-100 g fingers. Study: `docs/mechanical/HAND_DESIGN.md`, numbers from `bom/hands.py`. All paper ESTIMATES; nothing built or ordered.

Findings:
- **Configuration:** unchanged from the approved picks. Five digits, four motions per long finger and four in the thumb; 20 actuators per hand at HD-M, L and HD, and 13 at S, HD-S and M (coupled DIP, splay fan).
- **Approach (recommended):** tendon drive with the actuators in the chest pack. Swinging mass is 18–38 g per finger.
- **Grip, recommended:** 41–57 N per hand at the rated torque; 78 N as a short squeeze, capped by the stock 13 RW MCP pin. Today's hand makes 5.5–9.7 N.
- **Targets:** the robot-mass-scaled human grip is 100–123 N (men). The literal 538 N is 2.8–3.5 × the robot's weight and would need 1714 N on a pin that yields at about 500 N.
- **Direct drive:** adds 85–100 g per hand at the wrist (arm inertia +19–34 %, wrist payload 0 g at L and HD). Its MCP motor fits only at HD-M, L and HD.
- **What binds the tasks:** the wrist payload, the elbow push and the robot's floor grip (leash), not the fingers.

**Open questions, numbered picks (my recommendation in [brackets]):**

1. Grip-force target: (a) literal human 538 / 322 N; (b) robot-mass-scaled human 100–123 N continuous; (c) task-derived continuous (knife 42.8 N, leash hook to the 38–47 N release, pinch 2.5 N), with the mass-scaled grip as a short-squeeze goal. **[c]**
2. Finger actuator approach: (a) tendon, actuators in the chest pack, as today; (b) direct drive in the hand; (c) direct drive at the MCP at HD-M, L and HD only. **[a]**
3. MCP power flexor: (a) a stronger actuator class on each long finger's MCP (STS3215 class, +280 g and +249 cm³ in the chest pack per robot), torque-capped at 0.536 N·m; (b) STS3032 with the new geometry only; (c) today's hand. **[a]**
4. Finger force vs speed: (a) 3 mm spools with 4.0 s / 3.5 s mm MCP / PIP pulleys (about 2.4 × the force, about 0.4 × the speed); (b) keep the 5 mm spools. **[a]**
5. Leash: (a) hook grip with a torque-capped release at half the robot's slide load (38–47 N); (b) a pelvis-mounted leash point with a quick release; (c) hold with no release. **[a]**
6. Wrist payload: (a) extend the approved 1.5:1 wrist-flex stage to S, HD-S and M; (b) keep pick 6 as approved and cap hand loads at the payload (57–135 g). **[b]**, conservative.
7. Comb caps for 2040: (a) 5 N normal, 20 N/cm², 1.0 N along-hair pull, 4 N comb grip, 50 mm/s near the head, face excluded (all far under ISO/TS 15066 Table A.2); (b) other numbers. **[a]**
8. Knife scope for 2030: (a) soft foods with a light knife within the wrist payload; (b) a chef's-knife class (needs elbow and wrist upgrades first). **[a]**

**Jade's calls for Craig's review:**
- a new file, because `docs/mechanical/HANDS.md` is the firmware doc;
- "sub-100 g fingers" read as the mass that swings with the arm (the total with the chest actuators is given too);
- the model constants (μ 0.5, safety factor 2, the contact and hook levers, the release at 0.5 × the slide load, the pin at half its yield);
- the 3 mm spool and the 4.0 s / 3.5 s mm pulleys.

For the fabricator (HN1–HN7 in `docs/OPEN_FLAGS.md`): the power-flexor part pick, chest-pack brackets, the line rating and pulley prints, pad friction, leash release, current feedback and the 2040 comb force sensor.

No approved spec, servo, pick or joint stop changed with this entry.

## 2026-12-11, 4:21 PM PT — Parallel ankle picks A, B and C: Craig chose option 1 on each (Craig's approved picks)

**Craig, Dec 11, 2026, 4:21 PM PT, voice call:** he chose **option 1 on all three picks A, B and C** of `docs/mechanical/PARALLEL_ANKLE_RSU.md` section 18.

- **A approved: option 1, a kneel pad over the front-stacked motor bays at M, HD-M, L and HD,** so kneeling on the shin stays a supported posture.
  - Rejected:
    - A2: stop using kneel-on-shin as a supported posture, and use sit-on-a-seat only.
    - A3: move the upper bay lower and forward, at the cost of more toe overhang.
- **B approved: option 1, the DM-J6248P-2EC front stack at S and HD-S as well.** This replaces the conditional smaller-DAMIAO (DM-J8006-2EC V1.1) status of the 4:05 PM PT entry. All six frames now reserve the J6248P front stack.
  - Rejected:
    - B2: keep the J8006 and lengthen the S and HD-S knee-to-ankle distance, which breaks the no-lengthening pick.
    - B3: keep the J8006 with its axis vertical and a bell-crank, still 8.0 / 2.9 mm short.
- **C approved: option 1, 4 mm cranks instead of 6 mm,** to fix the width at M (+1.9 mm) and L (+0.6 mm).
  - Rejected: C2, accept the 1.9 / 0.6 mm over the knee block.
- **Follow-up, not done in this entry:** applying the 4 mm cranks and the S/HD-S status change in the generated data (`cad/rsu_shank_frame_data.scad`, `bom/rsu_shank_frame.py`, and the tables and flags that quote them). This entry only records the decisions: no geometry, CAD data or script changed.

`docs/mechanical/PARALLEL_ANKLE_RSU.md` section 18 marks A, B and C resolved. No other approved spec changed with this entry.


## 2026-12-11, 4:35 PM PT — Actuator sizing re-run at a literal 1.2 and 1.4 m/s; HD turn stays not passed (Craig's two approved picks; analysis by Jade)

Craig approved two picks at 4:06 PM PT. Paper study only: every number is an ESTIMATE; no part, locked decision, controller or sim parameter changed, and the walking sim was not re-run. Report: `docs/optimization/ACTUATOR_SIZING_1P4_2026-12-11.md`; script `sim/actuator_sizing_literal.py` (`--check` is pinned in `test/sim/test_walk_speed_requirements.py`).

1. **Pick 1: re-run the actuator sizing at a literal 1.4 m/s (and 1.2 m/s).** The old tables sized the E43 speed (human 1.40 m/s scaled by the leg length, 0.71–0.81 m/s, Froude 0.22). The literal 1.4 m/s is Froude 0.65–0.84 and a human-equivalent 2.42–2.76 m/s, between the human fast walk and run; the gait is a linear bridge between those two entries (ESTIMATE; bracketed in report section 6b). Commits [a3bc9d0](https://github.com/Triforceninja420/Unit-1/commit/a3bc9d07a5114c50460d45ddba457bba824da317) (script, report, README rows) and [11cd3be](https://github.com/Triforceninja420/Unit-1/commit/11cd3be3418bb302d2c681e33053fb309e3a0e00) (sim README row, table 8, pinned tests); this entry, OPEN_FLAGS E86–E88 and the MASTER_SPEC and WALK_MODE_PASS8 notes are the third commit.
   - **Required, 1.4 m/s over the old walk (all sizes):** peak torque x1.40–1.61 (hip pitch), x1.40–1.61 (hip roll), x2.15–2.75 (knee), x1.19–1.34 (ankle pitch); power x1.70–1.97, x1.84–2.30, x2.83–3.80, x2.66–3.51.
   - **Shortfall at 1.4 m/s (the largest of peak-torque, speed and power factors):** AK45-10 knee x2.70 (S), 2.80, 2.78, 2.99, 2.87, 3.07 (HD); at 1.2 m/s x1.91–2.11. MX-64AT hip pitch x3.83–5.05; XM540-W270-T hip roll x1.09–1.28; the AK45-10 at the hip x1.36–1.95 (pitch) and x1.24–1.88 (roll). Serial STS3250 + 2.5:1 ankle pitch x12.5–14.4 (power), STS3250 roll x1.13–1.26 at HD-M, L and HD. Two-DM-J6248P RSU ankle pitch x0.99–1.00 (crank sized to the 1.4 m/s speed corner, no spare speed; x0.91–0.92 at 1.2 m/s), roll x0.10–0.14.
   - **Mass budget:** closing the requirement with the actuator classes of record converges at 29.02 kg (S) to 37.14 kg (HD) against 17.88–23.79 kg today, under the 40.82 kg cap by 11.80 to 3.68 kg; HD is 0.40 kg over the 90 % sizing guide. Design-of-record masses and the BOM are unchanged.
   - **Specs updated:** `docs/MASTER_SPEC.md` section 2 note, `docs/sim/WALK_MODE_PASS8.md` sections 6 and 7, OPEN_FLAGS B23(g) closed, new E86 (knee), E87 (hips), E88 (no human gait data between 1.75 and 3.50 m/s).
2. **Companion pick: the HD turn stays recorded as not passed until a turn fix lands.** Already recorded in [ec78a4e](https://github.com/Triforceninja420/Unit-1/commit/ec78a4e) (3 of 23 runs pass the strict 3 s rule; OPEN_FLAGS B23(a)); nothing re-done here.
3. **Picks for Craig from the report (conservative option taken for each, none applied):**
   1. The AK45-10 knee misses the target at every size. (a) Keep it and the target; record the gap as the 2030 actuator requirement **[recommended]**; (b) lower the small-size target; (c) have the daily parts scan screen against the knee row.
   2. The hips of record fall short. Move the hip class to the AK45-10 class in the spec, with the part pick for the fabricator? **[recommended: yes]**
   3. Gait basis: use the linear bridge for sizing and the fast-walk-moment bound as the pass/fail floor for part screening **[recommended: yes]**.
   4. HD mass 37.14 kg converged at 1.4 m/s: accept (under the cap by 3.68 kg) **[recommended]**, or hold HD to the 90 % guide.
4. **Jade's calls for Craig's review:** RMS torque is estimated as peak x sqrt(stance duty / 2) (peak / sqrt(2) at the hip pitch) and is reported beside, not inside, the shortfall factor; the MX-64AT and XM540 continuous torque stays the repo's 20 %-of-stall ESTIMATE.

For the fabricator: the per-joint required peak torque, no-load speed and power are report tables 2–4 and 8 (needed per-motor torque x speed for the ankle, 270–305 N·m·rad/s); no supplier, price or lead time is stated.

Flags: OPEN_FLAGS E86, E87, E88; B23(g) closed. No approved spec changed with this entry.

## 2026-12-11, 4:31 PM PT — FLOOR_EVAL10: fresh frozen one-shot floor set, committed before the in-gait stabilizer search

**Craig, Dec 11, 2026, 4:26 PM PT:** approved the in-gait stabilizer work, starting with a fresh frozen floor set (his standing rule: never tune on held-out runs; FLOOR_EVAL was spent by the pass-8 one-shot validation val8b).

- **Set:** FLOOR_EVAL10, 32 episodes per size, drawn by `sim/mujoco/eval_sets10.py` from seed 20261215 and saved to `sim/mujoco/results/floor_eval10.json` (6,321 bytes, **sha256 2167a28fa986d0f0badc72422f4073286882eda2024052e119e1ff44c63c509a**), commit 20554f8 (4:31 PM PT), pinned by `test/sim/test_eval_sets10.py`.
- **Contents:** level-floor friction mu 0.32–0.58 (4), uphill 0.3–1.4° (4), downhill (4), left-side-up tilt (3), right-side-up tilt (3, a direction no earlier set used), diagonal pitch + tilt (6), and diagonal + low friction (8). Every angle is ≥ 0.05° and every mu ≥ 0.01 away from the FLOOR_TUNE / FLOOR_EVAL levels; walk seeds 300–399 are disjoint from every earlier set (0–10, 100–199, 200–299).
- **Use:** committed before any tuning and **never run by any controller**. It is reserved for one one-shot validation, when Craig asks. FLOOR_EVAL9 (4:11 PM PT, standing-stability pass) stays reserved for that pass.
- **Jade's call for Craig's review:** the name FLOOR_EVAL10 (FLOOR_EVAL9 was already taken), 32 episodes, the 0.3–1.4° range (below the 2° levels where every size already fails), and pairing each floor with its own walk perturbation. Pass-8 variant B trained on ±2° random slopes, so these angles are in-distribution for B (unseen episodes); the variant-A walks of record never trained on slopes.

No approved spec, servo, pick or joint stop changed with this entry.


## 2026-12-11, 4:41 PM PT — Craig approved all four picks of the literal-1.4 m/s actuator sizing report (recorded by Jade)

Craig approved all four bracketed picks of `docs/optimization/ACTUATOR_SIZING_1P4_2026-12-11.md` section 4 at 4:41 PM PT. Applied in commit [b52b2c8](https://github.com/Triforceninja420/Unit-1/commit/b52b2c8d0b2730e97a9744f45156cf4948a978ec) (MASTER_SPEC section 9, OPEN_FLAGS E86–E88, LEGS.md section 7, MASS_GAPS.md note); this entry and the report's approval note are the second commit. Paper ESTIMATES; no drawn part, BOM row, controller or sim parameter changed.

1. **Knee, pick 1a:** keep the AK45-10 knee and the 1.2–1.4 m/s target, and record the gap as the **2030 knee motor requirement**. Required at 1.4 m/s, peak N·m / rad/s / W: S 11.8 / 23.2 / 69, HD-S 12.9 / 22.0 / 71, M 13.4 / 21.0 / 71, HD-M 15.1 / 20.1 / 76, L 15.1 / 19.3 / 73, HD 16.2 / 19.3 / 78. Shortfall x2.70, 2.80, 2.78, 2.99, 2.87, 3.07 (x1.91–2.11 at 1.2 m/s). Written in MASTER_SPEC section 9 and OPEN_FLAGS E86.
2. **Hips, pick 2:** the hip class of record moves to the **AK45-10 class as a minimum class**, still x1.36–1.95 short at the hip pitch and x1.24–1.88 at the hip roll. Written in MASTER_SPEC section 9 and LEGS.md section 7; OPEN_FLAGS E87 updated. The drawn and BOM hip parts stay MX-64AT and XM540-W270-T, so no generated BOM or mass number changes. If the four hip actuators were physically swapped for AK45-10 the robot would gain 0.448 kg (ESTIMATE), the hip block (`cad/hip_block.scad`) is drawn for the Dynamixel pockets, and the AK45-10 is a 6S CAN drive while the hips are on the 12 V Dynamixel branch. No mass budget is broken by the class statement alone (HD complete design 19.29 kg high end, 21.53 kg under the 40.82 kg cap).
3. **Gait basis, pick 3:** size with the **linear bridge** between the human fast-walk (1.75 m/s) and run (3.50 m/s) data, and use the **fast-walk-moment bound** as the pass/fail floor for part screening. Documented as the sizing rule in MASTER_SPEC section 9 item 3, including for the daily parts sweep; OPEN_FLAGS E88 closed as a rule.
4. **HD mass, pick 4a:** the fully sized HD mass of **37.14 kg** at 1.4 m/s is accepted, 3.68 kg under the 40.82 kg cap (0.40 kg over the 90 % sizing guide, not a hard limit). Written in MASS_GAPS.md and MASTER_SPEC section 9. The design-of-record mass is unchanged (HD complete design 16.46–19.29 kg).

Flags: OPEN_FLAGS E86 (2030 knee motor requirement), E87 (hip class floor), E88 (sizing rule). No approved spec changed beyond these four calls.

## 2026-12-11, 4:23 PM PT — Stair test set up for all six sizes: geometry, harness, frozen split, practice-only baseline (Craig's brief; Jade)

Craig's brief of 4:23 PM PT (third priority): set up stair testing for S, HD-S, M, HD-M, L and HD in the MuJoCo sim. Doc: `docs/sim/STAIR_TEST.md`; script: `sim/mujoco/stair_test.py`; results: `sim/mujoco/results/stair_baseline_practice.json`. Every number is a sim ESTIMATE. No controller was changed or tuned; no uphill-slope or walking-speed work was started; `sim/mujoco/build_model.py` was not touched.

1. **Existing stair specs:** none had geometry. SIM_STEP5 ("stairs NOT RUN: no stair geometry"), OPEN_FLAGS A13 and tier_revalidation (stairs not counted), BODY_AUDIT and GAIT_GAP_PROPOSAL (analytic stair knee torque only), MASTER_SPEC (a named stair-climbing target) and the parallel RSU ankle entry (stairs met on paper).
2. **Geometry per size (Jade's call for Craig's review):** the 2021 IRC residential limits (R311.7.5.1 riser at most 7 3/4 in = 196.85 mm; R311.7.5.2 tread at least 10 in = 254 mm) scaled by H / 1740 mm: riser 50.8 / 54.6 / 58.4 / 62.2 / 66.1 / 66.1 mm and tread 88.2 / 93.4 / 98.4 / 103.6 / 108.8 / 108.8 mm at S / HD-S / M / HD-M / L / HD (tread = sole + 20 mm, because the scaled IRC tread is shorter than the sole at every size). Four risers up and four down, square nosing, 1.0 m wide. Riser over leg is 0.231 at every size (a person on a full-size stair: 0.213). Full-size stairs are not simulated: a 196.85 mm riser is 69 to 89 % of the leg (pick 1).
3. **Harness (Jade's call):** the flight is injected into the walk-mode model XML as world boxes (up, down, and a flat control with no flight); the pass-8 pick of record (`picks.walk.<size>.A`) runs unchanged through the pass-8 servo law, with the pass-8 planner's footsteps (ramp, one step per riser, closing step) and no terrain height. Alternating (step-over-step) gait, because the literal step-to gait falls on the plain floor (M, L, HD).
4. **Strict pass rule (pass-8 style):** no fall; every tread loaded by a foot with the whole sole on it, both feet together on the top / bottom landing; 3.0 s stand; end tilt at most 10 deg; stage clearance at least 20 mm.
5. **Frozen split:** 12 PRACTICE variants (rise 0.5 to 1.25 x, tread margin 10 to 40 mm, mu 0.5 to 1.0) and 12 HELDOUT variants (seeded draw, rise 0.4 to 1.5 x, margin 8 to 45 mm, mu 0.4 to 1.0), run up and down. HELDOUT is frozen by sha256 `98832c32a4bc08a51bca4b96048a6b49e95ca248ec9491d83e68375f5f95a263` (covers the variants, directions, geometry constants and the pass-rule source); it was NOT run and is not to be tuned on; the script refuses it without STAIR_HELDOUT_ONE_SHOT=1 and tests pin the constants.
6. **Baseline (practice only):** 0 of 144 flights strict at every size and direction (0 of 72 up, 0 of 72 down; no-fall 0 of 144; no foot beyond tread 2); the plain-floor control passes 6 of 6. Up: the swing lift (27.8 to 52.0 mm) is below the riser (50.8 to 66.1 mm); 71 of 72 flights strike a riser. Down: the feet lose support (end tilt under 10 deg in 71 of 72). Half-rise variants (25 to 33 mm) also fail 12 of 12.
7. **Picks for Craig (numbered, recommendation in brackets):**
   - **Pick 1, which stairs Unit-1 must climb:** 1) scaled stairs (riser 50.8 to 66.1 mm) for all six sizes; 2) full-size residential stairs (196.85 mm riser, 69 to 89 % of the leg; needs a leg redesign); 3) scaled now, full-size only if a bigger frame is ever added. [1]
   - **Pick 2, start a stair-capable controller next** (terrain-height foot targets, riser-clearing swing, tread-centred strides, stance on the tread; practice set only, then one held-out check): 1) yes, after the parallel-ankle model lands; 2) not yet, wait for slopes and walking speed. [1]
8. **For the fabricator:** a physical stair at the scaled riser and tread of item 2 for the first bench test. Nothing for Craig.

Flags: OPEN_FLAGS B25 (new), A13 (pointer added). No approved spec changed with this entry: the sizes, the mass cap, the AK45-10 knees, 6S, the pod, the joint stops and the 3-DOF ankle spec are unchanged.

Commits: [04c2711](https://github.com/Triforceninja420/Unit-1/commit/04c2711) (script, test, doc, results, docs README row) and [a24b6e6](https://github.com/Triforceninja420/Unit-1/commit/a24b6e6) (folder README rows, OPEN_FLAGS B25 and A13).
## 2026-12-11, 4:30 PM PT: hand design picks, Craig approved all eight (recorded by Jade)

Craig approved all eight bracketed picks of `docs/mechanical/HAND_DESIGN.md` section 11 at 4:30 PM PT: **1c, 2a, 3a, 4a, 5a, 6b, 7a, 8a**. The recommended hand design is now the hand baseline. Paper ESTIMATES; nothing built, measured or ordered.

1. **Grip-force target, 1c:** task-derived continuous targets (knife 42.8 N, leash hook to the 38–47 N release, pinch 2.5 N), with the robot-mass-scaled human grip (100–123 N, men) as a short-squeeze goal.
2. **Finger actuator approach, 2a:** tendon drive with the actuators in the chest pack, as today.
3. **MCP power flexor, 3a:** a stronger actuator class on each long finger's MCP (STS3215 class meets it; **the exact part stays for the fabricator**), torque-capped at 0.536 N·m. +280 g and +249 cm³ of servo body in the chest pack per robot.
4. **Spool and pulley, 4a:** 3 mm spools with the 4.0 s / 3.5 s mm MCP / PIP pulleys.
5. **Leash, 5a:** hook grip with a torque-capped release at half the robot's slide load (38–47 N).
6. **Wrist payload, 6b:** keep wrist pick 6 as approved (1.5:1 stage at HD-M, L and HD only) and cap hand loads at the payload.
7. **Comb caps for 2040, 7a:** the caps in HAND_DESIGN section 10 (5 N, 20 N/cm², 1.0 N pull, 4 N comb grip, 50 mm/s, face excluded).
8. **Knife scope for 2030, 8a:** soft foods (cucumber class) with a light knife within the wrist payload.

**Applied:**
- `docs/mechanical/HAND_DESIGN.md`: section 11 marks the eight picks decided; the recommendation is written as the baseline; a chest-pack budget paragraph is added.
- `bom/articulation.py`: `hands()` carries the 3 mm spool, the 4.0 s / 3.5 s mm pulleys and the larger-pulley mass (+5 g per hand, so the hand is 142–293 g and the wrist payload 57–135 g). The hand mass adds the power-flexor swap (+280 g) and the pulleys (+10 g) per robot. A chest-pack table for the baseline is generated into `docs/articulation/CHEST_AND_ARMS.md` and `docs/articulation/ARTICULATION_OVERVIEW.md`; `docs/articulation/HANDS_WRISTS.md` wrist table and `docs/articulation/articulation.json` regenerated; `docs/articulation/POD_RELOCATION_STUDY.md` regenerated (CoM drop shifts by 0.1 mm or less).
- `docs/parts/BOM.md` / `BOM.csv` (via `bom/build_bom.py`): two TBD rows, the MCP power flexors (part for the fabricator) and the baseline spools and pulleys. The 50 STS3032 row is left as the priced interim; totals unchanged.
- `docs/mechanical/HANDS.md`: a note that the firmware constants assume the V1 hardware (STS3032, 5 mm spool) and need recalibration (B19) for the baseline. Firmware unchanged.
- `docs/OPEN_FLAGS.md`: HN1, HN4, HN6, HN7 updated; HN8 added.

**Budgets.** Chest volume: **broken at every size.** As-built fill on the pick 1 re-check goes from 85 / 89 / 98 / 94 / 89 / 89 % to 124 / 141 / 140 / 128 / 118 / 118 % (S / HD-S / M / HD-M / L / HD), 305–472 cm³ over the space, with the +497 cm³ packed volume (2 × the 249 cm³ body). It is over 100 % even on body volume alone (103–119 %). Mass: not broken; complete high mass as built 16.59–20.84 kg, 19.98–24.23 kg under the 40.82 kg cap. The pick 1 build ranking is left as approved. HN8.

No approved spec changed beyond these eight picks.

## 2026-12-11, 4:28 PM PT — Get-up spec: Craig approved all five picks (Craig; logged by Jade)

Craig approved all five picks of `docs/sim/FALL_RECOVERY.md` section 8 at 4:28 PM PT, Dec 11 2026. Spec and docs only; nothing trained or tuned.

1. **Rise strategy: (a), the momentum rise from a half-kneeling lunge with arm support on the thighs.** Craig framed it as "M size and up". The doc's torque table shows HD-S at 7.2 N·m at 90° knee flexion, also over the AK45-10 peak of 7.0 N·m, so it is applied at every size except S; squat-to-stand stays an allowed path at S. **Extending it to HD-S is a Jade's call for Craig's review.**
2. **Impact limits:** ≤ 4 × body weight per contact and ≤ 8 × total, adopted as provisional sim limits.
3. **Ankle assumed: the parallel DAMIAO RSU ankle with the front-stacked DM-J6248P at all six sizes.** This changes the earlier recommendation (serial STS3250 + 2.5:1 stage). It follows Craig's 4:21 PM PT approvals: J6248P at S and HD-S too, a kneel pad over the front motor bays at M through HD, and 4 mm cranks. The STS3250 stays the interim placeholder actuator only. The kneeling phase of the rise loads the kneel pad over the motor bays. RSU torque per `docs/mechanical/PARALLEL_ANKLE_RSU.md`: about 40–57 N·m pitch and 27–39 N·m roll per size (brief); the doc's section 5 table gives worst-pose 39.4–55.2 N·m pitch and 34.3–44.1 N·m roll.
4. **Ordering confirmed:** no dynamic-movement or sparring training starts before the full recovery chain passes its one-shot validation.
5. **Padding:** checking the silicone thickness on the forearms, buttocks and hip sides for impact is a required step before sim contact tuning; the physical check is for the fabricator.

Open items: OPEN_FLAGS B24. No approved spec changed with this entry.

## 2026-12-11, 5:03 PM PT — Craig's calls on the voice call: HD-S rise, 1° uphill fix, 1.2–1.4 m/s walking work (Craig; logged by Jade)

1. **Craig approved extending the momentum rise to HD-S (Jade's call confirmed), approved 5:03 PM PT, size name confirmed 5:05 PM PT; resolved.** The momentum rise from a half-kneeling lunge with arm support on the thighs (get-up pick 1, approved 4:28 PM PT) covers **HD-S, M, HD-M, L and HD; only S is excluded**, and squat-to-stand stays an allowed path at S. Craig approved the bracketed "[Keep HD-S in]"; the size name was confirmed at 5:05 PM PT. Applied in `docs/sim/FALL_RECOVERY.md`, `docs/sim/WALK_MODE_PASS8.md` section 8 and OPEN_FLAGS B24 (f).
2. **GO on the 1° uphill fix**, which had been parked earlier today. Work is starting. The failure itself (OPEN_FLAGS B23 (b): uphill 1° fails at every size) stays open until the fix is shown.
3. **GO on the 1.2–1.4 m/s walking work**, which had been parked earlier today. Work is starting. OPEN_FLAGS B23 (i) records the GO; the tracking gap (B23 (e)) stays open.

No approved spec changed with this entry.

## 2026-12-11, about 5:30 PM PT — Parallel ankle in the sim: the DM-J6248P RSU ankle is a selectable model; the pass-8 picks do not stand on it (Craig 4:23 PM PT)

**Craig, Dec 11, 2026, 4:23 PM PT (added scope 4:26 PM PT):** model the approved front-stacked DM-J6248P RSU ankle in the MuJoCo sim, keep the serial model available, run a practice-only stand / walk / floor sanity check with the pass-8 picks unchanged, no retuning, no held-out sets.

- **Built:** `sim/mujoco/rsu_ankle.py` and `build_model.py --ankle rsu_j6248p` (`serial_sts3250` = the pass-8 ankle, default unchanged). Coupled J^-T motor limits (97 N m peak, 5.81 rad/s no-load per motor), +-25 deg stops, reflected rotor armature, motor mass on the shank (660 g each, manual V1.4; the product page says 628 g), 4 mm cranks (pick C). Worst-pose roll 27.1-39.2 N m against the serial 4.90; pitch 40.8-56.9 N m against 11.6. Doc `docs/sim/PARALLEL_ANKLE_SIM.md`; tests `test/sim/test_rsu_ankle.py`; results `sim/mujoco/results/parallel_ankle_sim.json`.
- **Result (MuJoCo ESTIMATES, practice sets only, 19 stand runs + 11 floors per size):** serial reproduces pass 8 (stand 19 / 17 / 19 / 19 / 17 / 19 at S / HD-S / M / HD-M / L / HD). The full RSU model stands 0 of 19 and passes 0 of 11 floors at every size. Attribution runs are in the doc. OPEN_FLAGS E85 updated, E89 (the picks do not carry over; an RSU tuning pass is needed) and E90 (dorsiflexion 29-30 deg against the +-25 deg stop) added.
- **Jade's calls for Craig's review:** keep the serial pitch servo mass on the shank (about 0.1 kg heavier than the net figure of PARALLEL_ANKLE_RSU.md section 6, the conservative side); diagonal armature at neutral only; the controller keeps the serial ratings in the model of record so nothing is retuned; U-joint at the sim's ankle point; kneel pad mass not included (not sized).
- **Not run (by instruction):** HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, any retuning, the 0.5 and 1 deg floor levels (they are FLOOR_EVAL levels; the practice neighbours were run instead).
- **Pick for Craig:** start an RSU-specific tuning pass on practice sets only? [yes]

No approved spec changed with this entry.


## 2026-12-11, 5:00 PM PT — Hip interpretation approved (Craig approved)

Craig approved the hip interpretation on the voice call at 5:00 PM PT. **Craig approved:** the drawn hip motors (MX-64AT for hip pitch, XM540-W270-T for hip roll) are fine for both hips. The AK45-10 class hip pick of 4:41 PM PT is a **minimum standard for screening parts only**, with no changes to the drawn hip motors.

- Recorded in `docs/MASTER_SPEC.md` section 9 item 2, `docs/articulation/LEGS.md` section 7 and `docs/OPEN_FLAGS.md` E87 (marked resolved).
- The fabricator notes stay as conditional: only if a fabricator later swaps the hips for AK45-10 would the robot gain +0.448 kg, the hip block (`cad/hip_block.scad`) need a redraw, and the drive move from the 12 V Dynamixel branch to the 6S CAN bus.
- No drawn part, BOM row, mass number, controller or sim parameter changed.

## 2026-12-11, 5:25 PM PT — In-gait stabilizer search: no in-gait gain kept at any size

**Craig, Dec 11, 2026, 4:26 PM PT** approved the in-gait stabilizer search (OPEN_FLAGS B23 h) on practice conditions only, after the frozen FLOOR_EVAL10 set (sha256 2167a28fa986d0f0badc72422f4073286882eda2024052e119e1ff44c63c509a, commit 20554f8, recorded in the 4:31 PM PT entry above).

- **What ran:** `stab_gait` 0.03 to 1.0 and a ramp variant, per size, on the 19 ROBUST + TUNE level walks and the 11 FLOOR_TUNE floors (N = 30 each), strict pass-8 rule. HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9 and FLOOR_EVAL10 were never run.
- **Result (sim ESTIMATE, serial ankle model):** no candidate met the keep rule at any size. `stab_gait` ≥ 0.15 drops S, M, L and HD level walks to 0/19 (HD-S 13/19 at 0.15; HD-M 19/19 at 0.15 and 10/19 at 0.3). Before (pass-8 pick, `stab_gait` 0), walks + floors: S 19/19 + 9/11, HD-S 17/19 + 5/11, M 19/19 + 5/11, HD-M 19/19 + 7/11, L 17/19 + 3/11, HD 19/19 + 8/11.
- **Jade's call for Craig's review:** keep every pass-8 variant-A pick unchanged (`stab_gait` = 0). HD-M at 0.075 ties on passes (+7 % mean speed) and is not adopted.
- **To re-check:** the same search on the RSU parallel-ankle model once its option lands in `sim/mujoco/build_model.py`. B23(h) updated; details in `docs/sim/STABILIZER_IN_GAIT.md` and `sim/mujoco/results/stabilizer_in_gait.json`.

No approved spec, pick or joint stop changed with this entry.

## 2026-12-11, about 5:30 PM PT — Stabilizer envelope: rise-mode transitions, slow CoM mode, practice tilt stress test (Craig 4:45 PM PT; logged by Jade)

Brief (voice, 4:45 PM PT): widen the walk-pass-8 continuous stabilizer so it holds balance through transitions between rise modes and, later, yoga-like holds. Add a slow centre-of-mass mode, stress-test on 0.5° and 1° tilt floors, and say what is feasible now and what needs the 2030 motor class. Write-up `docs/sim/STABILIZER_ENVELOPE.md`, code `sim/mujoco/stabilizer_envelope.py`, results `sim/mujoco/results/stabilizer_envelope.json`. Commits e8f2350 (script, JSON, sim and results README rows) and 10355e0 (doc, docs and root README rows, OPEN_FLAGS E91–E96). All numbers are sim or paper ESTIMATES.

**Data hygiene.** No held-out or frozen set was run or tuned on (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10). Practice-only tilt episodes were generated: 8 levels (tilt L / R, up, down at 0.5° and 1°) × 3 runs, seed 20261298, walk seeds 500–599, disjoint from every held-out seed range; the script checks this from the set definitions.

**Results (practice, 672 episodes).** The pass-8 picks pass 56/144 (S 16, HD-S 8, M 8, HD-M 11, L 2, HD 11 of 24). With ankle roll at 27 N·m (stall-only RSU approximation) they pass 74/144; lateral tilt 1° goes from 9/36 to 23/36, but HD-S falls from 8 to 2/24. Roll 27 + pitch 40.7 N·m: 61/144. `stab_gait` 0.3: 14/144; 0.1: 11/48. Uphill 1°: 0/72 in the four main variants. The full RSU model landed after these runs and does not stand with the pass-8 picks (E89), so the stall-only numbers are optimistic.

**Feasible now vs 2030 (paper, 1.3 reserve).**
- Feasible now: two-foot CoM sway, half-squat transitions, quadruped / bear with straight arms, a deep squat with the hands taking 40 %, and an arm-assisted chair rise at S, HD-S and M.
- Hip pitch limits the hands-free chair rise and deep squat (×1.02–1.91).
- Hip roll limits the leaned single-leg hold (×1.00–1.67 against the AK45-10 class; 0.68–1.14 against the drawn XM540).
- The knee limits the bent-knee single-leg hold (×1.44–2.39).
- The pistol squat and a quasi-static half-kneel rise are over even the 2030 class.
- Long holds are over rated torque even with the 2030 class.

**Jade's calls for Craig's review:**
1. Practice tilt episodes generated at the 0.5° / 1° levels with new seeds.
2. RSU approximated by stall torque only (S worst-pose values).
3. No tuning beyond two 1-run probes; the in-gait search stays JAD-96's.
4. Feasibility rule: 1.3 reserve on peak torque for transitions, rated torque for holds over 5 s, and the 2030 class taken as the MASTER_SPEC section 9 requirement.
5. The 25° RSU dorsiflexion cap is used for the poses (E90 open).
6. No test file this pass.
7. The doc landed one commit after its script, because doc + script + three README rows + JSON would have exceeded 4 hand-edited files. Each commit leaves no dangling reference.

**Update after writing.** Craig's 5:03 PM PT GO on the 1° uphill fix supersedes "parked" in doc section 7 item 9 and in E92. The uphill job should take E92 and E95 (short heel) as inputs.

**Picks for Craig (open):**
1. Rise style on current actuators: hands-assisted chair rise and deep squat as the default at every size, hands-free as the 2030 goal [recommended].
2. Yoga-like single-leg holds as a 2030-class goal, with only short leaned holds at S near-term [recommended].
3. A practice sim study of a longer heel contact before any drawing change [recommended].

No approved spec changed with this entry.


## 2026-12-11, 5:33 PM PT — Get-up skill set expanded: docs/sim/GETUP_SKILLS.md (skills 3-11, spec and paper estimates only)

**Craig approved expanding the get-up skill set, 4:44 PM PT 2026-12-11** (voice call): human-style get-up methods beyond the roll-over and the half-kneel momentum rise, each with the same fall-cushioning and balance-hold requirements as the recovery spec.

- **What landed:** commit 4c3ab52 (docs/sim/GETUP_SKILLS.md, sim/getup_skills.py, docs and sim README rows) and commit a98d8fa (test/sim/test_getup_skills.py, test and root README rows, OPEN_FLAGS B26-B29). Skills added: 3 chair or seated rise (hands-free 3a, arm push 3b), 4 quadruped rise, 5 prone push-up to all fours, 6 supine to side-sit, 7 side-lying to kneel, 8 two-knee kneel to half-kneel, 9 deep squat to stand, 10 long-sit or cross-leg floor sit to stand, 11 assisted rise with a fixed support. The doc has the stage sequences, entry and exit poses, a state graph from every fall end pose to STAND (prone, supine, side, seated on the floor, kneeling, the 135 degree crouch, and a chair), per-size quasi-static torque ESTIMATES for knee, hip, ankle (J6248P RSU ankle, pitch 40.7-56.7 N m and roll 27-39 N m worst pose), shoulder, elbow and wrist, feasible / marginal / infeasible per skill and size with fallback routes, and chair heights. Nothing is simulated, trained or bench-measured; no held-out set (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10) was read or used.
- **Same constraints as the recovery spec:** at most 4 x body weight per contact and 8 x in total, padded contacts only (cross-reference to the padding thickness check), a balance hold before each next stage, the J6248P RSU ankle, no sparring or dynamic training until the recovery chain passes one-shot validation, tuning on practice sets only.
- **Momentum rise coverage as applied in the doc:** HD-S, M, HD-M, L and HD (the HD-S extension is recorded in its own entry above, approved 5:03 PM PT); S has no momentum route. HD-S is marginal (7.2 N m needed at 90 degrees against the 7.0 N m AK45-10 peak, rise work need / available 0.67); its backups are the pike rise of skill 4 (knee 5.8 N m, r 0.83) and the assisted rise (5.0 N m, r 0.72). S rises by the pike rise of skill 4 (knee 4.8 N m, r 0.69).
- **Results in short (ESTIMATES, sim masses, drawn actuators):** the arm-push chair rise (3b) is feasible at S, HD-S and M and marginal at HD-M, L and HD (r 0.87-0.98); the assisted rise (11) is feasible at S to M and marginal at HD-M, L and HD; kneel to half-kneel (8) is feasible to marginal at all sizes. The floor rises 5, 6 and 7 are limited by the shoulder and the elbow (STS3250, 4.90 N m stall) at HD-S and up, and skill 4 and skill 10 are limited by the wrist servo (STS3032, 0.44 N m stall) at HD-M, L and HD, so those three sizes have no unassisted floor rise on today's parts. Skills 2, 4 (squat stage) and 9 pass above S only on a thin rise-work check.
- **Jade's calls for Craig's review:** numbering (1 roll-over, 2 half-kneel momentum rise, 3-11 as briefed); rating thresholds (feasible r at most 0.85, marginal at most 1.0, or over 1.0 on a rise stage that passes the rise-work check); body and arm model constants; chair height 1.3-1.8 x thigh length, recommended 1.6 x (176 / 189 / 202 / 216 / 229 / 229 mm at S / HD-S / M / HD-M / L / HD); balance holds 0.5 s at ground-supported nodes, 1.0 s before one-knee or one-foot stages, then the 3 s stand check; touchdown speed at most 0.5 m/s at planned contacts; forearm prop as the default side-sit posture; skill 10 routed through skill 4 or skill 7; skill 11 support at about the standing hip height, fixed and push-tested at 0.3 x body weight; a palm-heel push contact defined separately from the wrist payload cap; the pike rise added to skill 4 as the non-momentum stand at S and the HD-S backup.
- **Flags:** OPEN_FLAGS B26 (torque and work shortfalls of the new skills), B27 (palm weight-bearing is not supported by the current hand design: no load case, no wrist extension stop rating; wrist cap 39-51 N at stall and 13-17 N rated per hand against palm stage loads of 34-59 N), B28 (padding check does not cover the new contacts), B29 (foot and ankle geometry for the new poses, kneel pad at S and HD-S, cross-leg hip range).
- **Picks for Craig (my recommendation in brackets):** (1) palm weight-bearing for the hands: (a) make it a hand requirement [recommended], (b) forearm contact only, (c) accept the wrist servo as the limit. (2) Kneel pad at S and HD-S too: (a) add it [recommended], (b) leave them without. (3) Floor rises at HD-M, L and HD: (a) accept assisted rises and the half-kneel route only until the sim shows otherwise [recommended], (b) require a stronger elbow and shoulder there.
- **For the fabricator (not Craig):** the wrist extension stop and palm structure rating, the elbow extension stop rating, the physical padding thickness check for all contacts, the seat, step and rail test fixtures, bay-to-hand clearance in the bear stance. Follow-up for the walk sim job: new initial-pose scenarios on practice seeds only; cross-reference from FALL_RECOVERY.md once JAD-74's edit has landed.

No approved spec changed with this entry.

## 2026-12-11, 5:25 PM PT — L standing stability analysis and fix plan (Jade; sim ESTIMATES)

Craig's direction (4:11 PM PT): L's standing stability is the top remaining item, treated as a general problem, not a floor-only one. Write-up: `docs/sim/L_STANDING_ANALYSIS.md`.

**Data hygiene:** practice conditions only (ROBUST+TUNE, FLOOR_TUNE, practice slope seeds, practice pushes). No HOLD, FRESH, FLOOR_EVAL or eval_sets9 run was made.

**Jade's calls for Craig's review:**
- Fresh one-shot sets `sim/mujoco/eval_sets9.py` (FLOOR_EVAL9 and STAND_EVAL9), frozen before tuning in commit 9fa2ae9.
- Diagnosis: L's gap is mainly control tuning (a narrow fore-aft ridge), with ankle saturation at the stop as a contributing cause. Foot geometry is not the cause.
- Next pass: re-search L on a broad standing objective, with trunk lean in the search. The pass-8 A pick stays the walk of record until then.

**Needs Craig (design picks, conservative defaults):**
- Ankle torque target at L/HD: no new call now [recommended].
- Heel-side margin: control first [recommended]; heel extension and torso mass shift come after the re-tune.

No approved spec, servo, pick or joint stop changed with this entry.

## 2026-12-11, 5:45 PM PT — Realistic torque budget: makers' curves, efficiency, reflected inertia, thermal derating and tendon losses (Craig's request of 5:14 PM PT; analysis by Jade)

**Request.** Craig asked on the call at 5:14 PM PT to upgrade the Unit-1 torque math from ideal transmission efficiency to realistic numbers. **Produced:** `docs/optimization/TORQUE_BUDGET_REALISTIC_2026-12-11.md`, `sim/torque_budget_realistic.py` and `test/sim/test_torque_budget_realistic.py`. The requirement side is the approved 1.4 m/s sizing, unchanged. The available side now uses the ROBOTIS performance graphs, the CubeMars AK45-10 load points, the DAMIAO rated point and the Feetech STS3215 spec, with the reflected rotor inertia, the 6S / 11.5 V / 6 V bus speeds, the RSU linkage efficiency, thermal derating (35 °C, silicone sleeve) and, for the hands, the capstan losses of the tendon line. Every number is labeled datasheet, calculated or estimate.

**Status changes (pass -> fail, flagged):** ankle pitch (2 x J6248P RSU) at every size, x0.99–1.00 -> x1.30–1.37 at 1.4 m/s and x0.91–0.92 -> x1.17–1.20 at 1.2 m/s, plus continuous x1.14–1.31 (E100); the hand continuous grip, 41–57 N -> 19–34 N against the 42.8 N knife need, with the 78 N squeeze still holding (E101); the hip roll XM540-W270-T at 1.2 m/s at M and HD-M (E102). **No fail -> pass.** The hips (already failing) get worse; the knee peak ratio improves to x2.29–2.47 while its continuous ratio worsens to x3.10–4.40; the ankle roll stays a large pass.

**Updated:** OPEN_FLAGS E86 (revised 2030 knee requirement: peak 12.7–16.8 N·m, continuous rating 7.8–11.0 N·m, 19.3–23.2 rad/s under load at 3.2–4.2 N·m, 69–78 W); new flags E100–E104. **Not edited (owned elsewhere):** MASTER_SPEC, HAND_DESIGN, PARALLEL_ANKLE_RSU and the running jobs' docs; the follow-up edits they need are listed in the report section 8.

**Picks for Craig (report section 6, none decided yet):** 1 speed under load as the sizing rule [yes]; 2 rotor torque added straight onto the peak [yes, for screening]; 3 ankle speed gap recorded as a 2030 ankle requirement [yes]; 4 knife grip as a short-duty squeeze [yes]; 5 a tendon stretch limit of 5 mm or less at continuous tension [yes]. Jade's calls for Craig's review: 25 % torque at peak speed, 35 °C ambient, x1.5 sleeve thermal resistance, 0.92 RSU linkage efficiency, the 12 V reading of the ROBOTIS graphs, the arm-pose wrap angles. No part, approved spec, controller or sim parameter changed.

## 2026-12-11, 5:35 PM PT — Chest packing picks for the hand baseline (HN8): packing levers, staggered layout by size, HD-S torso +11.6 mm; 3 mm spool = radius (Craig on the call, 5:35 PM PT; applied by Jade on branch `hand-packing-2026-12-11`, not merged)

**Craig approved (5:35 PM PT):**
- **Pick 1, YES, option 2:** tighter packing levers (hand servos 1.5 ×, structure and wiring 15 %) plus the staggered layout by size: S levers only; M levers plus four power flexors in the pelvis bay; HD-M, L and HD levers plus upper-arm STS3032 servos (2, 3 and 2 per arm); no forearm slots. This approves actuators leaving the chest (the reading of hand pick 2a).
- **Pick 2, option 1:** HD-S torso depth +11.6 mm, with the levers on.
- **Pick 3:** the 3 mm spool is a radius (6 mm diameter). **Craig approved (5:35 PM PT, confirmed 5:37 PM PT): 3 mm spool = radius, as the repo already has it.** (The 5:35 PM PT relay did not state this pick clearly and a first reading logged it as a Jade's call; Craig's 5:37 PM PT confirmation replaces that. The Jade's-call wording was never pushed.) No change to pick 4a.

**Applied (branch only; main untouched until Craig says go):** `bom/articulation.py` (levers `PACK_HAND_LEVER` 1.5 and `STRUCT_LEVER` 0.15, `STAGGER`, `stagger_layout()`, `upper_arm_slots()`, `hds_torso()`, HD-S `TORSO_D_OVERRIDE` 86.85 mm), `bom/mass_gaps.py` (HD-S torso depth and gap line), `bom/hands.py` (Table 7), HAND_DESIGN section 11 and section 14, OPEN_FLAGS HN8 resolved pending merge and new HN9-HN11, and the generators downstream of the HD-S mass (articulation docs and JSON, MASS_GAPS, elbow and ankle studies, walk-speed requirements, the 1.4 m/s sizing report, the realistic torque budget). Pins moved with the HD-S mass: walk-speed HD-S knee shortfall 2.80 -> 2.81, `sim/mujoco/walk_speed_2030.py` `REQ_1P4` HD-S hip pitch 10.1 / 14.8 / 37 -> 10.2 / 14.8 / 38 and knee 12.9 -> 13.0. The approved hand picks (1c, 2a, 3a, 4a, 5a, 6b, 7a, 8a) are unchanged. **No part, price or approved servo changed.**

**Result (screen, ESTIMATES; every compartment under 100 %):**

| Size | Chest, screen 2.0 × / 20 % | Chest, levers | Chest, staggered | Pelvis bay | Upper arm | Forearm |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 124.1 % | 99.5 % | 99.5 % | - | 76 % | 72 % |
| HD-S | 124.7 % (at 86.85 mm) | 100.0 % | 99.97 % | - | 66 % | 72 % |
| M | 140.0 % | 113.7 % | 93.8 % | 91 % of 257.8 cm³ | 42 % | 52 % |
| HD-M | 128.5 % | 101.4 % | 98.0 % | - | 75 % | 52 % |
| L | 117.9 % | 94.4 % | 90.2 % | - | 76 % | 39 % |
| HD | 117.9 % | 94.4 % | 91.6 % | - | 59 % | 45 % |

Arm compartments keep the screen's 2.0 ×; the forearm is unchanged (3 wrist and roll servos at 1.3 ×). The pick 1 build ranking is left as approved (run at the torso depth of the day, HD-S 75.25 mm).

**HD-S torso, mass and CoM (ESTIMATES):** 75.25 -> 86.85 mm; shell +17 g, skin +25 g = **+41.9 g** (29.3-54.4 g at ±30 %, the S method of `bom/torso_shell.py`). Complete high mass 16.607 -> 16.661 kg (+0.054 kg). CoM from the ankle (high mass): x 4.90 -> 4.11 mm in the torso job's symmetric-growth convention (0.79 mm further aft) or 4.93 mm with the pod fixed at the bay back wall (+0.04 mm); z 232.19 -> 232.42 mm (+0.23 mm).

**Other mass and CoM:** the upper-arm servos move mass, they add none (CoM 0.21 / 0.33 / 0.20 mm lower at HD-M / L / HD); M four flexors to the pelvis: CoM 1.17 mm lower, +6.2 g of sheath. Upper-arm effect per arm (Table 7 of HAND_DESIGN): shoulder inertia +0.67 / +1.06 / +0.60 % (+0.38e-3 / +0.63e-3 / +0.42e-3 kg·m²), 1.4 m/s shoulder swing peak 2.59 -> 2.62, 2.64 -> 2.69, 3.18 -> 3.21 N·m (46-56 % of the MX-64AT stall, ESTIMATE; the 1.4 m/s swing is the standing-sim swing x1.25 amplitude and x1.12 frequency, not simulated), arm angular momentum +1.7 / +3.0 / +1.7 %, nothing at the elbow, so the half-kneel push at the hand is unchanged.

**Jade's calls for Craig's review:**
- arm compartments kept at 2.0 × (the levers apply to the chest only);
- the HD-S depth applied is Craig's 11.6 mm (86.85 mm), not the pod rule's 87.5 mm (HN9);
- the M pelvis grip estimate (rated hand grip about 4-7 % lower, from an extra 90° of sheath wrap; the sheath split is unsourced);
- the CoM heights (chest centroid 0.3 of the torso height below the top, pelvis bay 0.6 of it below that);
- the build ranking is frozen at its approved depth (HN10).

**Flags:** HN8 resolved pending merge. **HN9** HD-S fills to 99.97 % with no margin and the pod stands 0.61 mm proud of the picked torso; 87.5 mm (+0.65 mm, +2.3 g) gives 99.3 % and a flush pod [recommended; Craig's number]. **HN10** the levers are unmeasured; +0.1 × on the hand packing adds 2.9-4.2 points (1.6 × puts S, HD-S and HD-M over 100 %); structure at 20 % adds 5 points; and re-running the build ranking at the levers would build spine bending at HD-S and HD-M and the key-pinch swaps at HD-S, which the chest cannot hold with the flexors. **HN11** M pelvis-bay layout and sheath path, upper-arm layout (L has 1.4 mm to spare; the elbow servo pocket is not subtracted from the upper-arm free length). Stale elsewhere (not edited): `bom/build_bom.py` `FRX_TORSO` and the skin kit for the HD-S torso (+42 g); the TORSO_SHELL HD-S 87.5 mm rule text.

**For the fabricator (never Craig):** the exact power-flexor part; the M pelvis-bay layout; the bench pack that checks the 1.5 × and 15 % levers (B71, E72); line bend ratio and fatigue (0.80 mm line on the 3 mm radius spool, 7.5 × its diameter); sheath friction per path.

## 2026-12-11, 6:08 PM PT — Craig approved 6:08 PM PT: HD-S torso 87.5 mm (pod flush) (HN9; applied by Jade on branch `hand-packing-2026-12-11`, not merged)

**Craig approved 6:08 PM PT: HD-S torso 87.5 mm (pod flush).** This replaces the +11.6 mm (86.85 mm) of the 5:35 PM PT pick 2. The pod rule of `docs/mechanical/TORSO_SHELL.md` (torso depth at least the pod depth) gives 87.5 mm, and the pod with the second series contactor is 87.46 mm deep, so the torso is 0.04 mm deeper than the pod: flush.

**Applied (branch only; main untouched until Craig says go):** `bom/articulation.py` (HD-S `TORSO_D_OVERRIDE` 87.5, `HDS_TORSO_EXTRA_MM` 12.25, the generated HD-S torso note), `bom/mass_gaps.py` (HD-S torso depth 87.5 and the HD-S gap line), `bom/build_bom.py` (HD-S shell +17.8 g in `FRX_TORSO`, HD-S skin 752 -> 778 g in `SK`; HD-S pro-rata total $10,738.19 -> $10,742.34), `docs/mechanical/TORSO_SHELL.md` (the mass-delta note now names the HD-S line), HAND_DESIGN section 11, OPEN_FLAGS HN9 resolved, tests, and the generated docs and JSON downstream of the HD-S mass. The approved hand picks are unchanged. No part, price or approved servo changed.

**Result (ESTIMATES):**
- HD-S torso depth 86.85 -> **87.5 mm** (+0.65 mm; +12.25 mm over 75.25 mm).
- Shell +17.8 g and skin +26.4 g = **+44.2 g** (30.9-57.5 g at ±30 %), against +41.9 g at 86.85 mm (+2.3 g).
- Complete high mass 16.661 -> **16.665 kg** (+0.003 kg; 16.607 kg before any deepening).
- CoM from the ankle (high mass): x 4.105 -> **4.061 mm** in the torso job's symmetric-growth convention (0.04 mm further aft) or 4.934 -> 4.936 mm with the pod fixed at the bay back wall; z 232.416 -> 232.429 mm (+0.01 mm).
- Chest fill, S / HD-S / M / HD-M / L / HD: 99.5 / **99.3** / 93.8 / 98.0 / 90.2 / 91.6 % (HD-S was 99.97 %). Pelvis bay (M) 91 %, upper arm 76 / 66 / 42 / 75 / 76 / 59 %, forearm 72 / 72 / 52 / 52 / 39 / 45 %, unchanged.
- Pins: the walk-speed HD-S knee pin (2.81) and `sim/mujoco/walk_speed_2030.py` `REQ_1P4` HD-S did not move.
- HN9 resolved. HN10 (unmeasured packing levers) stays open: the HD-S chest is still close to 100 %.
## 2026-12-11, 5:37 PM PT — Stabilizer envelope: Craig approved all three picks; heel-length study approved on practice floors (Craig; logged by Jade)

Craig approved the three picks of `docs/sim/STABILIZER_ENVELOPE.md` section 9 on the voice call at 5:37 PM PT, Dec 11 2026, each as recommended:
1. **Pick 1a.** Hands-assisted chair rise and deep squat-to-stand are the default at every size (arms take 25–40 % through straight-arm struts), with hands-free as a 2030 goal.
2. **Pick 2a.** Hands-free rises and yoga-style single-leg holds are 2030-motor goals. Only short (≤ 2–3 s) leaned-trunk single-leg holds at S are a near-term skill.
3. **Pick 3a.** Run the heel-length study (sole +0, +17 and +21 mm, +10 mm if cheap, at all six sizes) on PRACTICE floors only, before any drawing change. No held-out set (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10) is run. Serial-ankle model of record; the RSU caveat (OPEN_FLAGS E89) applies.
4. **E92 (uphill 1°) stays an open gap.** The uphill fix is a separate running job and is not touched here.

**Applied:** `docs/sim/STABILIZER_ENVELOPE.md` (section 9 marked approved, section 7 items 5, 7, 8 and 9, new section 13) and OPEN_FLAGS E92, E94 and E95. The work is on branch `envelope-picks-2026-12-11`, not on main; it is not merged without Craig's go.

**Jade's call for Craig's review:** while preparing the study the model showed that the flat rear contact of the sole is the heelmid box, 7.5 mm behind the ankle axis at HD. The 12–16 mm of the envelope doc was the raised heel-pad corner. The study therefore measures the +10 / +17 / +21 mm extension from the real contact. Both figures are recorded in the doc and in E95.

No approved spec changed with this entry.

## 2026-12-11, about 6:15 PM PT — Heel-length study result: a longer heel trades downhill and walks for uphill; no drawing change (Craig's pick 3a of 5:37 PM PT; logged by Jade)

Study `docs/sim/HEEL_STUDY.md`, code `sim/mujoco/heel_study.py`, results `sim/mujoco/results/heel_study.json`, on branch `envelope-picks-2026-12-11` (not main). PRACTICE episodes only (the 30 of the in-gait search: 19 level walks with a 3 s stand + 11 FLOOR_TUNE floors); HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9 and FLOOR_EVAL10 were not run. Serial ankle, pass-8 picks unchanged, RSU caveat E89. 720 episodes, about 41 CPU-minutes on 2 processes. All numbers are MuJoCo sim ESTIMATES.

**Results (sole extended rearward by +0 / +10 / +17 / +21 mm; the flat rear contact is 6.0–7.5 mm behind the axis at +0):**
- Total passes of 180: 147 / 135 / 147 / 145. The +0 control equals the in-gait search baseline exactly.
- Uphill practice floors of 18: 7 / 12 / 16 / 15 (1.5° uphill: 0 / 2 / 4 / 4 of 6).
- Downhill of 18: 13 / 10 / 7 / 6. Lateral tilt of 18: 10 / 11 / 11 / 13. Low friction of 12: 7 / 9 / 7 / 8.
- Level walks of 114: 110 / 93 / 106 / 103 (L 17 / 14 / 15 / 14 of 19, HD 19 / 17 / 17 / 15 of 19).
- Backward-push recovery was not measured (no practice push harness; STAND_EVAL9 is held out).

**Recommendation:** no sole drawing change yet. Keep +17 mm as the candidate and run a practice-only retune with the longer heel in the loop, with the RSU tuning pass (E89). The uphill job (E92, separate) can use the heel result as an input; E92 stays open and was not touched.

**Jade's calls for Craig's review:** the extension was applied from the measured flat contact, not from the 12–16 mm of the envelope doc; +10 mm was added because it was cheap; no retune, no push test, no RSU run.

**Picks for Craig (open):**
1. What next for the heel: (a) no drawing change, retune with +17 mm on practice floors [recommended]; (b) draw +17–21 mm now; (c) drop the heel lever.
2. Backward-push recovery: (a) build a practice-only push harness and run +0 and +17 [recommended]; (b) skip it.

**For the fabricator:** heel drawing, skin and clearance checks, and bench friction and push tests are not started.

No approved spec changed with this entry.

## 2026-12-11, 6:13 PM PT — Craig approved the heel-study picks: no heel drawing change yet, retune with +17 mm alongside the RSU ankle tuning, and a practice-only backward-push test

Both open picks of `docs/sim/HEEL_STUDY.md` (branch `envelope-picks-2026-12-11`, not main) were answered on the voice call at 6:13 PM PT:
1. **Pick 1a approved: no heel drawing change yet.** The longer heel (+17 mm candidate) is retuned on practice floors together with the RSU ankle tuning (OPEN_FLAGS E89). The RSU tuning job has been told to include the +17 mm heel variant, so this job does not run that retune. Heel drawing and parts stay with the fabricator and wait for the retune.
2. **Pick 2a approved: build a practice-only backward-push test on NEW seeds and run it at +0 and +17 mm at all six sizes (serial ankle model).** STAND_EVAL9 and every other held-out set stay unrun. The new seed list is frozen and its sha256 recorded before the first run. The set is `sim/mujoco/eval_sets_push.py`: 10 new runs (seeds 400-499, disjoint from every earlier set) x straight-back pushes of 0 (control), 0.10, 0.15 and 0.20 m/s, 0.1 s long, 0.8 s after the last landing = 40 episodes per size and heel length. Frozen in commit ef0d3f5 before any run. Seed-list sha256 69eaea244444c0468d3c6fffd29268b54a67dfb226869142979126f5803cf330, set sha256 17f68191f075d1109bce8beddd650e259388e4c2df1f0d766bb5e03d1dca4f4c.

E92 (1° uphill failure) stays open and is not touched by this job. The result of the push test is logged in a later entry. No approved spec changed with this entry.

## 2026-12-11, 6:40 PM PT — Backward-push test result: the +17 mm heel helps at 0.15 and 0.20 m/s pushes, not at 0.10 m/s, and costs level walks (Craig's pick 2a of 6:13 PM PT; logged by Jade)

Study `docs/sim/PUSH_STUDY.md`, code `sim/mujoco/push_study.py`, frozen set `sim/mujoco/eval_sets_push.py` (commit ef0d3f5, before the first run), results `sim/mujoco/results/push_study.json`, on branch `envelope-picks-2026-12-11` (not main). PRACTICE only: 10 new runs (seeds 400-499; seed-list sha256 69eaea244444c0468d3c6fffd29268b54a67dfb226869142979126f5803cf330, set sha256 17f68191f075d1109bce8beddd650e259388e4c2df1f0d766bb5e03d1dca4f4c) x straight-back pushes of 0 (control) / 0.10 / 0.15 / 0.20 m/s, 480 episodes, serial ankle, pass-8 picks unchanged. STAND_EVAL9 and every held-out set were not run. All numbers are MuJoCo sim ESTIMATES.

**Passes of 60 (six sizes x 10 runs), +0 → +17 mm:** control 49 → 44; 0.10 m/s 42 → 41; 0.15 m/s 17 → 29; 0.20 m/s 3 → 8. On the 36 runs that pass their control at both lengths: 30 → 33, 11 → 21, 2 → 7 of 36. By size, the pushes passed of 30 are S 15 → 18, HD-S 8 → 21, M 9 → 17, HD-M 14 → 7, L 8 → 5, HD 8 → 10. A 0.20 m/s backward push is still mostly a fall.

**Reading:** the longer heel moves the 0.15 m/s case (the E92 failure class), at the price of level walks (control 49 → 44, HD 10 → 5). Mixed by size: better at S, HD-S, M, HD; worse at HD-M and L. Small numbers (10 runs per cell, read as ±2); no retune; RSU not run (E89). Supports pick 1a: keep +17 mm in the retune inside the RSU tuning job, no drawing change.

**Jade's calls for Craig's review:** backward only, levels 0.10 / 0.15 / 0.20 m/s, a no-push control and a paired table added, +10 and +21 mm not run.

**Pick for Craig (open):** when to spend a held-out push check (STAND_EVAL9, one-shot): (a) after the retune has frozen its picks, on the retuned robot and the +0 baseline [recommended]; (b) now on the pass-8 picks (not recommended).

**For the fabricator:** unchanged; heel drawing and parts wait for the retune; bench-test backward push on a real foot at +0 and +17 mm.

No approved spec changed with this entry. E92 untouched.

## 2026-12-11, 5:50 PM PT — Uphill 1° diagnosis and fix 1: Craig approved the sequence (JAD-99; logged by Jade; branch uphill-diagnosis-2026-12-11, nothing on main)

**Craig approved at 5:50 PM PT, as a sequence:** (1) the slope-aware step plan first; (2) the ankle stop stays at ±25°; (3) change the walking posture; (4) fix 2, the parallel-ankle (RSU) tuning, is applied after fix 1; fix 3, the paper check on moving the ankle motors up or back on the shank, comes after fix 2. Fix 2 is folded into the separate RSU tuning job.

**Diagnosis (docs/sim/UPHILL_DIAGNOSIS.md, sim ESTIMATES, practice floors only).** The 1° uphill failure is a backward fall during the walk (median 3–11 of 14 landings), not a collapse after the stop. The DCM runs 26–33 mm behind its reference and the stance ankle sits on its dorsiflexion stop. The gait reference is not slope-aware; ankle torque, slip and heel length are ruled out. On the RSU model the +1.5 kg per shank is the main contributor (0 vs 11 of 72 with the serial shank mass).

**Fix 1 (docs/sim/UPHILL_FIX.md, sim/mujoco/uphill.py, an opt-in option, off by default).** The slope estimate drives trunk lean, CoM (hip) shift and step shortening, uphill only. Strict passes on the serial pass-8 model: tuning floors 5 → 54 of 72, never-searched check floors 1 → 54 of 72, level ROBUST + TUNE 110 → 110 of 114 (no change in any run). L stays 0 of 24. HD-M is knife-edge (lean 0.5: 1 of 12; lean 0.75: 12 of 12), and the result depends on the pre-walk start state. Assumption: the IMU's static bias is calibrated out on a level floor at bring-up (±0.25° left). No held-out set was run (HOLD, FRESH, FLOOR_EVAL*, FLOOR_EVAL10, stair held-out).

**Updated on the branch:** OPEN_FLAGS E90 (decided: keep ±25° and change the posture) and E92 (corrected failure description); new flags E107–E109. Nothing changed in main, MASTER_SPEC, the approved specs or any controller default. **Picks still open for Craig (UPHILL_FIX section 8):** per-size or shared lean [per-size for now]; keep the plan opt-in until the RSU retune and an L fix [yes]; the IMU bring-up calibration as a requirement [yes].


## 2026-12-11, 6:42 PM PT — Uphill fix 1 picks: Craig picked all three recommendations (JAD-99; logged by Jade; branch uphill-diagnosis-2026-12-11, nothing on main)

**Craig picked at 6:42 PM PT:**
1. **Per-size lean for now:** UP_PICK_BY_SIZE is the gain set used when the slope plan is enabled (lean 0.75 at S and HD-M, 0.5 elsewhere). Revisit after the parallel-ankle re-tune.
2. **The slope plan stays opt-in and off by default** until the parallel-ankle re-tune and an L fix are in. The controller defaults are unchanged (UP_DEFAULT is all zeros; the runner applies the plan only when a config passes opts).
3. **Startup level-floor IMU calibration becomes a hard requirement** (spec / bring-up requirement), residual ±0.25° (estimate). Recorded in docs/BENCH_PROCEDURES.md section 4. The physical calibration procedure and the bench ramp test stay under "For the fabricator".

**Flag renumbering:** the uphill flags added in the 5:50 PM PT entry as E107–E109 collided with E107 on branch rsu-ankle-tuning-2026-12-11 (AK45-10 knee saturation under the RSU shank). They are renumbered on this branch to **E108** (IMU calibration requirement), **E109** (plan knife-edge at HD-M, fails at L) and **E110** (toe stubs and real ramps not modelled). The earlier entry's "new flags E107–E109" now means E108–E110. DECISIONS is append-only, so that earlier line was not edited.

**Updated on the branch:** docs/OPEN_FLAGS.md (renumbered; E108 marked as the hard requirement), docs/BENCH_PROCEDURES.md (requirement appended), docs/sim/UPHILL_FIX.md section 8 (picks decided), comments in sim/mujoco/uphill.py, tests pinning picks 1 and 2. No approved spec, controller default or main-branch file changed. No held-out set was run.
## 2026-12-11, 5:42 PM PT — S knee block widened by 5.3 mm (73.20 to 78.50 mm) so the 78.5 mm crank width fits (Craig approved 5:42 PM PT; applied by Jade on branch `s-knee-block-2026-12-11`)

**Craig approved 5:42 PM PT: widen S knee block +5.3 mm.** The S knee block width (cheek A outer face to cheek B outer face) goes from 73.20 to 78.50 mm, all on the lateral side (drum 1 and cheek B move 5.3 mm lateral), so the 78.5 mm width over the 4 mm cranks of the J6248P front stack fits at S with 0.0 mm to spare. HD-S, M, HD-M, L and HD are unchanged (84.35 / 80.65 / 86.15 / 81.85 / 87.05 mm). Applied on branch `s-knee-block-2026-12-11` off main cec9048; not merged to main until Craig's explicit go.

**Changed:** `cad/ak45_knee_lib.scad` (ak_wide_s = 5.3 at S), `sim/joint_stops.py` (same offset), `sim/ak45_knee.py` (re-rendered S tube 0.758 -> 0.930 cm3, yoke 35.335 -> 36.985 cm3), and the generated blocks and records that follow from them (AK45_KNEE_BLOCK, JOINT_STOPS and joint_stops_S.json, SIM_MASS, MASS_GAPS, SYSTEMS_SPEC mass block, mass_com.json and the downstream generated docs). PARALLEL_ANKLE_RSU section 16 and 18, OPEN_FLAGS E82 and the MASTER_SPEC per-size ankle line now show the S width resolved.

**Mass (CAD render, ESTIMATE):** +3.36 g per S knee (yoke +2.06 g printed, tube +1.38 g steel), +6.71 g per S robot. S skin-on final() 12.23-14.23 -> 12.24-14.24 kg.

**Jade's calls for Craig's review:** the widening is on the lateral side only, so the medial reach, the knee-to-knee gap and the foot-to-foot gap are unchanged; the pinned test values that quote the S mass or shank CoM were updated to the new numbers.

## 2026-12-11, 6:50 PM PT — Hanging-forearm overlap with the lateral side of the knee block accepted for now; fabricator fit check (Craig picked option 1 at 6:50 PM PT; recorded by Jade on branch `s-knee-block-2026-12-11`)

**Craig picked option 1 at 6:50 PM PT:** accept the hanging-forearm overlap with the knee block lateral side for now, and have the fabricator check it on the built robot. Recorded only on branch `s-knee-block-2026-12-11`; not merged to main until Craig's explicit go.

**The overlap (layout geometry from `sim/joint_stops.py` plus the knee STL, ESTIMATE):** with the arm hanging, the forearm's outer face is inboard of the lateral face of the knee block at knee height.
- S, after the 5:42 PM PT widening (73.20 -> 78.50 mm): forearm overlap 8.30 mm at the knee tube end and 6.30 mm at the yoke cheeks. Before the widening it was 3.00 / 1.00 mm.
- S hanging hand still clears: 1.70 mm to the tube end (was 7.00) and 3.70 mm to the cheeks (was 9.00).
- Pre-existing at the other sizes, forearm overlap at the tube end: HD-S 6.46, M 5.71, HD-M 3.47, L 2.17, HD 1.98 mm.

**Recorded as:** OPEN_FLAGS E111 (next free E-number: E107–E108 are used on rsu-ankle-tuning-2026-12-11 and E108–E110 on uphill-diagnosis-2026-12-11). **For the fabricator:** BENCH_PROCEDURES B47 (fit check of the hanging arm against the knee block at all six sizes on the built robot, plus the 4 mm crank plate and the longer S knee tube).
## 2026-12-11, 5:58 PM PT — Walk speed picks 1–3 approved (Craig; logged by Jade on branch `speed-picks-2026-12-11`, not on main)

**Decision.** Craig approved all three picks of `docs/sim/WALK_SPEED_1P2_1P4.md` section 6 at 5:58 PM PT, as recommended:

1. **Gait above Fr ≈ 0.5:** a jog or grounded-run gait (brief flight or compliant bent-knee stance) is allowed above about Fr 0.5 on the leg-length scale (Fr = v² / (g × leg)). That covers 1.4 m/s at every size and 1.2 m/s at S–HD-M (Fr 0.47–0.62 at 1.2 m/s, 0.65–0.84 at 1.4 m/s; paper ESTIMATES from the sizing doc). The 1.2–1.4 m/s target itself is unchanged. OPEN_FLAGS E106 resolved.
2. **Speed controller:** a new speed controller is started against the hypothetical 2030-class actuator variant, on practice floors only. The pass-8 walker stays the controller of record for slow walking and standing. Jade picks the method (whole-body MPC or a learned policy), logged as Jade's call for Craig's review in the controller doc.
3. **2030 hip-roll requirement:** marked **under review from sim** (OPEN_FLAGS E105). Hip roll binds on the 2030 numbers at every size that walked (19–43 % of the steady window at its torque limit, sim ESTIMATE), and the paper figure (8.7–13.2 N·m) is below the drawn XM540-W270-T stall (10.27 N·m) at S and HD-S. The paper number stays in the sizing doc as the paper requirement until the speed controller gives a sim-based one.

**Where.** Recorded on branch `speed-picks-2026-12-11` only; main needs Craig's explicit go. Updated on the branch: OPEN_FLAGS B30 (g), E105 status, E106 resolved; WALK_SPEED_1P2_1P4.md section 6 approval note. No approved spec (sizes, mass cap, AK45-10, 6S, pod, joint stops, 3-DOF ankle, targets) changed. Held-out sets (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9 / 10, eval_sets9, stair held-out, the frozen floor set) are not run or tuned on.

## 2026-12-11, 7:55 PM PT — S hip-yaw clearance: the full swept circle is not reachable; a flexed-hip gap is open (Craig's request 6:55 PM PT; branch `s-hipyaw-clearance-2026-12-11`, not merged)

**Request (written at main 889d471).** At size S the conservative full-swept-circle hip-yaw check was negative (-4.20 mm at main cec9048, swept radius 44.98 mm; -13.96 mm, radius 49.86 mm, since the 78.50 mm S knee block was merged, main 889d471) while the coupled check (both legs at the hard stop) passed at 7.81 mm. Find out whether the collision is reachable and fix it the cheapest correct way. All figures are ESTIMATES from the `sim/joint_stops.py` layout.

**Reachability: no.** The circle's farthest point is the block's lateral-front corner (21.8 deg off the lateral axis now, 24.3 deg before the widening). It meets the midline only after 158.2 deg of yaw (155.7 deg before the widening); the hard stops are at 50 deg (soft 45). Rotating the real footprint through the real range with both legs at the worst yaw leaves **7.81 mm at S**, the same before and after the widening (the widening is all lateral; medial reach 38.97 mm), against 0.5 mm bare and 3.0 mm skin. Other sizes, reachable gap (mm) / full-circle gap (mm): HD-S 13.79 / -17.72, M 20.48 / -5.00, HD-M 26.40 / -8.29, L 33.35 / +5.91, HD 32.80 / -4.06; all clear the skin rule (3.0 / 5.0 mm); the circle needs 158.2-160.6 deg of yaw at every size (155.7 deg at S before the widening).

**Fix (the check, not the design).** The circle number was an over-conservative bound, so the correct fix is to say so and pin the reachable check: new `sim/hip_yaw_clearance.py` (numpy only) recomputes both per size and the yaw the circle would need; new `docs/mechanical/HIP_YAW_CLEARANCE.md` (generated tables); new `test/mechanical/test_hip_yaw_clearance.py` (34 tests: matches the committed JSON, circle needs more than 150 deg, reachable gap above the skin rule at every size, S numbers pinned, doc block current); the two hip-yaw rows in the generated table of JOINT_STOPS.md are relabelled (no value changed, no JSON regenerated) and the sentence there that said hip yaw needs no coupled limit now says "with the hips at 0 deg" and points to the new document. No firmware, CAD, spec or sim parameter changed. The fix is valid with the widened S knee block, which is in main now (PR #1): only the unreachable circle radius changed (44.98 to 49.86 mm); every reachable number is identical before and after (checked by running the new module on both versions).

**Found while checking: a flexed-hip gap (OPEN_FLAGS E113).** The planar check assumes the knee is below the yaw axis. Yaw is the outermost hip axis, so with both hips flexed and both legs turned in equally the thighs touch at a small yaw. At S (thigh bar plus knee block, bare 0.5 mm / skin rule): 20.8 / 18.2 deg at 10 deg of flexion, 9.0 / 8.0 at 30, 6.8 / 6.2 at 45, 5.8 / 5.2 at 60, 5.5 / 5.0 at 75-90 deg; L 36.8 / 15.8 / 9.0 deg (bare) at 10 / 30 / 90 deg. Against the 45 deg soft limit. The same numbers hold for external yaw with the hips extended 10 / 20 / 30 deg. The thigh bar limits it at every size; pelvis, shank and feet are not modelled, so the true limits are smaller. `firmware/include/joint_limits.h` has no hip-yaw coupled limit, and I did not add one.

**Pick for Craig (open): hip-yaw coupled limit with the hips flexed.** (a) A per-leg toe-in table by the leg's own hip pitch, assuming the other leg is at the same flexion (S about 5 deg in deep flexion): simple, safe [recommended]; (b) a live pair check in the driver, more range, needs the pelvis and shank modelled first; (c) widen the hip spacing (geometry change, not made); (d) accept and rely on the bench check. Second pick: bare rule (0.5 mm) or skin rule (one skin thickness) for the limit [skin, as for hip adduction].

**Jade's calls for Craig's review:** the symmetric equal-flexion worst case is the limiting convention; the knee block is modelled as boxes (conservative at corners); the shank is a bar in the femur bar's lateral plane (ESTIMATE); hip roll held at 0; the skin column is used. **For the fabricator:** with a built S leg pair, flex both hips to 30 / 60 / 90 deg, turn both in until the thighs or knee blocks touch and record the yaw (compare with the table, soft limit 45 deg); repeat with the hips extended 10 / 20 / 30 deg and both legs turned out; check the shank and feet too.

No approved spec changed with this entry. Flag number E113 is the next free one (E107 and E112 are used on the unmerged ankle branch).

## 2026-12-11, 5:50 PM PT — Get-up picks approved: palm weight-bearing requirement, kneel pad at S and HD-S, assisted and half-kneel rises at HD-M, L and HD (branch getup-picks-2026-12-11)

**Craig approved 5:50 PM PT** all three picks of `docs/sim/GETUP_SKILLS.md` section 12, as recommended. Applied on the branch `getup-picks-2026-12-11`, off origin/main cec9048; **not on main** (main changes only with Craig's explicit go).

1. **Palm weight-bearing (pick 1a, B27):** palm-heel weight-bearing becomes a hand requirement. **Palm load target 34–59 N per palm**, the palm stage loads of the get-up skills at the sim masses (bear stance 34–48 N, knee push-up 42–59 N). The load goes through the wrist's extension stop and the palm structure, not the wrist servo. The wrist stop and palm structure ratings, and the palm pad overpressure rating, stay **for the fabricator**. Recorded in GETUP_SKILLS.md section 10, HAND_DESIGN.md section 11, MASTER_SPEC.md section 8 and OPEN_FLAGS B27.
2. **Kneel pad at S and HD-S (pick 2a):** the kneel pad over the front motor bays is added at S and HD-S too, so all six sizes have it (M through HD were approved at 4:21 PM PT). Pad geometry is for the fabricator. Recorded in GETUP_SKILLS.md, OPEN_FLAGS B29 and MASTER_SPEC.md.
3. **Floor rises at HD-M, L and HD (pick 3a, B26):** assisted rises (skill 11) and the half-kneel route only at those sizes, with no hardware change, until the sim shows otherwise. Recorded in GETUP_SKILLS.md, OPEN_FLAGS B26 and MASTER_SPEC.md.

Commit a5f1539 on the branch holds the four doc edits. Paper estimates only; nothing simulated, drawn or measured. No other approved spec changed.
## 2026-12-11, 5:45 PM PT — L standing: Craig's picks, trunk-lean fix approved, L re-tune on a branch (Craig's approved picks)

**Craig, Dec 11, 2026, 5:44 PM PT,** on the picks in `docs/sim/L_STANDING_ANALYSIS.md`:

1. **Approved:** run the full L re-tune pass, on branch `l-retune-2026-12-11` only. Nothing goes to main without Craig's go.
2. **No ankle torque call now.** The parallel DAMIAO ankle stays the locked requirement.
3. **Heel margin: fix it in control first.** The heel-length study runs in a separate job as the backup.

**Craig approved 5:45 PM PT: trunk lean 2.9°/m/s as the L fix; full re-tune refines it.**
- Setting of record on the branch: `sim/mujoco/results/l_retune_picks.json` (the pass-8 A pick with `lean_per_mps` 0 -> 2.9, nothing else changed).
- Practice screen, N = 209: 91 -> 117. Flat 17/19 both; FLOOR_TUNE 25 -> 52 of 99.
- The re-tune starts from this setting and may refine the lean within 1.5–4.5.
- Sim ESTIMATES, practice conditions only.

**Jade's call for Craig's review:**
- L's one-shot check uses eval_sets9: FLOOR_EVAL9 plus STAND_EVAL9 (commit 9fa2ae9, frozen before any tuning).
- FLOOR_EVAL10 is reserved for the general gait check.
- No one-shot set, HOLD, FRESH or FLOOR_EVAL* run is made without Craig's say-so.

No approved spec, servo, pick or joint stop changed with this entry.

## 2026-12-11, 5:31 PM PT — Stair picks approved: scaled stairs, and a stair controller after the RSU tuning (Craig approved; recorded by Jade)

**Craig approved both stair picks on the voice call at 5:31 PM PT, Dec 11 2026.** Recorded on branch `stair-picks-2026-12-11`; not merged to main without Craig's explicit go.

1. **Pick 1 = scaled stairs** (option 1): the 2021 IRC residential stair scaled by H / 1740, tread = sole + 20 mm, for all six sizes. Approved.
2. **Pick 2 = yes, stair controller after RSU tuning lands** (option 1): start the stair-capable controller after the parallel-ankle (RSU) tuning on branch `rsu-ankle-tuning-2026-12-11` lands. Approved. The controller is not started with this entry.
3. **Jade's calls confirmed by Craig at the same time:** the scaled IRC geometry, and the alternating gait with every tread loaded and both feet together on the landings.
4. **Finding:** pass-8 walk fails 0/144 practice stair runs because swing lift (27.8–52.0 mm) is below the riser height (50.8–66.1 mm) and the walker has no terrain height in its foot targets. Sim ESTIMATE, practice set only; the plain-floor control passes 6 of 6. The HELDOUT set (sha256 `98832c32a4bc08a51bca4b96048a6b49e95ca248ec9491d83e68375f5f95a263`) stays frozen and was not run.
5. **Docs:** `docs/sim/STAIR_TEST.md` sections 6 to 8 and OPEN_FLAGS B25 updated to match.
6. **For the fabricator:** unchanged from the 4:23 PM PT entry (a physical stair at the scaled riser and tread for the first bench test).

No approved spec changed with this entry beyond these two picks.

## 2026-12-11, about 5:55 PM PT — Realistic torque budget picks applied on branch torque-picks-2026-12-11 (Jade)

**Craig approved 5:49 PM PT** all five picks of `docs/optimization/TORQUE_BUDGET_REALISTIC_2026-12-11.md` (section 6):

1. **Speed under load:** a joint's peak speed is met under load (at 25 % of its peak torque), not at no-load, for sizing and the daily parts scan.
2. **Rotor inertia:** the reflected-rotor torque is added straight onto the peak torque for screening.
3. **Ankle pitch:** keep the J6248P RSU and record the gap as a **2030 ankle pitch requirement**: 12.8–15.7 rad/s at 8.5–10.6 N·m (25 % of peak), 34–43 N·m peak including the rotor term.
4. **Knife grip:** the knife grip is a short-duty squeeze (the 78 N squeeze holds at every size); the continuous target stays at 19–34 N.
5. **Tendon stretch:** the hand spec gets a stretch limit of 5 mm or less at the 131 N continuous line tension, line stiffness EA 14.6–17.9 kN; the line material is for the fabricator.

Applied on the branch only (no main push without Craig's go): the report (picks marked approved, section 5a and table R9 for the 2030 ankle requirement, R6 with the knife-as-squeeze and EA columns), `sim/torque_budget_realistic.py` and the torque-budget test; OPEN_FLAGS E86 (revised knee requirement approved), E100, E101 and E103 resolved as decisions; the section 8 follow-up notes in MASTER_SPEC section 9 (item 5), PARALLEL_ANKLE_RSU section 5 and HAND_DESIGN sections 1, 5 and 12. No part, drawn design, BOM row, controller or sim parameter changed.
## 2026-12-11, 5:28 PM PT — Parallel ankle tuning: Craig approved both picks (voice call)

**Craig, Dec 11, 2026, 5:28 PM PT, voice call:** he approved both picks of the parallel-ankle sim entry (`docs/sim/PARALLEL_ANKLE_SIM.md`).

1. **Approved: an RSU-specific tuning pass on practice sets only** (OPEN_FLAGS E89). The reason: with today's pass-8 settings no size can stand on the parallel DM-J6248P ankle (0 of 19 at every size), mainly because of the +1.5 kg on each shank, ahead of the toes. Selection and scoring use ROBUST + TUNE and FLOOR_TUNE only; HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9 and FLOOR_EVAL10 are not run.
2. **Approved: keep the +-25 deg pitch stop and change the gait to stay inside it** (E90; step length, stance knee flexion, pelvis drop, trailing-heel and toe-off strategy). Rejected: extending the pitch stop past 25 deg.

The work is on branch `rsu-ankle-tuning-2026-12-11`, off main at this entry. It is not merged to main without Craig's explicit go. No approved spec changed with this entry.

## 2026-12-11, 6:15 PM PT — RSU ankle tuning pass: results (branch only)

Craig approved 5:44 PM PT: in-gait stabilizer searched inside the RSU tuning pass; serial picks stay at stab_gait 0.

**Craig, Dec 11, 2026, 5:50 PM PT (approved):** (a) keep +-25 deg and change the walking posture so stance keeps the ankle 3-5 deg inside the stop; (b) include the 1 deg uphill PRACTICE floors (PRACTICE_UP1, seeds 700-799, generator seed 20261219) in the RSU tuning score; (c) use the slope-aware step plan once the uphill job lands it.

Results (`docs/sim/RSU_ANKLE_TUNING.md`, `sim/mujoco/results/rsu_ankle_tuning.json`; MuJoCo ESTIMATES, practice sets only):

- Strict pass after tuning: 0/19 stand, 0/11 FLOOR_TUNE floors and 0/12 PRACTICE_UP1 at all six sizes (before: 0/19 and 0/11 at all sizes). Upright (no fall) stand runs: S 1, HD-S 0, M 0, HD-M 11, L 0, HD 7 of 19. Upright uphill runs: HD-M 12, HD 4, others 0 of 12.
- stab_gait 0 / 0.03 / 0.075, upright of 19: HD-M 11 / 4 / 1, HD 7 / 1 / 3, S 1 / 1 / 0, HD-S, M and L 0 at every gain. Strict 0 everywhere. stab_gait stays 0.
- Peak dorsiflexion: upright runs 25.0-25.7 deg (at the stop). Item (a) was not reached: no candidate stayed upright at 22 deg or less.
- **Craig, 6:13 PM PT (added scope):** a +17 mm longer-heel variant next to the current heel, practice floors only, sole drawing unchanged. Result, floors strict / upright of 11, current heel -> +17 mm best: S 0/0 -> 0/1, HD-S 0/0 -> 0/0, M 0/0 -> 0/0, HD-M 0/4 -> 0/7, L 0/0 -> 0/1, HD 0/3 -> 0/7. The CoM-back control on the current heel gives HD 0/6, HD-M 0/6, S 0/2, L 0/0, so most of that gain is the CoM shift. Neither heel passes a floor.
- Item (c) not integrated yet; it waits until the RSU robot walks on flat floor.
- Jade's calls for Craig's review: the round-2 picks stay the RSU picks of record (the round-3 posture picks fell more); the optional stab_gait variants were not run; the new flag is E107.
- New flag E107 (AK45-10 knee saturates under the RSU shank mass; gait-only levers do not fix it).
- Picks for Craig: a deeper RSU controller re-tune including the torque layer, admittance and knee load [yes]; keep the serial ankle as the sim of record until the RSU robot walks [yes].

Not merged to main without Craig's explicit go. No approved spec changed with this entry.

## 2026-12-11, 6:30 PM PT — RSU ankle: Craig answered both picks (deeper re-tune; serial stays sim of record)

**Craig, Dec 11, 2026, 6:30 PM PT:** he answered both picks of `docs/sim/RSU_ANKLE_TUNING.md` as recommended.

1. **YES: run the deeper RSU controller re-tune, including the torque layer, admittance and knee load** (OPEN_FLAGS E107, AK45-10 knee saturation under the RSU shank mass). Practice and tuning sets only (ROBUST + TUNE, FLOOR_TUNE, PRACTICE_UP1). HOLD, FRESH, FLOOR_EVAL*, STAND_EVAL9, eval_sets9 and the stair held-out set are not run. The posture-round scoring bug (a run that fell could pass the 22 deg dorsiflexion check) is fixed before that scoring is used again. Max 2 worker processes.
2. **Keep the serial STS3250 ankle as the sim of record until the RSU robot walks.** Serial picks and serial results stay the reference for every other sim job. The RSU model is a study model on this branch.

The work stays on branch `rsu-ankle-tuning-2026-12-11`: not pushed to main, not merged, no PR, without Craig's explicit go. Compute estimate for the re-tune (ESTIMATE): about 35-45 min wall at 2 worker processes, with the box loaded (load average about 11-13 on 8 cores). No approved spec changed with this entry.

## 2026-12-11, 6:55 PM PT — RSU controller re-tune (round 4): results (branch only)

Per Craig's 6:30 PM PT picks: a deeper RSU re-tune (torque layer, admittance, knee load), with the serial STS3250 ankle as sim of record. Practice and tuning sets only. MuJoCo sim ESTIMATES. Details: `docs/sim/RSU_ANKLE_TUNING.md` section 11, data `sim/mujoco/results/rsu_ankle_tuning.json` (`retune`, `record4`).

- Strict / upright, before -> after. Stand /19: S 0/1 -> 0/0, HD-S 0/0 -> 0/0, M 0/0 -> 0/0, HD-M 0/11 -> 0/15, L 0/0 -> 0/3, HD 0/7 -> 0/19. Floors /11: S 0/0 -> 0/2, HD-S 0/0 -> 0/0, M 0/0 -> 0/1, HD-M 0/4 -> 0/6, L 0/0 -> 0/2, HD 0/3 -> 0/7. Uphill /12: S 0/0 -> 0/12, HD-S 0/0 -> 0/0, M 0/0 -> 0/7, HD-M 0/12 -> 0/0, L 0/0 -> 0/0, HD 0/4 -> 0/7.
- Knee saturation on stand runs (longest continuous, s): S 0.093 -> 0.045, HD-S 0.032 -> 0.015, M 0.024 -> 0.017, HD-M 0.063 -> 0.053, L 0.231 -> 0.298, HD 0.102 -> 0.074. L is not fixed by controller knobs (E107).
- Finding (E108): strict cannot pass on the RSU model. The clearance probe measures the serial stage geoms, which the RSU model does not have, so clearance is None in every RSU run. The earlier statement that upright runs "fail on clearance" is corrected in the doc. The upright runs also move at 0.00-0.09 m/s against 0.18-0.38 m/s planned: the RSU robot stays up but does not walk.
- Posture-round scoring bug fixed: a candidate whose runs all fell no longer passes the 22 deg dorsiflexion check, and round 4 counts the 22 deg check only on upright runs. Upright stance still sits at the 25 deg stop (25.1-25.8 deg).
- Jade's calls for Craig's review: the round-4 pick is the RSU pick of record at S, HD-S, M, L and HD. HD-M keeps its round-2 pick, because round 4 loses all 12 uphill runs there. No new clearance geometry was invented.
- Compute: round 4 took 13.6 min wall at 2 worker processes (estimate given before the run: 35-45 min); the box load was about 8-12 on 8 cores.
- New picks for Craig: [yes] check RSU leg clearance as the motor bay, crank and rod envelope against the other leg, with the 20 mm margin (E108); [yes] add a walking-speed floor (at least 50 % of the planned speed) to the RSU pass rule. For the fabricator: a higher-torque knee option or less shank mass at L.

The serial ankle stays sim of record. Not merged to main, no PR, without Craig's explicit go. No approved spec changed with this entry.

## 2026-12-11, 6:56 PM PT — RSU ankle: Craig picked all three (clearance check, walking-speed rule, hold STAND_EVAL9)

**Craig, Dec 11, 2026, 6:56 PM PT:** he answered the three picks of `docs/sim/RSU_ANKLE_TUNING.md` section 11 (OPEN_FLAGS E108 on this branch, renumbered below).

1. **RSU leg clearance check = the minimum distance from the RSU motor bays, cranks and rods to the other leg, with the same 20 mm margin as the serial stage.** It replaces the serial stage-geometry probe, which the RSU model cannot use.
2. **The RSU pass rule adds a minimum walking speed: at least 50 % of the planned speed**, so standing still does not pass.
3. **Hold the one-shot held-out push check (STAND_EVAL9) until the RSU ankle can pass.** It is not run, and no other held-out set is run either (HOLD, FRESH, FLOOR_EVAL*, STAND_EVAL9, eval_sets9, the stair held-out set).

Work stays on branch `rsu-ankle-tuning-2026-12-11`; not pushed to main, not merged, no PR, without Craig's explicit go. The serial STS3250 ankle stays the sim of record. No approved spec changed with this entry.

## 2026-12-11, 7:20 PM PT — RSU clearance check and walking-speed rule: implemented and re-scored (branch only)

Per Craig's 6:56 PM PT picks (entry above). Details: `docs/sim/RSU_ANKLE_TUNING.md` section 12; code `sim/mujoco/rsu_ankle.py` (`clearance_shapes`, `strict_rsu`), `sim/mujoco/rsu_tune.py --rescore`; tests `test/sim/test_rsu_ankle.py`; data `sim/mujoco/results/rsu_ankle_tuning.json` (`rescore`). MuJoCo sim ESTIMATES, practice sets only; no new tuning; STAND_EVAL9 and every held-out set not run.

- **Flag renumbering:** the flag added in the 6:55 PM PT entry as E108 (RSU model has no clearance geometry) collided with E108-E110 on branch uphill-diagnosis-2026-12-11 and E111 on s-knee-block-2026-12-11. It is renumbered on this branch to **E112**, and rewritten: the clearance is now measured. The 6:55 PM PT entry above is append-only and still says E108; read it as E112.
- **Rule:** RSU strict = no fall, end tilt 10 deg or less, RSU leg clearance 20 mm or more (motor cradles, cranks and rods against the other leg), walked speed at least 50 % of planned. The serial rule is unchanged.
- **Strict / upright under the new rule, pick of record:** stand /19: S 0/0, HD-S 0/0, M 0/0, HD-M 0/9, L 0/2, HD 0/18. Floors /11: S 0/2, HD-S 0/0, M 0/1, HD-M 0/6, L 0/1, HD 0/7. Uphill /12: S 0/12, HD-S 0/0, M 0/4, HD-M 0/11, L 0/0, HD 0/11. The upright counts moved by 0 to 2 runs from the 6:55 PM PT entry because the converted models were regenerated (0.1 g of total mass) and the walks are sensitive.
- **Why strict stays 0:** no upright run reaches 20 mm clearance (worst 35-78 mm inside the other leg's envelope; the legs swing together), and the best upright run walks at 37 % of the planned speed (HD-M). The standing envelope gap at neutral is S 8.3, HD-S 14.3, M 21.1, HD-M 27.5, L 34.0, HD 34.0 mm, so S and HD-S are under 20 mm before any step.
- **Jade's calls for Craig's review:** the envelope is conservative (rod diameters and plate corners rounded up), so a small shortfall may be CAD margin; the cranks and rods follow the ankle pose; the 20 mm margin and 50 % speed are exactly Craig's numbers.
- **Picks for Craig:** a stance-width lever in the RSU re-tune (practice sets) [yes]; keep the 20 mm margin at every size [yes]. **For the fabricator:** S and HD-S leg spacing against the RSU bays in CAD.

The serial ankle stays sim of record. Not merged to main, no PR, without Craig's explicit go. No approved spec changed with this entry.

## 2026-12-11, 7:20 PM PT — Kneel pad option 1: the whole front stack up the shank, tested in sim (Craig's pick; analysis by Jade)

**Decided (Craig):** 5:50 PM PT kneel pad at S and HD-S; 6:14 PM PT raise the lower bay and give the controller the real torque caps (hip pitch 2.75 N·m, hip roll 8.33 N·m) with a practice-only re-tune; 7:20 PM PT kneel pad option 1: move the whole front ankle stack (both bays) up the shank by about 40 mm and test it in sim.

**Result (sim ESTIMATES, practice sets only, no held-out set run; docs/sim/SIM_FIDELITY_UPGRADES.md section 2c):** +40 mm does not clear the pads. Pad-on walks pass 8/180 (51/180 pad-off with the real caps and the wide re-tune), a pad touches the floor in 172 of 180 runs, and at S and HD-S the lower bay hits the thigh above 42° and 38° of knee flexion. The raise that clears both pads by 5 mm is S 94, HD-S 94, M 132, HD-M 64, L 56, HD 56 mm (Jade's call; HD-S taken from S and L from HD, which have no walk that holds up). At those amounts pad-on walks pass 49/180, no walk that held up touches the floor with a pad except one HD-S run, the linkage reaches 121 of 121 poses, keep-outs K1-K4 hold at 0-135° of knee flexion, the CoM rises 10-28 mm and the rods are 129-277 mm long, but the upper bay ends 113-193 mm above the knee axis. The knee-to-ankle length is unchanged. The sim walks also put the 76.5 mm wide stacks 23-59 mm into the other leg (shank spacing 45-56 mm), with or without the raise.

**Picks for Craig (open):** (1) how to get the stack off the floor: per-size raise, +40 mm as picked, or keep the stack and cap the swing knee flexion, with the raise at HD-M, L and HD as fallback [the cap]; (2) step width against stack width [make the walker keep the shank spacing above about 80 mm]; (3) a higher-torque hip pitch actuator at HD-S, L and HD [yes]; (4) more search at those sizes [wait for 3].

**For the fabricator:** measure the stack and pad clearance at 90-120° of knee flexion with the foot lifted, the bay-to-thigh gap at the raise used, the rod lengths and buckling, and the bay moment about the knee. No ordering questions for Craig.

No approved spec changed with this entry. No OPEN_FLAGS entry added. Branch front-stack-raise-2026-12-11 (not merged).

## 2026-12-11, 7:55 PM PT — Craig's 7:55 PM picks: stack as drawn at S, HD-S and M, raise HD-M 64 / L 56 / HD 56 mm, swing-knee cap, shank spacing above 80 mm (Craig's picks; analysis by Jade)

**Decided (Craig), 7:55 PM PT:** (1) kneel pad, Jade's option 3: keep the stack as drawn at S, HD-S and M; raise only HD-M 64, L 56 and HD 56 mm; cap the swing knee flexion; re-tune on practice sets only; re-check the pad clearance (5 mm in swing) at every size. (2) Stack width, Jade's option 1: make the walker keep the shank-axis spacing above about 80 mm (76.5 mm stacks plus margin) and re-tune. (3) Add a bay-to-other-leg clearance check to the eval so leg overlap is caught.

**Result (sim ESTIMATES, practice sets only, no held-out set run; real torque caps 2.75 / 8.33 N·m; docs/sim/SIM_FIDELITY_UPGRADES.md section 2d):** no gait found, 0/180 passes pad-on against the 51/180 pad-off baseline. The eval now checks the bay-to-other-leg distance and the shank-axis spacing (sim/mujoco/stack_raise_sim.py legs_ok, strict_stack). A 468-walk practice-only search (swing-knee cap 55 / 70 deg, stance knee 14 / 20 deg, width floor and lateral guard) fell every time. Separation test, 3 ROBUST seeds: pad off, the baseline pick holds 3/3 at S, M and HD-M, and adding only the 80 mm spacing guard makes it fall 0/3 at all three, so the spacing rule itself is not walkable by this controller. Pad on, the as-drawn stack already falls at S and M (the pad touches the floor in 143-253 steps per run). At HD-M with the 64 mm raise the pick holds 1/3 and clears the pad by 6.6-17.0 mm in swing, but the shank spacing is 15.6-23.5 mm and the bays overlap the other leg by 48-51 mm. The raise amounts keep K1-K4 at 0-135 deg and reach 121/121 poses; CoM rises 11.8 / 10.7 / 9.9 mm (HD-M / L / HD, bays only). A stale lateral-guard setting found in the walker patch was fixed and the search re-run.

**Picks for Craig (open):** (5) the kneel pad at S, HD-S and M [put the pad on the shin above the stack, option 2]; (6) the 80 mm spacing rule [put the stacks on the outboard side of each shank, option 1]; (7) the hip actuator is unchanged, since none was picked.

**For the fabricator:** measure the bay-to-other-shank gap and the shank-to-shank distance in a walking pose, the stack width as built, and the pad and bay clearance in swing at HD-M, L and HD. No ordering questions for Craig.

No approved spec changed with this entry. No OPEN_FLAGS entry added. Branch front-stack-raise-2026-12-11 (not merged).

## 2026-12-11, 9:59 PM PT — Hip pitch of record moves to the CubeMars AK45-10 at all six sizes; hip roll unchanged (Jade's delegated pick A; Craig delegated at 9:59 PM PT)

Craig delegated the two open hip picks to Jade on the voice call at 9:59 PM PT ("choose the optimized option, without further input"). This entry is pick A. Branch `hip-picks-2026-12-11`, not merged; Craig merges.

**Pick: the hip pitch of record is the CubeMars AK45-10 V3.0 at all six sizes (S, HD-S, M, HD-M, L, HD), not only at HD-S, HD-M, L and HD.** It replaces the MX-64AT kept by the 5:00 PM PT interpretation (OPEN_FLAGS E87), which the delegation lets me resolve.

**Why all six sizes.** The repo's 1.4 m/s numbers (`docs/optimization/ACTUATOR_SIZING_1P4_2026-12-11.md` table 6b; MASTER_SPEC section 9 item 3 makes the fast-walk-moment bound the pass/fail floor):
- The fast-walk floor at the hip pitch is 5.7 / 6.6 / 7.2 / 8.7 / 9.1 / 9.8 N·m at S / HD-S / M / HD-M / L / HD, at a peak joint speed of 15.4 / 14.8 / 14.3 / 13.8 / 13.4 / 13.4 rad/s.
- The MX-64AT's performance graph tops out at 2.75 N·m at 11.5 V (`sim/torque_budget_realistic.py`), with 6.3 rad/s no-load. It fails the floor at every size, S and M included: x2.07 at S and x2.62 at M on torque alone, and x2.44 at S on speed (15.4 / 6.3).
- The AK45-10 gives 7.0 N·m peak, 2.5 N·m rated and 14.5 rad/s no-load at 22.2 V. Against the floor it is x1.06 (S, speed), x1.02 (HD-S), x1.03 (M), x1.24 (HD-M), x1.30 (L) and x1.40 (HD). Against the bridge it is x1.36–1.95.

So the AK45-10 is still short. It is the AK45-10 class minimum of record (Craig, 4:41 PM PT) and the strongest option that uses the CAN bus and 6S power the knees already have, not the 2030 answer (E86 and E88 stay open). A subset split would leave S and M on a motor that fails the floor by about 2x and keep two hip pitch types. All six sizes give one motor type for hip pitch and knee.

**Why not the alternatives (7:15 PM PT research; ESTIMATES).**
- Damiao DM-J4340-2EC: +454 g, low confidence.
- ENCOS EC-A4310-P2-36: about +$660, +498 g and a 19.5 mm deeper pocket.
- 14.8 V MX-64AT: 90–105 / 180 practice passes; with a re-tune 100–120.
- Controller-only changes or a 1.5:1 external stage: 85–100.
- AK45-10 at HD-S, HD-M, L and HD only: 135–145.
- AK45-10 at all six sizes: 130–147, against 147/180 at the pass-8 baseline and 75/180 with the realistic MX-64AT curves (`docs/sim/SIM_FIDELITY_UPGRADES.md`).

Pass counts are the research's sim estimates; they were not re-run on this branch.

**Hip roll stays the XM540-W270-T (unchanged by instruction), but the repo's 1.4 m/s numbers show it short.** On the bridge it is x1.09–1.28 (speed at S and HD-S, power at M and HD-M, peak torque at L and HD; table 3). With the realistic curves it is x1.43–1.63 (TORQUE_BUDGET_REALISTIC). At the fast-walk floor its 8.33 N·m graph maximum carries the 5.4–9.4 N·m, except at HD (9.4 N·m), but its 3.0 rad/s no-load speed is below the 3.0–3.7 rad/s peak joint speed. I record this here and in OPEN_FLAGS E114; nothing changed. Hip yaw stays the XM430-W350-T.

**Numbers (exact where datasheet, ESTIMATE where marked).**
- Cost: -$428.00 per robot (2 x ($369.90 MX-64AT snapshot - $155.90 AK45-10)). BOM pro-rata totals are now S $10,246.01 / M $10,289.55 / L $10,583.51 / HD $10,712.59 / HD-S $10,314.34 / HD-M $10,637.33.
- Mass: +254 g per robot (2 x (262 - 135) g, ESTIMATE until the hip block is redrawn). The HD complete design goes from 19.29 to about 19.54 kg at the high end, against the 40.82 kg cap. It is not yet in the mass model or the sim masses (E114).
- Controller torque budget at zero speed: 7.0 N·m, was 2.75.

**Applied on this branch.**
- BOM (`bom/build_bom.py`, regenerated `docs/parts/BOM.md` and `BOM.csv`): the hip pitch row is 2 x AK45-10, the MX-64AT row is down to the 4 shoulder servos, and there is a TBD integration row.
- `docs/overview/SPEC_SHEET.md` and `README.md` carry the new totals.
- `firmware/include/servo_map.h` and `docs/electrical/pinout.md`: IDs 3 and 9 are AK45-10 on CAN. Dynamixel 10 IDs, CAN 4.
- `firmware/include/hip_pitch_ak45_config.h` (new): CAN IDs 3 and 9 and the knee's actuator constants. It is config only.
- `firmware/include/joint_zero.h`: the serial-line leg slots are hip yaw, hip roll, ankle pitch and ankle roll.
- `firmware/src/main.cpp`: no serial frame goes to the hip pitch.
- `sim/mujoco/build_model.py`: `HIP_PITCH_SERVO = "AK45-10"`, and `--hip-pitch-servo MX-64AT` rebuilds the walk results on file.
- `sim/mujoco/hil.py`: docstrings.
- MASTER_SPEC section 9 item 2, `docs/articulation/LEGS.md` section 7, and OPEN_FLAGS E87 (superseded for the hip pitch) and E114 (new).

**Jade's calls for Craig's review.**
- CAN IDs 3 and 9, the same numbers as the old servo IDs.
- The hip pitch shares the knee TWAI bus (pins 13 and 14).
- Direct drive (OUTPUT_PER_HIP_DEG 1.0) until the redraw.
- The walk models and pass counts on file stay MX-64AT builds until a practice-only re-tune.

**Open (OPEN_FLAGS E114).** There is no hip pitch CAN driver yet. The hip block still draws the MX-64AT pocket. The mass, the 6S current budget and the walk controller have not been re-run with the AK45-10 hip.

**For the fabricator.**
- Redraw `cad/hip_block.scad` for the Ø53 x 45.2 mm actuator; after that, the hip-pitch axis drop in `sim/joint_stops.py` and the hip-yaw table are recomputed.
- Extend the knee CAN bus to the two hip pitch nodes and move the terminators to the bus ends.
- Add two 6S feeds with fuses.
- Prices, stock and order timing of the actuators and wiring.
- Bench the AK45-10 hip pitch torque at speed under the sleeve.

None of these go to Craig.

Approved specs that changed with this entry: the hip pitch actuator of record (delegated by Craig at 9:59 PM PT). The sizes, mass cap, knees, 6S packs, pod, joint-stop decisions and 3-DOF ankle spec are unchanged.

## 2026-12-11, 9:59 PM PT — Hip-yaw flexed limit (E113): per-leg toe-in table by the leg's own hip pitch, skin rule (Jade's delegated pick B; Craig delegated at 9:59 PM PT)

Pick B of Craig's 9:59 PM PT delegation. Branch `hip-picks-2026-12-11`, not merged.

**Picks.**
1. **Limit form: option (a), a per-leg table by the leg's own hip pitch.** It assumes the other leg is at the same pitch (the worst case), so it needs no cross-leg data and holds whatever the other leg does.
2. **Gap rule: the skin rule**, a gap of one skin thickness: 3.0 mm at S, M and L, and 5.0 mm at HD-S, HD-M and HD.

Both were the recommendations in `docs/mechanical/HIP_YAW_CLEARANCE.md` section 5, and the repo shows no concrete reason against them. Walking has one leg forward and one back and almost no yaw, and the walk sim does not command hip yaw, so no walk result changes. Option (b), the live pair check, needs the pelvis and shank modelled first. The bare rule would give up to 5.0 deg more yaw (HD-S at 10 deg of flexion: 26.0 against 21.0 deg) and no margin for the skin.

**How it is implemented.**
- `sim/hip_yaw_clearance.py` `firmware_table()` builds 54 bands of 2.5 deg of hip pitch from -105 to +30 deg, for toe-in and toe-out.
- Each band's value is the smallest skin-rule yaw limit found at 0.25 deg steps across the band. It uses the drawn thigh bar plus knee block, or the same with the shank bar (ESTIMATE), whichever is smaller, and is capped at the 45 deg soft limit.
- `python3 sim/hip_yaw_clearance.py --firmware` writes `HIP_YAW_TOE_IN_DEG` and `HIP_YAW_TOE_OUT_DEG` into `firmware/include/joint_limits.h`.
- `JointLimits::hipYawRange()` and `clampHipYaw()` apply them per leg. The right side mirrors. A NaN pitch gets the smallest band, and a NaN goal goes to 0.
- Tests:
  - `test/mechanical/test_hip_yaw_clearance.py` checks that the table is never above the computed limit at any 0.25 deg pitch step at every size, that the fast yaw scan equals the reference scan, that the header block is current and that S is pinned.
  - `test/firmware/test_joint_limits.py` checks the band lookup against the header rows, mirroring, staying inside the soft range, the clamp, NaN handling and bad indices.

**Numbers (sim ESTIMATES from the `sim/joint_stops.py` layout).**
- S toe-in: 18.25 deg at 10 deg of flexion, 8.0 at 30 deg and 5.0 at 90 deg (E113: 18.2 / 8.0 / 5.0).
- Worst toe-in band: 4.75 deg at S, 5.25 at HD-S, 6.75 at M, 6.5 at HD-M, 6.75 at L and 6.5 at HD.
- Toe-out with the hips extended 30 deg: 8.0 / 9.0 / 11.75 / 12.25 / 12.75 / 12.25 deg.
- Standing straight (band 0 to +2.5 deg), S toe-out is 36.25 deg, because the band includes 2.5 deg of extension.
- Before this entry it was 45 deg in every pose.

**Caveats.** Hip roll is held at 0. The pelvis and feet are not modelled. The table is computed on today's hip geometry, and the AK45-10 hip pitch redraw (pick A) will move it.

**For the fabricator.** With a built leg pair, flex both hips to 30, 60 and 90 deg and turn both in until contact; then extend them 10, 20 and 30 deg and turn both out. Record the yaw each time and compare with the firmware table. E113 stays open only for this bench check.

No approved spec changed with this entry beyond the delegated limit form and gap rule.
