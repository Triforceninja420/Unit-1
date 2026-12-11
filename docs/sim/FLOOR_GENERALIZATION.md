# FLOOR_GENERALIZATION.md — Floor generalization test: unseen floors and balance fixes

Craig's request (Dec 11, 12:38 PM PT): run the current best walk settings of HD-M, L, HD-S and S on floors they were never tuned on (a different material, a slope, a sideways tilt), compare the speed with the known baseline, say whether the drop is graceful or a cliff, and flag any size that loses more than 50 % as an overfitting risk. Added at 12:43 PM PT: try three balance fixes (wider stance, a lean into the slope from the measured gravity direction, a lower CoM with active ankle inversion-eversion) and rerun. All numbers are sim ESTIMATES from the MuJoCo models; nothing here is a hardware result.

Code: `sim/mujoco/floor_generalization8.py` (floor families, floor apply, run summary, graceful / cliff rule, overfitting flag, gravity estimator, lean offset, stance widening; tested by `test/sim/test_floor_generalization8.py`). Results: `sim/mujoco/results/floor_generalization8.json` (every run: perturbation, fell, speed, stage clearance). The runner glue (walker assembly) is in the working folder like passes 6 and 7.

## 1. Headline

**Every size cliffs on gentle slopes, so every size is an OVERFITTING RISK.** No fixes, pass-7 settings: on the 1° uphill, 0 of 9 runs pass at every size. Only S holds 0.5° uphill (9/9). No size passes a 2° uphill or downhill run, and only S passes the 2° tilt (8/9). Slick floors degrade gracefully only at HD-M, which holds 0.86 of its speed at μ 0.3 with 5/9 passing. L falls on every run from μ 0.4 down, HD-S from μ 0.4 and S drops to 0.30 at μ 0.3. **The three add-on fixes do not remove the cliff.** Leaning into the slope from the measured gravity direction is the only one that helps by itself. HD-M uphill 0.5° goes from 0/9 to 9/9 and 1° from 0/9 to 7/9. L downhill 0.5° and 1° go from 0/9 to 8/9. But the lean costs downhill runs at HD-M and HD-S and uphill runs at S. The wider stance breaks level walking at L (0/9) and HD-S (2/9). The +4° crouch breaks it at L (1/9) and HD-S (0/9). All three together break level walking at every size (HD-M 1/9, L 0/9, HD-S 0/9, S 5/9). Every size still falls at 0.5° or 1° under every fix, so a re-search with the unseen floors in the loop is the next step, not more add-ons.

## 2. Method

- **Settings ("models").** These are tuned controller settings, not learned checkpoints. HD-M and L use the pass-7 picks. HD-S and S were run with both the pass-6 walks of record and the pass-7 picks, because pass 7 finished for them during this test (HD-S 12:38 PM, S 12:49 PM PT). The fixes were run on the pass-7 picks at all four sizes. Rated-torque servo model, full silicone body, torque-aware layer on, as in pass 7.
- **Run set per floor level.** Seed 0 plus the 8 pass-7 robustness perturbations (seeds 1-4, knee spring x0.99 / x1.01, friction x0.7, mass +3 %), with the floor change on top. The friction x0.7 run multiplies the floor friction again. The 6 held-out runs (seeds 5-6, spring x0.98 / x1.02, friction x0.6, mass +5 %) were run on the baseline floor. A run passes if it holds with at least 20 mm stage clearance (the pass-7 rule).
- **Speed.** The gait4 steady-window CoM speed. The table value is the mean over the 9 runs, with a fall counted as 0 m/s. The ratio is that mean over the same size's unfixed baseline mean. The pass-7 metric (the minimum over 9 runs, 0 unless all 9 pass) is in the results JSON as `min_m_s`.
- **Floors.** Friction is the absolute sliding friction μ: the baseline floor is μ 1.0, the tuning set already saw 0.7 and the held-out set 0.6, so 0.5, 0.4 and 0.3 are new. Slopes and tilt rotate gravity in the floor frame, which is the same as an inclined infinite plane. Uphill and downhill are along the walking direction, and the tilt drops the floor to the robot's right. Levels are 0.5, 1, 2, 4 and 6°; 0.5° and 1° were added after HD-M fell at 2° in a probe. Soft floor sets the floor contact solref time constant to 0.04 and 0.08 s (the baseline is 0.02 s). The controller is blind to the slope: its feed-forward uses a fixed vertical gravity and its tilt estimator assumes the stance foot is level.
- **Classification (rule fixed before the runs).** A family is a **cliff** if the mean speed drops more than 40 % between neighbouring levels (baseline included as level 0), or the pass count falls to 1/9 or less from more than half. Otherwise it is **graceful**. **OVERFITTING RISK** means the mean is below 50 % of the baseline at any unseen level.

## 3. Results without fixes

Each cell is the mean speed in m/s, then (ratio to baseline, runs passed out of 9).

### HD-M — pass 7

Baseline floor, re-measured: mean 0.2599 m/s, minimum 0.2568 m/s, 9/9 passed; held-out 6/6 (minimum 0.2501). Logged value 0.2568 m/s.

| Family | Level 1 | Level 2 | Level 3 | Level 4 | Level 5 | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Friction (slick) | mu0.8: 0.232 (0.89, 8/9) | mu0.6: 0.229 (0.88, 8/9) | mu0.5: 0.173 (0.67, 6/9) | mu0.4: 0.194 (0.74, 5/9) | mu0.3: 0.224 (0.86, 5/9) | **graceful** |
| Uphill | up0.5: 0.000 (0.00, 0/9) | up1: 0.000 (0.00, 0/9) | up2: 0.000 (0.00, 0/9) | up4: 0.000 (0.00, 0/9) | up6: 0.000 (0.00, 0/9) | **cliff** — speed drop 100 % into level 1 |
| Downhill | down0.5: 0.241 (0.93, 8/9) | down1: 0.276 (1.06, 9/9) | down2: 0.000 (0.00, 0/9) | down4: 0.000 (0.00, 0/9) | down6: 0.000 (0.00, 0/9) | **cliff** — speed drop 100 % into level 3 |
| Lateral tilt | tilt0.5: 0.254 (0.98, 9/9) | tilt1: 0.168 (0.65, 6/9) | tilt2: 0.000 (0.00, 0/9) | tilt4: 0.000 (0.00, 0/9) | tilt6: 0.000 (0.00, 0/9) | **cliff** — speed drop 100 % into level 3 |
| Soft floor | solref0.04: 0.000 (0.00, 0/9) | solref0.08: 0.000 (0.00, 0/9) |  |  |  | **cliff** — speed drop 100 % into level 1 |

