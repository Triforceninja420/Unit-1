# ROADMAP_STEP5_M3_KUNGFU_KICKS.md — Whole-Body Kung Fu Controller Milestone 3: Kicks Phase 1 (All 4 Kick Forms Across All 13 Parametric Frames)

> **Dec 30, 2026 note:** the full-size models were regenerated with T-800 proportions. The kung fu scores below were measured on the old proportions, and the kung fu controllers have not been retuned on the T-800 body yet (TODO).

**Date:** 2026-12-19 (PT)
**Branch:** `jaden/roadmap-2026-12-18`
**Script:** `sim/mujoco/roadmap_step5_kf_controller.py` (`scope=m3`)
**Note:** Every simulation number in this document is a MuJoCo **ESTIMATE**. Practice perturbations only (the 20 `RUNS` in `sim/mujoco/kungfu_zerofall.py`); held-out evaluation sets and `sim/mujoco/kungfu_zerofall.py` defaults are untouched.

## 1. Scope & Vocabulary Audit (Kicks vs. Throws)

- **Vocabulary check:** `sim/mujoco/kungfu_zerofall.py` defines **11 forms total**: the 7 forms locked at **1,820 / 1,820 clean (100%, 0 falls)** in Step 5 M2d (`horse_stance`, `inward_block`, `low_block`, `rising_block`, `crane_stance`, `straight_punch`, `punch_combo`) plus **4 kick forms**: `roundhouse`, `low_sweep`, `spinning_heel_kick`, and `jump_kick`. **No throw forms exist** in `sim/mujoco/kungfu_zerofall.py`; throws remain a separate future specification.
- **Matrix:** 13 targets (`six_foot_L_ref` + 12 parametric full-size variants: FS-S/M/L and FS-HD-S/M/L, male and female) × 4 kick forms × 20 practice perturbations = **1,040 runs, 0 errors** (cached outside the repo in `/tmp/unit1_roadmap_step5_m3/m3_kicks.jsonl`).
- **Zero M2d regression verified:** 21 / 21 clean, 0 falls, 0 self-contacts, 0 arm-leg contacts across all 7 locked M2d forms on `six_foot_L_ref`, `FS-S-male`, and `FS-L-female` (`seed0`); `KungFuControllerM3` delegates all non-kick forms directly to `KungFuControllerM2`.
- **Mass-scaled kick impulse:** Consistent with Craig-approved M2c/M2d (`STEP5_SCALE_IMPULSE_BY_MASS=1`), each 40.0 N·s kick impulse scales proportionally by body mass `J = 40.0 * (m / m_ref)` with `m_ref = 100.699 kg` (`six_foot_L_ref`).

## 2. Milestone 3 Controller & Trajectory Changes

1. **High martial-arts arm guard (`KICK_GUARD`):** Added `L/R_shoulder_pitch = -1.1`, `L/R_shoulder_roll = ±0.45`, `L/R_elbow = -1.6` to all 4 kick forms in `move_def_m3`. In the Step 4 baseline, arms hung straight down (`S()`) directly in the path of the kicking right leg, causing 480–3,400 arm-leg contact ticks per run, blocking kick height/speed (C10), and saturating shoulder actuators (C6). Because `R_foot` kinematics are independent of arm joints, C10 reference height and speed are unchanged.
2. **Stance-knee height stabilization (`KungFuControllerM3`):** In `sim/mujoco/kungfu_zerofall.py`, `WBC.W['comz'] = 20.0` is unused in `solve()` and `joint_ss_stance = 0.05` is too weak to hold pelvis height under single-support dynamic kicks, causing stance-knee buckling (`C1a/C1b`). Adding stance `L_knee` posture support (`w = 4.0` in `ss` / `2.0` in `ds,land` on `roundhouse`; `0.6` on `spinning_heel_kick`) eliminates stance buckling on `roundhouse`.
3. **Smoother `roundhouse` chamber/retract + extension tracking:** Chamber lengthened `0.35 s -> 0.55 s` and retract/land smoothed `0.35 s / 0.65 s` while keeping the exact `0.19 s` kick extension, pose, and C10 speed reference unchanged; `R_knee` gets boosted tracking (`w = 80`, `kp = 1500`, `kd = 75`) during the extension window and gentle kicking-leg recoil absorption (`absorb_kd = 3.5`, `w_ab = 2.0`, `0.35 s` ramp) after impact.
4. **Symmetric `low_sweep` crouch prep:** Both legs crouch symmetrically (`L/R_knee = 0.9`, `L/R_hip_pitch = -0.55`, `L/R_ankle_pitch = -0.4`) during double support before single-support lift-off, with `KF_LIFT_T = 0.15 s`.
5. **`spinning_heel_kick` pivot yaw isolation:** Raising `L_hip_yaw` weight to `15.0` in single support forces the 360 deg spin onto the unlocked left sole pivot rather than saturating `L_hip_yaw` speed.
6. **`jump_kick` double-support push-off boost:** Raising leg tracking weight to `40.0` (`kp = 1200`, `kd = 60`) during double-support takeoff improves jump push-off and cuts landing peaks on small frames (`FS-S` down to `1.22–3.87 BW`, passing C9 in 43/260 runs).

## 3. Per-Form Summary vs. Step 4 Baseline (MuJoCo ESTIMATE, 260 runs per form)

In Step 4 baseline, all 4 kick forms scored **0 / 260 clean**, with falls in nearly every run and heavy arm-leg self-collisions.

| Form | Clean (/260) | No-Fall C1 (/260) | CoP OK (`C4_cop_ok`) | C2 Slip/Lift | C3 COM | C4 CoP+ZMP | C5 Lean | C6 Ceil | C7 Recov | C8 Gap | C9 Land | C10 Strike | Self-Contact Runs | Arm-Leg Contact Runs |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `roundhouse` | 0 | **205** (78.8%) | **165** (63.5%) | **258** | **148** | 0 | **238** | **207** | 40 | **252** | **260** | 0 | 56 | **31** |
| `low_sweep` | 0 | 13 (5.0%) | 100 (38.5%) | 141 | 35 | 0 | 156 | 57 | 94 | 165 | 260 | **110** | 237 | 55 |
| `spinning_heel_kick` | 0 | 0 (0.0%) | **165** (63.5%) | 132 | 3 | **100** | **218** | 6 | 0 | **217** | 260 | 0 | 161 | **27** |
| `jump_kick` | 0 | 0 (0.0%) | 54 (20.8%) | **260** | 0 | 16 | 0 | 0 | 0 | **240** | 43 | 0 | 260 | 55 |
| **Total (1,040 runs)** | **0** | **218** | **484** | **791** | **186** | **116** | **612** | **270** | **134** | **874** | **823** | **110** | **714** | **168** |

## 4. Per-Target Breakdown (MuJoCo ESTIMATE, 20 practice perturbations per target)

### 4.1 `roundhouse` (205 / 260 no-fall; 0/20 arm-leg contact on both FS-S female frames)

| Target | Clean | No-Fall (C1) | CoP OK | C2 | C3 | C5 | C6 | C7 | C10 | Self Runs | Arm-Leg Runs |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `six_foot_L_ref` | 0/20 | 13/20 | 2/20 | 20/20 | 11/20 | 17/20 | 11/20 | 0/20 | 0/20 | 7/20 | 3/20 |
| `FS-S-male` | 0/20 | 17/20 | 19/20 | 20/20 | 12/20 | 17/20 | 19/20 | 0/20 | 0/20 | 3/20 | 2/20 |
| `FS-S-female` | 0/20 | **20/20** | **20/20** | **20/20** | 16/20 | **20/20** | **20/20** | 19/20 | 0/20 | **0/20** | **0/20** |
| `FS-HD-S-male` | 0/20 | 18/20 | **20/20** | 20/20 | 13/20 | 19/20 | 19/20 | 0/20 | 0/20 | 2/20 | 1/20 |
| `FS-HD-S-female` | 0/20 | **20/20** | **20/20** | **20/20** | 16/20 | **20/20** | **20/20** | 19/20 | 0/20 | **0/20** | **0/20** |
| `FS-M-male` | 0/20 | 15/20 | **20/20** | 20/20 | 12/20 | 17/20 | 17/20 | 0/20 | 0/20 | 5/20 | 3/20 |
| `FS-M-female` | 0/20 | 18/20 | **20/20** | 20/20 | 16/20 | 19/20 | 18/20 | 1/20 | 0/20 | 2/20 | 2/20 |
| `FS-HD-M-male` | 0/20 | 15/20 | **20/20** | 20/20 | 12/20 | 18/20 | 19/20 | 0/20 | 0/20 | 5/20 | 3/20 |
| `FS-HD-M-female` | 0/20 | 18/20 | **20/20** | 20/20 | 16/20 | **20/20** | 19/20 | 1/20 | 0/20 | 2/20 | 2/20 |
| `FS-L-male` | 0/20 | 14/20 | 3/20 | 20/20 | 11/20 | 18/20 | 13/20 | 0/20 | 0/20 | 7/20 | 4/20 |
| `FS-L-female` | 0/20 | 12/20 | 0/20 | 19/20 | 1/20 | 17/20 | 14/20 | 0/20 | 0/20 | 8/20 | 4/20 |
| `FS-HD-L-male` | 0/20 | 14/20 | 1/20 | 20/20 | 11/20 | 18/20 | 12/20 | 0/20 | 0/20 | 6/20 | 4/20 |
| `FS-HD-L-female` | 0/20 | 11/20 | 0/20 | 19/20 | 1/20 | 18/20 | 6/20 | 0/20 | 0/20 | 9/20 | 4/20 |

