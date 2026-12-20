# INVENTORY.md: what existed for the full-size models before this fab package

Checked locally on Dec 20, 2026.

| Source | What it has | Covers |
| :--- | :--- | :--- |
| `cad/frame_6ftL/revB/` | Six-foot L frame fabrication CAD rev B: 49 STEP files in `pkg/step/`, `pkg/U1L_frame_parts_list_revB.csv` (31 part designs, 73 pieces), generator scripts, CHANGES, AMBIGUITIES_RESOLVED, clash, stiffness, mass and summary JSON. Drawings, STL and PDFs are on Google Drive (`BINARIES_ON_DRIVE.md`). | Six-foot L frame, the basis of FS-L-male |
| `docs/mechanical/SLOT_MAP_6FT_L.md` section 8 | Six-foot L priced parts list, all slots | Six-foot L, the basis of FS-L-male |
| `docs/overview/FULLSIZE_MASS_BUDGET.md` | Six-foot L bottom-up mass budget | Six-foot L |
| `docs/overview/FULLSIZE_SIZE_LADDER.md` | Full-size height ladder FS-S / FS-M / FS-L | Heights of all six models |
| `sim/mujoco/fullsize_parametric.py` | Step 3 parametric generator for all 12 variants (Standard / HD, male / female). Writes XML only to a cache folder outside the repo. | All 12 variants, sim only |
| `docs/sim/ROADMAP_STEP3_PARAMETRIC_FULLSIZE.md` | Step 3 description and verified sim checks for the 12 variants | All 12 variants, sim only |
| `docs/img/roadmap/fullsize_male_female_sml_comparison.png` | Step 3 male / female visual | Sim visual |
| `docs/build/BUILDERS_GUIDE.md`, `docs/build/FAB_GUIDE.md` | Build guides for the small-scale sizes 449 to 584 mm | Not the full-size variants |
| `cad/*.scad` | OpenSCAD parts for the small-scale design | Not the full-size variants |

Before this package there was no fabrication CAD, bill of materials or build guidance for FS-S, FS-HD-S, FS-M, FS-HD-M, FS-HD-L, or for any female variant.