### L — pass 7

Baseline floor, re-measured: mean 0.2481 m/s, minimum 0.2349 m/s, 9/9 passed; held-out 6/6 (minimum 0.2169). Logged value 0.2349 m/s.

| Family | Level 1 | Level 2 | Level 3 | Level 4 | Level 5 | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Friction (slick) | mu0.8: 0.222 (0.89, 8/9) | mu0.6: 0.192 (0.77, 7/9) | mu0.5: 0.137 (0.55, 5/9) | mu0.4: 0.000 (0.00, 0/9) | mu0.3: 0.000 (0.00, 0/9) | **cliff** — speed drop 100 % into level 4 |
| Uphill | up0.5: 0.000 (0.00, 0/9) | up1: 0.000 (0.00, 0/9) | up2: 0.000 (0.00, 0/9) | up4: 0.000 (0.00, 0/9) | up6: 0.000 (0.00, 0/9) | **cliff** — speed drop 100 % into level 1 |
| Downhill | down0.5: 0.000 (0.00, 0/9) | down1: 0.000 (0.00, 0/9) | down2: 0.000 (0.00, 0/9) | down4: 0.000 (0.00, 0/9) | down6: 0.000 (0.00, 0/9) | **cliff** — speed drop 100 % into level 1 |
| Lateral tilt | tilt0.5: 0.030 (0.12, 1/9) | tilt1: 0.000 (0.00, 0/9) | tilt2: 0.000 (0.00, 0/9) | tilt4: 0.000 (0.00, 0/9) | tilt6: 0.000 (0.00, 0/9) | **cliff** — speed drop 88 % into level 1 |
| Soft floor | solref0.04: 0.000 (0.00, 0/9) | solref0.08: 0.000 (0.00, 0/9) |  |  |  | **cliff** — speed drop 100 % into level 1 |

### HD-S — pass 7

Baseline floor, re-measured: mean 0.4058 m/s, minimum 0.4008 m/s, 9/9 passed; held-out 6/6 (minimum 0.3994). Logged value 0.4008 m/s.

| Family | Level 1 | Level 2 | Level 3 | Level 4 | Level 5 | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Friction (slick) | mu0.8: 0.272 (0.67, 6/9) | mu0.6: 0.322 (0.79, 7/9) | mu0.5: 0.046 (0.11, 1/9) | mu0.4: 0.000 (0.00, 0/9) | mu0.3: 0.000 (0.00, 0/9) | **cliff** — speed drop 86 % into level 3 |
| Uphill | up0.5: 0.045 (0.11, 1/9) | up1: 0.000 (0.00, 0/9) | up2: 0.000 (0.00, 0/9) | up4: 0.000 (0.00, 0/9) | up6: 0.000 (0.00, 0/9) | **cliff** — speed drop 89 % into level 1 |
| Downhill | down0.5: 0.405 (1.00, 9/9) | down1: 0.136 (0.34, 3/9) | down2: 0.000 (0.00, 0/9) | down4: 0.000 (0.00, 0/9) | down6: 0.000 (0.00, 0/9) | **cliff** — speed drop 66 % into level 2 |
| Lateral tilt | tilt0.5: 0.360 (0.89, 8/9) | tilt1: 0.224 (0.55, 5/9) | tilt2: 0.000 (0.00, 0/9) | tilt4: 0.000 (0.00, 0/9) | tilt6: 0.000 (0.00, 0/9) | **cliff** — speed drop 100 % into level 3 |
| Soft floor | solref0.04: 0.000 (0.00, 0/9) | solref0.08: 0.000 (0.00, 0/9) |  |  |  | **cliff** — speed drop 100 % into level 1 |

### HD-S — pass 6

Baseline floor, re-measured: mean 0.3889 m/s, minimum 0.3857 m/s, 9/9 passed; held-out 6/6 (minimum 0.3835). Logged value 0.384 m/s.

| Family | Level 1 | Level 2 | Level 3 | Level 4 | Level 5 | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Friction (slick) | mu0.8: 0.394 (1.01, 9/9) | mu0.6: 0.356 (0.92, 8/9) | mu0.5: 0.319 (0.82, 7/9) | mu0.4: 0.186 (0.48, 4/9) | mu0.3: 0.000 (0.00, 0/9) | **cliff** — speed drop 42 % into level 4 |
| Uphill | up0.5: 0.000 (0.00, 0/9) | up1: 0.000 (0.00, 0/9) | up2: 0.000 (0.00, 0/9) | up4: 0.000 (0.00, 0/9) | up6: 0.000 (0.00, 0/9) | **cliff** — speed drop 100 % into level 1 |
| Downhill | down0.5: 0.173 (0.45, 4/9) | down1: 0.000 (0.00, 0/9) | down2: 0.000 (0.00, 0/9) | down4: 0.000 (0.00, 0/9) | down6: 0.000 (0.00, 0/9) | **cliff** — speed drop 56 % into level 1 |
| Lateral tilt | tilt0.5: 0.260 (0.67, 6/9) | tilt1: 0.216 (0.56, 5/9) | tilt2: 0.000 (0.00, 0/9) | tilt4: 0.000 (0.00, 0/9) | tilt6: 0.000 (0.00, 0/9) | **cliff** — speed drop 100 % into level 3 |
| Soft floor | solref0.04: 0.000 (0.00, 0/9) | solref0.08: 0.000 (0.00, 0/9) |  |  |  | **cliff** — speed drop 100 % into level 1 |

