# ROADMAP_STEP9_10764_VARIABLE_SPEED.md — Roadmap Step 9: variable-speed locomotion ladder on the 107.64 kg basis, 1,620/1,620 strict (ESTIMATE)

> **Dec 30, 2026 note:** the underlying models were regenerated with T-800 proportions. The 1,620/1,620 result below was measured on the old proportions. On the T-800 body only `FS-L-male` (bare) has been retuned so far, with the opt-in `STEP9_T800_V1` (`sim/mujoco/step9_10764_variable_speed/results/step9_t800_cfg_v1.json`; practice strict counts walk 20, fast walk 20, jog 15, run 16, sprint 18, transition 19 out of 20, ESTIMATE). The other 12 targets and the outfits are TODO. A V2 retune toward 20/20 is in progress.

Roadmap Step 9 upgrades Unit-1 beyond the Step 6 constant-height DCM walking ceiling (~0.845 m/s) to a unified **5-tier variable-speed locomotion ladder** (Normal Walk → Fast Walk → Jog → Run → Full Sprint) plus **smooth multi-tier acceleration/deceleration transitions** down to a controlled stop, across all **13 full-size targets** and all **8 Step 8 garment sets** (bare + 7 clothed outfits including flip-flops, boots, 75 mm heels, and wedding gown with floor train).

**Result: 1,620/1,620 upright and 1,620/1,620 strict (100.0%, 0 errors).** Linux-canonical MuJoCo simulation **ESTIMATES** on the 107.64 kg basis, honest rated B-lite torque-speed curves (`honest=True`), practice sets only (`eval_sets8` ROBUST + TUNE), all held-out evaluation sets untouched.

## Speed Ladder Results (Simulation Estimates, 270/270 Strict per Profile)

| Profile | Strict | Mean Speed Avg | Top Sustained Speed | Top Peak Speed | Max Flight | Max Knee RMS | Max Knee Speed | Max End Tilt |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Normal Walk (`tier1_normal_walk`) | 270/270 | 0.605 m/s (1.35 mph) | 0.741 m/s (1.66 mph) | 1.217 m/s (2.72 mph) | 0.0% | 109.3 N·m | 8.48 rad/s | 8.9° |
| Fast Walk (`tier2_fast_walk`) | 270/270 | 0.891 m/s (1.99 mph) | 1.121 m/s (2.51 mph) | 1.584 m/s (3.54 mph) | 17.0% | 111.7 N·m | 8.75 rad/s | 8.5° |
| Jog (`tier3_jog`) | 270/270 | 0.988 m/s (2.21 mph) | 1.468 m/s (3.28 mph) | 1.842 m/s (4.12 mph) | 19.0% | 111.6 N·m | 9.16 rad/s | 6.7° |
| Run (`tier4_run`) | 270/270 | 0.933 m/s (2.09 mph) | 1.517 m/s (3.39 mph) | 2.232 m/s (4.99 mph) | 41.9% | 113.3 N·m | 9.16 rad/s | 9.2° |
| Full Sprint (`tier5_sprint`) | 270/270 | 0.936 m/s (2.09 mph) | 1.859 m/s (4.16 mph) | 2.416 m/s (5.40 mph) | 42.2% | 113.7 N·m | 9.78 rad/s | 9.3° |
| Ladder Trans (`tier6_transition`) | 270/270 | 0.669 m/s (1.50 mph) | 0.977 m/s (2.19 mph) | 2.047 m/s (4.58 mph) | 29.8% | 108.3 N·m | 9.33 rad/s | 8.1° |

## Garment Matrix Results (Simulation Estimates, 100% Strict, 0 Errors)

