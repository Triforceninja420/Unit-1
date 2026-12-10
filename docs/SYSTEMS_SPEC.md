# SYSTEMS_SPEC.md — Craig's nine-point systems spec (t317u) and its engineering

Written 2026-12-09. Completed the same day with Craig's verbatim nine points (t317u) and his sign-off of the items proposed so far (t327u). Companion to `SCALE.md` (frame, servos, torque), `DESIGN.md` and `LOCKS.md`. **No locked number is changed by this file.** Where a locked statement is overtaken by a Craig decision, `LOCKS.md` and `DECISIONS.md` record it and section 14 lists it.

> **2026-12-09 switch (Craig-decided, 9:37–9:45 PM PT):** main is now the optimized variant with best parts: XM540-W270-T knees and hip roll (knees replaced by the XH540-W150-T at 10:17 PM PT, below), XM430-W350-T hip and shoulder yaw, MX-64AT hip pitch and shoulder pitch/roll, STS3250 ankles, leg branches split (hip/knee + ankle), two arm branches, 125 A main fuse, BNO085 IMU, Nexus 4S3P at L and HD (Panther at L until the 10:22 PM PT limit change), stepped spools, Dynamixel star hub, bare Orin Nano module at S (`docs/DECISIONS.md`, "Switch to the optimized variant"). Sections 6, 10, 11 and 12 below are updated for it; other sections that still name the MX-64AT knees, the XL430, the C018 ankles, the MPU-6050 or the 100 A fuse describe the previous baseline and are listed as stale in `docs/POLISH_NOTES.md` item 30.
>
> **2026-12-09 10:17 PM PT knee change (Craig-approved):** both knees are now the Dynamixel **XH540-W150-T** (stall 7.1 N·m / 4.9 A, 70 rpm; same 33.5 × 58.5 × 44 mm body and 165 g as the XM540-W270-T it replaces); hip roll stays XM540-W270-T. The hip/knee branch bound is 15.7 A (was 15.2 A), the 12 V rail 69.2 A (was 68.2 A) and the battery-side all-stall bound about 115.9 A (was 114.7 A). Every other number in this file that quotes 114.7 A, 68.2 A, 15.2 A, 137.6 A or the XM540 knee has been moved to the new value; the mass tables are unchanged (same 165 g). Log: `docs/DECISIONS.md`.
>
> **2026-12-09 follow-up (Craig-approved 9:55 PM PT: replacement BMS, best battery, HD margin):** BMS was the DALY Smart Active Balance 4S-8S 200 A (replaced at 11:11 PM PT, next note); contactor is the Gigavac GV200MAB-1 (the SW80 interrupts only 100 A); fuse blocks are the Blue Sea 5028; L and HD use the Nexus 4S3P Molicel P50B pack (216 Wh, 180 A; L moved from the Panther after the cap change below), S and M keep the Turnigy Rapid. The mass budget (section 12) now counts the selected electrical hardware bottom-up instead of a 300–600 g guess: The high ends are S 12.26, M 13.47, L 15.09 and HD 16.33 kg. **Mass limit now 27.2 kg (60 lb), Craig, 2026-12-09 10:22 PM PT (was 15 kg): every size is under it, so no HD trim is needed or applied** (`docs/DECISIONS.md`). Review in section 5 ("Best-battery and BMS review") and section 12.
>
> **2026-12-09 11:11 PM PT (Craig picked option A of `docs/BMS_FIT_OPTIONS.md`):** the BMS is now the **Enepaq TinyBMS s516 150 A** (95 × 65 × 9 mm, 97 g) with the existing Gigavac GV200MAB-1 contactor as the disconnect and a Hall current sensor; the DALY R24TM-200A is gone from the BOM. Section 5 ("BMS change"), section 11 (sensor), section 12 (mass: S 10.61–12.23, M 11.61–13.43, L 12.99–15.05, HD 14.03–16.30 kg) and section 14 item i (TinyBMS in the pelvis slot) carry the change; the figures quoted in the 9:55 PM note above are history.

How to read it:

- **Craig's spec** = Craig's t317u text, quoted verbatim at the top of each of sections 1–9.
- **Craig-decided** = a later decision by Craig (t319u, t320u, t322u, t323u).
- **Craig-approved (t327u)** = an item I proposed that Craig signed off.
- **Craig-approved (t331u)** = an item I proposed under the most conservative option, approved by Craig in one batch (t331u). Approval is not a pass: the weak spots, with numbers, are in `POLISH_NOTES.md` (Flagged for review).
- "I" in this file is the assistant (Jade) that wrote it for Craig.
- **TBD** = no sourced number yet; nothing is invented for it. A **guess** is a labeled placeholder used only to close the mass budget.
- A figure with no source on this page is a calculation from cited figures or a labeled assumption.

Craig's later decisions that shape every section: rails fold into **6 V / 12 V** with the hips on 12 V (t319u, t322u, t323u); **4S or larger** pack (t319u); everything counts toward the limit, now **27.2 kg (60 lb)** (Craig, 10:22 PM PT on 2026-12-09; 15 kg from t320u until then); **skin-on is the fully operational condition** (t319u); tiered **Dynamixel** plan on hips, shoulders and knees with a **third data line** (t322u, t323u).

---

## 1. Charging dock

> **Craig's spec:** "CHARGING DOCK: Vertical standing dock. IR beacon on the dock, robot's sensors lock on and it walks itself in and seats via magnetic alignment. Pogo-pin contacts on the spine for power transfer. Robot verbally reports status: "Battery at X percent. Returning to dock." on approach and "Charging complete. Standing by." when done. Include in fab guide as a printable dock design."

