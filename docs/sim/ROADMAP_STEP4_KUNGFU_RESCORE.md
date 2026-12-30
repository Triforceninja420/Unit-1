# ROADMAP_STEP4_KUNGFU_RESCORE.md — kung fu re-score at the 20/20 bar under compliant skin, self-collision and 11 deg shoulder roll (Roadmap Step 4)

> **Dec 30, 2026 note:** the six-foot L Scenario C reference was reproportioned to the T-800 rig (95.6963 kg, ESTIMATE; was 98.74 kg). The masses and kung fu scores below describe the old proportions, and kung fu has not been retuned on the T-800 body yet (TODO).

Jaden, 2026-12-18. Roadmap Step 4: re-score the 11 kung fu forms at the 20/20 bar (20 practice perturbations per form, 100/100 per form across the five weight models) under the committed harness physics: compliant 2 mm Dragon Skin 10 skin (eab1314), body-to-body self-collision (ea87103) and the 11 deg outward shoulder-roll start pose (bfa4a4c). Every sim number here is a MuJoCo ESTIMATE; nothing has been built or measured. Script: sim/mujoco/roadmap_step4_kf_rescore.py. The kung fu controller and every move definition are used exactly as committed (no rebuild, no retune: that is Step 5). The committed harness sim/mujoco/kungfu_zerofall.py is not edited. Only the 20 practice perturbations (seed0-seed4, seed7-seed11, knee, mass, friction and combined runs) are used; no held-out eval set is imported or run.

## 1. Targets and method

- **Six-foot L reference:** the harness reads its five weight models m104-m109 from out-of-repo folders that are not on this box, so the reference is the repo six-foot L Scenario C model sim/mujoco/models/six_foot_L_scenarioC/clrfull_L (98.74 kg before the harness ceiling sole plates, 100.70 kg with them, ESTIMATE), put through the harness build() unchanged. The per-weight 100/100 check across m104-m109 is therefore not repeated here; each target is scored 20/20 per form.
- **12 core parametric variants** of sim/mujoco/fullsize_parametric.py: FS-S / FS-M / FS-L and FS-HD-S / FS-HD-M / FS-HD-L, male and female frames. The variant XML goes through the same harness build() (ceiling sole plates on yaw pivots, rigid toes / wrists / forearm rolls, unlimited joint ranges).
- **Parametric adaptation** (only size-dependent constants scale, with s = variant sole-to-crown / reference sole-to-crown): ceiling sole plate 0.40 x 0.22 m, its +30 mm forward offset, plate mass and inertia, and the sole pad stiffness scale with s (lengths x s, mass x s^3, inertia x s^5); 2 mm joint sleeves scale radius x s (HD: 5 mm skin); absolute height thresholds scale with s (C1 pelvis floor 0.538 m, early-stop pelvis 0.35 m, swing-foot lift 0.06 m); absolute force thresholds scale with s^3 (15 N / 30 N / 60 N contact sensing, 20 N non-foot contact threshold, 50 N landing detection). The fictional-ceiling torque / speed rows (C6) stay the six-foot L rows for every variant, because no per-size ceiling exists.
- **Not scaled:** other absolute length thresholds of the rubric stay at the six-foot L values for every variant: C1b reference-minus-actual pelvis drop 0.20 m, C2 slip 20 mm and lift 5 mm, C3 / C7 COM deviation 0.05 m, C4 / C7 CoP and ZMP margins 10 / 5 mm, and the sweep height tolerance 0.05 m. For the smaller sizes these are relatively stricter (C2, C3, C4, C7) or looser (C1b).
- **Self-collision logging:** every control tick, contacts where neither geom is the floor are counted (body-to-body, including the ceiling sole plates, which can touch a shank or the other plate). Arm-leg contacts are the subset with an upper arm / forearm / hand on one side and a thigh / shank / pelvis / plate / foot on the other. The minimum arm-leg clearance (the Step 3 metric, fullsize_parametric.arm_leg_clearance) is sampled every 10 control ticks.
- **Matrix:** 13 targets x 11 forms x 20 practice perturbations = 2,860 runs, 7 worker processes, about 39 minutes. Rows were appended to a cache outside the repo as they finished, and a rerun skips rows already written.

