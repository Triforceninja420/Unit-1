# FS-M-male: fab package variant sheet

Model FS-M, Standard tier, male skeletal frame, design height 1676 mm. Local draft, Dec 20, 2026. Every dimension, mass and cost on this sheet is an ESTIMATE. Nothing here has been built or measured, and nothing here is released for fabrication.

## Files

| File | What it is |
| :--- | :--- |
| `envelope/FS-M-male_sim_envelope_ESTIMATE.step` | Sim-model envelope: the Step 3 parametric MuJoCo geoms of this variant as STEP solids, upright pose. Layout reference only, **not fabrication CAD**. |
| `FS-M-male_sim_params.json` | Scale factors and frame factors used by the generator, plus the measured sim dimensions. |
| `FS-M-male_frame_parts_list_ESTIMATE.csv` | The 31 rev B frame part designs with size, mass and CAD status for this variant. |
| `FS-M-male_BOM_ESTIMATE.csv` | Bill of materials: the six-foot L slot-map priced list (118 lines) with this variant's status. |
| `step/FS-M-male-*.step` | Frame STEP files (49). |
| `drawings/FS-M-male_frame_drawings_ESTIMATE.pdf` | 49 dimensioned draft drawing sheets (DRAFT ESTIMATE): edge views with overall dimension lines and measured STEP B-Rep feature panel; no tolerances assigned. |
| `assembly/FS-M-male_*_subassembly_ESTIMATE.step` | 2 source-backed partial frame subassembly STEP files (lower leg L + upper torso, from rev B `preview.py`; full-robot assembly remains open, O8). |
| `drawings/FS-M-male_envelope_layout_ESTIMATE.pdf` | Envelope layout sheet from the sim model, not an assembly drawing. |

## Frame CAD status

rev B frame CAD uniformly scaled x 0.91585, ESTIMATE (49 STEP).

Each rev B part is scaled uniformly by the design-height ratio 1676 / 1830 = 0.91585. Bolt patterns, bearing bores and actuator faces scale too, so these files are scaled geometry ESTIMATES until the actuators for this variant are chosen (O2).

Frame parts mass as modelled from the STEP volumes: 14.333 kg (ESTIMATE, before pocketing).

## Dimensions from the Step 3 parametric model (T-800 proportions, Dec 30, 2026)

| Dimension | Value (ESTIMATE) |
| :--- | :--- |
| Standing height (sole to crown, upright) | 1676.0 mm |
| Sim total mass | 71.76 kg |
| Thigh joint-to-joint length | 405.9 mm |
| Shank joint-to-joint length | 378.8 mm |
| Upper arm joint-to-joint length | 288.6 mm |
| Forearm joint-to-joint length | 243.5 mm |
| Hip joint spacing | 187.6 mm |
| Shoulder joint spacing | 407.7 mm |
| Knee spacing | 187.6 mm |
| Ankle spacing | 187.6 mm |
| Ribcage width (sim torso box) | 306.6 mm |
| Pelvis depth (sim torso box) | 199.8 mm |
| Foot box length (sim) | 205.6 mm |
| Foot box width (sim) | 111.8 mm |
| Hand box length (sim) | 141.6 mm |
| Hand box width (sim) | 107.9 mm |
| Head box (sim) | 200.2 x 162.0 x 217.9 mm |

Joint-to-joint lengths are sim body offsets, not tube cut lengths.

## Bill of materials status

Rev C Design Release BOM (107.64 kg baseline; procurement for the fabricator).