### S — pass 7

Baseline floor, re-measured: mean 0.4088 m/s, minimum 0.3933 m/s, 9/9 passed; held-out 6/6 (minimum 0.3845). Logged value 0.3933 m/s.

| Family | Level 1 | Level 2 | Level 3 | Level 4 | Level 5 | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Friction (slick) | mu0.8: 0.408 (1.00, 9/9) | mu0.6: 0.396 (0.97, 9/9) | mu0.5: 0.400 (0.98, 9/9) | mu0.4: 0.255 (0.62, 6/9) | mu0.3: 0.124 (0.30, 3/9) | **cliff** — speed drop 51 % into level 5 |
| Uphill | up0.5: 0.380 (0.93, 9/9) | up1: 0.000 (0.00, 0/9) | up2: 0.000 (0.00, 0/9) | up4: 0.000 (0.00, 0/9) | up6: 0.000 (0.00, 0/9) | **cliff** — speed drop 100 % into level 2 |
| Downhill | down0.5: 0.140 (0.34, 3/9) | down1: 0.047 (0.12, 1/9) | down2: 0.000 (0.00, 0/9) | down4: 0.000 (0.00, 0/9) | down6: 0.000 (0.00, 0/9) | **cliff** — speed drop 66 % into level 1 |
| Lateral tilt | tilt0.5: 0.406 (0.99, 9/9) | tilt1: 0.348 (0.85, 8/9) | tilt2: 0.339 (0.83, 8/9) | tilt4: 0.000 (0.00, 0/9) | tilt6: 0.000 (0.00, 0/9) | **cliff** — speed drop 100 % into level 4 |
| Soft floor | solref0.04: 0.354 (0.87, 9/9) | solref0.08: 0.000 (0.00, 0/9) |  |  |  | **cliff** — speed drop 100 % into level 2 |

### S — pass 6

Baseline floor, re-measured: mean 0.3918 m/s, minimum 0.3806 m/s, 9/9 passed; held-out 6/6 (minimum 0.3819). Logged value 0.381 m/s.

| Family | Level 1 | Level 2 | Level 3 | Level 4 | Level 5 | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Friction (slick) | mu0.8: 0.399 (1.02, 9/9) | mu0.6: 0.388 (0.99, 9/9) | mu0.5: 0.357 (0.91, 8/9) | mu0.4: 0.347 (0.89, 8/9) | mu0.3: 0.171 (0.43, 4/9) | **cliff** — speed drop 51 % into level 5 |
| Uphill | up0.5: 0.074 (0.19, 2/9) | up1: 0.000 (0.00, 0/9) | up2: 0.000 (0.00, 0/9) | up4: 0.000 (0.00, 0/9) | up6: 0.000 (0.00, 0/9) | **cliff** — speed drop 81 % into level 1 |
| Downhill | down0.5: 0.132 (0.34, 3/9) | down1: 0.000 (0.00, 0/9) | down2: 0.000 (0.00, 0/9) | down4: 0.000 (0.00, 0/9) | down6: 0.000 (0.00, 0/9) | **cliff** — speed drop 66 % into level 1 |
| Lateral tilt | tilt0.5: 0.352 (0.90, 8/9) | tilt1: 0.390 (0.99, 9/9) | tilt2: 0.123 (0.32, 3/9) | tilt4: 0.000 (0.00, 0/9) | tilt6: 0.000 (0.00, 0/9) | **cliff** — speed drop 68 % into level 3 |
| Soft floor | solref0.04: 0.105 (0.27, 3/9) | solref0.08: 0.000 (0.00, 0/9) |  |  |  | **cliff** — speed drop 73 % into level 1 |

### Graceful or cliff, by size and floor family (no fixes)

| Size (settings) | Friction (slick) | Uphill | Downhill | Lateral tilt | Soft floor |
| :--- | :--- | :--- | :--- | :--- | :--- |
| HD-M pass7 | graceful | cliff | cliff | cliff | cliff |
| L pass7 | cliff | cliff | cliff | cliff | cliff |
| HD-S pass7 | cliff | cliff | cliff | cliff | cliff |
| HD-S pass6 | cliff | cliff | cliff | cliff | cliff |
| S pass7 | cliff | cliff | cliff | cliff | cliff |
| S pass6 | cliff | cliff | cliff | cliff | cliff |
| M pass7 (extra) | graceful | cliff | cliff | cliff | cliff |
| HD pass7 (extra) | graceful | cliff | cliff | cliff | cliff |

### Overfitting-risk flags (no fixes): first level below 50 % of baseline per family

| Size (settings) | Friction (slick) | Uphill | Downhill | Lateral tilt | Soft floor | Levels flagged |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| HD-M pass7 | - | up0.5 | down2 | tilt2 | solref0.04 | 13 of 23 |
| L pass7 | mu0.4 | up0.5 | down0.5 | tilt0.5 | solref0.04 | 19 of 23 |
| HD-S pass7 | mu0.5 | up0.5 | down1 | tilt2 | solref0.04 | 17 of 23 |
| HD-S pass6 | mu0.4 | up0.5 | down0.5 | tilt2 | solref0.04 | 17 of 23 |
| S pass7 | mu0.3 | up1 | down0.5 | tilt4 | solref0.08 | 13 of 23 |
| S pass6 | mu0.3 | up0.5 | down0.5 | tilt2 | solref0.04 | 16 of 23 |
| M pass7 (extra) | - | up0.5 | down0.5 | tilt1 | solref0.04 | 16 of 23 |
| HD pass7 (extra) | - | up0.5 | down1 | tilt1 | solref0.04 | 15 of 23 |

