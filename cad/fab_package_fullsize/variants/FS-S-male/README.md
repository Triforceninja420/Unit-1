# FS-S-male: fab package variant sheet

Model FS-S, Standard tier, male skeletal frame, design height 1524 mm. Local draft, Dec 20, 2026. Every dimension, mass and cost on this sheet is an ESTIMATE. Nothing here has been built or measured, and nothing here is released for fabrication.

## Files

| File | What it is |
| :--- | :--- |
| `envelope/FS-S-male_sim_envelope_ESTIMATE.step` | Sim-model envelope: the Step 3 parametric MuJoCo geoms of this variant as STEP solids, upright pose. Layout reference only, **not fabrication CAD**. |
| `FS-S-male_sim_params.json` | Scale factors and frame factors used by the generator, plus the measured sim dimensions. |
| `FS-S-male_frame_parts_list_ESTIMATE.csv` | The 31 rev B frame part designs with size, mass and CAD status for this variant. |
| `FS-S-male_BOM_ESTIMATE.csv` | Bill of materials: the six-foot L slot-map priced list (118 lines) with this variant's status. |
| `step/FS-S-male-*.step` | Frame STEP files (49). |
| `drawings/FS-S-male_frame_drawings_ESTIMATE.pdf` | 49 dimensioned draft drawing sheets (DRAFT ESTIMATE): edge views with overall dimension lines and measured STEP B-Rep feature panel; no tolerances assigned. |
| `assembly/FS-S-male_*_subassembly_ESTIMATE.step` | 2 source-backed partial frame subassembly STEP files (lower leg L + upper torso, from rev B `preview.py`; full-robot assembly remains open, O8). |
| `drawings/FS-S-male_envelope_layout_ESTIMATE.pdf` | Envelope layout sheet from the sim model, not an assembly drawing. |

## Frame CAD status

rev B frame CAD uniformly scaled x 0.83279, ESTIMATE (49 STEP).

Each rev B part is scaled uniformly by the design-height ratio 1524 / 1830 = 0.83279. Bolt patterns, bearing bores and actuator faces scale too, so these files are scaled geometry ESTIMATES until the actuators for this variant are chosen (O2).

Frame parts mass as modelled from the STEP volumes: 11.242 kg (ESTIMATE, before pocketing).

## Dimensions from the Step 3 parametric model

| Dimension | Value (ESTIMATE) |
| :--- | :--- |
| Standing height (sole to crown, upright) | 1524.0 mm |
| Sim total mass | 55.31 kg |
| Thigh joint-to-joint length | 369.4 mm |
| Shank joint-to-joint length | 369.4 mm |
| Upper arm joint-to-joint length | 369.4 mm |
| Forearm joint-to-joint length | 416.5 mm |
| Hip joint spacing | 288.1 mm |
| Shoulder joint spacing | 390.7 mm |
| Knee spacing | 288.1 mm |
| Ankle spacing | 288.1 mm |
| Ribcage width (sim torso box) | 288.1 mm |
| Pelvis depth (sim torso box) | 235.1 mm |
| Foot box length (sim) | 182.3 mm |
| Foot box width (sim) | 161.2 mm |
| Hand box length (sim) | 292.1 mm |
| Hand box width (sim) | 171.3 mm |
| Head box (sim) | 165.9 x 129.7 x 210.0 mm |

Joint-to-joint lengths are sim body offsets, not tube cut lengths.

## Bill of materials status

Rev C Design Release BOM (107.64 kg baseline; procurement for the fabricator).

