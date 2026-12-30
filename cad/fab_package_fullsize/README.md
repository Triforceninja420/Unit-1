# Unit-1 full-size fab package (Rev C — Design Release — Ready for Fabricator DFM Review, local only)

> **Rebuilt for the T-800 body (Dec 30, 2026).** The frame STEP files, the 12 variant packages (STEP, assemblies, covers, envelopes and drawings), the carbon tube cut schedule and the dimension tables now follow the T-800 proportions of `sim/mujoco/models/six_foot_L_scenarioC/` (thigh 446.7 mm, shank 416.9 mm, upper arm 317.7 mm, forearm 268.0 mm, hand 155.9 mm, hip width 206.5 mm). Six-foot L cut lengths including sockets (ESTIMATE): thigh 413.3 mm, shank 155.0 mm, upper arm 277.7 mm, forearm 233.0 mm, torso longeron 573.4 mm. DRAFT ESTIMATE, not released for fabrication. Open fit item: the foot-plate lateral lug bolts at y = 86 mm sit outside the T-800 foot plate edge at y = 61.5 mm and were not moved.

Fabrication package for the six full-size models FS-S (5 ft, 1524 mm), FS-HD-S, FS-M (5 ft 6 in, 1676 mm), FS-HD-M, FS-L (6 ft, 1830 mm) and FS-HD-L, each with a male and a female variant: 12 variants. **Nothing was committed, pushed, ordered or sent.** Every derived dimension, mass and cost is an ESTIMATE. Nothing here has been built or measured, and no file here is released for fabrication.

It follows the layout of the six-foot L frame fabrication CAD rev B (`cad/frame_6ftL/revB/`): a README, STEP files, a parts list, notes on changes and ambiguities, and generator scripts. It adds a bill of materials, draft drawings and build guidance per variant.

## Coverage

