# ROADMAP_STEP10_10764_FULL_ROM.md — Roadmap Step 10: full human range of motion on the 107.64 kg basis, 2,160/2,160 strict (ESTIMATE)

> **Dec 30, 2026 note:** the underlying full-size models were regenerated with T-800 proportions. The results below were measured on the old proportions and have not been re-verified on the T-800 body.

Roadmap Step 10 takes Unit-1 through **8 full-body human range-of-motion profiles** (deep squat, 3-way lunges, 4-axis torso, upper-body reach, 3D hip mobility, kneel / floor-touch recovery, single-leg balance with reach, and a continuous full-body ROM flow) across all **13 full-size targets** and all **8 Step 8 garment sets** (bare + 7 clothed outfits including flip-flops, boots, 75 mm heels, and wedding gown with floor train).

**Result: 2,160/2,160 upright and 2,160/2,160 strict (100.0%, 0 errors).** 720 model-outfit-profile cells (90 valid model-outfit pairs: 13 models × 6 unisex outfits + 6 female models × 2 women's outfits, × 8 ROM profiles) × 3 practice seeds (`seed0`, `seed1`, `seed2`). Linux-canonical MuJoCo simulation **ESTIMATES** on the 107.64 kg basis, honest rated B-lite torque-speed curves, practice sets only (`eval_sets8` seeds), all held-out evaluation sets untouched.

The first full 3-seed pass finished at 2,157/2,160 upright and 2,148/2,160 strict (12 errors in 4 cells: `FS-M-female|tier3|rom4_upper_body_reach` fell in the lateral-reach phase; three heavy-jacket `rom8_full_rom_flow` cells stayed upright but reached only 48.8–51.6° overhead shoulder pitch against the 52° bar). These 4 cells were retuned with per-cell parameter overrides only (a reduced bow knee bend plus stiffer pitch/ankle/CoM-x gains for the tier3 female reach; a larger forward torso bow during the overhead phase, 42–48°, for the three ROM-flow cells). No scoring threshold was changed, and the controller never branches on seed names or run IDs.

## ROM Profile Results (Simulation Estimates, 100% Strict, 0 Errors)

| Group | Strict | Max Knee RMS | Max Knee Speed | Max End Tilt | Min Clearance |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Deep squat & recovery (`rom1_deep_squat`) | 270/270 | 56.1 N·m | 1.22 rad/s | 2.38° | 200.0 mm |
| Forward, lateral & reverse lunges (`rom2_lunges_3way`) | 270/270 | 82.5 N·m | 4.75 rad/s | 5.86° | 200.0 mm |
| Torso 4-axis (`rom3_torso_4axis`) | 270/270 | 81.1 N·m | 3.45 rad/s | 8.30° | 200.0 mm |
| Upper-body reach & neck/wrist (`rom4_upper_body_reach`) | 270/270 | 73.4 N·m | 1.62 rad/s | 4.78° | 200.0 mm |
| Standing 3D hip mobility (`rom5_hip_mobility_3d`) | 270/270 | 86.7 N·m | 7.00 rad/s | 7.61° | 200.0 mm |
| Kneel / floor-touch & recovery (`rom6_kneel_floor_recover`) | 270/270 | 56.0 N·m | 1.03 rad/s | 2.42° | 200.0 mm |
| Single-leg balance & reach (`rom7_single_leg_balance_reach`) | 270/270 | 80.5 N·m | 6.67 rad/s | 1.26° | 200.0 mm |
| Full-body ROM flow (`rom8_full_rom_flow`) | 270/270 | 83.1 N·m | 1.90 rad/s | 9.35° | 200.0 mm |

## Per-Seed Results (Simulation Estimates, 100% Strict, 0 Errors)

| Group | Strict | Max Knee RMS | Max Knee Speed | Max End Tilt | Min Clearance |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `seed0` | 720/720 | 86.7 N·m | 7.00 rad/s | 9.35° | 200.0 mm |
| `seed1` | 720/720 | 86.7 N·m | 7.00 rad/s | 9.35° | 200.0 mm |
| `seed2` | 720/720 | 86.7 N·m | 7.00 rad/s | 9.35° | 200.0 mm |

## Garment Matrix Results (Simulation Estimates, 100% Strict, 0 Errors)

| Group | Strict | Max Knee RMS | Max Knee Speed | Max End Tilt | Min Clearance |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `bare` | 312/312 | 69.5 N·m | 6.98 rad/s | 7.99° | 200.0 mm |
| `tier1` | 312/312 | 65.4 N·m | 6.89 rad/s | 5.31° | 200.0 mm |
| `tier2` | 312/312 | 64.4 N·m | 6.98 rad/s | 5.92° | 200.0 mm |
| `tier3` | 312/312 | 86.6 N·m | 6.81 rad/s | 6.25° | 200.0 mm |
| `mix_heavy_top_flipflops` | 312/312 | 73.6 N·m | 7.00 rad/s | 5.65° | 200.0 mm |
| `mix_light_top_boots` | 312/312 | 86.7 N·m | 6.85 rad/s | 8.30° | 200.0 mm |
| `mini_skirt_heels` | 144/144 | 70.9 N·m | 6.90 rad/s | 9.35° | 200.0 mm |
| `wedding_dress_train` | 144/144 | 70.8 N·m | 6.98 rad/s | 6.94° | 200.0 mm |

## 13-Target Summary (Simulation Estimates, 100% Strict, 0 Errors)

| Group | Strict | Max Knee RMS | Max Knee Speed | Max End Tilt | Min Clearance |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `six_foot_L_ref` | 144/144 | 86.3 N·m | 3.88 rad/s | 3.28° | 200.0 mm |
| `FS-S-male` | 144/144 | 72.2 N·m | 6.90 rad/s | 5.72° | 200.0 mm |
| `FS-S-female` | 192/192 | 68.2 N·m | 7.00 rad/s | 8.30° | 200.0 mm |
| `FS-HD-S-male` | 144/144 | 70.3 N·m | 6.73 rad/s | 4.57° | 200.0 mm |
| `FS-HD-S-female` | 192/192 | 68.5 N·m | 6.89 rad/s | 8.65° | 200.0 mm |
| `FS-M-male` | 144/144 | 79.0 N·m | 5.41 rad/s | 6.11° | 200.0 mm |
| `FS-M-female` | 192/192 | 75.8 N·m | 5.96 rad/s | 7.94° | 200.0 mm |
| `FS-HD-M-male` | 144/144 | 79.0 N·m | 5.42 rad/s | 4.39° | 200.0 mm |
| `FS-HD-M-female` | 192/192 | 76.3 N·m | 5.65 rad/s | 5.79° | 200.0 mm |
| `FS-L-male` | 144/144 | 85.0 N·m | 4.17 rad/s | 3.95° | 200.0 mm |
| `FS-L-female` | 192/192 | 82.4 N·m | 4.52 rad/s | 6.15° | 200.0 mm |
| `FS-HD-L-male` | 144/144 | 86.7 N·m | 3.71 rad/s | 4.94° | 200.0 mm |
| `FS-HD-L-female` | 192/192 | 82.7 N·m | 4.03 rad/s | 9.35° | 200.0 mm |

## Worst-Case Hardware Metrics (all 2,160 runs)

| Metric | Worst case | Limit |
| :--- | ---: | ---: |
| Knee RMS torque | 86.7 N·m | ≤ 120 N·m |
| Knee speed | 7.00 rad/s | < 13.195 rad/s |
| End tilt | 9.35° | ≤ 10.0° |
| Stage clearance | 200.0 mm (no stage contact recorded) | ≥ required clearance (minimum margin 137.3 mm) |

Folder index and file list: `sim/mujoco/step10_10764_full_rom/README.md`. Re-run with `sim/mujoco/step10_10764_full_rom/scripts/verify_step10_2160.py`; invariants are checked by `test/sim/test_step10_full_rom.py`.

BASELINE.md is not changed. No held-out evaluation set was run (`HOLD`, `FRESH`, `FLOOR_EVAL*`, `STAND_EVAL9`, `eval_sets9`, `eval_sets10`, stair held-out). No hardware or approved spec change.
