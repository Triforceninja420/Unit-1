# WALK_MODE_PASS7.md — Walk pass 7: per-size stride-timing re-search with the robust test in the loop

*Jade, Dec 11 2026 (PT). Start: the pass-6 walks of record at commit 21d7351 (`retired/docs/sim/WALK_MODE_PASS6.md`): S at step period × 0.77, HD-M at × 1.3, the other four sizes on their pass-5 walks. Setup unchanged: all six sizes, full silicone body, rated-torque servo model, torque-aware layer `sim/mujoco/torque5.py` on. Search helpers: `sim/mujoco/timing7.py` (test `test/sim/test_timing7.py`). Results: `sim/mujoco/results/walk_mode_pass7_results.json`. **Every number is a MuJoCo sim ESTIMATE, not a measurement.** No approved spec changed.*

## 1. Summary

- **Headline: the per-size search lifted every size and fixed held-out robustness, but the gains are small (+0.005 to +0.022 m/s, +2.3 to +6.9 %), and no size reaches its slow-walk bar.** Mean gain +0.011 m/s (sim ESTIMATE). Best speed is HD-S at 0.401 m/s (80 % of its slow bar); M gains most (0.317 → 0.339 m/s, +6.9 %, 66 % of the bar).
- **All six picks hold 8/8 robust and 6/6 held-out (36/36 held-out runs, up from 32/36 for the pass-6 walks).** The four weak spots of pass 6 (HD-M 5/6, L 4/6, HD 5/6) are now clean. Minimum stage clearance on the picks is 25.3 mm (L) to 54.4 mm (S), above the 20 mm rule at every size.
- **Timing is not what limits speed.** The torque-aware layer still clips on 60–74 % of control steps at every size (limiter rate, seed 0), within about ±9 points of the pass-6 walks (S 68 → 60 %, HD 65 → 70 %). The search moved the step period by under 6 % at every size (HD-M 0.267 → 0.254 s, S 0.223 → 0.214 s), so the gains came from small shifts in period, stride, swing shape and double support together.
- **Tracking gap at the big sizes.** The walker realises only 55 % (HD), 64 % (L) and 76 % (HD-M) of the speed its planner asks for; S and HD-S exceed 100 % (the plan is conservative there). Timing alone does not close the gap: it moved by under 3 points at HD, L and HD-M.
- **HD turn improves with the HD timing from this pass** (section 4): with the pass-7 swing timing and double support it holds 8/8 robust (up from 7/8) and 4/6 held-out (up from 2/6) in 0.606 s (bar 0.886 s). No turn-controller rework was done.
- **Caveat on selection:** the final pick among each size's 8 best candidates is chosen on the 6 held-out runs (most held-out holds, then speed), so held-out is no longer a clean test for these picks. The 36/36 means "the picked settings survive those 6 runs", not an independent check. The pass-6 walks are rerun through the same check (section 3), so the comparison is like for like.

## 2. Method

- **Search per size, jointly over six genes:** step period (through the gait4 DCM offset `b_off`, T = ln(1 + L/b)/ω, plus the floor `t_min`), double-support time `t_ds`, swing timing (`land_ph`, landing phase 0.80–1.00), swing profile (`swing_shape`, 0 = minimum-jerk up to 0.45 trapezoidal) and step length L (0.75–1.6 × the starting stride). Ranges and mutation rules are in `sim/mujoco/timing7.py`.
- **The robust test is inside the search loop.** Every candidate runs seed 0 plus the 8 robustness runs (seeds 1–4, knee × 0.99 / × 1.01, friction × 0.7, mass +3 %), 14 steps, and scores robust-first: 3 points if all hold with ≥ 20 mm stage clearance, plus the fraction that hold, plus 4 × the minimum speed. A faster walk that does not hold 8/8 never outscores a slower one that does.
- **Population search:** a seed cloud around the pass-6 walk of record (identity, b_off × 0.85–1.3, L × 0.9–1.25, t_ds +0.01 / +0.03, swing shape 0 / 0.45, land_ph 0.9, t_min −0.02), topped up with mutations to 16; 10 generations, top quarter kept each generation.
- **Final check** on the 8 best distinct settings of the whole search: the 6 held-out runs (seeds 5 and 6, knee × 0.98 / × 1.02, friction × 0.6, mass +5 %), the limiter rate (seed 0 after the settle, `torque5.activation()`: control steps where the layer clips at least one leg joint) and tracking (min speed ÷ planned steady speed). Pick = most held-out holds, then speed.
- **Speed** = steady CoM speed after the stride ramp, minimum over the seed-0 and 8 robustness runs. **Pass 6 column** = the pass-6 walks of record run through this same final check, so speed, limiter and tracking are measured the same way (the HD-S pass-6 speed reads 0.386 here against 0.384 in the pass-6 doc because that walk carries the `tmin-0.01` setting, and S and HD-M limiter rates differ from the pass-6 doc because that doc averaged over the held runs).
- **HD turn check:** the pass-5 HD turn of record against the same turn with the pass-7 HD swing timing, and with the swing timing plus the pass-7 double support, on seeds 0–2, the 8 robustness and the 6 held-out runs (honest torque model).