| Variant | Sim envelope STEP (layout, ESTIMATE) | Frame STEP files | Frame parts list | Bill of materials | Draft drawings | Build guidance |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| [FS-S-male](variants/FS-S-male/README.md) | yes | rev B frame CAD uniformly scaled x 0.83279, ESTIMATE (49 STEP) | yes (31 designs, status per part) | Rev C Design Release BOM (107.64 kg baseline; procurement for the fabricator) | 49 part sheets + envelope layout | yes, `BUILD_GUIDANCE.md` |
| [FS-S-female](variants/FS-S-female/README.md) | yes | DRAFT ESTIMATE (49 STEP): hip deck, shoulder deck, foot plates and clavicle links rebuilt parametrically for the female frame; girdle mounts translated to the female girdle root; other 39 files copied from the male of the same height | yes (31 designs, status per part) | Rev C Design Release BOM (107.64 kg baseline; procurement for the fabricator) | 49 part sheets + envelope layout | yes, `BUILD_GUIDANCE.md` |
| [FS-HD-S-male](variants/FS-HD-S-male/README.md) | yes | Rev C Design Release (49/49 HD STEP): all 49 files parametrically reinforced (9 wall x1.5 with unchanged socket bores, 4 clevis x1.5 outward, 36 structural x1.25) | yes (31 designs, status per part) | Rev C Design Release BOM (107.64 kg baseline; procurement for the fabricator) | 49 part sheets + envelope layout | yes, `BUILD_GUIDANCE.md` |
| [FS-HD-S-female](variants/FS-HD-S-female/README.md) | yes | Rev C Design Release (49/49 HD STEP on female frame): all 49 files parametrically reinforced (9 wall x1.5, 4 clevis x1.5 outward, 36 structural x1.25) preserving female outlines & y=80 AK-LUG-01 fix | yes (31 designs, status per part) | Rev C Design Release BOM (107.64 kg baseline; procurement for the fabricator) | 49 part sheets + envelope layout | yes, `BUILD_GUIDANCE.md` |
| [FS-M-male](variants/FS-M-male/README.md) | yes | rev B frame CAD uniformly scaled x 0.91585, ESTIMATE (49 STEP) | yes (31 designs, status per part) | Rev C Design Release BOM (107.64 kg baseline; procurement for the fabricator) | 49 part sheets + envelope layout | yes, `BUILD_GUIDANCE.md` |
| [FS-M-female](variants/FS-M-female/README.md) | yes | DRAFT ESTIMATE (49 STEP): hip deck, shoulder deck, foot plates and clavicle links rebuilt parametrically for the female frame; girdle mounts translated to the female girdle root; other 39 files copied from the male of the same height | yes (31 designs, status per part) | Rev C Design Release BOM (107.64 kg baseline; procurement for the fabricator) | 49 part sheets + envelope layout | yes, `BUILD_GUIDANCE.md` |
| [FS-HD-M-male](variants/FS-HD-M-male/README.md) | yes | Rev C Design Release (49/49 HD STEP): all 49 files parametrically reinforced (9 wall x1.5 with unchanged socket bores, 4 clevis x1.5 outward, 36 structural x1.25) | yes (31 designs, status per part) | Rev C Design Release BOM (107.64 kg baseline; procurement for the fabricator) | 49 part sheets + envelope layout | yes, `BUILD_GUIDANCE.md` |
| [FS-HD-M-female](variants/FS-HD-M-female/README.md) | yes | Rev C Design Release (49/49 HD STEP on female frame): all 49 files parametrically reinforced (9 wall x1.5, 4 clevis x1.5 outward, 36 structural x1.25) preserving female outlines & y=80 AK-LUG-01 fix | yes (31 designs, status per part) | Rev C Design Release BOM (107.64 kg baseline; procurement for the fabricator) | 49 part sheets + envelope layout | yes, `BUILD_GUIDANCE.md` |
| [FS-L-male](variants/FS-L-male/README.md) | yes | rev B frame CAD, unchanged copy (49 STEP) | yes (31 designs, status per part) | Rev C Design Release BOM (107.64 kg baseline; procurement for the fabricator) | 49 part sheets + envelope layout | yes, `BUILD_GUIDANCE.md` |
| [FS-L-female](variants/FS-L-female/README.md) | yes | DRAFT ESTIMATE (49 STEP): hip deck, shoulder deck, foot plates and clavicle links rebuilt parametrically for the female frame; girdle mounts translated to the female girdle root; other 39 files copied from the male of the same height | yes (31 designs, status per part) | Rev C Design Release BOM (107.64 kg baseline; procurement for the fabricator) | 49 part sheets + envelope layout | yes, `BUILD_GUIDANCE.md` |
| [FS-HD-L-male](variants/FS-HD-L-male/README.md) | yes | Rev C Design Release (49/49 HD STEP): all 49 files parametrically reinforced (9 wall x1.5 with unchanged socket bores, 4 clevis x1.5 outward, 36 structural x1.25) | yes (31 designs, status per part) | Rev C Design Release BOM (107.64 kg baseline; procurement for the fabricator) | 49 part sheets + envelope layout | yes, `BUILD_GUIDANCE.md` |
| [FS-HD-L-female](variants/FS-HD-L-female/README.md) | yes | Rev C Design Release (49/49 HD STEP on female frame): all 49 files parametrically reinforced (9 wall x1.5, 4 clevis x1.5 outward, 36 structural x1.25) preserving female outlines & y=80 AK-LUG-01 fix | yes (31 designs, status per part) | Rev C Design Release BOM (107.64 kg baseline; procurement for the fabricator) | 49 part sheets + envelope layout | yes, `BUILD_GUIDANCE.md` |

Step 5 also scores `six_foot_L_ref`, the six-foot L Scenario C sim reference (98.74 kg, ESTIMATE). It is not a separate build variant. Its fabrication CAD is the rev B package, the same basis as FS-L-male.

## Status by group (Craig's order: standard female, HD male, HD female)

