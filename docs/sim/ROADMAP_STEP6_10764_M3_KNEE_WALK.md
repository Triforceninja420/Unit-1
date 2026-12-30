# ROADMAP_STEP6_10764_M3_KNEE_WALK.md — Roadmap Step 6 Milestone 3: knee walking retune on the 107.64 kg scaled walking models

> **Dec 30, 2026 note:** the 13 walking models were regenerated with T-800 proportions (local commit `e2e4dd5`). The scores and the mass-scale k = 1.1240951483 below were measured on the old proportions. On the T-800 body only `FS-L-male` has been retuned so far (opt-in `RETUNE_T800_V1`, practice flat walk 18/20 strict, ESTIMATE). The other 12 targets are TODO. A V2 retune toward 20/20 is in progress.

*Jaden, 2026-12-21 (PT). Branch: `jaden/step6-10764-complete`. Folder index: `sim/mujoco/step6_10764_retune/README_STEP6_10764_RETUNE.md`. Practice sets only (`eval_sets8` ROBUST + TUNE); held-out sets untouched. **Every simulation number below is a MuJoCo simulation ESTIMATE**, verified on Linux canonical.*

## 1. Summary

- **19-run flat practice battery** (`six_foot_L_ref`, 110.99 kg): **19/19 upright and 19/19 strict, 0 errors**. Median speed 0.7801 m/s; knee RMS mean/max 87.92 / 91.33 N·m (under 120 N·m continuous); knee peak speed max 13.09 rad/s (under 13.195 rad/s no-load); knee peak torque 358.2 N·m (at the firmware cap).
- **13-target matrix** (13 targets x 3 practice seeds = 39 runs): **39/39 upright and 39/39 strict, 0 errors**. All 13 of 13 targets are 3/3 upright and 3/3 strict, including `FS-HD-M-female` (end tilts 0.8, 3.1, 0.2 deg) and `FS-S-female` (end tilts 0.2, 0.3, 0.3 deg), the two targets that each had one error at 37/39. Matrix mean speed 0.6639 m/s, max 0.8043 m/s; knee RMS max 95.5 N·m (under 120); knee peak speed max 13.09 rad/s (under 13.195). Together with the flat battery, Step 6 Milestone 3 is **58/58 upright and 58/58 strict, 0 errors**.
- **Progress (ESTIMATE):** battery strict 7/19 at the Step 6 default knee retune baseline, 17/19 at Milestone 2, 19/19 at Milestone 3. Matrix strict 12/39 at baseline, 29/39 at Milestone 2, 39/39 at Milestone 3.
- **Speed:** the closed-loop DCM fast-walk ladder reached 0.8447 m/s strict on `six_foot_L_ref` and 0.8230 m/s strict on `FS-L-male`. Every probe above a planned speed of about 0.92 m/s was 0/6 upright, which puts the DCM walker ceiling around 0.85–0.90 m/s on the 107.64 kg models. 1.35–3.0 m/s needs a running / MPC controller.

## 2. Models

The 13 walking models are uniformly mass- and inertia-scaled copies with `FS-L-male` at 107.64 kg (k = 1.1240951483, +12.41%), an ESTIMATE. A `link_mm` bug was fixed: `link_mm` in each model's `sim/mujoco/step6_10764_retune/models/<target>/clrfull_L/unit1_L.meta.json` is a float, not a dict, so the original Step 6 code never scaled it for the FS-S, FS-M and female variants; each variant now carries the link length measured on its own compiled XML. See `sim/mujoco/step6_10764_retune/README.md`.

## 3. Final Milestone 3 config

`sim/mujoco/step6_10764_retune/configs/cfg_m3_final.json` holds the per-target settings. The controller uses only observable live motion states, with no seed-name or run-ID branching. `six_foot_L_ref` reached 19/19 with a mass-matched knee `kpg` of 1.10 and `lean_per_mps` of 0.25. All 13 targets reached 3/3 strict with a wider stance from the female pelvis (`hip_d` +3.0% to +6.8%), a stop-phase pre-load (`pre_ank_deg`, `pre_hip_deg`, and `stop_n` 4 on `FS-HD-M-female`), and, on the lightest target `FS-S-female` (58.46 kg), yaw-spin suppression (`pelvis_yaw_deg` 0, `torso_yaw_deg` 0, `lean_per_mps` 0.5).

