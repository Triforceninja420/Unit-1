# STABILIZER_IN_GAIT.md — does turning the stabilizer on during the steps help? (OPEN_FLAGS B23 h)

*Jade, Dec 11 2026 (PT). Brief: Craig 4:26 PM PT. Start: the pass-8 variant-A walks of record (`docs/sim/WALK_MODE_PASS8.md`, `sim/mujoco/results/walk_mode_pass8_results.json`). Code: `sim/mujoco/stab_gait_search.py` (search), `sim/mujoco/eval_sets10.py` (new frozen floor set). Results: `sim/mujoco/results/stabilizer_in_gait.json` (every candidate and every run). **Every number is a MuJoCo sim ESTIMATE on the default serial-ankle model, not a measurement.** No approved spec changed.*

## 1. Summary

- **Result: no in-gait gain was kept.** Giving the stabilizer any real gain during the steps (`stab_gait` ≥ 0.15) makes the level walk fall at S, M, L and HD, and drops HD-S and HD-M walks or floors. The pass-8 picks (`stab_gait` = 0) stay the walks of record at all six sizes.
- The only candidates that match a baseline are tiny gains (0.03–0.075), and they do not clear the keep rule: HD-M at 0.075 ties the baseline on passes (19/19 walks + 7/11 floors, both 26/30) with a slightly higher speed; HD-S at 0.03 gains two floors (7/11 vs 5/11) but loses one level walk (16/19 vs 17/19). Neither is a pick.
- **The in-gait loop is not the missing piece on this model.** Falls with `stab_gait` ≥ 0.15 are fast backward / sideways falls (end tilt 23–36° in the seed-0 checks) with the torque-aware layer clipping on 76–88 % of control steps, against 46–56 % in the baseline walks. Zeroing the integral gain does not stop them (section 5).
- **Re-check on the parallel-ankle (RSU) model** once its `sim/mujoco/build_model.py` option lands: this search used the default serial model, whose ankle roll torque is far below the J6248P parallel ankle's. The result may change when the ankle can really push.

## 2. Data hygiene (Craig's standing rule)

- **Tuned on practice only:** the 19 level walks of `eval_sets8.selection_sets()` (ROBUST + TUNE, 3 s stand after the last step) and the 11 FLOOR_TUNE practice floors (seed 0). N = 30 episodes per candidate, one run each, no trimming, no screening.
- **Never run:** HOLD, FRESH, FLOOR_EVAL (already spent by val8b), FLOOR_EVAL9 and the new FLOOR_EVAL10.
- **FLOOR_EVAL10 was frozen and committed before any search ran** (commit 20554f8, 4:31 PM PT; test and DECISIONS entry in 123b6fa): 32 unseen floors drawn from seed 20261215 (level friction mu 0.32–0.58, uphill, downhill, left and right tilt 0.3–1.4°, diagonal pitch + tilt, diagonal + low friction; walk seeds 300–399). File `sim/mujoco/results/floor_eval10.json`, 6,321 bytes, **sha256 2167a28fa986d0f0badc72422f4073286882eda2024052e119e1ff44c63c509a**. It is reserved for one one-shot validation, when Craig asks.
- **Rule:** the pass-8 strict rule per run: no fall, end tilt ≤ 10°, ≥ 20 mm clearance, 3 s stand. **Keep rule:** level walks passing ≥ baseline, total practice passes > baseline, and minimum level-walk speed ≥ 95 % of the baseline's.

## 3. What was searched

`stab_gait` multiplies the stabilizer's ankle, hip and integral gains from the first swing to the last (full gain in the stand before and after; ramped over `stab_ramp` s). Pass-8 picks have 0 at all six sizes' variant A. Everything else in each pick stays as it was.

- Stage 1: `stab_gait` 0.15 / 0.3 / 0.5 / 1.0 at the pick's ramp, all six sizes.
- Stage 2: the best stage-1 gain at ramp 0.15, and `stab_gait` 0.075.
- Stage 3: `stab_gait` 0.03 / 0.05.
- 9 candidates per size (the baseline and 8), 54 candidates, 1,620 walks. The ankle / hip gain shape (`stab_k_ank`, `stab_k_hip`, limits) was not searched: the pick's values are kept, because the failure appears at the lowest gains before any shape matters (section 5). The planned 6-value first grid was cut to 4 values when the box was overloaded.

