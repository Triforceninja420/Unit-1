# Step 9: Variable-Speed Locomotion Ladder (107.64 kg basis, ESTIMATE)

> **Dec 30, 2026 note:** the Step 5 and Step 6 models this ladder builds on were regenerated with T-800 proportions. The 1,620/1,620 result below was measured on the old proportions. On the T-800 body only `FS-L-male` (bare) has been retuned so far, with the opt-in `STEP9_T800_V1` (see the last row of the file table; practice strict counts walk 20, fast walk 20, jog 15, run 16, sprint 18, transition 19 out of 20, ESTIMATE). The other 12 targets and the Step 8 outfits are TODO. A V2 retune toward 20/20 is in progress.

Unified variable-speed humanoid locomotion controller and verified results for Unit-1 across all **13 full-size targets** (`six_foot_L_ref` + 12 full-size variants S/M/L × Standard/HD × Male/Female) and all **8 Step 8 garment sets** (bare, Tier 1 flip-flops, Tier 2 sneakers, Tier 3 heavy+boots+gloves, Mix A heavy top+flip-flops, Mix B light top+boots, mini skirt+heels, and wedding dress+train).

**Linux-canonical verification result: 1,620/1,620 upright, 1,620/1,620 strict (100.0%, 0 errors)** across 540 model-outfit-profile cells × 3 practice seeds (`seed0`, `seed1`, `seed2`). All metrics are MuJoCo simulation **ESTIMATES** using honest rated B-lite torque-speed curves; all held-out evaluation sets remain untouched.

## Files

| Path | Description |
| :--- | :--- |
| `step9_lib.py` | Unified variable-speed SLIP/Raibert + analytical world-frame 2-link IK + swing-leg retraction + Step 8 garment feedforward locomotion library |
| `scripts/verify_step9_1620.py` | Canonical Linux 1,620-run verification harness (max 8 workers) |
| `results/step9_final_cfg.json` | All 540 locked per-(target, outfit, tier) parameter & profile specs |
| `results/step9_verify_1620_summary.json` | Verified 1,620-run summary broken down by speed tier, outfit, and target |
| `results/variable_speed_ladder_10764.svg` | Visual #7 summary chart of speed tiers and garment matrix |
| `results/step9_t800_cfg_v1.json` | Opt-in `STEP9_T800_V1` variable-speed config for T-800-proportioned `FS-L-male` (bare outfit, all 6 tiers): zeros swing adduction (`adduct_0=adduct_k=adduct_max=0`) for the narrower 206.5 mm hips and tunes run/sprint placement (`k_half=0.39`, `x_bias=-0.045`, `k_hp_prop=175.0`, `push_k=9.5`). Practice verification (ESTIMATE): 18/18 strict on standard 3 seeds (`seed0..2`), 108/120 strict (115/120 upright) across all 20 practice seeds; run 1.07 m/s median (1.87 m/s peak), sprint 1.08 m/s median (1.88 m/s peak). `results/step9_final_cfg.json` remains untouched. |
| `results/step9_t800_cfg_v2.json` | Opt-in `STEP9_T800_V2` variable-speed config for T-800-proportioned `FS-L-male` (bare outfit, all 6 tiers): **120/120 strict (100%)** across all 20 practice seeds (tier1 20/20, tier2 20/20, tier3 20/20 via `adduct_0=-0.030`, tier4 20/20 via `dz_slip=0.17`, tier5 20/20 via `qd_gain=0.18, dz_slip=0.16`, tier6 20/20 via `adduct_0=-0.015`). V1 and `results/step9_final_cfg.json` remain untouched. |