## 2. Harness and script bugs found

1. **Committed harness init-order bug (kungfu_zerofall.py, from eab1314).** run() executes the line that sets the block-form-check body id and clears the form-check log before the model m and the log dict L exist, so every committed kung fu run raises UnboundLocalError; the harness evaluate() then records clean=False, fall=True. The Step 4 script moves that one statement to just after L is created, at run time only. The harness file is unchanged, so running kungfu_zerofall.py directly still fails until the harness is fixed in a separate commit.
2. **Step 4 script sole-plate scaling bug (fixed before the matrix ran).** The script adapted each parametric target's ceiling sole plate from the harness sole half-size kf.HL / kf.HW, but apply_scale() overwrites those with the previous target's scaled size in the same worker. In the smoke test, every parametric target after the first in a process got a sole plate scaled by the wrong factor (for example FS-L female sole half-length 0.1632 m instead of 0.1980 m). Fixed by scaling from the unscaled base size; all 12 parametric built models were then checked to have sole half-size 0.20 x s by 0.11 x s m. No matrix results were produced before the fix.
3. **Resume support added.** The original run command always appended, so a rerun after an interruption would have duplicated rows. It now skips completed rows, drops partial lines and error rows (errors are retried), and STEP4_TARGETS=<comma list> limits a batch to named targets. A rerun after completion reported 0 jobs to run and left the results file byte-identical.

## 3. Results per target (MuJoCo ESTIMATE, 220 runs per target)

"Falls" is the harness fall flag, which is a C1 failure (sim fall, pelvis below the floor, pelvis drop, non-foot contact or tilt over 45 deg); "sim_fall" counts runs where the sim itself fell (pelvis below the early-stop height or tilt over 70 deg).

| Target | Mass kg | Clean runs / 220 | Falls (C1 fail) | sim_fall | Forms at 20/20 | Self-contact runs / 220 | Arm-leg contact runs / 220 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| six_foot_L_ref | 100.70 | 80 | 110 | 101 | 4/11 | 120 | 119 |
| FS-S male | 56.83 | 62 | 132 | 128 | 3/11 | 140 | 138 |
| FS-S female | 53.54 | 60 | 116 | 114 | 3/11 | 161 | 161 |
| FS-HD-S male | 63.33 | 63 | 115 | 103 | 3/11 | 140 | 134 |
| FS-HD-S female | 59.64 | 60 | 115 | 110 | 3/11 | 161 | 161 |
| FS-M male | 75.27 | 61 | 124 | 114 | 3/11 | 140 | 140 |
| FS-M female | 70.88 | 60 | 94 | 90 | 3/11 | 161 | 160 |
| FS-HD-M male | 83.91 | 60 | 104 | 99 | 3/11 | 140 | 140 |
| FS-HD-M female | 79.00 | 60 | 101 | 97 | 3/11 | 161 | 159 |
| FS-L male | 97.69 | 80 | 105 | 102 | 4/11 | 120 | 119 |
| FS-L female | 91.98 | 61 | 89 | 87 | 3/11 | 161 | 161 |
| FS-HD-L male | 108.93 | 80 | 107 | 107 | 4/11 | 120 | 118 |
| FS-HD-L female | 102.55 | 82 | 89 | 86 | 4/11 | 146 | 146 |

Total: 869 clean of 2,860 runs (ESTIMATE). No run errored.

## 4. Clean runs per form (of 20, MuJoCo ESTIMATE)

