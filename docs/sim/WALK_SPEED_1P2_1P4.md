# WALK_SPEED_1P2_1P4.md — Walk speed toward 1.2–1.4 m/s in sim: current-actuator ceiling and a hypothetical 2030-class variant

> **Status: Superseded / Archived.** This Dec 11, 2026 walk-speed study is kept for the record. Later locomotion work is in [`ROADMAP_STEP9_10764_VARIABLE_SPEED.md`](ROADMAP_STEP9_10764_VARIABLE_SPEED.md) (Step 9 variable-speed ladder) and [`DEEPMIMIC_LOCOMOTION_STATUS.md`](DEEPMIMIC_LOCOMOTION_STATUS.md) (DeepMimic locomotion, Dec 24, 2026).

*Jade, Dec 11 2026 (PT). Brief: Craig's go at 5:03 PM PT for the 1.2–1.4 m/s walking work in sim. Start: the pass-8 A walks of record (`docs/sim/WALK_MODE_PASS8.md`), the literal 1.2 / 1.4 m/s sizing (`docs/optimization/ACTUATOR_SIZING_1P4_2026-12-11.md`, MASTER_SPEC section 9, commits b52b2c8 and f6d1542). Code: `sim/mujoco/walk_speed_2030.py` (override layer, runner, ladder and searches). Results: `sim/mujoco/results/walk_speed_1p2_1p4.json`. Test: `test/sim/test_walk_speed_2030.py`. **Every number is a MuJoCo sim ESTIMATE unless marked as a paper ESTIMATE.** No approved spec changed; build_model.py and walk_mode_model.py are not edited.*

## 1. Summary

- **No size reaches 1.2 m/s, with either actuator set.** At 1.2 m/s: 0 of 19 practice runs at every size, both sets; at 1.4 m/s: 0 of 19. The fastest stable walk found is M on the 2030 variant, median 0.490 m/s (max 0.503), 15 of 19 practice runs.
- **Current-actuator ceiling = the pass-8 speeds, 0.19–0.42 m/s (16–35 % of 1.2 m/s).** A 96-run seed-0 ladder (step length x1.0–2.0, step period x0.8–1.0 around each pick) found no faster planned gait that passes at any size. The realised speed did not rise even where the plan did.
- **The 2030 variant helps only a little, and only at M and HD-M.** M: median 0.370 → 0.490 m/s (+32 %). HD-M: 0.259 → 0.285 m/s (+10 %), and it is the only 9-of-9 robust 2030 walk (min 0.267 m/s, 18 of 19). S got slower (0.412 → 0.330). At HD-S, L and HD the tuned controller could not be carried onto the 2030 limits at all (0 of 19).
- **The limit is the controller, not just the motors.** The pass-8 walks are knife-edge tunings. Giving them more actuator headroom breaks them. With the 2030 limits and the controller's own torque / speed model updated ("full" view), every HD probe fell (10 of 10, across hip-roll gain and damping settings). Even the plant-only change falls at HD. Raising hip-roll speed alone (3.0 → 14.5 rad/s) is enough to make the HD walk fall, because the slow XM540 line was acting as damping in the tuning.
- **Hip roll binds even on the 2030 numbers.** On every 2030 walk that stands, hip roll is the binding joint (at its torque limit 19–43 % of the steady window, peak = stall). The paper requirement for hip roll (8.7–13.2 N·m, 3.0–3.7 rad/s) is *below* the drawn XM540-W270-T stall (10.27 N·m) at S and HD-S, so it understates what the sim asks for.
- **Physics note (paper ESTIMATE, from the sizing doc):** the Froude number Fr = v² / (g × leg) at 1.2 m/s is 0.47–0.62, and at 1.4 m/s it is 0.65–0.84. Humans switch from walking to running at about Fr 0.5, so 1.4 m/s at these leg lengths is past the walk-run transition at every size, and 1.2 m/s is past it at S–HD-M. A stiff-legged inverted-pendulum walk at those speeds is not what people do. That is pick 1 below.

## 2. What was built (`sim/mujoco/walk_speed_2030.py`)

### 2.1 Actuator sets (override layer)

- **current** — the walk-mode model of record as built (clrfull_<size>): MX-64AT hip pitch (5.72 N·m, 6.31 rad/s), XM540-W270-T hip roll (10.27 N·m, 3.03 rad/s), AK45-10 knee (7.0 N·m, 14.53 rad/s), STS3250 + 2.5:1 ankle pitch (11.6 N·m, 3.14 rad/s), STS3250 ankle roll (4.9 N·m, 7.85 rad/s).
- **2030** — **HYPOTHETICAL 2030-class, labeled in the code and the results, not a part.** Hip pitch, hip roll and knee take the per-size 1.4 m/s requirement of the sizing doc section 6 (peak torque, speed, power; paper ESTIMATES), as a linear torque-speed line: stall = required peak, and no-load speed w0 = w / (1 − P / (w × stall)), so the line still gives the required power at the required speed. No value goes below the AK45-10 class minimum of record (7.0 N·m, 14.53 rad/s). The ankle takes the approved 2 x DM-J6248P RSU numbers of the same doc (pitch peak and speed, roll peak) as a **limit-only stand-in on the two-hinge ankle**; the RSU geometry model (`docs/sim/PARALLEL_ANKLE_SIM.md`) was not used, since the pass-8 picks do not carry over to it (E89). No mass change.
- **2030_kh** — 2030 hips and knee only, interim ankle (available in the code; not run in the final tables).