Every size is an **OVERFITTING RISK**: each one drops below 50 % somewhere on a 0.5–2° slope or tilt.

### M and HD (extra, no fixes; not part of Craig's four)

The re-measured minimums match the pass-7 logs: M 0.3389 m/s and HD 0.1929 m/s. Both are also OVERFITTING RISKS.

| Size | Baseline mean (passed) | Held-out | Friction | Uphill | Downhill | Lateral tilt | Soft floor | Levels below 50 % |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| M | 0.3617 (9/9) | 6/6 | graceful: mu0.8 0.324 (8/9), mu0.6 0.248 (6/9), mu0.5 0.286 (7/9), mu0.4 0.372 (9/9), mu0.3 0.298 (7/9) | cliff: up0.5 0.146 (4/9), up1 0.000 (0/9), up2 0.000 (0/9), up4 0.000 (0/9), up6 0.000 (0/9) | cliff: down0.5 0.170 (4/9), down1 0.000 (0/9), down2 0.000 (0/9), down4 0.000 (0/9), down6 0.000 (0/9) | cliff: tilt0.5 0.320 (8/9), tilt1 0.000 (0/9), tilt2 0.000 (0/9), tilt4 0.000 (0/9), tilt6 0.000 (0/9) | cliff: solref0.04 0.000 (0/9), solref0.08 0.000 (0/9) | 16 of 23 |
| HD | 0.2011 (9/9) | 6/6 | graceful: mu0.8 0.192 (9/9), mu0.6 0.199 (8/9), mu0.5 0.199 (9/9), mu0.4 0.172 (8/9), mu0.3 0.173 (8/9) | cliff: up0.5 0.075 (4/9), up1 0.000 (0/9), up2 0.000 (0/9), up4 0.000 (0/9), up6 0.000 (0/9) | cliff: down0.5 0.186 (8/9), down1 0.000 (0/9), down2 0.000 (0/9), down4 0.000 (0/9), down6 0.000 (0/9) | cliff: tilt0.5 0.107 (5/9), tilt1 0.000 (0/9), tilt2 0.000 (0/9), tilt4 0.000 (0/9), tilt6 0.000 (0/9) | cliff: solref0.04 0.000 (0/9), solref0.08 0.000 (0/9) | 15 of 23 |

## 4. The three balance fixes

These are controller additions for the sim only, applied by the floor runner on top of the pass-7 pick. The shared walker (`sim/mujoco/dcm_walk.py`) is not edited.

1. **Wider stance (`width`).** The lateral offset of every planned footstep from the other foot is multiplied by 1.3. The baseline offset is the stand-pose foot spacing at each size.
2. **Lean into the slope (`lean`), from measured gravity.** After the stock 0.3 s settle, the stand pose is held 0.1 s more while an accelerometer-style estimate low-passes the pelvis specific force (finite-difference pelvis acceleration minus gravity, 0.05 m/s² white noise per 10 ms sample, τ 0.03 s). The estimate is then frozen for the walk. It never reads the true slope. During the walk the whole-body IK gets the pelvis shifted by 1.0 × z_c × tan(estimated angle) uphill and toward the high side in both axes, clipped at 8.0°. That puts the CoM over the support along gravity, and the ankles and hips (ankle pitch, ankle roll / hip roll) carry the shift. The torso pitch gain is 0.0: a torso pitch of 1.0 × the slope made the 1° seed-0 walk fall even with the true slope (an oracle probe). A walking update of the estimate (τ 0.3 or 3 s) read the gait accelerations as 2–9° of slope on the level floor, so it stays frozen. The standing estimate reads about 0.3–0.5° high on uphill and tilted floors because the stand pose is already tipping (seed 0: 1° uphill read 1.36°, 1° tilt read 0.94°, 2° uphill 1.71°, level 0.03°).
3. **Lower CoM plus ankle inversion-eversion (`crouch`).** The stance knee flexion is raised by 4.0°, which lowers the pelvis. The active ankle-roll balance term keeps its gain (x1.0) but its clip opens from 5° to 10.0°. In the HD-M seed-0 probes on the level floor, +6° and +12° crouch fell, and ankle-roll gain x1.25 or x1.5 with +2° or +4° of crouch fell, so the gain stays at x1.0.

**Ankle roll in the model.** The sim model already has an ankle-roll (inversion-eversion) hinge and actuator on each leg (`L_ankle_roll`, `R_ankle_roll`), with a 4.90 N·m stall and a 7.85 rad/s no-load speed. Nothing was added. Those limits are the sim model's existing assumption, not a hardware value: the real 3-DOF ankle actuator is open item E79. The values were picked on HD-M seed-0 probes only (Jade's call for Craig's review) and were not tuned per size.

## 5. Results with the fixes (pass-7 picks)

Each cell is the mean speed in m/s, then (ratio to the **unfixed** baseline, runs passed out of 9). `none` is the unfixed run. `lean+ORACLE` feeds the true slope to the lean. It is a diagnostic only and not a candidate fix.

### HD-M

