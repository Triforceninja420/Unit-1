# BMS_FIT_OPTIONS.md — BMS fit options (Craig chose option A at 11:11 PM PT; this page is the record of the proposal)

> **Decision (2026-12-09, 11:11 PM PT): Craig chose option A** (Enepaq TinyBMS s516 + the existing GV200 contactor as the disconnect + a Hall current sensor). Applied in the BOM (+$365.17 per robot ex-VAT), the mass budget, the packaging check, `cad/pelvis_bay.scad`, `docs/overview/SYSTEMS_SPEC.md` sections 5, 8, 11, 12 and 14, and bench B24 and B31; logged in `docs/DECISIONS.md` (needs-OK 1b closed). The text below is the original proposal and still says "DALY stays" and "needs Craig's OK" where it was written before the pick.

**Status at writing: research only, no pick (Craig later chose A, see the note above).** Jade, 2026-12-09, for Craig's 11:00 PM PT request. The selected DALY Smart Active Balance 200 A BMS (R24TM-200A family, 176.7 × 66 × 21 mm, 375 g, $123.40 in `docs/parts/BOM.md`) fits no torso or pelvis at any size in any orthogonal orientation (`docs/overview/SYSTEMS_SPEC.md` section 14 item i, `bom/pelvis_packaging.py`). This page lists the options found. **Each one needs Craig's OK.** The BOM is not changed, and procurement details are in the "For the fabricator" list in `docs/DECISIONS.md`.

Prices are the seller's listed prices on 2026-12-09. EUR is converted at the ECB rate the BOM uses (1.088), shown **without the 19 % German VAT** the seller includes, to match the BOM's "VAT extra" basis. Dimensions and masses are the maker's unless marked. Anything unsourced is **TBD**.

## Space available (estimates, from `bom/pelvis_packaging.py` and `cad/pelvis_bay.scad`)

| Size | Pelvis bay, inner W × D × H (mm) | Free slot beside the core set in the bay (W × D × H, mm) | Torso box H × W × D (mm) | Note |
| :--- | :--- | :--- | :--- | :--- |
| S | 85.8 × 70.0 × 150 | 11.6 × 70.0 × 144 (beside the Rapid and the two converter decks) | 129.3 × 116.3 × 70.0 | torso 110–115 % full on the model guesses |
| M | 98.6 × 80.5 × 142 | 24.4 × 80.5 × 136 | 148.6 × 133.6 × 80.5 | torso 72–76 % on the model guesses |
| L, HD | 111.5 × 91.0 × 117 (drawn; the L / HD electronics stay in the torso) | 16.5 × 91.0 × 111 (beside the Nexus) | 168.2 × 151.3 × 91.0 | torso 62–70 % on the model guesses |
| HD-S (s 1.075, H 483; adopted 11:58 PM PT) | 92.3 × 75.3 × 171 (Nexus on end; `docs/overview/SIZE_LADDER_PROPOSAL.md` section 6.6) | about 18 × 75.3 × 165 beside the Nexus on end (estimate; converters above it) | 139.1 × 125.1 × 75.3 | bay taller than the torso (flagged in the proposal) |
| HD-M (s 1.225, H 550; adopted 11:58 PM PT) | 105.1 × 85.8 × 131 (Nexus flat; the 4S record, see the 6S update below) | 10.1 × 85.8 × 125 beside the Nexus (estimate) | 158.4 × 142.5 × 85.8 | as at M |

*Update, 2026-12-09 11:21 PM PT: Craig picked the custom 4S2P P50B pack for HD-S, which stands on its 46 × 73 mm end (89 mm tall): the HD-S bay is then 92.3 × 75.3 × 137 mm and the free slot beside the pack is 17.3 mm wide (8.3 mm spare after the 9 mm board; `docs/overview/SIZE_LADDER_PROPOSAL.md` section 11). The HD-S row above shows the Nexus pack it was written for.*