| Size | Hip pitch N·m / rad/s | Hip roll | Knee | Ankle pitch (RSU stand-in) | Ankle roll |
|---|---|---|---|---|---|
| S | 9.0 / 20.6 | 8.7 / 14.5 | 11.8 / 31.0 | 39.4 / 15.8 | 34.3 / 15.8 |
| HD-S | 10.1 / 19.7 | 9.8 / 14.5 | 12.9 / 29.3 | 43.5 / 14.9 | 36.8 / 14.9 |
| M | 10.7 / 19.0 | 10.4 / 14.5 | 13.4 / 28.1 | 47.5 / 14.1 | 39.3 / 14.1 |
| HD-M | 12.4 / 18.4 | 12.0 / 14.5 | 15.1 / 26.8 | 51.6 / 13.4 | 41.9 / 13.4 |
| L | 12.7 / 17.8 | 12.3 / 14.5 | 15.1 / 25.8 | 55.2 / 12.8 | 44.1 / 12.8 |
| HD | 13.6 / 17.9 | 13.2 / 14.5 | 16.2 / 25.7 | 55.2 / 12.8 | 44.1 / 12.8 |

(stall N·m / no-load rad/s; the hip-roll speed is the AK45-10 floor, since the paper asks only 3.0–3.7 rad/s.)

### 2.2 Controller view, continuation and gait genes

