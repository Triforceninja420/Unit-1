# ROADMAP_STEP6_KNEE_WALK.md — Roadmap Step 6: Closed-Loop Knee Walking Torque and Speed Retune on Compliant Skin

> **Dec 30, 2026 note:** the six-foot L reference model was reproportioned to the T-800 rig (Scenario C mass 95.6963 kg, ESTIMATE; was 98.74 kg). The 448.1 mm link and the scores below describe the old Dec 12 scaled proportions.

*Jaden, 2026-12-20 (PT). Branch: `jaden/roadmap-2026-12-18`. Code: `sim/mujoco/step6_10764_retune/roadmap_step6_knee_walk.py` (copy kept alongside). Practice sets only (`eval_sets8` ROBUST + TUNE); held-out sets (`HOLD`, `FRESH`, `FLOOR_EVAL*`, `STAND_EVAL9`, `eval_sets9/10`, stair held-out) are untouched and refused in code. `RETUNE_V3`, plain `RETUNE_V4`, `h6_s3_kv16_hy11`, `sim/mujoco/kungfu_zerofall.py`, and BASELINE.md are untouched. **Every simulation number below is a MuJoCo ESTIMATE.** Hardware procurement and bench validation remain parked as "for the fabricator".*

## 1. Summary

- **Opt-in closed-loop knee retune (`STEP6_KNEE_DEFAULT`)** on top of `RETUNE_V4 + h6_s3_kv16_hy11` (compliant Dragon Skin 10 walking preset):
  - Knee servo gains: `kpg = 0.85`, `kvg = 0.90`.
  - Running-RMS I^2 t thermal current limiter on `L_knee` / `R_knee`: `peak = 290.0 N·m * mass_ratio`, `rated = 120.0 N·m` (Encos EC-A13720 continuous rating), `win = 2.0 s`, `soft = 0.85`.
  - High-speed knee velocity soft-damper: `w_knee_cut = 9.0 rad/s`, `w_damp = 30.0 * mass_ratio N·m·s/rad`.
- **Full 19-run flat practice battery (`six_foot_L_ref`, 98.74 kg, compliant skin, MuJoCo ESTIMATE):**
  - Baseline (`RETUNE_V4 + h6_s3_kv16_hy11`): 18/19 upright & strict, median speed 0.7511 m/s, knee RMS mean/max 80.78 / 88.59 N·m, knee peak 358.2 N·m (firmware cap saturated), **knee peak speed 13.85 rad/s (105.0% of EC-A13720 13.195 rad/s no-load)**.
  - Step 6 Knee Retune: 17/19 upright & strict, median speed **0.7686 m/s (+2.3%)**, knee RMS mean/max **77.97 / 83.28 N·m (-6.0%)**, knee peak **290.0 N·m (-19.0%, zero cap saturation)**, **knee peak speed 12.07 rad/s (-12.9%, 8.5% under EC-A13720 no-load)**, ankle pitch RMS max **144.81 N·m** (under X15-450 145 N·m continuous rating).
- **13-target compliant-skin walking matrix (all sizes FS-S/M/L × Standard/HD × Male/Female + `six_foot_L_ref`, 3 practice perturbations each = 39 runs, MuJoCo ESTIMATE):**
  - Upright passes rose **14/39 -> 19/39 (+35.7%)**, strict passes nearly doubled **8/39 -> 15/39 (+87.5%)**.
  - All 5 Large targets (`six_foot_L_ref`, `FS-L-male/female`, `FS-HD-L-male/female`) reached **15/15 upright (100%)**, with knee peak speed reduced from **13.33–13.80 rad/s** (above no-load) to **11.82–12.43 rad/s** (under no-load).
  - Medium male targets (`FS-M-male`, `FS-HD-M-male`) rose **1/6 -> 4/6 strict**, with `FS-M-male` knee peak speed reduced from **15.80 rad/s** (120% of no-load) to **13.13 rad/s** (under no-load).
  - Closed-loop DCM fast-walk speed climb (`step6_fast_walk`) reached **0.8969 m/s** (`FS-L-female`), **0.855 m/s** (`FS-HD-L-female`), and **0.847 m/s strict** (`FS-L-male`). At 1.35 m/s (`step6_dcm_1p35_probe`), **0/13** pass in the DCM walker (confirming `docs/sim/WALK_SPEED_1P2_1P4.md` and `docs/sim/SPEED_CONTROLLER.md`: the DCM walking controller hits its stability and X15-450 hip/ankle continuous ceiling around 0.90 m/s on full-size).
