# WALK_MODE_PASS6.md — Walk pass 6: controller variation study (stride timing, hip–knee torque split, arm-swing coupling)

*Jade, Dec 11 2026 (PT). Baseline: the walk pass 5 full-skin walks of record at commit 93df410 (`retired/docs/sim/WALK_MODE_PASS5.md`): all six sizes, full silicone body, rated-torque servo model, torque-aware layer `sim/mujoco/torque5.py` on. Variant definitions: `sim/mujoco/walk_variation6.py` (tests `test/sim/test_walk_variation6.py`). Results: `sim/mujoco/results/walk_mode_pass6_results.json`. **Every number is a MuJoCo sim ESTIMATE; nothing is measured on hardware.** No hardware, motor or spec change.*

## 1. Summary

- **Stride timing moves the needle most; the other two families do not.** Timing gives a mean gain of +0.010 m/s over the six sizes, and is the only family with gains beyond noise: **S +0.044 m/s (+12.9 %)** with a 23 % shorter step period (0.381 m/s, 8/8 robust, held-out 6/6, up from 4/6), and **HD-M +0.011 m/s (+4.6 %)** with a 30 % longer step period (0.251 m/s, 8/8, held-out 5/6, up from 4/6). L +0.003 m/s with a trapezoidal swing is within noise.
- **Hip–knee torque split and arm-swing coupling:** no gain beyond noise (best +0.003 m/s at one size each). Most of their variants break 8/8 robust: only 10 % (split) and 6 % (arm) of the variant × size cases hold 8/8, against 20 % for timing.
- **The pass-5 walks sit on a narrow robust margin.** In a check run, even a 1 ms delay of the arm-swing reference knocked one of four robust runs over at HD-M; a ±10 % hip–knee split drops under 8/8 at four (s = 1.1) or five (s = 0.9) of six sizes, and a ±25 % arm-gain change drops under 8/8 at every size. A single-knob change on a tuned walk mostly costs robustness rather than buying speed.
- **Torque-limit activation** (share of control steps where the torque-aware layer clips at least one leg joint): baseline 61–73 % by size; the winning timing settings keep it about the same at S (60.7 %) and raise it at HD-M (64.5 → 72.8 %). The layer is active most of the time at every size: the walks run against the servo envelope.
- The pass-6 baseline rerun reproduces pass 5 exactly: S 0.337, HD-S 0.384, M 0.317, HD-M 0.240, L 0.228, HD 0.188 m/s, all 8/8.

## 2. Method

- **One family at a time against the baseline**, one knob per variant, no re-tuning of the other genes:
  - **Stride timing** (13 variants). Step period through the gait4 DCM offset b (T = ln(1 + L/b)/ω; b × 1.3 / 1.15 / 1.08 shortens the period, b × 0.93 / 0.87 / 0.77 lengthens it), the minimum period `t_min` (−0.01, −0.02 s), double support `t_ds` (+0.02, +0.04 s), and swing timing: the walker's landing phase `land_ph` 0.9 (from 0.99–1.0) and the swing profile `swing_shape` (minimum-jerk, trapezoidal 0.45).
  - **Hip–knee torque split** (8 variants). Split factor s: the hip-pitch servo P gain and the hip-pitch torque budget in the torque-aware layer (error clamp `ef`) × s, the knee's × 1/s, so the total sagittal demand is shared differently between hip and knee (s = 0.6, 0.8, 0.9, 1.1, 1.25, 1.6), plus two budget-only variants (s = 0.7, 1.4).
  - **Arm-swing coupling** (12 variants). Gain × 0, 0.5, 0.75, 1.25, 1.5, 2.0 of each walk's arm swing amplitude (9–12°), and phase lag 20, 45, 90, 180, 270 and 340° of the gait cycle against the legs (shoulder reference and its velocity feed-forward delayed together).
