# Step 10: Full Human Range of Motion (107.64 kg basis, ESTIMATE)

> **Dec 30, 2026 note:** the underlying full-size models were regenerated with T-800 proportions. The results below were measured on the old proportions and have not been re-verified on the T-800 body.

Whole-body range-of-motion controller and verified results for Unit-1 across all **13 full-size targets** (`six_foot_L_ref` + 12 full-size variants S/M/L × Standard/HD × Male/Female), all **8 Step 8 garment sets** (bare, Tier 1 flip-flops, Tier 2 sneakers, Tier 3 heavy+boots+gloves, Mix A heavy top+flip-flops, Mix B light top+boots, mini skirt+heels, and wedding dress+train) and **8 full-body ROM profiles**.

**Linux-canonical verification result: 2,160/2,160 upright, 2,160/2,160 strict (100.0%, 0 errors)** across 720 model-outfit-profile cells × 3 practice seeds (`seed0`, `seed1`, `seed2`). The 720 cells are the 90 valid model-outfit pairs (13 models × 6 unisex outfits + 6 female models × 2 women's outfits) × 8 ROM profiles. All metrics are MuJoCo simulation **ESTIMATES** using honest rated B-lite torque-speed curves; all held-out evaluation sets remain untouched.

## ROM profiles

| Profile | Motion | Strict |
| :--- | :--- | ---: |
| `rom1_deep_squat` | Flat-foot deep squat & stand recovery | 270/270 |
| `rom2_lunges_3way` | Forward, lateral & reverse lunge triad | 270/270 |
| `rom3_torso_4axis` | Torso forward flexion, backward extension, lateral bend & axial twist | 270/270 |
| `rom4_upper_body_reach` | Overhead, lateral, rear arm, elbow, wrist & head/neck ROM | 270/270 |
| `rom5_hip_mobility_3d` | Standing single-leg 3D hip flexion, extension, abduction & rotation | 270/270 |
| `rom6_kneel_floor_recover` | Low floor-touch crouch / ball-of-foot kneel & stand-up recovery | 270/270 |
| `rom7_single_leg_balance_reach` | Left & right single-leg balance with arm reach | 270/270 |
| `rom8_full_rom_flow` | Smooth continuous full-body ROM flow | 270/270 |

## Worst-case hardware metrics across all 2,160 runs

| Metric | Worst case | Limit |
| :--- | ---: | ---: |
| Knee RMS torque | 86.7 N·m | ≤ 120 N·m |
| Knee speed | 7.00 rad/s | < 13.195 rad/s |
| End tilt (mean over last 0.5 s) | 9.35° | ≤ 10.0° |
| Stage clearance | 200.0 mm (no stage contact recorded in any run) | ≥ required clearance (min margin 137.3 mm) |

## Files

| Path | Description |
| :--- | :--- |
| `step10_lib.py` | Full-ROM controller: 8 ROM profiles, closed-loop CoM/attitude balance from live states, Step 8 garment feedforward |
| `scripts/verify_step10_2160.py` | Canonical Linux 2,160-run verification harness (max 8 workers) |
| `results/step10_final_cfg.json` | All 720 locked per-(target, outfit, profile) parameter overrides (empty object = profile defaults) |
| `results/step10_verify_2160_summary.json` | Verified 2,160-run summary by seed, profile, outfit and target |

Write-up: `docs/sim/ROADMAP_STEP10_10764_FULL_ROM.md`. Invariant tests: `test/sim/test_step10_full_rom.py`.

Re-run the verification from the repository root:

```
python3 sim/mujoco/step10_10764_full_rom/scripts/verify_step10_2160.py --procs 8
```
