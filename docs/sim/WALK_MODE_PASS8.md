# WALK_MODE_PASS8.md — Walk pass 8: continuous stabilizer, three stop fixes, flat vs randomized-slope tuning, HD turn

*Jade, Dec 11 2026 (PT). Brief: Craig 1:12 PM PT (HD turn fix, then pass 8 on the tracking gap, no tuning on held-out runs), redefined 1:32 PM PT (pass 8 = one continuous real-time stabilizer), plus the stop fixes (2:06 PM PT) and randomized-slope training (2:07 PM PT). Start: the pass-7 walks of record (`retired/docs/sim/WALK_MODE_PASS7.md`, commit 45e45ca) and the pass-7 HD turn. Setup unchanged: full silicone body, rated-torque servo model, torque-aware layer on. Code: `sim/mujoco/dcm_walk.py` (stabilizer and stop fixes, all opt-in), `sim/mujoco/feas8.py` (planner speed cap), `sim/mujoco/eval_sets8.py` (every tuning and evaluation set, committed before tuning). Results: `sim/mujoco/results/walk_mode_pass8_results.json`. **Every number is a MuJoCo sim ESTIMATE, not a measurement.** No approved spec changed.*

## 1. Summary

- **The pass-3 to pass-7 "passes" used a stand window that was too short.** With a 3 s stand after the last step, the pass-7 walks of record and the pass-7 HD turn collapse backward after stopping. With the stabilizer off, the walks hold S 19/19, HD-S 12/19, M 10/19, HD-M 2/19, L 0/19 and HD 7/19 of the tuning runs (the first five match JAD-90, `/workspace` job of 1:40 PM PT, exactly). The HD turn falls in 23/23 runs. Standing still without walking holds at every size, so the problem is the stop after walking, not standing.
- **The stabilizer (variant A, flat tuning) fixes most of the stand.** On the 19 tuning runs: HD 7 → 19, L 0 → 17, HD-M 2 → 19, HD-S 12 → 17, M 10 → 19, S 19 → 19. On the one-shot held-out sets (HOLD 6 + FRESH 8, never run before the picks were frozen): HD 7/14 → 13/14, L 0/14 → 11/14, HD-M 2/14 → 14/14, S 10/14 → 13/14, HD-S 5/14 → 6/14, M 12/14 → 12/14.
- **The clean floor test improves at every size except L** (FLOOR_EVAL, 9 levels × 9 runs, 3 s stand, stabilizer off → A): HD 22 → 62/81, HD-M 17 → 58, S 38 → 60, HD-S 22 → 34, M 26 → 34, L 1 → 11. Uphill 1° is still the weak level (HD 1/9, HD-M 0/9, L 0/9, M 0/9).
- **The stop fixes add little on top of the stabilizer.** The capture step adds 1 stand run at HD (18 → 19) and none at L or HD-M. The pre-load adds nothing at HD-M, and the CoM drop costs runs at HD. Without the stabilizer, each fix alone helps the stand at HD and HD-M (HD capture step 7 → 13; HD-M capture step 2 → 10; HD-M pre-load 2 → 4 in A, 2 → 13 in B), but the HD capture step and the HD CoM drop alone break level walking (the seed-0 walk falls).
- **Randomized-slope tuning (B, ±2°) did not work and is worse than flat tuning (A).** The B search found almost nothing that holds on ±2° draws (best 2/20 tuning episodes at every size), and the B picks are worse than A on the stand, the held-out runs and the floor test at HD, L and HD-M. B helps only on uphill (HD up 1°: 4/9 vs 1/9; HD-M up 0.5°: 4/9 vs 0/9) and gives the fastest HD-M walk (0.282 m/s minimum, 84 % tracking) at the cost of robustness. **No range is "stable": ±2° already fails**, so the range was not widened to ±3° or ±4°. On fixed draws the A picks hold 5/19 (HD), 1/19 (L) and 4/19 (HD-M) at ±2°, and 0/19 at ±3°.
- **The HD turn is not fixed.** The stabilizer turns "falls in every run" into "stands in 14/23 runs", but the feet under-rotate (19–87°, needs ≥ 85°). The turn passes the strict rule in only 3/23 runs (2/9 robust, 1/6 old held-out, 0/8 fresh), with 9/23 falls, in 0.623 s (bar 0.886 s) and ≥ 60.9 mm clearance. Adding the stop fixes makes the rotation worse.
- **The tracking gap is not closed.** Realised ÷ planned speed (minimum over the robust runs ÷ plan, the pass-7 measure) is 54 % at HD, 64 % at L and 75 % at HD-M, unchanged from pass 7 (55 / 64 / 76 %). The stabilizer lowers the limiter rate by about 2–20 points but does not move speed. Walk speeds are within −0.006 to +0.014 m/s of pass 7.
- **Normal-walk target moved to 1.2–1.4 m/s** in the sim (`sim/walk_speed_requirements.py`, commit d323d2f; flag E78 closed; milestone-1 slow-walk bars unchanged).