- **Closed-loop MuJoCo inverse-dynamics actuator envelope at 1.35, 2.0, 2.5, and 3.0 m/s across all 13 compliant-skin targets (ESTIMATE):**
  - **1.35 m/s normal walking (Fr 0.21–0.26):** Step 6 retuning cuts knee RMS by 24%, peak torque by 31%, and peak speed by 30% (**7.14–8.58 rad/s**, all 13 targets well under 13.195 rad/s). All 4 FS-S targets pass EC-A13720 bare (101–104 N·m RMS, 258–265 N·m peak). FS-M (133–136 N·m RMS) and FS-L (172–179 N·m RMS) rely on the slotted **110.9 N·m stage-1 knee assist spring** (S04 in `docs/mechanical/SLOT_MAP_6FT_L.md`, part for the fabricator) to stay inside the 120 N·m continuous rating during sustained 1.35 m/s walking.
  - **2.0 m/s fast walk / walk-run transition (Fr 0.47–0.57):** Step 6 retuning brings **all 13 targets back under EC-A13720 no-load speed** (8.93–10.72 rad/s vs 12.82–15.40 rad/s unretuned), with knee RMS 138–245 N·m (burst-duty only on stock EC-A13720).
  - **2.5 m/s jog / run (Fr 0.73–0.88):** Retuned knee speed stays 10.18–12.23 rad/s (under 13.195 rad/s) and hip pitch <= 5.83 rad/s (under X15-450 7.80 rad/s), while knee peak reaches 332–578 N·m (FS-S under 400 N·m; FS-M/L/HD exceed 400 N·m without spring assist and flight-phase SLIP control).
  - **3.0 m/s fast run (Fr 1.05–1.27):** Even retuned, knee speed reaches 12.27–14.73 rad/s (FS-S/M exceed 13.195 rad/s), hip pitch reaches 8.13 rad/s (exceeds X15-450 7.80 rad/s no-load), and knee peak reaches 376–651 N·m. Sustained 3.0 m/s running exceeds stock B-lite leg actuators and requires a flight-phase running controller plus higher-speed/torque actuators.

## 2. Stock B-Lite Actuator Limits Checked (ESTIMATE)

From `docs/mechanical/SLOT_MAP_6FT_L.md`:

| Joint | Stock actuator | Peak / fw cap (N·m) | Continuous (N·m) | No-load speed |
|---|---|---|---|---|
| Knee (S04) | Encos EC-A13720 (+ 110.9 N·m stage-1 spring) | 400.0 / 358.19 | 120.0 | 126 rpm (13.195 rad/s) |
| Hip pitch / roll, Ankle pitch (S01/S02/S05) | MyActuator RMD-X15-450 | 450.0 / 352.9–450.0 | 145.0 | 74.5 rpm (7.800 rad/s) |
| Hip yaw, Ankle roll (S03/S06) | RobStride RS04 | 120.0 / 120.0 | 40.0 | 200 rpm (20.944 rad/s) |

## 3. Closed-Loop 13-Target Compliant-Skin Walking Matrix (MuJoCo ESTIMATE)

3 practice perturbations (`seed0`, `seed1`, `seed2`) per target on compliant Dragon Skin 10 (2 mm standard, 5 mm HD):

| Target | Mass (kg) | Base up (strict) | Base max sp (m/s) | Base knee peak w (rad/s) | Step 6 up (strict) | Step 6 max sp (m/s) | Step 6 knee RMS / peak (N·m) | Step 6 knee peak w (rad/s) | Fast-walk climb (m/s) |
|---|---:|---|---:|---:|---|---:|---|---:|---|
| six_foot_L_ref | 98.74 | 3/3 (3/3) | 0.778 | 13.33 | 3/3 (3/3) | 0.769 | 78.5 / 290.0 | 11.82 | fell |
| FS-S-male | 55.31 | 0/3 (0/3) | 0.000 | 0.00 | 0/3 (0/3) | 0.000 | 0.0 / 0.0 | 0.00 | fell |
| FS-S-female | 52.01 | 0/3 (0/3) | 0.000 | 0.00 | 0/3 (0/3) | 0.000 | 0.0 / 0.0 | 0.00 | fell |
| FS-HD-S-male | 61.80 | 0/3 (0/3) | 0.000 | 0.00 | 0/3 (0/3) | 0.000 | 0.0 / 0.0 | 0.00 | fell |
| FS-HD-S-female | 58.11 | 0/3 (0/3) | 0.000 | 0.00 | 0/3 (0/3) | 0.000 | 0.0 / 0.0 | 0.00 | fell |
| FS-M-male | 73.56 | 1/3 (1/3) | 0.590 | 15.80 | 2/3 (2/3) | 0.542 | 63.1 / 216.0 | 13.13 | fell |
| FS-M-female | 69.17 | 0/3 (0/3) | 0.000 | 0.00 | 0/3 (0/3) | 0.000 | 0.0 / 0.0 | 0.00 | fell |
| FS-HD-M-male | 82.20 | 0/3 (0/3) | 0.000 | 0.00 | 2/3 (2/3) | 0.465 | 73.7 / 241.4 | 12.96 | fell |
| FS-HD-M-female | 77.29 | 0/3 (0/3) | 0.000 | 0.00 | 0/3 (0/3) | 0.000 | 0.0 / 0.0 | 0.00 | fell |
| FS-L-male | 95.76 | 1/3 (1/3) | 0.714 | 13.79 | 3/3 (3/3) | 0.719 | 81.6 / 281.2 | 12.09 | 0.847 (strict) |
| FS-L-female | 90.05 | 3/3 (0/3) | 0.751 | 13.80 | 3/3 (1/3) | 0.741 | 74.8 / 264.5 | 12.41 | 0.897 (upright) |
| FS-HD-L-male | 107.00 | 3/3 (3/3) | 0.675 | 13.48 | 3/3 (3/3) | 0.696 | 84.4 / 314.3 | 12.43 | fell |
| FS-HD-L-female | 100.62 | 3/3 (0/3) | 0.737 | 13.48 | 3/3 (1/3) | 0.713 | 76.0 / 295.5 | 12.43 | 0.855 (upright) |

