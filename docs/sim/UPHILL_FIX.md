# UPHILL_FIX.md — the slope-aware step plan for the 1° uphill (fix 1), practice floors only

*Jade, Dec 11 2026, about 6:40 PM PT (JAD-99). Brief: Craig's go (5:03 PM PT), his approval of the diagnosis picks (5:50 PM PT: sequence 1 slope-aware step plan first, 2 the ankle stop stays ±25°, 3 change the walking posture, 4 fix 2 = the parallel-ankle tuning after fix 1, then fix 3 = the paper check on moving the motors) **Branch uphill-diagnosis-2026-12-11 (deleted 2026-12-11; content on main).** Diagnosis: retired/docs/sim/UPHILL_DIAGNOSIS.md. Code: sim/mujoco/uphill.py (the plan), sim/mujoco/uphill_run.py (the runner), test/sim/test_uphill.py. Results: sim/mujoco/results/uphill_fix.json. **Every number is a MuJoCo sim ESTIMATE, not a measurement.** No approved spec changed. Fix 2 (RSU tuning) is not done here; it is folded into the separate RSU tuning job.*

## 1. Result

- **Uphill 1° now passes on most sizes, on floors the tuning never saw.** Strict passes, serial ankle (the pass-8 model of record), N = 12 per size:

| Size | Tuning floors before | Tuning floors after | Check floors before | Check floors after | Level 19 before | Level 19 after |
|---|---|---|---|---|---|---|
| S | 5 | 11 | 1 | 11 | 19 | 19 |
| HD-S | 0 | 10 | 0 | 10 | 17 | 17 |
| M | 0 | 12 | 0 | 12 | 19 | 19 |
| HD-M | 0 | 12 | 0 | 11 | 19 | 19 |
| L | 0 | 0 | 0 | 0 | 17 | 17 |
| HD | 0 | 9 | 0 | 10 | 19 | 19 |
| **Total** | **5 / 72** | **54 / 72** | **1 / 72** | **54 / 72** | **110 / 114** | **110 / 114** |

- **The level floor does not regress.** The 19 ROBUST + TUNE level runs give 110 of 114 before and 110 of 114 after, and every one of the 114 runs has the same pass / fail as before. The option never engaged: the level-floor slope estimate is 0.03–0.58° and the plan switches on at 0.8°. This holds by construction, because the slope estimate is taken on a clone of the robot (section 3).
- **L still fails (0 of 12 on both sets).**
- **HD-M is knife-edge.** The shared setting (CoM lean 0.5) gives 1 of 12 at HD-M, and 12 of 12 at lean 0.75. The earlier 50 of 72 in the diagnosis came from a 0.3 s extra pre-walk stand that the estimate took (section 5); without it HD-M falls 11 of 12. Treat the result as fragile at HD-M, S and HD-S.

## 2. Data hygiene

- Practice floors only: PRACTICE_UP1 (12 tuning runs) and PRACTICE_UP1_CHECK (12 check runs), walk seeds 700–799, generator seed 20261219, sha256 b7a5b09f…. These seeds are disjoint from every frozen set (0–10, 100–199, 200–299, 300–399) and from the envelope study's 500–599; test/sim/test_uphill.py checks that.
- The level regression used ROBUST + TUNE of eval_sets8, the pass-8 tuning sets.
- **No held-out run at all:** HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10 and the stair held-out set were not run. The runner can select only tune, check, flat (ROBUST + TUNE), ft075, ft15 and fd075 (FLOOR_TUNE levels × ROBUST, practice); the last three were not run in this pass. All smoke tests used practice seeds (700–799 and ROBUST / TUNE).
- **Selection:** the per-size lean was chosen on the tuning floors only. The check floors were then run once for the final choice (and for the shared choice before it). The ablation numbers in section 4 are tuning-floor numbers.

## 3. The plan (sim/mujoco/uphill.py)

**Import path for the RSU tuning job:** `from uphill import slope_aware_plan, UP_PICK, UP_PICK_BY_SIZE` with `sim/mujoco` on the path. Call it after `Walker(...).settle()` and before the walk:

```
q_hold = r.q_stand + r.toe_compensation(r.q_stand)
p2, g2, est = uphill.slope_aware_plan(r, q_hold, entry['p'], entry['g'], seed=walk_seed)   # opts=None -> UP_PICK_BY_SIZE
walker.P = dict(dcm_walk.DEFAULT, **p2)            # steps from feas8.plan(..., g2, ...)
```