- **Standard male (FS-L-male, FS-M-male, FS-S-male):** frame STEP files from the first draft. FS-L-male is rev B unchanged; FS-M-male and FS-S-male are uniform scales (ESTIMATE) whose bolt patterns and actuator faces are also scaled (O2).
- **Standard female (FS-S-female, FS-M-female, FS-L-female):** 49 frame STEP files each, DRAFT ESTIMATE. Six files are rebuilt parametrically for the female frame (hip deck, shoulder deck, foot plates L/R, clavicle links L/R) with round holes and bores; four girdle mount files are the male parts moved to the female girdle root; 39 files are copies of the male of the same height. Not fabrication-ready: actuator selection, tube cut lengths and any female changes to the copied parts are open.
- **HD male (FS-HD-S-male, FS-HD-M-male, FS-HD-L-male):** 49/49 HD frame STEP files each (Rev C Design Release): 9 wall x1.5 (socket bores unchanged per Craig 4:14 AM inward tube-wall decision), 4 clevis x1.5 outward, 36 structural x1.25; all B-Rep validated.
- **HD female (FS-HD-S-female, FS-HD-M-female, FS-HD-L-female):** 49/49 HD frame STEP files each on the female frame (Rev C Design Release), preserving female decks/foot outlines and the y=80 AK-LUG-01 bolt fix; all B-Rep validated.
- **Drawings:** every variant has 49 dimensioned draft part sheets (overall dimension lines, extents, and measured STEP B-Rep features; DRAFT ESTIMATE, no tolerances assigned) and one envelope layout sheet. Released manufacturing drawings with tolerances/GD&T remain open (O1).
- **Bill of materials:** only FS-L-male carries the six-foot L priced list as its own (118 lines; $35,701.40 priced total excluding the deferred S75 lines; 14 unpriced lines). For the other 11 variants the same list is shown as a reference, and the variant selection is open (O5). The frame parts lists carry STEP-derived sizes and modelled masses for every variant.
- **Assembly documentation & partial subassemblies:** `ASSEMBLY.md` gives the frame assembly order and per-variant index, and `variants/<variant>/assembly/` holds two source-backed partial frame subassembly STEP files per variant (lower leg L and upper torso, from rev B `preview.py`; DRAFT ESTIMATE). Full-robot assembly CAD remains open (O8).

## Files

| File | What it is |
| :--- | :--- |
| `README.md` | this index |
| `BUILD_GUIDANCE.md` | build guidance for the full-size variants, indexing the files per model |
| `ASSEMBLY.md` | frame assembly order and per-variant frame file index |
| `INVENTORY.md` | what existed for each full-size model before this package |
| `OPEN_DESIGN_ITEMS.md` | open design items, decisions and ambiguity notes |
| `CHANGES.md` | what this package adds |
| `HD_TUBE_WALLS_ESTIMATE.csv` | HD carbon tube walls x1.5, with Craig's inward-growth decision |
| `CARBON_TUBE_SCHEDULE_ESTIMATE.csv` | all 12 variants x 5 tube groups reference schedule (DRAFT ESTIMATE; O6 remains open for final cut lengths) |
| `FEMALE_FRAME_AUDIT_ESTIMATE.md` | geometric clearance and hole-margin audit of the 10 female-modified STEP files (O3) |
| `MASS_RECONCILIATION_O9.md` | reconciliation of Step 3 FS-L-male 95.76 kg vs 98.74 kg ref vs 107.64 kg budget (O9) |
| `variant_dimensions_ESTIMATE.csv` | dimensions of all 12 variants from the Step 3 parametric model |
| `fab_package_summary.json` | first-draft generator output: factors, dimensions, STEP checks |
| `missing_cad_report.json` | per-file status and checks for the nine female and HD variants |
| `drawings_summary.json` | drawing sheet counts |
| `subassemblies_summary.json` | partial frame subassembly solid counts and bounding boxes (12 variants x 2 subassemblies) |
| `full_assemblies_summary.json` | complete placed full-robot assembly solid counts and bounding boxes (12 variants, 71 valid solids each) |
| `covers_hands_summary.json` | full-size cover, 2 mm/5 mm skin shell, and tendon-hand envelope STEP summary (72 files) |
| `ACTUATOR_INTERFACE_SPEC_ALL_VARIANTS.csv` | adopted unified actuator picks & interface specs for all 12 variants (204 rows; DFM/sourcing for the fabricator) |
| `scripts/` | generators: build_fab_package.py, build_missing_cad.py, gen_female_parts.py, gen_hd_parts.py, build_hd_cad.py, fix_hd_tbx.py, hd_clevis_arms.py, stepgeo.py, make_drawings.py, update_variant_tables.py, update_docs_round2.py, gen_parts_revB_copy.py (copy of the rev B generator) |
| `variants/<variant>/` | variant sheet, envelope, parts list, BOM, frame STEP files and drawings |

## Later, deferred until requested

Craig (voice, Dec 20, 2026, 3:53 AM PT) mentioned a sliding scale for how to build Unit-1 as a later addition, and at 3:55 AM PT said to focus on the six models plus their two variants and only sliding-scale from there if someone requests another size. The sliding scale is **not built here** and is deferred until requested.

