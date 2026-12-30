# Unit-1 Step 6 Walking Models — Uniformly Scaled to the 107.64 kg Basis (ESTIMATE)

- **Created:** 2026-12-21 (PT)
- **Built by:** `../eval/build_models_10764.py` (uses repo-relative paths since Dec 30, 2026).
- **Method:** Uniform mass and inertia scaling (**ESTIMATE**, not the documented part-by-part mass placement).
- **Basis model:** `FS-L-male` (six-foot L full-size parametric male, 1830 mm; original compiled mass `93.417498 kg` after the Dec 30, 2026 T-800 reproportioning, target `107.640000 kg`; it was `95.757019 kg` before).
- **Scale factor:** `k = 107.64 / 93.417498 = 1.1522466562` (+15.22%) since the Dec 30, 2026 T-800 reproportioning (it was `k = 107.64 / 95.757019 = 1.1240951483`, +12.41%, before), applied uniformly to every `<inertial>` mass and inertia across all 13 walking models, so `FS-L-male` compiles to 107.64 kg, matching the Step 5 107.64 kg basis and the Rev C fab package. The walking models start from slightly different original masses than the Step 5 kick models, so this k differs from the Step 5 kick-model k (1.1288444042 since Dec 30, 2026; 1.1018814741 before).
- **Layout:** each target lives in `models/<target>/clrfull_L/unit1_L.xml` with its `unit1_L.meta.json`, the layout the `SIX_FOOT_MODELS` loader expects.
- **link_mm fix:** `roadmap_step6_knee_walk.py` only rescales `meta.json` `link_mm` when it is a dict, but `link_mm` is a float, so the FS-S, FS-M and female variants never had their link length scaled. Each variant's `link_mm` here is set from the thigh/shank length measured on its own compiled XML.
- **Geometry (Dec 30, 2026):** all 13 models were regenerated from the T-800-proportioned `six_foot_L_scenarioC` reference (`sim/mujoco/reproportion_t800.py`), so the geometry is the T-800 proportions, not the Dec 12 scaled desktop proportions. Only `FS-L-male` has been retuned on the new body so far (opt-in `RETUNE_T800_V1` below); the other 12 targets are TODO. Unchanged by the mass scaling: compliant skin, actuator structure, start pose and all relative variant ratios (S/M/L, male/female, standard/HD). Actuator `kp`/`kv` in each meta are scaled with mass and size as the build script does.

## Model Masses (ESTIMATE — Uniform Scaling, T-800 proportions since Dec 30, 2026)

| Target | Height (mm) | Tier | Sex | Original compiled mass (kg) | Scaled compiled mass (kg) | link_mm | Skin (mm) | XML MD5 |
| :--- | ---: | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| FS-L-male (basis) | 1830 | standard | male | 93.4175 | 107.6400 | 428.374 | 2 | `520a8251d7c754b29c30ffdc82d1d04b` |
| FS-L-female | 1830 | standard | female | 87.9800 | 101.3747 | 426.173 | 2 | `867ea05e888f7ba61d948f8ee68b6e08` |
| FS-HD-L-male | 1830 | hd | male | 104.3847 | 120.2769 | 428.374 | 5 | `bee6247f2995a14ba3db78f94d11dc57` |
| FS-HD-L-female | 1830 | hd | female | 98.3089 | 113.2761 | 426.173 | 5 | `73c7e276efa2a306c8bdb081667c8b6b` |
| FS-M-male | 1676 | standard | male | 71.7624 | 82.6880 | 392.325 | 2 | `fce155fe28eebb5fef9a1efe9d8b13a3` |
| FS-M-female | 1676 | standard | female | 67.5854 | 77.8750 | 390.309 | 2 | `18b7abd824ab367119d801daafed2929` |
| FS-HD-M-male | 1676 | hd | male | 80.1873 | 92.3956 | 392.325 | 5 | `9c8035010af5b44498925fd9402c7089` |
| FS-HD-M-female | 1676 | hd | female | 75.5199 | 87.0176 | 390.309 | 5 | `fac9c3aacc0e0aba013085d3f5e9ba75` |
| FS-S-male | 1524 | standard | male | 53.9548 | 62.1692 | 356.744 | 2 | `4dee88904b7ed0c9e760c34a72697063` |
| FS-S-female | 1524 | standard | female | 50.8143 | 58.5506 | 354.911 | 2 | `983efc4f3504e6dbe5730232b2226ea6` |
| FS-HD-S-male | 1524 | hd | male | 60.2891 | 69.4679 | 356.744 | 5 | `8bab6f57bbdfe41c966068488fa01fcf` |
| FS-HD-S-female | 1524 | hd | female | 56.7798 | 65.4244 | 354.911 | 5 | `00b3fc448ac186c81fab409fe54291fd` |
| six_foot_L_ref | 1830 | ref | male | 95.6963 | 110.2658 | 431.829 | 2 | `385aab756841ebed9c9b22738d556c08` |

See `manifest_10764.json` for the full per-model parameters (`k_val`, `rho`, `mass_ratio`). Its `root` and `xml` fields hold repo-relative paths since Dec 30, 2026; the files are under `models/<target>/clrfull_L/`.

## Opt-in T-800 Retune Configs (2026-12-30)

| Path | Description |
| :--- | :--- |
| `sim/mujoco/step6_10764_retune/configs/cfg_t800_walk_v1.json` | Opt-in `RETUNE_T800_V1` stand/walk/push config for the T-800-proportioned `FS-L-male` (107.64 kg): `hip_d=0.1032`, `b_off=0.014`, `wfloor=0.7`, `swc=0.15`, `kpg_hip_roll=1.35`, `kpg_ankle_roll=1.20`. Practice verification (ESTIMATE): stand 20/20 strict (max tilt 0.41 deg), flat walk 18/20 strict (median 0.6592 m/s), practice backward push 26/40 strict (28/40 upright). `RETUNE_V3` and `sim/mujoco/step6_10764_retune/configs/cfg_m3_final.json` remain untouched. |
| `sim/mujoco/step6_10764_retune/configs/cfg_t800_walk_v2.json` | Opt-in `RETUNE_T800_V2` stand/walk/push config for T-800-proportioned `FS-L-male` (107.64 kg): `wfloor=0.60`, `swing_id=0.15` on top of V1. Practice verification (ESTIMATE): stand 20/20 strict (max tilt 0.41 deg), flat walk 20/20 strict (median 0.6600 m/s), practice backward push 23/40 strict (24/40 upright); `wfloor=0.60` with default `swing_id=0.50` achieves 30/40 strict on push and 19/20 strict on flat walk. V1 and `sim/mujoco/step6_10764_retune/configs/cfg_m3_final.json` remain untouched. |
