[... earlier output omitted: 3112 lines, 521781 characters dropped from the start ...]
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

## 2026-12-11, about 10:30 PM PT — ROADMAP.md: the roadmap targets in one timeline (Craig's request, 10:25 PM PT; summary by Jade)

Craig asked for a dedicated 2035 roadmap file. New top-level `ROADMAP.md` pulls together the roadmap targets and paper estimates from `docs/MASTER_SPEC.md` section 1 row 3 and section 5, `docs/mechanical/HAND_DESIGN.md` section 9 (hand stages 2030 / 2035 / 2040), `docs/articulation/CHEST_AND_ARMS.md` section 7.1, `docs/articulation/POD_RELOCATION_STUDY.md` section 4 and `docs/OPEN_FLAGS.md` E80, plus MASTER_SPEC section 8 (fall recovery before dynamic movement) and the chore roadmap picks E29–E35. Each row is labeled Craig's target or paper estimate and links its source. The page states that the estimates stop at 2032 or are open-ended and that 2035 is after every dated estimate. ROADMAP.md is a summary; the source docs remain the reference.

Root README layout row added for `ROADMAP.md`. No source doc, spec, flag or number changed. Branch roadmap-2026-12-11, based on `hip-picks-2026-12-11` (0d49fa4), not merged.


## 2026-12-11, 11:13 PM PT — Hip block redrawn for the AK45-10 hip pitch at all six sizes (E114 item 2; Jade's calls for Craig's review)

Craig asked on the call for the hip block redraw that PR #24 left for the fabricator. Branch `hip-block-ak45-v2` (off main f453822), not merged; Craig merges. Details: `docs/mechanical/HIP_BLOCK_AK45.md`.

**What changed.** `cad/hip_block.scad` replaces the MX-64AT pocket with a bored cup for the CubeMars AK45-10, stacked above the unchanged XM430 yaw and XM540 roll pockets (same Z and Y positions). Every motor number comes from `cad/ak45_knee_lib.scad` (CubeMars drawing Rev A and spec table, https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html), reused with the knee block's bore, wall, plate and window rules. Nothing new was invented, and the unknowns are TBD for the fabricator. Parts: `block` (Tough 2000), `plate` (6061-T6 floor plate with a pivot hub, 29.6 g each, ESTIMATE) and `assembly`.

- The block was 47.2 x 65.1 x 132.5 mm, 140.581 cm³, at one size.
- Now (W x L x D, cm³) at S / HD-S / M / HD-M / L / HD: 48.7 x 62.5 x 144.9, 152.475; 48.7 x 64.465 x 146.983, 170.831; 48.7 x 62.5 x 145.41, 156.075; 48.7 x 65.995 x 147.748, 179.141; 48.7 x 62.5 x 145.92, 159.715; 48.7 x 66.76 x 148.13, 183.328.
- Cup wall: 3.40 / 5.4825 / 3.91 / 6.2475 / 4.42 / 6.63 mm.
- Pitch axis to the pitch-end face: 30.15–33.38 mm, was 23.6.
- Printed mass: +28.5 / +72.6 / +37.2 / +92.5 / +45.9 / +102.6 g per robot (ESTIMATE). The plates add +59.2 g per robot. Both come on top of the motor's +254 g.

**Toe-in table.** The per-leg table (pick B) does not use the hip block, and the redraw keeps its layout, so the table is unchanged. The thigh stays centred on the hip joint, with the yoke straddling the cup. The two blocks clear each other by 6.53 / 11.46 / 19.32 / 23.03 / 32.31 / 28.91 mm at any yaw (plan-view ESTIMATE, yaw axis at the block centre). That is more than the skin rule at every size.

**Also on this branch.**
- Regenerated print manifest. It also picks up the S knee yoke at 76.5 mm, which the manifest had not yet measured.
- BOM resin row `FRX_HIP`. Pro-rata totals: S $10,250.33 / M $10,295.36 / L $10,590.66 / HD $10,728.38 / HD-S $10,325.52 / HD-M $10,651.63.
- CAD tests, OPEN_FLAGS E114 (the hip block part is drawn; the bench tests remain) and LEGS section 7.

**Not changed.** `cad/unit1_master.scad` part hip_block, `bom/mass_budget.py` 140.58 cm³ and the `sim/joint_stops.py` hip drop. These belong to the sim and mass owner. Firmware is not touched.

**Jade's calls for Craig's review** (HIP_BLOCK_AK45 section 6):
1. The cup wall scales with the size (knee rule).
2. The cup is stacked above the roll pocket.
3. The thigh yoke straddles the cup, with the rotor on the lateral side.
4. The plug window faces +Y.

**For the fabricator** (HIP_BLOCK_AK45 section 4; none go to Craig):
- Confirm the motor dimensions, the rear bolt clocking and the extra holes.
- Confirm the XT30 position (scaled ESTIMATE), plug protrusion and UART connector.
- Confirm the pivot, bushing, fasteners and material.
- Print HD-S and up diagonally.
- The bench tests.

No approved spec changed with this entry.

## 2026-12-11, 11:40 PM PT — L re-tune finished: practice targets not met, best setting kept on the branch (Jade; sim ESTIMATES)

The L re-tune search (`sim/mujoco/l_retune.py`, practice sets only) finished at 8:51 PM PT. It made 101 evaluations (8,468 sim runs).

- **No setting met all four practice targets.** The `meets` flag was False in all 21 full evaluations.
- **Best setting (round 5) vs target:** flat 18/19 (target 18, met); 0.2 m/s pushes 14/36 (target 20); FLOOR_TUNE 48/99 (target 70); ±1° slopes 5/19 (target 10).
- **Before (pass-8 A pick):** 17, 14, 25 and 2.
- **Approved lean 2.9 alone:** 17, 15, 52 and 4.

**Jade's call for Craig's review:** the branch setting is the round-5 refinement, in `sim/mujoco/results/l_retune_picks.json`:
- lean 2.519°/(m/s), 3 stop steps, recovery gain 0.936
- k_ank (6.955, 0), ankle limits (9.81°, 6.0°), IMU weight 0.612
- the lean-2.9 setting is kept in the same file

Write-up: `docs/sim/L_STANDING_ANALYSIS.md` section 9.

**Per Craig's standing decision (5:44 PM PT):** the targets are missed, so no one-shot check (eval_sets9) is run. It waits for the heel-length study. No held-out set was run.

**Needs Craig:** keep the round-5 refinement [recommended] or plain lean 2.9.

No approved spec, servo, pick or joint stop changed with this entry.

## 2026-12-11, about 11:30 PM PT — AK45-10 hip pitch follow-ups (OPEN_FLAGS E114): CAN driver, +254 g, 6S budget, practice-only re-tune (Jade; branch hip-flags-2026-12-11, not merged)

**What changed.**
- Firmware: `firmware/include/hip_pitch_ak45.h` and `firmware/src/hip_pitch_ak45.cpp` drive hip pitch (IDs 3 and 9) on the knee CAN bus, reusing the knee MIT and thermal code; `main.cpp` now sends hip pitch goals. Host tests in `test/firmware/test_hip_pitch_ak45.py`. Not bench-tested.
- Mass: +254 g per robot, 2 x (262 − 135) g (ESTIMATE), in `sim/sim_mass.py` hip_pitch_net_g, `bom/mass_budget.py` final() step 13 and `sim/mujoco/build_model.py`. Sim totals (kg, low–high): S 12.50–14.49, HD-S 13.94–16.09, M 13.56–15.72, HD-M 15.58–17.96, L 15.01–17.37, HD 16.23–18.73 (each +0.254). Generated docs re-run; S CoM record re-run (`sim/mujoco/results/mass_com.json`).
- 6S budget (`bom/power_6s.py`, ESTIMATES): the two hip pitch joints leave the 12 V hip converters (hip branches 10.8 -> 6.7 A) and run from the pack. Repo bound 91.2 -> 105.3 A (81.2 -> 85.3 A at the 5 A peak); with logic 91.6 -> 105.8 A; worst real case 51.6 -> 53.7 A at 18.0 V (43.0 -> 44.7 A at 21.6 V, 36.8 -> 38.3 A at 25.2 V); quiet standing 26.2 -> 27.0 A; HD-S 10 s RMS 35.8 -> 37.6 A, peak headroom on the 60 A P50B 1.16x -> 1.12x; sustained 66.7 A unchanged. Reserve-bank inputs not re-derived.
- Practice-only re-tune (`sim/mujoco/hip_ak45_retune.py`, results `sim/mujoco/results/hip_ak45_retune_practice.json`): practice sets only (ROBUST + TUNE level, FLOOR_TUNE seed 0; 30 runs per size). Pass-8 on the AK45-10 hip models: 0/30 at every size (147/180 on the MX-64AT models). Best re-tuned candidate: S 1/30, HD 3/30, others 0/30. Practice-only sim estimates, not pass counts of record. No held-out set (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, stair held-out) was run or tuned on.
- `test/sim/test_stair_test.py::test_one_flight_runs_end_to_end`: skips when `import mujoco` resolves to the sim/mujoco folder instead of the real package (same guard as test_walk8_runner.py).

**For Craig's review (recommendation in brackets).**
1. Hip fault behaviour: any hip fault puts both hips in damping and asks the knees for the planned lowering (the knees keep their planned-stop caps). [Keep.]
2. The 2P packs (HD-M, L, HD) are now 1.13x against the 10 A-per-drive bound, under the 1.2x rule (1.40x at the 5 A peak; real cases 2.24x). [Accept the 5 A peak as the hip bound or cap the hip drives at 8 A in firmware; no pack change.]
3. The walk does not carry over to the AK45-10 hip pitch with gain-only changes. [Run a gait-level re-tune on practice sets before any validation.]

**For the fabricator.** The confirm-before-cutting list of the AK45-10 hip block (docs/mechanical/HIP_BLOCK_AK45.md section 4); CAN extension to IDs 3 and 9 and the bus terminators; two 6S hip feeds and fuses; bench B32 for IDs 3 and 9 (direction, zero, gains).

No approved spec changed with this entry.

## 2026-12-12, about 1:10 AM PT — Old walk docs retired, GAIT_GAP_PROPOSAL superseded banner (Craig approved at about 12:45 AM PT; Jade, branch retire-walk-docs-2026-12-12)

Craig approved both open items of the 2026-12-12 repo audit (`docs/AUDIT_2026-12-12.md`). (1) `docs/sim/WALK_MODE_PASS2.md` to `WALK_MODE_PASS7.md` and `docs/sim/UPHILL_DIAGNOSIS.md` were moved to `retired/docs/sim/` (same file names; content unchanged except path references). Every doc, code comment, test docstring and result-note reference was updated to the new paths, and `docs/MOVED_FILES.md` now maps the old paths, which is how the older entries in this file still resolve. Walk pass 8 (`docs/sim/WALK_MODE_PASS8.md`) is the walk of record. (2) A superseded banner was added at the top of `docs/mechanical/GAIT_GAP_PROPOSAL.md`: the XH540-W150-T knee approval is superseded by the AK45-10 decision of 2026-12-09, 11:37 PM PT. No design value, threshold or logic changed.

No approved spec changed with this entry.

## 2026-12-12, about 1:16 AM PT — Auto-PR + auto-merge workflow (Craig, Dec 12, 2026 1:16 AM PT)

Auto-PR + auto-merge: once a non-main, non-auto-opt branch's push CI passes, a PR is opened and merged (merge commit) automatically; head branch is deleted after main's CI passes on the merge. Supersedes 'Craig merges every PR' (Craig, Dec 12, 2026 1:16 AM PT).