### 4.2 `low_sweep`, `spinning_heel_kick`, and `jump_kick` (highlights across 13 targets, ESTIMATE)

- **`low_sweep`:** C10 strike height + speed passes in **110 / 260 runs** (including **20/20** on `FS-S-male` and `FS-HD-S-male`, **18–19/20** on `FS-S-female` / `FS-HD-S-female`, and **16/20** on `FS-M-female`), and `C4_cop_ok` passes in **100 / 260** (including **20/20** on `FS-HD-M-male`). Remaining `C1` failures are predominantly crouch-height sinking (`C1a = 241`, `C1b = 222`; 91 runs complete all ticks without `sim_fall`) and `R_hip_yaw:speed` (171/260).
- **`spinning_heel_kick`:** Arm-leg contacts dropped to **27 / 260 runs** (0/20 on `FS-L-male` and `FS-HD-M-female`), `C4_cop_ok` passes in **165 / 260** (16–19/20 on all S and M frames), and full **C4 (CoP + ZMP)** passes in **100 / 260**. Every run still triggers `C1a/sim_fall` right around the 360 deg spin peak (`t ≈ 2.4–2.6 s`) because the `7.39 rad/s` spin induces centrifugal stance-knee buckling and `R_hip_roll:speed` / `L_hip_yaw:speed` C6 violations.
- **`jump_kick`:** `C2` passes **260 / 260** and `C8` passes **240 / 260**; `C9` (`land_peak_bw <= 3.0`) passes **43 / 260** (all on S frames; min `1.22 BW`, overall median `18.14 BW`, max `67.20 BW`). All runs still fail `C1`/`C5`/`C6`/`C10` due to insufficient double-support takeoff impulse, mid-air 40 N·s impulse pitch-back, and rigid-impact landing spikes on the 2 mm skin sole plate.

## 5. Fundamental Physics & Rubric Bounds Identified (for Craig / Milestone 3b)

1. **Single-support `C4` COM-ZMP vs. `C3` (5 cm) under a 40 N·s (0.01 s) kick impulse:**
   - A mass-scaled `40.0 N·s` impulse produces a whole-body COM velocity jump `Δv = J / m = 40.0 / 100.7 = 0.397 m/s` in single support.
   - To keep linear COM-ZMP (`zmp = c[:2] - c[2]/(g + ca[2]) * ca[:2]`) inside the 10 mm single-support lateral margin (`HW = 0.11 * s`), lateral COM deceleration is bounded by `|a_y| <= g * (HW - 0.010) / c_z ≈ 0.98–1.00 m/s²`.
   - Stopping `Δv = 0.397 m/s` within `1.00 m/s²` requires `d = Δv² / (2 a_max) = 0.079 m = 7.9 cm` — exceeding the `5.0 cm` C3 COM-deviation bar even for an ideal point mass, and any faster braking (`|a| >= 1.58 m/s²` to stay inside `5.0 cm`) violates the 10 mm single-support ZMP margin for > 10 ms even while physical `CoP` stays cleanly inside the sole (`C4_cop_ok = 20/20` on all S and M frames on `roundhouse`).
2. **`roundhouse` C10 world-frame foot speed vs. fixed-pelvis `kinematic_ref`:**
   - During the `0.19 s` extension, `R_knee` tracks the reference peak velocity to **99.6%** (`-14.82` vs. `-14.88 rad/s`), and foot height hits `98–101%` of reference. However, `kinematic_ref` holds the pelvis rigidly fixed while physical COM conservation counter-moves the pelvis backward by `~1.0–1.5 m/s` during the fast shank swing, leaving world-frame `R_foot` speed `6–10%` below `0.95 * vref`.
3. **`jump_kick` C9 landing impact (`<= 3.0 BW`) and aerial trajectory:**
   - Needs a dedicated vertical-momentum takeoff phase (`jcom[2]` upward impulse) + mid-air angular-momentum compensation + active compliant landing impedance (ankle/knee absorption) to reach C10 kick height and keep landing GRF `<= 3.0 BW` across M and L frames.

## 6. Recommended Next Steps (Milestone 3b)