## 4. Results per size (sim ESTIMATES; N = 19 level walks + 11 practice floors)

| Size | Before: walks / floors (of 19 / 11) | Highest-total in-gait candidate | After: walks / floors | Kept? |
| :--- | :--- | :--- | :--- | :--- |
| S | 19/19 + 9/11 = 28/30 | stab_gait 0.03 (ramp 0.30) | 0/19 + 0/11 = 0/30 | no |
| HD-S | 17/19 + 5/11 = 22/30 | stab_gait 0.03 (ramp 0.55) | 16/19 + 7/11 = 23/30 | no |
| M | 19/19 + 5/11 = 24/30 | stab_gait 0.03 (ramp 0.30) | 17/19 + 7/11 = 24/30 | no |
| HD-M | 19/19 + 7/11 = 26/30 | stab_gait 0.075 (ramp 0.62) | 19/19 + 7/11 = 26/30 | no |
| L | 17/19 + 3/11 = 20/30 | stab_gait 0.03 (ramp 0.55) | 2/19 + 0/11 = 2/30 | no |
| HD | 19/19 + 8/11 = 27/30 | stab_gait 0.075 (ramp 0.80) | 17/19 + 8/11 = 25/30 | no |

Baseline failures (practice episodes the pass-8 pick already fails):

- **S:** f:mu0.35, f:up1.5
- **HD-S:** f:down1.5, f:mu0.35, f:mu0.45, f:tilt1.5, f:up0.75, f:up1.5, w:friction_x0.7, w:seed10_mass_+2pct_friction_x0.75
- **M:** f:down0.75, f:down1.5, f:tilt1.5, f:up0.25, f:up0.75, f:up1.5
- **HD-M:** f:tilt0.75, f:tilt1.5, f:up0.75, f:up1.5
- **L:** f:down0.75, f:down1.5, f:mu0.35, f:mu0.45, f:tilt0.75, f:tilt1.5, f:up0.75, f:up1.5, w:friction_x0.65, w:seed10_mass_+2pct_friction_x0.75
- **HD:** f:tilt0.75, f:tilt1.5, f:up1.5

All candidates:

**S** (baseline ramp 0.30)

| stab_gait | ramp | level walks /19 | practice floors /11 | total /30 | min level-walk speed (m/s) | mean speed of passing walks (m/s) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0 (pick) | 0.30 | 19/19 | 9/11 | 28/30 | 0.403 | 0.415 |
| 0.03 | 0.30 | 0/19 | 0/11 | 0/30 | — (a walk failed) | — |
| 0.05 | 0.30 | 0/19 | 0/11 | 0/30 | — (a walk failed) | — |
| 0.075 | 0.30 | 0/19 | 0/11 | 0/30 | — (a walk failed) | — |
| 0.15 | 0.15 | 0/19 | 0/11 | 0/30 | — (a walk failed) | — |
| 0.15 | 0.30 | 0/19 | 0/11 | 0/30 | — (a walk failed) | — |
| 0.3 | 0.30 | 0/19 | 0/11 | 0/30 | — (a walk failed) | — |
| 0.5 | 0.30 | 0/19 | 0/11 | 0/30 | — (a walk failed) | — |
| 1.0 | 0.30 | 0/19 | 0/11 | 0/30 | — (a walk failed) | — |

**HD-S** (baseline ramp 0.55)

| stab_gait | ramp | level walks /19 | practice floors /11 | total /30 | min level-walk speed (m/s) | mean speed of passing walks (m/s) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0 (pick) | 0.55 | 17/19 | 5/11 | 22/30 | — (a walk failed) | 0.406 |
| 0.03 | 0.55 | 16/19 | 7/11 | 23/30 | — (a walk failed) | 0.403 |
| 0.05 | 0.55 | 15/19 | 7/11 | 22/30 | — (a walk failed) | 0.405 |
| 0.075 | 0.55 | 17/19 | 5/11 | 22/30 | — (a walk failed) | 0.406 |
| 0.15 | 0.15 | 17/19 | 3/11 | 20/30 | — (a walk failed) | 0.406 |
| 0.15 | 0.55 | 13/19 | 3/11 | 16/30 | — (a walk failed) | 0.407 |
| 0.3 | 0.55 | 10/19 | 2/11 | 12/30 | — (a walk failed) | 0.407 |
| 0.5 | 0.55 | 8/19 | 3/11 | 11/30 | — (a walk failed) | 0.404 |
| 1.0 | 0.55 | 0/19 | 0/11 | 0/30 | — (a walk failed) | — |

