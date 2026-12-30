# README_STEP5_10764_RETUNE.md — Roadmap Step 5 kung fu kicks and punches retuned on the 107.64 kg scaled models (MuJoCo ESTIMATE)

> **Dec 30, 2026 note:** the 13 kick models in `models/` were regenerated with T-800 proportions (local commit `e2e4dd5`; mass scale now k = 1.1288444042, ESTIMATE). The locked kung fu scores below were measured on the old proportions. The kung fu controllers have **not** been retuned on the T-800 body yet (TODO).

**Date:** 2026-12-21 (PT)
**Branch:** `jaden/step5-10764kg-complete-2026-12-21`
**Status:** Step 5 locked at **260/260 upright and 260/260 strict on each of the 6 moves, 1,560/1,560 total, 0 errors**, across all 13 models (Linux-canonical simulation estimates, as reported when the lock landed on Dec 21, 2026 at about 2:45 PM PT).

Every number here is a MuJoCo **ESTIMATE** on the 20 practice perturbations in `sim/mujoco/kungfu_zerofall.py`. No held-out set was run (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, eval_sets10, stair held-out).

Scoring: **upright** = C1 and no C1_why. **Strict** = upright and `lean_max` < 10 deg and C7.

## Layout

The protected originals are untouched: `sim/mujoco/roadmap_step5_kf_controller.py` (main, Milestone 2d), `sim/mujoco/kungfu_zerofall.py`, and the original kick models. Everything for this retune lives alongside them in this folder.

| Path | What it is |
| :--- | :--- |
| `models/*_kfpiv2_skin_sc.xml` | The 13 kick models with every body mass and inertia scaled uniformly by k = 107.64 / 95.354151 = 1.1288444042 since the Dec 30, 2026 T-800 reproportioning (k = 107.64 / 97.687458 = 1.1018814741 before), so `FS-L-male` compiles to 107.64 kg. Geometry is now the T-800 proportions. See `README.md` and `manifest.json`. |
| `README.md`, `manifest.json` | Model scaling notes, per-model masses and MD5s. |
| `CONTROLLER_10764_SCALING_NOTE.md` | How the controller copy was scaled for the 107.64 kg models, and the pre-retune baseline scores. |
| `roadmap_step5_kf_controller_m3k.py` | Byte-identical copy of the Step 5 Milestone 3k controller (all 4 kicks 1,040/1,040 upright on the original-mass models), taken from local commit `23e13e2` on `jaden/roadmap-2026-12-18`. Kept as a copy so the protected original is not modified. |
| `checkpoints/v0_baseline.py` | 107.64 kg starting controller: straight_punch and punch_combo locked 260/260 upright and strict. |
| `checkpoints/v2_jumpkick_260_260.py` | jump_kick locked 260/260 upright and strict. |
| `checkpoints/v3_roundhouse_260_260.py` | roundhouse locked 260/260 upright and strict. |
| `checkpoints/v4_low_sweep_260_260.py` | low_sweep locked 260/260 upright and strict. |
| `checkpoints/v8_spin_linuxcanon_260_LOCK_ALL13.py` | **Final Step 5 controller** (md5 `e85815252693ed7b75d1ab1a940fa625`): spinning_heel_kick locked 260/260 upright and strict on all 13 models, carrying the earlier locks for the other 5 moves. |
| `eval/eval_move.py`, `eval/run_10764.py` | Runners used for the 107.64 kg evaluations (they point at the original working paths on the build machine). |
| `results/verify_spinning_heel_kick_260_linuxcanon.jsonl` | Linux-canonical 13-model x 20-run verification of the final controller on spinning_heel_kick: 260/260 upright, 260/260 strict. |
| `results/jk_260_lock_full260.jsonl` | jump_kick full 260-run verification of `v2_jumpkick_260_260.py`: 260/260 upright, 260/260 strict. |
| `results/rh_auto_best_260.jsonl` | roundhouse full 260-run verification of `v3_roundhouse_260_260.py`: 260/260 upright, 260/260 strict. |
| `results/scaled_baseline_straight_punch_260.jsonl`, `results/scaled_baseline_punch_combo_260.jsonl` | Pre-retune 107.64 kg baseline for the two punches: 260/260 upright, 260/260 strict each. |

The Step 5 Milestone 3 kicks write-up is `docs/sim/ROADMAP_STEP5_M3_KUNGFU_KICKS.md`.

## Scores (Linux-canonical, MuJoCo ESTIMATE)

| Move | Upright | Strict |
| :--- | ---: | ---: |
| straight_punch | 260/260 | 260/260 |
| punch_combo | 260/260 | 260/260 |
| jump_kick | 260/260 | 260/260 |
| roundhouse | 260/260 | 260/260 |
| low_sweep | 260/260 | 260/260 |
| spinning_heel_kick | 260/260 | 260/260 |
| **Total** | **1,560/1,560** | **1,560/1,560** |

Saved verification files in `results/` cover spinning_heel_kick on the final controller, jump_kick and roundhouse on their lock checkpoints, and the two punches on the pre-retune 107.64 kg baseline. No saved full 260-run low_sweep verification file for `v4_low_sweep_260_260.py` was found next to the checkpoints (the file named `verify_v4_low_sweep_260.jsonl` scores 241/260 upright and 234/260 strict, so it is not that lock), and a fresh all-6-move re-run of the final controller was not done for this push because other Unit-1 simulations were using the machine's 8-simulation cap.

## Path note

The controller copies contain absolute paths from the build machine (`/workspace/handoff/u1_review_1217/sim/mujoco` for the read-only repo modules and `/workspace/unit1_kick_models_10764/eval/cache_10764` for the scaled-model cache). They are committed byte-identical to the locked files.
