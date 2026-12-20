# ASSEMBLY.md: full-size frame assembly order and file index (DRAFT, ESTIMATE)

Local draft, Dec 20, 2026. This page indexes the frame files of each variant and gives the assembly order from the existing six-foot L notes. It is guidance, not a tested procedure. No assembly CAD with the parts placed in the robot exists (open item O8). Nothing here has been built.

## Assembly order (from the six-foot L design)

1. **Legs:** thigh and shank carbon tubes bonded into their tube-end fittings (FT-TH, FT-SH) with structural epoxy (rev B items B1 to B4); hip brackets, shank cradle and shank taper box (SC-BRG, SC-TBX), ankle cranks and lugs, foot plate and ankle linkage.
2. **Pelvis and torso:** hip deck (DK-HIP), torso longerons with FT-LG fittings, shoulder deck (DK-SHO), battery tray and pod brackets.
3. **Arms and girdle:** upper arm and forearm tubes with FT-UA and FT-FA fittings, shoulder brackets, girdle elevation mounts (GR-EMT, GR-EYK) and clavicle links (GR-CLV).
4. **Neck and head brackets, then actuators and wiring** per the six-foot L slot map.
5. **Covers and skin last.** For Heavy Duty the skin is the Heavy 5 mm skin (no cover CAD in this package, O7).

Bonding, adhesive and fastener choices are as in the rev B package and `docs/mechanical/SLOT_MAP_6FT_L.md`. Tube cut lengths per variant are not derived (O6).

## Female and Heavy Duty notes

- **Female:** the hip deck, shoulder deck and clavicle links place the girdle and hip mounts at the female spacings. On the female variants the girdle mounts are the male parts moved to the female girdle root.
- **Heavy Duty:** the tube-end fittings, shank socket bridge and shank taper box have wall x 1.5 with the socket bores unchanged. Craig decided at 4:14 AM PT on Dec 20, 2026 that the HD carbon tube wall grows inward and the standard outside diameter is kept, so the HD tubes fit the same bores. HD tube inside diameters are in `HD_TUBE_WALLS_ESTIMATE.csv` (ESTIMATE).

## Frame file index per variant

Each `step/` folder holds 49 STEP files. The per-part status is in the variant's frame parts list (`cad_status` column), and each STEP file has a draft drawing sheet in `drawings/`.