*Update, 2026-12-10 about 4:20 AM PT (HD-M was called a "Nexus-flat proposal" above; brought up to current): HD-S and HD-M are adopted sizes (Craig, 2026-12-09 11:58 PM PT). In the 6S power system HD-M carries the Nexus 6S2P P50B standing on end in the pelvis bay, 72 mm across the bay width and 145.0 mm core-set height (`bom/pelvis_packaging.py` `PACKS_6S` and `core6()`; DECISIONS: "HD-M stands it on end in the pelvis"). The HD-M bay is then 105.0 × 85.8 × 145.0 mm, under the 158.4 mm torso, and the free slot beside the pack is 31.0 mm wide, 22.0 mm spare after the 9 mm TinyBMS (`slot6()`), so option A fits with room. The 4S rows above (Nexus flat, 93 mm across, 10.1 mm slot, 1.1 mm spare) are the record of the BMS proposal. `cad/pelvis_bay.scad` now draws HD-S (6S1P build) and HD-M (Nexus 6S2P on end) (87ce509, Craig's calls 4:19 AM PT).*

With the real part sizes every torso is over 100 % full (needs-OK 1a), so a slot in the pelvis bay is the only space that is actually free. A 176.7 mm part fits none of these spaces.

## Rating needed

- Worst real case about 75 A. The all-stall bound is 117.2 A (117.6 A with logic), and the approved two-level limit holds the 10 s average at or under 100 A (`docs/electrical/CURRENT_LIMIT_STUDY.md`).
- The repo requirement so far is a BMS rated at least 136 A (1.17 × the bound), with its discharge protection above the 125 A fuse so the fuse acts first.
- A MOSFET BMS rated below about 136 A would need a new margin argument. None of the options below relies on one: two use the contactor already in the design as the disconnect, and one keeps the DALY.

## Search result for option (1): a smaller MOSFET BMS

No sourced 4S MOSFET BMS of at least 136 A with balancing and a data port is shorter than about 150 mm:

| Part (sourced) | Rating | Size | Mass | Why it does not solve the fit |
| :--- | :--- | :--- | :--- | :--- |
| JK-B2A8S20P V22.1.1 ([jkbms.net](https://www.jkbms.net/products/jkbms-jk-b2a8s20p-200a-smart-bms-2a-active-balancer-12v-24v)) | 200 A, 400 A instantaneous, 2 A active, 0.4 mΩ main path (seller table) | 160 × 80.78 × 15.1 mm | 358 g | still longer than any bay or torso dimension except the L / HD torso width; worth noting as a better-documented DALY alternative (main-path resistance given) |
| DALY R24TM-150A ([manuals.plus](https://manuals.plus/asin/B0DL3219NX); [OnVOLT](https://onvolt.pl/en/products/daly-active-balance-li-ion-lifepo4-bms-module-4s-8s-150a-tm-bal-1a-programmable-bt-wifi/)) | 150 A | 177 × 66 × 16 mm | 275–300 g | same length as the 200 A part |
| JBD SP04S034 4S 200 A ([JBD spec](https://cdn.shopifycdn.net/s/files/1/0606/5199/5298/files/JBD-SP04S034-_-A04.pdf?v=1678437366)) | 60–200 A, ≤ 10 mΩ, passive | 192 × 105 × 20 mm | not given in the spec | larger |
| DALY 4S 150 A standard ([manuals.plus](https://manuals.plus/asin/B09ZJ38WPK)) | 150 A | 212 × 95 × 20 mm | about 1.2 kg (2.69 lb listed) | larger and heavier |

The MOSFETs and their heat-sink set the length. The small boards that exist leave the switching to an external contactor. Unit-1 already carries one, the Gigavac GV200MAB-1. Options A and B use that approach.

## The three options

| | **A. Split functions: Enepaq TinyBMS s516 + the existing GV200 contactor + Hall current sensor** (option 3) | **B. Contactor-type BMS: Chargery BMS8T-300 + the existing GV200 contactor + its 300 A shunt** (options 1 and 3) | **C. Keep the DALY, move it outside the trunk: dorsal pod** (option 2) |
| :--- | :--- | :--- | :--- |
| Parts and sources | TinyBMS s516 v2.1, 150 A / 750 A version: 4–16 cells, 0.8–4.5 V per cell, ±750 A **with an external contactor and current sensor** (±60 A / ±150 A for 10 s on its own switches), UART, MODBUS, CAN, Bluetooth, two temperature inputs, programmable I/O 250 mA ([Enepaq datasheet Rev C](https://enepaq.com/wp-content/uploads/2025/05/TinyBMS_Datasheet_Rev_C.pdf), [product page](https://enepaq.com/product/battery-management-system-bms-150a-set-tinybms-s516/)). Current sensor: Enepaq TinyBMS current sensor 75 / 750 A dual range ([faktor.de](https://faktor.de/bms/enepaq-tinybms/enepaq-tinybms-strommesser-75-750-a.html)); LEM DHAB S/133 (75 A / 750 A, 3.3 % accuracy, [LEM](https://www.lem.com/en/product-list/dhab-s133)) is the same sensor class, but compatibility with the TinyBMS is **TBD** | BMS8T-300: 2–8S, cell accuracy ±5 mV, balance 1.2 A per cell, 300 A shunt, drives a relay or contactor, main module 122 × 80 × 28 mm, 270 g, display module 96 × 80 × 24 mm, 130 g ([Chargery store](https://www.chargerystore.com/index.php?product_id=86&route=product%2Fproduct), [manual V4.2](http://chargery.com/doc/Chargery_BMS8T_specification_V4.2.pdf)) | DALY as selected. Pod: printed shell on the back plate (part TBD) |
| Protections | over and under voltage per cell, over current (set in software, read through the sensor), over and under temperature, short circuit through the sensor plus the 125 A fuse; the contactor opens on any fault | cell over and under voltage, current through the shunt, temperature; disconnect through the contactor; without a contactor it only alarms (manual) | unchanged (DALY: 200 A continuous, 300 A discharge protection, 600 A short circuit) |
| Balancing | **150 mA passive** (downgrade from the DALY's 1.1 A active) | 1.2 A per cell (type not stated as active in the manual: **TBD**) | unchanged, 1.1 A active |
| Comms to the ESP32-S3 | CAN (fits the planned TWAI link) or UART | per the manual; ESP32 link **TBD** | unchanged (UART / CAN / RS485) |
| Fit, S / M / L-HD | board 95 × 65 × 9 mm (113 × 65 × 12.4 with the cooling plate, not needed when a contactor carries the current, **to confirm**): stands on edge in the bay slot at **S (11.6 mm slot, 2.6 mm spare), M (24.4), L / HD (16.5), HD-S (about 18) and HD-M (10.1, 1.1 mm spare; estimates)**; the sensor clamps around the 2 AWG feed (body dimensions **TBD**) | main module 122 × 80 × 28 mm: **does not fit any bay slot at any of the six sizes** (28 mm thick, 80 mm deep; S depth 70); fits each torso box by dimension only (M depth 80.5, 0.5 mm spare), and every torso is already overfull | 181 × 70 × 25 mm pod (21 mm part + 2 mm walls; estimate): taller than the torso at S (129.3), HD-S (139.1), M (148.6) and HD-M (158.4) and 13 mm taller at L / HD (168.2); lying across, it overhangs the torso width at S (116.3) and M (133.6) |
| Cost per robot vs the DALY ($123.40) | TinyBMS set (BMS, cables, isolated USB, two temperature sensors) €380 incl. VAT = €319.33 = $347.43; sensor €154.33 incl. VAT = €129.69 = $141.10; **+$365.13** before a coil driver (**TBD**). The DALY row would be removed | $119.90 incl. shunt, display and accessories: **−$3.50** before a coil driver or relay delay board (**TBD**) | **$0** in parts; pod shell and fixings **TBD** |
| Mass vs the DALY (375 g) | 97 g board (Enepaq; Faktor lists 60 g) + sensor **TBD**: **−278 g** before the sensor | 270 g main module: **−105 g**, +130 g if the display is carried, + shunt **TBD** | pod shell **TBD** (estimate 40–60 g printed) + about 90 g of extra 2 AWG (0.3 m more of main feed, estimate) |
| CoM | lower: the BMS joins the pelvis bay (small, about 0.1 mm at M, estimate) | unchanged or higher if it stays in the torso | at M, 375 g moved about 53 mm behind the torso centre: whole-robot CoM **about 1.5–1.7 mm aft** (estimate); no vertical change if centred |
| Wiring | the contactor becomes the BMS disconnect as well as the E-stop: the BMS "allow" output and the E-stop switch in series in the coil loop; the 250 mA I/O cannot carry the GV200's 3.6 A pick-up, so a coil driver or relay rated at least 3.6 A DC at 16.8 V is needed (**TBD**); no MOSFET drop in the main path | same contactor arrangement; the BMS needs a 4S–8S supply, which the pack gives (manual); the shunt goes in the battery negative | two extra 2 AWG pass-throughs in the shell (the BMS sits in B−); balance leads run to the back |
| Shape | none | none if it can be placed; it cannot in the bays | a back pod outside the torso; it conflicts with the spine dock contacts and skin snap points on the back (`docs/overview/SYSTEMS_SPEC.md` sections 1 and 3); the skin must cover it |
| Main risks | 150 mA balancing on the 15 Ah Nexus is slow (about 100 h to move 15 Ah; matched factory cells drift little, but this is a downgrade); the coil driver is a new part; sensor accuracy 3.3 % (LEM class) is outside the ±2 % the two-level limit asks for, unless the Enepaq sensor is better (**TBD**) | does not fit the bays; brand depth of documentation; display module | silhouette change and dock-contact conflict; does nothing for the contactor and fuse blocks |
| Interaction with needs-OK 1a (contactor and five fuse blocks) | it relies on the GV200 contactor, which also has no home yet (327 cm³); the fuse blocks are unaffected | same | a larger back pod could also take the contactor and fuse blocks; that would be a bigger shape change |
| Bonus | the sensor can be the **main-feed current sensor** that the approved two-level limit needs (`docs/overview/SYSTEMS_SPEC.md` section 11), read over CAN | the shunt could serve the same purpose (ESP32 link TBD) | none |

**Ranking for Craig (not a pick):**
1. **A** is the only option that fits the bay at every size, HD-S and HD-M included (HD-M with 1.1 mm to spare, estimate). It also removes the undocumented MOSFET drop and can supply the current-limit sensor. The trade-offs are +$365 per robot and 150 mA passive balancing instead of 1.1 A active.
2. **C** keeps the chosen BMS and costs nothing in parts, but it changes the silhouette and clashes with the back dock contacts.
3. **B** is cheap and lighter, but it does not fit any bay. It only helps if the torso overfill (needs-OK 1a) is solved first.

**HD-S (size-ladder proposal, 0de5f81): none of the three options rescues it.** The HD-S problem is the height of the pelvis core set: about 171 mm with the Nexus pack (142 mm even with the Rapid) against a 139.1 mm torso. The BMS is not part of that core set.
- Option A adds a 9 mm board in the slot beside the pack and does not make the bay any taller.
- Options B and C take the BMS out of the bay altogether.

So A neither helps nor worsens HD-S. B still needs a torso that is overfull. C's pod is taller than the 139.1 mm HD-S torso. Rescuing HD-S needs a change to the pack or the core set, or a taller HD-S trunk (`docs/overview/SIZE_LADDER_PROPOSAL.md` section 6.6), all outside this BMS question. **HD-M** behaves like M: its 131 mm bay fits under the 158.4 mm torso, and option A fits its slot with 1.1 mm to spare (estimate).

Integrating the BMS into the pack housing (part of option 2) was looked at. No pack maker offering a built-in 4S BMS of at least 136 A in a smaller housing was found, so it is **TBD** and not an option here.

## What Craig is asked

Pick A, B, C or none.

- A: accept passive 150 mA balancing in exchange for the fit.
- C: accept a back pod.
- B: only together with a torso fix.

Until then the DALY stays in the BOM, flagged. **Superseded: Craig picked A at 11:11 PM PT and the DALY is out of the BOM.**