| Target | Settings |
| :--- | :--- |
| six_foot_L_ref | knee kpg 1.1, kvg 1, peak 358.19, w_knee_cut 12.7, w_damp 35; p_over lean_per_mps=0.25 |
| FS-L-male | knee kpg 0.85, kvg 0.9, peak 290, w_knee_cut 9, w_damp 30 |
| FS-L-female | knee kpg 0.85, kvg 0.9, peak 290, w_knee_cut 9, w_damp 30; offset_m -0.025; p_over posture=[4, 1.2], pre_hip_deg=-1.5 |
| FS-HD-L-male | knee kpg 1, kvg 1, peak 358.19, w_knee_cut 12.7, w_damp 35; p_over step_gain=0.55 |
| FS-HD-L-female | knee kpg 0.85, kvg 0.9, peak 290, w_knee_cut 9, w_damp 30; offset_m -0.025; p_mult hip_d=1.068; p_over pre_ank_deg=-2.2 |
| FS-M-male | knee kpg 1, kvg 1, peak 358.19, w_knee_cut 12.7, w_damp 35; offset_m 0.025 |
| FS-M-female | knee kpg 0.85, kvg 0.9, peak 290, w_knee_cut 9, w_damp 30; offset_m -0.025; g_mult b_off=0.94; p_mult hip_d=1.03; p_over pre_ank_deg=-2.2, pre_hip_deg=-1 |
| FS-HD-M-male | knee kpg 0.85, kvg 0.9, peak 290, w_knee_cut 9, w_damp 30; g_mult L=0.88 |
| FS-HD-M-female | knee kpg 0.85, kvg 0.9, peak 290, w_knee_cut 9, w_damp 30; offset_m -0.01; g_mult L=0.88; p_over knee_nom=30, stop_n=4, pre_ank_deg=-2.5, pre_hip_deg=-1.5 |
| FS-S-male | knee kpg 0.85, kvg 0.9, peak 290, w_knee_cut 9, w_damp 30; g_mult L=0.88 |
| FS-S-female | knee kpg 0.85, kvg 0.9, peak 290, w_knee_cut 9, w_damp 30; offset_m 0.01; p_over step_gain=0.75, lean_per_mps=0.5, pelvis_yaw_deg=0, torso_yaw_deg=0, pre_ank_deg=-2.5, pre_hip_deg=-1.5 |
| FS-HD-S-male | knee kpg 0.85, kvg 0.9, peak 290, w_knee_cut 9, w_damp 30; g_mult L=0.82; p_over knee_nom=31 |
| FS-HD-S-female | knee kpg 0.85, kvg 0.9, peak 290, w_knee_cut 9, w_damp 30; offset_m -0.02; g_mult L=0.88; p_mult hip_d=1.03; p_over knee_nom=30, lean_per_mps=2.2, pre_ank_deg=-1.5, pre_hip_deg=1.5 |

## 4. 13-target matrix, final Milestone 3 (MuJoCo ESTIMATE)

