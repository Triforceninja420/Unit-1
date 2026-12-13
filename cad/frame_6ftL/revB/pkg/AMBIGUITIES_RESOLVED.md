# Unit-1 six-foot L frame CAD rev B — rev A AMBIGUITIES, resolved

Basis: Triforceninja420/Unit-1 main **1fd128a** (PR #72) plus `/workspace/unit1_hwdesign/S31_stage.md` (S31 = MyActuator RMD-X8-P18-90 1:1). Written Dec 12, 2026, about 8:45 PM PT, by Jade. **Local only. Nothing was pushed, ordered or sent, and nobody was contacted.**

Rule applied: Craig always takes the recommended option on design picks, so every item below uses the recommended option, and each choice is recorded here. Where a datasheet settles an item, it was read from the vendor manual (RobStride RS00/RS05/RS06 manuals 260713 s.1.1, MyActuator catalog p.48). Items marked *verify* still need checking against the vendor STEP model, which is a fabricator check. Masses and costs are ESTIMATES.

## A. Load-path conflicts
| ID | Recommended option taken (rev B) | Effect in the model |
|---|---|---|
| C1 | Kept the round R83 motor land, which is the least material that carries both X15 bolt circles. Cheeks carry 40 % pocketing as an estimate. | CHA / CHB |
| C2 | X15 output stays **inboard** (no change to the PR #65 RS04 position). The **heel lug moves 58 mm inboard to y = −33**, onto the pitch-crank plane, so the rod skew goes from 58 mm to 0. The foot envelope and leg-to-leg gap are unchanged because the lug stays inside the foot plate. | HPT-01 moved; FP-PLT holes moved |
| R3 | The RS04 output stays outboard (crank plane y ≈ 140). The **lateral lug moves outboard to y = 125** on an outrigger 27 mm past the foot edge, on the outboard side so the leg gap is unchanged. Skew drops from 50 mm (about 18°) to 15 mm, **5.7° rod-end misalignment** (rating check is for the fabricator). | LUG-01 outrigger |
| R4 | The **RS04 mounts directly to cheek B** through an integral 2.6 mm pad (OD 120 / ID 80). **The standoff ring U1L-SC-STO-01 is deleted.** | CHB thicker locally; STO removed |
| C6 | Kept the R85 bridge relief. The X15 is not lowered, so the PR #58 clearance numbers stand. | BRG |
| C4/C5 | Kept the tubes where they are, with the bridge spanning both. Bridge thickness goes **15 → 10 mm**, with 25 % pocketing as an estimate. | BRG 0.50 → 0.34 kg (model) |
| C9 | Swept the RS04 pattern clocking from 0 to 36°. **0° already gives the maximum: a 16.0 mm minimum web** to the X15 rear holes and the cable hole, more than 1.5 × hole diameter. | CHB |
| C3/C7/C8 | **One-piece taper box machined from billet**, from both open ends, with no weld and no split. **Bolted ends**: 2 ears per cheek with 2 × M5 each at the top, and a 72 × 74 flange with 4 × M5 on PCD 85 to the yoke at the bottom. | TBX, YKE, CHA/CHB holes |
| FP3 | **Kept the cantilevered heel post**, consistent with tonight's heel test, which kept the current heel (+30/40/50 mm didn't help uphill and +50 hits the pitch rod). The arm is stiffened to 8 mm plus a 16 mm rib, with 4 × M5 on the plate. | HPT |
| D2 | **Hip deck widened 300 → 450 mm** so the hip yaw RS03s at y = ±174.77 sit on it. The RS03 pattern (8 × D4.5 PCD 98, D70.05 spigot bore) is added. | DK-HIP |

## B. Interfaces and bonding
| ID | Recommended option taken |
|---|---|
| B1 | Bond overlap 1.0 × OD. The lap-shear SF 2 check is for the fabricator. |
| B2 | Radial bond gap 0.10 mm (toughened structural epoxy, 0.08–0.13 mm bondline class). |
| B3 | Bond areas masked from anodize and grit-abraded, with a glass-scrim isolation ply between CF and Al. |
| B4 | D3 vent through the flange, no cross-pin. |
| F1 | Flange 8 mm kept. |
| F3 | Universal 4 × M5 fitting flange. Actuator-face patterns live on the mating bracket or adapter (A13720 pattern still to pull, *verify*). |
| H1/H2 | 90 / 90 mm hip offsets adopted with **intersecting axes** (the roll axis passes through the yaw axis and the pitch axis through the roll axis), so the sim kinematics hold. Plates 8 mm, webs 12 mm. Shoulder offsets 44 mm. |
| H3 | Dowels on the bolt PCD between screws: X15 2 × D5 at 15°/195°, RS03 3 × D4 at 30° (*verify vs STEP*). |
| H4 | X15 output pilot recess 3 mm deep. |
| S1/S2 | **Pulled from the manuals.** RS06: housing 8 × M3 on PCD 82 (output face) + D52 spigot, output 6 × M4 PCD 24. RS05: rear 4 × M3 PCD 38.5, front 8 × M3 PCD 41.5, output 6 × M4 PCD 24 + D19 pilot. RS00 (neck roll): housing 6 × M3 PCD 50, output 6 × M3 PCD 24.46 + D27 pilot. Applied to SHR, SRY, NCK, RLB, HYB and HED. |
| K1–K4 | Placeholder sections adopted as design values: hub ring 124/88, pin bosses D26/D20, RS04 dowel clocking 20° (*verify*), lug tabs 30 × 10. |
| Y1–Y4 | Yoke ears 10 thk, R18. **Bearings: one 6901-2RS (12 × 24 × 6) per ear** for pitch and for roll (D24 H7 bores), on 12 mm pins. The cross block gets integral D12 pitch stubs. **Pitch and roll axes intersect**, as in the sim. |
| R1/R2 | R1 n/a (standoff deleted). R2: **RS04 rear face mounts**, output faces outboard. |
| N1/N2 | Neck clevis bolts to the shoulder deck with 4 × M5 at x ±40 / y ±22. Head frame: ZED Mini on a 1/4-20 clearance hole into its tripod thread, speaker on 2 × M3. |
| D1/D3 | **Straight vertical longerons at x ±45, y ±110 on both decks**. D3: the shoulder pitch now rides on the girdle clavicle link (PR #72). |

## C. Battery, foot, global
| ID | Recommended option taken |
|---|---|
| T1–T4 | 286 × 136 inside (13 × 6 grid of D21.7 cells, ESTIMATE until the pack is drawn); floor 3, walls 2 × 25; 2 strap slots per long wall plus foam and an insulating liner; pod bracket 2 × M5 per leg to a hip-deck tie-down. |
| FP1/FP2/FP4 | Plate 6 mm on a bonded bought 5 mm CF sole. Toe RS05 × 5 rear-face pads (4 × M3 PCD 38.5, 45 mm behind each sim toe hinge), load cells 4 × M4 at the corners. |
| P1 | Budget percentages adopted: decks 50 %, cheeks 40 %, fittings and brackets 25 %. **Decks are pocketed in the model** (hip 39 % of the area, shoulder 58 %). Other parts carry the percentage as an estimated mass until a stress check sets the pocket shapes. |
| F2 | MIL-PRF-8625 Type II Class 1 clear anodize. |
| G1/G2 | ISO 2768-mK; internal corners R2 min unless noted (not modelled). |
| A1 | Girdle and neck-roll parts added: GR-EMT, GR-EYK, GR-CLV (L/R), NK-RLB, NK-HYB, plus a revised BR-NCK. See CHANGES.md. |

## New open items found in rev B (not rev A ambiguities)
1. **S31 hub interface**: the elevation yoke bolts to the lower rim of the S31 output hub (3 × M5 on PCD 84 at 240/270/300°, PLACEHOLDER). The hub and its stop lugs are drawn by the S31 job, so the stop-pin bosses get added when the hub is drawn.
2. **Shoulder deck height**: the top is set 90 mm below the shoulder-pitch axis so the clavicle arm clears it at the −5° stop (ESTIMATE; not in the repo).
3. **Shoulder deck depth**: grown to 260 mm (x −175..85) so the X8-90s sit behind the neck while the protraction axis stays on the sim root.
4. **Clearances are tight** (ESTIMATE, see clash_check.json): neck stack envelope y ±34 against the girdle protraction sweep.
5. Neck tilt RS06 is **cantilevered from one ear** to keep the neck stack narrow.
