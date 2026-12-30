# ROADMAP_STEP5_M1_KUNGFU_CONTROLLER.md — rebuilt whole-body kung fu controller, Milestone 1: stances, blocks, crane stance and straight punch (Roadmap Step 5)

> **Dec 30, 2026 note:** the full-size models were regenerated with T-800 proportions. The kung fu scores below were measured on the old proportions, and the kung fu controllers have not been retuned on the T-800 body yet (TODO).

Jaden, 2026-12-18. Roadmap Step 5, Milestone 1 (docs/HANDOFF_2026-12-16.md section 1, item 4): rebuild the whole-body kung fu controller and lock horse_stance, inward_block, low_block, straight_punch, rising_block and crane_stance to 20/20 on the 20 practice perturbations. Scored on the same 13 targets and the same physics as Step 4 (docs/sim/ROADMAP_STEP4_KUNGFU_RESCORE.md): compliant 2 mm Dragon Skin 10 skin (5 mm on HD), body-to-body self-collision, the torque-speed envelope, and the outward shoulder-roll start pose. Every sim number here is a MuJoCo ESTIMATE; nothing has been built or measured. Script: sim/mujoco/roadmap_step5_kf_controller.py. Only the 20 practice perturbations are used; no held-out eval set is imported or run. The Step 4 size scaling, targets and self-collision logging are reused from sim/mujoco/roadmap_step4_kf_rescore.py.

## 1. Design picks (Milestone 1)

1. **Harness init-order fix, committed.** sim/mujoco/kungfu_zerofall.py run() used the block-form-check body id `m` and the log dict `L` before they exist (from eab1314), so every direct harness run raised UnboundLocalError (Step 4 section 2). The one statement is moved to just after `L` is created. No other harness line changes.
2. **Female arm-leg clearance: female start-pose outward shoulder roll 15.0 deg** (Option A, the recommended pick), +4.0 deg over the 11.0 deg kept on the male variants and the six-foot L reference. The Step 3 female frame widths are unchanged. Static start-pose arm-leg clearance (mj_geomDistance, ESTIMATE): female variants 3.07-3.69 mm at 11 deg, 33.10-39.75 mm at 15 deg; male variants 17.28-20.75 mm and the reference 20.97 mm at 11 deg.
3. **Trajectory shaper (move_def_m1), two forms only:**
   - rising_block: the return stroke is lengthened from 0.30 s (2.05 -> 2.35 s) to 0.45 s (2.05 -> 2.50 s), so the right shoulder pitch stays under its C6 speed row. The outward block (1.5 -> 1.9 s), the strikes and the C10 form_check are unchanged.
   - crane_stance: a crane-wing arm guard is added (shoulder pitch -0.6, outward shoulder roll +-0.55, elbow -1.1 rad) from 1.5 s, held while the right leg is lifted, and released at 5.7 s. The leg keyframes and timings are unchanged. crane_stance has no strikes and no form_check.
4. **Whole-body controller (KungFuControllerM1, a subclass of the harness WBC):**
   - size-scaled CoP margin min(0.03 x s, 0.25 x HW) and unilateral normal-force floor 30 x s^3 N, with s = variant sole-to-crown / reference sole-to-crown;
   - shoulder-yaw posture weight lowered from 300 to 20, so recoil recovery does not saturate the shoulder-yaw ceiling;
   - cosine-ramped damped recoil absorption after an impact (0.55 s window, absorption weight 0.03, damping 10.0), plus a +0.30 rad outward shoulder-roll bell on the struck hand's arm;
   - stronger COM and tilt feedback inside the post-impact window (kc 20, dc 7, COM weight 200, tilt weight 200);
   - lift-off re-basing of the swing-leg reference, blended out over 0.5 s after a foot leaves the floor.
5. **Logging fix in the Step 5 script.** The script read the self-contact counter from a key that does not exist, so the stored `self_contacts` field is 0 in every Milestone 1 row. The per-run `self_pairs`, `arm_leg_contacts` and `self_max_pen_mm` fields were reset per run and are correct; self-contact runs below are counted from `self_pairs`. The key is fixed for later runs; the benchmark was not rerun, because the fix only changes that logged field.

## 2. Matrix

