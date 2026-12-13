# CHANGES — frame CAD rev A → rev B (Unit-1 six-foot L)

Basis: rev A on main 1bd048c (PR #65) → rev B on main **1fd128a** (PR #72) + S31_stage.md (X8-90). Local only, Dec 12, 2026 (about 8:45 PM PT). All masses and costs are ESTIMATES.

| | Rev A | Rev B |
|---|---|---|
| Part designs / pieces | 27 / 67 | **31 / 73** |
| Mass as modelled | 17.77 kg (all solid) | **19.47 kg** (decks pocketed) |
| Mass after P1 pocketing (est.) | — (11.76 kg budget basis) | **≈ 15.64 kg** |
| Machining estimate | $13,625–27,275, 158.5 h | **$16,115–32,230, 190 h** |

## Added (girdle + neck roll, PR #72; S31 per S31_stage.md)
- **U1L-GR-EMT-01** girdle elevation mount, L/R: X8-90 rear face (8 × M4 PCD 97, D85 spigot), a deck base, and a top spine that carries the S31 spring tray. 0.46 kg model / 0.34 est. each.
- **U1L-GR-EYK-01** elevation output yoke, L/R: bolts to the S31 hub lower rim and carries the S32 RS03 on a vertical axis through the sim root. 0.19 / 0.14 kg.
- **U1L-GR-CLV-01** clavicle link, L/R: from the RS03 output to the shoulder-pitch RS03 (142.2 mm, sim). 0.42 / 0.32 kg.
- **U1L-NK-RLB-01** neck roll bracket (RS06 tilt output → RS00 roll, 50 mm above the tilt axis). 0.11 / 0.08 kg.
- **U1L-NK-HYB-01** head-yaw base (RS00 output → RS05 head yaw). 0.13 / 0.10 kg.
- New girdle + neck frame parts total **2.39 kg model / ≈1.79 kg est.**, which is **not in the 102.77 kg budget** (PR #72 didn't count clavicle or bracket structure).

## Removed
- **U1L-SC-STO-01** RS04 standoff ring (R4: the RS04 mounts straight on cheek B).

## Changed
- DK-HIP: 300 → 450 wide; hip yaw RS03 patterns; longerons at x ±45 / y ±110; modelled pockets (1.48 → 1.16 kg).
- DK-SHO: 180 → 260 deep; girdle and neck mount holes; longerons matched; modelled pockets (1.15 → 0.69 kg).
- BR-NCK: re-drawn as a single-ear RS06 clevis on the deck, tilt axis at sim neck height (0.35 → 0.43 kg).
- BR-SHR / BR-SRY / BR-HED: RS06 / RS05 patterns from the manuals; dowels.
- BR-HYR / BR-HRP / AK-PCR: dowel holes (H3).
- SC-CHA / SC-CHB: box-ear bolt holes. CHB gets the integral RS04 pad (0.31 → 0.35 kg).
- SC-BRG: bridge 15 → 10 mm (0.50 → 0.34 kg).
- SC-TBX: cheek ears + bottom flange (0.22 → 0.29 kg). SC-YKE: 72 × 74 bolted base, D24 bearing bores (0.13 → 0.16 kg).
- AK-HPT: moved to y −33, stiffer arm (0.12 → 0.17 kg). AK-LUG: outrigger to y 125 (0.08 → 0.12 kg).
- FP-PLT: D24 roll bearing bores, toe-servo and load-cell holes, moved lug holes. FP-XBK: D12 pitch stubs.
- BT-TRY: strap slots. BT-POD: hole pattern.
- Drawings now list "Resolved in rev B" instead of TBDs, and each part shows model and estimated pocketed mass.

## Not changed
- Tube-end fitting geometry (B1/B2/F1 adopted as-is), cranks, and hip bracket geometry (H1/H2 adopted as-is).

## Stiffness for human-pace walking (proposed, NOT applied in rev B geometry)
See `pkg/stiffness_estimates.json` and the report. These are proposals only.