- **Robust test as in passes 3–5:** seed 0, the 8 robustness perturbations (seeds 1–4, knee ×0.99 / ×1.01, friction ×0.7, mass +3 %) and the 6 held-out perturbations (seeds 5 and 6, knee ×0.98 / ×1.02, friction ×0.6, mass +5 %); 14-step walks; a run counts only if it holds with ≥ 20 mm stage clearance. Speed is the steady CoM speed after the stride ramp, the minimum over the held runs.
- **Best setting per size and family:** the fastest variant that holds seed 0 and 8/8 robust; held-out is reported beside it. A size where no variant beats the baseline keeps the baseline (gain 0).
- **Limiter rate:** `torque5.activation()` (added in this pass) counts control steps where the layer clips at least one leg joint (rate limit, error clamp or governor), averaged over the held runs. Servo time at the torque–speed limit is listed as well.
- An identity check (split s = 1.0, arm gain × 1.0) reproduces the baseline exactly. A first arm-lag run dropped the walker's shoulder velocity feed-forward; it was fixed and all lag variants re-run.

## 3. Ranked summary (best setting per size; cells: m/s (change vs pass 5) · robust · limiter rate · setting)

| Rank | Variation family | S | HD-S | M | HD-M | L | HD | Mean gain vs pass 5 (m/s) | Sizes improved (> 0.002 m/s) | Robust share of variants |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | timing | 0.381 (+0.044, +12.9 %) · 8/8 · 60.7 % · `period_x0.77` | baseline kept: 0.384 (±0) · 8/8 · 73.0 % | baseline kept: 0.317 (±0) · 8/8 · 72.7 % | 0.251 (+0.011, +4.6 %) · 8/8 · 72.8 % · `period_x1.3` | 0.231 (+0.003, +1.4 %) · 8/8 · 71.2 % · `swing_trap0.45` | baseline kept: 0.188 (±0) · 8/8 · 65.3 % | +0.0097 | 3/6 | 20 % |
| 2 | split | baseline kept: 0.337 (±0) · 8/8 · 60.9 % | baseline kept: 0.384 (±0) · 8/8 · 73.0 % (no variant held 8/8) | baseline kept: 0.317 (±0) · 8/8 · 72.7 % (no variant held 8/8) | baseline kept: 0.240 (±0) · 8/8 · 64.5 % (no variant held 8/8) | baseline kept: 0.228 (±0) · 8/8 · 71.5 % (no variant held 8/8) | 0.191 (+0.003, +1.8 %) · 8/8 · 67.4 % · `s0.8` | +0.0006 | 1/6 | 10 % |
| 3 | arm | baseline kept: 0.337 (±0) · 8/8 · 60.9 % (no variant held 8/8) | baseline kept: 0.384 (±0) · 8/8 · 73.0 % | 0.320 (+0.003, +0.8 %) · 8/8 · 75.3 % · `lag90` | baseline kept: 0.240 (±0) · 8/8 · 64.5 % (no variant held 8/8) | baseline kept: 0.228 (±0) · 8/8 · 71.5 % (no variant held 8/8) | baseline kept: 0.188 (±0) · 8/8 · 65.3 % | +0.0004 | 1/6 | 6 % |

### 3.1 Baseline rerun (pass 5 walks of record)

| Size | Pass 5 m/s | Pass 6 baseline rerun m/s | Robust | Held-out | Limiter rate % | Busiest servo group at limit % | Tracking % |
|---|---|---|---|---|---|---|---|
| S | 0.337 | 0.337 | 8/8 | 4/6 | 60.9 | 16.1 | 114.1 |
| HD-S | 0.384 | 0.384 | 8/8 | 6/6 | 73.0 | 22.9 | 101.7 |
| M | 0.317 | 0.317 | 8/8 | 6/6 | 72.7 | 21.2 | 90.5 |
| HD-M | 0.240 | 0.240 | 8/8 | 4/6 | 64.5 | 27.2 | 69.6 |
| L | 0.228 | 0.228 | 8/8 | 4/6 | 71.5 | 31.6 | 68.1 |
| HD | 0.188 | 0.188 | 8/8 | 5/6 | 65.3 | 32.8 | 55.3 |

