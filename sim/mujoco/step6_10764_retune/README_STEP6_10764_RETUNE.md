# README_STEP6_10764_RETUNE.md — Roadmap Step 6 knee walking retuned on the 107.64 kg scaled walking models (MuJoCo ESTIMATE)

> **Dec 30, 2026 note:** the 13 walking models in `models/` were regenerated with T-800 proportions (local commit `e2e4dd5`; mass scale now k = 1.1522466562, `six_foot_L_ref` 110.27 kg, ESTIMATE). The scores below were measured on the old proportions and describe that earlier body. On the T-800 body only `FS-L-male` has been retuned so far, with the opt-in `RETUNE_T800_V1` (practice flat walk 18/20 strict, ESTIMATE; see `README.md`). The other 12 targets are TODO. A V2 retune toward 20/20 is in progress.

**Date:** 2026-12-21 (PT)
**Branch:** `jaden/step6-10764-complete`
**Status:** Step 6 Milestone 3 verified on Linux canonical. The 19-run flat battery on `six_foot_L_ref` (110.99 kg) is **19/19 upright and 19/19 strict, 0 errors**. The 13-target matrix (39 runs) is **39/39 upright and 39/39 strict**, with **0 errors**: all 13 of 13 targets are 3/3 upright and 3/3 strict. Across both batteries that is **58/58 upright and 58/58 strict, 0 errors** (MuJoCo simulation ESTIMATES). All simulation numbers are MuJoCo simulation ESTIMATES on practice sets only (`eval_sets8` ROBUST + TUNE). Held-out sets untouched.

## Layout

The original Step 6 code and write-up sat only on the local branch `jaden/roadmap-2026-12-18` and were never on `main`. They are added here as copies, the same way PR #97 added the Step 5 Milestone 3k controller copy.

| Path | What it is |
| :--- | :--- |
| `roadmap_step6_knee_walk.py` | Byte-identical copy of the original Step 6 closed-loop knee walking retune (md5 `b8ce9084f68e1a11245b3e0546b8a4c3`), from local commit `c1b8ef2` on `jaden/roadmap-2026-12-18`. |
| `models/<target>/clrfull_L/unit1_L.xml`, `unit1_L.meta.json` | The 13 walking models with every body mass and inertia scaled uniformly by k = 107.64 / 93.417498 = 1.1522466562 since the Dec 30, 2026 T-800 reproportioning (k = 107.64 / 95.757019 = 1.1240951483 before), so `FS-L-male` compiles to 107.64 kg, with the `link_mm` fix. See `README.md`. |
| `models/manifest_10764.json` | Per-model masses, link lengths, scaling parameters and XML MD5s. |
| `README.md` | Model scaling notes and per-model masses (ESTIMATE). |
| `configs/cfg_m2_best.json` | Milestone 2 per-target retune config (17/19 battery, 29/39 matrix strict, ESTIMATE). |
| `configs/cfg_m3_final.json` | **Final Step 6 Milestone 3 per-target config** (md5 `9e1d6fe4d55ea9495c0d0e183fa4eb02`): knee settings plus gait, pose and offset overrides for each of the 13 targets. |
| `eval/build_models_10764.py` | Builds the 13 scaled walking models and the manifest. |
| `eval/step6_10764_runner.py` | Linux-canonical runner for the 107.64 kg baseline, the 19-run battery and the 13-target matrix, and the inverse-dynamics envelope (practice sets only, held-out refused). |
| `eval/m2_speed_probe.py`, `eval/m2_speed_probe2.py` | Closed-loop DCM fast-walk speed ladder probes. |
| `results/baseline_10764_linkfix/battery19.json` | 107.64 kg baseline battery after the `link_mm` fix: v4 skin 18/19, Step 6 default knee retune 7/19 (ESTIMATE). |
| `results/baseline_10764_linkfix/matrix13.json` | 107.64 kg baseline matrix after the `link_mm` fix: v4 skin 12/39 upright, 11/39 strict; Step 6 default knee retune 15/39 upright, 12/39 strict (ESTIMATE). |
| `results/baseline_10764_linkfix/envelope.json` | Inverse-dynamics actuator envelope at 1.35, 2.0, 2.5 and 3.0 m/s on all 13 scaled models (ESTIMATE). |
| `results/m2_verified_linuxcanon/battery19.json`, `matrix13.json` | Milestone 2 verified results: 17/19 battery, 35/39 upright and 29/39 strict matrix (ESTIMATE). |
| `results/speed_probe/speed_probe_10764.json`, `speed_probe2_10764.json` | Speed ladder results (ESTIMATE). |
| `results/verified_linuxcanon/battery19.json` | **Final Milestone 3** 19-run battery: 19/19 upright, 19/19 strict (ESTIMATE). |
| `results/verified_linuxcanon/matrix13.json` | **Final Milestone 3** 13-target matrix: 39/39 upright, 39/39 strict (ESTIMATE). |
| `results/verified_linuxcanon/m3_summary.json` | Final Milestone 3 summary (ESTIMATE). |

The Step 6 write-ups are `docs/sim/ROADMAP_STEP6_KNEE_WALK.md` (original Step 6, original-mass models) and `docs/sim/ROADMAP_STEP6_10764_M3_KNEE_WALK.md` (107.64 kg Milestone 3).

## Scores (Linux-canonical, MuJoCo ESTIMATE)

| Stage | 19-run battery upright / strict | 13-target matrix upright | 13-target matrix strict |
| :--- | ---: | ---: | ---: |
| Baseline, Step 6 default knee retune (107.64 kg, link_mm fix) | 7/19 / 7/19 | 15/39 | 12/39 |
| Milestone 2 | 17/19 / 17/19 | 35/39 | 29/39 |
| **Milestone 3 (final)** | **19/19 / 19/19** | **39/39** | **39/39** |

Final Milestone 3 knee checks: battery knee RMS mean/max 87.92 / 91.33 N·m and matrix knee RMS max 95.5 N·m (under the 120 N·m EC-A13720 continuous rating); knee peak speed max 13.09 rad/s on both (under the 13.195 rad/s no-load speed); battery knee peak torque 358.2 N·m (at the firmware cap).

## Path note

The scripts and the manifest contain absolute paths from the build machine (`/workspace/handoff/u1_review_1217` for the read-only repo modules and `/workspace/unit1_step6/...` for the working models and outputs). They are committed byte-identical to the files used for the verification.