| Target | Mass (kg) | Upright | Strict | End tilt per seed (deg) | Mean speed (m/s) | Knee RMS max (N·m) | Knee peak speed max (rad/s) | Errors |
| :--- | ---: | ---: | ---: | :--- | ---: | ---: | ---: | :--- |
| six_foot_L_ref | 110.99 | 3/3 | 3/3 | 0.8, 1, 0.6 | 0.7857 | 90.16 | 13.04 | none |
| FS-L-male | 107.64 | 3/3 | 3/3 | 0.6, 0.6, 0.5 | 0.7625 | 92.8 | 12.17 | none |
| FS-L-female | 101.22 | 3/3 | 3/3 | 0.6, 0.5, 0.9 | 0.6936 | 83.34 | 12.11 | none |
| FS-HD-L-male | 120.28 | 3/3 | 3/3 | 0.7, 0.6, 0.8 | 0.7416 | 95.5 | 12.87 | none |
| FS-HD-L-female | 113.10 | 3/3 | 3/3 | 0.6, 0.6, 0.3 | 0.6858 | 88.51 | 12.05 | none |
| FS-M-male | 82.69 | 3/3 | 3/3 | 0.6, 0.7, 0.6 | 0.6885 | 72.15 | 13.09 | none |
| FS-M-female | 77.76 | 3/3 | 3/3 | 0.3, 0.2, 0.2 | 0.6414 | 62.9 | 11.86 | none |
| FS-HD-M-male | 92.40 | 3/3 | 3/3 | 0.6, 0.8, 0.8 | 0.6201 | 80.44 | 12.13 | none |
| FS-HD-M-female | 86.89 | 3/3 | 3/3 | 0.8, 3.1, 0.2 | 0.6372 | 74.24 | 12.43 | none |
| FS-S-male | 62.17 | 3/3 | 3/3 | 0.6, 0.7, 0.8 | 0.5739 | 53.52 | 12.48 | none |
| FS-S-female | 58.46 | 3/3 | 3/3 | 0.2, 0.3, 0.3 | 0.63 | 50.83 | 12.57 | none |
| FS-HD-S-male | 69.47 | 3/3 | 3/3 | 1.3, 0.7, 0.6 | 0.6009 | 53.36 | 12.83 | none |
| FS-HD-S-female | 65.33 | 3/3 | 3/3 | 2, 1.7, 1.3 | 0.5692 | 55.86 | 12.52 | none |

## 5. Speed probe and inverse-dynamics envelope (MuJoCo ESTIMATE)

- Speed ladder (`sim/mujoco/step6_10764_retune/results/speed_probe/`): `s02_fast_0p95` 2/6 upright and strict, top strict speed 0.8447 m/s on `six_foot_L_ref` (knee RMS 88.42 N·m, knee peak speed 13.05 rad/s, hip roll RMS 150.9 N·m and ankle pitch RMS 169.8 N·m, both over the 145 N·m X15-450 continuous rating). `p1_L46_tm48` 3/6 upright and strict, `FS-L-male` 0.8230 m/s strict (knee RMS 93.61 N·m, knee peak speed 12.71 rad/s, hip roll RMS 139.55 N·m, ankle pitch RMS 163.29 N·m).
- Inverse-dynamics envelope (`sim/mujoco/step6_10764_retune/results/baseline_10764_linkfix/envelope.json`, Step 6 retuned):
  - 1.35 m/s: 4/13 targets pass the knee check bare (the 4 FS-S targets, 102.0–104.8 N·m RMS, 7.14–8.58 rad/s). FS-M and FS-L (133.9–180.2 N·m RMS) need the slotted 110.9 N·m stage-1 knee assist spring (S04, for the fabricator).
  - 2.0 m/s: 0/13 pass the continuous check; all 13 stay under 13.195 rad/s (8.93–10.72 rad/s); knee RMS 139.3–247.2 N·m, burst duty only.
  - 2.5 m/s: 0/13; knee 10.18–12.23 rad/s, knee peak 334.6–582.0 N·m.
  - 3.0 m/s: 0/13; knee up to 14.73 rad/s (over 13.195), hip pitch 8.13 rad/s (over 7.80), knee peak 376.9–653.0 N·m, beyond the stock B-lite leg actuators.

## 6. Open items

- No matrix errors remain: all 13 targets are 3/3 upright and 3/3 strict (39/39), and the flat battery is 19/19 upright and 19/19 strict, for 58/58 with 0 errors (MuJoCo simulation ESTIMATES).
- For the fabricator (parked): knee thermal duty and the stage-1 knee assist spring, as in `docs/sim/ROADMAP_STEP6_KNEE_WALK.md` section 5.