### 3.2 Best setting per size and family

| Size | Family | Best setting | m/s | vs pass 5 | Robust | Held-out | Limiter rate % |
|---|---|---|---|---|---|---|---|
| S | timing | `period_x0.77` | 0.381 | +0.044 (+12.9 %) | 8/8 | 6/6 | 60.7 |
| HD-S | timing | `tmin-0.01` | 0.384 | -0.001 (-0.1 %) | 8/8 | 6/6 | 73.0 |
| M | timing | `tmin-0.01` | 0.317 | +0.000 (+0.0 %) | 8/8 | 6/6 | 72.7 |
| HD-M | timing | `period_x1.3` | 0.251 | +0.011 (+4.6 %) | 8/8 | 5/6 | 72.8 |
| L | timing | `swing_trap0.45` | 0.231 | +0.003 (+1.4 %) | 8/8 | 4/6 | 71.2 |
| HD | timing | `tmin-0.01` | 0.183 | -0.005 (-2.7 %) | 8/8 | 5/6 | 65.5 |
| S | split | `s1.1` | 0.319 | -0.018 (-5.4 %) | 8/8 | 5/6 | 60.9 |
| HD-S | split | none held 8/8 | - | - | - | - | - |
| M | split | none held 8/8 | - | - | - | - | - |
| HD-M | split | none held 8/8 | - | - | - | - | - |
| L | split | none held 8/8 | - | - | - | - | - |
| HD | split | `s0.8` | 0.191 | +0.003 (+1.8 %) | 8/8 | 5/6 | 67.4 |
| S | arm | none held 8/8 | - | - | - | - | - |
| HD-S | arm | `gain0.5` | 0.384 | -0.000 (-0.1 %) | 8/8 | 5/6 | 73.5 |
| M | arm | `lag90` | 0.320 | +0.003 (+0.8 %) | 8/8 | 4/6 | 75.3 |
| HD-M | arm | none held 8/8 | - | - | - | - | - |
| L | arm | none held 8/8 | - | - | - | - | - |
| HD | arm | `lag340` | 0.145 | -0.043 (-22.6 %) | 8/8 | 6/6 | 65.3 |

## 4. Every variant (cells: min m/s over held runs · robust of 8 · limiter rate)

### 4.1 Stride timing