## 2. What was built

### 2.1 Continuous stabilizer (`stab=True`)

One loop, every control tick, in every phase (stand before the walk, single and double support, swing, stop and stand). It uses measured state only: joint encoders, a gravity-referenced IMU attitude (`_grav_frame`, so on a slope the IMU sees the incline the way a real IMU would; no oracle slope is given to the controller), and the gyro.

- **Its own attitude and DCM estimate.** A complementary filter blends the flat-foot encoder tilt with the IMU attitude (`stab_imu`, `stab_att_tau`). The stabilizer runs its own CoM / DCM estimate from that attitude. The gait estimator is left unchanged unless `stab_est=True`, which the HD turn uses. Feeding the IMU attitude into the gait estimator during walking broke the big-size walks. Keeping the two estimates separate gives exact identity with pass 7 at zero gains.
- **Error** e = measured DCM − commanded DCM, low-passed (`stab_tau`).
- **Ankle strategy.** Loaded ankles pitch / roll offset = `stab_k_ank` × e (foot frame), clipped at `stab_ank_lim`. The sign was checked: DCM ahead → plantarflexion.
- **Hip strategy.** The part of e the clipped ankles cannot take goes to the loaded hips (`stab_k_hip`, `stab_hip_lim`).
- **CoM integral.** A slow integral of e shifts the commanded CoM (`stab_ki`, `stab_i_lim`), which adapts to a slope.
- **Step adjustment** during the gait stays the existing capture-point law.
- **Gain schedule.** Full gain before the first swing and after the last one, × `stab_gait` from the first to the last swing, ramped over `stab_ramp` each way. **Most picks chose `stab_gait` = 0**, so in practice the loop acts in the stands and in the stop and leaves the walking itself to the pass-7 controller. Gains during the gait made the knife-edge big-size walks fall. On a 0.75° upslope the stabilizer-off robot cannot even hold the pre-walk stand; the full-gain stand fixes that.
- **It replaces the earlier opt-in stop-balance params** (removed from `sim/mujoco/dcm_walk.py`).

### 2.2 Stop fixes (Craig 2:06 PM PT), each opt-in

The stop phase runs from the start of the last `stop_n` swings to the end of the last swing; s_stop ramps 0 → 1 over it (min-jerk), is held in the stand, and optionally eases back over `stop_ease`.

