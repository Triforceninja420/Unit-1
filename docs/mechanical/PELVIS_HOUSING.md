# PELVIS_HOUSING.md — the pelvis electronics bay (backlog item 39)

Status: design envelope by Jade (2026-12-10, about 4:05 AM PT; Craig approved closing this item at 3:45 AM PT, "conservative option, logged as Craig's call"). CAD: `cad/pelvis_bay.scad` (`openscad --hardwarnings -D 'variant="L"' -D 'part="assembly"' cad/pelvis_bay.scad`). **Nothing is built and nothing is measured.** Heights, deck positions, OVP, MEGA-holder and bus-bar boxes are ESTIMATES or guesses; the drawn pack sizes are the maker's.

## 1. What changed in this item

`cad/pelvis_bay.scad` drew the **4S3P Nexus flat** (93 × 71 × 72 mm) at L and HD while every other document (`docs/overview/SYSTEMS_SPEC.md`, `bom/pelvis_packaging.py` `NEXUS_6S2P`) has the 6S pack. It now draws the **Nexus 6S2P P50B, 10 Ah, 139 × 72 × 48 mm, on end**:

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

HD-S and HD-M were **not drawn** in this file at 4:05 AM PT (their bay heights, 123.1 and 145.0 mm, live in `sim/joint_stops.py` `EXTRA_SIZES`). **Craig's 4:19 AM PT call adds them (section 5).** At S and M the pack's old footprint is left empty on purpose, so the decks and the TinyBMS do not move (the rule "contents are not moved").

## 3. What is still not in the bay

The Gigavac contactor and the five Blue Sea 5028 blocks live in the rear pod (`docs/electrical/CONTACTOR_FIT.md`). The hip-yaw interface and the bolt pattern to the hip blocks are not drawn. The pack strap plate is not drawn.

## 4. Open items

- **Craig's call (approved 3:45 AM PT, conservative):** pack drawn on end at L and HD with the 48 mm side deep; TinyBMS slot kept at 9.3 mm (tight) rather than growing the bay.
- **Needs Craig's OK:** none.
- **For the fabricator (never Craig):** the real TinyBMS and Nexus pack outlines and thickness tolerances, the strap plate, the heat-set bosses, and a fit check of the printed bay with real parts.
- **Parked (Craig, 4:05 AM PT, no design work yet):** hip flexion to 120° would cut the hip relief deeper and push the decks back 19.0, 23.5 and 14.0 mm at S, HD-S and M; at HD-M, L and HD the pack also conflicts (`docs/DECISIONS.md`, 4:05 AM PT entry).

## 5. Craig's calls of 4:19 AM PT: TinyBMS slot at L and HD, HD-S and HD-M drawn

**Slot at L and HD.** The gap between the two converter decks along X goes from 2.0 to **1.344 mm** at L and HD only. The outer bay, the pack, the 2 mm pack-to-deck gap and the 1 mm wall gaps do not move. The TinyBMS slot is now **10.000 mm, spare 1.000 mm** (was 9.344 / 0.344). Growing the bay instead was not used: its side walls are the hip width 0.191 H, which sets the shoulder pivots moved out for arm clearance (`sim/joint_stops.py`), and its outer side faces start the thigh strips of the hip relief.

**HD-S and HD-M drawn**, same rules as the other sizes (1 mm to the walls, 2 mm between contents, contents centred front-back, the shell keeps its wall + 0.5 mm from the hip relief to every content).

| | S | HD-S | M | HD-M | L | HD |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Inner width × depth × height (mm) | 85.8 × 70 × 106 | 92.3 × 75.3 × 123.1 | 98.6 × 80.5 × 106 | 105.1 × 85.8 × 145 | 111.5 × 91 × 145 | 111.5 × 91 × 145 |
| Pack in the bay | none (rear pod) | 6S1P build 67.65 × 46.1 × 73.15, about 450 g (ESTIMATE) | none (rear pod) | Nexus 6S2P on end 72 × 48 × 139 | Nexus 6S2P on end 72 × 48 × 139 | Nexus 6S2P on end 72 × 48 × 139 |
| Converter decks (12 converters) | two decks side by side beside the empty pack footprint | 2 × 2 × 3 stack, flat on the 12.1 mm side, on top of the pack | two decks side by side beside the empty pack footprint | one 12.1 mm column, 3 along Y × 4 levels, on end on the 33 mm side, 2 mm off the rear wall | two decks side by side beside the pack (X gap 1.344) | two decks side by side beside the pack (X gap 1.344) |
| TinyBMS slot / spare (mm) | 11.559 / 2.559 | 22.603 / 13.603 | 24.356 / 15.356 | 14.950 / 5.950 | 10.000 / 1.000 | 10.000 / 1.000 |
| Hip-relief keep, wall-less, ≥ 0.5 (pack / TinyBMS / decks) | – / 1.49 / 0.73 | 2.25 / 0.61 / on top | – / 0.71 / 2.00 | 2.50 / 1.03 / 1.49 | 7.12 / 2.24 / 7.40 | no relief |

**Why the deck layouts differ at HD-S and HD-M (smallest fits, Jade's call for Craig's review):**
- **HD-S:** two decks side by side beside the 67.65 mm pack would need 14.6 mm more width; one column of decks beside it would need 2.5 mm more; one layer of 6 × 2 on top of the pack fits in height (103.05 mm) but runs 2.35 mm over the TinyBMS slot in X. The 2 × 2 × 3 stack (33 × 22.9 mm footprint each, 12.1 mm high) stays over the pack: top at 120.45 mm against the 123.1 mm bay.
- **HD-M:** two decks side by side beside the 72 mm pack are 6.15 mm too wide (0.15 mm even with every X gap at 0); on top of the pack, 5 + 139 + 2 + 22.9 = 168.9 mm is over the 145.0 mm bay. One column of all 12 converters standing on the 33 mm side (3 along Y × 4 levels) fits: top at 143.0 mm, 2.0 mm under the bay top.
- Packs from `docs/DECISIONS.md`: HD-S 6S1P of 6 × P50B (Craig 11:43 PM PT); HD-M Nexus 6S2P on end (6S power entry). `docs/electrical/BMS_FIT_OPTIONS.md` and `bom/pelvis_packaging.py` still call HD-M a Nexus-flat proposal (another job).

**Joint stops:** no joint-stop limit changes. Note for the joint-stops job: `sim/joint_stops.py` `bay_contents()` does not read the pack at HD-S and puts the L, HD and HD-M decks on top of the pack (z 172), while the CAD has them beside the pack (L, HD) or in a column (HD-M). Its committed `relief_keep_mm` for L (0.52) and HD-M (0.51) is what a re-run gives as 2.24 and 1.03 already on main before this change; the hip-flexion limits do not depend on it.

**Mass:** no part added or removed; mass delta 0 g at every size.
