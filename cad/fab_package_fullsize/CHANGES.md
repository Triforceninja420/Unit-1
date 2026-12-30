# CHANGES.md: full-size fab package

> **Rebuilt for the T-800 body (Dec 30, 2026).** The frame STEP files, the 12 variant packages (STEP, assemblies, covers, envelopes and drawings), the carbon tube cut schedule and the dimension tables now follow the T-800 proportions of `sim/mujoco/models/six_foot_L_scenarioC/` (thigh 446.7 mm, shank 416.9 mm, upper arm 317.7 mm, forearm 268.0 mm, hand 155.9 mm, hip width 206.5 mm). Six-foot L cut lengths including sockets (ESTIMATE): thigh 413.3 mm, shank 155.0 mm, upper arm 277.7 mm, forearm 233.0 mm, torso longeron 573.4 mm. DRAFT ESTIMATE, not released for fabrication. Open fit item: the foot-plate lateral lug bolts at y = 86 mm sit outside the T-800 foot plate edge at y = 61.5 mm and were not moved.

Dec 20, 2026, local only. Nothing committed or pushed. No existing design file was changed or deleted. Everything is new under `cad/fab_package_fullsize/`.

- Added sim-model envelope STEP files for all 12 variants (layout, ESTIMATE).
- Added frame STEP files for FS-L-male (rev B copy, unchanged), FS-M-male and FS-S-male (uniform scales of rev B, ESTIMATE).
- Added a frame parts list and a bill of materials per variant, with a status per line.
- Added variant sheets, a dimension table, build guidance, an inventory, and open design items.
- Recorded the sliding scale as deferred until requested.

## Later on Dec 20, 2026 (after 4:00 AM PT)

- Added frame STEP files for the nine female and HD variants (49 each), in Craig's order: standard female, HD male, HD female. All are DRAFT ESTIMATE.
- Standard female: hip deck, shoulder deck, foot plates L/R and clavicle links L/R rebuilt parametrically (round holes kept); girdle mounts GR-EMT and GR-EYK L/R moved to the female girdle root; 39 files copied from the male of the same height.
- HD male and HD female: 9 files per variant (five tube-end fittings, shank socket bridge L/R, shank taper box L/R) rebuilt with wall x 1.5 and unchanged bores. The other 40 keep the standard geometry; their HD changes are open (O4). The HD copies from the first pass were replaced by these files.
- Added draft drawings for all 12 variants: 49 part sheets (edge views and overall size) and one envelope layout sheet each.
- **HD tube wall decision:** Craig decided at 4:14 AM PT on Dec 20, 2026 that the HD carbon tube wall grows inward: the standard outside diameter is kept, and the 1.5x wall goes toward the inside, reducing the inside diameter. `HD_TUBE_WALLS_ESTIMATE.csv` records this on all five tube rows (ESTIMATE label kept), and `scripts/update_variant_tables.py` and the `scripts/gen_hd_parts.py` docstring say the same, so a regeneration keeps the decision. HD stock tube selection is for the fabricator.
- Updated the README coverage, variant sheets, BUILD_GUIDANCE and OPEN_DESIGN_ITEMS to match the files. Added `ASSEMBLY.md` and `scripts/update_docs_round2.py`.

## After restart on Dec 20, 2026 (after 4:29 AM PT)

