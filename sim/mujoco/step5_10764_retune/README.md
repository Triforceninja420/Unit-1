# Unit-1 Kick Simulation Models — Uniformly Scaled to 107.64 kg Basis (ESTIMATE)

- **Created:** 2026-12-20 (PT)
- **Source models (unchanged):** `/tmp/unit1_roadmap_step4/kf/*_kfpiv2_skin_sc.xml` (13 targets). Since Dec 30, 2026 the files in `models/` are regenerated from the T-800-proportioned reference instead.
- **Method:** Uniform mass and inertia scaling (**ESTIMATE**, not the documented part-by-part mass placement from `docs/overview/FULLSIZE_MASS_BUDGET.md` section 23).
- **Basis model:** `FS-L-male` (the six-foot L full-size parametric male variant; original compiled kick XML mass = `95.354151 kg` after the Dec 30, 2026 T-800 reproportioning, target = `107.640000 kg`; it was `97.687458 kg` before).
- **Scale factor:** `k = 107.64 / 95.354151 = 1.1288444042` (`+12.8844%`) since the Dec 30, 2026 T-800 reproportioning (it was `k = 107.64 / 97.687458 = 1.1018814741`, `+10.1881%`, before), applied uniformly to every `<inertial>` `mass` and `diaginertia` across all 41 bodies in all 13 kick XMLs.
- **Geometry (Dec 30, 2026):** all 13 kick models were regenerated from the T-800-proportioned reference, so their geometry is the T-800 proportions. The kung fu controllers have not been retuned on the new body yet (TODO). Unchanged by the mass scaling: compliant skin tendons, self-collision setup, foot plates (`L_plate`, `R_plate`), actuators, start pose, and all relative variant ratios (S/M/L, male/female, standard/HD).
- **Note on `six_foot_L_ref`:** Because `FS-L-male` (95.3542 kg since Dec 30, 2026; 97.6875 kg before) is the six-foot L full-size model used as the 107.64 kg basis, applying the same factor `k` scales `six_foot_L_ref` (97.6563 kg since Dec 30, 2026; 100.6986 kg before, which is ~1% taller at 1848.8 mm vs 1830 mm) to `110.2388 kg` (`110.9579 kg` before), preserving its original ratio to `FS-L-male`.
- **Kick performance:** No kick tuning or kick evaluation runs have been executed on these models.

## Model Masses (ESTIMATE — Uniform Scaling, T-800 proportions since Dec 30, 2026)

| Target | Original Compiled Mass (kg) | Scaled Compiled Mass (kg) | Scale Factor |
| :--- | ---: | ---: | ---: |
| FS-L-male (basis) | 95.3542 | 107.6400 | 1.1288444042 |
| FS-L-female | 89.9167 | 101.5019 | 1.1288444042 |
| FS-HD-L-male | 106.3214 | 120.0203 | 1.1288444042 |
| FS-HD-L-female | 100.2455 | 113.1616 | 1.1288444042 |
| FS-M-male | 73.4774 | 82.9445 | 1.1288444042 |
| FS-M-female | 69.3003 | 78.2292 | 1.1288444042 |
| FS-HD-M-male | 81.9022 | 92.4548 | 1.1288444042 |
| FS-HD-M-female | 77.2348 | 87.1860 | 1.1288444042 |
| FS-S-male | 55.4873 | 62.6365 | 1.1288444042 |
| FS-S-female | 52.3468 | 59.0914 | 1.1288444042 |
| FS-HD-S-male | 61.8216 | 69.7870 | 1.1288444042 |
| FS-HD-S-female | 58.3124 | 65.8256 | 1.1288444042 |
| six_foot_L_ref | 97.6563 | 110.2388 | 1.1288444042 |

See `manifest.json` for exact source/output paths, MD5 hashes, and MuJoCo verification metrics.