| Outfit | Strict | Top Sprint Sustained | Top Sprint Peak | Max Knee RMS | Max End Tilt |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Bare (`bare`) | 234/234 | 1.859 m/s (4.16 mph) | 2.416 m/s (5.40 mph) | 94.6 N·m | 7.7° |
| Tier 1 (Flip-flops) (`tier1`) | 234/234 | 1.299 m/s (2.91 mph) | 1.855 m/s (4.15 mph) | 95.1 N·m | 9.3° |
| Tier 2 (Sneakers) (`tier2`) | 234/234 | 1.415 m/s (3.17 mph) | 2.003 m/s (4.48 mph) | 99.0 N·m | 9.2° |
| Tier 3 (Boots+Gloves) (`tier3`) | 234/234 | 1.423 m/s (3.18 mph) | 1.824 m/s (4.08 mph) | 113.7 N·m | 8.1° |
| Mix A (Heavy+Flip-flops) (`mix_heavy_top_flipflops`) | 234/234 | 1.236 m/s (2.76 mph) | 1.941 m/s (4.34 mph) | 95.2 N·m | 6.6° |
| Mix B (Light+Boots) (`mix_light_top_boots`) | 234/234 | 1.299 m/s (2.91 mph) | 1.867 m/s (4.18 mph) | 113.3 N·m | 8.9° |
| Mini Skirt + Heels (`mini_skirt_heels`) | 108/108 | 1.448 m/s (3.24 mph) | 1.976 m/s (4.42 mph) | 105.1 N·m | 8.3° |
| Wedding Dress + Train (`wedding_dress_train`) | 108/108 | 1.018 m/s (2.28 mph) | 1.755 m/s (3.93 mph) | 102.0 N·m | 7.2° |

## 13-Target Summary (Simulation Estimates, 100% Strict, 0 Errors)

| Target | Strict | Top Sprint Sustained | Top Sprint Peak | Max Knee RMS | Max End Tilt |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `six_foot_L_ref` | 108/108 | 1.543 m/s (3.45 mph) | 2.278 m/s (5.10 mph) | 113.7 N·m | 9.3° |
| `FS-S-male` | 108/108 | 0.775 m/s (1.73 mph) | 1.528 m/s (3.42 mph) | 99.5 N·m | 5.7° |
| `FS-S-female` | 144/144 | 1.028 m/s (2.30 mph) | 1.615 m/s (3.61 mph) | 97.2 N·m | 8.3° |
| `FS-HD-S-male` | 108/108 | 0.909 m/s (2.03 mph) | 1.489 m/s (3.33 mph) | 100.7 N·m | 8.5° |
| `FS-HD-S-female` | 144/144 | 0.975 m/s (2.18 mph) | 1.523 m/s (3.41 mph) | 98.9 N·m | 9.2° |
| `FS-M-male` | 108/108 | 1.265 m/s (2.83 mph) | 1.941 m/s (4.34 mph) | 107.0 N·m | 6.6° |
| `FS-M-female` | 144/144 | 1.284 m/s (2.87 mph) | 1.867 m/s (4.18 mph) | 104.6 N·m | 7.5° |
| `FS-HD-M-male` | 108/108 | 1.423 m/s (3.18 mph) | 2.003 m/s (4.48 mph) | 104.8 N·m | 5.3° |
| `FS-HD-M-female` | 144/144 | 1.448 m/s (3.24 mph) | 1.976 m/s (4.42 mph) | 104.2 N·m | 8.1° |
| `FS-L-male` | 108/108 | 1.299 m/s (2.91 mph) | 1.839 m/s (4.11 mph) | 113.3 N·m | 6.0° |
| `FS-L-female` | 144/144 | 1.859 m/s (4.16 mph) | 2.416 m/s (5.40 mph) | 111.1 N·m | 6.2° |
| `FS-HD-L-male` | 108/108 | 0.962 m/s (2.15 mph) | 1.667 m/s (3.73 mph) | 112.8 N·m | 5.9° |
| `FS-HD-L-female` | 144/144 | 1.097 m/s (2.45 mph) | 1.742 m/s (3.90 mph) | 112.2 N·m | 8.9° |

![Visual #7: Unit-1 Step 9 variable-speed locomotion ladder](../../sim/mujoco/step9_10764_variable_speed/results/variable_speed_ladder_10764.svg)

Folder index and file list: `sim/mujoco/step9_10764_variable_speed/README.md`.

BASELINE.md is not changed. No held-out evaluation set was run (`HOLD`, `FRESH`, `FLOOR_EVAL*`, `STAND_EVAL9`, `eval_sets9`, `eval_sets10`, stair held-out). No hardware or approved spec change.

