# FS-M-female: fab package variant sheet

Model FS-M, Standard tier, female skeletal frame, design height 1676 mm. Local draft, Dec 20, 2026. Every dimension, mass and cost on this sheet is an ESTIMATE. Nothing here has been built or measured, and nothing here is released for fabrication.

## Files

| File | What it is |
| :--- | :--- |
| `envelope/FS-M-female_sim_envelope_ESTIMATE.step` | Sim-model envelope: the Step 3 parametric MuJoCo geoms of this variant as STEP solids, upright pose. Layout reference only, **not fabrication CAD**. |
| `FS-M-female_sim_params.json` | Scale factors and frame factors used by the generator, plus the measured sim dimensions. |
| `FS-M-female_frame_parts_list_ESTIMATE.csv` | The 31 rev B frame part designs with size, mass and CAD status for this variant. |
| `FS-M-female_BOM_ESTIMATE.csv` | Bill of materials: the six-foot L slot-map priced list (118 lines) with this variant's status. |
| `step/FS-M-female-*.step` | Frame STEP files (49). |
| `drawings/FS-M-female_frame_drawings_ESTIMATE.pdf` | 49 dimensioned draft drawing sheets (DRAFT ESTIMATE): edge views with overall dimension lines and measured STEP B-Rep feature panel; no tolerances assigned. |
| `assembly/FS-M-female_*_subassembly_ESTIMATE.step` | 2 source-backed partial frame subassembly STEP files (lower leg L + upper torso, from rev B `preview.py`; full-robot assembly remains open, O8). |
| `drawings/FS-M-female_envelope_layout_ESTIMATE.pdf` | Envelope layout sheet from the sim model, not an assembly drawing. |

## Frame CAD status

DRAFT ESTIMATE (49 STEP): hip deck, shoulder deck, foot plates and clavicle links rebuilt parametrically for the female frame; girdle mounts translated to the female girdle root; other 39 files copied from the male of the same height.

The female frame is not a uniform scale of the male frame. The Step 3 model changes widths and segment lengths by different factors (shoulder width 0.97, hip width 1.06, ribcage width 0.94, pelvis depth 1.03, thigh 0.99, shank 0.98, upper arm 0.98, forearm 0.97, foot 0.96 / 0.94, hand 0.95 / 0.92), adds a 5 degree larger Q-angle, and applies a vertical re-fit of about 1.00732. A non-uniform stretch of the rev B solids turns round holes into ellipses, so the parts that carry the female width and foot changes were rebuilt from the rev B parametric generator instead, which cuts holes and bores as cylinders.

Rebuilt for the female frame (6 STEP files): hip deck DK-HIP-01 (width and hip-yaw mounts follow the female / male hip joint spacing ratio), shoulder deck DK-SHO-01 (width and girdle mounts follow the shoulder joint spacing ratio), foot plate FP-PLT-01 L/R (outline, toe-servo and corner hole positions follow the foot length and width ratios), and clavicle link GR-CLV-01 L/R (girdle root and shoulder-pitch end follow the shoulder spacing ratio). GR-EMT-01 and GR-EYK-01 L/R (4 files) are the male parts translated in y to the female girdle root; a boolean difference against the translated male part is zero.

The other 39 STEP files are copies of the male Standard variant of the same height. The Step 3 female factors also shorten the shank (0.98), upper arm (0.98) and forearm (0.97) and change hand size, but the frame STEP set has no tube solids, so those length changes affect tube cut lengths, which are not derived (O6). Whether any copied bracket should change for the female frame (for example the lateral ankle lug, whose position follows the foot edge) is not settled by a source (O3).

Checks: every rebuilt or translated file is a valid solid, and its cylindrical face radii match the male part of the same height, so holes and bores stay round and keep their diameters. The shank taper box SC-TBX-01 L/R was flagged `round_features_kept: false` in `missing_cad_report.json`; that flag is a false alarm. Those files are byte-identical copies of the male files, and the rev B taper box itself has 8 B-spline loft faces. They are copied geometry, with the same limits as the male taper box.

Frame parts mass as modelled from the STEP volumes: 14.280 kg (ESTIMATE, before pocketing).

## Dimensions from the Step 3 parametric model (T-800 proportions, Dec 30, 2026)

| Dimension | Value (ESTIMATE) |
| :--- | :--- |
| Standing height (sole to crown, upright) | 1676.0 mm |
| Sim total mass | 67.59 kg |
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

