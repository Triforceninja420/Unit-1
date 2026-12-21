# Unit-1 Kick Simulation Models — Uniformly Scaled to 107.64 kg Basis (ESTIMATE)

- **Created:** 2026-12-20 (PT)
- **Source models (unchanged):** `/tmp/unit1_roadmap_step4/kf/*_kfpiv2_skin_sc.xml` (13 targets)
- **Method:** Uniform mass and inertia scaling (**ESTIMATE**, not the documented part-by-part mass placement from `docs/overview/FULLSIZE_MASS_BUDGET.md` section 23).
- **Basis model:** `FS-L-male` (the six-foot L full-size parametric male variant; original compiled kick XML mass = `97.687458 kg`, target = `107.640000 kg`).
- **Scale factor:** `k = 107.64 / 97.687458 = 1.1018814741` (`+10.1881%`), applied uniformly to every `<inertial>` `mass` and `diaginertia` across all 41 bodies in all 13 kick XMLs.
- **Preserved unchanged:** All geometry (`body_pos`, `body_ipos`, `geom_pos`, `geom_size`), compliant skin tendons, self-collision setup, foot plates (`L_plate`, `R_plate`), actuators, start pose, and all relative variant ratios (S/M/L, male/female, standard/HD).
- **Note on `six_foot_L_ref`:** Because `FS-L-male` (97.6875 kg) is the six-foot L full-size model used as the 107.64 kg basis, applying the same factor `k` scales `six_foot_L_ref` (100.6986 kg, which is ~1% taller at 1848.8 mm vs 1830 mm) to `110.9579 kg`, preserving its original ratio to `FS-L-male`.
- **Kick performance:** No kick tuning or kick evaluation runs have been executed on these models.

## Model Masses (ESTIMATE — Uniform Scaling)

| Target | Original Compiled Mass (kg) | Scaled Compiled Mass (kg) | Scale Factor |
| :--- | ---: | ---: | ---: |
| FS-L-male (basis) | 97.6875 | 107.6400 | 1.1018814741 |
| FS-L-female | 91.9768 | 101.3475 | 1.1018814741 |
| FS-HD-L-male | 108.9292 | 120.0271 | 1.1018814741 |
| FS-HD-L-female | 102.5483 | 112.9961 | 1.1018814741 |
| FS-M-male | 75.2697 | 82.9383 | 1.1018814741 |
| FS-M-female | 70.8829 | 78.1045 | 1.1018814741 |
| FS-HD-M-male | 83.9056 | 92.4540 | 1.1018814741 |
| FS-HD-M-female | 79.0037 | 87.0528 | 1.1018814741 |
| FS-S-male | 56.8349 | 62.6253 | 1.1018814741 |
| FS-S-female | 53.5367 | 58.9911 | 1.1018814741 |
| FS-HD-S-male | 63.3279 | 69.7798 | 1.1018814741 |
| FS-HD-S-female | 59.6424 | 65.7189 | 1.1018814741 |
| six_foot_L_ref | 100.6986 | 110.9579 | 1.1018814741 |

See `manifest.json` for exact source/output paths, MD5 hashes, and MuJoCo verification metrics.