1. **Design / rubric review with Craig (optional, no criteria weakened without explicit approval):**
   - Decide whether single-support kicks should keep `40 N·s` over `0.01 s` with a wider C3 pre-load / ZMP-CoP separation, or use a longer contact duration / kick-impulse envelope matching compliant-skin foot impact.
   - Confirm whether `roundhouse` C10 should allow a brief hip-turn / chamber-extension re-timing (analogous to M2d's punch extension) or pelvis-frame speed measurement.
2. **Controller follow-up (Milestone 3b):**
   - `roundhouse`: shorten `land_t` / `KF_LAND` coordination to raise C7 from 40/260 to 260/260 and tune L-frame CoP margin (`copmg`) to bring L frames up to FS-S/FS-M's 20/20 no-fall / 20/20 CoP-OK level.
   - `low_sweep`: add a dedicated `jcom[2]` vertical pelvis-height task (using the existing `W['comz']` weight) so the crouched stance leg holds `pz > 0.538 * s` without stiffening `L_knee` against COM tracking.
   - `spinning_heel_kick` & `jump_kick`: add `jcom[2]` vertical takeoff/stance-height control and active compliant landing impedance.


## 7. Milestone 3b Retune Results (2026-12-19, MuJoCo ESTIMATE)

**Matrix:** All 13 targets (`six_foot_L_ref` + 12 parametric FS-S/M/L & FS-HD-S/M/L male/female frames) × 4 kick forms × 20 practice perturbations = **1,040 runs, 0 errors** (cached outside the repo in `/tmp/unit1_roadmap_step5_m3b/m3b_kicks.jsonl`, using Craig-approved mass-scaled impulse `J = 40.0 * (m / m_ref)` with `m_ref = 100.699 kg`).
**Zero M2d regression verified:** **21 / 21 clean, 0 falls, 0 self-contacts, 0 errors** across all 7 locked M2d forms (`six_foot_L_ref`, `FS-S-male`, `FS-L-female`, `seed0`); `KungFuControllerM3` delegates all non-kick forms identically to `KungFuControllerM2`.

### 7.1 Milestone 3b Controller & Trajectory Upgrades

1. **In-QP `shoulder_yaw` torque regularization (`w_tsy = 0.35`, `w[shoulder_yaw] = 0.5`)** across all 4 kicks to suppress reaction-wheel torque spikes on the 14 N·m RMS cap.
2. **`roundhouse`:** Size-scaled single-support COM stiffness (`kc = 45..65` in impact / `60..70` nominal, `dc = 12..16` / `16..18`, `wC = 600..800`), wider L-frame CoP margin (`copmg = min(0.032 * s, 0.28 * HW)`), stronger `R_knee` extension tracking (`kp = 2000, kd = 65, w = 120`), and crisper retraction/lowering (`t4 = t3 + 0.55 s`) so double-support settles before the C7 `t_hit + 2.0 s` check.
3. **`low_sweep`:** Dedicated pelvis-height task (`jp[2]`, `w = 80`, `kp = 80, kd = 18`, `az` clipped to `±4.5 m/s²`) active during double-support crouch and single-support sweep (`phase != 'land'`) plus slightly shallower crouch (`kn = 0.80`) to keep `pz` above the `0.538 m` C1a bar without inducing stand-up lift-off.
4. **`spinning_heel_kick`:** Staged 1.35 s spin (`5.35 rad/s < 6.5 rad/s` `hip_yaw` ceiling, cutting centrifugal load ~48%), disabled lift-off Cartesian brake (`KF_LIFT_T = 0.0`), free-pivot single-support yaw coasting (`w_yaw = 0` when `piv['L'] == 'free'`), and stance-knee support (`w[L_knee] = 2.5` in `ss`, `2.0` in `ds,land`).
5. **`jump_kick`:** Crouch `c = 0.85`, takeoff timed at peak upward CoM velocity (`t0 + 0.13 s`) driven by a vertical CoM takeoff velocity task (`jcom[2]`, `vz_to = 1.35 * sqrt(s)`, `w = 300`), symmetric bent-knee landing pose `L`, soft contact damping (`kcv = 6.0` for first 80 ms of touchdown), compliant leg gains + `jp[2]` landing damper (`w = 120`), and explicit per-foot GRF cap (`fz <= 1.15 * m * g`) in `Gi`.

### 7.2 Before-vs-After Summary (MuJoCo ESTIMATE, 260 runs per form, 1,040 total)

| Form | Phase | Clean (/260) | Upright C1 (/260) | CoP OK (`C4_cop_ok`) | C2 Slip/Lift | C3 COM | C4 CoP+ZMP | C5 Lean | C6 Ceil | C7 Recov | C8 Gap | C9 Land | C10 Strike | Self Runs | Arm-Leg Runs |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `roundhouse` | M3 Phase 1 | 0 | 205 (78.8%) | 165 (63.5%) | 258 | 148 | 0 | 238 | 207 | 40 | 252 | 260 | 0 | 56 | 31 |
| `roundhouse` | **M3b** | 0 | **244 (93.8%)** | **178 (68.5%)** | **260** | 142 | 0 | **245** | **216** | **206** | 238 | **260** | **20** | **35** | **21** |
| `low_sweep` | M3 Phase 1 | 0 | 13 (5.0%) | 100 (38.5%) | 141 | 35 | 0 | 156 | 57 | 94 | 165 | 260 | 110 | 237 | 55 |
| `low_sweep` | **M3b** | 0 | **123 (47.3%)** | 51 (19.6%) | **189** | **72** | 0 | **167** | 6 | **119** | **202** | **260** | **239** | **172** | 99 |
| `spinning_heel_kick` | M3 Phase 1 | 0 | 0 (0.0%) | 165 (63.5%) | 132 | 3 | 100 | 218 | 6 | 0 | 217 | 260 | 0 | 161 | 27 |
| `spinning_heel_kick` | **M3b** | 0 | **127 (48.8%)** | 92 (35.4%) | **258** | **44** | 0 | 142 | 0 | **101** | 47 | **260** | 0 | 250 | 135 |
| `jump_kick` | M3 Phase 1 | 0 | 0 (0.0%) | 54 (20.8%) | 260 | 0 | 16 | 0 | 0 | 0 | 240 | 43 | 0 | 260 | 55 |
| `jump_kick` | **M3b** | 0 | **214 (82.3%)** | **140 (53.8%)** | **260** | **31** | 8 | **233** | **68** | **210** | 213 | 0 | 0 | **250** | 67 |
| **Total (/1,040)** | M3 Phase 1 | 0 | 218 (21.0%) | 484 (46.5%) | 791 | 186 | 116 | 612 | 270 | 134 | 874 | 823 | 110 | 714 | 168 |
| **Total (/1,040)** | **M3b** | **0** | **708 (68.1%)** | 461 (44.3%) | **967** | **289** | 8 | **787** | **290** | **636** | 700 | 780 | **259** | **707** | 322 |

### 7.3 Per-Target Upright / CoP-OK / Key-Metric Breakdown (M3b, MuJoCo ESTIMATE, /20)

| Target | `roundhouse` C1 / CoP / C7 | `low_sweep` C1 / CoP / C10 | `spinning_heel_kick` C1 / CoP / C5 | `jump_kick` C1 / CoP / C7 |
| :--- | :---: | :---: | :---: | :---: |
| `six_foot_L_ref` | **20** / 4 / 17 | **20** / 0 / 19 | 4 / 0 / 4 | **20** / 5 / **20** |
| `FS-S-male` | **20** / **20** / 19 | 1 / 15 / **20** | 18 / 18 / 18 | 9 / 9 / 7 |
| `FS-S-female` | **20** / **20** / **20** | 3 / 19 / 18 | 12 / 15 / 14 | 3 / 9 / 3 |
| `FS-HD-S-male` | **20** / **20** / **20** | 9 / 4 / **20** | 13 / 17 / 13 | 12 / 15 / 11 |
| `FS-HD-S-female` | 18 / 18 / 18 | 0 / 12 / 19 | 10 / 18 / 12 | 10 / 17 / 9 |
| `FS-M-male` | 17 / 18 / 8 | 2 / 0 / **20** | **20** / 7 / **20** | **20** / 19 / **20** |
| `FS-M-female` | 18 / 19 / 13 | 5 / 0 / **20** | 10 / 10 / 10 | **20** / 17 / **20** |
| `FS-HD-M-male` | 17 / 19 / 5 | 6 / 1 / **20** | 5 / 1 / 6 | **20** / **20** / **20** |
| `FS-HD-M-female` | 16 / 18 / 14 | 6 / 0 / **20** | 9 / 6 / 11 | **20** / 18 / **20** |
| `FS-L-male` | **20** / 9 / 16 | 18 / 0 / 17 | 7 / 0 / 8 | **20** / 1 / **20** |
| `FS-L-female` | **20** / 9 / **20** | 16 / 0 / **20** | 11 / 0 / 10 | **20** / 3 / **20** |
| `FS-HD-L-male` | 19 / 1 / 17 | **20** / 0 / **20** | 5 / 0 / 9 | **20** / 3 / **20** |
| `FS-HD-L-female` | 19 / 3 / 19 | 17 / 0 / 6 | 3 / 0 / 7 | **20** / 4 / **20** |

### 7.4 Remaining Failure Modes & Root Causes (for M3c / Craig Review)

- **`roundhouse` (244/260 upright, 0/260 clean):** Remaining 16 falls occur under worst-case rotated strike perturbations (`seed2`, `seed10`, `mass_+6pct`) on M/HD-M frames. Full clean lock is still bounded by the Section 5 physics limits: single-support 40 N·s (0.01 s) COM-ZMP (`C4 = 0/260` despite `C4_cop_ok = 178/260`) and world-frame foot speed recoil (`C10 = 20/260`).
- **`low_sweep` (123/260 upright, 239/260 C10):** Strong size split — Large frames (`six_foot_L_ref`, `FS-L-*`, `FS-HD-L-*`) achieve **91/100 (91%) upright**, while S/M frames achieve **32/160 (20%)** because fixed `wPz = 80` is tuned for L-frame mass and over-drives lighter S/M frames at `phase = 'land'` touchdown (`C6` also sees `L_shoulder_yaw:rms` 193/260 and `R_hip_yaw:speed` 166/260).
- **`spinning_heel_kick` (127/260 upright, 101/260 C7):** Strong improvement on S and M frames (up to **20/20** on `FS-M-male`, **18/20** on `FS-S-male`), while heavier L/HD-L frames still tip on the free pivot under centrifugal asymmetry (3–11/20 upright) and `L_hip_yaw:speed` (252/260) still trips C6 when `w[L_hip_yaw] = 15.0` engages at single-support entry.
- **`jump_kick` (214/260 upright, 210/260 C7):** **180/180 (100%) upright and 180/180 (100%) C7** across all 9 M and L frames (`FS-M`, `FS-HD-M`, `FS-L`, `FS-HD-L`, `six_foot_L_ref`); remaining 46 falls are all on S frames (`34/80` upright) where `c = 0.85` still approaches the `0.538 m` C1a height floor on landing. Landing GRF median dropped from **18.14 BW to 10.80 BW** (min **3.67 BW**, max **40.35 BW** vs. 67.20 BW), but **0/260** pass `C9 <= 3.0 BW` because the rigid sole plate impacting the 2 mm skin at `~1.3 m/s` generates a 1–5 ms impact spike above 3.0 BW even under the QP's 1.15 BW/foot planned force cap.

## 8. Milestone 3c Follow-Up Retune (All 4 Kicks, Full 1,040-Run Re-Sweep — ESTIMATE)

Craig approved a Step 5 Milestone 3c follow-up retune targeting all four remaining M3b holdouts (`low_sweep` S/M falls & C6, `spinning_heel_kick` Large/HD-L stability & `L_hip_yaw:speed`, `jump_kick` 46 Small-frame falls & landing GRF, and `roundhouse` 16 M/HD-M falls) without altering `sim/mujoco/kungfu_zerofall.py` defaults, held-out eval sets, or any locked M2d non-kick form. Full 1,040-run cache staged outside the repo in `/tmp/unit1_roadmap_step5_m3c/m3c_kicks.jsonl` (**0 errors**). Zero M2d regression re-verified (**21 / 21 clean**, 0 falls, 0 self-contacts, 0 errors across `six_foot_L_ref`, `FS-S-male`, and `FS-L-female` `seed0`).

### 8.1 M3c Controller & Trajectory Changes (`sim/mujoco/roadmap_step5_kf_controller.py`)

1. **Single-support landing guard (non-jump kicks):** In `phase == 'land'` when only one foot is in contact (`nc == 1`), `KungFuControllerM3` holds `com_t` over the planted foot (until the returning foot touches down within 1.5 cm on `roundhouse`/`low_sweep`, or loads on `spinning_heel_kick`) so weight never shifts onto an unloaded foot.
2. **`roundhouse`:** Stiffened single-support and post-impact CoM bracing (`kc = 85`, `dc = 20`, `wC = 900`) and boosted `R_knee` extension tracking (`kp = 2200, kd = 60, w = 140`) so kick recoil does not push CoM past `L_foot`'s lateral edge during retraction.
3. **`low_sweep`:** Size-scaled pelvis-height gains (`wPz = fade * 80 * s^2`, `kpz = 60..80`, `dpz = 16..19`) with a smooth `0.60 s` landing fade instead of an abrupt shutoff, shallower crouch (`kn = 0.72`), gentler sweep yaw (`-0.50 -> +0.50 rad`), smoother `0.75 s` retraction (`ss = (sh + 0.1, sh + 2.05)`), `land`-phase knee support (`w = 2.0`), and a `5.2 rad/s` hip-yaw speed barrier.
4. **`spinning_heel_kick`:** Smooth `0.15 s` `L_hip_yaw` weight ramp at single-support entry (`w = 1 -> 15`), `5.2 rad/s` hip-yaw speed barrier, size-scaled stance knee support (`w[L_knee] = 2.5..3.5`), and single-support landing guard to stabilize heavy Large / HD-L frames on touchdown.
5. **`jump_kick`:** Size-scaled crouch depth (`c = 0.70` on FS-S to `0.82` on L, keeping FS-S comfortably above the `0.538 m` C1a height floor), softer vertical takeoff (`vz_to = 0.45 * sqrt(s)`, compact `0.17 s` flight), active upward knee-yield across touchdown (`L1 = 0.28 -> L2 = 0.78..0.90`), late-flight leg compliance (`t >= t_ld - 0.05 s`), and an `nc`-scaled landing GRF cap (`fz <= (2.4 / nc) * m * g`) with firmer post-touchdown catch (`w_leg = 0.25 -> 2.75`, `kp_l = 180 -> 700`) so single-foot touchdown never collapses Small frames.

### 8.2 M3b -> M3c Before-vs-After Summary (MuJoCo ESTIMATE, 260 runs per form, 1,040 total)

| Form | Phase | Clean (/260) | Upright C1 (/260) | CoP OK (`C4_cop_ok`) | C2 Slip/Lift | C3 COM | C4 CoP+ZMP | C5 Lean | C6 Ceil | C7 Recov | C8 Gap | C9 Land | C10 Strike | Self Runs | Arm-Leg Runs |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `roundhouse` | M3b | 0 | 244 (93.8%) | 178 (68.5%) | 260 | 142 | 0 | 245 | 216 | 206 | 238 | 260 | 20 | 35 | 21 |
| `roundhouse` | **M3c** | 0 | **246 (94.6%)** | 187 (71.9%) | 259 | 166 | 0 | 248 | 219 | 218 | 240 | 260 | 17 | 36 | 26 |
| `low_sweep` | M3b | 0 | 123 (47.3%) | 51 (19.6%) | 189 | 72 | 0 | 167 | 6 | 119 | 202 | 260 | 239 | 172 | 99 |
| `low_sweep` | **M3c** | 0 | **194 (74.6%)** | 101 (38.8%) | 227 | 185 | 0 | 202 | 179 | 5 | 79 | 260 | 260 | 206 | 65 |
| `spinning_heel_kick` | M3b | 0 | 127 (48.8%) | 92 (35.4%) | 258 | 44 | 0 | 142 | 0 | 101 | 47 | 260 | 0 | 250 | 135 |
| `spinning_heel_kick` | **M3c** | 0 | **129 (49.6%)** | 82 (31.5%) | 260 | 2 | 0 | 152 | 0 | 2 | 7 | 260 | 0 | 259 | 174 |
| `jump_kick` | M3b | 0 | 214 (82.3%) | 140 (53.8%) | 260 | 31 | 8 | 233 | 68 | 210 | 213 | 0 | 0 | 250 | 67 |
| `jump_kick` | **M3c** | 0 | **259 (99.6%)** | 111 (42.7%) | 260 | 217 | 1 | 260 | 259 | 226 | 207 | 0 | 0 | 82 | 29 |
| **Total (/1,040)** | M3b | 0 | 708 (68.1%) | 461 (44.3%) | 967 | 289 | 8 | 787 | 290 | 636 | 700 | 780 | 259 | 707 | 322 |
| **Total (/1,040)** | **M3c** | 0 | **828 (79.6%)** | 481 (46.3%) | 1006 | 570 | 1 | 862 | 657 | 451 | 533 | 780 | 277 | 583 | 294 |

### 8.3 Per-Target Breakdown (M3c, MuJoCo ESTIMATE, /20)

| Target | `roundhouse` C1 / CoP / C7 | `low_sweep` C1 / C6 / C10 | `spinning_heel_kick` C1 / CoP / C5 | `jump_kick` C1 / C6 / C7 |
| :--- | :---: | :---: | :---: | :---: |
| `six_foot_L_ref` | 19 / 6 / 15 | **20** / 19 / **20** | 10 / 0 / 12 | **20** / **20** / 18 |
| `FS-S-male` | **20** / **20** / **20** | **20** / **20** / **20** | 3 / 15 / 5 | **20** / **20** / 12 |
| `FS-S-female` | **20** / **20** / **20** | 19 / 19 / **20** | 14 / 17 / 17 | **20** / **20** / **20** |
| `FS-HD-S-male` | **20** / **20** / **20** | **20** / **20** / **20** | 9 / 15 / 12 | **20** / **20** / 19 |
| `FS-HD-S-female` | 19 / 19 / 19 | 19 / 19 / **20** | 13 / 19 / 15 | **20** / **20** / 19 |
| `FS-M-male` | **20** / **20** / 18 | 5 / 8 / **20** | 7 / 2 / 10 | **20** / **20** / 15 |
| `FS-M-female` | 16 / 19 / 14 | 4 / 5 / **20** | 15 / 8 / 16 | **20** / **20** / **20** |
| `FS-HD-M-male` | 17 / 17 / 9 | 2 / 10 / **20** | 5 / 5 / 8 | **20** / **20** / 16 |
| `FS-HD-M-female` | 16 / 16 / 13 | 5 / 0 / **20** | 15 / 1 / 15 | **20** / **20** / 18 |
| `FS-L-male` | **20** / 13 / 16 | **20** / **20** / **20** | 10 / 0 / 12 | **20** / **20** / 19 |
| `FS-L-female` | 19 / 11 / 19 | **20** / **20** / **20** | 10 / 0 / 11 | **20** / **20** / **20** |
| `FS-HD-L-male` | **20** / 2 / 16 | **20** / 0 / **20** | 10 / 0 / 11 | **20** / **20** / 13 |
| `FS-HD-L-female` | **20** / 4 / 19 | **20** / 19 / **20** | 8 / 0 / 8 | 19 / 19 / 17 |

### 8.4 Size / HD Highlights & Remaining Holdouts (MuJoCo ESTIMATE)

- **`jump_kick` (259 / 260 upright, 99.6%, +45 vs. M3b):** **80 / 80 (100%) on Small frames** (up from 34/80 — all 46 Small-frame falls eliminated), **80 / 80 (100%) on Medium**, **99 / 100 on Large**, **119 / 120 on HD**, **260 / 260 C5**, **259 / 260 C6** (up from 68), and self-contact runs cut from 250 to **82**. Small-frame median landing GRF dropped **36%** (`11.01 -> 7.03 BW`), overall p25 dropped `8.90 -> 7.51 BW`, and max dropped **36%** (`40.35 -> 25.90 BW`); overall median is `11.79 BW` (min `4.91 BW`, 0/260 `<= 3.0 BW` due to the 2 ms rigid sole-plate impact spike on the MuJoCo floor).
- **`low_sweep` (194 / 260 upright, 74.6%, +71 vs. M3b):** **100 / 100 (100%) on Large frames** (all 5 Large targets 20/20), **78 / 80 (97.5%) on Small frames** (up from 13/80 — `FS-S-male` 1->20, `FS-HD-S-male` 9->20, `FS-S-female` 3->19, `FS-HD-S-female` 0->19), **260 / 260 C10 (100%)**, **179 / 260 C6** (up from 6), and CoP-OK doubled (`51 -> 101`). Remaining holdout is Medium frames (`16 / 80` upright) where `s ~ 0.92` leg inertia still resonates during the `kn = 0.72` stand-up.
- **`roundhouse` (246 / 260 upright, 94.6%, +2 vs. M3b):** Improved across every balance/actuator metric — CoP-OK `178 -> 187`, C3 `142 -> 166`, C5 `245 -> 248`, C6 `216 -> 219`, C7 `206 -> 218`, C8 `238 -> 240`, HD `109/120 -> 112/120` (7 of 13 targets at 20/20, including `FS-M-male`, `FS-HD-L-male`, and `FS-HD-L-female`).
- **`spinning_heel_kick` (129 / 260 upright, 49.6%, +2 vs. M3b):** **Large frames climbed `30/100 -> 48/100` (+18)** (`six_foot_L_ref` 4->10, `FS-L-male` 7->10, `FS-HD-L-male` 5->10, `FS-HD-L-female` 3->8) and **HD climbed `45/120 -> 60/120` (+15)** with `260 / 260 C2` and `152 / 260 C5`. Trade-off: Small frames dipped `53/80 -> 39/80` (mostly `FS-S-male` 18->3 from the `nc == 1` landing hold delaying weight shift to `mid`), and `L_hip_yaw:speed` still trips C6 (`0 / 260`) at the `t_end` pivot lock transition.

## 9. Milestone 3d Retune (Support-Hull Landing Clamp & Medium `low_sweep` Fix — ESTIMATE)

Craig directed an immediate M3d retune targeting the 212 remaining M3c falls (64 on Medium `low_sweep`, 131 on `spinning_heel_kick`, 14 on `roundhouse`, and 1 on `jump_kick`). Full 1,040-run cache staged outside the repo in `/tmp/unit1_roadmap_step5_m3d/m3d_final_kicks.jsonl` (**0 errors**). Zero M2d regression re-verified (**21 / 21 clean**, 0 falls, 0 self-contacts, 0 errors across `six_foot_L_ref`, `FS-S-male`, and `FS-L-female` `seed0`).

### 9.1 M3d Root Causes & Controller Fixes (`sim/mujoco/roadmap_step5_kf_controller.py`)

1. **Medium-frame `low_sweep` yaw drift (`w[L_hip_yaw] = 0.8` for `s_scale < 0.95`):** In M3c, `L_hip_yaw` had only `w = 0.05` in single support, allowing Medium frames (`s ≈ 0.907`) to drift `+60°` in pelvis yaw (`lhy = -1.04 rad`) and plant `R_foot` 21 cm inward (`Ry = +0.055 m`), where `com_t = 0` walked the robot off its right sole. Setting `w[L_hip_yaw] = 0.8` for `s_scale < 0.95` (leaving Large `s_scale >= 0.95` at `0.05` where it was already 100/100) plus crisper `sh + 2.85` stand-up jumped Medium `low_sweep` from **16/80 to 79/80 (98.8%)**, Small to **80/80 (100%)**, and Large stayed **100/100 (100%)** -> **259 / 260 (99.6%) upright**!
2. **Support-hull landing target clamp (`is_spin` and `is_sweep`):** Replaced the indefinite `nc == 1` CoM hold with an actual foot-hull clamp during `phase == 'land'`: when `nc == 2`, project `com_t` onto `[pL, pR]` clamped to `u ∈ [0.18, 0.82]` (perpendicular offset `<= 0.03 m`); when `nc == 1`, hold over the planted foot while `other_z > 0.015 m` and blend `0.65 * pl_xy + 0.35 * mid_lr` once `other_z <= 0.015 m` so weight smoothly loads the returning foot. `roundhouse` retains its M3c `other_z > 0.015` guard so its 218/260 C7 and 166/260 C3 remain intact.

### 9.2 M3c -> M3d Before-vs-After Summary (MuJoCo ESTIMATE, 260 runs per form, 1,040 total)

| Form | Phase | Clean (/260) | Upright C1 (/260) | CoP OK (`C4_cop_ok`) | C2 Slip/Lift | C3 COM | C4 CoP+ZMP | C5 Lean | C6 Ceil | C7 Recov | C8 Gap | C9 Land | C10 Strike | Self Runs | Arm-Leg Runs |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `roundhouse` | M3c | 0 | 246 (94.6%) | 187 (71.9%) | 259 | 166 | 0 | 248 | 219 | 218 | 240 | 260 | 17 | 36 | 26 |
| `roundhouse` | **M3d** | 0 | **246 (94.6%)** | 187 (71.9%) | 259 | 166 | 0 | 248 | 219 | 218 | 240 | 260 | 17 | 36 | 26 |
| `low_sweep` | M3c | 0 | 194 (74.6%) | 101 (38.8%) | 227 | 185 | 0 | 202 | 179 | 5 | 79 | 260 | 260 | 206 | 65 |
| `low_sweep` | **M3d** | 0 | **259 (99.6%)** | 138 (53.1%) | 254 | 103 | 0 | 260 | 230 | 1 | 167 | 260 | 260 | 146 | 50 |
| `spinning_heel_kick` | M3c | 0 | 129 (49.6%) | 82 (31.5%) | 260 | 2 | 0 | 152 | 0 | 2 | 7 | 260 | 0 | 259 | 174 |
| `spinning_heel_kick` | **M3d** | 0 | **178 (68.5%)** | 101 (38.8%) | 260 | 10 | 0 | 191 | 0 | 27 | 31 | 260 | 0 | 252 | 120 |
| `jump_kick` | M3c | 0 | 259 (99.6%) | 111 (42.7%) | 260 | 217 | 1 | 260 | 259 | 226 | 207 | 0 | 0 | 82 | 29 |
| `jump_kick` | **M3d** | 0 | **259 (99.6%)** | 111 (42.7%) | 260 | 217 | 1 | 260 | 259 | 226 | 207 | 0 | 0 | 82 | 29 |
| **Total (/1,040)** | M3c | 0 | 828 (79.6%) | 481 (46.3%) | 1006 | 570 | 1 | 862 | 657 | 451 | 533 | 780 | 277 | 583 | 294 |
| **Total (/1,040)** | **M3d** | 0 | **942 (90.6%)** | 537 (51.6%) | 1033 | 496 | 1 | 959 | 708 | 472 | 645 | 780 | 277 | 516 | 225 |

### 9.3 Per-Target Breakdown (M3d, MuJoCo ESTIMATE, /20)

| Target | `roundhouse` C1 / CoP / C7 | `low_sweep` C1 / C6 / C10 | `spinning_heel_kick` C1 / CoP / C5 | `jump_kick` C1 / C6 / C7 |
| :--- | :---: | :---: | :---: | :---: |
| `six_foot_L_ref` | 19 / 6 / 15 | **20** / 19 / **20** | 15 / 0 / 17 | **20** / **20** / 18 |
| `FS-S-male` | **20** / **20** / **20** | **20** / **20** / **20** | 16 / 19 / 18 | **20** / **20** / 12 |
| `FS-S-female` | **20** / **20** / **20** | **20** / **20** / **20** | 11 / 19 / 12 | **20** / **20** / **20** |
| `FS-HD-S-male` | **20** / **20** / **20** | **20** / **20** / **20** | 15 / 18 / 15 | **20** / **20** / 19 |
| `FS-HD-S-female` | 19 / 19 / 19 | **20** / **20** / **20** | 12 / **20** / 14 | **20** / **20** / 19 |
| `FS-M-male` | **20** / **20** / 18 | **20** / **20** / **20** | 19 / 8 / 19 | **20** / **20** / 15 |
| `FS-M-female` | 16 / 19 / 14 | 19 / 16 / **20** | 12 / 8 / 13 | **20** / **20** / **20** |
| `FS-HD-M-male` | 17 / 17 / 9 | **20** / **20** / **20** | 12 / 7 / 13 | **20** / **20** / 16 |
| `FS-HD-M-female` | 16 / 16 / 13 | **20** / 16 / **20** | 17 / 2 / 18 | **20** / **20** / 18 |
| `FS-L-male` | **20** / 13 / 16 | **20** / **20** / **20** | 15 / 0 / 15 | **20** / **20** / 19 |
| `FS-L-female` | 19 / 11 / 19 | **20** / **20** / **20** | 7 / 0 / 9 | **20** / **20** / **20** |
| `FS-HD-L-male` | **20** / 2 / 16 | **20** / 0 / **20** | 12 / 0 / 12 | **20** / **20** / 13 |
| `FS-HD-L-female` | **20** / 4 / 19 | **20** / 19 / **20** | 15 / 0 / 16 | 19 / 19 / 17 |

### 9.4 Size / HD Highlights (MuJoCo ESTIMATE)

- **Total upright:** **828 -> 942 / 1,040 (79.6% -> 90.6%, +114 runs)**; **C2:** `1,006 -> 1,033`; **C5:** `862 -> 959`; **C6:** `657 -> 708`; **CoP-OK:** `481 -> 537`; **C7:** `451 -> 472`; **C8:** `533 -> 645`; **self-contact runs:** `583 -> 516` (-67).
- **`low_sweep` (259 / 260 upright, 99.6%, +65):** **80/80 Small (100%)**, **79/80 Medium (98.8%, up from 16/80)**, **100/100 Large (100%)**, **120/120 HD (100%)**, **260/260 C5**, **260/260 C10**, **230/260 C6** (up from 179), **167/260 C8** (up from 79), self-contacts `206 -> 146`. Only 1 fall left (`FS-M-female`).
- **`spinning_heel_kick` (178 / 260 upright, 68.5%, +49):** Gains across every size/HD group — **Small `39/80 -> 54/80`**, **Medium `42/80 -> 60/80`**, **Large `48/100 -> 64/100`**, **HD `60/120 -> 83/120`**, CoP-OK `82 -> 101`, C5 `152 -> 191`, C7 `2 -> 27`, C8 `7 -> 31`.
- **`roundhouse` (246 / 260 upright, 94.6%)** and **`jump_kick` (259 / 260 upright, 99.6%)**: preserved identically with zero regression.

For the fabricator: nothing here is a procurement or bench-test item.

---

## 10. Milestone 3e Full-Sweep A/B Diagnostic (Reverted — M3d 942 / 1,040 Retained)

A full **1,040-run M3e A/B sweep** (13 targets × 4 kicks × 20 practice perturbations, 0 errors, staged outside the repo in `/tmp/unit1_roadmap_step5_m3e/m3e_kicks.jsonl`; 21/21 M2d zero-regression verified clean) tested three simultaneous changes on top of M3d:
1. **`spinning_heel_kick`:** Craig-approved martial-arts pre-pivot step (`L_hip_yaw = -0.55 rad`, `R_hip_yaw = -0.45 rad`) + wider spin window (`Tsp = 1.50 s`, `push = 0.45 s`) + brake-phase `wy = 30` and removal of the phantom `PIV_BRAKE` controller term.
2. **`roundhouse`:** Size-gated `w[L_hip_yaw] = 2.0` (`s_scale < 0.95`) + land-phase boundary support-hull clamp (`u in [0.05, 0.95]`).
3. **`jump_kick`:** Late-land (`land_dt > 0.50 s`) support-hull clamp (`u in [0.15, 0.85]`).

### 10.1 M3d vs. M3e A/B Comparison (MuJoCo ESTIMATE, 260 runs per form, 1,040 total)

| Form | M3d Upright C1 (/260) | M3e A/B Upright C1 (/260) | Delta | M3e Size / HD Breakdown (ESTIMATE) | Key Finding |
| --- | --- | --- | --- | --- | --- |
| `roundhouse` | **246 / 260** (94.6%) | 207 / 260 (79.6%) | -39 | S 55/80, M 54/80, L 98/100; Std 110/140, HD 97/120 | `w[L_hip_yaw] = 2.0` fixed 10 of M3d's 14 failing runs on subset but regressed low-friction & seed runs across S/M |
| `low_sweep` | **259 / 260** (99.6%) | 259 / 260 (99.6%) | 0 | S 80/80, M 79/80, L 100/100; Std 139/140, HD 120/120 | Unchanged; only 1 fall (`FS-M-female seed1`) |
| `spinning_heel_kick` | **178 / 260** (68.5%) | 166 / 260 (63.8%) | -12 | S 36/80, M 57/80, L 73/100; Std 97/140, HD 69/120 | **Improved Large +9** (64 -> 73/100; `FS-L-male` 19/20, `FS-M-male` 18/20), but regressed Small -18 (54 -> 36/80); `C6` remained 0/260 |
| `jump_kick` | **259 / 260** (99.6%) | 259 / 260 (99.6%) | 0 | S 79/80, M 80/80, L 100/100; Std 139/140, HD 120/120 | Fixed M3d's only Large fall (`FS-HD-L-female knee_x0.99` -> **100/100 Large, 120/120 HD**), traded 1 Small fall (`FS-S-male seed3`) |
| **Total (M3 kicks)** | **942 / 1,040 (90.6%)** | 891 / 1,040 (85.7%) | **-51** | 0 errors (MuJoCo ESTIMATE) | **M3e reverted; controller stays locked on M3d (942 / 1,040)** |

### 10.2 Actionable Takeaways for Next Pass (M3f)
- **Keep `sim/mujoco/roadmap_step5_kf_controller.py` on M3d (`96de7ec`, 942 / 1,040 ESTIMATE)** so zero verified progress is lost.
- **`jump_kick` -> 260 / 260:** Gate the late-land (`land_dt > 0.50 s`) support-hull clamp to `s_scale >= 0.95` (Large only), keeping Small/Medium untouched (80/80 S, 80/80 M, 100/100 L).
- **`spinning_heel_kick` -> ~190+ / 260:** Gate the pre-pivot (-0.55 rad) + `Tsp = 1.50 s` + `wy = 30` upgrade to Large (`s_scale >= 0.95`, where it gained **+9** to 73/100) while keeping M3d's tighter spin on Small (54/80); address `C6` (`L_hip_yaw:speed`) separately at the `piv['L'] = 'free' -> 'brake'` transition (`t = ts + Tsp + 0.25`).
- **`roundhouse`:** Do not apply uniform `w[L_hip_yaw] = 2.0` on S/M; test a smaller yaw weight (0.3-0.5) or boundary-only land clamp without stiffening `L_hip_yaw` in `ss`.

---

## 11. Milestone 3f Retune Results (Size-Gated Inertia-Matched Spin, Jump 260/260 Lock, Roundhouse 250/260)

Milestone 3f applies the size-gated lessons from the M3e A/B diagnostic directly on top of M3d (`96de7ec`) across all 1,040 kick runs (13 targets × 4 kicks × 20 practice perturbations, mass-scaled `J = 40.0 * m / m_ref`, **0 errors**, staged outside the repo in `/tmp/unit1_roadmap_step5_m3f/m3f_kicks.jsonl`). **21 / 21 M2d zero-regression** verified clean (0 falls, 0 self-contacts, 0 errors across `six_foot_L_ref`, `FS-S-male`, and `FS-L-female` `seed0`).

### 11.1 M3f Controller Changes (`sim/mujoco/roadmap_step5_kf_controller.py`)
1. **`jump_kick` (259 -> 260 / 260, 100.0% ESTIMATE):** Gated the late-land (`land_dt > 0.50 s`, `u in [0.15, 0.85]`, `0.55/0.45` `nc == 1` blend) support-hull clamp to Large frames (`s_scale >= 0.95`), fixing M3d's sole remaining fall (`FS-HD-L-female knee_x0.99`) while leaving Small (80/80) and Medium (80/80) untouched.
2. **`spinning_heel_kick` (178 -> 200 / 260, +22, 76.9% ESTIMATE):** Inertia-matched size-gated spin windows (`I ~ s^5`): Large (`s_scale >= 0.95`) uses the Craig-approved martial-arts pre-pivot (`L_hip_yaw = -0.55 rad`, `R_hip_yaw = -0.45 rad`) + wider `Tsp = 1.50 s` (`push = 0.45 s`) + brake-phase `wy = 30` without phantom `PIV_BRAKE` (+9 on Large: 64 -> 73/100); Medium (`0.86 <= s_scale < 0.95`) retains M3d (`Tsp = 1.35 s`, 60/80); Small (`s_scale < 0.86`) uses a tighter `Tsp = 1.20 s`, `push = 0.32 s`, `wind = -0.30 rad` (+13 on Small: 54 -> 67/80).
3. **`roundhouse` (246 -> 250 / 260, +4, 96.2% ESTIMATE):** Gentle size-gated `w[L_hip_yaw] = 0.15` for S/M (`s_scale < 0.95`) in single support while preserving M3d's exact land guard, pushing Small to **80/80 (100%)**, raising CoP-OK (187 -> 195), C3 (166 -> 185), C6 (219 -> 233), and C7 (218 -> 235).
4. **`low_sweep` (259 / 260, 99.6% ESTIMATE):** Held unchanged (S 80/80, M 79/80, L 100/100, HD 120/120, 260/260 C5 & C10).

### 11.2 M3d -> M3f Summary Table (MuJoCo ESTIMATE, 260 runs per form, 1,040 total)

| Form | M3d C1 (/260) | M3f C1 (/260) | Delta | CoP-OK | C2 | C3 | C5 | C6 | C7 | C8 | C9 | C10 | Self Runs | Arm-Leg Runs | Size / HD Breakdown (ESTIMATE) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `roundhouse` | 246 / 260 (94.6%) | **250 / 260 (96.2%)** | **+4** | 195 | 259 | 185 | 252 | 233 | 235 | 255 | 260 | 0 | 21 | 21 | S 80/80, M 72/80, L 98/100; Std 134/140, HD 116/120 |
| `low_sweep` | 259 / 260 (99.6%) | **259 / 260 (99.6%)** | **0** | 138 | 254 | 103 | 260 | 230 | 1 | 167 | 260 | 260 | 146 | 50 | S 80/80, M 79/80, L 100/100; Std 139/140, HD 120/120 |
| `spinning_heel_kick` | 178 / 260 (68.5%) | **200 / 260 (76.9%)** | **+22** | 101 | 260 | 1 | 210 | 0 | 32 | 57 | 260 | 0 | 238 | 117 | S 67/80, M 60/80, L 73/100; Std 113/140, HD 87/120 |
| `jump_kick` | 259 / 260 (99.6%) | **260 / 260 (100.0%)** | **+1** | 111 | 260 | 216 | 260 | 260 | 226 | 203 | 0 | 0 | 86 | 28 | S 80/80, M 80/80, L 100/100; Std 140/140, HD 120/120 |
| **Total (M3 kicks)** | **942 / 1,040 (90.6%)** | **969 / 1,040 (93.2%)** | **+27** | **545** | **1,033** | **505** | **982** | **723** | **494** | **682** | **780** | **260** | **491** | **216** | **0 errors; 71 remaining falls (0 jump, 1 sweep, 10 rh, 60 spin)** |

---

## 12. Milestone 3g Full-Sweep A/B Diagnostic (Reverted — M3f 969 / 1,040 Retained)

A full **1,040-run M3g A/B sweep** (13 targets × 4 kicks × 20 practice perturbations, **0 errors**, staged outside the repo in `/tmp/unit1_roadmap_step5_m3g/m3g_kicks.jsonl`; **21 / 21 M2d zero-regression** verified clean) tested a sole-bounded `nc == 1` landing CoM nudge (`step = min(0.025 * s_scale, 0.25 * dn)`, `comv_t_eff = 0.15 * comv_t`) on `spinning_heel_kick` gated to `is_female or s_scale >= 0.95`, leaving `jump_kick` (260/260), `low_sweep` (259/260), `roundhouse` (250/260), and S/M male `spinning_heel_kick` untouched.

### 12.1 M3f vs. M3g A/B Comparison (MuJoCo ESTIMATE, 260 runs per kick, 1,040 total)

| Form | M3f Upright C1 (/260) | M3g A/B Upright C1 (/260) | Delta | M3g Size / HD / Gender Breakdown (ESTIMATE) |
| --- | --- | --- | --- | --- |
| `roundhouse` | **250 / 260** (96.2%) | 250 / 260 (96.2%) | 0 | S 80/80, M 72/80, L 98/100; Std 134/140, HD 116/120; M 135/140, F 115/120 |
| `low_sweep` | **259 / 260** (99.6%) | 259 / 260 (99.6%) | 0 | S 80/80, M 79/80, L 100/100; Std 139/140, HD 120/120; M 140/140, F 119/120 |
| `spinning_heel_kick` | **200 / 260** (76.9%) | 199 / 260 (76.5%) | -1 | S 64/80, M 61/80, L 74/100; Std 111/140, HD 88/120; M 112/140, F 87/120 |
| `jump_kick` | **260 / 260** (100.0%) | 260 / 260 (100.0%) | 0 | S 80/80, M 80/80, L 100/100; Std 140/140, HD 120/120; M 140/140, F 120/120 |
| **Total (M3 kicks)** | **969 / 1,040 (93.2%)** | 968 / 1,040 (93.1%) | **-1** | **0 errors; reverted to M3f (969 / 1,040) under strict zero-regression rule** |

### 12.2 Key Per-Target Signal for Next Pass
- **Strong M/L female & reference gains:** `FS-HD-L-female` +3 (12 -> 15/20), `FS-L-female` +2 (12 -> 14/20), `FS-M-female` +2 (12 -> 14/20), `six_foot_L_ref` +2 (16 -> 18/20).
- **Offset strictly by non-female Large & Small female:** `FS-L-male` -6 (19 -> 13/20), `FS-S-female` -2 (17 -> 15/20), `FS-HD-S-female` -1 (14 -> 13/20), `FS-HD-M-female` -1 (17 -> 16/20).
- **Direct takeaway:** Restricting the sole-bounded `nc == 1` nudge to **Medium & Large female frames (`is_female and s_scale >= 0.86`)** banks a deterministic **+6 net gain** (`spinning_heel_kick` 200 -> 206/260, total **975 / 1,040 = 93.8% ESTIMATE**) with zero regression on `FS-L-male` or Small frames. Also confirmed via full 80-run Medium `roundhouse` sweep that `w[L_hip_yaw] = 0.15` is optimal (0.22 gave 72/80, 0.30 gave 71/80).

---

## 13. Milestone 3h Full-Sweep A/B Diagnostic (Reverted — M3f 969 / 1,040 Retained; Deterministic 982 / 1,040 Female-Gated Lock Identified)

A full **1,040-run M3h A/B sweep** (13 targets × 4 kicks × 20 practice perturbations, **0 errors**, staged outside the repo in `/tmp/unit1_roadmap_step5_m3h/m3h_kicks.jsonl`; **21 / 21 M2d zero-regression** verified clean) tested three land-phase recovery upgrades across all targets: (1) a `0.35 s` smooth load-transfer ramp from `pL` to the double-support hull target on `nc == 2` touchdown (`spinning_heel_kick` & `low_sweep`), (2) strict sole-bounded `nc == 1` nudge (`step <= 0.025 * s_scale`) on `spinning_heel_kick`, and (3) yaw-relative recovery damping (`-8.0 * om[2]`, `wy = 60.0`) in `phase == 'land'` on `spinning_heel_kick`, `low_sweep`, and `roundhouse`. (`jump_kick` untouched at 260/260.)

### 13.1 M3f vs. M3h A/B Comparison (MuJoCo ESTIMATE, 260 runs per kick, 1,040 total)

| Form | M3f Upright C1 (/260) | M3h A/B Upright C1 (/260) | Delta | M3h Size / HD / Gender Breakdown (ESTIMATE) |
| --- | --- | --- | --- | --- |
| `roundhouse` | 250 / 260 (96.2%) | **251 / 260 (96.5%)** | **+1** | S 80/80, M 72/80, L 99/100; Std 135/140, HD 116/120; M 136/140, F 115/120 |
| `low_sweep` | **259 / 260** (99.6%) | 246 / 260 (94.6%) | -13 | S 77/80, M 70/80, L 99/100; Std 131/140, HD 115/120; **M 126/140, F 120/120 (100%)** |
| `spinning_heel_kick` | **200 / 260** (76.9%) | 198 / 260 (76.2%) | -2 | S 63/80, M 58/80, L 77/100; Std 115/140, HD 83/120; **M 103/140, F 95/120 (+11)** |
| `jump_kick` | **260 / 260** (100.0%) | **260 / 260 (100.0%)** | 0 | S 80/80, M 80/80, L 100/100; Std 140/140, HD 120/120; M 140/140, F 120/120 |
| **Total (M3 kicks)** | **969 / 1,040 (93.2%)** | 955 / 1,040 (91.8%) | **-14** | **0 errors; reverted to M3f (969 / 1,040) under strict zero-regression rule** |

### 13.2 Clean Gender-Split Breakthrough (Ready for 1-Line Female-Gated M3i Verification Sweep)
- **Every female frame improved sharply under M3h:** `low_sweep` female locked **120 / 120 (100.0%, +1)** (fixing `FS-M-female seed1`) and `spinning_heel_kick` female jumped **+11** (`84 -> 95 / 120`, 79.2%: `FS-HD-L-female` +5 to 17/20, `FS-L-female` +3 to 15/20, `FS-M-female` +3 to 15/20, `FS-S-female` +1 to 18/20).
- **Every regression came strictly from applying the wider-stance ramp to male frames** (`low_sweep` male -14, `spinning_heel_kick` male -13), where M3f already achieves 140/140 on `low_sweep` and 116/140 on `spinning_heel_kick`.
- **Deterministic M3i lock (ready for a single 1,040-run verification sweep):** Gating M3h's `spinning_heel_kick` & `low_sweep` land-phase upgrades strictly to `is_female` while keeping `roundhouse` land yaw-damping for all targets yields **982 / 1,040 upright (94.4% ESTIMATE, +13 vs. M3f)** with **two kicks at 100.0%** (`jump_kick` 260/260, `low_sweep` 260/260), `roundhouse` 251/260, and `spinning_heel_kick` 211/260 (58 remaining falls).

---

## 14. Milestone 3i Retune Results (986 / 1,040 Upright, 94.8% ESTIMATE — Two Kicks Locked at 260 / 260)

Milestone 3i combines the female-gated M3h land-phase recovery upgrades, stiffened `roundhouse` landing CoM tracking, and Heavy-Duty male inertia-scaled `spinning_heel_kick` windows across all 1,040 kick runs (13 targets × 4 kicks × 20 practice perturbations, mass-scaled `J = 40.0 * m / m_ref`, **0 errors**, staged outside the repo in `/tmp/unit1_roadmap_step5_m3i/m3i_kicks.jsonl`). **21 / 21 M2d zero-regression** verified clean (0 falls, 0 self-contacts, 0 errors across `six_foot_L_ref`, `FS-S-male`, and `FS-L-female` `seed0`).

### 14.1 M3i Controller Changes (`sim/mujoco/roadmap_step5_kf_controller.py`)
1. **`low_sweep` (259 -> 260 / 260, 100.0% ESTIMATE):** Female-gated (`is_female`) `0.35 s` `nc == 2` load-transfer ramp (`pL -> tgt2`) + land yaw-damping (`-8.0 * om[2]`, `wy = 60.0`), fixing the sole remaining fall (`FS-M-female seed1`) while leaving all 140 male runs untouched at 140/140.
2. **`roundhouse` (250 -> 253 / 260, +3, 97.3% ESTIMATE):** Land yaw-damping (`-8.0 * om[2]`, `wy = 60.0`) + stiffened land CoM gains (`kc = 85.0, dc = 20.0, wC = 750.0`), locking **both Small (80/80) and Large (100/100) at 100%** with only 7 Medium falls remaining.
3. **`spinning_heel_kick` (200 -> 213 / 260, +13, 81.9% ESTIMATE):** Female-gated (`is_female`) `0.35 s` `nc == 2` ramp + sole-bounded `nc == 1` nudge (`step <= 0.025 * s_scale`, `0.15 * comv_t`) + land yaw-damping (+11 on female: 84 -> 95/120), plus Heavy-Duty male inertia-scaled spin windows (`HD-M-male`: `Tsp = 1.45 s, push = 0.40 s, wind = -0.45/-0.40`; `HD-L-male`: `Tsp = 1.60 s, push = 0.48 s, wind = -0.58/-0.48`; +2 on HD-M/L male).
4. **`jump_kick` (260 / 260, 100.0% ESTIMATE):** Untouched (0 falls, 260/260 C2/C5/C6).

### 14.2 M3f -> M3i Summary Table (MuJoCo ESTIMATE, 260 runs per form, 1,040 total)

| Form | M3f C1 (/260) | M3i C1 (/260) | Delta | CoP-OK | C2 | C3 | C5 | C6 | C7 | C8 | C9 | C10 | Self Runs | Arm-Leg Runs | Size / HD / Gender Breakdown (ESTIMATE) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `roundhouse` | 250 / 260 (96.2%) | **253 / 260 (97.3%)** | **+3** | 189 | 259 | 164 | 253 | 237 | 204 | 251 | 260 | 0 | 33 | 30 | S 80/80, M 73/80, L 100/100; Std 136/140, HD 117/120; M 136/140, F 117/120 |
| `low_sweep` | 259 / 260 (99.6%) | **260 / 260 (100.0%)** | **+1** | 137 | 254 | 87 | 260 | 231 | 0 | 168 | 260 | 260 | 146 | 50 | S 80/80, M 80/80, L 100/100; Std 140/140, HD 120/120; M 140/140, F 120/120 |
| `spinning_heel_kick` | 200 / 260 (76.9%) | **213 / 260 (81.9%)** | **+13** | 99 | 260 | 0 | 218 | 0 | 22 | 57 | 260 | 0 | 238 | 97 | S 67/80, M 64/80, L 82/100; Std 120/140, HD 93/120; M 118/140, F 95/120 |
| `jump_kick` | 260 / 260 (100.0%) | **260 / 260 (100.0%)** | **0** | 111 | 260 | 216 | 260 | 260 | 226 | 203 | 0 | 0 | 86 | 28 | S 80/80, M 80/80, L 100/100; Std 140/140, HD 120/120; M 140/140, F 120/120 |
| **Total (M3 kicks)** | **969 / 1,040 (93.2%)** | **986 / 1,040 (94.8%)** | **+17** | **536** | **1,033** | **467** | **991** | **728** | **452** | **679** | **780** | **260** | **503** | **205** | **0 errors; 54 remaining falls (0 jump, 0 sweep, 7 rh, 47 spin)** |

## 15. Milestone 3j Retune — Medium Roundhouse CoP Unlock (260/260) & Selective Spinning Heel Kick Land Recovery (1,010 / 1,040, 97.1% ESTIMATE)

### 15.1 Worst-Case Frame-by-Frame Physics Findings & M3j Changes (`sim/mujoco/roadmap_step5_kf_controller.py`)

- **`jump_kick` (260/260) and `low_sweep` (260/260) frozen completely** — zero code changes to either.
- **`roundhouse` (253 -> 260 / 260, +7, 100.0% ESTIMATE):**
  - Frame-by-frame telemetry on the worst M3i Medium fall (`FS-M-male`, `seed10_mass_+2pct_friction_x0.75`, `t_end = 4.43 s`) showed CoP pinned at `+0.030 m` for 1.2 s after the `t = 2.64 s` strike impulse while CoM drifted `0.015 -> 0.252 m` at `0.2 deg` tilt because `copmg = min(0.032 * s_scale, 0.28 * kf.HW)` left only ~15 mm of usable CoP lever arm on Medium (`HW ~ 0.045 m`).
  - **Fix:** Lower Medium `roundhouse` (`0.86 <= s_scale < 0.95`) `copmg` to `0.018 * s_scale` (~16 mm, above the 10 mm C4 spec). Clears all 7 remaining M3i Medium falls (`seed2` x 4, `seed10_mass_+2pct_friction_x0.75` x 3) with 0 regressions — locking **3 of 4 kicks at 260/260 (100.0%)**.
- **`spinning_heel_kick` (213 -> 230 / 260, +17, 88.5% ESTIMATE):**
  - Frame-by-frame telemetry on worst male (`FS-HD-M-male seed7`), worst female (`FS-HD-M-female knee_x0.985`), and `FS-HD-S-female seed0` showed post-spin `phase == "land"` instability (residual `L_hip_yaw` velocity, touchdown bounce, CoM drift away from planted feet, and ankle torque saturation).
  - **Selective frame-group & observable-state gating** (keyed strictly on known frame properties `size`, `gender`, `HD/Std`, `is_ref` and real-time observable motion state — zero seed/run-ID gating):
    - **Observable `phase == "land"` emergency recovery (`use_spin_emerg`)** on `FS-HD-M-male`, `FS-HD-L-male`, `FS-M-female`, `FS-L-female`, `six_foot_L_ref`: triggers only during `phase == "land"` when `||com_t_eff - c[:2]|| > 0.045 m` or pelvis tilt `> 6 deg` (`copmg -> 0.012 * s_scale`, `kc=80-85, dc=20-22, wC=800-850`), with yaw brake (`[-10 * om_z], w=80`) gated inside `_spin_emerg` on HD males and at `|om_z| > 3.5 rad/s` on `six_foot_L_ref`.
    - **Double-support `mid_lr` CoM centering (`use_spin_midlr`)** on `six_foot_L_ref` (20/20, 100%!), `FS-HD-M-male` (19/20, +6 vs M3i!), and `FS-L-female` (17/20): when `phase == "land" and nc == 2`, smoothly ramps `com_t_eff` over 0.30 s to `0.5 * (pL + pR)` with `copmg = 0.012 * s_scale` and `kc=85, dc=22, wC=850`.
    - **M3f land behavior restored on `FS-HD-S-female`** (13 -> 14/20, +1).
    - **All other 7 `spinning_heel_kick` frame groups** (`FS-HD-L-female`, `FS-HD-M-female`, `FS-HD-S-male`, `FS-L-male`, `FS-M-male`, `FS-S-female`, `FS-S-male`) retain M3i unchanged (0 regressions).
  - **Rejected candidates (dropped for net losses):** Global `P2` (211/260), `LL2` on other 10 targets (+0 net), `yaw_cone=0.16` (-36 net), and soft spin-bounce flight `SB1_w2_120` / `SB2_w4_180` (net negative on all 4 Small frames).

### 15.2 M3i -> M3j Summary Table (MuJoCo ESTIMATE, 260 runs per form, 1,040 total, 0 errors)

| Form | M3i C1 (/260) | M3j C1 (/260) | Delta | CoP-OK | C2 | C3 | C5 | C6 | C7 | C8 | C9 | C10 | Self Runs | Arm-Leg Runs | Size / HD / Gender Breakdown (ESTIMATE) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `roundhouse` | 253/260 | **260/260** | **+7** | 180 | 259 | 177 | 260 | 245 | 215 | 257 | 260 | 0 | 22 | 19 | S 80/80, M 80/80 (+7), L 100/100; 0 falls |
| `low_sweep` | 260/260 | **260/260** | **+0** | 137 | 254 | 87 | 260 | 231 | 0 | 168 | 260 | 260 | 146 | 50 | Frozen at 260/260 (100.0%, 0 regressions) |
| `spinning_heel_kick` | 213/260 | **230/260** | **+17** | 111 | 260 | 0 | 234 | 0 | 23 | 64 | 260 | 0 | 233 | 95 | S 68/80, M 72/80, L 90/100; Std 128/140, HD 102/120; M 130/140, F 100/120; six_foot_L_ref 20/20 |
| `jump_kick` | 260/260 | **260/260** | **+0** | 111 | 260 | 216 | 260 | 260 | 226 | 203 | 0 | 0 | 86 | 28 | Frozen at 260/260 (100.0%, 0 regressions) |
| **Total** | 986/1,040 (94.8%) | **1010/1,040 (97.1%)** | **+24** | 539 | 1033 | 480 | 1014 | **736** | 464 | 692 | 780 | 260 | 487 | 192 | 3 of 4 kicks at 100.0%; S 308/320, M 312/320, L 390/400; Std 548/560, HD 462/480; M 550/560, F 460/480 |

- **Verification scope:** `jump_kick`, `low_sweep`, and `roundhouse` verified at 260/260 each in full 1,040-run sweep (code paths unchanged afterward); `spinning_heel_kick` verified at **230/260** across all 260 runs per Craig 3:03 PM PT instruction (full 1,040 re-sweep runs after `spinning_heel_kick` reaches 260/260).
- **Zero M2d regression verified:** 21 / 21 clean (0 falls, 0 self-contacts, 0 errors) across all 7 locked M2d forms on `six_foot_L_ref`, `FS-S-male`, and `FS-L-female` (`seed0`).
- **Remaining falls (30 total, all on `spinning_heel_kick`):** [('mass_+6pct', 4), ('knee_x0.985', 3), ('seed8', 3), ('knee_x0.99', 2), ('seed0', 2), ('seed2', 2), ('knee_x1.015', 2), ('mass_+4pct', 2), ('seed11', 2), ('mass_+3pct', 1), ('friction_x0.65', 1), ('friction_x0.7', 1), ('seed9', 1), ('friction_x0.55', 1), ('seed7', 1), ('knee_x1.01', 1), ('seed3', 1)].
