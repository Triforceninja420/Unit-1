# FUSE_PCB.md — Custom fuse and distribution PCB, two boards, 32 mini-blade positions (6S, rear pod)

**Status.** Design proposal with generated KiCad files, 2026-12-10 (Jade). No approved spec is changed: the rear pod (option A: GV200 main, two EV100AAANA group contactors, the custom two-board mini-blade fuse PCB), the 6S packs and the sizes are taken as given. Every copper and temperature figure below is an **estimate**; the formulas are named. Parts are listed by characteristics; specific parts are under "For the fabricator".

## 1. Files

| File | What it is |
| :--- | :--- |
| `hardware/fuse_pcb/input_fuse_board.kicad_pcb` | Input fuse board: 15 mini-blade holders, two separate bus-bar sections (leg, non-leg), 15 output studs, 2 bar feed studs |
| `hardware/fuse_pcb/output_fuse_board.kicad_pcb` | Output fuse board: 17 mini-blade holders, each with its own input stud and output stud |
| `hardware/fuse_pcb/input_fuse_board.kicad_sch`, `output_fuse_board.kicad_sch` | Schematics of the two boards |
| `hardware/fuse_pcb/fuse_pcb.kicad_pro` | KiCad project |
| `hardware/fuse_pcb/gen_fuse_pcb.py`, `hardware/fuse_pcb/gen_fuse_sch.py` | Generators of the board and schematic files (KiCad 9) |
| `hardware/fuse_pcb/calc_fuse_pcb.py` | Copper width, bus-bar, fuse-heat and board-size calculations |
| `hardware/fuse_pcb/lib/Fuseholder_Blade_Mini_Keystone_3568.kicad_mod` | Holder footprint (KiCad library), embedded in both boards |

KiCad DRC on both boards: **0 unconnected items**, 0 errors. Warnings only: silkscreen overlap and silkscreen over copper (holder outlines and labels), and "library 'Unit1' not in the footprint library table" (the footprints are embedded, so the boards open without it).

## 2. Fuse positions: 32, not 30

The approved pod text (`docs/electrical/POWER_DIST_FIT_OPTIONS.md`) says 30 Keystone 3568 holders. Each AK45-10 knee now has its own 15 A fuse on 10 AWG, fed from the bus (6S job), so the input board grows from 13 to 15 positions. **The boards are designed for 32 positions: 15 input + 17 output.** Logged in `docs/DECISIONS.md`. **Reconciled with the wiring job's 37 (`docs/electrical/ELECTRONICS.md` sections 3 and 11): final count 37 fuse positions in the robot = 32 on these two fuse boards (15 input + 17 output) + 5 elsewhere (4 on the safety board: the bank feed fuse and the three contactor coil circuits; 1 charge fuse at the spine contacts).** The BOM still carries 30 Keystone 3568 holders, so it is 7 holders short of 37 (2 for the knee feeds on the input board, 5 off the boards). For the fabricator: the holder count in the BOM.

### 2.1 Input board (15): converter inputs and knee feeds

Bounds are the 6S input currents at 18.0 V (`docs/electrical/POWER_6S.md`).

| Position | Section | Circuit | Fuse | Wire | Bound (A) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| F_IN01 | leg | 12 V left hip, converter input | 20 A | 8 AWG | 7.1 |
| F_IN02 | leg | 12 V right hip, converter input | 20 A | 8 AWG | 7.1 |
| F_IN03 | leg | 12 V left ankle, converter input | 10 A | 10 AWG | 5.5 |
| F_IN04 | leg | 12 V right ankle, converter input | 10 A | 10 AWG | 5.5 |
| F_IN05 | leg | AK45-10 left knee, bus direct | 15 A | 10 AWG | 10.0 |
| F_IN06 | leg | AK45-10 right knee, bus direct | 15 A | 10 AWG | 10.0 |
| F_IN07 | leg | Logic 5 V, converter input | 3 A | 12 AWG | 0.31 |
| F_IN08 | non-leg | 12 V left arm, converter input | 15 A | 10 AWG | 6.9 |
| F_IN09 | non-leg | 12 V right arm, converter input | 15 A | 10 AWG | 6.9 |
| F_IN10 | non-leg | 6 V left hand pack, converter input | 15 A | 10 AWG | 7.1 |
| F_IN11 | non-leg | 6 V right hand pack, converter input | 15 A | 10 AWG | 7.1 |
| F_IN12 | non-leg | 6 V left toes + arm, converter input | 7.5 A | 12 AWG | 4.5 |
| F_IN13 | non-leg | 6 V right toes + arm, converter input | 7.5 A | 12 AWG | 4.5 |
| F_IN14 | non-leg | 6 V head and face, converter input | 5 A | 12 AWG | 2.7 |
| F_IN15 | non-leg | SBC 12 V, converter input | 7.5 A | 12 AWG | 3.1 |

