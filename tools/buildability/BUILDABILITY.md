# Unit-1 six-foot L: is it 100% buildable today?

Read-only audit, 2026-12-12 20:12:19 PST. Nothing committed, pushed, ordered or sent; no vendor contacted. Design evaluated: main 393191a (PR #74) plus the staged heel record, S63 conditional, S31 girdle and gap-fix changes, merged in a **local scratch repo** (/workspace/unit1_buildability/repo, HEAD 06d8d30, never pushed). Locked baseline: BASELINE.md. Recompute: `python3 buildability.py <repo_path>`; history: HISTORY.csv.

## Answer

**No. The robot is not 100% buildable from purchasable parts today.**

- **66.84 % buildable of applicable slots** (131 of 196 positions, excluding 10 n/a and 1 deferred).
- **63.29 % of all 207 positions** (131 of 207).
- Counted as NOT buildable, per Craig: partial/conditional slots (S30, S63 hand rails), custom placeholders, and any slot holding a custom sub-part (like the S31 spring).
- Counts by class (positions; slot map = 84 slot IDs, 207 positions): **a in stock 131 | b orderable with stated lead 0 | c custom placeholder 12 | d partial/conditional 3 | s stock part + custom sub-part 50 | n/a 10 | deferred 1.** Not buildable: 65.
- **Custom placeholders remaining: 12 positions in 9 slots as main parts (S21 2, S22 2, S60 2, S61 1, S62 1, S65 1, S66 1, S67 1, S77 1); plus 3 partial/conditional positions (S30 1, S63 hand rails 2); plus 50 positions in 11 slots whose stock main part carries a custom sub-part.** The slot map's own header says 13 custom placeholders (it counts S63's 2 hand rails and omits S77's lump).
- **Honesty on verification:** 28.57 % of applicable positions sit on slots I live-checked this evening (56 positions). The other stock slots are standard catalog parts whose supplier page I did not re-read (marked UNVERIFIED in the table); they are counted as buildable in the headline. Sensitivities: if slots with only a custom sub-part counted as buildable, 92.35 %; if all of S63 counted as not buildable, 65.82 %.
- No slot is class b: every live-checked stock part shows stock or a "ships in X weeks" line on an in-stock listing (e.g. RobStride at roboticscenter.ai: In stock, ships in 1–3 weeks). Ship times are in the Lead column.

## 1. Ranked blockers (most blocking first)

Ranking: can the robot stand or walk without it; then joints or functions lost; then units. "Stock substitute" = a full-match stock part at ANY weight (no lighter-wins limit); mass and cost are against the current placeholder or slotted part (ESTIMATE where the base is an estimate). Prices are retailer lists read tonight or the repo's estimates; they are not quotes.

| Rank | Slot(s) and item | Units | Function lost / stand or walk | Why it can't be bought | Stock substitute at any weight (full vs partial), penalty |
| ---: | :--- | ---: | :--- | :--- | :--- |
| 1 | **S61 safety board** (15 s watchdog, cut latch, K3 leg-contactor driver) | 1 | Power-up safety and the K3 leg-group contactor driver: legs cannot be powered, so **cannot stand or walk** | custom placeholder, no supplier ($150 est) | **None found.** No stock watchdog/latch/contactor-driver board matching the stated spec. |
| 2 | **S60 fuse / distribution boards** (2 heavy-copper boards for 8 MEGA branch fuses) | 2 | All 8 fused branches: **cannot stand or walk** | custom placeholder ($120 est each) | **Partial / form change:** Blue Sea 5191 MRBF terminal fuse block, 58 V DC, 30–300 A, in stock at retailers, plus stock MEGA 58 V holders (already slotted). It meets the 58 V rating but is a per-fuse block, not a 2-board distribution; mass/cost delta not computed (needs a design change). |
| 3 | **S62 bus bar** (54.6 V class) | 1 | Battery distribution: **cannot stand or walk** | custom placeholder; stock bars found are rated 48 V | **Partial:** Blue Sea PowerBar MaxiBus 250 A, in stock (retailer shows 10), rated 48 V DC: 6.6 V (12 %) below the 54.6 V bus. Mass not read. |
| 4 | **S77 distribution lump** (bus links, terminals) | 1 | Links between pack, contactors and boards: **cannot stand or walk** | slot-map ESTIMATE lump ($300), no part list, ratings TBD | **None found** (no spec to match; generic copper links/lugs are commodity but unspecified). |
| 5 | **S52 pack hardware** (holders, nickel, enclosure for 13S6P, 78 x P50B) | 1 | Battery pack assembly: **no power, cannot stand or walk** | stock cells (progressiverc.com $9.99, flag available) but the pack hardware is a custom lump ($150 est) | **Partial:** 21700 cell holders and nickel strip are stock commodity (not searched); the enclosure is custom. |
| 6 | **S05 ankle-pitch transmission parts** (120 mm 7075 crank, heel post, lug bracket) | 2 sets | Ankle pitch drive, 2 joints: **cannot stand or walk** | machined custom parts, not a catalog item ($150 est each) | **None found** (a machined link set). |
| 7 | **S06 ankle-roll transmission parts** (54 mm crank, lateral lug, standoff) | 2 sets | Ankle roll drive, 2 joints: **cannot stand or walk** | machined custom parts ($100 est each) | **None found.** |
| 8 | **S67 regen brake clamp** (trip below 60 V, 0.3 kg) | 1 | Leg braking peaks 3.2–4.2 kW (regen spec): without a clamp, **walking is unsafe**; standing is fine | custom placeholder ($60 est) | **Partial / unverified fit:** Akrodyn BC-18000-90-0R400 brake chopper, 10–90 VDC, 6 kW, CHF 279 ex VAT, listed as a standard module in stock; needs an external braking resistor; threshold setting (<56 V needed), mass and resistor not read. |
| 9 | **S65 charge-path over-voltage cut-off** (58 V class) | 1 | Charging protection: can stand and walk on a charged pack, **cannot be charged safely** | custom placeholder ($40 est) | **None found** at 58 V. Nearest: PN Labs Protect 5–30 V (the slot's own 4 converter-output units): 28 V short. |
| 10 | **S30 torso roll actuator** (AK80-64) | 1 | 1 joint (torso roll). Stands and walks; the driver is out of range at full charge | partial match: CubeMars page gives 48 V operating, repo records a 52 V driver maximum vs 54.6 V full charge; regen spec: no firmware limit fixes it | **Full match:** RobStride RS04 (120 / 40 N·m peak/cont vs need 62.2 / 36.7, 15–60 V, 1.42 kg), in stock at roboticscenter.ai ($330, ships 1–3 weeks). Penalty **+0.57 kg**, cost **−$659.90** vs the $989.90 AK80-64 (ESTIMATE). Thin continuous margin (1.09x). Heavier full match: MyActuator X12-320 (320 / 85 N·m, 20–70 V, 2.37 kg): +1.52 kg. |
| 11 | **S04 stage-1 knee assist springs** (110.9 N·m class at stance flexion) | 2 | Knee assist; effect on standing not stated in the repo | no part identified in the repo ("part for the fabricator"); I did not find a catalog part at this torque | **None found** (not searched beyond the repo). |
| 12 | **S63 hand-rail converters** (12 V, 54 A = 648 W each, 2.16 kg est) | 2 | Power to all 40 hand servos: both hands dead. **Stands and walks** | conditional: QBE4120N060N76 + custom carrier is a partial match (OVP about 15 V vs 14 V servo max, no trim pin, no remote sense, negative-logic enable, sealed-pod cooling unproven, bench test pending) | **Full match:** Mean Well SD-1000L-12, 12 V 60 A 720 W, 19–72 VDC in, 295 x 127 x 41 mm, **1.94 kg** (Mean Well spec PDF), isolated, remote sense and ON/OFF, fan-cooled. In stock now: TRC Electronics 4 (more in about 1 week), meanwellmexico 24, Feldmann EUR 294.91 (1–3 days), a US stocking distributor $302.10. Penalty: **−0.22 kg each** (1.94 vs 2.16), about **$302 each** (the placeholder is unpriced). Shortfalls: input minimum 19 V vs the legacy 18 V figure (n/a on 13S); bulk 1.54 L and a fan in a sealed pod (cooling untested, as with the QBE). |
| 13 | **S12–S19 hand tendon linkages, drums, palm parts** | 2 hands | Finger motion: 40 hand joints | custom ($100 est per hand); servos are stock (babsco: in stock, ships within 1 business day) | **None found** (a mechanism, not a catalog part). |
| 14 | **S21 / S22 wrist actuators** (peak 5.95 / cont 1.99 N·m, 62.7 rpm) | 4 | 4 wrist joints. Stands and walks | custom placeholder; no stock part at or under 0.191 kg meets both figures | **Full match:** RobStride **RS00**, 14 / 5 N·m, 315 rpm, 24–60 V, 0.310 kg, 57 x 57 x 51 mm (Seeed), in stock at roboticscenter.ai ($198, ships 1–3 weeks). Penalty **+0.099 kg each = +0.396 kg** vs the 0.211 kg placeholder (ESTIMATE); **−$25.80 each** at $198 vs $223.80 est; envelope 11 mm wider and 7 mm deeper than RS05 class (fit unchecked). Also full: RS06 (36 / 11 N·m, 0.621 kg). Partial: RS05 (5.5 / 1.8: 0.45 / 0.19 N·m short), RobStride EduLite 05 (6 / 1.8, 0.242 kg: 0.19 N·m short continuous). |
| 15 | **S27 jaw linkage** | 1 | Jaw motion, 1 joint | custom ($30 est); RS05 is stock | **None found.** |
| 16 | **S66 reserve bank** (54.6 V class, about 2.05 F, 1.5 kJ usable 54.6→39 V, 0.6 kg) | 1 | Controlled lowering on power loss. Stands and walks | custom placeholder ($150 est) | **Partial:** Eaton XLR-48R6167-R, 48 V 166 F module, listed in stock at resellers (3 to 534 pcs, about $2,714): rated 48 V, 6.6 V (12 %) under the bus, and far heavier/dearer than the 2 F need. |
| 17 | **S31 gravity-assist spring kit** (8.1 N/mm, 88 N initial tension, 0.18 kg each) | 2 | Assist only: nothing lost. Stands and walks | custom ($30 est each); the X8-90 itself is a clearance-stock part (marutsu.co.jp: 2 in stock, exactly the 2 needed) | **None found** (catalog springs not searched). Omitting the kit is possible: the X8-90 holds the arm without it (9.5 N·m vs 25 N·m rated, 2.6x), saving **0.36 kg and $60** at the cost of the assist (continuous load and heating rise; ESTIMATE, not simulated). If the X8-90 is lost: RS04 at 1:1 (120 / 40 N·m vs need 79.5 / 15.9) is a full stock match at +0.57 kg each. |

Adopting the four substitutes that are full stock matches (wrist RS00 x4, converter SD-1000L-12 x2, torso RS04, and the S31 spring omitted): net about **+0.17 kg** and about **−$219** (ESTIMATES, mixed list prices and repo estimates; the S63 placeholders were unpriced).

## 2. Parts needed for full buildability (a spec list, not an order)

**17 line items, 27 units.** One line per custom placeholder, partial match, conditional slot or custom sub-part. Specs are as the repo states. No vendor was contacted.

| # | Slots | Units | Spec the part must meet (repo) | Nearest stock near-miss and its shortfall |
| ---: | :--- | ---: | :--- | :--- |
| 1 | S21, S22 | 4 | Actuator, peak >= 5.95 / cont >= 1.99 N·m, >= 62.7 rpm, 54.6 V bus, RS05-class envelope 46 x 46 x 44 mm, 0.211 kg (ESTIMATE) | RS05: 0.45 N·m peak and 0.19 N·m continuous short. EduLite 05 (6 / 1.8, 0.242 kg): 0.19 N·m short continuous. AKE40-6 (5.5 / 1.8, 24 V): short peak and voltage. Full match exists at higher mass: RS00 0.310 kg |
| 2 | S31 spring | 2 | Extension spring 8.1 N/mm, 88 N initial tension, crank pin R48.7, anchor 89.1, stops -5 / +30 deg, 0.18 kg each | none found |
| 3 | S63 hand rails | 2 | 12 V, 54 A (648 W) each, input down to the pack minimum and up to 54.6 V, output no higher than the 14 V servo max, 2.16 kg (ESTIMATE) | QBE4120N060N76 (12 V 60 A): OVP about 15 V (1 V over), no trim, no remote sense, negative-logic enable, custom carrier, cooling unproven. Victron Orion-Tr 48/12-30: 30 A (56 % short). Mean Well SD-350C-12: 27.5 A. Full match: SD-1000L-12 |
| 4 | S30 | 1 | Peak >= 62.2 / cont >= 36.7 N·m, 9.5 rpm, takes 54.6 V full charge and regen below 56 V | AK80-64: 120 / 48 N·m but 48 V operating / 52 V driver max: 2.6 V short at full charge. Full match: RS04 |
| 5 | S60 | 2 | Heavy-copper fuse/distribution boards for 8 MEGA 58 V branch fuses and holders, 54.6 V class, ratings TBD | Blue Sea 5191 MRBF block (58 V, 30–300 A): rating OK, wrong form (per-fuse block) |
| 6 | S61 | 1 | Safety board: 15 s watchdog, cut latch, K3 driver | none found |
| 7 | S62 | 1 | Bus bar rated above 54.6 V | Blue Sea MaxiBus 250 A: 48 V rating, 6.6 V short |
| 8 | S65 | 1 | Charge-path over-voltage cut-off, 58 V class | PN Labs Protect: 30 V max, 28 V short |
| 9 | S66 | 1 | Reserve bank: 54.6 V class, about 2.05 F, 1.5 kJ usable from 54.6 to 39 V, 0.6 kg | Eaton XLR-48R6167-R: 48 V, 6.6 V short, 166 F (mass not read) |
| 10 | S67 | 1 | Regen clamp tripping below the 60 V actuator maximum (under 56 V per the regen spec), 0.3 kg, leg regen peaks 3.2–4.2 kW | Akrodyn BC-18000-90-0R400 (10–90 VDC, 6 kW): rating fits, threshold, mass and resistor unverified |
| 11 | S77 | 1 | Distribution links and terminals, 54.6 V class, ratings TBD ($300 lump) | none found (no spec) |
| 12 | S52 | 1 | 13S6P pack hardware: holders, nickel, enclosure for 78 x P50B | commodity holders and strip; enclosure custom |
| 13 | S05 | 2 sets | 120 mm 7075 crank, heel post, lug bracket | none found |
| 14 | S06 | 2 sets | 54 mm 7075 crank, lateral lug bracket, actuator standoff | none found |
| 15 | S12–S19 | 2 hands | Hand tendon linkages, drums, palm parts for 20 joints per hand | none found |
| 16 | S27 | 1 | Jaw linkage | none found |
| 17 | S04 | 2 | Stage-1 knee assist spring, 110.9 N·m class at stance flexion (1.15 N·m x k^4, ESTIMATE) | none found (no part identified in the repo) |

## 3. Timeline to 100%

Letters here follow Craig's 8:02 PM scheme: (a) stock part exists now at any weight, clears when a pick is made; (b) orderable with a stated lead; (c) announced product with a date; (d) no stock path, custom fabrication. Procurement and order timing are for the fabricator; times below are weeks from an order, not a promise. **Lead times marked ESTIMATE are typical shop figures, not read from any page.** Restock cycles: none published on any page I read.

| Order cleared | Item | Path | Evidence / lead | Earliest clear |
| ---: | :--- | :---: | :--- | :--- |
| 1 | S63 hand rails (SD-1000L-12 x2) | (a) | In stock at TRC (4), meanwellmexico (24), Feldmann (1–3 days delivery, EU), a US stockist; TRC: larger quantities as short as 1 week | days after a pick; needs the cooling check in the pod |
| 1 | S21 / S22 wrists (RS00 x4) | (a) | roboticscenter.ai: In stock, ships in 1–3 weeks ($198); seeedstudio.com lists RS00 (stock not visible) | 1–3 weeks after order |
| 1 | S30 torso roll (RS04 x1) | (a) | roboticscenter.ai: In stock, ships in 1–3 weeks ($330) | 1–3 weeks |
| 1 | S31 spring: omit, or RS04 fallback if the X8-90 is gone | (a) | omission needs no part; X8-90 clearance stock is 2 pieces at marutsu.co.jp, ships 2026/12/14 | at the pick |
| 2 | S67 regen clamp | (a) if the Akrodyn module fits, else (d) | Akrodyn page: standard modules in stock; threshold/mass unverified. Custom fallback ESTIMATE 1–2 weeks | days to 2 weeks (unverified) |
| 2 | S60 / S62 via Blue Sea blocks and bar | (a) with a design change, else (d) | Blue Sea 5191 (58 V) and MaxiBus in stock at retailers (MaxiBus: 'In Stock (10)', 'dispatches in 2 days'); but 48 V bar rating | 1–2 weeks after the design change; ESTIMATE |
| 3 | S52 pack hardware, S77 links, S65 charge OVC, S66 bank | (d) | custom; ESTIMATE 1–3 weeks each (copper, PCB, assembly) | 1–3 weeks after a drawing (ESTIMATE) |
| 3 | S05 / S06 transmission parts, S27 jaw linkage, S12–S19 hand linkages | (d) | machining ESTIMATE 2–4 weeks | 2–4 weeks after drawings (ESTIMATE) |
| 3 | S04 knee assist springs, S31 spring (if kept) | (d) | spring maker ESTIMATE 2–4 weeks; the S04 spring has no part identified | 2–4 weeks after a spec (ESTIMATE) |
| 4 | S61 safety board | (d) | needs design and validation, not only fabrication; no date can be estimated honestly | open-ended; ESTIMATE 2–4 weeks fab after a design |

Announced or upcoming products read in the 2026-12-12 7:50 AM PT parts watch (/workspace/unit1_parts_watch/log.md, sources cited there): ROBOTIS DYNAMIXEL-Q QC050 (8.0 N·m max / 2.5 cont, 250 g, 240 rpm, 48 V only), preview, "expected Q1 2027" (no day; would meet the wrist peak and continuous figures on paper but it is 250 g, 48 V only); CubeMars AKE60-15, 49 N·m, 260 g, "coming soon" with no date; Silica Q-9, prototypes to customers Dec 2026, production Jan 2027, 27 N·m, mass and price not published; Unitree IM6014 (34.4 N·m, 535 g) no date seen. None is needed: RS00 clears the wrist today.

**Realistic range (ESTIMATE, conditional on the fabricator ordering at the start of the week of Dec 14, 2026):** the stock items (wrists, torso roll, converters) can be in hand about Dec 21, 2026 to Jan 4, 2027 (1–3 weeks shipping). The custom items (machined links, linkages, springs, boards, pack hardware) add about 2–4 weeks after drawings exist, so roughly **Jan 4 to Feb 1, 2027 for everything except the safety board**, which is open-ended until it is designed. 100% buildable on the "parts exist" definition needs a pick on every line above; the S63 bench cooling test and the thin RS04 torso margin are physical checks that no page can date.

## 4. Summary counts

| Class | Positions | Slot IDs |
| :--- | ---: | :--- |
| a in stock now | 131 | 58 slot IDs with at least one position in class a (56 entirely a; S63 and S65 are split) |
| b orderable with a stated lead | 0 | none |
| c custom placeholder (main part) | 12 | S21, S22, S60, S61, S62, S65 (1 of 7), S66, S67, S77 |
| d partial / conditional | 3 | S30 (1), S63 hand rails (2 of 12) |
| s stock part + custom sub-part | 50 | S04, S05, S06, S12–S19, S27, S31, S52 |
| n/a | 10 | S63 (8 of 12), S65 (2 of 7); S44 and S45 count 0 |
| deferred | 1 | S75 |
| **Total** | 207 | 84 slot IDs |

Applicable = 196. Buildable = 131. **66.84 % of applicable, 63.29 % of 207.**

## 5. Top lead-time items (stated lead times only; custom lead times are ESTIMATES above)

1. QBE4120N060N76 (S63 conditional path): factory lead time 4–6 weeks on one aggregator listing, 117 in stock on another (reseller data, unverified).
2. RobStride RS00 / RS03 / RS04 / RS06: ships in 1–3 weeks (roboticscenter.ai).
3. RobStride RS05: typical delivery 9–15 business days (robotopian.com).
4. ZED Mini: 1–2 weeks for 1+ units, dispatched within 5–6 business days (stereolabs.com).
5. X8-90 (S31): 2 pieces in stock, ship 2026/12/14 from marutsu.co.jp (clearance, JPY 158,000 ex tax each); no US listing found.
6. Mean Well SD-1000L-12 larger quantities: as short as 1 week (TRC Electronics).
7. Everything else live-checked shows in stock or no stated lead.

## 6. Live checks this run (2026-12-12 evening PT)

- Shopify availability flag true (no quantity shown): torquemicro.com X15-450 (all 4 variants, $1,515), EC-A13720 ($2,370), X12-320 ($1,090), AK80-64 ($889.90 / $989.90); robotopian.com RS05 ($110); skpang.co.uk 3.3 V CAN board (**now available; the slot map had it out of stock**; the 5 V board is also available, the CAN-FD board is not); progressiverc.com P50B ($9.99).
- roboticscenter.ai in stock, ships 1–3 weeks: RS00 $198, RS03 $306, RS04 $330, RS05 $180, RS06 $312.
- sparkfun.com in stock: Teensy 4.1 ($31.50), Jetson Orin Nano Super kit. stereolabs.com ZED Mini in stock. docanpower.com JK BMS in stock. dc-components.com Gigavac GV200MAB-1: 58 in stock. shop.babsco.com STS3215-C018 in stock.
- marutsu.co.jp X8-90: 2 in stock (clearance, limited), ships 2026/12/14.
- Not live-readable: seeedstudio.com and artilrobotics.com show specs but no stock (Artil: "stock in Ecuador or import, confirmed on proforma"). Not re-checked: all items marked UNVERIFIED below.
- Not slots, not counted: the frame (carbon tubes, 7075 fittings), covers and carbon-foam shell, and fasteners. The slot map says they are unpriced and not in its total. They are custom fabricated or commodity stock; a "100% from parts you can buy" build also needs them made (frame, shell: custom). I did not audit them.
- Combined-design notes: the S31 row in the slot map still says "pending Craig's OK" (Craig approved it later). The S63 row still lists 4 filled stock positions in its status cell but its note and priced list make the 2 hand rails custom; I counted 2 stock (DDR-120C-12, D36V28F6), 2 conditional, 8 n/a.

## 7. Full slot table (84 slot IDs, 207 positions)

| ID | Slot | Side | Pos | Class | Part | Evidence | Lead | Check |
| :--- | :--- | :--- | ---: | :--- | :--- | :--- | :--- | :--- |
| S01 | Hip pitch | L/R | 2 | a | MyActuator RMD-X15-450 | torquemicro.com $1,515, Shopify availability flag true (all 4 variants); qty not shown | not stated | live-checked |
| S02 | Hip roll | L/R | 2 | a | MyActuator RMD-X15-450 | torquemicro.com $1,515, availability flag true; qty not shown | not stated | live-checked |
| S03 | Hip yaw | L/R | 2 | a | RobStride RS03 | roboticscenter.ai: In stock, ships in 1–3 weeks ($306); artilrobotics.com lists it but gives no stock/lead (confirmed on proforma); seeedstudio listing (stock not visible) | 1–3 weeks (roboticscenter.ai) | live-checked |
| S04 | Knee | L/R | 2 | s | Encos EC-A13720-P1-11.4 + stage-1 knee assist spring 110.9 N·m class | Actuator: torquemicro.com $2,370, availability flag true. Spring: no part identified in the repo ('part for the fabricator'), not searched | actuator not stated; spring unknown | live-checked |
| S05 | Ankle pitch | L/R | 2 | s | MyActuator RMD-X15-450 + custom 7075 crank / heel post / lug bracket | torquemicro.com availability flag true; machined parts are custom ($150 est each) | machined parts: ESTIMATE 2–4 weeks | live-checked |
| S06 | Ankle roll | L/R | 2 | s | RobStride RS04 + custom 7075 crank / lateral lug / standoff | roboticscenter.ai: In stock, ships in 1–3 weeks ($330, 1.42 kg); openelab.com listing; machined parts custom ($100 est each) | actuator 1–3 weeks (roboticscenter.ai); machined parts ESTIMATE 2–4 weeks | live-checked |
| S07 | Shoulder pitch | L/R | 2 | a | RobStride RS03 | roboticscenter.ai: In stock, ships in 1–3 weeks ($306) | 1–3 weeks | live-checked |
| S08 | Shoulder roll | L/R | 2 | a | RobStride RS06 | roboticscenter.ai: In stock, ships in 1–3 weeks ($312) | 1–3 weeks | live-checked |
| S09 | Shoulder yaw | L/R | 2 | a | RobStride RS05 | robotopian.com $110 availability flag true, typical delivery 9–15 business days; roboticscenter.ai In stock $180 | 9–15 business days (robotopian.com) | live-checked |
| S10 | Elbow | L/R | 2 | a | RobStride RS03 | roboticscenter.ai: In stock, ships in 1–3 weeks ($306) | 1–3 weeks | live-checked |
| S11 | Toes (big toe + 4), tendon drive, one servo each | L/R | 10 | a | RobStride RS05 x10 (toes) | robotopian.com availability flag true (qty not shown; 10 units for this slot, 18 RS05 in the build); roboticscenter.ai In stock | 9–15 business days (robotopian.com) | live-checked |
| S12 | Long-finger MCP flexion, power-flexor class, tendon | L/R | 8 | s | Feetech STS3215-C018 + custom hand tendon linkages/drums/palm parts | shop.babsco.com: In stock at BABSCO Elkhart, ships within 1 business day; hand linkages are custom ($100 est per hand) | servos in stock; linkages ESTIMATE 2–4 weeks | live-checked |
| S13 | Long-finger PIP flexion, tendon | L/R | 8 | s | Feetech STS3215-C018 + hand linkages (see S12) | babsco in stock |  | live-checked |
| S14 | Long-finger DIP flexion, tendon | L/R | 8 | s | Feetech STS3215-C018 + hand linkages (see S12) | babsco in stock |  | live-checked |
| S15 | Finger splay (index, middle, ring, little), tendon | L/R | 8 | s | Feetech STS3215-C018 (finger splay) + hand linkages | babsco in stock |  | live-checked |
| S16 | Thumb CMC flexion, tendon | L/R | 2 | s | Feetech STS3215-C018 + hand linkages | babsco in stock |  | live-checked |
| S17 | Thumb opposition (STS3215 on 10 mm drum), tendon | L/R | 2 | s | Feetech STS3215-C018 + hand linkages | babsco in stock |  | live-checked |
| S18 | Thumb MCP flexion, tendon | L/R | 2 | s | Feetech STS3215-C018 + hand linkages | babsco in stock |  | live-checked |
| S19 | Thumb IP flexion, tendon | L/R | 2 | s | Feetech STS3215-C018 + hand linkages | babsco in stock |  | live-checked |
| S20 | Forearm roll | L/R | 2 | a | RobStride RS05 (forearm roll, back to stock per Craig) | robotopian.com availability flag true; roboticscenter.ai In stock | 9–15 business days | live-checked |
| S21 | Wrist flexion (1.5:1 stage at L) | L/R | 2 | c | custom actuator placeholder, RS05 class, 5.95 / 1.99 N·m (wrist flexion) | no full stock match at the lighter-wins limit; RS00 (stock) covers it at 0.310 kg (see Parts list) | custom: ESTIMATE 4–8 weeks (no supplier named) | live-checked |
| S22 | Wrist deviation | L/R | 2 | c | custom actuator placeholder, RS05 class, 5.95 / 1.99 N·m (wrist deviation) | as S21 | custom: ESTIMATE 4–8 weeks | live-checked |
| S23 | Neck tilt | centre | 1 | a | RobStride RS06 (neck tilt) | roboticscenter.ai: In stock, ships in 1–3 weeks ($312) | 1–3 weeks | live-checked |
| S24 | Head yaw | centre | 1 | a | RobStride RS05 (head yaw) | robotopian.com availability flag true; roboticscenter.ai In stock | 9–15 business days | live-checked |
| S25 | Neck side bend (roll) | centre | 1 | a | RobStride RS00 (neck roll) | roboticscenter.ai: In stock, ships in 1–3 weeks ($198); seeedstudio.com listing (stock not visible) | 1–3 weeks | live-checked |
| S26 | Eye gaze (horizontal) | L/R | 2 | a | Feetech STS3032-C001 x2 | slot-map source shop.babsco.com; same shop shows STS3215 in stock; STS3032 page not read |  | UNVERIFIED |
| S27 | Jaw | centre | 1 | s | RobStride RS05 (jaw) + custom jaw linkage | RS05 in stock (robotopian.com / roboticscenter.ai); jaw linkage custom ($30 est) | linkage ESTIMATE 1–3 weeks | live-checked |
| S28 | Waist joint (waist yaw, spine rotation) | centre | 1 | a | RobStride RS03 (waist yaw) | roboticscenter.ai: In stock, ships in 1–3 weeks ($306) | 1–3 weeks | live-checked |
| S29 | Spine / torso pitch | centre | 1 | a | MyActuator RMD-X12-320 | torquemicro.com $1,090, availability flag true | not stated | live-checked |
| S30 | Torso roll | centre | 1 | d | CubeMars AK80-64 (torso roll) | torquemicro.com availability flag true ($889.90 / $989.90 with driver) and store.cubemars.com; but the cubemars listing gives operating voltage 48 V and the repo records a 52 V driver maximum against the 54.6 V full-charge bus; regen spec: no firmware limit can protect it. Partial match (voltage). | not stated | live-checked |
| S31 | Shoulder girdle elevation | L/R | 2 | s | MyActuator RMD-X8-P18-90-C-N (stock) + custom gravity spring kit | marutsu.co.jp clearance sale: 2 in stock (as of 2026/12/13 12:58 JST = Dec 12 7:58 PM PT), ship date 2026/12/14, JPY 158,000 ex tax each ('在庫限り', stock limited); no US listing found; spring kit is custom (0.18 kg, $30 est each) | ships 2026/12/14 (marutsu.co.jp); spring ESTIMATE 2–4 weeks | live-checked |
| S32 | Shoulder girdle protraction | L/R | 2 | a | RobStride RS03 | roboticscenter.ai: In stock, ships in 1–3 weeks ($306) | 1–3 weeks | live-checked |
| S33 | Knee stage-2 release push actuator | L/R | 2 | a | RobStride RS05 x2 | robotopian.com availability flag true; roboticscenter.ai In stock | 9–15 business days | live-checked |
| S34 | Brow vision camera | centre | 1 | a | Arducam B0179 IMX219 175° | robotshop.com listing exists; stock not visible in fetched text |  | UNVERIFIED |
| S35 | Stereo eye cameras | L/R | 2 | a | Stereolabs ZED Mini | stereolabs.com: 'In stock and shipping now' $399; lead table 1–2 weeks (1+ units), dispatched within 5–6 business days | 1–2 weeks (stereolabs.com) | live-checked |
| S36 | IMU (9-DoF, fused, I2C) | centre | 1 | a | Adafruit BNO085 (4754) | adafruit.com per slot map; not live-checked |  | UNVERIFIED |
| S37 | Fingertip + palm-heel pad sensors | L/R | 12 | a | Bosch BMP585 x12 | digikey/mouser per slot map; not live-checked |  | UNVERIFIED |
| S38 | Palm sensor hub | L/R | 2 | a | Seeed XIAO ESP32S3 x2 | tme.eu per slot map; not live-checked |  | UNVERIFIED |
| S39 | Dock IR receivers | L/R | 2 | a | Adafruit TSOP38238 x2 | adafruit.com per slot map; not live-checked (commodity) |  | UNVERIFIED |
| S40 | Torso-skin and pod back-face temperature sensors | centre | 2 | a | Adafruit TMP117 x2 | adafruit.com per slot map; not live-checked |  | UNVERIFIED |
| S41 | BMS current sensor | centre | 1 | a | JK PB2A16S20P integrated sensing (no separate part) | part of S53 (in stock) |  | live-checked |
| S42 | Main-feed current sensor | centre | 1 | a | Adafruit INA228 + 500 A-class shunt | adafruit.com per slot map; shunt is generic, unpriced; not live-checked |  | UNVERIFIED |
| S43 | Knee stage-2 seat sensor | L/R | 2 | a | TI DRV5032 x2 + keeper magnets | digikey per slot map; magnets commodity; not live-checked |  | UNVERIFIED |
| S44 | Joint position encoders | — | 0 | na x0 | n/a (integrated encoders) | slot map |  | live-checked |
| S45 | Foot contact / force sensors | L/R | 0 | na x0 | n/a (not in design) | slot map |  | live-checked |
| S46 | Binaural microphones (one per ear) | L/R | 2 | a | Adafruit SPH0645LM4H x2 | adafruit.com per slot map; not live-checked |  | UNVERIFIED |
| S47 | Motion controller | centre | 1 | a | Espressif ESP32-S3-DevKitC-1-N8R8 | viridisflame.com per slot map; not live-checked (widely stocked board) |  | UNVERIFIED |
| S47a | Real-time CAN node boards (10 buses: 3 + 3 + 2 + 2) | centre | 4 | a | PJRC Teensy 4.1 x4 | sparkfun.com: In stock, $31.50 | in stock | live-checked |
| S48 | Onboard SBC | centre | 1 | a | NVIDIA Jetson Orin Nano Super Dev Kit | sparkfun.com: In stock (page notes high demand, occasional sellouts) | in stock | live-checked |
| S48a | SBC storage | centre | 1 | a | TEAMGROUP MP33 256GB | newegg.com listing exists; stock not visible in fetched text |  | UNVERIFIED |
| S49 | Isolated CAN transceiver (one per bus) | centre | 10 | a | SK Pang isolated CAN breakout 3.3 V x10 | skpang.co.uk: Shopify availability flag TRUE now (ISO-CAN-BRK-3V3, £37.80 inc VAT / $31.50 ex VAT list); the slot map had read it out of stock earlier; quantity not shown, 10 needed | not stated | live-checked |
| S50 | Half-duplex servo bus buffer | centre | 1 | a | TI SN74LVC2G241DCUR + 3x Waveshare Bus Servo Adapter (A) | ti.com / openelab per slot map; not live-checked |  | UNVERIFIED |
| S51 | Hand node | L/R | 2 | a | Seeed XIAO ESP32S3 x2 | tme.eu per slot map; not live-checked |  | UNVERIFIED |
| S52 | Battery pack | centre | 1 | s | Molicel P50B x78 (13S6P) + custom pack hardware lump (holders, nickel, enclosure) | progressiverc.com P50B $9.99 availability flag true (qty for 78 not shown); pack hardware lump is custom ($150 est) | hardware ESTIMATE 1–3 weeks | live-checked |
| S53 | BMS | centre | 1 | a | JK PB2A16S20P-V19 BMS | docanpower.com: 'USA stock', Qty: In Stock | in stock | live-checked |
| S54 | Main contactor K1 + coil driver | centre | 1 | a | Gigavac GV200MAB-1 | dc-components.com: 58 in stock | in stock | live-checked |
| S55 | Second main contactor in series | centre | 1 | a | Gigavac GV200MAB-1 | dc-components.com: 58 in stock | in stock | live-checked |
| S56 | Group contactors K2 (non-leg), K3 (leg) | centre | 2 | a | TE Kilovac EV100AAANA x2 | newark.com per slot map; te.com page exists; stock not visible |  | UNVERIFIED |
| S57 | E-stop switch | centre | 1 | a | 22 mm latching E-stop | commodity; not live-checked |  | UNVERIFIED |
| S58 | Service disconnect | centre | 1 | a | ABB DC switch 1000 V 32 A 3-pole | ledandsolar.co.uk (UK) per slot map; not live-checked |  | UNVERIFIED |
| S59 | Main fuse + holder | centre | 1 | a | Littelfuse MEGA 58 V 150 A + holder 02981001ZXT | littelfuse.com product page exists (0298150 series); retailer stock not read; holder listing 32 VDC (verify) |  | UNVERIFIED |
| S60 | Fuse / distribution boards (input, output) + branch fus | centre | 2 | c | custom heavy-copper fuse / distribution boards x2 (+ 8 stock MEGA fuses and holders) | custom ($120 est each); stock fuse blocks exist (Blue Sea 5191 MRBF 58 V DC) | custom: ESTIMATE 1–3 weeks (PCB/copper fab) | live-checked |
| S61 | Safety board (watchdog, cut latch, K3 driver) | centre | 1 | c | custom safety board (15 s watchdog, cut latch, K3 driver) | no stock equivalent found; custom ($150 est) | custom: ESTIMATE 2–4 weeks design + fab | live-checked |
| S62 | Battery distribution bus bar | centre | 1 | c | custom tinned-copper bus bar, 54.6 V class | stock bars found are rated 48 V DC (Blue Sea PowerBar MaxiBus 250 A in stock at retailers) | custom: ESTIMATE 1–2 weeks (machined bar) | live-checked |
| S63 | Branch DC-DC converters | centre | 12 | a x2, d x2, na x8 | 2x hand-rail 12 V 54 A converter (conditional QBE4120N060N76 + custom carrier) ; Mean Well DDR-120C-12 ; Pololu D36V28F6 | QBE4120N060N76: aggregator listings show 117 in stock / 1,196 pcs, factory lead time 4–6 weeks (chipsfind, xilinx-components; reseller data, unverified), partial match (OVP ~15 V vs 14 V, no trim/sense, carrier custom, cooling untested). DDR-120C-12, D36V28F6: not live-checked (pololu.com page exists; D36V28F6 input max 50 V, used from 12 V) | QBE factory lead 4–6 weeks (aggregator); carrier ESTIMATE 2–4 weeks | UNVERIFIED |
| S64 | Logic 5 V converter | centre | 1 | a | Mean Well DDR-15L-5 | digikey per slot map; not live-checked |  | UNVERIFIED |
| S65 | Over-voltage cut-off modules | centre | 7 | a x4, c x1, na x2 | 4x PN Labs Protect 5–30 V ; 1x custom 58 V-class charge-path OVC | pnlabs.ca per slot map; not live-checked. Charge-path OVC custom ($40 est) | OVC ESTIMATE 1–2 weeks | UNVERIFIED |
| S66 | Reserve bank (controlled lowering) | centre | 1 | c | custom supercapacitor reserve bank, 54.6 V class (~2.05 F, 1.5 kJ usable 54.6→39 V, 0.6 kg) | stock module Eaton XLR-48R6167-R 48 V 166 F listed in stock at resellers (3–534 pcs) but rated 48 V | custom assembly ESTIMATE 1–3 weeks | live-checked |
| S67 | Regen brake clamp | centre | 1 | c | custom regen brake clamp (resistor, switch, comparator), <60 V trip, 0.3 kg | stock brake chopper modules exist (Akrodyn BC-18000-90-0R400 10–90 VDC 6 kW CHF 279, 'in stock'; Pololu VClamp is a low-voltage part) — fit unverified | custom ESTIMATE 1–2 weeks | live-checked |
| S68 | Robot-side dock charge contacts | centre | 1 | a | Mill-Max 811-22-003-30-050101 x3 (+ charge fuse, ideal diode unspecified) | digikey per slot map; not live-checked |  | UNVERIFIED |
| S69 | Chest speaker drivers | L/R | 2 | a | Adafruit 40 mm 4 ohm 5 W (3968) x2 | adafruit.com per slot map; not live-checked |  | UNVERIFIED |
| S70 | Speaker amplifier | centre | 1 | a | Adafruit MAX98357A x2 | adafruit.com per slot map; not live-checked |  | UNVERIFIED |
| S71 | Head speaker | centre | 1 | a | Dayton PC83-8 | parts-express.com per slot map; not live-checked |  | UNVERIFIED |
| S72 | Head speaker amplifier | centre | 1 | a | TPA3116D2 amplifier board | parts-express.com per slot map; not live-checked |  | UNVERIFIED |
| S73 | Eye pupil LEDs + lenses | L/R | 2 | a | Adafruit NeoPixel 5 mm (1938) + acrylic lenses | adafruit.com per slot map; lenses commodity; not live-checked |  | UNVERIFIED |
| S74 | Torso fan | centre | 1 | a | Noctua NF-A12x25 PWM | newegg.com per slot map; not live-checked |  | UNVERIFIED |
| S75 | PCM brick + heat spreaders | centre | 1 | defer x1 | PCM brick (deferred to later phase) | slot map |  | live-checked |
| S76 | Main feed | robot | 1 | a | 2/0 AWG tinned cable 12 ft | commodity, in stock (not live-checked) |  | UNVERIFIED |
| S77 | Power distribution | robot | 1 | c | distribution lump (bus links, terminals), $300 ESTIMATE | slot map lists it as a custom ESTIMATE lump; no part list | ESTIMATE 1–2 weeks (copper links)  | live-checked |
| S78 | Fused branches (8: left/right leg hip-knee, left/right  | robot | 8 | a | 12 AWG silicone leads + XT90 pairs | commodity, in stock (not live-checked) |  | UNVERIFIED |
| S79 | CAN buses (10) | robot | 10 | a | Deutsch DTM kits x98 + CAN cable + terminators | commodity connectors (flagtronics per slot map), not live-checked |  | UNVERIFIED |
| S80 | Logic rail | robot | 1 | a | logic rail wiring (from S78 spools) | commodity |  | UNVERIFIED |
| S81 | E-stop wiring | robot | 1 | a | E-stop loop wiring (from S78 spools) | commodity |  | UNVERIFIED |
| S82 | Bowden sheaths and tendon lines | robot | 1 | a | PTFE Bowden sheath ~81 m + tendon line | commodity, unpriced; not live-checked |  | UNVERIFIED |
