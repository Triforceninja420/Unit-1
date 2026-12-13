# Unit-1 six-foot L — frame fabrication CAD package, rev B (DRAFT for review)

Basis: Triforceninja420/Unit-1 main **1fd128a** (PR #72), with S31 changed to the MyActuator RMD-X8-P18-90 at 1:1 per /workspace/unit1_hwdesign/S31_stage.md. Generated Dec 12, 2026 (about 8:45 PM PT) by Jade. **Local only. Nothing was committed, pushed, ordered or sent.**

31 part designs, 73 pieces. Mass is 19.47 kg as modelled and about 15.64 kg after the P1 pocketing percentages. Machining is estimated at $16,115–32,230 and about 190 h. All of these are ESTIMATES, not quotes.

Contents:
- step/ and stl/: one file per part (handed parts come as -L and -R, where R mirrors L in x-z).
- drawings/: one PDF per part.
- unit1_6ftL_frame_drawings_revB.pdf: cover, parts list, then all the drawings.
- U1L_frame_parts_list_revB.csv and .pdf: the parts list.
- AMBIGUITIES_RESOLVED.md: every rev A item with the recommended option taken. AMBIGUITIES_revA.md is the original.
- CHANGES.md: what changed from rev A.
- clash_check.json: upper-torso interference check at girdle elevation −5 / 0 / +30°.
- stiffness_estimates.json: proposed stiffness changes for human-pace walking (not applied to the geometry).
- summary.json, mass_vs_budget.json, parts.json.
- scripts/: the generators. To rebuild: python scripts/gen_parts.py <out>; bash scripts/build.sh (needs CadQuery, matplotlib, reportlab and pdfunite).

Frames: the lower leg uses the shank frame (knee axis at z = 0) or the foot frame (ankle origin). The girdle and neck use the shoulder frame (origin on the midline at shoulder-pitch height, x forward, y = left).
