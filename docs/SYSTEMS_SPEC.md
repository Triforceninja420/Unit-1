# SYSTEMS_SPEC.md — Craig's nine-point systems spec (t317u) and its engineering

Written 2026-12-09. Completed the same day with Craig's verbatim nine points (t317u) and his sign-off of the items proposed so far (t327u). Companion to `SCALE.md` (frame, servos, torque), `DESIGN.md` and `LOCKS.md`. **No locked number is changed by this file.** Where a locked statement is overtaken by a Craig decision, `LOCKS.md` and `DECISIONS.md` record it and section 14 lists it.

How to read it:

- **Craig's spec** = Craig's t317u text, quoted verbatim at the top of each of sections 1–9.
- **Craig-decided** = a later decision by Craig (t319u, t320u, t322u, t323u).
- **Craig-approved (t327u)** = an item I proposed that Craig signed off.
- **Craig-approved (t331u)** = an item I proposed under the most conservative option, approved by Craig in one batch (t331u). Approval is not a pass: the weak spots, with numbers, are in `POLISH_NOTES.md` (Flagged for review).
- **TBD** = no sourced number yet; nothing is invented for it. A **guess** is a labelled placeholder used only to close the mass budget.
- A figure with no source on this page is a calculation from cited figures or a labelled assumption.

Craig's later decisions that shape every section: rails fold into **6 V / 12 V** with the hips on 12 V (t319u, t322u, t323u); **4S or larger** pack (t319u); everything counts toward the limit, now **15 kg** (t319u, t320u); **skin-on is the fully operational condition** (t319u); tiered **DYNAMIXEL** plan on hips, shoulders and knees with a **third data line** (t322u, t323u).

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
3. **Heat spreaders:** aluminium brackets under the servos, into the frame. **Craig-approved (t331u):** 1.5 mm plate under the 20 large servos (10 MX-64, 4 XL430, 4 C018, 2 STS3215 elbows) = 148 g at 2.70 g/cm³ (handbook density). Thermal paste between servo case and bracket. **Flag:** the MX-64AT has an aluminium front housing; the C018 case is PA + GF plastic, a poor heat path. **Flag:** the frame is SLA resin, not carbon fibre (section 14 item d); resin is a poor heat sink (conductivity **TBD**), so the spreaders mostly move heat toward the PCM and vents, not into the frame.
4. **Tertiary: one small torso fan.** Part **TBD**; mass in the guess line.

- Skin-on seals convection, so the Phase 3 and Phase 5 sims carry a skin-on thermal check (heat into PCM, PCM time to full melt, knee servo duty). No skin thermal conductivity is sourced yet (**TBD**).
- Servo temperature limits: **TBD** (not extracted from the ROBOTIS e-Manual in this pass).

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
  - Neck tilt: **Craig-approved (t331u)** 1 × Feetech STS3215, 6 V, ID 71. It carries the head (eyes, jaw, head-yaw stage). Head mass and centre of mass are not drawn; at a guessed 150–300 g at 3 cm the static torque is 0.45–0.9 kg·cm, so the STS3215 (4 kg·cm rated at 6 V) gives 4.4–8.9× where an STS3032 (1.5 kg·cm) would give 1.7–3.3×. Conservative choice: STS3215.
- **Eye build:** glossy hemispherical shell, printed iris, clear lens over an LED for pupil glow. Diameter, LED part and lens material **TBD** (Phase 4 sets the head scale per size).
- **LED behaviour:** pupil LED pulses on the audio beat (shared with section 7). Driven from the SBC's audio analysis; the LED driver output (SBC GPIO or the ESP32) is **TBD**.

## 5. Battery

> **Craig's spec:** "BATTERY: Single LiPo brick in torso cavity. Buck converter splits to 6V rail (hands, toes) and 12V rail (shoulders, knees) — matching the two controller lines already specced."

Craig-decided later: 4S or larger; 6 V / 12 V rails with the hips (and, by my per-joint log, the ankles) on 12 V; a third data line for the Dynamixel chain (power from the 12 V rail).

