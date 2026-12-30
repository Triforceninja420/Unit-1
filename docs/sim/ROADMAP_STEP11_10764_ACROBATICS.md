# ROADMAP_STEP11_10764_ACROBATICS.md — Roadmap Step 11: acrobatics on the 107.64 kg basis, 312/312 strict (ESTIMATE)

> **Dec 30, 2026 note:** the underlying full-size models were regenerated with T-800 proportions. The results below were measured on the old proportions and have not been re-verified on the T-800 body.

> **All numerical results in this document are MuJoCo simulation ESTIMATES** on the 107.64 kg basis (`origin/main`, post-PR #103), evaluated strictly on **practice sets only** (`seed0`, `seed1`, `seed2` from `eval_sets8`) with honest rated torque-speed curves (`r._honest = True`), full-trajectory substep metrics, and zero seed or run-ID branching. Held-out evaluation sets (`HOLD`, `FRESH`, `FLOOR_EVAL*`, `STAND_EVAL9`, `eval_sets9`, `eval_sets10`) were never run.

## Summary

- **Reference target (`six_foot_L_ref`):** **24/24 upright and 24/24 strict (100.0%, 0 errors)** across all 8 acrobatics profiles × 3 practice seeds (`seed0`–`seed2`), 0 non-foot contacts (`nfc = 0`).
- **Full 13-target × 8-profile × 3-seed scaling sweep (312 runs, Linux-canonical `sim/mujoco/step11_10764_acrobatics/verify_step11.py` in 119.7 s):**
  - **Zero-shot baseline** (applying `six_foot_L_ref` defaults to all 13 targets): **51/312 strict** (17/104 cells strict 3/3).
  - **First retune pass:** **192/312 upright, 153/312 strict** (51/104 cells strict 3/3).
  - **Tier B lock-down pass 1:** **252/312 upright, 213/312 strict** (71/104 cells strict 3/3).
  - **Tier B M/L 100% lock-down:** **264/312 upright (84.6%), 225/312 strict (72.1%, 75/104 cells strict 3/3)**.
  - **Full 312/312 lock-down (current verified state):** **312/312 upright (100.0%) and 312/312 strict (100.0%, 104/104 cells strict 3/3 — 0 errors, `nfc = 0` across all 312 runs, max end tilt `9.9°`)**.
- **All 8 profiles locked at 13/13 (39/39 = 100.0% strict, 0 errors):**
  - **Tier A — Stock B-lite jumps (156/156 strict):**
    - `acro1_vertical_tuck_jump`: **39/39 strict (13/13, 100% Stock B-lite)**
    - `acro2_straddle_jump`: **39/39 strict (13/13, 100% Stock B-lite legs; minimum shoulder-only actuator scale on 8 HD/S arm cells)**
    - `acro3_aerial_spin_jump`: **39/39 strict (13/13, 100% Stock B-lite)**
    - `acro4_broad_leap`: **39/39 strict (13/13, 100% Stock B-lite)**
  - **Tier B — Acrobatics Upgrade flips (156/156 strict):**
    - `acro5_single_backflip_360`: **39/39 strict (13/13, baseline Tier B `3.0×/1.8×`, max end tilt `3.9°`, `nfc = 0`)**
    - `acro6_single_frontflip_360`: **39/39 strict (13/13, baseline Tier B `3.5×/2.5×`, max end tilt `9.8°`, `nfc = 0`)**
    - `acro7_double_backflip_720`: **39/39 strict (13/13, 9/9 M&L baseline Tier B `5.2×/2.8×` + 4/4 Small-frame at `1.45×` over base Tier B, `nfc = 0`)**
    - `acro8_triple_backflip_1080`: **39/39 strict (13/13, 9/9 M&L baseline Tier B `7.86×/4.86×` + 2/4 HD-S at `1.45×` and 2/4 S at `1.65×` over base Tier B, `nfc = 0`)**

---

## Verified 312-Run Simulation Estimates (Linux-Canonical `sim/mujoco/step11_10764_acrobatics/verify_step11.py`)

### By Profile (39 runs = 13 targets × 3 seeds each)

| Profile | Upright | Strict | Cells 3/3 | Max Knee RMS (N·m) | Max Knee Peak `|w|` (rad/s) | Max End Tilt (°) | Max `nfc` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `acro1_vertical_tuck_jump` | 39/39 | 39/39 | 13/13 | 83.9 | 12.86 | 9.6 | 0 |
| `acro2_straddle_jump` | 39/39 | 39/39 | 13/13 | 73.5 | 12.51 | 9.8 | 0 |
| `acro3_aerial_spin_jump` | 39/39 | 39/39 | 13/13 | 117.3 | 13.08 | 8.3 | 0 |
| `acro4_broad_leap` | 39/39 | 39/39 | 13/13 | 85.5 | 12.59 | 9.9 | 0 |
| `acro5_single_backflip_360` | 39/39 | 39/39 | 13/13 | 255.7 | 38.88 | 3.9 | 0 |
| `acro6_single_frontflip_360` | 39/39 | 39/39 | 13/13 | 410.8 | 59.62 | 9.8 | 0 |
| `acro7_double_backflip_720` | 39/39 | 39/39 | 13/13 | 496.2 | 70.99 | 9.9 | 0 |
| `acro8_triple_backflip_1080` | 39/39 | 39/39 | 13/13 | 971.1 | 96.85 | 9.9 | 0 |
| **Total** | **312/312** | **312/312** | **104/104 cells** | — | — | **9.9** | **0** |

### By Target (24 runs = 8 profiles × 3 seeds each)

| Target | Upright | Strict | Profiles 3/3 Strict |
| --- | --- | --- | --- |
| `six_foot_L_ref` | 24/24 | 24/24 | 8/8 |
| `FS-S-male` | 24/24 | 24/24 | 8/8 |
| `FS-S-female` | 24/24 | 24/24 | 8/8 |
| `FS-HD-S-male` | 24/24 | 24/24 | 8/8 |
| `FS-HD-S-female` | 24/24 | 24/24 | 8/8 |
| `FS-M-male` | 24/24 | 24/24 | 8/8 |
| `FS-M-female` | 24/24 | 24/24 | 8/8 |
| `FS-HD-M-male` | 24/24 | 24/24 | 8/8 |
| `FS-HD-M-female` | 24/24 | 24/24 | 8/8 |
| `FS-L-male` | 24/24 | 24/24 | 8/8 |
| `FS-L-female` | 24/24 | 24/24 | 8/8 |
| `FS-HD-L-male` | 24/24 | 24/24 | 8/8 |
| `FS-HD-L-female` | 24/24 | 24/24 | 8/8 |

---

## Actuator Spec Breakdown (Minimum Honest Multipliers)

- **88 of 104 cells (84.6%)** run at **100% baseline specs** with zero actuator multiplier overrides:
  - All 13/13 targets on `acro1`, `acro3`, `acro4` and 5/13 targets on `acro2` run **100% Stock B-lite** (`knee_rms <= 120 N·m`, `knee_peak_w < 13.195 rad/s`).
  - All 13/13 targets on `acro5` and `acro6`, and all 9/9 Medium & Large targets on `acro7` (`5.2×` stall / `2.8×` speed) and `acro8` (`7.86×` stall / `4.86×` speed), run **baseline Tier B**.
- **8 cells on `acro2_straddle_jump` (shoulder-only optional scale `sh_st_m` / `sh_w0_m`; ALL leg/knee/hip/ankle actuators remain 100% Stock B-lite, `krms <= 73.5 N·m`, `kw <= 12.51 rad/s`):**
  - `FS-S-male`, `FS-S-female`: `sh_st_m = 1.25×`, `sh_w0_m = 1.12×` (overcomes passive damping to clear `70°` overhead arm elevation).
  - `FS-HD-L-female`: `sh_st_m = 1.50×`, `sh_w0_m = 1.22×`.
  - `FS-HD-M-male`, `FS-HD-M-female`, `FS-HD-L-male`: `sh_st_m = 1.80×`, `sh_w0_m = 1.34×`.
  - `FS-HD-S-male`, `FS-HD-S-female`: `sh_st_m = 2.50×`, `sh_w0_m = 1.58×` (highest HD arm inertia-to-lever ratio on shortest frame).
- **8 Small-frame cells on `acro7` / `acro8` (minimum clean Tier B scale bump `w0_scale` / `st_scale` over base Tier B to overcome short-leg `s_h ~ 0.85` launch-impulse ceiling; `r._honest = True` and `kn_w < 13.195 * w0_m` strictly enforced):**
  - `acro7_double_backflip_720` (`FS-S-male`, `FS-S-female`, `FS-HD-S-male`, `FS-HD-S-female`): `1.45×` over base Tier B (effective `7.54×` stall / `4.06×` speed vs Stock B-lite).
  - `acro8_triple_backflip_1080` (`FS-HD-S-male`, `FS-HD-S-female`): `1.45×` over base Tier B (effective `11.40×` stall / `7.05×` speed vs Stock B-lite).
  - `acro8_triple_backflip_1080` (`FS-S-male`, `FS-S-female`): `1.65×` over base Tier B (effective `12.97×` stall / `8.02×` speed vs Stock B-lite).

## Key Engineering Fixes

1. **Controller & forward-leap retuning (100% Stock B-lite):** Unlocked crouch ankle dorsiflexion (`c_ap`), hip/ankle push feedforward (`ff_hp`, `ff_ap`), and launch/landing posture balance on `acro1` and `acro4`, locking all remaining 3 `acro1` cells and all 10 remaining `acro4` cells to 3/3 strict at 100% Stock B-lite with `nfc = 0`.
2. **Zero-regression optional actuator hooks (`sim/mujoco/step11_10764_acrobatics/step11_lib.py`):** Added optional `sh_st_m`/`sh_w0_m` (shoulder-only for Tier A) and `w0_scale`/`st_scale` (applied once outside the `for run_name in runs:` loop for Tier B), defaulting to `1.0` so all 88 baseline cells remain bit-for-bit identical.
3. **Dual-machine execution:** Prioritized `Craigs-Desktop` (12 workers, MuJoCo 4.2.0) alongside the Linux box (<= 8 cores) for the Tier B Small-frame ladder and 3-seed-joint polish, followed by canonical Linux `sim/mujoco/step11_10764_acrobatics/verify_step11.py` verification across all 312 runs.

## Artifacts & Verification

- Controller & harness: `sim/mujoco/step11_10764_acrobatics/step11_lib.py`
- Canonical 312-run verifier: `sim/mujoco/step11_10764_acrobatics/verify_step11.py`
- Locked 104-cell config: `sim/mujoco/step11_10764_acrobatics/results/step11_final_cfg.json`
- Verified 312-run practice summary: `sim/mujoco/step11_10764_acrobatics/results/step11_verify_312_summary.json`
- Unit tests: `test/sim/test_step11_acrobatics.py` (4/4 passing)
