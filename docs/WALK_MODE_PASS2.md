# WALK_MODE_PASS2.md — Walk mode on the adopted ankle: per-size speed, robustness and turn (pass 2)

*Jade, Dec 10 2026. Results `sim/mujoco/walk_mode_pass2_results.json`. Every number is a MuJoCo sim ESTIMATE; nothing here is measured on hardware. Times are PT.*

**What changed since `docs/WALK_MODE_FOOT_SKIN.md`.**
- The models are rebuilt from main after the ankle job finished (f3b18b9): the 2.5:1 stage on the ankle pitch servo is in the sim total at every size (+374 g), the hard stop is 30° and the firmware soft limit 28° (`firmware/include/joint_limits.h`, read into the model and applied by the controller). `sim/mujoco/build_model.py --ankle pitch_geared` (now the default) models the stage on pitch only; the sim-side stand-in of pass 1 is retired. The stage is a keep-out in CAD (Craig's D9 still open), so it is simulated at its modelled mass and ratio.
- **D9 redraw (ankle job 5e97a81, Craig 7:53 AM PT).** The stage is drawn beside the ankle on the lateral side: the mass model now splits it (output gear and shaft, 89–92 g, on the shank; plates, pinion, bearings and adapter, 111 g, on the pitch-to-roll body; plus fork and cradle growth), read from `sim/sim_mass.py` `ankle_items`. The pitch servo P sits 7.78 mm further forward (660a087). The ankle sleeve is slack / pleated with no tight-tube stiffness. Joint axes, ranges and stops are unchanged.
- The big toe is on the inside of each foot (`sim/mujoco/build_model.py` sign fix, `test/test_toe_side.py`).
- STS3250 elbows: the actuator is in the model; the +39 g gap line is added at the elbows by `sim/mujoco/walk_mode_model.py` until `sim/sim_mass.py` carries it.
- Craig's 7:21 AM PT picks are the walk-mode defaults: 1× foot skin, ball pad + oblique toe hinge, current skin, pleated sleeves at hips and knees (10 % of the tight-tube stiffness, ESTIMATE) and a slack ankle sleeve (0 %).
- **Robust search.** Pass 1 tuned every walk on one sensor-noise seed. Rerun under perturbations, those bests fell often (`previous_bests_robustness` in the results JSON), so pass 2 scores every candidate on three noise seeds and keeps it only if all three hold; its speed is the slowest of the three. Each best is then rerun under 8 perturbations: noise seeds 1-4, knee spring ×0.99 and ×1.01, floor friction ×0.7, and +3 % body mass at the pelvis. Seeds 1 and 2 overlap the search seeds; seeds 3 and 4 are new.

## 1. Per-size results, planned step length per size (search speed vs the Basic slow-walk bar)

| Size | Case | Search m/s (3-seed min) | Bar m/s | % of bar | Eval steady m/s | Robust (of 8) | Committed turn settings, eval (yaw °) | Push fwd / back m/s | Peak dorsiflexion ° | Ankle / knee / hip roll peak/stall | Mass in sim kg | Margin to 27.2 kg |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S | def | 0.276 | 0.483 | 57 | 0.302 | 6/8 (seeds 4/4) | falls (95) | 0.13 / 0.08 | 27.2 | 1.25 / 1.32 / 1.17 | 13.30 | 12.90 |
| S | flatsq | 0.302 | 0.483 | 63 | 0.321 | 5/8 (seeds 4/4) | falls (93) | 0.13 / 0.09 | 27.4 | 1.27 / 1.50 / 1.25 | 13.30 | 12.90 |
| S | full | 0.283 | 0.483 | 59 | 0.326 | 5/8 (seeds 3/4) | falls (106) | 0.13 / 0.10 | 28.7 | 1.24 / 1.49 / 1.42 | 15.52 | 10.68 |
| S | bare | 0.279 | 0.483 | 58 | 0.310 | 6/8 (seeds 4/4) | falls (90) | 0.12 / 0.08 | 27.5 | 1.25 / 1.37 / 1.09 | 12.86 | 13.34 |
| S | def_stock | 0.264 | 0.483 | 55 | 0.313 | 5/8 (seeds 4/4) | holds (93) | 0.13 / 0.08 | 27.5 | 1.59 / 1.36 / 1.39 | 13.30 | 12.90 |
| HD-S | def | 0.290 | 0.501 | 58 | 0.357 | 8/8 (seeds 4/4) | falls (90) | 0.15 / 0.08 | 29.3 | 1.19 / 1.30 / 1.30 | 14.84 | 11.29 |
| HD-S | flatsq | 0.299 | 0.501 | 60 | 0.346 | 5/8 (seeds 3/4) | falls (91) | 0.15 / 0.08 | 29.3 | 1.20 / 1.29 / 1.17 | 14.84 | 11.29 |
| HD-S | full | 0.281 | 0.501 | 56 | 0.340 | 6/8 (seeds 4/4) | holds (75) | 0.15 / 0.08 | 28.8 | 1.19 / 1.46 / 1.19 | 17.57 | 8.55 |
| HD-S | bare | 0.289 | 0.501 | 58 | 0.354 | 7/8 (seeds 3/4) | falls (88) | 0.14 / 0.07 | 29.0 | 1.17 / 1.41 / 1.12 | 14.09 | 12.04 |
| HD-S | def_stock | 0.273 | 0.501 | 54 | 0.322 | 3/8 (seeds 2/4) | falls (109) | 0.14 / 0.08 | 27.1 | 1.41 / 1.50 / 1.19 | 14.84 | 11.29 |
| M | def | 0.277 | 0.517 | 54 | 0.318 | 6/8 (seeds 4/4) | falls (94) | 0.15 / 0.08 | 30.7 | 1.05 / 1.61 / 1.26 | 14.48 | 11.64 |
| M | flatsq | 0.288 | 0.517 | 56 | 0.310 | 7/8 (seeds 4/4) | falls (92) | 0.15 / 0.09 | 30.7 | 1.02 / 1.38 / 1.29 | 14.47 | 11.64 |
| M | full | 0.283 | 0.517 | 55 | 0.292 | 7/8 (seeds 4/4) | holds (81) | 0.16 / 0.09 | 30.7 | 1.06 / 1.52 / 1.13 | 17.64 | 8.48 |
| M | bare | 0.279 | 0.517 | 54 | 0.284 | 6/8 (seeds 4/4) | falls (86) | 0.15 / 0.08 | 30.7 | 1.05 / 1.59 / 1.17 | 13.89 | 12.22 |
| M | def_stock | 0.239 | 0.517 | 46 | 0.238 | 4/8 (seeds 2/4) | falls (91) | 0.14 / 0.09 | 30.8 | 1.40 / 1.63 / 1.51 | 14.48 | 11.64 |
| HD-M | def | 0.297 | 0.534 | 56 | 0.349 | 6/8 (seeds 3/4) | falls (102) | 0.15 / 0.12 | 29.8 | 1.18 / 1.34 / 1.36 | 16.61 | 9.40 |
| HD-M | flatsq | 0.302 | 0.534 | 57 | 0.353 | 7/8 (seeds 4/4) | falls (101) | 0.15 / 0.12 | 29.9 | 1.23 / 1.25 / 1.20 | 16.61 | 9.40 |
| HD-M | full | 0.246 | 0.534 | 46 | 0.305 | 5/8 (seeds 3/4) | falls (85) | 0.17 / 0.10 | 29.8 | 1.18 / 1.63 / 1.31 | 20.45 | 5.56 |
| HD-M | bare | 0.321 | 0.534 | 60 | 0.401 | 7/8 (seeds 4/4) | falls (104) | 0.15 / 0.12 | 29.6 | 1.21 / 1.39 / 1.26 | 15.64 | 10.37 |
| HD-M | def_stock | 0.286 | 0.534 | 54 | 0.339 | 6/8 (seeds 3/4) | falls (103) | 0.15 / 0.12 | 30.2 | 1.37 / 1.33 / 1.29 | 16.61 | 9.40 |
| L | def | 0.311 | 0.55 | 57 | 0.369 | 8/8 (seeds 4/4) | falls (106) | 0.15 / 0.09 | 29.8 | 0.95 / 1.23 / 1.19 | 16.05 | 9.97 |
| L | flatsq | 0.311 | 0.55 | 57 | 0.336 | 8/8 (seeds 4/4) | falls (127) | 0.16 / 0.09 | 29.8 | 0.95 / 1.11 / 1.19 | 16.04 | 9.97 |
| L | full | 0.249 | 0.55 | 45 | 0.288 | 7/8 (seeds 4/4) | falls (112) | 0.17 / 0.09 | 29.9 | 0.95 / 1.49 / 1.29 | 20.43 | 5.59 |
| L | bare | 0.316 | 0.55 | 57 | 0.339 | 8/8 (seeds 4/4) | falls (134) | 0.15 / 0.09 | 29.9 | 0.90 / 1.15 / 1.19 | 15.30 | 10.72 |
| L | def_stock | 0.300 | 0.55 | 55 | 0.354 | 7/8 (seeds 3/4) | falls (119) | 0.15 / 0.11 | 28.8 | 1.35 / 1.27 / 1.24 | 16.05 | 9.97 |
| HD | def | 0.287 | 0.55 | 52 | 0.342 | 6/8 (seeds 4/4) | falls (55) | 0.14 / 0.11 | 25.3 | 1.23 / 1.54 / 1.15 | 17.34 | 8.62 |
| HD | flatsq | 0.284 | 0.55 | 52 | 0.332 | 8/8 (seeds 4/4) | falls (36) | 0.14 / 0.12 | 24.8 | 1.22 / 1.30 / 1.11 | 17.34 | 8.62 |
| HD | full | 0.218 | 0.55 | 40 | 0.258 | 8/8 (seeds 4/4) | falls (87) | 0.15 / 0.11 | 28.5 | 1.21 / 1.36 / 1.22 | 21.84 | 4.11 |
| HD | bare | 0.286 | 0.55 | 52 | 0.345 | 8/8 (seeds 4/4) | falls (67) | 0.14 / 0.11 | 25.5 | 1.21 / 1.13 / 1.15 | 16.24 | 9.71 |
| HD | def_stock | 0.279 | 0.55 | 51 | 0.322 | 7/8 (seeds 3/4) | holds (73) | 0.14 / 0.11 | 27.0 | 1.41 / 1.26 / 1.13 | 17.34 | 8.62 |

Case keys: def = the walk-mode default (current skin, 1× foot skin, ball pad + oblique hinge, 2.5:1 pitch stage); flatsq = flat forefoot and square hinge; full = full silicone body with pleated sleeves; bare = no skin; def_stock = the default foot and skin on the stock STS3250 pitch actuator (no stage, same 30° stop and mass; comparison only). Peak/stall: the eval's own figure against the actuator in that model (11.65 N·m with the stage, 4.90 N·m stock), servo output including the damping term. Mass margin: the high end of `final()` (with the stage) plus the case's added mass.

**Reading the comparisons (search speeds, 3-seed minimum).** None of the walks reaches the Basic slow-walk bar: the default foot is at 52–57 % of it (0.276–0.311 m/s). Flat forefoot and square hinge is as fast or slightly faster from S to L (0 to +0.026 m/s, within search noise except at S) and 0.003 m/s slower at HD and is no more robust, so it does not argue against Craig's ball/oblique pick; the ball/oblique foot's gain was in contact quality (pass 1), not speed. Bare against current skin: within ±0.025 m/s. The full silicone body costs 17–24 % of speed at HD-M, L and HD (+3.8 to +4.5 kg) and little at S to M. The stock pitch actuator (no stage) is slower at every size and the least robust (HD-S 3/8, M 4/8), which supports the 2.5:1 stage.

## 2. Robustness of each best (8 perturbed reruns)

| Size | Case | Held | Seeds held (of 4) | Failing perturbations |
|---|---|---|---|---|
| S | def | 6/8 | 4 | friction_x0.7, mass_+3pct |
| S | flatsq | 5/8 | 4 | knee_x1.01, friction_x0.7, mass_+3pct |
| S | full | 5/8 | 3 | seed3, friction_x0.7, mass_+3pct |
| S | bare | 6/8 | 4 | knee_x0.99, mass_+3pct |
| S | def_stock | 5/8 | 4 | knee_x1.01, friction_x0.7, mass_+3pct |
| HD-S | def | 8/8 | 4 | none |
| HD-S | flatsq | 5/8 | 3 | seed4, knee_x0.99, knee_x1.01 |
| HD-S | full | 6/8 | 4 | knee_x0.99, knee_x1.01 |
| HD-S | bare | 7/8 | 3 | seed4 |
| HD-S | def_stock | 3/8 | 2 | seed3, seed4, knee_x0.99, knee_x1.01, mass_+3pct |
| M | def | 6/8 | 4 | friction_x0.7, mass_+3pct |
| M | flatsq | 7/8 | 4 | mass_+3pct |
| M | full | 7/8 | 4 | mass_+3pct |
| M | bare | 6/8 | 4 | friction_x0.7, mass_+3pct |
| M | def_stock | 4/8 | 2 | seed3, seed4, knee_x1.01, mass_+3pct |
| HD-M | def | 6/8 | 3 | seed4, mass_+3pct |
| HD-M | flatsq | 7/8 | 4 | mass_+3pct |
| HD-M | full | 5/8 | 3 | seed4, knee_x1.01, mass_+3pct |
| HD-M | bare | 7/8 | 4 | mass_+3pct |
| HD-M | def_stock | 6/8 | 3 | seed3, mass_+3pct |
| L | def | 8/8 | 4 | none |
| L | flatsq | 8/8 | 4 | none |
| L | full | 7/8 | 4 | mass_+3pct |
| L | bare | 8/8 | 4 | none |
| L | def_stock | 7/8 | 3 | seed3 |
| HD | def | 6/8 | 4 | knee_x1.01, friction_x0.7 |
| HD | flatsq | 8/8 | 4 | none |
| HD | full | 8/8 | 4 | none |
| HD | bare | 8/8 | 4 | none |
| HD | def_stock | 7/8 | 3 | seed4 |

A walk counts as robust here only at 8/8. Anything less is fragile: it holds on the search seeds but falls under a small change (a new sensor-noise seed, ±1 % knee spring, 30 % less floor friction or +3 % mass).

## 3. Basic 90° turn (turn search on the default models, 3 noise seeds)

| Size | Steps | t_ss / t_ds s | Seeds held | Yaw ° per seed | Time s | Bar s | Passes | Stage clearance in the turn mm |
|---|---|---|---|---|---|---|---|---|
| S | 2 | 0.264 / 0.094 | 3/3 | 93.0, 93.1, 92.3 | 0.716 | 0.777 | yes | 39.6, 39.8, 40.1 |
| HD-S | 2 | 0.225 / 0.030 | 3/3 | 89.3, 88.5, 89.3 | 0.510 | 0.806 | yes | 49.0, 48.9, 48.9 |
| M | 2 | 0.345 / 0.056 | 3/3 | 90.5, 90.6, 90.3 | 0.802 | 0.833 | yes | 45.1, 45.3, 45.1 |
| HD-M | 2 | 0.373 / 0.054 | 3/3 | 101.3, 112.5, 103.1 | 0.854 | 0.86 | yes | 51.9, 50.8, 53.1 |
| L | 2 | 0.381 / 0.031 | 3/3 | 128.9, 118.8, 128.2 | 0.824 | 0.886 | yes | 34.7, 40.1, 36.6 |
| HD | 2 | 0.354 / 0.048 | 3/3 | 88.4, 90.7, 89.8 | 0.804 | 0.886 | yes | 38.3, 35.1, 37.6 |

HD-S needed a longer search: the first two (4 and 8 generations) never reached 85° on all seeds (62–80°); the clearance-aware search from those starting points (8 generations, 32 per generation) found 0.510 s, 3/3, 49 mm clearance. A commanded-yaw overshoot gene was tried and not used by the winner (90°).

L uses a second, clearance-aware turn search (score penalised when the stage envelope comes within 20 mm of the other leg; new genes: turn stance width factor and commanded yaw): 0.748 s, 3/3, at least 28.9 mm. The first L turn (0.824 s) came within 8.2–12.0 mm. Widening the turn stance alone (×1.15–1.45 on the first turn) lost the yaw and did not open the gap reliably.

Pass rule: all three seeds hold with at least 85° of yaw (the `sim/mujoco/dcm_basic.py` rule) and the time n × (t_ss + t_ds) is under the size bar. The committed turn settings in `sim/mujoco/dcm_walk_params.json` fall on these models at every size (the eval column in section 1); the searched settings above are not committed to that file yet (they live in the results JSON).

## 4. Clearance with the wider ankle (D9: +36.67 mm, all lateral)

The stage is not a collision body in the sim, so this is a measurement: a massless, non-colliding envelope (the 26 mm output-gear tip radius about the pitch axis across the stage stack, plus a box around the plates, posts and pinion; stations from `bom/ankle_joint.py`) rides on each pitch-to-roll body, and the closest approach to the other leg (sole pads, foot and toe blocks, shank, the other stage) is logged every 4th control tick until the robot falls.

| Size | Lateral reach from the ankle centre mm | Past the foot edge mm | Walk: min to other leg mm | Turn (searched, 3 seeds): min mm | Closest pair | Min to floor mm |
|---|---|---|---|---|---|---|
| S | 65.72 | 28.5 | 97.2 | 39.6, 39.8, 40.1 | L_stage_plates / R_foot_col0 | 19.3 |
| HD-S | 69.39 | 32.17 | 81.4 | 68.9, 68.8, 68.6 | L_stage_plates / R_foot_col0 | 26.2 |
| M | 66.62 | 29.4 | 94.6 | 45.1, 45.3, 45.1 | L_stage_plates / R_foot_col0 | 18.8 |
| HD-M | 70.75 | 33.53 | 61.1 | 51.9, 50.8, 53.1 | L_stage_plates / R_foot_col0 | 34.7 |
| L | 67.52 | 30.3 | 90.0 | 8.2, 9.9, 12.0 | L_stage_plates / R_foot_col0 | 19.4 |
| HD | 71.42 | 34.2 | 76.1 | 38.3, 35.1, 37.6 | L_stage_plates / R_sole_ball | 30.2 |

Reading: the walk keeps 61–97 mm between a stage envelope and the other leg at every size. The turn is the tight case: the swing foot passes the stance ankle's lateral side as it comes round, and at L the first searched turn came within 8–12 mm of the envelope (the right foot block against the left stage plates; with the old direct ankle that gap was about 36.67 mm larger). The clearance-aware L turn (section 3) keeps at least 28.9 mm. The turn column above is the first turn search at each size (HD-S: a falling candidate); the clearance of the final turns is in section 3. The envelope is a box around the plates, so the true gap is somewhat larger, but a crossover-style recovery step or a sloppier turn at L could touch. No crossover step exists in the controller yet; whatever step generator adds one must keep the swing foot a further 28.5–34.2 mm (the stage reach past the foot edge) outboard of the stance ankle below the stage top. The narrow-stance case does not change: the stage is on the lateral side, away from the other foot.

## 5. Masses and CoM used (for comparison with the redraw)

| Size | Walk-mode default model, mid kg | CoM x / z from the sim ankle joint mm (built pose) | Shank / pitch-to-roll / foot+toes kg per leg | Stage on shank g (gear + shaft) | Stage on pitch-to-roll body g | Fork / cradle growth g | mass_com.json high: kg, CoM x / z mm (main) | Same with the P move (not committed) |
|---|---|---|---|---|---|---|---|---|
| S | 13.305 | -7.33 / 219.7 | 0.496 / 0.293 / 0.102 | 89.2 | 111.0 | 10.1 / 6.3 | 14.232, 7.67 / 217.9 | 7.75 / 217.9 |
| HD-S | 14.837 | -7.59 / 232.8 | 0.641 / 0.323 / 0.142 | 90.7 | 111.0 | 16.9 / 7.1 | 15.834, 8.04 / 232.8 | 8.11 / 232.8 |
| M | 14.476 | -7.43 / 251.0 | 0.581 / 0.299 / 0.148 | 89.6 | 111.0 | 12.7 / 4.4 | 15.471, 9.22 / 251.2 | 9.29 / 251.2 |
| HD-M | 16.612 | -6.41 / 261.8 | 0.762 / 0.332 / 0.201 | 91.2 | 111.0 | 20.9 / 3.8 | 17.701, 10.85 / 263.3 | 10.91 / 263.2 |
| L | 16.046 | -6.76 / 284.0 | 0.672 / 0.304 / 0.207 | 90.0 | 111.0 | 15.5 / 2.1 | 17.119, 11.44 / 285.9 | 11.51 / 285.9 |
| HD | 17.337 | -6.18 / 278.0 | 0.828 / 0.336 / 0.235 | 91.5 | 111.0 | 23.1 / 2.5 | 18.475, 11.89 / 280.3 | 11.95 / 280.2 |

The model mass is the mid case of `sim/sim_mass.py` `total_kg()` (drawn stage included) plus the walk-mode foot skin and the 39 g STS3250 elbow gap line; the stage rows are read from `sim_mass.ankle_items` (nothing hardcoded). The pitch servo P sits 7.78 mm further forward (660a087). `sim/mujoco/mass_com.json` was not regenerated after that move: doing so shifts the CoM +0.06–0.08 mm and makes the ankle job's `docs/ANKLE_REDESIGN_STUDY.md` check stale, so it is left for that job (regenerated copy kept, numbers in the last column).

## 6. Picks for Craig (design only; bracketed = what I would do)

1. **Turn clearance at L:** the first L turn passed the stage within 8–12 mm; the clearance-aware turn keeps 29 mm or more. [Keep the stage where it is and require 20 mm of stage clearance in every turn and step search (controller rule, no hardware change)].

## 7. For the fabricator (not Craig)

- Nothing new from the sim. The stage parts and the re-patterned ankle sleeve are already on the ankle job's fabricator list (`docs/ANKLE_JOINT.md` 15.6).

## 8. Earlier runs on the old stage model

Everything run before the ankle job's 66cd323 used the old lumped 187 g stage at the pitch axis (`models7`). Those searches are kept in the results JSON as `old_model_search` and are labelled the old model; none of the tables above use them.