| Item | Value | Status / basis |
| :--- | :--- | :--- |
| Pack | **Single 4S1P LiPo brick, 5.0 Ah nominal = 72 Wh** at 3.6 V/cell, in the torso cavity | 4S Craig-decided; capacity Craig-approved (t327u) |
| Voltage window | 12.0 V (3.0 V/cell) to 16.8 V (4.2 V/cell); nominal 14.4–14.8 V | common LiPo limits; cell datasheet **TBD** |
| Bucks | 12 V class output, worst case ≤ 12.0 V (XL430 maximum), setpoint **11.5 V nominal** (Craig-approved, t327u); 6.0 V outputs ×2 (6 V-A hand pack, 6 V-B rest); 5 V for the SBC; 3.3 V logic | converter parts **TBD** |
| Converter cutoff | about 3.125 V/cell (12.5 V pack) for an 11.5 V output with an assumed 1 V dropout | assumption |
| Cell mass | 327–480 g (72 Wh at 220–150 Wh/kg, assumed cell-level range, source **TBD**) | |
| Pack volume, BMS, connector | **TBD** | |

- At 72 Wh the pack supplies an average of 144 W for 30 min, before converter and usable-window loss. Dynamixel standby alone is 14.5 W (10 × 100 mA + 4 × 52 mA at 12 V).
- **Worst-case currents (sum of sourced stall currents, a sizing bound, not a duty cycle):** 12 V rail **57.4 A** (10 MX-64 × 4.1 + 4 XL430 × 1.4 + 4 C018 × 2.7). 6 V rail **67.5 A** (50 STS3032 × 1.2, including eyes and jaw, + 3 STS3215 × 2.5, elbows and neck tilt). Battery side: 57.4 × 12 + 67.5 × 6 + 15 (SBC) = 1,109 W → **92.4 A** at 12.0 V, 77.0 A at 14.4 V, 102.7 A at an assumed 90 % converter efficiency. That is about 20C on 5.0 Ah; the pack C rating is **TBD** and a current limit is **TBD**.
- 4S full charge (16.8 V) against the XL430's 12.0 V maximum: section 14 item f.
- Torso volume: section 14 item i.

## 6. Brain

> **Craig's spec:** "BRAIN: Onboard SBC (Jetson Nano class or equivalent). Dual-mode: LOCAL profile locks to Ollama endpoint on home network for privacy/offline; TRAVEL profile opens cloud fallback with automatic failover to whichever answers first. One toggle in companion app switches profiles. Motion controller stays separate from inference so slow inference never stalls a step."