13 targets (six-foot L reference, repo Scenario C model, plus FS-S / FS-M / FS-L and FS-HD-S / FS-HD-M / FS-HD-L, male and female) x 6 Milestone 1 forms x 20 practice perturbations = 1,560 runs. The run was interrupted at 906 rows and resumed: the resume step kept the 906 existing rows byte-identical, skipped them, and ran the remaining 654 with 7 workers. Final file: 1,560 rows, 1,560 unique (target, form, perturbation) keys, 0 duplicates, 0 errors. A rerun after completion reported 0 jobs and left the file byte-identical.

## 3. Results per target, 6 Milestone 1 forms (MuJoCo ESTIMATE, 120 runs per target)

| Target | Step 4 clean / 120 | Milestone 1 clean / 120 | Milestone 1 falls | Milestone 1 forms at 20/20 | M1 runs with self-contact | M1 runs with arm-leg contact |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| six_foot_L_ref | 80 | 118 | 0 | 5/6 | 0 | 0 |
| FS-S male | 62 | 100 | 18 | 5/6 | 20 | 14 |
| FS-S female | 60 | 100 | 20 | 5/6 | 20 | 10 |
| FS-HD-S male | 63 | 100 | 1 | 5/6 | 20 | 0 |
| FS-HD-S female | 60 | 100 | 15 | 5/6 | 20 | 7 |
| FS-M male | 61 | 111 | 0 | 5/6 | 20 | 1 |
| FS-M female | 60 | 100 | 0 | 5/6 | 20 | 0 |
| FS-HD-M male | 60 | 120 | 0 | 6/6 | 20 | 0 |
| FS-HD-M female | 60 | 113 | 0 | 5/6 | 20 | 0 |
| FS-L male | 80 | 119 | 0 | 5/6 | 0 | 0 |
| FS-L female | 61 | 120 | 0 | 6/6 | 20 | 0 |
| FS-HD-L male | 80 | 117 | 1 | 5/6 | 1 | 1 |
| FS-HD-L female | 82 | 120 | 0 | 6/6 | 0 | 0 |

Total: 1,438 of 1,560 clean (ESTIMATE), against 869 of 1,560 on the same 6 forms in Step 4 (which is also the Step 4 total of 869 of 2,860, because the other 5 forms were 0/20 everywhere). Milestone 1 self-contact runs are runs with any logged self-contact pair; on the S and M variants all 20 of them are straight_punch runs, and the single FS-HD-L male run is a crane_stance fall.

## 4. Clean runs per form (of 20, MuJoCo ESTIMATE): Step 4 -> Milestone 1

| Target | horse_stance | inward_block | low_block | rising_block | crane_stance | straight_punch |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| six_foot_L_ref | 20 -> 20 | 20 -> 20 | 20 -> 20 | 0 -> 20 | 0 -> 18 | 20 -> 20 |
| FS-S male | 20 -> 20 | 20 -> 20 | 20 -> 20 | 0 -> 20 | 2 -> 20 | 0 -> 0 |
| FS-S female | 20 -> 20 | 20 -> 20 | 20 -> 20 | 0 -> 20 | 0 -> 20 | 0 -> 0 |
| FS-HD-S male | 20 -> 20 | 20 -> 20 | 20 -> 20 | 0 -> 20 | 3 -> 20 | 0 -> 0 |
| FS-HD-S female | 20 -> 20 | 20 -> 20 | 20 -> 20 | 0 -> 20 | 0 -> 20 | 0 -> 0 |
| FS-M male | 20 -> 20 | 20 -> 20 | 20 -> 20 | 0 -> 20 | 1 -> 20 | 0 -> 11 |
| FS-M female | 20 -> 20 | 20 -> 20 | 20 -> 20 | 0 -> 20 | 0 -> 20 | 0 -> 0 |
| FS-HD-M male | 20 -> 20 | 20 -> 20 | 20 -> 20 | 0 -> 20 | 0 -> 20 | 0 -> 20 |
| FS-HD-M female | 20 -> 20 | 20 -> 20 | 20 -> 20 | 0 -> 20 | 0 -> 20 | 0 -> 13 |
| FS-L male | 20 -> 20 | 20 -> 20 | 20 -> 20 | 0 -> 20 | 0 -> 19 | 20 -> 20 |
| FS-L female | 20 -> 20 | 20 -> 20 | 20 -> 20 | 0 -> 20 | 0 -> 20 | 1 -> 20 |
| FS-HD-L male | 20 -> 20 | 20 -> 20 | 20 -> 20 | 0 -> 20 | 0 -> 17 | 20 -> 20 |
| FS-HD-L female | 20 -> 20 | 20 -> 20 | 20 -> 20 | 0 -> 20 | 2 -> 20 | 20 -> 20 |
| **All targets / 260** | 260 -> 260 | 260 -> 260 | 260 -> 260 | 0 -> 260 | 8 -> 254 | 81 -> 144 |