## 3. Results per size (sim ESTIMATES)

Bars: the slow-walk bar and the normal-walk low end per size, as in `sim/mujoco/results/walk_mode_pass5_results.json`.

| Size | Pass 6 m/s | Pass 7 m/s | Change | % of slow bar (p6 → p7) | % of normal-walk low end (p6 → p7) | Robust of 8 (p6 → p7) | Held-out of 6 (p6 → p7) | Limiter % (p6 → p7) | Tracking % (p6 → p7) |
|---|---|---|---|---|---|---|---|---|---|
| S | 0.381 | **0.393** | +0.013 (+3.3 %) | 79 → 81 | 62 → 65 | 8/8 → 8/8 | 6/6 → 6/6 | 68.4 → 59.6 | 113.2 → 111.3 |
| HD-S | 0.386 | **0.401** | +0.015 (+3.9 %) | 77 → 80 | 61 → 63 | 8/8 → 8/8 | 6/6 → 6/6 | 71.8 → 71.3 | 101.0 → 108.2 |
| M | 0.317 | **0.339** | +0.022 (+6.9 %) | 61 → 66 | 49 → 52 | 8/8 → 8/8 | 6/6 → 6/6 | 74.1 → 70.2 | 82.5 → 88.1 |
| HD-M | 0.251 | **0.257** | +0.006 (+2.3 %) | 47 → 48 | 37 → 38 | 8/8 → 8/8 | 5/6 → 6/6 | 77.0 → 71.6 | 78.3 → 76.2 |
| L | 0.228 | **0.235** | +0.007 (+3.1 %) | 41 → 43 | 33 → 34 | 8/8 → 8/8 | 4/6 → 6/6 | 70.0 → 73.9 | 62.6 → 64.5 |
| HD | 0.188 | **0.193** | +0.005 (+2.6 %) | 34 → 35 | 27 → 28 | 8/8 → 8/8 | 5/6 → 6/6 | 65.4 → 70.3 | 53.7 → 54.8 |

Settings behind the picks:

| Size | Step period s (p6 → p7) | Steady stride m (p6 → p7) | Double support s (p6 → p7) | Swing land_ph (p6 → p7) | Swing shape (p6 → p7) | Min clearance mm (p7, held runs) | Held-out fails (p7) |
|---|---|---|---|---|---|---|---|
| S | 0.223 → 0.214 | 0.0750 → 0.0755 | 0.030 → 0.030 | 0.990 → 0.990 | 0.244 → 0.287 | 54.4 | none |
| HD-S | 0.308 → 0.307 | 0.1176 → 0.1138 | 0.022 → 0.015 | 1.000 → 1.000 | 0.294 → 0.124 | 49.3 | none |
| M | 0.253 → 0.254 | 0.0973 → 0.0978 | 0.015 → 0.015 | 1.000 → 1.000 | 0.356 → 0.000 | 49.6 | none |
| HD-M | 0.267 → 0.254 | 0.0855 → 0.0855 | 0.015 → 0.015 | 1.000 → 1.000 | 0.333 → 0.334 | 31.6 | none |
| L | 0.259 → 0.259 | 0.0944 → 0.0944 | 0.015 → 0.015 | 1.000 → 1.000 | 0.333 → 0.230 | 25.3 | none |
| HD | 0.243 → 0.249 | 0.0852 → 0.0878 | 0.015 → 0.021 | 1.000 → 0.989 | 0.050 → 0.043 | 34.1 | none |