| Variant | S | HD-S | M | HD-M | L | HD |
|---|---|---|---|---|---|---|
| `period_x0.77` | 0.381 · 8/8 · 60.7 % | 0.359 · 4/8 · 69.5 % | 0.000 · 0/8 · - % | 0.207 · 8/8 · 64.7 % | 0.000 · 0/8 · - % | 0.162 · 8/8 · 66.4 % |
| `period_x1.3` | 0.000 · 0/8 · - % | 0.000 · 0/8 · - % | 0.292 · 3/8 · 77.5 % | 0.251 · 8/8 · 72.8 % | 0.000 · 0/8 · - % | 0.185 · 4/8 · 73.9 % |
| `period_short_tmin-0.02` | 0.388 · 7/8 · 58.5 % | 0.359 · 4/8 · 69.5 % | 0.000 · 0/8 · - % | 0.000 · 0/8 · - % | 0.000 · 0/8 · - % | 0.167 · 7/8 · 64.1 % |
| `ds+0.02` | 0.404 · 5/8 · 63.0 % | 0.343 · 2/8 · 72.3 % | 0.000 · 0/8 · - % | 0.203 · 7/8 · 64.6 % | 0.000 · 0/8 · - % | 0.176 · 0/8 · 78.0 % |
| `ds+0.04` | 0.362 · 2/8 · 64.4 % | 0.329 · 0/8 · 74.2 % | 0.000 · 0/8 · - % | 0.167 · 7/8 · 64.2 % | 0.000 · 0/8 · - % | 0.121 · 0/8 · 70.8 % |
| `land_ph0.9` | 0.328 · 8/8 · 60.8 % | 0.000 · 0/8 · - % | 0.249 · 7/8 · 71.3 % | 0.152 · 2/8 · 63.7 % | 0.000 · 0/8 · - % | 0.155 · 8/8 · 66.0 % |
| `swing_minjerk` | 0.329 · 4/8 · 61.3 % | 0.375 · 3/8 · 72.7 % | 0.307 · 8/8 · 71.8 % | 0.222 · 6/8 · 65.2 % | 0.231 · 8/8 · 71.0 % | 0.167 · 7/8 · 67.1 % |
| `swing_trap0.45` | 0.334 · 5/8 · 61.2 % | 0.382 · 6/8 · 73.1 % | 0.325 · 7/8 · 71.7 % | 0.236 · 8/8 · 65.7 % | 0.231 · 8/8 · 71.2 % | 0.173 · 8/8 · 65.7 % |
| `period_b0.87` | 0.342 · 5/8 · 62.4 % | 0.389 · 1/8 · 74.0 % | 0.315 · 6/8 · 74.9 % | 0.235 · 4/8 · 69.1 % | 0.212 · 4/8 · 73.7 % | 0.181 · 4/8 · 68.4 % |
| `period_b0.93` | 0.343 · 8/8 · 63.4 % | 0.386 · 3/8 · 73.8 % | 0.337 · 6/8 · 73.2 % | 0.238 · 8/8 · 68.5 % | 0.218 · 7/8 · 71.9 % | 0.181 · 7/8 · 68.3 % |
| `period_b1.08` | 0.381 · 8/8 · 60.7 % | 0.381 · 6/8 · 72.4 % | 0.303 · 7/8 · 74.1 % | 0.237 · 7/8 · 64.9 % | 0.237 · 3/8 · 71.3 % | 0.185 · 7/8 · 67.9 % |
| `period_b1.15` | 0.381 · 8/8 · 60.7 % | 0.372 · 6/8 · 71.7 % | 0.327 · 0/8 · 71.6 % | 0.224 · 6/8 · 62.7 % | 0.194 · 1/8 · 69.5 % | 0.162 · 8/8 · 66.4 % |
| `tmin-0.01` | 0.332 · 6/8 · 61.2 % | 0.384 · 8/8 · 73.0 % | 0.317 · 8/8 · 72.7 % | 0.243 · 5/8 · 69.4 % | 0.219 · 5/8 · 71.5 % | 0.183 · 8/8 · 65.5 % |

### 4.2 Hip–knee torque split

| Variant | S | HD-S | M | HD-M | L | HD |
|---|---|---|---|---|---|---|
| `s0.6` | 0.000 · 0/8 · - % | 0.000 · 0/8 · - % | 0.000 · 0/8 · - % | 0.000 · 0/8 · - % | 0.000 · 0/8 · - % | 0.184 · 7/8 · 69.2 % |
| `s0.8` | 0.345 · 1/8 · 62.2 % | 0.344 · 2/8 · 73.0 % | 0.000 · 0/8 · - % | 0.242 · 7/8 · 65.2 % | 0.000 · 0/8 · - % | 0.191 · 8/8 · 67.4 % |
| `s0.9` | 0.340 · 3/8 · 64.3 % | 0.357 · 7/8 · 74.4 % | 0.326 · 3/8 · 71.4 % | 0.247 · 8/8 · 64.5 % | 0.000 · 0/8 · - % | 0.199 · 7/8 · 66.0 % |
| `s1.1` | 0.319 · 8/8 · 60.9 % | 0.406 · 1/8 · 73.3 % | 0.327 · 7/8 · 75.3 % | 0.248 · 0/8 · 65.1 % | 0.208 · 1/8 · 69.8 % | 0.173 · 8/8 · 66.1 % |
| `s1.25` | 0.304 · 8/8 · 60.8 % | 0.000 · 0/8 · - % | 0.313 · 2/8 · 77.7 % | 0.000 · 0/8 · - % | 0.000 · 0/8 · - % | 0.157 · 3/8 · 65.8 % |
| `s1.6` | 0.233 · 7/8 · 61.2 % | 0.000 · 0/8 · - % | 0.000 · 0/8 · - % | 0.000 · 0/8 · - % | 0.000 · 0/8 · - % | 0.000 · 0/8 · - % |
| `budget_s0.7` | 0.344 · 0/8 · 84.1 % | 0.314 · 5/8 · 72.0 % | 0.000 · 0/8 · - % | 0.235 · 4/8 · 64.7 % | 0.000 · 0/8 · - % | 0.163 · 7/8 · 67.7 % |
| `budget_s1.4` | 0.305 · 8/8 · 61.2 % | 0.000 · 0/8 · - % | 0.000 · 0/8 · - % | 0.000 · 0/8 · - % | 0.000 · 0/8 · - % | 0.184 · 6/8 · 65.2 % |