1. **Recovery step (`rec_step`).** The final (closing) step becomes a capture step. Its landing is shifted by `rec_gain` × (predicted touchdown DCM from the **measured** DCM − reference), limited to `rec_lim` and frozen after `rec_freeze` of the swing. Implemented on the planned closing step, not as an added step.
2. **Active CoM drop (`crouch_dz`).** The pelvis is lowered by `crouch_dz` × s_stop during the deceleration and held in the stand. It is confined to the stop phase, because the static +4° crouch of the floor test broke level walking at L and HD-S.
3. **Ankle pre-load (`pre_ank_deg`, `pre_hip_deg`).** A loaded-ankle (and hip) pitch offset × s_stop applied before the stop completes. **Interpretation (Jade's, as briefed):** Craig's "pre-load backward / toward the expected tip" is implemented as the *corrective* pre-load against the backward tip. A negative `pre_ank_deg` is dorsiflexion: the shin and body lean forward, pushing the CoM forward against the backward drift. The search was free to pick the sign. It picked +0.9° ankle / −0.8° hip at HD-M (A) and −1.6° ankle at HD-M (B).

### 2.3 Data hygiene

- Every set was committed before it was tuned on: ROBUST, TUNE, HOLD, FRESH, FLOOR_TUNE and FLOOR_EVAL in 9dc7fbe and ed3fa39, and the randomized-slope generator in 3cf655c. The slope generator was committed about 5 minutes after the first B search started; it is deterministic (fixed seed) and did not change.
- **Tuning used only** ROBUST + TUNE (19 runs, 3 s stand), FLOOR_TUNE intermediate floors (first search round only, `l8s`), and for variant B the randomized-slope episodes `slope_episodes(2.0)`: the 19 runs, each with pitch and tilt uniform in ±2° and friction uniform 0.45–1.0, plus the flat seed-0 run. **B replaces the FLOOR_TUNE intermediate levels.**
- **HOLD, FRESH and FLOOR_EVAL were run once,** after the picks were frozen (a frozen picks file, 2:58 PM PT; copied into the results JSON); picks were chosen on tuning scores only. This closes the selection caveat of pass 7 and **closes B21(f)**.
- **In-distribution note:** the ±2° training range spans the 0.5° and 1° FLOOR_EVAL angles. The evaluation episodes are unseen, but their angles are in-distribution for variant B.
- The randomized-slope episodes apply the friction draw on top of each run's own friction multiplier, so the friction runs see a compounded friction.
- **Run rule (strict, used for every count here):** no fall, end tilt ≤ 10° (mean of the last 20 ticks), stage clearance ≥ 20 mm, 3 s stand after the last step. JAD-90's looser rule (no sim fall, end tilt ≤ 20°) gives the same counts within 1–3 runs (results JSON).

### 2.4 Searches

- Stabilizer plus fix genes, per size, population search, robust-first score (`l8s` round with FLOOR_TUNE, then `l8c` for variants A and B).
- HD, L and HD-M: 10 candidates × 5 generations per variant. S, HD-S and M: variant A only, 8 × 3.
- HD turn: stabilizer plus turn genes (yaw command, turn width, timing, n, admittance), 3 rounds; the stop-fix genes were added in round 3.
- The search scripts are Jade's work files and are not in the repo; the picks are in the results JSON (flag B23).

## 3. Results per size (sim ESTIMATES)

### 3.1 Stand, held-out, floor, speed — stabilizer off (pass 7) vs pass 8 A (pick) vs pass 8 B

Stand = 19 tuning runs with the 3 s stand. Held-out = HOLD (6 old) + FRESH (8 new), first run. Floor = FLOOR_EVAL 9 levels × 9 robust runs. Speed = minimum over the 9 robust runs (0 when any fails), tracking = that ÷ planned speed, bar = milestone-1 slow-walk bar.

| Size | Config | Stand /19 | HOLD /6 | FRESH /8 | Floor /81 | Min speed m/s | % of slow bar | Tracking % | Seed-0 speed m/s | Limiter % |
|---|---|---|---|---|---|---|---|---|---|---|
| HD | off (pass 7) | 7 | 4 | 3 | 22 | — (4/9 robust) | — | — (p7: 54.8) | 0.205 | 55.3 |
| HD | **A** | **19** | **6** | **7** | **62** | 0.187 | 34 | 54.1 | 0.194 | 52.5 |
| HD | B | 14 | 2 | 5 | 55 | — (7/9) | — | — | 0.211 | 57.4 |
| L | off (pass 7) | 0 | 0 | 0 | 1 | — (0/9) | — | — (p7: 64.5) | falls | 75.1 |
| L | **A** | **17** | **5** | **6** | **11** | 0.234 | 43 | 64.2 | 0.257 | 55.7 |
| L | B | 4 | 0 | 0 | 3 | — (1/9) | — | — | 0.276 | 80.3 |
| HD-M | off (pass 7) | 2 | 2 | 0 | 17 | — (1/9) | — | — (p7: 76.2) | 0.262 | 56.2 |
| HD-M | **A** | **19** | **6** | **8** | **58** | 0.254 | 48 | 75.3 | 0.256 | 53.7 |
| HD-M | B | 15 | 4 | 3 | 30 | 0.282 | 53 | 83.7 | 0.314 | 52.2 |
| S | off (pass 7) | 19 | 6 | 4 | 38 | 0.393 | 81 | 111.3 | 0.405 | 46.0 |
| S | **A** | 19 | 6 | **7** | **60** | 0.407 | 84 | 115.2 | 0.417 | 46.1 |
| HD-S | off (pass 7) | 12 | 5 | 0 | 22 | — (8/9) | — | — (p7: 108.2) | 0.402 | 57.6 |
| HD-S | **A** | **17** | 5 | 1 | **34** | — (8/9) | — | — | 0.402 | 58.1 |
| M | off (pass 7) | 10 | 5 | 7 | 26 | — (5/9) | — | — (p7: 88.1) | 0.352 | 55.2 |
| M | **A** | **19** | 4 | 8 | **34** | 0.348 | 67 | 90.4 | 0.368 | 54.1 |

Pass-7 speeds (1.5 s window) for reference: S 0.393, HD-S 0.401, M 0.339, HD-M 0.257, L 0.235, HD 0.193 m/s.

*2026-12-11 highlight:* L turns around from zero with the variant-A stabilizer: 3 s stand 0 → 17 of 19, held-out 0 → 11 of 14, FLOOR_EVAL 1 → 11 of 81 (rows above). L's floor score is still the lowest of all six sizes.

### 3.2 Floor test per level (strict passes of 9; FLOOR_EVAL, 3 s stand)

JAD-88 column = the same levels from `sim/mujoco/results/floor_generalization8.json` (pass 7, 1.5 s window), for reference.

| Size | Config | μ 0.5 | μ 0.4 | μ 0.3 | up 0.5° | up 1° | down 0.5° | down 1° | tilt 0.5° | tilt 1° | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|
| HD | JAD-88 (1.5 s) | 9 | 8 | 8 | 4 | 0 | 8 | 0 | 5 | 0 | 42 |
| HD | off (3 s) | 4 | 2 | 5 | 0 | 0 | 7 | 0 | 4 | 0 | 22 |
| HD | A | 9 | 8 | 9 | 8 | 1 | 6 | 9 | 8 | 4 | 62 |
| HD | B | 8 | 7 | 6 | 3 | 4 | 8 | 9 | 8 | 2 | 55 |
| L | JAD-88 (1.5 s) | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 6 |
| L | off (3 s) | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| L | A | 1 | 0 | 0 | 0 | 0 | 2 | 0 | 8 | 0 | 11 |
| L | B | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 2 | 0 | 3 |
| HD-M | JAD-88 (1.5 s) | 6 | 5 | 5 | 0 | 0 | 8 | 9 | 9 | 6 | 48 |
| HD-M | off (3 s) | 1 | 2 | 2 | 0 | 0 | 3 | 8 | 0 | 1 | 17 |
| HD-M | A | 9 | 8 | 7 | 0 | 0 | 8 | 9 | 9 | 8 | 58 |
| HD-M | B | 4 | 5 | 2 | 4 | 3 | 9 | 3 | 0 | 0 | 30 |
| S | JAD-88 (1.5 s) | 9 | 6 | 3 | 9 | 0 | 3 | 1 | 9 | 8 | 48 |
| S | off (3 s) | 9 | 6 | 3 | 7 | 0 | 1 | 1 | 6 | 5 | 38 |
| S | A | 8 | 7 | 2 | 7 | 3 | 9 | 9 | 8 | 7 | 60 |
| HD-S | JAD-88 (1.5 s) | 1 | 0 | 0 | 1 | 0 | 9 | 3 | 8 | 5 | 27 |
| HD-S | off (3 s) | 1 | 0 | 0 | 1 | 0 | 7 | 3 | 6 | 4 | 22 |
| HD-S | A | 4 | 0 | 0 | 1 | 0 | 9 | 5 | 9 | 6 | 34 |
| M | JAD-88 (1.5 s) | 7 | 9 | 7 | 4 | 0 | 4 | 0 | 8 | 0 | 39 |
| M | off (3 s) | 4 | 6 | 4 | 3 | 0 | 4 | 0 | 5 | 0 | 26 |
| M | A | 8 | 6 | 7 | 4 | 0 | 0 | 0 | 9 | 0 | 34 |

### 3.3 Ablation (HD, L, HD-M): stand /19 and floor at seed 0 (/9)

The fix rows are knock-in / knock-out variants of each tuned combination, not separately tuned controllers. "Fix alone" = pass-7 walk + that fix's tuned parameters, stabilizer off. Only fixes the search actually switched on appear.

| Size | Variant | off | stab only | capture step alone | + stab | CoM drop alone | + stab | pre-load alone | + stab | best (pick) |
|---|---|---|---|---|---|---|---|---|---|---|
| HD | A | 7 / 3 | 18 / 8 | 13 (seed 0 falls) / 3 | 19 / 8 | — | — | — | — | 19 / 8 (stab + capture) |
| HD | B | 7 / 3 | 14 / 7 | — | — | 9 (seed 0 falls) / 2 | 14 / 5 | — | — | 14 / 5 (stab + drop) |
| L | A | 0 / 0 | 17 / 1 | 0 / 0 | 17 / 1 | — | — | — | — | 17 / 1 (stab + capture) |
| L | B | 0 / 0 | 4 / 0 | — | — | — | — | — | — | 4 / 0 (stab only) |
| HD-M | A | 2 / 2 | 19 / 7 | 10 / 4 | 19 / 7 | — | — | 4 / 2 | 19 / 7 | 19 / 7 (stab + capture + pre-load) |
| HD-M | B | 2 / 2 | 12 / 3 | 3 / 1 | 14 / 2 | — | — | 13 / 5 | 14 / 3 | 15 / 2 (stab + capture + pre-load) |

Level walking (seed-0 speed) is unchanged by the stabilizer and by any fix + stabilizer. Two fixes alone break the HD seed-0 walk: the capture step (A) and the CoM drop (B). The pre-load alone and the capture step alone keep the HD-M walk at 0.262 m/s.

### 3.4 Randomized-slope range (fixed draws, holds of 19)

| Size | off ±2° | A ±2° | B ±2° | off ±3° | A ±3° | B ±3° |
|---|---|---|---|---|---|---|
| HD | 3 | 5 | 5 | 0 | 0 | 1 |
| L | 0 | 1 | 0 | 0 | 0 | 0 |
| HD-M | 0 | 4 | 3 | 0 | 0 | 1 |

±2° is not stable for any controller here, so the curriculum was not widened (±4° not run). **Widest stable randomization range: none (< ±2°).**

## 4. HD turn (sim ESTIMATES)

The pass-7 turn is n = 2 (90° on the first step), t_ss 0.282 s, t_ds 0.021 s. Pass-8 turn: stabilizer with the IMU attitude in the gait estimator (`stab_est`), yaw command 86.4°, t_ss 0.291 s. Strict rule: yaw ≥ 85°, stands 3 s, end tilt ≤ 10°, clearance ≥ 20 mm, duration ≤ 0.886 s.

| Config | Robust /9 (falls) | Old held-out /6 (falls) | Fresh /8 (falls) | Time s | Min clearance mm | Yaw range ° |
|---|---|---|---|---|---|---|
| Pass 7, 3 s stand | 0 (9) | 0 (6) | 0 (8) | 0.606 | 74.4 | 98–117 (then falls) |
| Pass 8 stabilizer | 2 (1) | 1 (2) | 0 (6) | 0.623 | 60.9 | 19–87 |
| + capture step | 0 (0) | 0 (1) | 0 (5) | 0.623 | 63.8 | −4–78 |
| + all fixes (HD A uses only the capture step) | 0 (0) | 0 (1) | 0 (5) | 0.623 | 63.8 | −4–78 |

- **Diagnosis.**
  - The pass-7 turn over-rotates and then collapses backward 1–1.5 s after the last landing: ankle roll saturates, the turn leaves 6–9° of tilt, and hip-pitch / knee demand reaches 4–5 × stall mid-turn.
  - Body yaw lags the feet by 8–22° at landing. Low friction adds landing slip (up to 0.17–0.26 m/s).
  - The pass-3 to pass-7 turn "passes" were artifacts of the 1.5 s window.
- **With the stabilizer**, the robot stands after the turn in most runs. But the stance foot pivots back during the turn, so the feet finish at 66–78° in most runs. Runs that reach ≥ 85° are the ones that collapse.
- **Not clean:** 3/23 strict, 14/23 stand. Goal was 8/8 robust, 6/6 held-out and a fresh-set pass.
- **A follow-up needs a turn-specific fix**, not more gain tuning:
  - measured-yaw feedback on the closing step (land it at the planned heading from the measured foot yaw);
  - a 3- or 4-step turn retuned with its own turn genes (the 2-step turn genes do not transfer);
  - a stance-foot anti-pivot (yaw-torque limit or more hip-yaw authority).

## 5. Tracking gap (closing B21(f) as a hygiene item, not as a speed gain)

| Size | Pass 7 tracking % | Pass 8 A tracking % | Pass 7 min m/s | Pass 8 A min m/s | Planned m/s |
|---|---|---|---|---|---|
| HD | 54.8 | 54.1 | 0.193 | 0.187 | 0.345 (v_cap; pass 7 0.352) |
| L | 64.5 | 64.2 | 0.235 | 0.234 | 0.364 |
| HD-M | 76.2 | 75.3 | 0.257 | 0.254 | 0.337 |

- **Diagnosis (sim ESTIMATES):** the landed stride is 56 % (HD), 70 % (L) and 74 % (HD-M) of the planned stride, against 89 % at S.
- Hip roll is at its torque limit 32 % (HD), 27 % (L) and 27 % (HD-M) of the time, against 10 % at S. Knee: 28 / 32 / 22 % against 5 %.
- Joint speeds run near the no-load speed (HD hip-roll p99 1.03 × w0).
- The planner cap (`feas8.v_cap`) only slows the plan. Slower plans with longer single support fell at L.
- The gap is torque and speed saturation of the stance leg, not stance balance. A stabilizer does not close it.
- The only faster big-size walk found is the B pick at HD-M (84 % tracking, 0.282 m/s minimum), and it is not robust (15/19 stand, 7/14 held-out).

## 6. Normal-walk target change (flag E78)

`sim/walk_speed_requirements.py` `targets()` now returns the normal-walk target **1.2–1.4 m/s at every size**. The E43 leg-length-scaled values stay as `normal_scaled_*` for the record. The pinned test checks 1.2–1.4 m/s, and the milestone-1 slow-walk bars (0.95 √(H/1740)) are unchanged (commit d323d2f). The paper actuator-sizing tables in the same study still size the "normal walk" gait by leg-length scaling (kept as the E43 history column); the re-run at a literal 1.2 and 1.4 m/s is `docs/optimization/ACTUATOR_SIZING_1P4_2026-12-11.md` (2026-12-11 4:06 PM PT approval; gaps E86–E88, B23(g) closed). Against 1.2 m/s, the pass-8 A minimum speeds are 16 % (HD), 20 % (L), 21 % (HD-M), 34 % (S) and 29 % (M) (sim ESTIMATE).

## 7. Calls and open items

- **Jade's call for Craig's review:**
  - the stricter 3 s stand rule is the walk and turn pass rule from pass 8 on;
  - the pass-8 A picks become the walks of record for all six sizes;
  - flat tuning (A) is kept over randomized-slope tuning (B).
- **Needs Craig's OK (conservative option taken):**
  - the HD turn stays not passed (3/23), no turn of record is changed, and the pass-7 turn is recorded as failing at 3 s;
  - the actuator-sizing study is not re-run at a literal 1.4 m/s (done 2026-12-11, 4:06 PM PT approval: `docs/optimization/ACTUATOR_SIZING_1P4_2026-12-11.md`).
- **Open (OPEN_FLAGS B23):**
  - HD turn yaw;
  - uphill 1° at every size;
  - L floors (11/81);
  - HD-S held-out (6/14);
  - ±2° slopes;
  - tracking gap;
  - search scripts not in the repo;
  - actuator sizing at 1.4 m/s (closed; the gaps are OPEN_FLAGS E86–E88).

## 8. Foundational fall-recovery / get-up skills (spec only, Craig 4:06 PM PT)

Specified in `docs/sim/FALL_RECOVERY.md`: three reusable primitives, **fall cushioning**, **roll-over (supine to prone)** and **self-rise** (knees → half-kneeling lunge → stand; squat path allowed at S), chained as cushion → (roll-over if supine) → knees → squat → stand → hand-off to the 3 s stand check and the continuous stabilizer of §2.1. They reuse the stabilizer's measured-state estimates (IMU-fused attitude, measured DCM) for fall detection. **These primitives are prerequisites for any future sparring or dynamic-movement work and are trained as foundational skills before any dynamic movement.** Nothing is trained or tuned yet; the torque estimates flag a squat-to-stand knee shortfall against the AK45-10 at every size except S (doc §5.3, OPEN_FLAGS B24).

**Expanded get-up skill set (Craig 4:44 PM PT):** chair rise, quadruped rise, prone push-up, supine to side-sit, side-lying to kneel, kneel to half-kneel, deep squat, floor sit to stand and assisted rise are specified in `docs/sim/GETUP_SKILLS.md` (paper estimates, state graph from every fall end pose, per-size feasibility, flags OPEN_FLAGS B26-B29), with the same cushioning, balance-hold, padding, RSU-ankle and practice-only rules. **Craig approved all five picks at 4:28 PM PT:** the momentum rise from a half-kneeling lunge with arm support on the thighs at every size except S (HD-S included: **Craig approved extending the momentum rise to HD-S (Jade's call confirmed), approved 5:03 PM PT, size name confirmed 5:05 PM PT; resolved.**), with squat-to-stand still allowed at S; provisional impact limits of ≤ 4 × body weight per contact and ≤ 8 × total; the parallel DAMIAO RSU ankle with the front-stacked DM-J6248P at all six sizes (STS3250 interim placeholder only); the ordering rule confirmed; and the padding check required before sim contact tuning (doc §8).

