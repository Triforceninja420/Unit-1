# Unit-1 Step 6 Walking Models — Uniformly Scaled to the 107.64 kg Basis (ESTIMATE)

- **Created:** 2026-12-21 (PT)
- **Built by:** `../eval/build_models_10764.py` (copy of the build-machine script; it writes to its original working paths).
- **Method:** Uniform mass and inertia scaling (**ESTIMATE**, not the documented part-by-part mass placement).
- **Basis model:** `FS-L-male` (six-foot L full-size parametric male, 1830 mm; original compiled mass `95.757019 kg`, target `107.640000 kg`).
- **Scale factor:** `k = 107.64 / 95.757019 = 1.1240951483` (+12.41%), applied uniformly to every `<inertial>` mass and inertia across all 13 walking models, so `FS-L-male` compiles to 107.64 kg, matching the Step 5 107.64 kg basis and the Rev C fab package. The walking models start from slightly different original masses than the Step 5 kick models, so this k differs from the Step 5 kick-model k (1.1018814741).
- **Layout:** each target lives in `models/<target>/clrfull_L/unit1_L.xml` with its `unit1_L.meta.json`, the layout the `SIX_FOOT_MODELS` loader expects.
- **link_mm fix:** `roadmap_step6_knee_walk.py` only rescales `meta.json` `link_mm` when it is a dict, but `link_mm` is a float, so the FS-S, FS-M and female variants never had their link length scaled. Each variant's `link_mm` here is set from the thigh/shank length measured on its own compiled XML.
- **Preserved unchanged:** geometry, compliant skin, actuator structure, start pose and all relative variant ratios (S/M/L, male/female, standard/HD). Actuator `kp`/`kv` in each meta are scaled with mass and size as the build script does.

## Model Masses (ESTIMATE — Uniform Scaling)

| Target | Height (mm) | Tier | Sex | Original compiled mass (kg) | Scaled compiled mass (kg) | link_mm | Skin (mm) | XML MD5 |
| :--- | ---: | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| FS-L-male (basis) | 1830 | standard | male | 95.7570 | 107.6400 | 443.543 | 2 | `2b649404f812ecd39d1356f30ac4e69a` |
| FS-L-female | 1830 | standard | female | 90.0464 | 101.2207 | 440.934 | 2 | `2b642937e56cff465923cc23f37b855f` |
| FS-HD-L-male | 1830 | hd | male | 106.9989 | 120.2769 | 443.543 | 5 | `d45e645f6549fabe7757f8662cd25815` |
| FS-HD-L-female | 1830 | hd | female | 100.6179 | 113.1041 | 440.934 | 5 | `c98fe3cb9186f8946ae4f79911d78396` |
| FS-M-male | 1676 | standard | male | 73.5596 | 82.6880 | 406.217 | 2 | `a3ee050822c0458dd30c393d0a83a613` |
| FS-M-female | 1676 | standard | female | 69.1728 | 77.7568 | 403.828 | 2 | `041751a7400de3896f35e19e04f85b05` |
| FS-HD-M-male | 1676 | hd | male | 82.1955 | 92.3955 | 406.217 | 5 | `39192e9f5bd2808cb0d5ecbcc2454088` |
| FS-HD-M-female | 1676 | hd | female | 77.2936 | 86.8854 | 403.828 | 5 | `79af2bc01de1caf40743524954ed1dc5` |
| FS-S-male | 1524 | standard | male | 55.3060 | 62.1692 | 369.377 | 2 | `e1e455c1102a7708f95fb857bc2d5e57` |
| FS-S-female | 1524 | standard | female | 52.0078 | 58.4617 | 367.204 | 2 | `64d841ea7d16a96ecf78c12db1e8361d` |
| FS-HD-S-male | 1524 | hd | male | 61.7989 | 69.4679 | 369.377 | 5 | `e97fef6bf8510158c7a8d99877352ad2` |
| FS-HD-S-female | 1524 | hd | female | 58.1135 | 65.3251 | 367.204 | 5 | `8ec67070a4d7bdb472819cb1fb7cc2da` |
| six_foot_L_ref | 1830 | ref | male | 98.7386 | 110.9916 | 448.099 | 2 | `8a8c425729b1984c36af6ff9dff72f98` |

See `manifest_10764.json` for the full per-model parameters (`k_val`, `rho`, `mass_ratio`). Its `root` and `xml` fields hold the build machine's absolute paths; the files are here under `models/<target>/clrfull_L/`.

## Opt-in T-800 Retune Configs (2026-12-30)

| Path | Description |
| :--- | :--- |
| `sim/mujoco/step6_10764_retune/configs/cfg_t800_walk_v1.json` | Opt-in `RETUNE_T800_V1` stand/walk/push config for the T-800-proportioned `FS-L-male` (107.64 kg): `hip_d=0.1032`, `b_off=0.014`, `wfloor=0.7`, `swc=0.15`, `kpg_hip_roll=1.35`, `kpg_ankle_roll=1.20`. Practice verification (ESTIMATE): stand 20/20 strict (max tilt 0.41 deg), flat walk 18/20 strict (median 0.6592 m/s), practice backward push 26/40 strict (28/40 upright). `RETUNE_V3` and `sim/mujoco/step6_10764_retune/configs/cfg_m3_final.json` remain untouched. |
