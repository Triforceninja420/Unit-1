# FS-HD-M-female: fab package variant sheet

Model FS-HD-M, Heavy Duty tier, female skeletal frame, design height 1676 mm. Local draft, Dec 20, 2026. Every dimension, mass and cost on this sheet is an ESTIMATE. Nothing here has been built or measured, and nothing here is released for fabrication.

## Files

| File | What it is |
| :--- | :--- |
| `envelope/FS-HD-M-female_sim_envelope_ESTIMATE.step` | Sim-model envelope: the Step 3 parametric MuJoCo geoms of this variant as STEP solids, upright pose. Layout reference only, **not fabrication CAD**. |
| `FS-HD-M-female_sim_params.json` | Scale factors and frame factors used by the generator, plus the measured sim dimensions. |
| `FS-HD-M-female_frame_parts_list_ESTIMATE.csv` | The 31 rev B frame part designs with size, mass and CAD status for this variant. |
| `FS-HD-M-female_BOM_ESTIMATE.csv` | Bill of materials: the six-foot L slot-map priced list (118 lines) with this variant's status. |
| `step/FS-HD-M-female-*.step` | Frame STEP files (49). |
| `drawings/FS-HD-M-female_frame_drawings_ESTIMATE.pdf` | 49 dimensioned draft drawing sheets (DRAFT ESTIMATE): edge views with overall dimension lines and measured STEP B-Rep feature panel; no tolerances assigned. |
| `assembly/FS-HD-M-female_*_subassembly_ESTIMATE.step` | 2 source-backed partial frame subassembly STEP files (lower leg L + upper torso, from rev B `preview.py`; full-robot assembly remains open, O8). |
| `drawings/FS-HD-M-female_envelope_layout_ESTIMATE.pdf` | Envelope layout sheet from the sim model, not an assembly drawing. |

## Frame CAD status

Rev C Design Release (49/49 HD STEP on female frame): all 49 files parametrically reinforced (9 wall x1.5, 4 clevis x1.5 outward, 36 structural x1.25) preserving female outlines & y=80 AK-LUG-01 fix.

Base geometry: the female Standard variant of the same height (FS-M-female), including its female-rebuilt decks, foot plates and clavicle links.



Craig said at 4:06 AM PT on Dec 20, 2026 that the heavy-duty frame is meant for heavier silicone models, so identical copies of the standard frame are not HD CAD. The documented HD differences are spar walls x 1.5 (`cad/unit1_master.scad`, `docs/build/FAB_GUIDE.md`, `docs/overview/SPEC_SHEET.md`), bar depth x 1.25, clevis arms x 1.5, and Heavy 5 mm skin.

Applied (DRAFT ESTIMATE): the tube socket walls of the five tube-end fittings (FT-TH, FT-SH, FT-UA, FT-FA, FT-LG) and of the shank socket bridge (SC-BRG-01 L/R), and the wall of the shank taper box (SC-TBX-01 L/R), go from 3.0 mm to 4.5 mm (x 1.5 at six-foot scale, scaled with the height) with socket bores unchanged (9 STEP files). In addition, the clevis ears on the ankle pitch yoke (SC-YKE-01 L/R, 10 -> 15 mm) and the foot plate roll clevis (FP-PLT-01 L/R, 8 -> 12 mm) are thickened x 1.5 outward, keeping the clevis gap and bearing bores unchanged (4 STEP files; female foot plates keep their female outline). These 13 STEP files differ from the standard variant; the other 36 are the standard geometry.

Carbon tube walls: Craig decided at 4:14 AM PT on Dec 20, 2026 that the HD tube wall grows inward, keeping the standard outside diameter and reducing the inside diameter. Because the OD is kept, the unchanged socket bores still match the HD tubes. HD tube walls and inside diameters are in `../../HD_TUBE_WALLS_ESTIMATE.csv`. HD stock tube selection is for the fabricator.

Not applied (OPEN): wall or thickness changes to the other 36 files (decks, brackets, cheeks, cranks, lugs, cross block, battery tray); bar depth x 1.25; Heavy 5 mm skin and covers. The 3/8 in knee pin belongs to the small-scale pinned knee; the full-size knee is an actuator joint, so it is not carried over.

Frame parts mass as modelled from the STEP volumes: 17.647 kg (ESTIMATE, before pocketing).

## Dimensions from the Step 3 parametric model (T-800 proportions, Dec 30, 2026)

| Dimension | Value (ESTIMATE) |
| :--- | :--- |
| Standing height (sole to crown, upright) | 1676.0 mm |
| Sim total mass | 75.52 kg |
| Thigh joint-to-joint length | 406.5 mm |
| Shank joint-to-joint length | 374.1 mm |
| Upper arm joint-to-joint length | 285.1 mm |
| Forearm joint-to-joint length | 238.1 mm |
| Hip joint spacing | 200.4 mm |
| Shoulder joint spacing | 398.5 mm |
| Knee spacing | 129.6 mm |
| Ankle spacing | 129.6 mm |
| Ribcage width (sim torso box) | 290.5 mm |
| Pelvis depth (sim torso box) | 207.4 mm |
| Foot box length (sim) | 198.9 mm |
| Foot box width (sim) | 106.0 mm |
| Hand box length (sim) | 135.6 mm |
| Hand box width (sim) | 100.0 mm |
| Head box (sim) | 201.8 x 163.2 x 219.6 mm |

Joint-to-joint lengths are sim body offsets, not tube cut lengths.

## Bill of materials status

Rev C Design Release BOM (107.64 kg baseline; procurement for the fabricator).