| Form | six-foot L ref | FS-S male | FS-S female | FS-HD-S male | FS-HD-S female | FS-M male | FS-M female | FS-HD-M male | FS-HD-M female | FS-L male | FS-L female | FS-HD-L male | FS-HD-L female |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| horse_stance | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 |
| inward_block | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 |
| low_block | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 |
| straight_punch | 20 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 20 | 1 | 20 | 20 |
| crane_stance | 0 | 2 | 0 | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| rising_block | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| punch_combo | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| roundhouse | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| low_sweep | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| spinning_heel_kick | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| jump_kick | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Reading (ESTIMATE):
- **No target reaches the 20/20 bar on every form.** The best is 4 of 11 forms at 20/20 (six-foot L reference, FS-L male, FS-HD-L male, FS-HD-L female). Every other variant reaches 3 of 11.
- **horse_stance, inward_block and low_block** are 20/20 on every target, with 0 self-contacts.
- **straight_punch** is 20/20 on the reference and the male L variants and FS-HD-L female, 1/20 on FS-L female, and 0/20 on all S and M variants. On S and M the failures are mostly falls plus C4 and C6 (shoulder pitch speed, shoulder yaw RMS, hip yaw speed); FS-L female fails C6 in 15/20 and C4 in 9/20 without falling.
- **rising_block** never falls, but fails C6 in 20/20 runs on every target, always R_shoulder_pitch:speed (the right shoulder pitch exceeds its ceiling speed row).
- **crane_stance** is 0-3/20. On the female S, M and L standard and HD-S / HD-M frames it fails only C4 (CoP / ZMP margin) in 20/20 runs and does not fall; on the male frames and the reference it mostly falls or fails C3-C6.
- **punch_combo, roundhouse, low_sweep, spinning_heel_kick and jump_kick** are 0/20 on every target, with falls in most runs and C6, C10 and self-contact in nearly every run.

## 5. Female arm-leg clearance (MuJoCo ESTIMATE)

Step 3 static check at the 11 deg start pose: female arm-leg clearance 3.07-3.68 mm vs male 17.28-20.75 mm; six-foot L reference 20.97 mm.

| Target | horse_stance minimum arm-leg clearance, median [lowest run] mm | horse_stance runs with arm-leg contact / 20 | rising_block runs with arm-leg contact / 20 | straight_punch runs with arm-leg contact / 20 |
| :--- | ---: | ---: | ---: | ---: |
| six_foot_L_ref | 17.38 [14.04] | 0 | 0 | 0 |
| FS-S male | 14.51 [11.57] | 0 | 0 | 19 |
| FS-S female | 0.30 [-2.72] | 6 | 5 | 20 |
| FS-HD-S male | 14.50 [11.57] | 0 | 0 | 17 |
| FS-HD-S female | 0.29 [-2.72] | 6 | 5 | 20 |
| FS-M male | 15.90 [12.72] | 0 | 0 | 20 |
| FS-M female | 0.28 [-2.99] | 6 | 5 | 19 |
| FS-HD-M male | 15.86 [12.72] | 0 | 0 | 20 |
| FS-HD-M female | 0.25 [-2.99] | 6 | 5 | 18 |
| FS-L male | 17.23 [13.89] | 0 | 0 | 0 |
| FS-L female | 0.19 [-3.27] | 6 | 5 | 20 |
| FS-HD-L male | 17.16 [13.89] | 0 | 0 | 0 |
| FS-HD-L female | 0.12 [-3.27] | 6 | 5 | 5 |

Finding (ESTIMATE): the female gap closes further in motion. In horse_stance, a form that is 20/20 clean on every target, the female frames come within a median 0.12-0.30 mm of arm-leg contact, and 6 of 20 runs on every female variant have forearm-thigh contact (mostly R_forearm-R_thigh), up to about 3 mm penetration. The male variants and the reference keep 11.6-17.4 mm and have no arm-leg contact in horse_stance. Female rising_block, inward_block and low_block also show arm-leg contact in 5 of 20 runs, while the male variants show none. Because horse_stance still scores clean, the rubric does not penalise these contacts; they are logged here only. Across all forms, 146-161 of 220 runs per female variant have self-contact, against 120-140 per male variant. Design options (shoulder-roll start angle, arm path, or female frame widths) are left for Step 5 and for Craig's design choice; nothing was changed here.

## 6. Regenerate (from sim/mujoco)

    python3 roadmap_step4_kf_rescore.py run OUT.jsonl 20 7
    python3 roadmap_step4_kf_rescore.py summarize OUT.jsonl OUT.json

Caches and results go to STEP4_CACHE (default /tmp/unit1_roadmap_step4), outside the repo. STEP4_REF_ROOT overrides the reference model root if the m104-m109 roots are restored.

For the fabricator: nothing here is a procurement or bench-test item.
