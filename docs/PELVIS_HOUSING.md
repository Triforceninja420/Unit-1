# PELVIS_HOUSING.md — the pelvis electronics bay (backlog item 39)

Status: design envelope by Jade (2026-12-10, about 4:05 AM PT; Craig approved closing this item at 3:45 AM PT, "conservative option, logged as Craig's call"). CAD: `cad/pelvis_bay.scad` (`openscad --hardwarnings -D 'variant="L"' -D 'part="assembly"' cad/pelvis_bay.scad`). **Nothing is built and nothing is measured.** Heights, deck positions, OVP, MEGA-holder and bus-bar boxes are ESTIMATES or guesses; the drawn pack sizes are the maker's.

## 1. What changed in this item

`cad/pelvis_bay.scad` drew the **4S3P Nexus flat** (93 × 71 × 72 mm) at L and HD while every other document (`docs/SYSTEMS_SPEC.md`, `bom/pelvis_packaging.py` `NEXUS_6S2P`) has the 6S pack. It now draws the **Nexus 6S2P P50B, 10 Ah, 139 × 72 × 48 mm, on end**:

- **72 mm across the bay (X), 48 mm deep (Y), 139 mm high (Z)**, against the −X wall. The first try (72 mm deep) cut into the approved hip relief at L ("hip relief cuts into the pack" assertion); at 48 mm deep the shell keeps 0.5 mm over the pack, which is the rule.
- **Decks beside the pack** at both sizes, as at S and M. The decks cannot sit on top: 5 + 139 + 2 + 22.9 mm is over the 145.0 mm bay.
- **Bay height unchanged:** 145.0 mm at L and HD (S and M 106.0 mm).
- **TinyBMS slot** at L and HD is **9.344 mm wide, spare 0.344 mm**: tight, and the TinyBMS cooling plate (12.4 mm) is not modelled. S slot 11.559 (spare 2.559), M 24.356 (spare 15.356).

## 2. What the bay holds, per size (from the CAD echoes)

| | S | M | L | HD |
| :--- | ---: | ---: | ---: | ---: |
| Inner width × depth × height (mm) | 85.8 × 70 × 106 | 98.6 × 80.5 × 106 | 111.5 × 91 × 145 | 111.5 × 91 × 145 |
| Pack | 6S1P in the rear pod | 6S1P in the rear pod | Nexus 6S2P on end, drawn | Nexus 6S2P on end, drawn |
| Torso height above the bay (mm) | 129.3 | 148.6 | 168.2 | 168.2 |
| Hip relief (X × Y, mm) | 1 × 0.58 | 7.31 × 2.66 | 10.46 × 7.32 | 0 × 0 |

HD-S and HD-M are **not drawn** in this file: their bay heights (123.1 and 145.0 mm) live in `sim/joint_stops.py` `EXTRA_SIZES`, and drawing them would change the joint-stop numbers that the tests pin. At S and M the pack's old footprint is left empty on purpose, so the decks and the TinyBMS do not move (the rule "contents are not moved").

## 3. What is still not in the bay

The Gigavac contactor and the five Blue Sea 5028 blocks live in the rear pod (`docs/CONTACTOR_FIT.md`). The hip-yaw interface and the bolt pattern to the hip blocks are not drawn. The pack strap plate is not drawn.

## 4. Open items

- **Craig's call (approved 3:45 AM PT, conservative):** pack drawn on end at L and HD with the 48 mm side deep; TinyBMS slot kept at 9.3 mm (tight) rather than growing the bay.
- **Needs Craig's OK:** none.
- **For the fabricator (never Craig):** the real TinyBMS and Nexus pack outlines and thickness tolerances, the strap plate, the heat-set bosses, and a fit check of the printed bay with real parts.
- **Parked (Craig, 4:05 AM PT, no design work yet):** hip flexion to 120° would cut the hip relief deeper and push the decks back 19.0, 23.5 and 14.0 mm at S, HD-S and M; at HD-M, L and HD the pack also conflicts (`docs/DECISIONS.md`, 4:05 AM PT entry).
