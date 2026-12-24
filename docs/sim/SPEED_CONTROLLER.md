# SPEED_CONTROLLER.md — Speed controller v1 for 1.2–1.4 m/s: footstep MPC on the 2030 variant (interim practice result)

> **Status: Superseded / Archived.** This Dec 11, 2026 interim speed controller is kept for the record. Later locomotion work is in [`ROADMAP_STEP9_10764_VARIABLE_SPEED.md`](ROADMAP_STEP9_10764_VARIABLE_SPEED.md) (Step 9 variable-speed ladder) and [`DEEPMIMIC_LOCOMOTION_STATUS.md`](DEEPMIMIC_LOCOMOTION_STATUS.md) (DeepMimic locomotion, Dec 24, 2026).

*Jade, Dec 11 2026 (PT). Brief: Craig approved picks 1–3 of `docs/sim/WALK_SPEED_1P2_1P4.md` at 5:58 PM PT: (1) a jog / grounded-run gait is allowed above Fr ≈ 0.5, (2) a new speed controller on the hypothetical 2030-class variant, practice floors only, with the pass-8 walker kept for slow walking and standing, (3) 2030 hip roll under review from sim. **Branch `speed-picks-2026-12-11` (deleted 2026-12-11; content on main).** Code: `sim/mujoco/speed_ctrl.py` (plus a `plan_fn` hook in `sim/mujoco/walk_speed_2030.py`). Results: `sim/mujoco/results/speed_ctrl_v1.json`. Test: `test/sim/test_speed_ctrl.py`. **Every number is a MuJoCo sim ESTIMATE on the HYPOTHETICAL 2030-class actuators.** This is an interim result at two sizes, not a controller of record.*

## 1. Summary (interim, M and HD-M)

- **M: median 0.597 m/s, max 0.610 m/s, 12 of 19 practice runs (6 of 9 robust).** That compares with 0.370 for the pass-8 walk on today's motors and 0.490 for the earlier 2030 search, so it is +61 % and +22 %. It is not robust yet.
- **HD-M: median 0.338 m/s, 18 of 19 practice runs, 9 of 9 robust (min 0.314 m/s).** That compares with 0.259 on today's motors and 0.285 for the earlier 2030 search (+30 % and +19 %). Its screen reached 0.46–0.49 m/s in 2 of 3 runs at a 0.6 m/s plan.
- **1.2 m/s: 0 of 19 at both sizes.** The best is about half of 1.2 m/s at M and 28 % at HD-M.
- **The grounded-run mode never switched on.** No walk got near Fr 0.5 (peak planned Fr 0.20 at M, 0.11 at HD-M), so Craig's pick 1 is built in but untested.
- **Hip roll is still the binding joint on every passing run** (M 12 of 12, HD-M 18 of 18): at its torque limit 28–34 % of the steady window. Hip pitch and knee reach 0.97–1.0 of stall at peak but sit at the limit only 4–7 % of the time. This supports the "under review from sim" status of the 2030 hip-roll requirement (E105).

## 2. Method (Jade's call for Craig's review)

**Chosen:** a footstep-level model predictive controller (MPC) on top of the existing whole-body tracking layer. The tracking layer is `dcm_walk.Walker`: DCM tracking, admittance, capture step, stabilizer, IK and the torque-aware servo layer. It runs on the 2030 plant in the `plant` controller view of `sim/mujoco/walk_speed_2030.py`.

**Not chosen for v1:**
- A learned policy. There is no RL training set-up in the repo, and training needs far more sim than the 2-process cap on the loaded box allows.
- A full whole-body MPC. There is no QP solver on the box (no scipy), and a MuJoCo-in-the-loop MPC is too slow at 2 processes.

Both stay open for v2, and a learned residual on top of this MPC is the cheapest next step.

