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

Frame parts mass as modelled from the STEP volumes: 10.776 kg (ESTIMATE, before pocketing).

## Dimensions from the Step 3 parametric model (T-800 proportions, Dec 30, 2026)

| Dimension | Value (ESTIMATE) |
| :--- | :--- |
| Standing height (sole to crown, upright) | 1524.0 mm |
| Sim total mass | 53.95 kg |
| Thigh joint-to-joint length | 369.1 mm |
| Shank joint-to-joint length | 344.4 mm |
| Upper arm joint-to-joint length | 262.4 mm |
| Forearm joint-to-joint length | 221.4 mm |
| Hip joint spacing | 170.6 mm |
| Shoulder joint spacing | 370.7 mm |
| Knee spacing | 170.6 mm |
| Ankle spacing | 170.6 mm |
| Ribcage width (sim torso box) | 278.8 mm |
| Pelvis depth (sim torso box) | 181.7 mm |
| Foot box length (sim) | 187.0 mm |
| Foot box width (sim) | 101.7 mm |
| Hand box length (sim) | 128.8 mm |
| Hand box width (sim) | 98.1 mm |
| Head box (sim) | 182.1 x 147.3 x 198.1 mm |

Joint-to-joint lengths are sim body offsets, not tube cut lengths.

## Bill of materials status

Rev C Design Release BOM (107.64 kg baseline; procurement for the fabricator).

