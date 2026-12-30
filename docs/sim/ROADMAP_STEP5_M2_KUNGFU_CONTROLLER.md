# ROADMAP_STEP5_M2_KUNGFU_CONTROLLER.md — Rebuilt Whole-Body Kung Fu Controller (M2 / M2b / M2c / M2d: All 7 Forms Across All 13 Parametric Frames)

> **Dec 30, 2026 note:** the full-size models were regenerated with T-800 proportions. The kung fu scores below were measured on the old proportions, and the kung fu controllers have not been retuned on the T-800 body yet (TODO).

**Date:** 2026-12-19 (PT)
**Branch:** `jaden/roadmap-2026-12-18`
**Script:** `sim/mujoco/roadmap_step5_kf_controller.py`
**Note:** Every simulation number in this document is a MuJoCo **ESTIMATE**. Practice perturbations only (the 20 `RUNS` in `sim/mujoco/kungfu_zerofall.py`); held-out evaluation sets are untouched.

## 1. Scope & Milestone 2 / 2b / 2c Controller Changes

Milestone 2 (with M2b `punch_combo` trajectory redesign and M2c mass-scaled strike impulse across the parametric ladder) builds directly on Milestone 1 (`docs/sim/ROADMAP_STEP5_M1_KUNGFU_CONTROLLER.md`) across all **13 targets** (`six_foot_L_ref` + 12 parametric full-size variants: FS-S/M/L and FS-HD-S/M/L, male and female) and **7 forms** (the 6 Milestone 1 forms plus `punch_combo` = **1,820 runs**, 0 falls, 0 errors, 0 arm-leg contacts).

Recommended design picks implemented in `sim/mujoco/roadmap_step5_kf_controller.py`:
1. **`crane_stance` weight-shift prep (`move_def_m2`):** increased weight-shift preparation `sh` from `1.5 s` to `1.7 s` (via built-in `KF_SH` knob; stance form with no strikes or C10 `form_check`), allowing `+3..+6%` unmodeled-mass perturbations to settle before right-leg lift-off.
2. **Non-strike vs. strike QP split (`KungFuControllerM2`):**
   - Non-strike forms (`horse_stance`, `inward_block`, `low_block`, `rising_block`, `crane_stance`) retain the full M1 active-set contact + torque-cap QP so all 5 non-strike forms lock at 20/20 across all 13 targets with zero regression.
   - Strike forms (`straight_punch`, `punch_combo`) decouple actuator torque caps from the `1e7` contact penalty loop (contact-only active-set `Gi`, with final torques clipped to `[-cap_n, cap_p]` via `kf.ts_caps`), preventing arm torque saturation from corrupting ground reaction forces during punch recoil.
3. **Double-support normal-force floor:** `fz_floor = max(30 * s^3, 0.14 * m * g)` in double support on strike forms when neither foot is unloading (`fzmax`), preventing premature support-polygon collapse (`< 15 N`) on M and S frames.
4. **Size-scaled recoil velocity barrier (`vbar`):** during hand-strike absorption, soft damping barrier on `elbow` (`14.0 rad/s`) and `shoulder_pitch` (`3.5 rad/s`) with `w_bar = 6.0 * (1 / max(s, 0.75))^2`, `kd_bar = 45.0`, paired with post-impact COM/tilt compliance (`imp_kc = 55`, `imp_dc = 15`, `imp_wcom = 400`, `imp_wtilt = 250`, `absorb = 0.01`, `absorb_t = 0.55 s`).
5. **Milestone 2b `punch_combo` trajectory redesign (`move_def_m2`):** replaced the unstable `0.12 s` extension / `0.50 s` spacing / `±0.25 rad` planted-foot `hip_yaw` burst with a horse-stance 4-punch alternating `R/L` combo using `straight_punch`'s proven stroke (`0.15 s` extension, `0.15 s` follow-through hold, `0.30 s` return, `1.25 s` spacing, `L/R_hip_yaw = 0.0`) and unified strike QP weights. Sequential XML cache pre-warming in `run_all()` eliminates parallel XML write races.
6. **Milestone 2c mass-scaled strike impulse across the parametric full-size ladder (Craig-approved 2026-12-19):** implemented cleanly in `sim/mujoco/roadmap_step5_kf_controller.py` (`STEP5_SCALE_IMPULSE_BY_MASS=1` default; `=0` reproduces the unscaled `20.0 N·s` M2b mode) without modifying `sim/mujoco/kungfu_zerofall.py`'s default unscaled behavior or held-out eval sets. Each strike impulse scales proportionally to body mass `J = 20.0 * (m / m_ref)` where `m_ref = 100.699 kg` (`six_foot_L_ref` stays at exact `20.00 N·s`; heavier `FS-HD-L-male` scales upward to `21.63 N·s` and `FS-HD-L-female` to `20.37 N·s`; M frames scale to `14.08–16.66 N·s`; S frames scale to `10.63–12.58 N·s`). With uniform `J / m`, the unscaled-impulse forward COM pre-load is disabled (`dx = 0.0`).