**M** (baseline ramp 0.30)

| stab_gait | ramp | level walks /19 | practice floors /11 | total /30 | min level-walk speed (m/s) | mean speed of passing walks (m/s) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0 (pick) | 0.30 | 19/19 | 5/11 | 24/30 | 0.344 | 0.367 |
| 0.03 | 0.30 | 17/19 | 7/11 | 24/30 | — (a walk failed) | 0.377 |
| 0.05 | 0.30 | 15/19 | 5/11 | 20/30 | — (a walk failed) | 0.383 |
| 0.075 | 0.30 | 12/19 | 4/11 | 16/30 | — (a walk failed) | 0.391 |
| 0.15 | 0.15 | 2/19 | 0/11 | 2/30 | — (a walk failed) | 0.379 |
| 0.15 | 0.30 | 3/19 | 4/11 | 7/30 | — (a walk failed) | 0.378 |
| 0.3 | 0.30 | 0/19 | 0/11 | 0/30 | — (a walk failed) | — |
| 0.5 | 0.30 | 0/19 | 0/11 | 0/30 | — (a walk failed) | — |
| 1.0 | 0.30 | 0/19 | 0/11 | 0/30 | — (a walk failed) | — |

**HD-M** (baseline ramp 0.62)

| stab_gait | ramp | level walks /19 | practice floors /11 | total /30 | min level-walk speed (m/s) | mean speed of passing walks (m/s) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0 (pick) | 0.62 | 19/19 | 7/11 | 26/30 | 0.251 | 0.258 |
| 0.03 | 0.62 | 19/19 | 6/11 | 25/30 | 0.244 | 0.268 |
| 0.05 | 0.62 | 19/19 | 6/11 | 25/30 | 0.252 | 0.270 |
| 0.075 | 0.62 | 19/19 | 7/11 | 26/30 | 0.257 | 0.276 |
| 0.15 | 0.15 | 16/19 | 6/11 | 22/30 | — (a walk failed) | 0.289 |
| 0.15 | 0.62 | 19/19 | 6/11 | 25/30 | 0.249 | 0.284 |
| 0.3 | 0.62 | 10/19 | 2/11 | 12/30 | — (a walk failed) | 0.278 |
| 0.5 | 0.62 | 5/19 | 0/11 | 5/30 | — (a walk failed) | 0.292 |
| 1.0 | 0.62 | 0/19 | 0/11 | 0/30 | — (a walk failed) | — |

**L** (baseline ramp 0.55)

| stab_gait | ramp | level walks /19 | practice floors /11 | total /30 | min level-walk speed (m/s) | mean speed of passing walks (m/s) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0 (pick) | 0.55 | 17/19 | 3/11 | 20/30 | — (a walk failed) | 0.252 |
| 0.03 | 0.55 | 2/19 | 0/11 | 2/30 | — (a walk failed) | 0.267 |
| 0.05 | 0.55 | 0/19 | 0/11 | 0/30 | — (a walk failed) | — |
| 0.075 | 0.55 | 0/19 | 0/11 | 0/30 | — (a walk failed) | — |
| 0.15 | 0.15 | 0/19 | 0/11 | 0/30 | — (a walk failed) | — |
| 0.15 | 0.55 | 0/19 | 0/11 | 0/30 | — (a walk failed) | — |
| 0.3 | 0.55 | 0/19 | 0/11 | 0/30 | — (a walk failed) | — |
| 0.5 | 0.55 | 0/19 | 0/11 | 0/30 | — (a walk failed) | — |
| 1.0 | 0.55 | 0/19 | 0/11 | 0/30 | — (a walk failed) | — |

**HD** (baseline ramp 0.80)