- **S:** period 0.223 → 0.214 s, stride 0.0750 → 0.0755 m and a slightly more trapezoidal swing; limiter rate falls 68.4 → 59.6 %, the lightest of any size.
- **HD-S:** step period unchanged (0.307 s), stride shorter (0.1176 → 0.1138 m), double support cut to the 0.015 s floor, swing nearly minimum-jerk (0.124).
- **M:** the largest gain. The swing goes to pure minimum-jerk (shape 0) and the period is unchanged.
- **HD-M, L:** a shorter period (HD-M) or a less trapezoidal swing (L); both land on the 0.015 s double-support floor. Minimum clearance is the tightest here (HD-M 31.6 mm, L 25.3 mm), still above the 20 mm rule.
- **HD:** a slightly longer stride (0.0852 → 0.0878 m) and double support lengthened to 0.021 s (the only size where the search pushed it up). Speed gain is +0.005 m/s.
- **Several sizes sit on the lower bound of double support (0.015 s) and the upper bound of `land_ph` (1.0).** The search wants those edges; they are inside the walker's valid range, but a wider range was not tried (open item B21).

## 4. HD turn check

The HD pick lengthens double support to 0.0205 s and slightly changes the swing (`land_ph` 0.989, shape 0.044). The pass-5 HD turn controller was rerun with that timing, with the turn controller itself unchanged:

| HD turn variant | Duration s (bar 0.886) | Seeds | Robust of 8 | Held-out of 6 | Min clearance mm (passing runs) | Failing runs |
|---|---|---|---|---|---|---|
| pass-5 HD turn of record | 0.670 | 3/3 | 7/8 | 2/6 | 67.5 | mass_+3pct (fell), seed6 (fell), seed5 (yaw 84.9 deg), knee_x0.98 (yaw 84.7 deg), mass_+5pct (fell) |
| + pass-7 HD swing timing | 0.670 | 3/3 | 6/8 | 3/6 | 74.4 | knee_x1.01 (fell), mass_+3pct (fell), knee_x1.02 (fell), friction_x0.6 (fell), mass_+5pct (fell) |
| + pass-7 HD swing timing and double support | 0.606 | 3/3 | 8/8 | 4/6 | 75.3 | mass_+5pct (fell), friction_x0.6 (fell) |

- **The swing timing alone is not enough** (8 robust runs drop to 6/8; held-out 3/6), but **swing timing plus the pass-7 double support** gives 8/8 robust and 4/6 held-out, with a shorter turn (0.606 s, against the 0.886 s bar) and 75 mm of clearance. It still falls on mass +5 % and friction × 0.6, the two hardest held-out runs. So the HD timing helps the turn but does not finish it. No turn-controller rework was started, as briefed.

## 5. Decisions and picks

- **Jade's call for Craig's review:** adopt the pass-7 picks as the walks of record at all six sizes, and the pass-7 swing timing and double support for the HD turn. They beat or equal pass 6 at every size, hold 8/8 robust and 6/6 on the held-out check, and no approved spec changes (same sizes, 40.82 kg cap, AK45-10, 6S, pod, joint stops, stock STS3250 ankle).
- **Needs Craig's OK (hard call, not made):** none in this pass.

## 6. What did not change

Sizes, mass cap, actuators, battery, pod, joint stops, ankle, the rated-torque model, the torque-aware layer settings and the HD turn controller. Only timing and step length per size.

## 7. For the fabricator

Nothing. This is a simulation study; no part, order or build step changes.

## 8. Open items

See `docs/OPEN_FLAGS.md` B21: (a) no size reaches its slow bar (best 80 %, HD-S), (b) the limiter rate is still 60–74 % at every size, (c) tracking at HD, L and HD-M is 55–76 %, (d) several picks sit on a timing-range edge, (e) the HD turn still falls on 2 of 6 held-out runs, (f) Craig's pick on the next pass focus.

## 9. Reproduce

`sim/mujoco/timing7.py` holds the committed search helpers (genes, clipping, mutation, robust-first score; test: `pytest test/sim/test_timing7.py`). The search driver and the final-check script are not committed: they sit on the pass-3 to pass-6 work helpers, which are not in the repo, so they would not run from a clean clone. The method is in section 2, and `sim/mujoco/results/walk_mode_pass7_results.json` holds every pick, its 8 finals, every run and the HD turn runs, so the numbers can be checked without rerunning.