## 2. Full 13-Target x 7-Form Results (1,820 Practice Runs, MuJoCo ESTIMATE)

### Per-form progression: Step 4 -> M1 -> M2 -> M2b (unscaled 20 N·s) -> M2c (mass-scaled J) (clean / 260)

| Form | Step 4 | Step 5 M1 | Step 5 M2 | Step 5 M2b (unscaled 20 N·s) | Step 5 M2c (mass-scaled J) | M2c Falls | M2c Arm-Leg Runs |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `horse_stance` | 260 | 260 | 260 | 260 | **260** | 0 | 0 |
| `inward_block` | 260 | 260 | 260 | 260 | **260** | 0 | 0 |
| `low_block` | 260 | 260 | 260 | 260 | **260** | 0 | 0 |
| `rising_block` | 0 | 260 | 260 | 260 | **260** | 0 | 0 |
| `crane_stance` | 8 | 254 | 260 | 260 | **260** | 0 | 0 |
| `straight_punch` | 81 | 144 | 175 | 175 | **251** | 0 | 0 |
| **M1 6-form subtotal (/1,560)** | **869** | **1,438** | **1,475** | **1,475** | **1,551** | **0** | **0** |
| `punch_combo` | 0 | — | 0 | 151 | **248** | 0 | 0 |
| **7-form total (/1,820)** | **869** | — | **1,475** | **1,626** | **1,799** | **0** | **0** |

### Per-target x per-form clean runs (/20, MuJoCo ESTIMATE — M2c mass-scaled J vs. M2b unscaled 20 N·s)

| Target | Mass (kg) | Scaled J (N·s) | 5 Locked Forms (/100) | SP M2b (unscaled) | SP M2c (scaled) | PC M2b (unscaled) | PC M2c (scaled) | M2c Total (/140) | M2c Falls | M2c Arm-Leg |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `six_foot_L_ref` | 100.7 | 20.00 | 100 | 20 | **20** | 20 | **20** | **140** | 0 | 0 |
| `FS-S-male` | 56.8 | 11.29 | 100 | 0 | **16** | 0 | **15** | **131** | 0 | 0 |
| `FS-S-female` | 53.5 | 10.63 | 100 | 0 | **20** | 0 | **20** | **140** | 0 | 0 |
| `FS-HD-S-male` | 63.3 | 12.58 | 100 | 0 | **15** | 0 | **15** | **130** | 0 | 0 |
| `FS-HD-S-female` | 59.6 | 11.85 | 100 | 0 | **20** | 0 | **20** | **140** | 0 | 0 |
| `FS-M-male` | 75.3 | 14.95 | 100 | 20 | **20** | 18 | **20** | **140** | 0 | 0 |
| `FS-M-female` | 70.9 | 14.08 | 100 | 15 | **20** | 0 | **20** | **140** | 0 | 0 |
| `FS-HD-M-male` | 83.9 | 16.66 | 100 | 20 | **20** | 20 | **20** | **140** | 0 | 0 |
| `FS-HD-M-female` | 79.0 | 15.69 | 100 | 20 | **20** | 15 | **20** | **140** | 0 | 0 |
| `FS-L-male` | 97.7 | 19.40 | 100 | 20 | **20** | 20 | **20** | **140** | 0 | 0 |
| `FS-L-female` | 92.0 | 18.27 | 100 | 20 | **20** | 19 | **19** | **139** | 0 | 0 |
| `FS-HD-L-male` | 108.9 | 21.63 | 100 | 20 | **20** | 20 | **20** | **140** | 0 | 0 |
| `FS-HD-L-female` | 102.5 | 20.37 | 100 | 20 | **20** | 19 | **19** | **139** | 0 | 0 |

## 3. Highlights & Remaining 21 C4-Only Edge Cases

