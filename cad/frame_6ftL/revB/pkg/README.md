# Unit-1 six-foot L — frame fabrication CAD package, rev B (DRAFT for review)

> **Rebuilt for the T-800 body (Dec 30, 2026).** The frame STEP files, the 12 variant packages (STEP, assemblies, covers, envelopes and drawings), the carbon tube cut schedule and the dimension tables now follow the T-800 proportions of `sim/mujoco/models/six_foot_L_scenarioC/` (thigh 446.7 mm, shank 416.9 mm, upper arm 317.7 mm, forearm 268.0 mm, hand 155.9 mm, hip width 206.5 mm). Six-foot L cut lengths including sockets (ESTIMATE): thigh 413.3 mm, shank 155.0 mm, upper arm 277.7 mm, forearm 233.0 mm, torso longeron 573.4 mm. DRAFT ESTIMATE, not released for fabrication. Open fit item: the foot-plate lateral lug bolts at y = 86 mm sit outside the T-800 foot plate edge at y = 61.5 mm and were not moved.

Basis: Triforceninja420/Unit-1 main **1fd128a** (PR #72), with S31 changed to the MyActuator RMD-X8-P18-90 at 1:1 per /workspace/unit1_hwdesign/S31_stage.md. Generated Dec 12, 2026 (about 8:45 PM PT) by Jade. **Local only. Nothing was committed, pushed, ordered or sent.**

31 part designs, 73 pieces. Mass is 18.66 kg as modelled and about 14.98 kg after the P1 pocketing percentages (T-800 rebuild, Dec 30, 2026; was 19.47 kg and 15.64 kg). Machining is estimated at $16,115–32,230 and about 190 h. All of these are ESTIMATES, not quotes.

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
