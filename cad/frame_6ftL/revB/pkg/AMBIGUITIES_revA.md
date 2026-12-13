# Unit-1 six-foot L frame CAD rev A — AMBIGUITIES (design questions)

Basis: Triforceninja420/Unit-1 main **1bd048c** (PR #65, mass stack + ankle roll RS04 merged). All open items are framed as **design choices for Craig** (or, where marked, a datasheet or bench fact that settles it). Nothing here is a procurement task. In the models every item below carries a clearly labelled PLACEHOLDER value so the part exists. Each one shows as "TBD-xx" on its drawing.

## A. Load-path conflicts found while modelling (most important)
| ID | Part(s) | What is ambiguous | Why | What settles it |
|---|---|---|---|---|
| C1 | Cradle cheeks A/B | The repo cradle envelope is 89.6 (x) × 165 (z), but the X15-450 is Ø166 with bolt circles at Ø154 (front, 16-M5) and Ø157 (rear, 12-M5). A plate that is 89.6 deep cannot carry those bolts. The model adds an R83 motor land (motor OD) that is **not in the repo**. | The sim treats the cradle as a mass box, not real geometry. | Design choice: cheek outline (round land vs. a larger rectangle), plus a mass re-check (the model cheeks weigh 85 / 307 g against a 0.37 kg cradle budget that also covers the sockets). |
| C2 | Cheeks, pitch crank | **Which way the X15-450 output faces.** At the PR #65 position (230 below the knee, 94.1 out), the RS04 covers the outboard face of the X15, so the model puts the X15 output **inboard**. The pitch crank then runs in plane y ≈ −33, but the repo heel lug is at y = +25: a 58 mm rod skew. | Lug and crank positions in the sim are points, not packaged parts. | Design choice: output inboard (and move the heel lug inboard, rechecking leg-to-leg gap against 62.67 mm), or move the RS04 so the output can face outboard. |
| R3 | Roll crank, lateral lug | The RS04 output faces outboard (y ≈ 122–140), but the roll lug is at y = 90 on the foot: about a 50 mm rod skew. | Same as C2. | Design choice: crank plane and lug y, then recheck the rod-end misalignment angle. |
| R4 | RS04 standoff | PR #65 positions leave only **2.6 mm** between cheek B (outer face y 63.5) and the RS04 inner face (y 66.1). That is too thin to be a stiff standoff. | Derived from the repo positions. | Design choice: a thicker standoff (moves the RS04 out and costs envelope gap), or mount the RS04 directly to cheek B. |
| C6 | Bridge, X15 | The top of the X15 is at z −162, which is **8 mm above** the repo cradle top (−170). The model cuts an R85 relief in the bridge. | The 245 mm motor centre and the 165 mm cradle height don't agree with the Ø166 motor. | Design choice: lower the motor by about 10 mm (this changes the PR #58 clearance numbers) or keep the bridge relief. |
| C4/C5 | Socket bridge | The shank tubes at y = ±40.6 fall outside the 87 mm cradle width (y −23.5..63.5). The bridge is modelled spanning both tubes (y ±66.2) at a 15 mm placeholder thickness. Its weight (0.50 kg) blows the cradle budget. | Repo envelope vs. tube positions. | Design choice: bridge section and pocketing, or move the tubes. |
| C9 | Cheek B | The RS04 bolt circle (Ø106 about z −230) and the X15 rear bolt circle (Ø157 about z −245) share one plate. The minimum hole-to-hole web hasn't been checked. | It needs the final clocking of both patterns. | Design choice: clocking of both patterns. |
| C3/C7/C8 | Taper box | The joint from the cheeks to the box and from the box to the yoke is undefined. 7075 can't be fusion-welded, so the closed 3 mm box has to be a 5-axis part from solid or split halves. | Not in the repo. | Design choice: one-piece vs. split, and bolted vs. bonded ends. |
| FP3 | Heel post | The heel lug at x −120 is 64 mm behind the sim foot envelope (x min −55.6), so the post cantilevers. | The PR #58 lug position vs. the foot envelope. | Design choice: extend the foot plate or keep the cantilevered post. |
| D2 | Hip deck | The hip yaw RS03 centres are at y ±174.77 (model hip_yaw pos), outside the budget's 300 mm deck. | Budget deck size vs. model hip width. | Design choice: deck width (about 450 mm) or outrigger brackets. |

## B. Interfaces and bonding
| ID | What | Why ambiguous | What settles it |
|---|---|---|---|
| B1 | Bond overlap (socket depth), all tube sockets. Placeholder = 1.0 × OD. | Not in the repo or research. | Bonding spec / adhesive data (lap-shear strength vs. joint load, SF 2). |
| B2 | Radial bond gap. Placeholder 0.10 mm; bore = OD + 0.3 (vendor) + 2 × gap. | Depends on the adhesive. | Adhesive datasheet (gap range). |
| B3 | Bond-surface finish (anodize vs. masked/abraded) and galvanic isolation between CF and Al | Research listed it as needed but didn't define it | Bonding spec |
| B4 | Vent hole / cross-pin through the sockets | Research mentions "pins", but no size is given | Bonding spec |
| F1 | Fitting flange thickness (placeholder 8 mm) | Not sized | Joint-load check |
| F3 | Fitting joint-side bolt pattern: thigh (hip-pitch output / A13720 knee), shank-to-knee, arm fittings to RS03/RS05, longerons to the decks | The A13720, RS05 and RS06 patterns were not pulled; how the two tubes join one actuator face isn't defined | Actuator datasheets: Encos EC-A13720; RobStride RS05/RS06 (GitHub RobStride/Product_Information) |
| H1/H2 | Axis-to-axis offsets and sections of the hip / shoulder brackets (placeholder 90 mm offsets, 8 mm plates) | Joint offsets aren't in the repo | Design choice: hip and shoulder kinematic offsets |
| H3 | Dowel-pin PCDs (X15 2 × Ø5; RS03 3 × Ø4) | Not dimensioned on the catalog drawings | Vendor STEP models (the RS03 STEP is on GitHub) |
| H4 | Depth of the X15 output pilot recess (Ø115 H7) | Not on the drawing | X15 STEP model |
| S1/S2 | RS06 and RS05 bolt patterns (shoulder roll / yaw, neck tilt, head yaw) | Not pulled | RobStride RS05/RS06 manuals (same GitHub repo) |
| K1/K2/K3/K4 | Crank hub ring and pin boss sizes; RS04 dowel clocking; lug tab sections (the rod-end ball width wasn't pulled) | Only the arm section at the hub is in the repo | Aurora CW-M10 drawing; stress check |
| Y1–Y4 | Ankle pitch bearing (not selected), yoke ears, roll pin Ø, and whether pitch and roll axes intersect | Not in the repo | Design choice: bearing type and size |
| R1/R2 | Standoff ID; which RS04 face mounts | Not defined | Design choice |
| N1/N2 | Neck mount on the shoulder deck; head-frame mounts (ZED Mini, speaker) | No geometry in the repo | Design choice |
| D1/D3 | Longeron positions on the decks (placeholder 45 mm corner inset); shoulder-pitch mount | Not defined | Design choice: torso section |

## C. Battery, foot, global
| ID | What | Notes |
|---|---|---|
| T1–T4 | Battery tray for **13S6P Molicel P50B (78 cells, PR #65)**. Inside 286 × 136 mm is an ESTIMATE from a 13 × 6 grid of Ø21.7 cells; floor 3, walls 2 × 25 high; pod-bracket interface. | Settled by the pack layout (series-group arrangement, nickel strip, BMS, foam) |
| FP1/FP2/FP4 | Foot plate thickness (6) and CF sole (5); toe RS05 × 5 and load-cell mounts | The foot budget of 1.10 kg includes the CF sole, which isn't modelled |
| P1 | Pocketing pattern for the decks (50 % in the budget), cheeks (40 %), fittings and hip/shoulder brackets (25 %, PR #65 F2). **All models are solid.** | Design choice; every model mass is unpocketed |
| F2 | Finish: Type II clear anodize is PROPOSED | Design choice (Type II vs. Type III vs. chem film) |
| G1/G2 | General tolerance ISO 2768-mK PROPOSED; fillet radii not modelled | Design choice |
| A1 | Deferred joints (girdle S31/S32, neck roll S25) have **no brackets** in rev A. The girdle/neck change, if it lands, adds parts. | Scope |
