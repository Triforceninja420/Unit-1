# Roadmap Step 11: Acrobatics (107.64 kg Basis)

> **All numerical results in this document are MuJoCo simulation ESTIMATES** on the 107.64 kg basis (`origin/main`, post-PR #103), evaluated strictly on **practice sets only** (`seed0`, `seed1`, `seed2` from `eval_sets8`) with honest rated torque-speed curves (`r._honest = True`), full-trajectory substep metrics, and zero seed or run-ID branching. Held-out evaluation sets (`HOLD`, `FRESH`, `FLOOR_EVAL*`, `STAND_EVAL9`, `eval_sets9`, `eval_sets10`) were never run.

## Summary

- **Reference target (`six_foot_L_ref`):** **24/24 upright and 24/24 strict (100.0%, 0 errors)** across all 8 acrobatics profiles × 3 practice seeds (`seed0`–`seed2`), 0 non-foot contacts (`nfc = 0`).
- **Full 13-target × 8-profile × 3-seed scaling sweep (312 runs, Linux-canonical `verify_step11.py` in 114.8 s):**
  - **Zero-shot baseline** (applying `six_foot_L_ref` defaults to all 13 targets): **51/312 strict** (17/104 cells strict 3/3).
  - **First retune pass:** **192/312 upright, 153/312 strict** (51/104 cells strict 3/3).
  - **Tier B lock-down pass 1:** **252/312 upright, 213/312 strict** (71/104 cells strict 3/3).
  - **Final Tier B M/L 100% lock-down:** **264/312 upright (84.6%)**, **225/312 strict (72.1%, 75/104 cells strict 3/3 — 4.4× the baseline)**.
- **Three full profiles locked at 13/13 (39/39 = 100.0% strict, 0 errors):**
  - `acro3_aerial_spin_jump` (Tier A, Stock B-lite): **39/39 strict (13/13)**
  - `acro5_single_backflip_360` (Tier B, Upgrade): **39/39 strict (13/13, max end tilt 3.9°, `nfc = 0`)**
  - `acro6_single_frontflip_360` (Tier B, Upgrade): **39/39 strict (13/13, max end tilt 9.8°, `nfc = 0`)**
- **All 9/9 Medium & Large full-size models are 100.0% strict across ALL FOUR Tier B multi-rotational flips (`acro5`, `acro6`, `acro7`, `acro8`):**
  - `acro7_double_backflip_720`: **9/13 strict (27/39 — 9× the 1/13 baseline, max end tilt 9.9°, `nfc = 0`)**
  - `acro8_triple_backflip_1080`: **9/13 strict (27/39, max end tilt 9.9°, `nfc = 0`)**

---

## Hardware Tiers & Actuator Specs (Simulation Estimates)

| Tier | Profiles | Speed Multiplier (`w0`) | Torque Multiplier (`stall`) | Strict Hardware Gate |
| --- | --- | --- | --- | --- |
| **Tier A — Stock B-lite** | `acro1`, `acro2`, `acro3`, `acro4` | `1.0×` | `1.0×` | `knee_rms <= 120.0 N·m`, `knee_peak_w < 13.195 rad/s`, `end_tilt <= 10.0°`, `nfc == 0` |
| **Tier B — Upgrade** | `acro5_single_backflip_360` | `3.0×` | `1.65×` | `knee_peak_w < 13.195 * w0_m`, `end_tilt <= 10.0°`, `nfc == 0` |
| **Tier B — Upgrade** | `acro6_single_frontflip_360` | `4.95×` | `2.75×` | `knee_peak_w < 13.195 * w0_m`, `end_tilt <= 10.0°`, `nfc == 0` |
| **Tier B — Upgrade** | `acro7_double_backflip_720` | `5.2×` | `2.8×` | `knee_peak_w < 13.195 * w0_m`, `end_tilt <= 10.0°`, `nfc == 0` |
| **Tier B — Upgrade** | `acro8_triple_backflip_1080` | `7.86×` | `4.86×` | `knee_peak_w < 13.195 * w0_m`, `end_tilt <= 10.0°`, `nfc == 0` |

---

## Reference Target (`six_foot_L_ref`) — 24/24 Strict (Estimates, `seed0`)

| Profile | Tier | Strict | Air Time (s) | Foot Z (m) | Key Acrobatics Metric | End Tilt (°) | Knee RMS (N·m) | Knee Peak ω (rad/s) | Non-Foot Contacts |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `acro1_vertical_tuck_jump` | Stock B-lite | 3/3 | 0.308 | 0.26 | Tuck knee >= 85° | 0.33 | 76.6 | 12.25 | 0 |
| `acro2_straddle_jump` | Stock B-lite | 3/3 | 0.224 | 0.20 | Hip abd 29.5°, 3D arm elev 71.4° | 8.63 | 73.5 | 11.36 | 0 |
| `acro3_aerial_spin_jump` | Stock B-lite | 3/3 | 0.240 | 0.18 | Aerial yaw 30.2° | 3.72 | 89.7 | 12.30 | 0 |
| `acro4_broad_leap` | Stock B-lite | 3/3 | 0.306 | 0.26 | Forward leap +0.45 m | 5.55 | 76.2 | 12.25 | 0 |
| `acro5_single_backflip_360` | Upgrade | 3/3 | 0.486 | 1.46 | Pitch -362.0° | 2.59 | 238.5 | 32.80 | 0 |
| `acro6_single_frontflip_360` | Upgrade | 3/3 | 0.534 | 1.55 | Pitch +374.6° | 9.80 | 410.8 | 51.97 | 0 |
| `acro7_double_backflip_720` | Upgrade | 3/3 | 0.752 | 1.62 | Pitch -722.9° | 1.45 | 469.6 | 41.44 | 0 |
| `acro8_triple_backflip_1080` | Upgrade | 3/3 | 1.044 | 2.52 | Pitch -1067.5° | 6.71 | 948.2 | 64.30 | 0 |

---

## Full 13-Target × 8-Profile Matrix (312 Practice Runs, Estimates)

### By Profile (39 runs = 13 targets × 3 seeds each)

| Profile | Upright | Strict | Targets 3/3 Strict | Max Strict Knee RMS (N·m) | Max Strict Knee ω (rad/s) | Max Strict End Tilt (°) | Max Strict NFC |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `acro1_vertical_tuck_jump` | 30/39 | 30/39 | 10/13 | 79.6 | 12.86 | 9.6 | 0 |
| `acro2_straddle_jump` | 39/39 | 15/39 | 5/13 | 73.5 | 12.51 | 9.8 | 0 |
| `acro3_aerial_spin_jump` | 39/39 | 39/39 | 13/13 | 117.3 | 13.08 | 8.3 | 0 |
| `acro4_broad_leap` | 24/39 | 9/39 | 3/13 | 79.9 | 12.25 | 9.0 | 0 |
| `acro5_single_backflip_360` | 39/39 | 39/39 | 13/13 | 255.7 | 38.88 | 3.9 | 0 |
| `acro6_single_frontflip_360` | 39/39 | 39/39 | 13/13 | 410.8 | 59.62 | 9.8 | 0 |
| `acro7_double_backflip_720` | 27/39 | 27/39 | 9/13 | 496.2 | 54.07 | 9.9 | 0 |
| `acro8_triple_backflip_1080` | 27/39 | 27/39 | 9/13 | 971.1 | 71.25 | 9.9 | 0 |
| **Total** | **264/312** | **225/312** | **75/104 cells** | — | — | — | **0** |

### By Target (24 runs = 8 profiles × 3 seeds each)

| Target | Upright | Strict | Profiles 3/3 Strict |
| --- | --- | --- | --- |
| `six_foot_L_ref` | 24/24 | 24/24 | 8/8 |
| `FS-M-male` | 24/24 | 21/24 | 7/8 |
| `FS-M-female` | 24/24 | 21/24 | 7/8 |
| `FS-HD-M-male` | 24/24 | 21/24 | 7/8 |
| `FS-L-male` | 24/24 | 21/24 | 7/8 |
| `FS-HD-L-male` | 24/24 | 21/24 | 7/8 |
| `FS-L-female` | 18/24 | 18/24 | 6/8 |
| `FS-HD-M-female` | 18/24 | 15/24 | 5/8 |
| `FS-HD-L-female` | 18/24 | 15/24 | 5/8 |
| `FS-S-female` | 18/24 | 12/24 | 4/8 |
| `FS-HD-S-male` | 18/24 | 12/24 | 4/8 |
| `FS-S-male` | 15/24 | 12/24 | 4/8 |
| `FS-HD-S-female` | 15/24 | 12/24 | 4/8 |

---

## Honest Physical Findings & Remaining Errors

1. **Stock B-lite shoulder torque vs passive damping (`acro2_straddle_jump`):** On heavy-duty (`FS-HD-*`) and several female variants, the stock 60 N·m shoulder stall torque acting against passive shoulder damping physically caps 3D arm elevation during a ~0.22 s jump at ~40°–44° (below the 70° strict target), even though **all 13 targets (39/39 runs) land upright with 0 non-foot contacts**.
2. **Small-frame (`FS-S-*`) leg-stroke impulse ceiling on 720°/1080° multi-flips:** All 4 S-size variants (`FS-S-male`, `FS-S-female`, `FS-HD-S-male`, `FS-HD-S-female`) pass both `acro5_single_backflip_360` and `acro6_single_frontflip_360` at 100.0% strict (`nfc = 0`). On 720° (`acro7`) and 1080° (`acro8`), shorter S-size leg extension strokes (`s_h ~ 0.85`) limit vertical launch impulse and touchdown clearance across three independent physics-driven optimization strategies:
   - `acro8` S-size models reach `-1030°` to `-1083°` in mid-air with zero aerial contacts, then incur Phase 5 touchdown collapse (`nfc = 328–967`, `L_hand/head/pelvis`).
   - `acro7` S-size models reach `-621°` to `-712°` with Phase 3/5 hand-floor contacts (`nfc = 655–1159`).
3. **Root-cause landing-clearance fix:** Fixed an unconditional `land_el4 = -35°` overwrite in Phase 4 of `step11_lib.py` and exposed optional zero-regression Phase 3/4/5 tuck/landing clearance parameters (`p3_hp`, `p3_kn`, `p3_sh`, `p3_el`, `p4_hp`, `p4_kn`, `p4_ap`, `p5_kn`, `p5_uc`), unlocking +72 additional strict runs (+24 cells) with zero regressions.

## Artifacts & Verification

- Controller & harness: `sim/mujoco/step11_10764_acrobatics/step11_lib.py`
- Canonical 312-run verifier: `sim/mujoco/step11_10764_acrobatics/verify_step11.py`
- Locked 104-cell config: `sim/mujoco/step11_10764_acrobatics/results/step11_final_cfg.json`
- Verified 312-run practice summary: `sim/mujoco/step11_10764_acrobatics/results/step11_verify_312_summary.json`
- Unit tests: `test/sim/test_step11_acrobatics.py` (4/4 passing)