*Note:* FS-S and female FS-M variants fail under the six-foot-L-tuned DCM walking gains (which were tuned at 1830 mm stature); carrying FS-S and FS-M onto a dedicated size-specific DCM/MPC walking tune is a controller task, not an actuator shortfall (Section 4 shows FS-S has the widest actuator margin of all sizes).

## 4. Inverse-Dynamics Knee Envelope at 1.35, 2.0, and 3.0 m/s (Step 6 Retuned, MuJoCo ESTIMATE)

Evaluated via `mujoco.mj_inverse` on all 13 compliant-skin models (bare actuator demand, before stage-1 knee assist spring credit):

| Target | Mass (kg) | 1.35 m/s knee RMS / pk / w (vs EC-A13720) | 2.0 m/s knee RMS / pk / w | 3.0 m/s knee RMS / pk / w |
|---|---:|---|---|---|
| six_foot_L_ref | 98.74 | 178.6 / 448.1 / 7.14 (spring needed) | 245.1 / 535.0 / 8.93 | 382.2 / 651.1 / 12.27 |
| FS-S-male | 55.31 | 101.0 / 258.3 / 8.58 (PASS bare) | 138.0 / 307.2 / 10.72 | 215.0 / 375.8 / 14.73 |
| FS-S-female | 52.01 | 103.0 / 261.8 / 8.58 (PASS bare) | 140.8 / 312.7 / 10.72 | 219.5 / 385.4 / 14.73 |
| FS-HD-S-male | 61.80 | 102.0 / 262.0 / 8.58 (PASS bare) | 139.3 / 310.5 / 10.72 | 217.1 / 377.3 / 14.73 |
| FS-HD-S-female | 58.11 | 103.8 / 265.1 / 8.58 (PASS bare) | 141.8 / 315.5 / 10.72 | 221.0 / 386.3 / 14.73 |
| FS-M-male | 73.56 | 132.7 / 335.8 / 7.80 (spring needed) | 181.7 / 400.2 / 9.75 | 283.3 / 487.7 / 13.39 |
| FS-M-female | 69.17 | 135.4 / 340.3 / 7.80 (spring needed) | 185.6 / 407.4 / 9.75 | 289.5 / 502.2 / 13.39 |
| FS-HD-M-male | 82.20 | 133.9 / 340.6 / 7.80 (spring needed) | 183.4 / 404.3 / 9.75 | 285.8 / 489.9 / 13.39 |
| FS-HD-M-female | 77.29 | 136.4 / 344.8 / 7.80 (spring needed) | 186.9 / 411.2 / 9.75 | 291.3 / 501.8 / 13.39 |
| FS-L-male | 95.76 | 171.5 / 430.6 / 7.14 (spring needed) | 235.3 / 514.2 / 8.93 | 366.8 / 626.4 / 12.27 |
| FS-L-female | 90.05 | 175.1 / 436.5 / 7.14 (spring needed) | 240.4 / 523.6 / 8.93 | 375.2 / 645.7 / 12.27 |
| FS-HD-L-male | 107.00 | 173.0 / 437.1 / 7.14 (spring needed) | 237.3 / 519.8 / 8.93 | 369.9 / 628.6 / 12.27 |
| FS-HD-L-female | 100.62 | 176.4 / 442.4 / 7.14 (spring needed) | 242.0 / 528.6 / 8.93 | 377.3 / 645.3 / 12.27 |

## 5. Next Steps and Fabricator Notes

- **For the fabricator (parked):** bench-verify Encos EC-A13720 thermal duty at 120 N·m continuous and 126 rpm no-load at 54.6 V, and select/verify the 110.9 N·m stage-1 knee assist spring (S04) to offload stance flexion torque during sustained 1.35 m/s walking on FS-M and FS-L.
- **Controller track:** Step 6 closes the knee torque/speed retune on the DCM walking stack. Achieving closed-loop 1.35 m/s normal walking across all 13 targets and 2.0–3.0 m/s running requires a dedicated online MPC / flight-phase running controller (per `docs/sim/SPEED_CONTROLLER.md`).
- **Roadmap next:** Push Checkpoint #1 (Step 5 1,040/1,040 kicks + Step 6 knee walking), then Step 8 (Clothed Relearning + Visual #6).
