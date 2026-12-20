# BUILD_GUIDANCE.md: building the full-size Unit-1 variants (DRAFT, ESTIMATE)

Local draft, Dec 20, 2026. It covers the six full-size models FS-S, FS-HD-S, FS-M, FS-HD-M, FS-L and FS-HD-L, each with a male and a female variant (12 variants). Every dimension, mass and cost is an ESTIMATE. Nothing here has been built or measured. This page does not place orders or contact anyone.

The existing guides `docs/build/BUILDERS_GUIDE.md` and `docs/build/FAB_GUIDE.md` describe the earlier small-scale sizes (S, HD-S, M, HD-M, L, HD; 449 to 584 mm). Their build sequence ideas carry over, but their part sizes, printers and servo lists do not apply to the full-size variants.

## 1. Pick the variant

| Model | Tier | Height | Male variant | Female variant |
| :--- | :--- | :--- | :--- | :--- |
| FS-S | Standard | 5 ft, 1524 mm | [FS-S-male](variants/FS-S-male/README.md) | [FS-S-female](variants/FS-S-female/README.md) |
| FS-HD-S | Heavy Duty | 5 ft, 1524 mm | [FS-HD-S-male](variants/FS-HD-S-male/README.md) | [FS-HD-S-female](variants/FS-HD-S-female/README.md) |
| FS-M | Standard | 5 ft 6 in, 1676 mm | [FS-M-male](variants/FS-M-male/README.md) | [FS-M-female](variants/FS-M-female/README.md) |
| FS-HD-M | Heavy Duty | 5 ft 6 in, 1676 mm | [FS-HD-M-male](variants/FS-HD-M-male/README.md) | [FS-HD-M-female](variants/FS-HD-M-female/README.md) |
| FS-L | Standard | 6 ft, 1830 mm | [FS-L-male](variants/FS-L-male/README.md) | [FS-L-female](variants/FS-L-female/README.md) |
| FS-HD-L | Heavy Duty | 6 ft, 1830 mm | [FS-HD-L-male](variants/FS-HD-L-male/README.md) | [FS-HD-L-female](variants/FS-HD-L-female/README.md) |

Each variant folder holds:
- `README.md`: the variant sheet, with its CAD status and sim dimensions.
- `envelope/<variant>_sim_envelope_ESTIMATE.step`: the sim-model envelope, for layout only.
- `<variant>_frame_parts_list_ESTIMATE.csv`: the 31 frame part designs from rev B, with a status for this variant.
- `<variant>_BOM_ESTIMATE.csv`: the bill of materials, with a status for this variant.
- `step/`: frame STEP files (49 per variant, all 12 variants; see the variant sheet for their status).
- `drawings/`: 49 draft part sheets and one envelope layout sheet per variant.

All 12 dimension rows are in `variant_dimensions_ESTIMATE.csv`.

## 2. What can be built from this package today