**What it does.** The slope estimate pitch_hat drives three things, all opt-in, off on a level floor and on any downhill estimate:
1. **Trunk lean:** the trunk pitches forward by 2.0 × pitch_hat (the walker's `trunk_pitch`).
2. **CoM (hip) shift:** the commanded CoM moves uphill by up_lean × z_c × tan(pitch_hat), ramped in over 0.4 s from the start of the pre-walk stand and held through the stop (the walker's `com_off`). up_lean is 0.5 at HD-S, M, L and HD and 0.75 at S and HD-M.
3. **Step shortening:** the planned stride is multiplied by max(0.6, 1 − 0.2 × pitch_hat in degrees). At a 2.5° estimate that is 0.6, the floor of the rule.
- **Gate:** the plan is applied only when pitch_hat ≥ 0.8° (up_dead_deg). The estimate reads a 1.0° floor as 2.0–3.2°, because the heel pads compress and the body leans back more than the floor does, so the gains act on that over-reading.
- **The estimate.** The robot holds its stand pose for 0.3 s; the slope is the average (second half) of the encoder flat-foot pelvis attitude minus the gravity-referenced IMU attitude. It is taken on a clone of the robot (same model, perturbation, floor and settle), so the walk robot itself is untouched. The controller never reads the true slope.
- **IMU calibration assumption (Jade's call for Craig's review).** sensors.py gives the IMU a static bias of 1.5° per axis, larger than the slope. The estimate assumes that bias is calibrated out on a level floor at bring-up, leaving ±0.25° per axis (an ESTIMATE). Without that calibration the estimate is unusable, so the bring-up calibration is a bench item for the fabricator.
- **Timing limit.** The 0.3 s estimate window fits inside the walk's pre-walk stand (tstart 0.4–0.6 s), but the sim applies the plan from t = 0, not from the end of the window.

## 4. Evidence behind the setting (tuning floors, serial ankle, sim ESTIMATES)

- **Parts of the plan.** On the earlier runs (section 5, v1), lean alone gave 0–5 of 12 per size, steps alone 0–6, and only the combination with trunk lean worked: lean 0.5 + steps 0.2 gave 0–6 of 12, and adding trunk 2.0 raised it to 50 of 72.
- **Lean sweep, clone estimate:**
  - HD-M, lean 0.25 / 0.5 / 0.75: 0 / 1 / 12 of 12.
  - HD-M, trunk 1.5 and 2.5: 1 of 12 each.
  - HD-M, steps 0.1 and 0.3: 10 and 1 of 12.
  - Shared lean 0.75 over all sizes: S 11, HD-S 2, M 11, HD-M 12, L 0, HD 7 = 43. Lean 1.0 is worse (S 5, HD-S 0, M 1, HD 1).
  - The per-size lean (the table of section 1) takes the best of 0.5 and 0.75 per size, so it is a selection on 12 runs per size. The check floors confirm it (54 of 72), but a retune on the RSU model will change it.

## 5. Sensitivity: the result depends on the start state (this matters)

All rows use the shared pick (lean 0.5), N = 12 per size:

| How the estimate is taken | Tuning /72 | Check /72 | Level /114 |
|---|---|---|---|
| **v3: on a clone of the robot (final)** | 40 | 43 | **110** |
| v2: hold on the walk robot, then restore the physics | 39 | 42 | 108 |
| v1: hold on the walk robot, 0.3 s extra stand before the walk | 50 | 46 | 98 |

- **HD-M** is 12 of 12 in v1 and 1 of 12 in v2 and v3. The same plan, started from a state 0.3 s older, flips HD-M from falling backward to passing.
- **Level floor:** v1 loses 12 level passes (110 → 98) with the option off. That regression came from the extra stand, not from the plan, and it is why the clone estimate is used.
- **What it means:** the pass-8 walks sit on a knife edge, and a fix that moves the CoM by a few millimetres can flip HD-M. The 54 of 72 is the per-size lean on the clone estimate; the RSU model will change it again.

## 6. What still fails and why

- **L, 0 of 24 (both sets).** The practice floors show L falling backward after 4–6 landings with the plan on, as it does without it. This matches L's level weakness (FLOOR_EVAL A 11 of 81; docs/sim/L_STANDING_ANALYSIS.md): the plan cannot show until the L fix is in.
- **S, HD-S, HD:** 1–3 of 12 runs still fall on each set. The cause was not diagnosed further here; the RSU retune comes next.
- **Downhill and tilt:** the plan is off by design for a downhill estimate (a negative pitch would lengthen the steps). Downhill, 0.75° uphill and 1.5° uphill practice runs were **not run** in this pass; only the unit test covers the downhill case.
- **Parallel (RSU) ankle:** not done here. On that model the shank mass, the ±25° stop and the retuned reference are the next job (diagnosis section 4); the plan code is importable for it.
- **Not modelled:** toe stubs on a real ramp (the sim rotates gravity, the floor stays flat).

## 7. Jade's calls for Craig's review

- The slope estimate is taken on a clone of the robot, not on the walk robot, so the level-floor walks stay identical (section 5).
- The plan applies uphill only. A downhill estimate leaves the controller as in pass 8.
- Per-size lean (0.75 at S and HD-M, 0.5 elsewhere) on N = 12 per size, with one check run on never-searched floors.
- The IMU calibration assumption (section 3).
- The runner is committed (sim/mujoco/uphill_run.py) but still needs Jade's pass-8 runner files, which are not in the repo (E96).

## 8. Picks for Craig — decided

Craig picked all three recommendations at 6:42 PM PT Dec 11 (recorded in docs/DECISIONS.md):
1. **Per-size lean for now:** `UP_PICK_BY_SIZE` is the gain set used when the slope plan is enabled (lean 0.75 at S and HD-M, 0.5 elsewhere). Revisit after the parallel-ankle re-tune.
2. **The slope plan stays opt-in and off by default** until the parallel-ankle re-tune and an L fix are in. The controller defaults are unchanged (`UP_DEFAULT` is all zeros, and the runner applies the plan only when a config passes `opts`).
3. **Startup level-floor IMU calibration is a hard requirement** (spec / bring-up requirement, residual +-0.25 deg, estimate): docs/BENCH_PROCEDURES.md section 4, OPEN_FLAGS E108. The physical calibration procedure and the bench ramp test stay under "For the fabricator".