### 4.3 Arm-swing coupling

| Variant | S | HD-S | M | HD-M | L | HD |
|---|---|---|---|---|---|---|
| `gain0.0` | 0.362 · 6/8 · 61.3 % | 0.391 · 2/8 · 73.5 % | 0.309 · 6/8 · 76.6 % | 0.226 · 6/8 · 64.6 % | 0.217 · 5/8 · 70.7 % | 0.175 · 4/8 · 65.9 % |
| `gain0.5` | 0.356 · 7/8 · 60.9 % | 0.384 · 8/8 · 73.5 % | 0.310 · 8/8 · 72.9 % | 0.241 · 7/8 · 64.3 % | 0.220 · 7/8 · 71.1 % | 0.161 · 3/8 · 68.9 % |
| `gain0.75` | 0.360 · 7/8 · 60.8 % | 0.381 · 7/8 · 72.3 % | 0.309 · 7/8 · 70.5 % | 0.227 · 6/8 · 63.8 % | 0.221 · 6/8 · 70.2 % | 0.232 · 7/8 · 65.7 % |
| `gain1.25` | 0.349 · 4/8 · 61.7 % | 0.386 · 7/8 · 73.5 % | 0.329 · 7/8 · 70.4 % | 0.241 · 1/8 · 65.0 % | 0.197 · 5/8 · 71.3 % | 0.167 · 6/8 · 65.0 % |
| `gain1.5` | 0.341 · 2/8 · 62.2 % | 0.378 · 4/8 · 73.6 % | 0.325 · 7/8 · 78.2 % | 0.000 · 0/8 · - % | 0.212 · 3/8 · 69.7 % | 0.152 · 5/8 · 64.9 % |
| `gain2.0` | 0.338 · 1/8 · 63.1 % | 0.378 · 6/8 · 73.6 % | 0.300 · 6/8 · 74.0 % | 0.000 · 0/8 · - % | 0.000 · 0/8 · - % | 0.158 · 3/8 · 64.8 % |
| `lag20` | 0.319 · 4/8 · 61.2 % | 0.382 · 5/8 · 73.0 % | 0.315 · 7/8 · 73.0 % | 0.000 · 0/8 · - % | 0.215 · 6/8 · 69.9 % | 0.165 · 7/8 · 65.1 % |
| `lag45` | 0.332 · 4/8 · 61.0 % | 0.397 · 2/8 · 72.5 % | 0.316 · 6/8 · 75.1 % | 0.000 · 0/8 · - % | 0.000 · 0/8 · - % | 0.158 · 4/8 · 65.6 % |
| `lag90` | 0.351 · 2/8 · 61.8 % | 0.385 · 5/8 · 72.7 % | 0.320 · 8/8 · 75.3 % | 0.000 · 0/8 · - % | 0.230 · 1/8 · 72.6 % | 0.000 · 0/8 · - % |
| `lag180` | 0.354 · 4/8 · 60.8 % | 0.389 · 4/8 · 73.2 % | 0.290 · 3/8 · 72.6 % | 0.243 · 1/8 · 65.8 % | 0.000 · 0/8 · - % | 0.188 · 7/8 · 65.6 % |
| `lag270` | 0.335 · 3/8 · 60.9 % | 0.383 · 5/8 · 72.9 % | 0.299 · 6/8 · 77.2 % | 0.198 · 4/8 · 66.1 % | 0.244 · 2/8 · 72.1 % | 0.136 · 0/8 · 67.1 % |
| `lag340` | 0.340 · 7/8 · 60.9 % | 0.383 · 5/8 · 74.0 % | 0.305 · 6/8 · 71.7 % | 0.232 · 1/8 · 71.1 % | 0.214 · 3/8 · 73.0 % | 0.145 · 8/8 · 65.3 % |