- **FS-L-male (six-foot L basis):** the frame fabrication CAD is the rev B package, unchanged (`cad/frame_6ftL/revB/`). It has 31 part designs and 73 pieces, with 19.47 kg as modelled and about 15.64 kg after pocketing (ESTIMATES). The bill of materials is the six-foot L priced parts list in `docs/mechanical/SLOT_MAP_6FT_L.md` section 8. The mass budget is `docs/overview/FULLSIZE_MASS_BUDGET.md`. The rev B drawings are on Google Drive, not in the repo.
- **FS-M-male and FS-S-male:** uniformly scaled rev B frame geometry (x 0.91585 and x 0.83279, ESTIMATE). Bolt patterns, bores and actuator faces are scaled too. Before any of these parts is made, the actuator selection for the variant and the matching mounting interfaces must be designed (open item O2).
- **Standard female (FS-S-female, FS-M-female, FS-L-female):** 49 frame STEP files each, DRAFT ESTIMATE. The hip deck, shoulder deck, foot plates L/R and clavicle links L/R are rebuilt for the female proportions with round holes and bores; the girdle mounts GR-EMT and GR-EYK L/R are moved to the female girdle root; the other 39 are the male parts of the same height. Female changes to those 39, actuator interfaces and tube cut lengths are open (O2, O3, O6).
- **HD male (FS-HD-S-male, FS-HD-M-male, FS-HD-L-male):** 49 frame STEP files each, DRAFT ESTIMATE, partial HD. 13 files are rebuilt: 9 tube-socket and shank taper box files have wall x 1.5 with socket bores unchanged, plus 4 files (ankle pitch yoke SC-YKE-01 L/R 10 -> 15 mm, foot plate roll clevis FP-PLT-01 L/R 8 -> 12 mm) have clevis ears x 1.5 grown outward with clevis gaps and bearing bores unchanged; the other 36 are the standard male geometry, and their HD changes are open (O4).
- **HD female (FS-HD-S-female, FS-HD-M-female, FS-HD-L-female):** 49 frame STEP files each, DRAFT ESTIMATE, partial HD. The standard female geometry with 13 HD files rebuilt (the 9 wall x 1.5 tube-socket / taper-box files plus 4 clevis-arm x 1.5 files on SC-YKE-01 L/R and female FP-PLT-01 L/R); HD changes to the other 36 are open (O3, O4).

None of the nine is fabrication-ready. Each variant sheet says which files are rebuilt, moved or copied, and each folder has draft drawing sheets (`ASSEMBLY.md` gives the assembly order).

## 3. Build sequence outline (full size, from the six-foot L design)

This outline follows the order in the existing guides and the rev B package notes. It is guidance, not a tested procedure.

1. **Frame parts:** machine the 7075-T651 frame parts from the variant's frame STEP files where they exist (parts list `process` and `finish` columns). The rev B finish is MIL-PRF-8625 Type II Class 1 clear anodize, with bond surfaces masked.
2. **Tubes and fittings:** bond the carbon-fibre tubes into the tube-end fittings with structural epoxy (rev B items B1 to B4). Tube cut lengths per variant are not derived (open item O6).
3. **Legs:** hip brackets, thigh, shank cradle and taper box, ankle cranks, lugs and the foot plate with the ankle linkage.
4. **Torso and pelvis:** hip deck, torso longerons, shoulder deck, battery tray and pod brackets.
5. **Arms, girdle and neck:** shoulder brackets, arm tube fittings, girdle elevation and clavicle parts, neck and head brackets.
6. **Power and wiring:** follow the six-foot L slot map (battery, BMS, fusing, CAN nodes). The bring-up gates in `docs/build/BUILDERS_GUIDE.md` section 7 (E-stop first, rails unloaded, one actuator at a time) are the reference sequence.
7. **Covers and skin last.**

## 4. Heavy Duty and female differences

- **Heavy Duty:** the Step 3 model keeps the Standard geometry at the same height, with spar walls x 1.5, Heavy 5 mm skin and sim mass x 1.1174. Craig said at 4:06 AM PT on Dec 20, 2026 that the HD frame is meant for heavier silicone models. Craig decided at 4:14 AM PT on Dec 20, 2026 that the HD carbon tube wall grows inward, keeping the standard outside diameter, so the HD tube inside diameters are smaller (`HD_TUBE_WALLS_ESTIMATE.csv`). The HD socket walls in the STEP files are x 1.5 with the bores unchanged, which fits the unchanged tube OD. HD stock tube selection, pins and skin are fabricator items (`docs/sim/ROADMAP_STEP3_PARAMETRIC_FULLSIZE.md` section 4).
- **Female:** the Step 3 female frame has narrower shoulders and ribcage, wider hips, slightly shorter limbs, smaller feet and hands, and knees drawn inward by a larger Q-angle. See each female variant sheet for the dimensions.

## 5. Open items

See `OPEN_DESIGN_ITEMS.md`.

## 6. Later, deferred until requested

A sliding scale for how to build Unit-1 was mentioned by Craig on Dec 20, 2026 as a later addition, to be used only if someone requests another size. It is deferred until requested and is not part of this package.