| Variant | Frame STEP folder | Parts list | Draft drawings | Status summary |
| :--- | :--- | :--- | :--- | :--- |
| [FS-S-male](variants/FS-S-male/README.md) | `variants/FS-S-male/step/` (49 files) | `variants/FS-S-male/FS-S-male_frame_parts_list_ESTIMATE.csv` | `variants/FS-S-male/drawings/` | rev B frame CAD uniformly scaled x 0.83279, ESTIMATE (49 STEP). |
| [FS-S-female](variants/FS-S-female/README.md) | `variants/FS-S-female/step/` (49 files) | `variants/FS-S-female/FS-S-female_frame_parts_list_ESTIMATE.csv` | `variants/FS-S-female/drawings/` | DRAFT ESTIMATE (49 STEP): hip deck, shoulder deck, foot plates and clavicle links rebuilt parametrically for the female frame; girdle mounts translated to the female girdle root; other 39 files copied from the male of the same height. |
| [FS-M-male](variants/FS-M-male/README.md) | `variants/FS-M-male/step/` (49 files) | `variants/FS-M-male/FS-M-male_frame_parts_list_ESTIMATE.csv` | `variants/FS-M-male/drawings/` | rev B frame CAD uniformly scaled x 0.91585, ESTIMATE (49 STEP). |
| [FS-M-female](variants/FS-M-female/README.md) | `variants/FS-M-female/step/` (49 files) | `variants/FS-M-female/FS-M-female_frame_parts_list_ESTIMATE.csv` | `variants/FS-M-female/drawings/` | DRAFT ESTIMATE (49 STEP): hip deck, shoulder deck, foot plates and clavicle links rebuilt parametrically for the female frame; girdle mounts translated to the female girdle root; other 39 files copied from the male of the same height. |
| [FS-L-male](variants/FS-L-male/README.md) | `variants/FS-L-male/step/` (49 files) | `variants/FS-L-male/FS-L-male_frame_parts_list_ESTIMATE.csv` | `variants/FS-L-male/drawings/` | rev B frame CAD, unchanged copy (49 STEP). |
| [FS-L-female](variants/FS-L-female/README.md) | `variants/FS-L-female/step/` (49 files) | `variants/FS-L-female/FS-L-female_frame_parts_list_ESTIMATE.csv` | `variants/FS-L-female/drawings/` | DRAFT ESTIMATE (49 STEP): hip deck, shoulder deck, foot plates and clavicle links rebuilt parametrically for the female frame; girdle mounts translated to the female girdle root; other 39 files copied from the male of the same height. |
| [FS-HD-S-male](variants/FS-HD-S-male/README.md) | `variants/FS-HD-S-male/step/` (49 files) | `variants/FS-HD-S-male/FS-HD-S-male_frame_parts_list_ESTIMATE.csv` | `variants/FS-HD-S-male/drawings/` | DRAFT ESTIMATE, partial HD (49 STEP): 13 files rebuilt (9 wall x1.5 + 4 clevis ears x1.5 on SC-YKE-01 and FP-PLT-01); other 36 files are the standard male geometry, HD changes to them OPEN. |
| [FS-HD-S-female](variants/FS-HD-S-female/README.md) | `variants/FS-HD-S-female/step/` (49 files) | `variants/FS-HD-S-female/FS-HD-S-female_frame_parts_list_ESTIMATE.csv` | `variants/FS-HD-S-female/drawings/` | DRAFT ESTIMATE, partial HD (49 STEP): female frame geometry (6 rebuilt, 4 translated, 39 from the male of the same height), with 13 HD files rebuilt (9 wall x1.5 + 4 clevis ears x1.5 on SC-YKE-01 and female FP-PLT-01); other 36 files are the standard female geometry, HD changes to them OPEN. |
| [FS-HD-M-male](variants/FS-HD-M-male/README.md) | `variants/FS-HD-M-male/step/` (49 files) | `variants/FS-HD-M-male/FS-HD-M-male_frame_parts_list_ESTIMATE.csv` | `variants/FS-HD-M-male/drawings/` | DRAFT ESTIMATE, partial HD (49 STEP): 13 files rebuilt (9 wall x1.5 + 4 clevis ears x1.5 on SC-YKE-01 and FP-PLT-01); other 36 files are the standard male geometry, HD changes to them OPEN. |
| [FS-HD-M-female](variants/FS-HD-M-female/README.md) | `variants/FS-HD-M-female/step/` (49 files) | `variants/FS-HD-M-female/FS-HD-M-female_frame_parts_list_ESTIMATE.csv` | `variants/FS-HD-M-female/drawings/` | DRAFT ESTIMATE, partial HD (49 STEP): female frame geometry (6 rebuilt, 4 translated, 39 from the male of the same height), with 13 HD files rebuilt (9 wall x1.5 + 4 clevis ears x1.5 on SC-YKE-01 and female FP-PLT-01); other 36 files are the standard female geometry, HD changes to them OPEN. |
| [FS-HD-L-male](variants/FS-HD-L-male/README.md) | `variants/FS-HD-L-male/step/` (49 files) | `variants/FS-HD-L-male/FS-HD-L-male_frame_parts_list_ESTIMATE.csv` | `variants/FS-HD-L-male/drawings/` | DRAFT ESTIMATE, partial HD (49 STEP): 13 files rebuilt (9 wall x1.5 + 4 clevis ears x1.5 on SC-YKE-01 and FP-PLT-01); other 36 files are the standard male geometry, HD changes to them OPEN. |
| [FS-HD-L-female](variants/FS-HD-L-female/README.md) | `variants/FS-HD-L-female/step/` (49 files) | `variants/FS-HD-L-female/FS-HD-L-female_frame_parts_list_ESTIMATE.csv` | `variants/FS-HD-L-female/drawings/` | DRAFT ESTIMATE, partial HD (49 STEP): female frame geometry (6 rebuilt, 4 translated, 39 from the male of the same height), with 13 HD files rebuilt (9 wall x1.5 + 4 clevis ears x1.5 on SC-YKE-01 and female FP-PLT-01); other 36 files are the standard female geometry, HD changes to them OPEN. |