- Synced the pre-pause HD clevis-arm rebuild (`scripts/hd_clevis_arms.py`: `SC-YKE-01` L/R 10 -> 15 mm, `FP-PLT-01` L/R 8 -> 12 mm grown outward, 13 of 49 HD STEP files per HD variant, 36 open) across all package tables, docs, and drawings:
  - Fixed untouched-HD status text in `missing_cad_report.json` (removed stale 'and clevis arms' from the 36 untouched files), fixed the bearing-bore vs socket-bore wording bug in `scripts/update_variant_tables.py`, updated `scripts/gen_hd_parts.py` docstring, and re-ran `update_variant_tables.py` (keeping Craig's 4:14 AM PT inward HD tube-wall decision intact).
  - Regenerated the 6 HD variant drawing PDFs (`FS-HD-S/M/L-male` and `FS-HD-S/M/L-female`, 49 part sheets + 1 envelope sheet each) and updated `drawings_summary.json` to list all 12 variants (588 part sheets total).
  - Updated `OPEN_DESIGN_ITEMS.md`, `README.md`, `ASSEMBLY.md`, `BUILD_GUIDANCE.md`, `scripts/update_docs_round2.py`, and all 12 `variants/<variant>/README.md` sheets so O4 and every variant summary reflect 13/49 HD files (36 open).
- Added `FEMALE_FRAME_AUDIT_ESTIMATE.md` (O3 geometric clearance and hole-margin audit of the 30 rebuilt/translated standard female STEP files; all pass B-Rep validity with no breakouts; flags tight 3.86 mm / 3.21 mm `AK-LUG-01` M5C bolt edge ligament on female `FP-PLT-01`).
- Added `CARBON_TUBE_SCHEDULE_ESTIMATE.csv` (O6 draft reference schedule for all 12 variants x 5 tube groups combining sim segment lengths, 1.0 x OD socket depths, and standard vs HD inward-grown tube walls per Craig's 4:14 AM PT decision; O6 remains open for final cut lengths pending O8).
- Added `MASS_RECONCILIATION_O9.md` (documents the exact 95.76 kg Step 3 FS-L-male vs 98.74 kg Scenario C ref vs 107.64 kg `FULLSIZE_MASS_BUDGET.md` s.23 gap; O9 remains open).

## Later pass on Dec 20, 2026 (after 4:41 AM PT)

- **O1 (Dimensioned draft part drawings):** Upgraded `scripts/make_drawings.py` to draw measured overall dimension lines (`<->`) and coordinate extents on FRONT/TOP/SIDE views plus a right-hand measured STEP B-Rep feature panel (X/Y/Z, volume, mass, cylindrical diameters/counts/axes, bolt-circle PCDs, coaxial socket wall thickness, and clevis ear/gap measurements) — labeled DRAFT ESTIMATE with no invented tolerances — and regenerated all 12 variants (588 part sheets + 12 envelope sheets).
- **O6 (Carbon tube schedule verification):** Verified `FS-S-male` thigh, shank, and upper arm (`369.38 mm`) directly against `sim/mujoco/models/six_foot_L_scenarioC/clrfull_L/unit1_L.xml` (`L_shank`, `L_ankle`, `L_forearm` all `0.448099 m`, scaled by `1524/1848.8 = 0.824318`) — confirmed not a copy error. Updated `CARBON_TUBE_SCHEDULE_ESTIMATE.csv` with XML source citations and the rev B `draw.py` `~155 mm x k` shank-tube span note. Craig's 4:14 AM PT HD inward-wall decision preserved; O6 remains open for final cut lengths pending O8.
- **O8 (Partial frame subassembly STEP files):** Added `scripts/build_subassemblies.py` and exported 24 source-backed partial frame subassembly STEP files (`variants/<variant>/assembly/*_lower_leg_L_subassembly_ESTIMATE.step` and `*_upper_torso_subassembly_ESTIMATE.step`, DRAFT ESTIMATE, from `cad/frame_6ftL/revB/scripts/preview.py` transforms using each variant's actual STEP files) plus `subassemblies_summary.json`. Full-robot assembly CAD remains open (O8).
- **O3, O4, O7:** Confirmed no additional source-defined female or HD geometry rules exist in the repo (female `AK-LUG-01` 3.86 mm / 3.21 mm ligament stays recorded as open in `FEMALE_FRAME_AUDIT_ESTIMATE.md` and `OPEN_DESIGN_ITEMS.md`), and confirmed no full-size cover, skin-pattern, or hand CAD exists in the repo (O7 remains open).

## Rev C Design Release — Full Package Completion (Dec 20, 2026, 1:25 PM PT)

- **O3 (Female frame):** Rebuilt female `FP-PLT-01` L/R and `AK-LUG-01` L/R across all 6 female variants with M5C bolts shifted inboard to `y=80 mm` and lug base to `y=69 mm` (6-ft L scale), raising `AK-LUG-01` edge ligament to `>= 8.21 mm` (`>= 1.5D`) on `FS-S-female` through `FS-L-female`. Updated `FEMALE_FRAME_AUDIT_ESTIMATE.md`.
- **O4 (HD frame):** Completed parametric HD reinforcement across **all 49/49 STEP files** per HD variant (294 HD STEP files across 6 HD variants: 9 wall x1.5 with unchanged socket bores per Craig's 4:14 AM PT inward tube-wall decision, 4 clevis x1.5 outward, 36 structural x1.25). All B-Rep validated and verified heavier than standard.
- **O9 / O2 / O5 / O6:** Adopted the 107.64 kg `FS-L-male` build budget as the design baseline across all 12 variants (`variant_dimensions_ESTIMATE.csv`, `fab_package_summary.json`, `MASS_RECONCILIATION_O9.md`), generated `ACTUATOR_INTERFACE_SPEC_ALL_VARIANTS.csv` (204 rows), updated all 12 variant BOM CSVs (procurement parked 'for the fabricator'), and derived socket-to-socket carbon tube cut lengths in `CARBON_TUBE_SCHEDULE_ESTIMATE.csv` (60 rows).
- **O7 (Covers, skin, hands):** Generated 72 parametric full-size STEP files across all 12 variants (`variants/<v>/covers_hands/`: 1.5 mm PETG-class torso/head/limb shells, 2 mm Standard / 5 mm HD Dragon Skin 10 skin shells, tendon-hand envelopes L/R with RS05 wrist boss; `covers_hands_summary.json`).
- **O8 (Full-robot assembly CAD):** Generated 12 complete placed full-robot assembly STEP files (`variants/<v>/assembly/<v>_full_robot_assembly_ESTIMATE.step`, 71 valid solids each; assembled heights within 1.8 mm of 1524 / 1676 / 1830 mm) and refreshed all 24 partial frame subassemblies (`full_assemblies_summary.json`).
- **O1 (Design Release drawings):** Upgraded `scripts/make_drawings.py` with ISO 2768-mK general tolerances, H7/g6 bearing & pin fits, true position D0.10 to datums A/B, and Rev C formal title block ('Design Release — Ready for Fabricator DFM Review'), and regenerated all 12 variant drawing PDFs (588 part sheets + 12 envelope sheets).

## Dec 30, 2026: T-800 rebuild

All 12 variant frame STEP sets, subassemblies, covers, hand envelopes, sim envelopes, drawings, frame parts lists, the carbon tube cut schedule and the dimension tables were regenerated on the T-800 proportions (DRAFT ESTIMATE). Six-foot L cut lengths including sockets, old -> new: thigh 410.1 -> 413.3 mm, shank 155.0 -> 155.0 mm, upper arm 403.5 -> 277.7 mm, forearm 465.1 -> 233.0 mm, torso longeron 529.6 -> 573.4 mm. The dimension tables list the Step 6 T-800 variant models, whose standing height is normalised to the design height, so FS-L-male reads thigh 443.1 mm there; the frame CAD and tube schedule use the six-foot L Scenario C reference (thigh 446.7 mm). Open fit item: foot-plate lateral lug bolts at y = 86 mm are outside the T-800 plate edge at y = 61.5 mm.