- `.github/workflows/auto-pr.yml` runs when the CI workflow completes with success on a push to a branch other than main, skipping branches named `auto-opt-*`. It skips a branch that no longer exists or has 0 commits ahead of main, opens a PR to main only if none is open (title: the branch's latest commit subject; body: an auto-generated note, the CI run link and the commit list), and merges with `gh pr merge --merge` only if the PR head equals the commit CI passed on. A failed merge leaves the PR open, adds a comment with the reason and fails the job.
- `.github/workflows/auto-branch-cleanup.yml` runs when the CI workflow completes with success on a push to main. For each PR merged into main by that commit it deletes the head branch only if the branch is not main and its tip is contained in main (compare status behind or identical, ahead_by 0).
- Needs the repo setting "Allow GitHub Actions to create and approve pull requests".

## 2026-12-12, about 4:50 AM PT — Custom model added (buildable today, software track alongside); Craig's 4:10 AM PT design picks, budget bands and target dates recorded (Craig, Dec 12, 2026; Jade, branch custom-model-2026-12-12)

Craig asked (about 4:37 AM PT, voice call) for a separate "custom model" entry alongside the six size models, and answered the placement and cost-note picks at about 4:38 AM PT.

- **Custom model (new files only, merged to main, every existing model file untouched):** `sim/custom_model.json` (data), `docs/sim/CUSTOM_MODEL.md` (values, sources, interpreted wording, cost recompute) and `test/sim/test_custom_model.py`. It is Unit-1 with a custom 2035-spec motor at the knee, the ankle pair, the hip pitch and the hip roll, with the same morphology, skin and controller as main. It is not a size and is not in `sim/variants.py` `VARIANTS`. Torque lines are the 2035-spec definition used in the 2035-spec simulation (E86 knee, E100 ankle pitch, ACTUATOR_SIZING_1P4 table 2 for hip pitch and hip roll, E102, E105, E114). Craig's "AK45-10-class knee" is read as the 2035-spec knee (the AK45-10 is the current part), and his hip roll "1.4×" as the 1.4 m/s requirement line (the repo gap is x1.09–1.28); both are recorded in the file for Craig to confirm. No simulation was run for it.
- **Build cost (ROUGH GUESS, NOT A QUOTE): $30,000 per robot.** Provenance: Craig ruling 2026-12-12 4:51 AM: $30,000 reference price (it replaced the first figure, which was computed from the authored example page). **Craig ruling 2026-12-12 4:48 AM: custom motors treated as orderable now; buildable today.** This replaces his 4:38 AM wording ("buildable once vendor quotes confirm the custom motors"); it is his ruling, not a vendor statement, and no real vendor quote exists. 10 motors per robot (2 knee, 2 hip pitch, 2 hip roll, 4 ankle). The page-based estimates ($33,204 per robot at a 5-robot batch, $32,376 at 10 robots, $39,844 for a single-robot prototype set; unrounded $33,206.40 / $32,376.96 / $39,841.92) are kept only in the JSON field build_cost.source_estimate_note, labeled as not the displayed cost. No other model's cost changed. No vendor was contacted; quotes are for the fabricator.
- **Budget bands for total custom-parts cost (Craig, corrected from the first version because the baseline Unit-1 cost is already over $10,000):** under $15,000 is fine; $15,000–20,000 means sweating it but possibly proceeding; over $20,000 means walking away from custom parts and sticking with stock motors plus better software. The $30,000 reference price lands over $20,000 (a rough guess, unconfirmed).
- **Companion software track (Craig, 4:48 AM PT):** better software is a parallel workstream, not a blocker. The software improvement plan card (speed, slopes, HD turn, stairs, L standing) is committed as `docs/sim/CUSTOM_MODEL_SOFTWARE_TRACK.md`, marked CONTINGENT, with no implementation done, and is referenced from `sim/custom_model.json`. The custom model's morphology, skin and controller stay the same as main; no other model was changed.
- **Three design picks (Craig, about 4:10 AM PT, all "recommended"):** (1) widen the hip spacing at S and HD-S (E112); (2) at the L heel, re-tune with the +17 mm heel first and draw the heel only if it works; (3) an 18 V minimum in the custom ankle spec, with firmware derating (E83).
- **Target dates (Craig, about 4:08 AM PT):** committed target July 2028, stretch target December 2027. The relay did not say which milestone these apply to; they are recorded as Craig gave them.

No approved spec changed with this entry. The custom model is a paper entry only.


## 2026-12-12, about 5:00 AM PT — Six-foot full-size L paper model (Craig, voice, 4:55–5:00 AM PT)

New paper model `sim/unit1_L_fullsize_6ft.json` ("six-foot target (1830 mm), full-size L"), checked by `test/sim/test_unit1_L_fullsize_6ft.py`. Craig's rulings: rescale the whole L geometry by the exact factor 1830/584 = 3.1335616 (k^4 = 96.417, k^3 = 30.769); lock the scaled geometry; assign no motor (actuator choice is an output of the scaled requirements); keep S, HD-S, M, HD-M, L and HD unchanged; the hybrid build (custom skeleton, catalog parts where they meet the requirement) is a chat card, with its ROUGH GUESS cost in the model's notes.

- Scaled geometry: H 1830 mm (standing 1840.97 mm), link 448.10 mm, leg 969.90 mm; the 20 mm clearance rule scales to 62.67 mm, and the plain 20 mm rule still holds. Clearances of catalog parts that do not scale are TBD until parts are selected.
- Mass at constant geometry and density: 694.48 kg with the full silicone body (22.5706 kg × k^3); the approved 40.82 kg cap is unchanged, so the paper model is ×17.0 over it — needs Craig.
- Per-joint peak torque from `sim/actuator_sizing_literal.py` req() on the scaled L at 1.4 × √k = 2.478 m/s (ESTIMATES): hip pitch 1211.6, hip roll 1196.2, knee 1460.0, ankle pitch 1849.7, ankle roll 546.6 N·m.
- Cost ROUGH GUESS (not a quote): $52,526–$97,691 per robot, 1.75–3.26 × the $30,000 anchor; band: under $100k; servo drives, machining labor and engineering not included.

No approved spec changed with this entry.

## 2026-12-12, 5:04 AM PT — Full-size target size ladder: FS-S 5 ft, FS-M 5 ft 6 in, FS-L 6 ft (Craig, voice, 5:04 AM PT, Medium corrected 5:05 AM PT; Jade, branch fullsize-size-ladder-2026-12-12)

Craig defined a new size ladder for the Unit-1 target sizes going forward, with Medium corrected by Craig at 5:05 AM PT to 5 ft 6 in:

- **Small (FS-S):** 5 ft = 60 in = 152.4 cm = 1524 mm.
- **Medium (FS-M):** 5 ft 6 in = 66 in = 167.64 cm = 1676 mm (Craig's correction, 5:05 AM PT).
- **Large (FS-L):** 6 ft = 72 in = 182.88 cm; 1830 mm is the design value, matching the six-foot L scaling work.

This ladder replaces the old small-scale S/M/L millimeter ladder (449 / 516 / 584 mm) as the target sizes. The existing small-scale S, HD-S, M, HD-M, L and HD models, and the custom model, stay in the repo untouched and active; they will be reviewed for porting only after the six-foot build exists. The six-foot L full-size scaling (factor 1830/584) is a parallel effort, built first. The sizing spec is `docs/overview/FULLSIZE_SIZE_LADDER.md` (docs only, no model files). No approved spec changed with this entry.

- **Standing build rule, full-size project (Craig, 2026-12-12 5:06 AM PT): custom-assemble-first.** Build every component custom from the start; swap in off-the-shelf stock parts only as they are found and verified to meet the scaled requirements. Custom is the default; catalog is the upgrade path.
- **Cost philosophy, full-size project (Craig, 2026-12-12 5:06 AM PT).** Phase one: build-at-any-cost. Get a working full-size robot assembled with custom parts first, without optimizing for price. Phase two: cheapen-as-much-as-possible, which means swapping in cheaper stock parts and simplifying components, as a separate later phase. This applies to the full-size project; the earlier small-scale budget bands (under $15,000 fine, $15,000–20,000 sweating it, over $20,000 walk away) were for the small-scale custom model.


## 2026-12-12, about 5:45 AM PT — Main CI after auto-merge: dispatch CI on main (automation rule: main CI green, merged branches deleted)

Cause: the Auto PR workflow merges with GITHUB_TOKEN, and GitHub does not start push-triggered workflows for events made with that token, so CI never ran on main merge commits (e.g. 5660510, PR #40; 42c77fe, PR #41). The branch cleanup only runs after a successful push-event CI on main, so merged branches stayed undeleted.

- `.github/workflows/auto-pr.yml`: after a successful merge, `gh workflow run ci.yml --ref main` (ci.yml has `workflow_dispatch`, commit 7707b8e); permission `actions: write` added.
- `.github/workflows/auto-branch-cleanup.yml`: also runs for a CI run on main with event `workflow_dispatch`; on such a run it also sweeps head branches of earlier merged PRs into main. Unchanged safety checks: the branch tip must be fully contained in main (status behind or identical, ahead_by 0), never main; added: never `auto-opt-*`.
- Bootstrapping: this PR is itself merged by the old workflow on main, so main CI on its own merge is not dispatched; the next auto-merge uses the new workflow.

No approved spec changed with this entry.


## 2026-12-12, about 6:35 AM PT — Merged-branch cleanup runs inside main CI (automation rule: main CI green, merged branches deleted)

Cause: main CI after an auto-merge is started by `gh workflow run` with GITHUB_TOKEN. GitHub does not start `workflow_run` workflows for runs created with GITHUB_TOKEN, except for `workflow_dispatch` itself, so `.github/workflows/auto-branch-cleanup.yml` never ran for the dispatched main CI (run 48984965804 and earlier). The skipped cleanup runs were triggered by CI completions on other branches and correctly skipped by the `head_branch == 'main'` condition. Cleanup is not gated on Auto PR. Separately, the Auto PR dispatch step printed `PR #$pr`, but `pr` is set in the previous step and step shells do not share variables, so `set -u` failed the step with `pr: unbound variable` after the dispatch had succeeded.

- `.github/workflows/ci.yml`: new job `cleanup-merged-branches` (`needs: build-and-test`, only on `refs/heads/main` for push or workflow_dispatch) that sweeps head branches of merged PRs into main.
- `.github/workflows/auto-branch-cleanup.yml`: adds the open-PR guard (kept as a fallback).
- `.github/workflows/auto-pr.yml`: dispatch step no longer references `$pr`.
- Safety rules: delete only when the branch tip is fully contained in main (status behind or identical, ahead_by 0); never main; never `auto-opt-*`; never a branch with an open PR.

No approved spec changed with this entry.


## 2026-12-12, 6:42 AM PT — Six-foot L: B-lite adopted, 13S8P battery, 2 mm skin (recommended picks, Craig's standing rule)

Craig's standing rule: on design picks he always takes the recommended option; he gave a go-ahead for today to auto-pick (5:58 AM PT). Applied, docs only:

- **B-lite is the six-foot L design:** 97.15 kg total (ESTIMATE), within the 80-100 kg target (Craig, 5:52 AM PT). Single stock actuators, 1:1, no gear stages: hip pitch, hip roll and ankle pitch MyActuator RMD-X15-450; knee Encos EC-A13720; ankle roll RS04; hip yaw, shoulder pitch, shoulder roll and elbow RS03; shoulder yaw RS05. Wrists (wrist flexion, wrist deviation) plus forearm roll, toes and head yaw: RS05 1:1. Neck tilt: RS03 1:1. Waist stays the 5:58 AM PT picks (X15-450, RS04, RS03).
- **Config B ($18,010) stays recorded as the 628.5 kg baseline** and is not edited.
- **Battery: 13S8P** Molicel P42A, 104 cells, 1,572 Wh nominal, 8.74 kg with pack overhead (ESTIMATE), replacing 2 x 13S8P (13S16P).
- **Skin: 2 mm** Dragon Skin 10, as budgeted.
- Cost (priced parts): B-lite $16,360 for the ten config-B joint groups (config B $18,010); $18,455 with toes, forearm roll, wrists, head yaw and neck; $21,593.66 for all actuators and servos. Re-based parts total about $29,198.84 against the $69,338.19 table (config B, its steel stages, model-basis small joints and waist stages, 13S16P cells), with the BMS count kept at 2.
- Slot counts: covered 0, filled 105, open 88 (was 20 / 67 / 106).
- Sim status unchanged: the light-frame variants walk 0/19 flat with the unchanged controller (torque is not the limit; the controller needs re-tuning for the light mass distribution). Controller files not touched.
- For the fabricator: X15-450 speed at 54.6 V, Encos rated voltage, ankle transmissions, packaging vs the 62.67 mm rule, 13S8P pack build.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 7:10 AM PT — Six-foot L walking-controller re-tune, proportional motors (Craig 5:22-5:23 AM PT; B-lite input 6:42 AM PT)

- `sim/mujoco/six_foot_retune.py` (opt-in; no default changes): gain similarity for the dimensional controller gains, settle time x sqrt(k), standstill IMU calibration. Six-foot L, proportional motors, 628.5 kg similar model: 19/19 flat practice (ROBUST + TUNE); small L with the same settings 18/19 (no regression). MuJoCo ESTIMATES.
- Retargeted to B-lite 97.15 kg (PR #48 models, torque capped at ref stall x rho): 13/19 with leg servo kp x5 / kv x7.5 over the rho-scaled gains and stance knee 30 deg (0/19 before). Not 19/19.
- Ankle clip (RSU envelope against the other leg): not fixed by gait trajectory changes; open.

No approved spec changed with this entry.

## 2026-12-12, about 5:45 AM PT — RSU ankle re-tune with a stance-width lever, early daily run (Craig, 3:24 AM PT; Jade, branch auto-opt-ankle-2026-12-12)

Craig asked at 3:24 AM PT for step 5 of the daily routine (the RSU ankle re-tune) to run early. The lever was the stance-width / hip-roll offset Craig picked at 6:56 PM PT on Dec 11. Practice sets only, one process; the sim run started at 3:46 AM PT and finished at 5:34 AM PT, after waiting for a free heavy slot. All numbers are MuJoCo sim ESTIMATES. Write-up: `docs/sim/ANKLE_RETUNE_2026-12-12.md`; results `sim/mujoco/results/ankle_retune_2026-12-12.json`; code `sim/mujoco/rsu_tune.py --stance`.

- Strict stays 0 at every size (strict = no fall, end tilt 10 deg or less, RSU clearance 20 mm or more, speed at least 50 % of planned). The 20 mm margin is unchanged at every size.
- The lever (dw per side, grid 0 / 5 / 10 / 15 / 20 / 30 mm, with k_ank 1 and 2) helps only at L: 30 mm per side (feet 60 mm wider, hip-roll offset about 6.0 deg) with k_ank 2 takes upright runs over stand + floors + uphill from 3 to 19 of 42 and the worst upright clearance on the stand set from -75.6 to -33.0 mm. It is not adopted at S, HD-S, M, HD-M or HD (no gain, or fewer upright runs); those keep the round-4 picks.
- The randomization range widened one step (practice set WIDE1, 6 runs: friction x0.50, pelvis mass +7 %, knee x0.975 / x1.025), because the previous pass was stable (strict 0 held and upright counts moved by 2 runs or fewer). Push, terrain and latency are not perturbations the runner supports and were not widened.
- No held-out set was run (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, eval_sets10, stair held-out). This branch is not merged; main waits for Craig.
- Jade's call for Craig's review: adopt the L lever as the RSU pick of record at L only. Open pick for Craig: try 40 and 50 mm at L (the pick sits at the top of the grid), practice sets only.
- For the fabricator: the S and HD-S standing envelope gap (8.3 mm and 14.3 mm against 20 mm) and the AK45-10 knee saturation under the RSU shank mass (E107) cannot move with the controller.

No approved spec changed with this entry.


## 2026-12-12, 7:40 AM PT — Six-foot L: all 193 slots filled and priced (recommended picks, Craig's standing auto-pick rule)

Craig's standing rule: on design picks he takes the recommended option; auto-pick go-ahead for today at 5:58 AM PT; pricing for every slot requested at 7:23 AM PT. Applied, docs only (`docs/mechanical/SLOT_MAP_6FT_L.md`, `docs/overview/FULLSIZE_MASS_BUDGET.md`):

- **The 88 open slots are filled:** 70 stock, 8 custom placeholders sized to requirement (2 fuse / distribution boards, safety board, bus bar, charge-path OVC, reserve bank, regen clamp, PCM enclosure), 10 n/a under 13S (8 of the 12 small-L branch-converter positions and 2 of the 7 OVC positions; every CAN actuator runs direct from 54.6 V). Map totals: 175 stock, 8 custom, 10 n/a, 0 open. New joint picks: finger splay 8 x STS3215-C018 (12 V rail), neck roll RS03, girdle elevation 2 x RS04 + custom 3:1 stage, girdle protraction 2 x RS03, knee stage-2 release 2 x RS05.
- **Priced parts list (slot map section 8):** $31,784.67 = $29,344.67 stock list + $2,440.00 custom ESTIMATE; 12 lines unpriced (frame stock, covers, pad sensors, shunt, sheaths and tendon line, CAN cable, knee springs, small items). All actuators and servos: $23,238.58.
- **Basis correction:** the 6:42 AM PT re-based total of $29,198.84 counted the fingers, eyes and jaw ($1,143.66) twice; the corrected basis is $28,055.18.
- **Mass:** 112.42 kg (ESTIMATE), 12.42 kg over the 100 kg ceiling of Craig's 80-100 kg target. Sim at 112.42 kg (practice sets only): 5/5 verify checks, stand 19/19, flat 0/19, push 0/72 with the unchanged controller, same as B-lite; with the PR #51 re-tuned controller (RETUNE_BLITE) flat is 6/19, against 13/19 at 97.15 kg. Controller files not touched.
- **Needs Craig (design choices, not decided here):** keep or defer the later-phase girdle and neck-roll joints on the six-foot L (about 6.55 kg); the 18 V minimum vs the stepped-down 12 V finger and 6 V eye rails (recommended: keep the stepped-down rails, as the repo already does).
- For the fabricator: rating checks listed in the slot map section 6 (contactors, fuses, holders, XT90, disconnect, shunt, camera FOV, regulators, USB hub, reserve bank, regen clamp, PCM enclosure).

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 8:05 AM PT — Six-foot L B-lite (97.15 kg) walking re-tune to 19/19: per-joint servo gains sized to the B-lite load (Craig's go 7:25 AM PT)

- `sim/mujoco/six_foot_retune.py` (opt-in): new `kpg_<group>` / `kvr` tokens; `RETUNE_BLITE` now sizes each leg joint group's gains to its B-lite load instead of one uniform multiplier: net over the rho-scaled gains kp x4 / kv x6 on hip yaw, knee and both ankle axes, hip roll x2.6 / x3.9, hip pitch x2 / x3 (the B-lite hip pitch carries about 0.85x its rho-scaled walking torque, hip roll 1.4x, knee 1.3x); swing-leg inverse-dynamics feed-forward 0.5 (model-based, follows the heavier legs); trunk-roll posture gain 0.8. Torque cap at ref stall x rho kept.
- B-lite flat practice (ROBUST + TUNE): 19/19 (was 13/19; seed3, seed7, knee_x0.99, knee_x0.985, mass_+6pct and friction_x0.65 now pass); end tilt 0.5-2.6 deg. Neighbouring settings score 18-19/19. 628.5 kg RETUNE6 19/19 and small L 18/19 re-run unchanged. MuJoCo ESTIMATES; no held-out set.

No approved spec changed with this entry.

## 2026-12-12, 8:10 AM PT — Six-foot L mass-reduction pass (stock swaps, Craig's standing auto-pick rule)

- **Goal:** the all-slots-filled six-foot L budgeted 112.42 kg (ESTIMATE), over Craig's 80-100 kg target. Rule: stock first; every swap meets its slot's scaled requirement, re-checked at a 100 kg basis (Jade's call, for margin).
- **Applied (recommended stock picks):** torso pitch X15-450 → MyActuator X12-320; torso roll, ankle roll x2 and girdle elevation x2 RS04 → CubeMars AK80-64; shoulder roll x2 and neck tilt RS03 → RobStride RS06; neck roll RS03 → RobStride RS00; cover shell 1.5 → 1.0 mm (Jade's call for Craig's review). Swaps -7.05 kg, +$3,104.50.
- **Correction:** Victron Orion-Tr 48/12-30 is 1.8 kg each per datasheet (was ESTIMATE 1.3 kg): +1.06 kg. Shank tube wall 2.0 → 2.25 mm at the 100 kg basis: +0.09 kg.
- **Result:** 106.53 kg (ESTIMATE), 6.53 kg over the ceiling. Priced list $34,889.17 ($32,449.17 stock + $2,440.00 custom ESTIMATE), from $31,784.67. At this mass B-lite falls short at: ankle pitch X15-450 (need 283.7 / 146.9 N·m vs 450 / 145); shoulder pitch RS03 (need 63.4 / 14.7 N·m vs 60 / 20).
- **Sim (practice sets only, torque cap at ref stall x mass ratio):** 106.53 kg: 5/5 verify, stand 19/19, flat 0/19, push 0/72 with the unchanged controller; flat 6/19 with the PR #51 RETUNE_BLITE controller (13/19 at 97.15 kg, 6/19 at 112.42 kg) and 18/19 with the PR #54 per-joint gains (19/19 at 97.15 kg). Controller files not touched.
- **Needs Craig (design choice, not decided here):** to reach 100 kg, defer the later-phase shoulder girdle (4 joints) and neck roll (101.43 kg) and hold out the PCM until a measured thermal need sizes it (98.74 kg, flat 14/19 PR #51, 18/19 PR #54). Recommended: both. Alternative: 13S6P instead of the PCM step (99.12 kg, about 57 min walking).
- **For the fabricator:** AK80-64 input window vs 54.6 V (fallback RS04); mounting and CAN mix for X12-320, AK80-64, RS06, RS00; 1.0 mm shell stiffness; harness gauges; end fittings to the actuator flanges. Details: `docs/overview/FULLSIZE_MASS_BUDGET.md` section 9.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, 8:55 AM PT — Six-foot L: scenario C adopted; 18 V rail question settled (Craig's standing rule: always the recommended option)

- **Adopted (recommended option, section 9.3 of `docs/overview/FULLSIZE_MASS_BUDGET.md`):** scenario C. The later-phase shoulder girdle (S31 elevation x2, S32 protraction x2) and neck roll (S25) are deferred to later phase, and the PCM brick (S75) is left out until a measured thermal need sizes it. The slots stay in the slot map, marked "deferred to later phase", not deleted.
- **Mass:** 98.74 kg (ESTIMATE), 1.26 kg under the 100 kg ceiling of the 80-100 kg target (was 106.53 kg after the mass pass, 112.42 kg with all slots filled).
- **Priced parts list:** $31,565.37 = $29,705.37 stock list + $1,860.00 custom ESTIMATE; -$3,323.80 from $34,889.17. Slot counts: 193 total = 170 stock, 7 custom placeholders, 10 n/a under 13S, 6 deferred to later phase, 0 open.
- **Sim at 98.74 kg (practice sets only):** 5/5 verify, stand 19/19, flat 0/19 and push 0/72 with the unchanged controller; flat 14/19 with the PR #51 RETUNE_BLITE controller, 18/19 with the PR #54 per-joint gains. Controller files not touched.
- **18 V decision (recommended option, same rule):** keep the STS3215 finger and splay servos on the stepped-down 12 V rails and the STS3032 eye servos on the 6 V buck. The 18 V minimum is met at the 54.6 V pack.
- **For the fabricator:** the scenario C build drops the girdle and neck-roll actuators and the PCM; harness node counts drop by 5 CAN nodes (prices not reduced). Earlier fabricator items in section 9.5 stand, except the RS00 neck-roll mount (deferred).

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 10:50 AM PT — Six-foot L ankle clearance fix for scenario C (Craig's standing rule: always the recommended option)

The 133.7 mm walking overlap was measured with the RSU envelope (small-L J6248P cradles x k) on the 628.5 kg similarity model. The scenario C models (98.74 kg) had no ankle envelope. `sim/mujoco/six_foot_ankle_envelope.py` adds one at real part sizes: X15-450 166 x 69 mm, AK80-64 98 x 61.9 mm (+3 mm each), cranks, rods and lugs (ESTIMATE). The shapes are massless and contact-free, so the light-frame dynamics are unchanged. Clearance rule: 62.67 mm (20 mm x k). Controller: PR #54 RETUNE_BLITE, practice ROBUST + TUNE only (19 flat). All numbers are MuJoCo sim ESTIMATES; results in `sim/mujoco/results/six_foot_ankle_envelope.json`.

- **Before (motors on the inner face of the lower shank, symmetric heel lugs ±45 mm):** overlap 79.6 mm (gap -79.6 mm, motor to motor), flat 18/19.
- **Candidates:** moving the motors alone (X15-450 inline in the shank, AK80-64 on the outer face) leaves 17.3 mm, because the inner heel lug still sits inside the other foot's path. A wider stance with heel lugs at ±25 mm reaches 72.0 mm at +15 mm per side but flat drops to 17/19, and 79.1 mm at +25 mm per side drops it to 15/19. Rejected for the walking cost.
- **Pick (recommended: clears with margin, no walking cost, least mass):** ankle pitch X15-450 inline in the shank, centre 260 mm below the knee; ankle roll AK80-64 on the outer face of the shank, 230 mm below the knee; pitch rod lug 120 mm behind the ankle and 25 mm to the outer side of centre; roll rod lug on the outer side of the ankle (on the pitch axis, 90 mm out), roll crank about 0.6 x the lug lever. Walking gap: **83.2 mm** minimum on the passing runs, 75.5 mm including the failing run until it fell (rule 62.67 mm, margin +20.5 mm). Verify 5/5, stand 19/19, flat **18/19** (same as before; the fail is mass_+6pct, as in PR #57). Own-leg checks over the walking range all clear (thigh 131.9 mm, lugs 5.2 mm, motors to foot 69.4 mm).
- **Actuator load from the offset pitch lug (ESTIMATE, 98.74 kg basis):** the roll rod also carries 25/120 of the pitch torque. AK80-64 at 0.6:1: peak 79.2 of 120 N·m, continuous 41.5 of 48 N·m. X15-450 load is unchanged (263.2 / 136.2 N·m needed vs 450 / 145 N·m).
- **Mass and cost:** +0.09 kg (ESTIMATE, the longer heel post on both feet), giving 98.83 kg (ESTIMATE), under 100 kg. Stock $0.00. Custom: inside the existing ankle transmission ESTIMATES ($300.00 + $200.00), so the priced list stays $31,565.37.
- **Open (design):** the bare feet still overlap while walking (-49.4 mm, feet are not contacts in the sim). This is a step-width / foot-placement controller item, not an ankle part. At the extreme model ankle angles (pitch -30/+50, roll -35/+15 deg) the heel lug comes within -5.2 mm of the placeholder shank tube; the lower shank needs a taper there in detail design.
- **For the fabricator:** crank and rod-end sizes, the heel-post bracket, and checking rod-end loads (pitch rod up to about 2.2 kN, roll rod up to about 1.5 kN, ESTIMATE).

No approved spec of the small-scale sizes changed with this entry.


## 2026-12-12, about 4:35 PM PT — Six-foot L lower-shank taper, ankle linkage and PCM estimate, scenario C (Craig's standing rule: always the recommended option)

Craig asked (voice, about 4:10 PM PT) for the next mechanical work: the lower-shank taper, the rod ends and linkage for the PR #58 ankle mounts, and the PCM brick (S75). Design picks only, stock first; nothing is ordered and nobody is contacted. Code: `sim/mujoco/six_foot_shank_taper.py`; results: `sim/mujoco/results/six_foot_shank_taper.json`; detail: `docs/overview/FULLSIZE_MASS_BUDGET.md` section 11. Practice sim sets only (ROBUST + TUNE, 19 flat), PR #54 gains, controller files not touched; no held-out set was used. All numbers are ESTIMATES unless sourced.

- **Taper (pick):** CF tubes 2 x 45 x 2.25 mm from the knee fitting to 170 mm below the knee (unchanged); 7075-T6 motor cradle 170-335 mm (two 5 mm cheek plates either side of the X15-450, 89.6 x 87.0 mm); 7075-T6 closed box, 3 mm wall, tapering from 76.0 x 80.0 mm at 335 mm to 56.0 x 58.0 mm at 430 mm; yoke around the ankle pitch bearings. Von Mises SF on yield at the sim peaks: cradle 3.04, taper box 7.26-9.70; CF tubes 3.47; ankle deflection 2.92 mm vs the 4.48 mm rule.
- **Motor move (part of the pick):** the PR #58 "-5.2 mm" was the heel lug against the X15-450 at full plantarflexion, not the shank. The X15-450 moves from 260 to 245 mm below the knee and 20 mm to the outer side: lug to motor +8.3 mm, lug to shank +6.7 mm over the full ankle range.
- **Linkage (stock first):** 8 x Aurora CW-M10 rod ends ($24.39, motion.com; 22.75 kN ultimate radial static), 4 rods cut from one M10 class 8.8 1 m rod ($15.20), 8 x 10 x 12 mm M8 shoulder screws ($3.10), M10 DIN 439 jam nuts (100-pack $22.08): +$257.20 stock. Cranks custom 7075-T6: pitch 120 mm (1:1), roll 54 mm (0.6:1). Sim peak rod loads (actuator-limited): pitch 3.88 kN, roll 2.48 kN (PR #58 had 2.2 / 1.5 kN from the required torque). Margins: rod ends SF 5.87 / 9.19; rod buckling SF 2.96 / 3.69 (full centres, conservative); cranks SF 2.22 / 2.03 on yield.
- **Mass and cost:** **99.96 kg (ESTIMATE)**, +1.13 kg from 98.83 kg, 0.04 kg under the 100 kg ceiling; the sim model now carries the design masses. Priced list **$31,822.57** ($29,962.57 stock + $1,860.00 custom ESTIMATE), +$257.20 from $31,565.37; the S05 / S06 custom ESTIMATES are kept for the cranks and brackets.
- **Sim at 99.96 kg:** verify 5/5, stand 19/19, **flat 18/19** (fail seed4). Leg-to-leg envelope gap 73.9 mm on the passing runs (rule 62.67 mm; was 83.2 mm). Same geometry at the old masses: 18/19 and 86.3 mm, so the drop comes from the heavier legs changing the gait, not the geometry. Foot-to-foot gap -44.6 mm (was -49.4 mm): still a foot-placement controller item, not fixed here.
- **PCM (S75), thermal ESTIMATE:** torso heat 79.4 W standing, 103.2 W walking; one-lump skin model with the torso's thermal mass: no trip (39 °C inner skin) within the 30 min session at 20 or 25 °C rooms. A need appears only in warm rooms (walking 0.27 kg at 30 °C, 0.73 kg at 35 °C). **Not slotted**; S75 stays deferred, and the real bench measurement is logged for the fabricator.
- **New flag (design, not decided here):** the sim walking duty on the torso-mounted RS03s (shoulder pitch RMS 37.8-39.6 N.m, hip yaw 25.9-26.4 N.m) is above the RS03's 20 N.m continuous rating; it is an arm / hip-yaw duty or actuator-pick item, not a PCM item.
- **Mass margin:** 0.04 kg under the ceiling. Any later addition needs a trim elsewhere.
- **For the fabricator:** X15-450 output flange and the crank hub; cradle bolting and the AK80-64 standoff; ankle pitch bearings; rod-end thread engagement and jam-nut torque; real part masses; heel post and lug brackets; the torso heat bench measurement (30 min walking session at a known room temperature, PCM out).

No approved spec of the small-scale sizes changed with this entry.


## 2026-12-12, about 5:20 PM PT — Six-foot L decoupled from the small-scale files, D1–D4 (Craig's go, 4:39 PM PT; recommended options)

Craig approved decoupling the active six-foot L code, tests and data from the small-scale files so they can be retired later. **Nothing small-scale was moved, retired or changed.** Options taken (recommended): decouple now, keep the walking controller (`sim/mujoco` w3 / w4 / dcm_walk / eval_sets8 and the rest of its closure) as a shared core, keep the small-L k = 1 controller regression check, drop the RSU 628.5 kg measurement path (D5; stopped, see below), leave the bench docs and the README headline scale untouched.

- **D1 (PR #60):** `sim/unit1_L_fullsize_6ft_base.json`, a frozen small-L base snapshot copied from `sim/variants.py` at 0ccfcc0; `test/sim/test_unit1_L_fullsize_6ft.py` checks against it and no longer imports `sim/variants.py`.
- **D2 (this entry):** `sim/unit1_L_fullsize_6ft.json` provenance strings now name the frozen snapshot instead of `sim/variants.py`, `sim/actuator_sizing_literal.py`, `bom/power_6s.py` and `sim/custom_model.json`. Every number and non-string field is byte-for-byte the same value (checked field by field).
- **D3 (PR #61):** `sim/mujoco/models/small_L_pass8/` is a byte-identical repo copy of the small-L pass-8 clrfull root. It is the default source of `sim/mujoco/six_foot_retune.py` build() and of the k = 1 regression.
- **D4 (PR #62):** `sim/mujoco/models/six_foot_L_scenarioC/` is a byte-identical repo copy of the scenario C light-frame root. It is the default SRC_ROOT of `sim/mujoco/six_foot_ankle_envelope.py` build; the PR #58 pick and the PR #59 taper models rebuild byte-identically from it.
- **Sim check (practice sets only, eval_sets8 ROBUST + TUNE; no held-out set run):** per-run identical to the committed results. Scenario C: verify 5/5, stand 19/19, flat 18/19, 98.74 kg sim mass. Shank taper: verify 5/5, stand 19/19, flat 18/19, 99.96 kg. Small-L k = 1 regression: 18/19 on the built root.
- **D5 stopped, not landed:** dropping the RSU gap probe from `sim/mujoco/six_foot_retune.py` (static ghost shapes kept, so built models stay byte-identical, checked at k = 1 and k = 1830/584) leaves the six-foot scenario C and taper results alone (their roots carry no RSU shapes), but it changes the small-L k = 1 regression: still 18/19 with the same pass/fail per run, but clear_mm moves by 0.1 mm in 6 of 19 runs (the probe's mid-step kinematics refresh feeds the stage-clearance reading). Under the "identical per run" rule it stopped there. The six-foot path still imports `rsu_ankle` for that probe; the D7 guard test will list it as the one known pending edge. Craig's call: accept the 0.1 mm shift and land D5, or keep the probe.
- **Jade's call for Craig's review:** the committed model files match the `sim/mujoco/.gitignore` pattern `unit1_*.xml` / `unit1_*.meta.json` (meant for generated models). They are tracked, so git and CI see them, but a local `git status` does not show them as new.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 6:05 PM PT — Six-foot L mass-reduction stack + ankle roll RS04 (Craig approved the recommended stack)

Craig approved the recommended stock-first stack of the mass-reduction card on the voice call (about 5 PM PT) and, at 5:13 PM PT, added the ankle roll AK80-64 to RobStride RS04 swap. Applied under his standing rules of 5:43 PM PT (no part over its continuous rating) and 5:54 PM PT (no stock part that only partially meets its requirement), stock first. Design picks only; nothing is ordered and nobody is contacted. Code: `sim/mujoco/six_foot_mass92.py`; results: `sim/mujoco/results/six_foot_mass92.json`; detail: `docs/overview/FULLSIZE_MASS_BUDGET.md` section 12. Practice sim sets only (ROBUST + TUNE, 19 flat); no held-out set was used; six_foot_retune.py not changed. All numbers are ESTIMATES unless sourced.

- **Applied:** shell basis 1.0 to 1.25 mm with 65 mm rib bays (+0.70 kg; rib mass not counted); B6 pack 13S6P Molicel P50B (-2.22 kg); F2 pocketing of the 7075 fittings and hip / shoulder brackets at an ASSUMED 25 % (-1.64 kg); S06 ankle roll RS04 (+1.21 kg, -$1,469.80).
- **Torso longerons (F1) on a stock tube:** no stock carbon tube reaches the card's 55 x 1.0 mm (that wall would need a custom roll-wrap), so the longerons are the stock Rock West 46414-IM INFINITube, 50.8 ID x 53.3 OD, 1.26 mm wall, 0.342 kg/m, EI/E 69,694 mm^4 (need 56,121), 2 x 74 in for $737.98: -0.40 kg.
- **Hand rails (E1) as custom placeholders (no full stock match):** the requirement is 20 STS3215 per hand x 2.7 A stall = 54 A at 12 V per hand (the repo states no duty or diversity). The SD-350C-12 (27.5 A) and the Orion-Tr (30 A) meet only part of it, so both positions are custom 12 V 54 A (648 W) converters, 2.16 kg each (ESTIMATE, at the SD-350C-12's listed power density), unpriced: +0.76 kg vs the Orion-Tr pair.
- **Not applied, A1 hip roll X12-320:** in the sim at 93.53 kg its RMS was 130.7 N·m against 85 N·m continuous (1.54 x); the hip roll gain could not close it (0.55 / 0.65 / 0.80 gave 128.2 / 130.7 / 132.9 N·m). The X15-450 stays (+2.40 kg, +$850.00 vs the card).
- **Mass and cost:** **98.37 kg (ESTIMATE)**, -1.59 kg from 99.96 kg, 1.63 kg under the 100 kg ceiling. Per leg below the hip 15.34 to 15.76 kg. Priced list **$30,676.89** (-$1,145.68).
- **Sim at 98.37 kg:** verify 5/5, stand 19/19, flat 16/19 with the PR #54 gains (fail knee_x0.99, seed7, mass_+4pct; seed4 passes; a regression from PR #59's 18/19), **19/19 with only the hip roll gain at 0.55** (recommended for this design; opt-in through the module, six_foot_retune.py not changed; fail none; seed4 passes); envelope gap 71.4 mm on the passing runs at gain 0.55 (63.4 mm with the PR #54 gains; rule 62.67 mm; PR #59 73.9 mm), bare foot gap -53.6 mm (-65.9 mm; PR #59 -44.6 mm). hip roll X15-450 RMS 136.1 N·m mean / 149.4 worst run vs 145 N·m continuous with the PR #54 gains (worst run over the rating), 133.3 / 142.4 N·m with the hip roll gain at 0.55 (8.1 % / 1.8 % margin); ankle roll RS04 joint RMS 55.5 N·m (max 59.0), motor side through the 0.6:1 crank 33.3 N·m (max 35.4) vs 40 N·m continuous (16.8 % margin).
- **Ankle roll RS04:** packaging at the AK80-64 position fits (thigh 40.7 mm, foot and lugs 57.9 mm, X15-450 5.6 mm); the standoff is for the fabricator. **The AK80-64 54.6 V sub-rail is no longer needed for ankle roll** (RS04 15-60 V); S30 torso roll is still an AK80-64, so its 52 V limit stays open; no sub-rail is added.
- **Flag, analysis only:** RS03 hip yaw RMS 25.1-25.4 N·m (max 26.9), shoulder pitch 37.6-39.3 N·m (max 39.6) vs 20 N·m rated; copper about 444 W for the four; unchanged by this stack.
- **For the fabricator:** custom 54 A hand-rail converters; RS04 standoff and crank hub; longeron end fittings for the 53.3 mm tube; P50B pack build; F2 pocketing CAD; shell ribs; real part masses.

No approved spec of the small-scale sizes changed with this entry.


## 2026-12-12, about 6:05 PM PT — Six-foot L flat seed4 fall: minimal controller-parameter fix (scenario C 99.96 kg)

Craig asked (voice, about 5:06 PM PT) for the minimal change that gets the PR #59 taper model to flat 19/19 without adding mass; a controller parameter may land, a design change is proposal only. Practice sets only (eval_sets8 ROBUST + TUNE 19 flat runs, the 19-run stand set, verify); no held-out set was run or read. MuJoCo ESTIMATES. Results: `sim/mujoco/results/six_foot_seed4_fix.json`.

- **Diagnosis (measured):** seed4 and seed1 match until about 2.75 s; seed4's CoM drifts about 0.1 m to +y and the capture-point step adjustment shifts this and every later footstep, so the left target width reached 0.41-0.51 m (nominal 0.35 m). A short, wide catch step at 4.32 s starts a roll that ends in a fall to the right (about 39 deg roll, 11 deg back) at 6.42 s. No leg-to-leg contact; torque saturation equal to the passing seed1. Inference: a knife-edge margin (the one failing run moves with mass: mass_+6pct at 98.74 kg, seed4 at 99.96 kg), not a taper or linkage fault.
- **Pick (landed, opt-in):** `six_foot_retune.RETUNE_C100 = RETUNE_BLITE + '+P:step_gain=0.7212140482418613'`: one parameter, step_gain 0.801349 -> 0.721214 (x0.90). Flat **19/19** (was 18/19), no regression, mean speed 0.7311 m/s (was 0.7342 on the 18 passing runs, -0.4 %); stand 19/19; verify 5/5. All robustness variants in the set (mass +3/+4/+6 %, friction x0.7/0.65/0.55, knee x0.985-1.015, seed10 mass+friction) pass. Neighbours: x0.85 19/19, x0.80 18/19, x1.00 18/19. Same per-run result on main 99d0a52. RETUNE_BLITE and every recorded result stay unchanged.
- **Other candidates (99.96 kg flat):** step_lim lateral 0.02 19/19 (0.7193 m/s), 0.0225 19/19 (0.7345), 0.0175 and 0.025 18/19; step_gain x0.85 19/19 (0.7227); knee_nom 32 18/19; posture roll 1.2 18/19; k_ank_roll x0.5 17/19, x2 16/19; ankle-roll stabilizer 1.0 rad/m 17/19; freeze 0.4 11/19. Nearly every candidate passes seed4 alone, so only full batteries count.
- **JAD-159 edge step-width floor (wfloor 0.9 on the first and last 2 footsteps):** 19/19 at 99.96 kg (0.7372 m/s) and fixes the bare foot crossing (-44.6 -> +20.8 mm), but it needs a code change in `_floor_steps` (not a parameter) and regresses knee_x1.01 / knee_x0.985 on the 93.53 kg build. Not landed; no conflicting change was landed.
- **92 kg builds of JAD-163 (checks only):** 92.32 kg: baseline 18/19, pick 19/19. 93.53 kg: baseline 18/19 (mass_+6pct), pick 18/19 (friction_x0.55 fails, mass_+6pct passes). JAD-163 should re-check the pick on its final build.
- **Open (Craig, design, not decided here):** the bare foot crossing stays a controller / foot-placement item; the step_gain pick does not change it.

No approved spec of the small-scale sizes changed with this entry.


## 2026-12-12, about 6:00 PM PT — Six-foot L decoupling, D6 and D7 (Craig's go, 4:39 PM PT; recommended options)

Continues the decoupling logged above (D1–D4). **Nothing small-scale was moved, retired or changed.** The bench docs and the README headline scale are untouched.

- **D6 (PR #64):** `docs/overview/FULLSIZE_SMALL_L_REFERENCE.md` is a new frozen, verbatim copy of the small-L sections that the six-foot L slot map cited (small-L servo list, scale lock table, articulation summary, spine, neck/head/girdle and hands/wrists pages). `docs/mechanical/SLOT_MAP_6FT_L.md` now cites that copy instead of `docs/build/FAB_GUIDE.md`, `docs/parts/BOM.md`, `docs/overview/SCALE.md` and the `docs/articulation/` pages. Docs only; no code or sim change.
- **D7 (this entry):** new guard `test/sim/test_six_foot_decoupled.py`. It checks that the import closure of `sim/mujoco/six_foot_retune.py`, `sim/mujoco/six_foot_ankle_envelope.py` and `sim/mujoco/six_foot_shank_taper.py` (including the shared walking-controller core) imports no small-scale module and runs no bom script, that the six-foot data, code and docs cite no retire-candidate path, and that the two repo model roots (`sim/mujoco/models/small_L_pass8/` and `sim/mujoco/models/six_foot_L_scenarioC/`) exist. The docstring of `test/sim/test_unit1_L_fullsize_6ft.py` no longer names the small-scale variants module.
- **Remaining edge:** `sim/mujoco/six_foot_retune.py` still imports `sim/mujoco/rsu_ankle.py` for the RSU 628.5 kg gap probe, because D5 was stopped (see above). The guard lists this one edge as pending and checks that no other module uses it.
- **Checks:** pytest `test/` locally for D6 and D7 (repo, mechanical and six-foot tests pass). No sim rerun was needed: D6 and D7 change only docs and tests.

No approved spec of the small-scale sizes changed with this entry.


## 2026-12-12, about 6:50 PM PT — Repo cleanup phase 1: stale branch records and model-file .gitignore exception (Craig approved 6:45 PM PT)

Craig approved the repo cleanup plan at 6:45 PM PT, including rewriting the README headline to the six-foot build. This entry covers phase 1 only. Phase 2 (README headline rewrite, doc refresh, retiring README-only files) waits until the girdle + neck PR and the staged part picks land.

- **D7c landed:** PR #70 (`six-foot-decouple-d7c-2026-12-12`) merged as `926ac31` at 6:48 PM PT.
- **Superseded PRs:** #66 (superseded by PR #68, `4f1fcdc`), #67 and #69 (superseded by D7c, PR #70, `926ac31`) are to be closed without merging, each with a comment naming what superseded it.
- **Stale branch records:** `retired/branches/` gains one patch each for `six-foot-seed4-stepgain-2026-12-12`, `six-foot-decouple-d7-2026-12-12`, `six-foot-decouple-d7b-2026-12-12`, `fullsize-mass-pass-2026-12-12`, `ankle-retune-merge-2026-12-12` and `auto-opt-ankle-2026-12-12`, with an index table in `retired/README.md`. Each patch reproduces its branch tip's tree with `git am` on the recorded base (checked). These six branches are to be deleted after their patches are on main. `six-foot-decouple-d7c-2026-12-12` is not part of this and is left alone.
- **Model files:** `sim/mujoco/.gitignore` ignored `unit1_*.xml` and `unit1_*.meta.json`, which also matched the four committed model files under `sim/mujoco/models/`. Two exception lines (`!models/**/unit1_*.xml`, `!models/**/unit1_*.meta.json`) stop that; `git ls-files -ci --exclude-standard` now lists none. The files themselves are unchanged.
- **Checks:** pytest `test/` locally. No sim run; no design value changed.
- **Append-only check:** this entry is appended after the main `926ac31` bytes of this file (582305 bytes, sha256 `184e817f551432d6519727055d5a02e42b1c434c371ffc9d8698bf691f14e22f`).

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 6:35 PM PT — Six-foot L shoulder girdle + neck roll reinstated, with the carbon/foam sandwich shell (Craig approved)

Craig approved reinstating the deferred shoulder girdle (S31 elevation x2, S32 protraction x2) and neck roll (S25) on the voice call (6:00 PM PT). **The reinstatement is funded by the $1,469.80 saved by the ankle roll RS04 swap**, and it follows the **lighter-wins rule** (Craig, 2026-12-12 5:13 PM PT: as lighter parts become available, prefer the lighter option when it meets the requirement, even if it costs more) on top of stock first. **Mass target (Craig, 2026-12-12 6:16 PM PT): now "around 100 kg, slightly over OK"** (was 80-100 kg). At 6:30 PM PT he chose the carbon/foam sandwich shell to bring the mass back toward 100 kg; no torso roll or foot load cell cut, no other design change. Design picks only; nothing is ordered and nobody is contacted. Code: `sim/mujoco/six_foot_girdle_neck.py`; results: `sim/mujoco/results/six_foot_girdle_neck.json`; detail: `docs/overview/FULLSIZE_MASS_BUDGET.md` section 13 and `docs/mechanical/SLOT_MAP_6FT_L.md`. Practice sim sets only (ROBUST + TUNE, 19 flat); no held-out set was used; six_foot_retune.py not changed. All numbers are ESTIMATES unless sourced.

- **S31 elevation: RobStride RS04 x2** (120 / 40 N·m, 200 rpm, 1.42 kg, 15-60 V, $255.00 each) at the servo, need 79.5 / 15.9 N·m at the servo, 34 rpm: margins 1.51 / 2.52 / 5.9 x. **Why not the lighter AK80-64** (0.85 kg, $989.90): its driver maximum is 52 V against the 54.6 V full-charge bus (fabricator check), so it does not meet the requirement and lighter-wins does not apply; allowing it would have saved 1.21 kg for the pair and cost +$1,469.80.
- **S31 stage: custom 3:1 stage + spring, custom placeholder (no stock match)**, 0.35 kg and $250.00 per side (ESTIMATE; 2 x 0.35 x 1.06 = 0.74 kg with fasteners), sized to the 79.5 N·m class and as light as the requirement allows (Craig, 5:52 PM PT).
- **S32 protraction: RobStride RS03 x2** (60 / 20 N·m, 200 rpm, 0.88 kg, $225.00 each), need about 54.6 / 10.9 N·m, 25 rpm: margins 1.10 / 1.83 / 8.0 x. No lighter part meets it (CubeMars AK60-39 0.75 kg is rated 48 V with no 60 V maximum published; RS06 peaks at 36 N·m).
- **S25 neck roll: RobStride RS00** (14 / 5 N·m, 315 rpm, 0.31 kg, 24-60 V, $125.00), need 6.1 / 2.0 N·m, 62.7 rpm: margins 2.3 / 2.5 / 5.0 x (RS05 peaks at 5.5 N·m).
- **Mass:** 98.37 kg to 104.68 kg (+6.31: S31 +3.75, S32 +1.87, S25 +0.33, wiring +0.36), then the sandwich shell -1.91 kg (card C4, ESTIMATE, ribs not counted) to **102.77 kg (226.6 lb)**, 2.77 kg over 100 kg and inside "around 100 kg, slightly over OK".
- **Cost:** +$1,585.00 ($1,085.00 stock + $500.00 custom ESTIMATE) to **$32,261.89**: $115.20 more than the RS04 saving, +$696.52 on the $31,565.37 scenario C baseline; the sandwich shell is unpriced (TBD). Counts now 173 stock, 9 custom placeholders, 10 n/a, 1 deferred (S75), 0 open.
- **Sim at 102.77 kg (primary: PR #68 setting RETUNE_C100; secondary: hip roll gain 0.55):** verify 5/5, stand 19/19 (max end tilt 2.68 deg), flat 17/19 with the PR #68 setting (RETUNE_C100, step_gain 0.721214; fails: seed4, seed8; seed4 FAILS) and flat 17/19 with the hip roll gain at 0.55 (fails: seed7, knee_x1.015; seed4 passes). Without the shell swap (104.68 kg): flat 13/19 (hip roll 0.55).
- **Open (walking regression, not tuned here):** the five joints net add 4.40 kg (102.77 kg vs 98.37 kg) and flat drops from 19/19 to 17/19 under both settings (the failing runs move: seed4 and seed8 with the PR #68 step_gain, seed7 and knee_x1.015 with hip roll 0.55); the instruction was no gain tuning beyond the new joints. A re-tune or a lighter girdle (for example the S30 / load cell trims) is a follow-up for Craig; a design choice, not decided here.
- **Flag, unchanged:** RS03 hip yaw and shoulder pitch run above their 20 N·m rating in the sim; S30 torso roll is still an AK80-64 at the 52 V driver limit.
- **For the fabricator:** custom 3:1 stages and springs; chest packaging; mounting and CAN addressing; sandwich shell layup, impact and thermal check; real part masses.

No approved spec of the small-scale sizes changed with this entry.


## 2026-12-12, about 6:50 PM PT — Six-foot L decoupling D5: RSU 628.5 kg gap probe dropped (Craig approved, 6:32 PM PT)

Craig approved landing D5 and accepted the 0.1 mm clear_mm shift it causes in 6 of 19 small-L k = 1 regression runs. **Nothing small-scale was moved, retired or changed.**

- **D5 (this entry):** `sim/mujoco/six_foot_retune.py` no longer imports `sim/mujoco/rsu_ankle.py`. The RSU 628.5 kg leg-to-leg gap probe (RsuProbe, the rsu_gap_mm and rsu_gap_small_mm result fields) is removed; the scenario C ankle envelope (`sim/mujoco/six_foot_ankle_envelope.py`, PR #58) replaced it. The six massless, contact-free RSU ghost shapes that build() adds are now frozen copies of the small-L shapes at the neutral ankle pose, so built models stay byte-identical (checked at k = 1 and k = 1830/584).
- **Accepted change:** in the small-L k = 1 regression, clear_mm moves by 0.1 mm in 6 of 19 runs (seed0, friction_x0.7, seed9, mass_+4pct, mass_+6pct, friction_x0.65); pass/fail stays 18/19 with the same per-run result. The likely cause is the probe's mid-step mj_kinematics call, which fed the clearance reading. The scenario C and shank taper roots carry no xclr geoms.
- **D7 guard updated:** the pending edge in `test/sim/test_six_foot_decoupled.py` is removed (PENDING is empty), and its `test/README.md` row says so. D7 landed as PR #70.
- Practice sets only (eval_sets8 ROBUST + TUNE); no held-out set run.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 7:25 PM PT — Six-foot L heel extension 30 / 40 / 50 mm: no variant fixes uphill walking (Craig approved the try at 6:54 PM PT)

Craig approved lengthening the six-foot L heel by 30-50 mm so it can walk uphill (6:54 PM PT). The surface pass had uphill 2 / 3 / 5 deg walking at 0/5 (backward fall about 1 s after the gravity tilt; standing holds) with the heel plate only 55.6 mm behind the ankle (about 3 deg of lean at about 1 m CoM height). Tested on the PR #65 98.37 kg model with the PR #68 controller setting (step_gain 0.7212140482418613), practice sets only (19 flat runs, 5 seeds per slope; no held-out set run or read), MuJoCo ESTIMATES. Code `sim/mujoco/six_foot_heel_ext.py`; results `sim/mujoco/results/six_foot_heel_ext.json`. **Nothing in the model, slot map or mass budget changed: no extension is picked.**

- **Variants:** rear edge of the foot plate, heel pad and heel sole boxes back by d on both feet; toe, ankle position and everything else unchanged. Added mass from the budget's foot frame areal density (1.100 kg over 221.1 x 195.6 mm = 25.43 kg/m2) plus covers and 6 % fasteners (ESTIMATE, on the heavy side): +0.450 kg (30 mm), +0.600 kg (40 mm), +0.750 kg (50 mm) for the pair; 98.82 / 98.97 / 99.12 kg. The flat rear contact (heelmid sole box) is 22.4 mm behind the ankle today, so the variants reach 52 / 62 / 72 mm.
- **Results (walking passes; 0 / 30 / 40 / 50 mm):** flat 19/19, 19/19, 18/19 (knee_x0.99 fails), 19/19; stand 19/19 and verify 5/5 for all. Uphill 2 deg 0/5, 0/5, 1/5, 1/5; uphill 3, 5 and 8 deg 0/5 for every variant (backward falls about 2-6 s after the tilt starts, as at 0 mm; one 8.3 s at 50 mm). Downhill 2 deg 3/5, 3/5, 1/5, 1/5; downhill 3 deg 1/5, 0/5, 0/5, 0/5; downhill 5 deg 0/5 for all. The 1/5 uphill gain at 40 / 50 mm on 2 deg is not a clear improvement and the downhill results get worse.
- **Clearances:** minimum ankle-envelope gap to the other leg on the 19 flat runs 81.4 / 63.5 / 68.8 / 52.5 mm (rule 62.67 mm): 50 mm breaks the rule and 30 mm clears it by 0.8 mm (the longer heel changes the gait and the foot placement). Heel vs the own shank: no change from 0 mm (the existing overlap of the plate envelope with the yoke and the roll-rod envelope is the same at every length). Heel vs the pitch-rod envelope: 19.2 mm clear at 0 mm over the full ankle range, 10.8 / 20.8 / 30.8 mm of overlap at 30 / 40 / 50 mm in the extreme poses; in the walking range (-25 to +25 deg pitch) 17.4 / 7.4 mm clear at 30 / 40 mm and 2.6 mm overlap at 50 mm. The heel lug sits 120 mm behind the ankle, so the longer heel also shortens the lug cantilever (TBD-FP3).
- **Trunk-lean probe (information only, not a pick):** constant forward trunk lean equal to the slope angle (2 / 3 / 5 deg), no other change: 0 mm 0/5 on every slope; 50 mm 2/5 on 2 deg and 0/5 on 3 and 5 deg; the fall comes about 0.5-1 s later at best.
- **Conclusion:** the heel plate is not the limit. Uphill needs the controller to know the slope: a slope estimate (pelvis or foot-plane tilt) fed to the step planner (CoM and step offsets, step length) plus a trunk and ankle lean; the heel length can be re-checked after that. Recommendation: keep the 55.6 mm heel (lighter wins), add no mass for it, and take a slope-aware planner as the next uphill item (as the stair planner in the surface pass).
- **Open (not decided here):** downhill and rough floors are the same controller item; the foot-crossing flag is unchanged.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, 7:41 PM PT — Six-foot L S63 hand-rail converters: QBE4120N060N76 on custom carrier adopted conditionally, pending the bench cooling test (Craig decided)

Craig decided at 7:41 PM PT to adopt the NetPower **QBE4120N060N76** 12 V 60 A quarter-brick DC-DC converter on a custom carrier board as the S63 hand-rail pick, **contingent on the bench cooling test passing**. If it passes, the two replace the two custom 12 V 54 A converter placeholders (2.16 kg each, ESTIMATE). If it fails, the current setup (the placeholders) stays and the reason is logged. The bench test is for the fabricator and cannot run tonight. Design pick only; nothing is ordered and nobody is contacted. Local record only: not pushed, no PR, not merged. The sim model mass is not changed.

- **Match status:** partial match to the S63 requirement, not a full match. Meets: 36-75 V input against the 13S P50B 39.0-54.6 V pack, 12 V 60 A against 8 A continuous / 54 A peak, isolation. Short or unproven: output OVP 13.5-16.5 V above the STS3215 14 V max (external 60 A-class OVP needed); no trim on this ordering code; no remote-sense pins; sealed-pod cooling unproven (datasheet derating curves are airflow only; about 26 A at 55 C ambient with no airflow, read off the graph, ESTIMATE); negative-logic enable defaults OFF and needs a level interface for the 3.3 V MCU.
- **Bench cooling pass criteria (for the fabricator):** on the intended pod-wall or spreader mount, at the sealed-pod ambient (tested at 25 C and at a 45 C estimated pod ambient): (1) sustained 8 A continuous to steady state with the baseplate at or below 100 C; (2) 54 A peak held for the real hand-rail peak duration and duty with the baseplate at or below 100 C (the repo states no duty; until it does, the assumed <= 2 s at 54 A, 10 % duty from the power board spec is used), and the longest 54 A hold that keeps the baseplate at or below 100 C is recorded; (3) the external output OVP keeps the hand rail at or below 13.8 V. **Baseplate temperature limit: 100 C continuous** (datasheet).
- **Fallback:** if any criterion fails, keep the current two 2.16 kg custom converter placeholders and log why.
- **Projected if adopted (ESTIMATE):** mass 102.77 kg to **98.54 kg (217.2 lb)**, -4.23 kg (2 x (0.165 - 2.16) kg x 1.06 fasteners); 98.46 kg if mounted straight on the pod wall. Cost $32,261.89 to **about $32,672-32,942**, +$410-680 for the pair (ESTIMATE; placeholders unpriced). The part-picks job will also change the design mass.
- **Docs:** `docs/mechanical/SLOT_MAP_6FT_L.md` S63 row and status note; `docs/overview/FULLSIZE_MASS_BUDGET.md` section 14 (conditional line).

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 8:30 PM PT — Six-foot L optimization-scan items applied (Craig approved the recommended items)

Craig approved applying the recommended items of the six-foot L optimization scan (voice call, about 5:16 PM PT); refinements at 5:18, 5:22, 5:43, 5:48, 5:54, 5:56, 6:01, 6:16, 6:31, 7:36 and 8:12 PM PT; Craig's go to push 8:27 PM PT. Design picks only; nothing is ordered and nobody is contacted. Code: `sim/mujoco/six_foot_optapply.py`; results: `sim/mujoco/results/six_foot_optapply.json`; detail: `docs/overview/FULLSIZE_MASS_BUDGET.md` section 14 and `docs/mechanical/SLOT_MAP_6FT_L.md`. Sim basis: the PR #72 model (main 1fd128a, 102.77 kg, $32,261.89, flat 17/19 with the PR #68 setting; the later main commits changed docs only for this model); docs applied on main 1aff76e. Practice sim sets only (ROBUST + TUNE, 19 flat); no held-out set; six_foot_retune.py not changed. All numbers are ESTIMATES.

**Standing rules recorded (Craig, 2026-12-12):** (1) *Lighter wins* (5:13 PM PT; restated 5:22 PM PT): as lighter parts become available on the market or in stock, always prefer the lighter option when it meets the requirement, even if it costs more. Applies to all future picks and re-evaluations of already-slotted parts (set by Craig 2026-12-12). (2) *Partial-match rule* (5:54 PM PT): a stock part that only partially or conditionally meets the requirement is never slotted; the slot is a custom placeholder sized to the full requirement, as light as the requirement allows, labelled "custom placeholder (no full stock match)". Both sit in the slot map next to the stock-first build rule.

**Decision log (item, yes / no, reason):**
- **#1 RS03 hip yaw / shoulder pitch over 20 N·m: yes, fallback landed on hip yaw only.** Main: hip yaw 25.6 / 26.2 N·m RMS, shoulder pitch 38.9 / 37.2. Retune tried first (arm swing 6 deg, elbow 10 deg, shoulder pitch kp x0.25, hip yaw kp x0.35): shoulder pitch 19.2 / 18.8 but hip yaw stays 24.8 and flat falls to 16/19 (14/19 and 8/19 with the RS04 hip yaw), so the retune fails and is not landed. RS04 on hip yaw (+1.14 kg, +$60.00): sim demand 35.0 / 36.8 N·m RMS (the RS03's 60 N·m cap was clipping it), worst run 39.9 vs 40 continuous: **flag, no margin**. Shoulder pitch stays RS03 at 39.3 / 37.6: **open, needs Craig** (RS04 would add +1.14 kg and $60.00).
- **#3 Jetson power cap: yes.** 25 W reference mode in the firmware notes and the thermal model; the modelled 25.0 W does not change, it is now a bound.
- **#4 foot load cells: yes.** Dropped from the parts list, -0.212 kg, -$281.88; the sim contact sensing is unchanged.
- **#7 PCM brick: no, kept out (S75 stays deferred).** After the Jetson cap and the finger fix the walking torso heat is 94.4 W (was 103.2): no trip in 30 minutes at 20-25 C, PCM only 0.20 kg at 30 C and 0.65 kg at 35 C.
- **#8 18 V rail: no change.** The 18 V minimum is met at the 54.6 V pack; the STS3215 fingers stay on the stepped-down 12 V rails and the STS3032 eyes on the 6 V buck (the 8:54 AM PT recommended decision).
- **#9 finger idle current: yes.** 30 mA (Feetech STS3215 datasheet) instead of the 50 mA ESTIMATE in the heat model: -8.8 W walking base heat with the conversion loss.
- **#10 K3 contactor: no.** The Gigavac GV200MAB-1 is +0.265 kg heavier and saves only $24.70; lighter wins keeps the Kilovac EV100AAANA unless repo data shows it fails the current / breaking requirement, and none does (fabricator check).
- **#11 harness lines: yes.** Parts list corrected to the fabricator gauges and realistic lengths (3/0 AWG main bus, 8 / 10 / 12 AWG leg trunks, 16 AWG node leads), -$229.31; the wiring mass is a budget lump and was not recomputed from the list.
- **#12-#15 (merge hand rails, main-bus margin, X15 speed margin, stock knee gas spring): no, parked for the fabricator**, each needs a bench measurement or a part check the repo cannot supply (see the slot map fabricator section).
- **S21 / S22 wrists x4: yes.** RobStride RS05 (5.5 / 1.8 N·m) is short of the 5.95 / 1.99 N·m need (partial match, never slotted); the full stock match RS00 (14 / 5 N·m, 315 rpm, 0.310 kg, 24-60 V) is in stock (buildability audit): +0.505 kg with fasteners, +$60.00 (repo list $125.00 vs $110.00; the audit's retail $198 is not used). Sim wrist RMS about 2.4 / 1.3 N·m. Envelope 11 mm wider and 7 mm deeper than the RS05 class: fabricator fit check.
- **S63 hand rails fallback (Craig 8:27 PM PT): recorded, not slotted.** The QBE4120N060N76 conditional stays; if its bench cooling test fails, the stock full match is the Mean Well SD-1000L-12 (60 A, 1.94 kg, about $302 each, 0.22 kg lighter than the 2.16 kg placeholder).
- **S30 torso roll: yes.** AK80-64 (driver max 52 V < 54.6 V, fails) to RobStride RS04 (120 / 40 N·m, need 62.2 / 36.7, full match): +0.604 kg, -$734.90 (the AK80-64 was $989.90). RS03 misses the torque.
- **Power boards (5:56 PM PT list, auto-pick: full stock matches only):** S62 Victron VBB 150 A 4P ($21.00, was a $40 placeholder; the 150 A main fuse caps it); S66 4 x Maxwell BMOD0058 E016 C02 in series ($636.32, 2.52 kg, 64 V, about 10.6 kJ vs 1.5 kJ needed): **+1.92 kg vs the 0.6 kg placeholder, the mass risk**; S68 Pololu #5382 ideal diode ($3.79); S60 Littelfuse 02981001ZXT holders ($24.56 each x 8, 70 V). **S65 PN Labs Protect+ not slotted** (6:31 PM PT): it is a 25 A part and cannot sit on the 54 A hand rails, a partial match; S65 stays a custom placeholder, a 60 A-class over-voltage cutoff per hand rail, trip below 14 V (unpriced); the stock Protect 5-30 V stays on the two small rails only. Still custom placeholders: S60 boards, S61 safety board, S63 hand-rail converters (conditional QBE4120N060N76 pick, PR #77), S67 regen clamp, S68 charge fuse.

**Result:** mass 102.77 kg to **106.85 kg (235.6 lb)**: load cells -0.21, S30 +0.60, wrists +0.50, S66 +2.04, hip yaw +1.14. Cost $32,261.89 to **$31,662.29** (-$599.60). Sim: verify 5/5, stand 19/19 (max end tilt 2.41 deg), flat 18/19 (fail mass_+4pct; seed4 passes; median speed 0.7222 m/s) against main's 17/19. Without the RS04 hip yaw (measured before the wrist swap, 105.20 kg): flat 19/19, hip yaw RS03 26 N·m RMS clipped. **Variant, not landed (Craig 7:36 PM PT): the hand-rail converter swap** (custom carrier around the stock NetPower QBE4120N060N76, about 0.17 kg each vs 2.16 kg, -4.22 kg with fasteners) gives **102.63 kg (226.3 lb)**: verify 5/5, stand 19/19, flat 19/19; the converters stay custom placeholders, $190-310 each ESTIMATE.

**Open / flags (not decided here):** the mass is 6.85 kg over the 100 kg target (slightly over was approved at 6:16 PM PT, before these items); shoulder pitch RS03 at 1.9 x its rating; hip yaw RS04 at the 40 N·m limit; elbow RS03 20.9 / 21.2 vs 20 N·m; the smallest leg-to-leg envelope gap on a passing run is 57.3 mm (seed9) against the 62.67 mm rule, a probe value outside the strict pass test; ankle roll RS04 joint RMS 54 vs 40 N·m (as PR #72). **For the fabricator:** the parked items above, the RS00 wrist fit (11 mm wider, 7 mm deeper), the SD-1000L-12 fallback cooling, the nvpmodel mode ID, the 4 x BMOD0058 packaging, the custom over-voltage cutoffs and converters, bench duty of hip yaw and shoulder pitch.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 9:15 PM PT — Six-foot L hand-rail converter swap made the sim default (Craig 8:53 PM PT)

**Decision (Craig, 8:53 PM PT; push go 9:03 PM PT):** the hand-converter variant measured in the optimization-scan entry (custom carrier around the stock NetPower QBE4120N060N76 brick, about 0.17 kg each against the 2.16 kg custom placeholders) is now the default of `sim/mujoco/six_foot_optapply.py` (`OPT_HANDCONV=0` restores the pre-swap model). The slot map pick stays conditional on the bench cooling test (partial-match rule); nothing is slotted and nothing is ordered.

**Result (ESTIMATES, practice sets only):** mass 106.85 kg to **102.63 kg (226.3 lb)** (-4.22 kg with fasteners). Sim: verify 5/5, stand 19/19, flat 19/19 (PR #78 default: 18/19, fail mass_+4pct). Priced total unchanged at $31,662.29 (the two converters are unpriced; ESTIMATE $190-310 each).

**Open:** the bench cooling test of the QBE4120N060N76 (for the fabricator); if it fails the placeholders stay (+4.2 kg) or the SD-1000L-12 fallback applies. No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 9:40 PM PT — Six-foot L shoulder pitch RS03 to RS04 (Craig 8:53 PM PT)

**Decision (Craig, 8:53 PM PT; push go 9:03 PM PT):** S07 shoulder pitch x2 RobStride RS03 to RS04 (the RS03 ran 38-39 N·m RMS in the sim against its 20 N·m continuous rating). `sim/mujoco/six_foot_optapply.py` builds it by default (`OPT_NO_SHOULDER_RS04=1` keeps the RS03). RS04 is a full stock match (120 / 40 N·m, 15-60 V), so the buildability class does not change.

**Result (ESTIMATES, practice sets only), on main 92a1290 with the hand-rail converter swap as the sim default:** mass 102.63 kg to **103.77 kg (228.8 lb)** (+1.14 kg with fasteners); cost $31,662.29 to **$31,722.29** (+$60.00, repo parts list prices). Sim: verify 5/5, stand 19/19, flat 19/19 (base: 19/19, 19/19, 5/5). Shoulder pitch RMS 46.4 / 45.8 N·m mean, worst 48.2, against 40 N·m continuous: **still over the rating** (about 1.15 x; the RS03 was 1.9 x). Alone on the PR #78 base (no converter swap): 106.85 to 107.99 kg, flat 19/19, stand 19/19, verify 5/5.

**Open / flags:** shoulder pitch bench duty (for the fabricator); the mass is 3.77 kg over the 100 kg target. No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 9:30 PM PT — Six-foot L frame fabrication CAD rev B: text files in the repo, binaries on Google Drive (Craig approved the push 8:44 PM PT; split chosen 9:24 PM PT)

Frame CAD rev B for the six-foot L is added under cad/frame_6ftL/revB/, re-applied on current main 41ec3e0 (PR #81) as a fresh branch. The package was built on main 1fd128a (PR #72) with S31 as the MyActuator RMD-X8-P18-90 at 1:1. Rev A of this package was a local draft and was never committed.

- **Split (Craig, 9:24 PM PT):** only the text files go into the repo (STEP models, markdown, CSV, JSON, scripts). The 38 binary files (35 PDFs: 31 drawing sheets, parts list, cover and the merged drawings PDF in two places; 2 preview PNGs; the package zip) are on Google Drive in the folder "Unit-1 Frame CAD rev B (2026-12-12)". The PDFs are in one archive there. Each binary and the folder link are listed in cad/frame_6ftL/revB/BINARIES_ON_DRIVE.md. Loose STL meshes are git-ignored and are inside the package zip.
- **Contents:** 31 part designs / 73 pieces. Model mass 19.47 kg as modelled, about 15.64 kg after the P1 pocketing percentages; machining estimate $16,115-32,230 (ESTIMATES, not quotes). Every rev A AMBIGUITIES item is resolved with the recommended option; see AMBIGUITIES_RESOLVED.md.
- **New structure:** the girdle and neck-roll frame parts, about 1.79 kg (ESTIMATE). **This 1.79 kg girdle/neck structure is not yet in the 102.77 kg mass budget.**
- **Stiffness:** proposals for human-pace step response are in pkg/stiffness_estimates.json. **The stiffness proposals are not applied** to the rev B geometry.
- **Status:** DRAFT for review. Nothing is ordered and nobody is contacted.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 7:50 PM PT — S31 girdle elevation: stock MyActuator X8-90 replaces the RS04 + custom 3:1 stage (Craig go 7:48 PM PT)

Stock first found a full match: MyActuator RMD-X8-P18-90-C-N, 1:1 (0.85 kg, 90 / 25 N·m, 10-57 V), against the joint-side requirement 79.5 / 15.9 N·m, 34 rpm (the "at the servo, before the 3:1" wording in the slot map was a mis-label). The custom 3:1 stage placeholder is retired; a gravity-assist spring kit remains a custom placeholder. Mass -1.57 kg: 101.20 kg on the 102.77 kg basis, 105.28 kg on the 106.85 kg design mass after PR #78, 101.06 kg with the hand-rail converter swap that PR #80 made the sim default, 102.20 kg on the 103.77 kg design mass after the shoulder pitch RS04 (PR #81) (ESTIMATE); cost +$650.00 to $32,372.29 from $31,722.29 (ESTIMATE). Regen limit must derate before 56 V. Detail: `docs/overview/FULLSIZE_MASS_BUDGET.md` section 17. Sim model `sim/mujoco/six_foot_girdle_neck.py` updated for the S31 mass and joint cap (rebuilt 101.20 kg). Re-applied on main 41ec3e0 after D5 (PR #74), the heel record (PR #75), the S63 conditional record (PR #77), the optimization-scan items (PR #78), the buildability and regen spec (PR #79), the hand-rail converter swap default (PR #80), the shoulder pitch RS04 (PR #81) and the frame CAD rev B text files (PR #83); append-only, main ab4d03f prefix checked by sha256 and length. Buildability script rerun on this tree (`python3 tools/buildability/buildability.py`): 69.23% buildable / applicable (126 / 182 positions), unchanged from main ab4d03f; S31 stays counted not buildable because the gravity-assist spring kit is still a custom sub-part.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 9:00 PM PT — Six-foot L gap fixes: four Teensy 4.1 CAN nodes, brow camera, 256 GB SSD, RS05 shortfall (Craig's go, 7:55 PM PT; recommended options)

Craig said go at 7:55 PM PT and took the recommended options. Rules: stock first, lighter wins when it meets the requirement, a partial match is never slotted (it becomes "custom placeholder (no full stock match)" sized to the full requirement). Design picks only; nothing ordered, nobody contacted. The sim model mass is not changed (delta +0.165 kg, about +0.15 %, well under the sim's +/-4 % mass check); carry the delta into the final battery.

- **CAN gap:** S47a 4 x PJRC Teensy 4.1 (3 CAN ports each, 12 ports for 10 buses, 3 + 3 + 2 + 2; $31.50 each, about 15 g each ESTIMATE) and S49 raised from 1 to 10 SK Pang isolated 3.3 V CAN breakouts (one per bus, +9 x $48.01 ESTIMATE, about 10 g each ESTIMATE). The 10 x Waveshare USB-CAN-A (S79, $183.10) are removed: they put USB and Linux in the motion path, which SYSTEMS_SPEC section 6 forbids.
- **Camera:** S34 brow camera (Arducam B0179) confirmed as the vision camera; no camera in the rotating eyes. S35 ZED Mini kept (Craig 7:55 PM PT).
- **Storage:** S48a TEAMGROUP MP33 256 GB M.2 2280 NVMe (6 g datasheet, $58.99), the lightest stock SSD found with a stated mass. 256 GB confirmed by Craig 7:55 PM PT.
- **RS05 shortfall:** S20 forearm roll (2) and S24 head yaw (1) stay stock RS05 (Craig 7:55 PM PT: requirement from the sim load, 0.4-0.6 N·m peak). S21 / S22 wrists (4): Craig's 7:55 PM PT choice kept them as custom placeholders, but PR #78 (optimization-scan items, merged about 8:49 PM PT) has since slotted the stock RobStride RS00 (14 / 5 N·m, a full match) there, so the wrists are left as RS00 and no custom placeholder is added. S09 shoulder yaw unchanged (separate yaw retune).
- **Mass (ESTIMATE, incl. 6 % fasteners):** Teensy 0.064 + 9 transceivers 0.095 + SSD 0.006 = **+0.165 kg**. On the PR #85 basis (X8-90 girdle, 102.20 kg): **102.37 kg**. Wiring for the added transceiver nodes not counted (TBD).
- **Cost (ESTIMATE where marked):** +$126.00 Teensy, +$432.09 transceivers, +$58.99 SSD, -$183.10 USB-CAN-A = **+$433.98 stock**, no custom change. On the PR #85 basis: $32,372.29 to **$32,806.27** ($31,076.27 stock + $1,730.00 custom).
- **Docs:** `docs/mechanical/SLOT_MAP_6FT_L.md` (S34, S35, S47, S47a, S48a, S49, S79 rows, counts, priced list) and `docs/overview/FULLSIZE_MASS_BUDGET.md` section 18. Re-applied on main ac05a98 (PR #85) as a fresh branch from the gaps commit fdf867b (originally based on main 41ec3e0); the conflicts with the X8-90 girdle change (PR #85) in this file, the slot map and the mass budget were resolved by hand, and the mass budget section is renumbered 17 to 18 because PR #85 took section 17.
- **Buildability (tools/buildability/buildability.py, rerun on this tree):** the slot map now parses 207 positions in 84 slot ids and the old PROBLEM line (S49: class sum 10 != slot count 1) is gone because S49 is a count-10 row. Before this change the overrides gave 66.84% (131 / 196 positions). The overrides for S21 and S22 (wrists, now stock RS00) and S30 (torso roll, now stock RS04) were still the audit-time classes (custom placeholder / partial match) although PR #78 had slotted stock parts there; they are synced to the slot map, using the audit's own live check (roboticscenter.ai RS00 and RS04 in stock, ships 1-3 weeks). Result: **69.39% buildable / applicable (136 / 196 positions)**, 65.70% of all 207, no PROBLEM line. BASELINE.md is untouched; tools/buildability/HISTORY.csv gets one row; BUILDABILITY.md (the audit snapshot) is not regenerated.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 11:25 PM PT — Six-foot L torque flags: shoulder pitch X12-320 and elbow X8-90 (Craig took the recommended options)

Craig approved the recommended options on the voice call. Rules: stock first, lighter wins when it meets the requirement, a partial match is never slotted. Basis: main cce761f (PR #86). Design picks only; nothing ordered, nobody contacted. The sim model is not changed and no sim was run (Craig held the sims until after the merge).

- **Shoulder pitch (S07, 2):** RobStride RS04 to MyActuator RMD-X12-320 (320 / 85 N·m, 125 rpm, 2.37 kg, 20-70 V, $1,090.00). Sim RMS was 46.4 / 45.8 N·m (worst 48.2) against the RS04's 40 N·m: 1.16 x / 1.15 x over. Margin with the X12-320 1.83 x (worst run 1.76 x), ESTIMATE. +2.014 kg (incl. 6 % fasteners), +$1,670.00. The AK80-64 is out (driver maximum 52 V below the 54.6 V bus), the X8-90 is too weak, a custom 1.5:1 stage would be about +1.23 kg and +$700 (ESTIMATE) and breaks stock-first.
- **Elbow (S10, 2):** RobStride RS03 to MyActuator RMD-X8-P18-90-C-N (90 / 25 N·m, 130 rpm, 0.85 kg, 10-57 V, $800.00 ESTIMATE, no USD listing). Sim RMS 20.9 / 21.2 (L), 19.3 / 19.6 (R) against the RS03's 20 N·m: up to 1.06 x over. Margin 1.18 x on the worst run (ESTIMATE). -0.064 kg, +$1,150.00 (ESTIMATE). Fallback: RS04 (+1.145 kg, +$60.00).
- **Mass and cost (ESTIMATE):** +1.950 kg, +$2,820.00: 102.37 to **104.32 kg**, $32,806.27 to **$35,626.27** ($33,896.27 stock + $1,730.00 custom).
- **Buildability (tools/buildability/buildability.py, rerun on this tree):** S07 stays a stock slot. S10 is recorded as class d (conditional): only 2 X8-90 were seen in stock (marutsu.co.jp, both counted at S31) and 4 are needed. **134 / 196 = 68.37%** (was 69.39%), no PROBLEM line; back to 136 / 196 = 69.39% once supply for 4 units is confirmed. The S07 override was still the RS03 entry from before PR #81; it is synced to the X12-320. BASELINE.md is untouched; HISTORY.csv gets one row.
- **For the fabricator:** X12-320 fit, supply and bench duty at the shoulder; X8-90 supply for 4 units, fit of the Ø105 x 53 mm body at the elbow, regen limit derate before 56 V.
- **Docs:** docs/mechanical/SLOT_MAP_6FT_L.md (S07, S10 rows, priced list lines, totals, one decisions paragraph), docs/overview/FULLSIZE_MASS_BUDGET.md section 19, tools/buildability/buildability_overrides.json (S07, S10).

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 11:27 PM PT — Six-foot L roadmap decisions: mass fold-in, stiffness, hip yaw, ankle roll, clearance, S60 (Craig took the recommended options)

Basis: the entry above, 104.32 kg. Decisions and spec text only; no part change, no CAD regenerated, no sim run.

- **Mass:** the rev B girdle and neck structure, +1.79 kg (ESTIMATE; 1.794 kg in the rev B package, 2.39 kg as modelled; not counted by PR #72), is folded in: 104.32 to **106.11 kg**, 6.11 kg over the 100 kg target. Frame stock is unpriced, so cost stays $35,626.27 (ESTIMATE).
- **Stiffness upgrade (+2.54 kg, 1.58 x leg stiffness): not adopted.** The sim passes without it and has no flex model; revisit after a bench deflection test (fabricator). With it the total would be 108.65 kg.
- **Hip yaw (S03, RS04): no change.** Worst run 39.9 N·m against 40 (0.25 % margin), inside the rating on every run. Bench thermal check (fabricator).
- **Ankle roll (S06, RS04): no change, false alarm.** The 54.5 / 54.8 N·m is joint level; through the 0.6:1 crank the motor sees about 32.7 / 32.9 N·m (ESTIMATE) against 40 N·m, about 18 % headroom.
- **Leg clearance (57.3 mm against 62.67 mm):** hip roll gain 0.55. It is already HIP_ROLL_GAIN in sim/mujoco/six_foot_optapply.py; RETUNE_BLITE (0.65) is not edited. Earlier sim: 71.4 mm on passing runs. **A sim rerun is needed to re-measure it at 106 kg; none was run.**
- **Frame clearance (1.4 mm against the 2+ mm note):** neck-roll stack envelope trimmed from y +-34 mm to y +-33 mm (spec). 35.4 - 33.0 = 2.4 mm (ESTIMATE). The rev B CAD still shows +-34 mm until it is regenerated; fabricator checks the RS06 clevis and RS00 patterns.
- **S60:** the Blue Sea 5191 MRBF block (58 V, 30-300 A) is a per-fuse terminal block, not the 2-board, 8-branch distribution, so it is not a full match. S60 stays a custom placeholder; nothing is recorded as stock.
- **Docs:** docs/overview/FULLSIZE_MASS_BUDGET.md section 20 (and the decisions paragraph in docs/mechanical/SLOT_MAP_6FT_L.md).

No approved spec of the small-scale sizes changed with this entry.


## 2026-12-13 ~3:40 AM PT: two-score system, percent buildable and percent functional (Jaden; Craig 3:23 AM PT)

Both scores target 100 %. ESTIMATES. No earlier repo definition of "functional" or "human-level" existed (grep of README, docs/, DECISIONS.md).
- **Percent buildable = parts exist and assemble:** `tools/buildability/buildability.py` (unchanged) plus an assembly gate in `tools/functional/score.py`: positions with an open clash / overhang from a fit check move to not buildable until the fix is drawn.
- **Percent functional = human-level spec per joint/limb at 108.5 kg:** per-joint torque peak / continuous / speed / range items (weight 1) and five whole-body tasks (walk 1.4 m/s with >= 17/19 battery, grip 400 N, reach + 5 kg pick <= 50 mm miss, push recovery 0.5 m/s, push-up at 75 % body weight on the hands) weight 3; pass 1 / partial 0.5 / fail 0. Sources and thresholds: `tools/functional/functional_spec.json` (generated by `score.py --write-spec`).
- **Scores:** main 29dc44b **68.37 % buildable, 62.75 % functional**. Planned build (main + RS04 shoulder roll + RS03 shoulder yaw + RETUNE_PR89, 109.26 kg) **66.33 % buildable** (134 parts exist, minus 4 S08/S09 positions until the BR-SHR / BR-SRY brackets are redrawn), **74.51 % functional**.
- Failing everywhere: walk (0.63-0.74 m/s vs 1.33), grip (no grip force number), push recovery (no six-foot push sim). Partial: ankle pitch speed (X15-450 at 54.6 V), wrist RS00, elbow continuous, push-up (continuous ratings).
- Tests: `test/test_functional_score.py`.


## 2026-12-13 ~3:40 AM PT: functional stage 1, no-gates controller speed search on 107.80 / 109.26 kg (Jaden; Craig 3:25 AM PT)
Practice seeds only, ESTIMATES. Best software-only controller: RETUNE_PR89 + footstep plan step length 0.13 (small-L units, was 0.0944) + DCM offset 0.025 (was 0.0221): 0.775 m/s on seeds 0-1; battery 8/19 at 109.26 kg (median 0.804), 15/19 at 107.80 kg (0.766). Knee at its 13.19 rad/s no-load, hip pitch / ankle pitch / hip roll at their caps, RMS over continuous on hip pitch, hip roll, knee and ankle pitch. Ceiling about 0.78-0.80 m/s on this hardware; not adopted (RETUNE_PR89 stays). docs/functional/STAGE1_controller_spec.md, results/functional_stage1.json.

## 2026-12-13 ~3:42 AM PT: functional stage 2, needed-hardware target (Jaden)
Target spec, not parts, all gates relaxed (ESTIMATE): hip pitch >= 500 / 210 N.m, hip roll >= 460 / 210, knee >= 470 / 185 (9.1 rad/s human-like gait, 23 for the current gait), ankle pitch >= 585 / 265 at 7.2 rad/s, shoulder pitch >= 165 / 96, roll >= 82 / 48, yaw >= 45 / 22.5, elbow >= 75 / 42, wrist >= 15 / 7.5, grip >= 400 N, mass <= 105 kg, long-step balance and stepping push recovery in the controller. Scaled actuators in the sim fell without a gain retune. docs/functional/STAGE2_needed_hardware_spec.md.

## 2026-12-13 ~3:45 AM PT: functional stage 3, build-up toward the needed hardware (Jaden)
Eight scored steps from the planned build (66.33 % buildable / 74.51 % functional, 109.26 kg): bracket redraws, elbow RS04, wrist RS03, shoulder yaw RS04, ankle pitch EC-A13720, shoulder roll and elbow X10-P20-200-E, custom 2:1 shoulder pitch stage. Final 68.37 % / 82.35 % at 114.64 kg (+5.38 kg), +$6,646 (ESTIMATE). Walk 1.4 m/s, grip and push recovery still fail; the added mass is against the robustness finding and no battery was rerun on the stage-3 build. Not applied to the slot map or the model (proposal only). docs/functional/STAGE3_buildup_spec.md, step builds in tools/functional evidence.


## 2026-12-13 ~3:52 AM PT: functional scores revised for the mass cut and the hip roll continuous rating (Jaden)
Scoring now checks each build's own sim RMS against the continuous rating (`sim_rms` in the build evidence): hip roll X15-450 RMS 152-158 N.m vs 145 continuous (high issue) scores partial. main 29dc44b 68.37 % buildable / 61.76 % functional; planned build 66.33 % / 73.53 %. Stage 3 restarted from the mass-cut build (107.6418 kg, 17/19, median 0.695 m/s): final step 8 (custom 1.5:1 hip roll stage added) 67.35 % / 82.35 % at 114.19 kg, +$7,201 vs the planned build. ESTIMATE, proposal only (slot map and model unchanged).

## 2026-12-13, about 3:30 AM PT — Six-foot L post-PR-#89 gait retune: RETUNE_PR89 (Craig's ask on the voice call, 2:41 AM PT)

Opt-in controller variant only; RETUNE_OPT, RETUNE_BLITE and every model are unchanged. MuJoCo ESTIMATES, PRACTICE flat 19-run battery only (eval_sets8 ROBUST + TUNE; held-out sets refused and never run). Basis: main 29dc44b. Nothing ordered, nobody contacted.

- **Problem:** the 104.58 kg PR #89 model (X12-320 shoulder pitch, X8-90 elbow) fell on all 4 knee runs and passed only 7/19 flat with RETUNE_OPT (106.11 kg: 8/19).
- **Root cause:** the harness anti-windup clamp is 50 % of stall. With the 320 / 90 N·m caps the arm hold integrators wind to 160 / 45 N·m, and the shoulder pitch pushed 278-288 N·m peaks into the torso at the walk start (116-118 N·m at the old 120 N·m cap).
- **Fix (`six_foot_optapply.RETUNE_PR89`):** walking-mode driver torque limits `capa_shoulder_pitch=120` and `capa_elbow=60` (a current limit on the X12 / X8 drivers; parts unchanged, full rating kept for manipulation), plus RETUNE_C100's `step_gain` 0.801349 to 0.721214 (x0.90) and hip roll gain 0.55 back to 0.65. The new `capa_<joint>=NM` token in `install_opt` sets stall = min(part stall, NM).
- **Results (practice only):** 104.58 kg flat **19/19** (knee 4/4), median 0.735 m/s, worst end tilt 2.3°. 106.11 kg (the 104.58 model + 1.53 kg torso lump) **17/19** (knee 4/4; fails mass_+3pct, mass_+4pct), median 0.710 m/s. Arm peaks 118.7 / 60.0 N·m; no joint over its cap. Env clearance at least 73.5 mm on passing runs, over the 62.67 mm need, so hip roll 0.55 is no longer needed for clearance.
- **Heavier shoulder plans (local models, not in this change):** 107.80 kg (RS04 roll) 16/19 and 109.26 kg (+ RS03 yaw) 16/19 with RETUNE_PR89 plus walking limits on those arm joints (RETUNE_OPT: 12/19, 9/19). Robustness drops with mass; the mass_+3/+4/+6 pct runs are the first to fail.
- **Step-width floor (wfloor=0.9):** not needed to pass. At 104.58 kg it keeps 19/19 and removes leg crossing (min leg gap +32.8 mm, was -64.5 mm on 13/19 runs). At 106.11 kg it costs 2 runs (15/19). Left off.
- **Files:** sim/mujoco/six_foot_optapply.py (RETUNE_PR89_TOKENS, retune_pr89, battery_pr89, capa_ token), sim/mujoco/results/six_foot_gait_pr89.json.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-13, about 4:30 AM PT — Six-foot L gait v2: RETUNE_V2 for the 104-110 kg shoulder-swap builds, with a leg-crossing fix (Craig's ask on the voice call, 3:18 AM PT)

Opt-in controller variant only; RETUNE_OPT, RETUNE_PR89 and every model are unchanged. MuJoCo ESTIMATES, PRACTICE flat 19-run battery only (eval_sets8 ROBUST + TUNE; held-out sets refused and never run). Basis: main 29dc44b plus the RETUNE_PR89 change. Nothing ordered, nobody contacted.

- **Problem:** with RETUNE_PR89, robustness dropped with mass (106.11 kg 17/19, 109.26 kg 16/19) and the legs crossed (negative leg-to-leg gap on 13-14 of 19 runs, down to -64.5 mm).
- **Where the crossing happens:** at the closing step (t about 7.2 s), with the swing foot 10-45 mm up; the swing foot passed 0.20-0.24 m from the stance foot (nominal 0.26-0.31 m). Landing-width floors alone (wfloor 0.6-0.9) and the always-on swing bulge (0.01-0.02) did not remove it.
- **Fix (`six_foot_optapply.RETUNE_V2`, on top of RETUNE_PR89):** shoulder roll (RS04) / yaw (RS03) walking driver limits 36 / 5.5 N·m (under the 40 / 20 N·m ratings; full rating kept for manipulation); knee_nom 30 to 32°; step_gain 0.721214 to 0.65; hip roll gain 0.65 to 0.75; new `swc=0.30` swing-foot lateral clearance (the swing-foot IK target is kept at least 0.30 m outside the stance-foot target, controller-side targets only); landing floor wfloor=0.8.
- **Results (repo code `battery_v2`, practice only):**
- 104.58 kg: 19/19, median 0.683 m/s, leg gap min +20.2 mm (0 runs negative), env clearance min 115.4 mm
- 106.11 kg: 17/19 (fails knee_x1.01, seed8), median 0.685 m/s, leg gap min +6.5 mm (0 runs negative), env clearance min 111.6 mm
- 107.64 kg (mass-cut model): 17/19 (fails mass_+6pct, friction_x0.55), median 0.679 m/s, leg gap min -23.9 mm (1 runs negative), env clearance min 98.9 mm
- 107.80 kg: 16/19 (fails seed7, mass_+6pct, friction_x0.65), median 0.692 m/s, leg gap min -31.9 mm (1 runs negative), env clearance min 97.8 mm
- 109.26 kg: 18/19 (fails mass_+6pct), median 0.673 m/s, leg gap min +4.8 mm (0 runs negative), env clearance min 100.1 mm
- **Trade-off:** the same gains with knee_nom 33 and without swc / wfloor pass 19 / 18 / 19 / 17 / 19 of 19 (104.58 / 106.11 / 107.64 / 107.80 / 109.26) but cross on 11-18 runs; crossing is a leg collision on hardware, so the crossing-free variant is the pick. The cost is 0-3 runs per mass (mass_+6pct most often); the few remaining negative gaps (107.64 / 107.80 kg) are on runs that fell.
- **Hip roll (X15-450, 145 N·m continuous):** walk RMS up to 160.1 N·m on passing runs (3 s walks; over the continuous rating on several runs at every mass). Not fixed here.
- **Files:** sim/mujoco/six_foot_optapply.py (RETUNE_V2_TOKENS, retune_v2, install_swing_clear, battery_v2), sim/mujoco/results/six_foot_gait_v2.json.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-13 — Six-foot L shoulder roll: RS06 to RobStride RS04 (proposed; recommended option under Craig's standing rule; patch for Craig to land)

Basis: the entries above, 106.11 kg and $35,626.27 (ESTIMATE), main 29dc44b.

- **Why:** the manipulation stand-in (practice seeds only) saturated the shoulder roll RS06 at its 36 N·m cap at 0, 2.5 and 5 kg. Uncapped demand is 43.8 / 49.5 / 55.2 N·m peak and 20.7 / 23.1 / 25.5 N·m RMS (ESTIMATE).
- **Pick:** S08 2 x RobStride RS04 (120 / 40 N·m, 1.42 kg, $255.00), the lightest full match. Rejected: RS03 (rated 20 < 25.5), X8-90 (rated 25 < 25.5, supply 2 seen for 6 needed), AK80-64 (54.6 V bus). Heavier full matches: X10-P20-200-E, X12-320.
- **Delta:** +1.694 kg (6 % fasteners), +$90.00; 106.11 to **107.80 kg**, $35,626.27 to **$35,716.27** (ESTIMATE). Counts and buildability unchanged (134 / 196 = 68.37%).
- **Flag:** raising the roll cap alone does not reduce the hand miss; the shoulder yaw (RS05, 5.5 N·m) saturates too. Yaw needs 28.2 N·m peak and 11.2 N·m RMS; RS03 would be a full match (+1.461 kg, +$230.00). Not applied; separate decision.
- **Fit:** the RS04 (OD 120 x 56 mm) is larger than the RS06 (OD 88 x 49 mm): shoulder brackets need a redraw; CAD not regenerated (fabricator).
- **Docs:** docs/mechanical/SLOT_MAP_6FT_L.md (S08 row, S08 priced line, joint actuator and total lines, one paragraph), docs/overview/FULLSIZE_MASS_BUDGET.md section 21, tools/buildability/buildability_overrides.json (S08).

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-13 — Six-foot L shoulder yaw: RS05 to RobStride RS03 (proposed; recommended option under Craig's standing rule; patch for Craig to land, on top of the shoulder roll RS04 patch)

Basis: the entries above including the shoulder roll RS04 proposal, 107.80 kg and $35,716.27 (ESTIMATE), main 29dc44b.

- **Why:** the shoulder yaw RS05 (5.5 N·m cap) is the main cause of the hand miss in the manipulation stand-in (121 / 296 / 393 mm at 0 / 2.5 / 5 kg). With the RS04 roll and the RS03 yaw, and their added masses in the model (107.73 kg), the practice seeds give 22.1 / 35.9 / 49.4 mm with no saturation and no fall. Yaw demand: 9.3 / 19.0 / 28.2 N·m peak and 5.0 / 8.0 / 11.2 N·m RMS (ESTIMATE).
- **Pick:** S09 2 x RobStride RS03 (60 / 20 N·m, 0.88 kg, $225.00), the lightest full match (peak >= 35.25, rated >= 11.2, 54.6 V bus). Rejected: RS06 (rated 11 < 11.2, partial), MyActuator X6-40 (24-48 V), CubeMars AK60-39 V3.0 (driver 18-52 V), X8-90 (supply, 2 seen), Damiao DM-J8009-2EC (24-48 V, heavier). RS04 is a heavier full match.
- **Delta:** +1.461 kg (6 % fasteners), +$230.00; 107.80 to **109.26 kg**, $35,716.27 to **$35,946.27** (ESTIMATE). Counts and buildability unchanged (134 / 196 = 68.37%).
- **Flag (fit):** the RS03 mounts by its front flange only and is Ø106 x 54, so the roll-to-yaw bracket needs a redraw (plate at least 104 mm square, standoff about 70 mm, about +0.46 kg for two, not counted); the RS04 needs the pitch-to-roll plate at least 118 mm square; deck edge relief at the arm. CAD not regenerated (fabricator). Detail: FULLSIZE_MASS_BUDGET section 22.
- **Docs:** docs/mechanical/SLOT_MAP_6FT_L.md (S09 row, S09 priced line, joint actuator and total lines, one paragraph), docs/overview/FULLSIZE_MASS_BUDGET.md section 22, tools/buildability/buildability_overrides.json (S09).

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-13 — Six-foot L mass cut toward 104 kg on the shoulder-swap build (proposed; recommended option under Craig's standing rule; patch for Craig to land, on top of the shoulder roll and yaw patches)

Basis: the entries above including the shoulder roll RS04 and yaw RS03 proposals, 109.26 kg and $35,946.27 (ESTIMATE), main 29dc44b. Craig asked (3:18 AM PT) to cut the mass toward about 104 kg because walking robustness drops with weight.

- **Cuts (stock first, lighter wins, full matches only):** S52 battery 13S6P to 13S5P Molicel P50B (65 cells, 5.54 kg with overhead, about 57 min walking instead of 68, ESTIMATE): -1.174 kg, -$129.87. S32 girdle protraction 2 x RS03 to 2 x RobStride RS06 (36 / 11 N·m, 0.621 kg, $210.00): -0.549 kg, -$30.00. S23 neck tilt RS06 to RobStride RS00 (14 / 5 N·m, 0.31 kg, $125.00): -0.330 kg, -$85.00. Shoulder bracket redraws now counted: +0.43 kg.
- **Requirement basis:** S32 and S23 are sized to the sim load, as S20 / S24 (Craig 7:55 PM PT): worst-run peak x 1.25 and worst-run RMS over the 19-run practice battery at 104.58-109.26 kg (protraction 27.7 / 6.6 N·m, neck tilt 9.8 / 1.8 N·m). The drawn-part figures in the slot map (54.6 / 10.9 and 22.5 / 5.4 N·m) are kept as the record.
- **Result:** **107.64 kg**, **$35,701.40** ($33,971.40 stock + $1,730.00 custom), buildability unchanged 68.37% (134 / 196), all ESTIMATE. 104 kg is not reached: the leg actuators have no room (hip pitch 1.16 x and knee 1.12 x over the sim peaks; hip roll, ankle pitch and ankle roll at their caps), the shoulder pitch and torso pitch X12-320 have no lighter full match on the 54.6 V bus (the X10-P20-200-E is 20-55 V), and the reserve bank needs a lowering-power figure before it can be resized.
- **Sim (local model at 107.64 kg, practice battery, RETUNE_PR89 with the arm walking limits):** 17/19 strict (fails knee_x1.01, mass_+3pct), median 0.695 m/s; 16/19 at 109.26 kg with the same setting (ESTIMATE).
- **Flag:** hip roll X15-450 RMS 152.2 N·m on the worst run at 109.26 kg and 157.5 N·m at 107.64 kg against its 145 N·m rating.
- **Docs:** docs/mechanical/SLOT_MAP_6FT_L.md (S23, S32, S52 rows and priced lines, joint actuator, power and total lines, one paragraph), docs/overview/FULLSIZE_MASS_BUDGET.md section 23, tools/buildability/buildability_overrides.json (S23, S32, S52). BASELINE.md not touched.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-13, about 7:20 AM PT — Six-foot L gait v3: RETUNE_V3, multi-parameter optimizer pick from RETUNE_V2 (Craig's ask on the voice call, 6:02 AM PT)

Opt-in controller variant only; RETUNE_OPT, RETUNE_PR89, RETUNE_V2 and every model are unchanged. MuJoCo ESTIMATES, PRACTICE flat 19-run battery only (eval_sets8 ROBUST + TUNE; held-out sets refused and never run). Nothing ordered, nobody contacted.

- **Goal:** 19/19 at 104.58 / 106.11 / 107.64 (mass-cut) / 107.80 / 109.26 kg with no negative leg gap, one setting for every mass (no mass gating). **Not reached.**
- **Method:** (1+8) evolution strategy from RETUNE_V2 over knee_nom, step_gain, hip roll gain, hip_d, wfloor and swc; every candidate on the full 19-run battery at all five masses (a subset is not representative: results depend on run order); score fails + negative-gap runs, then hip roll RMS over 145 N·m. Generation 0 of 4 completed inside the 1-hour cap on a shared box (3 workers). RETUNE_V2: 8 fails, 2 negative-gap runs; the other candidates 9-19 fails.
- **Pick (`RETUNE_V3`):** RETUNE_V2 with knee_nom 32 to 32.8247°, hip roll gain 0.75 to 0.7637, hip_d 0.2 to 0.178 (step_gain 0.65, wfloor 0.8, swc 0.30 and the arm walking limits unchanged).
- **Results (repo code `battery_v3`, practice only):**
- 104.58 kg: 18/19 (fails friction_x0.55), median 0.666 m/s, leg gap min +12.8 mm (0 runs negative), hip roll RMS max 153.6 N.m
- 106.11 kg: 16/19 (fails seed1, seed2, seed7), median 0.677 m/s, leg gap min +10.5 mm (0 runs negative), hip roll RMS max 157.7 N.m
- 107.64 kg: 19/19, median 0.692 m/s, leg gap min +17.8 mm (0 runs negative), hip roll RMS max 152.4 N.m
- 107.80 kg: 17/19 (fails seed0, mass_+6pct), median 0.684 m/s, leg gap min +5.9 mm (0 runs negative), hip roll RMS max 158.8 N.m
- 109.26 kg: 17/19 (fails mass_+3pct, mass_+6pct), median 0.672 m/s, leg gap min +2.4 mm (0 runs negative), hip roll RMS max 147.4 N.m
- **Total:** 8 fails and 0 negative-gap runs out of 95 (RETUNE_V2: 8 and 2).
- **Hip roll (X15-450, 145 N·m continuous):** still over the rating on some passing runs at every mass.
- **Files:** sim/mujoco/six_foot_optapply.py (RETUNE_V3_TOKENS, retune_v3, battery_v3), sim/mujoco/results/six_foot_gait_v3.json.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-14, about 11:30 AM PT — Hip yaw sim cap corrected to RS04 120 N·m per Craig, Dec 14

Hip yaw sim cap corrected to RS04 120 N·m per Craig, Dec 14 (voice call; approved as part of the balance-controller rework start). Sim limits only: no slot, part, mass or cost changes (S03 was already the RobStride RS04 in SLOT_MAP and the mass budget). MuJoCo ESTIMATES, PRACTICE sets only (flat 19 ROBUST + TUNE and PUSH19; held-out sets never run). Nothing ordered, nobody contacted.

- **What was wrong:** slot S03 hip yaw is a RobStride RS04 at 1:1 (120 N·m peak, 40 N·m rated, 200 rpm, 1.42 kg), but the six-foot model roots capped it at 59.579 N·m and 195 rpm, the size-ladder value of the drawn small-L servo (XM430-W350-T, 379.24 N·m reference × ρ 0.15710169).
- **Fix:** `sim/mujoco/six_foot_optapply.py` now applies the RS04 limits (120 N·m, 200 rpm, RS04 label) by default, in `build()` (meta and actuator ranges) and at run time in every `battery*` entry (`install_hipyaw_rs04`), so existing model roots get it without hand-editing their XML. `OPT_HIPYAW_RS04_LIMITS=0` restores the old cap; with it, the 107.64 kg battery reproduces the old rows exactly. Servo gains are unchanged (no retune). `OPT_RS04_HIPYAW` (the old RS03-to-RS04 fallback with +0.572 kg a side) is unchanged.
- **RETUNE_V3 re-run (104.58 / 106.11 / 107.64 cut / 107.80 / 109.26 kg):** walking **16 / 16 / 17 / 18 / 15** (82/95; was 18 / 16 / 19 / 17 / 17, 87/95); PUSH19 **7 / 5 / 9 / 14 / 12** (47/95; was 11 / 10 / 10 / 11 / 11, 53/95). Negative leg-gap runs 2 / 3 / 0 / 1 / 1 (was 0).
- **Hip yaw load:** the joint now reaches the 120 N·m cap. Worst RMS is 39.94 N·m on passing walking runs (107.80 kg, seed8), 50.63 N·m over all walking runs and 51.62 N·m over PUSH19 (107.80 kg, mass_+6pct), against the RS04's 40 N·m rating. With the old 59.579 N·m cap, the worst passing-run RMS was 28.54 N·m.
- **Reading:** realism first, so the corrected cap stays and the scores drop. This is issue H2 of the fictional-hardware ceiling (RETUNE_V3's gains assume the old caps). Fix belongs to the balance-controller rework (torque limits inside the controller); a walking-mode hip yaw driver limit is an option for Craig, not applied.
- **Ceiling doc:** `docs/sim/FICTIONAL_HW_CEILING_2026-12-13.md` hip yaw gap corrected from 9.5× against 59.6 N·m to **4.725×** (567 / 120 N·m), with the table, upshot and a new section 7.3.
- **Files:** sim/mujoco/six_foot_optapply.py, docs/sim/FICTIONAL_HW_CEILING_2026-12-13.md, docs/README.md (ceiling row), docs/DECISIONS.md. BASELINE.md not touched.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-15, about 1:50 AM PT — RETUNE_V4: hip yaw RS04 current limiter inside the controller (opt-in)

Per Craig (voice, Dec 15 1:06 AM PT): retune for the RS04 120 N·m hip yaw cap, torque limits inside the controller. MuJoCo ESTIMATES, PRACTICE sets only (flat 19 and PUSH19); held-out sets never run. No hardware, mass or cost change.

- **Change:** `sim/mujoco/six_foot_hipyaw_ctl.py` adds an opt-in I2t-style hip yaw driver limiter. The running mean square of the commanded torque (3 s window) pulls the allowed torque from the 120 N·m peak toward the 40 N·m rating, starting at 0.85 of rated. It also adds kpg_hip_yaw=1.3 on top of RETUNE_V3. RETUNE_V3 is unchanged and stays the default.
- **Results (104.58 / 106.11 / 107.64 / 107.80 / 109.26 kg):** walking **19 / 16 / 18 / 19 / 18 = 90/95** (RETUNE_V3 with RS04 82, with the old cap 87). PUSH19 **9 / 11 / 8 / 12 / 10 = 50/95** (47 and 53).
- **Hip yaw load:** worst RMS on passing runs is 34.1 N·m walking and 37.2 N·m PUSH19, both under the 40 N·m rating (was 39.9 / 51.6). Over all runs, including failed ones: 41.7 / 42.4 N·m. Negative leg-gap runs: 3 walking, 3 PUSH19.
- **Screened candidates** (limiter window and soft knee, kpg_hip_yaw 0.6 / 1.3, step_gain 0.70): see `sim/mujoco/results/six_foot_retune_v4.json`.
- **Open:** PUSH19 is still 3 below the old-cap 53. Walking fails: 106.11 kg seed7, friction_x0.55 and knee_x0.985; 107.64 kg knee_x0.99; 109.26 kg friction_x0.65.

BASELINE.md not touched. No approved spec of the small-scale sizes changed with this entry.

## 2026-12-15, about 2:35 AM PT — Kung fu zero-fall harness and whole-body controller; 19/19-clean bar; vocabulary scope

Per Craig (voice, Dec 15 1:06 AM PT, amended on the same call): every kung fu form at every weight must reach 19/19 clean executions on the practice seeds, on the fictional-ceiling hardware. Also: write a vocabulary and scope doc for all kung fu forms. MuJoCo ESTIMATES, PRACTICE seeds only, held-out sets never run. These are 19-run screens; no 299-run confirmation was run. No hardware, mass or cost change.

- **Clean** means every one of C1–C10 of the zero-fall harness spec, as written, at full speed. Where the spec left a decision open, its recommended default was used: D2 thresholds as proposed, D3 no extra push, D5 unscored, D7 practice only. D4 is flawless per Craig, and D1 is replaced by 19/19.
- **Harness and controller:** `sim/mujoco/kungfu_zerofall.py` is opt-in, and the RETUNE_V3 / V4 walking stacks are untouched.
  - Fictional-ceiling model: 0.40 × 0.22 m sole and a sole-plate yaw pivot with a stiff lock under each foot.
  - 1 ms weighted-least-squares whole-body controller with contact, CoP (30 mm), friction and torque-cap limits.
  - Tasks: COM, torso tilt, swing foot and spin yaw. Feedback is bounded, and the struck limb yields for 0.6 s after an impact.
  - The spinning heel kick is re-planned on the pivot path at full speed: two-feet wind-up, then a free pivot.
- **Results** at 104.58 / 106.11 / 107.64 / 107.80 / 109.26 kg: horse stance, inward block, low block and single straight punch are **19/19 at all five weights**. Crane stance is 11 / 10 / 10 / 10 / 9. Rising block is 0/19 everywhere with no falls (C6: shoulder pitch speed and shoulder yaw rows). The original five are 0/19 everywhere, and every run falls. Details: `sim/mujoco/results/kungfu_zerofall_2026-12-15.json`.
- **Ceiling gaps exposed, not raised** (raising them would loosen C6): shoulder yaw 35 / 14 N·m is a manipulation-sized row; the girdle has no row (150 N·m ESTIMATE cap); the pivot carries the whole ceiling sole, against the 90 mm tread in the fabricator spec.
- **Scope doc:** `docs/sim/KUNGFU_VOCABULARY_2026-12-15.md`. Throws and joint locks are out of scope because they need an opponent model. Aerials beyond the jump kick, ground work and weapons are out of scope because they need new hardware.

BASELINE.md not touched. No approved spec of the small-scale sizes changed with this entry.

## 2026-12-17, 5:01 and 5:05 PM PT — Kung fu bar raised to 20/20 (100/100 per form); theoretical top-speed walking knee motor added to the fictional ceiling

Per Craig (voice, Dec 17, 2026):

- **5:01 PM PT:** the kung fu acceptance bar rises from 19/19 clean per weight (95 runs per form) to **20/20 clean executions per form at each of the five weights (100/100 runs per form)**, on practice seeds only, passing C1–C10 at full speed. No criterion is loosened. The recommended 20th practice perturbation is `('seed11', dict(seed=11))`, disjoint from HOLD, FRESH, FLOOR_EVAL*, STAND_EVAL9, eval_sets9/10 and the stair held-out set. Craig chose to wait on the from-scratch kung fu controller rebuild so his other Grok account can start it on Friday, Dec 18. Details: `docs/HANDOFF_2026-12-16.md`, sections 0 and 4a.
- **5:05 PM PT:** "We should also throw walking at top speed. We should just create a theoretical motor, even if one doesn't exist, that matches the knee walking speed we need." A **theoretical / hypothetical top-speed walking knee motor** row is added to the fictional ceiling hardware (`docs/sim/FICTIONAL_HW_CEILING_2026-12-13.md`, section 3.1). It is fictional even if no real stock motor exists. Provisional values are the existing ceiling knee row, 20.8 rad/s (198.6 rpm) and 699 / 252 N·m, from the recorded 16.62 rad/s (158.7 rpm) knee speed in walking with all no-load speeds ×1.5. Top-speed walking at a chosen target (for example 2.0–3.0 m/s) is not yet measured; Friday's account measures the knee demand there and locks the row at demand × 1.25. No slot, part, mass, cost or controller change.

MuJoCo ESTIMATES, practice seeds only; held-out sets never run. Nothing pushed.

BASELINE.md not touched. No approved spec of the small-scale sizes changed with this entry.

## 2026-12-17, 5:14 PM PT — 1.35 m/s normal-walking custom knee motor folded into the kung fu hardware upgrade path

Per Craig (voice, Dec 17, 2026, 5:14 PM PT): "Okay, throw that one in there because honestly, custom, be like, custom costs hardly any more to get it walking normal speed."

- The custom knee motor sized for normal human walking, **1.35 m/s (about 3 mph)**, joins the Unit-1 kung fu hardware upgrade path. Today's stock Encos EC-A13720 knee (126 rpm, 11.4:1, $4,740 per pair) walks at about 0.65–0.80 m/s.
- **Combined normal-walk + kung fu knee (ESTIMATE):** about **315 rpm (33 rad/s)** no-load and **699 / 252 N·m** peak / continuous, which covers the normal-walk row (672 / 154 N·m, demand × 1.25) and the kung fu jump kick. Architecture about 4.6–6:1 QDD / planetary; about 4–5.5 kg each; $4,000–$8,000 per pair small batch or $6,000–$12,000 per pair prototype (ESTIMATE).
- Caveats: hip and ankle pitch torque and balance also bind at 1.35 m/s; a future long-step (about 0.72 m) controller would need only about 11 rad/s (105 rpm); a 72–96 V knee bus would roughly halve the peak current.
- Recorded in `docs/sim/FICTIONAL_HW_CEILING_2026-12-13.md`, section 3.1.1, and in `docs/HANDOFF_2026-12-16.md`, step 5. No slot, part, mass, cost or controller change in the repo. Nothing ordered or pushed.

BASELINE.md not touched. No approved spec of the small-scale sizes changed with this entry.

## 2026-12-17, 5:23 PM PT — Compliant 2 mm Dragon Skin 10 skin required in the kung fu scoring runs

Per Craig (voice, Dec 17, 2026, 5:23 PM PT): the silicone skin must be actually compliant during the Unit-1 kung fu scoring runs, not only modeled as mass.

- **Spec kept:** 2 mm Dragon Skin 10 (adopted 2026-12-12, `docs/overview/FULLSIZE_MASS_BUDGET.md`), about 4.45 kg. The base models m104–m109 already carry it as mass (full silicone body fill 4.3803 kg + silicone foot skin x2 0.071 kg = 4.451 kg); no mass changed.
- **Applied in `sim/mujoco/kungfu_zerofall.py` (configuration only):**
  - Compliant sole contact on the `L/R _ceil_sole` plate geoms, using the repo pad contact model of `sim/mujoco/walk_mode_model.py` (K = E A / t, E 0.4 MPa compressive ESTIMATE, solref time constant = 8 / sqrt(K), damping ratio 1.0, default solimp): 2 mm over the 0.40 x 0.22 m ceiling sole gives K 1.76e7 N/m and solref 0.001907 s / 1.0, with sole priority 1 so the floor does not override it. The yaw pivot under the plate is unchanged.
  - Body joint stretch resistance: the existing `*_skin` sleeve tendons are reset from the scaled small-L full-fill sleeve values to a 2 mm Dragon Skin 10 sleeve by the `sim/mujoco/walk_mode_model.py` formula (E 0.2 MPa, eta 0.1, six-foot radii; ESTIMATE), keeping the repo sleeve convention (hips and knees pleated at 10 %, ankle sleeves slack = 0, shoulders and elbows tight). Stiffness / damping N·m/rad: hip pitch and roll 0.512 / 0.00543, hip yaw 0.341 / 0.00362, knee 0.364 / 0.00387, ankle pitch and roll 0 / 0, shoulder pitch and roll 3.764 / 0.0399, elbow 3.583 / 0.0380; shoulder yaw gets a new tight torsion sleeve 2.509 / 0.0266 (ESTIMATE). There is no waist joint in this model. The controller's nominal model loads the same XML, so it sees the same skin.
  - Toes: the toe joints and toe silicone springs stay removed. The harness records that the near-massless toe links destabilised the 2 ms torque loop, `Model()` zeroes every joint stiffness, and the controller models contacts only on the sole plates. Not re-tested (no sim run). The toe zone of the sole gets the same compliant 2 mm contact.
  - The cached model file is now `<model>_kfpiv2_skin.xml`, so the old rigid-sole `*_kfpiv2.xml` caches are not reused.
- **Also landed in the same harness commit (Dec 17 stub / bypass audit, configuration only):** the Dec 16 scoring fixes (`mj_subtreeVel` before COM speed; strike-body velocity at the body frame origin; strike impulse for exactly 0.01 s by tick count; C10 speed floor at the Dec 15 reference), a real C10 block form check from `form_check`, the 20th practice seed `('seed11', dict(seed=11))`, a linear torque-speed envelope on the fictional ceiling curves (default on, `KF_TSENV=0` off), the approved kung fu C6 rows shoulder yaw 84.5 / 14, girdle elevation 152.6 / 19.3 and girdle protraction 123.1 / 12.6 N·m, and an opt-in sensor noise / latency hook (`KF_SENSORS=1`, default off). Not changed: source joint damping stays zeroed and joint ranges stay removed (fictional ceiling: ideal torque motors, ranges removed). The meta `body_skin.joints` stiffness values are the small-L model's, so the six-foot 2 mm sleeve values above are used instead.
- **Re-run needed:** every kung fu form result so far (horse stance, inward block, low block, straight punch at 19/19, and all other forms) was scored on the rigid sole and must be re-run under the compliant skin at the 20/20 (100/100 per form) bar. No sim was run for this change (Craig, 5:27 PM PT: configuration only).

MuJoCo ESTIMATES, practice seeds only; held-out sets never run. Nothing pushed.

BASELINE.md not touched. No approved spec of the small-scale sizes changed with this entry.

## 2026-12-17, about 5:36 PM PT — Body-to-body self-collision in the kung fu harness, and compliant-skin walking recalibration profile

Per Craig (voice, Dec 17, 2026, about 5:36 PM PT): wire self-collision into the kung fu harness and sim config first, then prepare the walking gait recalibration config for the compliant skin, then push. Configuration only, no sim run.

- **Self-collision, `sim/mujoco/kungfu_zerofall.py` (default ON, `KF_SELF_COLLIDE=0` off):** the body collision geoms had contype 2 / conaffinity 1, so they hit only the floor (contype 1 / conaffinity 2) and passed through each other. `build()` now sets conaffinity 3 on the 26 body collision geoms (floor bit 1 + body bit 2). The `L/R _ceil_sole` plates keep contype 1 / conaffinity 1 and still collide with the floor and with body geoms.
- **Excludes:** 54 per model: the 3 source excludes (pelvis - L/R shoulder_pitch, neck - head), all 45 parent-child body pairs, and 6 adjacent joint / socket pairs confirmed by a static `mj_forward` check: pelvis - L/R thigh (hip socket), pelvis - L/R upper_arm (shoulder socket), L/R forearm - L/R hand (wrist). Limb-to-limb and limb-to-torso pairs are not excluded.
- **Skin:** body collision geoms get the 2 mm Dragon Skin 10 pad contact (solref 0.001907 s / 1.0). Skin mass unchanged, 4.451 kg. New cache name `<model>_kfpiv2_skin_sc.xml`; `KF_SELF_COLLIDE=0` rebuilds the previous `<model>_kfpiv2_skin.xml` byte-identical.
- **Static check (compile + `mj_forward` only, all 5 models):** no socket contacts remain. With the arms hanging straight down (shoulder roll 0, start pose of every form) the arm boxes overlap the same-side leg: forearm - thigh about 79 mm, hand - shank about 65-69 mm, hand - thigh about 22-24 mm, forearm - pelvis 0.9 mm. Left active as real limb overlaps; they clear at about 0.2 rad outward shoulder roll. Friday must decide on start-pose arm clearance before trusting self-collision scores.
- **Walking recalibration profile (config only):** written as step 5b in `docs/HANDOFF_2026-12-16.md`: baseline `battery_v3`, 2 mm sole check (walk-mode pads default to heel 18 mm / forefoot 10 mm), and opt-in token sweeps for ankle pitch / roll and knee `kpg_`, `kvr`, `wfloor`, and sole solref, on practice seeds only. RETUNE_V3 stays the untouched default. The walking stack was not changed.
- No sim was run. Nothing ordered.

BASELINE.md not touched. No approved spec of the small-scale sizes changed with this entry.

## 2026-12-17, 5:44 PM PT — 11 deg outward shoulder roll baked into the kung fu start pose

Per Craig (voice, Dec 17, 2026, 5:44 PM PT): bake the about 11 deg outward shoulder roll into the kung fu start pose on both sides, to clear the forearm-thigh (about 79 mm) and hand-shank (about 65-69 mm) overlaps found by the self-collision static check. Commit and push. No sim run.

- **Applied in `sim/mujoco/kungfu_zerofall.py`:** `Model.q0` sets L shoulder roll +11 deg (+0.1920 rad) and R shoulder roll -11 deg (-0.1920 rad); outward is +L / -R. `KF_START_ROLL_DEG` overrides it (0 = old pose).
- Keyframe shoulder-roll values are offsets from `q0`, so the roll carries through every part of a form that does not key shoulder roll, and shifts keyed shoulder-roll moves by 11 deg.
- **Static check (compile + `mj_forward` only, m104-m109, self-collision on):** 0 self-collision contacts at the start pose; minimum non-excluded clearance 20.97 mm (forearm - thigh). 0.20 rad gives 25.11 mm but was not needed.
- RETUNE_V3 and the walking stack unchanged. No sim was run. Nothing ordered.

BASELINE.md not touched. No approved spec of the small-scale sizes changed with this entry.

## 2026-12-18, 9:00 AM PT — Opt-in compliant-skin walking preset `h6_s3_kv16_hy11` wired on top of RETUNE_V4

Roadmap Step 1 (daily 9:00 AM PT Unit-1 roadmap run): wired the winning compliant-skin walking preset `h6_s3_kv16_hy11` as an opt-in preset on top of `RETUNE_V4` in `sim/mujoco/six_foot_hipyaw_ctl.py`.

- **Preset tokens (`h6_s3_kv16_hy11`):** `+P:heel_deg=6+P:strike_deg=3+P:press=0+kvr=1.6+kpg_ankle_pitch=0.9+kpg_ankle_roll=0.9+kpg_hip_yaw=1.1` appended on top of `RETUNE_V4` (`RETUNE_V4_SKIN_TOKENS`, `retune_v4_preset('h6_s3_kv16_hy11')`, `retune_v4_skin()`, `battery_v4_skin`, `battery_v4_preset`, and `OPT_V4_PRESET=h6_s3_kv16_hy11`). Because `six_foot_retune.install` stores `kpg_*` in a dict and overwrites `ST['kvr']`, the trailing `kvr=1.6` and `kpg_hip_yaw=1.1` cleanly supersede the earlier `RETUNE_V4` values without mutating `RETUNE_V3` or plain `RETUNE_V4`.
- **Defaults unchanged:** `RETUNE_V3` (`sim/mujoco/six_foot_optapply.py`) remains completely untouched as the default controller, and plain `RETUNE_V4` (`battery_v4` without `OPT_V4_PRESET`) is unchanged.
- **Scope:** controller preset wiring only (sim ESTIMATES, practice batteries only; held-out eval sets untouched; no hardware, BOM, or mass change; nothing ordered).

BASELINE.md not touched. No approved spec of the small-scale sizes changed with this entry.

## 2026-12-18, about 11:40 AM PT — Roadmap Step 2: three quick-win visuals

Roadmap Step 2: added the three early visuals and their generator `sim/mujoco/roadmap_step2_visuals.py`, described in `docs/sim/ROADMAP_STEP2_VISUALS.md`.

- **Walking GIF / MP4:** flat practice run seed0 with the opt-in compliant-skin walking preset `h6_s3_kv16_hy11` on top of RETUNE_V4: strict, no fall, 0.7555 m/s (MuJoCo ESTIMATE). Rendered on the repo model `sim/mujoco/models/six_foot_L_scenarioC` (98.74 kg, ESTIMATE), because the 107.64 kg mass-cut model roots are not in the repo.
- **Slot-map diagram:** joint-actuator slots S01-S33 and system slot groups, from `docs/mechanical/SLOT_MAP_6FT_L.md` sections 2-3: 207 slots, 187 stock, 9 custom placeholders, 10 n/a, 1 deferred, 0 open.
- **Mass breakdown chart:** 107.64 kg (ESTIMATE) by category: actuators 60.50, frame / structure 17.32, electronics / power boards 7.93, covers 5.88, fasteners 5.65, battery 5.34, wiring / harness 5.02 kg. Scenario C category split plus the documented changes of `docs/overview/FULLSIZE_MASS_BUDGET.md` sections 11-23.
- RETUNE_V3 default, BASELINE.md, the held-out eval sets and all controllers are untouched. Nothing ordered.

BASELINE.md not touched. No approved spec of the small-scale sizes changed with this entry.

## 2026-12-18, about 1:05 PM PT — Roadmap Step 3: parametric full-size MuJoCo model and male / female skeletal-frame visual

Roadmap Step 3: added the continuously scaled parametric full-size model generator `sim/mujoco/fullsize_parametric.py`, the visual generator `sim/mujoco/fullsize_parametric_visual.py` and the side-by-side visual `docs/img/roadmap/fullsize_male_female_sml_comparison.png`, described in `docs/sim/ROADMAP_STEP3_PARAMETRIC_FULLSIZE.md`.

- **Model:** anchored on FS-M (1676 mm), FS-S (1524 mm) scaled down and FS-L (1830 mm) scaled up from the repo six-foot L Scenario C model (98.74 kg, ESTIMATE); continuous Medium-Small (1524-1676 mm) and Large-Medium (1676-1830 mm) bands; Standard and Heavy Duty tiers (HD mass x 1.1174, the small-scale HD / L skin-on mass ratio, spar walls x 1.5); male and female skeletal frames. Joint axes, limits and actuators preserved; kung fu self-collision setup carried over (44 excludes).
- **Checks (static mj_forward, ESTIMATE):** 12 core variants plus 1600 mm and 1753 mm male / female: 0 compile errors, no NaN, standing height within 0.001 mm of target, 0 self-collision contacts at the 11 deg outward shoulder-roll start pose. FS-M male 73.56 kg, female 69.17 kg; FS-HD-M male 82.20 kg, female 77.29 kg.
- Small-scale 450-600 mm models, RETUNE_V3 default, BASELINE.md and the held-out eval sets are untouched. Nothing ordered.

BASELINE.md not touched. No approved spec of the small-scale sizes changed with this entry.

## 2026-12-18, evening PT — Roadmap Step 4: kung fu re-score at the 20/20 bar under compliant skin, self-collision and 11 deg shoulder roll

Roadmap Step 4: added the re-score script `sim/mujoco/roadmap_step4_kf_rescore.py` and the results doc `docs/sim/ROADMAP_STEP4_KUNGFU_RESCORE.md`. The 11 kung fu forms were scored on the 20 practice perturbations for the six-foot L reference (repo Scenario C model, because the m104-m109 roots are not on this box) and the 12 core parametric variants (FS-S / FS-M / FS-L and FS-HD-S / FS-HD-M / FS-HD-L, male and female): 2,860 runs.

- **Result (MuJoCo ESTIMATE):** no target reaches 20/20 on every form. Best is 4 of 11 forms at 20/20 (six-foot L reference, FS-L male, FS-HD-L male, FS-HD-L female); the others reach 3 of 11. horse_stance, inward_block and low_block are 20/20 on every target. rising_block fails C6 (R_shoulder_pitch:speed) in every run without falling. punch_combo, roundhouse, low_sweep, spinning_heel_kick and jump_kick are 0/20 everywhere. 869 of 2,860 runs clean.
- **Female arm-leg clearance (ESTIMATE):** in horse_stance the female frames come within a median 0.12-0.30 mm of arm-leg contact and 6 of 20 runs per female variant have forearm-thigh contact, while male variants keep 11.6-17.4 mm with none. horse_stance still scores clean, so the rubric does not penalise these contacts.
- **Harness bug:** the committed `sim/mujoco/kungfu_zerofall.py` run() uses `m` and `L` before they exist (from eab1314), so every direct run raises UnboundLocalError. The Step 4 script moves that one statement at run time only; the harness file is not edited.
- **Step 4 script fix:** the ceiling sole plate of parametric targets after the first in a worker was scaled from an already scaled size; fixed before the matrix ran.
- Kung fu controller and move definitions unchanged (retune is Step 5). RETUNE_V3 default, BASELINE.md and the held-out eval sets are untouched. Nothing ordered. Not pushed.

BASELINE.md not touched. No approved spec of the small-scale sizes changed with this entry.

## 2026-12-18, about 10:20 PM PT — Roadmap Step 5 Milestone 1: rebuilt whole-body kung fu controller for stances, blocks, crane stance and straight punch

Roadmap Step 5 Milestone 1: fixed the harness init-order bug in `sim/mujoco/kungfu_zerofall.py` (the one statement that used `m` and `L` before they exist, from eab1314, moved to just after `L` is created), and added the Milestone 1 controller script `sim/mujoco/roadmap_step5_kf_controller.py` and the results doc `docs/sim/ROADMAP_STEP5_M1_KUNGFU_CONTROLLER.md`. The 6 Milestone 1 forms were scored on the 20 practice perturbations for the six-foot L reference and the 12 core parametric variants under the Step 4 physics: 1,560 runs, 0 errors.

- **Design picks (recommended):** female start-pose outward shoulder roll 15.0 deg (male variants and reference stay at 11.0 deg), female frame widths unchanged; rising_block return stroke 0.30 s -> 0.45 s; crane-wing arm guard on crane_stance; size-scaled CoP margin and contact-force floor; shoulder-yaw posture weight 300 -> 20; cosine-ramped damped recoil absorption with an outward shoulder-roll bell; stronger post-impact COM / tilt feedback; swing-leg lift-off re-basing.
- **Result (MuJoCo ESTIMATE):** 1,438 of 1,560 clean, against 869 of 1,560 on the same 6 forms in Step 4. horse_stance, inward_block, low_block and rising_block are 20/20 on every target; crane_stance 254/260 (6 mass-error misses); straight_punch 144/260 (0/20 on all S variants and FS-M female). 3 of 13 targets reach 20/20 on all 6 forms: FS-HD-M male, FS-L female, FS-HD-L female.
- **Female arm-leg clearance (ESTIMATE):** static start-pose clearance on the female variants 3.07-3.69 mm at 11 deg -> 33.10-39.75 mm at 15 deg. No female run of horse_stance, inward_block, low_block, rising_block or crane_stance has arm-leg contact (Step 4: forearm-thigh contact in 6/20 horse_stance and 5/20 of each block on every female variant).
- **Logging note:** the stored Milestone 1 `self_contacts` field is 0 in every row because of a wrong counter key in the script; `self_pairs` is correct and was used for the self-contact counts. The key is fixed for later runs.
- Milestone 1 is not locked: straight_punch on S and M and the crane_stance mass-error misses carry into Milestone 2 with punch_combo. RETUNE_V3 default, BASELINE.md and the held-out eval sets are untouched. Nothing ordered. Not pushed.

BASELINE.md not touched. No approved spec of the small-scale sizes changed with this entry.

## 2026-12-19, early morning PT — Roadmap Step 5 Milestone 2: crane stance lock, straight punch M/L lock, and punch combo stabilization

Roadmap Step 5 Milestone 2: updated `sim/mujoco/roadmap_step5_kf_controller.py` and added `docs/sim/ROADMAP_STEP5_M2_KUNGFU_CONTROLLER.md`. All 7 Milestone 1+2 forms were scored on the 20 practice perturbations across the six-foot L reference and the 12 core parametric variants under the Step 4 physics: 1,820 runs, 0 errors.

- **Design picks (recommended):** crane_stance weight-shift prep sh 1.5 s -> 1.7 s; non-strike forms retain the full M1 contact + torque-cap QP while strike forms use contact-only active-set Gi (final torques clipped via kf.ts_caps) to stop arm torque saturation from corrupting ground reaction forces; double-support normal-force floor 0.14 * m * g on strike forms; size-scaled recoil velocity barrier on elbow (14 rad/s) and shoulder_pitch (3.5 rad/s); +0.036 m feedforward forward COM pre-load before punch strikes on FS-S (s < 0.88); in-QP shoulder_yaw torque regularization (w_tsy = 0.35) and decoupled arm weights (w_syaw = 0.05, w_sp = 5.0, w_el = 40.0 M/L / 15.0 S, 0.30 s absorption) on punch_combo. Female 15.0 deg start-pose shoulder roll unchanged.
- **Result (MuJoCo ESTIMATE):** 1,475 of 1,820 clean (1,475 of 1,560 on the 6 M1 forms, up from 1,438 in M1 and 869 in Step 4), 0 falls and 0 female forearm-thigh contacts across all 1,560 runs of the 6 M1 forms.
  - 260/260 (20/20 on all 13 targets): horse_stance, inward_block, low_block, rising_block, and crane_stance (closing all 6 M1 mass-error misses).
  - straight_punch: 175/260, 0 falls, 0 arm-leg contacts (up from 144/260 in M1); 8 of 13 targets now reach 20/20 on all 6 M1 forms, FS-M female 15/20 (5 C4 misses), and all four FS-S variants pass C1/C2/C5/C6/C7/C8/C9/C10 with only an 11-14 ms C4 ZMP excursion (1-4 ms over the 10 ms bar) during the 10 ms 2,000 N impulse + skin rebound (plus 4 C3 misses on FS-S female).
  - punch_combo: 0/260 clean, 32 falls across 260 runs (down from ~260 falls in Step 4; 0 falls on six_foot_L_ref, FS-M male/female, FS-HD-M male, FS-HD-L male/female). In-QP shoulder_yaw regularization cleared shoulder_yaw RMS and shoulder_pitch speed C6 failures on six_foot_L_ref; remaining blockers are 0.12 s extension shoulder_pitch torque saturation (>20 ms at 500 N.m), C10 fist speed (8.2-8.5 vs 9.04-9.91 m/s without hip-yaw twist), and ZMP / FS-S arm-leg contacts under 4 x 20 N.s impulses.
- RETUNE_V3 default, BASELINE.md and the held-out eval sets are untouched. Nothing ordered. Not pushed.

BASELINE.md not touched. No approved spec of the small-scale sizes changed with this entry.

### 2026-12-19 — Roadmap Step 5 Milestone 2b: `punch_combo` trajectory redesign + Roadmap Steps 9–11 recorded (Jaden, local branch `jaden/roadmap-2026-12-18`)

- **Context:** Craig directed continuing directly on `punch_combo` by scaling the strike motion plan, timing, and weight shift rather than raising actuator caps.
- **What changed (`sim/mujoco/roadmap_step5_kf_controller.py`, `docs/sim/ROADMAP_STEP5_M2_KUNGFU_CONTROLLER.md`):**
  - Replaced `punch_combo`'s unstable `0.12 s` extension / `0.50 s` spacing / `±0.25 rad` planted-foot `hip_yaw` burst with a horse-stance 4-punch alternating `R/L` combo using `straight_punch`'s proven stroke (`0.15 s` extension, `0.15 s` hold, `0.30 s` return, `1.25 s` spacing, `L/R_hip_yaw = 0.0`, keeping `J = 20.0 N·s` per strike untouched) and unified strike QP weights.
  - Added mass-scaled forward COM pre-load (`+0.036 m` for `s < 0.88` FS-S frames, `+0.026 m` for `FS-M-female` `mass < 72 kg` on `punch_combo`) and sequential XML cache pre-warming in `run_all()`.
- **Result (MuJoCo ESTIMATE, 260 practice runs on `punch_combo` + sanity check on the 6 M1 forms):**
  - `punch_combo`: **151/260 clean, 0 falls, 0 errors, 0/260 C10 misses, 2/260 C6 misses, 3/260 arm-leg runs** (up from 0/260 clean, 32 falls, 156 arm-leg runs in M2).
  - 4/13 targets now hit **20/20 on all 7 M2 forms (140/140)**: `six_foot_L_ref`, `FS-HD-M-male`, `FS-L-male`, `FS-HD-L-male`; `FS-L-female` and `FS-HD-L-female` 19/20; `FS-M-male` 18/20; `FS-HD-M-female` 15/20.
  - Combined M2b 7-form total: **1,626/1,820 clean (89.3%), 0 falls across all 1,820 runs**.
  - All four `FS-S-*` frames (`44–56 kg`) achieve 0 falls, 0 self-contacts (0/80), 0 C6, 0 C10, and 100% clean CoP (`C4_cop_ok = True`); the remaining 1–5 ms C4 COM-ZMP overshoot (`11–15 ms` vs `10 ms` bar) is a documented compliant-skin relaxation bound immediately following the 10 ms unscaled `2,000 N` external impulse.
- **Roadmap additions approved by Craig (2026-12-19, queued after Step 8):**
  - **Step 9:** Triple backflip capability.
  - **Step 10:** Arnold Schwarzenegger persona reskin (visual skin and proportions).
  - **Step 11:** Voice line system capable of saying "I'll be back".
- `RETUNE_V3` default, BASELINE.md, and the held-out eval sets are untouched. Nothing ordered. Not pushed.

### 2026-12-19 — Roadmap Step 5 Milestone 2c: Craig-approved mass-scaled strike impulse across the parametric full-size ladder (Jaden, local branch `jaden/roadmap-2026-12-18`)

- **Decision (Craig, 2026-12-19):** Scale the external strike-impulse test `J` proportionally by body mass `m / m_ref` across the parametric full-size ladder (`m_ref = 100.699 kg` for `six_foot_L_ref`, so `six_foot_L_ref` stays at exact `20.00 N·s`, heavier `FS-HD-L-male` scales upward to `21.63 N·s` and `FS-HD-L-female` to `20.37 N·s`, M frames scale to `14.08–16.66 N·s`, and S frames scale to `10.63–12.58 N·s`).
- **Implementation (`sim/mujoco/roadmap_step5_kf_controller.py`, `docs/sim/ROADMAP_STEP5_M2_KUNGFU_CONTROLLER.md`):**
  - Added `STEP5_SCALE_IMPULSE_BY_MASS=1` (default; `=0` reproduces the unscaled 20.0 N·s M2b mode) strictly inside `sim/mujoco/roadmap_step5_kf_controller.py`; `sim/mujoco/kungfu_zerofall.py` default unscaled behavior and all held-out eval sets remain untouched.
  - With uniform `J / m` across all 13 targets, the unscaled-impulse forward COM pre-load (`dx`) is disabled when mass scaling is active.
- **Verified Results (MuJoCo ESTIMATE, 520 strike runs + 5-locked-form sanity check):**
  - `straight_punch`: **251/260 clean (96.5%), 0 falls, 0 self-contacts, 0 arm-leg contacts** (up from 175/260 unscaled M2b); 11/13 targets at 20/20 (all 9 M/L frames + `FS-S-female` + `FS-HD-S-female`).
  - `punch_combo`: **248/260 clean (95.4%), 0 falls, 0 arm-leg contacts, 0 C6, 0 C10** (up from 151/260 unscaled M2b); 9/13 targets at 20/20, 2 more at 19/20.
  - Combined M2c 7-form total: **1,799/1,820 clean (98.85%), 0 falls, 0 arm-leg contacts across all 1,820 runs** (up from 1,626/1,820 unscaled M2b and 1,475/1,820 M2). 9 of 13 targets hit a perfect 140/140 (including `FS-HD-L-male` at `21.63 N·s`, `FS-S-female`, `FS-HD-S-female`, and `FS-M-female`).
  - All 21 remaining misses out of 520 strike runs are strictly C4 COM-ZMP with 100% clean CoP (`C4_cop_ok = True`): `FS-S-male` (4 SP, 5 PC), `FS-HD-S-male` (5 SP, 5 PC), and `seed8` only on `FS-L-female` and `FS-HD-L-female`.
- `RETUNE_V3` default, BASELINE.md, and the held-out eval sets are untouched. Nothing ordered. Not pushed.

### 2026-12-19 — Roadmap Step 5 Milestone 2d: punch extension 0.15 s -> 0.17 s closes the last 21 C4 misses (Jaden, local branch `jaden/roadmap-2026-12-18`)

- **Context:** Craig asked to clean up the last 21 C4 COM-ZMP misses (all with clean CoP) so all 7 forms reach 20/20 on all 13 targets.
- **Change (`sim/mujoco/roadmap_step5_kf_controller.py`):** `straight_punch` and `punch_combo` extension lengthened from `0.15 s` to `0.17 s` by starting 0.02 s earlier; hit times, hold, return, mass-scaled impulse, and all locked eval criteria unchanged. Forward COM pre-load and start-shoulder-roll changes were tried and rejected (did not close the misses without regressions).
- **Result (MuJoCo ESTIMATE, 520 strike runs + locked-form sanity check):** `straight_punch` **260/260**, `punch_combo` **260/260**, 0 falls, 0 errors, 0 self-contacts, 0 arm-leg contacts. Combined 7-form total **1,820/1,820** (up from 1,799/1,820 in M2c).
- `sim/mujoco/kungfu_zerofall.py`, `RETUNE_V3` default, BASELINE.md, and the held-out eval sets are untouched. Nothing ordered.

## 2026-12-13, about 8:35 AM PT — RSU ankle re-tune pass 2, daily step 5 (Jade, branch auto-opt-ankle-2026-12-13; auto-run under Craig's daily routine)

Scheduled daily run (7:52 AM PT). Continues the 2026-12-12 stance-width pass. Practice and tuning sets only, 2 processes at nice 19, 576 runs, 7:54-8:16 AM PT. All numbers are MuJoCo sim ESTIMATES. Commits on the branch: `5c3f0e8` (code `sim/mujoco/rsu_tune.py --stance2` / `--export-stance2`, results `sim/mujoco/results/ankle_retune_2026-12-13.json`, results README row) and `554ab86` (write-up `docs/sim/ANKLE_RETUNE_2026-12-13.md`, docs README row, root README mention).

- Strict stays 0 at every size (no fall, end tilt 10 deg or less, RSU clearance 20 mm or more, speed at least 50 % of planned). The 20 mm margin is unchanged.
- Lever: stance width dw per side paired with the existing gains. L (around dw 30 mm, k_ank 2): dw 40 / 50 mm with k_ank 2 and 1, and dw 30 / 40 mm with knee_kp x1.15. The other five sizes (around the round-4 pick): dw 0 / 5 / 10 mm with knee_kp x0.85 and x1.15.
- **No candidate adopted at any size; every 12-12 pick of record stays** (L dw 30 mm, about 6.0 deg hip roll, k_ank 2; round-4 picks elsewhere). Best L candidate, dw 40 mm (about 8.0 deg): worst upright clearance on the stand set -33.0 -> -14.4 mm (best run -7.3 mm), but upright runs over the 48 practice runs 22 -> 16, so the pass rule rejects it. HD-M and HD lose 7-9 upright runs with the knee_kp steps; S, HD-S and M show no net gain.
- Randomization widened one step (the 12-12 pass was stable): new practice set WIDE2, seeds 50-55, friction x0.45, pelvis mass +8 %, knee x0.965 / x1.035 and two combined runs. The records hold under it (WIDE2 upright of 6 at the record: L 2, HD 3, HD-M 5, S / HD-S / M 0). Push, terrain and latency are still not supported by the runner.
- No held-out set was run (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, eval_sets10, stair held-out). No hardware or spec change. This branch is not merged; main waits for Craig.
- Jade's call for Craig's review: keep all 12-12 picks; next pass tries L at 35 mm with an ankle-roll stabilizer gain step, WIDE2 kept unless a pass regresses.

No approved spec changed with this entry.

## 2026-12-14, about 8:30 AM PT — RSU ankle re-tune pass 3, daily step 5 (Jade, branch auto-opt-ankle-2026-12-14; auto-run under Craig's daily routine)

Scheduled daily run (7:46 AM PT). Continues the 2026-12-13 pass (branch auto-opt-ankle-2026-12-13, not merged; its `--stance2` code is carried into this branch). Practice and tuning sets only, 2 processes at nice 19, 612 runs, 7:51-8:07 AM PT. All numbers are MuJoCo sim ESTIMATES. Commit on the branch: `9aed3c3` (code `sim/mujoco/rsu_tune.py --stance3` / `--export-stance3` and the `k_roll_f` candidate key, results `sim/mujoco/results/ankle_retune_2026-12-14.json`, results README row, write-up `docs/sim/ANKLE_RETUNE_2026-12-14.md`).

- Strict stays 0 at every size (no fall, end tilt 10 deg or less, RSU clearance 20 mm or more, speed at least 50 % of planned). The 20 mm margin is unchanged.
- Lever: stance width dw per side paired with the walk controller's lateral ankle-roll DCM feedback gain k_ank_roll (k_roll_f x the pick's value). L: dw 35 mm with k_roll_f 1.0 / 1.25 / 1.5, dw 30 mm with 1.25 / 1.5, dw 40 mm with 1.5. Other sizes: dw 0 mm with 0.75 / 1.25 / 1.5, dw 5 mm with 1.0 / 1.25 / 1.5.
- **Adopted (pass rule met): HD-M** k_roll_f 1.25 (k_ank_roll -2.763 -> -3.453 rad/m), dw 0: upright 35 -> 37 of 54 practice runs, WIDE3 2 -> 6 of 6, stand 9 -> 14 of 19. **M** dw 5 mm (about 1.1 deg hip roll) with k_roll_f 1.5 (k_ank_roll -4.113 -> -6.169 rad/m): upright 5 -> 7 of 54.
- Not adopted: S (14 -> 12), HD-S (0 -> 0, nothing stands), L (24 -> 17; best candidate dw 30 mm, k_roll_f 1.5 narrows the worst stand clearance -33.0 -> -22.4 mm but loses 6 stand runs), HD (43 -> 37). These keep their 12-13 picks (L dw 30 mm, k_ank 2; round-4 picks elsewhere).
- Randomization widened one step (the 12-13 pass was stable): new practice set WIDE3, seeds 60-65, friction x0.40, pelvis mass +9 %, knee x0.955 / x1.045 and two combined runs. WIDE3 upright of 6 at the 12-13 records: HD 3, HD-M 2, L 2, S / HD-S / M 0. Push, terrain and latency are still not supported by the runner.
- No held-out set was run (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, eval_sets10, stair held-out). No hardware or spec change. This branch is not merged; main waits for Craig.
- Jade's call for Craig's review: adopt the HD-M and M candidates on this branch; next pass widens randomization one more step and tries the ankle-roll gain at L with dw 25-30 mm and roll-limit steps.

No approved spec changed with this entry.

## 2026-12-15, about 8:20 AM PT — RSU ankle re-tune pass 4, daily step 5 (Jade, branch auto-opt-ankle-2026-12-15; auto-run under Craig's daily routine)

Scheduled daily run (7:49 AM PT). Continues the 2026-12-14 pass (branch auto-opt-ankle-2026-12-14, not merged; its `--stance3` code and `k_roll_f` key are carried into this branch). Practice and tuning sets only, 2 processes at nice 19, 7:50-8:07 AM PT. All numbers are MuJoCo sim ESTIMATES. Write-up `docs/sim/ANKLE_RETUNE_2026-12-15.md`, code `sim/mujoco/rsu_tune.py --stance4` / `--export-stance4` (new candidate key `roll_lim_f`), results `sim/mujoco/results/ankle_retune_2026-12-15.json`.

- Strict stays 0 at every size (no fall, end tilt 10 deg or less, RSU clearance 20 mm or more, speed at least 50 % of planned). The 20 mm margin is unchanged.
- Lever: ankle-roll DCM gain (k_roll_f) fine steps, a new ankle-roll clip step (roll_lim_f 1.5 / 2.0 = 7.5 / 10 deg), and stance width dw 5-30 mm, 6 candidates per size around the 12-14 records.
- **Nothing adopted.** Best candidate vs record, upright runs of 60: S 14 -> 13, HD-S 0 -> 0, M 7 -> 6, HD-M 43 -> 39, L 26 -> 21, HD 46 -> 43. All six sizes keep the 12-14 picks of record.
- Randomization widened one step (the 12-14 pass was stable): new practice set WIDE4, seeds 70-75, friction x0.35, pelvis mass +10 %, knee x0.945 / x1.055 and two combined runs. WIDE4 upright of 6 at the kept records: HD 3, HD-M 2, L 2, S / HD-S / M 0. Push, terrain and latency are still not supported by the runner.
- No held-out set was run (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, eval_sets10, stair held-out). No hardware or spec change. This branch is not merged; main waits for Craig.
- Jade's call for Craig's review: nothing to merge from this pass; the roll-lever space looks exhausted, so the next pass should try a different lever (trunk pitch or swing-knee lift) and widen randomization to WIDE5.

No approved spec changed with this entry.

## 2026-12-16, about 8:15 AM PT — RSU ankle re-tune pass 5, daily step 5 (Jade, branch auto-opt-ankle-2026-12-16; auto-run under Craig's daily routine)

Scheduled daily run (7:46 AM PT). Continues the 2026-12-15 pass (branch auto-opt-ankle-2026-12-15, not merged; its `--stance4` code is carried into this branch). Practice and tuning sets only, 2 processes at nice 19, 7:48-8:05 AM PT, 684 runs. All numbers are MuJoCo sim ESTIMATES. Write-up `docs/sim/ANKLE_RETUNE_2026-12-16.md`, code `sim/mujoco/rsu_tune.py --stance5` / `--export-stance5`, results `sim/mujoco/results/ankle_retune_2026-12-16.json`. Part 1 commit 1b7c9a9.

- Strict stays 0 at every size (no fall, end tilt 10 deg or less, RSU clearance 20 mm or more, speed at least 50 % of planned). The 20 mm margin is unchanged.
- Lever (12-15 next-pass note): trunk pitch (+-0.05 rad), swing-knee lift (x0.8 / x1.25 of the record's swing-knee multiplier) and a stance-width step (dw +5 mm per side; L 30 -> 25 mm), 6 candidates per size around the 12-15 records.
- **Adopted (pass rule met): HD-M** trunk -0.05 rad (about 2.9 deg backward lean): upright 45 -> 51 of 60 practice runs, WIDE5 0 -> 2 of 6. **L** trunk +0.05 rad (about 2.9 deg forward lean), dw 30 mm kept: upright 28 -> 30 of 60, WIDE5 2 -> 3 of 6.
- Not adopted: S (14 -> 11), M (7 -> 5), HD (49 -> 43, dw 5 mm candidate), HD-S (0 -> 0). These keep the 12-15 picks of record.
- Randomization widened one step (the 12-15 pass was stable): new practice set WIDE5, seeds 80-85, friction x0.30, pelvis mass +11 %, knee x0.935 / x1.065 and two combined runs. Push, terrain and latency are still not supported by the runner.
- No held-out set was run (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, eval_sets10, stair held-out). No hardware or spec change. This branch is not merged; main waits for Craig.
- Jade's call for Craig's review: adopt the HD-M and L trunk-pitch candidates on this branch; next pass widens randomization one more step and tries trunk-pitch fine steps around the new records.

No approved spec changed with this entry.

## 2026-12-17, about 8:20 AM PT — RSU ankle re-tune pass 6, daily ankle auto-tune, step 5 (Jade, branch auto-opt-ankle-2026-12-17; under Craig's standing instruction for the daily ankle auto-tune, set up Dec 12, 2026, 1:54 AM PT)

Scheduled daily run (7:48 AM PT). Continues the 2026-12-16 pass (branch auto-opt-ankle-2026-12-16, head 3f847d1, not merged; its `--stance5` code is carried into this branch). Practice and tuning sets only, 2 processes at nice 19, 7:50-8:09 AM PT, 720 runs. All numbers are MuJoCo sim ESTIMATES. Write-up `docs/sim/ANKLE_RETUNE_2026-12-17.md`, code `sim/mujoco/rsu_tune.py --stance6` / `--export-stance6`, results `sim/mujoco/results/ankle_retune_2026-12-17.json`. Part 1 commit 5e72f9a.

- Strict stays 0 at every size (no fall, end tilt 10 deg or less, RSU clearance 20 mm or more, speed at least 50 % of planned). The 20 mm margin is unchanged.
- Lever (12-16 next-pass note): trunk-pitch fine steps around the 12-16 records (HD-M -0.03 / -0.07 / -0.01 / -0.09; L +0.03 / +0.07 / +0.01 / +0.09; trunk +-0.03, +-0.07 and -0.05 elsewhere) and a stance-width step (dw +5 mm per side; L 30 -> 35 mm), 6 candidates per size.
- **Nothing adopted.** Upright of 72 practice runs (stand 19, floors 11, uphill 12, WIDE1-5 30), record -> best candidate: S 14 -> 12, HD-S 0 -> 0, M 7 -> 6, HD-M 53 -> 48 (trunk -0.09), L 33 -> 32 (trunk +0.09), HD 51 -> 45 (dw 5 mm). Every size keeps its 12-16 pick of record.
- Randomization widened one step (the 12-16 pass was stable): new practice set WIDE6, seeds 90-95, friction x0.25, pelvis mass +12 %, knee x0.925 / x1.075 and two combined runs. Push, terrain and latency are still not supported by the runner.
- No held-out set was run (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, eval_sets10, stair held-out). No hardware or spec change. This branch is not merged; main waits for Craig.
- Jade's call for Craig's review: keep the 12-16 records; next pass widens randomization one more step and scores the runner-up selection candidates on the full practice sets.

No approved spec changed with this entry.

## 2026-12-21, about 2:50 PM PT — Roadmap Step 5 finished: 107.64 kg kung fu kick and punch retune locked at 1,560/1,560, prepared for GitHub (Jaden, branch jaden/step5-10764kg-complete-2026-12-21)

Craig's standing instruction (Dec 20, 5:06 PM PT and 7:30 PM PT): once the Step 5 107.64 kg strict-mode retuning finishes, push all Step 5 work to GitHub, then move on to Step 6.

- Step 5 locked at 260/260 upright and 260/260 strict on each of the 6 moves (straight_punch, punch_combo, jump_kick, roundhouse, low_sweep, spinning_heel_kick), 1,560/1,560 total, 0 errors, across all 13 models. Linux-canonical MuJoCo ESTIMATES, practice perturbations only.
- Final controller: `sim/mujoco/step5_10764_retune/checkpoints/v8_spin_linuxcanon_260_LOCK_ALL13.py` (md5 e85815252693ed7b75d1ab1a940fa625). Per-move lock checkpoints v0 (punches), v2 (jump_kick), v3 (roundhouse) and v4 (low_sweep) are kept beside it.
- The 13 kick models are uniformly mass- and inertia-scaled copies (k = 107.64 / 97.687458), an ESTIMATE, not the documented part-by-part mass placement.
- Step 5 Milestone 3 kicks (through M3k, 1,040/1,040 upright on the original-mass models) were only on the local branch `jaden/roadmap-2026-12-18`. The M3k controller is added as a copy, `sim/mujoco/step5_10764_retune/roadmap_step5_kf_controller_m3k.py`, with its write-up `docs/sim/ROADMAP_STEP5_M3_KUNGFU_KICKS.md`.
- Protected originals untouched: `sim/mujoco/roadmap_step5_kf_controller.py`, `sim/mujoco/kungfu_zerofall.py`, original kick models and results. BASELINE.md not touched. No held-out set was run (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, eval_sets10, stair held-out). The male vs female skeleton comparison renders are not included (Craig ruled them out, Dec 21, 2:14 PM PT).
- Steps 6, 7, 8, 10 and 11 commits that sit on the local `jaden/roadmap-2026-12-18` branch are not part of this Step 5 push.

No approved spec changed with this entry.

## 2026-12-21, about 6:20 PM PT — Roadmap Step 6 Milestone 3: 107.64 kg knee walking retune finished at 58/58, pushed to GitHub (Jaden, branch jaden/step6-10764-complete)

Craig asked for the verified Step 6 Milestone 3 (107.64 kg basis) results to be pushed to GitHub on a feature branch PR, following the standing repo rules, and asked that the push wait until the 13-target matrix was fully cleared. An earlier local attempt with the 37/39 result was stopped before anything reached GitHub; this entry records the final 58/58 result.

- 19-run flat practice battery (`six_foot_L_ref`, 110.99 kg): 19/19 upright and 19/19 strict, 0 errors. Median speed 0.7801 m/s; knee RMS mean/max 87.92 / 91.33 N·m (under 120 N·m continuous); knee peak speed max 13.09 rad/s (under 13.195 rad/s no-load); knee peak torque 358.2 N·m. Linux-canonical MuJoCo ESTIMATES, practice sets only.
- 13-target matrix (39 runs): 39/39 upright and 39/39 strict, 0 errors; all 13 of 13 targets at 3/3 strict, including `FS-HD-M-female` and `FS-S-female`. Mean speed 0.6639 m/s, max 0.8043 m/s; knee RMS max 95.5 N·m, knee peak speed max 13.09 rad/s. Total across both batteries: 58/58 upright and 58/58 strict, 0 errors.
- Progress: battery strict 7/19 at the Step 6 default baseline, 17/19 at Milestone 2, 19/19 at Milestone 3; matrix strict 12/39, 29/39, 39/39.
- Final config: `sim/mujoco/step6_10764_retune/configs/cfg_m3_final.json`. The 13 walking models are uniformly mass- and inertia-scaled copies (k = 107.64 / 95.757019), an ESTIMATE, with the `link_mm` fix (link_mm is a float, so the original code never scaled it per variant).
- Speed: closed-loop DCM fast-walk top strict speed 0.8447 m/s (`six_foot_L_ref`) and 0.8230 m/s (`FS-L-male`); DCM walker ceiling around 0.85–0.90 m/s. 1.35–3.0 m/s needs a running / MPC controller (inverse-dynamics envelope saved in the folder).
- The original Step 6 controller and write-up were only on the local branch `jaden/roadmap-2026-12-18`. They are added as copies: `sim/mujoco/step6_10764_retune/roadmap_step6_knee_walk.py` and `docs/sim/ROADMAP_STEP6_KNEE_WALK.md`. The Milestone 3 write-up is `docs/sim/ROADMAP_STEP6_10764_M3_KNEE_WALK.md`.
- BASELINE.md not touched. No held-out set was run (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, eval_sets10, stair held-out). No hardware or spec change.

No approved spec changed with this entry.

## 2026-12-22, about 1:35 AM PT — Roadmap Step 8: 107.64 kg clothed relearning finished at 690/690, pushed to GitHub (Jaden, branch step8-clothed-relearning-690)

Craig's standing instruction: push each roadmap step to GitHub when it is finished, then pause after Step 8 before Step 9 so the OpenWebUI 3D Avatar Studio can be worked on.

- Step 8 locked at 690/690 (100.0%, 0 errors): Suite 1 walking 270/270 strict, Suite 2 kung fu 336/336 upright, Suite 3 throws 84/84 upright. Linux-canonical MuJoCo ESTIMATES on the 107.64 kg basis, practice sets only.
- Walking strict by outfit, relearned: bare 39/39, tier1 39/39, tier2 39/39, tier3 39/39, mix_heavy_top_flipflops 39/39, mix_light_top_boots 39/39, mini_skirt_heels 18/18, wedding_dress_train 18/18. Unadapted clothed walking ranged from 4/18 to 15/39 strict.
- Garment-equivalence live MuJoCo check: 12/12 strict across male_briefs_barefoot, male_briefs_flipflops, female_underwear and female_bikini.
- Files: sim/mujoco/step8_10764_clothed_relearning/ (index README in that folder); write-up docs/sim/ROADMAP_STEP8_10764_CLOTHED_RELEARNING.md. Visual #6 is committed as an SVG copy because the connector push path takes text files only.
- BASELINE.md not touched. No held-out set was run. No hardware or approved spec change. Step 9 is not started.

No approved spec changed with this entry.

## 2026-12-22, about 5:45 AM PT — Roadmap Step 9: 107.64 kg variable-speed locomotion ladder finished at 1,620/1,620 strict, pushed to GitHub (Jaden, branch step9-variable-speed-locomotion)

Craig authorized executing Roadmap Step 9 (5-tier variable-speed locomotion ladder + smooth speed transitions across all 13 full-size targets and all Step 8 clothing sets including flip-flops) and pushing each finished roadmap step to GitHub via PR with immediate feature-branch deletion after merge.

- Step 9 locked at **1,620/1,620 upright and 1,620/1,620 strict (100.0%, 0 errors)** across 540 model-outfit-profile cells × 3 practice seeds (`seed0`, `seed1`, `seed2`). Linux-canonical MuJoCo simulation ESTIMATES on the 107.64 kg basis, honest rated B-lite torque-speed curves (`honest=True`), practice sets only.
- 6 profiles (270/270 strict each): `tier1_normal_walk` (top sustained 0.741 m/s / 1.66 mph), `tier2_fast_walk` (1.121 m/s / 2.51 mph), `tier3_jog` (1.468 m/s / 3.28 mph), `tier4_run` (1.517 m/s / 3.39 mph, peak 2.232 m/s / 4.99 mph), `tier5_sprint` (top sustained 1.859 m/s / 4.16 mph, top peak 2.416 m/s / 5.40 mph on `FS-L-female` bare; `six_foot_L_ref` bare 1.543 m/s / 3.45 mph sustained, 2.278 m/s / 5.10 mph peak; up to 42.2% aerial flight), and `tier6_transition` (smooth Stand → Walk → Fast Walk → Jog → Run → Sprint → Decel → Stand, peak 2.047 m/s / 4.58 mph).
- All 8 outfits 100% strict (0 errors): `bare` 234/234, `tier1` (flip-flops) 234/234, `tier2` (sneakers) 234/234, `tier3` (boots+gloves) 234/234, `mix_heavy_top_flipflops` 234/234, `mix_light_top_boots` 234/234, `mini_skirt_heels` 108/108, `wedding_dress_train` 108/108.
- Hardware/thermal limits satisfied across all 1,620 runs: max knee RMS 113.7 N·m (≤ 120 N·m), max knee speed 9.78 rad/s (< 13.195 rad/s), max end tilt 9.3° (≤ 10.0°), all stage clearances ≥ required `CLEAR_MM`.
- Files: `sim/mujoco/step9_10764_variable_speed/` (controller, verification script, `step9_final_cfg.json`, `step9_verify_1620_summary.json`, Visual #7 SVG) and `docs/sim/ROADMAP_STEP9_10764_VARIABLE_SPEED.md`.
- BASELINE.md not touched. No held-out set was run (`HOLD`, `FRESH`, `FLOOR_EVAL*`, `STAND_EVAL9`, `eval_sets9`, `eval_sets10`, stair held-out). No hardware or approved spec change.

No approved spec changed with this entry.