- **Form:** vertical standing dock; the robot stands in it, back to the dock's spine plate.
- **IR beacon:** an IR emitter on the dock; IR receivers on the robot lock on to it. Emitter, carrier frequency, receiver part and count: **TBD** (no part sourced). Receiver mass sits in the guess line of section 12.
- **Walk-in:** the robot walks itself into the dock. **Conflict:** the firmware lock is "open-loop stand + IMU PD trim. Not a walk" and `LOCKS.md` frozen items 2 and 4 set the walk bar; a self-guided walk-in is beyond the current firmware lock (section 14, item h). Until a walk is proven on the measurement card, docking is by hand placement.
- **Seating:** magnetic alignment. NdFeB magnets (density 7.4–7.5 g/cm³); K&J D42 is 0.75 g with 1.29 kg N52 pull. Count and polarity pattern **TBD**. Interaction with the skin's snap magnets: section 14 item e.
- **Power transfer:** spring-loaded pogo-pin contacts on the **spine**. Mill-Max 811/813 catalog: 2 A continuous, 3 A peak per contact (part datasheets give 6.5 A at a 30 °C rise; the lower figure is used). At an assumed 0.5C charge of the 5.0 Ah pack (2.5 A) two contacts per polarity suffice; at 1C (5 A) three. **Craig-approved (t327u):** 3 + 3 power contacts plus 2 sense/data. Charge current against the cell datasheet: **TBD**.
- **Skin opening at the spine:** the spine contacts must be exposed through the skin; section 14 item e.
- **Spoken status (verbatim strings, played by the SBC's TTS through the chest speakers, section 9):**
  - On approach: **"Battery at X percent. Returning to dock."** (X = state of charge, integer percent, from the BMS or a voltage estimate; method **TBD**).
  - When charging finishes: **"Charging complete. Standing by."**
  - Charge-complete criterion and state-of-charge estimate: **TBD** (cell datasheet).
- **Fab guide:** `FAB_GUIDE.md` section 7 (Phase 5) has the **printable dock**, `cad/dock.scad`: base with foot recesses, vertical column, contact head (target pads for the spine pogo contacts, magnet pockets, lead-in), IR beacon bores, cable channel; all four variants pass the `openscad --hardwarnings` render check.

## 2. Thermal

> **Craig's spec:** "THERMAL: PCM (phase-change material) brick in the torso is the PRIMARY thermal solution, not vents. Skin-on is the real operating condition and seals convection, so PCM absorbs heat silently for 20-30 min scenes. Vents along back/sides are SECONDARY backup. Aluminum brackets under servos as heat spreaders into carbon fiber frame, thermal paste between servo cases and mounts, one small torso fan as tertiary assist."

Order of thermal paths, as Craig set it:

1. **Primary: PCM brick in the torso.** PureTemp 37: latent heat 210 kJ/kg, melt 36.5 °C (window 34.5–38.5 °C), solid 920 / liquid 840 kg/m³. Sized for a **30 min** scene (top of Craig's 20–30 min). **Phase 3 sim (`SIM_RESULTS.md`):** standing skin-on, torso heat is 41.4–43.9 W, so 30 min needs 355–376 g; 129 g lasts 10–11 min (FAIL), 429 g lasts 34–36 min (PASS). **Craig-approved (t331u):** PCM brick fixed at 429 g. Servo heat into the brick is **TBD** and is a Phase 3 / Phase 5 sim item. The melt window sits below the 41 °C skin cap (`PHASE0.md`, `MEASUREMENT_CARD.md`). PCM volume at 920 kg/m³: 466 cm³ for the 429 g brick.
2. **Secondary: vents along the back and sides.** Positions **TBD**; they must sit clear of the skin snap seams (section 3) or have skin openings.
3. **Heat spreaders:** aluminum brackets under the servos, into the frame. **Craig-approved (t331u):** 1.5 mm plate under the 20 large servos (10 MX-64, 4 XL430, 4 C018, 2 STS3215 elbows) = 148 g at 2.70 g/cm³ (handbook density). Thermal paste between servo case and bracket. **Flag:** the MX-64AT has an aluminum front housing; the C018 case is PA + GF plastic, a poor heat path. **Flag:** the frame is SLA resin, not carbon fiber (section 14 item d); resin is a poor heat sink (conductivity **TBD**), so the spreaders mostly move heat toward the PCM and vents, not into the frame.
4. **Tertiary: one small torso fan.** Part **TBD**; mass in the guess line.

- Skin-on seals convection, so the Phase 3 and Phase 5 sims carry a skin-on thermal check (heat into PCM, PCM time to full melt, knee servo duty). No skin thermal conductivity is sourced yet (**TBD**).
- Servo temperature limits: **TBD** (not extracted from the ROBOTIS e-Manual).

## 3. Skin mount

> **Craig's spec:** "SKIN MOUNT: Magnetic snap points along spine, pelvis, and limb seams. Skin has embedded steel discs that click on and peel off in one piece without tools."

- **Snap points:** magnets on the frame along the spine, pelvis and limb seams; steel discs embedded in the skin. One-piece removal, no tools.
- **Craig-approved (t331u):** 40 snap points; frame magnet K&J D42 class (0.75 g, 1.29 kg N52 pull); skin disc 10 mm × 1 mm steel (0.62 g at 7.85 g/cm³, handbook density). 40 × 1.37 g = 55 g, in the budget.
- Pull per point versus the skin's peel and tear strength (Dragon Skin 10 tear 102 pli) is **TBD** by bench test: too strong a magnet tears the skin around the disc on removal; too weak and the skin creeps under load.
- Conflicts: spine snap points versus the spine pogo contacts and the dock's alignment magnets (section 14 item e).

## 4. Eyeballs

> **Craig's spec:** "EYEBALLS: Two servo-driven hemispheres on shared neck tilt. Glossy shell, printed iris, clear lens over LED for pupil glow. LED pulses on audio beat for lip-sync selling."

- **Actuators:** two eye servos (one per hemisphere) on a shared neck-tilt axis. Added to the servo and rail tables (section 10) and the mass budget (section 12).
  - Eye servos: **Craig-approved (t331u)** 2 × Feetech STS3032, 6 V, IDs 68–69.
  - Neck tilt: **Craig-approved (t331u)** 1 × Feetech STS3215, 6 V, ID 71. It carries the head (eyes, jaw, head-yaw stage). Head mass and center of mass are not drawn; at a guessed 150–300 g at 3 cm the static torque is 0.45–0.9 kg·cm, so the STS3215 (4 kg·cm rated at 6 V) gives 4.4–8.9× where an STS3032 (1.5 kg·cm) would give 1.7–3.3×. Conservative choice: STS3215.
- **Eye build:** glossy hemispherical shell, printed iris, clear lens over an LED for pupil glow. Diameter, LED part and lens material **TBD** (Phase 4 sets the head scale per size).
- **LED behavior:** pupil LED pulses on the audio beat (shared with section 7). Driven from the SBC's audio analysis; the LED driver output (SBC GPIO or the ESP32) is **TBD**.

## 5. Battery

> **Craig's spec:** "BATTERY: Single LiPo brick in torso cavity. Buck converter splits to 6V rail (hands, toes) and 12V rail (shoulders, knees) — matching the two controller lines already specced."

Craig-decided later: 4S or larger; 6 V / 12 V rails with the hips (and, by my per-joint log, the ankles) on 12 V; a third data line for the Dynamixel chain (power from the 12 V rail).

> **6S change (2026-12-09, after Craig approved the AK45-10 knees at 11:37 PM PT; full spec `docs/POWER_6S.md`, model `bom/power_6s.py`).** The main pack goes from 4S to **6S Li-ion (25.2 V full, 21.6 V nominal, 18.0 V BMS cut)**, so the two AK45-10 knees run straight from the bus (their AK48 driver allows 15–28 V). **Craig-decided:** HD-S pack = 6S1P of 6 × Molicel P50B (11:43 PM PT); HD-S-only limit 50 A sustained, never above 60 A (11:55 PM PT). **Needs Craig's OK:** S 6S1P build (S pelvis still 13.1 mm over), M 6S2P build of 12 × P50B. **Jade's call for Craig's review:** HD-M, L, HD Nexus 6S2P P50B (216 Wh, 900 g, $252.00, 120 A, same as the 4S3P). The pack tables in this section below are the 4S record until the BOM rollup applies the 6S packs. **BMS settings at 6S (requirements):** 6 cells, Li-ion, charge cut 4.20 V per cell (25.2 V), discharge cut 3.0 V per cell (18.0 V; not lower, since 2.5 V per cell is the driver's 15 V minimum), overcurrent trip above the 95 A fault bin (above 60 A at HD-S, and at S and M if their 6S1P packs are approved), delay set in B31. **Coil driver:** supply 18.0–25.2 V (was 12.0–16.8 V); the GV200 'M' coil allows 36 V. **Charger:** the SkyRC B6neo manual (V1.1) lists Li-ion at 4.1 V per cell maximum and LiPo at 4.2 V, so the 4.20 V charge needs the LiPo program (this also corrects the "Li-ion 4.2 V/cell mode" below); fabricator to confirm.

| Item | Value | Status / basis |
| :--- | :--- | :--- |
| Pack | **Per size (Craig-approved best-battery review, 2026-12-09):** S and M Turnigy Rapid 4S1P 5.0 Ah (74.0 Wh, 490 g); L and HD Nexus 4S3P Molicel P50B 15 Ah (216 Wh, 900 g; L was the Turnigy Graphene Panther 4S 6.0 Ah, 88.8 Wh, 624 g, until 10:25 PM PT; Nexus at L approved by Craig 10:33 PM PT). All 4S, torso cavity (pelvis at S) | 4S Craig-decided; capacity Craig-approved (t327u) for S and M; L and HD packs are Craig-approved picks of the best-battery review below |
| Voltage window | 12.0 V (3.0 V/cell) to 16.8 V (4.2 V/cell); nominal 14.4–14.8 V | common LiPo limits; cell datasheet **TBD** |
| Converters | **One converter per branch, none in parallel** (Craig-approved, voice call 2026-12-09): 4 × 12 V servo branches trimmed to **11.5 V**, 5 × 6 V servo branches trimmed to 6.0 V, 1 × SBC branch at 12.0 V, plus a 5 V / 3.3 V logic converter; worst-case 12 V-branch output **11.96 V ≤ 12.0 V** (proof in section 11) | stand-in TDK-Lambda i6A4W020A033V, **not selected**; requirement spec in section 11 |
| Converter cutoff | about 3.125 V/cell (12.5 V pack) for an 11.5 V output; the i6A4W datasheet gives only "Vin > Vo" with a 10 V minimum operating input and no numeric dropout, so the headroom at 12.5 V in and full branch current is a **bench check** (section 11) | assumption |
| Cell mass | Rapid 490 g, Panther 624 g, Nexus 900 g (vendor pages; the earlier 327–480 g assumption is replaced; section 12) | vendor data |
| Pack volume, BMS, connector | Rapid 136 × 44 × 43.5 mm (260 cm³), Panther 168 × 69 × 27 mm (313 cm³), Nexus 93 × 71 × 72 mm (475 cm³, without cable); BMS: Enepaq TinyBMS s516 150 A, 95 × 65 × 9 mm (56 cm³; Craig, 11:11 PM PT; was the DALY 176.7 × 66 × 21 mm, 245 cm³); connector: XT150 pigtail (the Nexus QS8 lead is re-terminated, the XT90 is not used); parts and requirements in `BOM.md` | vendor data; section 14 item i for the volume check |

- At 72 Wh (the earlier nominal figure; 74.0 Wh for the Rapid, 88.8 Wh for the Panther, 216 Wh for the Nexus) the pack supplies an average of 144 W for 30 min, before converter and usable-window loss. Dynamixel standby alone is 14.5 W (10 × 100 mA + 4 × 52 mA at 12 V).
- **Worst-case currents (sum of sourced stall currents, a sizing bound, not a duty cycle):** 12 V rail **69.2 A** since the 2026-12-09 knee change (6 MX-64 × 4.1 + 2 XM540 hip roll × 4.4 + 2 XH540 knee × 4.9 + 4 XM430 × 2.3 + 4 STS3250 × 4.2; 68.2 A with XM540 knees; previous baseline 57.4 A = 10 MX-64 × 4.1 + 4 XL430 × 1.4 + 4 C018 × 2.7). 6 V rail **67.5 A** (50 STS3032 × 1.2, including eyes and jaw, + 3 STS3215 × 2.5, elbows and neck tilt). Battery side: 57.4 × 12 + 67.5 × 6 + 15 (SBC) = 1,109 W → **92.4 A** at 12.0 V, 77.0 A at 14.4 V, 102.7 A at an assumed 90 % converter efficiency. That is about 20C on 5.0 Ah; the pack C rating is **TBD** and a current limit is **TBD**.
- 4S full charge (16.8 V) against the XL430's 12.0 V maximum: section 14 item f.
- Torso volume: section 14 item i.

### Best-battery and BMS review (Craig-approved follow-up, 2026-12-09 9:55 PM PT)

All masses, runtimes and heating figures are **estimates**; prices and specifications are the vendor's and carry the source in `docs/BOM.md`. Nothing was measured. Criteria, in Craig's order: safety and real discharge capability for a sustained 115.9 A bound with at least 20 % headroom (at least 139.1 A; 114.7 A and 137.6 A before the XH540 knee change, which the picks below still meet), energy density (Wh/kg), then reputable brand and availability; cost second; mass limit per size 27.2 kg (60 lb; the earlier 15 kg cap is why L kept the Panther until 10:22 PM PT).

**Pack, per size**

| Size | Pack | Energy | Mass | Wh/kg (pack) | Volume | Continuous discharge against the 115.9 A bound | Price |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| S, M | Turnigy Rapid 4S 5000 mAh 100C (kept) | 74.0 Wh | 490 g | about 151 | 260 cm³ | vendor C rating only (100C = 500 A, no cell datasheet): **unverified** | $36.76 |
| L, HD | **Nexus 4S3P Molicel P50B 15 Ah (new)** | **216 Wh** | 900 g | **about 240** | 475 cm³ | **180 A maker rating, 1.55 ×**; 38.2 A per cell against the P50B's 60 A continuous | $252.00 |

- **Why the Nexus pack is the best found:** Molicel P50B 21700 cells in a steel can from a tier-1 maker, a stated 180 A continuous (cell datasheet: 60 A per cell, three in parallel), the highest pack-level energy density among the options (240 Wh/kg against about 142–151 for the hobby LiPo), assembled in Henderson, NV (NDAA-compliant per the maker), balance-lead option that the maker lists as compatible with the DALY BMS, build time about 1–2 weeks. The pack-level current figure is the maker's claim; the cell datasheet supports it.
- **Rejected:** the Nexus 4S1P P50B (60 A: fails); the Nexus 4S2P (120 A, 1.05 × the bound: fails the 1.20 × rule); Amprius cells (quote only, SA117 12 A maximum continuous: fails); the Panther (now only the L fallback) and the Rapid as a "best" pack (the Rapid stays at S and M because nothing else fits, below).
- **Why S and M do not change, and why L now does (Craig-approved, 2026-12-09 10:33 PM PT):** the 475 cm³ Nexus pack does not fit the S pelvis or the M torso (item i below). Since the 10:40 PM PT move of the M battery to the pelvis, the Nexus would lie flat in the M pelvis footprint (93 × 71 within 98.6 × 80.5 mm, 72 mm high), but the M core set would then need about 149 mm of bay height instead of 142 mm with the Rapid on end; the pack stays the Rapid at S and M. At L the only reason to keep the Panther was mass (the Nexus put the L high end at 15.09 kg, 0.09 kg over the old 15 kg cap); Craig's 27.2 kg limit removes it, and the Nexus fits the L torso at about the same fill as at HD (84–88 %), so L takes the Nexus: +276 g, +$191.28 (the Panther row stays in the BOM as the fallback). **The S and M packs remain hobby LiPo whose discharge rating is a vendor claim**; a cell-level datasheet and a bench check (B24) are needed before relying on the 20 % headroom at those two sizes.
- **Connector:** the Nexus lead is ordered as QS8 (8 AWG, 300 A per the maker). A QS8-S connector pair is rated about 110 A continuous (Rotorama), below the 115.9 A bound, so the lead is re-terminated in the XT150 pair of the BOM (150 A per the manufacturer). The XT90 (90 A) is not used at any size; the Rapid and Panther XT90 leads are replaced by XT150 as before.
- **Runtime (review estimate, not simulated):** the earlier standing-runtime estimate was about 55–64 min on the 72 Wh figure. Scaled linearly with nominal energy (load unchanged; usable window, sag and cold-cell loss not modeled): **S and M about 57–66 min (74.0 Wh), L and HD about 165–192 min (216 Wh; L was 68–79 min on the 88.8 Wh Panther)**, an upper estimate because the converters cut off at about 12.5 V (3.125 V/cell), which leaves part of a Li-ion pack unused.
- **PCM hold (review estimate):** about 44–47 min at every size, unchanged: it depends on the 429 g PCM brick and the heat load, not on the battery. The runtime now exceeds the PCM hold at every size and by about 3.5 × at L and HD, so what limits the temperature after the PCM is saturated (fan and vents) is not covered by any current estimate; **the thermal sim is not re-run**. Pack self-heating is also not estimated: at the bound the Nexus carries 38.2 A per cell and the P50B datasheet resistance is not yet entered here.
- **Charger and dock:** the SkyRC B6 Neo (10 A, 200 W; Li-ion 4.2 V/cell mode, not a LiPo storage profile) charges all the packs; the Nexus maximum continuous charge is 15 A and the dock contacts carry 2 A each (3 + 3 contacts = 6 A), so **set the dock charge limit to 5 A or less**: about 1.0C at 5 Ah, 0.83C at 6 Ah (Panther fallback) and 0.33C at 15 Ah (Nexus). Estimated full charge of the Nexus pack at 5 A: about 3 h plus the constant-voltage tail (216 Wh at about 77 W). The charge path runs through the BMS common port (P−); never connect the charger at B−. Mean Well LRS-150-24 (156 W) covers 5 A × 16.8 V = 84 W. Charge-complete criterion and state-of-charge method stay **TBD**.

**BMS change (Craig, 2026-12-09 11:11 PM PT: option A of `docs/BMS_FIT_OPTIONS.md`). Current design; the DALY review below is history.**

- **Pick:** Enepaq TinyBMS s516 150 A (4S Li-ion; Enepaq datasheet Rev C: 95 × 65 × 9 mm, 113 × 65 × 12.4 mm with the cooling plate, 97 g), in **contactor mode**: the existing Gigavac GV200MAB-1 carries the load and is the disconnect; the TinyBMS's own 150 A switches (50 A continuous, 150 A for 10 s) are not in the load path. The TinyBMS reads pack current from a Hall sensor (the Enepaq LEM DHAB S/133, 82 g; ±75 A and ±750 A channels; datasheet accuracy 3.3 %, bandwidth 70 Hz). The TinyBMS has no 300 A protection like the DALY; the **125 A MEGA fuse remains the overcurrent element**.
- **Cost (ESTIMATE; ECB 1.088):** TinyBMS set EUR 380 incl. 19 % VAT = EUR 319.33 ex-VAT = $347.43; its current sensor EUR 154.33 incl. VAT = $141.10 ex-VAT; the DALY line it replaces was $123.36 (EUR 113.38 as listed, probably incl. VAT). **+$365.17 per robot at every size ex-VAT** (Craig's +$365.13 differs by rounding), or **+$457.99 at the listed euro prices**. Shipping, customs and US import duty are extra and unpriced. New pro-rata BOM totals: S $11,039.01, M $11,083.91, L $11,405.51, HD $11,507.72 (`docs/BOM.md`).
- **Mass:** 97 g replaces 375 g (−278 g); the LEM sensor adds 82 g; a guessed 40–120 g covers the separate main-feed sensor, the coil driver and the BMS cable kit (parts TBD). Net −156 to −76 g at every size (section 12).
- **Fit:** the board stands on edge in the free slot beside the pack at every size: S 11.6 mm slot (2.6 mm spare), M 24.4 (15.4), L and HD 16.5 (7.5); on the unapproved size ladder HD-S about 18.3 (9.3) and HD-M 10.05 (1.05 spare). No bay height changes (95 mm board plus the 5 mm floor is under every bay). Cooling plate (12.4 mm thick) is not modelled; whether contactor mode needs it is TBD (for the fabricator) and it would not fit the S or HD-M slot. Check and table in section 14 item i; model in `cad/pelvis_bay.scad`.
- **Balancing change and charge time (ESTIMATE):** the TinyBMS balances passively at 100 mA typical, 150 mA maximum (datasheet); the DALY balanced actively at 1.1 A. The balance time is the cell mismatch divided by the balance current: for a 0.1 / 0.3 / 0.5 Ah mismatch between cells at the end of charge, 150 mA takes about 0.7 / 2.0 / 3.3 h against 5.5 / 16 / 27 min at 1.1 A. A well-matched new pack needs almost none, and balancing runs during the constant-voltage tail of the 5 A dock charge (about 3 h at 15 Ah), so there is no added dock time for a matched pack; a drifted pack can need a few extra hours on the dock, which the DALY would have cleared in under half an hour. The mismatch of a real Nexus pack is not known: log cell voltages at the end of charge on the bench (B31 step h) to replace this estimate. Passive balancing dumps the energy as heat in the board (about 0.6 W per balancing cell at 4.2 V and 150 mA).
- **Contactor coil driver (requirement; part TBD, for the fabricator).** The GV200MAB-1 'M' coil (12/24 V PWM, 36 V maximum; Sensata datasheet) needs a pick-up of 8.5 V or less at 3.6 A for 75 ms, then 0.13 A at 12 V (1.7 W) to hold, and drops out near 6.5 V. The TinyBMS contactor-control output (logic 3.0–75 V, I/O limited to 250 mA) cannot drive that, so a driver sits between them: (1) switches at least 5 A at 16.8 V (3.6 A pick-up plus margin) from the pack side of the contactor feed (ahead of the contactor, so it can close it), controlled by the TinyBMS output; (2) holds with a PWM or economizer to 0.13 A at 12 V unless the coil's built-in economizer does it (Gigavac AN-016 says the M and N coils have one, one seller page says an external one is needed: confirm with Gigavac); (3) clamps the coil's turn-off spike: the coil has no flyback diode, so a diode or TVS rated for the 36 V coil maximum goes across it; (4) the full-cut chain of section 8 (kill switch as a controlled stop since 11:23 PM PT, the 15 s watchdog, the manual service disconnect) stays able to open the contactor with no firmware or BMS involved: the coil supply passes through whatever the final full cut is, so the driver never holds the contactor closed against it (which contactor in section 8's branch layout the GV200 is, and where the reserve bank sits relative to it, is open with needs-OK 1a); (5) fail-safe: contactor open with the driver unpowered or the BMS output released; (6) coil supply from the 4S pack, 12.0–16.8 V. Pick-up inrush at power-on is about 3.6 A for 75 ms before the servos run and is not in the current study. The TinyBMS output pin and its logic level are to be confirmed from the Enepaq manual.
- **Current sensing (Jade's call for Craig's review):** the LEM sensor's 3.3 % accuracy and 70 Hz bandwidth miss the approved limit's ±2 % and ≥ 100 Hz (section 11). Conservative choice: the **two-level limit keeps its ±2 %, ≥ 100 Hz requirement on a separate main-feed sensor** (requirement only, part TBD, for the fabricator), and the TinyBMS sensor is the cross-check and the BMS's own measurement. The alternative, using the LEM sensor for the limit, would loosen the sustained limit to about ±3.3 % (a 100 A setting could pass about 103 A) and sample at 70 Hz bandwidth, so Craig's numbers would change; not taken.
- **Settings (requirements):** 4 cells, Li-ion; charge cut 4.20 V per cell; discharge cut about 3.0 V (12.0 V); a discharge overcurrent trip above the 120 A firmware fault bin with a delay (value TBD, set in B31) so the firmware limit and then the 125 A fuse act first; pack temperature inputs on the pack (two inputs). Link to the ESP32-S3: UART, MODBUS or CAN through the Enepaq converter, or Bluetooth through its module (datasheet); all three S3 UARTs are on servo lines, so as before the link goes over CAN (TWAI plus a transceiver) or through the SBC; protocol document not read, pins TBD. The BMS is not in the E-stop path.
- **BMS trip versus the controlled stop (open, flagged):** a BMS trip (cell fault, overtemperature, overcurrent) opens the contactor at once: an instant cut with no controlled lowering. The power-loss lowering from the reserve bank (`docs/GAIT_GAP_PROPOSAL.md` section 14) is what has to catch it, so the reserve bank must sit on the load side of the contactor; whether it does depends on the layout that needs-OK 1a leaves open.
- **Bench:** B31 (BMS trip opens the contactor, coil driver, clamp and balancing) and the retargeted B24. **Still open (not solved here):** needs-OK 1a, the contactor and the five fuse blocks have no home (`docs/DECISIONS.md`).

**BMS (history: the DALY review of 9:55 PM PT; superseded at 11:11 PM PT, the table and bullets below no longer describe the design)**

| Candidate | Continuous / protection | Balancing | Port | Mass, size | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **DALY Smart Active Balance 4S-8S 200 A (R24TM-200A family)** | 200 A continuous, 300 A discharge protection, 600 A short circuit (DALY manual) | active, 1.1 ± 0.2 A | UART, CAN / RS485, Bluetooth, 2 NTC, switch | 375 g (manual), 176.7 × 66 × 21 mm | **chosen**: 1.73 × the 115.9 A bound, 1.6 × the 125 A fuse |
| DALY Smart Active Balance 4S-8S 150 A | 150 A continuous | active | same | 320 g | 1.31 ×: below the 1.50 × target; 55 g lighter |
| DALY passive 4S 200 A | 200 A | passive, about 30 mA | UART, BT | listings disagree (275 g to 1.86 kg) | no datasheet depth, passive balance |
| JBD 4S 150 A | 150 A | passive | UART, BT | not compared | same margin problem, passive |
| JK PB series | 200 A class | active | CAN, RS485 | not compared | starts at 7S: does not support 4S |
| REC Q, Orion, EMUS, Electrodacus | contactor or controller type, no 4S MOSFET path at this rating | various | CAN | n/a | not a drop-in 4S BMS (REC Q needs 5 cells or more) |

- (DALY, superseded) **Honest caveat:** DALY is a volume brand, not a premium one. No premium-brand 4S MOSFET BMS with a datasheet at 136 A or more (1.17 × the 115.9 A bound; was 135 A), 1 A active balancing and a readable port was found; the DALY manual is the only datasheet-grade source for that combination. The manual gives no main-circuit resistance and no current-sense accuracy: **B24 measures the voltage drop at 100 A** (a resistance near 20 mΩ would dissipate 269 W at 115.9 A; the part is expected to be far lower, but it is not documented).
- (DALY, superseded) **Mass conflict:** the DALY manual says 375 g, OnVOLT 350 g, Amazon and Banggood 275 g. The manual value is used (section 12); weigh the part (B9).
- (DALY, superseded) **Price:** EUR 113.38 at OnVOLT (in stock, 2026-12-09) = $123.36 at the ECB rate 1.088; the US Amazon listing shows no offer. Import, VAT and shipping extra.
- (DALY, superseded) **Settings to configure over the app or the UART (requirements):** 4 cells, Li-ion; charge cut 4.20 V per cell; discharge cut about 3.0 V (12.0 V), below the converters' 12.5 V working cutoff so the BMS is the last resort; discharge overcurrent left at the factory 300 A (the 125 A fuse opens first); temperature probes on the pack. The BMS sits in series with the main feed ahead of the contactor, so the contactor and fuse see its on-resistance drop.
- (DALY, superseded) **Link to the ESP32-S3:** the S3's three UARTs are all assigned to servo lines, so the BMS data go over **CAN (the S3's TWAI controller with an external transceiver, two free GPIOs, pins TBD)** or through the SBC (Bluetooth or USB-UART). Read-only: pack voltage, cell voltages, current, temperatures, state of charge. The BMS is **not** in the E-stop path and does not replace the state-of-charge TBD above. Daly UART protocol (0x90 frame set) has open-source ESP32 libraries; the CAN frame set must be confirmed with DALY.

**Contactor rating check (replaces the "check against 114.7 A" flag; 115.9 A after the knee change).** The Albright SW80 is rated 100 A interrupted and 125 A uninterrupted: the 115.9 A all-stall bound is above its interrupt rating, so it fails. The Gigavac GV200MAB-1 is rated 500+ A at 12–800 V DC, contact resistance 0.4 mΩ maximum at rated carry current (at most about 5 W at 115.9 A), 380 g, hermetic; coil 'M' 12/24 V PWM, maximum coil voltage 36 V (the pack reaches 16.8 V), pick-up at 8.5 V or less with 3.6 A for 75 ms, hold 0.13 A at 12 V. Two items remain **open**: the DC break rating at 125 A or more is a chart on the datasheet and must be confirmed with Gigavac, and the E-stop switch in the coil loop must carry the 3.6 A pick-up at 16.8 V DC (the stand-in switch is rated AC 10 A; its DC rating is TBD). Chain of ratings (TinyBMS in contactor mode, 11:11 PM PT; was the DALY 200 A): contactor 500 A > 125 A MEGA fuse (opens first) < 130 A 2 AWG main feed; the TinyBMS's own 150 A switches (10 s) are not in the load path. The fuse is the protective element, not the BMS.

**Firmware current budget.** Was: at most 100 A battery side (80 % of the 125 A fuse, a proposal still awaiting Craig's OK). **Superseded at 11:00 PM PT: Craig approved the two-level limit** (100 A on a 10 s average, peaks up to the bound for at most 2 s; section 11). Study: `docs/CURRENT_LIMIT_STUDY.md`. The BMS does not change it: the TinyBMS overcurrent trip is not a servo limit and is set above the 120 A fault bin (section 5, BMS change). The TinyBMS sensor reading over its link is the cross-check on the main-feed sensor (3.3 %, 70 Hz, datasheet).

## 6. Brain

> **Craig's spec:** "BRAIN: Onboard SBC (Jetson Nano class or equivalent). Dual-mode: LOCAL profile locks to Ollama endpoint on home network for privacy/offline; TRAVEL profile opens cloud fallback with automatic failover to whichever answers first. One toggle in companion app switches profiles. Motion controller stays separate from inference so slow inference never stalls a step."

- **SBC:** NVIDIA Jetson Orin Nano class (Craig: "Jetson Nano class or equivalent"). Stand-in: the Jetson Orin Nano Super Developer Kit (103 × 90.5 × 34.8 mm; datasheet 7–25 W), **not selected**. **Power (Craig-approved, voice call 2026-12-09): the dev kit takes its power at the DC jack, 9–20 V, 4.2 A maximum** (Jetson Orin Nano Developer Kit Carrier Board Specification section 1.2 and Table 5-2 DCJ_IN, quoted by NVIDIA at [forums.developer.nvidia.com](https://forums.developer.nvidia.com/t/power-supply-for-jetson-orin-nano/362326)); it is **not** fed from a 5 V rail. It has its own converter branch trimmed to 12.0 V (11.52–12.46 V worst case, inside 9–20 V), 5 A output fuse. A bare module on a custom carrier needs that carrier's own input spec (module supply 5–20 V per the same thread); carrier, heat sink and their mass **TBD**.
- **LOCAL profile:** inference requests go only to an Ollama endpoint on the home network; no cloud traffic. Ollama binds 127.0.0.1:11434 by default; a LAN endpoint needs `OLLAMA_HOST=0.0.0.0:11434` on the serving machine and Ollama has no built-in authentication, so the endpoint must be limited to the home network (firewall or authenticating reverse proxy) ([Ollama FAQ](https://docs.ollama.com/faq)). Behavior with no endpoint reachable: offline, no fallback (privacy profile).
- **TRAVEL profile:** cloud fallback enabled, with **automatic failover to whichever answers first** (request sent to the local endpoint, if reachable, and the cloud provider; the first complete answer is used). Cloud provider, timeouts and cancellation of the slower request: **TBD**.
- **Profile toggle:** one toggle in the **companion app** switches LOCAL / TRAVEL. The app is not in this repo; its platform and the SBC link (Wi-Fi/Bluetooth) are **TBD**. Default at power-up: **Craig-approved (t331u)** LOCAL (privacy-first).
- **SBC per size (Craig-approved, 2026-12-09):** M, L and HD use the Orin Nano Super Developer Kit; **S uses a bare Orin Nano 8 GB module on a compact carrier** (carrier TBD) to fix the S torso overflow.
- **Power profile (Craig-approved, 2026-12-09; requirement):** the SBC runs in its 7 W mode whenever it is not running inference and switches to 25 W (or MAXN SUPER) only for inference. Thermal and runtime effect, review estimate (not re-simulated): PCM hold about 44–47 min and standing runtime about 55–64 min.
- **SBC-to-ESP32-S3 link (Craig-approved, 2026-12-09):** USB from an SBC host port to the S3's native USB (GPIO 19 and 20), which it shares with the console; the firmware decision (console and link on one USB CDC port, or the console moved) stays **open**. **VBUS back-feed:** the SBC's USB host port supplies 5 V on VBUS; it must not reach the DevKitC-1 5 V net, which the 5 V logic converter already feeds. Use a cable or adapter with VBUS not connected (data and ground only), or a VBUS isolation diode, and check on the bench that the 5 V rail does not rise with the SBC powered and the logic converter off.
- **Separation of motion and inference:** the ESP32-S3 closes the 10 ms motion loop (`LOOP_PERIOD_MS = 10`) on its own; the SBC never sits in that loop, so slow inference cannot stall a step. This matches `LOCKS.md` gate 4 ("Gait loop must not wait on a cloud API"). SBC-to-ESP32 interface: native USB (above), because all three ESP32-S3 UARTs are used by the servo lines (section 10).

## 7. Jaw / lip-sync

> **Craig's spec:** "JAW/LIP-SYNC: Jaw servo driven by audio waveform in real time from SBC. Mouth opens/closes with syllables. LED pupil glow pulses on beat."

- **Jaw servo:** **Craig-approved (t331u)** 1 × Feetech STS3032, 6 V, ID 70 (jaw mass and torque not drawn; a small hinged jaw is within 1.5 kg·cm rated, unverified).
- **Signal path:** the SBC computes the audio envelope in real time and sends jaw targets to the ESP32-S3, which writes the jaw servo on the STS bus. The ESP32 keeps the bus timing; the SBC never writes the bus directly. Update rate and latency: **TBD**.
- **Mouth opens and closes with syllables:** syllable rate against the STS3032's speed is **TBD** (speed not extracted; check before claiming sync).
- **Pupil glow pulses on beat:** shared with section 4.

## 8. Emergency stop

> **Craig's spec:** "EMERGENCY STOP: Physical hardware kill switch on torso cutting all power instantly, independent of firmware and both controller lines."

- **Requirement (Craig, extended to the third line by the original brief):** a physical kill switch on the torso cuts **all power** (every converter: the servo branches, the SBC branch and the logic converter), instantly, and works **independent of firmware and of all three controller lines** (the two STS bus branches and the Dynamixel data line).
- **Implementation (Craig-approved, t331u):** the switch breaks the **battery main feed** upstream of every converter. Either the switch carries the main current itself, or it sits in the coil loop of a normally-open DC contactor that is held closed only through the switch (opening the switch drops the contactor with no firmware involved). Rating: ≥ 125 A continuous DC and a DC break rating ≥ 125 A at ≥ 16.8 V (the 125 A fuse opens first and the contactor must be able to break a fault up to that). Part selected 2026-12-09: Gigavac GV200MAB-1 (500+ A; section 5, contactor check; its DC break curve and the switch's DC coil rating are open). The Albright SW80 (100 A interrupt) is the superseded fallback. No GPIO, MCU, SBC or bus signal is in this path.
- **Contactor coil driver (11:11 PM PT, requirement):** the TinyBMS opens the contactor on a BMS trip through a coil driver (section 5, "BMS change"); the full-cut chain above (controlled stop, watchdog, service disconnect) stays in the coil loop, so it can still open the contactor with no firmware or BMS involved. Part TBD (fabricator).
- **Convention (mirrors Craig's DittoBot convention by reference only, no ratings copied):** normally-closed, break-to-open, series; one-way until manually reset; no firmware re-enable.
- `SERVO_ENABLE` (GPIO 5, `pinout.md`) stays as a *secondary*, firmware-controlled enable. It is not the E-stop. `LOCKS.md` frozen item 5 ("E-stop cuts servo enable") is met a fortiori: cutting the battery feed also removes servo power.
- Main feed 2 AWG with a 125 A main fuse (100 A before the 2026-12-09 switch; Craig-approved, t327u; section 11).

**Revised by Craig's decision of 2026-12-09 11:23 PM PT: the kill switch is a controlled stop, not an instant total cut** (like stop category 1 of IEC 60204-1, power removed after a controlled stop, rather than category 0; the standard was not read, the names are used by analogy). On a press: (1) all **non-leg** loads (SBC, arms, hands, head and face, 6 V toe/arm branches) are cut at once by a contactor in their feeds, with no firmware involved; (2) the **leg** branches (two hip/knee, two ankle) and the logic converter stay powered from the reserve capacitor bank and run the controlled lowering of the knees (stance to 90° at 30°/s, 2 s hold, 90° to 135° at 10°/s, then torque off); (3) at the end of the lowering the leg-branch contactor opens: full cut; (4) a hardware **max-time watchdog** forces the full cut **15 s** after the press (Jade's call for Craig's review; the longest lowering is 9.02 s). A separate **manual service disconnect** (Jade's call for Craig's review) cuts everything instantly, including the reserve bank, for maintenance and fire; the bank is discharged by a switched discharge resistor (below 5 V in 60 s) and a bleeder. Details, bank sizes and the discharge spec: `docs/GAIT_GAP_PROPOSAL.md` section 14.3 and 14.4; bench: `docs/BENCH_PROCEDURES.md` B30. The requirement quoted above is kept as Craig's original wording; this paragraph is the revision. `LOCKS.md` is updated to the same wording (the earlier gap is closed).

## 9. Voice

> **Craig's spec:** "VOICE: Chest-cavity speaker array."

- **Chest-cavity speaker array** driven by the SBC (TTS, the spoken dock status lines of section 1, lip-sync audio of section 7).
- Driver count, size, amplifier and enclosure volume: **TBD**. **Craig-approved (t331u):** two small full-range drivers as the minimum array. Mass in the guess line of section 12; volume competes with the torso contents (section 14 item i).

---

## 10. Actuator tiers and rails (per-joint log)

Rails: **12 V class** (four branches, 11.5 V), **6 V** (five branches), a 12.0 V SBC branch, and 5 V / 3.3 V logic. All are downstream of the hardware kill switch (section 8). No two converters feed the same load (section 11).

| Joint group | Count | Servo | Rail | Basis | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Hip pitch | 2 | Dynamixel MX-64AT | 12 V | MX-64 10.0–14.8 V, stall 6.0 N·m / 4.1 A at 12 V ([ROBOTIS MX-64](https://emanual.robotis.com/docs/en/dxl/mx/mx-64/)) | class Craig-decided; kept MX-64AT in the 2026-12-09 switch (speed; not a cost tradeoff) |
| Hip roll | 2 | Dynamixel XM540-W270-T | 12 V | 10.0–14.8 V, stall 10.6 N·m / 4.4 A at 12 V, 165 g, 33.5 × 58.5 × 44 mm ([ROBOTIS XM540-W270](https://emanual.robotis.com/docs/en/dxl/x/xm540-w270/)) | Craig-decided (conditional switch met, 2026-12-09); unchanged by the knee change |
| Hip yaw | 2 | Dynamixel XM430-W350-T | 12 V | 10.0–14.8 V, stall 4.1 N·m / 2.3 A at 12 V, 82 g, 28.5 × 46.5 × 34 mm ([ROBOTIS XM430-W350](https://emanual.robotis.com/docs/en/dxl/x/xm430-w350/)) | Craig-decided (best parts, 2026-12-09) |
| Knee | 2 | Dynamixel **XH540-W150-T** | 12 V | 10.0–14.8 V, stall **7.1 N·m / 4.9 A** at 12 V (6.6 N·m at 11.1 V, 8.5 N·m at 14.8 V), **70 rpm** no load, 165 g, 33.5 × 58.5 × 44 mm (the robotis.us page says 45 mm), estimated continuous 1.42 N·m ([ROBOTIS XH540-W150](https://emanual.robotis.com/docs/en/dxl/x/xh540-w150/), [robotis.us, $620.89](https://robotis.us/products/dynamixel-xh540-w150-t)); against the XM540-W270-T: 0.67 × the stall torque, 2.3 × the speed, +0.5 A. Straighter stance and the passive spring assist kept, resized in the gait-gap proposal (`cad/knee_assist.scad`, see the DECISIONS entry) | **Craig-approved 2026-12-09 (10:17 PM PT)**; replaces the XM540-W270-T of the 9:37 PM switch |
| Ankle pitch, ankle roll | 4 | Feetech STS3250 | 12 V | rated 6–12 V, stall 50 kg·cm / 4.2 A, 74.5 g, same envelope as the C018 (BABSCO page) | Craig-decided (conditional switch met, 2026-12-09) |
| Shoulder pitch, roll | 4 | Dynamixel MX-64AT | 12 V | as hip | Craig-approved (t327u) |
| Shoulder yaw | 2 | Dynamixel XM430-W350-T | 12 V | as hip yaw; needs two arm branches (10.5 A per arm) | Craig-decided (9:39–9:40 PM, 2026-12-09) |
| Elbow | 2 | Feetech STS3215 | 6 V | rated 4 kg·cm at 6 V vs 1.8 kg·cm (2.2×) | Craig-approved (t327u) |
| Forearm roll, wrist ×2, fingers, thumbs, toes, head yaw | 47 | Feetech STS3032 | 6 V | 4.8–6 V product page / 4–7.4 V spec | Craig-decided (t322u, t323u) |
| Eyes | 2 | Feetech STS3032 | 6 V | section 4 | Craig's spec; servo class **Craig-approved (t331u)** |
| Jaw | 1 | Feetech STS3032 | 6 V | section 7 | Craig's spec; servo class **Craig-approved (t331u)** |
| Neck tilt | 1 | Feetech STS3215 | 6 V | section 4 torque estimate | Craig's spec; servo class **Craig-approved (t331u)** |

Counts: 14 Dynamixel (6 MX-64AT, 2 XM540-W270-T hip roll, 2 XH540-W150-T knee, 4 XM430-W350-T), 4 STS3250, 3 STS3215, 50 STS3032 = **71 servos** (67 frame + 4 face). Face servos are not in the 66/67 frame-DoF count.

- **Third controller line:** Dynamixel TTL half-duplex chain, data only, power from the 12 V rail (Craig-decided). It uses the third of the ESP32-S3's three UARTs ([datasheet §4.2.1.1](https://documentation.espressif.com/esp32_s3_datasheet_en.pdf)); every MX-64 is flashed to MX(2.0) firmware so one Protocol 2.0 driver covers the chain (Craig-approved, t327u). Pins and servo IDs for all three lines: `docs/pinout.md`. Console moves to USB; the SBC link needs another interface (**TBD**).
- **Connectors and topology:** XM540, XH540 and XM430 use the X-series JST EHR-03 TTL connector, the MX-64AT a Molex 3-pin; Molex-to-JST hybrid cables **TBD**. The Dynamixel line is a star (Craig-approved 2026-12-09): one passive TTL hub (ROBOTIS 3P Extension PCB) with one spur per limb (2 legs, 2 arms) and one to the controller buffer; VDD must not pass through the hub, because each limb's servos are powered from their own 12 V branch (carry GND and DATA only).
- **New actuator class (gate 6):** Dynamixel accepted as a new class (Craig-approved, t327u). Bring-up order: STS3250 ankles and STS3215, STS3032 extremities, XM430, MX-64, then XM540 and the XH540 knees (the knee is the highest-current Dynamixel joint at 4.9 A), each after the previous class's fuse and stall current are on the card. The MX-64AT needs the MX(2.0) firmware; the XM540, XH540 and XM430 are Protocol 2.0 natively.
- **Continuous torque:** for the XM540-W270-T, XH540-W150-T (ROBOTIS America estimate 1.42 N·m, 20 % of stall) and XM430-W350-T the repo has no measured continuous figure (sim/ not re-run). ROBOTIS America gives an estimated rated (continuous) torque of 20 % of stall for the parts of the previous baseline: MX-64AT 1.2 N·m (12.2 kg·cm), XL430 0.28 N·m (2.9 kg·cm) ([MX-64AT](https://robotis.us/products/dynamixel-mx-64at), [XL430](https://robotis.us/products/dynamixel-xl430-w250-t)).
- **Bearing load:** MX-64AT radial limit 40 N, axial 20 N (ROBOTIS America). Every Dynamixel leg and shoulder joint gets its own load-bearing pivot; the servo supplies torque only (Craig-approved, t327u). Pivot design: Phase 4.

## 11. Power architecture, harness, fusing and E-stop current (Craig-approved, t327u; converters, fuses and SBC supply revised by Craig-approved electrical fixes, voice call 2026-12-09)

> **6S change (2026-12-09; `docs/POWER_6S.md` sections 3–6).** Bus 18.0–25.2 V. The 12 converters, setpoints, trims and every fuse value stay (TDK input 10–53 V); the two 12 V hip/knee branches become hip branches (10.8 A bound); the AK45-10 knees take two new feeds from the bus bar, 15 A ATO on 10 AWG each (32 fuse positions, was 30). Main fuse 125 A MEGA and 2 AWG feed kept (bound 91.6 A with logic). **Current limit at 6S:** HD-S (Craig, 11:55 PM PT; S and M if their 6S1P packs are approved): 50 A sustained, never above 60 A, all shedding at once above 60 A, latched stop if still above 60 A after step 3. HD-M, L, HD (Jade's call for Craig's review): 1,200 W sustained (66.7 A at 18.0 V), 2 s peaks up to the 91.6 A bound, same shedding order, latch on a 100 ms bin above 95 A. The 4S text below is the 4S record.

Ampacity source: the AWG tables at [rftools.io](https://rftools.io/reference/values/awg-wire-gauge/) and [Telewire Technologies](https://www.telewiretech.com/blogs/technical-resources/a-guide-to-awg-american-wire-gauge-for-custom-cable-wire-harness-assemblies), using the conservative **bundled power-transmission column** (2 AWG 130 A, 4 AWG 60 A, 6 AWG 37 A, 8 AWG 24 A, 10 AWG 15 A, 12 AWG 9.3 A).

**Architecture.** Battery → hardware kill switch / contactor (section 8) → 125 A main fuse (100 A in the previous baseline) → bus bar; the battery, contactor, main fuse and bus bar are co-located so the 2 AWG main feed is about 0.3 m (Craig-approved, 2026-12-09) → one **input fuse** → one **converter** → (12 V servo branches only: overvoltage cut-off) → one **output fuse** → the loads of that branch. Each converter feeds exactly one branch, so nothing is paralleled. Fuse distribution: **since Craig's 11:56 PM PT confirmation (needs-OK 1a), the custom two-board mini-blade PCB in the rear electronics pod** (30 Littelfuse 297 MINI fuses in Keystone 3568 holders, 4 oz copper; `docs/POWER_DIST_FIT_OPTIONS.md`), which replaces the five Blue Sea 5028 blocks (with cover, no negative bus, 30 A per circuit, 100 A per block, 32 V DC, 0.19 kg, [manufacturer page](https://www.bluesea.com/products/5028); Jade's call, 2026-12-09, replaced the 0.25 kg 5025; the returns land on the main negative bus bar); every blade fuse is a standard rating and ≤ 20 A, so none exceeds a circuit rating. The 12 V trunk (60 A) and the 36 A / 35 A 6 V fuses of the earlier draft are gone.

| Branch | Loads | Stall-sum bound | Converter (set) | Input fuse / wire | Output fuse / wire |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 12 V left hip/knee | hip yaw XM430 2.3 + hip roll XM540 4.4 + hip pitch MX-64 4.1 + knee **XH540 4.9** | **15.7 A** | 1 × 20 A, 11.5 V | 20 A / 8 AWG | 20 A / 8 AWG |
| 12 V left ankle | 2 × STS3250 4.2 | 8.4 A | 1 × 20 A, 11.5 V | 10 A / 10 AWG | 10 A / 10 AWG |
| 12 V right hip/knee | same | 15.7 A | 1 × 20 A, 11.5 V | 20 A / 8 AWG | 20 A / 8 AWG |
| 12 V right ankle | same | 8.4 A | 1 × 20 A, 11.5 V | 10 A / 10 AWG | 10 A / 10 AWG |
| 12 V left arm | shoulder yaw XM430 2.3 + pitch 4.1 + roll 4.1 | 10.5 A | 1 × 20 A, 11.5 V | 15 A / 10 AWG | 15 A / 10 AWG |
| 12 V right arm | same | 10.5 A | 1 × 20 A, 11.5 V | 15 A / 10 AWG | 15 A / 10 AWG |
| 6 V left hand pack | 16 STS3032 × 1.2 (15 + 1 thumb opposition, Craig-decided 2026-12-09 10:19 PM PT) | 19.2 A | 1 × 20 A, 6.0 V | 15 A / 10 AWG | 20 A / 8 AWG |
| 6 V right hand pack | 16 STS3032 × 1.2 (15 + 1 thumb opposition, Craig-decided 2026-12-09 10:19 PM PT) | 19.2 A | 1 × 20 A, 6.0 V | 15 A / 10 AWG | 20 A / 8 AWG |
| 6 V left toes + arm | toes 6.0 + arm 6.1 (elbow STS3215 and forearm STS3032) | 12.1 A | 1 × 20 A, 6.0 V | 7.5 A / 12 AWG | 15 A / 10 AWG, then 7.5 A / 12 AWG to toes and to arm |
| 6 V right toes + arm | same | 12.1 A | 1 × 20 A, 6.0 V | 7.5 A / 12 AWG | 15 A / 10 AWG, then 7.5 A / 12 AWG to toes and to arm |
| 6 V head and face | head yaw 1.2 + 2 eyes 2.4 + jaw 1.2 + neck tilt 2.5 | 7.3 A | 1 × 20 A, 6.0 V | 5 A / 12 AWG | 10 A / 10 AWG |
| SBC | Jetson Orin Nano class, 25 W mode | 4.2 A (jack maximum) | 1 × 20 A, 12.0 V | 7.5 A / 12 AWG | 5 A / 12 AWG |
| Logic | ESP32-S3 DevKitC-1 and IMU, 5 V | about 1 A (estimate) | 1 × 5 A, 5 V | 3 A / 12 AWG | 3 A / 12 AWG |

Branch sums: 12 V 69.2 A (= 2 × 15.7 + 2 × 8.4 + 2 × 10.5; 68.2 A with XM540 knees, 57.4 A in the previous baseline), 6 V 69.9 A (= 19.2 + 19.2 + 12.1 + 12.1 + 7.3; 67.5 A before the two thumb opposition servos). Battery main feed: 2 AWG, about 0.3 m, wire 130 A, 125 A MEGA main fuse; battery-side all-stall bound about 117.2 A at 12.0 V (115.9 A before the two thumb opposition servos) and an assumed 90 % converter efficiency ((69.2 × 11.5 + 69.9 × 6.0 + 4.2 × 12.0) ÷ 0.9 ÷ 12.0; previous baseline 102.7 A, XM540 knees 114.7 A), under the 125 A fuse by 6 % (117.2 / 125 = 93.8 %; was 7 % at 115.9 A). **Rechecks for the XH540 knees:** the 15.7 A hip/knee bound is 78.5 % of the 20 A converter rating and of the 20 A output fuse, so it stays under both and under the 20 A bundled ampacity of 8 AWG; the 20 A input fuse sees about 14.9 A at 12.5 V in (15.7 × 11.5 ÷ 0.97 ÷ 12.5, efficiency assumed, 14.4 A before); the 125 A fuse and 130 A feed stay above 115.9 A; the BMS requirement re-derives to 1.17 × 115.9 = 136 A (was 135 A) and the pack requirement to 1.2 × 115.9 = 139.1 A (was 137.6 A), both still met by the picks. The BMS was the DALY Smart Active Balance 200 A (1.73 × the bound) and is **now the Enepaq TinyBMS in contactor mode (11:11 PM PT): the load goes through the contactor, not the BMS, so the 136 A BMS requirement applies to the contactor path (GV200MAB-1, 500+ A) and the TinyBMS needs only its sensor range (±750 A channel)**; the check is in section 5 ("Best-battery and BMS review"). Fuse count 30 (26 before), which fills the five 6-circuit blocks.

**Firmware current limit: two-level (Craig-decided 2026-12-09, 11:00 PM PT; requirement, not implemented).** Replaces the static 100 A per-servo budget proposal. Study: `docs/CURRENT_LIMIT_STUDY.md` (no realistic case above about 75 A; the all-stall bound is 117.2 A, 117.6 A with the 5 W logic supply; 117.9 A in `bom/current_study.py` with the 2.7 W contactor-hold, BMS and sensor load added at 11:11 PM PT, still 2.1 A under the 120 A fault bin). Firmware detail: `firmware/NOTES.md`, "Two-level battery current limit". Bench test: B27.

- **Sustained limit:** battery-side current averaged over a sliding **10 s window** ≤ **100 A** (80 % of the 125 A MEGA fuse; 1,200 W at the 12.0 V pack floor). Window built from 100 ms bins (100 bins), sampled at ≥ 100 Hz in the 100 Hz loop.
- **Peak allowance:** instantaneous current above 100 A is allowed for at most **2 s** per event, up to the all-stall bound. The peak timer starts when the 100 ms bin exceeds 100 A and runs while it stays above 95 A; at 2.0 s it triggers shedding. It re-arms only after the bin stays below 95 A for 1 s **and** the 10 s average is below 90 A, so back-to-back 2 s peaks cannot hold the average above 100 A.
- **Per-servo limits:** left at each servo's full rating (no static cut), so every joint keeps its stall torque in normal use and the 1.5× deep-bend margin stands.
- **Shedding (when the 10 s average reaches 100 A or the peak timer expires), in Craig's order, one step every 0.5 s while still over:** step 1, hands and small 6 V servos (32 finger and thumb STS3032, 10 toes, wrists, forearm rolls, head yaw, eyes, jaw, neck tilt) to **50 %** of their current or torque limit (up to about 18 A battery side if all were at stall); step 2, those to **30 %** and the arms (shoulder XM430 / MX-64, elbow STS3215) to **70 %** (up to about 15 A more); step 3, the legs (hip, knee, ankle) to **85 %** (up to about 8 A more; the floor for the legs, which keeps 1.28× on the 90° bend). Savings are upper estimates: a cap only cuts current on a servo that is drawing above it.
- **Recovery hysteresis:** unshed one step at a time in reverse order (legs first, hands last) when the 10 s average is below **90 A** and the 100 ms bin below **95 A** for 2 s, with 2 s between steps; limits ramp back at 10 % of rating per second, not in one jump.
- **Fault:** a 100 ms bin above **120 A** (above the stall-sum bound, so a wiring fault, not a load) applies step 3 at once and latches a fault for the operator; the 125 A fuse remains the protective element (it does not open below 100 % of rating, at least 4 h per Littelfuse).
- **Measurement:** primary, a main-feed current sensor between the bus bar and the converter input fuses: **part TBD** (requirement: bidirectional ±150 A or more, at least 100 Hz bandwidth, ±2 % of reading, isolated Hall or high-side shunt with an output the ESP32-S3 can read; for the fabricator to source). Cross-check, the TinyBMS pack current from its Hall sensor (LEM DHAB S/133, datasheet accuracy 3.3 %, bandwidth 70 Hz: it **misses** the ±2 % and 100 Hz of this limit, so it is the cross-check only and the main-feed sensor stays a separate part; Jade's call for Craig's review, 11:11 PM PT) over the TinyBMS link (pins TBD). Fallback if the sensor is not fitted: an estimate from Dynamixel Present Current (address 126) on the 12 V servos plus the STS load reading (current reporting unverified, B20) plus 30 W for SBC and logic, converted at 90 % efficiency and 12.0 V, **with a +10 % bias**; the fallback must be flagged in the log.
- **Register support (unverified, bench):** Dynamixel Current Limit (38) or Goal Current on the XM540, XH540 and XM430 (ROBOTIS control table), the MX(2.0) equivalent on the MX-64AT, and the STS torque limit; the hand module already caps STS torque.
- **AK60-6 caveat:** if the AK60-6 + 6S knee proposal (cfff253; being fit-checked by another job, **not** in the design) is ever adopted, the bound becomes about 99.9 A at 18 V on the board rating but **about 137.5 A if the 22.7 A vendor peak is all DC**, over the 125 A fuse. The limit would then need re-deriving for 6S, preferably in watts (about 1,200 W sustained), and the knee DC current measured first.
- The V0.8 firmware does none of this; no firmware code has been changed (Craig: spec only).

**Fuse rule (Craig-approved, voice call 2026-12-09).** Every fuse is a standard rating, at or above its branch stall-sum bound (no fuse below the expected stall draw, so no nuisance trip), at or below the wire ampacity, and at or below the 30 A circuit rating of the block. In the previous baseline the 20 A and 10 A leg/arm fuses sat 4.7 % and 4.2 % above their bounds; now the hip/knee 20 A fuses sit 32 % above 15.2 A, the ankle 10 A fuses 19 % above 8.4 A and the arm 15 A fuses 43 % above 10.5 A; the bounds assume every joint of a branch stalls at once. Where a branch would need more than 30 A, it is split into branches (the 36.0 A hand pack became two 18.0 A packs; the 31.5 A "6 V-B" became three branches).

**12 V converter requirement spec (any substitute must meet all):** adjustable to 11.5 V; worst-case output **≤ 12.0 V** (STS3250 rating on the ankle branches; the XL430 limit of the previous baseline; the MX-64AT, XM540, XH540 and XM430 accept 10.0–14.8 V) including setpoint, line, load, temperature and trim-resistor tolerance; current rating ≥ the branch bound (15.7 A hip/knee, 8.4 A ankle, 10.5 A arms); input window covering 12.5 V (pack cutoff) to 16.8 V with a regulated output at 12.5 V in; **not paralleled**; input fuse option ≤ 30 A. **6 V converter spec:** 6.0 V, worst case ≤ 7.4 V (STS3215 C001 rating; STS3032 at the repo's 6 V rail), ≥ 19.2 A for a hand pack (16 STS3032 with the thumb opposition servo; was 18.0 A), ≥ 12.1 A for toes + arm, ≥ 7.3 A for head and face. **SBC converter spec:** output inside the board's input window (dev kit jack 9–20 V), ≥ 4.2 A.

**Worst-case 12 V output (stand-in TDK-Lambda i6A4W020A033V-001-R, [datasheet](https://product.tdk.com/system/files/dam/doc/product/power/switching-power/dc-dc-converter/specification/i6a4w_spec.pdf)):** trim resistor Rup = Vref × F / (Vo − Vo,nom) − G with Vref 0.6 V, F 36,500 Ω, G 511 Ω, Vo,nom 2.59 V (datasheet values; the datasheet table gives 1.82 kΩ for 12 V). For 11.5 V Rup = 1,947 Ω → **1.95 kΩ, 0.1 %** gives 11.489 V (11.482–11.496 V over the resistor tolerance). The datasheet output tolerance is ±4 % **over all rated input voltage, load and temperature to end of life**, so the worst case is 11.496 × 1.04 = **11.96 V ≤ 12.0 V** (margin 0.04 V). 6.0 V: 5.90 kΩ, 0.1 % gives 6.006 V, worst case 6.25 V. SBC 12.0 V: 1.82 kΩ gives 11.985 V, worst case 12.47 V (jack window 9–20 V). Power at 11.5 V × 20 A = 230 W ≤ the 250 W rating. The part has no overvoltage protection of its own; the **OVP is kept**: one PN Labs Protect per 12 V branch output ([page](https://pnlabs.ca/shop/protect-5-30v-dc-power-protection-module); OVC Res = (OVC − 1.95)/2.89 kΩ, so 12.0 V is 3.48 kΩ), trip set to 12.0 V. Its stated 3 % accuracy (11.64–12.36 V) overlaps the converter worst case, so **set the trip by measurement** with a bench supply (it must trip between 11.9 V and 12.0 V and not at 11.7 V) rather than from the equation.

**Not verified (flagged, `POLISH_NOTES.md`):** the headroom at 12.5 V in and 15.7 A (hip/knee branch, 15.2 A before the XH540 knees; 19.1 A in the previous baseline) (no numeric dropout in the datasheet; bench check with a supply at 12.5 V); the OVP trip band; the input-current figures above (efficiency 97 % at 11.5 V, 90 % at 6 V assumed; the 20 A part's datasheet range is 90–97 %); lead time (22 weeks quoted by Newark, 30 weeks by OnlineComponents); the logic converter stand-in is now the Pololu D36V28F5 (the earlier D24V50F5 "backorder" note was wrong; check stock when ordering).

- At 90 % converter efficiency the all-stalled battery bound was 102.7 A against the earlier 100 A fuse; since the 2026-12-09 switch it is about 114.7 A (115.9 A with the XH540 knees) against the 125 A fuse (above); the fuse stays below the 130 A wire. Standard-size fuse parts and the bus bar (≥ 100 A, ≥ 32 V DC) are **TBD**; the stand-ins are named in this section. Priced stand-ins, the requirement spec each substitute must meet and the TBD guidance are in `docs/BOM.md`.
- **Copper mass, re-derived from the branch layout (Craig-approved, 2026-12-09):** runs as in `docs/BOM.md` (main feed 0.3 m of 2 AWG; 3.6 m of 8 AWG, 8.4 m of 10 AWG and 3.6 m of 12 AWG branch wire, each with its return conductor), 8.96 g/cm³: (0.3 × 33.6 + 3.6 × 8.37 + 8.4 × 5.26 + 3.6 × 3.31) × 2 = 192.6 cm³ = **about 1.73 kg at S** (1.98 kg at M, 2.24 kg at L and HD, scaled by s). Insulation **TBD** (guess +34 % at the high end, about 2.31 kg at S). The earlier 818 g counted one conductor on the earlier run lengths. These are estimates.

## 12. Mass budget against the 27.2 kg (60 lb) limit (ESTIMATE, not measured)

| Item | Low (g) | High (g) | Basis |
| :--- | :--- | :--- | :--- |
| Frame servos: 10 MX-64AT, 4 XL430, 2 STS3215, 4 C018, 47 STS3032 | 2,849 | 2,849 | 135, 57.2, 55, 55, 20 g each |
| Face servos: 2 eyes + jaw (STS3032), neck tilt (STS3215) | 115 | 115 | 3 × 20 + 55 g |
| Printed frame as drawn: femurs 114, 6 other bars 292, hip and shoulder blocks 579 (stacked layout, 120.57 cm³ each), toes 9, fingers 65, palms 46, forefeet 26 | 1,131 | 1,131 | STL volume × 1.20 g/cm³ (`SCALE.md`) |
| Undrawn structure (pelvis, torso, heels, ankles) | 123 | 318 | guess |
| Torso servo pack | 100 | 200 | guess |
| Bowden sheaths | 103 | 103 | `SCALE.md` |
| Tendon lines, pins, fasteners | 60 | 110 | guess |
| ESP32-S3, IMU, signal wiring | 120 | 220 | guess |
| Harness copper (+ insulation, high) | 818 | 1,096 | section 11 |
| Converters, fuses, kill switch / contactor, BMS | 300 | 600 | **guess** (previous baseline; replaced after the 2026-12-09 follow-up by the bottom-up 2,356–2,686 g below) |
| Aluminum heat spreaders, 1.5 mm, under 20 servos | 148 | 148 | section 2 (Craig-approved, t331u) |
| SBC module | 28 | 28 | carrier and heat sink **TBD** |
| PCM brick | 429 | 429 | section 2; Phase 3 sim needs ≥ 376 g for 30 min (Craig-approved, t331u: fixed at 429 g) |
| Battery cells | 327 | 480 | section 5 |
| Skin | 444 | 789 | section 13 |
| Skin snap magnets and steel discs, 40 points | 55 | 55 | section 3 (count Craig-approved, t331u) |
| Knee assist springs, cords and drums ×2 | 15 | 40 | `cad/knee_assist.scad` (drum + anchor ≈ 8 g each side) + spring and cord; **guess** |
| Tendon take-up carriers and springs ×40 | 40 | 90 | `cad/tendon_takeup.scad` (0.94 cm³ housing + slider + spring ≈ 1.6 g each); **guess** |
| Speakers, eye shells / LEDs / lenses, IR receivers and beacon parts, fan, dock contacts | 50 | 150 | **guess**; parts not selected |
| **Total** | **7,254** | **8,950** | |

- **Previous baseline:** the table above (7,254–8,950 g at S, before the 2026-12-09 switch). The table's totals stay as the baseline; the post-switch budget follows.
- **Knee change, mass effect: none (Craig-approved 2026-12-09, 10:17 PM PT).** The XH540-W150-T is 165 g like the XM540-W270-T it replaces (ROBOTIS e-Manual), so the servo delta, the per-size masses and the HD margin below are unchanged. The knee spring assist is resized in the gait-gap proposal; its drum and cord mass is inside the existing generic printed and hardware lines and was not re-counted (estimate, not measured).
- **Post-switch budget (estimate; Craig-approved follow-up, 2026-12-09 9:55 PM PT).** Reproducible with `python bom/mass_budget.py` (it reads the generic lines of `sim/variants.py` and applies the corrections below, each with its source); `test/test_mass.py` fails if this block differs from the script. **The earlier post-switch figures (S 8.55–10.21, M 9.53–11.44, L 10.75–12.94, HD 11.78–14.19 kg) were too low**: the 300–600 g "converters, fuses, kill switch, BMS" guess was carried forward although the selected hardware weighs 2,356–2,686 g (12 TDK converters 180 g, 6 OVP modules 168 g, GV200 contactor 380 g, five fuse blocks 950 g, BMS 375 g, plus about 300–630 g of guessed E-stop, MEGA fuse and holder, bus bars and lugs).

<!-- MASS:BEGIN (generated by bom/mass_budget.py) -->

**Per-size mass, skin on (estimate, kg)**

| Size | Low | High | Headroom to 27.2 kg (60 lb) at the high end | Published before this change |
| :--- | :--- | :--- | :--- | :--- |
| S | 10.91 | 12.94 | +14.26 | 8.55 to 10.21 |
| M | 11.93 | 14.17 | +13.03 | 9.53 to 11.44 |
| L | 13.37 | 15.85 | +11.35 | 10.75 to 12.94 |
| HD | 14.40 | 17.09 | +10.11 | 11.78 to 14.19 |
| HD-S | 12.15 | 14.40 | +12.80 | new size, never published |
| HD-M | 13.76 | 16.29 | +10.91 | new size, never published |

**From the published figure to the final one (low to high, kg)**

| Step | S | M | L | HD | HD-S | HD-M |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Published section 12 (reproduced from its own stated deltas) | 8.54 to 10.20 | 9.52 to 11.43 | 10.75 to 12.93 | 11.78 to 14.18 | 9.68 to 11.58 | 10.95 to 13.17 |
| 1. copper scaled by s (the publication subtracted an unscaled 818 g) | 8.54 to 10.20 | 9.40 to 11.27 | 10.67 to 12.62 | 11.70 to 13.86 | 9.92 to 11.65 | 11.07 to 13.07 |
| 2. + hip blocks at 140.58 cm3 (+48.03 g) | 8.59 to 10.25 | 9.45 to 11.31 | 10.72 to 12.66 | 11.75 to 13.91 | 9.97 to 11.69 | 11.11 to 13.12 |
| 3. bottom-up electrical hardware replaces the 300-600 g guess | 10.56 to 12.25 | 11.42 to 13.31 | 12.69 to 14.66 | 13.72 to 15.91 | 11.94 to 13.69 | 13.08 to 15.12 |
| 4. selected pack (S, M Rapid 490 g; L, HD, HD-M Nexus 900 g; HD-S 6S1P 450 g, estimate) | 10.72 to 12.26 | 11.58 to 13.32 | 12.96 to 14.94 | 13.99 to 16.19 | 11.91 to 13.67 | 13.36 to 15.39 |
| 5. Orin dev kit 175 g instead of the 28 g module (all but S) | 10.72 to 12.26 | 11.73 to 13.47 | 13.11 to 15.09 | 14.14 to 16.33 | 12.06 to 13.82 | 13.51 to 15.54 |
| 6. + thumb opposition, 2 x STS3032 at 20 g (+40 g) | 10.76 to 12.30 | 11.77 to 13.51 | 13.15 to 15.13 | 14.18 to 16.37 | 12.10 to 13.86 | 13.55 to 15.58 |
| 7. BMS change: TinyBMS 97 g + sensor 82 g + guessed sensor / driver / cables 40-120 g replace the DALY 375 g  | 10.61 to 12.23 | 11.61 to 13.43 | 12.99 to 15.05 | 14.03 to 16.30 | 11.95 to 13.78 | 13.39 to 15.51 |
| 8. Rear electronics pod (Craig 11:56 PM PT, needs-OK 1a): two EV100 contactors 260 g + mini-blade PCB 231 g replace the five Blue Sea 5028 blocks 950 g; backup bank (375 cm3 envelope) 420 g, pod shell 150-300 g and stop electronics 100-300 g added, all estimates | 10.82 to 12.79 | 11.82 to 14.00 | 13.21 to 15.61 | 14.24 to 16.86 | 12.16 to 14.34 | 13.60 to 16.07 |
| 9. 6S power system (AK45-10 knees; docs/POWER_6S.md): packs S and HD-S 6S1P 450 g, M 6S1P 450 g (needs Craig's OK), L, HD and HD-M Nexus 6S2P 900 g; knee feeds 10 AWG and two 15 A fuses = final (knee actuator mass not included: knee job) | 10.91 to 12.94 | 11.93 to 14.17 | 13.37 to 15.85 | 14.40 to 17.09 | 12.15 to 14.40 | 13.76 to 16.29 |

**Electrical hardware, bottom-up (g, same at every size): 2200 to 2610**

| Item | Low | High |
| :--- | :--- | :--- |
| TDK i6A4W converters x12 (15 g each, datasheet) | 180 | 180 |
| Pololu D36V28F5 logic converter (3.3 g) | 3.3 | 3.3 |
| PN Labs Protect OVP modules x6 (28 g, vendor page) | 168 | 168 |
| Gigavac GV200MAB-1 contactor (380 g, Sensata datasheet) | 380 | 380 |
| Blue Sea 5028 blade fuse blocks x5 (0.19 kg each, vendor spec; removed from the robot by the rear pod, Craig 11:56 PM PT: see POD) | 950 | 950 |
| Enepaq TinyBMS s516 150 A (97 g, Enepaq datasheet; replaces the 375 g DALY, Craig 11:11 PM PT) | 97 | 97 |
| TinyBMS current sensor LEM DHAB S/133 (82 g, LEM datasheet) | 82 | 82 |
| Main-feed current sensor, contactor coil driver and BMS cable kit (guess, parts TBD) | 40 | 120 |
| E-stop switch (guess) | 40 | 80 |
| 125 A MEGA fuse and holder (guess) | 100 | 150 |
| Bus bars (guess) | 100 | 250 |
| Ring terminals, lugs, heat shrink (guess) | 60 | 150 |

**Rear electronics pod, estimate (g, same at every size; Craig 11:56 PM PT, needs-OK 1a): 1161 to 1511, less the five Blue Sea 5028 blocks it replaces (950 g) = net +211 to +561 g**

| Item | Low | High |
| :--- | :--- | :--- |
| Rear pod: custom fuse/distribution PCB, two boards, with 30 Keystone 3568 holders and studs (estimate 231 g; replaces the five Blue Sea 5028 blocks, 950 g) | 231 | 231 |
| Rear pod: TE EV100AAANA group contactors x2 (130 g each, TE datasheet; controlled stop) | 260 | 260 |
| Rear pod: backup bank, 375 cm3 envelope, one 7S string of Maxwell BCAP0350 cells 0.42 kg (GAIT_GAP_PROPOSAL 14.8); chemistry TBD, must fit 375 cm3 or less (estimate) | 420 | 420 |
| Rear pod: pod shell (estimate 150-300 g, resin/skin class; part not designed) | 150 | 300 |
| Rear pod: controlled-stop electronics (comparator, watchdog, ideal diode, bank fuse, discharge resistors, indicator; GUESS) | 100 | 300 |

**Mass-trim options not applied, saving at HD (g, low to high; not needed under the 27.2 kg cap)**

| Option | Saving |
| :--- | :--- |
| Skin Heavy 5.0 mm to Standard 3.4 mm | 352 to 352 |
| Branch wire one standard step down (8 to 12, 10 to 14, 12 to 16 AWG) | 1214 to 1627 |
| Eaton 15600-06-20 fuse panels x5 (50 g each, 16-12 AWG quick-connect, no cover) instead of Blue Sea 5028 | 700 to 700 |
| Panther 4S 6000 (624 g) instead of Nexus 4S3P P50B (4S record; a 4S pack cannot feed the AK45-10 knees) | 276 to 276 |
| Hollow or lattice printed frame, 25 % of printed mass (strength unverified) | 630 to 630 |

<!-- MASS:END -->

- **Thumb opposition (Craig-decided 2026-12-09, 10:19 PM PT):** 2 × STS3032 at 20 g = +40 g (+0.04 kg) at every size, included in the generated block above (`bom/mass_budget.py`, `THUMB_OPP_G`). The opposition turret, its tendon lines, sheaths and the two servo cables are not weighed: TBD for the fabricator.

- **Reconciliation, finding 1 (hip blocks).** The committed hip block renders at 140.58 cm³ and the shoulder block at 120.57 cm³ (`cad/hip_block.scad`, `cad/shoulder_block.scad`, OpenSCAD `--hardwarnings` renders). The table above and `sim/variants.py` count 120.57 cm³ for all four blocks. The difference is 20.01 cm³ per hip block = **24.0 g per hip block, 48.03 g for the two** (the "about 48 g" reported by the sim job is the pair); the four blocks are 626.8 g, not 578.7 g. Added at every size (step 2).
- **Reconciliation, finding 2 (M).** The published M figure came from subtracting the **unscaled** 818 g copper line instead of 818 g × s (1.15 at M) before adding the re-derived copper: that over-counted M by 0.12 kg (low) and 0.16 kg (high) (818 × 0.15 g and 1,096 × 0.15 g); S is unaffected (s = 1); L and HD carry the same error, 0.25 kg low and 0.33 kg high (s = 1.30), partly offset there by a second inconsistency (the published Panther delta of +134 g was added to the 327–480 g battery line, giving 461–614 g, while the Panther weighs 624 g), net −0.08 kg low and −0.31 kg high. The sim job's 0.13 and 0.17 kg are the same error at M, within rounding (this script reproduces the published M as 9.52–11.43 from the stated deltas and gets 9.40–11.27 once the copper is scaled). Step 1.
- **Orin dev kit (step 5).** SBC at M, L and HD is the Orin Nano Super Developer Kit, about 175 g with carrier and heat sink (RS Components datasheet), not the 28 g module the table counts: +147 g at M, L, HD. S uses a bare module on a carrier whose mass is **TBD**, so S is unchanged.
- **Mass distribution and CoM at M after the 10:40 PM PT pelvis move (ESTIMATE; numbers for the sim job, `sim/mujoco/` not edited):** the sim lumps the pack and electrical hardware (2,846–3,176 g at M before the 11:11 PM PT BMS change; 2,690–3,100 g after) at 0.5 × torso height (74.3 mm above the hip plane). The parts that fit the M pelvis bay (core set, 1,239 g with the TinyBMS in the slot: Rapid, converters, OVP, MEGA fuse, bus bars, logic; 1,142 g before the BMS change) sit at a centroid about 71 mm above the hip plane in a 142 mm bay (3.3 mm below the lump), so the whole-robot CoM drops only **about 0.3 mm**; the contactor and fuse blocks (1,330 g; 1,705 g with the DALY) have no place yet. If the whole set fitted a 72 mm bay (it does not), the drop would be about 9–10 mm. Table in section 14, item i.
- **Open data in these figures:** the E-stop switch, MEGA fuse and holder, bus bars and lugs are guesses; Blue Sea listings disagree on the 5028 mass (3.2 oz at some sellers, 0.19 kg on the manufacturer page, used here); the DALY BMS (replaced at 11:11 PM PT) was 275 g at Amazon and 375 g in the manual; the TinyBMS 97 g and the LEM sensor 82 g are datasheet values, the 40–120 g for the main-feed sensor, coil driver and cables is a guess; the Panther is 624 g on the HobbyKing global page and 800 g on the en_us variant (624 g used); the harness insulation (+34 %) is a guess; the run lengths of section 11 (0.3 m per converter run) look short for the leg branches, which reach the ankles, so the copper may be low.
- **HD margin (Craig-approved task: optimize the HD margin), superseded by the limit change.** Changes applied: Blue Sea 5028 instead of 5025 (−300 g, Jade's call); GV200 contactor 380 g in place of a 400 g SW80 class part; BMS and pack chosen by the review above (the Nexus is +276 g against the Panther, now also at L). With the limit at 15 kg the HD high end was 16.33 kg, 1.33 kg over; **Craig raised the limit to 27.2 kg (60 lb) at 10:22 PM PT on 2026-12-09, so no size is over it and the HD trim was dropped, not applied** (high-end headroom to 27.2 kg: S +14.94, M +13.73, L +12.11, HD +10.87 kg). The trim options stay in the table above as reference, none applied: a standard-gauge harness (−1.2 to −1.6 kg; trades the bundled-ampacity margin), the Eaton 15600 panels (−0.7 kg; no cover), Standard instead of Heavy skin (−0.35 kg), a hollowed printed frame (−0.6 kg, strength unverified), the Panther at HD (−0.28 kg). Aluminum conductor is not proposed: equal-resistance aluminum needs about 1.6 × the cross-section for about half the mass, but it does not survive continuous flexing in the limbs, its terminations (crimp, oxide) are a known failure source, and the connectors and fuse blocks here are rated for copper.
- **Fits 27.2 kg (60 lb) with 10.87–14.94 kg of headroom at the high end** (current budget above; the earlier 15 kg limit left 2.74 / 1.53 / 0.19 / −1.33 kg at S / M / L / HD, and the previous baseline 6.05–7.75 kg) on these estimates (Craig-decided limit). The guess lines set most of the spread; the first weighed build replaces them.
- **Phase 3 checks the leg joints at the estimate of that time (7.25–8.95 kg), not at the cap** (Craig-decided, t320u). The 15 kg stress case in `docs/SCALE.md` was run for the earlier limit; **no stress case at 27.2 kg has been run** (sim/ not re-run), and the knee, hip and ankle margins at 27.2 kg are open.

## 13. Skin (engineering spec; Craig-approved, t327u)

**Dragon Skin 10, 3 mm body, 5 mm load patches** (knee, hip, shoulder, sole). Assuming 20 % of the area is load patches, the average is 3.4 mm.

| Material | Shore | Tensile | Elongation | Tear | Specific gravity | Source |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Smooth-On Dragon Skin 10 | 10A | 475 psi | 1000 % | 102 pli (17.9 kN/m) | 1.07 | Smooth-On technical bulletin |
| Smooth-On Ecoflex 00-30 (soft interlayer option) | 00-30 | 200 psi | **TBD** | 38 pli (6.65 kN/m) | 1.07 | Smooth-On technical bulletin |

Area: Mosteller body surface area for a 175 cm, 70 kg reference adult, sqrt(175 × 70 / 3600) = 1.845 m² ([Mosteller 1987](https://pubmed.ncbi.nlm.nih.gov/3657876/); formula per [NCI Thesaurus C68646](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C68646)), scaled by (H / 1.75 m)²: **0.122 m² at 0.45 m, 0.217 m² at 0.60 m** (geometric similarity, full coverage, an assumption).

| Thickness | 0.45 m | 0.60 m |
| :--- | :--- | :--- |
| 2 mm | 261 g | 464 g |
| 3 mm | 392 g | 696 g |
| 3.4 mm (average used) | **444 g** | **789 g** |
| 5 mm | 653 g | 1,160 g |

Fatigue life, adhesion around the steel discs and seams: **TBD**. Size classes follow in Phase 4 (`SCALE.md`).

## 14. Conflicts with locked specs

Items (a)–(g) are the original brief's list; (h)–(o) are further conflicts found in the work.

| # | Conflict | Resolution | Status |
| :--- | :--- | :--- | :--- |
| a | **Rails.** Earlier docs had three rails (12 V, 6.0–7.4 V, 6.0 V); Craig's spec item 5 names a 6 V and a 12 V rail | Two rails, 6 V and 12 V, hips on 12 V | **Resolved, Craig-decided** (t319u, t322u, t323u) |
| b | **Mass.** The old 3.5 kg limit cannot hold the systems (servos alone 2.85 kg; full budget 7.25–8.95 kg) | Limit raised to 15 kg (t320u), then to 27.2 kg (60 lb) at 10:22 PM PT on 2026-12-09; the estimate is under it at every size | **Resolved, Craig-decided** (t320u; 10:22 PM PT change); now under 27.2 kg |
| c | **Skin-on.** "Skin is a later add-on, not V1" in README, DESIGN, DIMENSION_SHEET, SCALE | Skin-on is the fully operational condition; wording replaced. Frame must still pass full ROM bare | **Resolved, Craig-decided** (t319u) |
| d | **"Carbon fiber frame"** (spec item 2) vs the repo: printed SLA resin parts (Formlabs Tough 2000, 1.20 g/cm³), stainless pins; no carbon fiber anywhere in `cad/` | Locked CAD and mass numbers stay on resin. Carbon fiber is carried as a Phase 4 option (spar inserts for the HD, Heavy-Duty, size) only; the HD variant as drawn is resin with walls × 1.5. Heat spreaders route heat to PCM and vents, since resin is a poor heat sink | **Craig-approved (t331u)** |
| e | **Spine pogo pins vs skin coverage; skin magnets vs dock alignment magnets.** The skin covers the spine where the pogo contacts must be exposed. Spine snap magnets (frame) and the skin's steel discs sit near the dock's alignment magnets, which can pull on the discs and misalign or lift the skin | Skin gets a framed opening over the contact pad (no skin over contacts). No snap points within a keep-out zone around the dock contact and alignment-magnet area (distance **TBD**, needs a bench pull test); dock alignment magnets use an alternating-polarity pattern so the frame's snap magnets cannot seat on them | **Craig-approved (t331u)** |
| f | **4S pack for the 12 V buck.** 4S is 16.8 V at full charge; the XL430 maximum is 12.0 V; a buck that fails short (high-side switch shorted) would put up to 16.8 V on the rail. At the low end a 4S pack at 3.0 V/cell (12.0 V) cannot hold an 11.5 V output | Converter setpoint 11.5 V (Craig-approved), set on an adjustable converter with worst case 11.96 V (section 11). **Craig-approved (t331u):** overvoltage protection on the 12 V branches (OVP cut-off at 12.0 V, upstream of the XL430s; kept in the electrical fixes); converter cutoff about 3.125 V/cell. MX-64 tolerates up to 14.8 V; the C018 lists 4–14 V | setpoint Craig-approved; OVP **Craig-approved (t331u)** |
| g | **Duplication with the DittoBot kill switch conventions.** Unit-1's E-stop mirrors DittoBot's convention (NC, break-to-open, series, one-way, no firmware re-enable). Copying text or ratings across repos would let them drift apart or mix stacks (`LOCKS.md`: stacks stay unmixed) | Unit-1 states its own requirement (section 8) and cites the DittoBot convention by name only; no DittoBot ratings, tests or files are copied; DittoBot is untouched | **Craig-approved (t331u)** |
| h | **Walk-in docking** (spec item 1) vs the firmware lock "Not a walk" and frozen items 2 and 4 | Docking is by hand placement until a walk is on the measurement card; the IR lock-on and seating hardware are built now | **Craig-approved (t331u)** |
| i | **Torso volume.** Torso ≈ 1,050 cm³ gross at S (`SCALE.md`). Hand pack 480 cm³ + PCM 466 cm³ (429 g) = 946 cm³ before battery, SBC (dev kit 166 cm³), converters, speakers, fan | Battery and electronics moved to the pelvis at S (t331u) and, **Craig-approved 2026-12-09 10:40 PM PT, at M as well**. With the original volume guesses (`sim/variants.py`) the M torso drops from 89–101 % to **72–76 %** (1,158–1,208 of 1,599 cm³) and S stays at 110–115 %. **New flag from the packaging check with the selected parts (`bom/pelvis_packaging.py`, block below):** the battery and electrical set was 2,754 cm³ at S and M and 2,969 cm³ at L and HD with the DALY BMS (176.7 mm), which fitted no torso or pelvis in any orientation; **Craig's 11:11 PM PT BMS change (the 95 × 65 × 9 mm TinyBMS, standing on edge in the pelvis slot at every size) makes it 2,564 cm³ at S and M and 2,779 cm³ at L and HD**; the five Blue Sea 5028 blocks alone are 1,508 cm³, and with the real parts every torso is 170–289 % full. At M the pelvis bay (98.6 × 80.5 mm) takes the core set (Rapid on end, 12 converters, OVP modules, MEGA fuse, bus bars, logic converter) in about 142 mm of height (136 mm pack on end plus a 6 mm floor; `cad/pelvis_bay.scad`); the TinyBMS stands in the slot beside the pack (no extra height, spare width 2.6 mm at S, 15.4 at M, 7.5 at L and HD), the contactor and fuse blocks do not fit. The fix is a design trade-off (`docs/DECISIONS.md` needs-OK 1a, still open) | **Craig-approved (t331u; M 10:40 PM PT)**; S flagged; **all sizes flagged with the selected parts** |
| j | **Frozen item 5 "E-stop cuts servo enable"** vs spec item 8 "cutting all power instantly" | Spec item 8 is stricter and meets item 5; frozen text unchanged | Craig's spec governs |
| k | **Hip and shoulder block width** (124 mm) vs human hip width 0.191 H (86–115 mm; value from Winter Fig. 4.1, not re-checked) | Stacked layout implemented in `cad/hip_block.scad` and `cad/shoulder_block.scad` (47.2 × 65.1 × 129.5 mm, 120.57 cm³; render-checked). Two hip blocks 94.4 mm: PASS for M, L, HD; **FAIL by 8.6 mm at S** (flagged); shoulders PASS | **Craig-approved (t331u)**; S hips flagged |
| l | **Knee continuous torque.** MX-64 continuous (20 % of stall) was below the knee hold torque at the old stance (0.63–0.78× on two legs) | **Fixed (Craig-approved t331u):** straighter stance target (-15, -212) mm = 29.95° knee flexion at S (was 48.5°), plus a passive spring assist (`cad/knee_assist.scad`, 3.06 kg·cm at the stance). Two-leg hold is now 1.33–1.80× of continuous at the base size; one-leg stall margin 2.79–3.58×. Per size and mass in `SIM_RESULTS.md` section 7. MX-106T and gear reduction not needed | **Craig-approved (t331u)**; skin-on duty unquantified, flagged |
| m | **Knee pin.** 6 RW (5.15 mm) reaches about 707 MPa under the new load | 5/16 in × 0.065 in 304 tube (now S and M only; L moved to 3/8 in, Craig 2026-12-09 10:59 PM PT), about 75 MPa at 263 N (3 × 8.95 kg) vs about 234 MPa yield (3.1×) | **Craig-approved** (t327u) |
| n | **Gate 6: one new actuator class at a time** vs Dynamixel and C018 | Bring-up order in section 10 | **Craig-approved** (t327u) |
| o | **ESP32-S3 UARTs.** Two STS branches + Dynamixel line use all three | Console on USB, SBC link TBD | **Craig-approved** (t327u) |

### Item i: packaging check with the selected parts (2026-12-09, after the 10:40 PM PT M decision)

Reproduce with `python bom/pelvis_packaging.py`; `test/test_packaging.py` fails if this block differs from the script.

<!-- pelvis_packaging.py BEGIN (generated by bom/pelvis_packaging.py; do not edit by hand) -->

Pelvis footprint = hip width 0.191 H × depth 70 s (as `sim/variants.py`); heights at 75 % packing (ESTIMATE). Volumes are part boxes from vendor data except the items marked GUESS in `bom/pelvis_packaging.py`. The pelvis bay is taken as extra volume on the hip plane, as `sim/variants.py` does for S; its height is not drawn in the sim (TBD).

| Size | Footprint (mm) | Pack | TinyBMS 95 × 65 × 9 (slot spare, mm) | Contactor | One 5028 block | Whole selected set: cm³ / height needed | Core set (pack, converters, OVP, MEGA fuse, bus bars, logic): cm³ / height | Torso height (mm) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| S | 85.8 × 70.0 | only standing, 136 mm high (taller than the torso) | on edge, 2.6 spare | flat, 73 mm high | on end, 93 mm high | 2,564 / 570 mm | 673 / 150 mm | 129.3 |
| M | 98.6 × 80.5 | on end, 136 mm high | on edge, 15.4 spare | flat, 56 mm high | on end, 84 mm high | 2,564 / 431 mm | 673 / 142 mm | 148.6 |
| L | 111.5 × 91.0 | flat, 71 mm high | on edge, 7.5 spare | flat, 56 mm high | flat, 39 mm high | 2,779 / 365 mm | 888 / 117 mm | 168.2 |
| HD | 111.5 × 91.0 | flat, 71 mm high | on edge, 7.5 spare | flat, 56 mm high | flat, 39 mm high | 2,779 / 365 mm | 888 / 117 mm | 168.2 |
| HD-S | 92.3 × 75.2 | flat, 46 mm high | on edge, 13.6 spare | flat, 56 mm high | on end, 93 mm high | 2,532 / 486 mm | 641 / 123 mm | 139.1 |
| HD-M | 105.0 × 85.8 | flat, 71 mm high | on edge, 1.0 spare | flat, 56 mm high | flat, 39 mm high | 2,779 / 411 mm | 888 / 131 mm | 158.4 |

TinyBMS standing on edge in the free slot beside the pack (layout of `cad/pelvis_bay.scad`; board 95 mm tall × 65 mm deep × 9 mm thick, cooling plate not included: with it the board is 12.4 mm thick and does not fit the S or HD-M slot, TBD). HD-S and HD-M are the unapproved size-ladder proposal (`docs/SIZE_LADDER_PROPOSAL.md`), checked here only for the slot:

| Size | Bay height (mm) | Free slot width (mm) | Spare after the 9 mm board (mm) | Board height + 5 mm floor | Fits |
| :--- | :--- | :--- | :--- | :--- | :--- |
| S | 150 | 11.56 | 2.56 | 100 mm | yes |
| M | 142 | 24.36 | 15.36 | 100 mm | yes |
| L | 117 | 16.54 | 7.54 | 100 mm | yes |
| HD | 117 | 16.54 | 7.54 | 100 mm | yes |
| HD-S | 123 | 22.60 | 13.60 | 100 mm | yes |
| HD-M | 131 | 10.05 | 1.05 | 100 mm | yes |

Torso fill (gross box 0.288 H × 0.259 H × 70 s). "Model" is `sim/variants.py` with its original volume guesses; "selected hardware" adds the real boxes of every electrical part that stays in the torso (at S and M the contactor and five fuse blocks; at L and HD all of it):

| Size | In pelvis | Model contents (cm³) | Model fill | Selected hardware (cm³) | Selected-hardware fill | Gross (cm³) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| S | core set | 1,158–1,208 | 110–115 % | 2,993–3,043 | 284–289 % | 1,053 |
| M | core set | 1,158–1,208 | 72–76 % | 2,993–3,043 | 187–190 % | 1,599 |
| L | nothing | 1,424–1,616 | 62–70 % | 3,937–3,987 | 170–172 % | 2,315 |
| HD | nothing | 1,424–1,616 | 62–70 % | 3,937–3,987 | 170–172 % | 2,315 |
| HD-S | core set | 1,158–1,208 | 88–92 % | 2,993–3,043 | 229–232 % | 1,309 |
| HD-M | core set | 1,158–1,208 | 60–62 % | 2,993–3,043 | 155–157 % | 1,935 |

If the M bay is instead carved out of the 0.288 H trunk (no extra height), the core-set bay (98.6 × 80.5 × 142 mm = 1,127 cm³) leaves 472 cm³ of torso for 1,158–1,208 cm³ of model contents: 245–256 % full. Either way the selected contactor and fuse blocks do not fit the body (needs-OK 1a, closed by Craig 11:56 PM PT: the contactor, fuse distribution and backup bank go to the rear electronics pod, `docs/POWER_DIST_FIT_OPTIONS.md`; the TinyBMS fits the slot).

CoM at M (ESTIMATE of position; numbers for the sim job, `sim/mujoco/` not edited). `sim/mujoco/build_model.py` lumps the pack and the electrical hardware at 0.5 × torso height = 74.3 mm above the hip plane. Moving a mass m to a bay centroid at half the bay height lowers the whole-robot CoM by m × Δz ÷ total mass (M total 11.93–14.17 kg):

| Case | Mass moved (g) | Bay height (mm) | Centroid above hip plane (mm) | Δz of the moved mass (mm) | Whole-robot CoM drop (mm, low / high total) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Core set in the bay (what fits) | 1,239 | 142 | 71.0 | 3.3 | 0.3 / 0.3 |
| Whole electrical set, if it fitted a 72 mm bay (it does not) | 3,100 | 72 | 36.0 | 38.3 | 10.0 / 8.4 |

<!-- pelvis_packaging.py END -->

## 15. Open TBD list

Priced stand-ins, requirement specs and buying guidance for each TBD row: `docs/BOM.md`. Order of work and bring-up: `docs/BUILDERS_GUIDE.md`. Servo IDs and controller pins are assigned in `docs/pinout.md` (documentation only, review; `docs/DECISIONS.md`).

IR beacon and receiver parts; walk-in docking (firmware); state-of-charge method and charge-complete criterion; cell datasheet, C rating, pack volume; converter parts (stand-ins in section 11), OVP, contactor and fuse parts, bus bar; servo temperature limits; skin thermal conductivity, fatigue and disc pull-out; snap keep-out distance; eye diameter, LED and lens; jaw and neck-tilt loads; STS3032 speed vs syllable rate; speaker drivers and amplifier; cloud provider, failover timeouts, companion app; SBC carrier and SBC–ESP32 link; MX-64 hole pattern; C018 idle current; Ecoflex 00-30 elongation.

## 16. Knee actuator firmware: AK45-10 V3.0 over CAN (Craig-approved 2026-12-09 11:37 PM PT; adoption item 4 of 6)

**Status: written and host-tested; compiled by the CI firmware build; not run on an actuator.** Nothing in this section is measured. Code: `firmware/include/ak_can.h` and `firmware/src/ak_can.cpp` (protocol), `firmware/include/knee_thermal.h` and `firmware/src/knee_thermal.cpp` (thermal model, derate, rest windows, shedding cap, bus-current estimate), `firmware/include/knee_ak45.h` and `firmware/src/knee_ak45.cpp` (the two-knee controller), `firmware/src/knee_can_twai.cpp` (ESP32-S3 TWAI port), constants with their sources in `firmware/include/knee_ak45_config.h`; `firmware/src/main.cpp` now runs the knees on CAN and no longer sends knee frames on STS bus A. Tests: `test/test_knee_ak45.py`. Bench: `docs/BENCH_PROCEDURES.md` B32. Labels: [doc] quoted from a named document, [derived] computed from repo numbers, [none] an estimate or a choice; TBD where nothing could be verified.

### 16.1 Sources (fetched 2026-12-09)

| Tag | Document | What it gives |
| :--- | :--- | :--- |
| PM | CubeMars [AK Series Product Manual V3.2.0 for AK 3.0 actuators](https://www.cubemars.com/data/cms/202602/ak-series-prodcut-manual-v3-2-0-for-ak-3-0-robotic-actuator.pdf), 58 pages, sha256 `ab1b62b94c3c00693259a6acc00df5a44040d748a702918f4562986d420ea225` | 1.1 CAN 1 Mbps; 3.1.1 CAN port mode (periodic feedback or query-reply), feedback rate, CAN ID, set in CubeMars Tool; 4.1 servo-mode IDs (CAN ID bits 28–8 = mode, 7–0 = driver ID, extended frames); 4.1.2 current, 4.1.4 velocity, 4.1.5 position, 4.1.6 origin, 4.1.7 position-velocity, 4.1.8 disable (answer 0x29 with Data[7] = 0x77), 4.1.9 feedback configuration (writes flash); 4.2 MIT mode (mode ID 8, bit packing, `float_to_uint`, parameter table); 4.3.1 upload frames 0x29 / 0x2A / 0x2C and error codes 0–7; 4.4.1 CAN examples |
| SW | CubeMars [V3 Drive Software User Manual V1.0.1](https://www.cubemars.com/data/cms/202610/ak-series-motor-module-v3-driver-software-user-manual-en.pdf) (2026-06-16), sha256 `c54e3ec9d6e5967b9a93141e8710bb3cb3e192e443a7b4c50c06178acfa3a567` | Section 2.2 MIT table **with the AK45-10 row**: KV 75, torque coefficient 1.1286 N·m/A, speed −20 to 20 rad/s, torque −8 to 8 N·m. PM V3.2.0's table has no AK45-10 row |
| DRV | CubeMars [AK48-2405-2D-A2 Driver Manual V1.0.0](https://www.cubemars.com/data/cms/202610/ak48-2405-2d-a2-drive-installation-instructions.pdf), sha256 `bade8caaa894a36ad5c40a2b541b062fb23808f568bf79e271785434c4d8608b` | 1.1: for the AK40-10, AK45-10, AK45-36; 24 V rated, 15–28 V working, 5 A rms rated, 10 A maximum output, standby ≤ 1 W, CAN 1 Mbps, driver board maximum 100 °C; 1.2: motor temperature sensor on the driver; 1.4.2: XT30(2+2) power and CAN connector (CAN_L blue, CAN_H white); 1.5: 30 AWG PTFE CAN wires, 100 mm |
| PP | [AK45-10 V3.0 KV75 product page](https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html) | 10:1, 14 pole pairs, 2.5 / 7 N·m rated / peak, 1.9 / 5 A rated / peak, 150 rpm no-load, 2,200 mΩ phase resistance, 0.127 N·m/A torque constant, 0.1 N·m back-drive torque, NTC MF51B 103F3950, operating ambient −20 to 50 °C, test points 2.0 / 2.5 / 3.0 N·m at 130 / 120 / 110 rpm drawing 1.68 / 1.94 / 2.32 A bus current |

### 16.2 Bus and hardware (requirement; parts are for the fabricator)

- **One CAN 2.0B bus, extended frames, 1 Mbps** [doc] PM 1.1, DRV 1.1. The ESP32-S3's TWAI controller drives it from **GPIO 13 (TX) and GPIO 14 (RX)** (Jade's call for Craig's review; both were free in `docs/pinout.md`, J1 pins 19 and 20). The S3 has no CAN transceiver on chip, so an external one is required.
- **Transceiver requirement:** ISO 11898-2 high-speed CAN, rated for at least 1 Mbps, 3.3 V logic I/O to the S3, bus pins that survive a short to the 25.2 V pack maximum (the 6S full charge, `docs/POWER_6S.md`) [derived], and a silent or standby pin held in normal mode. **Isolation (Jade's call for Craig's review): use an isolated transceiver.** Each knee driver's CAN reference is its power negative, which carries up to 10 A per knee [doc] DRV 1.1, so the ground offset between the S3 and a driver during a stall is not known; an isolated part removes the question. A non-isolated part on the star ground of `docs/pinout.md` is the cheaper alternative if B32 shows a small offset. Part TBD (fabricator).
- **Topology and termination:** a linear bus, S3 end → left knee → right knee, short stubs, twisted pair. A 120 Ω terminator at each end of the bus (ISO 11898-2 practice; the standard itself was not read). DRV does not say whether the AK48-2405 has an on-board terminator: TBD, B32 step (a) measures CAN_H to CAN_L with the power off (about 60 Ω means two terminators are in place).
- **IDs and driver settings (set in CubeMars Tool, PM 3.1.1):** left knee driver ID **4**, right knee **10** (Jade's call: the old knee servo numbers); CAN port mode **periodic feedback** at **500 Hz** [none]; 1 Mbps.
- **Bus load** [derived]: two MIT commands per 10 ms period plus two 500 Hz status streams = 1,200 frames/s; an 8-byte extended frame is 131 bits plus up to 29 stuff bits, so 16–19 % of 1 Mbps.

### 16.3 Protocol as implemented

- **MIT mode (mode ID 8) runs the knees** (Jade's call for Craig's review): it takes a position, speed, Kp, Kd and feed-forward torque in one frame, which the torque bound of 16.4 needs. Servo position mode uses the maximum speed and acceleration by default (PM 4.1) and has no torque cap. The servo-mode frames (PM 4.1.2, 4.1.4–4.1.9) are implemented for the bench bring-up.
- **AK45-10 MIT ranges:** speed ±20 rad/s and torque ±8 N·m [doc] SW 2.2. **Position ±12.56 rad, Kp 0–500 and Kd 0–5** [doc] SW 2.2 (page 31 table: merged cells spanning every model, the AK45-10 included; SW's `pack_cmd` example uses the same P_MIN / P_MAX). Corrected 2026-12-10: the earlier text called these TBD and used ±12.5 rad, the value that reproduces PM 4.4.1's MIT examples (an older range; the tests keep it for those examples only). B32 step (c) still confirms them on the drivers before any loaded test.
- **Feedback (PM 4.3.1):** 0x29 status: int16 position × 0.1° (±3,200°), int16 speed × 10 ERPM, int16 current × 0.01 A, int8 temperature in °C, uint8 error code (0 none, 1 motor over-temperature, 2 over-current, 3 over-voltage, 4 under-voltage, 5 encoder, 6 MOSFET over-temperature, 7 lock-up); Data[7] = 0x77 is the disable answer, not an error. Output speed = ERPM ÷ 14 ÷ 10 (21,000 ERPM = the 150 rpm no-load speed). 0x2A (int32 × 0.01°, enabled once with PM 4.1.9 bit 15) is used when present; 0x2C (FA FB FC FD) is recognized and ignored.
- **Manual discrepancies found and how the code handles them:** (a) PM 4.2's `pack_cmd` example clamps `p_des` with `fmaxf(P_MIN, 0)`, so it always sends 0; the firmware clamps the input. (b) `float_to_uint` returns 1 << bits at the top of the range, which overflows the field; the firmware clamps to (1 << bits) − 1. (c) PM 4.4.1's MIT examples: Kp, Kd and the ±6 rad positions match the printed function exactly; the zero-valued speed, torque and position fields are 1 LSB lower (0x7FF / 0x7FFF), so the examples were not all made with one formula; 1 LSB is 0.010 rad/s, 0.004 N·m and 0.0004 rad at the AK45-10 ranges. (d) PM 4.1.7 gives the acceleration range as 0 to 32,767, but its negative example sends FC 18; the firmware follows the range. (e) PM 4.3.1 calls the temperature byte the driver board temperature, while DRV 1.2 puts the motor NTC on the driver and SW's tool shows a MOSFET and a motor temperature separately. PM 4.3.1's own frame table labels Data[6] "Motor Temperature" and its example code reads it as `motor_temp`, so two of its three statements say motor: the firmware treats the byte as the **motor NTC**, the quantity `docs/KNEE_THERMAL.md` models (Jade's call for Craig's review). Still confirmed in B32 step d (warm the motor housing alone and watch the byte); if it is the board, the rest window and fault thresholds of 16.5 have to be re-derived. (f) PM 4.3.1 describes the 0x29 frame "in servo mode"; **whether the drivers send it in MIT mode is TBD** (B32 step b); if not, the MIT reply format has to come from CubeMars (TBD). (g) PM does not say what a driver does when commands stop arriving: **TBD** (B32 step e); the firmware's CAN-loss response does not rely on it.
- **Torque constant:** MIT frames carry torque in N·m (PM 4.2), so the driver applies its own constant and `KT_MIT_NM_PER_A` does not touch any command. The firmware uses it only in the bus-current fallback estimate (16.6), which matches the PP's three 24 V test points within 7 % with SW's 1.1286 N·m/A (`test_bus_current_estimate_matches_vendor_points`). The thermal model works in amps against the PP's 1.9 A, so it does not use Kt either. The discrepancy (SW 1.1286 against PP 0.127 at the motor, 1.27 at the output, and 2.5 N·m / 1.9 A = 1.32 from the PP ratings) is therefore not blocking; it matters only for reading torque from the current, which B32 measures.
- **Position units:** the firmware assumes the 0x29 position is output-shaft degrees and that the actuator output turns 1:1 with the knee (`OUTPUT_PER_KNEE_DEG` = 1.0, set by the knee block CAD, item 2): both TBD (B32 step c).

### 16.4 Commands, joint limits, faults

- **Every 10 ms period** (`LOOP_PERIOD_MS`): each knee target is clamped to the **knee ROM 0–135°**, slew-limited to 600°/s [none] (above the 505–576°/s human target, so the gait is not limited), converted with the bench calibration (zero and direction per knee), and sent as an MIT frame with Kp 20 N·m/rad and Kd 0.5 N·m·s/rad (starting values [none], tuned in B32).
- **Torque bound:** the position sent is limited to within w of the read-back position, w = (cap − |t_ff| − Kd × |speed error|) ÷ Kp, so Kp × |error| + Kd × |speed error| + |t_ff| ≤ the knee's cap (16.5, 16.6). The feed-forward torque is clamped to ± the cap. With no fresh read-back the bound cannot be applied, and that knee is already in a CAN-loss fault.
- **Enable** needs a valid bench calibration, fresh feedback from both knees inside the ROM, and no latched fault; `main.cpp` has no calibration yet, so the knees stay off until B32. The setpoints start at the measured angles (no jump).
- **Faults (latched):** any of them while the knees are driving starts the controlled lowering of 16.7 on both knees, except a CAN loss of one knee only, which lowers only that knee (Craig, 2026-12-10 12:23 AM PT):

| Fault | Condition | Basis |
| :--- | :--- | :--- |
| CAN loss (per knee) | no 0x29 frame from that knee for 50 ms | [none] 5 periods at the 500 Hz feedback rate |
| Bus-off | TWAI bus-off after one recovery attempt | [none] |
| Transmit | 5 consecutive failed sends | [none] |
| Driver error (per knee) | any 0x29 error code 1–7 | [doc] PM 4.3.1 |
| Read-back outside the ROM | below −5° or above 140° | [none] 5° beyond the 0–135° ROM |
| Over-temperature | NTC (0x29 temperature) ≥ 95 °C; since 2026-12-10 the winding estimate only derates (16.5) | [none] 5 °C under the driver's 100 °C maximum [doc] DRV 1.1 |

- **CAN loss of one knee (Craig, 2026-12-10 12:23 AM PT; replaces the earlier both-knees lowering):** only the faulted knee runs the lowering profile, starting from its last setpoint (it has no read-back); the healthy knee keeps following the caller's target and does not auto-lower. The faulted knee keeps getting the lowering frames in case only its feedback is lost; 0.5 s after its profile ends, or at the 15 s watchdog, it gets disable frames (at most 10). No leg-branch cut comes from a one-knee CAN loss. A kill, BMS or power-loss trigger during it lowers both knees. Both knees silent, bus-off or transmit failures still lower both.
  - **Bench risk (logged):** what the faulted knee does depends on the driver's command-timeout behaviour, which PM does not state (TBD, 16.3 g). If the driver stops holding when commands stop, or never sees the frames, the faulted knee goes limp (back-drive 0.1 N·m [doc] PP) and the robot sags on that side while the healthy knee holds: an asymmetric collapse. B32 step (k) measures the driver's timeout behaviour.
- **Over-temperature response (Craig, 2026-12-10 12:23 AM PT: lower, not hold; closes this needs-OK):** a lowering of both knees, because past 95 °C the next step is the driver's own over-temperature fault. With the rest windows of 16.5 at an 80 °C NTC, no standing case in `docs/KNEE_THERMAL.md` reaches it while the stage-1 spring is fitted.
- Faults clear only by an operator command, with the knees off or cut.

### 16.5 Thermal model and throttling (estimates; aligned with `docs/KNEE_THERMAL.md`, fitted in B32 and K1)

Aligned on 2026-12-10 with `docs/KNEE_THERMAL.md` (the thermal job's two-exponential fit to CubeMars's AK45-10 V3.0 temperature-rise curves, `bom/knee_thermal.py`). That study models the **NTC reading**, so the firmware now uses two signals per knee:

- **NTC** = the 0x29 temperature byte (16.3 e). The **rest window** and the **over-temperature fault** act on it, on the same basis as the study.
- **Winding estimate** T_w = NTC + ΔT, with dΔT/dt = (ΔT_rated × (I / I_rated)² − ΔT) ÷ τ, stepped exactly per period. Only the **torque derate** acts on it: it is a lead term for current bursts, which the NTC sees late. I_rated = 1.9 A [doc] PP; **ΔT_rated = 22.8 K** = the study's fast part at the rated 2.5 N·m without its moving-loss term (0.344 × 10.63 K/(N·m)² × 2.5²) [derived]; **τ = 70.5 s** = the study's fast time constant (1.17 min) [derived]. Treating the fast part as the winding's lead over the sensor is an estimate: CubeMars does not say where the NTC sits. `test_thermal_constants_follow_knee_thermal_fit` recomputes both from `bom/knee_thermal.py`.
- **Replaced values** (f307ef3 to 76bdc64, which `docs/KNEE_THERMAL.md` section 3 compares against): ΔT_rated 25 K and τ 60 s (no source); derate 70 / 85 / 90 °C, rest window 85 °C and fault 95 °C, all on the winding estimate. That double-counted the fast part (the NTC reading already contains it), which is why a no-spring two-leg hold at skin factor 1.0 reached the rest window (estimate 92–95 °C) in the study's comparison.
- **Derived from the model** [derived]: at the 5 A peak current the steady ΔT would be **157.9 K**, so the peak is short-duty only. From a cold winding at the peak current the estimate reaches the 80 °C derate start after **26.8 s** with the NTC at 30 °C and **14.9 s** with the NTC at the 50 °C ambient maximum [doc PP]. The current that never derates is 2.81 A at an NTC of 30 °C and 2.18 A at 50 °C.
- **Torque derate curve** on the winding estimate (Jade's call for Craig's review; breakpoints fitted in B32):

| Winding estimate | Torque cap |
| :--- | :--- |
| up to 80 °C | 7.0 N·m (peak [doc]); 80 °C is the study's placeholder throttle |
| 80 → 90 °C | linear 7.0 → 2.5 N·m (rated [doc]) |
| 90 → 95 °C | linear 2.5 → 2.0 N·m |
| above 95 °C | 2.0 N·m floor [none]: above the 1.65–1.71 N·m two-leg stance hold without the spring (AK45 knee study estimate, 2026-12-09), so the stance does not sag |

- **Rest windows (NTC basis):** at an NTC reading of **80 °C** (either knee; the study's placeholder throttle) the knees enter a rest window: both targets move at 10°/s [none] to the **stage-1 spring stance** (`rest_stance_deg`, given by the caller; `main.cpp` passes its stand pose, which is that stance; the per-size angle with the stiffer stage-1 spring comes from the spring job, item 3) and stay there. The window ends when the NTC is **at or below 70 °C and at least 60 s** [none] have passed; the knees then return to the caller's target at 10°/s. `restActive()` tells the caller to hold the hips and ankles at the stance too and to put a one-leg stance back on two legs.
- **Over-temperature fault:** NTC **95 °C** (5 °C under the driver board's 100 °C maximum [doc] DRV 1.1) → fault and controlled lowering (16.4). The drivers' own error codes 1 (motor over-temperature) and 6 (MOSFET over-temperature) also fault. The winding estimate no longer faults.
- **What the study's numbers mean for these thresholds** (40 °C air inside the skin; skin factor k is the study's assumption):

| Case (study, per knee) | Steady NTC (study) | Firmware behaviour |
| :--- | :--- | :--- |
| Two-leg hold, no spring, 1.65–1.71 N·m, k = 1.0 | 77–79 °C | no rest window; winding estimate about 87–90 °C (current 0.76 A per N·m, from the PP's 1.9 A at 2.5 N·m), so the peak cap derates to about 3.9–2.6 N·m, still above the hold |
| Same, k = 1.5 or 2.0 | 89–92 or 101–105 °C | rest window when the NTC reaches 80 °C (23–27 min or 19–22 min); the knees go to the spring stance |
| Two-leg hold with the 0.355 N·m stage-1 assist, 1.3–1.4 N·m, k = 1.0 or 1.5 | 66–69 or 74–78 °C | no rest window started by the hold; once in a rest window it stays (NTC above the 70 °C exit) |
| Same, k = 2.0 | 83–88 °C | rest window after 41–64 min; stays below the 95 °C fault |
| One-leg hold, 2.8–3.0 N·m | over 110 °C (outside the vendor data) | rest window after about 2.1–2.8 min; the caller must return to two legs |

  So with the stage-1 spring in place no standing case in the study reaches the fault; the rest windows, not the lowering, handle a long stand. The study's largest hold that never reaches 80 °C (1.74 / 1.44 / 1.23 N·m per knee at k = 1.0 / 1.5 / 2.0) is the hold that never starts a rest window.
- **The controlled lowering keeps the thermal and shed caps** (Craig, 2026-12-10 12:13 AM PT), except in the lifted window at the end of the power-loss lowering (Craig, 2026-12-10 12:23 AM PT; 16.7).
- **Still open:** the 80 °C throttle is a placeholder (no maximum winding or NTC temperature is published); the skin-surface 41 °C cap question in `docs/KNEE_THERMAL.md` section 5 is Craig's; k, the time constants and the winding lead are fitted on the bench (B32 and the study's K1).

### 16.6 Battery current-limit shedding on the 6S bus

- The knee cap is the lower of the thermal cap and the shed share of the peak: **100 / 100 / 100 / 85 %** of 7 N·m at shed levels 0 / 1 / 2 / 3 (Craig-decided 2026-12-09 11:00 PM PT, section 11; legs never below 85 %). The knee module takes only the shed level; the current or watt thresholds belong to the limit code and are being recomputed for 6S by the power job (JAD-49, `docs/POWER_6S.md`), so no amp value is in the knee code. Named constants: `SHED_LEG_FACTOR`, `SHED_LEG_FLOOR`.
- **Fallback battery-current estimate** for the limit (per knee, estimate): (|Kt × Iq × output speed| + 1.5 × 2.2 Ω × Iq² + 1 W standby) ÷ bus voltage, with Kt = 1.1286 N·m/A [doc SW]. It is within 7 % of the three PP test points (1.61 / 2.03 / 2.45 A against 1.68 / 1.94 / 2.32 A) [derived]; the 1.5 factor is [none].
- `docs/POWER_6S.md` proposes, for HD-S only, latching a fault and stopping motion if the bus is still over 60 A 0.5 s after step 3 (needs Craig's OK there). The knee side of "stop motion" would be the caller freezing the knee targets, not a lowering; it is not implemented until that proposal is approved.

### 16.7 Kill switch, BMS trip, power loss and the controlled lowering on the AK45s

- **Triggers:** kill switch pressed, TinyBMS trip reported, the power-loss trigger, any latched fault (16.4), or an operator command. Sense inputs (Jade's call for Craig's review, assigned 2026-12-10 from the free pins of `docs/pinout.md`): **kill sense GPIO 15** (the main feed downstream of the hardware kill switch) and **power sense GPIO 21** (the battery bus, pack side). Both are fail-safe: HIGH = healthy, LOW = trip, internal pull-down, so a broken or unplugged sense wire reads as a trip; 3 consecutive LOW reads (30 ms) [none] trigger the lowering. A BMS trip removes the pack, which the power sense sees; a separate BMS-trip wire is not assigned (the BMS link is optional, `docs/pinout.md`), and `readBmsTrip()` returns false. The 3.3 V level shifting (optocoupler or divider) is for the fabricator. On the bench the sense pins must be wired (or tied to 3.3 V) before the knees are enabled, or the knees lower at once.
- **Profile** (Craig 2026-12-09 10:57 PM PT; `docs/GAIT_GAP_PROPOSAL.md` section 14): from each knee's measured angle, 30°/s to 90°, a 2 s hold, 10°/s to 135°, then a disable frame (PM 4.1.8) to each driver, repeated until the 0x77 answer (at most 10 times), and `cutRequested()` for the leg-branch cut (output pin TBD). The cut happens when both read-backs are within 3° of 135° [none], or 0.5 s after the profile ends without them, or at the **15 s watchdog** from the trigger (the firmware copy of the hardware timer of section 14.4). A knee already past 90° holds 2 s where it is and continues at 10°/s (Jade's call). Profile lengths from the section 14.3 stances [derived]: S 8.67 s, M 8.83 s, L 8.98 s, HD 9.02 s, HD-S 8.83 s, HD-M 8.97 s (the AK45 stance angles may move with items 3 and 5).
- **135° end kept (Craig, 2026-12-10 12:13 AM PT).** The power-loss lowering, like every lowering, still ends at 135°, accepting the thinner margin there: 7.0 N·m peak against the 135° need is 1.44× at S, 1.15× at HD-S, 1.09× at M, 1.36× at HD-M and 1.42× at L (1.53× at HD) (`docs/AK45_DEEP_KNEE_PROPOSAL.md`). At 12:13 AM PT the heat throttle and torque limits stayed active during the whole lowering; at 12:23 AM PT Craig lifted them for the final part of the power-loss lowering (next bullet), which closes the shortfall flagged here.
- **Lifted window at the end of the power-loss lowering (Craig, 2026-12-10 12:23 AM PT).** In a lowering started by the power-loss trigger, the heat throttle and the battery current-limit (shed) cap are lifted for the final part, so the knee can hold the planned profile down to 135°. Bounds, **Jade's call for Craig's review**:
  - **Start angle 30° knee flexion** (profile setpoint, `LIFT_START_DEG`). With the caps at their lowest (2.0 N·m thermal floor), the required torque first exceeds the limited torque at 32.75° at HD, the worst size (HD-M 36.5°, L 35.5°, M 45.5°, HD-S 48.0°, S 58.75°; `bom/ak45_study.py` net knee torque, stage 2 as solved there). At shed level 3 alone (5.95 N·m) the crossing is later: M 120.25°, HD-S 129.5°, never at the other sizes. 30° is before the earliest crossing with 2.75° of margin.
  - **Max torque 7.0 N·m** (`LIFT_MAX_NM`), the AK45-10 peak [doc PP]. The largest need in the window is 6.42 N·m (M, 135°), so the peak covers every size (1.09× at M).
  - **Time cap 10 s** from entering the window (`LIFT_TIME_CAP_MS`): the planned window is 8.5 s at every size (30° → 90° at 30°/s: 2.0 s; 2 s hold; 90° → 135° at 10°/s: 4.5 s) plus 1.5 s. The lowering is cut at the profile end + 0.5 s or by the 15 s watchdog, so the cap is a backstop.
  - Scope: only the power-loss trigger. Kill-switch, BMS-trip, over-temperature, fault and operator lowerings keep the caps (12:13 AM PT).
- **Lifted window, per size (estimates)** [derived]: knee torque from `bom/ak45_study.py` (high-end skin-on mass, stage-1 spring 1.25 N·m, stage 2 as solved there); current from the firmware bus-current model (Kt 1.1286 N·m/A, copper loss 1.5 × 2.2 Ω × Iq², 1 W standby) with the knee lowering the load (mechanical power counted as drawn, conservative); hips, ankles and logic from `docs/GAIT_GAP_PROPOSAL.md` 14.3 (hold current at 11.5 V, converter 0.9). Temperatures: the NTC from the two-exponential model of `docs/KNEE_THERMAL.md` (40 °C air inside the skin), the winding estimate = NTC + the firmware's fast-part lead. Cool start = steady stance hold before the lowering; hot start = NTC 95 °C at the trigger with the lead of a steady 3.0 N·m one-leg hold.

| Size | Max knee torque in the window (N·m) | Iq per knee (A) | Both knees, bus current at 15.0 / 18.3 V (A) | Knees + hips, ankles, logic at 15.0 / 18.3 V (A) | NTC, cool start: at 30° → end (k = 1.0 / 2.0) | NTC, hot start: at 30° → end (k = 1.0 / 2.0) | Winding estimate, hot start, end (k = 2.0) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| S | 4.86 | 4.31 | 8.4 / 6.9 | 12.1 / 9.9 | 48.4 → 55.0 / 53.8 → 60.5 | 95.0 → 99.5 / 95.0 → 100.5 | 147.7 |
| HD-S | 6.11 | 5.41 | 13.2 / 10.8 | 17.3 / 14.2 | 48.2 → 59.0 / 53.6 → 64.4 | 94.9 → 103.5 / 95.0 → 104.6 | 156.4 |
| M | 6.42 | 5.69 | 14.5 / 11.9 | 18.5 / 15.1 | 48.5 → 60.4 / 54.0 → 65.9 | 94.9 → 104.7 / 95.0 → 105.7 | 158.9 |
| HD-M | 5.16 | 4.57 | 9.5 / 7.8 | 13.9 / 11.4 | 48.4 → 59.0 / 53.9 → 64.5 | 94.9 → 103.3 / 95.0 → 104.4 | 155.9 |
| L | 4.99 | 4.42 | 8.8 / 7.2 | 13.1 / 10.7 | 48.4 → 58.7 / 53.9 → 64.2 | 94.9 → 103.1 / 95.0 → 104.2 | 155.4 |
| HD | 4.82 | 4.27 | 8.3 / 6.8 | 12.9 / 10.6 | 48.5 → 58.6 / 54.1 → 64.2 | 94.9 → 102.8 / 95.0 → 103.9 | 154.8 |

  - **95 °C fault:** from a cool start the NTC ends at 55–66 °C, well under 95 °C. From a hot start at 95 °C the NTC rises 4.5–10.8 °C in the window and ends at 99.5–105.7 °C, past the 95 °C fault and, at every size but S, past the driver board's 100 °C maximum [doc DRV 1.1]. The winding estimate is far higher (147–159 °C) because the lead of a 3.0 N·m hold is already about 44 K. The lift does not change this: the 95 °C fault starts a lowering of its own before the power loss, and the power-loss lowering still runs to the cut.
  - **Pack limits:** the largest total is 18.5 A at 15.0 V (M), below the HD-S limit (50 A sustained / 60 A max, Craig 11:55 PM PT) and the 6S1P cell rating (60 A), and below the 1,200 W limit of HD-M, L and HD (66.7 A at 18.0 V). A power-loss lowering runs on the reserve bank, not the pack, so the pack limits apply only if the pack still feeds the bus.
  - **Driver current:** Iq per knee reaches 5.69 A (M) and 5.41 A (HD-S), above the driver's 5 A rms rating and below its 10 A maximum [doc DRV]; the window is at most 10 s.
- **After the cut the knee is nearly free:** the AK45-10's back-drive torque is only 0.1 N·m [doc PP], so the lowering must reach 135° before the cut, as the profile does.
- **BMS trip:** the TinyBMS opens the contactor itself (section 5); the reserve on the load side keeps the leg loads powered (`docs/GAIT_GAP_PROPOSAL.md` section 14.7), so the firmware lowers on the BMS-trip input. On 6S the knee drivers work down to **15 V** [doc DRV 1.1], which is the bottom of the knees' usable reserve window; the bank sizing on 6S is the power job's.

### 16.7a Stage-2 spring release gate (B29): supported postures only

Craig: the B29 second-spring (stage-2) release is allowed only in supported postures, so the firmware gates it on a supported state. Implemented in `KneeAk45::updateStage2()` (host-tested; the release actuator and the gate / seat sensors are not wired, TBD for the fabricator):

- **States** (`docs/GAIT_GAP_PROPOSAL.md` 15.4): ARMED (fail-engaged; flexion limited to **100°**), RELEASING (actuator pulsed, waiting for the gate-open confirmation), RELEASED (flexion allowed to 135°).
- **Release** needs all of: a release request from the sit / kneel behaviour, **`supported_posture` true** (the weight is carried by the ground or the seat), the knees not lowering (no full lowering and no one-knee CAN-loss lowering), no latched fault, and both knees at the 98° release point (within 1°; read-back). Otherwise the request is refused (`stage2ReleaseRefused()`), and the gate stays ARMED.
- **Re-arm:** RELEASING falls back to ARMED if support is lost or a lowering starts; RELEASED returns to ARMED when the seat sensor confirms the ferrule seated, or when support is lost. If support is lost while RELEASED above 100°, the command limit drops to 100°, but the hardware gate can only latch once the ferrule is seated (knee back below 98°), so the knee is commanded back but the spring stays released until then.
- **Inputs** in `KneeInputs`: `stage2_release_request`, `supported_posture`, `stage2_gate_open`, `stage2_seat_confirmed`. `main.cpp` sets all four false (no sit / kneel behaviour and no sensors yet), so the gate stays ARMED.
- **Lowering:** the controlled lowering is not clamped by the 100° limit; it still ends at 135° (Craig 12:13 AM PT) with the keeper latched, as the AK45 study's 135° torques assume (stage 2 latched).
- **Tests:** `test_stage2_release_only_in_supported_posture`, `test_stage2_release_refused_before_98_and_during_lowering`, `test_stage2_rearm_on_seat_confirmation`.
- **TBD:** the supported-posture sensing (seat / ground contact), the gate-open and seat sensors, the release actuator and its output pin (fabricator), and which behaviour issues the sit / kneel request.

### 16.8 Tests (host, `test/test_knee_ak45.py`)

The real firmware sources compiled with `test/knee_harness.cpp` (C++11, `-Wall -Wextra -Werror`): servo-mode frames against every PM 4.4.1 CAN example; MIT frames against the PM 4.4.1 examples (16.3 c); clamping and round trips at the AK45-10 ranges; 0x29 / 0x2A / 0x2C parsing, error codes and the disable answer; the thermal model (steady state, time constant, cooling, discrete-step independence), its constants recomputed from `bom/knee_thermal.py` and the derived numbers above; the derate curve, shed factors and caps; rest-window hysteresis and minimum time; the bus-current estimate against PP; the lowering profile against section 14.3; and the controller on a simulated two-driver bus: enable conditions, calibration, ROM clamp, slew, the torque bound, CAN loss, bus-off, transmit failures, driver errors, over-temperature, read-back outside the ROM, every lowering trigger, the timed cut, disable retries, the rest hand-off and return on the NTC (the estimate alone never rests or faults), fault clearing, a one-knee CAN loss lowering only the silent knee (no leg cut; a power-loss trigger then lowers both), both knees silent, and the lifted window of the power-loss lowering (off below 30°, on from 30°, ended by the cut; not in kill or operator lowerings).

### 16.9 Decisions and open items

- **Jade's calls for Craig's review:** GPIO 13 / 14; driver IDs 4 / 10; MIT mode for running; an isolated transceiver; the 500 Hz feedback rate and the 50 ms CAN-loss timeout; the derate breakpoints on the winding estimate (80 / 90 / 95 °C), 2.0 N·m floor, 95 °C NTC fault, 80 / 70 °C NTC rest thresholds and 60 s minimum rest; the 0x29 byte read as the motor NTC; kill sense GPIO 15 and power sense GPIO 21, fail-safe, 30 ms debounce; the 600°/s command slew; the past-90° start rule; the lifted-window bounds of the power-loss lowering (start 30°, max 7.0 N·m, time cap 10 s; 16.7).
- **Craig-decided 2026-12-10 12:13 AM PT:** the lowering ends at 135° at every size (closes the AK45 study's needs-OK); the heat throttle and torque limits stay active during the lowering (16.7, with the derived consequence flagged there).
- **Craig-decided 2026-12-10 12:23 AM PT:** (1) the heat throttle and the shed cap are lifted for the final part of the power-loss lowering (bounds above, Jade's call); (2) a CAN loss of one knee lowers only that knee, the healthy knee does not auto-lower (bench risk: driver timeout behaviour TBD); (3) on over-temperature, lower, not hold (closes that needs-OK).
- **Open for Craig (design):** whether the lifted window should also apply to the kill-switch, BMS-trip and over-temperature lowerings, which still keep the caps and can fall short near 135° when hot or at shed level 3 (HD-S, M); the hot-start NTC in the lifted window ends at 99.5–105.7 °C (16.7).
- **For the fabricator:** the CAN transceiver (16.2 requirement; isolated recommended), two 120 Ω terminators if B32 shows the drivers have none, the twisted-pair bus harness with XT30(2+2)-F plugs for the drivers [doc DRV 1.4.3], an R-link and CubeMars Tool for setting IDs and feedback mode [doc DRV 2.1, PM 3.1.1], the kill-sense and power-sense wiring with 3.3 V level shifting to GPIO 15 and 21, and the leg-cut output wiring.
- **TBD:** the bench confirmation of the SW 2.2 MIT ranges (B32 step c); the 0x29 temperature source (motor by the majority of PM 4.3.1, B32 confirms); 0x29 in MIT mode; driver behaviour on command loss; the position units and the 1:1 coupling; the torque constant for torque read-back only (16.3, not blocking); whether the 2,200 mΩ is line or phase resistance; the bench fit of ΔT_rated, τ and the 80 °C placeholder throttle (16.5); the gains; the calibration zeros and directions; the per-size rest stance with the stiffer spring (item 3); the gravity and spring feed-forward torque (`main.cpp` sends 0; sim, item 5); the leg-cut output pin; the 6S shed thresholds (JAD-49).
