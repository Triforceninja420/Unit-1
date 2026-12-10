# SYSTEMS_SPEC.md — power, brain, thermal, actuator tiers, harness, skin, dock

Written 2026-12-09 (Craig's decisions t317u, t319u, t320u, t322u, t323u). Companion to `SCALE.md` (frame, servos, torque), `DESIGN.md` and `LOCKS.md`. **No locked number is changed by this file.** Where a locked statement is overtaken by a Craig decision, `LOCKS.md` and `DECISIONS.md` carry the change and this file lists it under *Conflicts with locked specs*.

How to read it:

- **Craig-decided** = Craig made the call; recorded as given.
- **PROPOSED — needs Craig sign-off** = a hard call where I took the most conservative option. Nothing downstream depends on it being final.
- **TBD** = no sourced number yet. No value is invented for it. A **guess** is a labelled placeholder used only to keep the mass budget closed; it is not a source.
- Sources are cited inline. A figure with no source on this page is a calculation from cited figures or a labelled assumption.

> **Run note.** The nine-point systems list in Craig's t317u message was not available to the run that wrote this file (it had been compacted out of context). The subsystems below follow the items that survived in the notes: SBC brain board with a local LLM host, PCM thermal brick, battery, speakers, eyes, jaw, fan, dock magnets and pogo contacts, skin-on operation. **Craig or the parent should check this file against the original nine points and name anything missing.** Nothing was invented to fill a gap.

## 1. Craig-decided items

| # | Decision | Source |
| :--- | :--- | :--- |
| 1 | Two rails only, 6 V and 12 V. No separate 6.0–7.4 V rail. Each leg joint goes on 6 V or 12 V by its sourced rating, conservatively, and each choice is logged (section 4) | t319u |
| 2 | Battery is 4S or larger, bucked down to both rails. Conservative cell count and capacity, sourced numbers only | t319u |
| 3 | SBC, PCM brick, battery, speakers, eyes, jaw, fan and dock magnets count toward the mass limit | t319u |
| 4 | Skin-on is the fully operational condition. "Later add-on" wording is removed. Phases 3 and 5 consider skin-on thermals and skin mass | t319u |
| 5 | Mass limit **15 kg (about 33.1 lb)**, replacing 3.5 kg | t320u |
| 6 | Phase 3 uses the full skin-on estimated total mass (not the cap) for leg-joint torque checks and flags any non-knee leg servo that falls short | t320u |
| 7 | Tiered servos: DYNAMIXEL XL430 or MX-64 only on hips, shoulders and knees (knees are Dynamixel by decision; the sim still verifies the torque). STS3032 on fingers, toes, hands, wrists, forearm roll and head. STS3215-class on the remaining leg joints (ankles) | t322u |
| 8 | Keep STS3032 on fingers and toes; keep the STS serial bus (not PWM); hips are on 12 V; the third controller line is Dynamixel data only, power comes from the 12 V rail | t323u |

## 2. Actuator tiers and rails (per-joint log)

Rails: **12 V class** and **6 V**, plus a 5 V rail for the SBC and 3.3 V logic (regulator outputs, not a servo rail). All rails are fused and cut by the same hardware E-stop enable (`LOCKS.md` frozen item 5).

| Joint group | Count | Servo | Rail | Why this rail (sourced rating) |
| :--- | :--- | :--- | :--- | :--- |
| Hip pitch, hip roll | 4 | DYNAMIXEL MX-64AT | 12 V | MX-64 input 10.0–14.8 V, recommended 12.0 V, stall 6.0 N·m at 12 V ([ROBOTIS MX-64](https://emanual.robotis.com/docs/en/dxl/mx/mx-64/)). Cannot run on 6 V. Craig-decided hips on 12 V |
| Hip yaw | 2 | DYNAMIXEL XL430-W250-T | 12 V | Input 6.5–12.0 V, stall 1.5 N·m at 12.0 V ([ROBOTIS XL430](https://emanual.robotis.com/docs/en/dxl/x/xl430-w250/)). Yaw carries almost no static load. **PROPOSED**: XL430 on yaw, MX-64 on roll and pitch |
| Knee | 2 | DYNAMIXEL MX-64AT | 12 V | Weight-bearing; Craig-decided Dynamixel; the XL430 (15.3 kg·cm stall) is weaker than the old STS3250 (50 kg·cm stall), so only the MX-64 is an upgrade. Torque verified in the Phase 3 sim |
| Ankle pitch, ankle roll | 4 | Feetech ST-3215-C018 | 12 V | The 12 V variant of the STS3215 class: 12 V rated, 4–14 V input, 900 mA rated, stall about 30 kg·cm, 55 g ([spec](https://www.feetech.cn/Data/feetechrc/upload/file/20260622/6391772519923113075854851.pdf); the wiki lists 9–12.6 V, flagged). Conservative choice: the stock STS3215 would be limited to 6–7.4 V and rated 5 kg·cm at 7.4 V, below the ankle need the sim must still confirm |
| Shoulder pitch, roll | 4 | DYNAMIXEL MX-64AT | 12 V | As hip |
| Shoulder yaw | 2 | DYNAMIXEL XL430-W250-T | 12 V | Static yaw torque is 1.8 kg·cm (`SCALE.md`) against a 15.3 kg·cm stall. **PROPOSED** |
| Elbow | 2 | Feetech STS3215 | 6 V | 6–7.4 V part, rated 4 kg·cm at 6 V against 1.8 kg·cm static (2.2×) |
| Forearm roll, wrist ×2, fingers, thumbs, toes, head yaw | 47 | Feetech STS3032 | 6 V | 4.8–6 V (product page), 4–7.4 V (spec). 6 V is inside both |
| Eye ×2, jaw ×2 | 4 | Feetech STS3032 | 6 V | **PROPOSED** placeholder IDs 68–71. Not part of the 66-DoF frame count; not drawn. Craig to confirm the eye/jaw actuation |

Counts: 10 MX-64 + 4 XL430 = 14 Dynamixel; 4 C018; 2 STS3215; 47 STS3032 (51 with eye/jaw). Frame servos 67 (66 + head yaw), unchanged.

- **Third controller line (Craig-decided).** One Dynamixel TTL half-duplex chain, data only. The ESP32-S3 has three UART controllers ([datasheet §4.2.1.1](https://documentation.espressif.com/esp32_s3_datasheet_en.pdf)): two STS bus branches plus the Dynamixel chain use all three. **Flag:** the debug console then needs USB, not a UART, and the SBC link needs another interface (I²C/SPI/USB, TBD).
- **Protocol mix (flag, conservative).** XL430 speaks Protocol 2.0 TTL. The MX-64 ships on Protocol 1.0 and speaks 2.0 only with MX(2.0) firmware, per the ROBOTIS e-Manual. A mixed chain needs every MX-64 flashed to MX(2.0) (PROPOSED) so one Protocol 2.0 driver covers all 14. **TBD:** confirm that the 14-servo chain at the chosen baud fits the 10 ms loop.
- **Connector.** XL430 uses JST EHR-03; MX-64 TTL uses Molex 50-37-5033 (ROBOTIS e-Manual). Two connector types on one chain; adapter cables TBD.
- **Voltage fit.** The XL430 maximum is 12.0 V, so the 12 V converter's worst case (setpoint + tolerance + transient) must stay at or below 12.0 V. **PROPOSED** setpoint 11.5 V nominal (between the sourced 11.1 V and 12.0 V ratings); converter tolerance **TBD**. At 11.1 V the MX-64 stall torque is 5.5 N·m (−8 %) and the XL430 1.4 N·m. Margins in this repo use the 12 V values; subtract about 8 % for an 11.1–11.5 V rail.
- **Gate (`LOCKS.md` gate 6): one new actuator class at a time.** Dynamixel is a new class. Bring-up order **PROPOSED**: STS3215 / C018 legs, STS3032 extremities, then XL430 (low current), then MX-64. Each waits for the previous class's fuse and stall current on the measurement card.
- **Hold current.** ROBOTIS America lists an estimated rated (continuous) torque of 20 % of stall: MX-64AT 1.2 N·m (12.2 kg·cm), XL430 0.28 N·m (2.9 kg·cm) ([MX-64AT](https://robotis.us/products/dynamixel-mx-64at), [XL430](https://robotis.us/products/dynamixel-xl430-w250-t)). The knee hold torque in `SCALE.md` exceeds that continuous figure in several cases; this is a thermal-duty question for the sim and the measurement card, not a stall question.
- **Bearing load.** The MX-64AT radial load limit is 40 N and axial 20 N (ROBOTIS America). A leg joint carries body weight (80 N at 8.2 kg on one leg), so each Dynamixel joint needs its own pivot bearing or pin that takes the load and uses the servo only for torque. The hip and shoulder blocks do not draw the axles; **TBD**.

## 3. Battery and power

| Item | Value | Basis |
| :--- | :--- | :--- |
| Chemistry / cells | 4S LiPo (**Craig-decided: 4S or larger**) | A 3S pack tops out at 12.6 V and cannot be bucked to 12 V |
| Voltage window | 12.0 V (3.0 V/cell) to 16.8 V (4.2 V/cell); nominal 14.4–14.8 V | 3.0 / 4.2 V per cell are the common LiPo limits; a specific cell datasheet is **TBD** |
| Converter cutoff | about 3.25 V/cell (13.0 V pack) so a buck converter can hold 12 V, assuming 1 V dropout | Assumption; converter part **TBD** |
| Capacity | **PROPOSED** 4S1P, 5.0 Ah nominal = 72 Wh at 3.6 V/cell | Conservative middle choice; **TBD** until measured average power exists. At 72 Wh the pack supplies an average of 144 W for 30 min before converter loss and usable-window loss |
| Cell mass | 327–480 g | 72 Wh at 220–150 Wh/kg (assumed cell-level range; source **TBD**) |
| Pack overhead, BMS, connector | **TBD** | Not sourced; inside the "converters, fuses, contactor" guess line |

Worst-case currents (sum of sourced stall currents; not a duty cycle):

| Rail | Servos | Stall current |
| :--- | :--- | :--- |
| 12 V | 10 × MX-64 at 4.1 A (41.0 A) + 4 × XL430 at 1.4 A (5.6 A) + 4 × C018 at 2.7 A (10.8 A) | **57.4 A** |
| 6 V | 51 × STS3032 at 1.2 A (61.2 A) + 2 × STS3215 at 2.5 A (5.0 A) | **66.2 A** |

Battery-side bound: 57.4 A × 12 V + 66.2 A × 6 V = 1,086 W, plus SBC 15 W = 1,101 W. At the pack minimum of 12.0 V and 100 % converter efficiency that is **91.8 A**; at 14.4 V nominal, 76.5 A. At an assumed 90 % converter efficiency, 102 A at 12.0 V. **Flag:** 102 A on a 5.0 Ah pack is 20C; the pack C rating is **TBD**, and "every servo stalled at once" is a bound for sizing wire and fuses, not a use case. A firmware or hardware current limit is **TBD**.

Idle and standby (sourced): 12 V rail Dynamixel standby 10 × 100 mA + 4 × 52 mA = 1.21 A (14.5 W at 12 V); 6 V rail 47 × 6 mA ≈ 0.3 A. The 14.5 W Dynamixel standby alone is 20 % of the 72 Wh pack in 1 h. C018 idle current **TBD**.

SBC: NVIDIA Jetson Orin Nano module, 28 g, 69.6 × 45 mm, 5 V module input, 7 W / 15 W modes (8 GB) or 5 W / 10 W (4 GB); the developer kit is 100 × 79 × 21 mm. Carrier board, heat sink and mass **TBD** (the dev-kit carrier is much heavier than the module).

## 4. Harness, fusing and E-stop (re-spec, sized from stall currents)

Ampacity source: the AWG table of chassis wiring, copper at 30 °C, from [rftools.io AWG chart](https://rftools.io/reference/values/awg-wire-gauge/) and [Telewire Technologies](https://www.telewiretech.com/blogs/technical-resources/a-guide-to-awg-american-wire-gauge-for-custom-cable-wire-harness-assemblies), which also gives the "power transmission" column (the conservative figure for bundled runs). Sizing rule: **use the bundled power-transmission column** and require wire ampacity ≥ fuse ≥ stall-current sum of the branch. The main feed uses NEC 310.16, 90 °C insulation, three or fewer conductors ([ampacitychart.com](https://ampacitychart.com/free-air-ampacity-chart), same values as Telewire).

| Segment | Stall current | Wire | Bundled ampacity | Fuse (**PROPOSED**) |
| :--- | :--- | :--- | :--- | :--- |
| Battery main feed and E-stop contactor | 91.8 A bound (102 A at 90 % efficiency) | 2 AWG, 90 °C insulation | 130 A (NEC 310.16, 90 °C) | 100 A. Contactor and switch: ≥ 100 A continuous DC at ≥ 16.8 V, DC interrupt rating **TBD**, part not selected |
| 12 V trunk, converter to distribution | 57.4 A | 4 AWG | 60 A | 60 A |
| 12 V leg branch (×2: hip ×3, knee, ankle ×2) | 1.4 + 4.1 + 4.1 + 4.1 + 2 × 2.7 = 19.1 A | 8 AWG | 24 A | 20 A |
| 12 V arm branch (×2: shoulder ×3) | 1.4 + 2 × 4.1 = 9.6 A | 10 AWG | 15 A | 10 A |
| 6 V-A, torso hand pack (30 STS3032) | 36.0 A | 6 AWG | 37 A | 36 A |
| 6 V-B, everything else on 6 V | 12.0 (toes) + 12.2 (arms) + 1.2 (head) + 4.8 (eye, jaw) = 30.2 A | 6 AWG trunk | 37 A | 35 A |
| 6 V sub-branches (leg toes 6.0 A, arm 6.1 A, head and face 6.0 A) | 6.0–6.1 A | 12 AWG | 9.3 A | 7.5 A |

- The 6 V rail needs two converter outputs (6 V-A, 6 V-B) because 66.2 A exceeds 4 AWG at the bundled ampacity. Converter parts and ratings are **TBD**.
- Each fuse is at or above the branch stall sum, so only a simultaneous stall of the whole branch trips it, and at or below the wire's ampacity. 10 A on the 9.6 A arm branch and 20 A on the 19.1 A leg branch leave 4–5 % margin and may nuisance-trip on a real multi-servo stall; that is intentional (protects the wire). Fuse sizes are nominal; standard-size parts are **TBD**. At 90 % converter efficiency the all-stalled battery current (102 A) is just above the 100 A main fuse; the 100 A choice stays below the 130 A wire.
- **Kill switch convention (mirrors the DittoBot convention by reference, not by rating):** normally-closed, break-to-open, series, one-way until manually reset, no firmware re-enable.
- **Copper mass** (assumed run lengths, copper only, 8.96 g/cm³ handbook density): main 0.8 m of 2 AWG 241 g, 12 V trunk 0.6 m of 4 AWG 114 g, leg branches 2.0 m of 8 AWG 150 g, arm branches 1.6 m of 10 AWG 75 g, 6 V-A 0.4 m of 6 AWG 48 g, 6 V-B trunk 0.6 m of 6 AWG 72 g, 4.0 m of 12 AWG 119 g. **Total 818 g copper**; insulation **TBD** (guess +34 % for the high end of the budget).
- Wire mass and gauge are heavy for a 450–600 mm robot. A current limit would let every gauge drop; that is open item O-4.

## 5. Mass budget against the 15 kg limit (ESTIMATE, not measured)

| Item | Low (g) | High (g) | Basis |
| :--- | :--- | :--- | :--- |
| Servos: 10 MX-64AT, 4 XL430, 2 STS3215, 4 C018, 47 STS3032 | 2,849 | 2,849 | 135, 57.2, 55, 55, 20 g each (specs above) |
| Printed frame as drawn: femur ×2 114, 6 other bars 292, hip and shoulder blocks ×4 546, toes 9, fingers 65, palms 46, forefeet 26 | 1,099 | 1,099 | STL volume × 1.20 g/cm³ (`SCALE.md`) |
| Undrawn structure (pelvis, torso, heels, ankles) | 123 | 318 | guess, unchanged from the previous budget |
| Torso servo pack | 100 | 200 | guess |
| Bowden sheaths | 103 | 103 | `SCALE.md` |
| Tendon lines, pins, fasteners | 60 | 110 | guess |
| ESP32-S3, IMU, fuses (signal electronics) | 120 | 220 | guess |
| Harness copper (and insulation, high) | 818 | 1,096 | section 4 |
| Converters, fuses, contactor, BMS | 300 | 600 | **guess**; parts not selected |
| SBC module | 28 | 28 | Jetson Orin Nano module; carrier and heat sink **TBD** |
| Eye and jaw servos (4 STS3032) | 80 | 80 | 20 g each |
| PCM brick | 129 | 429 | PureTemp 37 latent heat 210 kJ/kg (PureTemp 37 data sheet, fetched earlier in this work): 27 kJ (SBC 15 W for 30 min) to 90 kJ; servo and skin heat **TBD** |
| Battery cells | 327 | 480 | section 3 |
| Skin | 444 | 789 | section 7 |
| Speakers, eyes, fan, dock magnets and contacts | 50 | 150 | **guess**; parts not selected (K&J D42 magnet 0.75 g each) |
| **Total** | **6,630** | **8,550** | |

- **Fits 15 kg with 6.45–8.37 kg of headroom** on these estimates. Each guess line is flagged above; the first weighed build replaces them.
- Servos alone are 2.85 kg (was 2.20 kg before the Dynamixel tiers: +0.65 kg).
- The four hip and shoulder blocks (546 g) are larger than the old "undrawn" bracket guess; the undrawn guess was not reduced (conservative).
- **Phase 3 torque checks use this table's estimate (6.63–8.55 kg), not the 15 kg cap** (Craig-decided t320u). The 15 kg figure stays as a stress case.

## 6. Thermals, PCM and skin-on operation

- **Skin-on is the operating condition** (Craig-decided). Skin cap **41 °C** (`PHASE0.md`, `MEASUREMENT_CARD.md`).
- PCM: PureTemp 37, latent heat 210 kJ/kg, melt 36.5 °C (window 34.5–38.5 °C), solid 920 / liquid 840 kg/m³. Its melt window is below the 41 °C skin cap. Placement, volume and heat path **TBD**.
- Skin is an insulator over the servos, SBC and converters. Skin-on thermals (heat rejection through the skin, fan flow, servo temperature limits) are **Phase 3 and Phase 5 sim items**; no thermal conductivity for the skin is sourced yet (**TBD**).
- Servo temperature limits: **TBD** (not extracted from the ROBOTIS e-Manual in this pass).
- Fan, vents and the skin-edge seals: **TBD**.

## 7. Skin (engineering spec; thicker than before)

No earlier skin thickness is recorded in this repo, so "thicker" is relative to nothing written. **PROPOSED:** 3 mm body skin, 5 mm on load patches (knee, hip, shoulder, sole), assuming 20 % of the area is load patches, which gives an average of 3.4 mm.

| Material | Shore | Tensile | Elongation | Tear | Specific gravity | Source |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Smooth-On Dragon Skin 10 | 10A | 475 psi | 1000 % | 102 pli (17.9 kN/m) | 1.07 | Smooth-On technical bulletin |
| Smooth-On Ecoflex 00-30 | 00-30 | 200 psi | **TBD** | 38 pli (6.65 kN/m) | 1.07 | Smooth-On technical bulletin |

Dragon Skin 10 is the body and load-patch material (higher tear strength). Ecoflex 00-30 is the soft interlayer option. Thickness against fatigue life, and the adhesion to the frame, are **TBD** (no sourced data).

Skin area (estimate): body surface area for a 175 cm, 70 kg reference adult by Mosteller, sqrt(175 × 70 / 3600) = 1.845 m² ([Mosteller 1987, N Engl J Med 317:1098](https://pubmed.ncbi.nlm.nih.gov/3657876/); formula as given by [NCI Thesaurus C68646](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C68646)), scaled by (H / 1.75 m)²: **0.122 m² at 0.45 m, 0.217 m² at 0.60 m** (geometric similarity, 100 % coverage, an assumption).

| Thickness | 0.45 m | 0.60 m |
| :--- | :--- | :--- |
| 2 mm | 261 g | 464 g |
| 3 mm | 392 g | 696 g |
| 3.4 mm (proposed average) | **444 g** | **789 g** |
| 5 mm | 653 g | 1,160 g |

(density 1.07 g/cm³). Mass by S/M/L/Heavy-Duty class follows in Phase 4. Seams, zips, inserts and adhesive mass are **TBD**.

## 8. Brain board and local LLM host

- SBC as in section 3. **Ollama**: default bind 127.0.0.1:11434; LAN access needs `OLLAMA_HOST=0.0.0.0:11434`; there is no built-in authentication, so a LAN bind must sit behind a firewall or reverse proxy ([Ollama FAQ](https://github.com/ollama/ollama/blob/main/docs/faq.md)). **PROPOSED:** keep the default loopback bind.
- The SBC does not close the 10 ms motor loop; the ESP32-S3 does. The interface is **TBD** (section 2 flag).
- Speakers, eyes, jaw, fan: parts **TBD**; mass is inside the guess line in section 5.

## 9. Charging dock

- Contacts: Mill-Max spring-loaded pogo pins. The 811/813 catalog gives 2 A continuous and 3 A peak per contact; specific part datasheets give 6.5 A at a 30 °C rise (a discrepancy; the lower figure is used).
- At an assumed 0.5C charge of the 5.0 Ah pack (2.5 A, **TBD** against the cell datasheet) two contacts per polarity at 2 A each carry it; at 1C (5 A) three per polarity. **PROPOSED:** 3 + 3 power contacts plus 2 sense/data.
- Alignment and hold: NdFeB magnets (density 7.4–7.5 g/cm³). K&J D42 is 0.75 g, N52 pull 1.29 kg. Count and polarity pattern **TBD**.
- **Phase 5 plan:** `FAB_GUIDE.md` includes a **printable dock design** (cradle, contact carrier, magnet pockets, cable relief) with its own render check.

## 10. Conflicts with locked specs

| # | Locked / earlier statement | Conflict | Resolution |
| :--- | :--- | :--- | :--- |
| a | `LOCKS.md` gate 6: one new actuator class at a time | Dynamixel (XL430, MX-64) is a new class, and so is C018 | Bring-up order in section 2. **PROPOSED**; the gate text is unchanged |
| b | Two controller lines (`config.h` has one bus; `SCALE.md` recommended two STS branches) | A Dynamixel chain makes a third; the ESP32-S3 then has no spare UART | Craig-decided third line. Console to USB, SBC link **TBD** |
| c | Mass limit 3.5 kg | The new servo tiers alone are 2.85 kg; the full budget is 6.6–8.6 kg | Resolved by Craig-decided 15 kg |
| d | Three servo rails (12 V, 6.0–7.4 V, 6.0 V) | The 6.0–7.4 V rail goes away | Resolved: Craig-decided two rails |
| e | Skin is a later add-on, not V1 (`README.md`, `DESIGN.md`, `DIMENSION_SHEET.md`, `SCALE.md`) | Skin-on is the operating condition | Wording replaced. Bare-frame ROM clearance still applies to the frame (the frame must pass bare so the skin never hides a clash) |
| f | Bare-frame clearance lock (≥ 0.5 mm, full ROM, zero skin) | Skin adds thickness at every joint | Not changed. Phase 3 and Phase 5 add a skin-on ROM check (3.4 mm average skin against joint bends) |
| g | `FRAME.md` is archived coupon text (8–14 kg, 160 cm, 6–8.4 V and/or 12 V bus) | Mentions 8–14 kg, not 15 kg | Archived. A pointer to this file is added; coupon text is not changed |
| h | "12.0 V regulated" in `SCALE.md` | XL430 maximum is exactly 12.0 V | Setpoint **PROPOSED** 11.5 V nominal |
| i | MX-64 and XL430 hole patterns | MX-64 pattern could not be verified (drawing downloads returned empty files) | Pockets retain the body by envelope plus cover plate; patterns **TBD** |
| j | Hip and shoulder block width (124 mm each) | Human hip width is 0.191 H (value from Winter Fig. 4.1, not re-checked this pass) and shoulder width 0.259 H (Drillis & Contini 1966, as used in `SCALE.md`): 86–115 mm and 117–155 mm at 450–600 mm. Two 124 mm blocks do not fit side by side at the hips; at the shoulders only at the top of the height range | Flag. The blocks house the servo bodies only; a stacked layout is a Phase 4 item. **PROPOSED**, needs Craig sign-off |
| k | Knee pin (`cad/femur_knee.scad`, E): 6 RW hypodermic tube, 5.15 mm | About 563 MPa at the cross-hole with the new load; 6 RW is the largest size on the chart used | Replaced by 5/16 in × 0.065 in wall 304 tube (7.94 / 4.64 mm): about 72 MPa at the 8.55 kg high estimate against about 234 MPa yield (3.3×). Toe and finger pins unchanged |
| l | Knee torque model in the pending-sim note (commit C) | It under-counts torque (it omits the shank's own moment) | Corrected free-body model used from this commit; both are shown in `SCALE.md` |
| m | MX-64 continuous (20 % of stall) torque 12.2 kg·cm | Knee hold torque exceeds it at both the low and high mass estimates in two-leg stance | Thermal-duty question for the Phase 3 sim and measurement card. **PENDING** |

## 11. Open TBD list

Cell datasheet and C rating; converter parts and efficiency; contactor and fuse parts; servo temperature limits; skin thermal conductivity and fatigue data; MX-64 hole pattern; speaker, eye and fan parts; dock magnet count; SBC carrier and interface; XL430 and MX(2.0) chain timing at baud; C018 idle current; Ecoflex 00-30 elongation re-check.
