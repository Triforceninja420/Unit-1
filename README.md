# Unit-1: Six-Foot Humanoid Robot (design repository)

[![CI](https://github.com/Triforceninja420/Unit-1/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Triforceninja420/Unit-1/actions/workflows/ci.yml)
![Roadmap Step 5](https://img.shields.io/badge/Roadmap_Step_5-1%2C560%2F1%2C560_locked_(simulation_estimate)-brightgreen)
![Roadmap Step 6](https://img.shields.io/badge/Roadmap_Step_6-58%2F58_locked_(simulation_estimate)-brightgreen)
![Roadmap Step 8](https://img.shields.io/badge/Roadmap_Step_8-690%2F690_locked_(simulation_estimate)-brightgreen)
![Rev C fab package](https://img.shields.io/badge/Rev_C_fab_package-12_full--size_variants-blue)
![DeepMimic locomotion](https://img.shields.io/badge/DeepMimic_locomotion-Stage_4_peaked_ckpt__0950;_Stage_4B_v3d_finishing_now_(simulation_estimate)-yellow)
![Design stage](https://img.shields.io/badge/stage-design_and_specs%2C_nothing_built_yet-lightgrey)

## Watch the T-800 in action

![Sprint](https://img.shields.io/badge/Sprint-18_MPH-red)
![High jump](https://img.shields.io/badge/Standing_high_jump-6_ft-orange)
![Long jump](https://img.shields.io/badge/Sprint_long_jump-32_ft-gold)
![Kung fu](https://img.shields.io/badge/Kung_fu-10_moves-purple)

Three MuJoCo showcase sims you can run on your own computer. Each one opens a 3D viewer and loops, so you can orbit the camera and watch the T-800 from any angle.

| Sim | What you'll see |
| :--- | :--- |
| **T-800_Runs** | Walks at about 3 MPH, power walks at 6, jogs at 12, and opens up into an **18 MPH sprint** before slowing back down. |
| **T-800_Jumps** | A **6 ft high jump** from a standstill, then a **32 ft sprint long jump** that lands straight back into a full sprint. |
| **T-800_Kung-Fu** | Ten martial-arts moves, from combos and kicks to a flying jump kick. |

```
pip install -r sim/robo_rampage_locomotion/requirements.txt
python sim/robo_rampage_locomotion/T-800_Runs.py
python sim/robo_rampage_locomotion/T-800_Jumps.py
python sim/robo_rampage_locomotion/T-800_Kung-Fu.py
```

> **Note:** `T-800_Kung-Fu` is a first pass. We are polishing up the kung fu next week.

These are showcase simulations (ESTIMATE), not measured hardware results. Setup details and what is physics-driven are in [`sim/robo_rampage_locomotion/README.md`](sim/robo_rampage_locomotion/README.md).

Unit-1 is Craig Ralls's personal humanoid robot build, separate from the DittoBot swarm project. The active design on `main` is the **Rev C full-size humanoid lineup** (12 variants across standard and heavy-duty male and female in L 1830 mm, M 1676 mm, and S 1524 mm, anchored on the six-foot L `FS-L-male` at 107.64 kg ESTIMATE): an articulated humanoid endoskeleton with a removable skin, tendon-driven hands and five-toe feet. The repository holds the **Rev C full-size fabrication package** (`cad/fab_package_fullsize/`, 825 files across all 12 variants), the slot map and mass budget, the earlier six-foot L rev B frame CAD, the MuJoCo simulations, the buildability tooling, and the earlier 450–600 mm small-scale design (six sizes S, HD-S, M, HD-M, L, HD) with its OpenSCAD CAD, ESP32-S3 stand firmware and builder's guides.

Nothing has been built or measured. Every mass, cost, torque, sim and timeline figure is an estimate unless it is labeled otherwise; estimates are marked ESTIMATE.

**Contents:** [T-800 showcase](#watch-the-t-800-in-action) · [Quick navigation](#quick-navigation) · [What Unit-1 is](#what-unit-1-is) · [Current status](#current-status-main-dec-21-2026) · [Main history](#main-history-dec-13-2026) · [Frame CAD rev B](#frame-cad-rev-b) · [Motor setup](#motor-setup-six-foot-l) · [Roadmap decisions](#roadmap-decisions-implemented-in-pr-89) · [Roadmap order](#roadmap-order) · [Build, run and contribute](#how-to-build-run-tools-and-contribute) · [Repository layout and file index](#repository-layout) · [Gallery](#gallery-craigs-renders) · [Small-scale design](#small-scale-design-450600-mm-kept-for-the-record)

## Quick navigation

| Area | Start here | What it covers |
| :--- | :--- | :--- |
| T-800 showcase sims | [`sim/robo_rampage_locomotion/README.md`](sim/robo_rampage_locomotion/README.md) | Runnable MuJoCo showcases: 18 MPH sprint, 6 ft high jump, 32 ft long jump, and kung fu |
| Rev C full-size fab package | [`cad/fab_package_fullsize/README.md`](cad/fab_package_fullsize/README.md) | 12 full-size variants (standard and heavy-duty, male and female, in S 1524 mm, M 1676 mm and L 1830 mm): STEP models, BOMs, parts lists, draft drawings and build guidance (ESTIMATE). File index: [`cad/README.md`](cad/README.md) |
| Six-foot L frame CAD rev B | [`cad/frame_6ftL/revB/README.md`](cad/frame_6ftL/revB/README.md) | The rev B frame fabrication CAD that the full-size package builds on |
| Step 5 kicks and punches, 107.64 kg retune | [`sim/mujoco/step5_10764_retune/README_STEP5_10764_RETUNE.md`](sim/mujoco/step5_10764_retune/README_STEP5_10764_RETUNE.md) | Locked at 1,560/1,560 upright and strict across all 6 moves and 13 models (Linux-canonical simulation ESTIMATE); final controller `sim/mujoco/step5_10764_retune/checkpoints/v8_spin_linuxcanon_260_LOCK_ALL13.py` |
| Step 5 Milestone 3 kicks | [`docs/sim/ROADMAP_STEP5_M3_KUNGFU_KICKS.md`](docs/sim/ROADMAP_STEP5_M3_KUNGFU_KICKS.md) | Write-up of the four kung fu kicks |
| Step 6 knee walking, 107.64 kg Milestone 3 | [`sim/mujoco/step6_10764_retune/README_STEP6_10764_RETUNE.md`](sim/mujoco/step6_10764_retune/README_STEP6_10764_RETUNE.md) | Locked at 58/58: 19-run flat battery 19/19 upright and strict, 13-target matrix 39/39 upright and strict, 0 errors (Linux-canonical simulation ESTIMATE) |
| Step 8 clothed relearning, 107.64 kg | [`sim/mujoco/step8_10764_clothed_relearning/README.md`](sim/mujoco/step8_10764_clothed_relearning/README.md) | Locked at 690/690 with 0 errors: walking 270/270 strict, kung fu 336/336 upright, throws 84/84 upright, plus 12/12 garment-equivalence live check (Linux-canonical simulation ESTIMATE) |
| Step 9 variable-speed locomotion, 107.64 kg | [`sim/mujoco/step9_10764_variable_speed/README.md`](sim/mujoco/step9_10764_variable_speed/README.md) | Locked at 1,620/1,620 upright and strict (0 errors): 5 speed tiers + smooth ladder transition across all 13 targets and all 8 garment sets, top sprint 1.859 m/s / 2.416 m/s peak (Linux-canonical simulation ESTIMATE) |
| Step 10 full human range of motion, 107.64 kg | [`sim/mujoco/step10_10764_full_rom/README.md`](sim/mujoco/step10_10764_full_rom/README.md) | Locked at 2,160/2,160 upright and strict (0 errors): 8 full-body ROM profiles across all 13 targets and all 8 garment sets (Linux-canonical simulation ESTIMATE) |
| Step 11 acrobatics, 107.64 kg | [`docs/sim/ROADMAP_STEP11_10764_ACROBATICS.md`](docs/sim/ROADMAP_STEP11_10764_ACROBATICS.md) | Locked at 312/312 upright and strict (0 errors): 8 acrobatics profiles (4 Tier A jumps and 4 Tier B flips up to the 1080° triple backflip) across all 13 targets (Linux-canonical simulation ESTIMATE) |
| DeepMimic locomotion and game-character showcase, Dec 24, 2026 | [`docs/sim/DEEPMIMIC_LOCOMOTION_STATUS.md`](docs/sim/DEEPMIMIC_LOCOMOTION_STATUS.md) | DeepMimic v2 (Craig's approved sprint benchmark), v3b Stage 3, v3c Stage 4 (finished, peaked at `ckpt_0950`) and v3d Stage 4B (**finishing now**), and the game-character renders labeled **KINEMATIC MOCAP SHOWCASE (NOT PHYSICS SIM)** (all simulation estimates) |
| Simulation code and results | [`sim/README.md`](sim/README.md) | MuJoCo models, controllers, studies and saved results (all simulation ESTIMATES) |
| Electronics and firmware | [`docs/electrical/ELECTRONICS.md`](docs/electrical/ELECTRONICS.md), [`docs/electrical/pinout.md`](docs/electrical/pinout.md), [`hardware/README.md`](hardware/README.md), [`firmware/NOTES.md`](firmware/NOTES.md) | Power, BMS, fuses, charging, pinout and servo IDs, KiCad boards, ESP32-S3 firmware |
| T-800 body proportions and retune (Dec 30, 2026) | [T-800 body proportions and retune](#t-800-body-proportions-and-retune-dec-30-2026-local-only), [`docs/overview/FULLSIZE_MASS_BUDGET.md`](docs/overview/FULLSIZE_MASS_BUDGET.md) section 24 | New T-800 segment dimensions, Scenario C mass 95.6963 kg (ESTIMATE), opt-in retune V1 practice results, and the CAD, variant, outfit and kung fu items still to do |
| Roadmap and decisions | [`ROADMAP.md`](ROADMAP.md), [`docs/DECISIONS.md`](docs/DECISIONS.md), [`docs/overview/LOCKS.md`](docs/overview/LOCKS.md) | Roadmap timeline, the decision log (append-only) and the locked specs |
| Documents by topic | [`docs/README.md`](docs/README.md) | Index of every document under `docs/` |
| Specs and build | [`docs/MASTER_SPEC.md`](docs/MASTER_SPEC.md), [`docs/overview/SPEC_SHEET.md`](docs/overview/SPEC_SHEET.md), [`docs/build/BUILDERS_GUIDE.md`](docs/build/BUILDERS_GUIDE.md), [`docs/parts/BOM.md`](docs/parts/BOM.md) | Master spec, one-page spec sheet, build order and bill of materials |

## What Unit-1 is

- **Active design:** the six-foot L full-size humanoid (FS-L, 1830 mm), built first. Since Dec 30, 2026 its body proportions match the T-800 rig scaled by height (see [T-800 body proportions and retune](#t-800-body-proportions-and-retune-dec-30-2026-local-only) below). It began on Dec 12 as a straight scaling of the small-scale L (584 mm) at k = 1830/584, which is where its earlier long arms, long forearms, large hands and wide hips came from. It has its own stock-first actuator set ("B-lite", then "scenario C" and the later passes; see the status table below).
- **Full-size lineup (Rev C, live on `main`):** 12 full-size variants under `cad/fab_package_fullsize/` covering `FS-S` (5 ft / 1524 mm), `FS-M` (5 ft 6 in / 1676 mm), and `FS-L` (6 ft / 1830 mm) across standard male, standard female, heavy-duty male, and heavy-duty female body types (heavy-duty carbon tube walls grow inward to keep standard outer diameters and bolt patterns locked).
- **Planned second pass (52 models total):** expand the full-size lineup to **52 models total** spanning 5 ft to 6 ft across standard male, standard female, heavy-duty male, and heavy-duty female body types (13 heights per body type across the 5 ft to 6 ft range).
- **Small-scale design:** the earlier 450–600 mm six-size design stays in the repo, untouched and active, and is the scaling source for the six-foot L (`docs/overview/SCALE.md`). It is summarized at the end of this page.
- **Power (six-foot L):** 13S pack, 54.6 V full charge (slot map S52, S53: 13S5P Molicel P50B after the Dec 13 mass cut on this branch, JK PB2A16S20P BMS set to 13S).
- **Compute and buses:** ESP32-S3 motion controller (S47), 4 × Teensy 4.1 CAN node boards mastering the 10 CAN buses (S47a), 10 isolated CAN transceivers (S49), Jetson Orin Nano Super dev kit (S48) with a 256 GB NVMe SSD (S48a). The SBC is not in the motion path.
- **Design and specs** are Craig's; buying, ordering and bench tests are for the fabricator.

## T-800 body proportions and retune (Dec 30, 2026, local only)

On Dec 30, 2026 (6:04–6:18 AM PT, voice), Craig ruled that the real full-size Unit-1 must match the body proportions of the T-800 rig (`sim/robo_rampage_locomotion/assets/t800/human_t800.xml`, standing height 1.852 m), scaled by height (`K = 1.8385 / 1.852 = 0.992711`), in length, width and depth. The sim reference model `sim/mujoco/models/six_foot_L_scenarioC/` and the 13 Step 5 kick models and 13 Step 6 walking models were regenerated with those proportions (local commits `95b3ca5`, `e2e4dd5`). Everything is local; nothing has been pushed.

**Why the old shape existed:** on Dec 12, 2026, the six-foot model was made by uniformly scaling the 584 mm desktop L by `1830 / 584 = 3.13356`. That carried the desktop's servo-driven proportions into the full-size robot: the shared 143 mm thigh / shank / upper-arm bar became 448.1 mm, the 161.25 mm forearm stretched to fit three STS3032 servos became 505.3 mm, the desktop palm became a 354.4 mm hand, and the 0.191 H hip width became 349.5 mm.

| Segment (six-foot L Scenario C reference) | Old (Dec 12 scaled) | New (T-800 × K) |
| :--- | :--- | :--- |
| Hip width | 0.3495 m | 0.2065 m |
| Shoulder width | 0.474 m | 0.4487 m |
| Upper arm | 0.4481 m | 0.3177 m |
| Forearm | 0.5053 m | 0.2680 m |
| Hand (wrist to fingertip) | 0.3544 m | 0.1559 m |
| Thigh | 0.4481 m | 0.4467 m |
| Shank | 0.4481 m | 0.4169 m |
| Torso box (depth × width × height) | 0.285 × 0.350 × 0.527 m | 0.220 × 0.338 × 0.571 m |
| Foot (length × width × height) | 0.221 × 0.196 × 0.0925 m | 0.226 × 0.123 × 0.0695 m |
| Scenario C reference mass (ESTIMATE) | 98.7386 kg | 95.6963 kg |

The Step 5 and Step 6 model sets stay anchored at `FS-L-male` = 107.64 kg (ESTIMATE). Mass deltas by segment are in `docs/overview/FULLSIZE_MASS_BUDGET.md` section 24; the ruling and the retune are recorded in `docs/DECISIONS.md` (Dec 30, 2026 entries).

**Retune V1 on the T-800-proportioned `FS-L-male` (107.64 kg), opt-in configs only** (`RETUNE_T800_V1` = `sim/mujoco/step6_10764_retune/configs/cfg_t800_walk_v1.json`, `STEP9_T800_V1` = `sim/mujoco/step9_10764_variable_speed/results/step9_t800_cfg_v1.json`; `RETUNE_V3` stays the default). All figures are MuJoCo simulation ESTIMATES on practice seeds only:

| Test | T-800 body, V1 | Old body |
| :--- | :--- | :--- |
| Stand | 20/20 strict | — |
| Flat walk | 18/20 strict, median 0.6592 m/s | 90/95 strict, median 0.5873 m/s |
| Practice backward push | 26/40 strict (28/40 upright) | PUSH19 49/95 |
| Step 9 walk / fast walk | 20/20 / 20/20 strict | — |
| Step 9 jog / run | 15/20 / 16/20 strict | — |
| Step 9 sprint / transition | 18/20 / 19/20 strict | — |
| Step 9 run / sprint speed | run median 1.07 m/s; sprint median 1.08 m/s, peak 1.88 m/s | Step 9 average about 0.93–0.94 m/s |

The 18 MPH sprint in the showcase section above is the game-character mocap showcase, not this physics model. A V2 retune pushing toward 20/20 on every gait is **in progress**; no V2 results are recorded yet.

**Still out of date or TODO after the reproportioning:**

- **TODO, CAD out of date:** `cad/frame_6ftL/revB/` and `cad/fab_package_fullsize/` still carry the old 448.1 mm tube schedule and the old proportions. They have not been rebuilt.
- **TODO:** the controllers of the other 12 full-size body targets (S/M/L × standard/HD × male/female, plus `six_foot_L_ref`) have not been retuned on the T-800 proportions. Their Step 5 and Step 6 model files were regenerated with the new proportions, but their locked scores were measured on the old proportions.
- **TODO:** the Step 8 clothed outfits have not been retuned on the T-800 body.
- **TODO:** kung fu on the new T-800 body is pending. The kung fu controllers (Step 5) have not been retuned on it, and the from-scratch kung fu controller rebuild is owned by Craig's other Grok account.
- **Future:** parkour on the T-800 full-size body (vaults, jumps, ledge climb-ups); new controller work after gaits are clean and real-speed running exists (Craig, Dec 30, 2026). See `ROADMAP.md` section 4.3.

## Current status (`main`, Dec 21, 2026)

### Locomotion update (Dec 24, 2026): DeepMimic and the game-character showcase

Full write-up: [`docs/sim/DEEPMIMIC_LOCOMOTION_STATUS.md`](docs/sim/DEEPMIMIC_LOCOMOTION_STATUS.md). All figures are simulation estimates, not bench-tested hardware.

| Track | State | Headline (simulation estimate) |
| :--- | :--- | :--- |
| DeepMimic v2 | Archived; Craig's approved sprint benchmark | Sprint 10.0/10.0 s upright, 4.12 m/s mean, 4.35 m/s peak (approved by Craig Dec 24, 5:48 AM PT). The v2 walk was rejected as bouncy; stand held only 2.24/5.0 s |
| DeepMimic v3b Stage 3 | Done | `ckpt_0650` walk gate PASS; `ckpt_0750` stand gate PASS; sprint, ramp and hardbreak gates failed on both |
| DeepMimic v3c Stage 4 | Finished; peaked at `ckpt_0950` | `ckpt_0800` passed stand and walk together (10.0/10.0 s each); peak `ckpt_0950` ramp 17.46/18.0 s |
| DeepMimic v3d Stage 4B | **Finishing now** (Craigs-Desktop RTX 5060, heading to `ckpt_1200`) | `ckpt_1000`: stand10 PASS; walk10 0.0% flight, 0.003 m hand asymmetry; sprint10 10.0/10.0 s at 4.28 m/s peak. Final exact CPU scores and video QA come in a follow-up |
| Game-character mocap showcase | Rendered; queued for Google Drive `Unit-1/` | **KINEMATIC MOCAP SHOWCASE (NOT PHYSICS SIM)**: 6 H.264 MP4s (walk, sprint, full transition; side and 3/4 views) |
| Hardware bench-testing | Open, for the fabricator | Nothing built or bench-tested yet |


`main` is the only active branch on the repository after merging the Rev C full-size fabrication package (PR #94, `307536b`), the Dec 18 roadmap branch (PR #95, `105602b`), the Dec 13–17 ankle auto-opt branches (PR #96, `73e687d`, with `docs/DECISIONS.md` kept strictly append-only), the finished Roadmap Step 5 (PR #97, `e5405bb`), and the Dec 21 repo polish (PR #98, `23e007f`).

- **Rev C full-size fabrication package (live on `main`):** **825 files** under `cad/fab_package_fullsize/` across all 12 full-size variants — 708 STEP models, 28 CSVs (per-variant 118-line `*_BOM_ESTIMATE.csv` and 31-part `*_frame_parts_list_ESTIMATE.csv`, plus shared actuator interface, carbon-tube schedule, HD tube-wall, and variant-dimension tables), 27 generator/audit scripts, 24 drawing PDFs, 20 Markdown docs, and 18 JSON files. All mass, cost, and sizing figures are design-baseline ESTIMATES; procurement, stock checks, and custom-part quoting are for the fabricator.
- **12-variant simulation scaling sweep (in progress, MuJoCo simulation ESTIMATES):** running across all 12 Rev C variants × 6 moves (`roundhouse`, `low_sweep`, `spinning_heel_kick`, `jump_kick`, `straight_punch`, `punch_combo`) on Craig's 12-thread PC. Partial `roundhouse` estimates: 240/240 upright, 220/240 strict form (7 of 12 variants at 20/20 on both; 5 flagged for retuning).
- **Roadmap Step 5, 107.64 kg controller retuning (finished and locked, Linux-canonical MuJoCo simulation ESTIMATES):** all 6 moves (straight punch, punch combo, jump kick, roundhouse, low sweep, spinning heel kick) reach 260/260 upright and 260/260 strict form, **1,560/1,560** total with 0 errors, across all 13 models (the six-foot L reference plus the 12 full-size variants). Merged to `main` in PR #97. Files: `sim/mujoco/step5_10764_retune/`; final controller `sim/mujoco/step5_10764_retune/checkpoints/v8_spin_linuxcanon_260_LOCK_ALL13.py`. Roadmap Step 6 followed.
- **Roadmap Step 6, 107.64 kg knee walking retune (finished and locked, Linux-canonical MuJoCo simulation ESTIMATES):** the 19-run flat practice battery on `six_foot_L_ref` (110.99 kg) reaches **19/19 upright and 19/19 strict, 0 errors** (median speed 0.7801 m/s; knee RMS mean/max 87.92 / 91.33 N·m, under 120 N·m; knee peak speed max 13.09 rad/s, under 13.195 rad/s). The 13-target matrix reaches **39/39 upright and 39/39 strict, 0 errors**, with all 13 of 13 targets at 3/3 strict: **58/58** across both batteries. Top strict closed-loop DCM walking speed 0.8447 m/s on `six_foot_L_ref`. Files: `sim/mujoco/step6_10764_retune/`; write-up `docs/sim/ROADMAP_STEP6_10764_M3_KNEE_WALK.md`.
- **Planned second pass:** expand from the current 12 full-size variants to **52 models total** spanning 5 ft to 6 ft across standard male, standard female, heavy-duty male, and heavy-duty female body types.
- **Roadmap Step 8, 107.64 kg clothed relearning (finished and locked, Linux-canonical MuJoCo simulation ESTIMATES):** **690/690 (100.0%, 0 errors)**: Suite 1 walking 270/270 strict, Suite 2 kung fu 336/336 upright, Suite 3 throws 84/84 upright, across bare, three clothing tiers, two cross-tier mixes, mini skirt + heels and the wedding gown (walking only). The live garment-equivalence check passes 12/12 strict across 4 presets. Files: `sim/mujoco/step8_10764_clothed_relearning/`; write-up `docs/sim/ROADMAP_STEP8_10764_CLOTHED_RELEARNING.md`.
- **Roadmap Step 9, 107.64 kg variable-speed locomotion ladder (finished and locked, Linux-canonical MuJoCo simulation ESTIMATES):** **1,620/1,620 upright and 1,620/1,620 strict (100.0%, 0 errors)** across 540 model-outfit-profile cells (13 targets × 8 outfits × 6 profiles: Normal Walk, Fast Walk, Jog, Run, Full Sprint, Smooth Ladder Transition) × 3 practice seeds. Top sprint 1.859 m/s (4.16 mph) sustained / 2.416 m/s (5.40 mph) peak on `FS-L-female` bare (`six_foot_L_ref` bare 1.543 m/s / 2.278 m/s peak); max knee RMS 113.7 N·m, max knee speed 9.78 rad/s, max end tilt 9.3°. Files: `sim/mujoco/step9_10764_variable_speed/`; write-up `docs/sim/ROADMAP_STEP9_10764_VARIABLE_SPEED.md`.
- **Roadmap Step 10, 107.64 kg full human range of motion (finished and locked, Linux-canonical MuJoCo simulation ESTIMATES):** **2,160/2,160 upright and 2,160/2,160 strict (100.0%, 0 errors)** across 720 model-outfit-profile cells (90 valid model-outfit pairs × 8 ROM profiles: deep squat, 3-way lunges, 4-axis torso, upper-body reach, 3D hip mobility, kneel / floor-touch recovery, single-leg balance with reach, full-body ROM flow) × 3 practice seeds. See [`docs/sim/ROADMAP_STEP10_10764_FULL_ROM.md`](docs/sim/ROADMAP_STEP10_10764_FULL_ROM.md).
- **Roadmap Step 11, 107.64 kg acrobatics (finished and locked, Linux-canonical MuJoCo simulation ESTIMATES):** **312/312 upright and 312/312 strict (100.0%, 0 errors)** across 104 model-profile cells (13 targets × 8 acrobatics profiles: Tier A vertical tuck jump, straddle jump, aerial spin jump and broad leap; Tier B single backflip, single frontflip, double backflip and triple backflip) × 3 practice seeds, with 0 non-foot contacts. Files: `sim/mujoco/step11_10764_acrobatics/`; write-up [`docs/sim/ROADMAP_STEP11_10764_ACROBATICS.md`](docs/sim/ROADMAP_STEP11_10764_ACROBATICS.md).
- **Remaining roadmap milestones:** with Roadmap Step 8 finished at 690/690 (MuJoCo simulation ESTIMATES, 107.64 kg basis), the remaining milestone is **Step 9** (triple backflip capability), paused until Craig says to continue.

### Earlier branch milestones (Dec 13–15, 2026)

Earlier work from `jaden/functional-2026-12-13` (on top of PR #90 `29dc44b`) and the Dec 13 main history below are kept for the record.

**Six-foot L build on this branch:** 107.64 kg and $35,701.40 priced parts (ESTIMATE), buildability 68.37% (134 / 196). Changes since main `959f907`:

| Change | Commit | What changed |
| :--- | :--- | :--- |
| Functional roadmap and two-score system | `36cc25a` to `843b4df` | `docs/functional/` (roadmap, stages 1–3) and `tools/functional/score.py`: percent buildable and percent functional |
| Shoulder roll S08 | `03e0072` | RS06 to RobStride RS04 (120 / 40 N·m), 107.80 kg |
| Shoulder yaw S09 | `732d847` | RS05 to RobStride RS03 (60 / 20 N·m), 109.26 kg |
| Mass cut toward 104 kg | `bb8decb` | S52 13S5P Molicel P50B, S32 girdle protraction 2 × RS06, S23 neck tilt RS00: 109.26 to 107.64 kg |
| Gait retunes RETUNE_PR89, RETUNE_V2, RETUNE_V3 | `a2d5344`, `2ce4ee5`, `f18791c` | RETUNE_V3 (`f18791c`) is the default controller |
| Fictional-hardware ceiling doc | `8257082` | `docs/sim/FICTIONAL_HW_CEILING_2026-12-13.md` |
| Hip yaw RS04 sim cap | `c991fde`, `9a87feb` | S03 sim cap 120 N·m / 200 rpm (flag `OPT_HIPYAW_RS04_LIMITS`; `=0` restores the old 59.579 N·m / 195 rpm cap); results `sim/mujoco/results/six_foot_hipyaw_rs04.json` |
| Opt-in foot pivot | `8374212`, `83400d8` | `OPT_FOOT_PIVOT=1`, `sim/mujoco/six_foot_pivot.py`, spec `docs/sim/FOOT_PIVOT_SPEC_2026-12-14.md`; off by default |
| Opt-in RETUNE_V4 | `051d014`, `468a3fd` | `sim/mujoco/six_foot_hipyaw_ctl.py`, results `sim/mujoco/results/six_foot_retune_v4.json` |
| Kung fu harness | `115d699`, `945d5a1`, `0869351` | `sim/mujoco/kungfu_zerofall.py`, results `sim/mujoco/results/kungfu_zerofall_2026-12-15.json`, vocabulary `docs/sim/KUNGFU_VOCABULARY_2026-12-15.md` |

## Main history (Dec 13, 2026)

**Main is `959f907`** (`959f907fdf14b9bc0818f3b552b0deff6169b65c`), the merge of PR #89.

| Change | PR | Commit | Landed |
| :--- | :--- | :--- | :--- |
| Wiring and sensor gap fixes (4 × Teensy 4.1 CAN node boards S47a, 9 more isolated CAN transceivers so S49 is 10, 10 USB-CAN-A removed S79, brow camera confirmed S34/S35 with the ZED Mini kept, TEAMGROUP MP33 256 GB NVMe SSD S48a), plus the buildability overrides for S21, S22 and S30 synced to the slot map | #86 | `07874f4`, merge `cce761f` | Dec 12, 2026, 11:18 PM PT |
| README "Current status" section (the section this rewrite replaces) | #87 | `5a0f133`, merge `1a68b20` | Dec 12, 2026, 11:26 PM PT, merged by the Auto PR workflow |
| README rewrite for the six-foot L state on main `1a68b20`, plus a record of the closed PR #82 branch under `retired/branches` | #88 | `ef6929e`, merge `44b43e9` | Dec 13, 2026, 12:49 AM PT |
| Roadmap decisions: shoulder pitch S07 RS04 to X12-320, elbow S10 RS03 to X8-90, rev B girdle/neck +1.79 kg folded into the mass budget, hip yaw and ankle roll logged, neck envelope spec y ±33 mm, hip roll gain 0.55 noted, S60 kept custom | #89 | `c7e5d41`, `92b31c1`, merge `959f907` | Dec 13, 2026, 1:07 AM PT |

Earlier six-foot L steps on main: B-lite actuator set (#50), B-lite walking re-tune (#54), scenario C (#57), ankle clearance fix (#58), shoulder girdle and neck roll reinstated with the sandwich shell (#72), decoupling D5 (#74; the earlier D5 attempt #73 was superseded), heel extension record (#75), S63 hand-rail conditional pick (#77), optimization-scan items (#78), buildability tooling and audit (#79), hand-rail converter swap as sim default (#80), shoulder pitch RS03 to RS04 (#81), frame CAD rev B text files (#83), S31 girdle elevation X8-90 (#85).

### Buildability, mass and cost

| Item | Value on this branch (Dec 15, 2026) |
| :--- | :--- |
| Buildability (applicable slots) | **68.37% (134 / 196)**, ESTIMATE, no PROBLEM line (checked with `python3 tools/buildability/buildability.py . --dry-run`). It returns to 69.39% (136 / 196) once supply for 4 X8-90 units is confirmed (only 2 seen so far; S10 elbows are class d, conditional). If they cannot be sourced, the fallback is the RS04 (+1.145 kg, +$60.00, ESTIMATE) |
| Buildability (all 207 positions) | 64.73% |
| Before the override resync | 66.84% (131 / 196), the locked baseline in `tools/buildability/BASELINE.md` (Dec 12, 2026, 8:10 PM PT) |
| Practical stock ceiling | about 75% (147 / 196), ESTIMATE |
| Mass | **107.64 kg**, ESTIMATE (mass budget section 23, after the shoulder roll and yaw swaps and the mass cut; 106.11 kg on main `959f907`) |
| Priced parts | **$35,701.40** ($33,971.40 stock list + $1,730.00 custom estimates), ESTIMATE ($35,626.27 on main `959f907`) |
| Mass target | around 100 kg, slightly over is OK; this branch is 7.64 kg over |

Class counts on main (positions): a in stock 134, b orderable 0, c custom placeholder 8, d partial/conditional 4, s stock main part with a custom sub-part 50, n/a 10, deferred 1. Buildable = a + b. Custom placeholders, partial matches and stock parts that hold a custom sub-part count as not buildable.

**Overrides vs slot map (known mismatch, net 0):** the slot map lists S62 (Victron VBB 150 A 4P bus bar) and S66 (4 × Maxwell BMOD0058 E016 C02 reserve bank) as stock full matches, but `tools/buildability/buildability_overrides.json` still classes both as custom (c). For S65 the slot map has 2 stock, 3 custom placeholders and 2 n/a, while the overrides count 4 stock, 1 custom and 2 n/a. The differences cancel (+2 from S62 and S66, −2 from S65), so the 68.37% total stands, but the per-class picture for these three slots is wrong in the overrides. Fixing it is a bookkeeping sync; it has not been done on main.

Still not buildable (62 positions, by the overrides' classes): hand tendon linkages, drums and palm parts S12–S19 (40), stock actuators with custom sub-parts S04 knee springs (2), S05/S06 ankle transmission (4), S31 gravity-assist spring kit (2), S10 elbows (2, conditional on X8-90 supply for 4 units), S27 jaw linkage (1), S52 pack hardware (1), custom placeholders S60 fuse boards (2), S61 safety board (1), S62 (1), S66 (1), S67 regen clamp (1), S77 distribution lump (1), S65 charge-path cut-off (1), and the S63 hand-rail converters (2, partial/conditional).

Still conditional: the S63 hand-rail pick (NetPower QBE4120N060N76 on a custom carrier) waits for the fabricator's bench cooling test; it is a partial match and is not slotted as stock.

### Simulation (six-foot L, practice sets)

All sim values are MuJoCo ESTIMATES on practice seeds only; held-out sets were not run.

- **Default controller: RETUNE_V3** (`f18791c`, gait v3 in `sim/mujoco/six_foot_optapply.py`; results `sim/mujoco/results/six_foot_gait_v3.json`).
- **Hip yaw RS04 cap:** the S03 hip yaw sim cap is the RobStride RS04, 120 N·m / 200 rpm, applied by default (`c991fde`; flag `OPT_HIPYAW_RS04_LIMITS=0` restores the old 59.579 N·m / 195 rpm cap). With it, RETUNE_V3 scores walking 16/16/17/18/15 (82/95) and PUSH19 7/5/9/14/12 (47/95) at 104.58 / 106.11 / 107.64 / 107.80 / 109.26 kg; hip yaw RMS reaches 50.63 N·m on all walks against the 40 N·m rating (`sim/mujoco/results/six_foot_hipyaw_rs04.json`, `9a87feb`).
- **RETUNE_V4 (opt-in):** hip yaw RS04 driver current limiter plus kpg_hip_yaw 1.3 on top of RETUNE_V3 (`sim/mujoco/six_foot_hipyaw_ctl.py`). Walking 90/95, PUSH19 50/95 (`sim/mujoco/results/six_foot_retune_v4.json`). RETUNE_V3 stays the default.
- **Foot pivot (opt-in, `OPT_FOOT_PIVOT=1`):** ball-of-foot yaw pivot per foot in `sim/mujoco/six_foot_pivot.py`; fabricator spec `docs/sim/FOOT_PIVOT_SPEC_2026-12-14.md`. Spins stay full speed.
- **Fictional-hardware ceiling:** `docs/sim/FICTIONAL_HW_CEILING_2026-12-13.md` (`8257082`), with the hip yaw gap corrected to 4.725x against the RS04 120 N·m.
- **Kung fu (19/19-clean bar, fictional-ceiling hardware):** harness `sim/mujoco/kungfu_zerofall.py`, results `sim/mujoco/results/kungfu_zerofall_2026-12-15.json`, scope `docs/sim/KUNGFU_VOCABULARY_2026-12-15.md`. Horse stance, inward block, low block and straight punch are 19/19 clean at all 5 weights. Not yet at the bar: crane stance 50/95; rising block, punch combo, roundhouse, low sweep, spinning heel kick and jump kick 0/95. Throws are deferred until an opponent model exists.

## Frame CAD rev B

The six-foot L frame fabrication CAD is **rev B**, in `cad/frame_6ftL/revB/`, added by PR #83 (merge `ab4d03f`). Rev A of this package was a local draft and was never committed, so rev B is the first frame fab CAD in the repo.

- **On main:** the text files only: markdown, the parts list CSV, JSON data, 49 STEP models under `cad/frame_6ftL/revB/pkg/step/`, and the generator scripts (`cad/frame_6ftL/revB/scripts/` and `cad/frame_6ftL/revB/pkg/scripts/`, identical copies). `pkg/` also holds copies of the README, CHANGES and AMBIGUITIES_RESOLVED files.
- **On Google Drive, not in the repo:** the 38 binary files (35 PDFs: 31 drawing sheets, parts list, cover and the merged drawings PDF in two places; 2 preview PNGs; the package zip). Craig chose this split at 9:24 PM PT. Each file and the folder link are in `cad/frame_6ftL/revB/BINARIES_ON_DRIVE.md`.
- **Totals (ESTIMATES):** 31 part designs, 73 pieces; 19.47 kg as modelled, about 15.64 kg after the P1 pocketing percentages; machining $16,115–32,230 and about 190 h. Status: DRAFT for review.
- **Basis:** main `1fd128a` (PR #72) with S31 as the MyActuator X8-90 at 1:1. Rev B adds the girdle and neck frame parts (2.39 kg model, about 1.79 kg estimated).
- **Stiffness proposals** in `cad/frame_6ftL/revB/pkg/stiffness_estimates.json` are not applied to the geometry. Craig decided on Dec 12 not to adopt the stiffness upgrade.
- **Rebuilding:** `cad/frame_6ftL/revB/scripts/build.sh` and `cad/frame_6ftL/revB/scripts/gen_parts.py` contain hard-coded box paths (`/workspace/unit1_cad_revB`, `/workspace/unit1_cad/venv`) and need CadQuery, matplotlib, reportlab and pdfunite, so they are not a portable one-line build.
- **PR #82** (`six-foot-frame-cad-revB-text-2026-12-12`) was the first rev B branch. It was **closed without merging** at 11:24 PM PT on Dec 12, 2026; the same content reached main through PR #83. Its branch has since been deleted from GitHub. Every file on it is either identical to a version in main's history or an older copy, except its `docs/DECISIONS.md`, which holds the older wording of the rev B entry.
- **Neck envelope trim (approved, not applied):** the approved trim of the neck stack envelope to y ±33 mm needs the rev B CAD regenerated.

## Motor setup (six-foot L)

From `docs/mechanical/SLOT_MAP_6FT_L.md` on this branch (after the Dec 13 shoulder swaps and mass cut). Ratings are peak / continuous N·m as the slot map gives them.

| Group | Slot(s) | Qty | Actuator on this branch |
| :--- | :--- | ---: | :--- |
| Hip pitch, hip roll | S01, S02 | 2 + 2 | MyActuator RMD-X15-450, 1:1 (450 / 145) |
| Hip yaw | S03 | 2 | RobStride RS04 (120 / 40) |
| Knee | S04 | 2 | Encos EC-A13720 (400 / 120), plus stage-1 knee assist spring (custom sub-part) |
| Ankle pitch | S05 | 2 | MyActuator RMD-X15-450 with rod linkage and custom crank/lug parts |
| Ankle roll | S06 | 2 | RobStride RS04 (120 / 40) through the 54 mm crank (0.6:1) rod linkage |
| Shoulder pitch | S07 | 2 | MyActuator RMD-X12-320 (320 / 85) |
| Shoulder roll | S08 | 2 | RobStride RS04 (120 / 40) |
| Forearm roll, head yaw, toes, jaw, knee stage-2 release | S20, S24, S11, S27, S33 | 2, 1, 10, 1, 2 | RobStride RS05 (5.5 / 1.8) |
| Shoulder yaw | S09 | 2 | RobStride RS03 (60 / 20) |
| Elbow | S10 | 2 | MyActuator RMD-X8-P18-90 (90 / 25); conditional on X8-90 supply, see below |
| Wrists (flexion, deviation), neck side bend | S21, S22, S25 | 2 + 2 + 1 | RobStride RS00 (14 / 5) |
| Neck tilt | S23 | 1 | RobStride RS00 (14 / 5) |
| Fingers and thumbs (tendon) | S12–S19 | 40 | Feetech STS3215-C018, 12 V rail |
| Eyes | S26 | 2 | Feetech STS3032-C001, 6 V rail |
| Waist yaw | S28 | 1 | RobStride RS03, with custom 2.5:1 pinion/ring |
| Spine / torso pitch | S29 | 1 | MyActuator RMD-X12-320 (320 / 85) |
| Torso roll | S30 | 1 | RobStride RS04 (120 / 40) |
| Shoulder girdle elevation | S31 | 2 | MyActuator RMD-X8-P18-90 at 1:1 (90 / 25) plus gravity-assist spring kit (custom) |
| Shoulder girdle protraction | S32 | 2 | RobStride RS06 (36 / 11) |

## Roadmap decisions (implemented in PR #89)

Craig approved these roadmap decisions on Dec 12, 2026 (about 11:22 PM PT). **They were implemented in PR #89** (merged Dec 13, 2026, 1:07 AM PT, main `959f907`) and are recorded in main's `docs/DECISIONS.md`.

| # | Item | Approved decision | Effect (ESTIMATE) | Status on main `959f907` |
| ---: | :--- | :--- | :--- | :--- |
| 1 | Shoulders S07 | MyActuator X12-320 on both shoulder pitch joints. The RS04 runs 46.4 / 45.8 N·m RMS (L/R), worst 48.2, against its 40 N·m rating | +2.01 kg, +$1,670.00 | implemented: S07 is the X12-320 |
| 2 | PR #82 | Close without merging | none | done: closed unmerged 11:24 PM PT; branch since deleted |
| 3 | Elbows S10 | MyActuator X8-90 (25 N·m continuous, 0.85 kg). The RS03 runs about 21 N·m against 20 | −0.064 kg, +$1,150 | implemented: S10 is the X8-90, class d (conditional). Supply: only 2 X8-90 units were seen in stock and 4 are needed, for the fabricator. Fallback: RS04 (+1.145 kg, +$60.00) |
| 4 | Hip yaw S03 | Accept as is and log it (inside 40 N·m on every run, worst 39.9) | 0 | logged in `docs/DECISIONS.md` (no change) |
| 5 | Ankle roll S06 | False alarm, no change: about 32.7–32.9 N·m at the motor through the 0.6:1 crank, against 40 | 0 | logged in `docs/DECISIONS.md` (no change) |
| 6 | Clearance | Hip roll gain 0.55 (leg clearance 57.3 to 71.4 mm, against 62.67 mm needed), plus neck envelope trim to ±33 mm (frame gap 1.4 to 2.4 mm, a +1 mm trim) | about 0 kg | recorded: gain 0.55 is already in `sim/mujoco/six_foot_optapply.py` (sim rerun at 106 kg pending); neck trim is spec only (rev B CAD regen pending) |
| 7 | Mass | Fold in the 1.79 kg rev B girdle/neck structure: 104.16 kg; about 106.1 kg with the shoulders and elbows. Do not adopt the stiffness upgrade | +1.79 kg | implemented: 106.11 kg, stiffness upgrade not adopted |

Branches: the d5 branch (`six-foot-decouple-d5-2026-12-12`) is deleted; no d5 branch remains on GitHub. Remote branches at 1:15 AM PT on Dec 13: `main` and `auto-opt-unit1-roadmap-decisions-2026-12-13` (the merged PR #89 branch, not yet deleted). The PR #82 branch `six-foot-frame-cad-revB-text-2026-12-12`, the gaps branch of PR #86, the README branch `unit1-readme-handoff-2026-12-12` of PR #87 and the README rewrite branch `unit1-readme-rewrite-2026-12-13` of PR #88 have been deleted.

Other open items:
- Overrides sync for S62, S66 and S65 (see above).
- Bench tests and supply checks are for the fabricator: S63 cooling, X12-320 and hip yaw thermal, X8-90 supply.

## Roadmap order

1. Apply the approved roadmap decisions above (items 1, 3–7): done in PR #89. Still open: sync the S62/S66/S65 overrides.
2. Slot stock parts, each only on a full stock match (no partial matches), in this order: **S60 fuse boards, S31 spring kit, S04 knee assist spring, S52 pack hardware, S67 regen clamp, S63 hand-rail converters, S65 charge-path cut-off**. Expected running total if all are found, from 134 of 196: 136, 138, 140, 141, 142, 144, 145 of 196 (about 74%, ESTIMATE); if X8-90 supply for 4 units is confirmed first, the start is 136 and the totals are 138, 140, 142, 143, 144, 146, 147 of 196, up to the about 75% stock ceiling (ESTIMATE).
3. Custom-part design for the remaining positions (hands S12–S19 are the largest group, then ankle transmission, jaw linkage, springs, power boards and the S61 safety board).
4. Fabrication package, ordering and bench tests: for the fabricator.

Phase plan from the previous README: close the design, get the parts, build the frame, power and wiring, bring up the actuators, first powered walk about 4–8 months out (ESTIMATE).

Downsizing to the 5 ft 6 in medium (FS-M) and 5 ft small (FS-S) is future scope after the six-foot L (`docs/overview/FULLSIZE_SIZE_LADDER.md`).

## How to build, run tools and contribute

```
pip install pytest numpy
pytest test -q                                   # same tests CI runs (CI: pytest test/ -v)
python3 tools/buildability/buildability.py . --dry-run   # six-foot L buildability, no HISTORY.csv row
python sim/run_sim.py                            # regenerate docs/sim/SIM_RESULTS.md
python3 bom/build_bom.py                         # regenerate docs/parts/BOM.md and docs/parts/BOM.csv
```

CI (`.github/workflows/ci.yml`) runs pytest, a SCAD parameter check and the PlatformIO firmware build (`pio run -d firmware`).

Project rules:

- Stock-first; when parts meet the requirement, the lighter part wins.
- No partial matches: a part that only partly matches becomes a "custom placeholder (no full stock match)" sized to the full requirement.
- Craig does design and specs. Buying, ordering and bench tests are for the fabricator.
- Start a fresh branch from main for every change. No force-push and no rebase of pushed branches.
- `docs/DECISIONS.md` is append-only (check that main's file is a prefix of the new one).
- Add a README row for every new file (the folder READMEs are checked by `test/repo/test_folder_readmes.py`).
- Run `python3 tools/buildability/buildability.py . --dry-run` after every slot change.
- At most 4 hand-edited files per commit.
- `tools/buildability/BASELINE.md` is locked; do not edit it.
- Held-out sim sets are never used for tuning.
- Pushing to a branch triggers the Auto PR workflow (`.github/workflows/auto-pr.yml`): when CI passes on a push to a non-main branch (except `auto-opt-*`), it opens a PR to main and merges it on green CI. So a push is effectively a merge, and pushes need Craig's go.


## Quick links

| To do this | Read |
| :--- | :--- |
| See Craig's current specs and targets in one place | `docs/MASTER_SPEC.md` (master spec, single source of truth) |
| See the whole design on one page | `docs/overview/SPEC_SHEET.md` |
| Build it | `docs/build/BUILDERS_GUIDE.md` (order of work, gates, what to buy), then `docs/build/FAB_GUIDE.md` (printing and assembly) |
| Buy the parts | `docs/parts/BOM.md` (`docs/parts/BOM.csv`) |
| Check the engineering | `docs/overview/SYSTEMS_SPEC.md` (power, battery, brain, thermals, skin, dock), `docs/electrical/CURRENT_LIMIT_STUDY.md` (peak battery current per size; two-level limit approved by Craig), `docs/electrical/POWER_6S.md` (6S power system for the AK45-10 knees; HD-S 6S1P pack), `docs/electrical/REGEN_BRAKING.md` (knee and servo regeneration on the 6S bus: peak bus voltage per size, the brake clamp, why the pack never sees it), `docs/electrical/CHARGING_DOCK.md` (charging dock on the 6S system: charge current per pack, supply, contacts on the pod's rear face, alignment, charge fuse and OVP), `docs/overview/SAFETY.md` (hazard analysis, the full-robot E-stop requirement and the safe first power-up), `docs/thermal/SKIN_SURFACE_MODEL.md` (skin surface temperature at 6S over the knees, the rear pod and the torso electronics against the 41 °C cap), `docs/thermal/KNEE_THERMAL.md` (AK45-10 knee thermal estimate under the skin: time to the throttle temperature, sustained torque, firmware parameters), `docs/electrical/BMS_FIT_OPTIONS.md` (BMS fit options, proposal needing Craig's OK), `docs/electrical/POWER_DIST_FIT_OPTIONS.md` (rear electronics pod: contactor and fuse distribution, confirmed by Craig 11:56 PM PT), `docs/overview/SCALE.md` (sizes, masses, servos), `docs/sim/SIM_RESULTS.md` |
| See what is decided and what is open | `docs/DECISIONS.md`, `docs/overview/LOCKS.md`, `docs/overview/POLISH_NOTES.md` |
| Check the pelvis bay, the spine passage, thermal paths and the assembly order | `docs/mechanical/PELVIS_HOUSING.md`, `docs/mechanical/SPINE_OPENING.md`, `docs/thermal/SKIN_OUTSIDE_MODEL.md`, `docs/mechanical/TORSO_VENTS.md`, `retired/docs/build/ASSEMBLY_OUTLINE.md` |
| See every open flag, by who acts on it | `docs/OPEN_FLAGS.md` |
| Wire it | `docs/electrical/pinout.md` (pins, servo IDs, power) |
| Measure it (open items) | `docs/BENCH_PROCEDURES.md` (what to measure, pass values, where to record) |


## Repository layout

Every folder has a README that lists each of its files: `docs/README.md` (the documents by topic: `docs/overview/`, `docs/build/`, `docs/parts/`, `docs/mechanical/` with `docs/mechanical/joint_stops/`, `docs/electrical/`, `docs/thermal/`, `docs/sim/`, `docs/img/` with `docs/img/concept/`), `sim/README.md` (with `sim/mujoco/results/README.md` for the saved MuJoCo results), `test/README.md` (`test/repo/`, `test/firmware/`, `test/mechanical/`, `test/electrical/`, `test/thermal/`, `test/sim/`, `test/parts/`), `bom/README.md`, `cad/README.md` and `hardware/README.md`. The files were moved into these folders on 2026-12-10 (Jade's call for Craig's review); `docs/MOVED_FILES.md` maps every old path to its new one (older `docs/DECISIONS.md` entries keep the old paths).

| Path | Contents |
| :--- | :--- |
| `ROADMAP.md` | Summary of the roadmap targets and paper estimates in one timeline (L and HD possibly by 2027, walking by 2030, small sizes fully articulated by 2032, HD-S about 2034 on the estimates, full articulation by 2035, hand stages 2030 / 2035 / 2040); the source docs (`docs/MASTER_SPEC.md` section 5, `docs/mechanical/HAND_DESIGN.md` section 9, `docs/articulation/CHEST_AND_ARMS.md` 7.1, `docs/articulation/POD_RELOCATION_STUDY.md`, OPEN_FLAGS E80) remain the reference |
| `cad/` | OpenSCAD parts: `femur_knee.scad` (CI-checked parameters), `unit1_master.scad` (S/M/L/HD variants), `hip_block.scad`, `head_shell.scad` (head shell, eyes, jaw), `forearm.scad` (forearm straight section with the three STS3032 pockets, all six sizes, the longer forearm of Craig's 2:53 AM PT decision), `torso_shell.scad` (torso shell, all six sizes), `shoulder_block.scad` (stacked layout), `servo_cluster.scad`, `dxl_servos.scad`, `knee_assist.scad`, `tendon_takeup.scad`, `toe_joint.scad`, `forefoot.scad`, `finger_joint.scad`, `palm.scad`, `dock.scad`, `ankle_joint.scad` (the ankle joint, all six sizes, hard stops; `docs/mechanical/ANKLE_JOINT.md`), `ankle_stage.scad` (2.5:1 ankle stage concept, pending the sim), `ankle_linkage.scad` (parallel-linkage ankle, concept envelopes only, not the design of record), `joint_stops.scad` (joint hard-stop ring, plate and pads; table in `joint_stops_data.scad`), `ak45_knee.scad` + `ak45_knee_lib.scad` (the applied AK45-10 knee block: femur, floor plate, yoke, tube, drums, all six sizes), `knee_block_ak45.scad` (superseded AK45 study sketch, kept for the study's numbers), `toe_tendon_spring.scad` (toe flexor spring line: idler, tensioner, slider, anchor, fairlead; docs/mechanical/TOE_TENDON_REDESIGN.md) |
| `bom/` | `head_design.py` (head shell, eye, jaw and camera fit), `arm_wrist.py` (forearm and wrist servo fit against the joint-stop numbers, the new forearm links, their mass and torque effect), `contactor_study.py` (second series contactor options, pod depth, torso depth, S CoM, dock POD_X), `torso_shell.py` (torso shell depth, fill, S mass and CoM delta), `build_bom.py`: the bill of materials as data; `python3 bom/build_bom.py` regenerates `docs/parts/BOM.md` and `docs/parts/BOM.csv`; `mass_budget.py` (mass per size), `mass_gaps.py` (what final() does not carry yet: second contactor, 1/0 AWG feed, F_BANK, toe tendon, S torso deepening; mass and CoM per size; writes `docs/parts/MASS_GAPS.md`), `pelvis_packaging.py` (pelvis and torso fit with the selected parts), `current_study.py` (peak-load battery current), `power_6s.py` (6S battery current and the HD-S pack check), `regen_study.py` (knee and servo regeneration, writes the tables of `docs/electrical/REGEN_BRAKING.md`), `dock_study.py` (charge current, dock supply and contacts against the grown pod, writes the tables of `docs/electrical/CHARGING_DOCK.md`), `knee_thermal.py` (AK45-10 knee thermal estimate), `ankle_joint.py` (ankle joint heights, stops, mass and CoM), `ankle_stage.py` (ankle stage numbers), `ankle_linkage_study.py` (parallel-linkage ankle: reach, torque, speed, backlash, mass and part count against the drawn ankle), `ankle_dorsi_stage.py` (ankle dorsiflexion headroom beyond 20° per size and the 2.5:1 stage keep-out numbers), `ak45_study.py` (AK45-10 deep knee block study tables), `swing_speed_bar.py` (raised swing-end knee speed bar and the AK45-10 pass/miss per size and voltage), `knee_skin_thermal.py` (skin surface over the AK45-10 knees against the 41 °C cap), `skin_surface_6s.py` (knees, pod and torso skin temperature at 6S; writes `docs/thermal/SKIN_SURFACE_MODEL.md`) |
| `sim/` | `budget.py` (mass and current budget), `unit1_sim.py` (models), `variants.py` (S/M/L/HD/HD-S/HD-M), `run_sim.py` (writes `docs/sim/SIM_RESULTS.md`), `ak45_knee.py` (AK45 knee block numbers; writes `docs/mechanical/AK45_KNEE_BLOCK.md`), `sim_mass.py` (the mass the sim carries per size: `mass_budget.final()` plus the AK45-10 knee block; writes `docs/sim/SIM_STEP5.md` (sim step 5: walking speed, Basic and Intermediate tiers, ankle margins), `docs/sim/SIM_MASS.md`), `hip_yaw_clearance.py` (hip-yaw clearance between the legs: the full swept circle is not reachable, the reachable gap and the flexed-hip toe-in limits; writes the generated tables of `docs/mechanical/HIP_YAW_CLEARANCE.md`), `joint_stops.py` (joint stop sweep; writes `docs/mechanical/JOINT_STOPS.md` tables, the per-size JSON and `cad/joint_stops_data.scad`), `toe_tendon_study.py` (toe tendon redesign study: writes `sim/toe_tendon_params.json` for the sim job and the tables in `docs/mechanical/TOE_TENDON_REDESIGN.md`; raw MuJoCo runs in `sim/toe_tendon_results.json`) |
| `firmware/` | ESP32-S3 stand firmware (PlatformIO); `NOTES.md` lists the approved firmware requirements; `firmware/include/joint_limits.h` (driver-layer soft limits; number tables updated by `sim/joint_stops.py --firmware`) holds the per-size joint soft limits of `docs/mechanical/JOINT_STOPS.md`, clamp and approach cap implemented in the driver layer; the hand module (`hand.h`, `hand.cpp` and friends) is described in `docs/mechanical/HANDS.md`; `firmware/include/hip_pitch_ak45_config.h` holds the CAN IDs (3 and 9) and actuator constants of the AK45-10 hip pitch (2026-12-11, config only, driver open: OPEN_FLAGS E114), and `joint_limits.h` carries the per-leg hip-yaw band table (E113) generated by `sim/hip_yaw_clearance.py --firmware` |
| `test/` | pytest (`pytest test/`), grouped in `test/repo/` (links, docs, README, bench), `test/firmware/` (with the C++ harnesses), `test/mechanical/`, `test/electrical/`, `test/thermal/`, `test/sim/`, `test/parts/`; index `test/README.md` |
| `docs/` | Current: `docs/OPEN_FLAGS.md` (every open flag sorted: fixed, owned by a running job, for the fabricator, needs Craig), `docs/overview/SYSTEMS_SPEC.md`, `docs/build/BRINGUP_GUIDE.md` (first power-on, bus scan, IMU, knees, first stand), `docs/mechanical/AK45_KNEE_BLOCK.md` (applied AK45-10 knee block, springs, masses and CoM), `docs/mechanical/HIP_BLOCK_AK45.md` (hip block redrawn for the AK45-10 hip pitch at all six sizes: changes, toe-in check, fabricator confirm list), `docs/mechanical/KNEE_ROM_155_STUDY.md` (155° knee study: no to 155°, calf meets thigh at 142–148° with skin), `docs/mechanical/JOINT_STOPS.md`, `docs/mechanical/HEAD_DESIGN.md` (head shell, eyes, jaw and camera fit: `cad/head_shell.scad`, `bom/head_design.py`), `docs/mechanical/ARM_WRIST.md` (forearm and wrist fit against the joint-stop numbers: the forearm cannot hold its three servos, options for Craig), `docs/electrical/CONTACTOR_FIT.md` (the second series contactor against the pod and torso depth: options with numbers, the pick, the S pod position and CoM, dock `POD_X`), `docs/mechanical/TORSO_SHELL.md` (torso shell: S depth 100.1 mm so the rear pod sits flush, fill, mass and CoM delta, open fits), `docs/overview/SCALE.md`, `docs/DECISIONS.md`, `docs/sim/SIM_RESULTS.md`, `docs/build/FAB_GUIDE.md`, `docs/build/BUILDERS_GUIDE.md`, `docs/BENCH_PROCEDURES.md`, `docs/mechanical/HANDS.md`, `docs/parts/BOM.md`, `docs/parts/BOM.csv`, `docs/overview/SPEC_SHEET.md`, `docs/overview/POLISH_NOTES.md`, `docs/overview/LOCKS.md`, `docs/overview/DESIGN.md`, `docs/electrical/pinout.md`, `docs/overview/DIMENSION_SHEET.md`, `docs/build/PHASE0.md`, `docs/build/MEASUREMENT_CARD.md`, `docs/mechanical/GAIT_GAP_PROPOSAL.md`, `docs/overview/SIZE_LADDER_PROPOSAL.md`, `docs/mechanical/ANKLE_JOINT.md`, `docs/mechanical/ANKLE_STAGE.md`, `docs/mechanical/PARALLEL_ANKLE_RSU.md` (parallel RSU ankle spec with two DAMIAO actuators on the shank against the serial STS3250 ankle: requirement at 1.2–1.4 m/s, linkage, foot mass, torque, workspace, bandwidth, packaging and mass flags), `docs/mechanical/ANKLE_LINKAGE_STUDY.md` (parallel-linkage ankle study: per-size comparison with the drawn direct-drive ankle, verdict: keep direct drive, option only), `docs/mechanical/AK45_DEEP_KNEE_PROPOSAL.md` (AK45-10 knees in a deeper block on 6S: fit, mass, speed, thermal, adoption checklist), `docs/electrical/ELECTRONICS.md` (wiring: one-line diagram, 6S gauges, harness per size, labels, CAN bus, safety signals, USB link), `docs/mechanical/TOE_TENDON_REDESIGN.md` (toe tendons that offload the ankle: options, chosen spring line, per-size ankle RMS, mass, CoM, Needs-OK items), `docs/electrical/FUSE_PCB.md` (custom two-board mini-blade fuse PCB, 32 positions: current paths, copper and heat estimates, pod fit), `docs/electrical/RESERVE_BANK_ELECTRONICS.md` (reserve-bank electronics for the 10S supercap string: ideal-diode OR-ing, bank feed fuse, 15 s watchdog, discharge, service disconnect), `docs/parts/PRINT_MANIFEST.md` (every printed part per size: OpenSCAD command, material, infill, orientation, volume, mass and print-time estimates; generated from the CAD by `tools/print_manifest.py`, measurements in `docs/parts/print_manifest.json`), `docs/parts/COMPONENT_DATA.md` (sourced servo temperature limits, C018 idle and no-load current, skin material data, jaw / neck-tilt / eye load estimates and STS3032 speed against the syllable rate; every number cited, the rest TBD), `docs/mechanical/KNEE_PAD.md` (135° seated-crouch knee flexion-stop pad: cast Dragon Skin 10 in a femur-neck pocket, first contact 137°, `cad/knee_pad.scad`, `bom/knee_pad.py`), `docs/mechanical/CF_SPAR_INSERTS.md` (optional carbon-fibre spar inserts in the HD-family femur bar: four 10 x 1 mm strips, stiffness and mass, `cad/cf_spar.scad`, `bom/cf_spar.py`; option only, not in totals) Also `docs/thermal/SKIN_OUTSIDE_MODEL.md` (skin outside the torso model while the PCM melts) and `docs/mechanical/TORSO_VENTS.md` (torso vent and fan study), both generated (backlog 134 + 132).; the six-foot L regen-braking firmware limit proposal is `docs/electrical/REGEN_LIMIT_SPEC.md` (ESTIMATES) |
| `docs/optimization/` | dated before/after optimization and re-sizing reports: `docs/optimization/ACTUATOR_SIZING_1P4_2026-12-11.md` (actuator sizing re-run at a literal 1.2 and 1.4 m/s: per-joint required vs available for the AK45-10, MX-64AT, XM540, STS3250 and DM-J6248P, shortfall factors, torque density, mass iteration; tables written by `sim/actuator_sizing_literal.py` `--write`; paper ESTIMATES), `docs/optimization/TORQUE_BUDGET_REALISTIC_2026-12-11.md` (realistic torque budget: makers' torque-speed curves, efficiency, reflected rotor inertia, thermal derating and hand tendon losses; ankle pitch and hand continuous grip flip from pass to fail; revised 2030 knee requirement; tables written by `sim/torque_budget_realistic.py` `--write`) |
| `docs/sim/FICTIONAL_HW_CEILING_2026-12-13.md` | Six-foot L fictional-hardware ceiling for the unified 19/19 bar (Craig, 9:12 AM PT Dec 13): documented example of the hardware-and-controller gap between today's build (RETUNE_V3 on the 107.64 kg mass-cut build) and 19/19 on every task at all five weights; FICTIONAL design ceiling, ESTIMATES, no design change |
| `sim/mujoco/results/six_foot_hipyaw_rs04.json` | Hip yaw S03 sim cap corrected to the RS04 (120 N.m, 200 rpm) per Craig, Dec 14: RETUNE_V3 walking 16/16/17/18/15 and PUSH19 7/5/9/14/12 at the five weights, hip yaw RMS vs the 40 N.m rating (sim ESTIMATES, practice sets only) |
| `sim/mujoco/six_foot_hipyaw_ctl.py` | Six-foot L RETUNE_V4 (Jaden, Dec 15; Craig voice 1:06 AM PT): opt-in hip yaw driver current limiter for the RS04 (I2t-style: running mean square of the commanded torque over 3 s pulls the allowed torque from the 120 N.m peak toward the 40 N.m rating, soft knee 0.85) inside the controller, plus kpg_hip_yaw=1.3 on top of RETUNE_V3 (unchanged and still the default); `battery_v4` CLI, OPT_HY_CTL / OPT_HY_TOKENS overrides (sim ESTIMATES, practice sets only) |
| `sim/mujoco/results/six_foot_retune_v4.json` | Six-foot L RETUNE_V4 (hip yaw RS04 driver current limiter 120 to 40 N.m over 3 s + kpg_hip_yaw 1.3), Dec 15: walking 19/16/18/19/18 (90/95; RETUNE_V3 with RS04 82, old cap 87) and PUSH19 9/11/8/12/10 (50/95; 47, old cap 53) at 104.58 / 106.11 / 107.64 / 107.80 / 109.26 kg, hip yaw RMS per weight, candidate screen (sim ESTIMATES, practice sets only) |
| `sim/mujoco/kungfu_zerofall.py` | Six-foot L kung fu zero-fall harness and whole-body controller (Jaden, Dec 15; Craig voice 1:06 AM PT, 19/19-clean bar): fictional-ceiling model (0.40 x 0.22 m sole, sole-plate yaw pivot with a stiff lock under each foot, toes / wrists / forearm rolls rigid), C1-C10 of the zero-fall harness SPEC.md (out-of-repo spec, /workspace/unit1-night-2026-12-13_out/zerofall_harness) as written, 1 ms weighted-least-squares WBC with contact / CoP / friction / torque-cap limits, COM / tilt / swing-foot / spin-yaw tasks, bounded feedback, struck-limb compliance; moves: the original five plus horse / crane stance, rising / inward / low block, straight punch; CLI `python kungfu_zerofall.py MOVES MODELS N OUT.jsonl`; practice seeds only, held-out refused (sim ESTIMATES) |
| `sim/mujoco/results/kungfu_zerofall_2026-12-15.json` | Six-foot L kung fu zero-fall screens at the 19/19-clean bar (Jaden, Dec 15): 11 forms x 5 weights x 19 practice runs with the iteration-4 `sim/mujoco/kungfu_zerofall.py` defaults; clean / falls / failed executions and failing criteria per cell; horse stance, inward block, low block, straight punch 19/19 at all weights (19-run screens, sim ESTIMATES, fictional-ceiling hardware, practice seeds only) |
| `docs/sim/KUNGFU_VOCABULARY_2026-12-15.md` | Six-foot L kung fu move vocabulary and scope on the fictional-ceiling hardware (Jaden, Dec 15; Craig voice 1:06 AM PT, "all forms of kung fu"): categories, priority order (original five, stances, blocks, basic strikes, kicks, footwork, short forms), hardware and controller needs per form, out-of-scope list with reasons (throws and locks need an opponent model; aerials, ground work and weapons need new hardware), ceiling gaps (shoulder yaw 35 N·m row, girdle no row, pivot tread), Dec 15 status: horse stance, inward block, low block and straight punch 19/19 at all five weights, crane stance 50/95, rising block and the original five 0/95 (sim ESTIMATES, practice seeds only) |
| `sim/mujoco/six_foot_pivot.py` | Six-foot L ball-of-foot yaw pivot in the sim (Dec 14, opt-in OPT_FOOT_PIVOT=1, off by default): pad, yaw hinge with its own limits, walking lock, spin twist rig (MuJoCo ESTIMATES, practice seeds) |
| `docs/sim/FOOT_PIVOT_SPEC_2026-12-14.md` | Six-foot L ball-of-foot yaw pivot spec for the fabricator (Dec 14): 730 N.m lock, mechanism, interfaces, mass and cost ESTIMATE, bench tests, open risks |
| `docs/HANDOFF_2026-12-16.md` | Unit-1 handoff for Friday, Dec 18, 2026 (Jaden, Dec 16): split of work between this account and Craig's other Grok account, branch and push status (remote main `590dd9b`, local `10afa30`), push house rules, walking 90/95 and PUSH19 50/95 with RETUNE_V4, kung fu status and blockers, timeline ESTIMATE, key box paths |
| `docs/checkpoints/2026-12-24_checkpoint.md` | Unit-1 Dec 24, 2026 afternoon checkpoint summary covering DeepMimic v5c, Step 12 martial arts v2, and two-robot boxing match v1 (simulation estimates; not a locomotion sign-off) |
| `docs/AUDIT_2026-12-12.md` | Repository completeness audit of 2026-12-12 (three passes: keyword scan; structure, index and superseded-part cross-reference; link and reference integrity plus a fresh rescan). Lists every open marker (to-do, to-be-decided and stand-in values), empty section and unfinished item with its file and line, and every retired item (moved, or left in place because code, tests or CI reference it). Flags only: no design value changed |
| `sim/mujoco/` (geared ankle study) | `sim/mujoco/geared_ankle_study.py` runs the Basic-tier walking, the loads, the dorsiflexion-stop sensitivity and the actuator probe on the stock and the 2.5:1 geared ankle and writes `docs/mechanical/GEARED_ANKLE_STUDY.md` from the saved `sim/mujoco/results/geared_ankle_results.json` (sim ESTIMATES; no spec changed); `sim/mujoco/tier_revalidation.py` is the gated Basic, Intermediate, Challenging runner (soft limits read from `docs/mechanical/joint_stops/joint_stops_<size>.json`, swing-end bars 770/742/718/695/675/675 °/s, later tiers NOT RUN unless the earlier one passes); `test/sim/test_geared_ankle_study.py` |
| `sim/mujoco/` (forearm effect) | `sim/mujoco/forearm_effect.py` builds each size with the old and the new (longer) forearm in a scratch folder and runs the standing arm swing and the forward reach on both; nothing is saved (`docs/mechanical/ARM_WRIST.md` section 5) |
| `sim/custom_model.json`, `retired/docs/sim/CUSTOM_MODEL.md`, `docs/sim/CUSTOM_MODEL_SOFTWARE_TRACK.md` (custom model, Craig 2026-12-12 4:37 AM PT; companion software track, CONTINGENT, not started) | A separate model entry, not a size: Unit-1 with custom 2035-spec motors at the knee, ankle pair, hip pitch and hip roll, same morphology, skin and controller as main. Build cost is $30,000 per robot, a ROUGH GUESS (Craig's 4:51 AM PT reference price, not a quote; the computed page estimate is kept only as a provenance note), with Craig's budget bands; test `test/sim/test_custom_model.py`. |
| `docs/overview/FULLSIZE_SIZE_LADDER.md` | Full-size Unit-1 target size ladder (Craig, 2026-12-12 5:04 AM PT, Medium corrected 5:05 AM PT): FS-S 5 ft (1524 mm), FS-M 5 ft 6 in (1676 mm), FS-L 6 ft (182.88 cm, 1830 mm design value); sizing spec only, the existing small-scale models stay untouched and active. Standing build rule for the full-size project (Craig, 5:06 AM PT): custom-assemble-first, phase one build-at-any-cost, phase two cheapen-as-much-as-possible. |
| `docs/overview/FULLSIZE_MASS_BUDGET.md` | Six-foot L bottom-up mass budget (section 23 carries the current totals on this branch: 107.64 kg and $35,701.40, ESTIMATE; sections 19 and 20 carry the main `959f907` totals, 106.11 kg and $35,626.27) (Craig's 80-100 kg target, 2026-12-12 5:52 AM PT): config B as-is is 209.97 kg (ESTIMATE), the stock-first B-lite actuator set reaches 97.15 kg (ESTIMATE); config B headroom and light-frame sim results; config B unchanged |
| `docs/overview/FULLSIZE_SMALL_L_REFERENCE.md` | Frozen verbatim copy of the small-L sections the six-foot L slot map cites (servo list, scale lock table, articulation pages), so six-foot docs do not link small-scale files (decoupling D6, 2026-12-12) |
| `docs/mechanical/SLOT_MAP_6FT_L.md` | Six-foot L (1830 mm) slot map: every component mounting position and interface, with scaled requirement and the part slotted in each slot (Craig, 2026-12-12 5:34 AM PT; specification only). Current counts: 207 slots, 187 stock, 9 custom placeholders, 10 n/a, 1 deferred. |
| `cad/frame_6ftL/revB/` | Six-foot L frame fabrication CAD rev B (PR #83): text files, STEP models and scripts in the repo; the binary drawings, previews and zip are on Google Drive (`cad/frame_6ftL/revB/BINARIES_ON_DRIVE.md`). See [Frame CAD rev B](#frame-cad-rev-b) |
| `retired/README.md` | Index of retired material: superseded docs, walk pass docs, small-scale docs and patch records of stale branches |
| `retired/branches/six-foot-frame-cad-revB-text-2026-12-12/DECISIONS_diff_vs_main_1a68b20.diff` | Record of the PR #82 branch (closed unmerged): its `docs/DECISIONS.md` diff against main `1a68b20`, the only content on that branch not already in main's history |
| `sim/mujoco/` (walking controller) | `sim/mujoco/dcm_walk.py` (DCM walking and balance controller: footstep plan, admittance stabiliser, capture-point step adjustment, step-length dial `StepLengthDial` / `walk_dial`, trailing-heel rise `heel_deg`, off by default), `sim/mujoco/dcm_basic.py` (Basic tier with it, per-size ankle pick, `--dial`, `--knee-spring`), `sim/mujoco/reach_bound.py` (static forward-reach bound; `--hip-lean` hip-lean reach check), `sim/mujoco/walk_margins.py` (peak torque / limit, ZMP margin, push recovery), settings `sim/mujoco/dcm_walk_params.json`, results `sim/mujoco/results/walking_controller_results.json`, `sim/mujoco/results/reach_bound.json`, `sim/mujoco/results/step_dial_S.json`, `sim/mujoco/results/tightening_results.json`, `sim/mujoco/results/heel_lift_results.json` (heel lift / toe-off at S, knee spring 1.5 vs 0.95), `sim/mujoco/results/hip_lean_reach.json` (hip-lean forward reach per size); walk mode (human-style gait, Craig 5:32 AM PT on): `sim/mujoco/walk_mode_model.py` (articulation, hybrid foot, foot and full-body silicone, proposed 2.5:1 ankle as the walk-mode default), `sim/mujoco/walk_mode_eval.py`, results `sim/mujoco/results/walk_mode_results.json` and `sim/mujoco/results/foot_skin_results.json`, write-up `docs/sim/WALK_MODE_FOOT_SKIN.md`; walk mode pass 2 on the drawn 2.5:1 ankle (all six sizes, robust 3-seed search, 8-perturbation reruns, turn search, stage clearance): write-up `retired/docs/sim/WALK_MODE_PASS2.md`, results `sim/mujoco/results/walk_mode_pass2_results.json`; walk mode pass 3 (full silicone body headline: 20 mm stage clearance as a hard rule, robust-first controller, rated-torque check, normal-walk and run targets, paper actuator requirements at the 40.82 kg cap; `sim/walk_speed_requirements.py`): write-up `retired/docs/sim/WALK_MODE_PASS3.md`, results `sim/mujoco/results/walk_mode_pass3_results.json`; walk mode pass 4 (gait planner `sim/mujoco/gait4.py`: stride ramp, energy-aware step timing, human gait features; full-body turns): write-up `retired/docs/sim/WALK_MODE_PASS4.md`, results `sim/mujoco/results/walk_mode_pass4_results.json`; walk mode pass 5 (torque-aware joint layer `sim/mujoco/torque5.py`: walks hold 8/8 on the rated-torque servo model; full-body turns re-checked): write-up `retired/docs/sim/WALK_MODE_PASS5.md`, results `sim/mujoco/results/walk_mode_pass5_results.json`; walk mode pass 6 (controller variation study `sim/mujoco/walk_variation6.py`: stride timing, hip–knee torque split, arm-swing coupling): write-up `retired/docs/sim/WALK_MODE_PASS6.md`, results `sim/mujoco/results/walk_mode_pass6_results.json`; walk mode pass 7 (per-size stride-timing re-search, `sim/mujoco/timing7.py`): write-up `retired/docs/sim/WALK_MODE_PASS7.md`, results `sim/mujoco/results/walk_mode_pass7_results.json`; walk mode pass 8 (continuous stabilizer and stop fixes in `sim/mujoco/dcm_walk.py`, evaluation sets `sim/mujoco/eval_sets8.py`, planner cap `sim/mujoco/feas8.py`, 3 s stand rule, flat vs randomized-slope tuning, one-shot held-out and floor validation), `docs/sim/WALK_MODE_PASS8.md`, results `sim/mujoco/results/walk_mode_pass8_results.json`; fall-recovery / get-up skill spec (cushioning, roll-over, self-rise; not trained) `docs/sim/FALL_RECOVERY.md`; L standing-stability analysis and fix plan (practice-only failure modes, L vs HD mechanics, ranked fix screen, fresh one-shot sets `sim/mujoco/eval_sets9.py`) `docs/sim/L_STANDING_ANALYSIS.md`; expanded get-up skill set (chair, quadruped, prone push-up, side-sit, kneel, squat, floor-sit and assisted rises; paper estimates, torque screen `sim/getup_skills.py`) `docs/sim/GETUP_SKILLS.md`; stabilizer envelope study (rise-mode transitions, slow CoM mode, practice 0.5 / 1 deg tilt stress test, feasible-now vs 2030-class table; `sim/mujoco/stabilizer_envelope.py`): write-up `docs/sim/STABILIZER_ENVELOPE.md`, results `sim/mujoco/results/stabilizer_envelope.json`; heel-length study (rear sole +0 / +10 / +17 / +21 mm on practice floors, serial ankle; `sim/mujoco/heel_study.py`): write-up `docs/sim/HEEL_STUDY.md`, results `sim/mujoco/results/heel_study.json`; backward-push test (+0 / +17 mm, new-seed practice set; `sim/mujoco/push_study.py`, `sim/mujoco/eval_sets_push.py`): write-up `docs/sim/PUSH_STUDY.md`, results `sim/mujoco/results/push_study.json`; uphill 1 deg diagnosis and slope-aware step plan (`sim/mujoco/uphill.py`, runner `sim/mujoco/uphill_run.py`): write-ups `retired/docs/sim/UPHILL_DIAGNOSIS.md` and `docs/sim/UPHILL_FIX.md`, results `sim/mujoco/results/uphill_fix.json` (branch uphill-diagnosis-2026-12-11); heel-length study (rear sole +0 / +10 / +17 / +21 mm on practice floors, serial ankle; `sim/mujoco/heel_study.py`): write-up `docs/sim/HEEL_STUDY.md`, results `sim/mujoco/results/heel_study.json`; backward-push test (+0 / +17 mm, new-seed practice set; `sim/mujoco/push_study.py`, `sim/mujoco/eval_sets_push.py`): write-up `docs/sim/PUSH_STUDY.md`, results `sim/mujoco/results/push_study.json`; floor generalization test (walks of record on unseen floors, graceful / cliff verdicts, overfitting flags, three balance fixes; `sim/mujoco/floor_generalization8.py`): write-up `docs/sim/FLOOR_GENERALIZATION.md`, results `sim/mujoco/results/floor_generalization8.json`; write-up `docs/sim/WALKING_CONTROLLER.md`; test `test/sim/test_walking_controller.py`; `sim/mujoco/stair_test.py` (stair test for all six sizes, scaled residential stair up and down, strict pass rule, frozen practice / held-out split, practice-only baseline; `docs/sim/STAIR_TEST.md`); parallel DM-J6248P RSU ankle option `sim/mujoco/rsu_ankle.py` (`build_model.py --ankle rsu_j6248p`; coupled J^-T limits, +-25 deg stops, armature, motor mass; doc `docs/sim/PARALLEL_ANKLE_SIM.md`); sim fidelity upgrades 1–8, opt-in, branch sim-fidelity-2026-12-11: `sim/mujoco/fidelity.py`, `sim/mujoco/hil.py` (`docs/sim/SIM_FIDELITY_UPGRADES.md`); in-gait stabilizer search (OPEN_FLAGS B23 h): `docs/sim/STABILIZER_IN_GAIT.md` (no in-gait gain kept; picks stay at stab_gait 0); walk speed toward 1.2–1.4 m/s `sim/mujoco/walk_speed_2030.py` (`docs/sim/WALK_SPEED_1P2_1P4.md`: current-actuator ceiling and a hypothetical 2030-class actuator override, flat practice runs only; 1.2 / 1.4 m/s not reached); speed controller v1 `sim/mujoco/speed_ctrl.py` (`docs/sim/SPEED_CONTROLLER.md`: footstep MPC on the whole-body walker, 2030 variant, practice only; interim M and HD-M), code `sim/mujoco/stab_gait_search.py`, frozen one-shot floor set `sim/mujoco/eval_sets10.py`; RSU tuning pass `sim/mujoco/rsu_tune.py` on branch rsu-ankle-tuning-2026-12-11, doc `docs/sim/RSU_ANKLE_TUNING.md`; RSU ankle re-tune with a stance-width lever (`rsu_tune.py --stance`, doc `docs/sim/ANKLE_RETUNE_2026-12-12.md`; pass 4 (Dec 15, branch auto-opt-ankle-2026-12-15, not merged, nothing adopted): `docs/sim/ANKLE_RETUNE_2026-12-15.md`; pass 5 (Dec 16, branch auto-opt-ankle-2026-12-16, not merged, trunk pitch adopted at HD-M and L): `docs/sim/ANKLE_RETUNE_2026-12-16.md`; pass 6 (Dec 17, branch auto-opt-ankle-2026-12-17, not merged, trunk-pitch fine steps, nothing adopted): `docs/sim/ANKLE_RETUNE_2026-12-17.md`; pass 12 (Dec 23, branch auto-opt-ankle-2026-12-23, not merged, stance width with trunk-pitch and ankle-roll gain steps, fast pass re-using the 12-22 runs, nothing adopted): `docs/sim/ANKLE_RETUNE_2026-12-23.md`, branch auto-opt-ankle-2026-12-12); pass 2 of 2026-12-13, stance width with k_ank / knee_kp and the wider WIDE2 practice set, no candidate adopted (`sim/mujoco/rsu_tune.py --stance2`, doc `docs/sim/ANKLE_RETUNE_2026-12-13.md`, branch auto-opt-ankle-2026-12-13); pass 3 with the ankle-roll gain lever and the WIDE3 set (`rsu_tune.py --stance3`, doc `docs/sim/ANKLE_RETUNE_2026-12-14.md`, branch auto-opt-ankle-2026-12-14) |
| `sim/audit/` (whole-body movement audit) | `docs/sim/BODY_AUDIT.md` (every movement at all six sizes against an average adult scaled to each size, in three parts: upper body, lower body, full body), ranked issues and picks for Craig; code `sim/audit/upper_body.py`, `sim/audit/lower_body_sim.py`, `sim/audit/full_body_sim.py`, `sim/audit/human_ref.py` (sourced human values), report `sim/audit/body_audit_report.py` (+ `sim/audit/issues.md`), results `sim/audit/upper_body_results.json`, `sim/audit/lower_body_results.json`, `sim/audit/full_body_results.json`; test `test/sim/test_body_audit.py` |
| `docs/mechanical/ANKLE_REDESIGN_STUDY.md`, `docs/mechanical/ELBOW_UPGRADE_STUDY.md` (Craig's 5:42 AM PT audit picks) | Ankle redesign study, all six sizes (`bom/ankle_redesign_study.py`, data `sim/audit/ankle_redesign_results.json`): heel-rise torque against the stock STS3250, the 2.5:1 stage, other repo actuators and a push-off spring; dorsiflexion stops 20-32.5°; mass and CoM against the 27.2 kg cap; assumes the hybrid foot (5:54 AM PT); picks D6-D8. Elbow upgrade study (`bom/elbow_upgrade_study.py`, data `sim/audit/elbow_upgrade_results.json`): STS3250 class picked, +39.0 g in `bom/mass_gaps.py`. Basic reach bar per size: `sim/mujoco/baselines.py` `BASIC_REACH_BAR_M`. Tests `test/sim/test_audit_picks.py`. ESTIMATES. |
| `docs/mechanical/HAND_DESIGN.md` (hand design, Craig 2026-12-11 3:57 PM PT) | Hand design study, all six sizes (`bom/hands.py`, test `test/mechanical/test_hands.py`): grip targets against human and task numbers, tendon vs direct-drive fingers, mass per finger, arm inertia about the shoulder, 2030 / 2035 / 2040 roadmap, leash / knife / comb safety caps and picks for Craig |
| `docs/articulation/` (full articulation, JAD-83) | The nine later-phase joints Craig approved at 4:05 AM PT, sized per size and drawn as concept CAD: SPINE.md (waist yaw and spine bend), HANDS_WRISTS.md (finger splay, key pinch and opposition, touch and force sensing), LEGS.md (oblique subtalar ankle, passive knee twist, hip flexion to 120°), NECK_HEAD_GIRDLE.md (neck side bend, head turn to ±80°, shoulder girdle), ARTICULATION_OVERVIEW.md (summary table, mass against 40.82 kg and the 68.04 kg ceiling, picks for Craig), ARTICULATION_BENCH.md (bench B60 on), CHEST_AND_ARMS.md (round 2: chest re-check and build per size, arm studies, HD-S pack, full-articulation timeline), POD_RELOCATION_STUDY.md (can the SBC and boards leave the chest); numbers from `bom/articulation.py` (data `docs/articulation/articulation.json`), CAD `cad/spine.scad` and the other articulation SCAD files; ESTIMATES, nothing built |
| `docs/img/` | PNG renders of the CAD (`joint_stops/`, `ak45_knee/`, `ankle/`), made by the manual workflow `.github/workflows/render-images.yml` (Actions, Run workflow: OpenSCAD under xvfb, committed by the workflow; the box cannot commit binary files) |
| `docs/functional/` | Functional roadmap (Jaden, 2026-12-13, Craig 3:23-3:33 AM PT, ESTIMATES): `docs/functional/ROADMAP.md` (two scores: percent buildable = parts exist and assemble, percent functional = human-level spec per joint/limb; three-stage optimization sequence; commits section), `docs/functional/STAGE1_controller_spec.md` (no-gates controller speed search), `docs/functional/STAGE2_needed_hardware_spec.md` (needed-hardware target), `docs/functional/STAGE3_buildup_spec.md` (step-by-step build-up with both scores) |
| `tools/functional/` | Two-score tool (Jaden, 2026-12-13, ESTIMATES): `tools/functional/score.py` prints percent buildable (buildability.py plus an assembly gate) and percent functional (human-level spec per joint/limb, documented formula) for a build (usage: python3 tools/functional/score.py . --build main); `tools/functional/functional_spec.json` is generated by `score.py --write-spec` (human references with sources, actuator ratings, build evidence); tests `test/test_functional_score.py` |
| `tools/` | `tools/print_manifest.py` exports every printed part with OpenSCAD, measures it and writes `docs/parts/PRINT_MANIFEST.md` and `docs/parts/print_manifest.json` (`--check` is the fast test); STL exports stay git-ignored; `tools/buildability/buildability.py` counts the six-foot L buildable slots from `docs/mechanical/SLOT_MAP_6FT_L.md` (usage: python3 tools/buildability/buildability.py . [--dry-run]; classes in `tools/buildability/buildability_overrides.json`, one row per run appended to `tools/buildability/HISTORY.csv`; the audit is `tools/buildability/BUILDABILITY.md` (six-foot L, every slot classed stock now / orderable / custom / partial, with the live-check evidence, as of Dec 12, 2026, 8:10 PM PT) and the LOCKED baseline is `tools/buildability/BASELINE.md`: 66.84 percent buildable, 131 of 196 applicable slots, 63.29 percent of all 207; do not edit it) |
| `hardware/schematics/` | `hardware/schematics/gen_interconnect.py` writes the KiCad-format system netlist `hardware/schematics/unit1_interconnect.net`, the per-size wire list `hardware/schematics/harness_wirelist.csv` and the generated tables of `docs/electrical/ELECTRONICS.md` (`--check` for CI) |
| `hardware/fuse_pcb/`, `hardware/reserve_bank/` | KiCad files of the two fuse boards (`docs/electrical/FUSE_PCB.md`) and of the reserve-bank electronics schematic (`docs/electrical/RESERVE_BANK_ELECTRONICS.md`), with their generator scripts |
| `retired/` | Retired material, in one folder with a subfolder per reason (Jade's call for Craig's review, 2026-12-11): `retired/README.md` lists every moved file (the Moved files table) and the four superseded branches with tip SHAs and restore commands; `retired/superseded/docs/` holds the 13 older design notes that used to be in `docs/archive/` (`BUILD`, `FRAME`, `MASTER_DESIGN`, `OPTIMUS_MAP`, `UBHP-1`, `INDUSTRIAL`, `PIPELINE`, `TORQUE`, `MIN_PARTS`, `OPTIONAL_SHELL`, `VISION`, `CONSTITUTION`, `FAILURES`; superseded numbers possible); `retired/branches/` keeps each superseded branch's commits as an inert `.patch` file. On 2026-12-12 the small-scale assembly outline and custom model also moved (`retired/docs/build/ASSEMBLY_OUTLINE.md`, `retired/docs/sim/CUSTOM_MODEL.md`) and `retired/README.md` lists what was left in place and when to retire it. Nothing was deleted; decision records stay in `docs/DECISIONS.md` |
| `.github/` | `.github/workflows/ci.yml` (pytest and the SCAD parameter check), `.github/workflows/auto-pr.yml` (Auto PR: when the CI workflow passes on a push to a non-main branch, except `auto-opt-*` branches, it opens a PR to main if none is open and merges it with a merge commit, only if the PR head is the commit CI passed on; a failed merge leaves the PR open with a comment and the job goes red), `.github/workflows/auto-branch-cleanup.yml` (deletes a merged PR's head branch after the CI workflow passes on main at that merge commit, only if the branch tip is contained in main and it is not main) and issue templates |
| `docs/img/concept/` | `Unit-1_*_Render.jpg` (Craig's concept renders, moved from the repo root) |
| repo root | `README.md`, `.gitignore` (Python caches, STL exports, virtualenvs) |

## Gallery (Craig's renders)

Craig's concept renders, stored in `docs/img/concept/`. They show the look: a bare T-800-style frame (style reference only). The renders show carbon-fiber and machined-metal panels; the frame as drawn in `cad/` is printed SLA resin (carbon fiber is an approved HD option, not drawn), and the CAD is original geometry and the source of truth for dimensions. Each caption below was written from the image itself and says whether a CAD part in `cad/` matches it; none matches exactly, because the CAD is a simplified printed design and these renders are a style reference.

| Frame | Upper torso | Knees |
| :---: | :---: | :---: |
| ![Unit-1 frame render](docs/img/concept/Unit-1_Frame_Render.jpg) | ![Unit-1 upper torso render](docs/img/concept/Unit-1_Upper_Torso_Render.jpg) | ![Unit-1 knee render](docs/img/concept/Unit-1_Knee_Render.jpg) |
| `docs/img/concept/Unit-1_Frame_Render.jpg`: full standing figure, three-quarter front view, white background. Skull-faced head, neck, ribbed chest with white and black panels, arms with five-fingered hands, legs with black textured shin panels, feet with toes. No matching CAD (there is no full assembly) | `docs/img/concept/Unit-1_Upper_Torso_Render.jpg`: head, neck column, chest and both shoulders, cropped at the upper abdomen and forearms. Skull-faced head, rib-like chest braces, carbon-weave shoulder plates. No matching CAD (torso and head are not drawn; `cad/shoulder_block.scad` is a servo block and does not look like these shoulders) | `docs/img/concept/Unit-1_Knee_Render.jpg`: both legs from the hip housings to the upper shins, cropped at mid-shin. A knee pivot on each leg, and a cylinder-and-rod member beside each thigh. No matching CAD (the current knee is the AK45-10 block in `cad/ak45_knee.scad`; `cad/femur_knee.scad` is a bar with a knee clevis and `cad/knee_assist.scad` is a spring drum; none has a cylinder-and-rod member) |

| Ankle and foot | Hand |
| :---: | :---: |
| ![Unit-1 ankle render](docs/img/concept/Unit-1_Ankle_Render.jpg) | ![Unit-1 hand render](docs/img/concept/Unit-1_Hand_Render.jpg) |
| `docs/img/concept/Unit-1_Ankle_Render.jpg`: side view of the lower shin, ankle joint and foot with five toes, each with several segments. Partial match: `cad/forefoot.scad` and `cad/toe_joint.scad` draw the five-toe forefoot, but each CAD toe is one rigid segment; the ankle is drawn in `cad/ankle_joint.scad` with the 2.5:1 pitch gear stage beside it on the lateral side (Craig's 7:53 AM PT D9 layout, all six sizes, `docs/mechanical/ANKLE_JOINT.md` section 15), not as the render's linkage | `docs/img/concept/Unit-1_Hand_Render.jpg`: wrist cylinder, palm with strips across the back, four fingers and a thumb, each with several segments. Partial match: `cad/palm.scad` and `cad/finger_joint.scad` draw a palm with four fingers and a thumb, each finger with three joints; the look differs |

## Scope and locks

**Skin-on is the fully operational condition** (Craig-decided 2026-12-09, t319u). The removable elastomer skin is part of the operating robot from first power-up. Exposed-frame endoskeleton look (T-800-style brief; style reference only, original geometry, no film-accurate replica). The frame still has to pass full range of motion bare, before any skin goes on. Systems detail (power, battery, brain board, thermals, harness, skin, dock): `docs/overview/SYSTEMS_SPEC.md`.

**Scale lock:** 450–600 mm class. See `docs/overview/SCALE.md`.  
**Firmware lock:** open-loop stand + IMU PD trim. Not a walk.  
**Not DittoBot.** Voxel latch numbers stay in the other repo.

## System Overview

| Parameter | Specification | Notes |

## Small-scale design (450–600 mm, kept for the record)

**Small-scale status as recorded on 2026-12-09 (historical):** design and simulation stage. No physical unit has been built or measured; every number is from CAD, simulation or a datasheet unless it is labeled as measured, and the open items are listed in `docs/overview/POLISH_NOTES.md`. Firmware is V0.8: open-loop stand with IMU PD trim, not a walk. Main switched to the optimized, best-parts variant on 2026-12-09 (Craig-decided; `docs/DECISIONS.md`). Skin-on mass estimate 10.61–16.30 kg across the four size variants (includes 2 thumb opposition STS3032, +40 g, and the 11:11 PM PT BMS change, −76 to −156 g) against the 27.2 kg (60 lb) limit Craig set at 10:22 PM PT (was 15 kg; estimate, sim not re-run; **no size is over the limit**, the HD high end is 10.90 kg under it); bill of materials $10,250.33 (S) to $10,728.38 (HD) at pro-rata pack cost (AK45-10 knees, 1/0 AWG main feed, the rear electronics pod and the 2.5:1 ankle pitch stage of Craig's 6:31 AM PT pick A1, +$133.39; 2026-12-10) (previous baseline $8,202.21 to $8,493.03).

The sections below describe the earlier 450–600 mm small-scale design and are kept as they were, because tests check some of their values. The active design is the six-foot L described above.

| :--- | :--- | :--- |
| Height | 450–600 mm | 1/3 to 1/4 scale. Six size variants S / HD-S / M / HD-M / L / HD (HD-class = Heavy-Duty; H ≈ 449 / 483 / 516 / 550 / 584 / 584 mm; HD-S and HD-M adopted 2026-12-09 11:58 PM PT); CAD and firmware default to S, 110 mm links |
| Mass limit | **≤ 40.82 kg (90 lb)** (Craig, 2026-12-10 3:02 PM PT, all sizes; source of truth `bom/mass_budget.py` `CAP_KG`; was ≤ 27.2 kg (60 lb) from 2026-12-09 10:22 PM PT, ≤ 15 kg before that, t320u) | A cap, not an estimate. Frame and servos alone are estimated at 4.48–4.93 kg and the full skin-on estimate (battery, SBC, PCM, speakers, eyes, jaw, fan, magnets, harness, converters, skin) at 7.25–8.95 kg (`docs/overview/SCALE.md`, `docs/overview/SYSTEMS_SPEC.md`); per variant 7.25–8.60 (S) to 9.84–11.75 kg (HD) in the previous baseline; after the 2026-12-09 switch, the re-derived harness and the selected electrical hardware, about S 12.50–14.49, M 13.56–15.72, L 15.01–17.37 (Nexus pack at L), HD 16.23–18.73 kg (with the AK45-10 hip pitch, +0.254 kg, ESTIMATE, OPEN_FLAGS E114; before it HD 15.98–18.47 kg) with the 6S power system, the lengthened forearms (Craig 2:53 AM PT 2026-12-10), the grown rear pod (Craig 12:36/12:37 AM PT), the AK45-10 knee block, the drawn ankles and the 2.5:1 ankle pitch stage drawn beside the ankle (Craig 6:31 AM PT A1, 7:53 AM PT D9) (4S with the pod: 14.24–16.86 kg; AK45-10 knee mass not included) after the thumb opposition servos, the 11:11 PM PT BMS change and the rear electronics pod (Craig 11:56 PM PT; were S 10.61–12.23 … HD 14.03–16.30 kg before the pod) (were 10.72–12.26 … 14.14–16.33 kg before them; `docs/overview/SYSTEMS_SPEC.md` section 12; every size was under the 27.2 kg limit of that time, HD high end 8.73 kg under it, and is under the 40.82 kg cap now (margins in `docs/sim/SIM_MASS.md`); the 15 kg cap that HD would have exceeded was dropped); all of those count toward the limit |
| Lower body | 22 DoF = 12 legs (6 × 2) + 10 toes (5 × 2) | Leg IDs 1–12. 5 toes per foot (big toe + 4), one pivot each, tendon drive from shin-mounted servos |
| Hands | 30 DoF = 2 × (4 fingers × 3 + thumb × 3) | Fingers MCP/PIP/DIP, thumb CMC/MCP/IP. One actuator per joint. Servos in a torso pack, tendons in Bowden sheaths |
| Arms | 14 DoF = 2 × (3 shoulder + 1 elbow + 1 forearm roll + 2 wrist) | Locked 2026-12-09. Shoulders Dynamixel (pitch and roll MX-64AT, yaw XM430-W350-T, 12 V, two arm branches; Craig-decided 2026-12-09), elbow STS3215, forearm roll and wrist STS3032 |
| Frame DoF | **66** (67 with V1.1 head yaw) = 12 legs + 10 toes + 30 fingers + 14 arms | Was 12 counted. Arithmetic, servo, wiring and power budget in `docs/overview/SCALE.md` |
| Joints | Tiered: Dynamixel on hip roll, hip yaw and shoulders; CubeMars AK45-10 knees and hip pitch on CAN; Feetech serial bus elsewhere | Feetech STS buses (two branches, 1 Mbps, register 0x2A writes; one is wired in the V0.8 firmware): toes/hands/wrists/head STS3032, elbows STS3215, ankles STS3250 (12 V). Dynamixel MX-64AT (shoulder pitch/roll), XM540-W270-T (hip roll) and XM430-W350-T (hip/shoulder yaw) on a third data line, wired as a star with one spur per limb (the hip pitch is the CubeMars AK45-10 on CAN, IDs 3 and 9: Jade's delegated pick, Craig delegated 2026-12-11 9:59 PM PT, DECISIONS 9:59 PM PT pick A; Craig-decided; IDs and pins in `docs/electrical/pinout.md`; MX(2.0) firmware, Craig-approved). Knee: straighter stance (29.95°) plus passive spring assist, passed stall and continuous duty in the Phase 3 / 5 sim with the previous MX-64AT knee (`docs/sim/SIM_RESULTS.md`); the XM540 knee is not re-simulated **Current knee (Craig, 2026-12-09 11:37 PM PT): CubeMars AK45-10 V3.0 on both knees, CAN IDs 4 and 10, 6S, soft flexion limit 135° (kept by Craig 2026-12-10); the XH540-W150-T is an option row only** (`docs/mechanical/AK45_KNEE_BLOCK.md`, `docs/overview/SYSTEMS_SPEC.md` section 16). |
| Skin clearance | Fillets, enclosed pivots, radiused edges | Prevents tear / friction lock on bare frame |
| Power | 5 V logic (3.3 V from the DevKit regulator) / two regulated servo rails, 12 V and 6 V (Craig-decided), from one **6S** pack (18.0–25.2 V; 4S retired with the AK45-10 knee switch, Craig 2026-12-09 11:37 PM PT; `docs/electrical/POWER_6S.md`): a 6S1P pack of 6 × Molicel P50B (5 Ah, 108 Wh) at S, HD-S and M, the Nexus 6S2P P50B (10 Ah, 216 Wh, 120 A) at HD-M, L and HD, in the rear electronics pod; Enepaq TinyBMS s516 150 A BMS (contactor mode, passive balancing; Craig, 11:11 PM PT); 12 V rail set to 11.5 V. Reserve bank: one 10S string of Maxwell BCAP0350 (35 F, 27 V; `docs/electrical/RESERVE_BANK_ELECTRONICS.md`) | 12 V class: Dynamixel (10 servos: 4 MX-64AT, 2 XM540-W270-T, 4 XM430-W350-T) and STS3250 ankles on converter branches; the AK45-10 actuators (two knees, and since 2026-12-11 9:59 PM PT two hip pitch) run straight from the pack on their own fused feeds (knees 15 A; the two hip feeds are for the fabricator, DECISIONS 9:59 PM PT pick A); 125 A MEGA main fuse (main feed 1/0 AWG, Craig 2026-12-10 1:09 AM PT). 6 V: STS3032 and STS3215 elbows. Each rail is split into independent converter branches (none paralleled), each fused, all cut by the hardware E-stop, common ground; the SBC has its own 12.0 V branch. Wire and fuse sizing in `docs/electrical/POWER_6S.md` and `docs/electrical/ELECTRONICS.md` |
| Brain | ESP32-S3, 100 Hz loop; Jetson-class SBC for inference (not in the motion loop) | Enable pin defaults OFF; `docs/overview/SYSTEMS_SPEC.md` section 6 |

Stand firmware solves sagittal IK, then adds pitch trim on ankle/hip and roll trim on ankle/hip roll (right side sign-flipped).

Articulated toes and fingers are required for full extremity motion and natural skinning. All joints must clear full range bare (no skin) without binding.

**Bare-frame clearance (locked):** every joint reaches its full range on the bare frame with zero skin: no binding, no segment clash, no tendon or wire pinch, and at least 0.5 mm between adjacent parts through the sweep. Details in `docs/overview/SCALE.md`.

## Bench bar (V0.8+)

1. Enable pin stays LOW until IMU init succeeds.
2. IMU fail leaves the rail off and prints `[ERROR]`.
3. Packet is TX-only. No current/temp/ack yet. That is intentional.
4. Nothing is a walking robot until a measurement card is filled.
5. Toe and finger joints must demonstrate full range of motion on the bare frame with no collisions.

## Size variants

One scale parameter drives the leg segment in `cad/unit1_master.scad`; servo pockets step only between real servo classes. Full table, skin weight classes, torso volume and block width: `docs/overview/SCALE.md` (Size variants). Sim results per size: `docs/sim/SIM_RESULTS.md` section 7.

| Variant | Scale | Height | Skin-on mass (est.) | Skin class | Stance knee flexion | Knee, one leg, stall margin (high mass) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| S | 1.00 | 449 mm | 7.25–8.60 kg | Standard | 29.95° | 2.92× |
| M | 1.15 | 516 mm | 7.97–9.48 kg | Standard | 24.0° | 2.85× |
| L | 1.30 | 584 mm | 8.81–10.51 kg | Standard | 19.0° | 2.86× |
| HD (Heavy-Duty) | 1.30, walls × 1.5 | 584 mm | 9.84–11.75 kg | Heavy | 17.0° | 2.85× |

**This table is historical (the MX-64AT knee, four sizes); it is kept for the record.** The current design has six sizes (S, HD-S, M, HD-M, L, HD), the AK45-10 knees on 6S and the 135° knee soft limit. Current masses (sim total, `docs/sim/SIM_MASS.md`, with the lengthened forearms of Craig 2:53 AM PT 2026-12-10 and the 2.5:1 ankle pitch stage of Craig 6:31 AM PT, +0.374 kg, drawn beside the ankle per his 7:53 AM PT call D9, a further +0.059 to +0.082 kg; and the AK45-10 hip pitch over the MX-64AT, +0.254 kg, ESTIMATE, OPEN_FLAGS E114): S 12.50–14.49, HD-S 13.94–16.09, M 13.56–15.72, HD-M 15.58–17.96, L 15.01–17.37, HD 16.23–18.73 kg (estimates; before the hip pitch S 12.23–14.23, HD 15.98–18.47 kg); before the hip pitch, with the items not yet in the budget (`docs/parts/MASS_GAPS.md`) the high ends are S 15.67, HD-S 16.61, M 16.81, HD-M 18.50, L 17.94, HD 19.29 kg, all under the 27.2 kg cap. Current figures per size: `docs/overview/SPEC_SHEET.md`. Weak spots: `docs/overview/POLISH_NOTES.md`.


## Check it locally

```
pip install pytest numpy
pytest test -q                      # same tests CI runs
python sim/run_sim.py               # regenerate docs/sim/SIM_RESULTS.md
python sim/variants.py --write      # regenerate the variant block in docs/overview/SCALE.md
python3 bom/build_bom.py            # regenerate docs/parts/BOM.md and docs/parts/BOM.csv
openscad --hardwarnings -D 'variant="M"' -o femur_M.stl cad/unit1_master.scad
```

**Roadmap Step 2 visuals (Dec 18):** walking GIF / MP4 of the opt-in compliant-skin preset `h6_s3_kv16_hy11` on RETUNE_V4, the six-foot L slot-map diagram and the 107.64 kg mass breakdown chart (all ESTIMATES): `docs/sim/ROADMAP_STEP2_VISUALS.md` and `sim/mujoco/roadmap_step2_visuals.py`.

**Roadmap Step 3 parametric full-size model (Dec 18):** continuously scaled full-size MuJoCo model anchored on FS-M (FS-S 1524, FS-M 1676, FS-L 1830 mm), Standard and Heavy Duty tiers, male and female skeletal frames, and the male / female S / M / L side-by-side visual (all ESTIMATES): `docs/sim/ROADMAP_STEP3_PARAMETRIC_FULLSIZE.md` and `sim/mujoco/fullsize_parametric.py`.

**Roadmap Step 4 kung fu re-score (Dec 18):** 11 kung fu forms re-scored at the 20/20 bar under compliant skin, self-collision and 11 deg outward shoulder roll, on the six-foot L reference and the 12 standard / HD FS-S / FS-M / FS-L male and female variants (all ESTIMATES): `docs/sim/ROADMAP_STEP4_KUNGFU_RESCORE.md` and `sim/mujoco/roadmap_step4_kf_rescore.py`.

**Roadmap Step 5 Milestone 1 kung fu controller (Dec 18):** rebuilt whole-body kung fu controller for horse stance, inward / low / rising block, crane stance and straight punch, with the female start-pose shoulder roll at 15 deg for arm-leg clearance, scored on the six-foot L reference and the 12 standard / HD FS-S / FS-M / FS-L male and female variants (all ESTIMATES): `docs/sim/ROADMAP_STEP5_M1_KUNGFU_CONTROLLER.md` and `sim/mujoco/roadmap_step5_kf_controller.py`.

**Roadmap Step 5 Milestone 2 kung fu controller (Dec 19):** locks crane stance at 20/20 on all 13 targets, raises straight punch to 20/20 on 8 of 13 targets (15/20 on FS-M female; 0 falls and 0 arm-leg contacts everywhere), and stabilizes punch combo with in-QP shoulder-yaw regularization and decoupled arm weights (1,820 runs, all ESTIMATES): `docs/sim/ROADMAP_STEP5_M2_KUNGFU_CONTROLLER.md` and `sim/mujoco/roadmap_step5_kf_controller.py`.

**Roadmap Step 5 finished, 107.64 kg retune (Dec 21):** Step 5 Milestone 3 kicks (`docs/sim/ROADMAP_STEP5_M3_KUNGFU_KICKS.md`, controller copy `sim/mujoco/step5_10764_retune/roadmap_step5_kf_controller_m3k.py`) and the Step 5 retune on the 13 uniformly mass-scaled 107.64 kg kick models are in `sim/mujoco/step5_10764_retune/` (index `sim/mujoco/step5_10764_retune/README_STEP5_10764_RETUNE.md`). Final controller `sim/mujoco/step5_10764_retune/checkpoints/v8_spin_linuxcanon_260_LOCK_ALL13.py`: all 6 moves (straight punch, punch combo, jump kick, roundhouse, low sweep, spinning heel kick) at 260/260 upright and 260/260 strict, 1,560/1,560 total, Linux-canonical simulation ESTIMATES, practice perturbations only. The protected originals `sim/mujoco/roadmap_step5_kf_controller.py` and `sim/mujoco/kungfu_zerofall.py` are unchanged.

**Roadmap Step 6, 107.64 kg knee walking Milestone 3 (Dec 21):** the original Step 6 closed-loop knee walking retune (`docs/sim/ROADMAP_STEP6_KNEE_WALK.md`, controller copy `sim/mujoco/step6_10764_retune/roadmap_step6_knee_walk.py`) and its Milestone 3 retune on the 13 uniformly mass-scaled 107.64 kg walking models are in `sim/mujoco/step6_10764_retune/` (index `sim/mujoco/step6_10764_retune/README_STEP6_10764_RETUNE.md`, write-up `docs/sim/ROADMAP_STEP6_10764_M3_KNEE_WALK.md`). Final config `sim/mujoco/step6_10764_retune/configs/cfg_m3_final.json`: 19-run flat battery 19/19 upright and 19/19 strict, 13-target matrix 39/39 upright and 39/39 strict, 58/58 total with 0 errors, Linux-canonical simulation ESTIMATES, practice sets only.