| Floor | none | width | lean | crouch | width+lean | width+lean+crouch | lean+ORACLE |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| baseline floor | 0.260 (1.00, 9/9) | 0.257 (0.99, 9/9) | 0.227 (0.87, 8/9) | 0.241 (0.93, 8/9) | 0.200 (0.77, 7/9) | 0.028 (0.11, 1/9) | 0.230 (0.88, 8/9) |
| held-out (baseline floor) | 6/6 | 5/6 | 6/6 | 4/6 | 6/6 | 1/6 | 6/6 |
| mu0.8 | 0.232 (0.89, 8/9) | 0.230 (0.89, 8/9) | 0.142 (0.55, 5/9) | 0.245 (0.94, 8/9) | 0.253 (0.97, 9/9) | 0.115 (0.44, 4/9) | 0.171 (0.66, 6/9) |
| mu0.6 | 0.229 (0.88, 8/9) | 0.228 (0.88, 8/9) | 0.143 (0.55, 5/9) | 0.210 (0.81, 7/9) | 0.255 (0.98, 9/9) | 0.120 (0.46, 4/9) | 0.256 (0.98, 8/9) |
| mu0.5 | 0.173 (0.67, 6/9) | 0.253 (0.97, 9/9) | 0.224 (0.86, 8/9) | 0.148 (0.57, 4/9) | 0.253 (0.97, 9/9) | 0.175 (0.67, 6/9) | 0.219 (0.84, 8/9) |
| mu0.4 | 0.194 (0.74, 5/9) | 0.166 (0.64, 6/9) | 0.193 (0.74, 6/9) | 0.178 (0.68, 6/9) | 0.169 (0.65, 6/9) | 0.054 (0.21, 2/9) | 0.220 (0.85, 7/9) |
| mu0.3 | 0.224 (0.86, 5/9) | 0.221 (0.85, 8/9) | 0.217 (0.84, 5/9) | 0.118 (0.45, 4/9) | 0.164 (0.63, 6/9) | 0.141 (0.54, 5/9) | 0.218 (0.84, 7/9) |
| up0.5 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.248 (0.96, 9/9) | 0.000 (0.00, 0/9) | 0.238 (0.92, 9/9) | 0.000 (0.00, 0/9) | 0.189 (0.73, 7/9) |
| up1 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.214 (0.82, 7/9) | 0.000 (0.00, 0/9) | 0.156 (0.60, 6/9) | 0.000 (0.00, 0/9) | 0.187 (0.72, 7/9) |
| up2 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| up4 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| up6 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| down0.5 | 0.241 (0.93, 8/9) | 0.270 (1.04, 9/9) | 0.083 (0.32, 3/9) | 0.290 (1.12, 9/9) | 0.191 (0.73, 7/9) | 0.025 (0.10, 1/9) | 0.266 (1.02, 9/9) |
| down1 | 0.276 (1.06, 9/9) | 0.249 (0.96, 8/9) | 0.022 (0.08, 1/9) | 0.307 (1.18, 9/9) | 0.073 (0.28, 3/9) | 0.049 (0.19, 2/9) | 0.242 (0.93, 8/9) |
| down2 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.188 (0.72, 5/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.147 (0.57, 5/9) |
| down4 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| down6 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| tilt0.5 | 0.254 (0.98, 9/9) | 0.229 (0.88, 8/9) | 0.258 (0.99, 9/9) | 0.281 (1.08, 9/9) | 0.109 (0.42, 4/9) | 0.000 (0.00, 0/9) | 0.258 (0.99, 9/9) |
| tilt1 | 0.168 (0.65, 6/9) | 0.000 (0.00, 0/9) | 0.192 (0.74, 7/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.249 (0.96, 9/9) |
| tilt2 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| tilt4 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| tilt6 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |

### L

| Floor | none | width | lean | crouch | width+lean | width+lean+crouch | lean+ORACLE |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| baseline floor | 0.248 (1.00, 9/9) | 0.000 (0.00, 0/9) | 0.244 (0.98, 8/9) | 0.023 (0.09, 1/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.220 (0.89, 8/9) |
| held-out (baseline floor) | 6/6 | 0/6 | 5/6 | 0/6 | 0/6 | 0/6 | 5/6 |
| mu0.8 | 0.222 (0.89, 8/9) | 0.000 (0.00, 0/9) | 0.241 (0.97, 9/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.247 (1.00, 9/9) |
| mu0.6 | 0.192 (0.77, 7/9) | 0.000 (0.00, 0/9) | 0.188 (0.76, 7/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.083 (0.34, 3/9) |
| mu0.5 | 0.137 (0.55, 5/9) | 0.000 (0.00, 0/9) | 0.159 (0.64, 6/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.053 (0.21, 2/9) |
| mu0.4 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.081 (0.33, 3/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.054 (0.22, 2/9) |
| mu0.3 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.056 (0.22, 2/9) | 0.023 (0.09, 1/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| up0.5 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.029 (0.12, 1/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| up1 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| up2 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| up4 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| up6 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| down0.5 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.193 (0.78, 8/9) | 0.124 (0.50, 5/9) | 0.027 (0.11, 1/9) | 0.000 (0.00, 0/9) | 0.239 (0.96, 9/9) |
| down1 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.193 (0.78, 8/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.243 (0.98, 9/9) |
| down2 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.038 (0.15, 1/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.137 (0.55, 5/9) |
| down4 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| down6 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| tilt0.5 | 0.030 (0.12, 1/9) | 0.000 (0.00, 0/9) | 0.174 (0.70, 6/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.146 (0.59, 5/9) |
| tilt1 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| tilt2 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| tilt4 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| tilt6 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |

### HD-S

| Floor | none | width | lean | crouch | width+lean | width+lean+crouch | lean+ORACLE |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| baseline floor | 0.406 (1.00, 9/9) | 0.090 (0.22, 2/9) | 0.360 (0.89, 8/9) | 0.000 (0.00, 0/9) | 0.044 (0.11, 1/9) | 0.000 (0.00, 0/9) | 0.403 (0.99, 9/9) |
| held-out (baseline floor) | 6/6 | 0/6 | 5/6 | 0/6 | 1/6 | 1/6 | 5/6 |
| mu0.8 | 0.272 (0.67, 6/9) | 0.000 (0.00, 0/9) | 0.314 (0.77, 7/9) | 0.000 (0.00, 0/9) | 0.044 (0.11, 1/9) | 0.045 (0.11, 1/9) | 0.360 (0.89, 8/9) |
| mu0.6 | 0.322 (0.79, 7/9) | 0.000 (0.00, 0/9) | 0.136 (0.33, 3/9) | 0.045 (0.11, 1/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.182 (0.45, 4/9) |
| mu0.5 | 0.046 (0.11, 1/9) | 0.000 (0.00, 0/9) | 0.093 (0.23, 2/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.090 (0.22, 2/9) |
| mu0.4 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| mu0.3 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| up0.5 | 0.045 (0.11, 1/9) | 0.000 (0.00, 0/9) | 0.328 (0.81, 7/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.184 (0.46, 4/9) | 0.277 (0.68, 6/9) |
| up1 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.143 (0.35, 3/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.093 (0.23, 2/9) |
| up2 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| up4 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| up6 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| down0.5 | 0.405 (1.00, 9/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.320 (0.79, 7/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.307 (0.76, 7/9) |
| down1 | 0.136 (0.34, 3/9) | 0.000 (0.00, 0/9) | 0.041 (0.10, 1/9) | 0.412 (1.01, 9/9) | 0.000 (0.00, 0/9) | 0.037 (0.09, 1/9) | 0.305 (0.75, 7/9) |
| down2 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.242 (0.60, 6/9) |
| down4 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| down6 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| tilt0.5 | 0.360 (0.89, 8/9) | 0.000 (0.00, 0/9) | 0.312 (0.77, 7/9) | 0.272 (0.67, 6/9) | 0.000 (0.00, 0/9) | 0.044 (0.11, 1/9) | 0.179 (0.44, 4/9) |
| tilt1 | 0.224 (0.55, 5/9) | 0.000 (0.00, 0/9) | 0.268 (0.66, 6/9) | 0.090 (0.22, 2/9) | 0.000 (0.00, 0/9) | 0.088 (0.22, 2/9) | 0.134 (0.33, 3/9) |
| tilt2 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| tilt4 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| tilt6 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |

### S

| Floor | none | width | lean | crouch | width+lean | width+lean+crouch | lean+ORACLE |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| baseline floor | 0.409 (1.00, 9/9) | 0.170 (0.42, 4/9) | 0.395 (0.97, 9/9) | 0.392 (0.96, 9/9) | 0.378 (0.92, 9/9) | 0.181 (0.44, 5/9) | 0.391 (0.96, 9/9) |
| held-out (baseline floor) | 6/6 | 5/6 | 6/6 | 6/6 | 2/6 | 2/6 | 6/6 |
| mu0.8 | 0.408 (1.00, 9/9) | 0.080 (0.20, 2/9) | 0.395 (0.97, 9/9) | 0.382 (0.93, 9/9) | 0.291 (0.71, 7/9) | 0.034 (0.08, 1/9) | 0.395 (0.96, 9/9) |
| mu0.6 | 0.396 (0.97, 9/9) | 0.085 (0.21, 2/9) | 0.392 (0.96, 9/9) | 0.391 (0.96, 9/9) | 0.081 (0.20, 2/9) | 0.032 (0.08, 1/9) | 0.389 (0.95, 9/9) |
| mu0.5 | 0.400 (0.98, 9/9) | 0.084 (0.20, 2/9) | 0.338 (0.83, 8/9) | 0.378 (0.92, 9/9) | 0.039 (0.10, 1/9) | 0.035 (0.09, 1/9) | 0.389 (0.95, 9/9) |
| mu0.4 | 0.255 (0.62, 6/9) | 0.000 (0.00, 0/9) | 0.335 (0.82, 8/9) | 0.378 (0.93, 9/9) | 0.039 (0.10, 1/9) | 0.101 (0.25, 3/9) | 0.217 (0.53, 5/9) |
| mu0.3 | 0.124 (0.30, 3/9) | 0.039 (0.10, 1/9) | 0.203 (0.50, 5/9) | 0.372 (0.91, 9/9) | 0.000 (0.00, 0/9) | 0.035 (0.09, 1/9) | 0.081 (0.20, 2/9) |
| up0.5 | 0.380 (0.93, 9/9) | 0.000 (0.00, 0/9) | 0.046 (0.11, 1/9) | 0.259 (0.64, 7/9) | 0.042 (0.10, 1/9) | 0.000 (0.00, 0/9) | 0.184 (0.45, 4/9) |
| up1 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.038 (0.09, 1/9) | 0.000 (0.00, 0/9) | 0.043 (0.11, 1/9) |
| up2 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| up4 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| up6 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| down0.5 | 0.140 (0.34, 3/9) | 0.224 (0.55, 5/9) | 0.333 (0.81, 9/9) | 0.374 (0.92, 8/9) | 0.208 (0.51, 6/9) | 0.138 (0.34, 4/9) | 0.357 (0.87, 9/9) |
| down1 | 0.047 (0.12, 1/9) | 0.000 (0.00, 0/9) | 0.157 (0.38, 5/9) | 0.193 (0.47, 4/9) | 0.145 (0.35, 5/9) | 0.126 (0.31, 4/9) | 0.258 (0.63, 7/9) |
| down2 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| down4 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| down6 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| tilt0.5 | 0.406 (0.99, 9/9) | 0.355 (0.87, 8/9) | 0.388 (0.95, 9/9) | 0.349 (0.85, 8/9) | 0.391 (0.96, 9/9) | 0.221 (0.54, 6/9) | 0.395 (0.97, 9/9) |
| tilt1 | 0.348 (0.85, 8/9) | 0.309 (0.76, 7/9) | 0.375 (0.92, 9/9) | 0.386 (0.94, 9/9) | 0.343 (0.84, 8/9) | 0.151 (0.37, 4/9) | 0.335 (0.82, 8/9) |
| tilt2 | 0.339 (0.83, 8/9) | 0.000 (0.00, 0/9) | 0.231 (0.57, 6/9) | 0.163 (0.40, 4/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.246 (0.60, 6/9) |
| tilt4 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |
| tilt6 | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) | 0.000 (0.00, 0/9) |

### Graceful or cliff, and overfitting flags, before and after

| Size | Fix | Friction (slick) | Uphill | Downhill | Lateral tilt | Levels below 50 % (of 20) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| HD-M | none | graceful (first < 50 %: -) | cliff (first < 50 %: up0.5) | cliff (first < 50 %: down2) | cliff (first < 50 %: tilt2) | 11 |
| HD-M | width | graceful (first < 50 %: -) | cliff (first < 50 %: up0.5) | cliff (first < 50 %: down2) | cliff (first < 50 %: tilt1) | 12 |
| HD-M | lean | cliff (first < 50 %: -) | cliff (first < 50 %: up2) | cliff (first < 50 %: down0.5) | cliff (first < 50 %: tilt2) | 11 |
| HD-M | crouch | graceful (first < 50 %: mu0.3) | cliff (first < 50 %: up0.5) | cliff (first < 50 %: down4) | cliff (first < 50 %: tilt1) | 12 |
| HD-M | width+lean | graceful (first < 50 %: -) | cliff (first < 50 %: up2) | cliff (first < 50 %: down1) | cliff (first < 50 %: tilt0.5) | 12 |
| HD-M | width+lean+crouch | cliff (first < 50 %: mu0.8) | cliff (first < 50 %: up0.5) | cliff (first < 50 %: down0.5) | cliff (first < 50 %: tilt0.5) | 18 |
| HD-M | lean+ORACLE | graceful (first < 50 %: -) | cliff (first < 50 %: up2) | cliff (first < 50 %: down4) | cliff (first < 50 %: tilt2) | 8 |
| L | none | cliff (first < 50 %: mu0.4) | cliff (first < 50 %: up0.5) | cliff (first < 50 %: down0.5) | cliff (first < 50 %: tilt0.5) | 17 |
| L | width | cliff (first < 50 %: mu0.8) | cliff (first < 50 %: up0.5) | cliff (first < 50 %: down0.5) | cliff (first < 50 %: tilt0.5) | 20 |
| L | lean | cliff (first < 50 %: mu0.4) | cliff (first < 50 %: up0.5) | cliff (first < 50 %: down2) | cliff (first < 50 %: tilt1) | 14 |
| L | crouch | cliff (first < 50 %: mu0.8) | cliff (first < 50 %: up0.5) | cliff (first < 50 %: down1) | cliff (first < 50 %: tilt0.5) | 19 |
| L | width+lean | cliff (first < 50 %: mu0.8) | cliff (first < 50 %: up0.5) | cliff (first < 50 %: down0.5) | cliff (first < 50 %: tilt0.5) | 20 |
| L | width+lean+crouch | cliff (first < 50 %: mu0.8) | cliff (first < 50 %: up0.5) | cliff (first < 50 %: down0.5) | cliff (first < 50 %: tilt0.5) | 20 |
| L | lean+ORACLE | cliff (first < 50 %: mu0.6) | cliff (first < 50 %: up0.5) | cliff (first < 50 %: down4) | cliff (first < 50 %: tilt1) | 15 |
| HD-S | none | cliff (first < 50 %: mu0.5) | cliff (first < 50 %: up0.5) | cliff (first < 50 %: down1) | cliff (first < 50 %: tilt2) | 15 |
| HD-S | width | cliff (first < 50 %: mu0.8) | cliff (first < 50 %: up0.5) | cliff (first < 50 %: down0.5) | cliff (first < 50 %: tilt0.5) | 20 |
| HD-S | lean | cliff (first < 50 %: mu0.6) | cliff (first < 50 %: up1) | cliff (first < 50 %: down0.5) | cliff (first < 50 %: tilt2) | 16 |
| HD-S | crouch | cliff (first < 50 %: mu0.8) | cliff (first < 50 %: up0.5) | cliff (first < 50 %: down2) | cliff (first < 50 %: tilt1) | 17 |
| HD-S | width+lean | cliff (first < 50 %: mu0.8) | cliff (first < 50 %: up0.5) | cliff (first < 50 %: down0.5) | cliff (first < 50 %: tilt0.5) | 20 |
| HD-S | width+lean+crouch | cliff (first < 50 %: mu0.8) | cliff (first < 50 %: up0.5) | cliff (first < 50 %: down0.5) | cliff (first < 50 %: tilt0.5) | 20 |
| HD-S | lean+ORACLE | cliff (first < 50 %: mu0.6) | cliff (first < 50 %: up1) | cliff (first < 50 %: down4) | cliff (first < 50 %: tilt0.5) | 15 |
| S | none | cliff (first < 50 %: mu0.3) | cliff (first < 50 %: up1) | cliff (first < 50 %: down0.5) | cliff (first < 50 %: tilt4) | 12 |
| S | width | cliff (first < 50 %: mu0.8) | cliff (first < 50 %: up0.5) | cliff (first < 50 %: down1) | cliff (first < 50 %: tilt2) | 17 |
| S | lean | graceful (first < 50 %: mu0.3) | cliff (first < 50 %: up0.5) | cliff (first < 50 %: down1) | cliff (first < 50 %: tilt4) | 12 |
| S | crouch | graceful (first < 50 %: -) | cliff (first < 50 %: up1) | cliff (first < 50 %: down1) | cliff (first < 50 %: tilt2) | 11 |
| S | width+lean | cliff (first < 50 %: mu0.6) | cliff (first < 50 %: up0.5) | cliff (first < 50 %: down1) | cliff (first < 50 %: tilt2) | 16 |
| S | width+lean+crouch | cliff (first < 50 %: mu0.8) | cliff (first < 50 %: up0.5) | cliff (first < 50 %: down0.5) | cliff (first < 50 %: tilt1) | 19 |
| S | lean+ORACLE | cliff (first < 50 %: mu0.3) | cliff (first < 50 %: up0.5) | cliff (first < 50 %: down2) | cliff (first < 50 %: tilt4) | 11 |

### Sizes that still fall at 0.5° or 1° after the fixes

Runs passed out of 9 at the 0.5° and 1° levels. A size is **FLAGGED** under a fix if any of these six levels has a run that fails. Every size is flagged under every fix.

| Size | Fix | up0.5 | up1 | down0.5 | down1 | tilt0.5 | tilt1 | Flag |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| HD-M | none | 0/9 | 0/9 | 8/9 | 9/9 | 9/9 | 6/9 | **FLAGGED: still falls** |
| HD-M | width | 0/9 | 0/9 | 9/9 | 8/9 | 8/9 | 0/9 | **FLAGGED: still falls** |
| HD-M | lean | 9/9 | 7/9 | 3/9 | 1/9 | 9/9 | 7/9 | **FLAGGED: still falls** |
| HD-M | crouch | 0/9 | 0/9 | 9/9 | 9/9 | 9/9 | 0/9 | **FLAGGED: still falls** |
| HD-M | width+lean | 9/9 | 6/9 | 7/9 | 3/9 | 4/9 | 0/9 | **FLAGGED: still falls** |
| HD-M | width+lean+crouch | 0/9 | 0/9 | 1/9 | 2/9 | 0/9 | 0/9 | **FLAGGED: still falls** |
| HD-M | lean+ORACLE | 7/9 | 7/9 | 9/9 | 8/9 | 9/9 | 9/9 | **FLAGGED: still falls** |
| L | none | 0/9 | 0/9 | 0/9 | 0/9 | 1/9 | 0/9 | **FLAGGED: still falls** |
| L | width | 0/9 | 0/9 | 0/9 | 0/9 | 0/9 | 0/9 | **FLAGGED: still falls** |
| L | lean | 1/9 | 0/9 | 8/9 | 8/9 | 6/9 | 0/9 | **FLAGGED: still falls** |
| L | crouch | 0/9 | 0/9 | 5/9 | 0/9 | 0/9 | 0/9 | **FLAGGED: still falls** |
| L | width+lean | 0/9 | 0/9 | 1/9 | 0/9 | 0/9 | 0/9 | **FLAGGED: still falls** |
| L | width+lean+crouch | 0/9 | 0/9 | 0/9 | 0/9 | 0/9 | 0/9 | **FLAGGED: still falls** |
| L | lean+ORACLE | 0/9 | 0/9 | 9/9 | 9/9 | 5/9 | 0/9 | **FLAGGED: still falls** |
| HD-S | none | 1/9 | 0/9 | 9/9 | 3/9 | 8/9 | 5/9 | **FLAGGED: still falls** |
| HD-S | width | 0/9 | 0/9 | 0/9 | 0/9 | 0/9 | 0/9 | **FLAGGED: still falls** |
| HD-S | lean | 7/9 | 3/9 | 0/9 | 1/9 | 7/9 | 6/9 | **FLAGGED: still falls** |
| HD-S | crouch | 0/9 | 0/9 | 7/9 | 9/9 | 6/9 | 2/9 | **FLAGGED: still falls** |
| HD-S | width+lean | 0/9 | 0/9 | 0/9 | 0/9 | 0/9 | 0/9 | **FLAGGED: still falls** |
| HD-S | width+lean+crouch | 4/9 | 0/9 | 0/9 | 1/9 | 1/9 | 2/9 | **FLAGGED: still falls** |
| HD-S | lean+ORACLE | 6/9 | 2/9 | 7/9 | 7/9 | 4/9 | 3/9 | **FLAGGED: still falls** |
| S | none | 9/9 | 0/9 | 3/9 | 1/9 | 9/9 | 8/9 | **FLAGGED: still falls** |
| S | width | 0/9 | 0/9 | 5/9 | 0/9 | 8/9 | 7/9 | **FLAGGED: still falls** |
| S | lean | 1/9 | 0/9 | 9/9 | 5/9 | 9/9 | 9/9 | **FLAGGED: still falls** |
| S | crouch | 7/9 | 0/9 | 8/9 | 4/9 | 8/9 | 9/9 | **FLAGGED: still falls** |
| S | width+lean | 1/9 | 1/9 | 6/9 | 5/9 | 9/9 | 8/9 | **FLAGGED: still falls** |
| S | width+lean+crouch | 0/9 | 0/9 | 4/9 | 4/9 | 6/9 | 4/9 | **FLAGGED: still falls** |
| S | lean+ORACLE | 4/9 | 1/9 | 9/9 | 7/9 | 9/9 | 8/9 | **FLAGGED: still falls** |

Every failed run at these levels is a fall, except one clearance failure (HD-M, lean, 1° uphill). With the true slope fed to the lean (`lean+ORACLE`, diagnostic only), HD-M falls on 5 of the 54 runs at these levels against 17 with the measured estimate, while L still falls on every 0.5° and 1° uphill run. The estimate error explains part of the gap, not all of it.

## 6. Caveats

- These are sim ESTIMATES from one MuJoCo model per size. The slope is an inclined infinite plane: no ramp start or end, and no step edge.
- The walks of record sit at a narrow operating point. The torque-aware layer clips on 60–74 % of control steps (pass 7), so any added load (a slope component of gravity, a lower crouch) has little margin. Small parameter changes flip seed-0 outcomes in both directions, which is why the fix values were not tuned per size.
- The fixes were added on top of the pass-7 timing without re-searching it. A search with the fixes and the unseen floors inside the loop is the next step and may do better than these add-ons. It could be folded into walk pass 8, which Craig approved at 1:12 PM PT and which runs as a separate job; this test is not that pass.
- The gravity estimate is accelerometer-style in the sim: a finite-difference pelvis acceleration with white noise, expressed in the floor frame through the true pelvis attitude. A real IMU adds bias and fusion error (the BNO085 game rotation vector datasheet gives 1.5° static, which is larger than the 0.5–1° slopes).

## 7. Open items

- OPEN_FLAGS B22 (this test): every size is an overfitting risk on slopes and tilts; the fixes do not remove it; a robust re-search is needed.
- E79 (3-DOF ankle actuator) still decides what ankle-roll torque and speed the real robot has.
- For the fabricator: none from this test.