| stab_gait | ramp | level walks /19 | practice floors /11 | total /30 | min level-walk speed (m/s) | mean speed of passing walks (m/s) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0 (pick) | 0.80 | 19/19 | 8/11 | 27/30 | 0.163 | 0.191 |
| 0.03 | 0.80 | 17/19 | 7/11 | 24/30 | — (a walk failed) | 0.203 |
| 0.05 | 0.80 | 16/19 | 8/11 | 24/30 | — (a walk failed) | 0.208 |
| 0.075 | 0.80 | 17/19 | 8/11 | 25/30 | — (a walk failed) | 0.213 |
| 0.15 | 0.15 | 1/19 | 0/11 | 1/30 | — (a walk failed) | 0.230 |
| 0.15 | 0.80 | 0/19 | 1/11 | 1/30 | — (a walk failed) | — |
| 0.3 | 0.80 | 0/19 | 0/11 | 0/30 | — (a walk failed) | — |
| 0.5 | 0.80 | 0/19 | 0/11 | 0/30 | — (a walk failed) | — |
| 1.0 | 0.80 | 0/19 | 0/11 | 0/30 | — (a walk failed) | — |

Reading the table:

- **S, L, HD:** every gain from 0.15 up is 0/19 walks (HD at 0.15: 0/19 walks, 1/11 floors). At 0.03–0.075, S is still 0/19 and L is 2/19 or 0/19. HD at 0.03–0.075 keeps 16–17/19 walks and 7–8/11 floors, still below the baseline's 19/19 + 8/11.
- **M:** 17/19 walks at 0.03, 12/19 at 0.075; a floor gain (7/11 vs 5/11) does not pay for two lost level walks.
- **HD-S:** 0.03 and 0.05 gain two floors (7/11 vs 5/11) but lose 1–2 walks; the baseline already fails two level walks (friction x0.7 and the mixed run).
- **HD-M:** the only size that tolerates a small in-gait gain (0.03, 0.05, 0.075 and 0.15 all keep 19/19 walks); floors stay at 6–7/11 and the mean walking speed of the passing walks rises from 0.258 to 0.276 m/s at 0.075 (+7 %). This is a tie on passes, not an improvement under the keep rule.

## 5. Why it fails (diagnosis, not proof)

- The failing walks fall backward or sideways during the gait: end tilt 23–36° in the seed-0 checks and the torque-aware layer clips on 76–88 % of control steps (baseline 46–56 %). The pass-8 picks leave the gait to the pass-7 controller (which already has its own CoM admittance); the extra ankle and hip offsets from the stabilizer appear to fight it while the stance leg is already near its torque and speed limits (B23 e). This is a hypothesis; no ablation of the pass-7 admittance was run.
- **Integral gain ruled out (seed-0 check, S and L):** with `stab_ki` = 0 the 0.15 gain still falls (S end tilt 34.0°, L 28.3°; with the pick's `stab_ki` 31.2° and 28.8°); with gain 0 it holds either way. So the proportional ankle / hip terms are what break the gait.
- **The model assumption to check:** the sim's ankle roll torque is much lower than the approved J6248P parallel ankle's. Re-run this search on the RSU model once its option lands in `sim/mujoco/build_model.py` (another job is adding it; this job used the default serial model and did not edit `sim/mujoco/build_model.py`).

## 6. Recommended settings

- **Keep every pass-8 variant-A pick unchanged: `stab_gait` = 0 at all six sizes** (S, HD-S, M, HD-M, L, HD).
- Do **not** turn on in-gait stabilizer gain at S, M, L or HD on this model.
- HD-M `stab_gait` 0.075 is a harmless optional setting (ties passes, +7 % mean speed); not adopted under the keep rule.

## 7. Open items

- Re-check on the RSU (parallel-ankle) model (OPEN_FLAGS B23 h). Note E89 (commit 60081e4): with the pass-8 picks unchanged the RSU model falls in every practice stand run at all six sizes (0 of 19), so the RSU-specific practice-only tuning pass has to come first; the in-gait gain should be searched inside that pass, not on the current picks.
- A different in-gait scheme (ankle torque feed-forward in single support, roll-only gain, or gain only in the double-support window) was not searched; this note covers the single `stab_gait` schedule and its ramp.
- The search script needs the pass-8 walk runner chain (walk8, w3, w4 and stack, no repo path), which are still Jade's work files and not in the repo (B23 f stays open for them).
- Uphill 1° and 1.2–1.4 m/s walking work were not started (Craig's instruction).