- **SBC:** NVIDIA Jetson Orin Nano module (Jetson Nano class): 28 g, 69.6 × 45 mm, 5 V module input, 7 W / 15 W (8 GB) or 5 W / 10 W (4 GB); the developer kit is 100 × 79 × 21 mm. Carrier, heat sink and their mass **TBD**.
- **LOCAL profile:** inference requests go only to an Ollama endpoint on the home network; no cloud traffic. Ollama binds 127.0.0.1:11434 by default; a LAN endpoint needs `OLLAMA_HOST=0.0.0.0:11434` on the serving machine and Ollama has no built-in authentication, so the endpoint must be limited to the home network (firewall or authenticating reverse proxy) ([Ollama FAQ](https://github.com/ollama/ollama/blob/main/docs/faq.md)). Behaviour with no endpoint reachable: offline, no fallback (privacy profile).
- **TRAVEL profile:** cloud fallback enabled, with **automatic failover to whichever answers first** (request sent to the local endpoint, if reachable, and the cloud provider; the first complete answer is used). Cloud provider, timeouts and cancellation of the slower request: **TBD**.
- **Profile toggle:** one toggle in the **companion app** switches LOCAL / TRAVEL. The app is not in this repo; its platform and the SBC link (Wi-Fi/Bluetooth) are **TBD**. Default at power-up: **Craig-approved (t331u)** LOCAL (privacy-first).
- **Separation of motion and inference:** the ESP32-S3 closes the 10 ms motion loop (`LOOP_PERIOD_MS = 10`) on its own; the SBC never sits in that loop, so slow inference cannot stall a step. This matches `LOCKS.md` gate 4 ("Gait loop must not wait on a cloud API"). SBC-to-ESP32 interface: **TBD** (all three ESP32-S3 UARTs are used by the servo lines; section 10).

## 7. Jaw / lip-sync

> **Craig's spec:** "JAW/LIP-SYNC: Jaw servo driven by audio waveform in real time from SBC. Mouth opens/closes with syllables. LED pupil glow pulses on beat."

- **Jaw servo:** **Craig-approved (t331u)** 1 × Feetech STS3032, 6 V, ID 70 (jaw mass and torque not drawn; a small hinged jaw is within 1.5 kg·cm rated, unverified).
- **Signal path:** the SBC computes the audio envelope in real time and sends jaw targets to the ESP32-S3, which writes the jaw servo on the STS bus. The ESP32 keeps the bus timing; the SBC never writes the bus directly. Update rate and latency: **TBD**.
- **Mouth opens and closes with syllables:** syllable rate against the STS3032's speed is **TBD** (speed not extracted in this pass; check before claiming sync).
- **Pupil glow pulses on beat:** shared with section 4.

## 8. Emergency stop

> **Craig's spec:** "EMERGENCY STOP: Physical hardware kill switch on torso cutting all power instantly, independent of firmware and both controller lines."

- **Requirement (Craig, extended to the third line by the parent's brief):** a physical kill switch on the torso cuts **all power** (both servo rails, the SBC 5 V and the 3.3 V logic), instantly, and works **independent of firmware and of all three controller lines** (the two STS bus branches and the Dynamixel data line).
- **Implementation (Craig-approved, t331u):** the switch breaks the **battery main feed** upstream of every converter. Either the switch carries the main current itself, or it sits in the coil loop of a normally-open DC contactor that is held closed only through the switch (opening the switch drops the contactor with no firmware involved). Rating: ≥ 100 A continuous DC at ≥ 16.8 V; DC interrupt rating **TBD**; part not selected. No GPIO, MCU, SBC or bus signal is in this path.
- **Convention (mirrors Craig's DittoBot convention by reference only, no ratings copied):** normally-closed, break-to-open, series; one-way until manually reset; no firmware re-enable.
- `SERVO_ENABLE` (GPIO 5, `pinout.md`) stays as a *secondary*, firmware-controlled enable. It is not the E-stop. `LOCKS.md` frozen item 5 ("E-stop cuts servo enable") is met a fortiori: cutting the battery feed also removes servo power.
- Main feed 2 AWG with a 100 A main fuse (Craig-approved, t327u; section 11).

## 9. Voice

> **Craig's spec:** "VOICE: Chest-cavity speaker array."

- **Chest-cavity speaker array** driven by the SBC (TTS, the spoken dock status lines of section 1, lip-sync audio of section 7).
- Driver count, size, amplifier and enclosure volume: **TBD**. **Craig-approved (t331u):** two small full-range drivers as the minimum array. Mass in the guess line of section 12; volume competes with the torso contents (section 14 item i).

---

## 10. Actuator tiers and rails (per-joint log)

Rails: **12 V class** and **6 V**, plus 5 V (SBC) and 3.3 V (logic). All are downstream of the hardware kill switch (section 8).

| Joint group | Count | Servo | Rail | Basis | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Hip pitch, hip roll | 4 | DYNAMIXEL MX-64AT | 12 V | MX-64 10.0–14.8 V, stall 6.0 N·m / 4.1 A at 12 V ([ROBOTIS MX-64](https://emanual.robotis.com/docs/en/dxl/mx/mx-64/)) | class Craig-decided; split Craig-approved (t327u) |
| Hip yaw | 2 | DYNAMIXEL XL430-W250-T | 12 V | 6.5–12.0 V, stall 1.5 N·m / 1.4 A at 12 V ([ROBOTIS XL430](https://emanual.robotis.com/docs/en/dxl/x/xl430-w250/)) | Craig-approved (t327u) |
| Knee | 2 | DYNAMIXEL MX-64AT | 12 V | weight-bearing; only the MX-64 is an upgrade over the old STS3250; straighter stance and passive spring assist (item l) | Craig-decided; stance and spring Craig-approved (t331u) |
| Ankle pitch, ankle roll | 4 | Feetech ST-3215-C018 | 12 V | 12 V rated, 4–14 V input, 900 mA rated, stall about 30 kg·cm / 2.7 A, 55 g ([spec](https://www.feetech.cn/Data/feetechrc/upload/file/20260622/6391772519923113075854851.pdf)) | Craig-approved (t327u) |
| Shoulder pitch, roll | 4 | DYNAMIXEL MX-64AT | 12 V | as hip | Craig-approved (t327u) |
| Shoulder yaw | 2 | DYNAMIXEL XL430-W250-T | 12 V | 1.8 kg·cm static vs 15.3 kg·cm stall | Craig-approved (t327u) |
| Elbow | 2 | Feetech STS3215 | 6 V | rated 4 kg·cm at 6 V vs 1.8 kg·cm (2.2×) | Craig-approved (t327u) |
| Forearm roll, wrist ×2, fingers, thumbs, toes, head yaw | 47 | Feetech STS3032 | 6 V | 4.8–6 V product page / 4–7.4 V spec | Craig-decided (t322u, t323u) |
| Eyes | 2 | Feetech STS3032 | 6 V | section 4 | Craig's spec; servo class **Craig-approved (t331u)** |
| Jaw | 1 | Feetech STS3032 | 6 V | section 7 | Craig's spec; servo class **Craig-approved (t331u)** |
| Neck tilt | 1 | Feetech STS3215 | 6 V | section 4 torque estimate | Craig's spec; servo class **Craig-approved (t331u)** |

Counts: 14 Dynamixel (10 MX-64AT, 4 XL430), 4 C018, 3 STS3215, 50 STS3032 = **71 servos** (67 frame + 4 face). Face servos are not in the 66/67 frame-DoF count.

- **Third controller line:** Dynamixel TTL half-duplex chain, data only, power from the 12 V rail (Craig-decided). It uses the third of the ESP32-S3's three UARTs ([datasheet §4.2.1.1](https://documentation.espressif.com/esp32_s3_datasheet_en.pdf)); every MX-64 is flashed to MX(2.0) firmware so one Protocol 2.0 driver covers the chain (Craig-approved, t327u). Console moves to USB; the SBC link needs another interface (**TBD**).
- **Connectors:** XL430 JST EHR-03, MX-64 Molex 3-pin TTL; adapter cables **TBD**.
- **New actuator class (gate 6):** Dynamixel accepted as a new class (Craig-approved, t327u). Bring-up order: STS3215 / C018 legs, STS3032 extremities, XL430, then MX-64, each after the previous class's fuse and stall current are on the card.
- **Continuous torque:** ROBOTIS America gives an estimated rated (continuous) torque of 20 % of stall: MX-64AT 1.2 N·m (12.2 kg·cm), XL430 0.28 N·m (2.9 kg·cm) ([MX-64AT](https://robotis.us/products/dynamixel-mx-64at), [XL430](https://robotis.us/products/dynamixel-xl430-w250-t)).
- **Bearing load:** MX-64AT radial limit 40 N, axial 20 N (ROBOTIS America). Every Dynamixel leg and shoulder joint gets its own load-bearing pivot; the servo supplies torque only (Craig-approved, t327u). Pivot design: Phase 4.

## 11. Harness, fusing and E-stop current (Craig-approved, t327u)

Ampacity source: the AWG tables at [rftools.io](https://rftools.io/reference/values/awg-wire-gauge/) and [Telewire Technologies](https://www.telewiretech.com/blogs/technical-resources/a-guide-to-awg-american-wire-gauge-for-custom-cable-wire-harness-assemblies), using the conservative **bundled power-transmission** column; main feed from NEC 310.16, 90 °C insulation ([ampacitychart.com](https://ampacitychart.com/free-air-ampacity-chart)). Rule: wire ampacity ≥ fuse ≥ branch stall-current sum.

| Segment | Stall current | Wire | Ampacity | Fuse |
| :--- | :--- | :--- | :--- | :--- |
| Battery main feed and kill switch / contactor | 92.4 A bound (102.7 A at 90 % efficiency) | 2 AWG, 90 °C | 130 A | 100 A |
| 12 V trunk | 57.4 A | 4 AWG | 60 A | 60 A |
| 12 V leg branch ×2 (hip ×3, knee, ankle ×2) | 19.1 A | 8 AWG | 24 A | 20 A |
| 12 V arm branch ×2 (shoulder ×3) | 9.6 A | 10 AWG | 15 A | 10 A |
| 6 V-A, torso hand pack (30 STS3032) | 36.0 A | 6 AWG | 37 A | 36 A |
| 6 V-B, rest of the 6 V loads | 12.0 (toes) + 12.2 (arms) + 7.3 (head and face) = 31.5 A | 6 AWG | 37 A | 35 A |
| 6 V sub-branches: leg toes 6.0 A, arm 6.1 A, head and face 7.3 A (head yaw, 2 eyes, jaw STS3032 + neck tilt STS3215) | 6.0–7.3 A | 12 AWG | 9.3 A | 7.5 A |

- At 90 % converter efficiency the all-stalled battery bound (102.7 A) is just above the 100 A main fuse; the fuse stays below the 130 A wire. 10 A and 20 A branch fuses sit 4–5 % above their stall sums and may trip on a real whole-branch stall (protects the wire). Standard-size fuse parts **TBD**.
- **Copper mass** (assumed run lengths, copper only, 8.96 g/cm³ handbook density): **818 g**; insulation **TBD** (guess +34 % at the high end).

## 12. Mass budget against the 15 kg limit (ESTIMATE, not measured)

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
| Converters, fuses, kill switch / contactor, BMS | 300 | 600 | **guess**; parts not selected |
| Aluminium heat spreaders, 1.5 mm, under 20 servos | 148 | 148 | section 2 (Craig-approved, t331u) |
| SBC module | 28 | 28 | carrier and heat sink **TBD** |
| PCM brick | 429 | 429 | section 2; Phase 3 sim needs ≥ 376 g for 30 min (Craig-approved, t331u: fixed at 429 g) |
| Battery cells | 327 | 480 | section 5 |
| Skin | 444 | 789 | section 13 |
| Skin snap magnets and steel discs, 40 points | 55 | 55 | section 3 (count Craig-approved, t331u) |
| Knee assist springs, cords and drums ×2 | 15 | 40 | `cad/knee_assist.scad` (drum + anchor ≈ 8 g each side) + spring and cord; **guess** |
| Tendon take-up carriers and springs ×40 | 40 | 90 | `cad/tendon_takeup.scad` (0.94 cm³ housing + slider + spring ≈ 1.6 g each); **guess** |
| Speakers, eye shells / LEDs / lenses, IR receivers and beacon parts, fan, dock contacts | 50 | 150 | **guess**; parts not selected |
| **Total** | **7,254** | **8,950** | |

- **Fits 15 kg with 6.05–7.75 kg of headroom** on these estimates (Craig-decided limit). The guess lines set most of the spread; the first weighed build replaces them.
- **Phase 3 checks the leg joints at this estimate (7.25–8.95 kg), not at the 15 kg cap** (Craig-decided, t320u). 15 kg stays as a stress case.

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

Items (a)–(g) are the parent's list; (h)–(o) are further conflicts found in the work.

| # | Conflict | Resolution | Status |
| :--- | :--- | :--- | :--- |
| a | **Rails.** Earlier docs had three rails (12 V, 6.0–7.4 V, 6.0 V); Craig's spec item 5 names a 6 V and a 12 V rail | Two rails, 6 V and 12 V, hips on 12 V | **Resolved, Craig-decided** (t319u, t322u, t323u) |
| b | **Mass.** The old 3.5 kg limit cannot hold the systems (servos alone 2.85 kg; full budget 7.25–8.95 kg) | Limit raised to 15 kg; the estimate is under it with 6.05–7.75 kg headroom | **Resolved, Craig-decided** (t320u); now under 15 kg |
| c | **Skin-on.** "Skin is a later add-on, not V1" in README, DESIGN, DIMENSION_SHEET, SCALE | Skin-on is the fully operational condition; wording replaced. Frame must still pass full ROM bare | **Resolved, Craig-decided** (t319u) |
| d | **"Carbon fiber frame"** (spec item 2) vs the repo: printed SLA resin parts (Formlabs Tough 2000, 1.20 g/cm³), stainless pins; no carbon fibre anywhere in `cad/` | Locked CAD and mass numbers stay on resin. Carbon fibre is carried as a Phase 4 option (Heavy-Duty spar inserts) only; the Heavy-Duty variant as drawn is resin with walls × 1.5. Heat spreaders route heat to PCM and vents, since resin is a poor heat sink | **Craig-approved (t331u)** |
| e | **Spine pogo pins vs skin coverage; skin magnets vs dock alignment magnets.** The skin covers the spine where the pogo contacts must be exposed. Spine snap magnets (frame) and the skin's steel discs sit near the dock's alignment magnets, which can pull on the discs and misalign or lift the skin | Skin gets a framed opening over the contact pad (no skin over contacts). No snap points within a keep-out zone around the dock contact and alignment-magnet area (distance **TBD**, needs a bench pull test); dock alignment magnets use an alternating-polarity pattern so the frame's snap magnets cannot seat on them | **Craig-approved (t331u)** |
| f | **4S pack for the 12 V buck.** 4S is 16.8 V at full charge; the XL430 maximum is 12.0 V; a buck that fails short (high-side switch shorted) would put up to 16.8 V on the rail. At the low end a 4S pack at 3.0 V/cell (12.0 V) cannot hold an 11.5 V output | Buck setpoint 11.5 V (Craig-approved). **Craig-approved (t331u):** overvoltage protection on the 12 V rail (crowbar or OVP cut-off below 12.0 V, upstream of the XL430s); converter cutoff about 3.125 V/cell. MX-64 tolerates up to 14.8 V; the C018 lists 4–14 V | setpoint Craig-approved; OVP **Craig-approved (t331u)** |
| g | **Duplication with the DittoBot kill-switch conventions.** Unit-1's E-stop mirrors DittoBot's convention (NC, break-to-open, series, one-way, no firmware re-enable). Copying text or ratings across repos would let them drift apart or mix stacks (`LOCKS.md`: stacks stay unmixed) | Unit-1 states its own requirement (section 8) and cites the DittoBot convention by name only; no DittoBot ratings, tests or files are copied; DittoBot is untouched | **Craig-approved (t331u)** |
| h | **Walk-in docking** (spec item 1) vs the firmware lock "Not a walk" and frozen items 2 and 4 | Docking is by hand placement until a walk is on the measurement card; the IR lock-on and seating hardware are built now | **Craig-approved (t331u)** |
| i | **Torso volume.** Torso ≈ 1,050 cm³ gross (`SCALE.md`). Hand pack 480 cm³ + PCM 466 cm³ (429 g) = 946 cm³ before battery, SBC (dev kit 166 cm³), bucks, speakers, fan | Battery and converters moved to the pelvis at S (266–408 cm³; needs 44–68 mm of pelvis height in an 85.8 × 70 mm footprint, pelvis height not drawn). **S torso is still over: contents 1,158–1,208 cm³ against 1,053 cm³ gross (110–115 %), flagged.** M 89–101 %, L and Heavy-Duty 62–70 % (`SCALE.md`, Size variants) | **Craig-approved (t331u)**; S torso flagged |
| j | **Frozen item 5 "E-stop cuts servo enable"** vs spec item 8 "cutting all power instantly" | Spec item 8 is stricter and meets item 5; frozen text unchanged | Craig's spec governs |
| k | **Hip and shoulder block width** (124 mm) vs human hip width 0.191 H (86–115 mm; value from Winter Fig. 4.1, not re-checked) | Stacked layout implemented in `cad/hip_block.scad` and `cad/shoulder_block.scad` (47.2 × 65.1 × 129.5 mm, 120.57 cm³; render-checked). Two hip blocks 94.4 mm: PASS for M, L, Heavy-Duty; **FAIL by 8.6 mm at S** (flagged); shoulders PASS | **Craig-approved (t331u)**; S hips flagged |
| l | **Knee continuous torque.** MX-64 continuous (20 % of stall) was below the knee hold torque at the old stance (0.63–0.78× on two legs) | **Fixed (Craig-approved t331u):** straighter stance target (-15, -212) mm = 29.95° knee flexion at S (was 48.5°), plus a passive spring assist (`cad/knee_assist.scad`, 3.06 kg·cm at the stance). Two-leg hold is now 1.33–1.80× of continuous at the base size; one-leg stall margin 2.79–3.58×. Per size and mass in `SIM_RESULTS.md` section 7. MX-106T and gear reduction not needed | **Craig-approved (t331u)**; skin-on duty unquantified, flagged |
| m | **Knee pin.** 6 RW (5.15 mm) reaches about 707 MPa under the new load | 5/16 in × 0.065 in 304 tube, about 75 MPa at 263 N (3 × 8.95 kg) vs about 234 MPa yield (3.1×) | **Craig-approved** (t327u) |
| n | **Gate 6: one new actuator class at a time** vs Dynamixel and C018 | Bring-up order in section 10 | **Craig-approved** (t327u) |
| o | **ESP32-S3 UARTs.** Two STS branches + Dynamixel line use all three | Console on USB, SBC link TBD | **Craig-approved** (t327u) |

## 15. Open TBD list

IR beacon and receiver parts; walk-in docking (firmware); state-of-charge method and charge-complete criterion; cell datasheet, C rating, pack volume; converter, OVP, contactor and fuse parts; servo temperature limits; skin thermal conductivity, fatigue and disc pull-out; snap keep-out distance; eye diameter, LED and lens; jaw and neck-tilt loads; STS3032 speed vs syllable rate; speaker drivers and amplifier; cloud provider, failover timeouts, companion app; SBC carrier and SBC–ESP32 link; MX-64 hole pattern; C018 idle current; Ecoflex 00-30 elongation.