Reading (ESTIMATE):
- **Milestone 1 is not locked yet.** 3 of 13 targets reach 20/20 on all 6 forms: FS-HD-M male, FS-L female and FS-HD-L female. The other 10 reach 5 of 6.
- **horse_stance, inward_block, low_block and rising_block** are 20/20 on every target. rising_block went from 0/20 to 20/20 everywhere with the slower return stroke.
- **crane_stance** went from 8/260 to 254/260. The 6 misses are all mass-error perturbations: six-foot L reference mass +4 % (C4) and +6 % (C3, C4), FS-L male mass +6 % (C3, C4), FS-HD-L male mass +3 % and +4 % (C4) and mass +6 % (fall). The handoff's mass-error compensation item is still open for these.
- **straight_punch** went from 81/260 to 144/260. It is 20/20 on the reference, FS-HD-M male and all four L variants. It is 0/20 on all four S variants (falls in 18, 20, 1 and 15 of 20; C3, C4 and C6 in 20/20, with the punch overspeeding and shoulder-yaw saturation) and 0/20 on FS-M female (no falls; C6 in 20/20, C4 in 19/20, C3 in 11/20). FS-M male is 11/20 (C4 in 9) and FS-HD-M female 13/20 (C4 in 7), with no falls.

## 5. Female forearm-thigh contact (MuJoCo ESTIMATE)

| Target | Step 4 horse_stance runs with forearm-thigh contact / 20 | M1 horse_stance / 20 | Step 4 inward_block, low_block, rising_block / 20 each | M1 inward_block, low_block, rising_block / 20 each | M1 straight_punch runs with forearm-thigh contact / 20 | M1 straight_punch runs with arm-leg contact / 20 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| FS-S female | 6 | 0 | 5 | 0 | 1 | 10 |
| FS-HD-S female | 6 | 0 | 5 | 0 | 3 | 7 |
| FS-M female | 6 | 0 | 5 | 0 | 0 | 0 |
| FS-HD-M female | 6 | 0 | 5 | 0 | 0 | 0 |
| FS-L female | 6 | 0 | 5 | 0 | 0 | 0 |
| FS-HD-L female | 6 | 0 | 5 | 0 | 0 | 0 |

Finding (ESTIMATE): with the 15 deg female start roll, no female run of horse_stance, inward_block, low_block, rising_block or crane_stance has any arm-leg contact. Forearm-thigh contact remains only in straight_punch falls on the female S variants (1 and 3 of 20), where the robot falls. The male S variant also has forearm-thigh contact in 2 of 20 straight_punch runs, and arm-leg contact in 14 of 20 (FS-S female 10, FS-HD-S female 7, FS-M male 1), all in straight_punch runs that fail. Separately, straight_punch logs R_hand-head contact in 20/20 runs on every S and M variant and on FS-L female, including runs that score clean (for example FS-HD-M male, deepest logged overlap 1.47 mm); the rubric does not penalise it.

## 6. Next: Milestone 2

Close the Milestone 1 straight_punch gap on the S variants, FS-M female, FS-M male and FS-HD-M female, and the crane_stance mass-error misses, then take punch_combo (fast-arm stability, the 0.12 s extension) to 20/20, per docs/HANDOFF_2026-12-16.md. Milestone 3 then covers roundhouse, low_sweep, spinning_heel_kick and jump_kick.

## 7. Regenerate (from sim/mujoco)

    python3 roadmap_step5_kf_controller.py run OUT.jsonl m1 20 7
    python3 roadmap_step5_kf_controller.py summarize OUT.jsonl OUT.json

Caches and results go to STEP5_CACHE (default the unit1_roadmap_step5 folder in the system temp directory), outside the repo. STEP5_TARGETS=<comma list> limits a batch to named targets.

For the fabricator: nothing here is a procurement or bench-test item.