## 5. Reading the results

- **Why timing helps at S and HD-M in opposite directions.** At S the walk tracks above its plan (114 %), so a shorter period (0.232 → 0.223 s; the shortening is partly capped by `t_min`) turns into speed directly. At HD-M the walker follows only 70 % of its plan; a 30 % longer period lowers the planned speed (0.367 → 0.321 m/s) but lifts tracking to 80 %, so the real speed rises. At the large sizes the plan outruns the servos; slowing the cadence is a lever there.
- **Why split and arm do not help.** Both change how a tuned walk spends its torque. At 61–73 % limiter activation there is little slack, so shifting torque between hip and knee, or changing the arm reaction moment, mostly moves a joint into its envelope sooner. The few robust variants stay within ±0.003 m/s of the baseline, which is inside the run-to-run spread.
- **Robust margin.** The high failure share of small single-knob changes says the pass-5 walks are local optima on a narrow robust island. Further speed will come from re-searching the timing per size with the robust test in the loop, not from fixed knob offsets.

## 6. Decisions and picks

- **Jade's call for Craig's review:** adopt the two timing settings that are faster, still 8/8 robust and better on held-out as the walks of record for S (`timing:period_x0.77`, 0.381 m/s) and HD-M (`timing:period_x1.3`, 0.251 m/s); the other four sizes keep the pass-5 walks. Software settings only (`docs/DECISIONS.md`).
- **Pick for Craig — next walk pass focus:** (a) per-size re-search of the stride timing (period, double support, swing) with the robust test in the loop, aimed at the large sizes' tracking gap; (b) keep turning the split and arm knobs; (c) go back to the HD turn first (`docs/OPEN_FLAGS.md` B19). **[Recommendation: (a)]**, since timing is the only knob that moved the speed here, and HD-M shows the large sizes gain from a cadence matched to the servos.

## 7. What did not change

Sizes, the 40.82 kg cap, AK45-10 knees, 6S, the pod, joint stops, the stock STS3250 ankle and the 2.5:1 stage; the servo ratings; the slow-walk bars and the E43 targets. Arm swing stays as in pass 5 (no arm variant beat it robustly).

## 8. For the fabricator

Nothing to build from this pass.

## 9. Open items (`docs/OPEN_FLAGS.md` B20)

- The normal walk is still not reached (best full-body speed 0.384 m/s at HD-S; S 0.381 with the new timing).
- The pass-5 walks are fragile to single-knob changes (robust share 6–20 % of variants).
- The limiter is active on 61–73 % of control steps at every size.

## 10. Reproduce

`sim/mujoco/walk_variation6.py` holds every variant (`VARS`) and `apply_var(entry, variant)`, which turns a pass-5 walk entry (`walk_pass5` in `sim/mujoco/results/walk_mode_pass5_results.json`) into the variant. `install_arm_lag` applies the arm phase lag. `torque5.activation(r)` gives the limiter rate after a run. Per-run numbers are in `sim/mujoco/results/walk_mode_pass6_results.json`.
