# FS-L-male: fab package variant sheet

Model FS-L, Standard tier, male skeletal frame, design height 1830 mm. Local draft, Dec 20, 2026. Every dimension, mass and cost on this sheet is an ESTIMATE. Nothing here has been built or measured, and nothing here is released for fabrication.

## Files

| File | What it is |
| :--- | :--- |
| `envelope/FS-L-male_sim_envelope_ESTIMATE.step` | Sim-model envelope: the Step 3 parametric MuJoCo geoms of this variant as STEP solids, upright pose. Layout reference only, **not fabrication CAD**. |
| `FS-L-male_sim_params.json` | Scale factors and frame factors used by the generator, plus the measured sim dimensions. |
| `FS-L-male_frame_parts_list_ESTIMATE.csv` | The 31 rev B frame part designs with size, mass and CAD status for this variant. |
| `FS-L-male_BOM_ESTIMATE.csv` | Bill of materials: the six-foot L slot-map priced list (118 lines) with this variant's status. |
| `step/FS-L-male-*.step` | Frame STEP files (49). |
| `drawings/FS-L-male_frame_drawings_ESTIMATE.pdf` | 49 dimensioned draft drawing sheets (DRAFT ESTIMATE): edge views with overall dimension lines and measured STEP B-Rep feature panel; no tolerances assigned. |
| `assembly/FS-L-male_*_subassembly_ESTIMATE.step` | 2 source-backed partial frame subassembly STEP files (lower leg L + upper torso, from rev B `preview.py`; full-robot assembly remains open, O8). |
| `drawings/FS-L-male_envelope_layout_ESTIMATE.pdf` | Envelope layout sheet from the sim model, not an assembly drawing. |

## Frame CAD status

rev B frame CAD, unchanged copy (49 STEP).

FS-L-male is the six-foot L design basis. The STEP files are byte-identical copies of `cad/frame_6ftL/revB/pkg/step/`, renamed with the variant prefix.

Frame parts mass as modelled from the STEP volumes: 18.658 kg (ESTIMATE, before pocketing).

## Dimensions from the Step 3 parametric model (T-800 proportions, Dec 30, 2026)

| Dimension | Value (ESTIMATE) |
| :--- | :--- |
| Standing height (sole to crown, upright) | 1830.0 mm |
| Sim total mass | 93.42 kg |
| Thigh joint-to-joint length | 443.1 mm |
| Shank joint-to-joint length | 413.6 mm |
| Upper arm joint-to-joint length | 315.1 mm |
| Forearm joint-to-joint length | 265.9 mm |
| Hip joint spacing | 204.8 mm |
| Shoulder joint spacing | 445.1 mm |
| Knee spacing | 204.8 mm |
| Ankle spacing | 204.8 mm |
| Ribcage width (sim torso box) | 334.8 mm |
| Pelvis depth (sim torso box) | 218.1 mm |
| Foot box length (sim) | 224.5 mm |
| Foot box width (sim) | 122.1 mm |
| Hand box length (sim) | 154.6 mm |
| Hand box width (sim) | 117.8 mm |
| Head box (sim) | 218.6 x 176.9 x 237.9 mm |

Joint-to-joint lengths are sim body offsets, not tube cut lengths.

## Bill of materials status

Rev C Design Release BOM (107.64 kg baseline; procurement for the fabricator).