- The physical clip always takes the new limits. What the controller *believes* (torque-aware layer rate limit and error clamp, PI anti-windup, the walker's ankle CoP budget) is a switch: `full`, `rate` or `plant`. `full` failed every HD probe (10 of 10 fell), so the 2030 runs use `plant` (the controller keeps its tuned internal numbers), with the rate-limit factor, error clamp and gains free in the search.
- **Continuation:** the pass-8 pick is carried onto the 2030 limits in four steps (blend 0.25 / 0.5 / 0.75 / 1.0 between the model of record and the 2030 set), retuning gains and gait at each step from the last passing genes. Only blend 1.0 is reported.
- **Speed climb:** from the carried controller, the planned speed is raised through 0.35, 0.5, 0.7, 0.9, 1.05, 1.2, 1.3 and 1.4 m/s. At each level 6 candidates x 2 generations are mutated with the step length / period pinned near the level. Genes: step length, step period (cadence), double support, ramp steps, swing lift and shape, step gain, DCM gain, lean per m/s, DCM error bound, swing knee, push-off, in-gait stabilizer gain, torque-aware rate and clamp factors, kp and kv multipliers at hip roll, hip pitch, knee and ankle pitch.
- **Data hygiene:** `run_walk` refuses any run that is not in eval_sets8 ROBUST + TUNE, and any floor that is not a FLOOR_TUNE practice floor (tested). Search screen = seed0, seed1, friction x0.7 (3 ROBUST runs, flat). Final counts = the 19 ROBUST + TUNE runs, flat. **HOLD, FRESH, FLOOR_EVAL and the new frozen floor set were never run.** No FLOOR_TUNE floor was used either (flat only).
- **Rule:** pass-8 strict: no fall (or feet under 30 % of the weight for 0.1 s), 3.0 s stand after the last step, end tilt ≤ 10°, stage clearance ≥ 20 mm. Speed = CoM travel over the gait4 steady window / time, 0 on a fail.
- Compute: about 42 min of sim on the loaded box (2–4 workers), then stopped as briefed.

## 3. Speed vs size (sim ESTIMATES, flat practice floor)

Min = minimum over the 9 ROBUST runs (pass-8 metric, 0 unless all 9 pass). Median / max over the passing runs of the 19.

| Size | Set | Pass /19 | Robust /9 | Min m/s | Median m/s | Max m/s | Planned m/s (L m, T s) | ≥ 1.2 m/s /19 | ≥ 1.4 m/s /19 | % of 1.2 (median) |
|---|---|---|---|---|---|---|---|---|---|---|
| S | current | 17 | 9 | 0.302 | 0.412 | 0.423 | 0.353 (0.0755, 0.214) | 0 | 0 | 34 |
| S | 2030 | 15 | 8 | — | 0.330 | 0.352 | 0.350 (0.0681, 0.195) | 0 | 0 | 28 |
| HD-S | current | 14 | 7 | — | 0.406 | 0.416 | 0.370 (0.1138, 0.307) | 0 | 0 | 34 |
| HD-S | 2030 | 0 | 0 | — | — | — | not carried | 0 | 0 | 0 |
| M | current | 15 | 8 | — | 0.370 | 0.385 | 0.385 (0.0978, 0.254) | 0 | 0 | 31 |
| M | 2030 | 15 | 8 | — | **0.490** | 0.503 | 0.500 (0.1006, 0.201) | 0 | 0 | 41 |
| HD-M | current | 15 | 8 | — | 0.259 | 0.271 | 0.337 (0.0855, 0.254) | 0 | 0 | 22 |
| HD-M | 2030 | **18** | **9** | **0.267** | 0.285 | 0.302 | 0.500 (0.0750, 0.150) | 0 | 0 | 24 |
| L | current | 14 | 8 | — | 0.257 | 0.260 | 0.364 (0.0944, 0.259) | 0 | 0 | 21 |
| L | 2030 | 0 | 0 | — | — | — | not carried | 0 | 0 | 0 |
| HD | current | 15 | 8 | — | 0.193 | 0.199 | 0.345 (0.0878, 0.254) | 0 | 0 | 16 |
| HD | 2030 | 0 | 0 | — | — | — | carried to blend 0.25 only | 0 | 0 | 0 |

- **Where the climb stopped (2030, 3-run screen):** M passed 3/3 at the 0.5 m/s plan and 0/3 at 0.7. HD-M passed 3/3 at 0.7 (realised 0.24–0.28) and 0/3 at 0.9. S passed 2/3 at 0.5. HD stood 3/3 at blend 0.25 and 1/3 at 0.5. HD-S and L had 1/3 and 0/3 at blend 0.25.
- **Current ladder (seed 0, 16 points per size):** the only passing points faster than the pick were HD (L x1.2: 0.194 m/s, the same speed) and HD-M (T x0.9: 0.244 m/s, slower). Every other point fell.
- **Runner note:** this runner's counts are lower than the pass-8 stand counts for the same picks (HD 15/19 here vs 19/19 in pass 8; S 17 vs 19). The seed-0 speeds match pass 8 within 0.001 m/s. The walks are sensitive at the third decimal of an actuator constant, so the two runners differ on marginal runs (flag B30).

## 4. Joint use against limits (seed-0 run, steady window; sim ESTIMATES)

Peak torque / stall, peak speed / no-load, peak motoring power / (stall × w0 / 4), share of ticks at the speed-reduced torque limit.

| Size | Set | Hip roll | Hip pitch | Knee | Ankle pitch | Ankle roll | Binding joint (passing runs) |
|---|---|---|---|---|---|---|---|
| S | current | 1.00 / 0.81 / 1.16 / 18 % | 1.00 / 0.95 / 1.07 / 36 % | 1.00 / 0.87 / 1.10 / 10 % | 0.63 / 0.73 / 0.92 / 0 % | 1.00 / 0.69 / 1.05 / 4 % | hip pitch (17 of 17) |
| S | 2030 | 1.00 / 0.16 / 0.38 / 19 % | 0.91 / 0.29 / 0.55 / 1 % | 0.88 / 0.40 / 0.70 / 1 % | 0.18 / 0.16 / 0.05 / 0 % | 0.21 / 0.42 / 0.11 / 0 % | hip roll (15 of 15) |
| HD-S | current | 1.00 / 0.74 / 1.17 / 34 % | 1.00 / 1.09 / 1.22 / 27 % | 1.00 / 1.08 / 1.19 / 33 % | 1.00 / 0.96 / 1.07 / 15 % | 1.00 / 0.65 / 1.05 / 10 % | knee (10), hip roll (4) |
| M | current | 1.00 / 0.76 / 1.14 / 38 % | 1.00 / 0.95 / 1.17 / 22 % | 1.00 / 0.95 / 1.12 / 30 % | 1.00 / 0.82 / 1.07 / 13 % | 1.00 / 0.58 / 1.05 / 33 % | hip roll (13), ankle roll (2) |
| M | 2030 | 1.00 / 0.16 / 0.44 / 28 % | 1.00 / 0.40 / 1.04 / 4 % | 1.00 / 0.61 / 1.12 / 4 % | 0.34 / 0.22 / 0.21 / 0 % | 0.38 / 0.48 / 0.49 / 0 % | hip roll (15 of 15) |
| HD-M | current | 1.00 / 0.69 / 1.08 / 44 % | 1.00 / 0.89 / 1.15 / 37 % | 1.00 / 0.99 / 1.08 / 34 % | 1.00 / 0.83 / 1.05 / 10 % | 1.00 / 0.37 / 0.94 / 32 % | hip roll (15 of 15) |
| HD-M | 2030 | 1.00 / 0.18 / 0.41 / 43 % | 1.00 / 0.41 / 0.54 / 2 % | 0.92 / 0.59 / 1.01 / 0 % | 0.37 / 0.21 / 0.21 / 0 % | 0.45 / 0.55 / 0.59 / 0 % | hip roll (18 of 18) |
| L | current | 1.00 / 0.88 / 1.10 / 40 % | 1.00 / 0.97 / 1.10 / 27 % | 1.00 / 1.03 / 1.10 / 48 % | 1.00 / 0.82 / 1.07 / 15 % | 1.00 / 0.74 / 1.17 / 32 % | knee (14 of 14) |
| HD | current | 1.00 / 1.13 / 1.06 / 50 % | 1.00 / 1.01 / 1.21 / 50 % | 1.00 / 1.09 / 1.06 / 49 % | 0.94 / 0.95 / 1.04 / 1 % | 1.00 / 0.33 / 0.61 / 22 % | hip pitch (13), hip roll (2) |

(Power use above 1.0 means braking or motoring at a speed past w0 / 2; the line caps torque, not power, so it reads as over the peak-power point. HD-S, L and HD have no standing 2030 walk to report.)

- With the current set, every leg joint except ankle pitch at S hits its torque limit at about 0.2–0.4 m/s. The bigger sizes sit at a limit up to half the time.
- On the 2030 set, hip pitch, knee and ankle drop to 0–4 % time at limit, and hip roll stays at 19–43 %. **The binding joint on the 2030 set is hip roll at every size that walked.** At these speeds the knee and hip pitch are no longer the bind, but the walks are also far below 1.2 m/s, so this does not test the knee requirement at speed.

## 5. Jade's calls (for Craig's review)

1. The 2030 variant uses the 1.4 m/s requirement for hips and knee, floored at the AK45-10 class minimum, with the RSU ankle limits as a limit-only stand-in on the two-hinge ankle. It is labeled HYPOTHETICAL everywhere, and no mass is added.
2. The 2030 runs use the `plant` controller view (the controller keeps its tuned internal limits; rate factor, clamp and gains are free in the search), because the `full` view fell in every probe.
3. An actuator continuation (four blend steps) carries the tuned controller onto the 2030 set. Only full 2030 limits are reported.
4. The current ceiling is the pick controller plus a seed-0 gait ladder. Because of the box load, there was no equal-effort gene search on the current set. The comparison therefore favours the 2030 set slightly.
5. Flat practice runs only (ROBUST + TUNE); no FLOOR_TUNE floor, and no held-out set of any kind.
6. Search budget stopped at about 42 min of sim as briefed. The climb is a small search (6 x 2 per level), so "not reached" means not reached by this search, not proven impossible.

## 6. Picks for Craig (design choices)

1. **Gait type for the 1.2–1.4 m/s target.** (a) Walking only (always one foot down), which needs Fr up to 0.84, past the human walk-run transition. (b) Allow a jog / grounded-run gait (brief flight or compliant stance) above Fr ≈ 0.5, which means at 1.4 m/s at every size and at 1.2 m/s at S–HD-M. **[b]**
2. **Controller path to speed.** (a) Keep tuning the pass-8 DCM walker family. (b) Start a new speed controller (whole-body MPC or a learned policy) built against the 2030 variant on practice floors, with the pass-8 walker kept for slow walking and standing. **[b]**: the pass-8 family is knife-edge (more motor headroom breaks it) and topped out at 0.5 m/s realised here.
3. **2030 hip-roll requirement.** (a) Keep the paper hip-roll requirement (8.7–13.2 N·m). (b) Record hip roll as "requirement under review from sim", since hip roll binds on the 2030 numbers at every size that walked, and the paper figure is below the drawn XM540 at S and HD-S. **[b]**

**Approved (Craig, 5:58 PM PT Dec 11), all three as recommended:** 1b (jog / grounded-run gait allowed above Fr ≈ 0.5), 2b (new speed controller on the 2030 variant, practice floors only; the pass-8 walker stays for slow walking and standing), 3b (2030 hip roll marked under review from sim, OPEN_FLAGS E105). Recorded on branch `speed-picks-2026-12-11` (deleted 2026-12-11; content on main).

## 7. Open items (OPEN_FLAGS B30, E105–E106)

- B30: 1.2 / 1.4 m/s not reached (0 of 19 at every size); HD-S, L and HD not carried onto the 2030 set; no current-set gene search; runner counts lower than pass 8 on the same picks; the clrfull models are not in the repo (as B25 d / E96).
- E105: 2030 hip roll binds in sim (pick 3).
- E106: 1.2–1.4 m/s is past the human walk-run transition by Froude number at these leg lengths (pick 1).