How v1 works:
- **Model:** linear inverted pendulum (w = √(g / z_c)). The walker builds its DCM reference from the footsteps by backward recursion, so the MPC chooses the step sequence: step length L_k and period T_k.
- **Speed profile:** ramp up at `accel` m/s per step to the target, hold `n_hold` steps, optional ramp down, then a closing step.
- **Receding horizon (2 steps):** cost (L/T − v_ref)² + r_L ΔL² + r_T ΔT². It is subject to L ≤ lmax × leg, |ΔL| ≤ dl_max × leg, T_min ≤ T ≤ T_max, and a swing-foot speed limit taken from the 2030 hip-pitch no-load speed × leg × swing_frac.
- **DCM check:** the backward-recursion DCM offset at every touchdown must stay ≤ b_max × leg. If it doesn't, the ramp is slowed by 20 % and the plan is solved again.
- **Grounded-run mode (pick 1):** above Fr_run = 0.5, double support goes to `t_ds_run` (near zero) and the nominal knee bend goes to `knee_run`, for a lower and softer leg.
- **Cadence finding:** the whole-body layer was tuned at one cadence and falls when the step period swings. So the period penalty r_T is high (default 50), the MPC starts at the size's tuned cadence (`start_mpc`), and the speed comes mostly from step length.
- **Search:** a speed curriculum over the MPC genes (target, ramp, hold, step-length limits, period limits, double support, DCM bound, weights, swing fraction, run knee bend), with light mutation of the gain genes from the earlier 2030 search. Levels go up in 0.05–0.1 m/s steps; 8–14 candidates × 3–4 generations per level, screened on 3 ROBUST runs (seed0, seed1, friction ×0.7). The finalists then run on all 19 ROBUST + TUNE runs.
- **v1 limits:** the MPC is solved once at the start, so it is open loop at the step level while the walker closes the loop below it. There is no flight phase. The Froude number uses 2 × link length as the leg (the sizing doc uses its own leg column, so Fr differs by about 10 %).

## 3. Interim results (sim ESTIMATES, flat practice floor, 2030 variant)

| Size | Pass /19 | Robust /9 | Min m/s (9) | Median m/s | Max m/s | ≥ 1.2 m/s /19 | Planned m/s (L m, T s) | Binding joint | Today's motors (pass 8) median | Earlier 2030 search median |
|---|---|---|---|---|---|---|---|---|---|---|
| M | 12 | 6 | — | **0.597** | 0.610 | 0 | 0.681 (0.126, 0.185) | hip roll (12 of 12) | 0.370 | 0.490 |
| HD-M | **18** | **9** | **0.314** | 0.338 | 0.364 | 0 | 0.536 (0.087, 0.162) | hip roll (18 of 18) | 0.259 | 0.285 |

Joint use on the seed-0 run (peak torque / stall, peak speed / no-load, share of time at limit):

| Size | Hip roll | Hip pitch | Knee | Ankle pitch | Ankle roll |
|---|---|---|---|---|---|
| M | 1.00 / 0.17 / 28 % | 0.97 / 0.44 / 5 % | 0.98 / 0.69 / 7 % | 0.37 / 0.22 / 0 % | 0.25 / 0.36 / 0 % |
| HD-M | 1.00 / 0.14 / 34 % | 1.00 / 0.41 / 4 % | 0.98 / 0.61 / 5 % | 0.38 / 0.21 / 0 % | 0.40 / 0.56 / 0 % |

Where the climb stopped (3-run screen):
- **M:** 3/3 at the 0.6, 0.65 and 0.7 m/s levels (0.56–0.60 realised). 0/3 at 0.75.
- **HD-M:** 3/3 up to 0.55 (0.34 realised). 2/3 at 0.6 (0.44–0.49 realised).

## 4. Data hygiene

- Runs go through `walk_speed_2030.run_walk`, which refuses anything but eval_sets8 ROBUST + TUNE on the flat floor or a FLOOR_TUNE floor.
- **Never run or tuned on:** HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, eval_sets9, the stair held-out set, or the frozen floor set. No FLOOR_TUNE floor was used either.
- Compute: about 35 minutes of sim on 2 processes.

## 5. Next (v2)

1. **Re-solve the MPC online at every touchdown from the measured DCM**, which closes the step-level loop. This is the likely fix for M's 12 of 19.
2. **A hip-roll strategy.** Hip roll binds at every size. Next to try: narrower steps with a lateral-DCM term in the MPC, and ankle-roll / step-width coordination, since the 2030 ankle roll sits at 0 % time at limit.
3. **Push past Fr 0.5 and test the grounded-run mode**, then add a flight phase if it is needed.
4. **The other four sizes** (S, HD-S, L, HD). HD-S, L and HD first need a controller carried onto the 2030 limits; it failed there in the earlier search.
5. **A learned residual on the MPC**, if the compute cap allows.
6. **A sim-based 2030 hip-roll requirement** (E105) once a walk reaches 1.2 m/s.

## 6. Open items (OPEN_FLAGS B31)

1.2 m/s not reached at M or HD-M; M not robust (12 of 19); grounded-run mode untested; online re-solve not built; four sizes not run; hip roll binds; same model-folder gap as B25 (d).