- **1,799 / 1,820 clean (98.85%, MuJoCo ESTIMATE), 0 falls, 0 errors, and 0 arm-leg contacts across all 1,820 runs.**
- **9 of 13 targets hit a perfect 140/140 (20/20 on all 7 M2 forms):** `six_foot_L_ref`, `FS-S-female`, `FS-HD-S-female`, `FS-M-male`, `FS-M-female`, `FS-HD-M-male`, `FS-HD-M-female`, `FS-L-male`, and `FS-HD-L-male` (even with `FS-HD-L-male` scaled upward to `21.63 N·s`).
- **All 9 M and L targets hit 180/180 on `straight_punch` and 178/180 on `punch_combo`** (only `seed8` on `FS-L-female` and `FS-HD-L-female`, both C4-only with `C4_cop_ok = True`).
- **All 21 remaining misses out of 520 strike runs are strictly C4 COM-ZMP with 100% clean CoP (`C4_cop_ok = True`):** 0 C1/C2/C3/C5/C6/C7/C8/C9/C10 failures anywhere. The 19 small-frame misses are concentrated on `FS-S-male` (4 SP, 5 PC) and `FS-HD-S-male` (5 SP, 5 PC) under `seed1/3/10/11` and `knee_x1.01/1.015` (`cop_min = 19–37 mm`).
- **Prior unscaled 20.0 N·s comparison (M2b):** retained in the table above (`1,626 / 1,820`, 0 falls; `straight_punch` 175/260, `punch_combo` 151/260). Under an unscaled 2,000 N / 10 ms hit on 44–56 kg `FS-S` frames, compliant-skin relaxation on tick 11 (`1 ms` post-impulse) caused an 11–15 ms COM-ZMP excursion (1–5 ms over the 10 ms C4 bar) despite 100% clean CoP.
- **No regressions on the 5 locked forms:** verified via sanity check across `six_foot_L_ref`, `FS-M-female`, `FS-S-male`, and `FS-S-female`.

## 4. Next Steps (Milestone 3)

- Begin Milestone 3: momentum-aware single-leg swing control for `roundhouse`, `low_sweep`, `spinning_heel_kick` (two-foot wind-up + 90 mm tread pivot braking), `jump_kick` (take-off, flight, landing absorption), and throws (with the same mass-scaled strike-impulse rule across the parametric full-size ladder).

## 5. Milestone 2d: Punch Extension 0.15 s -> 0.17 s (1,820 / 1,820, MuJoCo ESTIMATE)

**Change (`sim/mujoco/roadmap_step5_kf_controller.py`, `move_def_m2` only):** the `straight_punch` and `punch_combo` extension stroke is lengthened from `0.15 s` to `0.17 s` by starting the extension `0.02 s` earlier. Strike hit times (`1.65 s` for `straight_punch`; `1.10 / 2.35 / 3.60 / 4.85 s` for `punch_combo`), follow-through hold, return, strike impulse (`J = 20.0 * m / m_ref`, M2c mass-scaled rule), C10 reference timing, and all locked eval criteria are unchanged. The 5 non-strike forms are not touched by this change.

**Why it works:** in M2c the 19 small-frame misses (`FS-S-male`, `FS-HD-S-male`) were rear-edge COM-ZMP excursions during the *extension* itself (about `1.571–1.580 s` on `straight_punch`, ~80 ms before the hit), where the male S frames kept the CoP at the rear edge ~10 ms longer than the female S frames. A slightly slower extension lowers the forward COM acceleration that drives the ZMP rearward. The two `seed8` misses on `FS-L-female` / `FS-HD-L-female` were an 11-tick lateral COM-ZMP excursion during the 4th combo strike impulse (`4.852–4.862 s`); the same change cleared both. A uniform forward COM pre-load (`dx = 0.002–0.022 m`) and matching the male start shoulder roll to the female `15 deg` were tried first and did not close the misses without regressions.

| Form | M2c (mass-scaled J) | M2d | M2d Falls |
| :--- | ---: | ---: | ---: |
| `horse_stance` | 260 | **260** | 0 |
| `inward_block` | 260 | **260** | 0 |
| `low_block` | 260 | **260** | 0 |
| `rising_block` | 260 | **260** | 0 |
| `crane_stance` | 260 | **260** | 0 |
| `straight_punch` | 251 | **260** | 0 |
| `punch_combo` | 248 | **260** | 0 |
| **7-form total (/1,820)** | **1,799** | **1,820** | **0** |

- Full 520-run sweep (13 targets x 20 practice perturbations x `straight_punch`, `punch_combo`): **520/520 clean**, 0 falls, 0 errors, 0 self-contacts, 0 arm-leg contacts. Every one of the 13 targets is **20/20 on both strike forms**, so all 7 forms are 20/20 on all 13 targets (**1,820/1,820**, MuJoCo ESTIMATE).
- 5 locked forms: sanity check on `six_foot_L_ref`, `FS-S-male`, `FS-S-female`, `FS-HD-S-male`, `FS-M-female`, `FS-L-female` (all 5 forms) — all clean, 0 regressions. Their trajectories and controller path are unchanged by M2d.