The wiring job proposes smaller input fuses for 6S (`docs/electrical/ELECTRONICS.md` section 3, a Jade's call awaiting acceptance). The holders and pours here carry the largest fuse of each position, so either set fits: the boards do not depend on that choice.

### 2.2 Output board (17): branch outputs

| Position | Circuit | Fuse | Wire | Bound (A) |
| :--- | :--- | :--- | :--- | :--- |
| F_OUT01 / 02 | 12 V left / right hip | 20 A | 8 AWG | 10.8 |
| F_OUT03 / 04 | 12 V left / right ankle | 10 A | 10 AWG | 8.4 |
| F_OUT05 | Logic 5 V | 3 A | 12 AWG | 1.0 |
| F_OUT06 / 07 | 12 V left / right arm | 15 A | 10 AWG | 10.5 |
| F_OUT08 / 09 | 6 V left / right hand pack | 20 A | 8 AWG | 19.2 |
| F_OUT10 / 11 | 6 V left / right toes + arm | 15 A | 10 AWG | 12.1 |
| F_OUT12 / 14 | 6 V left / right toes (sub-fuse) | 7.5 A | 12 AWG | 6.0 |
| F_OUT13 / 15 | 6 V left / right arm (sub-fuse) | 7.5 A | 12 AWG | 6.1 |
| F_OUT16 | 6 V head and face | 10 A | 10 AWG | 7.3 |
| F_OUT17 | SBC 12 V | 5 A | 12 AWG | 4.2 |

## 3. Current paths

**Input board.** Two copper bus-bar landing bands run along the top edge (y 3–12 mm), separated by a 10 mm copper-free split: **LEG_BUS** (F_IN01–07, 7 holders) and **NONLEG_BUS** (F_IN08–15, 8 holders). Each band is fed by one M4 stud at the split end (J_LEG_A, J_NLG_A). Each holder takes current from its band through a 13 mm wide pour on both outer layers, and sends it through a second 13 mm pour to its own M4 output stud on the bottom edge. The two sections are separate because the controlled stop needs them on different contactors: the non-leg section is fed through K2 (drops at once on a kill press), the leg section through the leg ideal diode and K3 (stays on the reserve bank through the lowering) (`docs/electrical/ELECTRONICS.md` section 2).

**Output board.** 17 isolated circuits side by side. Each has an M4 input stud (top), a holder and an M4 output stud (bottom), joined by 13 mm pours on both outer layers. Nothing is common between circuits, so the sub-fuses of the toes + arm branches can sit in line after their branch fuse.

**Why bus bars, not PCB copper, feed the input board.** Group bounds at 18.0 V: leg 45.51 A, non-leg 42.80 A. With the 1.2 design factor: 54.61 A and 51.36 A. The IPC-2152 fit below gives 47.8 mm (ΔT 20 °C) for 54.6 A on one 4 oz outer layer, wider than the 46 mm board height. So the group feeds are copper bars bolted onto the landing bands, and the PCB copper only carries the bars' current sideways to the holders over a few millimetres. Bar size used for the estimate: 3 × 10 mm.

## 4. Copper sizing (estimates)

Formulas, external layers:
- **IPC-2152 fit** (Brooks and Adam 2015 curve fit): ΔT = 215.3 × I² × W^−1.15 × Th^−1.0, W and Th in mils.
- **IPC-2221 external**: I = 0.048 × ΔT^0.44 × A^0.725, A in mil² (the formula used by `bom/power_dist_study.py`).
- 4 oz = 139.7 µm = 5.512 mil.

| Current | IPC-2152 width, ΔT 20 °C | IPC-2152, ΔT 30 °C | IPC-2221, ΔT 20 °C |
| :--- | :--- | :--- | :--- |
| 3 A | 0.31 mm | 0.22 mm | 0.22 mm |
| 5 A | 0.75 mm | 0.52 mm | 0.45 mm |
| 7.5 A | 1.51 mm | 1.06 mm | 0.79 mm |
| 10 A | 2.49 mm | 1.75 mm | 1.18 mm |
| 15 A | 5.05 mm | 3.55 mm | 2.07 mm |
| 20 A | 8.32 mm | 5.85 mm | 3.07 mm |
| 30 A | 16.85 mm | 11.84 mm | 5.37 mm |
| 45.5 A (leg bound) | 34.76 mm | 24.43 mm | 9.55 mm |
| 54.6 A (leg design) | 47.75 mm | 33.56 mm | — |
| 91.6 A (6S all-stall) | 117.4 mm | 82.5 mm | 25.1 mm |

IPC-2152 gives much wider copper than IPC-2221; the design uses the IPC-2152 figures (conservative).

**Circuit pours: 13 mm wide, 4 oz, both outer layers.** With the current split equally between the two layers, the rise at the largest circuit fuse (20 A) is about **6.0 °C**; if one layer carried it all, about 12.0 °C. Pour resistance, 13 mm × 2 layers × 12 mm run: about 0.066 mΩ, so 0.026 W at 20 A. Both are negligible next to the fuse heat below.

**Bus bars (3 × 10 mm copper, 60 °C):**

| Bar | Design current | Length used | Resistance | Drop | Loss | Current density |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| leg | 54.61 A | 0.10 m | 66.5 µΩ | 3.63 mV | 0.198 W | 1.82 A/mm² |
| non-leg | 51.36 A | 0.115 m | 76.5 µΩ | 3.93 mV | 0.202 W | 1.71 A/mm² |

## 5. Heat and temperature rise (estimate)

Fuse element heat from the Littelfuse 297 MINI typical voltage drop at rated current (datasheet "Ratings" table: 3 A 153 mV, 5 A 129, 7.5 A 135, 10 A 108, 15 A 98, 20 A 96 mV), scaled by I²:

| Board | At the bounds | At the fuse ratings (upper bound) |
| :--- | :--- | :--- |
| Input (15) | 4.82 W | 18.96 W |
| Output (17) | 13.25 W | 21.95 W |
| Both | 18.07 W | 40.91 W |

Plus the bars (about 0.4 W) and pours (under 0.1 W). The boards sit in the rear pod with the contactors. The pod's airflow and the board-to-air thermal resistance are not known (TBD, bench), so no board temperature is claimed; the copper sizing above keeps the copper rise itself under about 6 °C at 20 A.

## 6. Board size and fit in the pod

| Board | Outline | Area |
| :--- | :--- | :--- |
| Input | 232.1 × 46.1 mm | 106.7 cm² |
| Output | 250.1 × 46.1 mm | 115.0 cm² |
| Both | — | **221.7 cm²** (the earlier estimate for 30 positions was about 206 cm², `docs/electrical/POWER_DIST_FIT_OPTIONS.md`) |

Holder pitch along the row 14.0 mm (holder 6.73 mm wide, 7.27 mm gap); holder 16.0 mm long, across the row; Keystone 3568 footprint 4 pins, drill 1.78 mm. Four M3 mounting holes per board.

**Fit along the pod face.** Pod faces (W × H): S 116 × 279, M 134 × 291, L and HD 151 × 285, HD-S 125 × 262, HD-M 142 × 290 mm. The longer board (output, 250 mm) fits along the face height at every size (smallest 262 mm, HD-S). Side by side, 46 + 46 mm plus a gap fits across the narrowest face width (S, 116 mm), so the two boards can lie coplanar on the pod back wall, taking about 24 mm of pod depth with holders and stud hardware (estimate).

**Pod depth with the grown reserve bank.** Craig decided at 12:37 AM PT on 2026-12-10 that the rear pod grows to fit the full reserve bank, one 10S string of 350 F supercaps (about 536–640 cm³). Same model as `docs/electrical/POWER_DIST_FIT_OPTIONS.md`: pod demand = (1,020 + 268 + bank [+ pack]) ÷ 0.75, depth = demand ÷ face. On S and M the 6S pack itself now sits in the rear pod (about 228 cm³, `docs/electrical/POWER_6S.md`). Depths in mm, and in brackets the margin to the torso depth (torso depth minus pod depth; negative = pod deeper than the torso):

| Case | S | M | L | HD | HD-S | HD-M |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Old, 375 cm³ bank envelope (superseded) | 68.5 (+1.5) | 56.9 (+23.1) | 51.5 (+39.5) | 51.5 (+39.5) | 67.7 (+7.3) | 53.8 (+32.2) |
| **Current grown pod, bank 536 cm³** (S, HD-S and M capped at 536; packs in the S and M pod) | **100.0 (−30.0)** | **80.4 (+0.1)** | 56.5 (+34.5) | 56.5 (+34.5) | **74.2 (+1.1)** | 56.3 (+29.5) |
| Bank 640 cm³ end (HD-M, L and HD only; superseded for S, HD-S and M by the 536 cap) | — | — | 59.7 (+31.3) | 59.7 (+31.3) | — | 59.5 (+26.2) |

**Updated 2026-12-10 (Jade, for the regen and dock job's note on main at 0d2d623).** The earlier version of this table listed S 75.1–88.8, M 62.4–73.7 and HD-S 74.3–78.5 mm from the earlier pod model, before the S and M packs moved into the pod (Craig 12:36 AM PT) and the bank cap (536 cm³ at S, HD-S and M). The current model (`bom/power_dist_study.py` `grown_pod()`, same numbers as `docs/electrical/CHARGING_DOCK.md` section C) gives **S 100.0 mm, M 80.4 mm, HD-S 74.2 mm** at the 536 cm³ bank. The S pod is 30.0 mm deeper than the 70 mm torso; the flush fit comes from **Craig's 1:40 AM PT decision to deepen the S torso shell by about 30 mm**, not from the bank cap (Craig 1:23 AM PT).

**S pod layout (Craig approved the 7.5 mm shift at 3:27 AM PT and the in-pod contents layout at 4:01 AM PT, d5278be; `docs/DECISIONS.md`).** The S pod keeps its envelope and the dock `POD_X` (S 138.0 mm), but its contents centroid sits **7.5 mm forward** of the envelope centre, **50.5 mm from the front face**, which puts the pack (450 g), the reserve bank and the second contactor (380 g) in the front half of the pod (`bom/power_dist_study.py` `POD_FWD_MM`). The S CoM is then +0.007 mm from the ankle axis (+0.0 mm rounded; ESTIMATE). The 125 A MEGA at the S pack terminals sits in that front half too.

The fuse boards' own depth (about 24 mm, coplanar) is well inside every pod depth above. S becomes 30.0 mm deeper than the 70 mm torso with the grown bank (M +0.1 mm, HD-S +1.1 mm margin); Craig decided the pod grows, and at S the flush fit comes from Craig's 1:40 AM PT decision to deepen the S torso shell by about 30 mm.

**Placement with the S/M pack in the rear pod (Jade's call for Craig's review).** Put the input board's bar feed studs (J_LEG_A, J_NLG_A, at the split) at the end nearest the pack, the GV200 and the 125 A MEGA, so the pack → MEGA → GV200 → input board path stays short (F0 MEGA at the pack terminals on S and M, Jade's call for Craig's review, DECISIONS 2:25 AM PT; only the short pack-terminal → F0 stub is then unfused). The fused branch leads from the output studs to the converters in the pelvis are then the longer runs, which is acceptable because each is behind its own fuse.

## 7. Jade's calls for Craig's review

1. Boards designed for **32 positions** (15 + 17), replacing the 30 in the approved pod text (logged).
2. Input board with **two separate bar sections** (leg, non-leg), as the controlled stop needs.
3. Group feeds by **copper bars** on landing bands; 13 mm circuit pours on both 4 oz outer layers.
4. Input-board feed studs toward the pack / GV200 on the sizes where the pack is in the rear pod.

## For the fabricator (not Craig's items)

- Heavy-copper PCB quote: 4 oz on both outer layers, two boards, 232.1 × 46.1 and 250.1 × 46.1 mm.
- Holder DC rating and contact resistance of the Keystone 3568 (TME lists 20 A, 500 V AC).
- Bus-bar stock 3 × 10 mm copper, drilled for the M4 studs; stud and nut hardware.
- Board-to-air thermal resistance inside the pod (bench).
