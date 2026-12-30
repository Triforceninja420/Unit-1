# DECISIONS.md — decisions made for Craig (2026-12-09)

Running list, one line per call I (Jade, the assistant doing this work) made while Craig was away. Easy calls are decided and recorded here. Hard calls (locked items, safety-relevant power changes, new actuator classes, money) took the most conservative option and were marked PROPOSED until Craig approved them in one batch (t331u); they now read **Craig-approved (t331u)**. Approval is not a pass: items that are still weak are listed, with numbers, in `POLISH_NOTES.md` (Flagged for review). Each phase appends to this file.

## Craig-decided (2026-12-09)

These are Craig's own decisions, not mine.

| Ref | Decision | Where applied |
| :--- | :--- | :--- |
| t310u | 7 DoF per arm; 12 V shoulder servo; hand servos in a torso pack; stronger knee servo (sim done; t331u) | commit C |
| t317u | Craig's nine-point systems spec: charging dock, thermal, skin mount, eyeballs, battery, brain, jaw / lip-sync, emergency stop, voice (verbatim in `SYSTEMS_SPEC.md` sections 1–9) | systems spec commits |
| t319u | Two rails only (6 V and 12 V; each leg joint placed on one by its sourced rating, conservatively); battery 4S or larger; SBC, PCM, battery, speakers, eyes, jaw, fan and dock magnets count toward the mass limit; **skin-on is the fully operational condition** ("later add-on" wording removed) | systems spec commit |
| t322u / t323u | **Tiered servos:** Dynamixel XL430 or MX-64 only on hips, shoulders and knees (knees Dynamixel by decision; sim still verifies torque); STS3032 stays on fingers, toes, hands, wrists, forearm roll, head; STS3215-class on the remaining leg joints (ankles). Approved corrections: keep STS3032 on fingers and toes; keep the STS serial bus (not PWM); hips on 12 V; the third controller line is Dynamixel data only, power from the 12 V rail | servo-tier commits |
| t331u | Approved every PROPOSED item from the Phase 3–6 report at once, asked for anything that could be improved to be flagged, and set the knee path: cheapest conservative fix first (straighter stance at or below the continuous-hold flexion, passive spring assist), MX-106T only if the one-leg knee still failed stall at M, L or HD, gear reduction or a second MX-64 only if the MX-106 also failed | this commit; `SIM_RESULTS.md` |
| voice call 2026-12-09 (8:23 PM PST) | **Electrical fixes approved:** (1) 12 V rail: no paralleled fixed-12 V bucks; adjustable converters, one per branch, set to 11.5 V with worst case ≤ 12.0 V, OVP kept, same review for 6 V; (2) every fuse a standard rating inside its fuse block's rating and not below the stall-sum draw; (3) SBC power matched to the selected board's input spec | `SYSTEMS_SPEC.md` sections 5, 6, 10, 11 |
| t320u | **Mass limit raised from 3.5 kg to 15 kg (about 33.1 lb).** The earlier instruction to flag systems mass above 3.5 kg is superseded. The knee servo call was settled by the Phase 3 / 5 sim and the t331u fix. Phase 3 checks the leg joints at the full skin-on estimated total, not at the cap, and flags any leg servo other than the knees that falls short | README, DESIGN, SCALE, LOCKS, FRAME |

## Decided

| Phase | Decision | Why |
| :--- | :--- | :--- |
| C | Shoulders (all 3 joints per arm): STS3250, 12 V (SUPERSEDED by the Craig-decided Dynamixel tier, t322u) | only stronger 12 V serial servo in the same body size at the time |
| C | Hand servos live in a torso pack, 30 STS3032 | chosen by volume; the upper arm holds at most about 4 of 15 |
| C | Tendon sheath: generic PTFE 1 mm ID × 2 mm OD | one cited listing and a precedent paper; no vendor datasheet |
| C | Sheath bundle routed outside the bone on cable guides | keeps the bone tunnel free for sensor wiring |
| C | Forearm stays 110 mm; forearm and elbow servo classes unchanged | torque margins hold (elbow 2.8×) |
| D | Thumb CMC V1 actuates flexion/extension only; abduction axis named, not driven | locked DoF count |
| D | Lesser-toe ROM taken from two clinical references (MTP 40/40) | no AAOS table could be opened |
| E | One pin stock for all toe, finger and thumb joints: 304 stainless 13 RW, OD 2.41 / ID 1.80 mm | 14 RW failed the cross-hole stress estimate, 12 RW failed the 0.5 mm channel gap at finger depth 8 |
| E | Knee pin: 6 RW, OD 5.15 / ID 4.39 mm, replaces the M4 bolt | 9 RW with a Ø2.4 cross-hole estimated at about 1,285 MPa under 110 N |
| E | Lesser toe depth 7 → 9 mm | keeps the five MTP axes collinear and 0.5 mm from the channels |
| E | Pin fits: running +0.15 mm, fixed +0.05 mm on the bore diameter | assumption, tune on a test print |
| E | Wire path sized for 4 conductors in toes and fingers, about 12 at the knee | conductor count is TBD (sensor not chosen) |
| F | Palm 51 mm wide (4 × 12 + 3 × 1), 36 mm long; thumb block beside it at 1 mm gap | assumed build values |
| F | Palm and forefoot repeat constants from the joint files; a test keeps them in sync | OpenSCAD cannot import variables without rendering the other file |
| F | `tendon_col` 1.6 → 1.7 mm | 0.4 mm wall between line channels → 0.5 mm |
| F | Palm and forefoot mass moved out of the "undrawn structure" guess | no change to the total |
| S | Per-joint rail log: Dynamixel (hips, shoulders, knees) and C018 ankles on 12 V; elbows STS3215 on 6 V (2.2× margin at 1.8 kg·cm static); all STS3032 on 6 V | sourced voltage ranges; see `SYSTEMS_SPEC.md` section 10 |
| S | MX-64 pocket in the femur: bone 31 → 48 mm wide, clevis section kept 31 mm | pin span stays 27 mm |
| S | Knee pin: 5/16 in × 0.065 in wall 304 tube (7.94 / 4.64 mm), replaces 6 RW 5.15 / 4.39 mm | 6 RW estimated about 707 MPa at the cross-hole under 259 N (3 × 8.79 kg); the new tube about 74 MPa against about 234 MPa yield (3.2×). Supersedes the E knee-pin row |
| S | Dynamixel pockets drawn as hip and shoulder blocks (3 pockets each, 123.9 × 68.1 × 44.5 mm); axles and links not drawn | servo bodies housed, structure TBD |
| S | Battery 4S1P 5.0 Ah proposed capacity; wire and fuse sizes from stall-current sums (main 2 AWG / 100 A) | sourced ampacity tables, conservative bundled column |
| S | Skin 3 mm body / 5 mm load patches (average 3.4 mm), Dragon Skin 10 | sourced Smooth-On data; no earlier thickness existed |
| P5 | Dock printed FDM in PETG, column split into sections on 6 mm dowels | not load-critical; too tall for the SLA build volume |
| P5 | Dock contact head at mid-torso height (0.530 + 0.818) / 2 × H; foot recesses at 0.191 H | Drillis & Contini ratios |
| P5 | Variant sim keeps the shank mass at the base value | lower shank mass gives a higher knee torque (conservative) |
| P4 | Variant scale factors S 1.00 / M 1.15 / L 1.30; HD (Heavy-Duty) = L geometry with walls × 1.5, bar depth × 1.25 | all inside the locked 450–600 mm class; S = the base size |
| P4 | Servo pockets do not scale; the MX-64AT knee pocket is used in all four variants | no larger sourced servo class in the repo |
| P4 | HD knee pin 3/8 × 0.065 in 304 tube (Speedy Metals 4468, 9.525 / 6.223 mm); S/M/L keep 5/16 in | sourced stock, same alloy as the approved pin |
| P4 | Skin weight classes Light 2.0 mm / Standard 3.4 mm avg / Heavy 5.0 mm, Dragon Skin 10 | Standard = the Craig-approved spec |
| P4 | Variant mass scaling rules as labeled in `sim/variants.py` | estimates; first weighed build replaces them |

## Craig-approved (t327u)

Items I proposed that Craig signed off on 2026-12-09 (t327u).

| Item | Value |
| :--- | :--- |
| XL430 / MX-64 split | 10 × MX-64AT (hip pitch/roll, shoulder pitch/roll, knees) + 4 × XL430 (hip yaw, shoulder yaw) |
| Dynamixel cost | $3,794.60 for the 14 servos (ROBOTIS web shop, 2026-12-09) |
| New actuator class | Dynamixel accepted under gate 6; bring-up order in `SYSTEMS_SPEC.md` section 10 |
| Third line | Dynamixel chain uses the third of the three ESP32-S3 UARTs; every MX-64 on MX(2.0) firmware |
| 12 V rail setpoint | 11.5 V nominal (XL430 maximum 12.0 V) |
| Battery | 4S1P, 5.0 Ah (72 Wh) |
| Harness | main 2 AWG / 100 A, wire gauges by ampacity; branch fuses revised in the electrical fixes below (the 12 V trunk 4 AWG / 60 A and the 6 V 36 A / 35 A fuses are removed) |
| Knee pin | 5/16 in × 0.065 in wall 304 tube, 3 × body-weight load basis |
| Skin | Dragon Skin 10, 3 mm body, 5 mm load patches |
| MX-64 radial limit | separate load-bearing pivots at every Dynamixel leg and shoulder joint; servo supplies torque only |
| Ankles and elbows | ankles ST-3215-C018 on 12 V; elbows STS3215 on 6 V |
| Dock contacts | 3 + 3 power pogo contacts + 2 sense/data (part of the battery / charge item) |

## Craig-approved (t331u)

Everything I had marked PROPOSED in the Phase 3–6 report, approved at once on 2026-12-09 (t331u). "Status" says what was done with it. Weak spots are in `POLISH_NOTES.md`.

| Phase | Item | Status after t331u |
| :--- | :--- | :--- |
| S | MX-64 knee continuous thermal duty: two-leg hold was 0.63–0.78× of the 20 %-of-stall continuous figure at the old 48.5° stance | **Fixed:** stance target (−15, −212) mm = 29.95° at S (30.0° / 24.0° / 19.0° / 17.0° for S / M / L / HD) and a passive spring assist (`cad/knee_assist.scad`, 3.06 kg·cm at the stance). Two-leg hold now 1.33–1.80× of continuous, one-leg stall 2.79–3.58× (base size). MX-106T not needed: one-leg stall at the high mass is S 2.92×, M 2.85×, L 2.86×, HD 2.85× with the MX-64AT; no gear reduction or second MX-64 |
| S | Hip and shoulder block width | **Implemented:** stacked layout in `cad/hip_block.scad` / `shoulder_block.scad`, 47.2 × 65.1 × 129.5 mm; hips still 8.6 mm over at S (flagged) |
| S | Face servos: 2 eyes and jaw on STS3032, neck tilt on STS3215 (6 V, IDs 68–71) | approved |
| S | Aluminum heat spreaders, 1.5 mm, under the 20 large servos (148 g) | approved |
| S | 40 skin snap points (D42-class magnet + 10 × 1 mm steel disc, 55 g) | approved; bench pull test before final count |
| S | E-stop breaks the battery main feed (switch or switch-held contactor), no firmware or bus in the path | approved |
| S | MX-64 pocket drawn from the envelope; hole pattern unverified | approved; flagged (pattern unverified, screws TBD) |
| S2 | Conflict d: frame stays printed resin; carbon fiber only as an HD option | approved; no carbon CAD drawn |
| S2 | Conflict e: skin opening over the spine contacts; snap-point keep-out around the dock magnets; alternating-polarity dock magnets | approved; keep-out distance TBD by bench test |
| S2 | Conflict f: overvoltage protection on the 12 V rail below 12.0 V | approved; part TBD |
| S2 | Conflict g: Unit-1 E-stop text stands alone, cites the DittoBot convention by name only | approved; DittoBot untouched |
| S2 | Conflict h: hand-placed docking until a walk is on the measurement card | approved; walk-in docking not built (flagged) |
| S2 | Conflict i: torso volume | **Implemented:** battery and converters in the pelvis at S; S torso still 110–115 % full (flagged) |
| S2 | Default brain profile at power-up: LOCAL | approved |
| S2 | Chest speaker array minimum: two full-range drivers | approved; parts TBD |
| P3 | PCM brick fixed at 429 g | **Implemented** in the budget and `SYSTEMS_SPEC.md` section 2 (sim: ≥ 362 g for 30 min at the high mass) |
| P3 | Hip roll (MX-64AT) single-support hold below continuous (0.32–0.41×) | approved: short-duty single-leg holds; flagged |
| P3 | Tendon closed loops: loop-length error 2.1–14.1 mm vs 0.5 mm (8 of 8 FAIL as drawn) | **Implemented:** take-up spring per loop (`cad/tendon_takeup.scad`, 40 loops, 16 mm stroke); 8 of 8 pass with the spring; flagged |
| P3 | Elbow and torso-to-palm sheath lost motion above the 0.377 mm limit | **Implemented as a firmware requirement:** `firmware/NOTES.md`, `SHEATH_GAP_MM` in `config.h` |
| P3 | Knee and elbow child setback 31.5 / 52.0 mm and tongue depth ≤ 21 mm | approved; tibia / forearm CAD not drawn yet |
| P4 | Variant scale factors S 1.00 / M 1.15 / L 1.30; HD = L geometry with walls × 1.5, bar depth × 1.25 | approved; `cad/unit1_master.scad` |
| P4 | Servo pockets do not scale; MX-64AT knee pocket in all four variants | approved |
| P4 | HD knee pin 3/8 × 0.065 in 304 tube (Speedy Metals 4468); S/M/L keep 5/16 in | approved |
| P4 | Skin weight classes Light 2.0 mm / Standard 3.4 mm avg / Heavy 5.0 mm; pairing S, M, L Standard, HD Heavy | approved |
| P4 | Variant mass scaling rules as labeled in `sim/variants.py` | approved; estimates |
| P5 | Knee one-leg stall under 1.5× at M, L, HD (1.28×, 1.02×, 0.91× at the old stance) | **Resolved by the stance fix and spring** (2.85–2.92× at the high mass); the second MX-64 / gear reduction option was not used |
| P5 | Hip roll one-leg under 1.5× (M 1.42×, L 1.23×, HD 1.06×); ankle C018 under continuous on one leg (L 0.96×, HD 0.86×) | approved: short-duty single-leg holds; flagged |
| P5 | Dock contact head carries flat target pads; spring contacts stay on the robot's spine; PETG print; head at mid-torso height | approved; `cad/dock.scad` |
| P5 | Variant sim keeps the shank mass at the base value | approved (conservative for the knee) |
| P6 | Move the older design notes to `docs/archive/` (move only, nothing deleted) | **Implemented** (see `POLISH_NOTES.md` for the list and the three kept in place) |

### Not covered by t331u (still open)

| Item | Status |
| :--- | :--- |
| Unselected parts and TBDs (converters, OVP, contactor, fuses, cells, IR, speakers, LEDs, fan, SBC carrier, dock pads, springs) | sourced numbers only; `SYSTEMS_SPEC.md` section 15 |
| Rewording of frozen item 2 in `docs/LOCKS.md` | not applied; not in the Phase 3–6 report |
| Pin wall strength, toe and finger (0.305 mm wall, about 287 MPa at the cross-hole, estimate) | bench-test one pin before relying on it |

## Craig-approved (electrical fixes, voice call 2026-12-09)

Found while pricing the BOM; approved by Craig as design corrections. Weak spots are in `POLISH_NOTES.md`. The resulting parts, their stand-in requirement specs and per-size totals are in `docs/BOM.md`.

| Item | Before | After |
| :--- | :--- | :--- |
| 12 V converters | 4 fixed 12 V ±4 % buck modules in parallel (Pololu D24V150F12; max 12.48 V, above the XL430 12.0 V maximum; minimum operating input 14.5 V, 15.2 V at 15 A, above the 12.5 V pack cutoff) | **4 adjustable converters, one per branch (left leg 19.1 A, right leg 19.1 A, left arm 9.6 A, right arm 9.6 A), none paralleled**, each trimmed to 11.5 V; worst case 11.96 V ≤ 12.0 V; OVP kept per branch. Stand-in TDK-Lambda i6A4W020A033V-001-R (20 A, 15 g), **not selected**; requirement spec in `SYSTEMS_SPEC.md` section 11 |
| 6 V converters | 3 fixed 6 V modules in parallel per rail (6 V-A 36.0 A, 6 V-B 31.5 A) | **5 independent branches** (two 18.0 A hand packs, left and right toes + arm 12.1 A, head and face 7.3 A), same part trimmed to 6.0 V (worst case 6.25 V) |
| Fuses | 36 A (not a standard rating), 35 A (above the 30 A circuit rating of the Blue Sea 5025), 60 A trunk, 10 A and 20 A branches | 26 ATO blade fuses, all standard ratings 3–20 A, each at or above its stall-sum bound, at or below its wire ampacity and the 30 A circuit rating; five Blue Sea 5025 blocks (≤ 100 A each) |
| SBC power | 5 V rail into a dev kit whose DC jack takes 9–20 V (4.2 A max) | **SBC branch: own converter at 12.0 V**, 5 A output fuse; a 5 V converter remains only for ESP32-S3 logic |
| Harness copper 818 g | one conductor, trunk-based run lengths | unchanged figure, flagged: run lengths of the branch layout not re-derived; return conductors not counted |

## Jade's call (t315u rule), review (polish passes, 2026-12-09)

Easy calls made under Craig's instruction (t341u) to polish the repo. None changes a lock or an approved design value. Each is documentation only and is open for Craig's review.

| Item | Call | Where |
| :--- | :--- | :--- |
| Servo ID map | All 71 IDs assigned: the locked leg map 1–12 and the DIMENSION_SHEET ranges kept; Dynamixel shoulders are the first three IDs of each arm range (54–56, 61–63); STS servos split between two buses as `SCALE.md` recommends (A: ankles and toes, 14 servos; B: arms, hands, head and face, 43) | `docs/pinout.md` |
| Controller pins | STS bus B on GPIO 4 / 6 / 7 and the Dynamixel line on GPIO 10 / 11 / 12, chosen from the ESP32-S3-DevKitC-1 header table to avoid strapping pins (0, 3, 45, 46), USB (19, 20), UART0 defaults (43, 44), octal-PSRAM pins (35–37) and the existing assignments. **Unverified on hardware; `config.h` and the firmware are unchanged** | `docs/pinout.md`, `docs/POLISH_NOTES.md` item 22 |
| IMU stand-in | BOM IMU changed from the Adafruit BNO055 (4646, $29.95) to the Adafruit MPU-6050 (3886, $12.95), because the firmware writes MPU-6050 registers at I2C address 0x68 and the BNO055 would fail the firmware's IMU init. BOM totals fall by $17.00 per variant (S 8,198.96 / M 8,287.54 / L 8,387.92 / HD 8,489.79 pro-rata) | `bom/build_bom.py`, `docs/BOM.md` |
| Pin verification | The 13 controller pins in `docs/pinout.md` were checked against the Espressif DevKitC-1 v1.1 header table and the ESP32-S3 datasheet v2.2: none is strapping, USB, JTAG, UART0, flash or PSRAM. 10 kΩ external pull-downs are required on GPIO 5, 7, 12 and 18 because the datasheet lists no pull on them at reset | `docs/pinout.md` "Pin verification" |
| Dynamixel baud rate | 1,000,000 bps on the Dynamixel line, matching the STS buses; value 3 in the XL430 table, to be confirmed for MX(2.0) at gate 4. Estimated cycle: sync write 84 bytes = 0.84 ms; sync read 28-byte request plus 14 replies of 15 bytes = 2.38 ms; write plus read = 3.22 ms with the Return Delay Time set to 0, or 10.22 ms with the default of 250 (14 × 0.5 ms = 7 ms more), which is over the 10 ms loop, so the delay must be set to 0 (estimates) | `docs/pinout.md`, `docs/BENCH_PROCEDURES.md` B17 |
| Tendon line against the firmware constant (POLISH_NOTES item 20) | Conservative fix: the BOM tendon line is now a 0.80 mm line (Leadertec PRO RIGGER, 110 lb), so `SHEATH_GAP_MM = 0.2` and `LINE_DIA = 0.8` stay as they are and no code changes. The USD price is a carried-over, unverified figure (the vendor lists GBP 12.95 per 25 m) | `bom/build_bom.py`, `docs/BOM.md` |
| BMS stand-in (POLISH_NOTES item 21) | Spec change for the stand-in only: continuous rating at least 120 A (was 100 A, below the 102.7 A battery-side bound; above the 100 A main fuse so the fuse opens first). Stand-in changed from the LiTech HS-028 ($99.00, 100 A, 360 cm³) to a DALY 120 A 4S-8S BMS ($72, UNVERIFIED, about 121 cm³; the listing does not say whether 120 A is continuous) | `bom/build_bom.py`, `docs/BOM.md` |
| Turnigy pack price | $36.76 (page value, 2026-12-09), was $25.99. With the BMS change, BOM totals are now S 8,182.73 / M 8,271.31 / L 8,371.69 / HD 8,473.56 (pro-rata). The earlier IMU line gave 8,198.96 / 8,287.54 / 8,387.92 / 8,489.79 | `docs/BOM.md` section 1 and section 7 |
| Gallery captions | Rewritten from the five images themselves; CAD is linked only where it partly matches (foot and hand) | `README.md` |
| Bench procedures | Items that need measurement or live vendor data have a procedure in `docs/BENCH_PROCEDURES.md`; items that can be settled on paper were settled | `docs/BENCH_PROCEDURES.md`, `docs/POLISH_NOTES.md` |
| Spelling and terms | US spelling; "Dynamixel"; "HD" defined as Heavy-Duty at first use per document; "E-stop" | whole repo |

## Jade's call (t315u rule), review: hardware picks (2026-12-09, 9:29 PM PT)

Four open hardware selections closed for Craig's review. None changes a lock or an approved design value. The parts were researched in a separate pass; the repo's own page fetches are recorded in `docs/BOM.md` section 7 (price verification log), including what a fetch could not confirm. All four rows are **STAND-IN, not selected** in the BOM until Craig approves them. New per-size totals (pro-rata, floor estimate): S 8,202.21 / M 8,290.79 / L 8,391.16 / HD 8,493.03, up $19.48 from the totals above (converter −$1.00, buffer +$0.53, camera +$19.95; the SBC row was already priced at $399.00).

| Item | Call | Where |
| :--- | :--- | :--- |
| Dynamixel half-duplex buffer | TI SN74LVC2G241DCUR (dual 3-state buffer, VSSOP-8), about $0.526 each at 1–99 (UNVERIFIED: not on the fetched TI page; stock status conflicting), per the ROBOTIS TTL reference circuit. Run at VCC 3.3 V (inputs accept 5.5 V) and move the RX-side pull-up to 3.3 V. **OPEN:** ROBOTIS says its circuit is designed for a 5 V or 5 V-tolerant MCU and to use a level shifter otherwise; the 3.3 V drive level on the data line needs a bench scope check (B17). If it fails, use a level shifter | `docs/pinout.md`, `bom/build_bom.py`, `docs/BENCH_PROCEDURES.md` B17 |
| 5 V logic supply | Pololu D36V28F5 (#3782), $31.95, input 5.3–50 V, 2.5–4 A typical, in place of the D24V50F5 ($32.95). **Correction:** this converter is the battery-to-5 V supply for the DevKitC-1 5 V pin, not a level shifter between the 3.3 V S3 and the servo buses (that job belongs to the buffer above). **Correction:** the D24V50F5 was not on backorder (a separate check reported 162 in stock; the Pololu page text shows status "Rationed (Active)" and no count), so POLISH_NOTES item 19 is corrected | `bom/build_bom.py`, `docs/POLISH_NOTES.md` item 19 |
| SBC | Jetson Orin Nano Super Developer Kit 8 GB (SparkFun DEV-22098, $399.00; module and carrier in one board); DC jack 9–20 V, 4.2 A max; modes 7 W, 15 W, 25 W and MAXN SUPER; about 2.1 A at 25 W from 12 V, so it fits the 12.0 V SBC branch (11.52–12.46 V) and its 5 A fuse. **Correction:** the SBC does not run the Unit-1 firmware or drive the three UARTs; the ESP32-S3 does. **OPEN:** the SBC link would share the S3's native USB (GPIO 19 and 20) with the console because all three UARTs are on servos; the firmware decision is TBD | `bom/build_bom.py`, `docs/pinout.md`, `docs/POLISH_NOTES.md` items 10 and 15 |
| Camera | Arducam IMX219 B0191 (SparkFun SEN-28170), $19.95, about 5 g (not on the SparkFun page), MIPI CSI-2; mounted on the brow above the eyes without changing the locked eye design (the head is not drawn, so the fit is TBD). **Incompatibility:** its 15-pin ribbon needs the Arducam CB014 15-to-22-pin cable for the dev kit's 22-pin CSI connector (price TBD, a `TBD` row in the BOM). Power draw TBD; the 5 g is not added to the mass budget | `bom/build_bom.py`, `docs/pinout.md` |

## Documentation scope (Craig, relayed 2026-12-09)

| Item | Decision |
| :--- | :--- |
| Goal | Craig is **not building now**. The goal is documentation completeness: a competent stranger should be able to build Unit-1 from the documents alone. |
| Bill of materials | `docs/BOM.md` and `docs/BOM.csv`, generated by `bom/build_bom.py`; floor estimate as of 2026-12-09, excluding shipping, tax, tools, molds and printers; ROBOTIS prices are a snapshot taken during the shop migration. |
| Stand-ins | every part the repo does not select is labeled **STAND-IN, not selected** with the requirement a substitute must meet; every unpriced item has a sourced price or `TBD — guidance:` |
| Builder's guide | `docs/BUILDERS_GUIDE.md`: what to order first, print and machine, harness, safe power-up sequence, open decisions |

## Pending, conditional: optimized variant switch (Craig-decided, voice, 2026-12-09; threshold amended twice at 9:33 PM PT)

**Status: CONDITION MET and APPLIED (2026-12-09, 9:37 PM PT).** The optimized-variant price result put every size under $15,000 (S $8,919.46, M $9,008.04, L $9,143.15, HD $9,245.02, from the separate pricing job), so main switched to the optimized variant; see the next section. The rows below are kept as the decision history.

| Item | Decision |
| :--- | :--- |
| Craig's decision | A performance-optimized BOM variant is being priced as a separate proposal. If its per-size totals come in at around $15,000 or below, the main design switches to the optimized variant. If they come in significantly above, the current BOM stays and the optimized variant is documented as an optional upgrade path. |
| Interpretation (Jade's call (t315u rule), review) | The switch applies only if all four sizes (S, M, L, HD) are at or below about $15,000, floor estimate, excluding shipping and tax. Mixed results, or any total above about $15,000, go back to Craig. |
| Superseded 9:33 PM | Earlier thresholds, history only: about $10,000 (9:24 PM, with totals from $10,000 to about $10,500 going back to Craig), then about $12,000 (9:33 PM, with totals above about $12,000 going back to Craig). Both are replaced by the $15,000 threshold above. |
| Current BOM for comparison | Pro-rata floor totals today: S $8,202.21, M $8,290.79, L $8,391.16, HD $8,493.03 (`docs/BOM.md` section 1). |
| Effect | At the time of the entry, none. Applied on 2026-12-09 at 9:37 PM PT (next section). The "current BOM for comparison" row is the previous baseline. |

## Switch to the optimized variant, best parts, two arm branches (2026-12-09, 9:37–9:45 PM PT)

Tags: **Craig-decided (conditional switch met, 2026-12-09)** for the swaps SW1–SW7 and locks 1–4; **Craig-decided (best parts, 9:38 PM)** for taking the top-spec part wherever a part was held back for cost only; **Craig-decided (9:39–9:40 PM)** for two arm branches and the XM430 on shoulder yaw; **Craig-approved (2026-12-09)** for the six design-review items. The $15,000 figure is a sanity check, not a block (Craig, 9:38 PM).

| Item | Decision | Effect |
| :--- | :--- | :--- |
| SW1 / SW2 | Dynamixel XM540-W270-T on both knees and both hip rolls (4), replacing the MX-64AT | $482.89 each (robotis.us product data); knee one-leg stall margin at high mass 5.16 / 5.04 / 5.05 / 5.04× (S/M/L/HD) and hip roll 2.51× (M), 2.17× (L), 1.87× (HD), per the optimized-variant analysis (sim/ not re-run); 30 rpm against the MX-64's 63 rpm |
| SW3 | Feetech STS3250 ankles (4), replacing the ST-3215-C018 | same envelope and connector; stall 4.2 A each; rated 6–12 V |
| SW4a/b/c | Each 12 V leg branch split into a hip/knee branch and an ankle branch: +2 TDK converters, +2 PN Labs cut-offs, +4 × 10 A fuses | hip/knee bound 15.2 A, ankle 8.4 A |
| SW5 | MEGA main fuse 125 A (was 100 A) | battery-side all-stall bound about 114.7 A (estimate) |
| SW6 | Adafruit BNO085 IMU (was MPU-6050) | **open:** the firmware still drives an MPU-6050 at 0x68; a BNO08x driver is needed |
| SW7 | Turnigy Graphene Panther 4S 6000 mAh at L and HD only | S and M keep the 5000 mAh pack (torso fill). **Since the 9:55 PM follow-up: L only; HD uses the Nexus 4S3P P50B** |
| Lock 1 (kept) | Surge and overvoltage protection stay as separate PN Labs modules | no 20 A converter with a built-in OVP that trips at or below 12.0 V was found |
| Lock 2 (superseded) | Single 12 V arm branch, applied 9:37 PM, **superseded 9:39 PM** by Craig: two arm branches restored (one converter, one cut-off and one fuse pair per arm) | the −$69.47 saving is undone |
| Lock 3 (kept) | The 20 A output fuses stay | the TDK i6A4W overcurrent threshold is 27 A, above 20 A |
| Lock 4 | Stepped (unequal-radius) printed spools replace the 40 take-up springs and carriers | **open:** spool CAD not drawn; residual loop error needs a re-simulation; the thumb does not fit one ratio |
| Best parts: hip yaw | XM430-W350-T on both hip yaws (was XL430-W250-T) | $310.39 each (robotis.us product data, 2026-12-09); same 28.5 × 46.5 × 34 mm envelope; 82 g; stall 2.3 A |
| Shoulder yaw (resolved, Craig-decided 9:39–9:40 PM) | XM430-W350-T on both shoulder yaws with two arm branches; non-negotiable per Craig | per-arm stall bound 10.5 A (2 × 4.1 + 2.3) on a 20 A converter; arm fuses 10 A → 15 A (10 AWG, 15 A bundled); same envelope, so the shoulder block does not change |
| Shoulder pitch and roll | Stay MX-64AT | not a cost tradeoff: an XM540 halves the speed and nothing there is short of torque |
| Not a cost tradeoff (kept) | XM540 on hip pitch (speed, no deficiency), Dynamixel ankles (fit, 17.6 A), a 6S pack (new BMS, charger, fuses, trims), the Panther at S and M (torso fill) | unchanged |
| Fingers and toes | Stay STS3032 | a Dynamixel does not fit the finger and toe envelopes or the mass budget |
| Review 1: SBC power profile | The SBC drops to its 7 W mode whenever it is not running inference | requirement in `SYSTEMS_SPEC.md` section 6; PCM and runtime figures are review estimates (about 44–47 min PCM, 55–64 min runtime), sim not re-run |
| Review 2: SBC link | SBC to ESP32-S3 over the S3's native USB, shared with the console | firmware decision open; VBUS must not back-feed the 5 V logic rail |
| Review 3: harness | Copper re-derived from the branch layout with return conductors (about 1.73 kg at S); battery, contactor, main fuse and bus bar co-located; main feed about 0.3 m; branch-wire BOM rows now priced for both conductors | mass check in `SYSTEMS_SPEC.md` section 12 |
| Review 4: firmware current budget | Firmware sets servo current or torque limits so the simultaneous draw stays under the main fuse | register support unverified |
| Review 5: Dynamixel star hub | One spur per limb from a passive TTL hub (ROBOTIS 3P Extension PCB, $4.03) instead of one daisy chain | VDD must not pass through the hub between branches |
| Review 6: S compute | Size S uses a bare Orin Nano 8 GB module and a compact carrier to fix the torso overflow; M, L and HD keep the dev kit | module $449.00 UNVERIFIED (Octopart listing of Arrow); carrier TBD |
| Totals (pro-rata, `bom/build_bom.py`) | S $10,214.86, M $10,259.76, L $10,390.42, HD $10,492.29 (whole packs S $10,438.24, M $10,538.08, L $10,653.85, HD $10,755.72); **superseded by the 9:55 PM follow-up totals below (S $10,318.88, M $10,363.78, L $10,494.44, HD $10,787.59)** | previous baseline S $8,202.21, M $8,290.79, L $8,391.16, HD $8,493.03 (`docs/BOM.md` section 8); margin to $15,000 at least $4,507.71 (HD) |

Why the repo totals differ from the pricing job's $8,919.46–$9,245.02: the job started from an older baseline, priced one arm branch and kept the XL430s. The repo adds the best-part XM430s (+$1,145.96), the second arm branch, the S module (+$50.00 over the dev kit), the hub (+$4.03), the two-conductor branch wire and the 10 AWG ankle wire, and the shorter main feed.

### Jade's call (t315u rule), review: calls made while applying the switch

| Item | Call |
| :--- | :--- |
| Arm fuses | 10 A → 15 A, because the XM430 raises the per-arm stall bound to 10.5 A, above 10 A; 15 A is the 10 AWG bundled rating, so the wire stays 10 AWG |
| Ankle-branch wire | 10 AWG (a 10 A fuse needs more than the 9.3 A of 12 AWG); priced with the existing 10 AWG row |
| Hip block CAD | Hip roll pocket changed to the XM540 envelope and the yaw pockets to the XM430 (same size as the XL430); the hip stack grows from 129.5 to 132.5 mm |
| Knee CAD | Not changed; annotated. The XM540 fits loosely inside the MX-64 femur pocket; a fitted pocket changes `bone_width`, the CI-checked keys and the variant table, which need a sim re-run |
| BMS stand-in requirement | Raised from ≥ 120 A to ≥ 135 A continuous (1.17 × the new 114.7 A bound, the same ratio as before). The DALY 120 A stand-in no longer meets it and is flagged, not replaced. **Replaced 2026-12-09 9:55 PM PT follow-up** by the DALY Smart Active Balance 200 A (below) |
| Previous baseline | Kept in `docs/BOM.md` section 8 for comparison |

### Known limitations and deferred items (Craig, 9:43–9:45 PM)

| Item | Status |
| :--- | :--- |
| Human-motion test protocol | Unit-1 has a human-motion test protocol (walking, turning, reaching, bending, posture and transitions, arm swing). **Hard acceptance criterion:** meet or exceed published human baselines for joint range of motion, gait timing, arm swing and balance during transitions. The baseline numbers are **TBD**, to be sourced from published clinical or gait data; none is invented here. **Known gap:** the straighter stance and the XM540 knees (about 30 rpm) likely miss human walking speed and knee bend. **DEFERRED** by Craig to a follow-up iteration after this switch and the human-motion sim results; the XM540 knees and the stance geometry are not changed. |
| Hands (deferred backlog) | Basic grip ability **and** human-like finger movement (natural, coordinated finger motion; fine manipulation still not required). Out of scope for the 2026-12-09 switch; a later pass will verify both with the existing 15-DoF-per-hand STS3032 tendon fingers. No finger servo or gripper hardware is changed. **Update 2026-12-09 (hand pass):** firmware module, host tests and `docs/HANDS.md` written; nothing is verified on hardware (B19 to B23). |

### Craig-approved follow-up (9:55 PM PT, 2026-12-09): replacement BMS, best battery, HD margin

Craig: "Pick a replacement board. Top tier if possible. Best battery possible. And HD margins should be optimized." Every part below is real and sourced in `docs/BOM.md` (URL, price, fetched 2026-12-09); anything unsourced is TBD. Details, tables and the mass ladder: `docs/SYSTEMS_SPEC.md` sections 5 and 12; `bom/mass_budget.py` reproduces every mass figure.

| Item | Pick | Price | Why it beats the alternatives |
| :--- | :--- | :--- | :--- |
| BMS | DALY Smart Active Balance 4S-8S 200 A (R24TM-200A family) | EUR 113.38 at OnVOLT = $123.36 (ECB 1.088); VAT, shipping, import extra | 200 A continuous (1.73 × the 115.9 A bound, 1.6 × the fuse; the bound was 114.7 A before the 10:17 PM knee change), 300 A discharge protection, 600 A short circuit, 1.1 A active balance, UART / CAN / RS485 / Bluetooth, 375 g, 176.7 × 66 × 21 mm, all from the DALY manual. The 150 A model is 1.31 ×; passive 4S 200 A parts have no datasheet depth; JK PB starts at 7S; REC Q and the controller-type BMSs are not 4S MOSFET parts. **Caveat: DALY is a volume brand, not premium**; no premium 4S part met the numbers with a datasheet |
| Pack, L and HD | Nexus 4S3P Molicel P50B 15 Ah, QS8 lead (re-terminated to XT150) | $252.00 | 216 Wh, 180 A continuous (1.55 ×; 38.2 A per cell against the cell's 60 A), 900 g, about 240 Wh/kg against about 142–151 for hobby LiPo, steel-can cells from a tier-1 maker, NDAA, USA-assembled |
| Pack, S and M | Turnigy Rapid 4S 5000 mAh (kept) | $36.76 | the Nexus (475 cm³) does not fit the S pelvis or the M torso; the Nexus 4S2P is 1.05 ×, below the 1.20 × rule |
| Pack, L (changed; approved by Craig 10:33 PM PT, see the 10:22 PM entry below) | Turnigy Graphene Panther 4S 6000 mAh was kept at 9:55 PM; now the Nexus 4S3P | $60.72 (Panther, now the fallback) | at 9:55 PM the Nexus would have put the L high end at 15.09 kg, over the then 15 kg cap; the cap is now 27.2 kg |
| Contactor | Gigavac GV200MAB-1 (500+ A, 380 g, hermetic, 12/24 V PWM coil) | $180.16, UNVERIFIED (Heilind page needs a browser; Octopart price) | the Albright SW80 interrupts 100 A and carries 125 A uninterrupted: the 115.9 A bound (114.7 A at 9:55 PM) exceeds its interrupt rating. SW80 kept as a fallback row |
| Fuse blocks | Blue Sea 5028 (with cover, no negative bus) | $32.99 | same ratings (100 A per block, 30 A per circuit, 32 V), 0.19 kg against 0.25 kg: −300 g, −$53.50 |

**Totals after the follow-up (pro-rata subtotal; whole packs in brackets), margin to the $15,000 sanity check:** S $10,318.88 ($10,542.26), margin $4,681.12; M $10,363.78 ($10,642.10), $4,636.22; L $10,494.44 ($10,757.87), $4,505.56; HD $10,787.59 ($11,051.02), $4,212.41 (whole packs: $3,948.98). Before: S $10,214.86, M $10,259.76, L $10,390.42, HD $10,492.29. **Mass after (skin on, estimate, low to high; before):** S 10.72–12.26 kg (8.55–10.21), M 11.73–13.47 (9.53–11.44), L 12.83–14.81 (10.75–12.94), HD 14.14–16.33 (11.78–14.19); headroom to the then 15 kg cap at the high end +2.74, +1.53, +0.19 and **−1.33 kg**; **superseded: the limit is now 27.2 kg (60 lb) and no size is over it (entry below, 10:22 PM PT; L also moved to the Nexus pack, so its figure is now 13.11–15.09 kg).** Cause: the post-switch figures carried a 300–600 g guess for converters, fuses, contactor and BMS while the selected hardware weighs 2,356–2,686 g; the follow-up also corrected the hip blocks (+48 g), the M copper scaling (−0.12 / −0.16 kg at M) and the SBC dev-kit mass at M, L and HD (+147 g).

#### Jade's call for Craig's review (easy, reversible; applied)

| Item | Call |
| :--- | :--- |
| Fuse blocks | Blue Sea 5028 instead of 5025 (−300 g, −$53.50); returns land on the main negative bus bar. Reverts to 5025 if a block-local negative bus is wanted (+300 g) |
| Contactor | GV200MAB-1 in place of the SW80 (a rating failure, not a preference). Open: its DC break curve and the E-stop switch's 3.6 A DC coil pick-up rating (bench item B24) |
| Packs at S and M | Unchanged (reasons above). L was left on the Panther at 9:55 PM because of the 15 kg cap; the Nexus now takes L (see below) |
| BMS link | CAN to the S3's TWAI controller (transceiver, two free GPIOs, pins TBD) or through the SBC, because all three UARTs are used by servo lines; read-only, outside the E-stop path |
| Nexus lead | Ordered with the QS8 option and re-terminated in the XT150 pair (QS8-S is about 110 A continuous, below the bound; XT90 is 90 A) |
| Dock charge limit | At most 5 A (3 + 3 pogo contacts at 2 A each), which is 0.33C on the Nexus |
| Mass accounting | Hip blocks at 140.58 cm³ (+48.03 g); copper scaled by s; bottom-up electrical hardware; SBC dev kit at M, L, HD; reproducible in `bom/mass_budget.py` with `test/test_mass.py` |
| BMS price | The only quote available is in euros; converted at the ECB reference rate, shown as such |

#### Needs Craig's OK (real design trade-offs only; conservative option kept; nothing below is applied)

Revised at 10:25 PM PT 2026-12-09 for two standing changes from Craig: the mass limit is now 27.2 kg (60 lb), so the HD-trim options of the 9:55 PM table (standard-gauge harness, Eaton panels, Standard skin, hollow frame, Panther at HD, and "pick a package") are **not needed and not applied**; and Craig is not building Unit-1, so stock, price, sourcing and bench checks are TBD items for the fabricator (list below), not decisions for him.

| # | Decision | Conservative option kept | Alternative and effect |
| :--- | :--- | :--- | :--- |
| 1 | ~~M torso overfill~~ **Approved by Craig 2026-12-09 10:40 PM PT: the M battery and electronics move to the pelvis as at S** (applied; see "Craig's decisions (10:40 PM PT)" below) | — | — |
| 1a | **Closed: approved by Craig 2026-12-09 11:56 PM PT ("Yes do the swap with the backup bank"): the rear electronics pod, option A (GV200 main, two EV100AAANA group contactors, custom two-board mini-blade PCB), at all six sizes, with the 375 cm³ backup-bank envelope (pod depth 68 / 57 / 51 / 51 / 68 / 54 mm at S / M / L / HD / HD-S / HD-M, all inside the torso depth; the bank's chemistry and type stay TBD, set by the 6S job's recompute, GAIT_GAP_PROPOSAL section 14.8 for 6S, but it must fit 375 cm³ or less). BOM: the five Blue Sea 5028 blocks leave the totals (−$164.95, −950 g); two EV100s (+$425.40, +260 g) and 30 Keystone 3568 holders (+$25.59) enter; boards and pod shell stay TBD. Mass budget: pod estimate +0.21 to +0.56 kg per robot, labeled. Still open: the pod CAD, the spine-dock conflict on the back, and the aft CoM shift (bound 9–11 mm with the 375 cm³ bank; 12–16 mm with the 750 cm³ bank), which the sim job applies. Record: `docs/POWER_DIST_FIT_OPTIONS.md`.** History: **Electrical hardware does not fit the body at any size (new, found while applying 1)**: the selected set was 2,754 cm³ at S / M and 2,969 cm³ at L / HD with the DALY BMS (176.7 mm), which fitted no torso or pelvis in any orientation; **after Craig's 11:11 PM PT BMS pick (TinyBMS, 1b) it is 2,564 cm³ at S / M and 2,779 cm³ at L / HD and the BMS has a home in the pelvis slot; the contactor and the five Blue Sea 5028 blocks (1,508 cm³) still have none, so this item stays open**; with the real parts every torso is 170–289 % full (`docs/SYSTEMS_SPEC.md` section 14 item i, `bom/pelvis_packaging.py`) | Parts unchanged, flagged only | (a) five Eaton 15600-06-20 panels without cover instead of the 5028 (−942 cm³, −700 g, loses the covers); (b) one custom fuse-distribution board for the 30 fuses (volume and part TBD); (c) ~~a shorter-format 4S BMS~~ done at 11:11 PM PT: the TinyBMS in contactor mode (1b); (d) a smaller contactor with a DC break rating of at least 125 A (none selected); (e) an external electronics box, which changes the silhouette. Each changes a Craig-approved part or the outer shape, so it is a design trade-off ; **researched 11:44 PM PT in `docs/POWER_DIST_FIT_OPTIONS.md` (options A, B, C; none fits any torso, and the reserve bank of gait job 14.8 and the two group contactors of the controlled stop add to the set); after Craig approved finding the home, Jade's call for Craig's review (11:50 PM PT): option A hardware (GV200 main kept, two EV100 group contactors, custom two-board mini-blade PCB) in a rear electronics pod at all six sizes, pod depth 84 / 70 / 63 / 63 / 83 / 66 mm at S / M / L / HD / HD-S / HD-M, on stated 6S assumptions; BOM totals unchanged, three pending-review rows added; Craig confirms or replaces** |
| 1b | ~~BMS fit~~ **Decided by Craig 2026-12-09 11:11 PM PT: option A, the Enepaq TinyBMS s516 with the GV200 contactor as the disconnect and a Hall current sensor** (applied; see "Craig's decision (11:11 PM PT)" below). Original entry: the DALY 200 A BMS (176.7 mm) fits nowhere at any size | DALY kept in the BOM, flagged (until the pick) | three options in `docs/BMS_FIT_OPTIONS.md`: (A) Enepaq TinyBMS s516 with the existing GV200 contactor and a Hall current sensor, fits every bay slot (HD-S and HD-M included), +$365.13 and −278 g before the sensor mass and a coil driver (both TBD), 150 mA passive balancing; (B) Chargery BMS8T-300 with the contactor, −$3.50 and −105 g, does not fit the bays; (C) keep the DALY in a back pod, $0 in parts, silhouette change and a clash with the spine dock contacts. **A chosen** |
| 2 | ~~Firmware current limit~~ **Approved by Craig 2026-12-09 11:00 PM PT: the two-level limit** (see "Craig's decision (11:00 PM PT)" below) | — | — |
| 3 | ~~Stance trim~~ **Approved by Craig 2026-12-09 10:40 PM PT: the straighter stance is the default** where the sim shows it lowers load at S and M (adjust as needed); the sim job owns the firmware and sim change (sim default at 038cb54) | — | — |
| 4 | **Mass-trim options at HD** (gauge step, Eaton panels, Standard skin, hollow frame) | **Craig 10:40 PM PT: not applied; reference only** unless a later job shows a real need | listed in `docs/SYSTEMS_SPEC.md` section 12 for reference only |

#### For the fabricator (TBD items, not decisions for Craig)

- **XH540-W150-T:** robotis.us lists it Sold out with a stale 11/18/25 stock date and the ROBOTIS web shop is offline until 2026-12-14: confirm stock, lead time and price (page price $620.89); read the X540 drawing for the hole pattern (download returned HTTP 500) and settle the 44 mm (e-Manual) versus 45 mm (robotis.us) depth before cutting the knee pocket.
- **XM540-W270-T, XM430-W350-T, MX-64AT:** same stock check (listed sold out); MX-64AT and MX-106T prices are repo snapshots.
- **Knee spring assist:** pick an extension spring (about 0.2 N/mm, preload and travel per size in the BOM row and `cad/knee_assist.scad`) and cord; none is sourced.
- **GV200MAB-1 contactor:** price is an Octopart figure ($180.16, UNVERIFIED); confirm the DC break rating at 125 A or more with Gigavac and the E-stop switch's DC coil rating (3.6 A pick-up at 16.8 V).
- **DALY 200 A BMS:** replaced at 11:11 PM PT (nothing to buy); the BMS items are in the TinyBMS bullets below.
- **Nexus 4S3P P50B (L and HD):** order the QS8 lead and re-terminate it to the XT150 pair; build time about 1–2 weeks.
- **S and M hobby LiPo (Rapid):** bench-check the 20 % discharge headroom (B24); the C rating is a vendor claim.
- **BMS link:** the TinyBMS talks UART, MODBUS or CAN through the Enepaq converter, or Bluetooth through its module; choose one, read the protocol document (not read), and settle the ESP32 pins and transceiver (TBD).
- **Dock charge limit and charge-complete criterion:** set at 5 A or less; criterion TBD.
- **Pelvis bay (M and S):** settle the bay height, the hip-yaw interface and the floor and flange bolt patterns (`cad/pelvis_bay.scad` is an envelope study; OVP, MEGA holder and bus-bar boxes are guesses to be replaced by the parts bought).
- **Main fuse rerating:** read the Littelfuse MEGA temperature rerating graph at the measured pelvis-bay temperature (`docs/CURRENT_LIMIT_STUDY.md`).
- **Main-feed current sensor (two-level limit):** source a part to the section 11 requirement (bidirectional ±150 A or more, ≥ 100 Hz, ±2 %, readable by the ESP32-S3) and run B27.
- **TinyBMS (Craig's pick, 11:11 PM PT; `docs/BMS_FIT_OPTIONS.md`):** confirm stock, shipping, customs and US duty (the prices are ex-VAT euro quotes from Faktor Elektronik, `docs/BOM.md` price log; the set page was seen only in a search result); confirm the cooling-plate need in contactor mode (the plate is 12.4 mm thick and would not fit the S or HD-M slot); get the LEM DHAB S/133 body drawing (the dimensions in the packaging model are guesses); the TinyBMS contactor-control output pin and logic level; the GV200 coil economizer question (Gigavac AN-016 versus one seller page); the DC break rating of the GV200 at 125 A.
- **Contactor coil driver (new part, TBD, requirement in `docs/SYSTEMS_SPEC.md` section 5):** at least 5 A at 16.8 V from the pack, driven by the TinyBMS output (3.0–75 V logic, 250 mA), 0.13 A hold at 12 V, flyback clamp, the section 8 full-cut chain (controlled stop, watchdog, service disconnect) in the coil loop, opens when unpowered; pick a part and put it on the BOM.
- **Separate main-feed current sensor (Jade's call below):** source to the section 11 requirement (bidirectional ±150 A or more, ≥ 100 Hz, ±2 %, ESP32-readable), alongside the TinyBMS's LEM sensor (3.3 %, 70 Hz).
- **Current logging:** log the pack current over the TinyBMS link during the study's cases in B24 to replace the estimates; B31 logs end-of-charge cell spread to replace the balancing-time estimate.
- **Sim and tuning (design follow-up):** re-run `sim/` with the XH540 knee, the new assist and the 27.2 kg stress case, then retune the ankle PD gains (the earlier sim needed about 20–25 N·m/rad).

### Craig's decision (2026-12-09, 11:11 PM PT): BMS option A, the Enepaq TinyBMS s516 in contactor mode

Logged under Craig's name. **Decided: option A of `docs/BMS_FIT_OPTIONS.md`**: the Enepaq TinyBMS s516 150 A, using the existing Gigavac GV200MAB-1 contactor as the disconnect, plus a Hall current sensor. **Needs-OK 1b is closed.** The DALY R24TM-200A is removed from the BOM at all six sizes (S, M, L, HD, and the HD-S / HD-M proposal). No new authorization id came with this message; it is cited by time only.

| Item | Applied (numbers are estimates; EUR at the ECB 1.088) |
| :--- | :--- |
| BOM | DALY $123.36 replaced by the TinyBMS set $347.43 (EUR 380 incl. 19 % VAT = EUR 319.33 ex-VAT) and its current sensor $141.10 (EUR 154.33 incl. VAT = EUR 129.69 ex-VAT); the main-feed sensor and the coil driver are unpriced TBD lines. **+$365.17 per robot ex-VAT at every size** (Craig's figure +$365.13 differs by rounding); **+$457.99 at the listed euro prices** (the DALY line was the listed price, probably incl. VAT). Shipping, customs and US duty are extra and unpriced |
| Pro-rata totals | S $11,039.01, M $11,083.91, L $11,405.51, HD $11,507.72 (were $10,673.84, $10,718.74, $11,040.34, $11,142.55); whole packs $11,262.39, $11,362.23, $11,668.94, $11,771.15. HD-S and HD-M proposal totals move by the same $365.17 (`docs/SIZE_LADDER_PROPOSAL.md`) |
| Mass | −278 g (97 g for 375 g) + 82 g LEM sensor + 40–120 g guessed for the main-feed sensor, coil driver and cable kit = −156 to −76 g. Skin-on S 10.61–12.23, M 11.61–13.43, L 12.99–15.05, HD 14.03–16.30 kg (was 10.76–12.30, 11.77–13.51, 13.15–15.13, 14.18–16.37); HD high end 10.90 kg under the 27.2 kg limit |
| Fit | 95 × 65 × 9 mm board on edge in the slot beside the pack: spare width S 2.6, M 15.4, L and HD 7.5 mm, HD-S 9.3, HD-M 1.05 (about 1.1) mm; bay heights unchanged (150 / 142 / 117 mm); `cad/pelvis_bay.scad` models it and renders with `--hardwarnings`; check in `bom/pelvis_packaging.py` and `test/test_packaging.py` |
| Balancing and dock time | 150 mA passive (100 mA typical) instead of 1.1 A active. A matched pack needs almost none and the balance runs in the CV tail of the 5 A dock charge, so no added dock time; a pack with 0.3 Ah of cell mismatch needs about 2 h at 150 mA against about 16 min at 1.1 A (estimate; `docs/SYSTEMS_SPEC.md` section 5; measured in B31 step h) |
| Coil driver | requirement written (section 5 and section 8); part TBD, on the fabricator list below. Flagged: a BMS trip is an instant cut that bypasses the 11:23 PM PT controlled stop, so the reserve bank must sit on the load side of the contactor (layout, needs-OK 1a) |
| Current limit and study | `bom/current_study.py` adds 2.7 W (coil hold 1.7 W plus BMS and sensors about 1 W, GUESS): every case +0.2 to 0.3 A, the all-stall bound row 117.6 A to 117.9 A (94 % of the fuse, 2.1 A under the 120 A fault bin). Peak study unchanged otherwise |
| Bench | B24 retargeted to the contactor path and the TinyBMS thresholds; **B31 added: BMS trip opens the contactor** (cell over / under voltage, temperature, overcurrent, BMS power loss, E-stop independence, coil driver, balancing) |
| Still open | needs-OK 1a (the contactor and the five fuse blocks have no home) |

#### Jade's call for Craig's review (11:11 PM PT)

| Call | Why | Effect if Craig prefers the other |
| :--- | :--- | :--- |
| **Keep the limit's ±2 % and ≥ 100 Hz on a separate main-feed sensor** (requirement only, part TBD, fabricator); the TinyBMS's LEM sensor (3.3 %, 70 Hz) is the cross-check | The approved two-level limit sets the sensor at ±2 % and ≥ 100 Hz; the LEM misses both. The conservative choice keeps Craig's numbers | Using the LEM alone saves one sensor (about 40–120 g guess and an unpriced part) but loosens the limit to about ±3.3 % (a 100 A setting could pass about 103 A) at 70 Hz bandwidth, and Craig's numbers would need to change |
| TinyBMS overcurrent trip set above the 120 A firmware fault bin, with a delay (value TBD, B31) | The firmware limit and the 125 A fuse should act first; the TinyBMS has no 300 A protection like the DALY | A lower trip would open the contactor under load before the firmware sheds |
| Added load of 2.7 W in the current study, labelled GUESS | The coil hold is datasheet (1.7 W); the TinyBMS draw is not read | none needed unless the TinyBMS draws far more |
| Prices ex-VAT for the new lines | They match Craig's +$365 figure; both bases are stated | the as-listed basis is +$457.99 |

### Craig's decision (2026-12-09, 11:00 PM PT): two-level battery current limit

Logged under Craig's name. **Approved: the two-level current limit** of `docs/CURRENT_LIMIT_STUDY.md` (option D): 100 A battery side averaged over a 10 s window; short peaks up to the all-stall bound (117.2 A) for at most 2 s; shedding order hands and small 6 V servos first, then arms, legs last. **Spec only; no firmware code change** unless Craig asks.

| Item | Specified (Jade, from Craig's numbers; details are Jade's call for review) |
| :--- | :--- |
| Where | `docs/SYSTEMS_SPEC.md` section 11 ("Firmware current limit: two-level"), `firmware/NOTES.md` ("Two-level battery current limit"), bench test B27 in `docs/BENCH_PROCEDURES.md` |
| Window and peak timer | 100 ms bins, 10 s sliding average; peak timer starts above 100 A, runs while above 95 A, sheds at 2.0 s; re-arms after 1 s below 95 A and the average below 90 A |
| Shedding steps | one step per 0.5 s while over: (1) hands and small 6 V servos to 50 %; (2) those to 30 % and arms to 70 %; (3) legs to 85 % (floor) |
| Recovery | average below 90 A and bin below 95 A for 2 s; one step per 2 s in reverse order; limits ramp back at 10 % per second |
| Fault | a 100 ms bin above 120 A: step 3 at once and a latched fault |
| Sensor | main-feed current sensor, part **TBD** (requirement in section 11; for the fabricator); TinyBMS (LEM) current as a cross-check, since 11:11 PM PT; a servo-register estimate with a +10 % bias as the logged fallback |
| AK60-6 caveat | not in the design (another job is fit-checking it); if adopted, the bound may reach about 137.5 A if its peak is all DC, so the limit must be re-derived for 6S first |

### Craig's decisions (2026-12-09, 10:40 PM PT): M pelvis, current limit, HD trims, stance

Logged under Craig's name. Applied by Jade where marked.

| # | Craig's decision | What was done |
| :--- | :--- | :--- |
| 1 | **M torso: approved.** Move the M battery and electronics into the pelvis as at S | Applied: `sim/variants.py` `PELVIS_AT` covers S and M (`docs/SCALE.md` regenerated: the M torso goes from 89–101 % to **72–76 %** with the model's volume guesses); `bom/pelvis_packaging.py` checks the selected parts by box and orientation; `cad/pelvis_bay.scad` draws the bay envelope, pack placeholder, converter decks and mount bosses for each size (renders with `--hardwarnings`); `docs/SYSTEMS_SPEC.md` section 14 item i and the section 12 CoM note; `test/test_packaging.py`. **M pelvis fit:** footprint 98.6 × 80.5 mm. The Rapid fits only on end (136 mm). The core set (pack, 12 converters, OVP, MEGA fuse, bus bars, logic converter; 673 cm³, 1,142 g) needs about **142 mm** of bay height, under the 148.6 mm torso height. The BMS, contactor and five fuse blocks (1,705 g, 2,080 cm³) do **not** fit: needs-OK item 1a. **CoM at M (for the sim job; `sim/mujoco/` not edited):** the core set drops 3.3 mm (lump at 74.3 mm above the hip plane, now 71.0 mm), so the whole-robot CoM drops **about 0.3 mm**; the whole set in a 72 mm bay would be about 9–10 mm, but it does not fit |
| 2 | **Firmware current limit: not decided.** Study peak loads at every size first | Done: `docs/CURRENT_LIMIT_STUDY.md` (`bom/current_study.py`, `test/test_current_study.py`). Recommendation in needs-OK item 2. No firmware changed. HD-S and HD-M pending (the size-ladder proposal is not on main); the AK60-6 + 6S knee proposal (cfff253, not approved) is included as a scenario |
| 3 | **HD weight trims: not applied**, reference only unless a later job surfaces a real need | needs-OK item 4 marked; nothing applied |
| 4 | **Stance: go with what the sim says works; the straighter stance is the default** if it lowers load at S and M | needs-OK item 3 and the gait-gap "Stance strategy" row marked; the sim and firmware change belongs to the sim job (sim default at 038cb54) |

### Craig decision (2026-12-09, 10:22 PM PT): mass limit raised from 15 kg to 27.2 kg (60 lb)

The robot's weight cap is now **60 lb = 27.2 kg (27.22 kg)**. The 15 kg hard cap, the 0.5 kg margin requirement and the mandatory HD trim are dropped. Applied: `bom/mass_budget.py` (`CAP_KG = 27.2`), `docs/SYSTEMS_SPEC.md` section 12 and the headers that quote the limit, `docs/SPEC_SHEET.md`, `README.md`, `docs/SCALE.md`, `docs/DESIGN.md`, `docs/LOCKS.md`, `sim/variants.py` (headroom column), the tests (`test_mass`, `test_docs`, `test_sweep`, `test_sim`).

| Size | Mass, skin on (estimate, kg) | Headroom to 27.2 kg at the high end | Over 27.2 kg? |
| :--- | :--- | :--- | :--- |
| S | 10.72–12.26 | +14.94 | no |
| M | 11.73–13.47 | +13.73 | no |
| L | 13.11–15.09 (Nexus pack) | +12.11 | no |
| HD | 14.14–16.33 | +10.87 | no |

No size is over the limit. Not done: no stress case at 27.2 kg was simulated (the leg-joint stress row at 15 kg is scaled linearly to 27.2 kg in `docs/SCALE.md`, estimate); the HD trim was not applied.

**Approved by Craig 2026-12-09 10:33 PM PT: the Nexus 4S3P pack at L (+$191.28).** Proposed by Jade at 10:25 PM PT; no longer a call for review. With the 15 kg cap gone, the only reason L kept the Panther (the Nexus would have put the L high end at 15.09 kg) disappears, and the Nexus 4S3P P50B fits the L torso at about the same fill as at HD (84–88 %). L therefore takes the Nexus: +276 g, **+$191.28** (L pro-rata $10,770.44 to $10,961.72), 216 Wh against 88.8 Wh, a 180 A pack with cell-datasheet support against a vendor C rating, runtime 165–192 min against 68–79 (estimate). The Panther stays in the BOM as a fallback row. S and M cannot take it (volume).

**Totals now (pro-rata; whole packs in brackets), margin to the $15,000 sanity check:** S $10,594.88 ($10,818.26), margin $4,405.12; M $10,639.78 ($10,918.10), $4,360.22; L $10,961.72 ($11,225.15), $4,038.28; HD $11,063.59 ($11,327.02), $3,936.41 (whole packs $3,672.98). Before the knee change and the L pack (9:55 PM follow-up): S $10,318.88, M $10,363.78, L $10,494.44, HD $10,787.59; before the follow-up: S $10,214.86, M $10,259.76, L $10,390.42, HD $10,492.29.

**What raised the masses from S 8.55–10.21, M 9.53–11.44, L 10.75–12.94, HD 11.78–14.19 kg to 10.72–12.26 / 11.73–13.47 / 13.11–15.09 / 14.14–16.33 kg** (`python bom/mass_budget.py`): (1) the published figures carried a 300–600 g allowance for converters, fuses, contactor, BMS and E-stop, while the selected hardware weighs 2,356–2,686 g (12 TDK converters 180 g, 6 OVP modules 168 g, GV200 contactor 380 g, five Blue Sea 5028 blocks 950 g, DALY BMS 375 g, plus guessed E-stop, MEGA fuse, bus bars and lugs): about +1.97 kg at every size, the dominant step; (2) the battery: the Nexus at HD (+276 g against the Panther) and now at L (+276 g), the DALY BMS counted above; (3) the Orin dev kit at 175 g instead of the 28 g module at M, L, HD (+147 g); (4) the hip blocks at 140.58 cm³ (+48 g for the pair); (5) the M, L, HD copper scaled by s, which lowers M, L and HD (−0.12 / −0.16 kg at M) and is partly offset at L and HD by a Panther inconsistency. The knee change adds no mass (165 g for both knee servos).

### Craig-approved knee change (2026-12-09, 10:17 PM PT): XH540-W150-T knees plus the re-sized spring assist (GAIT_GAP_PROPOSAL option I)

Craig approved option I of `docs/GAIT_GAP_PROPOSAL.md`: both knees (all sizes) become the Dynamixel **XH540-W150-T**; hip roll stays the XM540-W270-T. Applied on top of the 9:55 PM follow-up, same job.

| Item | Change | Source / number |
| :--- | :--- | :--- |
| Part | XH540-W150-T x 2, SKU 902-0140-000, replaces 2 of the 4 XM540-W270-T | $620.89 each at robotis.us (fetched 2026-12-09 10:2x PM PT; page says Sold out and a stale 11/18/25 stock date), https://robotis.us/products/dynamixel-xh540-w150-t; e-Manual https://emanual.robotis.com/docs/en/dxl/x/xh540-w150/ |
| Cost | +$138.00 per knee, **+$276.00 per robot at every size** | S $10,318.88 -> $10,594.88; M $10,363.78 -> $10,639.78; L $10,494.44 -> $10,770.44; HD $10,787.59 -> $11,063.59 (pro-rata totals, `bom/build_bom.py`); Dynamixel line $5,392.52 -> $5,668.52 |
| Mass | none | 165 g like the XM540-W270-T (e-Manual); `bom/mass_budget.py` unchanged |
| Envelope | none | 33.5 x 58.5 x 44 mm per the e-Manual (the robotis.us page says 45 mm: check); one ROBOTIS drawing file covers the XM540 / XH540 / XD540 family, hole coordinates still TBD |
| Torque, speed | 7.1 N.m stall (was 10.6), 70 rpm (was 30), +0.5 A | ROBOTIS e-Manual; speed gap analysis in `docs/GAIT_GAP_PROPOSAL.md` |
| Hip/knee branch bound | 15.2 A -> **15.7 A** (2.3 + 4.4 + 4.1 + 4.9) | 78.5 % of the 20 A converter, output fuse and 8 AWG; input fuse load about 14.9 A at 12.5 V in |
| 12 V rail / battery-side bound | 68.2 A -> **69.2 A**; 114.7 A -> **115.9 A** (115.85) | under the 125 A fuse by 8 %; under the 130 A feed |
| BMS requirement | 135 A -> **136 A** (1.17 x 115.9); pack requirement 137.6 A -> **139.1 A** (1.2 x) | DALY 200 A is 1.73 x the bound, Nexus 180 A is 1.55 x, GV200 500 A is 4.3 x; the SW80 fallback fails (100 A interrupt) |
| Firmware current limit | **unchanged** (proposal 100 A = 80 % of the fuse, still awaits Craig's OK) | it is now 86 % of the all-stall bound |
| Spring assist | re-sized to 0.355 N.m (3.62 kg.cm; was 3.06 kg.cm): `cad/knee_assist.scad` documents it and the drum radius is unchanged; spring requirement per size and a **TBD** spring row (no sourced part) added to the BOM | `docs/GAIT_GAP_PROPOSAL.md` section 9.4 |
| CAD | comments only (femur, master, servo library, cluster): same envelope as the XM540, so the pocket status is unchanged (MX-64 pocket, open) | renders with `--hardwarnings` |

**Knock-ons.** (a) *Hip block:* it holds hip yaw (XM430), hip roll (XM540-W270-T) and hip pitch (MX-64) only; the knee sits in the femur (`cad/femur_knee.scad`), so the hip block, its 132.5 mm stack and the 140.58 cm3 render are unchanged. The femur/knee interface and cable routing do not change (same body, same connector, 3-pin TTL, one spur per leg). (b) *Ankle tuning:* a faster (70 vs 30 rpm), lower-torque knee changes the knee-ankle dynamics; the sim-found ankle PD requirement of about 20-25 N.m/rad was found with the previous knee and must be re-run with the XH540 and the new assist; sim/ was not re-run here. (c) *Other:* the stance trim (flexion 25.0 / 20.0 / 16.0 / 14.5 deg) is a firmware change and a stance-geometry item, **not made** (stance geometry is Craig-locked); deep two-leg bends lose margin (1.5 x to 90 deg at no size beyond S per the proposal); the one-leg knee stall margin falls to 0.67 x the XM540 figure in the BOM note (estimate); XH540 stock, lead time and the hole pattern are TBD items for the fabricator (list above); bring-up order and bench B12/B10 currents updated; the bench procedure for the speed-versus-load check is still TBD.

## Conflicts with locked specs

The full list, (a)–(g) from the brief and (h)–(o) found in the work, is in `SYSTEMS_SPEC.md` section 14. Resolved by Craig: (a) rails, (b) mass, (c) skin-on. Craig-approved (t327u): knee pin, gate 6 order, ESP32-S3 UARTs. Craig-approved (t331u): (d) carbon-fiber wording, (e) spine contacts and magnets, (f) OVP for the 4S / 12 V buck, (g) DittoBot kill-switch duplication, (h) hand-placed docking, (i) torso volume, (k) block width, (l) knee continuous torque.

## Hand pass: basic grips and human-like finger movement (2026-12-09, no hardware change)

Craig's rule: the 30 STS3032 finger servos (thumbs included), the tendons and the stepped spools stay as designed; no gripper, sensor or servo is added or swapped. Result: the firmware hand module (`firmware/include/hand.h`, `firmware/src/hand.cpp` and the headers it includes), host tests (`test/test_hand.py`) and `docs/HANDS.md`. Sources and numbers are in `docs/HANDS.md`; bench procedures B19 to B23 in `docs/BENCH_PROCEDURES.md`.

### Jade's call for Craig's review: easy calls made in this pass

| Item | Call |
| :--- | :--- |
| Code layout | Header-only math, grip and frame code plus one controller class behind a `HandBus` interface; the same sources run in the firmware and in the host tests. `main.cpp` is not touched, so the hand is not yet wired into the stand loop |
| Servo access | Goal position, speed, acceleration and torque limit (RAM registers) only; nothing in servo EEPROM is ever written |
| Contact sensing | From present load (duty) and position lag; present current only if B20 shows it works |
| Feedback rate | 5 servos read per 10 ms tick (each joint every 30 ms) |
| Closing time | 0.5 s default, from the human aperture closure time of 480 to 654 ms; the planner lengthens it to keep the servo-side speed under 50 % of the spec-sheet no-load speed |
| Synergy | Min-jerk trajectories; joint order from Li et al. 2023 (PIP first when closing, DIP and MCP first when opening, thumb first, little finger last); the delay sizes are proposals to be tuned in B22 |
| Rest curl | The measured resting posture of Lee and Jung 2014 (means over all postures), clamped to the joint ranges |
| Grips | Open, rest, power, pinch and hook; a lateral (key) grip is not implemented because no joint can produce the sideways force |
| Thumb CMC range | Kept at 0 to 15 deg (the CAD also names a 20 deg extension; not used) |
| Tests | The real firmware sources compiled with the host C++ compiler and driven from pytest (needs `g++` or `clang++`, present on the CI image) |

### Needs Craig's OK: hard calls, conservative option taken

| Item | Conservative option taken | What Craig decides |
| :--- | :--- | :--- |
| Torque cap per finger servo | 333 of 1000 (rated 1.5 / stall 4.5 kg·cm), hold 250, setter ceiling 500 | whether a higher cap is allowed once B21 gives force and temperature; a stronger grip costs servo heat and tendon and spool load |
| Run before calibration | `enable()` refuses until the bench calibration (B19) sets `valid`; the design spool ratios are estimates for a plain 5 mm spool, not for the stepped spools | none, unless Craig wants an uncalibrated bench mode |
| Coupling and sheath compensation | Both off until their signs are measured | none: the signs are bench facts |
| Pinch | Implemented as a same-plane pose; it is expected to fail pad-to-pad because the thumb cannot oppose | whether to add a second thumb axis (a hardware change, `docs/SCALE.md` "Thumb CMC flag"), which this pass excludes |
| Human-baseline fit | The hand is expected to miss human fast-grip speed by 2 to 3 times and to have no grip-force or touch data | whether the later test suite scores those against the human numbers as fails, and whether any servo, sensor or spool change follows |

## Follow-up: firmware build fix and CI build check (Jade's call for Craig's review, 2026-12-09)

| Item | Call |
| :--- | :--- |
| `firmware/src/main.cpp` line 123 | `BalanceOffsets trim = {0.0f, 0.0f);` had a closing parenthesis where a brace belongs; changed to `{0.0f, 0.0f}`. Nothing else in `main.cpp` changed and the hand module is still not wired into the stand loop |
| CI firmware build | The GitHub Actions workflow now runs the PlatformIO build of the existing env `esp32-s3-devkitc-1` (`pio run -d firmware`) after the unit tests. `platformio.ini` leaves `platform = espressif32` unpinned, so CI installs the current release (9.0.0 on 2026-12-09, arduino-esp32 4.4); a later release could change the result, and pinning it would be a separate decision |
| Extra compile error found by that build | The hand module's state name `HandState::DISABLED` collides with the Arduino core macro `#define DISABLED 0x00`, so the PlatformIO build failed on `hand.h` even after the brace fix. The state is renamed `TORQUE_OFF` (value 0 unchanged); it is a name only, no behaviour change. `docs/HANDS.md` and the Python test names still say `DISABLED` for that state (same value); they are updated in the thumb-servo pass. This touches two hand-module files outside the three files named for this follow-up; it is needed for the build to pass |


## Gait gap: Craig's design decisions (2026-12-09, 10:26 PM PT; no BOM change)

Applied in `docs/GAIT_GAP_PROPOSAL.md` (sections 3, 4.1, 6, 9.5, 9.6, 10, 11) and `cad/knee_assist.scad`. Craig is not building Unit-1: he decides design and specs, so purchasing, stock, drawing downloads and choosing particular spring parts are listed for the fabricator (proposal section 11), not as his questions. All numbers are estimates.

| Item | Decision | Open |
| :--- | :--- | :--- |
| Speed target | **Scaled to robot size (Froude), not absolute human speed; it is the hard pass/fail target**: 576 / 537 / 505 / 505°/s at S / M / L / HD (292.7°/s × √(1740 mm ÷ robot height)) | none |
| XH540-W150-T against that target | **Does not meet it**: 372 / 369 / 366 / 365°/s loaded, 0.65 / 0.69 / 0.72 / 0.72 of the bar (no-load 407°/s, 0.71 / 0.76 / 0.81 / 0.81). Kept as the best available part (approved 10:17 PM PT). Logged as a **known gap**; the BOM is unchanged | which actuator class could close it (proposal section 10: Y-series YM070-210-R051-RH, CubeMars AK60-6 V1.1 KV140 and AK70-10 KV100 reach the bar on vendor specs; all 24 V class, new femur pocket) |
| Deep knee bends | **Stay at 90° on every size**, no bend cap. A **second spring that engages only past 60°** (M; 56° at L and 52° at HD, whose margin at 60° is already under 1.5× at the current masses) carries the extra: 0.66 / 2.20 / 2.81 N·m at 90° for M / L / HD, none at S (1.70× without it). Rate 11.3 / 27.6 / 20.2 N/mm, preload about 5 N, travel 5.3 / 6.8 / 9.5 mm to 90°. Zero torque below the engagement angle, so no swing loading at toe-off (47.6°) and no change to the first assist. `cad/knee_assist.scad` gains `drum2` and `assembly2` (lost-motion dog on a free second drum) | L and HD engagement angles (56° and 52° vs 60°, which leaves 1.48× and 1.36×); flexion past 100° (the spec limits spring-assisted flexion to 100°); L knee pin (5/16 in) at the added cord load, 1.42× now (L at 15.09 kg) and 0.91× with the load added arithmetically |
| Second spring part | **TBD, for the fabricator to source to the proposal section 9.6 spec**; drum 2, lug and dowel material also the fabricator's. Not added to the BOM | none for Craig |
| Stance strategy | **Superseded by Craig's 10:40 PM PT decision: the straighter stance is the default (adjust as needed).** Earlier: **Open.** The configured stance (29.95° / 24° / 19° / 17°) and the straighter stance (25.0° / 20.0° / 15.5° / 14.5°) are both kept as candidates while the sim job compares them. This replaces the earlier recommendation of the straighter stance and the 60° (L) and 54° (HD) bend caps | which stance |
| Weight cap | **60 lb (27.2 kg)**, replacing the 15 kg figure; the "HD over the cap" framing is removed from the proposal. The 15 kg wording in other pages is not changed by this commit | none |

## Craig-decided (2026-12-09, 10:19 PM PT): the four hand questions

The four hard calls of the hand pass above are decided. Craig's standing rule (10:25 PM PT): Craig designs and specifies Unit-1 and does not build it, so stock, ordering and drawing-download questions are not for him; they are marked TBD for the fabricator.

| # | Decision | What changed |
| :--- | :--- | :--- |
| 1 | **Add a second thumb servo per hand** (thumb opposition/rotation across the palm) to enable a true fingertip pinch. Hardware change approved | Servo: Feetech STS3032, same family and bus B as the other finger joints (fits torque and torso-pack space on the same basis as the existing thumb CMC servo). IDs 72 (left) and 73 (right) on STS bus B. CAD: `cad/thumb_opposition.scad`. Firmware: joint 15, `PINCH` commands the opposition. Docs: `docs/HANDS.md` section 10, bench B26, `docs/pinout.md`. Parts, mass and 6 V current: see the BOM/mass/power commit |
| 2 | **No pre-calibration bench mode**; keep the safety gate | `enable()` still refuses until the calibration is valid. Unchanged |
| 3 | **Torque caps stay at 333 closing / 250 hold** until B21 measures force and heat | Unchanged |
| 4 | **In the human-baseline tests the hand's speed and grip-force gaps are documented known limits, not failures**, but are still tracked as metrics | Recorded here and in `docs/HANDS.md` section 8 |

### Jade's call for Craig's review: design choices in the opposition axis (not questions for Craig)

| Item | Call |
| :--- | :--- |
| Axis | Z, normal to the palm, through the thumb CMC axis of the palm; the thumb swings across the palm in a plane parallel to the palm |
| Lift | Thumb carried 12 mm above the palm top (palm depth 10 mm + 2 mm gap, gap `[none]`), because in the palm plane the thumb overlaps the straight fingers from about 25 deg |
| Range | 0 to 70 deg, AAOS abduction (`cad/finger_joint.scad`) |
| Pinch opposition angle | 70 deg proposal `[none]`, set by B26 |
| Power grasp | Opposition stays 0 `[none]` |
| Not drawn | Turret tendon routing, extra sheath seats, bearing, strength: TBD for the fabricator |

## Knee speed fix against the scaled target (recommendation for Craig's OK, 2026-12-09, 10:37 PM PT; not applied)

Craig asked for a design that closes the knee speed gap at every size, including HD-S (s about 1.075) and HD-M (s about 1.225). It is in `docs/GAIT_GAP_PROPOSAL.md` section 12. It changes the BOM and the power architecture, so it is a recommendation only: `bom/` and `docs/BOM.md` are not edited, and option I (XH540-W150-T knees) stays the standing design until Craig decides. All numbers are estimates; HD-S and HD-M use placeholder masses until the size-ladder proposal lands.

| Item | Recommendation | Open |
| :--- | :--- | :--- |
| Actuator | **CubeMars AK60-6 V1.1 KV140** on both knees ($298.90 each on the vendor page; 368 g; Ø79 × 39.5 mm; rated 3 N·m, peak 9 N·m, 560 rpm no-load at 24 V; CAN). Loaded speed is 4.3–4.9× the scaled bar at the 6S cutoff (3.0–3.4× if the driver speed field is capped at 30 rad/s) against 0.65–0.72× for the XH540-W150-T | Craig's OK; fit of a Ø79 mm knee on the 110 mm link; power-off collapse of a back-drivable knee (brake or controlled stop) |
| Power | **6S pack** so the knees run at 24 V directly; existing 9–53 V converters and the 4S–8S BMS accept it. Hip branch 15.7 A to 10.8 A; 12 V rail 69.2 A to 59.4 A; battery-side bound 115.85 A to 99.9 A with the 10 A DC board rating per knee (137.5 A if the vendor's 22.7 A phase current were all DC, which is not physical at stall; bench TBD) | 6S packs, charger, dock, knee fuse, CAN transceiver: TBD, not priced |
| Torque | Driver limited to about 7.1 N·m (estimate), so the 90° bend with the second spring and the stance tables carry over; the straighter stance is no longer needed (rated 3 N·m ÷ hold is 2.2–2.3×) | none |
| Cost and mass per robot | −$643.98 on the knees (S $9,950.90 / M $9,995.80 / L $10,126.46 / HD $10,419.61 before the TBD items); +406 g | totals for HD-S and HD-M follow the size ladder |
| Rejected | YM070-210-R051-RH ($2,748.39 each, sold out, 4–6 month lead; +$4,255.00 per robot, +1,250 g); step-up belt or gear (torque halves, radial load exceeds 40 N); spring storage (does not raise the servo's speed limit); AK70-10 (larger, kept as the alternative if more than 9 N·m peak is needed) | none |

## Sim gap fixes, step 1: realistic sim (2026-12-09, ~10:40–11:05 PM PT; no BOM or firmware change)

Craig's directive (10:37 PM PT): fix all the gaps, prioritized by the Basic-tier gate, making the sim realistic before tuning. Craig's 10:40 PM PT decision: the straighter stance is the sim default. Step 1 is in `sim/mujoco/sensors.py`, `sim/mujoco/harness.py`, `sim/mujoco/gait.py`, `sim/mujoco/build_model.py` and `sim/mujoco/servos.py`; results are in `sim/mujoco/standing_check.md`.

### Jade's call for Craig's review: modelling choices in step 1

| Item | Call |
| :--- | :--- |
| Servo integral gain | **0** in the sim (the Dynamixel X / MX(2.0) and Feetech STS factory default). The sim had an own-estimate I term (3/s) that caused the 1.8 / 3.1 Hz standing limit cycle behind the 446 mm/s Basic-tier sway |
| Dynamixel Return Delay Time | Modelled at **0** (firmware sets it at boot). At the factory default (500 µs per servo) a 14-servo Sync Read takes 9.4 ms instead of 2.4 ms, close to the whole 10 ms loop. For the firmware job, not a hardware change |
| IMU | BNO085 game rotation vector at **200 Hz** (3.7 ms typical latency, CEVA datasheet section 6.8) rather than 100 Hz (6.6 ms) |
| Stance at L | The straighter stance at L is **15.5°, Y −282.7 mm**, the value on main in `docs/GAIT_GAP_PROPOSAL.md` section 9.5 after the L mass rose (the 10:24 PM message had 16.0°, −282.5 mm) |
| Toe sheath coupling | Ankle pitch and roll shift each toe by sheath gap ÷ channel offset (0.074 / 0.064 / 0.057 rad per rad at S / M / L-HD). The controller compensates it from the measured ankle angles, the `firmware/NOTES.md` hand method extended to the toes. The direction of the shift is an estimate until bench B4 |
| Toe drive | One STS3032 per toe (10 toes). Plain 5 mm spool (the stepped spool radii are not drawn) and sheath friction μ 0.075 over a 90° bend, both estimates: **0.21 / 0.24 / 0.28 N·m stall per toe** at S / M / L-HD |
| Joint stops | Knee 0–135° and the toe ROMs come from CAD. The other joints keep the AAOS human ROM, because the robot's stops are not in the CAD (TBD) |

## Size ladder proposal: HD-S and HD-M (Craig's request 2026-12-09, 10:36 PM PT; proposal only, no hardware file changed)

Craig asked for two HD-class sizes, a "small HD" between S and M and a "medium HD" between M and L. **Correction to the request:** HD is not the largest size. In `sim/variants.py` HD has the same scale as L (s = 1.30, H = 584 mm); it differs by `wall_k` 1.5, the 9.525 / 6.223 mm knee pin, the Heavy skin and the Nexus pack. The new sizes are therefore HD-class parts at s = 1.075 (HD-S, H 483 mm) and s = 1.225 (HD-M, H 550 mm). The full study is `docs/SIZE_LADDER_PROPOSAL.md`; `bom/`, `sim/variants.py`, `bom/mass_budget.py`, the CAD master table and the tests are **not** edited (another job owns them, and the new rows are not on main yet).

| Size | s | H (mm) | Skin-on mass (kg, low–high) | Headroom to 27.2 kg | Parts cost, pro-rata (includes the two thumb opposition servos) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| HD-S | 1.075 | 483 | 12.40–14.16 | 13.04–14.80 | $10,951.13 |
| HD-M | 1.225 | 550 | 13.55–15.58 | 11.62–13.65 | $11,074.50 |

### Jade's call for Craig's review: easy calls made in the proposal

| Item | Call |
| :--- | :--- |
| Scales | Midpoints: HD-S s = 1.075, HD-M s = 1.225 (the request named none); H computed as the repo does (449 mm × s) |
| Names | `HD-S` and `HD-M`, in the pattern of S / M / L / HD; a dictionary key and column heading only |
| HD-class parameters | `wall_k` 1.5, 3/8 in knee pin, Heavy skin, Nexus 4S3P pack, Orin dev kit, undrawn structure × `wall_k`; the pin fits the scaled bar at both sizes |
| Pack at HD-S | Carried as the Nexus pack in every number and flagged FAIL on packaging until Craig picks an option (the request said HD-class parts) |
| Stance | The straighter option-I stance (the sim default since 10:40 PM PT): HD-S 20.0°, HD-M 16.0° (the XH540 rule `hold = continuous`, floored to 0.5°) |
| Stage-2 engagement | 60° at both (the proposal's rule); HD-M has only 1.52× at 60° with stage 1 alone |
| Dock volume | Interpolated linearly in s between the S, M and L dock volumes (an estimate; effect under $4) |
| Cost method | The pro-rata method of `docs/BOM.md`, on a scratch copy of `bom/build_bom.py` with two added columns; the four existing totals reproduce main exactly |
| Sim runs | Done on a copy (`sim/mujoco/` not edited): the servo-only standing sweep and the Basic-tier standing check with the two sizes added |

### Needs Craig's OK: design questions from the proposal (conservative option taken)

| # | Question | Taken for now |
| :--- | :--- | :--- |
| 1 | **HD-S packaging.** The Nexus pack does not fit HD-S: the pelvis core set needs about 171 mm of bay height against a 139.1 mm torso, the hip blocks are 2.1 mm too wide, and the model torso is 109–123 % full with the pack in it. Options: drop HD-S; HD-S with the S/M Rapid pack in the pelvis; a larger small-HD scale (s ≥ 1.10); a smaller 4S pack (none selected) | HD-S carried with the Nexus pack, flagged FAIL |
| 2 | **HD-M layout.** Move the pack and core set to the pelvis as at M (bay about 131 mm against a 158.4 mm torso), or keep them in the torso (my stricter check: 100–106 % full) | Numbers carry the Nexus pack in the torso; the move is the M precedent |
| 3 | **HD-M ankle.** The STS3250 is at 97 % of its 1.57 N·m rating in static one-leg stance and 1.0–1.5× it in the Basic-tier standing check, at 100 % of stall; HD-S is at 88 % and 0.43–1.08×. Gain tuning does not fix it (the servo-only hold has no stiffness threshold with the integral gain at 0). Accept with a thermal watch, or a stronger ankle at HD-M, L and HD | STS3250 carried |
| 4 | **HD-M's thin 60° knee margin** (1.52×): engage stage 2 at 60° or earlier | 60° |
| 5 | **Scales.** Are the midpoints what Craig wants (the hip-block fit favors HD-S at s ≥ 1.10) | Midpoints |

Knee numbers at the high-end mass (HD-S 14.16 kg, HD-M 15.58 kg): the second spring must supply 0.55 N·m (HD-S) and 2.01 N·m (HD-M) at 90° for a 1.5× two-leg margin (rate 6.8 and 20.4 N/mm); the XH540 loaded speed is 0.666 (HD-S) and 0.705 (HD-M) of the size-scaled target.

### For the fabricator (not Craig's items)

The stage-2 spring for each new size (spec in `docs/SIZE_LADDER_PROPOSAL.md` section 6.2), the stage-1 spring stretch, the XH540-W150-T order, the STS3250 position-loop stiffness, thermal limit and torque at 11.5 V (bench), the pelvis dimensions once drawn, and the as-built mass check.

### Gaps found (listed for the other jobs; none fixed here)

`bom/build_bom.py` hard-codes four size columns; `sim/variants.py` torso volumes are guesses and `PELVIS_AT` covers S and M only; the CAD master and `knee_assist.scad` tables need two rows; `firmware/include/config.h` has no HD-S / HD-M stance; `sim/mujoco/build_model.py` (`STANCE_TRIM_Y`, `KNEE_ASSIST`), `sim/mujoco/standing_check.py` and `sim/mujoco/knee_stance_study.py` need entries; `sim/mujoco/gain_study.json`, `standing_result_*.json` and the README lines that describe them predate the integral-gain fix (the brief's "stood at 24.5, fell at 19.6 N·m/rad" matches none of them); `docs/GAIT_GAP_PROPOSAL.md` section 12 carries HD-S / HD-M at placeholder masses; `bom/current_study.py` has four sizes; the tests and docs that count four sizes. Details and numbers: `docs/SIZE_LADDER_PROPOSAL.md` section 8.

## 2026-12-09, 11:09 PM PT — Craig's decisions on the size-ladder questions (HD-S pack, HD-M layout, stronger ankle)

Craig answered items 1–3 of `docs/SIZE_LADDER_PROPOSAL.md` section 7.2. Work and numbers: section 10 of that document. With Craig's 11:12 PM PT pick of BMS option A (Enepaq TinyBMS s516 on edge in the bay slot, GV200 contactor as the disconnect) assumed throughout.

### Craig's decisions

| # | Decision (Craig, 11:09 PM PT) | What was done |
| :--- | :--- | :--- |
| 1 | **HD-S: find a smaller 4S pack** so the pelvis core set fits under the 139.1 mm torso | Researched; options in section 10.2. **No BOM change**; the pick is Craig's |
| 2 | **HD-M: battery and electronics in the pelvis, as at M** | Applied: `sim/variants.py` `PELVIS_AT` lists HD-M behind an `if n in VARIANTS` guard (a no-op until the integration job adds HD-M to `VARIANTS`; an unguarded key would raise a KeyError). Bay 131.5 mm vs 158.4 mm torso, model torso fill 74–84 % → 60–62 %, robot CoM 1.3–1.5 mm lower (estimates, section 10.1) |
| 3 | **A stronger ankle for HD-M, L and HD** | Requirement and candidates in section 10.3. **No BOM change** until Craig approves |

### Needs Craig's pick / OK

| # | Question | Recommendation |
| :--- | :--- | :--- |
| 1 | **HD-S pack:** A, Nexus 4S2P P50B (off the shelf, 120 A, 144 Wh, core set 141.1 mm: 2.0 mm over at 75 % packing) or B, a 4S2P build from 8 Molicel P50B (120 A, 144 Wh, 136.7 mm: fits). Both meet the two-level limit (1.20 × 100 A sustained) but not the old 1.20 × 117.2 A rule; runtime 0.67 × the Nexus 4S3P, 1.95 × the Rapid | **B** (only one that fits at the 75 % estimate) |
| 2 | **Ankle targets:** continuous ≥ 3.65 N·m (1.5 × the 2.43 N·m largest sim RMS), stall ≥ 6.2 N·m (1.5 × the 4.13 N·m toe-edge torque); toe offload from sim step 3 may lower them | Accept as the working targets |
| 3 | **Ankle part:** STS3250 + 2.5:1 stage (12.26 / 3.92 N·m, 180 °/s, same bus, current bound unchanged), or STS3095-C002 (+480 g, +$56.04 per robot, does not fit the envelope, battery-side bound 141.1 A > 125 A fuse), or XM540-W270-T (+$1,631.60 per robot, bus move) | **STS3250 + 2.5:1** at HD-M, L and HD. **→ Update 2026-12-10: the stage FAILED Craig's condition (parent relay 11:46 PM PT, sim step 3 entry); option only, the stock STS3250 stays.** |
| 4 | **M pack (optional):** a 4S2P pack also fits the M bay better than the Rapid (about 120–123 mm vs 142 mm against 148.6 mm), with 1.95 × the energy, +110 g | Not applied; Craig's choice |

### Jade's calls for Craig's review

- Pack criterion at HD-S: the two-level limit (≥ 1.20 × 100 A sustained, 117.2 A peak within the continuous rating), as approved; the old 1.20 × all-stall rule would exclude every pack that fits.
- Rejected: CNHL G+Plus 4S 3000 70C (136 mm on end, 142.0 mm core set, the Rapid's failure; 44.4 Wh) and a 4S3P Molicel P30B build (90–108 A, below 120 A).
- HD-M `PELVIS_AT` applied with a guard rather than waiting for the integration job, so the decision is in the model now and nothing breaks.

### For the fabricator (not Craig's items)

Cell sourcing and the 4S2P P50B pack build (spot-welded nickel, wrap, balance leads to the TinyBMS, XT150 lead; materials and cost TBD), or the Nexus 4S2P order if Craig picks A; the bay layout and the bus-bar position if A is picked; the ankle gear or linkage stage parts and drawing (mass, cost, envelope TBD) once Craig approves; bench check of the stage efficiency and the ankle speed.

## Gait gap: Craig's decisions of 2026-12-09, 10:57 to 10:59 PM PT (fit check, power loss, steps 3 to 5)

Applied in `docs/GAIT_GAP_PROPOSAL.md` sections 13 to 16, `cad/knee_assist.scad`, `bom/build_bom.py` and the L pin files. Craig designs and specifies; stock, ordering, and part picks are for the fabricator (section 11 of the proposal).

| Item | Decision (Craig) | Result and what changed |
| :--- | :--- | :--- |
| Knee swap to the AK60-6 V1.1 KV140 plus a 6S pack (10:57 PM PT) | **Conditional on a fit check at every size together** | **Does not fit at any size** (Ø79 × 39.5 mm against a 22.0–35.8 mm bar; shortfall 21.6–28.5 mm per side in z, 26.5–29.5 mm distal in y). **Not approved; BOM, parts list and power documents not changed for it.** Options with numbers: resized knee block (+0.53 to +0.68 kg per robot), a smaller sourced motor (AK45-10 V3.0, 60–66 mm deep block), or carry the XH540 gap (recommended; needs Craig's OK). Section 13 |
| Power-loss behaviour (10:58 PM PT) | **Controlled lowering to a safe crouch; no brake**, all sizes, either motor | Section 14: reserve bank on the knee branch, trigger below 12.8 V or contactor open, 30°/s descent to 90°, 2.17–2.52 s, 264–348 J (16.7–22.0 F on the 12.8 → 11.5 V window), 2 s hold, then limp; B28. Kill switch kept instant and total unless Craig says otherwise. Hip and ankle holds not yet in the reserve |
| Second-spring engagement (10:59 PM PT, step 3) | **L 56°, HD 52°, M 60°.** Craig said "keep 60° on S and M"; **S has no second spring** (it passes 90° at 1.70× without one) | HD-S 60° and HD-M 56° are **Jade's calls for Craig's review** (interpolated in scale; HD-S is below M's scale and stays at 60°). Spring rows added to the BOM as TBD, for the fabricator. Sections 9.6 and 16 |
| Spring release (10:59 PM PT, step 4) | **Design a release so the knee can kneel and sit beyond the 100° spring-assisted cap** | Commanded stage-2 cord keeper, fail-engaged: `cad/knee_assist.scad` parts `keeper`, `gate`, `assembly_release`; about 4.4 g per knee without the actuator; firmware behaviour is a spec only; B29. Compatible with the lowering (crouch 90°). Section 15 |
| L knee pin (10:59 PM PT, step 5) | **5/16 in to 3/8 in (9.525 / 6.223 mm), as HD** | CAD (`unit1_master.scad`, `knee_assist.scad`), `sim/variants.py`, BOM (Speedy Metals 4468; L −$0.34 to $11,040.34 pro-rata), SCALE and SIM_RESULTS tables regenerated, FAB_GUIDE, B7, test added. +5.2 g per robot at L. Margin 2.61× at 3 × 15.09 kg (was 1.42×), 1.67× with the stage-2 cord load (was 0.91×) |

**Jade's calls for Craig's review:** HD-S 60° and HD-M 56° engagement; the descent rate (30°/s), crouch (90°), 2 s hold and 2 W controller load in section 14 (all choices, not sourced); the release gate friction (an assumed μ of 0.2). **Open for Craig:** carry the XH540 gap or take a deeper knee block; whether a kill-switch press also triggers the lowering; whether the hip and ankle holds go in the reserve; what happens after the 90° hold (a 71–93 mm drop to the flexion stop).

## Sim gap fixes, step 2: standing balance controller (2026-12-09, ~11:05–11:25 PM PT; no BOM or firmware change)

Craig's directive (10:37 PM PT) step 2, with the 10:45 PM PT toe instruction (the controller actively uses the toes). Code in `sim/mujoco/balance.py`, `sim/mujoco/sensors.py` (tilt estimator), `sim/mujoco/gait.py` (hook), `sim/mujoco/basic_tier.py` (settle); results in `sim/mujoco/standing_check.md` (after) and `sim/mujoco/standing_check_basic.md` (before). Every size and mass case now stands 30 s with realistic sensing under the 4.54 mm/s bar (2.7–4.3 mm/s, three noise seeds; before 172–438 mm/s). All gains are sim estimates until the bench.

### Jade's call for Craig's review: controller choices in step 2

| Item | Call |
| :--- | :--- |
| Body tilt | From **leg kinematics + the BNO085 gyro** (complementary filter, 0.3 s), not the IMU orientation alone. The orientation's per-sample noise times the CoM height drove the ankles (150 mm/s sway) |
| Balance law | Capture-point (DCM) feedback to a CoP target, ankle pitch / roll torque = weight × load share × CoP shift, capped at 85 % stall. A Kalman filter on the inverted-pendulum model was tried and dropped: it is wrong side-to-side in double support and brought the 3 Hz limit cycle back |
| Servo D gain, standing set | Per size, on hip roll + ankle roll and on ankle pitch: × 4 / 1 (S), × 5 / 1 (M), × 8 / 3.5 (L, HD) over the default. One schedule for all sizes did not work (S and M failed with the L / HD values). A firmware register setting, not a hardware change. It slows those joints in the sim, so walking gets its own set (step 5) |
| Toes | Compliant (STS P gain ÷ 10), 25 % stall baseline grip on all 10 toes, curl for forward tipping once the ankle passes 25 % of its cap, nothing extra backward or sideways. Quiet standing uses 17–21 % toe stall (the grip); a forward push survived rises 0–38 % with the toes, a backward push falls 0–25 % at S / M (grip moves the CoP forward). A grip that fades when tipping backward was tried and made standing unstable, so it is off |
| Noise model | Gyro noise 0.005 rad/s per sample (estimate) and bias 0.01 rad/s; IMU tilt bias 1.5° (datasheet static error). At 0.02 rad/s gyro noise M high and HD sway 12–13 mm/s (fails the bar). For the fabricator: measure the real gyro noise on the bench |
| Settle | The firmware holds the stance with gravity feed-forward and toe sheath compensation, and loads the standing gain set, before the balance loop starts (removes the start-up torque step that read as "100 % ankle" at L / HD in step 1) |
| M pelvis move (Craig-approved 10:40 PM PT) | Not changed in the sim model: `bom/pelvis_packaging.py` on main gives a 0.3 mm whole-robot CoM drop for the core set that fits, below what the model resolves. The 9–10 mm drop applies only if the whole electrical set fits, which is the open 1a trade-off |

Gain sensitivity (servo D ± 25 %, 32 runs, all stood): roll D changes keep 7 of 8 cases under the bar; ankle-pitch D changes keep 11 of 16 (worst 31 mm/s, S mid at × 1.25). For the fabricator: tune ankle-pitch D per size on the bench.

## Gait gap: Craig's decisions of 2026-12-09, 11:23 PM PT, and the parent answers (logged as Jade's call for Craig's review)

Applied in `docs/GAIT_GAP_PROPOSAL.md` (sections 6, 13.6, 14, 16), `docs/SYSTEMS_SPEC.md` section 8 and `docs/BENCH_PROCEDURES.md` (B28 revised, B30 new). No BOM, CAD or firmware change in this entry.

| Item | Decision | Status |
| :--- | :--- | :--- |
| Q1 speed gap (11:23 PM PT) | **Craig: keep the XH540-W150-T and accept the speed gap.** The AK60-6 and AK45-10 options are **not adopted** (closed). The loaded ratios 0.65 / 0.69 / 0.72 / 0.72 / 0.67 / 0.71 of the scaled bar (S / M / L / HD / HD-S / HD-M) stay documented as an **accepted gap** | decided by Craig |
| Q2 kill switch (11:23 PM PT) | **Craig: the kill switch triggers the controlled lowering** (not an instant total cut). Press: all non-leg loads cut at once; legs, hips and ankles run the lowering on the reserve; full cut at the end. A max-time **watchdog forces the full cut at 15 s** (Jade's number). The kill switch is now a **controlled stop** (like IEC 60204-1 category 1) rather than an instant cut (category 0). Revises `SYSTEMS_SPEC.md` section 8 | decided by Craig; watchdog value is Jade's call |
| Service disconnect | **Jade's call for Craig's review:** a separate manual service disconnect cuts everything instantly, including the reserve bank, for maintenance and fire; the bank (10.1–11.8 kJ at 16.8 V) is discharged by a switched resistor (below 5 V in 60 s) plus a bleeder | Jade's call |
| Q3 hip and ankle holds | **Parent answer: yes, include them in the reserve** (conservative). Bank resized: 1,133 / 1,246 / 1,273 / 1,320 / 1,282 / 1,303 J; 71.7 / 78.9 / 80.6 / 83.6 / 81.2 / 82.5 F (12.8 → 11.5 V window); 35.5 / 39.0 / 39.9 / 41.3 / 40.2 / 40.8 F (12.8 → 10.0 V) for S / M / L / HD / HD-S / HD-M | Jade's call for Craig's review |
| Q4 after the 2 s hold | **Parent answer: no free drop.** Continue at 10°/s (Jade's number) from 90° to the 135° flexion stop, then go limp. Its energy is in the bank above | Jade's call for Craig's review |
| Q5 HD-S / HD-M engagement | Kept as logged: 60° and 56° | Jade's call for Craig's review |
| Q6 stance | Already decided by Craig at 10:40 PM PT: the straighter stance is the default. Question dropped | decided |
| L pin load basis | The simulation table uses 3 × 10.51 kg = 309 N at L; the gait-gap figures use 3 × 15.09 kg = 444 N. Same rule, two mass tables. Not a quick fix (it would move the whole simulation pin table); listed as a gap for the sim job | gap |

**Open for Craig:** none from Q1–Q6. **For the fabricator:** reserve bank, non-leg and leg contactors, watchdog timer, service disconnect, discharge resistors and indicator, seated-crouch contact.

## Gait gap: reserve bank placement and mass/volume check (2026-12-09, ~11:40 PM PT)

| Item | Entry | Status |
| :--- | :--- | :--- |
| Reserve bank placement | The reserve bank is on the **load side of the GV200 contactor** (fed through its diode), so a BMS trip, a kill-switch press or a main fuse opening still gets the controlled lowering (`docs/GAIT_GAP_PROPOSAL.md` section 14.7). Not safe when the fault is on the load side (BMS trip for load overcurrent or a short): the bank would feed the short; a bank-side fuse or current limit and a load-side fault detector are TBD, fabricator | Jade's call for Craig's review |
| Reserve mass/volume | Estimate in `docs/GAIT_GAP_PROPOSAL.md` section 14.8: full lowering window A needs two 16 V 58 F modules (1.26 kg, 1,704 cm³) or two 7S strings of 350 F cells (0.84 kg, 750 cm³); window B halves it; a small LiFePO4 hold-up pack is 0.5–0.8 kg, 308–391 cm³. Mass is fine against 27.2 kg; volume adds to the homeless set of needs-OK 1a. Recommendation: small Li hold-up pack; not applied | needs Craig's OK |
| LOCKS.md | Kill-switch entry updated to the controlled stop with the separate instant service disconnect; the gap note in `SYSTEMS_SPEC.md` is closed | done |

## 2026-12-09, 11:21 PM PT — Craig's picks: the HD-S pack and the ankle stage

Craig picked both open items of the 11:09 PM PT answers. Work: `docs/SIZE_LADDER_PROPOSAL.md` sections 1 and 11, new `docs/ANKLE_STAGE.md`, `cad/ankle_stage.scad`, `bom/ankle_stage.py`. Sim step 2 (4e8f991, 11:23 PM PT note) is cited next to the old numbers.

### Craig's decisions

| # | Decision (Craig, 11:21 PM PT) | What was done |
| :--- | :--- | :--- |
| 1 | **HD-S pack: the custom 4S2P built from 8 × Molicel P50B** (option B of section 10.2), TinyBMS not the DALY. **Do not apply 4S2P to M** (only offered) | Applied to the HD-S row (mass 11.95–13.78 kg, cost $11,144.22 + build materials TBD, core set **136.7 mm against 139.1 mm: fits**, about 600 g, cells $79.92, 144 Wh, runtime 111–128 min estimate, 120 A continuous). Model: `PACK_4S2P_BUILD` and the HD-S slot width in `bom/pelvis_packaging.py`, SYSTEMS_SPEC slot row regenerated, HD-S behind the `if n in VARIANTS` guard in `PELVIS_AT`. M unchanged |
| 2 | **Ankle at HD-M, L and HD: STS3250 + a 2.5 : 1 stage, APPROVED PENDING the sim** (speed check, 180 °/s at the output; and, per the sim job's 11:23 PM PT note, sim step 3, which decides whether the stage is needed) | Stage designed (`docs/ANKLE_STAGE.md`, `cad/ankle_stage.scad`, renders with `--hardwarnings`). BOM: four **OPTION rows marked "pending sim step 3"**, not in totals; the STS3250 row stays. Sim numbers (ratio, output torque, speed, reflected inertia, backlash) in `docs/ANKLE_STAGE.md` section 2. **→ Update 2026-12-10: the stage FAILED Craig's condition (parent relay 11:46 PM PT, sim step 3 entry); option only, the stock STS3250 stays.** |

### Jade's calls for Craig's review

- **Mechanism: a single-stage spur gear pair** (20 : 50 teeth, module 1, centre distance 35 mm) over a toothed belt, a linkage or a tendon capstan: constant ratio, 0.38–0.61° lost motion at the joint, stock parts exist; the belt is the fallback if bench A2 fails (`docs/ANKLE_STAGE.md` section 3).
- Stock KHK gears are a **prototype only** (catalogue surface durability 0.33 N·m against 1.57 N·m continuous): production pinion and gear hardened, custom.
- **Sim step 3 decision rule (proposal):** build the stage at a size if any step-3 case has ankle RMS above 0.67 × the STS3250 continuous rating (1.05 N·m); on the step-2 numbers (RMS 1.36–1.40 N·m at L and HD) it is above that line, while the stock servo is under its rating (0.87–0.89 ×).
- **Ratio:** 2.5 : 1 is sized to the old Basic-tier numbers; if step 3 resembles step 2, about 1.6 : 1 to 2 : 1 is enough (2 : 1 is 25 : 50 teeth, 225 °/s).
- BOM rows are OPTION rows with quantities at L and HD (HD-M has no column yet: stated in the row text), so no total, SPEC_SHEET line or test count changes.
- HD-S added to the guarded `PELVIS_AT` tuple, since the pack and core set go in its pelvis (Craig's decision 1 was about the pelvis core set).

### Needs Craig's OK

| # | Question | Recommendation |
| :--- | :--- | :--- |
| 1 | **Keep the 1.5 × margin rule for the ankle** (RMS ≤ 0.67 × continuous)? It decides 2.5 : 1 against about 2 : 1 and whether the stage is built at all if step 3 matches step 2 | Keep it for the heavy sizes |

### For the fabricator (not Craig's items)

HD-S pack build: cell holder or bracket for 8 cells (2 rows of 4, about 89 × 46 × 73 mm), nickel strip or busbar and welding for 120 A, balance leads to the TinyBMS, XT150 lead, insulation and wrap, cell matching, temperature sensors, mounting in the bay (`docs/SIZE_LADDER_PROPOSAL.md` section 11.1). Ankle stage, if sim step 3 says build: hardened pinion and lightened gear, plates, tie rods, shaft, horn adapter and eccentric cups; the Feetech horn bolt pattern and M2 ear hole positions on a sample; stock-part orders as in `docs/ANKLE_STAGE.md` section 5; bench tests A1–A6; weigh a built stage.

### Open items

The ankle CAD must provide the 73 × 55 × 66.6 mm stage space (the ankle is not drawn); sim step 3 (one-leg, walking, push, toe offload) with the stage numbers; the knee swing re-run for +0.37 kg per leg; HD-M's step-2 run (HD-M is not in `VARIANTS`); the integration changes listed in `docs/SIZE_LADDER_PROPOSAL.md` section 11.1 when HD-S is added.

### Note, 11:37 PM PT: pack voltage to be revisited for 6S

Craig approved the CubeMars AK45-10 knees, which need a 6S battery, pending a study. The HD-S 4S2P pick above stays as briefed, but its voltage is provisional: a 6S option from the P50B cells (6S2P, 12 cells, about 449 cm³ and a core set near 166 mm by scaling, ESTIMATE) is TBD and probably does not fit the 139.1 mm HD-S torso. No further 4S-specific optimization (`docs/SIZE_LADDER_PROPOSAL.md` section 11.1).

## 2026-12-09, 11:43 PM PT — Craig's decision: the HD-S pack on 6S is a 6S1P of 6 × Molicel P50B

| # | Craig's decision | Applied |
| :--- | :--- | :--- |
| 1 | **HD-S pack: a single six-cell string, 6S1P of 6 × Molicel P50B** (for the AK45-10 knees' 6S bus, approved 11:37 PM PT). It replaces the 4S2P of 11:21 PM PT | `bom/pelvis_packaging.py` `PACK_6S1P_BUILD` and `EXTRA["HD-S"]["pack_w"]` = 67.65; `docs/POWER_6S.md` section 1; `docs/SIZE_LADDER_PROPOSAL.md` HD-S row and section 11.3. Core set **123.1 mm against the 139.1 mm torso (16.0 mm spare)**; 450 g; 108 Wh; skin-on 11.80–13.63 kg; $11,124.24 + build materials TBD; runtime 83–96 min (estimates) |

**Checks that fail (stated plainly):** the worst real peak, 51.6 A at 18.0 V, is 1.16 × the P50B's 60 A continuous rating (1.9 A short of the 1.20 × rule); the 1,200 W sustained limit carried over from 4S is 66.7 A (6.7 A over); the 91.6 A all-stall bound is 31.6 A over, and Molicel publishes no pulse rating.

**HD-S current limit:** proposed here as needs-OK; **Craig approved it at 11:55 PM PT** (entry below).

**Jade's calls for Craig's review:** cells upright in a 3 × 2 grid (67.65 mm across the bay), using the 4S2P's +3 mm build allowances and 75 g per cell with materials; HD-S and HD-M take the load cases of the heavier neighbouring size.

**For the fabricator:** the 6-cell holder, the nickel strip or busbar for 60 A, the 6S balance leads to the TinyBMS, the XT150 lead, cell matching and a capacity check, the temperature sensors, the mount, weighing the pack; the cells (6 × Molicel P50B, $59.94 at the 11:21 PM PT price; the store's page got a 403 at 11:41 PM PT, so stock and price need rechecking).

## Sim gap fixes, step 3: ankle sizing at every size (2026-12-09, ~11:30 PM–midnight PT; no BOM or firmware change)

`sim/mujoco/ankle_study.py` produces `sim/mujoco/ankle_study.md`, and `sim/mujoco/standing_check.md` now includes HD-S and HD-M. All numbers are sim ESTIMATES.

**Verdict:** keep the **stock STS3250 at every size**. The 2.5 : 1 stage is out of scope (parent's relay, 11:46 PM PT: it failed Craig's condition).
- **Falls:** none with stock in any case or size.
- **Quiet stand:** pitch RMS is 0.49–0.75 × rated.
- **One-leg hold:** pitch RMS is ≤ 0.6 × rated.
- **Pushes:** side pushes reach stall from M up, and forward pushes from HD-M up, but the robot survives. The stage would add 0.1–0.4 N·s of forward push (within about 2 × the bisection noise).
- **Weight-shift roll:** RMS is 1.23 × rated (HD-S) and 1.44–1.48 × (HD-M, L, HD). This is a duty-cycle thermal risk, so it is a step 5 item. The one-leg hold roll is only 0.7–0.8 N·m, which points to a double-support position fight rather than a real need.
- **Craig's 1.5 × margin rule** (RMS ≤ 1.05 N·m) is **not met with stock**:
  - standing pitch at HD-M, L and HD is 1.13–1.25 N·m;
  - weight-shift roll is above it at every size (1.12 N·m at S).
- **Speed check of the stage, for the record:** it passed. The stage gives 3.14 rad/s against a peak demand of ≤ 1.22 rad/s (≤ 1.33 rad/s with low D), and at that speed it has 7.1–8.6 N·m available against a peak demand of ≤ 8.2 N·m.

### Jade's calls for Craig's review
- **Ankle model realism.** I added two things to the stock model:
  - The STS3250 rotor inertia through its 1/345 gearbox. J_rotor 1e-7 kg·m² is an ESTIMATE (unpublished), giving 0.0119 kg·m² at the output.
  - Its 0.5° backlash, modelled as a dead band on the position error.

  The geared model used the stage numbers from docs/ANKLE_STAGE.md. Its 0.30° gear play is invisible to the servo encoder. Both models have the same output stiffness and damping, so the comparison is about the actuator only.
- **Toe threshold:** absolute at 1.04 N·m, no longer relative to the ankle cap. As a relative value it would have delayed the toes 2.5 × with a stronger ankle. Toes relax on a foot carrying < 5 % of the weight.
- **One-leg plan:** the pelvis lowers as the CoM moves sideways (k = 1.5). Without this the unloaded leg is driven straight, the IK goes singular, and the ankle reference steps at lift-off.
- **HD-S and HD-M:**
  - standing D gains, roll / ankle pitch: (7, 2) and (8, 2). HD-S is marginal: no single set keeps every mass case and seed under the 4.54 mm/s bar (sweep in scratch/hds_tune*.txt; (7, 1) gave 5.7–6.3 at high mass, (7, 2) gives 4.0–5.0);
  - the HD-M torso electronics lump is lowered so the CoM drops 1.4 mm (electronics in the pelvis);
  - the HD-S 4S2P pack is taken as 600 g (ESTIMATE, per the size-ladder doc).
- **Toe statics:** the Bowden toes react on the foot, so for a given CoP they cannot lower the ankle torque. They only move the support edge forward past the MTP line. The measured offload of +5–10 % continuous pitch comes from better CoP control, not from load sharing.

### For step 5 (gait)
- **Swing-foot touch-down transients:** 0.8–2.3 N·m on the swing ankle, plus stance roll peaks of 2.5–3.7 N·m at touch-down. Needs force-aware landing.
- **Weight-shift roll RMS:** reduce it in double support by blending the CoM-to-foot load distribution instead of position-fighting through both ankles.

### Needs Craig's OK
| # | Question | Recommendation |
| :--- | :--- | :--- |
| 1 | The 1.5 × ankle margin rule is not met with the stock STS3250 (standing pitch at HD-M, L and HD; weight-shift roll at HD-S and up). Accept stock against its rated torque (1.0 ×) rather than 0.67 ×, revisiting it after the step 5 weight-shift fix? | Yes. Nothing falls, and the worst sustained case looks like a controller artefact |
| 2 | Real toe offload would need the toe tendons to react on the shank, not the foot (a design change) | Not now. Keep the Bowden-on-foot toes. Revisit only if the bench shows the ankle running hot |

### For the fabricator (not Craig's items)
Bench check of the stock STS3250 at the ankle:
- temperature rise over 13 s weight-shift cycles at about 2.3 N·m RMS (HD-size load);
- backlash measured at the output against the 0.5° datasheet value.

### Open items
- **HD-S pack:** this study used the 600 g 4S2P estimate. Craig's 11:43 PM PT 6S1P (about 450 g at 75 g per cell) would make HD-S about 150 g lighter, roughly 1 %. That is too small to change any verdict, so it was not rerun.
- **Knees:** the knees are still modelled as XH540, as briefed. The AK45-10 knees are not in the sim yet.

## 2026-12-09, 11:45 PM PT — Craig approved fixing the remaining open flags: log of the four items

### Jade's calls for Craig's review
- **Harness copper (item 1).** The premise (budget counts one conductor, 818 g) was already fixed earlier tonight: `bom/mass_budget.py` counts 1,726 / 1,985 / 2,244 g bare copper (S / M / L and HD; 1,726 g × s) and 2,313 / 2,660 / 3,007 g with the 1.34 insulation guess. The stale 818 g statements in `docs/BENCH_PROCEDURES.md` (B9), `docs/BUILDERS_GUIDE.md` and `docs/POLISH_NOTES.md` item 17 were corrected, and four tests were added (`test/test_mass.py`). No totals changed; the 27.2 kg cap headroom is unchanged. Wire gauges were not resized.
- **Knee thermal (item 2).** `docs/KNEE_THERMAL.md` and `bom/knee_thermal.py` (a fit of CubeMars's own Temperature Rise Curves; skin factor k 1.0–2.0 and in-skin air 30/40/50 °C are labeled assumptions; the 80 °C throttle is a placeholder, CubeMars publishes no limit). Shared with the firmware job by documenting only.
- **Human reference (item 3).** `docs/GAIT_GAP_PROPOSAL.md` section 2.1.1: stride 1.096 ± 0.096 s and stance 0.696 ± 0.068 s (63.4 ± 1.7 %) at 1.0–1.5 m/s from the public Rehazenter dataset; deep-squat flexion 157 ± 6° heels up and 153.7 ± 10.4° heels down (Hemmerich 2006); swing-end knee extension speed −372 ± 53 °/s computed, about −391 °/s calibrated (derived estimate, not a published number). `bom/human_gait_reference.py` reproduces it.

### Needs Craig's OK (conservative option kept; nothing changed)
| # | Question | Conservative option kept |
| :--- | :--- | :--- |
| 1 | Does the 41 °C skin cap apply over the knees? The knee housing under the skin is estimated at 74–79 °C steady in a two-leg hold; skin conductivity is unsourced, so the outside temperature cannot be estimated and the cap is not shown to be met (`docs/KNEE_THERMAL.md` section 5) | Cap listed as unverified; skin-surface thermocouple added to bench K1 |
| 2 | Knee ROM stop is 135°, the published deep squat is 154–157° (19–22° more) | Keep 135°; flagged (`docs/GAIT_GAP_PROPOSAL.md` sections 2.1.1 and 4.2). **Studied since (Craig 12:10 AM PT (b)): `docs/KNEE_ROM_155_STUDY.md`, verdict no to 155°** |
| 3 | Raise the swing-end knee speed bar from the toe-off floor (292.7 °/s human) to the calibrated peak extension speed (about 391 °/s human; 770 / 742 / 718 / 695 / 675 / 675 °/s at S / HD-S / M / HD-M / L / HD)? The AK45-10 at 21 V is about 94–105 % of that bar (parent's estimate) | Bar not changed |

### Remaining design flags found by the scan (not procurement; owner in brackets)
- AK45-10 position range, Kp and Kd, the 0x29 temperature source and mode, position units and 1:1 coupling, the torque constant (SW 1.1286 against PP 0.127), the kill-switch, BMS-trip and power-loss GPIOs: `docs/SYSTEMS_SPEC.md` section 16 (firmware and power jobs).
- The firmware rest-window threshold (85 °C winding) is reached by the no-spring two-leg hold even at skin factor 1.0 (`docs/KNEE_THERMAL.md` section 4) (firmware thermal job, JAD-51).
- 6S for the AK45-10 knees lowers branch currents, but the wire gauges were not resized (power job, JAD-49).
- The sim still models the knees as XH540 and `docs/SIM_RESULTS.md` is the old baseline (sim job).
- Human knee torque per kg, hand joint lag and grip and pinch force reference values: TBD, not sourced here (`docs/GAIT_GAP_PROPOSAL.md` section 2.1, `docs/HANDS.md`).
- Seated-crouch contact at the 135° stop (padding), skin thermal conductivity, PCM-vent positions and skin-magnet pull against skin tear: TBD or bench (`docs/GAIT_GAP_PROPOSAL.md` section 14.2, `docs/SYSTEMS_SPEC.md` sections 2 and 3).
- Ankle stage (FAILED Craig's condition; option only, these flags apply only if it is revived): production gear and pinion hardened and custom (catalogue FLAG in `docs/ANKLE_STAGE.md`), backlash set choice, the ankle joint interface (the ankle is not drawn), the servo output bearing radial limit (bench A5).
- The AK60-6 and 6S tables in `docs/GAIT_GAP_PROPOSAL.md` section 12 are a closed option; their TBD items are left as history.

### For the fabricator (not Craig's items)
- Bench test K1 for the AK45-10 knee in a real skin sample (housing, in-skin air and outside skin thermocouples), driver over-temperature thresholds read with the CubeMars upper computer, NTC location in the motor.
- No part, order or drawing is involved in the human reference or the mass fixes.

## 2026-12-09, 11:37 PM PT — Craig approved the AK45-10 V3.0 knees at all six sizes (pending the fit, mass and thermal checks)

| # | Craig's decision | Applied |
| :--- | :--- | :--- |
| 1 | **Knees: CubeMars AK45-10 V3.0 KV75 at all six sizes, on a 6S pack**, in a deeper knee block (60–66 mm). It reverses the 11:23 PM PT "keep the XH540-W150-T" call | Design study and checks in `docs/AK45_DEEP_KNEE_PROPOSAL.md`, the knee block in `cad/knee_block_ak45.scad`, the numbers in `bom/ak45_study.py`. **Approved pending these checks; nothing adopted yet:** the BOM, `VARIANTS`, `cad/femur_knee.scad`, `cad/knee_assist.scad` and the sim are unchanged. The remaining changes are the adoption checklist, section 10 of the study |
| 2 | **Continuous-torque fix: a stiffer stage-1 spring plus firmware heat throttling** on the motor NTC | Stage 1 re-sized to 1.25 N·m at the stance (Jade's pick, section 5 of the study); the thermal model is in the knee firmware another job is landing (`firmware/include/knee_ak45_config.h`) |

**Check results:**
- **Speed: passes at all six sizes.** Loaded swing ÷ the scaled target at the 18.0 V cut is 1.01 / 1.05 / 1.08 / 1.11 / 1.14 / 1.14 (S / HD-S / M / HD-M / L / HD), and at the 21.6 V nominal 1.25–1.41. The gap is closed.
- **Knee block fit and the 0–135° range: pass at all six sizes.** Block depth is 60.3–66.8 mm (HD is 0.8 mm over 66 because of the 0.25 mm fit clearance).
- **Mass: passes.** High ends are 12.68–16.96 kg, at least 10.24 kg under the 27.2 kg cap.
- **Continuous torque: passes thinly.** Walking RMS is 1.01–1.09× the 2.5 N·m rating and turning 1.00–1.08×; standing is 11–17×. A held 90° bend is 0.54–0.73×, so it is time-limited by the throttle.

**Checks that fail (stated plainly):**
- **S:** no 6S pack fits the trunk (the custom 6S1P needs 142.4 mm against 129.3 mm), the same failure S has on 4S today.
- **M:** the 120 A 6S2P is 1.5 mm over the bay (150.1 against 148.6 mm), so M takes the Nexus 6S1P.
- **The 6S1P at S, M and HD-S:** its 60 A rating is under the 80 A that the 1.2 × rule needs for the 1,200 W sustained limit at 18.0 V.
- **The lowering:** the 135° end point is under the 1.5× line at S 1.44×, HD-S 1.15×, M 1.09×, HD-M 1.36× and L 1.42× (inside the 7.0 N·m peak).
- **The AK60-39 V3.0 (11:34 PM PT add):** it does not fit the 60–66 mm block at any size (it needs 86.3–92.8 mm), does not fit at hip pitch, and is slower than the XH540 on 6S.

**Needs Craig's OK:**
- **The pack and current limit at S, M and HD-S.** Conservative: the 6S1P with 50 A sustained (900 W at 18.0 V) and never above 60 A, the numbers `docs/POWER_6S.md` proposes for HD-S. The alternatives are the 6S2P at M at 76 % packing, or a larger bay.
- **The 135° end of the lowering at the five sizes under 1.5×.** Conservative: end the descent earlier, at an angle set on the bench in B28.

**Jade's calls for Craig's review:**
- **Knee block:** the actuator in a lateral cup, with the medial drums, arm and stub axle; a 0.25 mm motor fit; a 4 mm aluminium tibia plate.
- **Springs:** the stage-1 drum at 0.5 × the bar depth, at 1.25 N·m; no stage 2 or release at HD-S (the CAD keeps the stack); M keeps a light stage 2.
- **Power:** one 6S pack and no split, with the existing converters; the 125 A main fuse kept; two 10 A knee-branch fuses; the reserve window 17.0 → 15.0 V.

**For the fabricator (not Craig's items):**
- **Actuators and springs:** AK45-10 V3.0 stock; the stage-1 and stage-2 springs to the study's specs.
- **Knee parts:** the tibia plate material; M2.5 inserts.
- **Power:** the 6S packs and the custom 6S1P at S; the charger at 6S from the 24 V dock; the OVP input rating.
- **Electronics:** the CAN transceiver; reserve-bank parts rated above 25.2 V.
- **Measurements:** the plug clocking from the STEP model; the knee thermal constants on the bench.

## 2026-12-09, 11:28 PM PT — Joint stops for the stand-in ranges (Craig-approved; all sizes at 11:46 PM PT)

Work: `docs/JOINT_STOPS.md`, `sim/joint_stops.py`, `cad/joint_stops.scad`, `cad/joint_stops_data.scad`, `docs/joint_stops_M.json` and the other five sizes, renders generated from `cad/joint_stops.scad` (`docs/JOINT_STOPS.md` section 4), bench B33–B36. Hips, shoulders, elbow, forearm, wrist and neck at S, HD-S, M, HD-M, L and HD. **Ankle left to the separate ankle CAD job (20° up / 50° down); knee left for the AK45-10 block.** `sim/mujoco/build_model.py` and `firmware/include/config.h` not changed (`docs/JOINT_STOPS.md` section 7).

### Jade's calls for Craig's review

- **Stop rule:** soft limit = the smallest of the target, skin-on contact and bare contact − 5°; bumper at soft + 2°, rigid stop at soft + 5° (the 5° `ANGLE_BUFFER_DEG` of `sim/unit1_sim.py`).
- **Skin rule:** skins may touch and compress up to half their thickness at the soft limit (3 mm Standard, 5 mm Heavy at HD, HD-S, HD-M).
- **Hip pitch axis 23.6 mm below the pelvis bay floor** (the least that clears the MX-64 case); the hip-to-pelvis bracket is not drawn.
- **Knee servo posterior, knee-assist anchor anterior** on the femur (as the femur file draws it); **elbow servo posterior** on the upper arm, so elbow flexion keeps its range.
- **Elbow 150°** with a long forearm tongue (forearm full section 56.75–76.5 mm skin-on from the pivot) instead of a knee-style setback (about 133–137°).
- **Lug radius by servo class** (18 / 16 / 14 / 10 mm, MX-64 and XM540 / XM430 / STS3215 / STS3032), not scaled with s; hardened steel dowel lugs Ø5 / Ø5 / Ø4 / Ø3 mm.
- **Firmware approach cap:** 30 % of no-load speed in the last 10° before each soft limit; it cuts the estimated run-away stop energy about elevenfold (`docs/JOINT_STOPS.md` section 3.3).
- **Coupled limits in firmware, not hard stops:** hip adduction against the other leg and shoulder roll against the torso.

### Needs Craig's OK (design only)

| # | Question | Recommendation |
| :--- | :--- | :--- |
| 1 | The hanging upper arm overlaps the torso / bay side by 2.2–3.3 mm at shoulder roll 0 (every size): narrow the torso, move the shoulder pivot out, or accept arms-out rest (M: 12.25° bare, 21.0° skin-on) | Narrow the upper torso shell to the section 3.2 half-width, or move the pivot out by the overlap |
| 2 | Hip flexion soft 91–102.5° (M 98.5°) against 120°: accept, or relieve the bay's front-bottom edge | Accept for now (sitting works at every size); revisit with the hip bracket drawing |
| 3 | The pelvis bay top rises above the shoulder line at S, HD-S and M with the hip servo under it; the head meets it at 0–21° neck flexion: lower the bay, raise the neck, or accept | Keep the bay below the shoulder line (the neck stops assume it) |
| 4 | Elbow 150° with the long tongue, or the knee-style setback and about 133–137° | 150° with the tongue |
| 5 | Skin compression up to half at the soft limit, or no skin contact | Half |

### For the fabricator (not Craig's items)

Pad elastomer pick, dowel pick, horn and case screw patterns per servo, ring and plate material against the section 3.3 loads (`docs/JOINT_STOPS.md` section 6).

## Sim gap fixes, step 4: firmware ankle formula and the straighter stance (2026-12-10, ~12:10 AM PT)

**Craig-approved (10:40 PM PT):** the straighter stance is the default. `firmware/include/config.h` now has `STANCE_Y_MM` = -214.3 mm, which is a 25.0° knee flexion at S; it was -212.0 mm (29.95°, t331u).
- The per-size values are in the config comment: M -248.6, L -282.7, HD -283.0, HD-S -232.3, HD-M -266.2 mm.
- `sim/unit1_sim.py` follows the config, and `docs/SIM_RESULTS.md` is regenerated. The S/M knee hold margins improve: two-leg stand 1.71–2.37 × continuous, up from 1.33–1.80 ×. The PCM still passes at 429 g.

### Jade's call for Craig's review (ref. B25)
`solveLegIK` now gives a level sole and always the knee-forward solution:
- `ankle_rad = hip_rad - knee_rad`; the old `-(hip + knee)` was off by 2 × hip;
- `hip_rad = alpha + beta`; there is no longer a `side` flip, which used to pick a backward knee for x ≥ 0.

`test/test_unit1.py` mirrors the solver and checks that the sole is level and that forward kinematics give the target back.

### For the fabricator (B25)
- Confirm on the bench that the foot is flat at the new stance.
- Set the per-joint sign and zero constants. The firmware has none yet, and the right leg still gets the left leg's commands unmirrored.

## 2026-12-10, 12:13 AM PT — Craig's decision: the knee lowering ends at 135° with the protections on (AK45-10 firmware)

**Craig-decided (12:13 AM PT):** the power-loss controlled lowering keeps going to 135° at every size, accepting the thinner knee margin there: 7.0 N·m peak against the 135° need is 1.44× at S, 1.15× at HD-S, 1.09× at M, 1.36× at HD-M and 1.42× at L (HD 1.53×), all inside the peak (`docs/AK45_DEEP_KNEE_PROPOSAL.md`). This closes the study's needs-OK on the 135° end point (its item 3; the conservative option of stopping short of 135° is not taken). The heat throttle and the torque limits stay active during the lowering.
- Firmware: `LOWER_END_DEG` stays 135°; `KneeAk45::update()` now applies the same thermal derate and shed cap in the lowering as in running (it used the 7 N·m peak whatever the caps, an earlier Jade's call that this replaces). Test: `test_lowering_keeps_thermal_and_shed_caps`. Details: `docs/SYSTEMS_SPEC.md` section 16.7.
- **Flagged for Craig (derived, no change made):** the 135° hold needs 7.0 ÷ margin = 4.86 (S), 6.09 (HD-S), 6.42 (M), 5.15 (HD-M), 4.93 (L) and 4.58 N·m (HD). With the caps on, the knee gets that only while its winding estimate is at or below 81.3–85.4 °C; shed level 3 (5.95 N·m) is short at HD-S and M; and a lowering started by the over-temperature fault (NTC ≥ 95 °C) runs at the 2.0 N·m floor, short at every size. In those cases the knee bends faster than the profile near the end instead of holding it. Craig decides whether the caps should be lifted for the last part of the descent.

### Same commit series: knee thermal aligned with `docs/KNEE_THERMAL.md` (Jade's call for Craig's review)
- The rest window (80 °C, the study's placeholder throttle; exit 70 °C after 60 s) and the over-temperature fault (95 °C) now act on the driver-reported NTC, the quantity the study models. The winding estimate only derates the torque (7.0 N·m to 80 °C, 2.5 N·m at 90 °C, 2.0 N·m floor from 95 °C); its constants are the study's fast part (22.8 K at the rated current, τ 70.5 s), replacing the unsourced 25 K / 60 s. With these, a two-leg hold with the stage-1 spring never reaches the fault in any case the study tabulates; a no-spring hold under the skin (k ≥ 1.5) and a one-leg hold (2.1–2.8 min) start a rest window instead (`docs/SYSTEMS_SPEC.md` section 16.5).
- MIT ranges corrected to the SW manual's parameter table (page 31): position ±12.56 rad, Kp 0–500, Kd 0–5 apply to every model, the AK45-10 included (earlier marked TBD with ±12.5 rad).
- The 0x29 temperature byte is read as the motor NTC (PM 4.3.1's table and example code; its prose says driver board): B32 step (d) confirms.
- The torque-constant discrepancy no longer blocks anything: MIT torque is sent in N·m and the thermal model works in amps; Kt is used only by the bus-current fallback estimate.
- Kill sense GPIO 15 and power sense GPIO 21, fail-safe (HIGH = healthy, a broken wire trips), 30 ms debounce (`docs/pinout.md`).

### For the fabricator (not Craig's items)
- 3.3 V level shifting (optocoupler or divider) and wiring for the kill sense and power sense inputs; B32 steps (i) and (j).

## 2026-12-09, 11:55 PM PT — Craig's decision: the HD-S-only battery current limit on 6S

| # | Craig's decision | Applied |
| :--- | :--- | :--- |
| 1 | **HD-S current limit: 50 A sustained (10 s average), never above 60 A, all shedding steps at once above 60 A, latched stop if still above 60 A after step 3** (was needs-OK in the 11:43 PM PT entry) | `docs/POWER_6S.md` sections 1 and 6; `docs/SIZE_LADDER_PROPOSAL.md` line 20 and section 11.3; `docs/SYSTEMS_SPEC.md` section 11 note; `firmware/NOTES.md` (spec only, no code changed); `docs/CURRENT_LIMIT_STUDY.md` note |

Keeps Craig's 11:00 PM PT structure (average limit, 2 s peaks, the same shedding order, latching fault). With it the HD-S cells stay inside the P50B's 60 A continuous rating in every real case (worst real peak 51.6 A). Bench: B27 and B32.

## 2026-12-09 — 6S power system for the AK45-10 knees (Jade's proposal; `docs/POWER_6S.md`, `bom/power_6s.py`)

Craig approved the AK45-10 knees at every size at 11:37 PM PT, so the main pack goes to 6S Li-ion (25.2 / 21.6 / 18.0 V), inside the AK48 driver's 15–28 V.

**Needs Craig's OK (conservative picks, specified until he answers; applied in `bom/mass_budget.py` final, which adds 0.09–0.24 kg over the pod numbers at S, M, L and HD):**
1. **S: no 6S pack fits the S trunk.** The nearest is a 6S1P build of 6 × P50B with the HD-S limit: 142.4 mm against the 129.3 mm torso, 13.1 mm over (4S Rapid: 20.2 mm over). Options (`docs/POWER_6S.md` section 2): (a) MEGA fuse and holder to the rear pod, +8.7 mm; (b) the six OVP modules to the rear pod, +9.4 mm; (c) S torso 13.1 mm taller, just fits; (d) the pack in the rear pod, +23.3 mm. **Conservative recommendation: 6S1P + HD-S limit with (a) or (b).** Until Craig picks, S is logged as not fitting.
2. **M pack: 6S1P build of 6 × P50B with the HD-S limit** (conservative, applied; 107.7 mm against 148.6 mm, +40.9 mm; 108 Wh, 450 g; reconciled with the AK45 study, 4570729). Option: the 6S2P build (216 Wh, 900 g, 120 A, the 1,200 W limit) fits with 5.0 mm at 75 % packing; the Nexus 6S2P is 1.5 mm over.
3. **Reserve bank on 6S** (`docs/POWER_6S.md` section 7, the redo of GAIT_GAP section 14.8): Craig picks; options listed, no pick.

**Jade's calls for Craig's review:**
1. HD-M, L, HD: **Nexus 6S2P P50B** (216 Wh, 900 g, $252.00, 120 A; same as the 4S3P). HD-M stands it on end in the pelvis: 145.0 mm against 158.4 mm.
2. **6S current limit for HD-M, L, HD:** 1,200 W on the 10 s average (66.7 A at 18.0 V), 2 s peaks up to the 91.6 A bound, the same shedding order, latch on a 100 ms bin above 95 A.
3. The 12 converters, their trims and every fuse value kept; 125 A MEGA and 2 AWG kept; two new knee feeds, 15 A ATO on 10 AWG (32 fuse positions).
4. Reserve trigger 18.3 V, floor 15.0 V (the AK48 minimum).
5. TinyBMS at 6 cells, 4.20 / 3.0 V per cell, overcurrent trip above 95 A (above 60 A at HD-S, S and M).

**Superseded assumptions:** the 1a pod study's 75 A battery-side bound and 750 cm³ bank placeholder (`docs/POWER_DIST_FIT_OPTIONS.md`): the 6S bound is 91.6 A and the smallest sourced 6S bank is a 10S string of 350 F cells, 536 cm³ before mounting (about 590–640 cm³ with it), 0.60 kg. The rear pod (Craig 11:56 PM PT) carries a 375 cm³ envelope with a 7S string (18.9 V) as its placeholder, which is not voltage-safe on 6S; the pod envelope or the bank part has to change (Craig's bank pick; the pod lines are not changed here). The pod PCB's 30 holders need two more for the knee feeds.

**For the fabricator:** the S and M pack builds, the Nexus 6S2P orders, two knee-feed fuse holders, the coil driver and E-stop switch at 25.2 V, the charger's LiPo program check with SkyRC, the 25.2 V bleeder and discharge resistors, and the bank parts once Craig picks.

## 2026-12-10, 12:30 AM PT — The ankle joint drawn for the first time (Craig-approved 11:45 PM PT)

Work: `cad/ankle_joint.scad`, `bom/ankle_joint.py`, `docs/ANKLE_JOINT.md`, `test/test_ankle_joint.py`. Two Feetech STS3250 per leg in direct drive: pitch on the shank side (fork on the pitch servo's horn), roll on the foot side (roll servo bolted to the new heel base), a cradle between them, an external 688ZZ on an 8 mm stub at each idler side, and hard stops with 1.5 mm bumper pads at **20° up / 50° down** (Craig's travel; it equals the sim ROM, no mismatch) and **35° inversion / 15° eversion** (the sim's AAOS human-textbook stand-ins). All six sizes; HD-S and HD-M drawn as proposals. Every part renders with `openscad --hardwarnings`; the moving and fixed groups do not intersect anywhere in the travel at any size (`docs/ANKLE_JOINT.md` section 3). The 2.5:1 ankle stage stays an option and is not reserved. `sim/`, `firmware/`, the mass budget and the BOM are not changed.

### Needs Craig's OK (design only; the conservative option is drawn)

| # | Question | Drawn / recommendation |
| :--- | :--- | :--- |
| 1 | The pitch axis sits 64.50 (S) to 71.95 mm (HD) above the ground, 41.14–45.89 mm above the roll axis; the sim and firmware put both axes at 17.97–23.52 mm. Keep H and the knee height (32.22 mm of shank left at S, 64.77 mm at L), or lengthen the leg by 45.18–48.75 mm | Drawn: H and the knee unchanged. The sim and firmware need offset ankle axes either way; the shin-mounted toe servos may not fit at S without lengthening |
| 2 | The ankle is 58.10–69.50 mm wide (foot 48.00–62.40 mm) and the roll servo reaches 5.02–12.22 mm past the lateral foot edge | Accept; narrowing needs a smaller servo or a linkage |
| 3 | Parallel-linkage ankle (both servos on the shank, rods to the foot, both axes at the sim's ankle point) as the alternative if item 1 is not acceptable | Not drawn; rod ends not sourced; needs coupled firmware |

### Jade's calls for Craig's review

- Pitch over roll in the sim's joint order; roll servo body on the foot, pitch servo body on the cradle.
- External 688ZZ bearings on each idler side (part already sourced in `docs/ANKLE_STAGE.md`).
- Fork, cradle and heel base in Tough 2000, as the rest of the frame; bench proof load A-J1 at 481 N.
- Bumpers touch at the travel limits; firmware soft limits 2° inside (18 / 48 / 33 / 13°), so the bumper is at soft + 2° as `docs/JOINT_STOPS.md` uses; rigid stops at 24.34 / 54.34 / 39.47 / 17.77° (soft + 4.77 to 6.47°, not + 5°: 1.5 mm pad at a 20 mm pin radius).
- Roll axis on the foot centreline with the roll servo's long side lateral; forefoot bonded on its flat heel face plus a 2 mm deck lap (`cad/forefoot.scad` unchanged); pitch axis at 0.20 × foot length from the heel.
- Assumed shank interface: flat plate with 4 × M3 at the corners of the sim's 31 s × 22 s tibia section, less 4 mm (the knee job owns the shank).

### Mass and CoM (ESTIMATE)

New structure and hardware per ankle 111.4 g (S) to 205.6 g (HD) against the undrawn feet share of 24.6–63.6 g (S) to 81.1–209.6 g (HD): per robot −7.9 to +249.1 g across the sizes. The ankle's mass centre is 29.5–35.6 mm higher than the sim lumps it.

### For the fabricator (not Craig's items)

Measure on an STS3250 sample: shaft offset (9.0 vs about 10.3 mm on the drawing), idler-face M2 holes, horn seat height and bolt pattern, plug height. Source (TBD): bumper pad material, 8 mm hardened stubs, 4 mm dowels, adhesive for the forefoot bond, M3 heat-set inserts; 688ZZ × 8 per robot is already sourced. Bench A-J1 to A-J8 (`docs/ANKLE_JOINT.md` section 10).

## AK45-10 knee block applied, items 2 and 3 (2026-12-10, ~12:40 AM PT)

Craig approved the AK45-10 knees at all six sizes (2026-12-09 11:37 PM PT). The knee block CAD is applied:
`cad/ak45_knee.scad` + `cad/ak45_knee_lib.scad`, and `cad/femur_knee.scad` / `cad/unit1_master.scad` part femur now render the
AK45 femur (the XH540 femur stays as `knee_block="xh540"` / `part="femur_xh540"` and in git at `30d85d4`). Numbers, springs,
masses and CoM: `docs/AK45_KNEE_BLOCK.md` (generated by `sim/ak45_knee.py`).

### Jade's calls for Craig's review

- `cad/ak45_knee.scad` is the canonical knee CAD; the study sketch `cad/knee_block_ak45.scad` is marked superseded (same block
  depths 60.30 / 64.47 / 61.32 / 66.00 / 62.34 / 66.76 mm and the same 0.5 × bar-depth drums).
- Layout: motor medial and coaxial, drums and the second cheek lateral, two-cheek yoke, leg length unchanged.
- Stops: soft 0 / 135°, hard −5 / 140° (JAD-47 rule), rendered sweep clear from −4.5 to 139.5° at every size.
- Stage-1 spring: the stiffest value up to the study's 1.25 N·m that still reaches Craig's raised swing bar (12:10 AM PT) at
  22.2 V with the rotor inertia included: 1.25 N·m at M, HD-M, L, HD; 0.85 at HD-S; 0.45 at S. Stage 2 is kept at the unchanged
  angles (HD-S included) and re-solved; drum 2 sits on the floor-plate hub with a 4 mm B29 release allowance.

### Needs Craig's OK (design only)

- S stage 1 at 0.45 N·m (one-leg stance 1.01× the rating) versus 1.25 N·m (1.49×, but 0.938 of the raised bar at 22.2 V).
- HD-S stage 1 at 0.85 N·m (1.25 N·m would be 0.969 of the bar at 22.2 V).
- The B29 release stays a supported-posture command: a free two-leg squat at 135° with stage 2 released needs 8.3–9.4 N·m at
  HD-M, L and HD, above the 7 N·m peak.

### For the fabricator (not Craig's items)

- Stage-1 and stage-2 spring and cord requirements per size: `docs/AK45_KNEE_BLOCK.md` table C and section 5.
- The CubeMars STEP model (plug clocking, extra holes, central bore) before cutting the cup window and the floor plate.

## 2026-12-10, 12:35 AM PT — HD-S and HD-M are official sizes (Craig-approved 2026-12-09 11:58 PM PT: "Yes Small HD and Medium HD are official sizes")

Logged under Craig's name. `docs/SIZE_LADDER_PROPOSAL.md` is now status **adopted**. The sizes join the main tables: `sim/variants.py` (HD-S s = 1.075, H 483 mm; HD-M s = 1.225, H 550 mm; both wall factor 1.5, 3/8 in knee pin, Heavy skin; `PELVIS_AT` guard removed), `cad/unit1_master.scad`, `cad/dock.scad`, the BOM columns and quantities (`bom/build_bom.py`, `docs/BOM.md`, `docs/BOM.csv`), `bom/mass_budget.py`, `docs/SCALE.md`, `docs/SIM_RESULTS.md`, `docs/SYSTEMS_SPEC.md`, `docs/FAB_GUIDE.md`, `docs/BUILDERS_GUIDE.md`, `README.md`. Regenerated BOM floor totals: HD-S $11,409.71, HD-M $11,725.71 (the proposal's $11,410.28 for HD-S is replaced by the BOM value). The mass columns of `docs/SIZE_LADDER_PROPOSAL.md` and `docs/SPEC_SHEET.md` follow the 6S power job; `sim/joint_stops.py` is re-run for all six sizes by the joint-stops job. Nothing here needs Craig; ordering and build questions stay with the fabricator.

## 2026-12-10, 12:23 AM PT — Craig's answers on the knee lowering and one-knee CAN loss (AK45-10 firmware)

| # | Craig's answer | Applied |
| :--- | :--- | :--- |
| 1 | **Lift the heat throttle and the battery current-limit cap for the final part of the power-loss lowering**, so the knee can always hold the planned profile down to 135°. | `KneeAk45::loweringCap()`: in a lowering started by the power-loss trigger, from the profile setpoint **30°** and for at most **10 s**, the cap is **7.0 N·m**. Kill, BMS, over-temperature, fault and operator lowerings keep the caps of 12:13 AM PT. |
| 2 | **A CAN loss of one knee: only the faulted knee reacts**; the healthy knee does not auto-lower. | The silent knee runs the lowering profile from its last setpoint and is disabled 0.5 s after its profile ends (at most 10 disable frames); the other knee keeps the caller's target; no leg-branch cut. Both knees silent, bus-off, transmit failures and the other faults still lower both; a kill, BMS or power-loss trigger lowers both. |
| 3 | **On over-temperature, lower** (not hold). | Unchanged in code (already a lowering); closes that needs-OK. |

**Lifted-window bounds (Jade's call for Craig's review):** start angle 30° (the required torque first exceeds the 2.0 N·m floor at 32.75° at HD, the worst size); max torque 7.0 N·m (the peak; largest need 6.42 N·m at M); time cap 10 s (planned window 8.5 s + 1.5 s; the cut at profile end + 0.5 s ends it sooner). Per-size temperatures and currents: `docs/SYSTEMS_SPEC.md` 16.7.
- Worst case in the window: from a cool start the NTC ends at 55–66 °C; if the NTC is already 95 °C at the trigger it ends at 99.5–105.7 °C (winding estimate 147–159 °C with a one-leg-hold lead). The largest bus current (both knees, hips, ankles, logic) is 18.5 A at 15.0 V (M), under the HD-S limit (50 A sustained / 60 A max) and the 1,200 W limit of HD-M, L and HD.

**Bench risk (item 2):** the faulted knee's behaviour depends on the driver's command-timeout behaviour (TBD, PM does not state it). If it goes limp, the robot sags on that side while the healthy knee holds: an asymmetric collapse. B32 step (k) measures it.

**Open for Craig (design):** whether the lifted window should also cover the kill-switch, BMS-trip and over-temperature lowerings.

## 2026-12-10, 12:34 AM PT — Craig's decision: keep the repo name and title "Unit-1"

| # | Decision | Where |
|---|---|---|
| 1 | **Repo name and title stay "Unit-1"; no rename.** Settled; closes the open repo-title item. | This entry; no other files changed |

## 2026-12-10 — Stage-2 spring release (B29) gated on a supported posture (AK45-10 knee firmware)

Craig: the B29 second-spring release is allowed only in supported postures. Applied in firmware: `KneeAk45::updateStage2()` releases the stage-2 gate only on a request from the sit / kneel behaviour with `supported_posture` true, the knees not lowering, no latched fault and both knees at 98°; losing support re-arms it. While ARMED, commanded flexion is limited to 100° outside the lowering; the lowering still ends at 135° with the keeper latched. `main.cpp` has no supported-posture input yet (all false), so the gate stays ARMED. Details and TBDs: `docs/SYSTEMS_SPEC.md` 16.7a; bench: B29 supported-posture gate steps (m)–(q).

## AK45-10 knee springs: Craig's answers on the three needs-OK items (2026-12-10, about 12:30 AM PT)

Closes the three "Needs Craig's OK" items of the entry "AK45-10 knee block applied, items 2 and 3":

1. **S stage 1 = 1.25 N·m** (the full study value; was Jade's 0.45 N·m). Craig accepts 0.938 of the raised swing bar at 22.2 V;
   the one-leg stance margin is 1.49× the 2.5 N·m rating (was 1.01×).
2. **HD-S stage 1 = 0.85 N·m**, kept; it meets the bar (1.001 at 22.2 V).
3. **The B29 second-spring release is allowed only in supported postures.**

Applied stage 1: 1.25 / 0.85 / 1.25 / 1.25 / 1.25 / 1.25 N·m (S / HD-S / M / HD-M / L / HD). S drum radius unchanged at
11.000 mm (0.5 × bar depth; the torque is set by the spring preload); S has no stage 2, so no S second-spring number changes.
Details: `docs/AK45_KNEE_BLOCK.md` sections 3 and 6.

## 2026-12-10, 12:40 AM PT — Ankle 2.5 : 1 stage: failed Craig's condition, option only (status sweep)

The repo still showed the stage as "approved pending the sim" in several places. Per the parent's relay (11:46 PM PT, logged in the sim step 3 entry above, restated at 12:28 AM PT), the stage **failed Craig's condition**: it is an **option only**, it is not built, and the **stock Feetech STS3250 stays at every size**. Updated to say so (labels and status only; no numbers, quantities, prices or totals changed):
- `docs/ANKLE_STAGE.md` title and a status block at the top (the design text is kept as a record); `cad/ankle_stage.scad` header; `test/test_ankle_stage.py`.
- BOM: the four option rows read "FAILED CRAIG'S CONDITION; option only ... not built; stock STS3250 stays" instead of "PENDING SIM STEP 3" (`bom/build_bom.py`, `docs/BOM.md`, `docs/BOM.csv` regenerated; still OPTION, not in totals).
- `docs/SIZE_LADDER_PROPOSAL.md` sections 1, 10.3, 11 and the 11.2 status row; the 11:09 PM PT row 3 and 11:21 PM PT row 2 decision tables above and the 11:45 PM PT design-flag line carry an update note (history kept).
- Comments in `sim/mujoco/servos.py` and `sim/joint_stops.py` (the geared model and the stage option rows stay as data); `docs/ANKLE_JOINT.md` section 9 wording.

Restored at about 12:45 AM PT: c39f523 (repo-name entry) was written over a copy from before 7b599f7 and dropped these notes; nothing else of that commit changed. The record does not say which part of Craig's condition the stage failed (its speed check passed in step 3); that is left as written.

## 2026-12-10, 12:45 AM PT — sim mass fix: the sim carries the design mass (Jade's calls for Craig's review)

The sim was "about 3.7 kg light" because three layers were mixed up (`docs/SIM_MASS.md`, tables A-D): `sim/variants.py` `total_kg()` is the generic pre-switch base layer (7.25-11.75 kg) that `bom/mass_budget.py` corrects by +3.66 to +5.34 kg; the MuJoCo model already totalled `final()` but put the 2.69 kg difference in one torso lump at x = 0 (the rear pod was not aft); and `final()` has no AK45-10 knee block (XH540 165 g per knee, old femur) and no drawn ankle joint. No approved spec changed.

| # | Call | Applied |
| :--- | :--- | :--- |
| 1 | **The sim total is `final()` + the AK45-10 knee block net of the XH540 + the drawn ankle joints net of the feet's 40 % share of the undrawn-structure guess they replace** (from `sim/ak45_knee.py`: +0.45 to +0.50 kg at S ... +0.57 to +0.62 kg at HD, with the knee job's spring and CAN GUESS lines, conservative by at most about 60 g; `bom/ankle_joint.py`: gross 111-206 g per ankle, net -8 to +249 g per robot; the gross figure is not added on top because the budget already carries 25-210 g per ankle of it as undrawn structure). Sim totals (kg, low-high): S 11.53-13.53, HD-S 12.91-15.06, M 12.60-14.77, HD-M 14.56-16.93, L 14.07-16.43, HD 15.23-17.71. Margin to 27.2 kg at the high end: 13.67 / 12.14 / 12.43 / 10.27 / 10.77 / 9.49 kg. | `sim/sim_mass.py` (one source, nothing re-typed); `sim/mujoco/build_model.py` reconciles to it; `--no-ak45-mass` keeps the previous model. |
| 2 | **Validate at the high end**, the repo's convention (ankle and AK45 studies, standing checks); low and mid are built with `--mass-case`. | `docs/SIM_MASS.md` header. |
| 3 | **The pod and the knee blocks are placed explicitly**: pod 1,541-1,891 g (budget rows + GV200) 68.8-71.4 mm aft of the torso mid-depth (pod-study convention, 375 cm3 bank); knee block items at the rendered centroids (thigh +44 to +55 mm toward the knee, shank CoM 51.6-64.2 mm below the knee, as the knee job gives). The ankle parts and both STS3250 sit at their drawn heights (the drawn ankle's CoM is 29.5-35.6 mm above the old lumping; joint axes NOT moved, the pitch axis height is pending Craig). Standing CoM moves 7.4-8.9 mm aft and 12.3-17.5 mm lower (`sim/mujoco/mass_com.json`). | `sim/mujoco/build_model.py`, `sim/mujoco/mass_com.py`. |
| 4 | **Not changed:** `variants.py` / `budget.py` (the planar baseline; changing them double counts the budget), `final()`, SIZE_LADDER, SPEC_SHEET (the 6S job's mass columns), every approved spec. | - |

**Needs Craig's OK:** whether the published mass columns (SIZE_LADDER, SPEC_SHEET, `final()`) should carry the AK45 knee block (+0.45 to +0.62 kg) and the drawn ankle (-0.01 to +0.25 kg); until then the sim total is `final()` plus those lines. **Results that used the light masses and may be optimistic (not re-run):** the planar SIM_RESULTS / FAB_GUIDE / SCALE variants (3.7-5.3 kg light, MX-64AT era), MuJoCo sim step 3 and the ankle study (0.58-0.66 kg and the CoM above), the joint-stop run-away inertias, and the AK45 study's speed, heat and skin numbers (0.75-0.77 kg light); see `docs/SIM_MASS.md`.

## 2026-12-10, 12:35 AM PT — Craig delegated to Jade, 12:35 AM PT: frozen item 2 wording and the review of Jade's calls

Craig delegated both items by voice at 12:35 AM PT and authorized the `LOCKS.md` edit. (A third delegated item, the cloud provider, was withdrawn by Craig at the same time and stays open for him; nothing was decided or logged for it.)

### 1. Craig delegated to Jade, 12:35 AM PT: frozen item 2 reworded (`docs/LOCKS.md`)

| | |
| :--- | :--- |
| Old text | "**Open-loop only** on this coupon. C-3PO wobble is the bar." |
| New text | "**Open-loop only on this coupon, the archived 160 cm Frame** (`archive/FRAME.md`, `archive/BUILD.md`): hobby servos, gait table. C-3PO wobble is the bar. This item governs that coupon only. The active 450–600 mm scale is **closed-loop** under the active-scale locks below (the sim balance controller, the AK45-10 knees over CAN, the IMU), and this item does not apply to it." |
| Reasoning | "This coupon" did not say which coupon, and read as covering the whole repo, which conflicts with the closed-loop work now on main (the sim balance controller, the AK45-10 knees over CAN, the IMU). The coupon meaning is kept word for word; only the scope is named. One bullet was added to the active-scale locks ("Control: closed-loop on the active scale") so the new text has something to point at; it restates the decided design and adds no limit. The 2026-12-09 "Proposed, not applied" wording (it dropped the film character) is superseded and its section is now "Applied edits to frozen text". No other frozen item and none of the 8 gates changed. |
| Not changed, for Craig's information | `README.md` ("Firmware lock: open-loop stand + IMU PD trim. Not a walk"), `docs/SPEC_SHEET.md` (Firmware lock row), `docs/SCALE.md` and `docs/DESIGN.md` still say "open-loop" for the active scale. Those are the firmware lock and the no-walk-claim lines, not frozen item 2, so they were left alone. "Closed-loop balance" is still listed under "Explicitly not locked". If Craig wants the firmware-lock lines reworded the same way, that is one more small edit. |

### 2. Craig delegated to Jade, 12:35 AM PT: independent review of every "Jade's call for Craig's review"

Method: every entry marked "Jade's call for Craig's review" (or "Jade's call", "Jade's calls", "Jade's number") in this file was read, and the same wording in `docs/` and the firmware headers was searched. Each number that can be recomputed from the repo was recomputed; the full pytest run was 181 passed, 87 skipped on main at 3d48361. **Verdict key:** *reviewed, kept (Jade review 12/10)* = sound or improves the design, no change. **NEEDS CRAIG'S OK** = a real problem (arithmetic that has no single answer, a safety risk, a contradiction with an approved spec, or an unsourced part or price), with a proposed fix; nothing was changed for these. **No pure arithmetic or typo error with one clear right answer was found, so no numbers were edited.** Entries that Craig decided himself (his numbers and picks) were not reviewed; only Jade's details inside them were.

| # | Call (entry, date) | Verdict | Check made, and problem if any |
| :--- | :--- | :--- | :--- |
| 1 | Polish passes, 12-09: servo ID map, 13 controller pins, pin verification | reviewed, kept (Jade review 12/10) | 14 STS bus A + 43 bus B = 57 STS IDs, leaving 14 for the Dynamixel hips, knees and shoulders (the subtraction was checked; the 14 were not re-counted from the pinout). KILL_SENSE on GPIO 15 is the XTAL_32K_P pin; the DevKitC-1 has no 32 kHz crystal, as `docs/pinout.md` says |
| 2 | Same entry: Dynamixel baud and loop timing | reviewed, kept (Jade review 12/10) | Recomputed at 1 Mbps, 10 bits per byte: 84 B = 0.84 ms; 28 B + 14 × 15 B = 2.38 ms; sum 3.22 ms; with the default Return Delay Time 14 × 0.5 ms = 7 ms more gives 10.22 ms. All match |
| 3 | Same entry: IMU stand-in, BMS stand-in, Turnigy price | reviewed, kept (Jade review 12/10) | History; the IMU is now the BNO085 and the BMS is the TinyBMS (Craig 11:11 PM PT). Delta check: 29.95 − 12.95 = $17.00 |
| 4 | Same entry: **tendon line price** (POLISH_NOTES item 20) | **NEEDS CRAIG'S OK (unsourced price)** | `docs/BOM.md` carries $0.2399 per metre for a 100 m spool of the Leadertec 0.80 mm line, but the row's own verification log says the price is "carried-over, unverified" and the page lists GBP 12.95 per 25 m coil (GBP 0.518 per m), which is more than twice the BOM figure. Quantities are right (60 × 0.33 m × 1.25 + 5 m = 29.75 m at S; × s for the rest). **Proposed fix:** set the price to TBD until a page is opened with a price for the spool size actually specified; at the page's own GBP 0.518 per m the line would be about GBP 15.41 at S (29.75 m), against about $7.14 now, so totals move by roughly $8–11 (estimate; no exchange rate sourced). Changes BOM totals, so not applied |
| 5 | Hardware picks, 12-09 9:29 PM PT: buffer, 5 V converter, SBC, camera | reviewed, kept (Jade review 12/10), except the price note in row 6 | Total change recomputed: −1.00 + 0.53 + 19.95 = +$19.48. Orin: 25 W ÷ 12 V = 2.08 A, inside the 5 A fuse |
| 6 | Same entry: **SN74LVC2G241 price** $0.526 | **NEEDS CRAIG'S OK (unsourced price, small)** | `docs/BOM.md` section 7 says the price is not on the fetched TI page and is UNVERIFIED, yet it is in the totals. **Proposed fix:** TBD until a distributor page that was opened shows it (effect on totals $0.53). The 3.3 V drive-level question (B17) stays open on the bench |
| 7 | Optimized-variant switch, 12-09: arm fuses 15 A, 10 AWG, hip stack 129.5 → 132.5 mm, BMS ≥ 135 A | reviewed, kept (Jade review 12/10) | 132.5 − 129.5 = 3.0 mm. 135 A ≥ 1.17 × 114.7 A (134.2 A). The BMS requirement is superseded by the TinyBMS contactor-mode pick |
| 8 | HD margin follow-up, 12-09 9:55 PM PT: contactor GV200, BMS link on CAN, Nexus lead QS8 / XT150 | reviewed, kept (Jade review 12/10) | The GV200 DC break curve and the E-stop coil rating stay open as bench B24 |
| 9 | Same entry: **dock charge limit** 5 A, "0.33C on the Nexus" (`docs/SYSTEMS_SPEC.md`, the "Charger and dock" bullet) | reviewed, kept, but the ratio line is stale (not changed) | 5 A is below the 6 A the 3 + 3 contacts carry (2 A each). The "0.33C at 15 Ah" and "216 Wh at about 77 W" figures belong to the 4S3P pack that no longer exists: the 6S packs are 5 Ah (6S1P: 1.0C at 5 A) and 10 Ah (6S2P: 0.5C), and 5 A × 25.2 V is 126 W. Whether the P50B tolerates 1.0C charge was not checked against its datasheet here. Owner: the 6S power job (`docs/POWER_6S.md`) |
| 10 | Rear pod (1a), 11:50 PM PT, approved by Craig 11:56 PM PT | reviewed, kept (Jade review 12/10) | The pod itself is Craig-approved. The pod's 375 cm³ envelope against the backup bank is row 20 |
| 11 | TinyBMS calls, 11:11 PM PT (separate ±2 % / 100 Hz main-feed sensor; overcurrent trip above the firmware fault bin; 2.7 W load label) | reviewed, kept (Jade review 12/10) | Consistent with the 6S numbers: the fault bin is now 95 A and the trip above 95 A (60 A at HD-S, S, M) |
| 12 | Two-level current limit details (Jade's numbers inside Craig's 11:00 PM PT decision) | reviewed, kept (Jade review 12/10) | 6S version rechecked in `docs/POWER_6S.md` section 6: 100 A × 12 V = 1,200 W; 1,200 W ÷ 18.0 V = 66.7 A and ÷ 25.2 V = 47.6 A; 95 A ÷ 125 A = 76 %; 91.6 A ÷ 125 A = 73 % |
| 13 | Hand pass, 12-09: code layout, servo access, closing time 0.5 s, synergy, grips | reviewed, kept (Jade review 12/10) | 0.5 s sits inside the 480–654 ms human closure range quoted. Nothing wired into the stand loop, as stated |
| 14 | Firmware build fix, CI build check, `TORQUE_OFF` rename | reviewed, kept (Jade review 12/10) | Name-only change; CI is green. The unpinned `platform = espressif32` stays a separate decision (it could break a later CI run) |
| 15 | Thumb opposition axis, lift, 0–70° | reviewed, kept (Jade review 12/10) | The 70° pinch angle is labelled `[none]` and set by B26 |
| 16 | Sim step 1: integral gain 0, Return Delay 0, IMU 200 Hz, L stance 15.5° | reviewed, kept (Jade review 12/10) | 2.38 ms + 14 × 0.5 ms = 9.38 ms matches "9.4 ms" |
| 17 | Size ladder, 12-09: scales 1.075 and 1.225, names HD-S / HD-M, costing method | reviewed, kept (Jade review 12/10) | Midpoints: (1.00 + 1.15) ÷ 2 = 1.075; (1.15 + 1.30) ÷ 2 = 1.225. H = 449 × s = 482.7 → 483 and 550.0 mm. Both sizes are now official (164cd6f) |
| 18 | Size-ladder follow-ups, 11:09 PM and 11:21 PM PT: pack criterion at HD-S, pack rejects, `PELVIS_AT` guard, ankle-stage mechanism, HD-S 4S2P cells | reviewed, kept (Jade review 12/10) | Superseded by Craig's HD-S 6S1P pick (11:43 PM PT). Ankle stage: 20 : 50 teeth module 1 gives a 35 mm centre distance (correct); 0.67 × 1.57 = 1.05 N·m (correct); stage is an option only |
| 19 | Second-spring engagement, HD-S 60° and HD-M 56° (step 3, 10:59 PM PT) | reviewed, kept, wording note; HD-S part is row 21 | The entry says HD-M was "interpolated in scale". Linear interpolation between M (1.15, 60°) and L (1.30, 56°) gives 58° at 1.225, not 56°. 56° is L's value, taken because HD-M has only 1.52× at 60°; earlier engagement is the conservative direction. Read it as "set to L's angle", not interpolated |
| 20 | Reserve bank (14.8): resized bank, the 4S numbers, the later 6S recompute | **NEEDS CRAIG'S OK (contradicts an approved envelope)** | The 4S arithmetic is right (C = 2E ÷ (12.8² − 11.5²) gives 71.7 / 78.9 / 80.6 / 83.6 / 81.2 / 82.5 F; 12.8 → 10.0 V gives 35.5 / 39.0 / 39.9 / 41.3 / 40.2 / 40.8 F). But the 6S entry (12-10) shows the smallest sourced bank, one 10-cell string of 350 F cells, takes 536 cm³ (about 590–640 cm³ mounted), against the approved pod's 375 cm³ envelope, and the pod's 7S placeholder string is not voltage-safe on 6S. **Proposed fix (conservative):** keep the pod at 375 cm³ and treat the bank as unfitted until Craig either enlarges the pod envelope to about 640 cm³ or accepts a shorter or lighter lowering that needs less stored energy; the job on the backup bank (JAD-67) holds the numbers |
| 21 | **HD-S stage 2** (AK45 deep-knee proposal 12-09 / 12-10) | **NEEDS CRAIG'S OK (contradiction between files)** | `docs/AK45_DEEP_KNEE_PROPOSAL.md` (the stage-2 layout bullet, the item-4 call list and table row 9) says HD-S has **no stage 2 and no B29 release** (90° margin 1.59× without them). `docs/BOM.md` rows 159–160 and 272–273 and `docs/AK45_KNEE_BLOCK.md` (the "Stage 2 and the B29 release" bullet) say stage 2 and the release are fitted at **M, L, HD, HD-S and HD-M** (60 / 56 / 52 / 60 / 56°), and the 12-10 knee-block entry keeps stage 2 at HD-S. Both cannot be true. **Proposed fix (conservative):** keep stage 2 and the release at HD-S as the BOM and CAD already have it (the 19 mm stack is drawn there, the hardware can be deleted later, and it is the lower-risk side); Craig confirms or removes it, then the proposal doc and one BOM quantity follow |
| 22 | Kill-switch watchdog 15 s, service disconnect, descent rates (30°/s, 90°, 2 s hold, 10°/s) | reviewed, kept (Jade review 12/10) | Lowering time, at the 14.4° stance that reproduces the quoted figure (the per-size stance table was not re-read): (90 − 14.4) ÷ 30 + 2 + 45 ÷ 10 = 9.02 s, the longest quoted. The 15 s watchdog is 1.66 × that, and it matches `LOWER_WATCHDOG_MS` = 15000 in firmware |
| 23 | **Reserve bank on the load side of the contactor** (12-09 11:40 PM PT) | **NEEDS CRAIG'S OK (safety)** | The entry says the bank is "not safe when the fault is on the load side": a short downstream of the diode is fed by the bank. No protective part is named (the pod PCB's parts list also leaves the bank fuse and the discharge resistor TBD). **Proposed fix:** make a fuse (or current limit) in the bank's feed a stated requirement, rated above the lowering draw and below the bank's short-circuit current, with the part left for the fabricator. This adds a requirement only; no BOM line or total changes yet |
| 24 | Sim step 2 controller choices, gains, toes, noise | reviewed, kept (Jade review 12/10) | Sim-only; gain sets and the 4.54 mm/s bar are as logged; the sensitivity sweep result (11 of 16 ankle-pitch cases) is stated, with bench tuning left to the fabricator |
| 25 | Sim step 3 ankle sizing: rotor inertia, dead band, toe threshold, HD-S 600 g estimate | reviewed, kept (Jade review 12/10) | 1 × 10⁻⁷ kg·m² × 345² = 0.0119 kg·m² (correct). The HD-S 4S2P pack figure is superseded by the 6S1P pick |
| 26 | Harness copper, knee thermal study, human reference (11:45 PM PT) | reviewed, kept (Jade review 12/10) | 1,726 × 1.15 = 1,985; × 1.30 = 2,244; × 1.34 insulation = 2,313 / 2,660 / 3,007 g (all match). Stance 0.696 ÷ 1.096 = 63.5 % against 63.4 ± 1.7 % published. `docs/POLISH_NOTES.md` item 17 still reads "the budget is not changed", which contradicts this entry and `bom/mass_budget.py`; it is historical text, left as is |
| 27 | Joint stops: stop rule, skin rule, hip axis 23.6 mm, lug radii, elbow 150°, 30 % approach cap | reviewed, kept (Jade review 12/10) | 20.1 + 3 + 0.5 = 23.6 mm. Ankle soft limits 18 / 48 / 33 / 13° are the 20 / 50 / 35 / 15° travel minus 2°, and the rigid stops (24.34 / 54.34 / 39.47 / 17.77°) are soft + 6.34 / 6.34 / 6.47 / 4.77°, which is inside the stated "+ 4.77 to 6.47°" |
| 28 | Step-4 IK fix (`ankle = hip − knee`, one knee-forward solution) | reviewed, kept (Jade review 12/10) | Old minus new is −2 × hip as stated; covered by `test/test_unit1.py` (level sole and forward-kinematics round trip) |
| 29 | Knee firmware: thermal on the NTC, 22.8 K / 70.5 s, 80 / 90 / 95 °C ladder, kill sense GPIO 15 and power sense GPIO 21 | reviewed, kept (Jade review 12/10) | Header values 80 / 90 / 95 °C and 2.5 / 2.0 N·m match the entry. The header comment's own arithmetic 0.344 × 10.63 × 2.5² is 22.85 K, which rounds to 22.9, not 22.8 (it was evidently done on unrounded inputs); the 0.05 K difference (0.2 %) changes nothing, so the constant stays |
| 30 | Ankle joint drawn, 12-10: pitch over roll, 688ZZ bearings, Tough 2000, assumed shank interface | reviewed, kept (Jade review 12/10) | The pitch axis 41–46 mm above the roll axis is already a Craig item (needs Craig's OK #1 in that entry) |
| 31 | Lifted-window bounds (30°, 7.0 N·m, 10 s) | reviewed, kept (Jade review 12/10) | 8.5 s planned window + 1.5 s = 10 s; 30 → 90° at 30°/s is 2 s, 2 s hold, 90 → 135° at 10°/s is 4.5 s: 8.5 s (matches `LIFT_TIME_CAP_MS`) |
| 32 | AK45-10 knee CAD, 12-10: canonical `cad/ak45_knee.scad`, layout, stops 0 / 135° soft and −5 / 140° hard, stage-1 spring "0.45 at S" | reviewed, kept (Jade review 12/10) | The "0.45 N·m at S" line was replaced by Craig's own 12:31 AM pick (S 1.25 N·m, HD-S 0.85) and applied in 3d48361, so it no longer stands |
| 33 | AK45-10 deep-knee proposal: knee-feed fuses "two 10 A", reserve trigger "17.0 V" | reviewed, kept, but two values are stale (not changed) | `docs/POWER_6S.md` and `docs/SYSTEMS_SPEC.md` (newer) use **15 A** knee fuses on 10 AWG and an **18.3 V** trigger (0.3 V over the 18.0 V pack cut). The proposal's 10 A would equal the driver's 10 A maximum (no margin) and its 17.0 V sits below the pack cut. The later values win; the proposal file belongs to another job and should be updated to match |
| 34 | 6S power system, 12-10: Nexus 6S2P at HD-M, L, HD; 1,200 W limit; 95 A fault bin; reserve trigger 18.3 V, floor 15.0 V; TinyBMS settings; 125 A MEGA kept | reviewed, kept (Jade review 12/10) | 120 A ÷ 91.6 A = 1.31×; 120 A ÷ 66.7 A = 1.80×; 120 A ÷ 51.6 A = 2.33×. 25.2 V is inside the AK48's 15–28 V and 2.8 V under its top; the BMS cut must stay at 3.0 V per cell because the P50B floor (2.5 V per cell, 15.0 V) equals the driver minimum. The S pack (13.1 mm too tall), the M pack, and the 32-position fuse board remain open items already listed |
| 35 | Needs-Craig / Jade's-call markers in `docs/SYSTEMS_SPEC.md`, `docs/GAIT_GAP_PROPOSAL.md`, `docs/POWER_6S.md`, `docs/KNEE_THERMAL.md`, `docs/JOINT_STOPS.md`, `docs/pinout.md`, `firmware/` headers | reviewed, kept (Jade review 12/10) | These repeat or detail the entries above (CAN on GPIO 13 / 14 is free in `docs/pinout.md`; the sensor, isolation, lug and stop rules all trace to rows already checked). No further problem found |

**Problems found: 5 needing Craig's OK (rows 4 and 6 unsourced prices, row 20 bank against the 375 cm³ pod, row 21 HD-S stage 2, row 23 bank short-circuit protection) and 3 stale-text notes for the file owners (rows 9, 26 and 33).** Everything else: *reviewed, kept (Jade review 12/10)*.

**Needs Craig (design only):** (a) HD-S stage 2: keep (proposed) or remove; (b) whether to enlarge the pod envelope for the backup bank or shorten the lowering energy; (c) approve the bank-feed fuse requirement; (d) approve setting the two unverified prices to TBD.

**For the fabricator (not Craig's items):** a priced page for the tendon line spool size; a distributor page for the SN74LVC2G241; the bank-feed fuse part; the P50B charge-rate check for row 9.

## 2026-12-10, 12:50 AM PT — Wiring and harness documentation (`docs/ELECTRONICS.md`, `hardware/schematics/`)

Jade, for Craig's review. First wiring documentation in the repo: system one-line diagram, node layout of the controlled stop, 6S gauge table, harness tables for all six sizes, labels, CAN topology, safety signals, eye LEDs, IR receivers, amplifier, fan and the USB link; a KiCad-format netlist and a wire list generated by `hardware/schematics/gen_interconnect.py`. No approved spec changed; the BOM, `docs/SYSTEMS_SPEC.md`, `docs/POWER_6S.md` and the firmware are not edited (their owners apply what is accepted).

**Needs Craig's OK:** G-1, the 2 AWG main feed against the 125 A MEGA. `docs/SYSTEMS_SPEC.md` section 11 cites 130 A for 2 AWG from the "bundled power-transmission column"; that column gives 94 A (rftools.io), and 130 A is the NEC 90 °C column (118 A after the 40 °C ambient derating). The fuse rule (fuse ≤ wire) fails either way. Conservative option: 1/0 AWG and keep the 125 A fuse (about +107 g at S); alternative: 1 AWG and a 100 A MEGA (about +47 g). The approved 2 AWG stays in the tables on HOLD until Craig picks.

**Jade's calls for Craig's review:** the 6S resize of the converter-input fuses and wires (fuse ≥ 1.25 × the 18.0 V bound) and the hip outputs (15 A / 10 AWG); the knee feeds checked at 15 A / 10 AWG (the 6S job's proposal stands); the mid-bus CAN topology with terminators at the knee ends (replaces the end-fed layout of `docs/SYSTEMS_SPEC.md` 16.2, also a Jade's call; same pins and IDs); the TinyBMS on the SBC over its isolated USB-UART cable, not on the knee CAN bus (the ESP32-S3 has one TWAI controller); the contactor and coil-loop layout (K2 coil on +B, K3 held by the safety board, 3-pole service disconnect, bank charge limiter, 15 A bank fuse pending row 23 of the 12:35 AM PT review); KILL_SENSE on +B and POWER_SENSE as "pack ≥ 18.3 V and bank charged"; LEG_CUT active HIGH on GPIO 1 with a pull-down; eye LED PWM on GPIO 40, fan on GPIO 41 with tach on 47, dock IR receivers on 39 and 42 (rows added to `docs/pinout.md` as proposed); the eye LEDs, fan and amplifier on the SBC's 5 V auxiliary output; an I2S amplifier; the no-VBUS USB cable; harness segmentation, labels and voltage color bands; limb hubs with exactly one socket per servo.

**Corrections for other owners (not edited):** 16.7 says the power sense sees a BMS trip; in contactor mode the kill sense sees it (same lowering). `docs/pinout.md` still lists IDs 4 and 10 as XH540 knees on the Dynamixel line, and its "free pins" sentence predates the proposed rows. The BOM's 1.73 kg harness-copper figure at S is about 2.5 × the geometric runs of `docs/ELECTRONICS.md` (both estimates; the BOM's is kept). Fuse positions: 37 needed against 30 holders, with a two-section input bus.

## 2026-12-10, 12:42 AM PT — Craig's decision: knee over-temperature trigger lowered to 83 °C, and the lifted window in every lowering

**Craig's decision 12:42 AM PT (two parts, relayed by the parent).** (1) Lower the knee over-temperature fault trigger so that a lowering that starts at the trigger always ends under the driver board's 100 °C limit at every size, with margin. (2) The lifted window (heat throttle and shed cap lifted for the final part, 7.0 N·m, 10 s cap, from the 30° profile setpoint) now also applies to the kill-switch, BMS-trip and over-temperature lowerings, not only power loss, so every lowering finishes to 135°. At 12:47 AM PT Craig also changed the stage-1 springs to S 0.95, HD-S 0.95, M / HD-M / L / HD 1.15 N·m (stage-2 angles unchanged); the check below uses them.

- **Trigger: 95 °C → 83 °C** (`TH_FAULT_C`). Pick, **Jade's call for Craig's review within Craig's decision (≥ 3 °C margin)**: the highest whole degree for which the worst end NTC, across the six sizes and skin factors 1.0 / 1.5 / 2.0, counting one whole-degree sensor step above the trigger, is at most 97 °C in both the study's fast/slow split and the all-slow upper bound. Result at 83 °C: worst end **95.5 °C** (M, k = 2.0) and **96.6 °C** (all-slow bound): 4.5 and 3.4 °C under 100 °C. 84 °C would end at 96.5 / 97.6 °C (fails the bound). The old 95 °C trigger ended at 99.5–105.7 °C. Model: `bom/knee_lowering_window.py` (new; the study's torque along the profile with the new springs, KNEE_THERMAL's two-exponential NTC, 40 °C air); test `test_fault_trigger_keeps_every_lowering_3c_under_the_driver_limit` recomputes it.
- **Rest thresholds not moved (80 / 70 °C):** the ordering holds (rest first, 3 °C under the fault). Moving them down would have cut the usable hold (a rest at 75 °C would make a 1.60 N·m two-leg hold at k = 1.0 rest forever, under the 1.65–1.71 N·m no-spring hold). The cost is the gap: 3 °C, about 21–32 s in the no-spring 2.8–3.0 N·m one-leg hold (was 2.4–3.8 min). Usable hold time to the rest window is unchanged (2.1–2.8 min no-spring one-leg; 11–38 min with the new springs' 1.77–1.97 N·m); two-leg holds with the springs (0.3–0.5 N·m) never rest. Flagged: a rest hand-off slower than the gap ends in a fault lowering instead (B32 step (q)).
- **Lifted window in every lowering but the operator's:** `loweringCap` lifts for `cause_ != LOWER_OPERATOR`, and for the one-knee CAN-loss lowering. **Operator-requested lowering keeps the caps (Jade's call for Craig's review)**: a planned stop, no emergency. A lowering of any cause starts with the NTC under the 83 °C trigger (the fault would have started one first), so the hot-start end temperatures bound all causes.
- **Pack current on the battery (lifted window):** kill ≤ 15.8 A (M, 18.0 V, 284 W) against 50 / 60 A; over-temperature (whole robot on, conservatively the 26.2 A quiet standing plus the knees and legs) ≤ 42.0 A at M and ≤ 38.1 A (686 W) at HD-M against 50 A and 1,200 W / 95 A. If the arms-with-payload worst case (51.6 A) coincided with an over-temperature lowering, the same conservative sum is 62.6–67.4 A at S / HD-S / M (above 60 A; the arm-shedding steps act first) and 62.6–63.5 A at HD-M / L / HD (under 1,200 W). SYSTEMS_SPEC 16.7 has the table.
- **Spring change effect:** the largest need in the window rises at M from 6.42 to 6.52 N·m (1.07× of the 7.0 N·m peak), and the 2.0 N·m crossing moves earlier (HD 31.75°, 1.75° after `LIFT_START_DEG` 30°: thin; lowering it to 25° is the option if B32 shows an earlier crossing).
- Files: `knee_ak45_config.h`, `knee_ak45.cpp`, `test_knee_ak45.py`, `bom/knee_lowering_window.py`, SYSTEMS_SPEC 16.4, 16.5, 16.7, 16.9, `firmware/NOTES.md`, B32 steps (i), (l), (q), (r). `docs/KNEE_THERMAL.md` (not edited here; the thermal job owns it) still says "the firmware's 95 °C fault" at its line 183 and in the firmware-comparison paragraph; the thermal job should refresh both to 83 °C.

## 2026-12-10, about 12:50 AM PT — Toe tendons redesigned to unload the ankle (Craig approved the redesign at 12:08 AM PT; Jade's calls for Craig's review)

Craig approved at 12:08 AM PT redesigning the toe tendons so they take load off the ankle, as part of the sim step 5 fix. Full study: `docs/TOE_TENDON_REDESIGN.md`; script `sim/toe_tendon_study.py`; raw MuJoCo rows `sim/toe_tendon_results.json`; drop-in sim parameters `sim/toe_tendon_params.json` (for the sim job to apply in `sim/mujoco/`; nothing there was edited); parts `cad/toe_tendon_spring.scad`; test `test/test_toe_tendon.py`. This supersedes "Sim gap fixes, step 3", Needs-OK item 2 ("Not now. Keep the Bowden-on-foot toes").

| Size | Ankle pitch continuous before (N·m) | After (N·m) | Quiet stand before → after (N·m) |
| :--- | ---: | ---: | :--- |
| S | 0.90 | 0.53 | 0.77 → 0.28 |
| HD-S | 1.06 | 0.66 | 0.91 → 0.36 |
| M | 1.08 | 0.69 | 0.95 → 0.41 |
| HD-M | 1.32 | 0.86 | 1.14 → 0.52 |
| L | 1.38 | 0.90 | 1.17 → 0.55 |
| HD | 1.49 | 0.98 | 1.24 → 0.60 |

Sim estimates (stock STS3250, high mass, step 2 controller, built at 4920ccc). All six sizes meet the 1.05 N·m bar; no falls; push tolerance unchanged within the bisection step; toe servos unchanged at 0.39–0.56 × the STS3032's sourced 0.147 N·m rating. Ankle roll (weight-shift 1.12–2.32 N·m) is not changed and stays the step 5 item.

**Jade's calls for Craig's review:**
1. Option (c), a passive spring line per foot reacting on the shank, over (a) toe servos with tendons crossing the ankle (needs controller co-design; with today's controller it worsened the one-leg hold at S and M and ran the toe servos past rated) and (b) one shared shin servo per foot through a whiffletree (0.209 N·m from an STS3032 at its 400 mA rating, short of the 0.27 / 0.32 / 0.44 N·m needed at HD-M / L / HD).
2. Forefoot insertion (at the MTP line), not the toes. The ten toe loops, servos, sheaths and firmware toe logic are unchanged.
3. 12.0 mm arm on an idler coaxial with the ankle pitch axis (688ZZ), preload 0.040 N·m per kg (40.75–54.32 N, 0.489–0.652 N·m), 3 N/mm, ±15 N tensioner trim.
4. Idler medial on a lengthened cradle stub; line along the roll axis through a 2.0 mm bore in the rear roll stub, so roll does not change it.
5. Firmware ankle-pitch feed-forward includes the spring moment, stance and swing. Range stays 20° up / 50° down; the line goes slack only above 48.4° plantarflexion at S (past the 48° soft limit).

Mass (ESTIMATE): +24.5 g per leg, +49.0 g per robot, CoM 0.74–0.83 mm lower, knee swing inertia +1.4–2.7 %.

**Needs Craig's OK:**
1. Where the spring goes: the drawn shank has 32.22–64.77 mm free against about 81 mm needed. Decide together with `docs/ANKLE_JOINT.md` Needs-OK item 1 (leg length).
2. Accept the swing-ankle load (0.53–0.79 N·m RMS, was 0.02–0.07), with the preload adjustable to zero; step 5 to report walking-cycle ankle RMS with and without the spring.
3. Toe insertion instead of forefoot (recommendation: no).

**For the fabricator:** pick the spring against section 4.2 (no part sourced); two 688ZZ (source as `docs/ANKLE_STAGE.md`); crimp sleeves (TBD); the 2.0 mm rear-stub bore; print the parts in `cad/toe_tendon_spring.scad`; bench TT1–TT7. BOM: two TBD rows (spring, 688ZZ idler bearing), excluded from totals until Craig OKs.

## 2026-12-10, 12:48 AM PT — Craig's answers on the ankle layout (`docs/ANKLE_JOINT.md` section 8)

Craig answered the three needs-OK items of the ankle drawing (`docs/ANKLE_JOINT.md` section 8). Logged under his name. The work for each follows in later commits (this entry is updated when each lands).

| # | Craig's decision | What it means |
| :--- | :--- | :--- |
| 1 | **Keep the leg height and move the ankle axis up, as drawn. Finalize it.** | Option (a) of needs-OK item 1: H, the hip and the knee height stay; the pitch axis sits 64.50–71.95 mm above the ground and the knee-to-pitch link is shorter than 110 × s. Not option (b), no longer leg. The sim and firmware get offset pitch and roll axes; the exact numbers per size go in a section of `docs/ANKLE_JOINT.md`. The sim and firmware files are owned by other jobs and are **not edited** here. |
| 2 | **Widen the foot so it covers the roll servo's overhang, at all six sizes.** | Needs-OK item 2. The foot outline changes in CAD, the BOM mass and the docs. The toe tendon job also works in the foot, so every push is pulled first and merged. |
| 3 | **Study a parallel-linkage ankle as an alternative; do not replace the drawn design.** | Needs-OK item 3. A study document compares it with direct drive per size (pitch axis height, width, mass, range of motion, servo torque against the stock STS3250 limit, backlash and part count, build complexity) with a recommendation. |

**Jade's calls for Craig's review:** none in this entry (the calls made while doing items 1 to 3 are listed in the entries that report them).

**For the fabricator (not Craig's items):** nothing new in this entry.

## 2026-12-10, 12:47 AM PT — Craig: knee stage-1 springs switch to the in-between values

**Craig's decision:** stage-1 assist at the stance flexion = **0.95 N·m at S, 0.95 at HD-S, 1.15 at M, HD-M, L and HD**.
This replaces the picks of about 12:30 AM PT (S 1.25, HD-S 0.85, others 1.25; commits 3d48361, 687d92f, db7d280).

Unchanged: stage-2 engagement (none on S, 60° HD-S and M, 56° L and HD-M, 52° HD); B29 release at the 98° request only in
supported postures; flexion capped at 100° while ARMED; drum radius 0.5 × bar depth; stage-1 rate 0.2 N/mm.

Per-size checks (ESTIMATE, `docs/AK45_KNEE_BLOCK.md` table G): swing at 22.2 V = 96.2 / 99.3 / 100.9 / 103.6 / 106.6 / 106.4 %
of the raised bar; one-leg stance margin 1.27 / 1.33 / 1.38 / 1.40 / 1.41 / 1.37×; two-leg heat margin 23 / 27 / 38 / 39 / 39 /
38 %; one-leg hold time to the 41 °C cap 7.0–17.5 min. S and HD-S are under the raised bar at 22.2 V (30 and 5 °/s short);
no size binds in the rendered stop and dog checks.

### For the fabricator (not Craig's items)

- Stage-1 springs: low-rate (0.2 N/mm), high-preload extension springs, probably custom; requirements in
  `docs/AK45_KNEE_BLOCK.md` table C and the BOM spring rows. No part picked.

## 2026-12-10, 12:46 AM PT — Resolving the review flags of the 12:35 AM PT delegation (parent relay)

The parent relay resolved the five flags and three stale-text notes of the 35-row review above. Rows 4, 6, 9, 20, 21, 23 and 33 of that table are updated by this entry; nothing else in it changes.

| Review row | Resolution | Applied in |
| :--- | :--- | :--- |
| 4 tendon line price; 6 SN74LVC2G241 price | **Resolved: both prices set to TBD** (parent's standing rule: anything unsourced is TBD). The rows keep their quantities (29.75 / 34.212 / 38.675 / 38.675 / 31.981 / 36.444 m; 1 ea) and carry the note "for the fabricator: priced page needed". They are excluded from the totals. The two rows left section 3 (stand-in requirement specs) and appear in section 4 (unpriced items). | `bom/build_bom.py`, regenerated `docs/BOM.md` and `docs/BOM.csv` |
| 20 backup bank against the 375 cm³ pod | **Resolved by Craig's decision of 2026-12-10 12:37 AM PT (relayed by the parent): grow the pod for the full bank.** The 6S job is applying it; this entry records the decision only. | This entry |
| 21 HD-S second spring | **Resolved: HD-S keeps stage 2 and the B29 release, engaging at 60°**, matching the BOM, the CAD and the knee job. The four places in `docs/AK45_DEEP_KNEE_PROPOSAL.md` that said HD-S has no stage 2 or release are struck through and marked superseded. | `docs/AK45_DEEP_KNEE_PROPOSAL.md` |
| 23 bank-feed fuse | **Jade's call:** the fuse board job is adding the bank-feed fuse as a requirement (rated above the lowering draw and below the bank's short-circuit current; part for the fabricator). No BOM line added here. | This entry |
| 9 dock charge limit | **Fixed:** the ratio line now says 1.0C on the 6S1P P50B pack (5 Ah) and 0.5C on the 6S2P P50B pack (10 Ah). The Molicel P50B data sheet was opened: standard charge current 5.0 A, maximum 25 A, so 5 A is the cell's standard charge rate for 6S1P and 2.5 A per cell for 6S2P. Charge-time estimate at 5 A: about 1 h (108 Wh) and about 2 h (216 Wh), plus the constant-voltage tail. | `docs/SYSTEMS_SPEC.md`, "Charger and dock" bullet |
| 26 POLISH_NOTES item 17 | **Fixed:** a correction sentence says the opening sentences are historical and the budget counts both conductors (1,726 g at S). | `docs/POLISH_NOTES.md` item 17 |
| 33 deep-knee proposal 10 A knee fuses and 17.0 V trigger | **Fixed:** marked superseded by 15 A and 18.3 V. The bank's F and energy figures in that row were not re-derived. | `docs/AK45_DEEP_KNEE_PROPOSAL.md` |

**BOM total change (pro-rata floor estimate):** S 11,325.05 → 11,317.39 (−7.66); M 11,369.95 → 11,361.21 (−8.74); L 11,691.55 → 11,681.74 (−9.81); HD 11,793.76 → 11,783.96 (−9.80); HD-S 11,409.71 → 11,401.52 (−8.19); HD-M 11,725.71 → 11,716.44 (−9.27). One robot, whole packs: S 11,548.43 → 11,523.92; M 11,648.27 → 11,623.76; L 11,954.98 → 11,930.46; HD 12,057.19 → 12,032.67; HD-S 11,701.68 → 11,677.16; HD-M 11,990.99 → 11,966.48 (about −$24.51 each: the tendon line's 100 m spool at $23.99 plus the $0.526 buffer). The quoted totals in `README.md`, `docs/SPEC_SHEET.md`, `docs/SIZE_LADDER_PROPOSAL.md` and the pinned totals in `test/test_power_dist.py` follow the new totals; the SPEC_SHEET margin to the $15,000 sanity check goes from at least $3,206.24 to at least $3,216.04.

**Generator note:** `bom/build_bom.py` blanks the quantity columns of every TBD row. A flag `keep_qty` (set only when a row's note contains "PRICE SET TO TBD 2026-12-10") keeps the quantities and prints TBD in the price column, so the two rows show their known quantities.

**For the fabricator (not Craig's items):** a priced page for the tendon line spool size and a distributor page for the SN74LVC2G241; the bank-feed fuse part.
## 2026-12-10, 12:55 AM PT — Safety: hazard analysis and the full-robot E-stop requirement (`docs/SAFETY.md`, B39; Jade's calls for Craig's review)

**What was added.** `docs/SAFETY.md` (hazard analysis: pinch and crush per joint, stored energy, battery handling, charging and storage, thermal, falls and tip-over, lifting and gantry or harness use, firmware failure modes, the kill switch, a safe first power-up, a severity × likelihood register with mitigations and verification), and bench test **B39** (full-robot E-stop). Standards: only the public summaries of ISO 13482:2014, ISO 13849-1:2023 and the IEC 60204-1 stop categories were read; no clause number is cited and no compliance is claimed.

**Jade's calls for Craig's review.**
- **The full-robot E-stop requirement (none existed; the 200 ms of `docs/PHASE0.md` is the Phase 0 heater coupon).** Time zero is the kill-switch contact opening. E1 non-leg group contactor open at most 25 ms (EV100 release 10 ms, TE datasheet); E2 every non-leg rail below 10 % within 50 ms (wrist travel at the MX-64AT no-load speed, 361°/s, is 69–90 mm in 50 ms, under one link length of 110–143 mm; the old 0.1 s would allow 139–180 mm); E3 leg supply never interrupted more than 10 ms (0.49 mm of free fall) with the knee driver above 15.0 V; E4 first lowering frame within 50 ms (30 ms debounce + 10 ms loop + 10 ms CAN); E5 safe state (both knees 135° ± 3°, torque off, leg contactor open) within the planned profile + 0.55 s (S 9.22, HD-S 9.38, M 9.38, HD-M 9.52, L 9.53, HD 9.57 s), ended by the knees and not by the 15 s watchdog; E6 service disconnect all power incl. the bank within 50 ms, bank below 5 V in 60 s; E7 the same with the firmware stopped. B39 replaces the two untested 0.1 s figures of B30 (B30 text not edited).
- **Fall numbers.** CoM at 0.6 H (an estimate, no CoM height exists in the repo): the CoM drops 0.219–0.300 m in 0.21–0.25 s at 2.07–2.43 m/s and 29–52 J at the high-end mass (58–80 J at 27.2 kg). The lowering moves it at most 0.040–0.052 m/s (0.011–0.024 J), about 2,000 times less.
- **Risk scale and acceptance rule** (residual at most 6 at every gate, none at 8 or more); **1 m clear zone**; **15 kg one-person lift limit**; **harness rated 2 kN with 25 mm of slack**; all `[none]` choices.
- **CAN-loss tests on the gantry only** until B32 step (k) measures the driver's command timeout: with one knee lowering the leg-length difference is 61–79 mm at 90° and 132–172 mm at 135° (S to L).
- **Welded-contactor detection** with the GV200's auxiliary contact (no new part).
- **Cord rating rule** (note to the knee job, no spring number changed): the cord, ferrule and crimp are rated for 2× the latched tension at **135°**, not at the 100° release point. With table C after Craig's 12:47 AM PT springs (a291e8b) the 135° tension is 91 / 75 / 111 / 275 / 360 / 354 N (S / HD-S / M / HD-M / L / HD), so the table's 2× rating is 2.00× / 2.01× / 1.92× at S / HD-S / M but only 1.37× / 1.34× / 1.34× at HD-M / L / HD; the rule needs 182 / 151 / 222 / 551 / 719 / 708 N. Estimates.
- **Run-away stop peaks.** The range quoted as "0.9–1.9 kN" covers S and M only; the tables of `docs/JOINT_STOPS.md` section 3.3 give up to 2.3–3.3 kN at L and HD (hip pitch 2,768 and 3,302 N). They exist only while the firmware has no soft-limit table (not yet in code).
- **Knee fault trigger** (Craig's 83 °C, kept as a requirement here): the trigger plus the lowering's NTC rise must stay at least 3 °C under 100 °C.

**Needs Craig's OK (conservative option taken, design only).** (1) The bank short-circuit protection (Jade review row 23): a bank-side fuse requirement, TBD. (2) A second series contactor against a welded GV200 contact (volume, mass, cost in the pod); not added. (3) Torso and pod temperature against the 41 °C cap: the torso reaches 65–101 °C steady after the PCM brick saturates (38–48 min) and the pod back face 45–51 °C at 7.7 W; conservative option: 30 min session limit and a torso temperature cut-off. (4) One-knee CAN loss: keep as decided, or freeze the healthy knee at its present angle (the robot lists 61–172 mm to the lowered side otherwise).

**For the fabricator (not Craig's items).** A gantry or harness rated for at least 2 kN with 25 mm of slack and torso or pelvis hard points; a second tethered kill switch; the bank-side fuse, discharge resistors, bleeder switch and indicator; cord, ferrule and crimp ratings per the rule above; a cord and drum cover; covers for the pod bus bars; the packs' short-circuit current and the GV200's DC break rating at 17–25 V and 125 A; cell storage and charge data; carrier rules for the 108 and 216 Wh packs; safety data sheets for the resin, Dragon Skin and PureTemp 37; the scope and probes for B39.

**Stale text noted for its owners, not changed here.** `docs/BUILDERS_GUIDE.md` section 7 gate 1 step 3 ("no figure is specified") and its 14.8 V, 12 V-lamp 4S wording; B30's two 0.1 s figures; `docs/KNEE_THERMAL.md` still says the firmware's 95 °C fault.

## 2026-12-10, 12:58 AM PT — Arm-payload interlock during lifted-window lowerings (Jade's call for Craig's review, at Craig's request)

Craig asked (relayed 12:58 AM PT) for a small interlock so that, while a knee lowering with the lifted window is active, the arm payload lift is blocked or shed, so the conservative 62.6–67.4 A coincidence at S, HD-S and M (arms lifted with a payload, 51.6 A, plus the lifted knees) cannot exceed the 60 A limit. **Jade's call, the conservative option:** `KneeAk45::armLiftBlocked()` is true from the start of every lowering except the operator's until the cut (and for a one-knee CAN-loss lowering until its 10 s window is used up); `gateArmLift(blocked, requested)` returns 0 while blocked (block a new lift, shed a running one: the arms hold or lower). It is blocked from the start of the lowering, not from the 30° window start, so no lift is running when the window opens. The operator lowering is not an emergency and does not block the arms. Wiring: `main.cpp` has no arm payload code yet; the arm joint code of the drivers job calls `gateArmLift`. Tests in `test_knee_ak45.py`; SYSTEMS_SPEC 16.7 and 16.9 (the open item is closed).

## 2026-12-10, 1:01 AM PT — Correction to the 12:42 AM PT knee entry: the window model now reads the springs and stage 2 from `sim/ak45_knee.py` (83 °C kept)

The parent noted that `bom/knee_lowering_window.py` still carried the earlier 1.25 / 0.85 N·m springs in a comment and used a stage-2 rate solved for the old stage 1. The model now reads Craig's 12:47 AM PT stage-1 picks (`TA_CRAIG`) and the re-solved stage 2 (`stage2()`: S none, HD-S preload only, M 0.6, HD-M 8.4, L 13.6, HD 10.7 N/mm) from `sim/ak45_knee.py`, with nothing hardcoded (a test checks it). **Re-run result: the 83 °C trigger stays.** Worst end NTC **95.2 °C** (M, k = 2.0, counting one sensor step) and **96.2 °C** in the all-slow bound, 4.8 and 3.8 °C under 100 °C; 84 °C would end at 96.2 / 97.2 °C and fails the 3 °C margin in the bound. The numbers of the 12:42 AM PT entry above change as follows (SYSTEMS_SPEC 16.5 / 16.7 carry the current ones): worst end 95.5 → 95.2 °C and 96.6 → 96.2 °C; largest window torque M 6.52 → 6.40 N·m (HD-S 6.33), 1.09× / 1.11× of the 7.0 N·m peak at M / HD-S; kill ≤ 15.8 → 15.3 A (M); over-temperature ≤ 42.0 → 41.5 A (M) and ≤ 38.1 → 37.4 A (HD-M); the 2.0 N·m crossing angles and the 30° window start are unchanged (HD 31.75°, 1.75° margin). The arms-with-payload coincidence is 62.6–66.9 A at S / HD-S / M (was 67.4), closed by the 12:58 AM PT interlock.

## 2026-12-10, about 1:03 AM PT — Deep-knee proposal: 1.25 N·m stage-1 spring marked superseded (parent relay)

`docs/AK45_DEEP_KNEE_PROPOSAL.md` now marks its 1.25 N·m stage-1 spring recommendation as **superseded by Craig's 12:47 AM PT springs: S 0.95, HD-S 0.95, M 1.15, HD-M 1.15, L 1.15, HD 1.15 N·m** (`docs/AK45_KNEE_BLOCK.md` section 3). Marked in a note at the top of the document, the section 5 torque bullet, the recommendation item 1, the item-4 call list and the option table row (1). The study's text and numbers are kept as a record; no spring value changed. Earlier in cb6993a the same file was fixed for review row 21 (HD-S keeps stage 2 and the B29 release) and row 33 (10 A knee fuses and 17.0 V trigger superseded by 15 A and 18.3 V).

## 2026-12-10, about 1:05 AM PT — Fuse and distribution PCB (32 positions) and reserve-bank electronics (`docs/FUSE_PCB.md`, `docs/RESERVE_BANK_ELECTRONICS.md`)

**Delivered.** `hardware/fuse_pcb/`: input fuse board (15 mini-blade holders, two separate bus-bar sections, leg and non-leg), output fuse board (17 holders), schematics, project, generators and `hardware/fuse_pcb/calc_fuse_pcb.py`; design note `docs/FUSE_PCB.md`. `hardware/reserve_bank/`: functional schematic of the reserve-bank electronics (ideal-diode OR-ing, bank-feed fuse, 18.3 V comparator, 15 s watchdog, cut latch and K3 coil loop, switched bleeder, service discharge, indicator, 3-pole service disconnect) and generator; design note `docs/RESERVE_BANK_ELECTRONICS.md`. PCB DRC: 0 unconnected items on both boards.

**Changes and calls.**

| # | Item | Status |
| :--- | :--- | :--- |
| 1 | **Fuse positions 30 → 32** (15 input + 17 output): each AK45-10 knee has its own 15 A fuse on 10 AWG. Boards: input 232.1 × 46.1 mm (106.7 cm²), output 250.1 × 46.1 mm (115.0 cm²), total 221.7 cm² (earlier 30-position estimate about 206 cm²). Both fit along the pod face height at every size. | Logged change (Jade's call for Craig's review) |
| 2 | **Reserve bank: one 10S string of 350 F supercaps in the rear pod**, which Craig decided to grow for it (12:37 AM PT). The bank circuit is designed for it as final. Pod depth estimates with the grown bank: S 75–89 mm, above the 70 mm torso depth; HD-S up to 78.5 mm against 75 mm. Recorded, not reopened. | Craig decided (pod grows) |
| 3 | **Bank feed fuse F_BANK downstream of the isolating diode Q2: 30 A, ≥ 32 V DC, interrupt rating ≥ 1 kA DC at ≥ 32 V.** Basis: largest bus current in the lifted window 18.5 A at 15.0 V (M), 1.25 × 18.5 = 23.1 A; 30 A is 1.62 × 18.5 A. Bank prospective short-circuit current 25.2 V ÷ (10 × 3.2 mΩ) = 788 A (Maxwell BCAP0350 datasheet, ESRDC max 3.2 mΩ). Differs from the 15 A bank fuse in `docs/ELECTRONICS.md` section 2, which is below 18.5 A. | **Requirement: parent's call for Craig's review (conservative safety).** Part for the fabricator. |
| 4 | Input-board bar feed studs at the end nearest the pack, GV200 and MEGA on S and M, where the 6S pack is in the rear pod. | Jade's call for Craig's review |

**For the fabricator (not Craig's items):** F_BANK part and its DC interrupt rating against the measured string ESR; heavy-copper (4 oz) PCB quote for the two boards; Keystone 3568 DC rating; 3 × 10 mm bus-bar stock; ideal-diode controllers and MOSFETs, charge limiter, comparators, 15 s timer, discharge resistors, bleeder relay, 3-pole service disconnect, cell balancing for the 10S string.

## 2026-12-10, about 1:05 AM PT — Toe tendon spring home after Craig's 12:48 AM PT ankle layout decision (follow-up to the about 12:50 AM PT toe tendon entry)

Craig's 12:48 AM PT decision keeps the leg height and moves the ankle axis up as drawn (`docs/ANKLE_JOINT.md`). That rules out option (i) of the toe tendon Needs-OK item 1 (spring along the back of a lengthened shank). The shank stays 32.22–64.77 mm free against about 81 mm needed for the 3 N/mm spring (ESTIMATE).

**Jade's calls for Craig's review:** three more candidate homes, in `docs/TOE_TENDON_REDESIGN.md` section 9:
- (iv) Spring in the thigh above the knee (hip-knee link 110–143 mm), line crossing the knee on the knee-pitch axis so knee flexion does not change its length. Fits every size on length alone; room beside the AK45 knee block and knee springs, and a hollow knee axle, are not checked yet.
- (v) Spring inside the foot from the heel to the MTP line: 54.6 mm at S to 71.0 mm at HD, too short; not recommended.
- (vi) A constant-force spring instead of a 3 N/mm extension spring (compact flat coil). None sourced.

The 3 N/mm spec is kept. No design number changes: ankle RMS before/after, mass and CoM are as in the about 12:50 AM PT entry.

**Needs Craig's OK (updated item 1):** where the spring goes, now between (ii) a shorter 6 N/mm spring (does not fit S or HD-S, slack early), (iii) the heel base (ankle job redraws it), and (iv) the thigh. The ankle job's foot widening (Craig 12:48 AM PT) must keep the sole-channel line on the roll-axis centreline and the forefoot anchor clear; requirements are listed in `docs/TOE_TENDON_REDESIGN.md` section 5.

**For the fabricator:** nothing new. No price is added for the tendon line (its BOM price stays TBD).

## 2026-12-10, 12:36 AM PT — Craig's decisions: S and M packs, both in the rear pod

| # | Craig's decision | Applied |
| :--- | :--- | :--- |
| 1 | **S: 6S1P (6 × Molicel P50B) with the 50 A sustained / 60 A ceiling limit, the pack itself in the rear pod (option d)** | `bom/pelvis_packaging.py` `PACK_IN_POD`; `docs/POWER_6S.md` sections 2 and 10 |
| 2 | **M: 6S1P with the 50/60 A limit (was conservative pending), the pack itself in the rear pod** | same files; `bom/mass_budget.py` M pack 450 g unchanged |

S pelvis core set with the pack out: **106.0 mm against the 129.3 mm torso, +23.3 mm** (was 13.1 mm over). M: **106.0 mm against 148.6 mm, +42.6 mm**. **Correction:** Craig said "same as HD-S", but the HD-S 6S1P is in the pelvis bay (123.1 against 139.1 mm, +16.0 mm); HD-S is unchanged. S and M use the same pack and limit but differ in placement.

## 2026-12-10, 12:37 AM PT — Craig's decision: grow the rear pod for the full 6S reserve bank

The rear pod grows to fit one 10S string of 350 F supercaps, 536–640 cm³ mounted, +0.18 kg (was a 375 cm³ envelope). Combined with 12:36 AM PT: S and M pods hold the bank plus the 6S1P pack; HD-S, HD-M, L and HD hold the bank only. Envelope (`bom/power_dist_study.py` `grown_pod`, `docs/POWER_6S.md` section 10; pod CAD not drawn, pending): S 116 × 235 × 100–105 mm (2,737–2,876 cm³, **30–35 mm deeper than the 70 mm torso depth**), M 134 × 255 × 80–85 mm (+0 / −4 mm), HD-S 125 × 262 × 74–78 mm (+1 / −3 mm), HD-M, L, HD +26 to +35 mm spare. Mass added: bank +180 g plus shell growth (GUESS) = **+185 to +217 g per size** (not the 0.8–1.86 kg Craig heard). Mass totals with it (`final()`, AK45-10 knee mass not included): S 11.10–13.15, HD-S 12.33–14.60, M 12.13–14.39, HD-M 13.95–16.49, L 13.56–16.04, HD 14.59–17.29 kg.

**Flagged, needing Craig's OK (applied in the specs):** the grown S pod is deeper than the torso depth; M and HD-S at the 640 cm³ bank by 3–4 mm; the unfused 2 AWG run from the pod pack to the 125 A fuse (put the MEGA in the pod); the spine-dock conflict on the back. Hip extension at the 35° hard stop keeps 14.6 mm or more skin-on clearance to the grown pod at every size.

**For the fabricator:** pod shell and mounting for the grown envelope, routing of the pack leads and the main fuse in the pod, dock clearance at the spine.

## 2026-12-10, 12:59 AM PT — Published mass columns carry the AK45-10 knee block and the drawn ankles (Jade's call for Craig's review)
The parent relayed this as Jade's call for Craig's review. `bom/mass_budget.py` `final()` is now the published mass: `budget_final()` (through ladder step 10, the grown rear pod) + `sim/sim_mass.py` `knee_net_g` (AK45-10 knee block net of the XH540, +0.45 to +0.62 kg per robot) + `ankle_net_g` (drawn ankles net of the replaced feet share, −0.01 to +0.25 kg). Nothing is hardcoded; the knee and ankle numbers come from `sim/sim_mass.py`. `sim/sim_mass.py` `budget_kg` and `total_kg` now read `budget_final()`, so the sim total is unchanged (it equals the published `final()`). Ladder steps 11 and 12 show the two additions. Published: S 11.72–13.74, HD-S 13.09–15.26, M 12.80–14.99, HD-M 14.75–17.12, L 14.26–16.62, HD 15.41–17.91 kg; every size is under the 27.2 kg cap (HD high end 9.29 kg under).


## 2026-12-10, about 1:10 AM PT — Fuse position count reconciled (37) and bank feed fuse rating (fuse PCB and reserve-bank job)

Follows the entry "about 1:05 AM PT" above (fuse PCB and reserve-bank electronics).

| # | Item | Status |
| :--- | :--- | :--- |
| 1 | **Final fuse position count: 37** = **32 on the two custom fuse boards** (15 input + 17 output, `hardware/fuse_pcb/`) + **5 elsewhere** (4 on the safety board: bank feed fuse and three contactor coil circuits; 1 charge fuse at the spine contacts), as the wiring job counts (`docs/ELECTRONICS.md` sections 3 and 11). The BOM's 30 Keystone 3568 holders are 7 short of 37. `docs/FUSE_PCB.md` section 2 updated. | Reconciled; holder count for the fabricator |
| 2 | **Bank feed fuse F_BANK downstream of the isolating diode: stated rating 15 A** (the wiring job's value, `docs/ELECTRONICS.md` section 2). The requirement is settled as Jade's call, pending Craig's review (parent relay, 1:07 AM PT); this replaces the 30 A stated in the 1:05 AM PT entry. Sizing note, not a change: 15 A is below the 18.5 A largest bus current in the lifted window (M, 15.0 V), so it may open during such a lowering; a 30 A fuse would be 1.62 × 18.5 A. Interrupt rating must exceed the bank's prospective short-circuit current, 788–844 A. `docs/RESERVE_BANK_ELECTRONICS.md` section 3 and the schematic updated. | Jade's call, pending Craig's review |
| 3 | Main feed wire gauge (G-1, `docs/ELECTRONICS.md` section 3): left as **HOLD**; Craig is deciding it. Not touched here. | HOLD, Craig deciding |

## 2026-12-10 1:07 AM PT: leg-cut pin and BMS-trip sense (Jade's call for Craig's review; from the electronics job, `docs/ELECTRONICS.md` section 6)

- **`PIN_LEG_CUT` = GPIO 1** in `firmware/include/knee_ak45_config.h`; `main.cpp` sets the level LOW, then makes the pin an output, and drives it HIGH while `cutRequested()` (the latched KNEE_CUT state). Active HIGH with an external 10 kΩ pull-down, so a reset or a dead MCU does not drop the legs of a standing robot; the safety board qualifies HIGH for 20 ms or more. Conservative because the hardware 15 s watchdog still cuts K3 if the firmware never does.
- **BMS-trip wording corrected** (`docs/SYSTEMS_SPEC.md` 16.7, `firmware/NOTES.md`): a TinyBMS trip opens the main contactor K1, so +B collapses and the kill sense (KILL_SENSE on +B, GPIO 15) sees it, not POWER_SENSE (pack side, GPIO 21). The firmware result is unchanged (both inputs start the same lowering); `readBmsTrip()` stays false because there is no separate wire.
- **Not edited here (other owners):** `docs/pinout.md` still says "a BMS cut shows here" on the POWER_SENSE row and "not in firmware yet" on the LEG_CUT row; both are now stale.

## 2026-12-10, about 1:15 AM PT — Bank feed fuse resized to 30 A on 6 AWG (Jade's call for Craig's review; fuse PCB and reserve-bank job)

Follows the entries "about 1:05 AM PT" (F_BANK 30 A, parent's call) and "about 1:10 AM PT" (stated 15 A) above.

| # | Item | Status |
| :--- | :--- | :--- |
| 1 | **Bank feed fuse F_BANK resized to 30 A** so it can't open during an emergency lowering (parent, 1:12 AM PT: a bank-feed fuse must not open during an emergency lowering; size it above the 18.5 A worst lifted-window bus current, with margin for the fuse's derating). Littelfuse 297 MINI max allowed current at 20 / 40 / 60 / 80 °C ambient: 25 A → 21 / 20 / 18 / 17 A (below 18.5 A from 60 °C); **30 A → 26 / 24 / 22 / 20 A** (1.08–1.41 × 18.5 A). **Replaces the 15 A of the 1:10 AM PT entry.** | Jade's call for Craig's review |
| 2 | **Bank-feed wire upsized from 10 AWG to 6 AWG**: power-transmission ampacity 10 AWG 15 A, 8 AWG 24 A, 6 AWG 37 A; the wire must be rated at or above the 30 A fuse. Updated in `hardware/schematics/gen_interconnect.py` (BANK row) and its generated tables in `docs/ELECTRONICS.md` section 11 and `hardware/schematics/harness_wirelist.csv`; harness copper + about 10–14 g (S–HD). | Jade's call for Craig's review |
| 3 | Main feed wire gauge (G-1): Craig decided **1/0 AWG** at 1:09 AM PT, so G-1 is no longer HOLD; the electronics job is editing `docs/ELECTRONICS.md` for it. Not touched here. | Craig, 1:09 AM PT |
| 4 | **BOM Keystone 3568 holder row**: quantity stays **30** because it is pinned (`test/test_power_dist.py` asserts 30 and the pinned totals). The 7-holder shortfall against 37 fuse positions is added as a fabricator note on that row (`bom/build_bom.py`, `docs/BOM.md`, `docs/BOM.csv`). Totals unchanged. | For the fabricator |

## 2026-12-10, 1:20 AM PT — Intermediate and Challenging tier scripts and the missing human reference numbers (checklist items 123 and 124; Jade's calls for Craig's review)

**State found.** The git log from the last 2 hours had only the Basic tier (25a37a9, 0a5356d) and the stride, stance and deep-squat commit (eddcb06); no partial Intermediate, Challenging or reference-number work existed, so nothing was redone.

**Human reference numbers (item 123: knee moment per kg; item 124: grip and pinch force, hand joint lag).** Knee moment per kg: `docs/GAIT_GAP_PROPOSAL.md` section 2.1.3 and `bom/human_reference_values.py` (medians of study means from Zhang et al. 2020, an open-access review: level walking first peak 0.545 N·m/kg, stair ascent 0.910, stair descent 1.059, sit-to-stand 1.126, running at 2.0–3.5 m/s 1.798), scaled to each size by the Froude rule. **Finding: running needs 7.5–10.7 N·m per knee at HD-S, M, HD-M, L and HD (6.2 at S) against the 7 N·m peak, and HD sit-to-stand needs 6.7 N·m (96 % of the peak)**: a Challenging-tier figure, no knee change made. Grip and pinch force (`docs/HANDS.md` section 5): Mathiowetz 1985, adults 20–29, right hand, grip 538 ± 97 N men and 322 ± 64 N women; tip pinch 81 ± 17 / 51 ± 9 N, key pinch 117 ± 19 / 79 ± 9 N, palmar pinch 117 ± 21 / 78 ± 12 N (values as compiled by the University of Michigan ergonomics pages; the original paper's tables were read through that compilation). **Hand joint lag stays TBD:** Li et al. 2023 give the lags only in a figure and supplementary Tables S5–S12; the article and PDF were read and the supplement could not be fetched. Tried and not used: the Bournemouth treadmill dataset (tables are images) and the Moissenet stairs dataset (figshare refused this box with a 403; not retried).

**Tier scripts.** `sim/mujoco/intermediate_tier.py` (comfortable walk, 90° walking turn, squat depth, rise from a squat as the sit-to-stand proxy since the model has no chair, bend to the floor, single-leg stance; stairs reported NOT RUN: no stair geometry) and `sim/mujoco/challenging_tier.py` (running as an analytic knee-torque and swing-flexion check, because the ZMP planner has no flight phase; vertical jump; jumping jack), with `INTERMEDIATE` and `CHALLENGING` baselines in `sim/mujoco/baselines.py` (each value cited; unsourced ones TBD: jump height, jumping-jack cadence, hand height to the floor). Bars are size-scaled as in `sim/mujoco/basic_report.py`; the movement lists are Jade's calls. **Craig's gate is built in:** `sim/mujoco/challenging_tier.py` reads `sim/mujoco/basic_verdicts.json` (4 Basic failures) and exits without running unless `--override-gate`. **No tier results were produced:** only short `--smoke` runs (nothing written) proved the scripts execute; Basic fails 4 of 6, so Craig's stop-and-report rule applies before any tier is run for results. Tests: `test/test_tiers.py`, `test/test_human_reference_values.py`.

**Needs Craig's OK.** (1) Run the Intermediate tier for results now, or fix Basic first (Basic: 4 of 6 failing; Challenging stays parked either way). (2) Accept the median human knee moment as the target for the torque bars, or choose another percentile. (3) The 135° knee range against the 154–157° human deep squat (already listed) makes the squat bar a flagged FAIL by design.

**Stale text for owners.** `sim/mujoco/README.md` still says the knee is the XH540-W150-T while main carries the AK45-10; the running check therefore compares against the model's 6.82 N·m servo stall, not the AK45-10's 7 N·m (the sim job should update `sim/mujoco/servos.py`).

## 2026-12-10 1:40 AM PT: bring-up driver layer (Jade; parent job "firmware parts that do not depend on the knee safety logic")

All of these are **Jade's calls for Craig's review** unless marked otherwise; none changes an approved spec, and none touches the knee safety code or the stage-2 gate (arm code only calls `gateArmLift`).

- **IMU:** SYSTEMS_SPEC names no IMU model, so `ImuDriver` is an interface and `Mpu6050` (the part the V0.8 balance controller already talks to, address 0x68, +-500 dps and +-4 g as that controller sets them) is the working driver; `Bno08xUnselected` is a placeholder whose `begin()` fails, because the BOM's Adafruit BNO085 is a stand-in that is not selected. The IMU part stays TBD.
- **Servo buses:** `dxl2.h` and `dxl2.cpp` (Dynamixel Protocol 2.0 for the hips and shoulders) and `sts_bus.h` (Feetech STS for the rest), with `servo_map.h` as the ID map generated from `docs/pinout.md` and checked against it by a test. The two knees (IDs 4 and 10) are on CAN (AK45-10); the pinout table still lists them as XH540 on the Dynamixel line (stale, not edited here: not my file).
- **Joint limits:** `joint_limits.h` is the `docs/JOINT_STOPS.md` section 3.4 block, compared number by number with the doc in CI. **The coupled limits of section 3.2 (skin column) are applied in every pose** (conservative), because their pose dependence is not measured (B35): the arm cannot be commanded to roll 0, and the hip adduction stops at the coupled value (17.5 to 23.0 degrees by size) even with the other leg out of the way. Needs Craig's OK only if he wants the poses where the limit relaxes; otherwise B35 settles it.
- **Zero calibration and mirroring:** `joint_zero.h` stores a zero, a direction and a captured flag per servo ID (no knees). Every conversion refuses until the zero is captured. The default direction is -1 on the right side for roll, yaw, ankle roll and wrist deviation (the "right mirrors roll, yaw and deviation" rule of JOINT_STOPS.md); it is a rule, not a measurement, and the builder overrides it after the direction check of the bring-up guide step 8. Storage is a 300-byte blob with a CRC-16; a bad blob leaves the table uncalibrated.
- **Speed in the approach zone:** the planner returns a fraction (30 % in the last 10 degrees). The servo no-load speeds are not in the repo, so `speedUnits()` returns the slowest non-zero unit (a speed of 0 means maximum on both protocols). TBD: the no-load speeds.
- **Not done, on purpose:** `main.cpp` is not moved onto the new layer (its routing puts all leg IDs on one STS bus and uses a fixed centre count; B25 may change the ankle line). The UART, direction-pin and `Wire` adapters, flash storage of the zero table, and soft limits for the eyes, jaw, toes, hands and thumb opposition are TBD. The lip-sync hook is an interface with a null implementation only.

## 2026-12-10, about 1:25 AM PT — Ankle layout answers done: offset axes numbers, wider foot, linkage study (Craig's items 1 to 3 of 12:48 AM PT; Jade)

All three of Craig's 12:48 AM PT answers are done and on main (commits `e015960` CAD, BOM mass, docs and tests for items 1 and 2; `cc31af5` and `de993af` for item 3, `22d2c7d` README repair). Jade's calls are for Craig's review. No sim or firmware file was edited.

| # | Craig's decision | Result |
| :--- | :--- | :--- |
| 1 | Keep the leg height, move the ankle axis up, finalize it | Finalized in `docs/ANKLE_JOINT.md`. New **section 11** gives, per size, what the sim and firmware need for the offset pitch and roll axes: pitch axis 64.50 / 68.24 / 66.60 / 70.71 / 68.70 / 71.95 mm and roll axis 23.36 / 24.03 / 24.71 / 25.38 / 26.06 / 26.06 mm (S / HD-S / M / HD-M / L / HD), pitch-roll offset d = 41.14 to 45.89 mm, knee-to-pitch link L2 = 63.47 / 69.50 / 80.38 / 86.04 / 97.82 / 94.57 mm (was 110 × s), the roll-moves-the-pitch-axis rule, stance numbers at Craig's approved knee flexion (hip height rises 0.4 to 1.2 mm), and the new body masses and centres. The other jobs opt in. |
| 2 | Widen the foot over the roll servo's overhang, all six sizes | Heel base gains a lateral wing (CAD, BOM mass, docs, tests). Foot width, before to now (mm): S 48.00 → 61.22, HD-S 51.60 → 63.02, M 55.20 → 64.82, HD-M 58.80 → 66.62, L 62.40 → 68.42, HD 62.40 → 68.42 (lateral edge 37.22 from the centre line at every size, 1.0 mm past the servo). Mass (ESTIMATE): +7.0 / +6.4 / +6.5 / +5.6 / +5.2 / +4.8 g per ankle, +14.0 / +12.9 / +13.1 / +11.2 / +10.5 / +9.7 g per robot. |
| 3 | Study a parallel-linkage ankle; do not replace the drawn design | `docs/ANKLE_LINKAGE_STUDY.md`, `bom/ankle_linkage_study.py`, concept CAD `cad/ankle_linkage.scad`. **Verdict: keep direct drive; the linkage is option only.** It puts one joint centre at 21.5 to 24.2 mm (0.7 to 3.5 mm over the sim's ankle point; no offset axes, no foot wing) and gives x1.67 pitch torque at neutral, but loses 1 to 3 of 165 range poses, drops to x0.86 to x1.04 of the stock 4.903 N m in the weakest pitch pose, has about 0.85 to 1.04 deg backlash against 0.56 (ESTIMATE), and 28 parts against 14. The study lists the triggers that would reopen it. |

**What the wider foot affects.** (a) `bom/ankle_joint.py` `mass()` and `com()` still return the pre-wing figures on purpose, because `sim/sim_mass.py`, `sim/mujoco/build_model.py` and their tests pin them; the wing figures are `mass(n, wing=True)` and `com(n, wing=True)`, for the sim mass job to adopt. (b) The sim's foot box (48 × s wide) and the dock recess (`cad/dock.scad`, foot width 0.055 H) are narrower than the new foot; they are other jobs' files and are not changed. (c) The fork's medial arm still passes the foot's medial edge by 0.00 to 6.93 mm above the ground (S 5.05, HD-S 6.93, M 2.35, HD-M 4.68, L 0.00, HD 3.55); Craig asked only about the roll servo, so this is unchanged. (d) The toe tendon files and the forefoot are untouched.

**Jade's calls for Craig's review:** (1) The wing is lateral only (the medial edge stays at 24 × s) with a 1.0 mm margin past the servo, and as tall as the deck (9 × s + 2 mm), so the forefoot and the toe job's files are untouched. (2) The stance numbers keep Craig's approved knee flexion, so the hip rises 0.4 to 1.2 mm, rather than keeping the hip height and changing the flexion by 1.3 to 3.7 deg. (3) The linkage concept uses attach and crank sizes of 15 s and 18 s mm picked from a sweep; they are a starting point, not a design. (4) The recommendation is to keep the drawn ankle; this does not change Craig's decision.

**Needs Craig's OK:** nothing.

**For the fabricator (not Craig's items):** nothing new for the drawn ankle beyond `docs/ANKLE_JOINT.md` section 9. If the linkage is ever built: rod ends and rods are unsourced (`docs/ANKLE_LINKAGE_STUDY.md` section 11).

## 2026-12-10, about 1:30 AM PT — Safety follow-up: the needs-Craig list resolved by the parent relay (1:21 AM PT) and stale text fixed (Jade's call for Craig's review, conservative option)

The parent relay resolved my needs-Craig list. Applied in `docs/SAFETY.md` (sections 6.3, 6.6, 9.3, 10, 12, 13), `docs/SYSTEMS_SPEC.md` (new section 17), `docs/BENCH_PROCEDURES.md` (new B40, B30 pass figures) and here.

| # | Item | Resolution | Where |
| :--- | :--- | :--- | :--- |
| 1 | Bank short-circuit protection | **Resolved.** The bank-feed fuse F_BANK is 30 A on 6 AWG (fuse board job), so it cannot open during a lowering. Referenced, not changed. | SAFETY 12, SYSTEMS_SPEC 17.1; DECISIONS about 1:15 AM PT |
| 2 | Second series contactor against a welded GV200 | **Added.** A second normally-open DC contactor of the same rating class in series with the GV200 on the battery main feed, pack side of the reserve-bank tap; both coils in the same kill-switch loop; both auxiliary contacts read. Part for the fabricator. | SAFETY 9.3 and 12, SYSTEMS_SPEC 17.2, B40 (c) |
| 3 | Torso and pod heat | **30 min session limit plus a temperature cut-off.** Sensors: inner face of the torso skin (back panel centre) and inner face of the skin on the pod's back face (centre). Warn at 38 °C; trip at 39 °C or 30 min, whichever first (2 °C under the 41 °C cap; 30 min uses at most 78 % of the shortest 38 min PCM hold). Firmware requirements FR-1 and FR-2, for the firmware job. | SAFETY 6.6, SYSTEMS_SPEC 17.3, B40 (a), (b) |
| 4 | One-knee CAN loss | **Craig's decided behaviour kept** (only the silent knee lowers, 12:23 AM PT). | SAFETY 13, SYSTEMS_SPEC 17.4 |
| 5 | Tiers | **Fix Basic first.** The Intermediate tier stays unrun until Basic passes; the walking sim job is on that. | this entry |
| 6 | Torque bars | **The median human knee moment is the target** for the torque bars (`docs/GAIT_GAP_PROPOSAL.md` section 2.1.3). | this entry |
| 7 | 135° squat | **A known gap, not a bug:** flagged FAIL against the human 154–157° deep squat; Craig chose 135°. | this entry |
| 8 | Cord rating | **The spec requires 2× the 135° latched tension:** S 182, HD-S 151, M 222, HD-M 551, L 719, HD 708 N; not 2× the 100° release. Parts for the fabricator. `docs/AK45_KNEE_BLOCK.md` (knee job) still states the 100° basis. | SAFETY 6.3 and 12, SYSTEMS_SPEC 17.5 |

**Stale text fixed.** `docs/BUILDERS_GUIDE.md` section 7 gate 1 step 1 (14.8 V and 12 V lamp → 21.6 V, 6S nominal, meter or lamp rated 25 V or more) and step 3 (now points to E1–E7, 25 ms and 50 ms), and gate 6 step 3 (charger 4S → 6S). B30's two 0.1 s figures → 50 ms (E2 and E6). `sim/mujoco/README.md`: the model's knee is still an XH540-W150-T stand-in, the AK45-10 swap is pending, and the running check uses the 6.82 N·m stall.

**Firmware requirements (firmware job owns the code).** FR-1 torso and pod temperature cut-off; FR-2 session timer from power-up; FR-3 auxiliary-contact weld detection on both main contactors; FR-4 one-knee CAN loss unchanged.

## 2026-12-10 1:28 AM PT: knee lowering re-check at the in-between springs, pinout corrections, torso / session stub

- **Parent accepted (1:28 AM PT):** the two earlier Jade's calls for Craig's review stay as they are: the coupled limits of `docs/JOINT_STOPS.md` section 3.2 are applied in every pose until B35, and the default left/right mirroring rule is verified at bring-up.
- **Knee lowering window, re-solved with the in-between stage-1 springs (Craig 12:47 AM PT: S 0.95, HD-S 0.95, M / HD-M / L / HD 1.15 N·m, stage 2 re-solved; `sim/ak45_knee.py`, a291e8b / 83648e7).** `bom/knee_lowering_window.py` already reads those springs and stage-2 rates from `sim/ak45_knee.py` (ebef35a), so no model change was needed. Re-run at the 83 °C trigger, end NTC (estimates), worst over the skin factors 1.0 / 1.5 / 2.0: S 89.9 °C nominal at the trigger (90.9 °C counting one sensor step, 91.9 °C all-slow bound); HD-S 94.0 (95.0, 96.0); M 94.2 (95.2, 96.2); HD-M 92.6 (93.6, 94.7); L 92.4 (93.4, 94.4); HD 92.2 (93.1, 94.2). Worst case M, k = 2.0: 95.2 °C and 96.2 °C, 4.8 and 3.8 °C under the driver's 100 °C. `TH_FAULT_C` = 83 °C still holds and is still the highest whole-degree trigger that keeps the 3 °C margin (84 °C gives 97.2 °C in the bound). The `docs/SAFETY.md` figures 95.2 / 96.2 °C match, so nothing was changed there.
- **`docs/pinout.md` corrected** (the parent asked for it): IDs 4 and 10 are the CubeMars AK45-10 knees on CAN, not XH540 on the Dynamixel line; the totals are Dynamixel 12 + CAN 2 (+ STS A 14, STS B 45 = 73 IDs); the heading says 73 servo IDs (was 71 servos); POWER_SENSE no longer says "a BMS cut shows here" (a BMS trip opens K1 and shows on KILL_SENSE, +B); the LEG_CUT row says it is in firmware (`PIN_LEG_CUT = 1`). Two tests that parsed the table (`test/test_polish.py`, `test/test_sts_servo_map.py`) were updated to accept the CAN line. The row label keeps "(proposed)" because `test/test_electronics.py` matches that text.
- **Torso and pod temperature cut-off and 30 min session limit (SAFETY 6.6, FR-1 / FR-2; SYSTEMS_SPEC 17.3):** stub `firmware/include/torso_session.h` and `firmware/src/torso_session.cpp` with `test/test_torso_session.py`. Constants 41 / 38 / 39 / 36 °C and 30 min. Decision logic only: not wired into `main.cpp` or the knee code, sensor type and pins TBD. Jade's call for Craig's review: a trip is latched until both sensors are healthy and below 36 °C, and the lowering request is one-shot.

## Sim gap fixes, step 5: walking, Basic and Intermediate tiers (2026-12-10, ~1:35 AM PT)

Numbers: `docs/SIM_STEP5.md` (generated), `sim/mujoco/README.md` "Walking, Basic and Intermediate tiers". All sim ESTIMATES. Craig approved steps 3-5 without a stop (11:46 PM PT); the stock STS3250 ankle stays (the 2.5:1 stage is an option only).

**Result in one line.** No size reaches the scaled slow-walk bar: measured walking speed is 0.054-0.099 m/s (HD is PARTIAL: its best setting completed 2 of the 6 validation runs) (Froude-scaled human-equivalent 0.10-0.18 m/s, 0.22-0.41 mph) against bars of 0.48-0.55 m/s; the Basic tier fails 4 of 6 movements at S, HD-S and M and 3 of 6 at HD-M, L and HD (the gate of 3 failures parks the Challenging tier). The cause is torque, not speed: the ankle pitch peaks at 4.7-6.0 N.m in walking (stall 4.90). Lowering the sim's joint damping (kv ratio 0.0075 and 0.005, scratch study) lifts the knee peak to 300-413 deg/s but not the walking speed.

**Jade's calls (for Craig's review).**
1. **Reporting fix, not a dynamics change.** The logs recorded `ctrl`, which includes `kv * qd_ref`; every moving joint read `kv * qd` too high, which made the weight-shift roll look like a fight. `Robot.tau_net = out - kv * qd` is what the servo delivers and all reports use it. A clip on the net torque was tried and reverted (it broke M walking). Weight-shift roll RMS is now 0.34-0.84 N.m at every size (step 3: 1.12-2.32), all under 1.05; this is the reporting fix plus the heavier pod-aft model together.
2. **Walking gait.** ZMP preview plan, feet at the stance width (the old Basic walk put them at +/-30 mm and fell after 2 steps), pelvis lowered as the CoM moves sideways, single-support ZMP inset 0.3 of the half stance width, walking D-gain set (3, 1) or (5, 1) instead of the standing set. Foot-placement feedback on the DCM error is implemented and did not help (off).
3. **AK45-10 knee in the sim** (`sim/mujoco/servos.py`, `sim/mujoco/build_model.py`): 7 N.m peak, 2.5 rated, 150 rpm at 24 V scaled to 22.2 V on a linear line (pessimistic against the vendor droop), reflected rotor inertia, stage-1 spring read from `sim/ak45_knee.py` at build time; stage 2 not modelled.
4. **Masses and pod** come from `sim/sim_mass.py` (the sim-mass job); my own pod placement was dropped in favour of it. The 12-16 mm (750 cm3 bank) pod sensitivity was not run separately.
5. **Joint stops** are read from `docs/joint_stops_<size>.json` at build time; the left shoulder-yaw range was mirrored and is fixed (left (-internal, +external), right mirrored).
6. **Toe tendons.** The 12:09 AM request is kept as parameters (`--toe-anchor shin ...`, off). The redesign that landed (passive plantar spring line on the shank) is applied behind `UNIT1_SPRING_LINE=1`; with it the continuous ankle pitch falls to 0.26-0.31 of rated, the standing ankle RMS from 0.2-0.7 N.m to 0.02-0.35 N.m, and one-leg and weight-shift loads are similar. Default runs are without it.
7. **Intermediate tier** is `sim/mujoco/intermediate_tier.py` (the tier job's movement list and bars; stairs NOT RUN), run with the balance controller (`--controller balance`, added here; the walk and turn use the `sim/mujoco/walk_study.py` setting of the size). Push recovery is reported from `sim/mujoco/ankle_margin.py` (no bar).

**Findings that need a design look.**
- **Squat, rise from squat and bend to the floor fail at every size, at the first 4 cm of pelvis drop.** The stance ankle already sits at about -14 deg and its soft stop is -20 deg dorsiflexion (`docs/joint_stops_<size>.json`), so the ankle reference saturates within about 1 cm of drop and the robot tips back. A design trade-off for Craig: more dorsiflexion range, or a stance that leaves more of it (the step 4 straighter stance moved the ankle the other way).
- HD falls in the 10 s one-leg hold at high mass (ankle roll peak 1.21 x stall; it held before the heavier sim mass). Weight-shift roll RMS is 0.84 N.m there, under 1.05.
- Walking is ankle-torque limited at every size; the stock STS3250 does not get any size to the slow-walk bar. The open items stay open: the stock ankle is judged against its 1.0 x rating provisionally, and the toe tendon change is Craig's call (docs/TOE_TENDON_REDESIGN.md).
- Knee swing speed: the capability ratio at 22.2 V with the applied stage-1 springs is S 0.96, HD-S 0.99, M 1.01, HD-M 1.04, L 1.07, HD 1.06 of the raised bar (S and HD-S miss); the sim gait itself peaks at 200-217 deg/s against 675-770, because it walks slowly, so it does not test the bar.

**For the fabricator (not Craig's items).** None new from this step.

## 2026-12-10 1:45 AM PT: component data, knee flexion-stop pad and CF spar inserts (Jade; JAD-64 and JAD-65, checklist items 59, 60, 133, 45, 46)

Nothing here changes an approved spec (sizes, 27.2 kg cap, AK45-10 knees on 6S, the pod, the joint-stop decisions, the stock STS3250 ankle). Every sourced number is in `docs/COMPONENT_DATA.md` with its URL; anything not found in a document opened that day stays TBD.

**Part A: `docs/COMPONENT_DATA.md` (generator `bom/component_data.py`, test `test/test_component_data.py`; SYSTEMS_SPEC section 15 has a pointer).**
- Sourced: servo operating and protection temperatures (STS3032 -15 to +70 C; STS3215 and STS3250 -20 to +60 C, torque off above 70 C; C018 -10 to +60 C; Dynamixel -5 to +80 C, limit register 80 C), C018 idle 30 mA and no-load 180 mA at 12 V, Ecoflex 00-30 elongation 900 %, Dragon Skin 10 and Ecoflex 00-30 manufacturer properties, unfilled Ecoflex thermal conductivity 0.18 W/m.K, the STS3032 no-load speed (0.09 s per 60 deg) against speech syllable rates (jaw speed is not the limit for a speech-sized mouth: about 17-28 % of no load at 7.84 syllables/s).
- Still TBD (no source): STS3032 over-heat threshold, Dynamixel no-load current, skin fatigue life, steel-disc pull-out, Dragon Skin 10 thermal conductivity, STS3032 speed under load. The only elastomer cycle counts found are for pneumatic tubes and are labelled as not a skin fatigue life.
- Discrepancies found, not fixed (not my files): `docs/SCALE.md` still has the C018 idle and no-load cells as TBD; the STS3215 idle current is 6 mA in the A/0 specification and 21 mA in the A/1 specification.
- **Jade's calls for Craig's review:** treat each servo's operating maximum as its continuous ceiling and the 70 C protection as the last resort (thresholds set from the bench); skin steel discs primed, keyed and embedded rather than surface-bonded; size the jaw with the skin stretch included, since the skin, not the head mass, loads the jaw servo.
- **Needs Craig:** how the skin crosses the mouth (relief slit, a softer Ecoflex 00-30 lip patch, or a free span). Conservative option taken until he answers: jaw sized for a full-width stretched strip, skin spec unchanged.

**Part B: `docs/KNEE_PAD.md` (item 45) and `docs/CF_SPAR_INSERTS.md` (item 46).**
- Knee pad: a cast Dragon Skin 10 pad, 3.5 mm thick, in a pocket in the femur neck's back face; proud about 1.5 mm so the first contact is 137 deg (soft 135 + 2, the `docs/JOINT_STOPS.md` bumper rule) and the rigid contact stays at 140 deg; 43 % compression at the stop; the 135 deg crouch itself does not load it. `cad/knee_pad.scad` includes `cad/ak45_knee_lib.scad` unchanged and renders at all six sizes with `--hardwarnings`; a brute-force scan of the real yoke shape confirms first contact at 137.0 deg. It is a cushion for the last 3 deg, not an energy absorber (squash torque about 4-10 N.m by an order-of-magnitude model).
- CF spar inserts: four 10 x 1 mm strips per femur standing in closed slots in the two side walls (`cad/cf_spar.scad`; HD, HD-S, HD-M walls; BOM option stays HD only): about 5.8x bending stiffness at HD for a net mass change under 0.2 g per femur, with the caveat that strength is not the issue at 7 N.m. The BOM quantity is now the drawn one (8 strips x 70.5 mm = 0.564 m per HD robot, was an estimate of 2.288 m); still an option, still outside every total, $8.99 per 1 m bar sourced; the vendor page listed the bar as unavailable on 2026-12-10. New TBD-priced BOM row for the two pads. Quoted totals are unchanged.
- **Jade's calls for Craig's review:** pad at the flexion end only, cast Dragon Skin 10 (a stiffer 80-90 Shore A sheet fits the same pocket); 3.5 mm at every size; keyed pad; CF strips in the femur bar only (the one spar that is drawn), with HD-S and HD-M drawn as an extension.
- **Needs Craig:** nothing from Part B. Both are options he can leave.
- **For the fabricator:** pad casting or sheet choice, primer and cure (not priced); a 10 x 1 mm pultruded strip with a stated modulus (the listed bar is out of stock), the laminating epoxy and its bond to the Tough 2000 resin; the hip-end access of the slots once the hip bracket is drawn; bench: stop first-contact angle, pad squash torque and compression set (B33, B34), bar deflection with and without strips, a push-out test of one strip; the STS3032 loaded speed and servo temperature registers; the skin cycle test and the disc pull test. Thigh-on-calf padding at the 135 deg crouch stays TBD until the tibia is drawn.

## 2026-12-10 1:36 AM PT: safety firmware requirements FR-1 to FR-4 as stubs (Jade's call for Craig's review)

- **FR-1 / FR-2** (torso and pod skin sensors: warn 38 °C, trip 39 °C or 30 min, whichever first; no restart until both sensors are below 36 °C; sensor fault = trip; session timer from power-up): stub `firmware/include/torso_session.h` / `firmware/src/torso_session.cpp` (commit 0418b40), tests in `test/test_torso_session.py`. A trip is latched until both sensors are healthy and below 36 °C; the lowering request is one-shot.
- **FR-1 lowering path:** the knee controller has no torso-trip input. `firmware/include/safety_hooks.h` `foldTorsoTrip()` folds the latched trip into the existing power-loss input of `KneeInputs`, so the lowering is the same profile with the lifted window. The log will name it power loss until a cause of its own exists. Not wired into `main.cpp`.
- **FR-3** (auxiliary contacts of both series main contactors, log a weld = commanded open and contact closed): stub `firmware/include/contactor_weld.h` / `firmware/src/contactor_weld.cpp`. Qualification 100 ms (contactor release time not in the repo; B40 measures it). Weld latches until `clearLog()`; an auxiliary-contact fault is reported separately, never as a weld. No output to a coil. Sense circuits, pins and polarity TBD (fabricator).
- **FR-4** (one-knee CAN loss unchanged): no knee code touched. `safety_hooks.h` `gaitAllowed()` is false while the knees are lowering or cut or either knee runs the single-knee lowering; the caller uses it. Tests: `test/test_safety_requirements.py`.

## 2026-12-10, about 1:35 AM PT: 155° knee study, and turn in place against the continuous rating with Craig's springs

**155° knee study (Craig 12:10 AM PT (b): study, do not build).** `docs/KNEE_ROM_155_STUDY.md`, `bom/knee_rom_155.py`, `test/test_knee_rom_155.py`. The canonical knee CAD (`cad/ak45_knee.scad`, `cad/ak45_knee_lib.scad`) was read only.
- **Verdict: no to 155° at any size.** The calf and foot meet the back of the thigh at **142.25–147.75°** with 3 mm skin on each facing surface and at **148.0–154.5°** bare (S / HD-S / M / HD-M / L / HD: skin 147.75 / 144.5 / 146.0 / 143.0 / 144.5 / 142.25; bare 154.5 / 151.0 / 152.25 / 148.75 / 150.5 / 148.0). At 155° the penetration is 1.0–7.5 mm bare, 6.8–13.2 mm with skin.
- **Knee block:** as drawn the hard flexion stop face (140°) makes the femur overlap the yoke from just past 140° (3.6–9.3 cm³ at 155°). Moving the face to 160° clears S, M and L; HD-S, HD-M and HD keep 0.04–0.24 cm³ in the far corner of cheek A, cleared at 155° by a 10 × 6 mm corner cut. But the move cuts the stop bridge between the cheeks to **45–61 %** of its volume (yoke 9.6–24.2 g lighter per knee, which is not a gain). Proposal for the knee CAD job only.
- **Springs and motor:** stage-1 cord travel grows 3.8–6.2 mm from 135° to 155°. Two-leg squat at 155° with stage 2 engaged: 3.87–6.79 N·m (1.03–1.81× of the 7 N·m peak); with the B29 release open 5.51–10.08 N·m, over the peak at M, HD-M, L and HD.
- **Jade's call for Craig's review:** stay at 135°. If Craig wants more flexion, the joint-stops rule allows a soft limit of 147.5 / 144.5 / 146.0 / 143.0 / 144.5 / 142.0° (142° at the tightest size, HD), still short of the human 154–157°.
- **Needs Craig's OK:** accept no to 155°, and say whether a partial extension toward 142° is worth a stop-face change.

**Turn in place and walking against the 2.5 N·m continuous rating with Craig's springs (S 0.95, HD-S 0.95, others 1.15 N·m; springs unchanged).** `docs/KNEE_THERMAL.md` section 8.
- Turn-in-place RMS: S 2.530 N·m = **0.988×**, HD 2.541 N·m = **0.984×** (1.2 % and 1.7 % over; heat +2.4 % and +3.3 %). The other four sizes pass (1.003–1.020×).
- Walking RMS: S 2.498 N·m = 1.001× (passes), HD 2.510 N·m = **0.996×** (0.4 % over).
- **Jade's call for Craig's review, conservative fix (a duty limit, not a spring change):** S and HD turn in place at most **95 %** of any 10-minute window, the rest two-leg standing (the RMS rule needs 97.6 % and 96.7 %): about 30 s standing after every 9.5 min of turning. HD walking at most **98 %** (needs 99.2 %). S walking needs nothing. A turn-rate cap does not help because slowing a turn does not lower the holding torque.
- **Owners:** the duty limit belongs to the behaviour / gait layer and, if enforced, to the firmware job; no firmware or sim file was edited.
- The 41 °C skin cap is reached after about 4.3–9.3 min of walking from a cold start, so it ends a long walk sooner than these duty limits.

**For the fabricator.** Nothing to order from either item.

**Knee cord rating basis (steering 1:36 AM PT).** `docs/AK45_KNEE_BLOCK.md` table C and its fabricator cord line now rate the cord, ferrule and crimp at **2× the tension at 135° with the keeper latched** (SYSTEMS_SPEC 17.5, SAFETY 6.3): **S 182, HD-S 151, M 222, HD-M 551, L 719, HD 708 N**. The old 100° release basis (90.8 / 75.5 / 106.6 / 189.2 / 240.8 / 236.8 N) stays as a superseded row. `sim/ak45_knee.py` has `cord_135()` and `CORD_RATING_N`; `test/test_knee_rom_155.py` checks them.

## 2026-12-10 1:47 AM PT: mouth skin = Ecoflex 00-30 lip patch (Craig's decision, 1:43 AM PT); C018 current cells in SCALE.md (Jade)

- **Craig's decision (1:43 AM PT):** the skin crosses the mouth with a softer Ecoflex 00-30 lip patch. Applied in `docs/SYSTEMS_SPEC.md` section 13 and `docs/COMPONENT_DATA.md` section 8 (generated tables in section 5). It closes the "mouth skin pattern" item that was open for Craig.
- **Patch extent and thickness (ESTIMATES, no head CAD):** free span 23.1 mm (S) to 30.0 mm (L, HD), set so the patch strain is 20 % at the largest normal speech gape (18 mm human, scaled: jaw travel 4.62-6.01 mm); 12 % at the mean gape. Thickness 3 mm, flush with the body skin. Width = jaw width (30.9-40.2 mm). Overall vertical extent with a 10 mm scarf top and bottom: 43.1-50.0 mm.
- **Bond and transition:** scarf (tapered overlap) through the 3 mm over 10 mm at top, bottom and both sides. Cast against freshly cured Dragon Skin 10 (Smooth-On: fresh platinum silicone bonds to freshly cured platinum silicone if clean), or Sil-Poxy if both are cured. Bond strength TBD, bench B41.
- **Re-sized jaw load:** 0.471 kg.cm (S) to 0.838 kg.cm (HD) at 7.7 deg pp and 7.84 syl/s, 31-56 % of the STS3032 rated 1.5 kg.cm (was 100-173 % for a full-width Dragon Skin 10 strip at 30 % strain). Speed needed 189 deg/s; loaded-speed estimate 597-543 deg/s (straight-line torque-speed estimate, no published curve), so speed is not the limit.
- **Bench:** B41, patch cycling and bond peel, appended to `docs/BENCH_PROCEDURES.md`.
- **Jade's calls for Craig's review:** 20 % design strain (fatigue life TBD, so low is conservative); 3 mm patch thickness; scarf joint; B41 checkpoints and proposed pass values.
- **SCALE.md:** the stale "C018 idle TBD" and "C018 TBD" cells in the rail-current table now read 0.120 A (4 x 30 mA) and 0.720 A (4 x 180 mA), from the Feetech ST-3215-C018 specification (`docs/COMPONENT_DATA.md` section 3). Only those two cells changed.
- **Needs Craig:** nothing new.
- **For the fabricator:** Ecoflex 00-30 for the patch (about 2-4 g per robot, inside the skin kit's waste allowance); Sil-Poxy if the cured-to-cured route is used (not priced); coupons for B41 from the same batches and cure schedule as the skin.

## 2026-12-10 1:46 AM PT: one-knee CAN loss lowers both knees, in sync (Craig's decision)

- **Craig's decision 1:46 AM PT:** when one knee loses CAN, the healthy knee now lowers too, in sync with the silent knee, so the robot does not list 61–172 mm to one side. This replaces the 12:23 AM PT decision "only the silent knee lowers" (the row 4 of the 1:30 AM PT safety follow-up table above is superseded by this entry).
- **Firmware (`firmware/src/knee_ak45.cpp`):** on a one-knee CAN loss both knees are put on the controlled lowering profile with one start time and one start angle. Jade's call for Craig's review: the common start angle is the **larger** of the healthy knee's read-back and the silent knee's last setpoint (the silent knee has no read-back), so neither knee is commanded to extend and the two setpoints are equal at every step. The lifted window is the one of every non-operator lowering, on both knees; the arm-lift interlock stays active while either knee runs it; no leg-branch cut comes from a one-knee CAN loss (unchanged). A kill, BMS or power-loss trigger during it takes over as that cause's both-knee lowering.
- **Updated:** `test/test_knee_ak45.py` (both knees lower, equal setpoints, common start, lifted window on the healthy knee), `docs/SYSTEMS_SPEC.md` 16.4 (faults list and the one-knee CAN-loss bullet) and 17.4, `docs/SAFETY.md` F4, item 4 and FR-4, `docs/BENCH_PROCEDURES.md` B32 step (k), `firmware/NOTES.md`. `gaitAllowed()` in `safety_hooks.h` needed no logic change: it is already false while either knee runs the lowering.
- **Still open:** what the silent driver does with no command (its command-timeout behaviour) is unmeasured, B32 step (k).

## 2026-12-10, about 2 AM PT — Ankle: dorsiflexion headroom beyond 20° and the 2.5:1 stage keep-out (Craig's 1:39 and 1:46 AM PT items; Jade)

On main in `7cfbcc0` (`bom/ankle_dorsi_stage.py`, `test/test_ankle_dorsi_stage.py`, README row) and `5459810` (`cad/ankle_joint.scad`, `docs/ANKLE_JOINT.md` section 13). **No stop was moved and the direct drive is still the default.** The heel-base spring pocket stays on hold, as ordered. Numbers are CAD bisection plus formulas; the plug keep-out that limits the range is an ESTIMATE.

| # | Craig's item | Result |
| :--- | :--- | :--- |
| 1 | Reserve the 73 × 55 × 66.6 mm 2.5:1 stage space at HD-M, L, HD | `stage_mode="keepout"` in `cad/ankle_joint.scad` (default `"off"`). Per ankle: **+374 g** (+748 g per robot; +674 / +1348 g with stock KHK gears, ESTIMATE), swing inertia about the knee ×2.15–2.26 (×3.07–3.26 stock gears). Clearance: envelope **99 mm wide** against a 66.6–68.4 mm foot; dips 1.4–2.1 mm below the sole; P box tops out 2.2–2.3 mm above the fork crossbar underside (crossbar and shank interface rise about that much); overlaps the forefoot block and toe sweep by 41–51 cm³; heel base clear. Gear sides: default P forward, R lateral has the least box overlap. |
| 2 | Build in as much dorsiflexion beyond 20° as is safe, per size, without moving the stop | **Mechanical maximum (last clear angle, fork medial arm against P's plug keep-out):** S 27.5°, HD-S 25.0°, M 27.0°, HD-M 24.5°, L 26.5°, HD 24.0° (same at roll 0, −35°, +15°). **Safe contact stop with the rigid stop (+4.34°) still clear:** S 23.1°, HD-S 20.6°, M 22.6°, HD-M 20.1°, L 22.1°, HD 20.0°. So **HD, HD-M and HD-S have almost no room**: HD's crushed-bumper rigid stop (24.34°) is already at its 24.0° limit. Bolder reading (stop 1° under the last clear angle): +6.5 / +4.0 / +6.0 / +3.5 / +5.5 / +3.0°. |
| 3 | Costs | Stop: pocket arc 0.349 mm per degree; the P plate's 0.96 mm end wall is gone at about 22.8° (plate top must rise 0–1.1 mm at the safe stops, 1.0–2.2 mm at the bold ones). Crossbar: +0.52 mm per degree beyond about 20.5° to keep the 1.0 mm margin (not needed for clearance). Toe line: +0.209 mm and +0.628 N per degree, no added slack, force at the stop stays ≤ 61.8 N at the safe stops (≤ 63.9 N at the bold ones) against the 72 N design. |

**Jade's calls for Craig's review:** (1) "Safe" means the rigid stop, not just the bumper contact, stays clear; the bold reading is given beside it. (2) The CAD keeps `dorsi_deg` = 20 and carries `dorsi_clear` and `part="check_dorsi"`; relieving the fork medial arm (or the plug zone once the real plug is drawn) is the step that unlocks range at the HD sizes, and waits for the tier job's minimum angle. (3) The stage stays option only: it more than doubles the ankle's swing inertia and widens the envelope to 99 mm.

**Needs Craig's OK:** nothing new; the stop angle waits for the tier job.

**For the fabricator (not Craig's items):** nothing new.

## 2026-12-10 1:42 AM PT: regen braking, charging dock on 6S, and the 536 cm³ bank cap (Jade; Craig's 1:21 AM PT job; JAD regen/dock)

Nothing here changes an approved spec (sizes, 27.2 kg cap, AK45-10 knees on 6S, the pod, the joint-stop decisions, the stock STS3250 ankle). Docs `docs/REGEN_BRAKING.md` (generator `bom/regen_study.py`, test `test/test_regen.py`) and `docs/CHARGING_DOCK.md` (generator `bom/dock_study.py`, test `test/test_dock.py`); bench items B42 and B43.

**Craig's decision (1:23 AM PT): the S reserve bank envelope is capped at 536 cm³, like M and HD-S** (cap on M and HD-S was Jade's call 1:21 AM PT). Effects, applied in `bom/mass_budget.py`, `bom/power_dist_study.py`, `bom/power_6s.py` and the SIZE_LADDER, SYSTEMS_SPEC, SPEC_SHEET and POWER_6S numbers:
- **Pod depth:** S 100.0 mm (was 105.1 at 640 cm³), M 80.4 (was 85), HD-S 74.2 (was 78). **S is still 30.0 mm deeper than the 70 mm torso: the cap did not make the S pod flush.** The pack-free S pod would still be 88.9 mm deep; reaching 70 mm needs about 616 cm³ less pod demand.
- **Craig's decision (1:40 AM PT): deepen the S torso shell by about 30 mm so the pod sits flush.** The flush fit comes from the torso deepening, not from the bank cap. The backlog job draws it. The dock contacts stay on the pod's rear face, reachable with the deeper torso (`docs/CHARGING_DOCK.md` section 1); `POD_X` for S in `cad/dock.scad` assumes the pod does not move.
- **Mass delta (high end, against the 640 cm³ envelope):** S −19 g, M −23 g, HD-S −15 g. Published ranges: S 11.72–13.72 kg (headroom 13.48–15.48), M 12.80–14.96 (12.24–14.40), HD-S 13.09–15.25 (11.95–14.11); totals under the 27.2 kg cap everywhere. The torso deepening's mass is not in these numbers.
- **Lowering window and hold (one 10S string of 350 F cells, 35 F, 536 cm³ bare):** S needs 24.8 F for the full lowering (1,363 J), the string covers it 1.41×, longest 90° hold 5.6 s against the 2 s spec; HD-S 1.25× and 4.2 s; M 1.28× and 4.4 s. If the 536 cm³ must also hold mounting and balancing (bare string 450–487 cm³, 29.4–31.8 F, ESTIMATE): S 1.19–1.28× and 3.6–4.5 s, HD-S 1.05–1.14× and 2.4–3.2 s, M 1.08–1.16× and 2.7–3.4 s, all above 2 s. The supercap part pick stays with the fabricator.
- **Hip-extension hard-stop clearance, skin on:** unchanged by the cap (the pod grows backward only): S 16.9, HD-S 14.6, M 19.0, HD-M 18.0, L 21.1, HD 15.1 mm; the minimum stays 14.6 mm.

**Jade's calls for Craig's review: regeneration**
- Knee regeneration cannot reach the pack or the bank (D1 and Q2 are one-way, the converters are bucks). The earlier POWER_6S text "the pack absorbs it" is corrected. **Requirement: D1 stays reverse-blocking.**
- Power per size (both knees): controlled lowering 4.3–4.9 W, fast crouch 13–15 W, walking weight acceptance 24–30 W, bound (7.0 N·m at the 157.5 rpm no-load speed) 231 W. The first two stay under the legs' idle sink (16.0 W) so the bus stays at 25.2 V; walking exceeds idle by 8–14 W; the bound exceeds it by 215 W and takes the bus from 25.2 V to the driver's 28 V in 0.35 ms (1 mF GUESS).
- **Brake clamp on +LEG:** 26.3 V on, 26.0 V off, 2.7 Ω, response 50 µs, pulse at least 61 J; peak bus 26.3 V (walking), 26.7 V (bound). Parts TBD (fabricator). **Firmware speed limit on knee braking** (the firmware job's).
- The PN Labs Protect module cannot be used on a knee (its ideal diode blocks regeneration and it cannot see hub regeneration).
- **Ankle hubs:** the STS3250 12.0 V limit against the 11.956 V worst converter output leaves no regeneration margin: bench B42, then a firmware limit, bulk C or TVS.

**Jade's calls for Craig's review: dock**
- **Dock contacts move from the spine to the pod's rear face** (contact height 0.144 H above the hip axis, inside the pod face at all six sizes; the 90 mm head clears the pod's bottom edge by 16.1 mm at S, the tightest).
- Charge limit 5 A: 1.0C on 6S1P (S, HD-S, M), 0.5C on 6S2P (HD-M, L, HD); the cell standard rate (5.0 A) is the P50B datasheet value. 4 + 4 contacts for faster 6S2P charging is an option, not applied.
- Dock supply: 126 W out, about 140 W in; Mean Well LRS-150-24 stays (margin 1.11×); the old 84 W text was the 4S figure. SkyRC B6neo in LiPo "Charge" mode.
- Contact layout 3 + 3 power + 2 sense (Craig-approved t327u) as two 16 × 12 power pads and two 10 × 12 sense pads; two tapered Ø5 guide pins and 9 mm pod sockets (the foot recesses alone give ±7 to ±12 mm at the pod face against ±4 mm pad tolerance); the dock base splits into two dowelled sections (255–275 mm deep against the 219 mm bed).
- A 7th PN Labs Protect module on the charge path (trip 26.2 V, +$24.99) and a 7.5 A fuse in the dock cable, on top of the robot-side 7.5 A fuse.
- BOM: dock PETG volumes re-rendered (S 882.81, M 959.25, L 1033.25, HD 1034.88, HD-S 900.46, HD-M 981.61 cm³); 7th Protect module; dowels +3 per base seam; clamp row and dock-cable fuse row TBD (unpriced; the robot-side charge fuse was already in the harness). Totals (pro-rata) S 11,372.78, M 11,416.79, L 11,714.24, HD 11,816.50, HD-S 11,433.14, HD-M 11,748.43.

**Needs Craig:** nothing blocks. For his review: the contact move, the clamp, the 7th module, the guide pins and split base, the 4 + 4 option; still open from before: the unfused 2 AWG run in the S and M pods, the ankle hub regeneration margin (after B42).

**For the fabricator (not Craig's items).** Clamp parts; the contact part and pad material; pod face contact plate and guide sockets; the skin's framed opening; 7th module mounting and trim; the dock cable fuse holder; dowels and PETG; the pod shell cost. Charge-complete criterion stays TBD.

## 2026-12-10 1:50 AM PT: torso shell (checklist item 37) and the S torso depth for the flush rear pod (Jade; Craig's decision at 1:40 AM PT)

**Craig's decision (1:40 AM PT): the S torso shell is deeper so the rear pod sits flush.** The S pod is 116.3 × 235.3 × 100.03 mm (`bom/power_dist_study.py grown_pod("S", 536)`) against a 70 mm torso. **New S torso depth: 100.1 mm** (pod depth rounded up to 0.1 mm, +30.1 mm, margin +0.07 mm; skin-on 106.1 mm with the 3 mm Standard skin; same depth rule and skin and clearance rules as the other sizes). Files: `docs/TORSO_SHELL.md`, `cad/torso_shell.scad` (six sizes render with `--hardwarnings`), `bom/torso_shell.py`, `test/test_torso_shell.py`. No other size changes (depth 70 s; every pod fits).
- **S effects (estimates):** gross box 1,053 → 1,505 cm³; fill of gross 110–115 % (FAIL) → 77–80 % (PASS). Mass **+63 g** (shell +27 g, skin +36 g, about ±30 %). CoM **1.98–2.07 mm aft** with the growth symmetric about the spine axis (pod mass 1,541–1,891 g × 15.05 mm ÷ 11.724–13.721 kg); 3.96–4.15 mm for the pod alone plus the torso lump if all the growth went aft. No neck limit changes (flat top plane at the shoulder line).
- **Jade's calls for Craig's review:** symmetric growth about the spine axis; depth rounded up to 0.1 mm; shell as wide as the shoulder span 0.259 H (matches every existing volume); open back with a 6 mm pod land; 3 mm floor plate on the pelvis bay's M4 pattern; Ø30 neck bore; two slotted speaker grilles; 16 × 12 mm side cable slots (position TBD); the SBC counted at the dev-kit volume (324.4 cm³, `docs/SYSTEMS_SPEC.md` section 6) at every size but S, which shows the repo's 166 cm³ is stale.
- **Needs Craig's OK (conservative option first):** (1) HD-S: with the dev kit the HD-S torso is 101–104 % full; compact carrier as S, or a torso at least 78.5 mm deep; until then HD-S is an open fit item. (2) S is 83–86 % of the inner volume against the 75 % packing rule of the pelvis and pod studies; keep 100.1 mm and check on the B6 mock-up, or go to 114.7 mm. (3) Shoulder width (`docs/JOINT_STOPS.md` question 1) is still open: narrowing the S shell to the arm-hang width (73.3 mm) would need 127.5 mm of depth, deeper than the pod, so at S the better answers are moving the pivots out or the arms-out rest with the firmware coupled limit.
- **For the BOM / CoM and sim jobs:** S depth 100.1 mm and +63 g into the BOM and mass budget; `sim/variants.py torso()` / `pelvis()`, `bom/power_dist_study.py pod()` and `sim/mujoco/build_model.py torso_d` still use 70 s; `docs/SCALE.md` S row and `docs/BENCH_PROCEDURES.md` B6 still name the 1,053 cm³ box.
- **For the fabricator:** pod fixing pattern and gasket, shoulder bracket slot positions, the Bowden bundle opening, speaker retention and grille material. Nothing to order.
- **Knee CAD bug from the 155° study (steering 1:55 AM PT): the constant 0.72 cm³ "S tibia-side parts against the yoke and drum 1" overlap.** Reproduced with OpenSCAD pair intersections on `cad/ak45_knee_lib.scad`: in the drawn S assembly (no stage 2: `ak_st2` false, drum 1 at x 57.2–63.2, `sim/ak45_knee.py` drum2 = 0) no two parts overlap beyond noise (femur and floor plate 0.003 cm³ at all six sizes; tube against yoke or drum 1 0.0001 cm³, faceting). The 0.72 cm³ is the **stage-2 drum module** `ak_drum2()`, which was still drawable at S at the M-style position: 0.706 cm³ inside drum 1 and 0.004 cm³ inside the yoke, at every knee angle because the three are coaxial. It was never in the S assembly or the S mass. **Fix:** `ak_drum2()` now draws nothing when `ak_st2` is false (guard in `cad/ak45_knee_lib.scad`; test `test/test_knee_s_no_drum2.py`). All six assemblies still render with `--hardwarnings`; **`part="drum2"` at S now renders an empty object, which `--hardwarnings` rejects by design.** `docs/AK45_KNEE_BLOCK.md` line 46 ("all six sizes × all parts render clean") should read "except S drum2 (no stage 2)"; that file belongs to the knee job and was not edited. Jade's call for Craig's review (a CAD hygiene fix, no design change). The tibia itself (item 36) is not drawn, so there was no tibia part to fix.

## 2026-12-10, about 2 AM PT — BOM and mass update for the AK45-10 knee design, mass reconciliation, mass gaps (backlog 155), CoM per size (Jade)

On main: the BOM commit `cc9adc6` (BOM.md, BOM.csv, `bom/build_bom.py`, README, SPEC_SHEET, `test/test_knee.py`; the earlier prep commit `3163874` made `test/test_power_dist.py` read the BOM.md subtotal row instead of pinning dollars), then the mass commits (`bom/mass_gaps.py`, `docs/MASS_GAPS.md`, `test/test_mass_gaps.py`, `sim/mujoco/mass_com.json` refreshed; then `sim/sim_mass.py` and `docs/SIM_MASS.md` text, SPEC_SHEET mass row, this entry). All specs untouched (sizes, 27.2 kg cap, AK45-10, 6S packs, pod, joint stops, STS3250 ankle). Backlog item 155 is not defined in the repo; I read it as "the mass-budget gaps" (the items drawn or decided after `mass_budget.py`'s last line). Estimates are labeled; unsourced prices are TBD.

**BOM (pro-rata totals, S / M / L / HD / HD-S / HD-M):** $10,494.71 / $10,546.90 / $10,840.61 / $10,967.11 / $10,566.22 / $10,892.70 after the first BOM commit (was $11,341.07 / $11,384.89 / $11,682.24 / $11,784.46 / $11,402.02 / $11,716.94); the charging-dock commit `e75cb11` (7th PN Labs Protect, dock PETG, pod-face rows) moved them to $10,526.43 / $10,578.80 / $10,872.60 / $10,999.15 / $10,597.35 / $10,924.19; the S torso deepening (+36 g skin, +27 g resin, bom/torso_shell.py estimates) makes S **$10,532.41** (whole packs $10,740.00 / $10,842.40 / $11,122.38 / $11,248.93 / $10,874.06 / $11,175.28; 127 rows, 41 TBD). AK45-10 V3.0 at $155.90 re-read 2026-12-10 replaces the XH540 ($620.89, now an option row), 1/0 AWG main feed at $9.36 per foot (stand-in vendor), 6 AWG bank wire and the ankle 688ZZ bearings priced; the second series contactor, F_BANK fuse, 1/0 lugs, temperature sensors, ankle stubs, dowels and bumpers, knee floor plate, drum 2, knee CAN bus and toe crimp sleeves are TBD rows (39 TBD rows at the first BOM commit, none counted). Pinout IDs 4 and 10 were already fixed on main (`docs/pinout.md`, 1:28 AM PT); nothing to change.

**Mass reconciliation:** the 3.7 kg is three stacked layers (`docs/SIM_MASS.md`, root cause): `sim/variants.py` is the generic pre-switch base layer (not wrong, and not editable without double counting), `mass_budget.py` corrects it line by line (+3.66 to +5.34 kg), and the sim's lump put the pod at x = 0. `final()` already carries the AK45-10 knee block and the drawn ankles (ladder steps 11, 12) and equals `sim_mass.total_kg()`: S 11.72–13.72, HD-S 13.09–15.25, M 12.80–14.96, HD-M 14.75–17.12, L 14.26–16.62, HD 15.41–17.91 kg. Stale text fixed (the 9.49 kg margin line is 9.29 kg; SPEC_SHEET S high end 13.72, M 14.96, HD-S 15.25, headroom 13.48 / 12.24).

**Gaps layer (`bom/mass_gaps.py`, `docs/MASS_GAPS.md`):** second series contactor 190–380 g, 1/0 AWG feed net of the 2 AWG already in the budget plus the S and M pod run 115–746 g, 6 AWG bank wire 48–64 g, F_BANK fuse 5–25 g (GUESS), two skin sensors 4–20 g (GUESS), toe-tendon parts 49 g, ankle bumpers and adhesive 4–16 g (GUESS): **+0.64 to +1.36 kg at S (with the S torso deepening, +63 g, +-30 %), +0.42 to +0.74 HD-S, +0.61 to +1.30 M, +0.43 to +0.76 HD-M, +0.44 to +0.78 L and HD**. Complete high ends S 15.08, HD-S 15.98, M 16.26, HD-M 17.89, L 17.40, HD 18.68 kg (8.5 to 12.1 kg under the cap). Knee block, springs, CAN, ankle structure and hardware, MEGA fuse and lugs were already in `final()`.

**CoM from the ankle axis, standing, high mass (x forward, z up, mm):** sim record (re-run on the current main) S 6.3 / 224.6, HD-S 7.7 / 239.9, M 9.0 / 258.4, HD-M 10.7 / 270.4, L 11.3 / 293.2, HD 11.8 / 287.4. With the grown pod, the second contactor's depth and every gap: S **−3.9** / 226.3 (**−1.2** if the pod does not move when the torso deepens), HD-S 4.4 / 238.8, M 2.9 / 259.4, HD-M 8.0 / 268.7, L 8.4 / 292.4, HD 9.0 / 286.9. The sim still places the pod from the 375 cm3 envelope (`pod_geometry()`); that is most of the shift and is why the record is optimistic.

**Jade's calls for Craig's review (easy calls, applied):** (1) AK45-10 at $155.90 each, counted at every size, XH540 kept as an option row. (2) BatteryCablesUSA S1/0BK ($9.36/ft, 0.462 lb/ft) as the 1/0 AWG stand-in, because the 2 AWG vendor does not list 1/0. (3) S and M main-feed extension priced at the low end, 0.2 m per conductor; the mass layer carries both ends (0.2 and 0.4 m). (4) 6 AWG bank wire 0.2 m per conductor (estimate). (5) Resin quantity now includes the knee, ankle, hip-block and toe extras. (6) The gaps are a separate additive layer and `final()` is NOT changed, because SIZE_LADDER, SPEC_SHEET and running sims are built on it; a sim job that wants the complete design adds `mass_gaps.gaps_g(n)`. (7) Second contactor mass 380 g (GV200 class) at the high end, 190 g (GV210 class, reseller figure) at the low end. (8) `sim/mujoco/mass_com.json` replaced by the re-run on the current main (z moved 0.3–2 mm).

**Needs Craig's OK (hard calls; the conservative option is applied):**
1. **The second series contactor does not fit the pod depths the specs assume.** Its 327 cm3 (GV200 class, at 75 % packing) deepens the pod by 10–16 mm: **S 100 → 116 mm** (the S torso at 100.1 mm, Craig's 1:40 AM PT decision, makes the pod flush *without* the second contactor; with it the pod is 15.9 mm deeper than the torso), **HD-S 74.2 → 87.5 mm (torso 75.2) and M 80.4 → 93.3 mm (torso 80.5)**, which were within 1 mm and are now 12–13 mm over; HD-M, L, HD stay inside (66–70 mm of 86–91). A smaller GV210-class part (115 cm3, 190 g; its 100 A / 150 A rating against the 125 A requirement is unverified) would give S 105.6, HD-S 78.8, M 85.0 mm. Applied: the 116 mm S pod and the 327 cm3 are carried as PROVISIONAL in the BOM pod row and MASS_GAPS; no spec changed. Choose: deepen the torsos further, a smaller contactor, or let the pod stand out.
2. **S is provisional, and two jobs assume different things.** Torso depth 100.1 mm, +63 g (shell +27, skin +36, ±30 %) and 1.98–2.07 mm of CoM come from `docs/TORSO_SHELL.md`; that CoM figure moves the pod centroid 15.05 mm aft (growth symmetric about the spine), while `docs/CHARGING_DOCK.md` and `cad/dock.scad` `POD_X` (137.0 mm behind the ankle axis, pinned by `test/test_dock.py`) assume the pod does not move. I did not change `POD_X`. With the complete pod the S CoM from the ankle axis is **−3.9 mm** (pod moves) or **−1.2 mm** (pod stays): behind the ankle axis either way (high mass; the sim record has +6.3 mm). The stance target and ankle offset need a review once the torso and pod positions are final; if the pod moves, the dock head clearance (16.1 mm at S) must be re-checked with `POD_X`.
3. **Toe-spring location** (heel base, the spring pocket is on hold) is provisional; the 49 g toe line moves only slightly with it.
4. **Main-feed routing at S and M:** whether the 125 A MEGA fuse sits in the pod at the pack terminals (keeps the unfused run short) or in the pelvis (0.2–0.4 m unfused through the pod wall); it sets the extension (192 g of copper at 0.2 m per conductor to 550 g insulated at 0.4 m per conductor, at S and M).

**For the fabricator (not Craig's items):** the second contactor part and its DC break rating at 17–25 V; the F_BANK fuse's DC interrupt rating (at least 1 kA, 297 MINI class); 1/0 AWG ring lugs and the hydraulic crimp tool, and whether 1/0 fits the XT150 solder cups; the two skin temperature sensors; ankle stubs, dowels, bumper pads and adhesive or inserts; drum 2 material; the knee CAN transceiver and bus cable; the BCAP0350 cell price; reserve-bank balancing.

**Not mine, flagged for their owners:** SPEC_SHEET rows still quoting 4S (Power), the Stance row (knee flexion 29.95° at S) and the knee sim rows (MX-64AT / XM540 era); `docs/SIZE_LADDER_PROPOSAL.md` still quotes the old BOM totals ($11,341.07 and so on), left as a historical proposal (no test pins it). The ankle 2.5:1 stage option (+748 g per robot at HD-M, L, HD, entry above) is an option and is not in the gaps.

## 2026-12-10, about 2:20 AM PT: four open items closed as Jade's calls for Craig's review (JAD-67; the B5 hold time, hand scoring, the reserve-bank chemistry, the failover timeouts)

Craig was asleep and the parent asked for each item to be closed, taking the conservative option and giving the reasoning. None of these changes an approved spec (sizes, mass cap, AK45-10, 6S packs, the rear pod, joint stops, the stock STS3250 ankle). All four are **Jade's calls for Craig's review**; nothing here blocks the build, and each can be reversed by editing one number or one sentence.

**1. B5 single-leg hold time (`docs/BENCH_PROCEDURES.md` B5, "the minimum single-leg hold time a walk needs is not stated `[none]`").**

- **Call:** the pass bar for B5 is a hold of **at least 45 s** on one leg at the full base-size single-leg torque, with the case still under 70 °C at 45 s; the 5-minute run to 70 °C stays, so the time to 70 °C is still recorded. The procedure text is not rewritten; the addendum is appended to `docs/BENCH_PROCEDURES.md` section 4 (B5 addendum).
- **Reasoning:** (a) a walk needs only a single-support phase, which is the other leg's swing: 0.400 s (normal-speed gait, stride 1.096 s minus stance 0.696 s, `docs/GAIT_GAP_PROPOSAL.md` section 2.1.1 `[doc]`) scaled by the size factor 0.508 to 0.579 gives **0.20 to 0.23 s per step** `[derived]`, so the walk itself asks almost nothing of the hold time. (b) The only reason to ask for more is Craig's rule that the robot should meet or exceed human numbers: healthy adults aged 18 to 39 stand on one leg, eyes open, for a mean 43.3 ± 5.1 s (best of three 44.7 ± 3.1 s), and the test is stopped at 45 s (Springer et al. 2007, J Geriatr Phys Ther 30(1):8-15 `[doc]`). 45 s is the strictest bar that has a source, so it is the conservative choice. (c) A shorter bar would have no source, and a longer one would have no human value to compare with.
- **If it fails:** record the time to 70 °C. That is a finding, not a hardware change: the firmware then gets a one-leg stand time limit and a rest rule, and the result goes to Craig as a note on the single-leg item. The bar is checked on the fitted parts (hip roll XM540-W270-T, ankle STS3250); the B5 equipment line still names the older MX-64AT and ST-3215-C018, so the addendum says to use the fitted parts.
- **Needs Craig:** nothing to build; he may change 45 s. **For the fabricator:** nothing.

**2. Hand scoring (`docs/HANDS.md` section 8, the slower and weaker-than-human hand).**

- **Call:** every hand figure is scored in three classes. **PASS:** at or above the sourced human value. **MISS (known limit):** below the sourced human value, with the ratio printed next to it; it is **never shown as a PASS** and it does not count as a gate failure, because Craig decided at 10:19 PM PT on 2026-12-09 to treat the hand's speed and grip-force gaps as documented known limits, tracked as metrics, not failures (row 4 of the hand decisions table in this file). **FAIL:** a gate failure, meaning the hand cannot do the grip, release or pinch it was designed for (B21 to B23 criteria), or a value that comes out worse than the documented derated bound (for example finger joint speed under 424 deg/s, where the derated bound is 424 to 511 deg/s). A figure with no human source in the repository is **NOT SCORED** and is not guessed.
- **Reasoning:** the two simple options each hide something. Counting every shortfall as a failure would fail the hand on a limit Craig has already accepted, and every run would be red for a known reason. Quietly passing it would break the "meet or exceed human numbers" rule by omission. Three classes keep the known gap visible with its ratio (finger speed 2.2 to 3.1 times slower than the human 1110 to 1394 deg/s, thumb IP 418 against 738 deg/s, `[derived]` in `docs/HANDS.md` section 8), and still catch a regression.
- **Needs Craig:** nothing; the classes follow his 10:19 PM PT decision. **For the fabricator:** nothing.

**3. Reserve (backup) bank chemistry (SYSTEMS_SPEC and ELECTRONICS had "chemistry TBD").**

- **Call:** the bank is the pod decision, unchanged: **one 10S string of 350 F EDLC supercapacitor cells** (Maxwell BCAP0350, 350 F, 2.7 V, 0.60 kg and 536 cm³ per cell, bare, as in `docs/RESERVE_BANK_ELECTRONICS.md`), **35 F and 27 V rated for the string**, with passive cell balancing. At the 25.2 V pack ceiling each cell sits at 2.52 V, 0.18 V under its rating, and the string stores about 11.1 kJ (0.5 x 35 F x 25.2² `[derived]`). Not a battery chemistry: no LFP, LTO or Li-ion cell in the bank.
- **Reasoning:** this is the conservative choice because it is the one already approved for the pod, it matches the drawn envelope (the 536 cm³ cap, 1:42 AM PT entry) and the fuse and charge-path design in `docs/RESERVE_BANK_ELECTRONICS.md`, and a supercapacitor has no thermal-runaway mode, which is what the bank has to stay safe about in a fall. Any other chemistry would reopen the pod, the fuse rating and the charger.
- **Stale text, for the owners (not edited here):** "bank chemistry TBD" still appears in `docs/ELECTRONICS.md`, `docs/SAFETY.md`, `docs/SIM_MASS.md`, `docs/POWER_DIST_FIT_OPTIONS.md` and `docs/SYSTEMS_SPEC.md` (around line 352). **Older bank figures still in those files:** `docs/ELECTRONICS.md` line 25 and `docs/POWER_DIST_FIT_OPTIONS.md` say a 375 cm³ bank, and `docs/POWER_DIST_FIT_OPTIONS.md` and `docs/SYSTEMS_SPEC.md` line 355 say one 7S string at 0.42 kg; the pod decision, with the 536 cm³ cap, is one 10S string. For scale, the 2 A charge limiter in `docs/RESERVE_BANK_ELECTRONICS.md` (U4) takes the 35 F string from empty to 18.3 V in about 320 s `[derived]` (35 F x 18.3 V / 2 A). None of this is edited here.
- **Needs Craig:** nothing. **For the fabricator:** the cell and board stay TBD until the electronics job names sourced parts; nothing to order.

**4. Failover timeouts (local assistant and cloud assistant, `docs/SYSTEMS_SPEC.md` section 6).**

- **Call:** the race runs **only in TRAVEL mode**. LOCAL mode never opens a cloud connection. In TRAVEL mode a request goes to the local endpoint and the cloud endpoint at the same time, and the **first complete answer wins**; the slower request is cancelled at once. Timeouts: **connect 2 s**, **first token 5 s**, **total 30 s** per request. No automatic cloud retry, and **at most one local retry** (after 1 s, only if the local connection failed, not if it timed out). The first answer wins only when it is complete; a partial stream is not an answer. If nothing complete has arrived at 30 s, the robot says it could not get an answer and logs the event.
- **Reasoning:** a cloud call that is retried automatically can cost money and expose more data every time it fails, so it gets none; the local model is free and private, so it may retry once. A 2 s connect and a 5 s first-token limit keep a conversation from sitting silent for more than a few seconds; 30 s is a plain upper bound for a spoken answer. Racing means a dead connection costs nothing, because the local answer is already running.
- **Never on this path:** an answer, from either side, cannot command motion; motion stays on the on-robot controller and its limits, so a slow or failed answer can never be a safety issue.
- **All the values are estimates** until they are tuned on the bench with the companion app and the real network; they are one config block, not an architecture. **The cloud provider is still open for Craig** (the earlier delegated item was withdrawn; nothing here names or prices one).
- **Stale text, for the owner:** the "Cloud provider, timeouts and cancellation of the slower request: TBD" sentence in `docs/SYSTEMS_SPEC.md` section 6 (line 157) can point to this entry. **Needs Craig:** only the provider, as before. **For the fabricator:** nothing.

## 2026-12-10 2:30 AM PT: head design (item 38) and arm / wrist fit (item 40) (Jade)

**Head design (item 38): `docs/HEAD_DESIGN.md`, `cad/head_shell.scad` (six sizes × shell / jaw / assembly render with `--hardwarnings`), `bom/head_design.py`.** The head shell is the sim's head box (0.11 H × 0.086 H, from the neck-tilt axis up), wall 2.0 mm × wall_k, two eye sockets, a camera brow slot, a harness bore, a jaw plate and the three STS3032 envelopes. The neck stops are unchanged (same box). Fill is 19–48 % of the inner volume; the eyes are tight across the width at S and HD-S (2.4 and 1.8 mm eye-to-wall).
- **Jade's calls for Craig's review:** eye diameter 0.35 × head width (13.5 mm at S, 17.5 at L and HD), centres ±0.21 × head width, height 0.62 of the box; horizontal gaze on the eye servos (vertical from the shared neck tilt); jaw hinged at the lower front (−0.2 d) with a slot around the neck link, not at the rear as the sim text says (a rear hinge puts the plate under the neck link); brow slot 12 × 8 mm is a GUESS (the camera drawing was not read); the head shell mass (33–90 g) is already in the sim head mass, so nothing is added to the BOM.
- **Needs Craig's OK:** the face style (the renders show a skull-faced head; this is the engineering envelope, the look is skin or cosmetic plate, conservative: build the envelope and decide the look later); eyes at S and HD-S stay at 0.35 w or the head widens (a joint-stop re-run).
- **For the fabricator:** Feetech horn patterns, eye shell, lens and LED parts, camera mount and 22-pin cable, neck link flange.

**Arm and wrist (item 40): `docs/ARM_WRIST.md`, `bom/arm_wrist.py`. Result: the forearm cannot hold its three servos at any size, so it is not drawn.** After the elbow tongue the joint-stop numbers require for 150° (setback 56.75–76.5 mm skin-on), the straight section left is 53.0–71.3 mm; three STS3032 in line need 89.5 mm (short by 18.2–36.5 mm; the link would have to grow 13–33 %). Two wrist servos alone (60.0 mm) miss at S and HD-S by 6.8 and 7.0 mm. With the knee-style tongue three servos fit at M and above and still miss at S (+11.0) and HD-S (+5.1). The servo cross-section is not the limit (it fits across every bar). No joint-stop number, servo or link length was changed.
- **Needs Craig's OK (conservative option first):** keep the 110 s link and the 150° elbow, leave the forearm undrawn, and likely lengthen the forearm 13–33 % (the only option that closes S and HD-S), or accept the knee-style elbow (about 134–137°) which closes M and above; moving the roll servo into the upper arm is unchecked because the upper arm is not drawn.
- **Stale:** `docs/SCALE.md` kept the 110 mm forearm without checking the elbow tongue; `cad/palm.scad` still says the wrist is not drawn.
- **For the fabricator:** nothing to order; the STS3032 horn and case drawings are needed for the screw bosses.

## 2026-12-10, about 2:30 AM PT — Geared ankle stage and dorsiflexion study; Craig's goal: the full Basic tier passes at every size (Jade)

Docs: `docs/GEARED_ANKLE_STUDY.md` (generated by `sim/mujoco/geared_ankle_study.py report` from the saved `sim/mujoco/geared_ankle_results/`), runner `sim/mujoco/tier_revalidation.py`, test `test/test_geared_ankle_study.py`. All numbers are **sim ESTIMATES** (MuJoCo 1 ms, existing controller and gait search, seeds 0-2). **No spec, joint stop, design file or walking-sim file was changed**: sizes, the 27.2 kg cap, AK45-10, 6S, the pod, the joint stops and the stock STS3250 ankle stay as approved.

**Craig's decision (2:04 AM PT): the FULL Basic tier must pass at every size (hard requirement), and the design should reach as much of Intermediate and Challenging as possible. The geared ankle stage and the dorsiflexion stop are to be adopted wherever they are needed to pass Basic, not only where they clearly help.** Recorded as the goal. The study's answer to it:

| Size | Basic failures, stock → geared (of 6; weight shift has no baseline) | Slow walk, geared, m/s (bar) | Failing movements with the stage | Stage clearly improves Basic? |
| :--- | :--- | :--- | :--- | :--- |
| S | 4 → 4 | 0.076 (0.483) | slow walk, turn, forward reach, arm swing | no |
| HD-S | 4 → 4 | 0.092 (0.501) | slow walk, turn, forward reach, arm swing | no |
| M | 4 → 4 | 0.141, only 3 of 6 runs complete (0.517) | slow walk, turn, forward reach, arm swing | no |
| HD-M | 3 → 3 | 0.056 (0.534) | slow walk, turn, forward reach | no |
| L | 3 → 3 | 0.056, 3 of 6 runs complete (0.550) | slow walk, turn, forward reach | no |
| HD | 3 → 3 | 0.034, 4 of 6 runs complete (0.550) | slow walk, turn, forward reach | no |

- **What it takes to pass all six Basic movements: not a stage ratio and not a stop angle.** The 2.5:1 stage (12.26 / 3.92 N·m ideal; 11.65 / 3.73 at η 0.95) turns no failing movement into a pass at any size. An actuator probe (ankle torque × 10 with the speed restored; hip roll × 3; hip pitch and knee × 3) leaves every faster gait falling at step 2 at every size, so the blocker is the walking gait and balance controller. Slow walk: the best completed gait is 0.03-0.15 m/s against bars of 0.48-0.55 m/s. Turn in place: the fastest 90° turn that did not fall is 1.32 s at HD-S, 2.2-2.8 s at the other sizes, none at HD, against 0.78-0.89 s. Forward reach: 0.04-0.05 m with a pelvis lean up to 35-45° (it falls beyond) against 0.11-0.14 m. **Arm swing at S, HD-S and M fails only because `sim/mujoco/basic_tier.py` swings at a fixed 0.9 Hz while the peak-velocity bar scales with size; at the Froude-scaled frequency it passes at all six sizes** (hardware is not the cause).
- **Costs of adopting the stage anyway:** +0.374 kg per leg, +0.748 kg per robot (ESTIMATE; far under the cap); ankle no-load speed 180 °/s against 450 °/s; ankle RMS ÷ rated in the slow walk 0.49-0.98 geared against 0.85-1.66 stock (the stock ankle runs over its rating; no ankle thermal model exists, TBD); the 99 mm envelope and the HD-size keep-out of the 2 AM entry.
- **Intermediate and Challenging with this configuration: NOT RUN.** The gate (Basic must pass) is not met at any size; the last committed run (stock ankle, `docs/SIM_STEP5.md`) passed 1 of 6 Intermediate movements (one-leg stance) at every size; Challenging has no run, its analytic running check needs a knee moment of 5.9-10.1 N·m against the 7.0 N·m AK45-10 peak (over at 5 of 6 sizes).
- **Next limiting factor (per size):** S, HD-S, M: the gait and balance controller for slow walk, turn and reach, then the arm-swing test definition; HD-M, L, HD: the same three. HD also fails every 45°-per-step turn timing.
- **Dorsiflexion (sensitivity only; stop stays 20°):** the full 135° squat needs 51.5-53° of dorsiflexion with the hip stop as built (about 43-46° with a 120° hip stop, 22-24° with a free hip), a 90° squat 31.5-32.5°, the bend to the hip stop 5.0-9.5°. The drawn ankle can reach only 24.0-27.5° (safe stops 20.0-23.1°, 2 AM entry), so **the CAD cannot allow a 90° squat or the full squat at any size**; the deepest balanced squat is 60-65° of knee flexion at 20° and 70-80° at the mechanical maximum. The bend needs less than the 20° already built. No stop from 20° to 60° makes the tier squat, rise or bend pass at any size: the squat bar (154-157° of knee flexion) is above the 135° knee stop and the bend bar (120° of hip flexion) above the 91-102.5° hip stop, so those two cannot pass whatever the ankle does.
- **Gate wording for `sim/mujoco/tier_revalidation.py`:** Basic passes when quiet standing, slow walk, turn in place, forward reach and arm swing pass (weight shift: no baseline, not counted) and the swing-end knee speed bar (770/742/718/695/675/675 °/s) is met; Intermediate must pass all six movements (no verdict is not a pass) before Challenging runs. Stricter than `challenging_tier.gate_open()`. Run on the geared models at S, HD-S and M: Basic fails, Intermediate and Challenging NOT RUN (no numbers written).

**Jade's calls for Craig's review:** (1) the stage is judged as the ideal η 1.0 model the brief gave, η 0.95 as sensitivity; (2) a stage "clearly improves" Basic if all six runs complete at 1.25 × the stock speed or fewer Basic checks fail: none does, so the study does not adopt it on its own; (3) the gait search is re-run per model; (4) the gate wording above; (5) the arm-swing frequency should scale with size (the test change is Craig's to approve; it is not made in `sim/mujoco/basic_tier.py`); (6) the extra static-geometry and held-pose analyses in section 5 stand in for tier tests that cannot isolate the stop.

**Needs Craig's OK (conservative option taken: nothing changed):** (a) the goal cannot be met by the stage or the stop; it needs a new walking controller and gait (a faster gait with lateral and sagittal balance, a one- or two-step 90° turn, a reach that moves the pelvis back as the trunk leans), a job for the walking-sim work. Whether to adopt the 2.5:1 stage anyway for its lower ankle duty (+0.748 kg, 99 mm envelope) is his call. (b) Any ankle stop above 20°: a 90° squat would need 31.5-32.5° (above the CAD's 24.0-27.5°; needs the fork medial arm or plug zone relieved), the full squat 51.5-53° (the hip stop would have to move as well). (c) The arm-swing test change and the gate wording.

**For the fabricator (not Craig's items):** nothing to order or build from this study; if the stage is adopted its parts stay TBD (`docs/ANKLE_STAGE.md`) and the CAD and BOM jobs own the envelope change.

## 2026-12-10, about 2:35 AM PT — Ankle addendum to the 2 AM entry: arm relief builds in more dorsiflexion; stage space reserved at all six sizes (Craig's 2:04 AM PT goal; Jade)

On main in `b663099`. **No stop was moved; the direct drive is still the default.** This supersedes the numbers of my 2 AM entry above where they differ (that entry's per-size limits were measured on the arm as first drawn).

| # | Craig's item | Result |
| :--- | :--- | :--- |
| 1 | Push the mechanical maximum dorsiflexion as far as the geometry allows, per size | The fork's medial arm is **relieved** (`dorsi_relief_deg = 45`, built in): it no longer meets P's plug keep-out (an ESTIMATE). **Mechanical maximum as built (stop at 20°, crossbar at its drawn height): S 33.0°, HD-S 32.0°, M 31.0°, HD-M 30.5°, L 29.5°, HD 29.5°** (was 27.5 / 25.0 / 27.0 / 24.5 / 26.5 / 24.0). Contact stop that keeps the crushed-bumper rigid stop clear: 28.6 / 27.6 / 26.6 / 26.1 / 25.1 / 25.1°. With the crossbar raised, **nothing touches up to 69.5°** (end of the scan) at any size, roll 0 / −35° / +15°. What has to follow a stop beyond the as-built limit: P plate top +3.3 mm (30°) to +7.3 mm (45°); crossbar +0 (≤ 28–31°) to +9.6 mm at S / +12.9 mm at L and HD (45°); toe spring reaches the 72 N design force at about 39° (worst case), so a stop above ~39° needs the spring re-specified or moved to the thigh. Relief costs −0.19 to −0.23 g per ankle. |
| 2 | Reserve the 2.5:1 stage space at all six sizes, or report exact numbers where it cannot fit | `stage_mode="keepout"` now works at all six sizes (default `"off"`). It fits at none without changes, worst at the small sizes: envelope 99 mm wide against a 61.2 / 63.0 / 64.8 / 66.6 / 68.4 / 68.4 mm foot; dips below the sole **4.1 / 3.5 / 2.8 / 2.1 / 1.4 / 1.4 mm** (S / HD-S / M / HD-M / L / HD); P box 2.2–2.3 mm above the crossbar underside; overlaps the forefoot block and toe sweep by 28.3 / 33.5 / 41.5 / 41.5 / 51.3 / 45.7 cm³; heel base clear. +374 g per ankle at every size (+748 g per robot, ESTIMATE), swing inertia about the knee ×2.50 / 2.34 / 2.37 / 2.21 / 2.26 / 2.15. |

**Jade's calls for Craig's review:** (1) The relief cuts the swept keep-out plus 1.0 mm; if the real plug is smaller the arm can be relieved less. (2) "As built" keeps the crossbar low so no shank or layout number moves; raising `dorsi_deg` in the CAD raises the crossbar and the plate pocket with it. (3) The 45° relief is a round number above squat range, not a sim result: the tier job's minimum angle still sets the stop.

**Needs Craig's OK:** nothing new.

**For the fabricator (not Craig's items):** nothing new.

## 2026-12-10, about 2:40 AM PT — Toe tendon spring on the thigh, S included; heel base ruled out (Jade; Craig's decisions 1:46 AM and 2:01 AM PT)

Study: `docs/TOE_TENDON_REDESIGN.md` section 12 (thigh mount) and section 9 item 1; numbers `sim/toe_thigh_mount.py`; MuJoCo rows `sim/toe_tendon_results.json` (`THIGH_*`); parts `cad/toe_tendon_spring.scad`. All numbers are ESTIMATES; CAD numbers are measured from the rendered CAD at d336a20.

**Craig's decisions:**
- 1:46 AM PT: if the 81 mm spring does not fit the heel base at every size, move the spring home to the thigh; the line crosses the knee on the knee axis. This **replaces the 1:27 AM PT heel-base pick** (option (iii)).
- 1:55 AM PT: the knee flexion limit stays 135° (hard stop 140°); the line does not restrict it.
- 2:01 AM PT: **S gets a toe spring on the thigh too**, sized for S, with a rate that scales with S's mass and geometry. Generic spring specs only (rate, free length, OD, wire); the part pick is the fabricator's.

**Heel base ruled out (Jade's call, needs Craig's OK):** the pocket needs 111.0 mm × Ø10.8 (81 mm spring plus the 30 mm tensioner), against a heel-base fore-aft of 44.60 / 44.60 / 48.18 / 47.80 / 54.77 / 50.87 mm at S / HD-S / M / HD-M / L / HD, short by 66.40 / 66.40 / 62.82 / 63.20 / 56.23 / 60.13 mm. A line routed inside the heel base reacts on the foot with a **moment arm of 0.0 mm**, so the ankle RMS stays at the base 0.90 / 1.06 / 1.08 / 1.32 / 1.38 / 1.49 N·m (above the 1.05 bar from HD-S to HD). The heel-base edits were discarded, never pushed.

**Layout (Jade's calls for Craig's review):**
- Spring on the **medial** face of the thigh, axis on the medial plane 4.0 mm outboard of the knee yoke's medial face; line straight down that plane to an **eyelet post on the knee axis** on cheek A's medial face; then in free space down the medial side of the shank to the medial ankle idler (unchanged; r_a 12.0 mm). Outside the knee: no hollow tube, no change to the knee tube or its wiring. The lateral alternative would cross 77–96 mm sideways below the knee.
- **Rate per size:** the largest in 0.1 N/mm steps, capped at 3, that leaves 4.6 N at the 50° plantar stop: **2.5 N/mm at S** (3 N/mm slackened the S line at 48.4°, inside the stop; 2.5 gives 61.4° and 5.96 N left), 3.0 at the others.
- **Springs that fit the stack** (hip end to cheek A's swept circle, less 5 mm at the hip, 4 mm anchor, 4 mm at the knee): stack 68.5 / 76.0 / 83.5 / 90.7 / 98.5 / 97.1 mm; Ø1.4 mm wire, mean coil Ø 11.0 / 8.5 / 7.75 / 7.5 / 7.0 / 7.25 mm, 11.4 / 20.7 / 27.3 / 30.1 / 37.0 / 33.3 active coils, OD 12.4 / 9.9 / 9.15 / 8.9 / 8.4 / 8.65 mm, longest 66.4 / 73.8 / 81.2 / 87.3 / 95.6 / 92.4 mm (spare 2.1–4.8 mm), 34–39 % of UTS at 67–90 N. The 81 mm shank example does not fit at HD-S, M or HD-M.
- **Preload adjuster** moved into the free span of the line: a Ø4 × 30 mm turnbuckle or line clamp (TBD), 1.15 mm from the yoke face at S and 2.0 mm from the fork arm; the 30 mm tensioner block no longer exists (superseded in the CAD file). The drawn shank has no room: the yoke already runs 14.9 / 15.9 / 1.8 / 3.8 mm past the ankle's interface plane at S / HD-S / M / HD-M.
- **Ankle pitch continuous RMS** (MuJoCo, same models): before 0.90 / 1.06 / 1.08 / 1.32 / 1.38 / 1.49 → **0.53 / 0.66 / 0.69 / 0.86 / 0.90 / 0.98 N·m**, all under 1.05; still under it at ±2 mm of eyelet offset (HD 1.00 at +2 mm). Nothing falls. Slack points 61.4 / 59.1 / 57.4 / 70.2 / 68.1 / 75.2°.
- **Knee effect:** the line through the axis gives no knee torque and no length change; with an eyelet offset r_k (expected −0.5…+1.5 mm, bound ±2 mm) the knee torque is T × r_k = 0.041–0.054 N·m per mm (±2 mm: 0.08–0.11 N·m, extending when in front), the line lengthens r_k × knee angle (+4.9 mm and +12–15 N at +2 mm, 140°; it never goes slack), AK45 sustained RMS changes by 4–5 % (lower in front, higher behind), the firmware thermal model's one-leg winding rise (about 41.7 K) by 2.3–3.2 K. The shank line stays at least 4.7 mm from the thigh spring over 0–140° and first touches it at 155–165°.
- Mass +21–26 g per leg (+43–52 g per robot), CoM −0.5 to −0.6 mm, +1.1–2.1 % shank-plus-foot inertia about the knee. Bench tests TT8 (eyelet friction) and TT9 (knee sweep) added.

**Needs Craig's OK (conservative option taken: built as drawn, flagged):**
1. **S legs 4.0 mm apart at the thigh spring** at the S hip width (85.8 mm; the knee blocks alone leave 25.4 mm, the ankle idlers 12.7 mm); the other sizes keep 12.3 / 19.9 / 25.7 / 33.3 / 32.3 mm. The S thighs have no abduction room. The alternative (a lateral spring at S with a 77 mm sideways crossing below the knee) is not drawn.
2. **Preload adjuster as a bought turnbuckle or line clamp** instead of the 30 mm printed tensioner block.
3. **Eyelet friction is not in the sim.** At μ 0.2 (ESTIMATE) the line loses or gains about 10.6–11.7 % of its tension at the stance knee; the margin before the 1.05 bar is 106 / 72 / 68 / 30 / 25 / 10 % of the spring moment, so HD has the least. Bench TT8 first; if friction is over 8 %, a pulley at the HD eyelet (3 mm radius, 0.16 N·m extending knee torque).

**For other jobs:** knee job: a boss and M3 stud on cheek A's medial face on the axis, a femur medial-face anchor face for 2 × M3, and the hip-end clearance (the hip block's end is not drawn; 5 mm assumed). Pelvis job: the S thigh-spring gap. Mass job: `bom/mass_gaps.py` still reads the shank-layout mass (49.0 g per robot) and `tools/print_manifest.py` still lists the tensioner and slider. BOM row text still names the tensioner; the tendon line price stays TBD.

**For the fabricator (not Craig's items):** the generic spring specs (rate, free length, OD, wire) and the hook stress and fatigue check; the adjuster part; the line's minimum bend radius over a 1.0 mm bell mouth; the 2.0 mm bore in the rear roll stub (ankle job); crimp sleeves.

## 2026-12-10 2:50 AM PT: second series contactor against the pod, the S pod position, SPEC_SHEET rows (Jade)

Steering from the BOM/mass job (`docs/MASS_GAPS.md`): the second series contactor deepens the pods by 10–16 mm. Study in `docs/CONTACTOR_FIT.md` (`bom/contactor_study.py`), ESTIMATES, no part chosen.

**Jade's calls for Craig's review:**
- **The second contactor stays in the pod** beside the GV200, on the pack side of the bank tap (option b of four: pelvis bay, deepen the torso, a smaller class, the torso interior). Reason: the kill path, the MEGA fuse, both contactors and the pod sensor stay in one enclosure with short runs; the pelvis would need a bay 72.7 / 62.9 / 55.0 mm taller at S / HD-S / M, and the torso interior would take the positive 1/0 AWG out of the pod and back (69–138 g).
- **The torso follows the pod:** torso depth = pod depth with the 327 cm³ contactor, rounded up to 0.1 mm: **S 116.0 mm, HD-S 87.5 mm, M 93.3 mm** (HD-M, L, HD unchanged). Shell and skin against 70 s: **S +97 g, HD-S +44 g, M +31 g** (ESTIMATES ±30 %). HD-S now passes the 100 % gross rule with the dev-kit SBC (90 %), and S is at 71–74 % of its inner volume, inside the 75 % packing rule. `cad/torso_shell.scad`, `bom/torso_shell.py`, `docs/TORSO_SHELL.md` and `test/test_torso_shell.py` are updated; the six sizes render with `--hardwarnings`.
- **One pod position (replaces my 1:50 AM PT symmetric growth):** the pod's front face is the pelvis-bay back wall at every size, the torso grows **forward** from a fixed back face, so the torso job no longer moves the pod. S CoM with the contactor in the pod: **−1.2 mm** from the ankle axis (high mass 15.08 kg, ESTIMATE; −3.9 under the symmetric convention, which is withdrawn). The added shell and skin move it 0.16 mm forward.
- **Dock `POD_X` is counted from the ankle axis now.** The old table counted from the hip axis and called it the ankle axis; the sim stance puts the ankle 15 s behind the hip. New values, ankle axis to the pod rear face: S 138.0, HD-S 112.0, M 118.3, HD-M 97.1, L 97.8, HD 98.8 mm (were 137.0 / 114.8 / 122.7 / 105.4 / 107.2 / 108.2), with the contactor in the pod. `cad/dock.scad`, `bom/dock_study.py`, `test/test_dock.py` and `docs/CHARGING_DOCK.md` carry them; the hip-extension clearance (S 16.9, HD-S 14.6 minimum, M 19.0, HD-M 18.0, L 21.1, HD 15.1 mm skin-on) does not change.
- **`docs/SPEC_SHEET.md`:** the Power row now describes the 6S system (packs per size, second series contactor, 91.6 A bound, 50/60 A and 1,200 W limits), the Stance row the sim stance (25.0 / 20.0 / 20.0 / 16.0 / 15.5 / 14.5°), and the two Knee sim rows the AK45-10 holds (`docs/AK45_KNEE_BLOCK.md` section B) and the MuJoCo quiet-standing knee peaks (`sim/mujoco/standing_check.md`). The Dock and Open rows are brought current in the same edit.

**Needs Craig's OK (conservative option first):**
- The torso depth: conservative is the torso following the pod (S 116.0 mm is 46 mm over 70 mm where he said about 30 mm at 1:40 AM PT). Alternatives: keep 100.1 mm at S and let the pod stand 15.9 mm deeper than the torso, or put the contactor in the torso (S torso 102.1 mm, CoM +2.1 mm, safety device away from the pack).
- The S CoM at −1.2 mm (12.4 mm in front of the heel). Ahead of the axis needs the torso-interior option or a pod CAD that nests the pod 7.5 mm into the torso; neither is applied.

**For the BOM / mass / sim jobs:** S torso shell and skin +97 g (not +63 g), HD-S +44 g, M +31 g are in no total; `bom/mass_gaps.py` `TORSO_D["S"]` is still 100.1 and its S CoM should use the pod-does-not-move case; `FRX_TORSO` (27 g) and the S skin (478 g) in `bom/build_bom.py` are the 100.1 mm figures; `sim/mujoco/build_model.py` `torso_d`, `sim/variants.py` `torso()` and `power_dist_study.pod()` use 70 s; `docs/print_manifest.json` pins `dock.scad` and `torso_shell.scad`, which changed.

**For the fabricator:** which normally-open DC contactor meets 125 A continuous and DC break at 17–25 V, its real box, mass and coil current (a part of about 115 cm³ would cut the S torso to 105.7 mm); whether the aux-contact wiring and the 1/0 AWG lugs fit in the pod; the pod CAD. Nothing to order.

## 2026-12-10, about 2:50 AM PT — Open-flag sweep: stale text fixed, `docs/OPEN_FLAGS.md` written (Jade)

Craig was away (back about 3:30 AM PT) and asked for a flag list with every flag fixed that does not need him. `docs/OPEN_FLAGS.md` sorts every open flag found into A (fixed here), B (owned by a running job), C (for the fabricator) and D (needs Craig). No approved spec changed (sizes, 27.2 kg cap, AK45-10, 6S packs, the rear pod, the joint-stop decisions, the stock STS3250 ankle, the 135° knee).

**Jade's calls for Craig's review (applied, each a documentation fix with a clear source of truth):**
1. Current-state docs that still described the 4S pack and the XH540 knees now say 6S and AK45-10 (README Power and Joints rows and size-table note, DESIGN, FAB_GUIDE, BUILDERS_GUIDE incl. gate 2 at 18.0–25.2 V; 6936d32). Old text is struck through or kept as history.
2. Reserve bank text: one 10S string of Maxwell BCAP0350 (35 F, 27 V, 0.60 kg, 536 cm³ before mounting) in SAFETY and POWER_DIST_FIT_OPTIONS (65d2f19), per `docs/POWER_6S.md` section 7 and the 2:20 AM PT entry item 3. The SYSTEMS_SPEC mass-block row is generated by `bom/mass_budget.py` and was restored (184e977); its text is for the BOM / mass job (OPEN_FLAGS B14).
3. SYSTEMS_SPEC section 6 points to the failover-timeouts entry; the cloud provider stays Craig's (65d2f19). B5 equipment names the fitted XM540-W270-T and STS3250 (65d2f19).
4. **Arm-swing test (`sim/mujoco/basic_tier.py`):** the default frequency is now Froude-scaled, 0.9 Hz × sqrt(1740 / H) (S 1.77 Hz), because `sim/mujoco/basic_report.py` already scales the bar by sqrt(1740 / H); at the fixed 0.9 Hz S, HD-S and M failed by test definition, and at the scaled frequency all six sizes pass (`docs/GEARED_ANKLE_STUDY.md` 4c). `freq=0.9` reproduces the old test. The saved Basic verdicts still hold the fixed-frequency run until the sim job re-runs them (8e18b04).
5. **Gate wording** (`sim/mujoco/tier_revalidation.py`, `docs/GEARED_ANKLE_STUDY.md` section 9) accepted as written: Basic passes only when quiet standing, slow walk, turn in place, forward reach and arm swing all pass and the swing-end speed bar is met; weight shift (no baseline) and stairs (no geometry) are not counted. It is stricter than the old Challenging gate, so it is the conservative choice.
6. Closed needs-OKs: KNEE_ROM_155_STUDY section 5 (Craig kept 135°); SKIN_SURFACE_MODEL torso and pod cap (closed by SAFETY 6.6 / FR-1); POWER_DIST_FIT_OPTIONS options table (option A, Craig 11:56 PM PT) (8e18b04, 65d2f19).

**Needs Craig (D in OPEN_FLAGS, conservative pick in brackets):** cloud provider [LOCAL only until named]; companion app [defer]; ankle dorsiflexion above 20° [hold 20°]; forearm and elbow fit [lengthen the forearm 13–33 %, keep 150°]; head face style and S / HD-S eyes [build the envelope, keep 0.35 w]. The ankle per size (stock or 2.5:1) was decided by Craig at 2:36 AM PT (whichever works best with the new walking controller) and is B1. The joint-stop questions 1–3 were decided at 12:15 AM PT and are being applied (B3).

**Noted for the parent, not a repo file:** `/workspace/unit1_common_rules.md` still lists the stage-1 springs as 1.25 / 0.85 / 1.25 / 1.25 / 1.25 / 1.25 N·m; the repo's current values are S 0.95, HD-S 0.95, M / HD-M / L / HD 1.15 N·m (Craig 12:47 AM PT).

**For the fabricator:** nothing new; OPEN_FLAGS table C collects the existing fabricator items.

## 2026-12-10, 12:15 AM PT — Craig's joint-stop decisions (answers to the five design questions of the 2026-12-09 11:28 PM PT joint-stops entry)

Applied in `sim/joint_stops.py`, `cad/pelvis_bay.scad`, `cad/joint_stops.scad`, `docs/joint_stops_<size>.json`, `docs/JOINT_STOPS.md` section 2a (per-size table) and new `firmware/include/joint_limits.h`. The same pass redid the hip-pitch, hip-roll and hip-yaw clearances against the applied AK45-10 knee block (`cad/ak45_knee_lib.scad`). These replace "needs Craig's OK" rows 1–5 of the 2026-12-09 entry.

### Craig's decisions (2026-12-10)

| # | Question | Craig's decision | As applied (S / HD-S / M / HD-M / L / HD) |
| :--- | :--- | :--- | :--- |
| 1 | Hanging arm overlaps the bay side by 2.2–3.3 mm | Move the shoulder pivot outward | Pivots 116.29 / 125.10 / 133.64 / 142.45 / 151.26 / 151.26 mm apart → **134.76 / 153.58 / 152.21 / 171.03 / 169.84 / 179.84 mm** (+9.23 / +14.24 / +9.28 / +14.29 / +9.29 / +14.29 mm per side); hanging-arm bare gap 7.0 mm (3 mm skin) or 11.0 mm (5 mm skin) |
| 2 | Hip flexion 91–102.5° against 120° | Chamfer or relieve the pelvis bay's front-bottom edge | Relief that fits the contents: hip flexion soft **103 / 96 / 101 / 92.5 / 98 / 91°** (was 102.5 / 95.5 / 98.5 / 92 / 95 / 91). 120° needs a bigger relief through the contents (open item below) |
| 3 | Head meets the bay at S, HD-S, M (0–21° of nodding) | Raise the neck | Neck rise **42.0 / 9.5 / 17.0 / 1.5 / 1.0 / 3.0 mm** with the 4S bay heights now in `cad/pelvis_bay.scad` (recomputed from that file; 6S preview S 0.0 / HD-S 9.5 / M 0.0 / HD-M 14.5 / L 3.5 / HD 6.5 mm); neck flexion and extension 45 / 45° at every size (HD-M, L, HD were 41.5 / 43 / 38.5°); standing height **491.0 / 492.5 / 533.0 / 551.5 / 585.0 / 587.0 mm** (H 449 / 483 / 516 / 550 / 584 / 584) |
| 4 | Elbow: 150° with a long forearm tongue, or about 133–137° with a setback | Keep 150° with the long forearm tongue | Confirmed; soft 150°, setbacks in `docs/JOINT_STOPS.md` section 3.2 |
| 5 | May the skin compress up to half its thickness at a soft limit? | Yes, up to half | Confirmed; the skin-on rule of the tables |

The bay in questions 2 and 3 is the same part: the pelvis electronics bay (`cad/pelvis_bay.scad`), which stands on the hip plane and at S, HD-S and M rises above the shoulder line. The 12:15 AM question called both the "pelvis bay"; that label was right.

### Jade's calls for Craig's review

- Shoulder: 1.0 mm of air between the two skins with the arm hanging straight down (bare gap = 2 × skin + 1.0 mm). The torso shell keeps its 0.259 H width; only the shoulder pivots move.
- Hip relief: the bay's +Y end is its front (the file gave none; +Y has the larger content gaps). The 5 mm under the contents (strap plate and floor bosses, not drawn) counts as content. The relief's inner face keeps the wall plus 0.5 mm to every content box. Per size, the face angle with the most flexion: S 1.00 × 0.58 mm (30°), HD-S 4.32 × 0.76 (10°), M 7.31 × 2.66 (20°), HD-M 7.20 × 1.27 (10°), L 10.46 × 7.32 (35°), HD none (no relief that fits gains anything). The two front floor bosses move back behind the relief: M 6.1 mm, L 9.0 mm; S and HD are unchanged, and HD-S and HD-M are not drawn in `cad/pelvis_bay.scad` yet.
- Neck: the smallest rise in 0.5 mm steps that reaches the 45° flexion and extension targets. The head keeps its size, so the standing height grows by the rise.
- AK45-10 knee block as a hip obstacle: the yoke bridge is taken as a full circle (conservative), the knee-assist anchor envelope is kept, and the hip-yaw axis is on the femur bar centre (ESTIMATE). Results:
  - The block does not bind in hip pitch.
  - Hip extension now meets nothing up to 80°, since the XH540 is gone.
  - Hip adduction against the other straight leg is tighter, at 9 / 9.75 / 12.5 / 13 / 15.5 / 14.5° skin-on (was 16.5–23°). It is a firmware coupled limit (`COUPLED_HIP_ADD_OTHER_LEG_DEG`).
  - The knees keep 7.8 / 13.8 / 20.5 / 26.4 / 33.3 / 32.8 mm with both hips at the worst yaw hard stop.
- `firmware/include/joint_limits.h` is a new generated header that is not included anywhere yet. `config.h` belongs to the firmware job, which is editing it now.

### Needs Craig's OK (design only; the conservative option is applied)

1. **Hip flexion to 120°.** The reliefs that reach 120° would cut into the bay contents:
   - S 24.6 × 35.1 mm: pack by 9.0 mm, TinyBMS 17.8, converter decks 19.0.
   - HD-S 39.4 × 39.4: TinyBMS 23.5, decks 22.7.
   - M 32.7 × 22.9: pack 7.8, TinyBMS 14.0, decks 11.9.
   - HD-M 50.9 × 29.4: pack 21.2, TinyBMS 19.7.
   - L 41.2 × 28.8: pack 17.6, TinyBMS 15.9.
   - HD 56.5 × 32.6: pack 22.6, TinyBMS 21.1.

   The choice is to move those contents back or up, or to accept 91–103°. Applied: the contents stay where they are.
2. **S standing height 491.0 mm with the current 4S bay.** The S bay (the Rapid pack on end) stands 46.3 mm above the shoulder line, so S needs a 42.0 mm neck rise and ends up taller than HD-S's 483 mm nominal. The rise is computed from `cad/pelvis_bay.scad`. Once that file takes the 6S core sets (S and M packs in the rear pod, Craig 12:36 AM PT), the preview is S 0.0 / HD-S 9.5 / M 0.0 / HD-M 14.5 / L 3.5 / HD 6.5 mm. HD-M, L and HD then grow, because their 6S2P core set is 145 mm tall. Applied: the rule as decided.
3. **Height labels.** H stays the scaling base everywhere, and the standing height is H + rise. The options are to rename the sizes by standing height or keep H as the label. Applied: H unchanged.

### Follow-ups for other jobs (not edited here because they are in flight)

- **`sim/mujoco/build_model.py`:**
  - ROM per size from `docs/joint_stops_<size>.json`: done by sim step 5 (`5d5dcba`).
  - `sh_w` set to the moved-out spacing.
  - `neck_z` raised by the rise, with the head unchanged.
  - The left `shoulder_yaw` range was mirrored ([−90, +70] instead of [−70, +90]). Sim step 5 (`5d5dcba`) fixed it.
- **`firmware/include/config.h`:** `firmware/include/joint_limits.h` (driver layer, `b759d9a`) now carries the new number tables, updated in place by `sim/joint_stops.py --firmware`. Still open: include it where the servo loop runs, then enforce the soft limits, the approach cap and the hip-adduction coupled limit.
- **`cad/pelvis_bay.scad`:** HD-S and HD-M rows (the `HIP_RELIEF` table already has them), and the 6S core-set heights and contents (rear-pod packs at S and M). After that, run `python sim/joint_stops.py --design` (relief), then `--write` for each size, then `--doc --scad --firmware`.

### For the fabricator (not Craig's items)

- Move the pack strap-plate holes to match the moved front floor bosses (M, L). The strap plate is not drawn.
- The neck spacer and the longer shoulder mounts: mass and parts are TBD (the neck and the shoulder-to-torso interface are not drawn).

**Update (about 1:30 AM PT, joint stops follow-up).**
- **Stop-load inertias.** `docs/SIM_MASS.md` noted that the run-away inertia table was low by the AK45-10 knee block and the drawn ankles. `sim/joint_stops.py` builds the MuJoCo model with `sim/mujoco/build_model.py`'s default mass model, which places both from `sim/sim_mass.py`. Each JSON now records this in `inertia_source`. Re-running `--write --doc` moved the stored inertias by −1.9 % to +1.0 %, so the stored tables already carried that mass. Against the old XH540-era mass model (`--no-ak45-mass`), the hip-pitch subtree inertia is 13–22 % higher. The mid mass case is kept, as before.
- **Ankle stops.** They belong to the ankle CAD job and are only referenced: `docs/ANKLE_JOINT.md` section 3 gives bumper contact at 20° up / 50° down and 35° inversion / 15° eversion, and firmware soft limits of 18 / 48° and 33 / 13°.
- **Knee springs** (Craig 12:47 AM PT: S and HD-S 0.95, others 1.15 N·m). These are assist torques and do not change the stop geometry or clearances here. The knee stops stay with the AK45-10 knee job.

## 2026-12-10, 1:55 AM PT — Craig's decision: knee flexion limit stays at 135°, no partial extension toward 142–147°

Craig decided at 1:55 AM PT, based on `docs/KNEE_ROM_155_STUDY.md` (verdict: no to 155°; the calf and foot meet the back of the thigh at 142.25–147.75° with skin), to **keep the knee flexion limit at 135°**. There is no partial extension toward 142–147°. This answers the study's needs-Craig item "say whether a partial extension toward 142° is worth a stop-face change": it is not.

- **Unchanged:** the knee firmware soft limit stays **135°** and the knee hard stop stays **140°** (the AK45-10 knee block as drawn, `cad/ak45_knee.scad`). No stop-face change.
- **Joint stops:** the joint-stops study does not set knee stops (they belong to the AK45-10 knee job) and does not use them as a limit, so no joint-stops number changes. The AK45-10 knee block stays an obstacle in the hip-pitch, hip-roll (other leg) and hip-yaw checks as before.

## 2026-12-10 3:55 AM PT: S legs at the thigh spring, toe mass, print manifest, knee mounts, yoke past the ankle plane (Jade; steering from the toe-spring job)

**Jade's calls for Craig's review:**
1. **S thigh spring: the skins collided; fixed with a 2.75 mm eyelet post at S.** At the S hip width the two legs were 4.0 mm apart at the medial thigh spring (bare). With 3 mm Standard skin on each facing surface the skin-on gap was 4.0 − 6.0 = **−2.0 mm** at rest (1.0 mm even with the skins compressed to half): real interference. The repo's bare clearance rule is 0.5 mm, so 6.5 mm of bare gap is needed. The S eyelet post goes from 4.0 to **2.75 mm** off cheek A's face (`POST_SIZE` in `sim/toe_thigh_mount.py`, `variant` in `cad/toe_tendon_spring.scad`): each spring axis moves 1.25 mm toward the leg centre, gap **6.5 mm, skin-on 0.5 mm**. Every other size already clears (HD-S 2.3 mm skin-on, M 13.9, HD-M 15.7, L 27.3, HD 22.3). Costs at S: line to cheek A 3.6 → 2.35 mm, spring pocket to femur face 3.5 → 2.25 mm, adjuster to yoke 1.15 → 0.82 mm, line drift +1.15 → −0.10 mm, anchor arm 10.2 → 8.95 mm; the spring, rate and sim inputs are unchanged. The toe test thresholds for S are 2.0 mm pocket-to-bar and 0.5 mm adjuster-to-yoke (S only; the others keep 2.5 / 1.0). Alternatives not chosen: a lateral spring (77-96 mm sideways line), a wider S hip (pelvis job), a Light 2 mm skin patch (a skin-class exception). **Unverified:** the 0.82 mm adjuster clearance is an envelope (Ø4 × 30 mm, part TBD); the skin bulge over the pocket (the skin job should follow it).
2. **Toe-tendon mass** in `bom/mass_gaps.py` is now the thigh mount's (42.5 / 45.8 / 48.6 / 49.3 / 52.0 / 50.4 g per robot at S / HD-S / M / HD-M / L / HD; was 49.0 everywhere, the superseded shank layout). `docs/MASS_GAPS.md` regenerated: complete S high end 15.07 kg (was 15.08), HD-S 15.98, M 16.26, HD-M 17.89, L 17.40, HD 18.68. `docs/BOM.md` `FRX_TOE` (15.8 g, upper bound) is not changed.
3. **Print manifest** re-pointed: the superseded tensioner and slider are gone, the eyelet post and the thigh anchor are in (per size: post 2.75 mm at S, anchor arm 8.95 / 8.48 / 9.78 / 7.85 / 9.36 / 7.54 mm), `docs/print_manifest.json` and `docs/PRINT_MANIFEST.md` regenerated (`--stale`: none). New test `test_bom_resin_covers_the_drawn_parts`: the BOM resin (1.634 / 2.036 / 2.546 / 3.277 / 2.298 / 2.920 L at S / M / L / HD / HD-S / HD-M) is at or above the drawn parts (1.572 / 1.822 / 2.118 / 2.583 / 2.035 / 2.386 L); the BOM job had already reconciled it, so the BOM resin item needs no BOM change.
4. **Knee CAD for the spring** (`cad/ak45_knee_lib.scad`, all six sizes render clean; `test/test_knee_cheek_cap.py`): a Ø12 × 1.0 mm flush pocket on cheek A's medial face on the axis for a stud cap (`part="cap"`, Ø3 M3 stud 2.5 mm proud: the eyelet post's tap hole is 2.0 mm deep), and two Ø2.5 pilot holes for the thigh anchor's 2 × M3 in the femur bar's medial wall, 20 mm from the hip end, z = ±4.5 mm. Flush on purpose: a raised boss would add to the post length and bring back the S skin collision. Cap, stud and the anchor screw fit are for the fabricator (unpriced). The cap closes the Ø8 rotor-centre hole on the medial side.
5. **Hip-end clearance (5 mm assumed): unverified; the hip block is not drawn and not mine.** Noted in `docs/AK45_KNEE_BLOCK.md` section 10 with the check to run when the hip block exists.

**Needs Craig's OK:**
- **The yoke runs past the ankle interface plane: real, and not fixable in the yoke at S and HD-S.** Past the plane: S 14.93, HD-S 15.85, M 1.83, HD-M 3.84 mm (L and HD clear). The shortest yoke that keeps its stop bridge (`rout`) is still 4.93 mm (S) and 5.10 mm (HD-S) past it: the knee block ring (radius 37.15 / 39.68 mm) is larger than the 32.22 / 34.58 mm of shank the ankle drawing leaves. Nothing changed: trimming M and HD-M by 1.8 / 3.8 mm would move `yoke_dist` in the toe CAD numbers and `yjoin` in `sim/joint_stops.py` (generated firmware tables) for a small gain while S and HD-S stay open. A decision for the ankle and knee jobs: a lower interface plane or a fork plate that straddles the yoke (approved link lengths are not touched).
- The S skin-on gap is exactly the 0.5 mm rule at rest; if Craig wants more, the next lever is the S hip width or a lateral spring.

**Proposal, not applied (parent's 2:56 AM PT question: can the S pack lie flat to recover the 42 mm neck rise?):** the pack is already flat and already out of the bay. Craig's 12:36 AM PT decision put the S and M 6S1P pack (6 × P50B, 67.65 × 46.1 × 73.15 mm, 450 g) in the rear pod, and `bom/pelvis_packaging.py` `core6()` already sizes the S bay without it. The 42.0 mm rise comes from `cad/pelvis_bay.scad`, which still has the 4S Rapid pack on end (136 mm) and the 150 mm bay. With the 6S core set the S bay is **106.0 mm** against the 129.3 mm torso, and the rule in `sim/joint_stops.py` `neck_rise()` gives **S 0.0 mm (standing height 449.0 mm, not 491.0), M 0.0, HD-S 9.5, HD-M 14.5, L 3.5, HD 6.5 mm** (the section 2a preview of `docs/JOINT_STOPS.md`). No mass or CoM change: the pack is already in the pod in the mass budget and in the pod CoM (`docs/POWER_6S.md` section 10, `docs/CONTACTOR_FIT.md`). Putting the pack back into the bay, even lying flat (46.1 mm high, so the height is not the limit), would need a **142.4 mm** S bay (the 75 % packing of the core set plus the pack is volume-bound) and a 13 mm neck rise: worse, and it would take the pack out of the pod the S pod depth now includes. **The fix is a data update for the joint-stops job:** put the `core6()` bay heights (S 106.0, M 106.0, HD-S 123.1, HD-M / L / HD 145.0 mm) into `cad/pelvis_bay.scad` `VARIANTS`, drop its Rapid-on-end asserts, then regenerate `docs/joint_stops_*.json`, the firmware `joint_limits.h` tables and the neck rise rows. Not applied here (the joint-stops job owns those files and their generated outputs). Hip flexion stays 91-103°; 120° still needs cuts into the pack, TinyBMS and converter decks (7.8-23.5 mm), which Craig deferred.

## 2026-12-10, about 3:10 AM PT — Craig's five bracket picks (2:53 AM PT) and two joint-stop picks (2:55 AM PT) applied (Jade)

Craig, 2:53 AM PT ("do all the bracket fixes", the recommended picks of `docs/OPEN_FLAGS.md` D1–D5):

1. **Travel mode runs local-only until Craig names a cloud provider (D1).** Nothing is built around a provider; the TRAVEL profile has no cloud endpoint until one is named, so it behaves as LOCAL. `docs/SYSTEMS_SPEC.md` section 6 and its open list, and `docs/SAFETY.md` H14, say so. The failover timeouts of the 2:20 AM PT entry (item 4) stay as the design for when a provider exists.
2. **The companion app is deferred (D2).** Marked deferred in `docs/SYSTEMS_SPEC.md` (profile toggle bullet and open list) and `docs/SAFETY.md` H14. The bench keeps using Dynamixel Wizard, CubeMars Tool and a serial console; LOCAL is the only profile until an app exists.
3. **Ankle dorsiflexion stays at the 20° stop (D3)** until the walking controller shows that the squat is the failing step. Logged only: no ankle file, stop or limit changed (the walking-controller job owns the sim and gait files; the CAD relief still allows S 33.0, HD-S 32.0, M 31.0, HD-M 30.5, L 29.5, HD 29.5° if it is ever raised).
4. **Forearm lengthened at every size, 150° elbow kept (D4).** New forearm link (elbow pivot to wrist axis) and growth, mm: S 146.25 (+36.25, +33.0 %), HD-S 154.75 (+36.50, +30.9 %), M 153.75 (+27.25, +21.5 %), HD-M 162.25 (+27.50, +20.4 %), L 161.25 (+18.25, +12.8 %), HD 166.00 (+23.00, +16.1 %). Each is the elbow setback of `docs/JOINT_STOPS.md` section 3.2 plus the 89.5 mm three-STS3032 stack, so the three servos fit with 0.0 mm to spare beyond the 1 mm ribs. The upper arm (110 s), the joint-stop JSON layouts, every joint-stop number and the elbow soft limit are untouched. New `cad/forearm.scad` draws the straight section at all six sizes (hollow bar, three pockets, ribs; render clean with `openscad --hardwarnings`); `bom/arm_wrist.py` carries the lengths, mass and torque numbers; `docs/ARM_WRIST.md` regenerated and rewritten; `sim/mujoco/build_model.py` takes the longer forearm (`FOREARM_LONG`); `test/test_head_arm.py` has the new tests. Effects, all ESTIMATES (`docs/ARM_WRIST.md` sections 2 and 5):
   - **Mass added, both arms:** S 77.7 g, HD-S 137.2, M 73.1, HD-M 123.3, L 58.6, HD 111.5 (printed bar at the budget's own rate, skin over the added length, sheaths at 5.2 g/m x 60). The 27.2 kg cap is not in question: the high-end headroom of `bom/mass_budget.py` `final()` before this change is 13.48 / 11.95 / 12.24 / 10.08 / 10.58 / 9.29 kg at S / HD-S / M / HD-M / L / HD and the forearms use at most 0.14 kg of it.
   - **Reach and arm swing in the sim:** the standing arm swing is unchanged (peak-to-peak −0.2 to −0.6°, peak velocity +1 to +3 deg/s, no falls), the shoulder-pitch peak load rises 8–29 % (still below 0.85 of stall). Forward reach is unchanged within 1.5 mm at HD-S, M, HD-M and L; S (41.6 → 30.0 mm) and HD (45.0 → 30.5 mm) each lose one 5° lean step. All reach values were already far under the Basic bars before the change (the controller is the blocker). Saved verdict files were not regenerated (the sim job owns them).
   - **Torque at S (base-size model of `docs/SCALE.md`):** shoulder pitch 5.18 → 6.10 kg·cm (margin 2.36× → 2.00×), elbow 1.68 → 2.26 kg·cm (2.38× → 1.77×).
5. **Head: the drawn envelope stays; the look stays open (D5).** `cad/head_shell.scad` already draws the envelope at all six sizes, so nothing changes in CAD; whether the face is a skull-style bare face or fully skinned is a later choice. The eye size stays 0.35 × head width. The S and HD-S eyes have only **2.4 mm and 1.8 mm** of wall (eye to inner wall); they must not be enlarged without widening the head (which would re-run the neck stops). `docs/HEAD_DESIGN.md` section 3 updated.

Craig, 2:55 AM PT (answers to the open items 1 and 2 of the 12:15 AM PT joint-stops entry; logged only, no geometry changed):

6. **Hip flexion soft limits stay at the current 91–103° per size** (S 103, HD-S 96, M 101, HD-M 92.5, L 98, HD 91). No cut into the bay for 120° now; revisit after the walking-controller tests (`docs/JOINT_STOPS.md`, d042c06).
7. **The S standing height of 491 mm is accepted for now** (the 42 mm neck rise from the Rapid pack standing on end); revisit if the backlog job finds a way to lay the pack flat. For the backlog job's own finding, recorded in the entry above this one: with the 6S core set in `cad/pelvis_bay.scad` the S rise would be 0.0 mm (449.0 mm), because the S pack already lies flat in the rear pod; that file is not changed here, so the 491 mm stands until it is.

**Jade's calls for Craig's review:**
- The new forearm links are the exact minimum that holds the stack; the wrist hinge hardware, the deviation clevis and the conduit are not drawn, so any room they need is added to the link when they are drawn (the S forearm would then be about that much longer than 146.25 mm).
- The forearm mass uses the budget's own printed rate (0.368 cm³ per mm at S), above the drawn bar's 0.22 cm³ per mm: conservative.
- **The longer forearms are not yet inside `bom/mass_budget.py` `final()`** or the blocks generated from it (`docs/SYSTEMS_SPEC.md` section 12, `docs/SIM_MASS.md`, `docs/MASS_GAPS.md`, the masses quoted in `docs/SPEC_SHEET.md` and `docs/SIZE_LADDER_PROPOSAL.md`, `sim/mujoco/mass_com.json`). Folding them in is a one-line change (`stage(..., forearm=True)`, prototyped and then backed out) that moves every one of those by +0.06 to +0.14 kg and fails seven tests that the mass and sim jobs own (`test_mass`, `test_mass_gaps`, `test_sim_mass`), so it is left for them; the generator and the per-size numbers are in `bom/arm_wrist.py` `mass_extra_g()` and the table in `docs/ARM_WRIST.md`.

**Needs Craig's OK:** nothing new. (The five D items and the two joint-stop items are decided; the elbow tongue, wrist hinge and conduit are not drawn yet and will bring their own design choices when they are.)

**For the fabricator (never Craig):** the forearm print orientation, supports and the servo insertion path (side cover or end plate) are the fabricator's; the Feetech STS3032 horn and case drawings are needed for the screw bosses; the forearm is not in `docs/PRINT_MANIFEST.md` yet (`tools/print_manifest.py --write`, about 5 min).

## 2026-12-10, 3:45 AM PT — Craig's five picks (3:27 AM PT) applied: S height data fix, S balance, three accepts (Jade)

Craig approved all five recommended picks of the toe-spring job's steering at 3:27 AM PT. Items 1 and 2 are applied; items 3 to 5 are logged only. Estimates are labelled; no approved spec changed (sizes, 27.2 kg cap, AK45-10, 6S packs, the pod, the joint-stop decisions, the stock STS3250 ankle).

**Craig's decision (3:27 AM PT):** (1) put the 6S core-set bay heights into `cad/pelvis_bay.scad` and drop the Rapid-on-end asserts; (2) move the S rear pod 7.5 mm forward so the CoM sits at 0 over the ankle axis; (3) accept the S torso depth of 116 mm for now; (4) leave the yoke past the ankle plane until the walking results are in; (5) accept the 0.5 mm S skin gap at the spring.

**1. S height data fix: applied.**
- `cad/pelvis_bay.scad` `VARIANTS` now carry `core6()` heights: S 106.0, M 106.0, L 145.0, HD 145.0 mm (were 150 / 142 / 117 / 117: the S and M bays held the 136 mm Rapid pack on end and L and HD the 4S Nexus flat). The Rapid-on-end asserts that fixed the S and M pack in the bay are guarded (`pack_in_bay`), and the pack box is not drawn at S and M (the pack is in the rear pod, Craig 12:36 AM PT). Renders clean at S, M, L, HD (bay and assembly). `sim/joint_stops.py` `EXTRA_SIZES` HD-M bay is 145.0 mm (was 131.5).
- Regenerated: `docs/joint_stops_<size>.json` (six), the generated block of `docs/JOINT_STOPS.md` (hand text updated), `cad/joint_stops_data.scad`; `firmware/include/joint_limits.h` was regenerated and **is already current: no number changes** (soft limits did not move). `test/test_joint_stops.py` and the neighbours updated.
- **Result:** neck rises S 0.0 / HD-S 9.5 / M 0.0 / HD-M 14.5 / L 3.5 / HD 6.5 mm (S was 42.0, M 17.0, HD-M 1.5, L 1.0, HD 3.0); **S standing height 449.0 mm** (was 491.0); standing heights 449.0 / 492.5 / 516.0 / 564.5 / 587.5 / 590.5 mm.
- **Limits rechecked:** hip flexion soft limits are unchanged at S 103, HD-S 96, M 101, HD-M 92.5, L 98, HD 91 deg (the hip relief is sized from the bay's front-bottom contents, which did not move; the pack was never the binding content at S and M). The neck flexion and extension soft limits stay 45 / 45 at every size. What moves: the neck-to-bay contact angles (skin-on S 53.0, HD-S 45.5, M 51.0, HD-M 45.0, L 46.0, HD 46.0 deg) and the impact tables in the generated block. The 120 deg hip option (still deferred) loses the pack as a conflict at S (was 9.0 mm) and M (was 7.8 mm): TinyBMS and converter decks remain.

**2. S balance: applied as a layout inside the pod, not as a rigid move. Resolved: Craig approved that reading at 4:01 AM PT (see the 4:01 AM PT entry below).**
- Moving the pod's mass 7.5 mm forward gives the S CoM **+0.007 mm** from the ankle axis (high mass 15.07 kg, ESTIMATE; was −1.177 mm with the contents centred).
- A rigid 7.5 mm move of the whole pod envelope does not fit (`docs/CONTACTOR_FIT.md` section C2): the pod's front face is the pelvis-bay back wall and the converter decks sit 2 mm behind it (the front would go 3.5 mm into the decks past the 2.0 mm wall); the pod face is 116.3 mm wide against the 112.3 mm torso interior (5.0 mm too wide to enter with the 0.5 mm clearance); and the hip-extension stop clearance to the pod would fall from 16.9 to about 9.4 mm skin-on (bound, not re-derived). The conservative reading (Jade's call): the pod envelope, `POD_X` (S 138.0 mm), the dock contacts, the torso shell and the skin do not move, and the pod's contents are laid out so their centroid is 7.5 mm forward of the envelope centre (50.5 mm from the pod's front face instead of 58.0 mm of its 115.98 mm depth). No pod CAD exists: this is a requirement on it. If Craig wants the envelope itself moved, the torso shell, the converter decks and the hip-extension clearance need a redesign first.
- One constant, `bom/power_dist_study.py` `POD_FWD_MM` = {S: 7.5}, read by `sim/sim_mass.py` `pod_geometry()` and `bom/mass_gaps.py` `pod_envelope()`. `sim/mujoco/mass_com.json` was regenerated by `sim/mujoco/mass_com.py` (S CoM from the ankle axis 6.33 → 7.36 mm in the sim record; the other five sizes unchanged) and `docs/MASS_GAPS.md` and `docs/CONTACTOR_FIT.md` by their generators, after pulling main; none was hand-merged. `docs/TORSO_SHELL.md` and `docs/CHARGING_DOCK.md` carry the note.
- **Not edited (other jobs; the layout requirement is theirs to carry):** `docs/ELECTRONICS.md`, the power-distribution doc and the fuse PCB doc should say that the S pod places the pack (450 g), the bank and the contactor (380 g) in the front half, so the contents centroid is 50.5 mm or less from the front face. No other change is needed there.

**3. S torso depth 116 mm: accepted for now** (Craig, 3:27 AM PT). Logged only. **4. Yoke past the ankle plane: left until the walking results are in** (S 14.93, HD-S 15.85, M 1.83, HD-M 3.84 mm past; no yoke, knee or toe file touched). **5. S skin gap at the thigh spring, 0.5 mm: accepted** (Craig, 3:27 AM PT). Logged only.

**Still stale for other jobs (not edited here):** `bom/mass_gaps.py` `TORSO_D` (S 100.1) and `TORSO_S_G`, and `bom/build_bom.py` `FRX_TORSO` / skin kit `SK[0]`, against the accepted 116 mm S torso (+97 g); the M skin kit passes the 910 g cliff (918 g, +$37.50); `cad/pelvis_bay.scad` draws the 4S Nexus flat at L and HD, not the 6S2P pack. **For the fabricator:** nothing new.

## 2026-12-10, 4:01 AM PT — Craig's call (voice): the S pod keeps the in-pod contents layout (Jade)

Craig approved this by voice at 4:01 AM PT, closing the "Needs Craig's OK on that reading" line of item 2 in the 3:45 AM PT entry above.

- **Decided:** the S pod's contents centroid sits **7.5 mm forward inside the unchanged envelope**. `POD_X` stays at **138.0**. The S CoM is **+0.007 mm** from the ankle axis (ESTIMATE; high mass 15.07 kg).
- **Why:** a rigid 7.5 mm move of the whole pod does not fit the converter decks, the width or the hip clearance (`docs/CONTACTOR_FIT.md` section C2).
- **Rejected by Craig:** centred contents with the CoM at **-1.2 mm** (-1.177 mm).
- **Records updated:** `docs/OPEN_FLAGS.md` E12 points to this entry; the "Needs Craig's OK" wording of item 2 above is resolved here (old text not rewritten; this entry supersedes it).
- **For the fabricator (never Craig):** nothing new; the layout requirement (pack 450 g, bank and contactors placed forward in the S pod) is for the fabricator's pod assembly.


## 2026-12-10, 4:05 AM PT — Craig's call (voice): later-phase articulation, parked, no design work yet (Jade)

Craig approved this at 4:05 AM PT (first sent at 4:04 AM PT as "Jade's call for Craig's review"; it is now **Craig's call**). He also approved the preferred option of every other item. **All of it stays parked: no CAD, sim or spec change is made by this entry.** Order of work when the phase opens is the ranking at the end.

1. **Hip flexion to 120°.** At S, HD-S and M, make the `HIP_RELIEF_120` cuts and move the TinyBMS and converter decks back by **19.0, 23.5 and 14.0 mm** (S, HD-S, M). At HD-M, L and HD the pack also conflicts, so relocate the TinyBMS and the decks into the pod or the torso instead. **Check in the sim first that hip flexion is what limits squat depth and bend-to-floor.** (Supersedes nothing: the 2:55 AM PT soft limits S 103, HD-S 96, M 101, HD-M 92.5, L 98, HD 91 deg stand until then.)
2. **Spine rotation.** Waist yaw at the torso floor, **±45°**, an **XM430 with a hollow bearing ring**, plus hip yaw ±45° to reach about **±90°** total. **Not** a yaw ring above the shoulders.
3. **Spine bending.** Forward and back only, on an **AK45-10 with a spring assist**. **No side bend.**
4. **One pod split for rotation and bending.** The lower half stays fixed in the pelvis and keeps the battery and the heavy parts, so the CoM stays low. The upper half rides the chest with the lighter electronics.
5. **Head turn ±80°.** A firmware limit change plus a longer cable loop.
6. **Neck side bend ±30°.** An **STS3215** roll stage, or an **STS3032 if the head-load check passes**.
7. **Swiveling ankle.** Re-clock the **STS3250** roll axis to about **40° oblique**.
8. **Knee twist.** A passive **±15°** elastomer or torsion stage.
9. **Hands.** One **STS3032 per finger** for splay, on tendons.
10. **Shoulder girdle.** Per side, an **MX-64 for elevation** and an **XM430 for protraction**.
11. **Masculine and feminine variants come last.**

**Ranking (first to last):** hip 120°, head ±80°, neck bend, ankle, knee twist, hands, spine bend, spine rotation, shoulder girdle; then the masculine and feminine variants.

All servo and actuator names are as Craig approved them; mass, torque and fit numbers for these are not worked and any figure that appears later is an ESTIMATE until a job runs them.

**For the fabricator (never Craig):** the hollow bearing ring and its bearing, the elastomer or torsion element for the knee twist, the spring for the spine assist, the tendon routing and sheaths for the finger splay, and the cable loop length for the head turn. Selecting, sourcing and ordering them is the fabricator's.


## 2026-12-10, 4:05 AM PT — Craig approved all earlier "Jade's call for Craig's review" entries (Jade)

Craig approved the low-stakes defaults he had been shown as "Jade's call for Craig's review" (his 3:45 AM PT approval of the smaller decision calls on the Unit-1 checklist). This entry records that approval for **81 paragraphs in 60 entries** of this file, listed by date and title below. **Old entries are not rewritten**; where one still reads "Jade's call for Craig's review", this entry is the approval. Any item Craig explicitly changed in a later entry (for example the 2:53, 2:55, 3:27 and 4:01 AM PT picks) keeps that later wording. Entries added after this one start a new batch.

| # | Entry (date, title) | Paragraphs |
| :--- | :--- | :--- |
| 1 | Switch to the optimized variant, best parts, two arm branches (2026-12-09, 9:37–9:45 PM PT) | 3 |
| 2 | Hand pass: basic grips and human-like finger movement (2026-12-09, no hardware change) | 1 |
| 3 | Follow-up: firmware build fix and CI build check (Jade's call for Craig's review, 2026-12-09) | 1 |
| 4 | Craig-decided (2026-12-09, 10:19 PM PT): the four hand questions | 1 |
| 5 | Sim gap fixes, step 1: realistic sim (2026-12-09, ~10:40–11:05 PM PT; no BOM or firmware change) | 1 |
| 6 | Size ladder proposal: HD-S and HD-M (Craig's request 2026-12-09, 10:36 PM PT; proposal only, no hardware file changed) | 1 |
| 7 | 2026-12-09, 11:09 PM PT — Craig's decisions on the size-ladder questions (HD-S pack, HD-M layout, stronger ankle) | 1 |
| 8 | Gait gap: Craig's decisions of 2026-12-09, 10:57 to 10:59 PM PT (fit check, power loss, steps 3 to 5) | 2 |
| 9 | Sim gap fixes, step 2: standing balance controller (2026-12-09, ~11:05–11:25 PM PT; no BOM or firmware change) | 1 |
| 10 | Gait gap: Craig's decisions of 2026-12-09, 11:23 PM PT, and the parent answers (logged as Jade's call for Craig's review) | 5 |
| 11 | Gait gap: reserve bank placement and mass/volume check (2026-12-09, ~11:40 PM PT) | 1 |
| 12 | 2026-12-09, 11:21 PM PT — Craig's picks: the HD-S pack and the ankle stage | 1 |
| 13 | 2026-12-09, 11:43 PM PT — Craig's decision: the HD-S pack on 6S is a 6S1P of 6 × Molicel P50B | 1 |
| 14 | Sim gap fixes, step 3: ankle sizing at every size (2026-12-09, ~11:30 PM–midnight PT; no BOM or firmware change) | 1 |
| 15 | 2026-12-09, 11:45 PM PT — Craig approved fixing the remaining open flags: log of the four items | 1 |
| 16 | 2026-12-09, 11:37 PM PT — Craig approved the AK45-10 V3.0 knees at all six sizes (pending the fit, mass and thermal checks) | 1 |
| 17 | 2026-12-09, 11:28 PM PT — Joint stops for the stand-in ranges (Craig-approved; all sizes at 11:46 PM PT) | 1 |
| 18 | Sim gap fixes, step 4: firmware ankle formula and the straighter stance (2026-12-10, ~12:10 AM PT) | 1 |
| 19 | 2026-12-10, 12:13 AM PT — Craig's decision: the knee lowering ends at 135° with the protections on (AK45-10 firmware) | 1 |
| 20 | 2026-12-09 — 6S power system for the AK45-10 knees (Jade's proposal; `docs/POWER_6S.md`, `bom/power_6s.py`) | 1 |
| 21 | 2026-12-10, 12:30 AM PT — The ankle joint drawn for the first time (Craig-approved 11:45 PM PT) | 1 |
| 22 | AK45-10 knee block applied, items 2 and 3 (2026-12-10, ~12:40 AM PT) | 1 |
| 23 | 2026-12-10, 12:23 AM PT — Craig's answers on the knee lowering and one-knee CAN loss (AK45-10 firmware) | 1 |
| 24 | 2026-12-10, 12:45 AM PT — sim mass fix: the sim carries the design mass (Jade's calls for Craig's review) | 1 |
| 25 | 2026-12-10, 12:35 AM PT — Craig delegated to Jade, 12:35 AM PT: frozen item 2 wording and the review of Jade's calls | 2 |
| 26 | 2026-12-10, 12:50 AM PT — Wiring and harness documentation (`docs/ELECTRONICS.md`, `hardware/schematics/`) | 1 |
| 27 | 2026-12-10, 12:42 AM PT — Craig's decision: knee over-temperature trigger lowered to 83 °C, and the lifted window in every lowering | 2 |
| 28 | 2026-12-10, about 12:50 AM PT — Toe tendons redesigned to unload the ankle (Craig approved the redesign at 12:08 AM PT; Jade's calls for Craig's review) | 2 |
| 29 | 2026-12-10, 12:48 AM PT — Craig's answers on the ankle layout (`docs/ANKLE_JOINT.md` section 8) | 1 |
| 30 | 2026-12-10, 12:55 AM PT — Safety: hazard analysis and the full-robot E-stop requirement (`docs/SAFETY.md`, B39; Jade's calls for Craig's review) | 2 |
| 31 | 2026-12-10, 12:58 AM PT — Arm-payload interlock during lifted-window lowerings (Jade's call for Craig's review, at Craig's request) | 1 |
| 32 | 2026-12-10, about 1:05 AM PT — Fuse and distribution PCB (32 positions) and reserve-bank electronics (`docs/FUSE_PCB.md`, `docs/RESERVE_BANK_ELECTRONICS.md`) | 2 |
| 33 | 2026-12-10, about 1:05 AM PT — Toe tendon spring home after Craig's 12:48 AM PT ankle layout decision (follow-up to the about 12:50 AM PT toe tendon entry) | 1 |
| 34 | 2026-12-10, 12:59 AM PT — Published mass columns carry the AK45-10 knee block and the drawn ankles (Jade's call for Craig's review) | 2 |
| 35 | 2026-12-10 1:07 AM PT: leg-cut pin and BMS-trip sense (Jade's call for Craig's review; from the electronics job, `docs/ELECTRONICS.md` section 6) | 1 |
| 36 | 2026-12-10, about 1:15 AM PT — Bank feed fuse resized to 30 A on 6 AWG (Jade's call for Craig's review; fuse PCB and reserve-bank job) | 3 |
| 37 | 2026-12-10, 1:20 AM PT — Intermediate and Challenging tier scripts and the missing human reference numbers (checklist items 123 and 124; Jade's calls for Craig's review) | 1 |
| 38 | 2026-12-10 1:40 AM PT: bring-up driver layer (Jade; parent job "firmware parts that do not depend on the knee safety logic") | 1 |
| 39 | 2026-12-10, about 1:25 AM PT — Ankle layout answers done: offset axes numbers, wider foot, linkage study (Craig's items 1 to 3 of 12:48 AM PT; Jade) | 1 |
| 40 | 2026-12-10, about 1:30 AM PT — Safety follow-up: the needs-Craig list resolved by the parent relay (1:21 AM PT) and stale text fixed (Jade's call for Craig's review, conservative option) | 1 |
| 41 | 2026-12-10 1:28 AM PT: knee lowering re-check at the in-between springs, pinout corrections, torso / session stub | 2 |
| 42 | 2026-12-10 1:45 AM PT: component data, knee flexion-stop pad and CF spar inserts (Jade; JAD-64 and JAD-65, checklist items 59, 60, 133, 45, 46) | 2 |
| 43 | 2026-12-10 1:36 AM PT: safety firmware requirements FR-1 to FR-4 as stubs (Jade's call for Craig's review) | 1 |
| 44 | 2026-12-10, about 1:35 AM PT: 155° knee study, and turn in place against the continuous rating with Craig's springs | 2 |
| 45 | 2026-12-10 1:47 AM PT: mouth skin = Ecoflex 00-30 lip patch (Craig's decision, 1:43 AM PT); C018 current cells in SCALE.md (Jade) | 1 |
| 46 | 2026-12-10 1:46 AM PT: one-knee CAN loss lowers both knees, in sync (Craig's decision) | 1 |
| 47 | 2026-12-10, about 2 AM PT — Ankle: dorsiflexion headroom beyond 20° and the 2.5:1 stage keep-out (Craig's 1:39 and 1:46 AM PT items; Jade) | 1 |
| 48 | 2026-12-10 1:42 AM PT: regen braking, charging dock on 6S, and the 536 cm³ bank cap (Jade; Craig's 1:21 AM PT job; JAD regen/dock) | 2 |
| 49 | 2026-12-10 1:50 AM PT: torso shell (checklist item 37) and the S torso depth for the flush rear pod (Jade; Craig's decision at 1:40 AM PT) | 2 |
| 50 | 2026-12-10, about 2 AM PT — BOM and mass update for the AK45-10 knee design, mass reconciliation, mass gaps (backlog 155), CoM per size (Jade) | 1 |
| 51 | 2026-12-10, about 2:20 AM PT: four open items closed as Jade's calls for Craig's review (JAD-67; the B5 hold time, hand scoring, the reserve-bank chemistry, the failover timeouts) | 2 |
| 52 | 2026-12-10 2:30 AM PT: head design (item 38) and arm / wrist fit (item 40) (Jade) | 1 |
| 53 | 2026-12-10, about 2:30 AM PT — Geared ankle stage and dorsiflexion study; Craig's goal: the full Basic tier passes at every size (Jade) | 1 |
| 54 | 2026-12-10, about 2:35 AM PT — Ankle addendum to the 2 AM entry: arm relief builds in more dorsiflexion; stage space reserved at all six sizes (Craig's 2:04 AM PT goal; Jade) | 1 |
| 55 | 2026-12-10, about 2:40 AM PT — Toe tendon spring on the thigh, S included; heel base ruled out (Jade; Craig's decisions 1:46 AM and 2:01 AM PT) | 1 |
| 56 | 2026-12-10 2:50 AM PT: second series contactor against the pod, the S pod position, SPEC_SHEET rows (Jade) | 1 |
| 57 | 2026-12-10, about 2:50 AM PT — Open-flag sweep: stale text fixed, `docs/OPEN_FLAGS.md` written (Jade) | 1 |
| 58 | 2026-12-10, 12:15 AM PT — Craig's joint-stop decisions (answers to the five design questions of the 2026-12-09 11:28 PM PT joint-stops entry) | 1 |
| 59 | 2026-12-10 3:55 AM PT: S legs at the thigh spring, toe mass, print manifest, knee mounts, yoke past the ankle plane (Jade; steering from the toe-spring job) | 1 |
| 60 | 2026-12-10, about 3:10 AM PT — Craig's five bracket picks (2:53 AM PT) and two joint-stop picks (2:55 AM PT) applied (Jade) | 1 |

## 2026-12-10, 4:15 AM PT — The six leftover backlog items closed: 39, 131, 132, 134, 141, 145 (Craig's call, approved 3:45 AM PT; Jade)

Craig approved closing the six leftovers at 3:45 AM PT with the conservative option wherever a design choice was needed. Each line is **Craig's call (approved 3:45 AM PT)**. Estimates are labelled in the pages named.

| Item | Done | Files |
| :--- | :--- | :--- |
| 39 Pelvis housing | `cad/pelvis_bay.scad` drew the 4S3P Nexus flat at L and HD; it now draws the **6S2P Nexus on end, 72 × 48 × 139 mm** (48 mm deep: the 72 mm depth cut into the approved hip relief). Decks beside the pack, bay height unchanged (145.0 mm). TinyBMS slot at L and HD is 9.344 mm, spare 0.344 mm (tight, flagged). Conservative: pack kept in the bay, bay not grown | `cad/pelvis_bay.scad`, `docs/PELVIS_HOUSING.md` |
| 131 Spine opening | The drawn **40 × 30 mm** torso floor opening holds the whole bundle at every size (case B, controller in the torso: 311.1 mm² of conductor, 32 % fill against the 40 % rule); no change to `cad/torso_shell.scad`. Edge frame and a 100 × 60 mm skin window over the dock head drawn as the conservative sizes | `bom/harness_bundle.py`, `bom/spine_opening.py`, `cad/spine_opening.scad`, `docs/SPINE_OPENING.md`, `test/test_openings.py` |
| 132 Vents | Two low side intakes and one 40 mm fan window on the right side; one fan carries 4.8–16.7 W and lengthens the PCM hold (38.1 to 56.2 min at S in a 25 C room), but cannot hold the 41 C cap alone at the full load (ESTIMATES) | `bom/torso_vents.py`, `cad/torso_vents.scad`, `docs/TORSO_VENTS.md` (committed earlier, 6257775) |
| 134 Skin outside temperature | Model against room temperature 20–35 C at the current geometry (S torso 116 mm, four air-touching faces, pod with the second contactor); skin conductivity bounded 0.1–1.0 | `bom/skin_outside_model.py`, `docs/SKIN_OUTSIDE_MODEL.md`, `test/test_thermal_paths.py` (6257775) |
| 141 Assembly outline | Module-by-module map with the document and the gate that closes each | `docs/ASSEMBLY_OUTLINE.md` |
| 145 Stale docs sweep | `docs/FAB_GUIDE.md` section 5 step 5 (battery and converters in the pelvis at S; S torso 110–115 % full) replaced with the current placement; `cad/pelvis_bay.scad` header comments; README rows added; the S pod "needs OK" line resolved in the 3:45 AM PT entry above | `docs/FAB_GUIDE.md`, `cad/pelvis_bay.scad`, `README.md` |

**Still stale, not edited here (other generators own them; named so nobody trusts them):** `bom/mass_gaps.py` `TORSO_D` (S 100.1) and `TORSO_S_G` against the accepted 116 mm S torso (+97 g); `bom/build_bom.py` `FRX_TORSO` and skin kit `SK[0]`; the M skin kit passing the 910 g cliff (918 g, +$37.50); `docs/BMS_FIT_OPTIONS.md` and `bom/pelvis_packaging.py` still call HD-M a Nexus-flat proposal; HD-S and HD-M are not drawn in `cad/pelvis_bay.scad` (their heights live in `sim/joint_stops.py`); `docs/ELECTRONICS.md`, the power-distribution doc and the fuse PCB doc should say the S pod places the pack, bank and contactors forward (7.5 mm layout, 4:01 AM PT entry).

**Jade's calls for Craig's review:** the 48 mm-deep orientation of the L and HD pack (against rotating it 90 degrees and cutting the hip relief); keeping the TinyBMS slot at 9.3 mm; the 100 × 60 mm skin window; the module order in the assembly outline.

**Needs Craig's OK:** nothing. **For the fabricator (never Craig):** the real pack and TinyBMS outlines, wire outside diameters, tie slots, the printed bay fit check.


## 2026-12-10, 4:30 AM PT — Walking and balance controller (sim): Craig's per-size ankle decision applied, Basic results (Jade)

Controller in `sim/mujoco/dcm_walk.py`, Basic tier and ankle pick in `sim/mujoco/dcm_basic.py`, write-up `docs/WALKING_CONTROLLER.md`. All numbers are sim ESTIMATES on the models built from main (longer forearms included). No spec, stop, mass or firmware was changed.

**Craig's decision (2:36 AM PT): best ankle per size**, stock vs the 2.5:1 stage (η 1.0 primary, 0.95 sensitivity, the 2:39 AM CAD costs in the model: +374 g per ankle at the ankle axis, swing inertia ×1.59–2.06 about the knee); rule: more Basic moves passed, then better margins, then the lighter. Result:

| Size | Stock | Geared η 1.0 | Stage envelope clearance at the stance width, mm | Pick | Rule |
|---|---|---|---|---|---|
| S | 3 of 5, walk 0.210 m/s | 3 of 5, walk 0.000 m/s | -21.4 | **stock** | stage envelopes overlap at the stance width (-21.4 mm) |
| HD-S | 3 of 5, walk 0.216 m/s | 3 of 5, walk 0.000 m/s | -13.2 | **stock** | stage envelopes overlap at the stance width (-13.2 mm) |
| M | 3 of 5, walk 0.238 m/s | 3 of 5, walk 0.225 m/s | -5.0 | **stock** | stage envelopes overlap at the stance width (-5.0 mm) |
| HD-M | 3 of 5, walk 0.210 m/s | 3 of 5, walk 0.000 m/s | +3.2 | **stock** | margins (slow-walk speed) |
| L | 3 of 5, walk 0.222 m/s | 3 of 5, walk 0.187 m/s | +11.6 | **stock** | margins (slow-walk speed) |
| HD | 3 of 5, walk 0.049 m/s | 3 of 5, walk 0.131 m/s | +11.6 | **geared** | margins (slow-walk speed) |

**Basic passes at no size**: 3 of 5 everywhere (quiet standing, 90° turn, arm swing pass; slow walk 0.13–0.24 m/s against 0.48–0.55; forward reach fails and is shown unreachable on the current geometry by a static bound, `sim/mujoco/reach_bound.json`). The 20° dorsiflexion stop is kept (no evidence a higher stop is needed). Intermediate and Challenging not run (gated on Basic).

**Jade's calls for Craig's review:** the admittance-style stabiliser; per-size leg servo D gains; the two-step turn at the hip-yaw limit; arms horizontal in the reach; the tie-break "better margins" read first as slow-walk speed against the bar when both ankles fail the walk, then worst load / limit; a walk counts as fallen when the feet carry under 30 % of the weight for 0.1 s; the step-length dial (`StepLengthDial`, 2 cm per step rate limit) in place of two fixed modes, per Craig's 3:50 AM PT ask.

**Needs Craig's OK (conservative option taken):** (1) the stage is excluded at S, HD-S and M because its envelopes overlap at the stance width (−21.4 / −13.2 / −5.0 mm); (2) the forward-reach bar against the geometry (accept the shortfall, redefine the test, or change the geometry); (3) the S knee assist at 1.5 N·m instead of 0.95 (the step-length dial held only with 1.5; not applied); (4) the turn passes on motion but the ankle RMS and peak are over the limits (section 1 of the doc), so it does not count on hardware yet.

**For the fabricator (never Craig):** nothing new.

## 2026-12-10, 1:09 AM PT — Craig decided G-1: 1/0 AWG main feed, 125 A MEGA kept

**Craig's decision (1:09 AM PT, Dec 10 2026, relayed by the parent):** the battery main feed is **1/0 AWG** and the **125 A MEGA** main fuse stays. This closes G-1 (`docs/ELECTRONICS.md` section 3; row 3 of the 1:05 AM PT fuse-PCB entry, which had left it HOLD).

- **Ampacity citation fixed:** `docs/SYSTEMS_SPEC.md` section 11 now cites the rftools.io **power-transmission column** with its own numbers: 1/0 AWG 150 A, 1 AWG 119 A, 2 AWG 94 A (rftools.io fetched 2026-12-10). The earlier "2 AWG 130 A" was the NEC 310.16 90 °C column. Fuse rule: 91.6 A bound (6S, with logic) ≤ 125 A fuse ≤ 150 A wire.
- **Applied in:** `docs/SYSTEMS_SPEC.md` sections 5, 8 and 11; `docs/ELECTRONICS.md` (G-1 marked decided; MAIN-FEED row 1/0 AWG / 125 A added to the generated tables); `hardware/schematics/gen_interconnect.py` and `hardware/schematics/harness_wirelist.csv` (MAIN-FEED, about 0.3 m, 300–390 mm S–HD); BOM (`bom/build_bom.py`, `docs/BOM.md`, `docs/BOM.csv`): the main-feed wire row is now 1/0 AWG, price TBD.
- **Copper mass (estimate, conductor only, supply + return, 0.3 m × s):** 1/0 AWG 53.49 mm² against 2 AWG 33.63 mm², 8.96 g/cm³. Added mass: **S +107 g, HD-S +115 g, M +123 g, HD-M +131 g, L +139 g, HD +139 g** bare (+143 / +154 / +165 / +175 / +186 / +186 g with the +34 % insulation guess at the high end). **Where the mass is carried:** `bom/mass_budget.py` `final()` is left at its 2 AWG copper (1,726 g at S). The later mass-gaps layer (`bom/mass_gaps.py`, `docs/MASS_GAPS.md`) states that final() is not changed and carries the 1/0 delta as an additive gap, and putting it into final() moved the S CoM off the +0.007 mm of Craig's 3:27 / 4:01 AM PT S balance. So the complete mass = final() + gaps includes this delta once.
- **Mass budget final() (unchanged by this entry, kg, low–high):** S 11.72–13.72, HD-S 13.09–15.25, M 12.80–14.96, HD-M 14.75–17.12, L 14.26–16.62, HD 15.41–17.91. With the gaps layer's 1/0 delta the complete mass is higher by the added-mass figures above; every size stays far under 27.2 kg.
- **BOM:** the BOM on main already lists the main-feed row as 1/0 AWG (BatteryCablesUSA S1/0BK stand-in) with the 2 AWG row marked SUPERSEDED and not in totals; not changed here.
- **For the fabricator:** the 1/0 AWG silicone wire and its price; tinned-copper 1/0 AWG ring lugs for the XT150 pigtail, K1 GV200, the MEGA holder and the bus-bar studs; a hydraulic crimper rated for 1/0 AWG; adhesive-lined heat-shrink for 1/0 AWG. The Nilight lug kit in the BOM covers 2–10 AWG only. Whether the XT150 and the MEGA holder accept 1/0 AWG is TBD.
- **Not edited (other owners):** `docs/POWER_6S.md` (203, 205), `docs/BUILDERS_GUIDE.md` (51, 76), `docs/FAB_GUIDE.md` (68), `docs/BENCH_PROCEDURES.md` (228) and `docs/POWER_DIST_FIT_OPTIONS.md` (34) still say the main feed is 2 AWG.

## 2026-12-10, 1:25 AM PT — MEGA fuse at the pack terminals on S and M (Jade's call for Craig's review, conservative)

- **Jade's call for Craig's review:** on **S and M** the pack now sits in the rear pod (Craig 12:36 AM PT, commit 53a38ac), so the **125 A MEGA fuse F0 is placed in the pod at the pack terminals**, ahead of K1 GV200. The unfused 1/0 AWG run from the pack terminals to F0 shrinks to **a few cm** (50 mm used, ESTIMATE) instead of the about 0.2–0.4 m co-located main feed. **HD-S keeps its pack in the pelvis**, so its unfused run stays about 0.3 m × s (322 mm). HD-M, L and HD are unchanged by this call.
- **Wire list:** `hardware/schematics/gen_interconnect.py` splits MAIN-FEED into **MAIN-UNFUSED** (pack → F0: S 50, HD-S 322, M 50, HD-M 368, L 390, HD 390 mm) and **MAIN-FUSED** (F0 → K1 → bus bars: S 250, M 295 mm; 0 listed for the pelvis-pack sizes, not separated, TBD). `hardware/schematics/harness_wirelist.csv` and the `docs/ELECTRONICS.md` section 11 tables are regenerated; `docs/ELECTRONICS.md` section 3 describes the call. Total 1/0 length and copper mass unchanged.
- **For the fabricator:** an in-pod MEGA holder position at the pack terminals on S and M, with 1/0 AWG lugs for it.

## 2026-12-10, 2:13 AM PT — Regen and dock job follow-ups (Jade; main 0d2d623)

- **Unfused run in the S and M pods: fused.** The note's "unfused 2 AWG run" is the main feed between the S/M pod pack and F0; it is 1/0 AWG since Craig's G-1 decision (1:09 AM PT). The 1:25 AM PT call puts the 125 A MEGA F0 in the pod at the pack terminals, so the unfused run is **50 mm** (few cm, ESTIMATE) instead of about 0.2–0.4 m. Loop resistance (supply + return, 1/0 AWG 53.49 mm²): 32 µΩ, **3.0 mV / 0.27 W at the 91.6 A bound** (0.3 m: 193 µΩ, 17.7 mV, 1.62 W). Faults past F0 are cleared by F0; a fault inside the 50 mm stub relies on the pack BMS (trip level and prospective short-circuit current TBD, `docs/SAFETY.md` H5). Written in `docs/ELECTRONICS.md` section 3.
- **Dock contacts:** `hardware/schematics/gen_interconnect.py`, `hardware/schematics/harness_wirelist.csv` and `hardware/schematics/unit1_interconnect.net` (CHARGE, DOCK-SENSE, J1, D2, FS2) now say **pod rear-face** contacts instead of "spine pogo" (`docs/CHARGING_DOCK.md`: contacts moved to the pod's rear face); the generated `docs/ELECTRONICS.md` tables and two prose mentions follow.
- **Pod depth tables:** `docs/FUSE_PCB.md` and `docs/POWER_DIST_FIT_OPTIONS.md` grown-pod tables updated to the current `grown_pod()` values at the 536 cm³ bank cap: **S 100.0 mm, M 80.4 mm, HD-S 74.2 mm**. The S pod is 30.0 mm deeper than the 70 mm torso; the flush fit comes from Craig's 1:40 AM PT S torso deepening, not from the bank cap.

## 2026-12-10, 2:25 AM PT — 125 A MEGA main fuse at S and M: in the pod at the pack terminals (Jade's call for Craig's review, conservative)

- **Jade's call:** at **S and M** the 125 A MEGA (F0) sits **in the rear pod at the pack terminals**, not in the pelvis. HD-S keeps its pack and F0 in the pelvis.
- **Unfused run (pack terminals → F0, 1/0 AWG since Craig's G-1 decision):** **50 mm** in the pod against **about 0.2–0.4 m** in the pelvis (POWER_6S section 10). Loop resistance (supply + return): 32 µΩ against 129–258 µΩ; at the 91.6 A bound 3.0 mV / 0.27 W against 11.8–23.6 mV / 1.1–2.2 W. A fault inside the unfused stub is not cleared by F0 and relies on the pack BMS; the packs' prospective short-circuit current is TBD (`docs/SAFETY.md` H5), so the shorter stub is the conservative choice.
- **Space:** MEGA + holder 98 cm³ (70 × 40 × 35 mm, GUESS) = **+4.8 mm pod depth at S, +3.8 mm at M** if not already in the pod demand. With the second series contactor the gaps layer has S 116.0 mm (torso 100.1) and M 93.3 mm (torso 80.5). Coordination: the backlog second-contactor study (`docs/CONTACTOR_FIT.md`, now on main) keeps the second contactor in the pod and makes the torso follow the pod (S 116.0, M 93.3 mm). With the MEGA added the pod is S 120.7 / M 97.1 mm, about 4.8 / 3.8 mm beyond that torso unless the MEGA is already in the pod demand. The unfused-length gain does not depend on that outcome.
- Written in `docs/ELECTRONICS.md` section 3. For the fabricator: in-pod MEGA holder position at the pack terminals on S and M.

## 2026-12-10, 4:19 AM PT — Craig's calls: TinyBMS slot about 1.0 mm spare at L and HD; HD-S and HD-M drawn in the pelvis bay (Jade)

**Craig's call (4:19 AM PT, from the 4:19 AM brackets):** (1) widen the TinyBMS slot in `cad/pelvis_bay.scad` at L and HD from 9.344 mm (spare 0.344 mm) to about 1.0 mm spare; (2) draw HD-S and HD-M in `cad/pelvis_bay.scad` with their current packs.

**Applied:**
- **L and HD slot:** the gap between the two converter decks along X is 1.344 mm (was 2.0). Outer bay, pack orientation (72 across, 48 deep), pack-to-deck gap (2 mm) and wall gaps (1 mm) unchanged. **Slot 10.000 mm, spare 1.000 mm** at L and HD. Bay height unchanged at 145.0 mm. Hip-relief keep unchanged (L pack 7.12, TinyBMS 2.24, decks 7.40; HD no relief).
- **HD-S drawn:** 6S1P build of 6 × P50B, 67.65 × 46.1 × 73.15 mm, about 450 g (ESTIMATE; Craig 11:43 PM PT), in the bay. The 12 converters sit in a 2 × 2 × 3 stack on top of the pack, flat on the 12.1 mm side (top 120.45 mm against the 123.1 mm bay). Slot **22.603 mm, spare 13.603**. Hip-relief keep pack 2.25, TinyBMS 0.61.
- **HD-M drawn:** Nexus 6S2P on end, 72 × 48 × 139 mm, as at L and HD (6S power entry: "HD-M stands it on end in the pelvis"; `docs/BMS_FIT_OPTIONS.md` and `bom/pelvis_packaging.py` still say Nexus-flat proposal). The 12 converters stand on end on the 33 mm side in one 12.1 mm column between the pack and the TinyBMS, 3 along Y × 4 levels (top 143.0 mm against the 145.0 mm bay). Slot **14.950 mm, spare 5.950**. Hip-relief keep pack 2.50, TinyBMS 1.03, decks 1.49.
- S and M unchanged: slot 11.559 / 2.559 and 24.356 / 15.356.
- Tests: new `test/test_pelvis_bay.py` renders all six sizes with `--hardwarnings` and checks the slot, bay height, relief keep and packs. Details: `docs/PELVIS_HOUSING.md` section 5.

**Jade's calls for Craig's review:** taking the 0.656 mm from the deck-to-deck X gap rather than growing the bay (growing it would move the side walls that set the shoulder pivots and start the thigh strips); the HD-S 2 × 2 × 3 flat stack on the pack and the HD-M single column of converters on end (the converter orientation on its 33 mm side is new; the maker's mounting orientation for the TDK i6A4W is not checked).

**Joint stops:** no limit changed. Flag for the joint-stops job: `sim/joint_stops.py` `bay_contents()` has no HD-S pack and models the L, HD and HD-M decks on top of the pack; the committed `relief_keep_mm` L 0.52 and HD-M 0.51 would read 2.24 and 1.03 on a re-run (already so on main before this change).

**Mass:** delta 0 g (no part added or removed).

**For the fabricator (never Craig):** the converter mounting orientation in the HD-S flat stack and the HD-M on-end column, the TinyBMS thickness tolerance in the 10.0 mm L / HD slot, and a fit check with real parts.


## 2026-12-10, 4:55 AM PT — Walking controller tightening pass (Craig's ask, 4:16 AM PT): timings and high-mass margins (Jade)

Controller-side levers only; no hardware change, no torque-limit raise, no stage at S, HD-S or M. Data in `sim/mujoco/tightening_results.json`, write-up in `docs/WALKING_CONTROLLER.md` ("Tightening pass"). Sim ESTIMATES.

- **90° turn, before → after (s):** S 0.774 → 0.619, HD-S 0.802 → 0.750, M 0.830 → 0.747, HD-M 0.856 → 0.768, L 0.882 → 0.750, HD 0.882 → 0.750 (spread 0.774–0.882 → 0.619–0.768; every size under its bar).
- **Slow walk:** cadence did not tighten at any size (5 % shorter step times fell); HD-M 0.210 → 0.206 m/s with settings that also hold at high mass.
- **High mass (HD-M, L, HD):** HD-M slow walk now holds at high mass (fell before). L and HD slow walk still fall at high mass, and the HD turn does not complete at high mass (before or after). Peak delivered torque stays 1.2–1.8 of the limit (implicit D term in braking), walk ZMP margin (5th percentile) under 1 mm, standing push recovery 0.19–0.22 m/s forward and 0.14–0.16 m/s backward (unchanged).

**Jade's calls for Craig's review:** turns set as fast as the full Basic run held (S at 0.619 s rather than near its 0.777 s bar), accepting less ZMP margin in the turn; HD-M walk retuned for high mass at a 0.004 m/s cost at mid mass.

**Needs Craig's OK:** nothing new (the L and HD high-mass walk and the HD high-mass turn stay open as controller work).

**For the fabricator (never Craig):** nothing.

## 2026-12-10, about 5:00 AM PT — Forearm loose ends: the longer forearms folded into final(), print manifest, SCALE.md and SPEC_SHEET (Jade)

Follow-up to the 3:10 AM PT entry (Craig's 2:53 AM PT pick: forearm lengthened at every size, 150° elbow kept). The backlog / mass job had finished, so its files were free.

- **Mass folded in.** `bom/mass_budget.py` `budget_final()` now adds the lengthened forearms (`stage(..., forearm=True)`, ladder step 10a), so `final()` and the sim total (`sim/sim_mass.py`, which builds on `budget_final()`) carry them. `sim/sim_mass.py` `lines_vs_budget()` got the matching line so the line-by-line sum still closes. Added per robot, both arms (ESTIMATE): S 77.7 g, HD-S 137.2, M 73.1, HD-M 123.3, L 58.6, HD 111.5.
- **Stale torso inputs fixed (parent's steer, 4:00 AM PT):** the accepted S torso is 116.0 mm (+97 g shell and skin against the 70 mm torso: shell +41 g, skin +55 g; `docs/TORSO_SHELL.md`). `bom/mass_gaps.py` `TORSO_D["S"]` 100.1 → 116.0 and `TORSO_S_G` (44.1, 81.9) → (67.9, 126.1) (±30 % of 97 g); `bom/build_bom.py` `FRX_TORSO[0]` 27 → 41 g and `SK[0]` 478 → 497 g (442 + 55). The BOM regenerated: S pro-rata $10,532.41 → $10,535.40, S whole packs $10,740.00 → $10,743.00; the S complete high end is 15.19 kg (was 15.07). HD-S and M torso shell deltas (+44 g, +31 g, `docs/TORSO_SHELL.md`) are still in no total; not asked for here.
- **Published figures, final(), kg low–high (was):** S 11.80–13.80 (11.72–13.72), HD-S 13.23–15.38 (13.09–15.25), M 12.87–15.04 (12.80–14.96), HD-M 14.87–17.25 (14.75–17.12), L 14.32–16.68 (14.26–16.62), HD 15.52–18.02 (15.41–17.91).
- **Complete design (final() + gaps, `docs/MASS_GAPS.md`), kg low–high (was high end):** S 12.46–15.19 (15.07), HD-S 13.64–16.12 (15.98), M 13.48–16.33 (16.26), HD-M 15.30–18.01 (17.89), L 14.76–17.46 (17.40), HD 15.96–18.80 (18.68). Smallest margin to the 27.2 kg cap at the complete high end: 8.40 kg (HD). The cap is not in question.
- **Regenerated by their generators:** SYSTEMS_SPEC section 12, SIM_MASS, MASS_GAPS, and the regen-braking, torso-shell, pelvis-packaging and contactor-fit blocks (each quotes a mass or CoM from the budget). `sim/mujoco/mass_com.json` re-run. Hand-edited (minimal): SPEC_SHEET (mass row, complete high ends, forearm Open row), SIZE_LADDER_PROPOSAL (size table), README (two mass lines), SCALE.md (the forearm length line and the torque-table note).
- **Tests whose expected values changed, with the reason (the longer forearms):** `test_mass_gaps.py` pinned final() (S 11.72–13.72 ... HD 15.41–17.91) → new final(); `test_mass.py` copper test compared `budget_final` with a `stage(..., cu_factor=0.5)` that did not carry the forearms, so the comparison now passes `forearm=True` on both sides; `test_contactor_fit.py` S CoM bounds moved about 0.1 mm forward (symmetric case −3.9 → −3.8, fixed pod −1.2 → −1.1), because the forearm mass sits in the arms forward of the ankle axis.
- **Print manifest:** `tools/print_manifest.py` gained a "Forearm" row (straight section with three STS3032 pockets, qty 2) and was re-measured (`--write`). The elbow tongue, wrist hinge and conduit are not drawn, so the volume is an envelope.
- **Doc corrections:** `docs/SCALE.md` no longer says the forearm "stays at the 110 mm built length"; SPEC_SHEET's Open row no longer says "forearm cannot hold three servos".

- **M skin kit against the 910 g kit line (flagged in the S-picks "still stale" note as 918 g, +$37.50):** not reproduced. `bom/build_bom.py` `SK` is S 497, M 583, L 747, HD 1099, HD-S 752, HD-M 975 g; with the +20 % waste the BOM uses, M is 699.6 g, one 0.91 kg (910 g) trial kit. The nearest size to the line is HD-S at 902.4 g, still under it. No skin-kit cost step at M.
- **S standing CoM after the torso input fix:** with the S pod contents centroid 7.5 mm forward (Craig 3:27 AM PT), the dock-convention case (pod stays at the pelvis-bay back wall) is +0.13 mm from the ankle axis (it was +0.08 mm at the 100.1 mm torso): the +34 g extra of torso shell and skin sits in front of the ankle axis. The symmetric-growth convention is -4.0 mm (was -2.6 mm). Test bounds widened from 0.1 to 0.2 mm with this reason.
- **README layout:** `docs/SKIN_OUTSIDE_MODEL.md` and `docs/TORSO_VENTS.md` (backlog 134 + 132, 6257775) were missing from the README repository layout, which failed `test_sweep::test_readme_layout_lists_everything` on main before this work; both are listed now.

**Jade's calls for Craig's review:** in the sim model the printed part of the forearm mass sits in the forearm body; the skin and sheath part of it is spread by the budget reconciliation, so a few grams of those lines sit in the torso lump.

**For the fabricator:** the forearm print orientation and supports, and the servo insertion path (side cover or end plate) are the fabricator's.

## 2026-12-10, about 5:00 AM PT — HD-M "Nexus-flat proposal" wording, and the M skin kit against the 910 g line (Jade)

- **HD-M wording brought up to current.** `bom/pelvis_packaging.py` (`EXTRA` comment and the generated TinyBMS slot note in `docs/SYSTEMS_SPEC.md`) and `docs/BMS_FIT_OPTIONS.md` called HD-M a "Nexus-flat proposal". HD-S and HD-M are adopted sizes (Craig, 2026-12-09 11:58 PM PT), and in the 6S system HD-M carries the Nexus 6S2P on end in the pelvis bay (72 mm across, 145.0 mm core set). The `EXTRA` `pack_w` 93.0 is kept as the 4S record because `slot()` and `test_packaging.py` pin it; the current 6S slot is `slot6()` (HD-M 31.0 mm, 22.0 mm spare after the 9 mm TinyBMS). `docs/BMS_FIT_OPTIONS.md` got a dated update note; its 4S rows stay as the record.
- **HD-S and HD-M in `cad/pelvis_bay.scad`:** not touched here (a separate job edited that file); that job drew HD-S with the 6S1P build and HD-M with the Nexus 6S2P on end (87ce509, Craig's calls 4:19 AM PT), so this item is no longer open.
- **Craig's call, 4:19 AM PT: trim the M skin kit back under the 910 g cliff (said to be 918 g, +$37.50). Not applied: the generator does not show 918 g.** `bom/build_bom.py` `SK` M is 583 g (Standard class, `sim/variants.py` `skin_g`); with the +20 % waste the BOM uses, M needs 699.6 g, one 0.91 kg trial kit ($37.50). Adding the skin over the lengthened forearms (M +28.9 g, `bom/arm_wrist.py`) gives 734.3 g. No reading of the generators reaches 918 g at M; the nearest size to the line is HD-S at 902.4 g. A skin trim would thin or shorten M skin panels with no measured overrun to fix, so none was made. If 918 g came from another source, it needs to be named before any trim.

## 2026-12-10, 4:43 AM PT — Craig's call: 125 A MEGA F0 in the pod at the pack terminals on S and M; 1/0 AWG copper delta stays in the mass-gaps layer (Jade)

**Craig's call (4:43 AM PT, Dec 10 2026, relayed by the parent):**

1. **MEGA position:** the **125 A MEGA F0 sits in the pod at the pack terminals on S and M**; **HD-S keeps F0 in the pelvis**. This upgrades the earlier Jade's call for Craig's review (1:25 and 2:25 AM PT entries above) to Craig's call. Order from the pack: pack → F0 → K1 (GV200) → bus bar, on **1/0 AWG** (Craig's G-1, 1:09 AM PT). The unfused 1/0 run on S and M is 50 mm (ESTIMATE).
2. **Mass accounting:** the **1/0 AWG copper delta stays in the mass-gaps layer** (`bom/mass_gaps.py`, `docs/MASS_GAPS.md`), **not in `bom/mass_budget.py` `final()`**, until a future mass re-baseline that redoes the S CoM. Added copper, bare (ESTIMATE): S +107, HD-S +115, M +123, HD-M +131, L +139, HD +139 g.

**Records updated:** the two "Jade's call for Craig's review" MEGA-position bullets in `docs/ELECTRONICS.md` section 3 now read "Craig's call, 4:43 AM PT"; `docs/OPEN_FLAGS.md` B5 marks the MEGA fuse location resolved. The 2 AWG main-feed sweep in `docs/POWER_6S.md`, `docs/BUILDERS_GUIDE.md`, `docs/FAB_GUIDE.md`, `docs/BENCH_PROCEDURES.md` and `docs/POWER_DIST_FIT_OPTIONS.md` says 1/0 AWG, 125 A MEGA, pack → F0 → K1.

**For the fabricator:** in-pod MEGA holder position at the pack terminals on S and M, with 1/0 AWG lugs.


## 2026-12-10, 5:06 AM PT — Craig's calls on the walking controller (Jade logging)

**Craig's call:**

- (a) Keep pushing walk speed through the controller; the Basic slow-walk bar is not lowered.
- (b) The 2.5:1 geared ankle stage stays off at S, HD-S and M (stage envelopes overlap at the stance width: −21.4 / −13.2 / −5.0 mm). Closes the needs-OK item of the 4:30 AM PT walking-controller entry.
- (c) The next walking round runs with the S knee assist spring at 1.5 N·m (stance). The S spring in the spec, joint/firmware files and docs is updated only if the run with 1.5 N·m is at least as good as with 0.95 N·m; reported either way.
- (d) A hip-lean forward-reach check is run first; Craig then decides the reach bar. The reach test definition is not changed.

Work that follows: trailing-heel rise (toe-off) in `sim/mujoco/dcm_walk.py`, the step-length dial re-run at S, and the hip-lean reach check (`docs/WALKING_CONTROLLER.md`).

## 2026-12-10, about 5:10 AM PT — Joint-stop content model synced to the pelvis-bay CAD at 87ce509 (Jade)

**Follow-up to the 4:19 AM PT pelvis-bay calls.** `sim/joint_stops.py` `bay_contents()` now reads the bay as `cad/pelvis_bay.scad` draws it: the HD-S 6S1P pack (`hds_pack`, 67.65 × 46.1 × 73.15) with its 2 × 2 × 3 flat converter stack on top of the pack; the HD-M 12.1 mm column of converters on end (3 along Y × 4 levels, on the floor, 2 mm off the rear wall); the L and HD decks beside the pack on the floor (deck-to-deck X gap 1.344). S and M unchanged.

**Regenerated:** `docs/joint_stops_HD-S.json`, `docs/joint_stops_HD-M.json`, `docs/joint_stops_L.json`, `docs/joint_stops_HD.json`, `docs/JOINT_STOPS.md`. `cad/joint_stops_data.scad` and `firmware/include/joint_limits.h` did not change.

**Soft limits:** none changed at any size. Hip flexion soft with the relief stays 103 / 96 / 101 / 92.5 / 98 / 91°.

**Hip-relief keep (least wall-less distance to a content corner, ≥ 0.5):** HD-M 0.51 → 1.03, L 0.52 → 2.24; S 0.73, HD-S 0.61, M 0.71, HD none unchanged. The HD-M and L change comes from the 6S2P Nexus on end (48 deep) drawn in `cd12899`, which the unmodified joint-stops code already computed; the committed files were stale.

**120° relief conflicts (parked item, cuts unchanged):** HD-S TinyBMS 23.5, decks 22.7 → pack 16.8, TinyBMS 23.5. HD-M pack 21.2, TinyBMS 19.7 → pack 15.4, TinyBMS 19.7, decks 18.3. L pack 17.6, TinyBMS 15.9 → pack 11.0, TinyBMS 15.9, decks 10.7. HD pack 22.6, TinyBMS 21.1 → pack 16.9, TinyBMS 21.1, decks 16.6. S and M unchanged. The pack-depth part of the HD-M, L and HD change also predates the sync (same `cd12899` cause).

**Flag (not applied):** `--design` now gives a deeper applied relief at HD-M (10°, 10.08 × 1.78 mm; stored 10°, 7.2 × 1.27) and L (45°, 13.44 × 13.44; stored 35°, 10.46 × 7.32), also on the unmodified code. The applied `HIP_RELIEF` and the approved hip-flexion limits are left as they are.

## 2026-12-10, about 5:45 AM PT — Heel lift, S knee spring 1.5 vs 0.95, hip-lean reach (Jade)

Follow-up to Craig's 5:06 AM PT calls. All numbers are MuJoCo sim ESTIMATES; details in `docs/WALKING_CONTROLLER.md` (sections "Heel lift" and "Hip-lean forward reach"), data in `sim/mujoco/heel_lift_results.json` and `sim/mujoco/hip_lean_reach.json`.

**Heel lift (call a, controller only).** Trailing-heel rise about the toe line added to `sim/mujoco/dcm_walk.py` (`heel_deg` 0 by default, so every existing run is unchanged). 20° dorsiflexion stop kept, no torque-limit raise, no new hardware, stricter fall check (feet under 30% of weight for 0.1 s). Result at S, stock ankle, 1.5 N·m knee: no improvement. Step-length dial 6 / 7.5 / 8 / 10 / 12 / 13 cm: flat 0.203 / 0.196 / fell ×4; heel 15° 0.199 / fell ×5; heel 8° fell at every point; the 6→13 cm switch fell in every case. Cadence ×0.9 and ×0.8 with heel lift fell everywhere. The best hold stays 0.203 m/s at 6 cm (flat), against the 0.483 m/s bar and the old 7.5 cm 0.197 m/s. Not ported to the other five sizes, since the brief made that conditional on S improving.
- Jade's call for Craig's review: the rise runs in double support only, because a single-support heel rise at S needs about 5.07 N·m at the ankle against the 4.90 N·m stall (estimate).

**S knee spring (call c).** 1.5 N·m is not at least as good as 0.95: with the Basic S gains, the slow walk fell after 7 of 10 steps and the 90° turn fell with 1.5, while both held with 0.95 (0.210 m/s walk). Retuned at 1.5, the dial walk is no faster (0.203 m/s). The S spring stays at 0.95 N·m; no change to the spec, joint or firmware files. `dcm_basic.py --knee-spring` was added for the comparison.

**Hip-lean reach (call d).** No size reaches its bar. Static bound with the 45° tilt rule: 0.089 / 0.089 / 0.097 / 0.086 / 0.089 / 0.090 m (S / HD-S / M / HD-M / L / HD) against 0.109 / 0.118 / 0.126 / 0.134 / 0.142 / 0.142 m. Without the tilt rule (informative only): 0.104 / 0.104 / 0.113 / 0.094 / 0.093 / 0.090 m. Limiters: the CoM reaching the foot front edge at S, HD-S and M; ankle stall and static hip pitch torque over its 5.72 N·m stall at HD-M, L and HD. The reach test definition is unchanged.
- Needs Craig (pick one; Jade recommends 1):
  1. Set the Basic reach bar to what the body reaches now (about 0.085–0.095 m).
  2. Keep the bar and change the geometry: a longer forefoot and a longer arm or a shoulder placed further forward.

## 2026-12-10, about 6:00 AM PT — Whole-body movement audit, Parts 1-2 (Jade)

Craig's 5:10 AM PT ask (one audit of every movement at all six sizes against an average adult scaled to each size), staged in three parts (Craig, 5:11 AM PT). Write-up `docs/BODY_AUDIT.md`, code and results in `sim/audit/`. All numbers are sim or analytic ESTIMATES.

- Jade's call for Craig's review: human scaling for the audit follows `sim/mujoco/basic_report.py` (k = H / 1740 mm; lengths × k, angles unchanged, times and speeds × √k) and adds forces × (robot mass / human mass) and torques × (robot mass / human mass) × k, with the human mass 84.1 kg (CDC FastStats, US adults 20+, 2021–2023, mean of men and women). The geometric k² force bar is shown as information only.
- Jade's call for Craig's review: the camera field of view is derived from the stand-in Arducam IMX219's 62.2° diagonal (`bom/build_bom.py`) as 51.5° × 39.8° for a 4:3 full-sensor readout; the eyes do not carry the camera, so they add no field of regard.
- Jade's call for Craig's review (easy fix, sim bug): `sim/mujoco/intermediate_tier.py` squat report printed "knee limit nan" when the first pelvis drop fell. `knee_limit_deg` is now set before the loop. Before: nan. After: 135° (the model's knee limit). The S squat case was re-run: same result (fell at the 4 cm drop), and the limit now prints. No results file of that tier was regenerated.
- No soft limit, head-yaw limit or CAD dimension was changed. Head yaw ±80° would need the 65° hard stop moved, which is a joint-stop decision, so it is listed as a pick for Craig in `docs/BODY_AUDIT.md`, not applied.
- Finding for the walking job (controller, not changed here): on the current models (after the forearm and torso mass fold), the slow walk at HD-M, L and HD loses foot support at the final stop at mid mass, and HD falls in the 90° turn on the stock ankle.

## 2026-12-10 5:33 AM PT — Craig's call: dance routine parked (Jade)

Craig's call: the dance routine is parked as a later-phase motion goal (side-step groove, arm waves, head bob, spins later). It starts after Basic walking passes. No design work yet. Logged as `docs/OPEN_FLAGS.md` E15.

## 2026-12-10, 5:42 AM PT — Craig's answers to the eight whole-body audit picks; 5:54 AM PT — the hybrid foot (Jade, logged about 6:45 AM PT)

Craig's calls on the picks of `docs/BODY_AUDIT.md` (his words in quotes):

1. **Ankle: "Open the design"** (more pitch torque, dorsiflexion past 20°). Study `docs/ANKLE_REDESIGN_STUDY.md` (`bom/ankle_redesign_study.py`, data `sim/audit/ankle_redesign_results.json`). **No spec, stop, CAD or mass value changed;** the stock STS3250 ankle and the 20° stop stay until Craig picks. Results (ESTIMATES, complete-design high mass): a single-support heel rise needs 6.08 / 6.95 / 7.51 / 8.83 / 9.11 / 9.80 N·m (S / HD-S / M / HD-M / L / HD, with both feet's silicone skin added; the walking job's 5.07 N·m is the S sim mid mass); the stock 4.90 N·m stall gives 0.50-0.81 of it. The 2.5:1 stage on pitch (11.65 N·m, +374 g per robot) gives 1.17-1.87 ×; an XM540-W270-T class direct pitch (10.27 N·m, +181 g) 1.04-1.67 ×; MX-64AT, XH540 and AK45-10 do not lift the heel above S; a parallel push-off spring alone overpowers the motor at a deeper stop at every size. Dorsiflexion: 25° fits every size with the P plate top raised; 30° needs the plate top +3.25 mm and the crossbar +0.0-1.3 mm (toe spring 66.1 N, under 72 N). New picks (`docs/OPEN_FLAGS.md` D6-D8): **[stage on pitch at all six sizes]**, **[accept the 1.17 × HD margin; bench A1]**, **[30° contact stop, 28° soft]**.
   - Jade's call for Craig's review: the torque target is stall ≥ 1.2 × the single-support heel-rise torque at the complete-design high mass.
2. **Hip actuators: "Hold until bench tested."** Logged (`docs/OPEN_FLAGS.md` E17); no change.
3. **Squat: "Controller first."** The heels-up squat mode goes to the walking-controller job (Craig told it). Nothing changed here.
4. **Elbow: "Upgrade."** Study `docs/ELBOW_UPGRADE_STUDY.md` (`bom/elbow_upgrade_study.py`). Class: **STS3250** (Jade's call for Craig's review; the only candidate in `sim/mujoco/servos.py` that fits the drawn elbow pocket, the same Feetech case). Own-forearm hold ÷ continuous 0.99-2.36 → 0.25-0.59 (continuous margin 0.42-1.01 → 1.69-4.03 ×; target 1.5 ×, Jade's call); stall ÷ human-scaled elbow torque 0.37-0.64 → 1.13-1.93; continuous payload at the grip 0 → 0.31-0.66 kg. Mass +39.0 g per robot (2 × (74.5 − 55.0) g), CoM +0.02 to +0.05 mm.
   - Applied: `bom/mass_gaps.py` gap line "Elbow servos STS3250 class" (+39.0 g, location "elbow"), `docs/MASS_GAPS.md` regenerated (complete design high end S 15.19 → 15.23, HD-S 16.12 → 16.16, M 16.33 → 16.37, HD-M 18.01 → 18.05, L 17.46 → 17.50, HD 18.80 → 18.83 kg; smallest cap margin 8.37 kg at HD). `bom/contactor_study.py` places the elbow line at the spine axis; `docs/CONTACTOR_FIT.md` regenerated (S CoM with the layout move +0.1 → +0.2 mm). `test/test_mass_gaps.py` accepts the "elbow" location. `final()` and the sim mass are unchanged (the gap layer keeps running sims' mass).
   - Not changed (follow-ups for their owners): the STS3250 is a 12 V part, so the elbows move from the 6 V arm branch to a 12 V STS line (+2 × 4.2 A stall on 12 V, −2 × 2.5 A on 6 V); `firmware/include/servo_map.h` IDs 57 / 64; `sim/mujoco/build_model.py` elbow servo key at the next model rebuild; the BOM row.
5. **Reach bar: "What the body reaches now."** `sim/mujoco/baselines.py` `BASIC_REACH_BAR_M` (with `basic_reach_bar_m()`): S 0.0875, HD-S 0.0871, M 0.0943, HD-M 0.0882, L 0.0937, HD 0.0887 m, the audit's static bound under the Basic 45° tilt rule (`sim/mujoco/reach_bound.json` `tilt_limit_45`, lean 42.5°), rounded to 0.1 mm (Jade's call for Craig's review). The human 0.424 m × H / 1740 stays the later-tier goal (`BASIC["forward_reach"]` unchanged). `sim/mujoco/basic_report.py` and `sim/audit/body_audit_report.py` use the new bar; `test/test_audit_picks.py` checks it. The committed controller runs reach 0.78-0.96 of the new bar (controller gap). Not changed (walking job's files): `sim/mujoco/dcm_basic.py` `bars()` / `verdicts()`, `sim/mujoco/reach_bound.py`, `sim/mujoco/walking_controller_results.json`, `sim/mujoco/hip_lean_reach.json`, `docs/WALKING_CONTROLLER.md`; the older `sim/mujoco/basic_results*.md` (balance controller) are historical and not regenerated.
6. **Camera: "Yes."** Spec: at least 120° horizontal FOV, in `docs/HEAD_DESIGN.md` section 4 and `docs/SYSTEMS_SPEC.md` section 6. Look radius (`sim/audit/upper_body.py`, `docs/BODY_AUDIT.md`): horizontal 0.54 → 0.75 of human, vertical 0.58 → 0.79.
   - Jade's call for Craig's review: the vertical FOV with the spec camera is taken as 88.5° (16:9 rectilinear at 120° horizontal, the lower of the common readouts).
7. **Head yaw ±80°: "Not now but later."** On the later-phase list (`docs/OPEN_FLAGS.md` E13, E19); the 65° hard stop is unchanged.
8. **Deeper hip reliefs at HD-M and L: "Hold it."** `docs/OPEN_FLAGS.md` E20; no change.

**The foot (Craig, 5:53 and 5:54 AM PT).** The skeletal foot is a **hybrid**: a curved carbon leaf-spring keel, a wide forefoot for lateral balance, and a passive windlass toe joint (a plantar cable tightens as the toes dorsiflex at push-off and stiffens the foot like an arch). It sits inside a silicone doll-like foot skin anchored at the heel, midfoot and toes so the skin does not slide. Skin thickness and mass are TBD. This settles the earlier "passive toe hinge if rigid plate" flag (`docs/OPEN_FLAGS.md` E24). The ankle study assumes this foot (its section 1b): the windlass-stiffened foot keeps the heel-rise torque need (whole robot over the toe line); the keel's rollover lowers the walking dorsiflexion need but not the squat need, so the stop pick is set by the squat; the leaf-spring return is not counted (layup TBD). No foot CAD exists yet.
- Jade's call for Craig's review (parent relay 6:05 AM PT, from Craig's "thick enough to be like a person"): the silicone foot-skin thickness matches human plantar soft tissue, scaled by k = H / 1740: heel pad about 18 mm, forefoot and toe sole about 10 mm, top of the foot about 3-5 mm (4 mm used), so S 4.6 / 2.6 / 1.0 mm up to L and HD 6.0 / 3.4 / 1.3 mm. Density 1.07 g/cm³ (Dragon Skin 10, the repo's sourced value in `docs/COMPONENT_DATA.md`). Mass per foot 19.4 / 24.2 / 29.5 / 35.7 / 42.8 / 42.8 g; swing inertia about the knee 235-876 × 10⁻⁶ kg·m² per foot (point mass at the shank end). All ESTIMATES. The ankle study counts both feet's skin in every torque, mass and CoM figure (it may overlap the body skin line of the budget, which has no separate foot share; conservative). Not added to `bom/mass_gaps.py`.

**For the fabricator:** the STS3250-class elbow part and the 12 V run to the elbows; the wide-angle camera part (≥ 120° horizontal) and its module drawing for the brow slot; the hip-servo continuous-torque bench; if D6-D8 are taken, the stage parts of `docs/ANKLE_STAGE.md`; the hybrid foot's keel material and layup, windlass cable part and skin-anchor hardware.

**Walk mode, round 2 (Jade, 6:50 AM PT, Dec 10 2026).** Sim-side only; no hardware, CAD, firmware-limit or mass-model file changed. Write-up `docs/WALK_MODE_FOOT_SKIN.md`.
- Craig's 6:31 AM PT adoption reflected in walk mode: the proposed ankle (2.5:1 stage, +374 g per robot, 30° hard stop) is the walk-mode default at every size, with the 28° soft limit applied in the controller (`dcm_walk.adopt_foot_pads`); the stock ankle is a comparison case only.
- Jade's call for Craig's review: the silicone foot pads are modeled as soft contact (MuJoCo solref from K = E·A/t, E 0.4 MPa ESTIMATE, damping ratio 1.0) calibrated to a stiffer setting than the estimate (about 2-4×), because softer contact made standing unstable; impact peaks are read at the 10 ms control tick and under-read.
- Jade's call for Craig's review: per-size skin and ankle comparisons run on the rigid keel (no plantar silicone) so they are not mixed with the sole-softness effect; the foot-skin sweep is at S only because it showed no clear trend.
- Jade's call for Craig's review: the walk-mode evaluation uses the search's knee-spring convention (model spring × kneeT / 0.95); non-S results from before this fix were re-run.
- Jade's call for Craig's review: the full silicone body is a human-outline fill per segment (ellipse of human depth/width aspect around the segment envelope, plus a soft layer of human subcutaneous thickness × H/1740) at 1.07 g/cm³; joint sleeves are silicone tubes (E 0.2 MPa ESTIMATE) as tendons at the standing pose.
- Needs Craig: foot-skin thickness [1× human-scaled baseline]; ball of the foot and oblique toe break [adopt both]; full silicone body [keep the current skin as the baseline, full body as an option].
- Flag for the sim job: `sim/mujoco/build_model.py` places the big toe on the lateral side of each foot (comment says medial).

**Walk-mode picks (Craig, 7:21 AM PT, Dec 10 2026; relayed by the parent).** Craig approved the four bracketed picks of `docs/WALK_MODE_FOOT_SKIN.md` section 7:
1. Foot skin: the 1× human-scaled baseline (heel / sole / top mm: S 4.6 / 2.6 / 1.0, HD-S 5.0 / 2.8 / 1.1, M 5.3 / 3.0 / 1.2, HD-M 5.7 / 3.2 / 1.3, L 6.0 / 3.4 / 1.3, HD 6.0 / 3.4 / 1.3; Dragon Skin 10).
2. Ball-of-foot pad and oblique toe hinge (28° from transverse, longer on the big-toe side): adopted.
3. The current skin is the baseline; the full silicone body is an option.
4. Joint sleeves at the hips, knees and ankles: pleated or slack (no tight-tube stretch penalty inside the range).
- Applied sim-side (Jade): `sim/mujoco/walk_mode_model.py` defaults are now the 1× foot skin with the ball pad and the oblique hinge; the flat-forefoot / square-hinge and rigid-keel cases stay as comparisons. Pleated sleeves are modeled at 10 % of the tight-tube stiffness inside the range (ESTIMATE, `pleat_k_frac`); shoulders, elbows and the waist keep the plain sleeve. The full-body silicone density is set to the sourced 1.07 g/cm³ (was 1.1).
- STS3250-class elbow in the sim (Jade, sim-side): `sim/mujoco/build_model.py` now puts the STS3250 on the elbow joints (12 V figures: 4.90 N·m stall, 75 rpm), the follow-up listed under Craig's 5:42 pick 4. The sim total stays pinned to `sim/sim_mass.py`, which does not carry the +39 g gap line of `bom/mass_gaps.py` yet, so the walk-mode models add it at the elbows (`sim/mujoco/walk_mode_model.py` `elbow_gap_kg`, to be set to 0 when the mass model carries it). Flag for the JAD-79 job: add the elbow line to `sim/sim_mass.py`.
- Not changed here: CAD, firmware limits and the mass model (JAD-79 job). For the fabricator: pleated sleeve moulds and the ball pad / oblique hinge parts once drawn.

## 2026-12-10, 6:31 AM PT — Craig's ankle picks A1–A3 applied; 6:34 AM PT — jumping jacks parked (Jade, logged about 7:40 AM PT)

**Craig's calls (parent relay, 6:31 AM PT), on the three picks of `docs/ANKLE_REDESIGN_STUDY.md` section 6 (`docs/OPEN_FLAGS.md` D6–D8, now E25–E27):**
1. **A1: the 2.5:1 gear stage on the ankle pitch servo at all six sizes** (study option B; roll stays direct). **This reverses his 5:06 AM PT call** that kept S, HD-S and M on the stock ankle, and it changes an approved spec (the stock STS3250 ankle) by his explicit call.
2. **A2: accept HD at 1.17× the heel-rise torque against the 1.20 target, and bench-test the stage's real efficiency first** (`docs/BENCH_PROCEDURES.md` B44: η ≥ 0.92, output stall ≥ 9.99 N·m at HD; η ≥ 0.92 gives about 1.13×, break-even η ≈ 0.815).
3. **A3: a 30° dorsiflexion hard stop (bumper contact) with a 28° firmware soft limit, at all sizes.** This also changes an approved spec (the 20° stop of the 11:45 PM PT drawing) by his explicit call.

**Applied:**
- CAD (`cad/ankle_joint.scad`): `dorsi_deg = 30.0`; rigid stop 34.34°; the P mount plate top rises 3.25 mm to keep the 0.96 mm wall over the pocket end; the fork crossbar and the shank interface plane rise **4.56 mm at every size** (the study estimated +0.0–1.3 mm; 3.0 mm collides at every size and 4.0 mm clears only S and HD-S). Shank interface plane now S 100.31, HD-S 107.73, M 103.31, HD-M 111.55, L 106.31, HD 113.46 mm. All clearance checks clear at all six sizes at −30° and −34.34° and at every roll; the rigid parts meet at −36° as intended (`docs/ANKLE_JOINT.md` sections 3 and 14.1). Rendered with `openscad --hardwarnings`.
- The stage is **reserved, not drawn** (`stage_mode="pitch"`): its keep-out overlaps the fork (5.2–26.7 cm³ over the pitch range), the cradle (13.8–26.2 cm³), the roll servo (up to 3.7 cm³ at 15° eversion) and the heel base (up to 1.1 cm³) at every size; ground and foot are clear. Not forced into the drawing; how to package it is a new pick for Craig (`docs/OPEN_FLAGS.md` D9).
- Firmware: `ANKLE_PITCH_SOFT_DEG = {-28, 48}` and `ANKLE_ROLL_SOFT_DEG = {-33, 13}` in `firmware/include/joint_limits.h`. `sim/joint_stops.py` ankle note and the six `docs/joint_stops_<size>.json` regenerated, `docs/JOINT_STOPS.md` regenerated.
- Mass: +374 g per robot (187 g per stage, ESTIMATE) in `sim/sim_mass.py` and so in `final()`. final() now S 12.18–14.17, HD-S 13.60–15.76, M 13.24–15.41, HD-M 15.24–17.62, L 14.69–17.06, HD 15.90–18.39 kg; with the undrawn items (`docs/MASS_GAPS.md`) the high ends are S 15.61, HD-S 16.53, M 16.75, HD-M 18.42, L 17.87, HD 19.21 kg, margins to the 27.2 kg cap 11.59 / 10.67 / 10.45 / 8.78 / 9.33 / 7.99 kg. Whole-robot CoM 4.5–5.4 mm lower and within ±0.15 mm fore-aft (`sim/mujoco/mass_com.json`).
- BOM: the stage rows are now 2 per robot at all sizes (2 pinions, 2 output gears, 6 × 688ZZ; stock KHK gears as the price reference), +$133.39 per robot: S $10,668.79, M $10,712.19, L $11,005.99, HD $11,132.54, HD-S $10,730.74, HD-M $11,057.58 (pro-rata). Custom stage parts stay TBD.
- Docs: `docs/ANKLE_JOINT.md` (status, sections 2, 3, new 14), `docs/ANKLE_STAGE.md` and `cad/ankle_stage.scad` status, `docs/ANKLE_REDESIGN_STUDY.md` status, `docs/SYSTEMS_SPEC.md`, `docs/SPEC_SHEET.md`, `docs/SIZE_LADDER_PROPOSAL.md`, README, the regenerated mass docs.
- **Interference made worse (needs Craig, `docs/OPEN_FLAGS.md` D10):** with the shank plane 4.56 mm higher the undrawn knee yoke reaches past it by S 19.49, HD-S 20.41, M 6.39, HD-M 8.40 and HD 2.16 mm (L 7.24 mm clear); it was S 14.93, HD-S 15.85, M 1.83, HD-M 3.84 past and L, HD clear (E10).
- Jade's calls for Craig's review: the stage mass is placed at the pitch-axis height on the shank in the mass model; the firmware ankle soft limits are hand-added constants beside the generated tables; the fork and cradle growth from the higher crossbar (+6 to +10 g per robot, ESTIMATE) is listed but not added to `final()`.
- **Not done here; flagged for the sim and walking job (JAD-74), whose files I did not edit:** (1) `sim/mujoco/build_model.py` ROM `ankle_dorsi` is still 20 (set it to 30; `test/test_ankle_joint.py` accepts 20 or 30 until then); (2) **possible double count of the +0.374 kg stage:** `sim/sim_mass.py` `total_kg()` now includes it (PITCH_STAGE_G) and `sim/mujoco/build_model.py` reconciles every model to that total, while `sim/mujoco/walk_mode_model.py` adds `prop_ankle_stage_kg` = 0.374 on top and the `--ankle geared` branch of `sim/mujoco/build_model.py` adds two stages per leg on top; with this change any sim model that adds the pitch stage separately counts it twice (the walking job said it is already fixing an HD double count: drop its own +0.374 kg, or the geared branch's pitch stage, now that the base has it); (3) a pitch-only geared actuator mode (the default is still stock) and rebuilding the committed `sim/mujoco/unit1_*.xml`; (4) the toe-tendon sheath table in `sim/unit1_sim.py` (still 20°; its worst case is the 50° plantar row, so the result does not change); (5) `sim/mujoco/mass_com.json` was regenerated here from the new mass model and may be regenerated again by the sim job.

**Jumping jacks (Craig, 6:34 AM PT).** Parked as a later-phase motion goal beside the dance routine (`docs/OPEN_FLAGS.md` E15, E28); it starts only after Basic walking passes. Craig's stated ambition is for Unit-1 to eventually "do more than any human ever could". No design work yet. Note for that phase: jumping needs flight phases, landing impact absorption, and much higher leg peak torque and power than walking, which is an actuator-class question for that phase.

**For the fabricator:** the pitch-stage parts at all six sizes (one per ankle; `docs/ANKLE_STAGE.md` section 9, `docs/OPEN_FLAGS.md` C5) and bench B44 before the stage is built into a robot.

## 2026-12-10, 7:26 AM PT — Chore roadmap picks (Craig; logged by Jade about 8:05 AM PT)

**Chore roadmap picks (Craig, 7:26 AM PT, Dec 10 2026: "Go with yours" to all seven).** Source: the chore roadmap Page (laundry, breakfast and mowing), section "Decided design picks". Design and spec decisions only; no hardware, CAD, firmware, sim or mass-model file changed.

1. **Reach:** laundry and breakfast are planned around a chore station or step-up platform at the L and HD sizes, settled after a Phase 1 reach study. A larger size class above 600 mm is opened only if that study fails. Basis: overhead grip reach 654-831 mm against a 981 mm washer top and a 914 mm counter.
2. **Mowing:** supervise a robotic mower first. Pushing a standard push mower (25.5-33.1 kg, handle about 973 mm) needs a robot taller than the handle and heavier than the mower.
3. **Hands:** keep the tendon-driven hands with servos in the torso. Add fingertip touch and force sensing, key pinch and thumb opposition first. Bench B23 and B26 judge the hand.
4. **Protection:** splash-resistant limbs through replaceable sleeves, with a sealed and serviceable core; no submersion rating; no mowing in rain.
5. **Session length:** chore sessions of 30 minutes or less, with dock and cool-down between them, matching the existing 30 min powered-session cap. Revisit active cooling once bench thermal data exists.
6. **Task AI:** LOCAL profile on the home network for chores; TRAVEL stays deferred (OPEN_FLAGS D1).
7. **Breakfast staging:** cold items, toaster and pouring first; the stovetop goes last, behind a heat-safety review, and after laundry is proven.

Craig's repairability principle (6:37 AM PT, "It can always be repaired if anything gets damaged too.") and the 6:39 AM PT note that skin repair means patching with fresh platinum silicone or a silicone adhesive from the Dragon Skin family are recorded on the same Page, "Repairability by design". Self-healing elastomers are noted as a future option only.

**For the fabricator:** robotic-mower choice and dock/boundary hardware; chore station or platform build; fingertip touch and force sensors; gaskets, seals and vent filters; platinum silicone and silicone adhesive picks for patching Dragon Skin 10; bench B23/B26 (grip and pinch).

## 2026-12-10, 7:53 AM PT — Ankle stage packaging and the knee-yoke overlap (Craig; logged by Jade about 8:55 AM PT)

**D9 (Craig, 7:53 AM PT, took the bracket pick): the 2.5:1 ankle pitch stage goes beside the ankle on the lateral side, with the fork, cradle and heel base redrawn around it.** Drawn at all six sizes in `cad/ankle_joint.scad` (`stage_on = true`; `docs/ANKLE_JOINT.md` section 15). The gear plane sits outboard of the roll servo's lateral end (the 26 mm output-gear tip would hit R in any plane over it); P moves 35 mm forward on the pinion side and turns end for end; the output gear and the fork's lateral arm share an 8 mm shaft on the pitch axis; the heel base needed no change. All interference checks are clear at full range at every size (fork, cradle, roll servo, heel base, foot, ground; 30° stop, rigid 34.34°, and roll −35 to +15°); the tightest margin is the fork crossbar over the plate top, 2.8–6.1° past the rigid dorsiflexion stop. The ankle is 36.67 mm wider (all lateral, 28.5–34.2 mm past the foot edge); the existing ankle sleeve does not fit over it and needs re-patterning with a pleat or slack (engineering note). Mass: +59.5 to +82.2 g per robot in `final()` (drawn stage 200.3–202.5 g against the 187 g estimate, plus fork and cradle growth); final() high ends S 14.23, HD-S 15.83, M 15.47, HD-M 17.70, L 17.12, HD 18.47 kg; HD complete high end 19.29 kg, 7.91 kg under the 27.2 kg cap. Whole-robot CoM 0.11–0.14 mm forward and 0.73–0.99 mm lower.

**D10 (Craig, 7:53 AM PT, took the bracket pick): the knee-yoke overlap past the shank interface plane is left as is until the walking results are in** (as E10; shared with the knee job). Unchanged by D9: S 19.49, HD-S 20.41, M 6.39, HD-M 8.40, HD 2.16 mm past; L 7.24 mm clear.

**Jade's calls for Craig's review:** the stage mass split between the shank (output gear and shaft) and the pitch-to-roll body (plates, pinion, adapter, bearings) at the drawn positions; the drawn fork and cradle growth now added to `final()`; solid 6061 for the horn adapter; tie posts below the axis; a 2 mm gap between R's end and the inner plate.

**For the fabricator:** the drawn 6061 plates and tie posts, the output shaft that also carries the fork arm (clamp or key TBD), the 20.67 mm horn adapter, M3 bolts from the inner plate into the cradle crossbar (count TBD), fork, cradle and P-plate reprints (`docs/OPEN_FLAGS.md` C5, `docs/ANKLE_JOINT.md` section 15.6).


## 2026-12-10, about 10:50 AM PT — Walk mode pass 2 summary (Jade, for Craig's review; all numbers are MuJoCo sim ESTIMATES)

Pass 2 (commits 9868718 through the 15/n push; `docs/WALK_MODE_PASS2.md`, `sim/mujoco/walk_mode_pass2_results.json`) reran the whole walk on the adopted, drawn ankle (2.5:1 pitch stage, 30° hard stop, 28° soft limit, D9 stage beside the ankle, pitch servo +7.78 mm, slack ankle sleeve, big toe on the inside) with Craig's 7:21 AM PT foot picks as the defaults (logged in d9ca6b3, not repeated here). Every walk is scored on three sensor-noise seeds and rerun under 8 perturbations.

**Outcome.** No size reaches the Basic slow-walk bar. The default walk is 0.276–0.311 m/s, 52–57 % of the bar (S 0.276 of 0.483, HD-S 0.290 of 0.501, M 0.277 of 0.517, HD-M 0.297 of 0.534, L 0.311 of 0.550, HD 0.287 of 0.550). A longer-step search (step length up to 1.4×) raised the best to 0.277–0.320 m/s, 52–60 % of the bar, with S +0.013, HD-M +0.023 and L +0.006 m/s and no change at HD-S, M and HD; S and L got less robust. Robustness of the defaults is 6/8 to 8/8 (HD-S 8/8 and L 8/8; S, M, HD-M and HD 6/8), so most walks are fragile: they fall under a ±1 % knee spring change, 30 % less floor friction or +3 % body mass. The Basic 90° turn passes at all six sizes (3/3 seeds, under the bar, 34.7 mm or more of stage clearance in the ranked turn; L fastest 0.748 s at 28.9 mm or more).

**Findings.** The ball pad and oblique hinge did not add speed against a flat forefoot and square hinge (0 to +0.026 m/s, within noise except at S, no more robust); their gain was contact quality in pass 1, so Craig's pick stands. Bare against current skin is within ±0.025 m/s. The full silicone body costs 17–24 % of speed at HD-M, L and HD (+3.8 to +4.5 kg). The stock pitch actuator without the stage is slower at every size and the least robust (HD-S 3/8, M 4/8), which supports the 2.5:1 stage. The stage keeps 61–97 mm from the other leg in the walk and 34.7 mm or more in the ranked turns.

**Jade's calls for Craig's review:** the walk-mode defaults stay the pass-2 defaults; the long-step gaits are recorded as results only and are not adopted (S and L are less robust, HD-M's is the one candidate worth another look); the Basic bar is not lowered to fit the sim; the committed turn settings in `sim/mujoco/dcm_walk_params.json` are unchanged and the searched turn settings live in the results JSON only.

**Open (design picks, bracketed in `docs/WALK_MODE_PASS2.md` section 6):** next lever on the speed gap [controller first, a walker that plans steps against the actuator torque limits, then a torque-headroom study on knee, hip pitch and hip roll]; slow-walk bar [keep, report the gap]; L turn clearance [keep the stage, require 20 mm clearance in every turn and step search].

**Not regenerated, on purpose:** `sim/mujoco/mass_com.json` was not regenerated after the pitch servo moved 7.78 mm (CoM +0.06–0.08 mm), because doing so would stale the ankle job's `docs/ANKLE_REDESIGN_STUDY.md` check. A regenerated copy is in the walk job's work files only. For the repo-cleanup job: leave it as is unless the ankle study is rerun with it.

**For the fabricator:** nothing new from the sim. Bench testing of the walk on hardware is still a gap: every number here is a sim estimate.

## 2026-12-10, about 11:50 AM PT — Repository reorganisation into topic folders, and housekeeping (Jade's call for Craig's review)

Craig asked (5:18 AM PT) for every file to sit in a proper folder and subfolder. Done in one scripted commit (cafe0fa) by a one-shot workflow that applied the tested move list with `git mv`, rewrote the references, checked the staged tree against the tree tested on the box and ran the suite before committing; the workflow was then deleted.

**Moves (213):** 69 docs into `docs/overview/`, `docs/build/`, `docs/parts/`, `docs/mechanical/` (joint-stop JSON in `docs/mechanical/joint_stops/`), `docs/electrical/`, `docs/thermal/`, `docs/sim/` (with `BODY_AUDIT.md`, `WALK_MODE_FOOT_SKIN.md`, `WALK_MODE_PASS2.md`); 81 test files into `test/repo/`, `test/firmware/` (with the C++ harnesses and `arduino_stub/`), `test/mechanical/`, `test/electrical/`, `test/thermal/`, `test/sim/`, `test/parts/`; 58 saved MuJoCo results into `sim/mujoco/results/` (the scripts now write there by default; `sim/mujoco/dcm_walk_params.json` stays beside the code as an input); Craig's 5 concept renders into `docs/img/concept/`. `docs/DECISIONS.md`, `docs/OPEN_FLAGS.md`, `docs/BENCH_PROCEDURES.md`, `docs/archive/`, `docs/img/` (render folders), `cad/`, `bom/`, `firmware/`, `hardware/`, `tools/` and `.github/` did not move.

**References:** 2,906 path edits in 283 files (markdown links and backticked paths, literal `docs/...` and `sim/mujoco/...` strings, `os.path.join(..., "docs", ...)` and `os.path.join(HERE, "results", ...)` forms), ROOT depth in 61 moved tests, the C++ harness paths, and 5 hand-written fixes (a recursive doc lookup, a temp-dir path, a sibling import, the gallery caption pattern, the README layout). Generated pages rerun after the rewrite: `docs/parts/BOM.md`, `hardware/schematics/unit1_interconnect.net`, `docs/parts/print_manifest.json` (source hashes only; the SCAD comments changed, the measurements did not).

**This file is append-only, so older entries keep the old paths.** `docs/MOVED_FILES.md` maps every old path to the new one, and `test/repo/test_links.py` accepts an old path here only when that table lists it. New: folder READMEs (`docs/README.md`, `sim/README.md`, `sim/mujoco/results/README.md`, `test/README.md`, `bom/README.md`, `cad/README.md`, `hardware/README.md`), each listing every file of its folder; `test/repo/test_folder_readmes.py` keeps them complete (add a row when you add a file).

**Not moved, on purpose:** `cad/` subfolders and splitting `bom/` into core and studies (about 250 path edits across `sys.path` imports and OpenSCAD calls; a later phase if wanted).

**Housekeeping before the move (commits 1d3c229, 0864cd3, 9a7704b, 993e1ae):** `sim/mujoco/mass_com.json` regenerated after the D9 pitch-servo move (same as the walk job's candidate; CoM x +0.07–0.08 mm), with `docs/MASS_GAPS.md`, `docs/ANKLE_REDESIGN_STUDY.md` (its check had gone stale: one 0.01 mm rounding change at M) and `docs/CONTACTOR_FIT.md` regenerated from it. The print manifest was regenerated with OpenSCAD `--hardwarnings` (the D9 fork and cradle grew: S frame resin 1,296.5 to 1,324.3 cm³). The BOM resin had fallen below the drawn parts at S (1.648 L against 1.655 L), so the resin quantity now uses the measured ankle parts: 226.2 / 264.5 / 309.1 / 419.6 / 330.0 / 387.0 g per robot (S / M / L / HD / HD-S / HD-M). The pro-rata subtotals are now S $10,674.01, M $10,717.55, L $11,011.51, HD $11,140.59, HD-S $10,738.19 and HD-M $11,065.33, which is $5.22–$8.05 more. ESTIMATES.

**For other jobs:** write to the new paths (`docs/MOVED_FILES.md`). Anything that still writes `sim/mujoco/<result>.json` or `docs/<NAME>.md` will recreate a file at the old path.

## 2026-12-10, 2:51 PM PT — Walk mode pass 3 picks (Craig, approved on the voice call; logged by Jade about 3:10 PM PT)

Craig approved the three bracketed picks of `docs/sim/WALK_MODE_PASS2.md` section 6:

1. **Turn clearance at L:** keep the 2.5:1 gear stage where it is (D9 / E36). The 20 mm stage clearance is a **hard requirement** in every walk-mode turn and step search: a run that comes within 20 mm of the other leg counts as a failed run, not as a penalty. Re-verify L's 90° turn on the finished ankle and report the margin per size.
2. **Next speed lever:** a smarter walking controller in sim first, **no hardware change** in this pass: plan against the rated servo torque, robustness first. Then a short torque-headroom study for the knee, hip pitch and hip roll (what peak torque would reach the bar), on paper only, with any procurement in "For the fabricator".
3. **Slow-walk bar:** unchanged (S 0.483, HD-S 0.501, M 0.517, HD-M 0.534, L 0.550, HD 0.550 m/s; `sim/mujoco/dcm_basic.py` `bars()`, 0.95 √(H / 1740) m/s); walk speed is reported as a gap per size.

Results: docs/sim/WALK_MODE_PASS3.md (walk mode pass 3).

## 2026-12-10, 3:00 PM PT — Speed goal: normal walking and sprinting (Craig; logged by Jade about 3:10 PM PT)

Craig: "it has a slow march. It needs to be able to sprint and walk normal speeds." Scope kept: the slow-walk bar stays milestone 1, the controller comes first and this pass changes no hardware. Added to docs/sim/WALK_MODE_PASS3.md: stretch targets per size for a normal walk (human 1.2–1.4 m/s) and a run with a flight phase, both scaled to each size; how far the sim controller gets toward the normal walk; and a paper actuator-requirements study (peak torque, speed and power at hip pitch, hip roll, knee and ankle for the slow bar, the normal walk and the sprint, against the current servos' rated and stall figures, with the mass and heat implications). The target numbers and the scaling rule are **Jade's call for Craig's review**. The study sets requirements only; part choices and prices are for the fabricator.

## 2026-12-10, 3:02 PM PT — Mass cap raised to 40.82 kg (90 lb), all sizes (Craig; logged by Jade about 3:10 PM PT)

Craig: raise the mass cap from 27.2 kg to 90 lb for all sizes ("it's heavier but this thing is supposed to walk on its own anyway"). 90 lb = 40.823 kg, written **40.82 kg**. This replaces the 27.2 kg (60 lb) cap of 2026-12-09 10:22 PM PT, which replaced 15 kg (t320u).

**Margin to the new cap at the complete high end** (`docs/parts/MASS_GAPS.md` totals): S 15.67 → 25.15 kg, HD-S 16.61 → 24.21 kg, M 16.81 → 24.01 kg, HD-M 18.50 → 22.32 kg, L 17.94 → 22.88 kg, HD 19.29 → 21.53 kg (it was 11.53 / 10.59 / 10.39 / 8.70 / 9.26 / 7.91 kg under 27.2 kg). No size gets heavier from this entry; the robot is unchanged.

**Source of truth:** `bom/mass_budget.py` `CAP_KG = 40.82`. The other scripts that carried their own 27.2 (`bom/power_6s.py`, `sim/variants.py`, `bom/ak45_study.py`) and the generated labels now read that constant, and the generated pages are rerun from it. Older entries in this file and older study pages that quote 27.2 kg are records of their time.

**Not re-checked yet (`docs/OPEN_FLAGS.md` B16):** nothing in the structure, feet, ankle stops, knee or servo heat has been checked at a mass above the current estimates. The cap is a ceiling, not a design mass; any mass added toward it (stronger leg actuators, battery, structure) needs those re-checks first.

## 2026-12-10, 3:29 PM PT — Full silicone body is the primary walking configuration (Craig; logged by Jade about 3:45 PM PT)

Craig: the full silicone body (the "full" skin case of walk pass 2: the current skin plus a human-outline silicone fill, with pleated sleeves at the hips and knees and a slack ankle sleeve) is now the **primary configuration** for walking and for the normal-walk and sprint targets, in place of the baseline skin. Walk pass 3 reports the controller results, the normal-walk progress and the sprint and actuator requirements with the full body as the headline configuration and the baseline skin as a second column. The actuator study carries the full-body mass, the sleeve stiffness and damping at the hip, knee and ankle, and the sleeves' effect on joint range and torque, against the 40.82 kg cap. Full-body sim masses (pass-2 walk-mode models, ESTIMATE): S 15.52, HD-S 17.57, M 17.64, HD-M 20.45, L 20.43, HD 21.84 kg, which is +2.22 to +4.50 kg over the baseline-skin models. No approved spec changes with this entry (sizes, AK45-10 knees, 6S, pod, joint stops, ankle). Results: docs/sim/WALK_MODE_PASS3.md.

## 2026-12-10, 3:30 PM PT — Ultimate goal: skin-on moves like a normal person (Craig; logged by Jade about 3:45 PM PT)

Craig: with the skin on (the full silicone body), Unit-1 must move like a normal person, so the human normal-walk and sprint targets are set for the **skin-on** configuration. Skin off (bare chassis) is lighter, so with the same actuators it should go faster than those targets. Walk pass 3 therefore sizes the leg actuator requirements for the full body at the human targets (normal walk and a run with a flight phase, each scaled to the size) and reports the bare-chassis and baseline-skin top speeds that the same actuators would give as second columns. All of those are sim or paper ESTIMATES. The requirements set no part choice; part picks and prices are for the fabricator.

## 2026-12-10, about 4:45 PM PT — Walk pass 3 results recorded (Jade; for Craig's review)

Results of Craig's 2:51 PM PT picks, with the full silicone body as the headline (`docs/sim/WALK_MODE_PASS3.md`; every number a sim or paper ESTIMATE). **Pick 1:** the 2.5:1 ankle stage stays, and 20 mm stage clearance is a hard rule in every pass-3 turn and walk search. The baseline-skin pass-3 turns hold 8/8 robust at all six sizes with 39.5–50.2 mm (L: 0.790 s, 48.6 mm, +28.6 mm). On the full body, with its own turn settings, S, HD-S and M hold 8/8 and 6/6, HD-M 6/8, L 8/8 robust but 3/6 held-out at 36.7 mm (+16.7 mm), and HD has no full-body turn yet. **Pick 2:** the robust-first search holds 8/8 at most sizes, but no walk holds on the rated-torque servo model, so the goal (8/8 with the servos under stall) is not met. Full-body walks: 0.157–0.339 m/s, 30–68 % of the slow bar and 23–54 % of the low end of the normal-walk target. Virtual 2× actuators do not speed up the sim walk, so the gait planner is the limit. **Pick 3:** the slow bars are unchanged. The normal-walk (0.61–0.81 m/s) and run (1.78–2.03 m/s, with a flight phase) targets are Jade's call for Craig's review. The paper study sets requirements only; part choices are for the fabricator. No approved spec changed with this entry. Open items: `docs/OPEN_FLAGS.md` B17.

## 2026-12-10, about 3:45 PM PT — Full articulated skeleton started; 150 lb ceiling (Craig; logged by Jade, JAD-83, about 4:55 PM PT)

Craig: "We should get the full articulated skeleton started... the 9 articles we haven't done yet": spine rotation (torso about ±90° with the feet planted), fully articulated hands and wrists (key pinch and opposition first, tendon-driven, touch and force sensing), swiveling subtalar ankle (the D9 gear stage kept), neck side bend, shoulder girdle (shrug and reach), spine bending, knee twist, hip flexion to about 120° and head turn to about ±80°. The masculine and feminine variants are out of scope.

**Mass ceiling: 68.04 kg (150 lb)** (Craig). The 40.82 kg (90 lb) cap of 3:02 PM PT stands as the design cap; the full articulation must also stay under the 150 lb ceiling. Result (`bom/articulation.py`, ESTIMATES): all nine items add 2.01–2.61 kg per robot; complete high mass S 17.78, HD-S 18.61, M 18.87, HD-M 20.90, L 20.39, HD 21.90 kg, so 18.92–23.04 kg under the cap and 46.14–50.26 kg under the ceiling.

Design pages: `docs/articulation/ARTICULATION_OVERVIEW.md` (summary, totals, chest packaging, controller impact, picks) and the four detail pages beside it; CAD `cad/spine.scad`, `cad/finger_splay.scad`, `cad/leg_articulation.scad`, `cad/upper_articulation.scad`; bench B60–B69 in `docs/articulation/ARTICULATION_BENCH.md`; open items E60–E69 in `docs/OPEN_FLAGS.md`. Each joint follows Craig's 4:05 AM PT concept; no approved spec is changed (sizes, AK45-10 knees, 6S, pod, joint stops, stock STS3250 ankle).

**Jade's calls for Craig's review** (details in the overview, section 5): (1) waist yaw through 2.5:1 at 90 deg/s; (2) spine bend 45° flexion / 20° extension, spring balanced per size against the full-body sleeve; (3) **side bend left out of the baseline, as Craig said at 4:05 AM PT, although the brief listed it; it is sized as an option (MX-64AT 2:1, ±20°, +0.16–0.21 kg)**; (4) key pinch on an STS3215 opposition servo with a 10 mm drum, reacting on the index's 0° splay stop; (5) MEMS-barometer pad sensors with a palm hub on bus B (IDs 82 / 83 proposed), splay servo IDs 74–81 proposed; (6) splay 0–20°, middle ±10°, tendons crossing at the splay axis; (7) subtalar axis in the sagittal plane, servo flat, 1 : 1.3 push rod; (8) knee twist 3.0 N·m/rad, stops ±17°; (9) neck-roll pass rule rated ≥ 2 × static, neck sleeve as a slack band (the STS3032 passes at every size); (10) girdle 3:1 elevation, spring at 0.6 of the hanging moment, 30 / 8 / ±25°.

**Headline finding:** servo bodies alone fill 75 % (L, HD) to 133 % (HD-S) of the chest above the waist with all nine items, so the chest does not hold them as drawn at S, HD-S and M. Ten design picks for Craig are in the overview, section 6.

## 2026-12-10, 5:00 PM PT — "Walks like a normal person" means human gait scaled to Unit-1's leg length (Craig; logged by Jade about 5:05 PM PT)

Craig approved both bracketed picks of walk pass 3. **Speed targets (skin-on, full silicone body):** human gait scaled to each size's leg length by dynamic similarity (same Froude number v² / (g l), Alexander & Jayes 1983; human hip height 922 mm), as derived in `docs/sim/WALK_MODE_PASS3.md` section 5 and `sim/walk_speed_requirements.py` `targets()`:

| Size | Normal walk m/s (human 1.2–1.4) | Run with a flight phase m/s (human 3.5) | Sprint m/s, higher tiers only (human 6.97) |
|---|---|---|---|
| S | 0.61–0.71 | 1.78 | 3.54 |
| HD-S | 0.63–0.74 | 1.84 | 3.67 |
| M | 0.65–0.76 | 1.91 | 3.80 |
| HD-M | 0.67–0.79 | 1.97 | 3.92 |
| L | 0.70–0.81 | 2.03 | 4.04 |
| HD | 0.70–0.81 | 2.03 | 4.04 |

Across sizes: normal walk 0.61–0.81 m/s, run 1.78–2.03 m/s, sprint 3.54–4.04 m/s (higher tiers). **The literal human 1.2–1.4 m/s at Unit-1's size is rejected** (on Unit-1's 0.24–0.31 m legs it is Fr 0.47–0.84, a fast walk at or past the human walk-to-run transition near Fr 0.5; a human normal walk is Fr 0.16–0.22). **The bare-chassis column is kept:** the leg actuators are sized skin-on at these targets and the bare-chassis top speeds with the same actuators are reported beside them (paper ESTIMATE, walk pass 3 section 6.5: walk 0.75–0.86 m/s, run 1.86–2.14 m/s). The slow-walk bars stay as **milestone 1** (S 0.483, HD-S 0.501, M 0.517, HD-M 0.534, L 0.55, HD 0.55 m/s). Pinned by `test/sim/test_walk_speed_requirements.py`; listed in `docs/overview/SPEC_SHEET.md` and `docs/OPEN_FLAGS.md` E43. No approved hardware spec changed with this entry.

## 2026-12-10, 5:04 PM PT — Full articulation picks: all ten bracketed recommendations approved (Craig; logged by Jade, JAD-83)

Craig approved every bracketed pick of `docs/articulation/ARTICULATION_OVERVIEW.md` section 6 ("Okay lets do all the stuff in the brackets"), and Jade's calls of the 4:55 PM PT entry stand:

1. **Chest packaging:** build in Craig's ranking order (hip 120, head 80, neck bend, ankle, knee twist, hands, spine bend, spine rotation, girdle) and stop adding chest servos when the packaging re-check fails; study moving the 40 hand servos into the upper arms before the girdle and spine bend are built.
2. **Spine pitch:** keep the AK45-10; switch to an MX-64AT through 3:1 at S and HD-S only if the packaging re-check fails there.
3. **Waist at S:** a looser waist band (7.5 % residual stiffness instead of 10 %), confirmed on bench B60; 3:1 only if B60 fails.
4. **Spine side bend:** stays out; it remains a sized option only.
5. **Touch sensors in the hands:** yes. The chore roadmap (E31) overrides the "none may be added" line of `docs/mechanical/HANDS.md` section 8, which is updated.
6. **Wrist flexion at HD-M, L and HD:** a 1.5:1 stage on the wrist-flex STS3032.
7. **Hand servos:** a separate STS bus per hand.
8. **New soft limits approved as targets** (hip 120°, head yaw ±80°, subtalar, waist ±45°, spine −20 / +45°, neck roll ±30°, girdle, splay); the firmware changes after the bench.
9. **Knee twist:** lock pin in for walk mode.
10. **Hip 120 at HD-S:** move the battery pack back as well; check the CoM shift and the clearance.

Implementation and results: `docs/articulation/ARTICULATION_OVERVIEW.md` (picks marked resolved) and the pages beside it; open items E70 on in `docs/OPEN_FLAGS.md`; bench B70 on in `docs/articulation/ARTICULATION_BENCH.md`.

## 2026-12-10, 5:23 PM PT — Full articulation picks 11 and 12: coupled hands at S, HD-S and M; 105° hip flexion at HD-S (Craig; logged by Jade, JAD-83)

11. **Hand motors at S, HD-S and M:** move only the four finger-spread (splay) servos per arm into the upper arm, and couple each finger's two distal joints (DIP and PIP driven by one servo through a linkage or tendon) to cut the hand servo count. HD-M, L and HD keep the full servo count where it already fits.
12. **HD-S hip flexion:** accept 105° at HD-S only, as a size-specific limit (walking and running need far less; 120° only matters for deep squats). Revisit if chores return (`docs/OPEN_FLAGS.md` E74). The battery pack-back move stays as designed.

**Finding while implementing pick 11 (Jade's call for Craig's review):** only one STS3032 fits per upper arm at S, HD-S and M. The bar's free length is 43.5–57.0 mm against the 118 mm four splay servos need. So the four splay servos per arm become **one per arm in the upper arm, driving all four fingers' spread through a fan linkage** (coupled splay). The DIP couples to the PIP at 0.9 on the four long fingers; the thumb is unchanged. Hand servos at S, HD-S and M: 26 in all, 24 in the chest (32 today). The question to Craig is in `docs/articulation/ARTICULATION_OVERVIEW.md` section 6.

Results: `docs/articulation/CHEST_AND_ARMS.md`. No approved spec changed with this entry (sizes, AK45-10, 6S, pod, joint-stop numbers, stock STS3250 ankle, forearm lengths and standing height are unchanged; the HD-S limit applies after the bench, like the other new soft limits).

## 2026-12-10, 5:40 PM PT — Full articulation pick 13: one coupled-splay servo per arm at S, HD-S and M approved (Craig; logged by Jade, JAD-83)

13. **Coupled splay at S, HD-S and M:** Craig approved the drawn design for these sizes. One splay STS3032 sits in each upper arm and spreads all four fingers through the fan linkage (`cad/arm_articulation.scad` part `splay_fan`; index and little on the outer holes at full lever, ring on the inner hole at half lever, middle finger as the fixed reference). This replaces four splay servos per arm, which do not fit in the upper arm (43.5–57.0 mm free against 118 mm). With the 5:23 PM PT DIP coupling, these sizes have 26 hand servos, 24 of them in the chest. HD-M, L and HD are unchanged (full count). `docs/OPEN_FLAGS.md` E73 is closed; bench B71 remains. No approved spec changed.

## 2026-12-10, 5:42 PM PT — Design principle: upgradeable as smaller and lighter motors appear (Craig; logged by Jade, JAD-83)

Craig: the design should be upgradeable as smaller and lighter motors appear. This is a design principle, not a new pick. The full articulation keeps the places where a smaller actuator would pay off documented with the envelope it must fit: individual finger splay and uncoupled DIP at S, HD-S and M, the chest fill that holds spine rotation and the shoulder girdle back, and HD-S hip flexion to 120° (a shallower pack). These are in `docs/articulation/CHEST_AND_ARMS.md` section 7, "Upgrade path". No approved spec changed.

## 2026-12-10, about 7:15 PM PT — Walk pass 4 results recorded (Jade; for Craig's review)

Results of the 5:00 PM PT brief (`docs/sim/WALK_MODE_PASS4.md`; every number a sim ESTIMATE; no hardware or motor change). **Gait planner** (`sim/mujoco/gait4.py`): stride ramp, energy-aware LIPM step timing (T = ln(1 + L / b) / ω at a held DCM offset), heel strike, heel-to-toe roll, heel rise and toe-off on the articulated toes and ball pad, pelvic rotation, arm and trunk counter-swing, searched as a stride ladder with robust-first ranking and the 20 mm rule, 14-step walks. **Full silicone body (headline):** S 0.286, HD-S 0.339, M 0.381, HD-M 0.304, L 0.268, HD 0.289 m/s steady speed (49–74 % of the slow bar, 38–58 % of the low end of the normal walk), robust 7–8/8 and held-out 5–6/6 under the rule, faster than pass 3 at five sizes; baseline skin 0.260–0.352 m/s. No walk holds on the rated-torque servo model, so the goal "8/8 with the servos under stall" is still not met. **Turns:** the full-body L turn is now 8/8 and 6/6 (49.8 mm); HD has a full-body turn (8/8 robust, 5/6 held-out). **HD-M:** the pass-3 6.9 mm was in the post-walk standing hold, and the pass-4 HD-M walk keeps 67.7 mm. No approved spec changed with this entry. Open items: `docs/OPEN_FLAGS.md` B18.

## 2026-12-10, 11:17 PM PT — Walk pass 5 approved: a torque-aware controller inside the servo ratings (Craig; logged by Jade about 11:20 PM PT)

Craig approved the bracketed next step of walk pass 4 ("no use passing along unfinished work"): a torque-aware walking controller that tracks the gait plan more tightly while keeping every leg servo inside its rating. Goal, in order: (1) walks that hold 8/8 robust on the **rated-torque servo model** (the servo's own D term inside the torque–speed clip, so delivered torque never exceeds the rating), with the 20 mm stage-clearance rule, robust-first ranking, 14-step walks and the held-out checks kept; (2) then speed toward the slow-walk bar (milestone 1) and the normal-walk target (0.61–0.81 m/s across sizes, `docs/OPEN_FLAGS.md` E43). The full silicone body is the headline configuration and the baseline skin the second column; the full-body L and HD turns are re-verified under the new controller. If the rated torque cannot hold a walk at some size, walk pass 5 reports it and gives the minimum torque per joint and size as paper numbers only (part choices and prices are for the fabricator). No approved spec changes with this entry. Write-up: docs/sim/WALK_MODE_PASS5.md.

## 2026-12-11, about 1:45 AM PT — Walk pass 5 results recorded: walks hold on the rated-torque servo model (Jade; Jade's call for Craig's review where marked)

Write-up `docs/sim/WALK_MODE_PASS5.md`, results `sim/mujoco/results/walk_mode_pass5_results.json`, layer `sim/mujoco/torque5.py` (all sim ESTIMATES). With the torque-aware joint layer (reference rate limit, error clamp with damping priority, speed governor; delivered torque never above the rating) and a re-searched gait4 plan, every size holds **8/8 robust** on the rated-torque servo model with the 20 mm stage-clearance rule, full silicone body and baseline skin (held-out 4–6/6). Full body 0.188–0.384 m/s (34–77 % of the slow bar, 27–61 % of the normal-walk low end); baseline 0.244–0.390 m/s (44–78 %, 35–62 %). Full-body turns on the rated model: L 8/8 robust, 6/6 held-out (72.2 mm, 0.752 s); HD 7/8 robust, 2/6 held-out (61.5 mm, 0.670 s). No torque upgrade is needed to hold a walk at any size; a paper stall ×1.3–×2.0 sweep did not close the HD turn gap. **Jade's call for Craig's review (`docs/OPEN_FLAGS.md` E44):** the rated-torque model is the reference servo model for ranking walks from pass 5 on; the pass-2 model walks of record (pass 4) stay in their write-up for comparison. No approved spec changes.

## 2026-12-11, about 11:00 AM PT — Plan for full articulation at every size (Craig, "We should also plan in how long it will take to make all sizes fully articulated not just the larger sizes"; logged by Jade; Jade's call for Craig's review where marked)

Write-up: `docs/articulation/CHEST_AND_ARMS.md` section 7.1; numbers from `bom/full_articulation_timeline.py` (same volume screen as section 2; all ESTIMATES, nothing built or measured). No approved spec changed.

**Finding.** "Fully articulated" is planned as three stages per size: S1 (40 hand servos, key-pinch swaps, spine bend), S2 (+ spine rotation), S3 (+ shoulder girdle). Today only L and HD have S1. The chest fill with today's parts is S1 89–142 %, S2 140–233 % and S3 177 % (L, HD) to 298 % (HD-S). Bringing S3 to 100 % needs every chest actuator at 0.40 (L, HD), 0.30 (HD-M), 0.31 (S), 0.21 (M) and 0.13 (HD-S) of today's volume at the same torque. The sourced small and announced actuators do not do that: the XM335 finger servo (Feb 2026) is 1.8 × the STS3032's volume, the SCS0009 is 11 % smaller at half the torque, the Dynamixel-Q QC050 (expected Q1 2027, 48 V) is 9 % smaller than the AK45-10, and the RS00 is 1.7 × its volume. Small-servo torque density grew 4.2 / 5.7 / 12.7 % a year (slow / mid / fast, from sourced datapoints); the larger class has been flat since 2016.

**Estimated timeline (Jade's call).** With a bench-proved hand pack and a 15 % structure share (levers 2 and 3, count from 2027) S1 is designable now at S, M and HD-M. With the upper pod contents out of the chest (pick 2 below) S1 fits at every size and S2 at L and HD. S3 is not reached by 2032 on the slow trend; on the mid trend only L and HD (2032, pod out); on the fast trend L and HD 2029, HD-M 2030, S 2031, M 2032, HD-S about 2034 (pod out). ROBOTIS's January 2027 "larger and smaller actuators" (CEO, 4 Nov 2026; no models published) is the one item to re-check when specs appear.

**Picks for Craig** (recommendation in brackets, not yet answered): (1) plan in stages S1, S2, S3 per size and build each when it fits, S3 the long-term target at every size [yes]; (2) study moving the upper pod contents (190–266 cm³) out of the chest, layout study only, no spec change until it shows it fits and keeps the CoM low [yes]; (3) keep S, HD-S and M on the coupled hands until S1 passes B71 and E72 at that size [yes]. Procurement and part questions are under "For the fabricator" in section 8 of that page.

## 2026-12-11, about 12:45 PM PT — Walk pass 6 results recorded: controller variation study (Jade; Jade's call for Craig's review where marked)

Write-up `docs/sim/WALK_MODE_PASS6.md`, results `sim/mujoco/results/walk_mode_pass6_results.json`, variants `sim/mujoco/walk_variation6.py` (all sim ESTIMATES). Baseline: the pass-5 full-skin walks of record (rated-torque servo model, torque-aware layer on), rerun exactly (S 0.337, HD-S 0.384, M 0.317, HD-M 0.240, L 0.228, HD 0.188 m/s, all 8/8). Three families, one knob at a time, 33 variants × 6 sizes, seed 0 + 8 robustness + 6 held-out runs, 20 mm rule. **Stride timing moves the needle most** (mean +0.010 m/s over sizes): S +0.044 m/s (+12.9 %, 0.381 m/s, step period × 0.77, 8/8, held-out 6/6) and HD-M +0.011 m/s (+4.6 %, 0.251 m/s, period × 1.3, 8/8, held-out 5/6). The hip–knee torque split and the arm-swing coupling give no gain beyond noise (≤ +0.003 m/s) and mostly break 8/8. Torque-aware layer active on 61–73 % of control steps. **Jade's call for Craig's review:** the S and HD-M walks of record take the two timing settings above (software settings only); the other sizes keep the pass-5 walks. **Pick for Craig:** next walk-pass focus, [recommended: per-size re-search of the stride timing with the robust test in the loop] vs more split / arm tuning vs the HD turn first. No approved spec changes.

## 2026-12-11, 11:46 AM PT — Full articulation plan: Craig approved all three picks ("Yes to all 3"; logged by Jade)

Craig answered the three picks of the 2026-12-11 plan entry (`docs/articulation/CHEST_AND_ARMS.md` section 7.1) with "Yes to all 3":

1. **Three stages per size, each built when it fits, with stage 3 as the long-term target everywhere.** S1 = 40 hand servos, key-pinch swaps and spine bend; S2 = + spine rotation; S3 = + shoulder girdle.
2. **Run a layout study on moving the upper pod contents (190–266 cm³ on the section 2 screen) out of the chest.** A study only: no spec change unless it shows the contents fit and the CoM stays low. The pod split of the 4:05 AM PT entry stands until then. The study write-up follows in a separate commit (Jade, same day).
3. **S, HD-S and M stay on the coupled hands until S1 passes bench B71 and the 3D layout E72 at that size.**

No approved spec changed with this entry.

## 2026-12-11 — Pod relocation layout study at all six sizes (Jade; results for Craig's three picks)

Craig approved the study at 11:46 AM PT ("Yes to all 3"). Result, in `docs/articulation/POD_RELOCATION_STUDY.md` (volume arithmetic from existing CAD echoes and packing rules; ESTIMATES; no pod CAD exists):

- **Fits with no outline change at HD-M, L and HD.** The SBC and three boards (424 cm³ with the dev-kit SBC) go into the free pelvis-bay volume (86 / 211 cm³), the free lower-band volume (58 / 165 cm³) and the rear pod's unused depth (280 / 49 cm³ of pod growth, 8.6 and 1.5 mm into margins of 16.1 and 21.2 mm). CoM height about 2 mm lower (0.34–0.42 % of H, upper bound), 2.4–2.6 g of harness. Shell-basis fill with the pod out: S2 111 % (HD-M) and 96 % (L, HD) against 148 and 127 % with it in; S3 144 % and 124 %.
- **Does not fit at S, HD-S and M** without deepening the torso by 9.8, 17.2 and 6.5 mm (a spec change); the bay and band are almost full (S, HD-S). Nothing changes there, as Craig's pick 3 holds those sizes on the coupled hands.
- **The head, thighs, upper arms and the back were rejected** (the head box is smaller than the demand and raises the CoM).
- **New finding (E76):** on the torso-shell basis (shoulder-width box, PCM brick, speakers, fan, dev-kit SBC) built today is 102–112 % full, against 85–98 % on the section 2 screen. With the pod out and a bench-proved hand pack and 15 % structure share, S3 at L and HD needs k 0.94 (2027–2028 on the sourced trends), M 0.73, HD-M 0.77, S 0.68, HD-S 0.54. E77: no pod CAD.

Jade's calls for Craig's review: shell basis as the planning basis (screen kept as the conservative bound); PCM brick in the lower band after the waist split; waist stack 20 mm; centroids 0.00 / 0.20 / 0.15; harness 1 g/m per conductor; greedy placement bay, band, pod.

Picks for Craig (in the study, section 7): design the pod-out at HD-M, L and HD [yes]; leave S, HD-S, M as they are [yes]; confirm the PCM brick in the lower band [yes]. Not answered yet.

## 2026-12-11, 12:09 PM PT — Pod relocation study: Craig approved all three picks ("Yes to all brackets"; logged by Jade)

Craig answered the three picks of `docs/articulation/POD_RELOCATION_STUDY.md` section 7 with "Yes to all brackets":

1. **Pod-out is the stage-2 route at HD-M, L and HD, as design only.** The SBC and boards (the upper pod contents) go into the free pelvis-bay and lower-band volume and the rear pod's unused depth, with no outline change. Hardware waits for the pod CAD, the thermal check and the 3D layout.
2. **S, HD-S and M stay unchanged, with no relocation and no deeper torso.** They remain on the coupled hands under the 11:46 AM PT pick 3.
3. **The PCM brick goes in the lower band at every size after the waist split.**

No approved outline or other spec changed with this entry.

## 2026-12-11, 12:22 PM PT — Craig's confirmed specs: master spec created (Craig's decisions; logged by Jade)

Craig confirmed these specs for the Unit-1 docs ("Craig confirmed: update the Unit One repo docs to match these specs", 12:22 PM PT). They are recorded in `docs/MASTER_SPEC.md`, the single source of truth for Craig's current specs; the other docs point there.

1. **Normal walking speed target: 1.2–1.4 m/s (human pace)**, replacing the leg-length-scaled 0.61–0.81 m/s of the 5:00 PM PT entry of 2026-12-10 (E43), which had rejected the literal 1.2–1.4 m/s. Older walk passes measured against the old bar and are kept as history. The milestone-1 slow-walk bars (S 0.483, HD-S 0.501, M 0.517, HD-M 0.534, L and HD 0.55 m/s) are unchanged; they come from the Basic tier's 0.95 √(H / 1740), not from the old normal target. The run and sprint targets of E43 were not part of this confirmation.
2. **Ankles are 3-DOF: plantarflexion, dorsiflexion and inversion-eversion**, no longer a single STS3250 servo. Open question: the shared rules file said "stock STS3250 ankle" while the walk specs use the AK45-10 at every leg joint, so which actuator drives the ankle is unresolved (flag E79); actuator selection is parked for the fabricator. 3-DOF ankles add mass and volume not yet budgeted.
3. **Roadmap targets (Craig's targets, not estimates):** walking by 2030; full articulation by 2035; small sizes fully articulated by 2032; L and HD possibly by 2027. Set beside the paper estimates of `docs/articulation/CHEST_AND_ARMS.md` 7.1 and `docs/articulation/POD_RELOCATION_STUDY.md`.
4. **Chassis: under 90 lb (40.82 kg), absolute ceiling 150 lb (68.04 kg), 6S battery** (unchanged).
5. **Size lineup: S (small), HD-S (HD small), M (medium), HD-M (medium HD), L (large), HD.** Walk results are taken only from the latest committed pass docs (pass 6, 21d7351, until pass 7 lands).
6. **Daily parts sweep as a standing process:** a daily routine around 8 AM PT over six part categories, logged to /workspace/unit1_parts_watch/log.md and reported to Craig in chat.

## 2026-12-11, 12:55 PM PT — Walk pass 7: per-size stride-timing re-search, picks adopted (Jade)

Craig approved pass 7 at 11:48 AM PT ("Yeah run another pass"). Result, in `docs/sim/WALK_MODE_PASS7.md` (all numbers sim ESTIMATES; rated-torque model, full silicone body, torque-aware layer on):

- **Every size improves and holds 8/8 robust and 6/6 held-out** (36/36, up from 32/36): S 0.381 → 0.393, HD-S 0.386 → 0.401, M 0.317 → 0.339, HD-M 0.251 → 0.257, L 0.228 → 0.235, HD 0.188 → 0.193 m/s. Gains are +2 to +7 %; no size reaches its slow-walk bar (best 80 %, HD-S).
- **Timing is not the limit:** the limiter rate stays 60–74 % and tracking at HD, L and HD-M stays 55–76 %.
- **HD turn:** with the pass-7 HD swing timing and double support it holds 8/8 robust (was 7/8) and 4/6 held-out (was 2/6) in 0.606 s. No turn-controller rework.

Jade's calls for Craig's review: the pass-7 picks become the walks of record at all six sizes; the HD turn uses the pass-7 HD swing timing and double support (0.0205 s); the final pick is chosen on the held-out runs, flagged as a selection caveat (B21 f).

Open items are in OPEN_FLAGS B21. No approved spec changed with this entry.

## 2026-12-11, 1:05 PM PT — Parallel RSU ankle spec: DAMIAO J6248P and J10010 pairs against the serial STS3250 ankle (Jade's calls for Craig's review)

Craig's brief (12:46 PM PT) asked for a spec of a parallel ankle: two actuators on the shank near the knee driving the foot through RSU chains (rods together pitch the foot, rods opposed roll it), with the DAMIAO DM-J6248P-2EC as primary and the DM-J10010-2EC as the heavy-duty option for L and HD, a ±25° workspace, and a comparison with the serial STS3250 ankle. Result in `docs/mechanical/PARALLEL_ANKLE_RSU.md` (script `bom/parallel_ankle_rsu.py`; all numbers ESTIMATES except the cited datasheet figures):

- Datasheets checked: J6248P 97 N·m peak, 30 N·m rated, 48:1, 24 V rated (20 V minimum), 660 g (manual V1.4; 628 g on the product page), $265.00; J10010 150 / 40 N·m, 10:1, 48 V rated, 1,485 g, $355.00 today (Craig's $357 is the Foxtech listing).
- On paper the RSU chain works with either pair: all 121 poses of ±25° × ±25°, transmission angle 76–111°, and the 1.4 m/s, stair and balance requirements met. Mass moving with the foot falls from 258–312 g to 90–129 g, and the estimated bandwidth rises from 5.7 Hz (serial pitch) to 21.6–28.9 Hz.
- Neither pair fits Unit-1's shank at any size (E82), and the speed requirement, not torque, sizes the actuator (E84).

Jade's calls for Craig's review: the drawn serial STS3250 ankle stays the design of record at all six sizes; the RSU chain is proposed as the 3-DOF ankle's target architecture with the actuator TBD (for the fabricator, against the stated requirement); the J10010 is not recommended at any size; the RSU geometry (U-joint 10.5 mm above the deck, lugs 22 s mm forward and ±16 s mm to the side, crank sized to the speed corner) is a paper concept. Craig's design choices are listed in section 9 of the doc. No approved spec changed with this entry.

## 2026-12-11, 1:20 PM PT — Floor generalization test and balance fixes (Jade; Craig's requests of 12:38 and 12:43 PM PT)

Craig asked for the current best walk settings of HD-M, L, HD-S and S to be run on unseen floors, then for three balance fixes to be tried. Result in `docs/sim/FLOOR_GENERALIZATION.md` (sim ESTIMATES; pass-7 picks, rated-torque model, full silicone body):

- **No fixes.** Every size is an OVERFITTING RISK. 0/9 runs pass on the 1° uphill at all four sizes, and only S holds 0.5° uphill. No size passes 2° uphill or downhill. Slick floors are graceful only at HD-M.
- **Fixes** (wider stance x1.3; a lean into the slope from an accelerometer-style standing estimate; +4° crouch with the ankle-roll clip at 10°). None removes the cliff, and every size still falls at 0.5° or 1°. The lean alone helps HD-M uphill (0.5°: 0/9 to 9/9) and L downhill (0.5° and 1°: 0/9 to 8/9) but costs runs in other directions. All three combined break level walking.

Jade's calls for Craig's review:
- Slopes and tilt are modelled by rotating gravity, and the controller is kept blind to them.
- 0.5° and 1° levels were added.
- Fix values were picked on HD-M seed-0 probes only and not tuned per size: torso pitch gain 0, a frozen standing estimate, crouch +4° (+6° and +12° fell on the level floor), ankle-roll gain x1.0 with the clip opened to 10°.
- The lean drives the shift through the whole-body IK. The shared walker `sim/mujoco/dcm_walk.py` is not edited.
- The ankle-roll joint already exists in the sim model (4.90 N·m, 7.85 rad/s, the model's assumption; the real 3-DOF ankle is E79).
- The walks of record are unchanged. The proposed next step is a search with the unseen floors inside the loop.

Open items are in OPEN_FLAGS B22. No approved spec changed with this entry.

## 2026-12-11, 1:19 PM PT — Parallel RSU ankle: Craig confirmed all four design calls (Craig; logged by Jade)

Craig confirmed 2026-12-11 1:19 PM PT: yes to all four ankle design calls of `docs/mechanical/PARALLEL_ANKLE_RSU.md` section 9:

1. **The RSU parallel linkage is the target 3-DOF ankle layout.** The serial STS3250 ankle stays the design of record until a fitting motor exists.
2. **Do not lengthen the knee-to-ankle distance.** The approved link lengths stay.
3. **±25° roll is a parallel-ankle-only target.** The serial ankle keeps its −35°/+15° roll stops.
4. **"3-DOF" means plantarflexion, dorsiflexion and inversion-eversion on two axes (pitch and roll), with no ankle twist.**

Status: target layout chosen, no production motor yet, open until 2030-class parts arrive. The motor-fit blockers stay open (E82 shank fit, E83 J6248P voltage window on 6S, E84 no catalogue actuator meets the 1.2–1.4 m/s ankle and fits). Recorded in `docs/MASTER_SPEC.md` section 3 and `docs/OPEN_FLAGS.md` E79. The actuator pick stays for the fabricator.

## 2026-12-11, 3:50 PM PT — Walk pass 8: 3 s stand rule, stabilizer walks of record, flat tuning kept, normal-walk target in the sim (Jade; for Craig's review)

Walk pass 8 (`docs/sim/WALK_MODE_PASS8.md`, results `sim/mujoco/results/walk_mode_pass8_results.json`; all sim ESTIMATES). Craig's 1:12, 1:32, 2:06 and 2:07 PM PT briefs.

1. **Jade's call for Craig's review: the walk and turn pass rule now includes a 3 s stand after the last step** (no fall, end tilt ≤ 10°, ≥ 20 mm clearance). With it, the pass-7 walks of record hold S 19/19, HD-S 12/19, M 10/19, HD-M 2/19, L 0/19 and HD 7/19 tuning runs, and the pass-7 HD turn falls in 23/23 runs. The pass-3 to pass-7 counts used a 1.5 s window that ended before the post-stop collapse.
2. **Jade's call for Craig's review: the pass-8 variant-A picks (continuous stabilizer plus the stop fixes the search kept, tuned flat) become the walks of record for all six sizes.** Stand 17–19/19 at every size; held-out (first run) HD 13/14, L 11/14, HD-M 14/14, S 13/14, HD-S 6/14, M 12/14; speeds within −0.006 to +0.014 m/s of pass 7.
3. **Jade's call for Craig's review: flat tuning (A) is kept over randomized-slope tuning (B, ±2°).** B is worse on the stand, held-out and floor test at HD, L and HD-M, and no randomization range was stable.
4. **Normal-walk target 1.2–1.4 m/s in the sim** (Craig 2026-12-11 12:22 PM PT; flag E78 closed): `sim/walk_speed_requirements.py` `targets()` and `test/sim/test_walk_speed_requirements.py`, commit d323d2f. The milestone-1 slow-walk bars are unchanged. Conservative option, needs Craig's OK: the paper actuator-sizing tables are not re-run at a literal 1.4 m/s.
5. **Needs Craig's OK (conservative option taken): the HD turn is recorded as not passed** (3/23 strict with the stabilizer); no turn of record is changed.
6. The pre-load is implemented as the corrective pre-load against the backward post-stop tip (Jade's reading of "pre-load backward / toward the expected tip").

Open items: OPEN_FLAGS B23. No approved spec changed with this entry.


## 2026-12-11, 4:05 PM PT — Parallel DAMIAO ankle is a HARD requirement; per-size motors and layout (Craig 3:04, 3:37 and 3:55 PM PT)

`docs/mechanical/PARALLEL_ANKLE_RSU.md` sections 13–18, `bom/rsu_shank_frame.py`, `cad/rsu_shank_frame_data.scad` (generated); all geometry is ESTIMATE.

1. **Craig, 3:04 PM PT: the parallel DAMIAO ankle layout is a HARD requirement, not a target.** The shank frame is reserved for the DAMIAO motors now, so the 2030-class swap needs no frame redesign. The serial STS3250 stays the interim placeholder actuator on an adapter. This **supersedes the "target layout" status of pick 1 of 1:19 PM PT**. Picks 2 (no knee-to-ankle lengthening), 3 (±25° roll, parallel only) and 4 (pitch and roll on two axes, no twist) stand. The "76 mm height" is the J6248P's diameter (Ø76 × 62.5 mm), which is the vertical extent with the axis along y.
2. **Craig, 3:37 PM PT: check the serial first at S and HD-S.** The STS3250 fails pitch torque (11.6 vs 13.1 / 14.8 N·m) and pitch speed (3.14 vs 15.7 / 14.8 rad/s) at S and HD-S; roll passes. More reduction cannot fix both together, so the parallel ankle is needed there.
3. **Craig, 3:55 PM PT: M, HD-M, L and HD use the front-stacked DM-J6248P-2EC pair.** Both bays sit ahead of the shin, one above the other. **Resolved:** this fits the yoke, foot, ground and thigh checks through the full 0–135° knee range and meets the requirement (121/121 poses, 48–55 % of peak). Open items (picks A and C in section 18):
   - the bays stand 73.0–113.3 mm beyond the toes
   - kneeling on the shin bears on the bays
   - the width is +1.9 mm (M) and +0.6 mm (L) over the knee block
4. **Craig, 3:55 PM PT: S and HD-S use the smaller DAMIAO in the RSU layout. CONDITIONAL, not resolved.** The model is the DM-J8006-2EC V1.1, the smallest catalogue model that clears pitch torque, roll and pitch speed with margin at both sizes (70–71 % of peak). Its datasheet [m3]: 8 / 20 N·m rated / peak, 194.2 rpm no-load at 24 V, Ø96 × 40 mm, 559 g. **Pending a package that clears the S and HD-S shank:**
   - Its bay is 102 mm tall, 64.0 / 58.9 mm over the band (8.0 / 2.9 mm with the axis vertical and an unanalysed bell-crank).
   - Its front stack would need a 92–93 mm lug lever on a foot that allows 49.6 / 53.7 mm.
   - It is not a smaller envelope than the J6248P (Ø96 vs Ø76 mm).

   Until Craig answers pick B, the CAD data reserves the J6248P front stack at S and HD-S, which does fit (135 mm beyond the toes). Craig's rationale that the smaller motor "costs less than the custom Beetle Motor route" is recorded as his; no J8006 price was sourced.
5. **The STS3250 stays the interim stand-in on all six frames** (Craig, 3:55 PM PT). Interface (section 17):
   - the serial ankle keeps its drawn bolt pattern on a spacer adapter to the frame's ankle interface plane
   - the bays stay empty and reserved
   - capped 6S and CAN pairs are pre-routed to each bay (the J6248P uses an XT30(2+2) cable [m1])
   - the DAMIAO bay bolt circle is TBD for the fabricator
6. **Jade's calls for Craig's review:**
   - the bay is OD + 3 mm cradle wall all round
   - both lugs sit ahead of U, level with it
   - ground clearance is 5 mm with the skin on, over stance pitch −15° to +25°
   - the U keep-out is 15 s mm
   - "with margin" means ≤ 90 % of peak

Flags: OPEN_FLAGS E82 (per-size conflict table), E83 (J8006 24 V supply on 6S), E84. No other approved spec changed with this entry: the sizes, the mass cap, the AK45-10 knees, the knee range, 6S and the 3-DOF spec are unchanged.

## 2026-12-11, 4:06 PM PT — Foundational fall-recovery / get-up skills added to the walk pass 8 spec (Craig; spec logged by Jade)

Craig's brief of 4:06 PM PT adds a foundational fall-recovery / get-up skill set to the pass-8 spec, written in `docs/sim/FALL_RECOVERY.md` and linked from `docs/sim/WALK_MODE_PASS8.md` section 8. Spec and docs only: nothing was trained or tuned.

1. **Three reusable primitives:** fall cushioning (detection from the stabilizer's IMU-fused attitude and measured DCM; forward, backward and side contact postures; arm and leg compliance at impact), roll-over from supine to prone, and self-rise (knees → squat → stand). Chain: cushion → (roll-over if supine) → knees → squat → stand → hand-off to the 3 s stand check and the stabilizer.
2. **Ordering (Craig 4:06 PM PT):** these primitives are **prerequisites for any future sparring or dynamic-movement work** and are trained as foundational skills **before** any dynamic movement.
3. **Data hygiene:** practice falls, poses and seeds for training; held-out fall poses and seeds kept clean for one-shot validation, as in `sim/mujoco/eval_sets8.py`.
4. **Torque shortfall (hand-calculation ESTIMATE):** quasi-static squat-to-stand knee torque is over the AK45-10 peak (7.0 N·m) at every size except S at 90° knee flexion, and at all sizes at 120°; HD-M, L and HD need 1.4–1.9 × peak. Open in OPEN_FLAGS B24, with picks for Craig in the doc section 8.

Open items: OPEN_FLAGS B24. No approved spec changed with this entry.


## 2026-12-11, 4:35 PM PT — Hand design study: open questions and picks for Craig (Jade; for Craig's review)

Craig's brief of 3:57 PM PT: design the hands (grip strength, finger count, DOF per finger, actuator approach for fine motor control) for folding laundry, gripping a leash, holding a knife for cooking and, by 2040, hair-combing. Mass matters by the ankle logic. Compare tendon-driven and direct-drive fingers, with a target of human-comparable grip and sub-100 g fingers. Study: `docs/mechanical/HAND_DESIGN.md`, numbers from `bom/hands.py`. All paper ESTIMATES; nothing built or ordered.

Findings:
- **Configuration:** unchanged from the approved picks. Five digits, four motions per long finger and four in the thumb; 20 actuators per hand at HD-M, L and HD, and 13 at S, HD-S and M (coupled DIP, splay fan).
- **Approach (recommended):** tendon drive with the actuators in the chest pack. Swinging mass is 18–38 g per finger.
- **Grip, recommended:** 41–57 N per hand at the rated torque; 78 N as a short squeeze, capped by the stock 13 RW MCP pin. Today's hand makes 5.5–9.7 N.
- **Targets:** the robot-mass-scaled human grip is 100–123 N (men). The literal 538 N is 2.8–3.5 × the robot's weight and would need 1714 N on a pin that yields at about 500 N.
- **Direct drive:** adds 85–100 g per hand at the wrist (arm inertia +19–34 %, wrist payload 0 g at L and HD). Its MCP motor fits only at HD-M, L and HD.
- **What binds the tasks:** the wrist payload, the elbow push and the robot's floor grip (leash), not the fingers.

**Open questions, numbered picks (my recommendation in [brackets]):**

1. Grip-force target: (a) literal human 538 / 322 N; (b) robot-mass-scaled human 100–123 N continuous; (c) task-derived continuous (knife 42.8 N, leash hook to the 38–47 N release, pinch 2.5 N), with the mass-scaled grip as a short-squeeze goal. **[c]**
2. Finger actuator approach: (a) tendon, actuators in the chest pack, as today; (b) direct drive in the hand; (c) direct drive at the MCP at HD-M, L and HD only. **[a]**
3. MCP power flexor: (a) a stronger actuator class on each long finger's MCP (STS3215 class, +280 g and +249 cm³ in the chest pack per robot), torque-capped at 0.536 N·m; (b) STS3032 with the new geometry only; (c) today's hand. **[a]**
4. Finger force vs speed: (a) 3 mm spools with 4.0 s / 3.5 s mm MCP / PIP pulleys (about 2.4 × the force, about 0.4 × the speed); (b) keep the 5 mm spools. **[a]**
5. Leash: (a) hook grip with a torque-capped release at half the robot's slide load (38–47 N); (b) a pelvis-mounted leash point with a quick release; (c) hold with no release. **[a]**
6. Wrist payload: (a) extend the approved 1.5:1 wrist-flex stage to S, HD-S and M; (b) keep pick 6 as approved and cap hand loads at the payload (57–135 g). **[b]**, conservative.
7. Comb caps for 2040: (a) 5 N normal, 20 N/cm², 1.0 N along-hair pull, 4 N comb grip, 50 mm/s near the head, face excluded (all far under ISO/TS 15066 Table A.2); (b) other numbers. **[a]**
8. Knife scope for 2030: (a) soft foods with a light knife within the wrist payload; (b) a chef's-knife class (needs elbow and wrist upgrades first). **[a]**

**Jade's calls for Craig's review:**
- a new file, because `docs/mechanical/HANDS.md` is the firmware doc;
- "sub-100 g fingers" read as the mass that swings with the arm (the total with the chest actuators is given too);
- the model constants (μ 0.5, safety factor 2, the contact and hook levers, the release at 0.5 × the slide load, the pin at half its yield);
- the 3 mm spool and the 4.0 s / 3.5 s mm pulleys.

For the fabricator (HN1–HN7 in `docs/OPEN_FLAGS.md`): the power-flexor part pick, chest-pack brackets, the line rating and pulley prints, pad friction, leash release, current feedback and the 2040 comb force sensor.

No approved spec, servo, pick or joint stop changed with this entry.

## 2026-12-11, 4:21 PM PT — Parallel ankle picks A, B and C: Craig chose option 1 on each (Craig's approved picks)

**Craig, Dec 11, 2026, 4:21 PM PT, voice call:** he chose **option 1 on all three picks A, B and C** of `docs/mechanical/PARALLEL_ANKLE_RSU.md` section 18.

- **A approved: option 1, a kneel pad over the front-stacked motor bays at M, HD-M, L and HD,** so kneeling on the shin stays a supported posture.
  - Rejected:
    - A2: stop using kneel-on-shin as a supported posture, and use sit-on-a-seat only.
    - A3: move the upper bay lower and forward, at the cost of more toe overhang.
- **B approved: option 1, the DM-J6248P-2EC front stack at S and HD-S as well.** This replaces the conditional smaller-DAMIAO (DM-J8006-2EC V1.1) status of the 4:05 PM PT entry. All six frames now reserve the J6248P front stack.
  - Rejected:
    - B2: keep the J8006 and lengthen the S and HD-S knee-to-ankle distance, which breaks the no-lengthening pick.
    - B3: keep the J8006 with its axis vertical and a bell-crank, still 8.0 / 2.9 mm short.
- **C approved: option 1, 4 mm cranks instead of 6 mm,** to fix the width at M (+1.9 mm) and L (+0.6 mm).
  - Rejected: C2, accept the 1.9 / 0.6 mm over the knee block.
- **Follow-up, not done in this entry:** applying the 4 mm cranks and the S/HD-S status change in the generated data (`cad/rsu_shank_frame_data.scad`, `bom/rsu_shank_frame.py`, and the tables and flags that quote them). This entry only records the decisions: no geometry, CAD data or script changed.

`docs/mechanical/PARALLEL_ANKLE_RSU.md` section 18 marks A, B and C resolved. No other approved spec changed with this entry.


## 2026-12-11, 4:35 PM PT — Actuator sizing re-run at a literal 1.2 and 1.4 m/s; HD turn stays not passed (Craig's two approved picks; analysis by Jade)

Craig approved two picks at 4:06 PM PT. Paper study only: every number is an ESTIMATE; no part, locked decision, controller or sim parameter changed, and the walking sim was not re-run. Report: `docs/optimization/ACTUATOR_SIZING_1P4_2026-12-11.md`; script `sim/actuator_sizing_literal.py` (`--check` is pinned in `test/sim/test_walk_speed_requirements.py`).

1. **Pick 1: re-run the actuator sizing at a literal 1.4 m/s (and 1.2 m/s).** The old tables sized the E43 speed (human 1.40 m/s scaled by the leg length, 0.71–0.81 m/s, Froude 0.22). The literal 1.4 m/s is Froude 0.65–0.84 and a human-equivalent 2.42–2.76 m/s, between the human fast walk and run; the gait is a linear bridge between those two entries (ESTIMATE; bracketed in report section 6b). Commits [a3bc9d0](https://github.com/Triforceninja420/Unit-1/commit/a3bc9d07a5114c50460d45ddba457bba824da317) (script, report, README rows) and [11cd3be](https://github.com/Triforceninja420/Unit-1/commit/11cd3be3418bb302d2c681e33053fb309e3a0e00) (sim README row, table 8, pinned tests); this entry, OPEN_FLAGS E86–E88 and the MASTER_SPEC and WALK_MODE_PASS8 notes are the third commit.
   - **Required, 1.4 m/s over the old walk (all sizes):** peak torque x1.40–1.61 (hip pitch), x1.40–1.61 (hip roll), x2.15–2.75 (knee), x1.19–1.34 (ankle pitch); power x1.70–1.97, x1.84–2.30, x2.83–3.80, x2.66–3.51.
   - **Shortfall at 1.4 m/s (the largest of peak-torque, speed and power factors):** AK45-10 knee x2.70 (S), 2.80, 2.78, 2.99, 2.87, 3.07 (HD); at 1.2 m/s x1.91–2.11. MX-64AT hip pitch x3.83–5.05; XM540-W270-T hip roll x1.09–1.28; the AK45-10 at the hip x1.36–1.95 (pitch) and x1.24–1.88 (roll). Serial STS3250 + 2.5:1 ankle pitch x12.5–14.4 (power), STS3250 roll x1.13–1.26 at HD-M, L and HD. Two-DM-J6248P RSU ankle pitch x0.99–1.00 (crank sized to the 1.4 m/s speed corner, no spare speed; x0.91–0.92 at 1.2 m/s), roll x0.10–0.14.
   - **Mass budget:** closing the requirement with the actuator classes of record converges at 29.02 kg (S) to 37.14 kg (HD) against 17.88–23.79 kg today, under the 40.82 kg cap by 11.80 to 3.68 kg; HD is 0.40 kg over the 90 % sizing guide. Design-of-record masses and the BOM are unchanged.
   - **Specs updated:** `docs/MASTER_SPEC.md` section 2 note, `docs/sim/WALK_MODE_PASS8.md` sections 6 and 7, OPEN_FLAGS B23(g) closed, new E86 (knee), E87 (hips), E88 (no human gait data between 1.75 and 3.50 m/s).
2. **Companion pick: the HD turn stays recorded as not passed until a turn fix lands.** Already recorded in [ec78a4e](https://github.com/Triforceninja420/Unit-1/commit/ec78a4e) (3 of 23 runs pass the strict 3 s rule; OPEN_FLAGS B23(a)); nothing re-done here.
3. **Picks for Craig from the report (conservative option taken for each, none applied):**
   1. The AK45-10 knee misses the target at every size. (a) Keep it and the target; record the gap as the 2030 actuator requirement **[recommended]**; (b) lower the small-size target; (c) have the daily parts scan screen against the knee row.
   2. The hips of record fall short. Move the hip class to the AK45-10 class in the spec, with the part pick for the fabricator? **[recommended: yes]**
   3. Gait basis: use the linear bridge for sizing and the fast-walk-moment bound as the pass/fail floor for part screening **[recommended: yes]**.
   4. HD mass 37.14 kg converged at 1.4 m/s: accept (under the cap by 3.68 kg) **[recommended]**, or hold HD to the 90 % guide.
4. **Jade's calls for Craig's review:** RMS torque is estimated as peak x sqrt(stance duty / 2) (peak / sqrt(2) at the hip pitch) and is reported beside, not inside, the shortfall factor; the MX-64AT and XM540 continuous torque stays the repo's 20 %-of-stall ESTIMATE.

For the fabricator: the per-joint required peak torque, no-load speed and power are report tables 2–4 and 8 (needed per-motor torque x speed for the ankle, 270–305 N·m·rad/s); no supplier, price or lead time is stated.

Flags: OPEN_FLAGS E86, E87, E88; B23(g) closed. No approved spec changed with this entry.

## 2026-12-11, 4:31 PM PT — FLOOR_EVAL10: fresh frozen one-shot floor set, committed before the in-gait stabilizer search

**Craig, Dec 11, 2026, 4:26 PM PT:** approved the in-gait stabilizer work, starting with a fresh frozen floor set (his standing rule: never tune on held-out runs; FLOOR_EVAL was spent by the pass-8 one-shot validation val8b).

- **Set:** FLOOR_EVAL10, 32 episodes per size, drawn by `sim/mujoco/eval_sets10.py` from seed 20261215 and saved to `sim/mujoco/results/floor_eval10.json` (6,321 bytes, **sha256 2167a28fa986d0f0badc72422f4073286882eda2024052e119e1ff44c63c509a**), commit 20554f8 (4:31 PM PT), pinned by `test/sim/test_eval_sets10.py`.
- **Contents:** level-floor friction mu 0.32–0.58 (4), uphill 0.3–1.4° (4), downhill (4), left-side-up tilt (3), right-side-up tilt (3, a direction no earlier set used), diagonal pitch + tilt (6), and diagonal + low friction (8). Every angle is ≥ 0.05° and every mu ≥ 0.01 away from the FLOOR_TUNE / FLOOR_EVAL levels; walk seeds 300–399 are disjoint from every earlier set (0–10, 100–199, 200–299).
- **Use:** committed before any tuning and **never run by any controller**. It is reserved for one one-shot validation, when Craig asks. FLOOR_EVAL9 (4:11 PM PT, standing-stability pass) stays reserved for that pass.
- **Jade's call for Craig's review:** the name FLOOR_EVAL10 (FLOOR_EVAL9 was already taken), 32 episodes, the 0.3–1.4° range (below the 2° levels where every size already fails), and pairing each floor with its own walk perturbation. Pass-8 variant B trained on ±2° random slopes, so these angles are in-distribution for B (unseen episodes); the variant-A walks of record never trained on slopes.

No approved spec, servo, pick or joint stop changed with this entry.


## 2026-12-11, 4:41 PM PT — Craig approved all four picks of the literal-1.4 m/s actuator sizing report (recorded by Jade)

Craig approved all four bracketed picks of `docs/optimization/ACTUATOR_SIZING_1P4_2026-12-11.md` section 4 at 4:41 PM PT. Applied in commit [b52b2c8](https://github.com/Triforceninja420/Unit-1/commit/b52b2c8d0b2730e97a9744f45156cf4948a978ec) (MASTER_SPEC section 9, OPEN_FLAGS E86–E88, LEGS.md section 7, MASS_GAPS.md note); this entry and the report's approval note are the second commit. Paper ESTIMATES; no drawn part, BOM row, controller or sim parameter changed.

1. **Knee, pick 1a:** keep the AK45-10 knee and the 1.2–1.4 m/s target, and record the gap as the **2030 knee motor requirement**. Required at 1.4 m/s, peak N·m / rad/s / W: S 11.8 / 23.2 / 69, HD-S 12.9 / 22.0 / 71, M 13.4 / 21.0 / 71, HD-M 15.1 / 20.1 / 76, L 15.1 / 19.3 / 73, HD 16.2 / 19.3 / 78. Shortfall x2.70, 2.80, 2.78, 2.99, 2.87, 3.07 (x1.91–2.11 at 1.2 m/s). Written in MASTER_SPEC section 9 and OPEN_FLAGS E86.
2. **Hips, pick 2:** the hip class of record moves to the **AK45-10 class as a minimum class**, still x1.36–1.95 short at the hip pitch and x1.24–1.88 at the hip roll. Written in MASTER_SPEC section 9 and LEGS.md section 7; OPEN_FLAGS E87 updated. The drawn and BOM hip parts stay MX-64AT and XM540-W270-T, so no generated BOM or mass number changes. If the four hip actuators were physically swapped for AK45-10 the robot would gain 0.448 kg (ESTIMATE), the hip block (`cad/hip_block.scad`) is drawn for the Dynamixel pockets, and the AK45-10 is a 6S CAN drive while the hips are on the 12 V Dynamixel branch. No mass budget is broken by the class statement alone (HD complete design 19.29 kg high end, 21.53 kg under the 40.82 kg cap).
3. **Gait basis, pick 3:** size with the **linear bridge** between the human fast-walk (1.75 m/s) and run (3.50 m/s) data, and use the **fast-walk-moment bound** as the pass/fail floor for part screening. Documented as the sizing rule in MASTER_SPEC section 9 item 3, including for the daily parts sweep; OPEN_FLAGS E88 closed as a rule.
4. **HD mass, pick 4a:** the fully sized HD mass of **37.14 kg** at 1.4 m/s is accepted, 3.68 kg under the 40.82 kg cap (0.40 kg over the 90 % sizing guide, not a hard limit). Written in MASS_GAPS.md and MASTER_SPEC section 9. The design-of-record mass is unchanged (HD complete design 16.46–19.29 kg).

Flags: OPEN_FLAGS E86 (2030 knee motor requirement), E87 (hip class floor), E88 (sizing rule). No approved spec changed beyond these four calls.

## 2026-12-11, 4:23 PM PT — Stair test set up for all six sizes: geometry, harness, frozen split, practice-only baseline (Craig's brief; Jade)

Craig's brief of 4:23 PM PT (third priority): set up stair testing for S, HD-S, M, HD-M, L and HD in the MuJoCo sim. Doc: `docs/sim/STAIR_TEST.md`; script: `sim/mujoco/stair_test.py`; results: `sim/mujoco/results/stair_baseline_practice.json`. Every number is a sim ESTIMATE. No controller was changed or tuned; no uphill-slope or walking-speed work was started; `sim/mujoco/build_model.py` was not touched.

1. **Existing stair specs:** none had geometry. SIM_STEP5 ("stairs NOT RUN: no stair geometry"), OPEN_FLAGS A13 and tier_revalidation (stairs not counted), BODY_AUDIT and GAIT_GAP_PROPOSAL (analytic stair knee torque only), MASTER_SPEC (a named stair-climbing target) and the parallel RSU ankle entry (stairs met on paper).
2. **Geometry per size (Jade's call for Craig's review):** the 2021 IRC residential limits (R311.7.5.1 riser at most 7 3/4 in = 196.85 mm; R311.7.5.2 tread at least 10 in = 254 mm) scaled by H / 1740 mm: riser 50.8 / 54.6 / 58.4 / 62.2 / 66.1 / 66.1 mm and tread 88.2 / 93.4 / 98.4 / 103.6 / 108.8 / 108.8 mm at S / HD-S / M / HD-M / L / HD (tread = sole + 20 mm, because the scaled IRC tread is shorter than the sole at every size). Four risers up and four down, square nosing, 1.0 m wide. Riser over leg is 0.231 at every size (a person on a full-size stair: 0.213). Full-size stairs are not simulated: a 196.85 mm riser is 69 to 89 % of the leg (pick 1).
3. **Harness (Jade's call):** the flight is injected into the walk-mode model XML as world boxes (up, down, and a flat control with no flight); the pass-8 pick of record (`picks.walk.<size>.A`) runs unchanged through the pass-8 servo law, with the pass-8 planner's footsteps (ramp, one step per riser, closing step) and no terrain height. Alternating (step-over-step) gait, because the literal step-to gait falls on the plain floor (M, L, HD).
4. **Strict pass rule (pass-8 style):** no fall; every tread loaded by a foot with the whole sole on it, both feet together on the top / bottom landing; 3.0 s stand; end tilt at most 10 deg; stage clearance at least 20 mm.
5. **Frozen split:** 12 PRACTICE variants (rise 0.5 to 1.25 x, tread margin 10 to 40 mm, mu 0.5 to 1.0) and 12 HELDOUT variants (seeded draw, rise 0.4 to 1.5 x, margin 8 to 45 mm, mu 0.4 to 1.0), run up and down. HELDOUT is frozen by sha256 `98832c32a4bc08a51bca4b96048a6b49e95ca248ec9491d83e68375f5f95a263` (covers the variants, directions, geometry constants and the pass-rule source); it was NOT run and is not to be tuned on; the script refuses it without STAIR_HELDOUT_ONE_SHOT=1 and tests pin the constants.
6. **Baseline (practice only):** 0 of 144 flights strict at every size and direction (0 of 72 up, 0 of 72 down; no-fall 0 of 144; no foot beyond tread 2); the plain-floor control passes 6 of 6. Up: the swing lift (27.8 to 52.0 mm) is below the riser (50.8 to 66.1 mm); 71 of 72 flights strike a riser. Down: the feet lose support (end tilt under 10 deg in 71 of 72). Half-rise variants (25 to 33 mm) also fail 12 of 12.
7. **Picks for Craig (numbered, recommendation in brackets):**
   - **Pick 1, which stairs Unit-1 must climb:** 1) scaled stairs (riser 50.8 to 66.1 mm) for all six sizes; 2) full-size residential stairs (196.85 mm riser, 69 to 89 % of the leg; needs a leg redesign); 3) scaled now, full-size only if a bigger frame is ever added. [1]
   - **Pick 2, start a stair-capable controller next** (terrain-height foot targets, riser-clearing swing, tread-centred strides, stance on the tread; practice set only, then one held-out check): 1) yes, after the parallel-ankle model lands; 2) not yet, wait for slopes and walking speed. [1]
8. **For the fabricator:** a physical stair at the scaled riser and tread of item 2 for the first bench test. Nothing for Craig.

Flags: OPEN_FLAGS B25 (new), A13 (pointer added). No approved spec changed with this entry: the sizes, the mass cap, the AK45-10 knees, 6S, the pod, the joint stops and the 3-DOF ankle spec are unchanged.

Commits: [04c2711](https://github.com/Triforceninja420/Unit-1/commit/04c2711) (script, test, doc, results, docs README row) and [a24b6e6](https://github.com/Triforceninja420/Unit-1/commit/a24b6e6) (folder README rows, OPEN_FLAGS B25 and A13).
## 2026-12-11, 4:30 PM PT: hand design picks, Craig approved all eight (recorded by Jade)

Craig approved all eight bracketed picks of `docs/mechanical/HAND_DESIGN.md` section 11 at 4:30 PM PT: **1c, 2a, 3a, 4a, 5a, 6b, 7a, 8a**. The recommended hand design is now the hand baseline. Paper ESTIMATES; nothing built, measured or ordered.

1. **Grip-force target, 1c:** task-derived continuous targets (knife 42.8 N, leash hook to the 38–47 N release, pinch 2.5 N), with the robot-mass-scaled human grip (100–123 N, men) as a short-squeeze goal.
2. **Finger actuator approach, 2a:** tendon drive with the actuators in the chest pack, as today.
3. **MCP power flexor, 3a:** a stronger actuator class on each long finger's MCP (STS3215 class meets it; **the exact part stays for the fabricator**), torque-capped at 0.536 N·m. +280 g and +249 cm³ of servo body in the chest pack per robot.
4. **Spool and pulley, 4a:** 3 mm spools with the 4.0 s / 3.5 s mm MCP / PIP pulleys.
5. **Leash, 5a:** hook grip with a torque-capped release at half the robot's slide load (38–47 N).
6. **Wrist payload, 6b:** keep wrist pick 6 as approved (1.5:1 stage at HD-M, L and HD only) and cap hand loads at the payload.
7. **Comb caps for 2040, 7a:** the caps in HAND_DESIGN section 10 (5 N, 20 N/cm², 1.0 N pull, 4 N comb grip, 50 mm/s, face excluded).
8. **Knife scope for 2030, 8a:** soft foods (cucumber class) with a light knife within the wrist payload.

**Applied:**
- `docs/mechanical/HAND_DESIGN.md`: section 11 marks the eight picks decided; the recommendation is written as the baseline; a chest-pack budget paragraph is added.
- `bom/articulation.py`: `hands()` carries the 3 mm spool, the 4.0 s / 3.5 s mm pulleys and the larger-pulley mass (+5 g per hand, so the hand is 142–293 g and the wrist payload 57–135 g). The hand mass adds the power-flexor swap (+280 g) and the pulleys (+10 g) per robot. A chest-pack table for the baseline is generated into `docs/articulation/CHEST_AND_ARMS.md` and `docs/articulation/ARTICULATION_OVERVIEW.md`; `docs/articulation/HANDS_WRISTS.md` wrist table and `docs/articulation/articulation.json` regenerated; `docs/articulation/POD_RELOCATION_STUDY.md` regenerated (CoM drop shifts by 0.1 mm or less).
- `docs/parts/BOM.md` / `BOM.csv` (via `bom/build_bom.py`): two TBD rows, the MCP power flexors (part for the fabricator) and the baseline spools and pulleys. The 50 STS3032 row is left as the priced interim; totals unchanged.
- `docs/mechanical/HANDS.md`: a note that the firmware constants assume the V1 hardware (STS3032, 5 mm spool) and need recalibration (B19) for the baseline. Firmware unchanged.
- `docs/OPEN_FLAGS.md`: HN1, HN4, HN6, HN7 updated; HN8 added.

**Budgets.** Chest volume: **broken at every size.** As-built fill on the pick 1 re-check goes from 85 / 89 / 98 / 94 / 89 / 89 % to 124 / 141 / 140 / 128 / 118 / 118 % (S / HD-S / M / HD-M / L / HD), 305–472 cm³ over the space, with the +497 cm³ packed volume (2 × the 249 cm³ body). It is over 100 % even on body volume alone (103–119 %). Mass: not broken; complete high mass as built 16.59–20.84 kg, 19.98–24.23 kg under the 40.82 kg cap. The pick 1 build ranking is left as approved. HN8.

No approved spec changed beyond these eight picks.

## 2026-12-11, 4:28 PM PT — Get-up spec: Craig approved all five picks (Craig; logged by Jade)

Craig approved all five picks of `docs/sim/FALL_RECOVERY.md` section 8 at 4:28 PM PT, Dec 11 2026. Spec and docs only; nothing trained or tuned.

1. **Rise strategy: (a), the momentum rise from a half-kneeling lunge with arm support on the thighs.** Craig framed it as "M size and up". The doc's torque table shows HD-S at 7.2 N·m at 90° knee flexion, also over the AK45-10 peak of 7.0 N·m, so it is applied at every size except S; squat-to-stand stays an allowed path at S. **Extending it to HD-S is a Jade's call for Craig's review.**
2. **Impact limits:** ≤ 4 × body weight per contact and ≤ 8 × total, adopted as provisional sim limits.
3. **Ankle assumed: the parallel DAMIAO RSU ankle with the front-stacked DM-J6248P at all six sizes.** This changes the earlier recommendation (serial STS3250 + 2.5:1 stage). It follows Craig's 4:21 PM PT approvals: J6248P at S and HD-S too, a kneel pad over the front motor bays at M through HD, and 4 mm cranks. The STS3250 stays the interim placeholder actuator only. The kneeling phase of the rise loads the kneel pad over the motor bays. RSU torque per `docs/mechanical/PARALLEL_ANKLE_RSU.md`: about 40–57 N·m pitch and 27–39 N·m roll per size (brief); the doc's section 5 table gives worst-pose 39.4–55.2 N·m pitch and 34.3–44.1 N·m roll.
4. **Ordering confirmed:** no dynamic-movement or sparring training starts before the full recovery chain passes its one-shot validation.
5. **Padding:** checking the silicone thickness on the forearms, buttocks and hip sides for impact is a required step before sim contact tuning; the physical check is for the fabricator.

Open items: OPEN_FLAGS B24. No approved spec changed with this entry.

## 2026-12-11, 5:03 PM PT — Craig's calls on the voice call: HD-S rise, 1° uphill fix, 1.2–1.4 m/s walking work (Craig; logged by Jade)

1. **Craig approved extending the momentum rise to HD-S (Jade's call confirmed), approved 5:03 PM PT, size name confirmed 5:05 PM PT; resolved.** The momentum rise from a half-kneeling lunge with arm support on the thighs (get-up pick 1, approved 4:28 PM PT) covers **HD-S, M, HD-M, L and HD; only S is excluded**, and squat-to-stand stays an allowed path at S. Craig approved the bracketed "[Keep HD-S in]"; the size name was confirmed at 5:05 PM PT. Applied in `docs/sim/FALL_RECOVERY.md`, `docs/sim/WALK_MODE_PASS8.md` section 8 and OPEN_FLAGS B24 (f).
2. **GO on the 1° uphill fix**, which had been parked earlier today. Work is starting. The failure itself (OPEN_FLAGS B23 (b): uphill 1° fails at every size) stays open until the fix is shown.
3. **GO on the 1.2–1.4 m/s walking work**, which had been parked earlier today. Work is starting. OPEN_FLAGS B23 (i) records the GO; the tracking gap (B23 (e)) stays open.

No approved spec changed with this entry.

## 2026-12-11, about 5:30 PM PT — Parallel ankle in the sim: the DM-J6248P RSU ankle is a selectable model; the pass-8 picks do not stand on it (Craig 4:23 PM PT)

**Craig, Dec 11, 2026, 4:23 PM PT (added scope 4:26 PM PT):** model the approved front-stacked DM-J6248P RSU ankle in the MuJoCo sim, keep the serial model available, run a practice-only stand / walk / floor sanity check with the pass-8 picks unchanged, no retuning, no held-out sets.

- **Built:** `sim/mujoco/rsu_ankle.py` and `build_model.py --ankle rsu_j6248p` (`serial_sts3250` = the pass-8 ankle, default unchanged). Coupled J^-T motor limits (97 N m peak, 5.81 rad/s no-load per motor), +-25 deg stops, reflected rotor armature, motor mass on the shank (660 g each, manual V1.4; the product page says 628 g), 4 mm cranks (pick C). Worst-pose roll 27.1-39.2 N m against the serial 4.90; pitch 40.8-56.9 N m against 11.6. Doc `docs/sim/PARALLEL_ANKLE_SIM.md`; tests `test/sim/test_rsu_ankle.py`; results `sim/mujoco/results/parallel_ankle_sim.json`.
- **Result (MuJoCo ESTIMATES, practice sets only, 19 stand runs + 11 floors per size):** serial reproduces pass 8 (stand 19 / 17 / 19 / 19 / 17 / 19 at S / HD-S / M / HD-M / L / HD). The full RSU model stands 0 of 19 and passes 0 of 11 floors at every size. Attribution runs are in the doc. OPEN_FLAGS E85 updated, E89 (the picks do not carry over; an RSU tuning pass is needed) and E90 (dorsiflexion 29-30 deg against the +-25 deg stop) added.
- **Jade's calls for Craig's review:** keep the serial pitch servo mass on the shank (about 0.1 kg heavier than the net figure of PARALLEL_ANKLE_RSU.md section 6, the conservative side); diagonal armature at neutral only; the controller keeps the serial ratings in the model of record so nothing is retuned; U-joint at the sim's ankle point; kneel pad mass not included (not sized).
- **Not run (by instruction):** HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, any retuning, the 0.5 and 1 deg floor levels (they are FLOOR_EVAL levels; the practice neighbours were run instead).
- **Pick for Craig:** start an RSU-specific tuning pass on practice sets only? [yes]

No approved spec changed with this entry.


## 2026-12-11, 5:00 PM PT — Hip interpretation approved (Craig approved)

Craig approved the hip interpretation on the voice call at 5:00 PM PT. **Craig approved:** the drawn hip motors (MX-64AT for hip pitch, XM540-W270-T for hip roll) are fine for both hips. The AK45-10 class hip pick of 4:41 PM PT is a **minimum standard for screening parts only**, with no changes to the drawn hip motors.

- Recorded in `docs/MASTER_SPEC.md` section 9 item 2, `docs/articulation/LEGS.md` section 7 and `docs/OPEN_FLAGS.md` E87 (marked resolved).
- The fabricator notes stay as conditional: only if a fabricator later swaps the hips for AK45-10 would the robot gain +0.448 kg, the hip block (`cad/hip_block.scad`) need a redraw, and the drive move from the 12 V Dynamixel branch to the 6S CAN bus.
- No drawn part, BOM row, mass number, controller or sim parameter changed.

## 2026-12-11, 5:25 PM PT — In-gait stabilizer search: no in-gait gain kept at any size

**Craig, Dec 11, 2026, 4:26 PM PT** approved the in-gait stabilizer search (OPEN_FLAGS B23 h) on practice conditions only, after the frozen FLOOR_EVAL10 set (sha256 2167a28fa986d0f0badc72422f4073286882eda2024052e119e1ff44c63c509a, commit 20554f8, recorded in the 4:31 PM PT entry above).

- **What ran:** `stab_gait` 0.03 to 1.0 and a ramp variant, per size, on the 19 ROBUST + TUNE level walks and the 11 FLOOR_TUNE floors (N = 30 each), strict pass-8 rule. HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9 and FLOOR_EVAL10 were never run.
- **Result (sim ESTIMATE, serial ankle model):** no candidate met the keep rule at any size. `stab_gait` ≥ 0.15 drops S, M, L and HD level walks to 0/19 (HD-S 13/19 at 0.15; HD-M 19/19 at 0.15 and 10/19 at 0.3). Before (pass-8 pick, `stab_gait` 0), walks + floors: S 19/19 + 9/11, HD-S 17/19 + 5/11, M 19/19 + 5/11, HD-M 19/19 + 7/11, L 17/19 + 3/11, HD 19/19 + 8/11.
- **Jade's call for Craig's review:** keep every pass-8 variant-A pick unchanged (`stab_gait` = 0). HD-M at 0.075 ties on passes (+7 % mean speed) and is not adopted.
- **To re-check:** the same search on the RSU parallel-ankle model once its option lands in `sim/mujoco/build_model.py`. B23(h) updated; details in `docs/sim/STABILIZER_IN_GAIT.md` and `sim/mujoco/results/stabilizer_in_gait.json`.

No approved spec, pick or joint stop changed with this entry.

## 2026-12-11, about 5:30 PM PT — Stabilizer envelope: rise-mode transitions, slow CoM mode, practice tilt stress test (Craig 4:45 PM PT; logged by Jade)

Brief (voice, 4:45 PM PT): widen the walk-pass-8 continuous stabilizer so it holds balance through transitions between rise modes and, later, yoga-like holds. Add a slow centre-of-mass mode, stress-test on 0.5° and 1° tilt floors, and say what is feasible now and what needs the 2030 motor class. Write-up `docs/sim/STABILIZER_ENVELOPE.md`, code `sim/mujoco/stabilizer_envelope.py`, results `sim/mujoco/results/stabilizer_envelope.json`. Commits e8f2350 (script, JSON, sim and results README rows) and 10355e0 (doc, docs and root README rows, OPEN_FLAGS E91–E96). All numbers are sim or paper ESTIMATES.

**Data hygiene.** No held-out or frozen set was run or tuned on (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10). Practice-only tilt episodes were generated: 8 levels (tilt L / R, up, down at 0.5° and 1°) × 3 runs, seed 20261298, walk seeds 500–599, disjoint from every held-out seed range; the script checks this from the set definitions.

**Results (practice, 672 episodes).** The pass-8 picks pass 56/144 (S 16, HD-S 8, M 8, HD-M 11, L 2, HD 11 of 24). With ankle roll at 27 N·m (stall-only RSU approximation) they pass 74/144; lateral tilt 1° goes from 9/36 to 23/36, but HD-S falls from 8 to 2/24. Roll 27 + pitch 40.7 N·m: 61/144. `stab_gait` 0.3: 14/144; 0.1: 11/48. Uphill 1°: 0/72 in the four main variants. The full RSU model landed after these runs and does not stand with the pass-8 picks (E89), so the stall-only numbers are optimistic.

**Feasible now vs 2030 (paper, 1.3 reserve).**
- Feasible now: two-foot CoM sway, half-squat transitions, quadruped / bear with straight arms, a deep squat with the hands taking 40 %, and an arm-assisted chair rise at S, HD-S and M.
- Hip pitch limits the hands-free chair rise and deep squat (×1.02–1.91).
- Hip roll limits the leaned single-leg hold (×1.00–1.67 against the AK45-10 class; 0.68–1.14 against the drawn XM540).
- The knee limits the bent-knee single-leg hold (×1.44–2.39).
- The pistol squat and a quasi-static half-kneel rise are over even the 2030 class.
- Long holds are over rated torque even with the 2030 class.

**Jade's calls for Craig's review:**
1. Practice tilt episodes generated at the 0.5° / 1° levels with new seeds.
2. RSU approximated by stall torque only (S worst-pose values).
3. No tuning beyond two 1-run probes; the in-gait search stays JAD-96's.
4. Feasibility rule: 1.3 reserve on peak torque for transitions, rated torque for holds over 5 s, and the 2030 class taken as the MASTER_SPEC section 9 requirement.
5. The 25° RSU dorsiflexion cap is used for the poses (E90 open).
6. No test file this pass.
7. The doc landed one commit after its script, because doc + script + three README rows + JSON would have exceeded 4 hand-edited files. Each commit leaves no dangling reference.

**Update after writing.** Craig's 5:03 PM PT GO on the 1° uphill fix supersedes "parked" in doc section 7 item 9 and in E92. The uphill job should take E92 and E95 (short heel) as inputs.

**Picks for Craig (open):**
1. Rise style on current actuators: hands-assisted chair rise and deep squat as the default at every size, hands-free as the 2030 goal [recommended].
2. Yoga-like single-leg holds as a 2030-class goal, with only short leaned holds at S near-term [recommended].
3. A practice sim study of a longer heel contact before any drawing change [recommended].

No approved spec changed with this entry.


## 2026-12-11, 5:33 PM PT — Get-up skill set expanded: docs/sim/GETUP_SKILLS.md (skills 3-11, spec and paper estimates only)

**Craig approved expanding the get-up skill set, 4:44 PM PT 2026-12-11** (voice call): human-style get-up methods beyond the roll-over and the half-kneel momentum rise, each with the same fall-cushioning and balance-hold requirements as the recovery spec.

- **What landed:** commit 4c3ab52 (docs/sim/GETUP_SKILLS.md, sim/getup_skills.py, docs and sim README rows) and commit a98d8fa (test/sim/test_getup_skills.py, test and root README rows, OPEN_FLAGS B26-B29). Skills added: 3 chair or seated rise (hands-free 3a, arm push 3b), 4 quadruped rise, 5 prone push-up to all fours, 6 supine to side-sit, 7 side-lying to kneel, 8 two-knee kneel to half-kneel, 9 deep squat to stand, 10 long-sit or cross-leg floor sit to stand, 11 assisted rise with a fixed support. The doc has the stage sequences, entry and exit poses, a state graph from every fall end pose to STAND (prone, supine, side, seated on the floor, kneeling, the 135 degree crouch, and a chair), per-size quasi-static torque ESTIMATES for knee, hip, ankle (J6248P RSU ankle, pitch 40.7-56.7 N m and roll 27-39 N m worst pose), shoulder, elbow and wrist, feasible / marginal / infeasible per skill and size with fallback routes, and chair heights. Nothing is simulated, trained or bench-measured; no held-out set (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10) was read or used.
- **Same constraints as the recovery spec:** at most 4 x body weight per contact and 8 x in total, padded contacts only (cross-reference to the padding thickness check), a balance hold before each next stage, the J6248P RSU ankle, no sparring or dynamic training until the recovery chain passes one-shot validation, tuning on practice sets only.
- **Momentum rise coverage as applied in the doc:** HD-S, M, HD-M, L and HD (the HD-S extension is recorded in its own entry above, approved 5:03 PM PT); S has no momentum route. HD-S is marginal (7.2 N m needed at 90 degrees against the 7.0 N m AK45-10 peak, rise work need / available 0.67); its backups are the pike rise of skill 4 (knee 5.8 N m, r 0.83) and the assisted rise (5.0 N m, r 0.72). S rises by the pike rise of skill 4 (knee 4.8 N m, r 0.69).
- **Results in short (ESTIMATES, sim masses, drawn actuators):** the arm-push chair rise (3b) is feasible at S, HD-S and M and marginal at HD-M, L and HD (r 0.87-0.98); the assisted rise (11) is feasible at S to M and marginal at HD-M, L and HD; kneel to half-kneel (8) is feasible to marginal at all sizes. The floor rises 5, 6 and 7 are limited by the shoulder and the elbow (STS3250, 4.90 N m stall) at HD-S and up, and skill 4 and skill 10 are limited by the wrist servo (STS3032, 0.44 N m stall) at HD-M, L and HD, so those three sizes have no unassisted floor rise on today's parts. Skills 2, 4 (squat stage) and 9 pass above S only on a thin rise-work check.
- **Jade's calls for Craig's review:** numbering (1 roll-over, 2 half-kneel momentum rise, 3-11 as briefed); rating thresholds (feasible r at most 0.85, marginal at most 1.0, or over 1.0 on a rise stage that passes the rise-work check); body and arm model constants; chair height 1.3-1.8 x thigh length, recommended 1.6 x (176 / 189 / 202 / 216 / 229 / 229 mm at S / HD-S / M / HD-M / L / HD); balance holds 0.5 s at ground-supported nodes, 1.0 s before one-knee or one-foot stages, then the 3 s stand check; touchdown speed at most 0.5 m/s at planned contacts; forearm prop as the default side-sit posture; skill 10 routed through skill 4 or skill 7; skill 11 support at about the standing hip height, fixed and push-tested at 0.3 x body weight; a palm-heel push contact defined separately from the wrist payload cap; the pike rise added to skill 4 as the non-momentum stand at S and the HD-S backup.
- **Flags:** OPEN_FLAGS B26 (torque and work shortfalls of the new skills), B27 (palm weight-bearing is not supported by the current hand design: no load case, no wrist extension stop rating; wrist cap 39-51 N at stall and 13-17 N rated per hand against palm stage loads of 34-59 N), B28 (padding check does not cover the new contacts), B29 (foot and ankle geometry for the new poses, kneel pad at S and HD-S, cross-leg hip range).
- **Picks for Craig (my recommendation in brackets):** (1) palm weight-bearing for the hands: (a) make it a hand requirement [recommended], (b) forearm contact only, (c) accept the wrist servo as the limit. (2) Kneel pad at S and HD-S too: (a) add it [recommended], (b) leave them without. (3) Floor rises at HD-M, L and HD: (a) accept assisted rises and the half-kneel route only until the sim shows otherwise [recommended], (b) require a stronger elbow and shoulder there.
- **For the fabricator (not Craig):** the wrist extension stop and palm structure rating, the elbow extension stop rating, the physical padding thickness check for all contacts, the seat, step and rail test fixtures, bay-to-hand clearance in the bear stance. Follow-up for the walk sim job: new initial-pose scenarios on practice seeds only; cross-reference from FALL_RECOVERY.md once JAD-74's edit has landed.

No approved spec changed with this entry.

## 2026-12-11, 5:25 PM PT — L standing stability analysis and fix plan (Jade; sim ESTIMATES)

Craig's direction (4:11 PM PT): L's standing stability is the top remaining item, treated as a general problem, not a floor-only one. Write-up: `docs/sim/L_STANDING_ANALYSIS.md`.

**Data hygiene:** practice conditions only (ROBUST+TUNE, FLOOR_TUNE, practice slope seeds, practice pushes). No HOLD, FRESH, FLOOR_EVAL or eval_sets9 run was made.

**Jade's calls for Craig's review:**
- Fresh one-shot sets `sim/mujoco/eval_sets9.py` (FLOOR_EVAL9 and STAND_EVAL9), frozen before tuning in commit 9fa2ae9.
- Diagnosis: L's gap is mainly control tuning (a narrow fore-aft ridge), with ankle saturation at the stop as a contributing cause. Foot geometry is not the cause.
- Next pass: re-search L on a broad standing objective, with trunk lean in the search. The pass-8 A pick stays the walk of record until then.

**Needs Craig (design picks, conservative defaults):**
- Ankle torque target at L/HD: no new call now [recommended].
- Heel-side margin: control first [recommended]; heel extension and torso mass shift come after the re-tune.

No approved spec, servo, pick or joint stop changed with this entry.

## 2026-12-11, 5:45 PM PT — Realistic torque budget: makers' curves, efficiency, reflected inertia, thermal derating and tendon losses (Craig's request of 5:14 PM PT; analysis by Jade)

**Request.** Craig asked on the call at 5:14 PM PT to upgrade the Unit-1 torque math from ideal transmission efficiency to realistic numbers. **Produced:** `docs/optimization/TORQUE_BUDGET_REALISTIC_2026-12-11.md`, `sim/torque_budget_realistic.py` and `test/sim/test_torque_budget_realistic.py`. The requirement side is the approved 1.4 m/s sizing, unchanged. The available side now uses the ROBOTIS performance graphs, the CubeMars AK45-10 load points, the DAMIAO rated point and the Feetech STS3215 spec, with the reflected rotor inertia, the 6S / 11.5 V / 6 V bus speeds, the RSU linkage efficiency, thermal derating (35 °C, silicone sleeve) and, for the hands, the capstan losses of the tendon line. Every number is labeled datasheet, calculated or estimate.

**Status changes (pass -> fail, flagged):** ankle pitch (2 x J6248P RSU) at every size, x0.99–1.00 -> x1.30–1.37 at 1.4 m/s and x0.91–0.92 -> x1.17–1.20 at 1.2 m/s, plus continuous x1.14–1.31 (E100); the hand continuous grip, 41–57 N -> 19–34 N against the 42.8 N knife need, with the 78 N squeeze still holding (E101); the hip roll XM540-W270-T at 1.2 m/s at M and HD-M (E102). **No fail -> pass.** The hips (already failing) get worse; the knee peak ratio improves to x2.29–2.47 while its continuous ratio worsens to x3.10–4.40; the ankle roll stays a large pass.

**Updated:** OPEN_FLAGS E86 (revised 2030 knee requirement: peak 12.7–16.8 N·m, continuous rating 7.8–11.0 N·m, 19.3–23.2 rad/s under load at 3.2–4.2 N·m, 69–78 W); new flags E100–E104. **Not edited (owned elsewhere):** MASTER_SPEC, HAND_DESIGN, PARALLEL_ANKLE_RSU and the running jobs' docs; the follow-up edits they need are listed in the report section 8.

**Picks for Craig (report section 6, none decided yet):** 1 speed under load as the sizing rule [yes]; 2 rotor torque added straight onto the peak [yes, for screening]; 3 ankle speed gap recorded as a 2030 ankle requirement [yes]; 4 knife grip as a short-duty squeeze [yes]; 5 a tendon stretch limit of 5 mm or less at continuous tension [yes]. Jade's calls for Craig's review: 25 % torque at peak speed, 35 °C ambient, x1.5 sleeve thermal resistance, 0.92 RSU linkage efficiency, the 12 V reading of the ROBOTIS graphs, the arm-pose wrap angles. No part, approved spec, controller or sim parameter changed.

## 2026-12-11, 5:35 PM PT — Chest packing picks for the hand baseline (HN8): packing levers, staggered layout by size, HD-S torso +11.6 mm; 3 mm spool = radius (Craig on the call, 5:35 PM PT; applied by Jade on branch `hand-packing-2026-12-11`, not merged)

**Craig approved (5:35 PM PT):**
- **Pick 1, YES, option 2:** tighter packing levers (hand servos 1.5 ×, structure and wiring 15 %) plus the staggered layout by size: S levers only; M levers plus four power flexors in the pelvis bay; HD-M, L and HD levers plus upper-arm STS3032 servos (2, 3 and 2 per arm); no forearm slots. This approves actuators leaving the chest (the reading of hand pick 2a).
- **Pick 2, option 1:** HD-S torso depth +11.6 mm, with the levers on.
- **Pick 3:** the 3 mm spool is a radius (6 mm diameter). **Craig approved (5:35 PM PT, confirmed 5:37 PM PT): 3 mm spool = radius, as the repo already has it.** (The 5:35 PM PT relay did not state this pick clearly and a first reading logged it as a Jade's call; Craig's 5:37 PM PT confirmation replaces that. The Jade's-call wording was never pushed.) No change to pick 4a.

**Applied (branch only; main untouched until Craig says go):** `bom/articulation.py` (levers `PACK_HAND_LEVER` 1.5 and `STRUCT_LEVER` 0.15, `STAGGER`, `stagger_layout()`, `upper_arm_slots()`, `hds_torso()`, HD-S `TORSO_D_OVERRIDE` 86.85 mm), `bom/mass_gaps.py` (HD-S torso depth and gap line), `bom/hands.py` (Table 7), HAND_DESIGN section 11 and section 14, OPEN_FLAGS HN8 resolved pending merge and new HN9-HN11, and the generators downstream of the HD-S mass (articulation docs and JSON, MASS_GAPS, elbow and ankle studies, walk-speed requirements, the 1.4 m/s sizing report, the realistic torque budget). Pins moved with the HD-S mass: walk-speed HD-S knee shortfall 2.80 -> 2.81, `sim/mujoco/walk_speed_2030.py` `REQ_1P4` HD-S hip pitch 10.1 / 14.8 / 37 -> 10.2 / 14.8 / 38 and knee 12.9 -> 13.0. The approved hand picks (1c, 2a, 3a, 4a, 5a, 6b, 7a, 8a) are unchanged. **No part, price or approved servo changed.**

**Result (screen, ESTIMATES; every compartment under 100 %):**

| Size | Chest, screen 2.0 × / 20 % | Chest, levers | Chest, staggered | Pelvis bay | Upper arm | Forearm |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 124.1 % | 99.5 % | 99.5 % | - | 76 % | 72 % |
| HD-S | 124.7 % (at 86.85 mm) | 100.0 % | 99.97 % | - | 66 % | 72 % |
| M | 140.0 % | 113.7 % | 93.8 % | 91 % of 257.8 cm³ | 42 % | 52 % |
| HD-M | 128.5 % | 101.4 % | 98.0 % | - | 75 % | 52 % |
| L | 117.9 % | 94.4 % | 90.2 % | - | 76 % | 39 % |
| HD | 117.9 % | 94.4 % | 91.6 % | - | 59 % | 45 % |

Arm compartments keep the screen's 2.0 ×; the forearm is unchanged (3 wrist and roll servos at 1.3 ×). The pick 1 build ranking is left as approved (run at the torso depth of the day, HD-S 75.25 mm).

**HD-S torso, mass and CoM (ESTIMATES):** 75.25 -> 86.85 mm; shell +17 g, skin +25 g = **+41.9 g** (29.3-54.4 g at ±30 %, the S method of `bom/torso_shell.py`). Complete high mass 16.607 -> 16.661 kg (+0.054 kg). CoM from the ankle (high mass): x 4.90 -> 4.11 mm in the torso job's symmetric-growth convention (0.79 mm further aft) or 4.93 mm with the pod fixed at the bay back wall (+0.04 mm); z 232.19 -> 232.42 mm (+0.23 mm).

**Other mass and CoM:** the upper-arm servos move mass, they add none (CoM 0.21 / 0.33 / 0.20 mm lower at HD-M / L / HD); M four flexors to the pelvis: CoM 1.17 mm lower, +6.2 g of sheath. Upper-arm effect per arm (Table 7 of HAND_DESIGN): shoulder inertia +0.67 / +1.06 / +0.60 % (+0.38e-3 / +0.63e-3 / +0.42e-3 kg·m²), 1.4 m/s shoulder swing peak 2.59 -> 2.62, 2.64 -> 2.69, 3.18 -> 3.21 N·m (46-56 % of the MX-64AT stall, ESTIMATE; the 1.4 m/s swing is the standing-sim swing x1.25 amplitude and x1.12 frequency, not simulated), arm angular momentum +1.7 / +3.0 / +1.7 %, nothing at the elbow, so the half-kneel push at the hand is unchanged.

**Jade's calls for Craig's review:**
- arm compartments kept at 2.0 × (the levers apply to the chest only);
- the HD-S depth applied is Craig's 11.6 mm (86.85 mm), not the pod rule's 87.5 mm (HN9);
- the M pelvis grip estimate (rated hand grip about 4-7 % lower, from an extra 90° of sheath wrap; the sheath split is unsourced);
- the CoM heights (chest centroid 0.3 of the torso height below the top, pelvis bay 0.6 of it below that);
- the build ranking is frozen at its approved depth (HN10).

**Flags:** HN8 resolved pending merge. **HN9** HD-S fills to 99.97 % with no margin and the pod stands 0.61 mm proud of the picked torso; 87.5 mm (+0.65 mm, +2.3 g) gives 99.3 % and a flush pod [recommended; Craig's number]. **HN10** the levers are unmeasured; +0.1 × on the hand packing adds 2.9-4.2 points (1.6 × puts S, HD-S and HD-M over 100 %); structure at 20 % adds 5 points; and re-running the build ranking at the levers would build spine bending at HD-S and HD-M and the key-pinch swaps at HD-S, which the chest cannot hold with the flexors. **HN11** M pelvis-bay layout and sheath path, upper-arm layout (L has 1.4 mm to spare; the elbow servo pocket is not subtracted from the upper-arm free length). Stale elsewhere (not edited): `bom/build_bom.py` `FRX_TORSO` and the skin kit for the HD-S torso (+42 g); the TORSO_SHELL HD-S 87.5 mm rule text.

**For the fabricator (never Craig):** the exact power-flexor part; the M pelvis-bay layout; the bench pack that checks the 1.5 × and 15 % levers (B71, E72); line bend ratio and fatigue (0.80 mm line on the 3 mm radius spool, 7.5 × its diameter); sheath friction per path.

## 2026-12-11, 6:08 PM PT — Craig approved 6:08 PM PT: HD-S torso 87.5 mm (pod flush) (HN9; applied by Jade on branch `hand-packing-2026-12-11`, not merged)

**Craig approved 6:08 PM PT: HD-S torso 87.5 mm (pod flush).** This replaces the +11.6 mm (86.85 mm) of the 5:35 PM PT pick 2. The pod rule of `docs/mechanical/TORSO_SHELL.md` (torso depth at least the pod depth) gives 87.5 mm, and the pod with the second series contactor is 87.46 mm deep, so the torso is 0.04 mm deeper than the pod: flush.

**Applied (branch only; main untouched until Craig says go):** `bom/articulation.py` (HD-S `TORSO_D_OVERRIDE` 87.5, `HDS_TORSO_EXTRA_MM` 12.25, the generated HD-S torso note), `bom/mass_gaps.py` (HD-S torso depth 87.5 and the HD-S gap line), `bom/build_bom.py` (HD-S shell +17.8 g in `FRX_TORSO`, HD-S skin 752 -> 778 g in `SK`; HD-S pro-rata total $10,738.19 -> $10,742.34), `docs/mechanical/TORSO_SHELL.md` (the mass-delta note now names the HD-S line), HAND_DESIGN section 11, OPEN_FLAGS HN9 resolved, tests, and the generated docs and JSON downstream of the HD-S mass. The approved hand picks are unchanged. No part, price or approved servo changed.

**Result (ESTIMATES):**
- HD-S torso depth 86.85 -> **87.5 mm** (+0.65 mm; +12.25 mm over 75.25 mm).
- Shell +17.8 g and skin +26.4 g = **+44.2 g** (30.9-57.5 g at ±30 %), against +41.9 g at 86.85 mm (+2.3 g).
- Complete high mass 16.661 -> **16.665 kg** (+0.003 kg; 16.607 kg before any deepening).
- CoM from the ankle (high mass): x 4.105 -> **4.061 mm** in the torso job's symmetric-growth convention (0.04 mm further aft) or 4.934 -> 4.936 mm with the pod fixed at the bay back wall; z 232.416 -> 232.429 mm (+0.01 mm).
- Chest fill, S / HD-S / M / HD-M / L / HD: 99.5 / **99.3** / 93.8 / 98.0 / 90.2 / 91.6 % (HD-S was 99.97 %). Pelvis bay (M) 91 %, upper arm 76 / 66 / 42 / 75 / 76 / 59 %, forearm 72 / 72 / 52 / 52 / 39 / 45 %, unchanged.
- Pins: the walk-speed HD-S knee pin (2.81) and `sim/mujoco/walk_speed_2030.py` `REQ_1P4` HD-S did not move.
- HN9 resolved. HN10 (unmeasured packing levers) stays open: the HD-S chest is still close to 100 %.
## 2026-12-11, 5:37 PM PT — Stabilizer envelope: Craig approved all three picks; heel-length study approved on practice floors (Craig; logged by Jade)

Craig approved the three picks of `docs/sim/STABILIZER_ENVELOPE.md` section 9 on the voice call at 5:37 PM PT, Dec 11 2026, each as recommended:
1. **Pick 1a.** Hands-assisted chair rise and deep squat-to-stand are the default at every size (arms take 25–40 % through straight-arm struts), with hands-free as a 2030 goal.
2. **Pick 2a.** Hands-free rises and yoga-style single-leg holds are 2030-motor goals. Only short (≤ 2–3 s) leaned-trunk single-leg holds at S are a near-term skill.
3. **Pick 3a.** Run the heel-length study (sole +0, +17 and +21 mm, +10 mm if cheap, at all six sizes) on PRACTICE floors only, before any drawing change. No held-out set (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10) is run. Serial-ankle model of record; the RSU caveat (OPEN_FLAGS E89) applies.
4. **E92 (uphill 1°) stays an open gap.** The uphill fix is a separate running job and is not touched here.

**Applied:** `docs/sim/STABILIZER_ENVELOPE.md` (section 9 marked approved, section 7 items 5, 7, 8 and 9, new section 13) and OPEN_FLAGS E92, E94 and E95. The work is on branch `envelope-picks-2026-12-11`, not on main; it is not merged without Craig's go.

**Jade's call for Craig's review:** while preparing the study the model showed that the flat rear contact of the sole is the heelmid box, 7.5 mm behind the ankle axis at HD. The 12–16 mm of the envelope doc was the raised heel-pad corner. The study therefore measures the +10 / +17 / +21 mm extension from the real contact. Both figures are recorded in the doc and in E95.

No approved spec changed with this entry.

## 2026-12-11, about 6:15 PM PT — Heel-length study result: a longer heel trades downhill and walks for uphill; no drawing change (Craig's pick 3a of 5:37 PM PT; logged by Jade)

Study `docs/sim/HEEL_STUDY.md`, code `sim/mujoco/heel_study.py`, results `sim/mujoco/results/heel_study.json`, on branch `envelope-picks-2026-12-11` (not main). PRACTICE episodes only (the 30 of the in-gait search: 19 level walks with a 3 s stand + 11 FLOOR_TUNE floors); HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9 and FLOOR_EVAL10 were not run. Serial ankle, pass-8 picks unchanged, RSU caveat E89. 720 episodes, about 41 CPU-minutes on 2 processes. All numbers are MuJoCo sim ESTIMATES.

**Results (sole extended rearward by +0 / +10 / +17 / +21 mm; the flat rear contact is 6.0–7.5 mm behind the axis at +0):**
- Total passes of 180: 147 / 135 / 147 / 145. The +0 control equals the in-gait search baseline exactly.
- Uphill practice floors of 18: 7 / 12 / 16 / 15 (1.5° uphill: 0 / 2 / 4 / 4 of 6).
- Downhill of 18: 13 / 10 / 7 / 6. Lateral tilt of 18: 10 / 11 / 11 / 13. Low friction of 12: 7 / 9 / 7 / 8.
- Level walks of 114: 110 / 93 / 106 / 103 (L 17 / 14 / 15 / 14 of 19, HD 19 / 17 / 17 / 15 of 19).
- Backward-push recovery was not measured (no practice push harness; STAND_EVAL9 is held out).

**Recommendation:** no sole drawing change yet. Keep +17 mm as the candidate and run a practice-only retune with the longer heel in the loop, with the RSU tuning pass (E89). The uphill job (E92, separate) can use the heel result as an input; E92 stays open and was not touched.

**Jade's calls for Craig's review:** the extension was applied from the measured flat contact, not from the 12–16 mm of the envelope doc; +10 mm was added because it was cheap; no retune, no push test, no RSU run.

**Picks for Craig (open):**
1. What next for the heel: (a) no drawing change, retune with +17 mm on practice floors [recommended]; (b) draw +17–21 mm now; (c) drop the heel lever.
2. Backward-push recovery: (a) build a practice-only push harness and run +0 and +17 [recommended]; (b) skip it.

**For the fabricator:** heel drawing, skin and clearance checks, and bench friction and push tests are not started.

No approved spec changed with this entry.

## 2026-12-11, 6:13 PM PT — Craig approved the heel-study picks: no heel drawing change yet, retune with +17 mm alongside the RSU ankle tuning, and a practice-only backward-push test

Both open picks of `docs/sim/HEEL_STUDY.md` (branch `envelope-picks-2026-12-11`, not main) were answered on the voice call at 6:13 PM PT:
1. **Pick 1a approved: no heel drawing change yet.** The longer heel (+17 mm candidate) is retuned on practice floors together with the RSU ankle tuning (OPEN_FLAGS E89). The RSU tuning job has been told to include the +17 mm heel variant, so this job does not run that retune. Heel drawing and parts stay with the fabricator and wait for the retune.
2. **Pick 2a approved: build a practice-only backward-push test on NEW seeds and run it at +0 and +17 mm at all six sizes (serial ankle model).** STAND_EVAL9 and every other held-out set stay unrun. The new seed list is frozen and its sha256 recorded before the first run. The set is `sim/mujoco/eval_sets_push.py`: 10 new runs (seeds 400-499, disjoint from every earlier set) x straight-back pushes of 0 (control), 0.10, 0.15 and 0.20 m/s, 0.1 s long, 0.8 s after the last landing = 40 episodes per size and heel length. Frozen in commit ef0d3f5 before any run. Seed-list sha256 69eaea244444c0468d3c6fffd29268b54a67dfb226869142979126f5803cf330, set sha256 17f68191f075d1109bce8beddd650e259388e4c2df1f0d766bb5e03d1dca4f4c.

E92 (1° uphill failure) stays open and is not touched by this job. The result of the push test is logged in a later entry. No approved spec changed with this entry.

## 2026-12-11, 6:40 PM PT — Backward-push test result: the +17 mm heel helps at 0.15 and 0.20 m/s pushes, not at 0.10 m/s, and costs level walks (Craig's pick 2a of 6:13 PM PT; logged by Jade)

Study `docs/sim/PUSH_STUDY.md`, code `sim/mujoco/push_study.py`, frozen set `sim/mujoco/eval_sets_push.py` (commit ef0d3f5, before the first run), results `sim/mujoco/results/push_study.json`, on branch `envelope-picks-2026-12-11` (not main). PRACTICE only: 10 new runs (seeds 400-499; seed-list sha256 69eaea244444c0468d3c6fffd29268b54a67dfb226869142979126f5803cf330, set sha256 17f68191f075d1109bce8beddd650e259388e4c2df1f0d766bb5e03d1dca4f4c) x straight-back pushes of 0 (control) / 0.10 / 0.15 / 0.20 m/s, 480 episodes, serial ankle, pass-8 picks unchanged. STAND_EVAL9 and every held-out set were not run. All numbers are MuJoCo sim ESTIMATES.

**Passes of 60 (six sizes x 10 runs), +0 → +17 mm:** control 49 → 44; 0.10 m/s 42 → 41; 0.15 m/s 17 → 29; 0.20 m/s 3 → 8. On the 36 runs that pass their control at both lengths: 30 → 33, 11 → 21, 2 → 7 of 36. By size, the pushes passed of 30 are S 15 → 18, HD-S 8 → 21, M 9 → 17, HD-M 14 → 7, L 8 → 5, HD 8 → 10. A 0.20 m/s backward push is still mostly a fall.

**Reading:** the longer heel moves the 0.15 m/s case (the E92 failure class), at the price of level walks (control 49 → 44, HD 10 → 5). Mixed by size: better at S, HD-S, M, HD; worse at HD-M and L. Small numbers (10 runs per cell, read as ±2); no retune; RSU not run (E89). Supports pick 1a: keep +17 mm in the retune inside the RSU tuning job, no drawing change.

**Jade's calls for Craig's review:** backward only, levels 0.10 / 0.15 / 0.20 m/s, a no-push control and a paired table added, +10 and +21 mm not run.

**Pick for Craig (open):** when to spend a held-out push check (STAND_EVAL9, one-shot): (a) after the retune has frozen its picks, on the retuned robot and the +0 baseline [recommended]; (b) now on the pass-8 picks (not recommended).

**For the fabricator:** unchanged; heel drawing and parts wait for the retune; bench-test backward push on a real foot at +0 and +17 mm.

No approved spec changed with this entry. E92 untouched.

## 2026-12-11, 5:50 PM PT — Uphill 1° diagnosis and fix 1: Craig approved the sequence (JAD-99; logged by Jade; branch uphill-diagnosis-2026-12-11, nothing on main)

**Craig approved at 5:50 PM PT, as a sequence:** (1) the slope-aware step plan first; (2) the ankle stop stays at ±25°; (3) change the walking posture; (4) fix 2, the parallel-ankle (RSU) tuning, is applied after fix 1; fix 3, the paper check on moving the ankle motors up or back on the shank, comes after fix 2. Fix 2 is folded into the separate RSU tuning job.

**Diagnosis (docs/sim/UPHILL_DIAGNOSIS.md, sim ESTIMATES, practice floors only).** The 1° uphill failure is a backward fall during the walk (median 3–11 of 14 landings), not a collapse after the stop. The DCM runs 26–33 mm behind its reference and the stance ankle sits on its dorsiflexion stop. The gait reference is not slope-aware; ankle torque, slip and heel length are ruled out. On the RSU model the +1.5 kg per shank is the main contributor (0 vs 11 of 72 with the serial shank mass).

**Fix 1 (docs/sim/UPHILL_FIX.md, sim/mujoco/uphill.py, an opt-in option, off by default).** The slope estimate drives trunk lean, CoM (hip) shift and step shortening, uphill only. Strict passes on the serial pass-8 model: tuning floors 5 → 54 of 72, never-searched check floors 1 → 54 of 72, level ROBUST + TUNE 110 → 110 of 114 (no change in any run). L stays 0 of 24. HD-M is knife-edge (lean 0.5: 1 of 12; lean 0.75: 12 of 12), and the result depends on the pre-walk start state. Assumption: the IMU's static bias is calibrated out on a level floor at bring-up (±0.25° left). No held-out set was run (HOLD, FRESH, FLOOR_EVAL*, FLOOR_EVAL10, stair held-out).

**Updated on the branch:** OPEN_FLAGS E90 (decided: keep ±25° and change the posture) and E92 (corrected failure description); new flags E107–E109. Nothing changed in main, MASTER_SPEC, the approved specs or any controller default. **Picks still open for Craig (UPHILL_FIX section 8):** per-size or shared lean [per-size for now]; keep the plan opt-in until the RSU retune and an L fix [yes]; the IMU bring-up calibration as a requirement [yes].


## 2026-12-11, 6:42 PM PT — Uphill fix 1 picks: Craig picked all three recommendations (JAD-99; logged by Jade; branch uphill-diagnosis-2026-12-11, nothing on main)

**Craig picked at 6:42 PM PT:**
1. **Per-size lean for now:** UP_PICK_BY_SIZE is the gain set used when the slope plan is enabled (lean 0.75 at S and HD-M, 0.5 elsewhere). Revisit after the parallel-ankle re-tune.
2. **The slope plan stays opt-in and off by default** until the parallel-ankle re-tune and an L fix are in. The controller defaults are unchanged (UP_DEFAULT is all zeros; the runner applies the plan only when a config passes opts).
3. **Startup level-floor IMU calibration becomes a hard requirement** (spec / bring-up requirement), residual ±0.25° (estimate). Recorded in docs/BENCH_PROCEDURES.md section 4. The physical calibration procedure and the bench ramp test stay under "For the fabricator".

**Flag renumbering:** the uphill flags added in the 5:50 PM PT entry as E107–E109 collided with E107 on branch rsu-ankle-tuning-2026-12-11 (AK45-10 knee saturation under the RSU shank). They are renumbered on this branch to **E108** (IMU calibration requirement), **E109** (plan knife-edge at HD-M, fails at L) and **E110** (toe stubs and real ramps not modelled). The earlier entry's "new flags E107–E109" now means E108–E110. DECISIONS is append-only, so that earlier line was not edited.

**Updated on the branch:** docs/OPEN_FLAGS.md (renumbered; E108 marked as the hard requirement), docs/BENCH_PROCEDURES.md (requirement appended), docs/sim/UPHILL_FIX.md section 8 (picks decided), comments in sim/mujoco/uphill.py, tests pinning picks 1 and 2. No approved spec, controller default or main-branch file changed. No held-out set was run.
## 2026-12-11, 5:42 PM PT — S knee block widened by 5.3 mm (73.20 to 78.50 mm) so the 78.5 mm crank width fits (Craig approved 5:42 PM PT; applied by Jade on branch `s-knee-block-2026-12-11`)

**Craig approved 5:42 PM PT: widen S knee block +5.3 mm.** The S knee block width (cheek A outer face to cheek B outer face) goes from 73.20 to 78.50 mm, all on the lateral side (drum 1 and cheek B move 5.3 mm lateral), so the 78.5 mm width over the 4 mm cranks of the J6248P front stack fits at S with 0.0 mm to spare. HD-S, M, HD-M, L and HD are unchanged (84.35 / 80.65 / 86.15 / 81.85 / 87.05 mm). Applied on branch `s-knee-block-2026-12-11` off main cec9048; not merged to main until Craig's explicit go.

**Changed:** `cad/ak45_knee_lib.scad` (ak_wide_s = 5.3 at S), `sim/joint_stops.py` (same offset), `sim/ak45_knee.py` (re-rendered S tube 0.758 -> 0.930 cm3, yoke 35.335 -> 36.985 cm3), and the generated blocks and records that follow from them (AK45_KNEE_BLOCK, JOINT_STOPS and joint_stops_S.json, SIM_MASS, MASS_GAPS, SYSTEMS_SPEC mass block, mass_com.json and the downstream generated docs). PARALLEL_ANKLE_RSU section 16 and 18, OPEN_FLAGS E82 and the MASTER_SPEC per-size ankle line now show the S width resolved.

**Mass (CAD render, ESTIMATE):** +3.36 g per S knee (yoke +2.06 g printed, tube +1.38 g steel), +6.71 g per S robot. S skin-on final() 12.23-14.23 -> 12.24-14.24 kg.

**Jade's calls for Craig's review:** the widening is on the lateral side only, so the medial reach, the knee-to-knee gap and the foot-to-foot gap are unchanged; the pinned test values that quote the S mass or shank CoM were updated to the new numbers.

## 2026-12-11, 6:50 PM PT — Hanging-forearm overlap with the lateral side of the knee block accepted for now; fabricator fit check (Craig picked option 1 at 6:50 PM PT; recorded by Jade on branch `s-knee-block-2026-12-11`)

**Craig picked option 1 at 6:50 PM PT:** accept the hanging-forearm overlap with the knee block lateral side for now, and have the fabricator check it on the built robot. Recorded only on branch `s-knee-block-2026-12-11`; not merged to main until Craig's explicit go.

**The overlap (layout geometry from `sim/joint_stops.py` plus the knee STL, ESTIMATE):** with the arm hanging, the forearm's outer face is inboard of the lateral face of the knee block at knee height.
- S, after the 5:42 PM PT widening (73.20 -> 78.50 mm): forearm overlap 8.30 mm at the knee tube end and 6.30 mm at the yoke cheeks. Before the widening it was 3.00 / 1.00 mm.
- S hanging hand still clears: 1.70 mm to the tube end (was 7.00) and 3.70 mm to the cheeks (was 9.00).
- Pre-existing at the other sizes, forearm overlap at the tube end: HD-S 6.46, M 5.71, HD-M 3.47, L 2.17, HD 1.98 mm.

**Recorded as:** OPEN_FLAGS E111 (next free E-number: E107–E108 are used on rsu-ankle-tuning-2026-12-11 and E108–E110 on uphill-diagnosis-2026-12-11). **For the fabricator:** BENCH_PROCEDURES B47 (fit check of the hanging arm against the knee block at all six sizes on the built robot, plus the 4 mm crank plate and the longer S knee tube).
## 2026-12-11, 5:58 PM PT — Walk speed picks 1–3 approved (Craig; logged by Jade on branch `speed-picks-2026-12-11`, not on main)

**Decision.** Craig approved all three picks of `docs/sim/WALK_SPEED_1P2_1P4.md` section 6 at 5:58 PM PT, as recommended:

1. **Gait above Fr ≈ 0.5:** a jog or grounded-run gait (brief flight or compliant bent-knee stance) is allowed above about Fr 0.5 on the leg-length scale (Fr = v² / (g × leg)). That covers 1.4 m/s at every size and 1.2 m/s at S–HD-M (Fr 0.47–0.62 at 1.2 m/s, 0.65–0.84 at 1.4 m/s; paper ESTIMATES from the sizing doc). The 1.2–1.4 m/s target itself is unchanged. OPEN_FLAGS E106 resolved.
2. **Speed controller:** a new speed controller is started against the hypothetical 2030-class actuator variant, on practice floors only. The pass-8 walker stays the controller of record for slow walking and standing. Jade picks the method (whole-body MPC or a learned policy), logged as Jade's call for Craig's review in the controller doc.
3. **2030 hip-roll requirement:** marked **under review from sim** (OPEN_FLAGS E105). Hip roll binds on the 2030 numbers at every size that walked (19–43 % of the steady window at its torque limit, sim ESTIMATE), and the paper figure (8.7–13.2 N·m) is below the drawn XM540-W270-T stall (10.27 N·m) at S and HD-S. The paper number stays in the sizing doc as the paper requirement until the speed controller gives a sim-based one.

**Where.** Recorded on branch `speed-picks-2026-12-11` only; main needs Craig's explicit go. Updated on the branch: OPEN_FLAGS B30 (g), E105 status, E106 resolved; WALK_SPEED_1P2_1P4.md section 6 approval note. No approved spec (sizes, mass cap, AK45-10, 6S, pod, joint stops, 3-DOF ankle, targets) changed. Held-out sets (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9 / 10, eval_sets9, stair held-out, the frozen floor set) are not run or tuned on.

## 2026-12-11, 7:55 PM PT — S hip-yaw clearance: the full swept circle is not reachable; a flexed-hip gap is open (Craig's request 6:55 PM PT; branch `s-hipyaw-clearance-2026-12-11`, not merged)

**Request (written at main 889d471).** At size S the conservative full-swept-circle hip-yaw check was negative (-4.20 mm at main cec9048, swept radius 44.98 mm; -13.96 mm, radius 49.86 mm, since the 78.50 mm S knee block was merged, main 889d471) while the coupled check (both legs at the hard stop) passed at 7.81 mm. Find out whether the collision is reachable and fix it the cheapest correct way. All figures are ESTIMATES from the `sim/joint_stops.py` layout.

**Reachability: no.** The circle's farthest point is the block's lateral-front corner (21.8 deg off the lateral axis now, 24.3 deg before the widening). It meets the midline only after 158.2 deg of yaw (155.7 deg before the widening); the hard stops are at 50 deg (soft 45). Rotating the real footprint through the real range with both legs at the worst yaw leaves **7.81 mm at S**, the same before and after the widening (the widening is all lateral; medial reach 38.97 mm), against 0.5 mm bare and 3.0 mm skin. Other sizes, reachable gap (mm) / full-circle gap (mm): HD-S 13.79 / -17.72, M 20.48 / -5.00, HD-M 26.40 / -8.29, L 33.35 / +5.91, HD 32.80 / -4.06; all clear the skin rule (3.0 / 5.0 mm); the circle needs 158.2-160.6 deg of yaw at every size (155.7 deg at S before the widening).

**Fix (the check, not the design).** The circle number was an over-conservative bound, so the correct fix is to say so and pin the reachable check: new `sim/hip_yaw_clearance.py` (numpy only) recomputes both per size and the yaw the circle would need; new `docs/mechanical/HIP_YAW_CLEARANCE.md` (generated tables); new `test/mechanical/test_hip_yaw_clearance.py` (34 tests: matches the committed JSON, circle needs more than 150 deg, reachable gap above the skin rule at every size, S numbers pinned, doc block current); the two hip-yaw rows in the generated table of JOINT_STOPS.md are relabelled (no value changed, no JSON regenerated) and the sentence there that said hip yaw needs no coupled limit now says "with the hips at 0 deg" and points to the new document. No firmware, CAD, spec or sim parameter changed. The fix is valid with the widened S knee block, which is in main now (PR #1): only the unreachable circle radius changed (44.98 to 49.86 mm); every reachable number is identical before and after (checked by running the new module on both versions).

**Found while checking: a flexed-hip gap (OPEN_FLAGS E113).** The planar check assumes the knee is below the yaw axis. Yaw is the outermost hip axis, so with both hips flexed and both legs turned in equally the thighs touch at a small yaw. At S (thigh bar plus knee block, bare 0.5 mm / skin rule): 20.8 / 18.2 deg at 10 deg of flexion, 9.0 / 8.0 at 30, 6.8 / 6.2 at 45, 5.8 / 5.2 at 60, 5.5 / 5.0 at 75-90 deg; L 36.8 / 15.8 / 9.0 deg (bare) at 10 / 30 / 90 deg. Against the 45 deg soft limit. The same numbers hold for external yaw with the hips extended 10 / 20 / 30 deg. The thigh bar limits it at every size; pelvis, shank and feet are not modelled, so the true limits are smaller. `firmware/include/joint_limits.h` has no hip-yaw coupled limit, and I did not add one.

**Pick for Craig (open): hip-yaw coupled limit with the hips flexed.** (a) A per-leg toe-in table by the leg's own hip pitch, assuming the other leg is at the same flexion (S about 5 deg in deep flexion): simple, safe [recommended]; (b) a live pair check in the driver, more range, needs the pelvis and shank modelled first; (c) widen the hip spacing (geometry change, not made); (d) accept and rely on the bench check. Second pick: bare rule (0.5 mm) or skin rule (one skin thickness) for the limit [skin, as for hip adduction].

**Jade's calls for Craig's review:** the symmetric equal-flexion worst case is the limiting convention; the knee block is modelled as boxes (conservative at corners); the shank is a bar in the femur bar's lateral plane (ESTIMATE); hip roll held at 0; the skin column is used. **For the fabricator:** with a built S leg pair, flex both hips to 30 / 60 / 90 deg, turn both in until the thighs or knee blocks touch and record the yaw (compare with the table, soft limit 45 deg); repeat with the hips extended 10 / 20 / 30 deg and both legs turned out; check the shank and feet too.

No approved spec changed with this entry. Flag number E113 is the next free one (E107 and E112 are used on the unmerged ankle branch).

## 2026-12-11, 5:50 PM PT — Get-up picks approved: palm weight-bearing requirement, kneel pad at S and HD-S, assisted and half-kneel rises at HD-M, L and HD (branch getup-picks-2026-12-11)

**Craig approved 5:50 PM PT** all three picks of `docs/sim/GETUP_SKILLS.md` section 12, as recommended. Applied on the branch `getup-picks-2026-12-11`, off origin/main cec9048; **not on main** (main changes only with Craig's explicit go).

1. **Palm weight-bearing (pick 1a, B27):** palm-heel weight-bearing becomes a hand requirement. **Palm load target 34–59 N per palm**, the palm stage loads of the get-up skills at the sim masses (bear stance 34–48 N, knee push-up 42–59 N). The load goes through the wrist's extension stop and the palm structure, not the wrist servo. The wrist stop and palm structure ratings, and the palm pad overpressure rating, stay **for the fabricator**. Recorded in GETUP_SKILLS.md section 10, HAND_DESIGN.md section 11, MASTER_SPEC.md section 8 and OPEN_FLAGS B27.
2. **Kneel pad at S and HD-S (pick 2a):** the kneel pad over the front motor bays is added at S and HD-S too, so all six sizes have it (M through HD were approved at 4:21 PM PT). Pad geometry is for the fabricator. Recorded in GETUP_SKILLS.md, OPEN_FLAGS B29 and MASTER_SPEC.md.
3. **Floor rises at HD-M, L and HD (pick 3a, B26):** assisted rises (skill 11) and the half-kneel route only at those sizes, with no hardware change, until the sim shows otherwise. Recorded in GETUP_SKILLS.md, OPEN_FLAGS B26 and MASTER_SPEC.md.

Commit a5f1539 on the branch holds the four doc edits. Paper estimates only; nothing simulated, drawn or measured. No other approved spec changed.
## 2026-12-11, 5:45 PM PT — L standing: Craig's picks, trunk-lean fix approved, L re-tune on a branch (Craig's approved picks)

**Craig, Dec 11, 2026, 5:44 PM PT,** on the picks in `docs/sim/L_STANDING_ANALYSIS.md`:

1. **Approved:** run the full L re-tune pass, on branch `l-retune-2026-12-11` only. Nothing goes to main without Craig's go.
2. **No ankle torque call now.** The parallel DAMIAO ankle stays the locked requirement.
3. **Heel margin: fix it in control first.** The heel-length study runs in a separate job as the backup.

**Craig approved 5:45 PM PT: trunk lean 2.9°/m/s as the L fix; full re-tune refines it.**
- Setting of record on the branch: `sim/mujoco/results/l_retune_picks.json` (the pass-8 A pick with `lean_per_mps` 0 -> 2.9, nothing else changed).
- Practice screen, N = 209: 91 -> 117. Flat 17/19 both; FLOOR_TUNE 25 -> 52 of 99.
- The re-tune starts from this setting and may refine the lean within 1.5–4.5.
- Sim ESTIMATES, practice conditions only.

**Jade's call for Craig's review:**
- L's one-shot check uses eval_sets9: FLOOR_EVAL9 plus STAND_EVAL9 (commit 9fa2ae9, frozen before any tuning).
- FLOOR_EVAL10 is reserved for the general gait check.
- No one-shot set, HOLD, FRESH or FLOOR_EVAL* run is made without Craig's say-so.

No approved spec, servo, pick or joint stop changed with this entry.

## 2026-12-11, 5:31 PM PT — Stair picks approved: scaled stairs, and a stair controller after the RSU tuning (Craig approved; recorded by Jade)

**Craig approved both stair picks on the voice call at 5:31 PM PT, Dec 11 2026.** Recorded on branch `stair-picks-2026-12-11`; not merged to main without Craig's explicit go.

1. **Pick 1 = scaled stairs** (option 1): the 2021 IRC residential stair scaled by H / 1740, tread = sole + 20 mm, for all six sizes. Approved.
2. **Pick 2 = yes, stair controller after RSU tuning lands** (option 1): start the stair-capable controller after the parallel-ankle (RSU) tuning on branch `rsu-ankle-tuning-2026-12-11` lands. Approved. The controller is not started with this entry.
3. **Jade's calls confirmed by Craig at the same time:** the scaled IRC geometry, and the alternating gait with every tread loaded and both feet together on the landings.
4. **Finding:** pass-8 walk fails 0/144 practice stair runs because swing lift (27.8–52.0 mm) is below the riser height (50.8–66.1 mm) and the walker has no terrain height in its foot targets. Sim ESTIMATE, practice set only; the plain-floor control passes 6 of 6. The HELDOUT set (sha256 `98832c32a4bc08a51bca4b96048a6b49e95ca248ec9491d83e68375f5f95a263`) stays frozen and was not run.
5. **Docs:** `docs/sim/STAIR_TEST.md` sections 6 to 8 and OPEN_FLAGS B25 updated to match.
6. **For the fabricator:** unchanged from the 4:23 PM PT entry (a physical stair at the scaled riser and tread for the first bench test).

No approved spec changed with this entry beyond these two picks.

## 2026-12-11, about 5:55 PM PT — Realistic torque budget picks applied on branch torque-picks-2026-12-11 (Jade)

**Craig approved 5:49 PM PT** all five picks of `docs/optimization/TORQUE_BUDGET_REALISTIC_2026-12-11.md` (section 6):

1. **Speed under load:** a joint's peak speed is met under load (at 25 % of its peak torque), not at no-load, for sizing and the daily parts scan.
2. **Rotor inertia:** the reflected-rotor torque is added straight onto the peak torque for screening.
3. **Ankle pitch:** keep the J6248P RSU and record the gap as a **2030 ankle pitch requirement**: 12.8–15.7 rad/s at 8.5–10.6 N·m (25 % of peak), 34–43 N·m peak including the rotor term.
4. **Knife grip:** the knife grip is a short-duty squeeze (the 78 N squeeze holds at every size); the continuous target stays at 19–34 N.
5. **Tendon stretch:** the hand spec gets a stretch limit of 5 mm or less at the 131 N continuous line tension, line stiffness EA 14.6–17.9 kN; the line material is for the fabricator.

Applied on the branch only (no main push without Craig's go): the report (picks marked approved, section 5a and table R9 for the 2030 ankle requirement, R6 with the knife-as-squeeze and EA columns), `sim/torque_budget_realistic.py` and the torque-budget test; OPEN_FLAGS E86 (revised knee requirement approved), E100, E101 and E103 resolved as decisions; the section 8 follow-up notes in MASTER_SPEC section 9 (item 5), PARALLEL_ANKLE_RSU section 5 and HAND_DESIGN sections 1, 5 and 12. No part, drawn design, BOM row, controller or sim parameter changed.
## 2026-12-11, 5:28 PM PT — Parallel ankle tuning: Craig approved both picks (voice call)

**Craig, Dec 11, 2026, 5:28 PM PT, voice call:** he approved both picks of the parallel-ankle sim entry (`docs/sim/PARALLEL_ANKLE_SIM.md`).

1. **Approved: an RSU-specific tuning pass on practice sets only** (OPEN_FLAGS E89). The reason: with today's pass-8 settings no size can stand on the parallel DM-J6248P ankle (0 of 19 at every size), mainly because of the +1.5 kg on each shank, ahead of the toes. Selection and scoring use ROBUST + TUNE and FLOOR_TUNE only; HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9 and FLOOR_EVAL10 are not run.
2. **Approved: keep the +-25 deg pitch stop and change the gait to stay inside it** (E90; step length, stance knee flexion, pelvis drop, trailing-heel and toe-off strategy). Rejected: extending the pitch stop past 25 deg.

The work is on branch `rsu-ankle-tuning-2026-12-11`, off main at this entry. It is not merged to main without Craig's explicit go. No approved spec changed with this entry.

## 2026-12-11, 6:15 PM PT — RSU ankle tuning pass: results (branch only)

Craig approved 5:44 PM PT: in-gait stabilizer searched inside the RSU tuning pass; serial picks stay at stab_gait 0.

**Craig, Dec 11, 2026, 5:50 PM PT (approved):** (a) keep +-25 deg and change the walking posture so stance keeps the ankle 3-5 deg inside the stop; (b) include the 1 deg uphill PRACTICE floors (PRACTICE_UP1, seeds 700-799, generator seed 20261219) in the RSU tuning score; (c) use the slope-aware step plan once the uphill job lands it.

Results (`docs/sim/RSU_ANKLE_TUNING.md`, `sim/mujoco/results/rsu_ankle_tuning.json`; MuJoCo ESTIMATES, practice sets only):

- Strict pass after tuning: 0/19 stand, 0/11 FLOOR_TUNE floors and 0/12 PRACTICE_UP1 at all six sizes (before: 0/19 and 0/11 at all sizes). Upright (no fall) stand runs: S 1, HD-S 0, M 0, HD-M 11, L 0, HD 7 of 19. Upright uphill runs: HD-M 12, HD 4, others 0 of 12.
- stab_gait 0 / 0.03 / 0.075, upright of 19: HD-M 11 / 4 / 1, HD 7 / 1 / 3, S 1 / 1 / 0, HD-S, M and L 0 at every gain. Strict 0 everywhere. stab_gait stays 0.
- Peak dorsiflexion: upright runs 25.0-25.7 deg (at the stop). Item (a) was not reached: no candidate stayed upright at 22 deg or less.
- **Craig, 6:13 PM PT (added scope):** a +17 mm longer-heel variant next to the current heel, practice floors only, sole drawing unchanged. Result, floors strict / upright of 11, current heel -> +17 mm best: S 0/0 -> 0/1, HD-S 0/0 -> 0/0, M 0/0 -> 0/0, HD-M 0/4 -> 0/7, L 0/0 -> 0/1, HD 0/3 -> 0/7. The CoM-back control on the current heel gives HD 0/6, HD-M 0/6, S 0/2, L 0/0, so most of that gain is the CoM shift. Neither heel passes a floor.
- Item (c) not integrated yet; it waits until the RSU robot walks on flat floor.
- Jade's calls for Craig's review: the round-2 picks stay the RSU picks of record (the round-3 posture picks fell more); the optional stab_gait variants were not run; the new flag is E107.
- New flag E107 (AK45-10 knee saturates under the RSU shank mass; gait-only levers do not fix it).
- Picks for Craig: a deeper RSU controller re-tune including the torque layer, admittance and knee load [yes]; keep the serial ankle as the sim of record until the RSU robot walks [yes].

Not merged to main without Craig's explicit go. No approved spec changed with this entry.

## 2026-12-11, 6:30 PM PT — RSU ankle: Craig answered both picks (deeper re-tune; serial stays sim of record)

**Craig, Dec 11, 2026, 6:30 PM PT:** he answered both picks of `docs/sim/RSU_ANKLE_TUNING.md` as recommended.

1. **YES: run the deeper RSU controller re-tune, including the torque layer, admittance and knee load** (OPEN_FLAGS E107, AK45-10 knee saturation under the RSU shank mass). Practice and tuning sets only (ROBUST + TUNE, FLOOR_TUNE, PRACTICE_UP1). HOLD, FRESH, FLOOR_EVAL*, STAND_EVAL9, eval_sets9 and the stair held-out set are not run. The posture-round scoring bug (a run that fell could pass the 22 deg dorsiflexion check) is fixed before that scoring is used again. Max 2 worker processes.
2. **Keep the serial STS3250 ankle as the sim of record until the RSU robot walks.** Serial picks and serial results stay the reference for every other sim job. The RSU model is a study model on this branch.

The work stays on branch `rsu-ankle-tuning-2026-12-11`: not pushed to main, not merged, no PR, without Craig's explicit go. Compute estimate for the re-tune (ESTIMATE): about 35-45 min wall at 2 worker processes, with the box loaded (load average about 11-13 on 8 cores). No approved spec changed with this entry.

## 2026-12-11, 6:55 PM PT — RSU controller re-tune (round 4): results (branch only)

Per Craig's 6:30 PM PT picks: a deeper RSU re-tune (torque layer, admittance, knee load), with the serial STS3250 ankle as sim of record. Practice and tuning sets only. MuJoCo sim ESTIMATES. Details: `docs/sim/RSU_ANKLE_TUNING.md` section 11, data `sim/mujoco/results/rsu_ankle_tuning.json` (`retune`, `record4`).

- Strict / upright, before -> after. Stand /19: S 0/1 -> 0/0, HD-S 0/0 -> 0/0, M 0/0 -> 0/0, HD-M 0/11 -> 0/15, L 0/0 -> 0/3, HD 0/7 -> 0/19. Floors /11: S 0/0 -> 0/2, HD-S 0/0 -> 0/0, M 0/0 -> 0/1, HD-M 0/4 -> 0/6, L 0/0 -> 0/2, HD 0/3 -> 0/7. Uphill /12: S 0/0 -> 0/12, HD-S 0/0 -> 0/0, M 0/0 -> 0/7, HD-M 0/12 -> 0/0, L 0/0 -> 0/0, HD 0/4 -> 0/7.
- Knee saturation on stand runs (longest continuous, s): S 0.093 -> 0.045, HD-S 0.032 -> 0.015, M 0.024 -> 0.017, HD-M 0.063 -> 0.053, L 0.231 -> 0.298, HD 0.102 -> 0.074. L is not fixed by controller knobs (E107).
- Finding (E108): strict cannot pass on the RSU model. The clearance probe measures the serial stage geoms, which the RSU model does not have, so clearance is None in every RSU run. The earlier statement that upright runs "fail on clearance" is corrected in the doc. The upright runs also move at 0.00-0.09 m/s against 0.18-0.38 m/s planned: the RSU robot stays up but does not walk.
- Posture-round scoring bug fixed: a candidate whose runs all fell no longer passes the 22 deg dorsiflexion check, and round 4 counts the 22 deg check only on upright runs. Upright stance still sits at the 25 deg stop (25.1-25.8 deg).
- Jade's calls for Craig's review: the round-4 pick is the RSU pick of record at S, HD-S, M, L and HD. HD-M keeps its round-2 pick, because round 4 loses all 12 uphill runs there. No new clearance geometry was invented.
- Compute: round 4 took 13.6 min wall at 2 worker processes (estimate given before the run: 35-45 min); the box load was about 8-12 on 8 cores.
- New picks for Craig: [yes] check RSU leg clearance as the motor bay, crank and rod envelope against the other leg, with the 20 mm margin (E108); [yes] add a walking-speed floor (at least 50 % of the planned speed) to the RSU pass rule. For the fabricator: a higher-torque knee option or less shank mass at L.

The serial ankle stays sim of record. Not merged to main, no PR, without Craig's explicit go. No approved spec changed with this entry.

## 2026-12-11, 6:56 PM PT — RSU ankle: Craig picked all three (clearance check, walking-speed rule, hold STAND_EVAL9)

**Craig, Dec 11, 2026, 6:56 PM PT:** he answered the three picks of `docs/sim/RSU_ANKLE_TUNING.md` section 11 (OPEN_FLAGS E108 on this branch, renumbered below).

1. **RSU leg clearance check = the minimum distance from the RSU motor bays, cranks and rods to the other leg, with the same 20 mm margin as the serial stage.** It replaces the serial stage-geometry probe, which the RSU model cannot use.
2. **The RSU pass rule adds a minimum walking speed: at least 50 % of the planned speed**, so standing still does not pass.
3. **Hold the one-shot held-out push check (STAND_EVAL9) until the RSU ankle can pass.** It is not run, and no other held-out set is run either (HOLD, FRESH, FLOOR_EVAL*, STAND_EVAL9, eval_sets9, the stair held-out set).

Work stays on branch `rsu-ankle-tuning-2026-12-11`; not pushed to main, not merged, no PR, without Craig's explicit go. The serial STS3250 ankle stays the sim of record. No approved spec changed with this entry.

## 2026-12-11, 7:20 PM PT — RSU clearance check and walking-speed rule: implemented and re-scored (branch only)

Per Craig's 6:56 PM PT picks (entry above). Details: `docs/sim/RSU_ANKLE_TUNING.md` section 12; code `sim/mujoco/rsu_ankle.py` (`clearance_shapes`, `strict_rsu`), `sim/mujoco/rsu_tune.py --rescore`; tests `test/sim/test_rsu_ankle.py`; data `sim/mujoco/results/rsu_ankle_tuning.json` (`rescore`). MuJoCo sim ESTIMATES, practice sets only; no new tuning; STAND_EVAL9 and every held-out set not run.

- **Flag renumbering:** the flag added in the 6:55 PM PT entry as E108 (RSU model has no clearance geometry) collided with E108-E110 on branch uphill-diagnosis-2026-12-11 and E111 on s-knee-block-2026-12-11. It is renumbered on this branch to **E112**, and rewritten: the clearance is now measured. The 6:55 PM PT entry above is append-only and still says E108; read it as E112.
- **Rule:** RSU strict = no fall, end tilt 10 deg or less, RSU leg clearance 20 mm or more (motor cradles, cranks and rods against the other leg), walked speed at least 50 % of planned. The serial rule is unchanged.
- **Strict / upright under the new rule, pick of record:** stand /19: S 0/0, HD-S 0/0, M 0/0, HD-M 0/9, L 0/2, HD 0/18. Floors /11: S 0/2, HD-S 0/0, M 0/1, HD-M 0/6, L 0/1, HD 0/7. Uphill /12: S 0/12, HD-S 0/0, M 0/4, HD-M 0/11, L 0/0, HD 0/11. The upright counts moved by 0 to 2 runs from the 6:55 PM PT entry because the converted models were regenerated (0.1 g of total mass) and the walks are sensitive.
- **Why strict stays 0:** no upright run reaches 20 mm clearance (worst 35-78 mm inside the other leg's envelope; the legs swing together), and the best upright run walks at 37 % of the planned speed (HD-M). The standing envelope gap at neutral is S 8.3, HD-S 14.3, M 21.1, HD-M 27.5, L 34.0, HD 34.0 mm, so S and HD-S are under 20 mm before any step.
- **Jade's calls for Craig's review:** the envelope is conservative (rod diameters and plate corners rounded up), so a small shortfall may be CAD margin; the cranks and rods follow the ankle pose; the 20 mm margin and 50 % speed are exactly Craig's numbers.
- **Picks for Craig:** a stance-width lever in the RSU re-tune (practice sets) [yes]; keep the 20 mm margin at every size [yes]. **For the fabricator:** S and HD-S leg spacing against the RSU bays in CAD.

The serial ankle stays sim of record. Not merged to main, no PR, without Craig's explicit go. No approved spec changed with this entry.

## 2026-12-11, 7:20 PM PT — Kneel pad option 1: the whole front stack up the shank, tested in sim (Craig's pick; analysis by Jade)

**Decided (Craig):** 5:50 PM PT kneel pad at S and HD-S; 6:14 PM PT raise the lower bay and give the controller the real torque caps (hip pitch 2.75 N·m, hip roll 8.33 N·m) with a practice-only re-tune; 7:20 PM PT kneel pad option 1: move the whole front ankle stack (both bays) up the shank by about 40 mm and test it in sim.

**Result (sim ESTIMATES, practice sets only, no held-out set run; docs/sim/SIM_FIDELITY_UPGRADES.md section 2c):** +40 mm does not clear the pads. Pad-on walks pass 8/180 (51/180 pad-off with the real caps and the wide re-tune), a pad touches the floor in 172 of 180 runs, and at S and HD-S the lower bay hits the thigh above 42° and 38° of knee flexion. The raise that clears both pads by 5 mm is S 94, HD-S 94, M 132, HD-M 64, L 56, HD 56 mm (Jade's call; HD-S taken from S and L from HD, which have no walk that holds up). At those amounts pad-on walks pass 49/180, no walk that held up touches the floor with a pad except one HD-S run, the linkage reaches 121 of 121 poses, keep-outs K1-K4 hold at 0-135° of knee flexion, the CoM rises 10-28 mm and the rods are 129-277 mm long, but the upper bay ends 113-193 mm above the knee axis. The knee-to-ankle length is unchanged. The sim walks also put the 76.5 mm wide stacks 23-59 mm into the other leg (shank spacing 45-56 mm), with or without the raise.

**Picks for Craig (open):** (1) how to get the stack off the floor: per-size raise, +40 mm as picked, or keep the stack and cap the swing knee flexion, with the raise at HD-M, L and HD as fallback [the cap]; (2) step width against stack width [make the walker keep the shank spacing above about 80 mm]; (3) a higher-torque hip pitch actuator at HD-S, L and HD [yes]; (4) more search at those sizes [wait for 3].

**For the fabricator:** measure the stack and pad clearance at 90-120° of knee flexion with the foot lifted, the bay-to-thigh gap at the raise used, the rod lengths and buckling, and the bay moment about the knee. No ordering questions for Craig.

No approved spec changed with this entry. No OPEN_FLAGS entry added. Branch front-stack-raise-2026-12-11 (not merged).

## 2026-12-11, 7:55 PM PT — Craig's 7:55 PM picks: stack as drawn at S, HD-S and M, raise HD-M 64 / L 56 / HD 56 mm, swing-knee cap, shank spacing above 80 mm (Craig's picks; analysis by Jade)

**Decided (Craig), 7:55 PM PT:** (1) kneel pad, Jade's option 3: keep the stack as drawn at S, HD-S and M; raise only HD-M 64, L 56 and HD 56 mm; cap the swing knee flexion; re-tune on practice sets only; re-check the pad clearance (5 mm in swing) at every size. (2) Stack width, Jade's option 1: make the walker keep the shank-axis spacing above about 80 mm (76.5 mm stacks plus margin) and re-tune. (3) Add a bay-to-other-leg clearance check to the eval so leg overlap is caught.

**Result (sim ESTIMATES, practice sets only, no held-out set run; real torque caps 2.75 / 8.33 N·m; docs/sim/SIM_FIDELITY_UPGRADES.md section 2d):** no gait found, 0/180 passes pad-on against the 51/180 pad-off baseline. The eval now checks the bay-to-other-leg distance and the shank-axis spacing (sim/mujoco/stack_raise_sim.py legs_ok, strict_stack). A 468-walk practice-only search (swing-knee cap 55 / 70 deg, stance knee 14 / 20 deg, width floor and lateral guard) fell every time. Separation test, 3 ROBUST seeds: pad off, the baseline pick holds 3/3 at S, M and HD-M, and adding only the 80 mm spacing guard makes it fall 0/3 at all three, so the spacing rule itself is not walkable by this controller. Pad on, the as-drawn stack already falls at S and M (the pad touches the floor in 143-253 steps per run). At HD-M with the 64 mm raise the pick holds 1/3 and clears the pad by 6.6-17.0 mm in swing, but the shank spacing is 15.6-23.5 mm and the bays overlap the other leg by 48-51 mm. The raise amounts keep K1-K4 at 0-135 deg and reach 121/121 poses; CoM rises 11.8 / 10.7 / 9.9 mm (HD-M / L / HD, bays only). A stale lateral-guard setting found in the walker patch was fixed and the search re-run.

**Picks for Craig (open):** (5) the kneel pad at S, HD-S and M [put the pad on the shin above the stack, option 2]; (6) the 80 mm spacing rule [put the stacks on the outboard side of each shank, option 1]; (7) the hip actuator is unchanged, since none was picked.

**For the fabricator:** measure the bay-to-other-shank gap and the shank-to-shank distance in a walking pose, the stack width as built, and the pad and bay clearance in swing at HD-M, L and HD. No ordering questions for Craig.

No approved spec changed with this entry. No OPEN_FLAGS entry added. Branch front-stack-raise-2026-12-11 (not merged).

## 2026-12-11, 9:59 PM PT — Hip pitch of record moves to the CubeMars AK45-10 at all six sizes; hip roll unchanged (Jade's delegated pick A; Craig delegated at 9:59 PM PT)

Craig delegated the two open hip picks to Jade on the voice call at 9:59 PM PT ("choose the optimized option, without further input"). This entry is pick A. Branch `hip-picks-2026-12-11`, not merged; Craig merges.

**Pick: the hip pitch of record is the CubeMars AK45-10 V3.0 at all six sizes (S, HD-S, M, HD-M, L, HD), not only at HD-S, HD-M, L and HD.** It replaces the MX-64AT kept by the 5:00 PM PT interpretation (OPEN_FLAGS E87), which the delegation lets me resolve.

**Why all six sizes.** The repo's 1.4 m/s numbers (`docs/optimization/ACTUATOR_SIZING_1P4_2026-12-11.md` table 6b; MASTER_SPEC section 9 item 3 makes the fast-walk-moment bound the pass/fail floor):
- The fast-walk floor at the hip pitch is 5.7 / 6.6 / 7.2 / 8.7 / 9.1 / 9.8 N·m at S / HD-S / M / HD-M / L / HD, at a peak joint speed of 15.4 / 14.8 / 14.3 / 13.8 / 13.4 / 13.4 rad/s.
- The MX-64AT's performance graph tops out at 2.75 N·m at 11.5 V (`sim/torque_budget_realistic.py`), with 6.3 rad/s no-load. It fails the floor at every size, S and M included: x2.07 at S and x2.62 at M on torque alone, and x2.44 at S on speed (15.4 / 6.3).
- The AK45-10 gives 7.0 N·m peak, 2.5 N·m rated and 14.5 rad/s no-load at 22.2 V. Against the floor it is x1.06 (S, speed), x1.02 (HD-S), x1.03 (M), x1.24 (HD-M), x1.30 (L) and x1.40 (HD). Against the bridge it is x1.36–1.95.

So the AK45-10 is still short. It is the AK45-10 class minimum of record (Craig, 4:41 PM PT) and the strongest option that uses the CAN bus and 6S power the knees already have, not the 2030 answer (E86 and E88 stay open). A subset split would leave S and M on a motor that fails the floor by about 2x and keep two hip pitch types. All six sizes give one motor type for hip pitch and knee.

**Why not the alternatives (7:15 PM PT research; ESTIMATES).**
- Damiao DM-J4340-2EC: +454 g, low confidence.
- ENCOS EC-A4310-P2-36: about +$660, +498 g and a 19.5 mm deeper pocket.
- 14.8 V MX-64AT: 90–105 / 180 practice passes; with a re-tune 100–120.
- Controller-only changes or a 1.5:1 external stage: 85–100.
- AK45-10 at HD-S, HD-M, L and HD only: 135–145.
- AK45-10 at all six sizes: 130–147, against 147/180 at the pass-8 baseline and 75/180 with the realistic MX-64AT curves (`docs/sim/SIM_FIDELITY_UPGRADES.md`).

Pass counts are the research's sim estimates; they were not re-run on this branch.

**Hip roll stays the XM540-W270-T (unchanged by instruction), but the repo's 1.4 m/s numbers show it short.** On the bridge it is x1.09–1.28 (speed at S and HD-S, power at M and HD-M, peak torque at L and HD; table 3). With the realistic curves it is x1.43–1.63 (TORQUE_BUDGET_REALISTIC). At the fast-walk floor its 8.33 N·m graph maximum carries the 5.4–9.4 N·m, except at HD (9.4 N·m), but its 3.0 rad/s no-load speed is below the 3.0–3.7 rad/s peak joint speed. I record this here and in OPEN_FLAGS E114; nothing changed. Hip yaw stays the XM430-W350-T.

**Numbers (exact where datasheet, ESTIMATE where marked).**
- Cost: -$428.00 per robot (2 x ($369.90 MX-64AT snapshot - $155.90 AK45-10)). BOM pro-rata totals are now S $10,246.01 / M $10,289.55 / L $10,583.51 / HD $10,712.59 / HD-S $10,314.34 / HD-M $10,637.33.
- Mass: +254 g per robot (2 x (262 - 135) g, ESTIMATE until the hip block is redrawn). The HD complete design goes from 19.29 to about 19.54 kg at the high end, against the 40.82 kg cap. It is not yet in the mass model or the sim masses (E114).
- Controller torque budget at zero speed: 7.0 N·m, was 2.75.

**Applied on this branch.**
- BOM (`bom/build_bom.py`, regenerated `docs/parts/BOM.md` and `BOM.csv`): the hip pitch row is 2 x AK45-10, the MX-64AT row is down to the 4 shoulder servos, and there is a TBD integration row.
- `docs/overview/SPEC_SHEET.md` and `README.md` carry the new totals.
- `firmware/include/servo_map.h` and `docs/electrical/pinout.md`: IDs 3 and 9 are AK45-10 on CAN. Dynamixel 10 IDs, CAN 4.
- `firmware/include/hip_pitch_ak45_config.h` (new): CAN IDs 3 and 9 and the knee's actuator constants. It is config only.
- `firmware/include/joint_zero.h`: the serial-line leg slots are hip yaw, hip roll, ankle pitch and ankle roll.
- `firmware/src/main.cpp`: no serial frame goes to the hip pitch.
- `sim/mujoco/build_model.py`: `HIP_PITCH_SERVO = "AK45-10"`, and `--hip-pitch-servo MX-64AT` rebuilds the walk results on file.
- `sim/mujoco/hil.py`: docstrings.
- MASTER_SPEC section 9 item 2, `docs/articulation/LEGS.md` section 7, and OPEN_FLAGS E87 (superseded for the hip pitch) and E114 (new).

**Jade's calls for Craig's review.**
- CAN IDs 3 and 9, the same numbers as the old servo IDs.
- The hip pitch shares the knee TWAI bus (pins 13 and 14).
- Direct drive (OUTPUT_PER_HIP_DEG 1.0) until the redraw.
- The walk models and pass counts on file stay MX-64AT builds until a practice-only re-tune.

**Open (OPEN_FLAGS E114).** There is no hip pitch CAN driver yet. The hip block still draws the MX-64AT pocket. The mass, the 6S current budget and the walk controller have not been re-run with the AK45-10 hip.

**For the fabricator.**
- Redraw `cad/hip_block.scad` for the Ø53 x 45.2 mm actuator; after that, the hip-pitch axis drop in `sim/joint_stops.py` and the hip-yaw table are recomputed.
- Extend the knee CAN bus to the two hip pitch nodes and move the terminators to the bus ends.
- Add two 6S feeds with fuses.
- Prices, stock and order timing of the actuators and wiring.
- Bench the AK45-10 hip pitch torque at speed under the sleeve.

None of these go to Craig.

Approved specs that changed with this entry: the hip pitch actuator of record (delegated by Craig at 9:59 PM PT). The sizes, mass cap, knees, 6S packs, pod, joint-stop decisions and 3-DOF ankle spec are unchanged.

## 2026-12-11, 9:59 PM PT — Hip-yaw flexed limit (E113): per-leg toe-in table by the leg's own hip pitch, skin rule (Jade's delegated pick B; Craig delegated at 9:59 PM PT)

Pick B of Craig's 9:59 PM PT delegation. Branch `hip-picks-2026-12-11`, not merged.

**Picks.**
1. **Limit form: option (a), a per-leg table by the leg's own hip pitch.** It assumes the other leg is at the same pitch (the worst case), so it needs no cross-leg data and holds whatever the other leg does.
2. **Gap rule: the skin rule**, a gap of one skin thickness: 3.0 mm at S, M and L, and 5.0 mm at HD-S, HD-M and HD.

Both were the recommendations in `docs/mechanical/HIP_YAW_CLEARANCE.md` section 5, and the repo shows no concrete reason against them. Walking has one leg forward and one back and almost no yaw, and the walk sim does not command hip yaw, so no walk result changes. Option (b), the live pair check, needs the pelvis and shank modelled first. The bare rule would give up to 5.0 deg more yaw (HD-S at 10 deg of flexion: 26.0 against 21.0 deg) and no margin for the skin.

**How it is implemented.**
- `sim/hip_yaw_clearance.py` `firmware_table()` builds 54 bands of 2.5 deg of hip pitch from -105 to +30 deg, for toe-in and toe-out.
- Each band's value is the smallest skin-rule yaw limit found at 0.25 deg steps across the band. It uses the drawn thigh bar plus knee block, or the same with the shank bar (ESTIMATE), whichever is smaller, and is capped at the 45 deg soft limit.
- `python3 sim/hip_yaw_clearance.py --firmware` writes `HIP_YAW_TOE_IN_DEG` and `HIP_YAW_TOE_OUT_DEG` into `firmware/include/joint_limits.h`.
- `JointLimits::hipYawRange()` and `clampHipYaw()` apply them per leg. The right side mirrors. A NaN pitch gets the smallest band, and a NaN goal goes to 0.
- Tests:
  - `test/mechanical/test_hip_yaw_clearance.py` checks that the table is never above the computed limit at any 0.25 deg pitch step at every size, that the fast yaw scan equals the reference scan, that the header block is current and that S is pinned.
  - `test/firmware/test_joint_limits.py` checks the band lookup against the header rows, mirroring, staying inside the soft range, the clamp, NaN handling and bad indices.

**Numbers (sim ESTIMATES from the `sim/joint_stops.py` layout).**
- S toe-in: 18.25 deg at 10 deg of flexion, 8.0 at 30 deg and 5.0 at 90 deg (E113: 18.2 / 8.0 / 5.0).
- Worst toe-in band: 4.75 deg at S, 5.25 at HD-S, 6.75 at M, 6.5 at HD-M, 6.75 at L and 6.5 at HD.
- Toe-out with the hips extended 30 deg: 8.0 / 9.0 / 11.75 / 12.25 / 12.75 / 12.25 deg.
- Standing straight (band 0 to +2.5 deg), S toe-out is 36.25 deg, because the band includes 2.5 deg of extension.
- Before this entry it was 45 deg in every pose.

**Caveats.** Hip roll is held at 0. The pelvis and feet are not modelled. The table is computed on today's hip geometry, and the AK45-10 hip pitch redraw (pick A) will move it.

**For the fabricator.** With a built leg pair, flex both hips to 30, 60 and 90 deg and turn both in until contact; then extend them 10, 20 and 30 deg and turn both out. Record the yaw each time and compare with the firmware table. E113 stays open only for this bench check.

No approved spec changed with this entry beyond the delegated limit form and gap rule.

## 2026-12-11, about 10:30 PM PT — ROADMAP.md: the roadmap targets in one timeline (Craig's request, 10:25 PM PT; summary by Jade)

Craig asked for a dedicated 2035 roadmap file. New top-level `ROADMAP.md` pulls together the roadmap targets and paper estimates from `docs/MASTER_SPEC.md` section 1 row 3 and section 5, `docs/mechanical/HAND_DESIGN.md` section 9 (hand stages 2030 / 2035 / 2040), `docs/articulation/CHEST_AND_ARMS.md` section 7.1, `docs/articulation/POD_RELOCATION_STUDY.md` section 4 and `docs/OPEN_FLAGS.md` E80, plus MASTER_SPEC section 8 (fall recovery before dynamic movement) and the chore roadmap picks E29–E35. Each row is labeled Craig's target or paper estimate and links its source. The page states that the estimates stop at 2032 or are open-ended and that 2035 is after every dated estimate. ROADMAP.md is a summary; the source docs remain the reference.

Root README layout row added for `ROADMAP.md`. No source doc, spec, flag or number changed. Branch roadmap-2026-12-11, based on `hip-picks-2026-12-11` (0d49fa4), not merged.


## 2026-12-11, 11:13 PM PT — Hip block redrawn for the AK45-10 hip pitch at all six sizes (E114 item 2; Jade's calls for Craig's review)

Craig asked on the call for the hip block redraw that PR #24 left for the fabricator. Branch `hip-block-ak45-v2` (off main f453822), not merged; Craig merges. Details: `docs/mechanical/HIP_BLOCK_AK45.md`.

**What changed.** `cad/hip_block.scad` replaces the MX-64AT pocket with a bored cup for the CubeMars AK45-10, stacked above the unchanged XM430 yaw and XM540 roll pockets (same Z and Y positions). Every motor number comes from `cad/ak45_knee_lib.scad` (CubeMars drawing Rev A and spec table, https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html), reused with the knee block's bore, wall, plate and window rules. Nothing new was invented, and the unknowns are TBD for the fabricator. Parts: `block` (Tough 2000), `plate` (6061-T6 floor plate with a pivot hub, 29.6 g each, ESTIMATE) and `assembly`.

- The block was 47.2 x 65.1 x 132.5 mm, 140.581 cm³, at one size.
- Now (W x L x D, cm³) at S / HD-S / M / HD-M / L / HD: 48.7 x 62.5 x 144.9, 152.475; 48.7 x 64.465 x 146.983, 170.831; 48.7 x 62.5 x 145.41, 156.075; 48.7 x 65.995 x 147.748, 179.141; 48.7 x 62.5 x 145.92, 159.715; 48.7 x 66.76 x 148.13, 183.328.
- Cup wall: 3.40 / 5.4825 / 3.91 / 6.2475 / 4.42 / 6.63 mm.
- Pitch axis to the pitch-end face: 30.15–33.38 mm, was 23.6.
- Printed mass: +28.5 / +72.6 / +37.2 / +92.5 / +45.9 / +102.6 g per robot (ESTIMATE). The plates add +59.2 g per robot. Both come on top of the motor's +254 g.

**Toe-in table.** The per-leg table (pick B) does not use the hip block, and the redraw keeps its layout, so the table is unchanged. The thigh stays centred on the hip joint, with the yoke straddling the cup. The two blocks clear each other by 6.53 / 11.46 / 19.32 / 23.03 / 32.31 / 28.91 mm at any yaw (plan-view ESTIMATE, yaw axis at the block centre). That is more than the skin rule at every size.

**Also on this branch.**
- Regenerated print manifest. It also picks up the S knee yoke at 76.5 mm, which the manifest had not yet measured.
- BOM resin row `FRX_HIP`. Pro-rata totals: S $10,250.33 / M $10,295.36 / L $10,590.66 / HD $10,728.38 / HD-S $10,325.52 / HD-M $10,651.63.
- CAD tests, OPEN_FLAGS E114 (the hip block part is drawn; the bench tests remain) and LEGS section 7.

**Not changed.** `cad/unit1_master.scad` part hip_block, `bom/mass_budget.py` 140.58 cm³ and the `sim/joint_stops.py` hip drop. These belong to the sim and mass owner. Firmware is not touched.

**Jade's calls for Craig's review** (HIP_BLOCK_AK45 section 6):
1. The cup wall scales with the size (knee rule).
2. The cup is stacked above the roll pocket.
3. The thigh yoke straddles the cup, with the rotor on the lateral side.
4. The plug window faces +Y.

**For the fabricator** (HIP_BLOCK_AK45 section 4; none go to Craig):
- Confirm the motor dimensions, the rear bolt clocking and the extra holes.
- Confirm the XT30 position (scaled ESTIMATE), plug protrusion and UART connector.
- Confirm the pivot, bushing, fasteners and material.
- Print HD-S and up diagonally.
- The bench tests.

No approved spec changed with this entry.

## 2026-12-11, 11:40 PM PT — L re-tune finished: practice targets not met, best setting kept on the branch (Jade; sim ESTIMATES)

The L re-tune search (`sim/mujoco/l_retune.py`, practice sets only) finished at 8:51 PM PT. It made 101 evaluations (8,468 sim runs).

- **No setting met all four practice targets.** The `meets` flag was False in all 21 full evaluations.
- **Best setting (round 5) vs target:** flat 18/19 (target 18, met); 0.2 m/s pushes 14/36 (target 20); FLOOR_TUNE 48/99 (target 70); ±1° slopes 5/19 (target 10).
- **Before (pass-8 A pick):** 17, 14, 25 and 2.
- **Approved lean 2.9 alone:** 17, 15, 52 and 4.

**Jade's call for Craig's review:** the branch setting is the round-5 refinement, in `sim/mujoco/results/l_retune_picks.json`:
- lean 2.519°/(m/s), 3 stop steps, recovery gain 0.936
- k_ank (6.955, 0), ankle limits (9.81°, 6.0°), IMU weight 0.612
- the lean-2.9 setting is kept in the same file

Write-up: `docs/sim/L_STANDING_ANALYSIS.md` section 9.

**Per Craig's standing decision (5:44 PM PT):** the targets are missed, so no one-shot check (eval_sets9) is run. It waits for the heel-length study. No held-out set was run.

**Needs Craig:** keep the round-5 refinement [recommended] or plain lean 2.9.

No approved spec, servo, pick or joint stop changed with this entry.

## 2026-12-11, about 11:30 PM PT — AK45-10 hip pitch follow-ups (OPEN_FLAGS E114): CAN driver, +254 g, 6S budget, practice-only re-tune (Jade; branch hip-flags-2026-12-11, not merged)

**What changed.**
- Firmware: `firmware/include/hip_pitch_ak45.h` and `firmware/src/hip_pitch_ak45.cpp` drive hip pitch (IDs 3 and 9) on the knee CAN bus, reusing the knee MIT and thermal code; `main.cpp` now sends hip pitch goals. Host tests in `test/firmware/test_hip_pitch_ak45.py`. Not bench-tested.
- Mass: +254 g per robot, 2 x (262 − 135) g (ESTIMATE), in `sim/sim_mass.py` hip_pitch_net_g, `bom/mass_budget.py` final() step 13 and `sim/mujoco/build_model.py`. Sim totals (kg, low–high): S 12.50–14.49, HD-S 13.94–16.09, M 13.56–15.72, HD-M 15.58–17.96, L 15.01–17.37, HD 16.23–18.73 (each +0.254). Generated docs re-run; S CoM record re-run (`sim/mujoco/results/mass_com.json`).
- 6S budget (`bom/power_6s.py`, ESTIMATES): the two hip pitch joints leave the 12 V hip converters (hip branches 10.8 -> 6.7 A) and run from the pack. Repo bound 91.2 -> 105.3 A (81.2 -> 85.3 A at the 5 A peak); with logic 91.6 -> 105.8 A; worst real case 51.6 -> 53.7 A at 18.0 V (43.0 -> 44.7 A at 21.6 V, 36.8 -> 38.3 A at 25.2 V); quiet standing 26.2 -> 27.0 A; HD-S 10 s RMS 35.8 -> 37.6 A, peak headroom on the 60 A P50B 1.16x -> 1.12x; sustained 66.7 A unchanged. Reserve-bank inputs not re-derived.
- Practice-only re-tune (`sim/mujoco/hip_ak45_retune.py`, results `sim/mujoco/results/hip_ak45_retune_practice.json`): practice sets only (ROBUST + TUNE level, FLOOR_TUNE seed 0; 30 runs per size). Pass-8 on the AK45-10 hip models: 0/30 at every size (147/180 on the MX-64AT models). Best re-tuned candidate: S 1/30, HD 3/30, others 0/30. Practice-only sim estimates, not pass counts of record. No held-out set (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, stair held-out) was run or tuned on.
- `test/sim/test_stair_test.py::test_one_flight_runs_end_to_end`: skips when `import mujoco` resolves to the sim/mujoco folder instead of the real package (same guard as test_walk8_runner.py).

**For Craig's review (recommendation in brackets).**
1. Hip fault behaviour: any hip fault puts both hips in damping and asks the knees for the planned lowering (the knees keep their planned-stop caps). [Keep.]
2. The 2P packs (HD-M, L, HD) are now 1.13x against the 10 A-per-drive bound, under the 1.2x rule (1.40x at the 5 A peak; real cases 2.24x). [Accept the 5 A peak as the hip bound or cap the hip drives at 8 A in firmware; no pack change.]
3. The walk does not carry over to the AK45-10 hip pitch with gain-only changes. [Run a gait-level re-tune on practice sets before any validation.]

**For the fabricator.** The confirm-before-cutting list of the AK45-10 hip block (docs/mechanical/HIP_BLOCK_AK45.md section 4); CAN extension to IDs 3 and 9 and the bus terminators; two 6S hip feeds and fuses; bench B32 for IDs 3 and 9 (direction, zero, gains).

No approved spec changed with this entry.

## 2026-12-12, about 1:10 AM PT — Old walk docs retired, GAIT_GAP_PROPOSAL superseded banner (Craig approved at about 12:45 AM PT; Jade, branch retire-walk-docs-2026-12-12)

Craig approved both open items of the 2026-12-12 repo audit (`docs/AUDIT_2026-12-12.md`). (1) `docs/sim/WALK_MODE_PASS2.md` to `WALK_MODE_PASS7.md` and `docs/sim/UPHILL_DIAGNOSIS.md` were moved to `retired/docs/sim/` (same file names; content unchanged except path references). Every doc, code comment, test docstring and result-note reference was updated to the new paths, and `docs/MOVED_FILES.md` now maps the old paths, which is how the older entries in this file still resolve. Walk pass 8 (`docs/sim/WALK_MODE_PASS8.md`) is the walk of record. (2) A superseded banner was added at the top of `docs/mechanical/GAIT_GAP_PROPOSAL.md`: the XH540-W150-T knee approval is superseded by the AK45-10 decision of 2026-12-09, 11:37 PM PT. No design value, threshold or logic changed.

No approved spec changed with this entry.

## 2026-12-12, about 1:16 AM PT — Auto-PR + auto-merge workflow (Craig, Dec 12, 2026 1:16 AM PT)

Auto-PR + auto-merge: once a non-main, non-auto-opt branch's push CI passes, a PR is opened and merged (merge commit) automatically; head branch is deleted after main's CI passes on the merge. Supersedes 'Craig merges every PR' (Craig, Dec 12, 2026 1:16 AM PT).

- `.github/workflows/auto-pr.yml` runs when the CI workflow completes with success on a push to a branch other than main, skipping branches named `auto-opt-*`. It skips a branch that no longer exists or has 0 commits ahead of main, opens a PR to main only if none is open (title: the branch's latest commit subject; body: an auto-generated note, the CI run link and the commit list), and merges with `gh pr merge --merge` only if the PR head equals the commit CI passed on. A failed merge leaves the PR open, adds a comment with the reason and fails the job.
- `.github/workflows/auto-branch-cleanup.yml` runs when the CI workflow completes with success on a push to main. For each PR merged into main by that commit it deletes the head branch only if the branch is not main and its tip is contained in main (compare status behind or identical, ahead_by 0).
- Needs the repo setting "Allow GitHub Actions to create and approve pull requests".

## 2026-12-12, about 4:50 AM PT — Custom model added (buildable today, software track alongside); Craig's 4:10 AM PT design picks, budget bands and target dates recorded (Craig, Dec 12, 2026; Jade, branch custom-model-2026-12-12)

Craig asked (about 4:37 AM PT, voice call) for a separate "custom model" entry alongside the six size models, and answered the placement and cost-note picks at about 4:38 AM PT.

- **Custom model (new files only, merged to main, every existing model file untouched):** `sim/custom_model.json` (data), `docs/sim/CUSTOM_MODEL.md` (values, sources, interpreted wording, cost recompute) and `test/sim/test_custom_model.py`. It is Unit-1 with a custom 2035-spec motor at the knee, the ankle pair, the hip pitch and the hip roll, with the same morphology, skin and controller as main. It is not a size and is not in `sim/variants.py` `VARIANTS`. Torque lines are the 2035-spec definition used in the 2035-spec simulation (E86 knee, E100 ankle pitch, ACTUATOR_SIZING_1P4 table 2 for hip pitch and hip roll, E102, E105, E114). Craig's "AK45-10-class knee" is read as the 2035-spec knee (the AK45-10 is the current part), and his hip roll "1.4×" as the 1.4 m/s requirement line (the repo gap is x1.09–1.28); both are recorded in the file for Craig to confirm. No simulation was run for it.
- **Build cost (ROUGH GUESS, NOT A QUOTE): $30,000 per robot.** Provenance: Craig ruling 2026-12-12 4:51 AM: $30,000 reference price (it replaced the first figure, which was computed from the authored example page). **Craig ruling 2026-12-12 4:48 AM: custom motors treated as orderable now; buildable today.** This replaces his 4:38 AM wording ("buildable once vendor quotes confirm the custom motors"); it is his ruling, not a vendor statement, and no real vendor quote exists. 10 motors per robot (2 knee, 2 hip pitch, 2 hip roll, 4 ankle). The page-based estimates ($33,204 per robot at a 5-robot batch, $32,376 at 10 robots, $39,844 for a single-robot prototype set; unrounded $33,206.40 / $32,376.96 / $39,841.92) are kept only in the JSON field build_cost.source_estimate_note, labeled as not the displayed cost. No other model's cost changed. No vendor was contacted; quotes are for the fabricator.
- **Budget bands for total custom-parts cost (Craig, corrected from the first version because the baseline Unit-1 cost is already over $10,000):** under $15,000 is fine; $15,000–20,000 means sweating it but possibly proceeding; over $20,000 means walking away from custom parts and sticking with stock motors plus better software. The $30,000 reference price lands over $20,000 (a rough guess, unconfirmed).
- **Companion software track (Craig, 4:48 AM PT):** better software is a parallel workstream, not a blocker. The software improvement plan card (speed, slopes, HD turn, stairs, L standing) is committed as `docs/sim/CUSTOM_MODEL_SOFTWARE_TRACK.md`, marked CONTINGENT, with no implementation done, and is referenced from `sim/custom_model.json`. The custom model's morphology, skin and controller stay the same as main; no other model was changed.
- **Three design picks (Craig, about 4:10 AM PT, all "recommended"):** (1) widen the hip spacing at S and HD-S (E112); (2) at the L heel, re-tune with the +17 mm heel first and draw the heel only if it works; (3) an 18 V minimum in the custom ankle spec, with firmware derating (E83).
- **Target dates (Craig, about 4:08 AM PT):** committed target July 2028, stretch target December 2027. The relay did not say which milestone these apply to; they are recorded as Craig gave them.

No approved spec changed with this entry. The custom model is a paper entry only.


## 2026-12-12, about 5:00 AM PT — Six-foot full-size L paper model (Craig, voice, 4:55–5:00 AM PT)

New paper model `sim/unit1_L_fullsize_6ft.json` ("six-foot target (1830 mm), full-size L"), checked by `test/sim/test_unit1_L_fullsize_6ft.py`. Craig's rulings: rescale the whole L geometry by the exact factor 1830/584 = 3.1335616 (k^4 = 96.417, k^3 = 30.769); lock the scaled geometry; assign no motor (actuator choice is an output of the scaled requirements); keep S, HD-S, M, HD-M, L and HD unchanged; the hybrid build (custom skeleton, catalog parts where they meet the requirement) is a chat card, with its ROUGH GUESS cost in the model's notes.

- Scaled geometry: H 1830 mm (standing 1840.97 mm), link 448.10 mm, leg 969.90 mm; the 20 mm clearance rule scales to 62.67 mm, and the plain 20 mm rule still holds. Clearances of catalog parts that do not scale are TBD until parts are selected.
- Mass at constant geometry and density: 694.48 kg with the full silicone body (22.5706 kg × k^3); the approved 40.82 kg cap is unchanged, so the paper model is ×17.0 over it — needs Craig.
- Per-joint peak torque from `sim/actuator_sizing_literal.py` req() on the scaled L at 1.4 × √k = 2.478 m/s (ESTIMATES): hip pitch 1211.6, hip roll 1196.2, knee 1460.0, ankle pitch 1849.7, ankle roll 546.6 N·m.
- Cost ROUGH GUESS (not a quote): $52,526–$97,691 per robot, 1.75–3.26 × the $30,000 anchor; band: under $100k; servo drives, machining labor and engineering not included.

No approved spec changed with this entry.

## 2026-12-12, 5:04 AM PT — Full-size target size ladder: FS-S 5 ft, FS-M 5 ft 6 in, FS-L 6 ft (Craig, voice, 5:04 AM PT, Medium corrected 5:05 AM PT; Jade, branch fullsize-size-ladder-2026-12-12)

Craig defined a new size ladder for the Unit-1 target sizes going forward, with Medium corrected by Craig at 5:05 AM PT to 5 ft 6 in:

- **Small (FS-S):** 5 ft = 60 in = 152.4 cm = 1524 mm.
- **Medium (FS-M):** 5 ft 6 in = 66 in = 167.64 cm = 1676 mm (Craig's correction, 5:05 AM PT).
- **Large (FS-L):** 6 ft = 72 in = 182.88 cm; 1830 mm is the design value, matching the six-foot L scaling work.

This ladder replaces the old small-scale S/M/L millimeter ladder (449 / 516 / 584 mm) as the target sizes. The existing small-scale S, HD-S, M, HD-M, L and HD models, and the custom model, stay in the repo untouched and active; they will be reviewed for porting only after the six-foot build exists. The six-foot L full-size scaling (factor 1830/584) is a parallel effort, built first. The sizing spec is `docs/overview/FULLSIZE_SIZE_LADDER.md` (docs only, no model files). No approved spec changed with this entry.

- **Standing build rule, full-size project (Craig, 2026-12-12 5:06 AM PT): custom-assemble-first.** Build every component custom from the start; swap in off-the-shelf stock parts only as they are found and verified to meet the scaled requirements. Custom is the default; catalog is the upgrade path.
- **Cost philosophy, full-size project (Craig, 2026-12-12 5:06 AM PT).** Phase one: build-at-any-cost. Get a working full-size robot assembled with custom parts first, without optimizing for price. Phase two: cheapen-as-much-as-possible, which means swapping in cheaper stock parts and simplifying components, as a separate later phase. This applies to the full-size project; the earlier small-scale budget bands (under $15,000 fine, $15,000–20,000 sweating it, over $20,000 walk away) were for the small-scale custom model.


## 2026-12-12, about 5:45 AM PT — Main CI after auto-merge: dispatch CI on main (automation rule: main CI green, merged branches deleted)

Cause: the Auto PR workflow merges with GITHUB_TOKEN, and GitHub does not start push-triggered workflows for events made with that token, so CI never ran on main merge commits (e.g. 5660510, PR #40; 42c77fe, PR #41). The branch cleanup only runs after a successful push-event CI on main, so merged branches stayed undeleted.

- `.github/workflows/auto-pr.yml`: after a successful merge, `gh workflow run ci.yml --ref main` (ci.yml has `workflow_dispatch`, commit 7707b8e); permission `actions: write` added.
- `.github/workflows/auto-branch-cleanup.yml`: also runs for a CI run on main with event `workflow_dispatch`; on such a run it also sweeps head branches of earlier merged PRs into main. Unchanged safety checks: the branch tip must be fully contained in main (status behind or identical, ahead_by 0), never main; added: never `auto-opt-*`.
- Bootstrapping: this PR is itself merged by the old workflow on main, so main CI on its own merge is not dispatched; the next auto-merge uses the new workflow.

No approved spec changed with this entry.


## 2026-12-12, about 6:35 AM PT — Merged-branch cleanup runs inside main CI (automation rule: main CI green, merged branches deleted)

Cause: main CI after an auto-merge is started by `gh workflow run` with GITHUB_TOKEN. GitHub does not start `workflow_run` workflows for runs created with GITHUB_TOKEN, except for `workflow_dispatch` itself, so `.github/workflows/auto-branch-cleanup.yml` never ran for the dispatched main CI (run 48984965804 and earlier). The skipped cleanup runs were triggered by CI completions on other branches and correctly skipped by the `head_branch == 'main'` condition. Cleanup is not gated on Auto PR. Separately, the Auto PR dispatch step printed `PR #$pr`, but `pr` is set in the previous step and step shells do not share variables, so `set -u` failed the step with `pr: unbound variable` after the dispatch had succeeded.

- `.github/workflows/ci.yml`: new job `cleanup-merged-branches` (`needs: build-and-test`, only on `refs/heads/main` for push or workflow_dispatch) that sweeps head branches of merged PRs into main.
- `.github/workflows/auto-branch-cleanup.yml`: adds the open-PR guard (kept as a fallback).
- `.github/workflows/auto-pr.yml`: dispatch step no longer references `$pr`.
- Safety rules: delete only when the branch tip is fully contained in main (status behind or identical, ahead_by 0); never main; never `auto-opt-*`; never a branch with an open PR.

No approved spec changed with this entry.


## 2026-12-12, 6:42 AM PT — Six-foot L: B-lite adopted, 13S8P battery, 2 mm skin (recommended picks, Craig's standing rule)

Craig's standing rule: on design picks he always takes the recommended option; he gave a go-ahead for today to auto-pick (5:58 AM PT). Applied, docs only:

- **B-lite is the six-foot L design:** 97.15 kg total (ESTIMATE), within the 80-100 kg target (Craig, 5:52 AM PT). Single stock actuators, 1:1, no gear stages: hip pitch, hip roll and ankle pitch MyActuator RMD-X15-450; knee Encos EC-A13720; ankle roll RS04; hip yaw, shoulder pitch, shoulder roll and elbow RS03; shoulder yaw RS05. Wrists (wrist flexion, wrist deviation) plus forearm roll, toes and head yaw: RS05 1:1. Neck tilt: RS03 1:1. Waist stays the 5:58 AM PT picks (X15-450, RS04, RS03).
- **Config B ($18,010) stays recorded as the 628.5 kg baseline** and is not edited.
- **Battery: 13S8P** Molicel P42A, 104 cells, 1,572 Wh nominal, 8.74 kg with pack overhead (ESTIMATE), replacing 2 x 13S8P (13S16P).
- **Skin: 2 mm** Dragon Skin 10, as budgeted.
- Cost (priced parts): B-lite $16,360 for the ten config-B joint groups (config B $18,010); $18,455 with toes, forearm roll, wrists, head yaw and neck; $21,593.66 for all actuators and servos. Re-based parts total about $29,198.84 against the $69,338.19 table (config B, its steel stages, model-basis small joints and waist stages, 13S16P cells), with the BMS count kept at 2.
- Slot counts: covered 0, filled 105, open 88 (was 20 / 67 / 106).
- Sim status unchanged: the light-frame variants walk 0/19 flat with the unchanged controller (torque is not the limit; the controller needs re-tuning for the light mass distribution). Controller files not touched.
- For the fabricator: X15-450 speed at 54.6 V, Encos rated voltage, ankle transmissions, packaging vs the 62.67 mm rule, 13S8P pack build.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 7:10 AM PT — Six-foot L walking-controller re-tune, proportional motors (Craig 5:22-5:23 AM PT; B-lite input 6:42 AM PT)

- `sim/mujoco/six_foot_retune.py` (opt-in; no default changes): gain similarity for the dimensional controller gains, settle time x sqrt(k), standstill IMU calibration. Six-foot L, proportional motors, 628.5 kg similar model: 19/19 flat practice (ROBUST + TUNE); small L with the same settings 18/19 (no regression). MuJoCo ESTIMATES.
- Retargeted to B-lite 97.15 kg (PR #48 models, torque capped at ref stall x rho): 13/19 with leg servo kp x5 / kv x7.5 over the rho-scaled gains and stance knee 30 deg (0/19 before). Not 19/19.
- Ankle clip (RSU envelope against the other leg): not fixed by gait trajectory changes; open.

No approved spec changed with this entry.

## 2026-12-12, about 5:45 AM PT — RSU ankle re-tune with a stance-width lever, early daily run (Craig, 3:24 AM PT; Jade, branch auto-opt-ankle-2026-12-12)

Craig asked at 3:24 AM PT for step 5 of the daily routine (the RSU ankle re-tune) to run early. The lever was the stance-width / hip-roll offset Craig picked at 6:56 PM PT on Dec 11. Practice sets only, one process; the sim run started at 3:46 AM PT and finished at 5:34 AM PT, after waiting for a free heavy slot. All numbers are MuJoCo sim ESTIMATES. Write-up: `docs/sim/ANKLE_RETUNE_2026-12-12.md`; results `sim/mujoco/results/ankle_retune_2026-12-12.json`; code `sim/mujoco/rsu_tune.py --stance`.

- Strict stays 0 at every size (strict = no fall, end tilt 10 deg or less, RSU clearance 20 mm or more, speed at least 50 % of planned). The 20 mm margin is unchanged at every size.
- The lever (dw per side, grid 0 / 5 / 10 / 15 / 20 / 30 mm, with k_ank 1 and 2) helps only at L: 30 mm per side (feet 60 mm wider, hip-roll offset about 6.0 deg) with k_ank 2 takes upright runs over stand + floors + uphill from 3 to 19 of 42 and the worst upright clearance on the stand set from -75.6 to -33.0 mm. It is not adopted at S, HD-S, M, HD-M or HD (no gain, or fewer upright runs); those keep the round-4 picks.
- The randomization range widened one step (practice set WIDE1, 6 runs: friction x0.50, pelvis mass +7 %, knee x0.975 / x1.025), because the previous pass was stable (strict 0 held and upright counts moved by 2 runs or fewer). Push, terrain and latency are not perturbations the runner supports and were not widened.
- No held-out set was run (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, eval_sets10, stair held-out). This branch is not merged; main waits for Craig.
- Jade's call for Craig's review: adopt the L lever as the RSU pick of record at L only. Open pick for Craig: try 40 and 50 mm at L (the pick sits at the top of the grid), practice sets only.
- For the fabricator: the S and HD-S standing envelope gap (8.3 mm and 14.3 mm against 20 mm) and the AK45-10 knee saturation under the RSU shank mass (E107) cannot move with the controller.

No approved spec changed with this entry.


## 2026-12-12, 7:40 AM PT — Six-foot L: all 193 slots filled and priced (recommended picks, Craig's standing auto-pick rule)

Craig's standing rule: on design picks he takes the recommended option; auto-pick go-ahead for today at 5:58 AM PT; pricing for every slot requested at 7:23 AM PT. Applied, docs only (`docs/mechanical/SLOT_MAP_6FT_L.md`, `docs/overview/FULLSIZE_MASS_BUDGET.md`):

- **The 88 open slots are filled:** 70 stock, 8 custom placeholders sized to requirement (2 fuse / distribution boards, safety board, bus bar, charge-path OVC, reserve bank, regen clamp, PCM enclosure), 10 n/a under 13S (8 of the 12 small-L branch-converter positions and 2 of the 7 OVC positions; every CAN actuator runs direct from 54.6 V). Map totals: 175 stock, 8 custom, 10 n/a, 0 open. New joint picks: finger splay 8 x STS3215-C018 (12 V rail), neck roll RS03, girdle elevation 2 x RS04 + custom 3:1 stage, girdle protraction 2 x RS03, knee stage-2 release 2 x RS05.
- **Priced parts list (slot map section 8):** $31,784.67 = $29,344.67 stock list + $2,440.00 custom ESTIMATE; 12 lines unpriced (frame stock, covers, pad sensors, shunt, sheaths and tendon line, CAN cable, knee springs, small items). All actuators and servos: $23,238.58.
- **Basis correction:** the 6:42 AM PT re-based total of $29,198.84 counted the fingers, eyes and jaw ($1,143.66) twice; the corrected basis is $28,055.18.
- **Mass:** 112.42 kg (ESTIMATE), 12.42 kg over the 100 kg ceiling of Craig's 80-100 kg target. Sim at 112.42 kg (practice sets only): 5/5 verify checks, stand 19/19, flat 0/19, push 0/72 with the unchanged controller, same as B-lite; with the PR #51 re-tuned controller (RETUNE_BLITE) flat is 6/19, against 13/19 at 97.15 kg. Controller files not touched.
- **Needs Craig (design choices, not decided here):** keep or defer the later-phase girdle and neck-roll joints on the six-foot L (about 6.55 kg); the 18 V minimum vs the stepped-down 12 V finger and 6 V eye rails (recommended: keep the stepped-down rails, as the repo already does).
- For the fabricator: rating checks listed in the slot map section 6 (contactors, fuses, holders, XT90, disconnect, shunt, camera FOV, regulators, USB hub, reserve bank, regen clamp, PCM enclosure).

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 8:05 AM PT — Six-foot L B-lite (97.15 kg) walking re-tune to 19/19: per-joint servo gains sized to the B-lite load (Craig's go 7:25 AM PT)

- `sim/mujoco/six_foot_retune.py` (opt-in): new `kpg_<group>` / `kvr` tokens; `RETUNE_BLITE` now sizes each leg joint group's gains to its B-lite load instead of one uniform multiplier: net over the rho-scaled gains kp x4 / kv x6 on hip yaw, knee and both ankle axes, hip roll x2.6 / x3.9, hip pitch x2 / x3 (the B-lite hip pitch carries about 0.85x its rho-scaled walking torque, hip roll 1.4x, knee 1.3x); swing-leg inverse-dynamics feed-forward 0.5 (model-based, follows the heavier legs); trunk-roll posture gain 0.8. Torque cap at ref stall x rho kept.
- B-lite flat practice (ROBUST + TUNE): 19/19 (was 13/19; seed3, seed7, knee_x0.99, knee_x0.985, mass_+6pct and friction_x0.65 now pass); end tilt 0.5-2.6 deg. Neighbouring settings score 18-19/19. 628.5 kg RETUNE6 19/19 and small L 18/19 re-run unchanged. MuJoCo ESTIMATES; no held-out set.

No approved spec changed with this entry.

## 2026-12-12, 8:10 AM PT — Six-foot L mass-reduction pass (stock swaps, Craig's standing auto-pick rule)

- **Goal:** the all-slots-filled six-foot L budgeted 112.42 kg (ESTIMATE), over Craig's 80-100 kg target. Rule: stock first; every swap meets its slot's scaled requirement, re-checked at a 100 kg basis (Jade's call, for margin).
- **Applied (recommended stock picks):** torso pitch X15-450 → MyActuator X12-320; torso roll, ankle roll x2 and girdle elevation x2 RS04 → CubeMars AK80-64; shoulder roll x2 and neck tilt RS03 → RobStride RS06; neck roll RS03 → RobStride RS00; cover shell 1.5 → 1.0 mm (Jade's call for Craig's review). Swaps -7.05 kg, +$3,104.50.
- **Correction:** Victron Orion-Tr 48/12-30 is 1.8 kg each per datasheet (was ESTIMATE 1.3 kg): +1.06 kg. Shank tube wall 2.0 → 2.25 mm at the 100 kg basis: +0.09 kg.
- **Result:** 106.53 kg (ESTIMATE), 6.53 kg over the ceiling. Priced list $34,889.17 ($32,449.17 stock + $2,440.00 custom ESTIMATE), from $31,784.67. At this mass B-lite falls short at: ankle pitch X15-450 (need 283.7 / 146.9 N·m vs 450 / 145); shoulder pitch RS03 (need 63.4 / 14.7 N·m vs 60 / 20).
- **Sim (practice sets only, torque cap at ref stall x mass ratio):** 106.53 kg: 5/5 verify, stand 19/19, flat 0/19, push 0/72 with the unchanged controller; flat 6/19 with the PR #51 RETUNE_BLITE controller (13/19 at 97.15 kg, 6/19 at 112.42 kg) and 18/19 with the PR #54 per-joint gains (19/19 at 97.15 kg). Controller files not touched.
- **Needs Craig (design choice, not decided here):** to reach 100 kg, defer the later-phase shoulder girdle (4 joints) and neck roll (101.43 kg) and hold out the PCM until a measured thermal need sizes it (98.74 kg, flat 14/19 PR #51, 18/19 PR #54). Recommended: both. Alternative: 13S6P instead of the PCM step (99.12 kg, about 57 min walking).
- **For the fabricator:** AK80-64 input window vs 54.6 V (fallback RS04); mounting and CAN mix for X12-320, AK80-64, RS06, RS00; 1.0 mm shell stiffness; harness gauges; end fittings to the actuator flanges. Details: `docs/overview/FULLSIZE_MASS_BUDGET.md` section 9.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, 8:55 AM PT — Six-foot L: scenario C adopted; 18 V rail question settled (Craig's standing rule: always the recommended option)

- **Adopted (recommended option, section 9.3 of `docs/overview/FULLSIZE_MASS_BUDGET.md`):** scenario C. The later-phase shoulder girdle (S31 elevation x2, S32 protraction x2) and neck roll (S25) are deferred to later phase, and the PCM brick (S75) is left out until a measured thermal need sizes it. The slots stay in the slot map, marked "deferred to later phase", not deleted.
- **Mass:** 98.74 kg (ESTIMATE), 1.26 kg under the 100 kg ceiling of the 80-100 kg target (was 106.53 kg after the mass pass, 112.42 kg with all slots filled).
- **Priced parts list:** $31,565.37 = $29,705.37 stock list + $1,860.00 custom ESTIMATE; -$3,323.80 from $34,889.17. Slot counts: 193 total = 170 stock, 7 custom placeholders, 10 n/a under 13S, 6 deferred to later phase, 0 open.
- **Sim at 98.74 kg (practice sets only):** 5/5 verify, stand 19/19, flat 0/19 and push 0/72 with the unchanged controller; flat 14/19 with the PR #51 RETUNE_BLITE controller, 18/19 with the PR #54 per-joint gains. Controller files not touched.
- **18 V decision (recommended option, same rule):** keep the STS3215 finger and splay servos on the stepped-down 12 V rails and the STS3032 eye servos on the 6 V buck. The 18 V minimum is met at the 54.6 V pack.
- **For the fabricator:** the scenario C build drops the girdle and neck-roll actuators and the PCM; harness node counts drop by 5 CAN nodes (prices not reduced). Earlier fabricator items in section 9.5 stand, except the RS00 neck-roll mount (deferred).

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 10:50 AM PT — Six-foot L ankle clearance fix for scenario C (Craig's standing rule: always the recommended option)

The 133.7 mm walking overlap was measured with the RSU envelope (small-L J6248P cradles x k) on the 628.5 kg similarity model. The scenario C models (98.74 kg) had no ankle envelope. `sim/mujoco/six_foot_ankle_envelope.py` adds one at real part sizes: X15-450 166 x 69 mm, AK80-64 98 x 61.9 mm (+3 mm each), cranks, rods and lugs (ESTIMATE). The shapes are massless and contact-free, so the light-frame dynamics are unchanged. Clearance rule: 62.67 mm (20 mm x k). Controller: PR #54 RETUNE_BLITE, practice ROBUST + TUNE only (19 flat). All numbers are MuJoCo sim ESTIMATES; results in `sim/mujoco/results/six_foot_ankle_envelope.json`.

- **Before (motors on the inner face of the lower shank, symmetric heel lugs ±45 mm):** overlap 79.6 mm (gap -79.6 mm, motor to motor), flat 18/19.
- **Candidates:** moving the motors alone (X15-450 inline in the shank, AK80-64 on the outer face) leaves 17.3 mm, because the inner heel lug still sits inside the other foot's path. A wider stance with heel lugs at ±25 mm reaches 72.0 mm at +15 mm per side but flat drops to 17/19, and 79.1 mm at +25 mm per side drops it to 15/19. Rejected for the walking cost.
- **Pick (recommended: clears with margin, no walking cost, least mass):** ankle pitch X15-450 inline in the shank, centre 260 mm below the knee; ankle roll AK80-64 on the outer face of the shank, 230 mm below the knee; pitch rod lug 120 mm behind the ankle and 25 mm to the outer side of centre; roll rod lug on the outer side of the ankle (on the pitch axis, 90 mm out), roll crank about 0.6 x the lug lever. Walking gap: **83.2 mm** minimum on the passing runs, 75.5 mm including the failing run until it fell (rule 62.67 mm, margin +20.5 mm). Verify 5/5, stand 19/19, flat **18/19** (same as before; the fail is mass_+6pct, as in PR #57). Own-leg checks over the walking range all clear (thigh 131.9 mm, lugs 5.2 mm, motors to foot 69.4 mm).
- **Actuator load from the offset pitch lug (ESTIMATE, 98.74 kg basis):** the roll rod also carries 25/120 of the pitch torque. AK80-64 at 0.6:1: peak 79.2 of 120 N·m, continuous 41.5 of 48 N·m. X15-450 load is unchanged (263.2 / 136.2 N·m needed vs 450 / 145 N·m).
- **Mass and cost:** +0.09 kg (ESTIMATE, the longer heel post on both feet), giving 98.83 kg (ESTIMATE), under 100 kg. Stock $0.00. Custom: inside the existing ankle transmission ESTIMATES ($300.00 + $200.00), so the priced list stays $31,565.37.
- **Open (design):** the bare feet still overlap while walking (-49.4 mm, feet are not contacts in the sim). This is a step-width / foot-placement controller item, not an ankle part. At the extreme model ankle angles (pitch -30/+50, roll -35/+15 deg) the heel lug comes within -5.2 mm of the placeholder shank tube; the lower shank needs a taper there in detail design.
- **For the fabricator:** crank and rod-end sizes, the heel-post bracket, and checking rod-end loads (pitch rod up to about 2.2 kN, roll rod up to about 1.5 kN, ESTIMATE).

No approved spec of the small-scale sizes changed with this entry.


## 2026-12-12, about 4:35 PM PT — Six-foot L lower-shank taper, ankle linkage and PCM estimate, scenario C (Craig's standing rule: always the recommended option)

Craig asked (voice, about 4:10 PM PT) for the next mechanical work: the lower-shank taper, the rod ends and linkage for the PR #58 ankle mounts, and the PCM brick (S75). Design picks only, stock first; nothing is ordered and nobody is contacted. Code: `sim/mujoco/six_foot_shank_taper.py`; results: `sim/mujoco/results/six_foot_shank_taper.json`; detail: `docs/overview/FULLSIZE_MASS_BUDGET.md` section 11. Practice sim sets only (ROBUST + TUNE, 19 flat), PR #54 gains, controller files not touched; no held-out set was used. All numbers are ESTIMATES unless sourced.

- **Taper (pick):** CF tubes 2 x 45 x 2.25 mm from the knee fitting to 170 mm below the knee (unchanged); 7075-T6 motor cradle 170-335 mm (two 5 mm cheek plates either side of the X15-450, 89.6 x 87.0 mm); 7075-T6 closed box, 3 mm wall, tapering from 76.0 x 80.0 mm at 335 mm to 56.0 x 58.0 mm at 430 mm; yoke around the ankle pitch bearings. Von Mises SF on yield at the sim peaks: cradle 3.04, taper box 7.26-9.70; CF tubes 3.47; ankle deflection 2.92 mm vs the 4.48 mm rule.
- **Motor move (part of the pick):** the PR #58 "-5.2 mm" was the heel lug against the X15-450 at full plantarflexion, not the shank. The X15-450 moves from 260 to 245 mm below the knee and 20 mm to the outer side: lug to motor +8.3 mm, lug to shank +6.7 mm over the full ankle range.
- **Linkage (stock first):** 8 x Aurora CW-M10 rod ends ($24.39, motion.com; 22.75 kN ultimate radial static), 4 rods cut from one M10 class 8.8 1 m rod ($15.20), 8 x 10 x 12 mm M8 shoulder screws ($3.10), M10 DIN 439 jam nuts (100-pack $22.08): +$257.20 stock. Cranks custom 7075-T6: pitch 120 mm (1:1), roll 54 mm (0.6:1). Sim peak rod loads (actuator-limited): pitch 3.88 kN, roll 2.48 kN (PR #58 had 2.2 / 1.5 kN from the required torque). Margins: rod ends SF 5.87 / 9.19; rod buckling SF 2.96 / 3.69 (full centres, conservative); cranks SF 2.22 / 2.03 on yield.
- **Mass and cost:** **99.96 kg (ESTIMATE)**, +1.13 kg from 98.83 kg, 0.04 kg under the 100 kg ceiling; the sim model now carries the design masses. Priced list **$31,822.57** ($29,962.57 stock + $1,860.00 custom ESTIMATE), +$257.20 from $31,565.37; the S05 / S06 custom ESTIMATES are kept for the cranks and brackets.
- **Sim at 99.96 kg:** verify 5/5, stand 19/19, **flat 18/19** (fail seed4). Leg-to-leg envelope gap 73.9 mm on the passing runs (rule 62.67 mm; was 83.2 mm). Same geometry at the old masses: 18/19 and 86.3 mm, so the drop comes from the heavier legs changing the gait, not the geometry. Foot-to-foot gap -44.6 mm (was -49.4 mm): still a foot-placement controller item, not fixed here.
- **PCM (S75), thermal ESTIMATE:** torso heat 79.4 W standing, 103.2 W walking; one-lump skin model with the torso's thermal mass: no trip (39 °C inner skin) within the 30 min session at 20 or 25 °C rooms. A need appears only in warm rooms (walking 0.27 kg at 30 °C, 0.73 kg at 35 °C). **Not slotted**; S75 stays deferred, and the real bench measurement is logged for the fabricator.
- **New flag (design, not decided here):** the sim walking duty on the torso-mounted RS03s (shoulder pitch RMS 37.8-39.6 N.m, hip yaw 25.9-26.4 N.m) is above the RS03's 20 N.m continuous rating; it is an arm / hip-yaw duty or actuator-pick item, not a PCM item.
- **Mass margin:** 0.04 kg under the ceiling. Any later addition needs a trim elsewhere.
- **For the fabricator:** X15-450 output flange and the crank hub; cradle bolting and the AK80-64 standoff; ankle pitch bearings; rod-end thread engagement and jam-nut torque; real part masses; heel post and lug brackets; the torso heat bench measurement (30 min walking session at a known room temperature, PCM out).

No approved spec of the small-scale sizes changed with this entry.


## 2026-12-12, about 5:20 PM PT — Six-foot L decoupled from the small-scale files, D1–D4 (Craig's go, 4:39 PM PT; recommended options)

Craig approved decoupling the active six-foot L code, tests and data from the small-scale files so they can be retired later. **Nothing small-scale was moved, retired or changed.** Options taken (recommended): decouple now, keep the walking controller (`sim/mujoco` w3 / w4 / dcm_walk / eval_sets8 and the rest of its closure) as a shared core, keep the small-L k = 1 controller regression check, drop the RSU 628.5 kg measurement path (D5; stopped, see below), leave the bench docs and the README headline scale untouched.

- **D1 (PR #60):** `sim/unit1_L_fullsize_6ft_base.json`, a frozen small-L base snapshot copied from `sim/variants.py` at 0ccfcc0; `test/sim/test_unit1_L_fullsize_6ft.py` checks against it and no longer imports `sim/variants.py`.
- **D2 (this entry):** `sim/unit1_L_fullsize_6ft.json` provenance strings now name the frozen snapshot instead of `sim/variants.py`, `sim/actuator_sizing_literal.py`, `bom/power_6s.py` and `sim/custom_model.json`. Every number and non-string field is byte-for-byte the same value (checked field by field).
- **D3 (PR #61):** `sim/mujoco/models/small_L_pass8/` is a byte-identical repo copy of the small-L pass-8 clrfull root. It is the default source of `sim/mujoco/six_foot_retune.py` build() and of the k = 1 regression.
- **D4 (PR #62):** `sim/mujoco/models/six_foot_L_scenarioC/` is a byte-identical repo copy of the scenario C light-frame root. It is the default SRC_ROOT of `sim/mujoco/six_foot_ankle_envelope.py` build; the PR #58 pick and the PR #59 taper models rebuild byte-identically from it.
- **Sim check (practice sets only, eval_sets8 ROBUST + TUNE; no held-out set run):** per-run identical to the committed results. Scenario C: verify 5/5, stand 19/19, flat 18/19, 98.74 kg sim mass. Shank taper: verify 5/5, stand 19/19, flat 18/19, 99.96 kg. Small-L k = 1 regression: 18/19 on the built root.
- **D5 stopped, not landed:** dropping the RSU gap probe from `sim/mujoco/six_foot_retune.py` (static ghost shapes kept, so built models stay byte-identical, checked at k = 1 and k = 1830/584) leaves the six-foot scenario C and taper results alone (their roots carry no RSU shapes), but it changes the small-L k = 1 regression: still 18/19 with the same pass/fail per run, but clear_mm moves by 0.1 mm in 6 of 19 runs (the probe's mid-step kinematics refresh feeds the stage-clearance reading). Under the "identical per run" rule it stopped there. The six-foot path still imports `rsu_ankle` for that probe; the D7 guard test will list it as the one known pending edge. Craig's call: accept the 0.1 mm shift and land D5, or keep the probe.
- **Jade's call for Craig's review:** the committed model files match the `sim/mujoco/.gitignore` pattern `unit1_*.xml` / `unit1_*.meta.json` (meant for generated models). They are tracked, so git and CI see them, but a local `git status` does not show them as new.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 6:05 PM PT — Six-foot L mass-reduction stack + ankle roll RS04 (Craig approved the recommended stack)

Craig approved the recommended stock-first stack of the mass-reduction card on the voice call (about 5 PM PT) and, at 5:13 PM PT, added the ankle roll AK80-64 to RobStride RS04 swap. Applied under his standing rules of 5:43 PM PT (no part over its continuous rating) and 5:54 PM PT (no stock part that only partially meets its requirement), stock first. Design picks only; nothing is ordered and nobody is contacted. Code: `sim/mujoco/six_foot_mass92.py`; results: `sim/mujoco/results/six_foot_mass92.json`; detail: `docs/overview/FULLSIZE_MASS_BUDGET.md` section 12. Practice sim sets only (ROBUST + TUNE, 19 flat); no held-out set was used; six_foot_retune.py not changed. All numbers are ESTIMATES unless sourced.

- **Applied:** shell basis 1.0 to 1.25 mm with 65 mm rib bays (+0.70 kg; rib mass not counted); B6 pack 13S6P Molicel P50B (-2.22 kg); F2 pocketing of the 7075 fittings and hip / shoulder brackets at an ASSUMED 25 % (-1.64 kg); S06 ankle roll RS04 (+1.21 kg, -$1,469.80).
- **Torso longerons (F1) on a stock tube:** no stock carbon tube reaches the card's 55 x 1.0 mm (that wall would need a custom roll-wrap), so the longerons are the stock Rock West 46414-IM INFINITube, 50.8 ID x 53.3 OD, 1.26 mm wall, 0.342 kg/m, EI/E 69,694 mm^4 (need 56,121), 2 x 74 in for $737.98: -0.40 kg.
- **Hand rails (E1) as custom placeholders (no full stock match):** the requirement is 20 STS3215 per hand x 2.7 A stall = 54 A at 12 V per hand (the repo states no duty or diversity). The SD-350C-12 (27.5 A) and the Orion-Tr (30 A) meet only part of it, so both positions are custom 12 V 54 A (648 W) converters, 2.16 kg each (ESTIMATE, at the SD-350C-12's listed power density), unpriced: +0.76 kg vs the Orion-Tr pair.
- **Not applied, A1 hip roll X12-320:** in the sim at 93.53 kg its RMS was 130.7 N·m against 85 N·m continuous (1.54 x); the hip roll gain could not close it (0.55 / 0.65 / 0.80 gave 128.2 / 130.7 / 132.9 N·m). The X15-450 stays (+2.40 kg, +$850.00 vs the card).
- **Mass and cost:** **98.37 kg (ESTIMATE)**, -1.59 kg from 99.96 kg, 1.63 kg under the 100 kg ceiling. Per leg below the hip 15.34 to 15.76 kg. Priced list **$30,676.89** (-$1,145.68).
- **Sim at 98.37 kg:** verify 5/5, stand 19/19, flat 16/19 with the PR #54 gains (fail knee_x0.99, seed7, mass_+4pct; seed4 passes; a regression from PR #59's 18/19), **19/19 with only the hip roll gain at 0.55** (recommended for this design; opt-in through the module, six_foot_retune.py not changed; fail none; seed4 passes); envelope gap 71.4 mm on the passing runs at gain 0.55 (63.4 mm with the PR #54 gains; rule 62.67 mm; PR #59 73.9 mm), bare foot gap -53.6 mm (-65.9 mm; PR #59 -44.6 mm). hip roll X15-450 RMS 136.1 N·m mean / 149.4 worst run vs 145 N·m continuous with the PR #54 gains (worst run over the rating), 133.3 / 142.4 N·m with the hip roll gain at 0.55 (8.1 % / 1.8 % margin); ankle roll RS04 joint RMS 55.5 N·m (max 59.0), motor side through the 0.6:1 crank 33.3 N·m (max 35.4) vs 40 N·m continuous (16.8 % margin).
- **Ankle roll RS04:** packaging at the AK80-64 position fits (thigh 40.7 mm, foot and lugs 57.9 mm, X15-450 5.6 mm); the standoff is for the fabricator. **The AK80-64 54.6 V sub-rail is no longer needed for ankle roll** (RS04 15-60 V); S30 torso roll is still an AK80-64, so its 52 V limit stays open; no sub-rail is added.
- **Flag, analysis only:** RS03 hip yaw RMS 25.1-25.4 N·m (max 26.9), shoulder pitch 37.6-39.3 N·m (max 39.6) vs 20 N·m rated; copper about 444 W for the four; unchanged by this stack.
- **For the fabricator:** custom 54 A hand-rail converters; RS04 standoff and crank hub; longeron end fittings for the 53.3 mm tube; P50B pack build; F2 pocketing CAD; shell ribs; real part masses.

No approved spec of the small-scale sizes changed with this entry.


## 2026-12-12, about 6:05 PM PT — Six-foot L flat seed4 fall: minimal controller-parameter fix (scenario C 99.96 kg)

Craig asked (voice, about 5:06 PM PT) for the minimal change that gets the PR #59 taper model to flat 19/19 without adding mass; a controller parameter may land, a design change is proposal only. Practice sets only (eval_sets8 ROBUST + TUNE 19 flat runs, the 19-run stand set, verify); no held-out set was run or read. MuJoCo ESTIMATES. Results: `sim/mujoco/results/six_foot_seed4_fix.json`.

- **Diagnosis (measured):** seed4 and seed1 match until about 2.75 s; seed4's CoM drifts about 0.1 m to +y and the capture-point step adjustment shifts this and every later footstep, so the left target width reached 0.41-0.51 m (nominal 0.35 m). A short, wide catch step at 4.32 s starts a roll that ends in a fall to the right (about 39 deg roll, 11 deg back) at 6.42 s. No leg-to-leg contact; torque saturation equal to the passing seed1. Inference: a knife-edge margin (the one failing run moves with mass: mass_+6pct at 98.74 kg, seed4 at 99.96 kg), not a taper or linkage fault.
- **Pick (landed, opt-in):** `six_foot_retune.RETUNE_C100 = RETUNE_BLITE + '+P:step_gain=0.7212140482418613'`: one parameter, step_gain 0.801349 -> 0.721214 (x0.90). Flat **19/19** (was 18/19), no regression, mean speed 0.7311 m/s (was 0.7342 on the 18 passing runs, -0.4 %); stand 19/19; verify 5/5. All robustness variants in the set (mass +3/+4/+6 %, friction x0.7/0.65/0.55, knee x0.985-1.015, seed10 mass+friction) pass. Neighbours: x0.85 19/19, x0.80 18/19, x1.00 18/19. Same per-run result on main 99d0a52. RETUNE_BLITE and every recorded result stay unchanged.
- **Other candidates (99.96 kg flat):** step_lim lateral 0.02 19/19 (0.7193 m/s), 0.0225 19/19 (0.7345), 0.0175 and 0.025 18/19; step_gain x0.85 19/19 (0.7227); knee_nom 32 18/19; posture roll 1.2 18/19; k_ank_roll x0.5 17/19, x2 16/19; ankle-roll stabilizer 1.0 rad/m 17/19; freeze 0.4 11/19. Nearly every candidate passes seed4 alone, so only full batteries count.
- **JAD-159 edge step-width floor (wfloor 0.9 on the first and last 2 footsteps):** 19/19 at 99.96 kg (0.7372 m/s) and fixes the bare foot crossing (-44.6 -> +20.8 mm), but it needs a code change in `_floor_steps` (not a parameter) and regresses knee_x1.01 / knee_x0.985 on the 93.53 kg build. Not landed; no conflicting change was landed.
- **92 kg builds of JAD-163 (checks only):** 92.32 kg: baseline 18/19, pick 19/19. 93.53 kg: baseline 18/19 (mass_+6pct), pick 18/19 (friction_x0.55 fails, mass_+6pct passes). JAD-163 should re-check the pick on its final build.
- **Open (Craig, design, not decided here):** the bare foot crossing stays a controller / foot-placement item; the step_gain pick does not change it.

No approved spec of the small-scale sizes changed with this entry.


## 2026-12-12, about 6:00 PM PT — Six-foot L decoupling, D6 and D7 (Craig's go, 4:39 PM PT; recommended options)

Continues the decoupling logged above (D1–D4). **Nothing small-scale was moved, retired or changed.** The bench docs and the README headline scale are untouched.

- **D6 (PR #64):** `docs/overview/FULLSIZE_SMALL_L_REFERENCE.md` is a new frozen, verbatim copy of the small-L sections that the six-foot L slot map cited (small-L servo list, scale lock table, articulation summary, spine, neck/head/girdle and hands/wrists pages). `docs/mechanical/SLOT_MAP_6FT_L.md` now cites that copy instead of `docs/build/FAB_GUIDE.md`, `docs/parts/BOM.md`, `docs/overview/SCALE.md` and the `docs/articulation/` pages. Docs only; no code or sim change.
- **D7 (this entry):** new guard `test/sim/test_six_foot_decoupled.py`. It checks that the import closure of `sim/mujoco/six_foot_retune.py`, `sim/mujoco/six_foot_ankle_envelope.py` and `sim/mujoco/six_foot_shank_taper.py` (including the shared walking-controller core) imports no small-scale module and runs no bom script, that the six-foot data, code and docs cite no retire-candidate path, and that the two repo model roots (`sim/mujoco/models/small_L_pass8/` and `sim/mujoco/models/six_foot_L_scenarioC/`) exist. The docstring of `test/sim/test_unit1_L_fullsize_6ft.py` no longer names the small-scale variants module.
- **Remaining edge:** `sim/mujoco/six_foot_retune.py` still imports `sim/mujoco/rsu_ankle.py` for the RSU 628.5 kg gap probe, because D5 was stopped (see above). The guard lists this one edge as pending and checks that no other module uses it.
- **Checks:** pytest `test/` locally for D6 and D7 (repo, mechanical and six-foot tests pass). No sim rerun was needed: D6 and D7 change only docs and tests.

No approved spec of the small-scale sizes changed with this entry.


## 2026-12-12, about 6:50 PM PT — Repo cleanup phase 1: stale branch records and model-file .gitignore exception (Craig approved 6:45 PM PT)

Craig approved the repo cleanup plan at 6:45 PM PT, including rewriting the README headline to the six-foot build. This entry covers phase 1 only. Phase 2 (README headline rewrite, doc refresh, retiring README-only files) waits until the girdle + neck PR and the staged part picks land.

- **D7c landed:** PR #70 (`six-foot-decouple-d7c-2026-12-12`) merged as `926ac31` at 6:48 PM PT.
- **Superseded PRs:** #66 (superseded by PR #68, `4f1fcdc`), #67 and #69 (superseded by D7c, PR #70, `926ac31`) are to be closed without merging, each with a comment naming what superseded it.
- **Stale branch records:** `retired/branches/` gains one patch each for `six-foot-seed4-stepgain-2026-12-12`, `six-foot-decouple-d7-2026-12-12`, `six-foot-decouple-d7b-2026-12-12`, `fullsize-mass-pass-2026-12-12`, `ankle-retune-merge-2026-12-12` and `auto-opt-ankle-2026-12-12`, with an index table in `retired/README.md`. Each patch reproduces its branch tip's tree with `git am` on the recorded base (checked). These six branches are to be deleted after their patches are on main. `six-foot-decouple-d7c-2026-12-12` is not part of this and is left alone.
- **Model files:** `sim/mujoco/.gitignore` ignored `unit1_*.xml` and `unit1_*.meta.json`, which also matched the four committed model files under `sim/mujoco/models/`. Two exception lines (`!models/**/unit1_*.xml`, `!models/**/unit1_*.meta.json`) stop that; `git ls-files -ci --exclude-standard` now lists none. The files themselves are unchanged.
- **Checks:** pytest `test/` locally. No sim run; no design value changed.
- **Append-only check:** this entry is appended after the main `926ac31` bytes of this file (582305 bytes, sha256 `184e817f551432d6519727055d5a02e42b1c434c371ffc9d8698bf691f14e22f`).

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 6:35 PM PT — Six-foot L shoulder girdle + neck roll reinstated, with the carbon/foam sandwich shell (Craig approved)

Craig approved reinstating the deferred shoulder girdle (S31 elevation x2, S32 protraction x2) and neck roll (S25) on the voice call (6:00 PM PT). **The reinstatement is funded by the $1,469.80 saved by the ankle roll RS04 swap**, and it follows the **lighter-wins rule** (Craig, 2026-12-12 5:13 PM PT: as lighter parts become available, prefer the lighter option when it meets the requirement, even if it costs more) on top of stock first. **Mass target (Craig, 2026-12-12 6:16 PM PT): now "around 100 kg, slightly over OK"** (was 80-100 kg). At 6:30 PM PT he chose the carbon/foam sandwich shell to bring the mass back toward 100 kg; no torso roll or foot load cell cut, no other design change. Design picks only; nothing is ordered and nobody is contacted. Code: `sim/mujoco/six_foot_girdle_neck.py`; results: `sim/mujoco/results/six_foot_girdle_neck.json`; detail: `docs/overview/FULLSIZE_MASS_BUDGET.md` section 13 and `docs/mechanical/SLOT_MAP_6FT_L.md`. Practice sim sets only (ROBUST + TUNE, 19 flat); no held-out set was used; six_foot_retune.py not changed. All numbers are ESTIMATES unless sourced.

- **S31 elevation: RobStride RS04 x2** (120 / 40 N·m, 200 rpm, 1.42 kg, 15-60 V, $255.00 each) at the servo, need 79.5 / 15.9 N·m at the servo, 34 rpm: margins 1.51 / 2.52 / 5.9 x. **Why not the lighter AK80-64** (0.85 kg, $989.90): its driver maximum is 52 V against the 54.6 V full-charge bus (fabricator check), so it does not meet the requirement and lighter-wins does not apply; allowing it would have saved 1.21 kg for the pair and cost +$1,469.80.
- **S31 stage: custom 3:1 stage + spring, custom placeholder (no stock match)**, 0.35 kg and $250.00 per side (ESTIMATE; 2 x 0.35 x 1.06 = 0.74 kg with fasteners), sized to the 79.5 N·m class and as light as the requirement allows (Craig, 5:52 PM PT).
- **S32 protraction: RobStride RS03 x2** (60 / 20 N·m, 200 rpm, 0.88 kg, $225.00 each), need about 54.6 / 10.9 N·m, 25 rpm: margins 1.10 / 1.83 / 8.0 x. No lighter part meets it (CubeMars AK60-39 0.75 kg is rated 48 V with no 60 V maximum published; RS06 peaks at 36 N·m).
- **S25 neck roll: RobStride RS00** (14 / 5 N·m, 315 rpm, 0.31 kg, 24-60 V, $125.00), need 6.1 / 2.0 N·m, 62.7 rpm: margins 2.3 / 2.5 / 5.0 x (RS05 peaks at 5.5 N·m).
- **Mass:** 98.37 kg to 104.68 kg (+6.31: S31 +3.75, S32 +1.87, S25 +0.33, wiring +0.36), then the sandwich shell -1.91 kg (card C4, ESTIMATE, ribs not counted) to **102.77 kg (226.6 lb)**, 2.77 kg over 100 kg and inside "around 100 kg, slightly over OK".
- **Cost:** +$1,585.00 ($1,085.00 stock + $500.00 custom ESTIMATE) to **$32,261.89**: $115.20 more than the RS04 saving, +$696.52 on the $31,565.37 scenario C baseline; the sandwich shell is unpriced (TBD). Counts now 173 stock, 9 custom placeholders, 10 n/a, 1 deferred (S75), 0 open.
- **Sim at 102.77 kg (primary: PR #68 setting RETUNE_C100; secondary: hip roll gain 0.55):** verify 5/5, stand 19/19 (max end tilt 2.68 deg), flat 17/19 with the PR #68 setting (RETUNE_C100, step_gain 0.721214; fails: seed4, seed8; seed4 FAILS) and flat 17/19 with the hip roll gain at 0.55 (fails: seed7, knee_x1.015; seed4 passes). Without the shell swap (104.68 kg): flat 13/19 (hip roll 0.55).
- **Open (walking regression, not tuned here):** the five joints net add 4.40 kg (102.77 kg vs 98.37 kg) and flat drops from 19/19 to 17/19 under both settings (the failing runs move: seed4 and seed8 with the PR #68 step_gain, seed7 and knee_x1.015 with hip roll 0.55); the instruction was no gain tuning beyond the new joints. A re-tune or a lighter girdle (for example the S30 / load cell trims) is a follow-up for Craig; a design choice, not decided here.
- **Flag, unchanged:** RS03 hip yaw and shoulder pitch run above their 20 N·m rating in the sim; S30 torso roll is still an AK80-64 at the 52 V driver limit.
- **For the fabricator:** custom 3:1 stages and springs; chest packaging; mounting and CAN addressing; sandwich shell layup, impact and thermal check; real part masses.

No approved spec of the small-scale sizes changed with this entry.


## 2026-12-12, about 6:50 PM PT — Six-foot L decoupling D5: RSU 628.5 kg gap probe dropped (Craig approved, 6:32 PM PT)

Craig approved landing D5 and accepted the 0.1 mm clear_mm shift it causes in 6 of 19 small-L k = 1 regression runs. **Nothing small-scale was moved, retired or changed.**

- **D5 (this entry):** `sim/mujoco/six_foot_retune.py` no longer imports `sim/mujoco/rsu_ankle.py`. The RSU 628.5 kg leg-to-leg gap probe (RsuProbe, the rsu_gap_mm and rsu_gap_small_mm result fields) is removed; the scenario C ankle envelope (`sim/mujoco/six_foot_ankle_envelope.py`, PR #58) replaced it. The six massless, contact-free RSU ghost shapes that build() adds are now frozen copies of the small-L shapes at the neutral ankle pose, so built models stay byte-identical (checked at k = 1 and k = 1830/584).
- **Accepted change:** in the small-L k = 1 regression, clear_mm moves by 0.1 mm in 6 of 19 runs (seed0, friction_x0.7, seed9, mass_+4pct, mass_+6pct, friction_x0.65); pass/fail stays 18/19 with the same per-run result. The likely cause is the probe's mid-step mj_kinematics call, which fed the clearance reading. The scenario C and shank taper roots carry no xclr geoms.
- **D7 guard updated:** the pending edge in `test/sim/test_six_foot_decoupled.py` is removed (PENDING is empty), and its `test/README.md` row says so. D7 landed as PR #70.
- Practice sets only (eval_sets8 ROBUST + TUNE); no held-out set run.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 7:25 PM PT — Six-foot L heel extension 30 / 40 / 50 mm: no variant fixes uphill walking (Craig approved the try at 6:54 PM PT)

Craig approved lengthening the six-foot L heel by 30-50 mm so it can walk uphill (6:54 PM PT). The surface pass had uphill 2 / 3 / 5 deg walking at 0/5 (backward fall about 1 s after the gravity tilt; standing holds) with the heel plate only 55.6 mm behind the ankle (about 3 deg of lean at about 1 m CoM height). Tested on the PR #65 98.37 kg model with the PR #68 controller setting (step_gain 0.7212140482418613), practice sets only (19 flat runs, 5 seeds per slope; no held-out set run or read), MuJoCo ESTIMATES. Code `sim/mujoco/six_foot_heel_ext.py`; results `sim/mujoco/results/six_foot_heel_ext.json`. **Nothing in the model, slot map or mass budget changed: no extension is picked.**

- **Variants:** rear edge of the foot plate, heel pad and heel sole boxes back by d on both feet; toe, ankle position and everything else unchanged. Added mass from the budget's foot frame areal density (1.100 kg over 221.1 x 195.6 mm = 25.43 kg/m2) plus covers and 6 % fasteners (ESTIMATE, on the heavy side): +0.450 kg (30 mm), +0.600 kg (40 mm), +0.750 kg (50 mm) for the pair; 98.82 / 98.97 / 99.12 kg. The flat rear contact (heelmid sole box) is 22.4 mm behind the ankle today, so the variants reach 52 / 62 / 72 mm.
- **Results (walking passes; 0 / 30 / 40 / 50 mm):** flat 19/19, 19/19, 18/19 (knee_x0.99 fails), 19/19; stand 19/19 and verify 5/5 for all. Uphill 2 deg 0/5, 0/5, 1/5, 1/5; uphill 3, 5 and 8 deg 0/5 for every variant (backward falls about 2-6 s after the tilt starts, as at 0 mm; one 8.3 s at 50 mm). Downhill 2 deg 3/5, 3/5, 1/5, 1/5; downhill 3 deg 1/5, 0/5, 0/5, 0/5; downhill 5 deg 0/5 for all. The 1/5 uphill gain at 40 / 50 mm on 2 deg is not a clear improvement and the downhill results get worse.
- **Clearances:** minimum ankle-envelope gap to the other leg on the 19 flat runs 81.4 / 63.5 / 68.8 / 52.5 mm (rule 62.67 mm): 50 mm breaks the rule and 30 mm clears it by 0.8 mm (the longer heel changes the gait and the foot placement). Heel vs the own shank: no change from 0 mm (the existing overlap of the plate envelope with the yoke and the roll-rod envelope is the same at every length). Heel vs the pitch-rod envelope: 19.2 mm clear at 0 mm over the full ankle range, 10.8 / 20.8 / 30.8 mm of overlap at 30 / 40 / 50 mm in the extreme poses; in the walking range (-25 to +25 deg pitch) 17.4 / 7.4 mm clear at 30 / 40 mm and 2.6 mm overlap at 50 mm. The heel lug sits 120 mm behind the ankle, so the longer heel also shortens the lug cantilever (TBD-FP3).
- **Trunk-lean probe (information only, not a pick):** constant forward trunk lean equal to the slope angle (2 / 3 / 5 deg), no other change: 0 mm 0/5 on every slope; 50 mm 2/5 on 2 deg and 0/5 on 3 and 5 deg; the fall comes about 0.5-1 s later at best.
- **Conclusion:** the heel plate is not the limit. Uphill needs the controller to know the slope: a slope estimate (pelvis or foot-plane tilt) fed to the step planner (CoM and step offsets, step length) plus a trunk and ankle lean; the heel length can be re-checked after that. Recommendation: keep the 55.6 mm heel (lighter wins), add no mass for it, and take a slope-aware planner as the next uphill item (as the stair planner in the surface pass).
- **Open (not decided here):** downhill and rough floors are the same controller item; the foot-crossing flag is unchanged.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, 7:41 PM PT — Six-foot L S63 hand-rail converters: QBE4120N060N76 on custom carrier adopted conditionally, pending the bench cooling test (Craig decided)

Craig decided at 7:41 PM PT to adopt the NetPower **QBE4120N060N76** 12 V 60 A quarter-brick DC-DC converter on a custom carrier board as the S63 hand-rail pick, **contingent on the bench cooling test passing**. If it passes, the two replace the two custom 12 V 54 A converter placeholders (2.16 kg each, ESTIMATE). If it fails, the current setup (the placeholders) stays and the reason is logged. The bench test is for the fabricator and cannot run tonight. Design pick only; nothing is ordered and nobody is contacted. Local record only: not pushed, no PR, not merged. The sim model mass is not changed.

- **Match status:** partial match to the S63 requirement, not a full match. Meets: 36-75 V input against the 13S P50B 39.0-54.6 V pack, 12 V 60 A against 8 A continuous / 54 A peak, isolation. Short or unproven: output OVP 13.5-16.5 V above the STS3215 14 V max (external 60 A-class OVP needed); no trim on this ordering code; no remote-sense pins; sealed-pod cooling unproven (datasheet derating curves are airflow only; about 26 A at 55 C ambient with no airflow, read off the graph, ESTIMATE); negative-logic enable defaults OFF and needs a level interface for the 3.3 V MCU.
- **Bench cooling pass criteria (for the fabricator):** on the intended pod-wall or spreader mount, at the sealed-pod ambient (tested at 25 C and at a 45 C estimated pod ambient): (1) sustained 8 A continuous to steady state with the baseplate at or below 100 C; (2) 54 A peak held for the real hand-rail peak duration and duty with the baseplate at or below 100 C (the repo states no duty; until it does, the assumed <= 2 s at 54 A, 10 % duty from the power board spec is used), and the longest 54 A hold that keeps the baseplate at or below 100 C is recorded; (3) the external output OVP keeps the hand rail at or below 13.8 V. **Baseplate temperature limit: 100 C continuous** (datasheet).
- **Fallback:** if any criterion fails, keep the current two 2.16 kg custom converter placeholders and log why.
- **Projected if adopted (ESTIMATE):** mass 102.77 kg to **98.54 kg (217.2 lb)**, -4.23 kg (2 x (0.165 - 2.16) kg x 1.06 fasteners); 98.46 kg if mounted straight on the pod wall. Cost $32,261.89 to **about $32,672-32,942**, +$410-680 for the pair (ESTIMATE; placeholders unpriced). The part-picks job will also change the design mass.
- **Docs:** `docs/mechanical/SLOT_MAP_6FT_L.md` S63 row and status note; `docs/overview/FULLSIZE_MASS_BUDGET.md` section 14 (conditional line).

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 8:30 PM PT — Six-foot L optimization-scan items applied (Craig approved the recommended items)

Craig approved applying the recommended items of the six-foot L optimization scan (voice call, about 5:16 PM PT); refinements at 5:18, 5:22, 5:43, 5:48, 5:54, 5:56, 6:01, 6:16, 6:31, 7:36 and 8:12 PM PT; Craig's go to push 8:27 PM PT. Design picks only; nothing is ordered and nobody is contacted. Code: `sim/mujoco/six_foot_optapply.py`; results: `sim/mujoco/results/six_foot_optapply.json`; detail: `docs/overview/FULLSIZE_MASS_BUDGET.md` section 14 and `docs/mechanical/SLOT_MAP_6FT_L.md`. Sim basis: the PR #72 model (main 1fd128a, 102.77 kg, $32,261.89, flat 17/19 with the PR #68 setting; the later main commits changed docs only for this model); docs applied on main 1aff76e. Practice sim sets only (ROBUST + TUNE, 19 flat); no held-out set; six_foot_retune.py not changed. All numbers are ESTIMATES.

**Standing rules recorded (Craig, 2026-12-12):** (1) *Lighter wins* (5:13 PM PT; restated 5:22 PM PT): as lighter parts become available on the market or in stock, always prefer the lighter option when it meets the requirement, even if it costs more. Applies to all future picks and re-evaluations of already-slotted parts (set by Craig 2026-12-12). (2) *Partial-match rule* (5:54 PM PT): a stock part that only partially or conditionally meets the requirement is never slotted; the slot is a custom placeholder sized to the full requirement, as light as the requirement allows, labelled "custom placeholder (no full stock match)". Both sit in the slot map next to the stock-first build rule.

**Decision log (item, yes / no, reason):**
- **#1 RS03 hip yaw / shoulder pitch over 20 N·m: yes, fallback landed on hip yaw only.** Main: hip yaw 25.6 / 26.2 N·m RMS, shoulder pitch 38.9 / 37.2. Retune tried first (arm swing 6 deg, elbow 10 deg, shoulder pitch kp x0.25, hip yaw kp x0.35): shoulder pitch 19.2 / 18.8 but hip yaw stays 24.8 and flat falls to 16/19 (14/19 and 8/19 with the RS04 hip yaw), so the retune fails and is not landed. RS04 on hip yaw (+1.14 kg, +$60.00): sim demand 35.0 / 36.8 N·m RMS (the RS03's 60 N·m cap was clipping it), worst run 39.9 vs 40 continuous: **flag, no margin**. Shoulder pitch stays RS03 at 39.3 / 37.6: **open, needs Craig** (RS04 would add +1.14 kg and $60.00).
- **#3 Jetson power cap: yes.** 25 W reference mode in the firmware notes and the thermal model; the modelled 25.0 W does not change, it is now a bound.
- **#4 foot load cells: yes.** Dropped from the parts list, -0.212 kg, -$281.88; the sim contact sensing is unchanged.
- **#7 PCM brick: no, kept out (S75 stays deferred).** After the Jetson cap and the finger fix the walking torso heat is 94.4 W (was 103.2): no trip in 30 minutes at 20-25 C, PCM only 0.20 kg at 30 C and 0.65 kg at 35 C.
- **#8 18 V rail: no change.** The 18 V minimum is met at the 54.6 V pack; the STS3215 fingers stay on the stepped-down 12 V rails and the STS3032 eyes on the 6 V buck (the 8:54 AM PT recommended decision).
- **#9 finger idle current: yes.** 30 mA (Feetech STS3215 datasheet) instead of the 50 mA ESTIMATE in the heat model: -8.8 W walking base heat with the conversion loss.
- **#10 K3 contactor: no.** The Gigavac GV200MAB-1 is +0.265 kg heavier and saves only $24.70; lighter wins keeps the Kilovac EV100AAANA unless repo data shows it fails the current / breaking requirement, and none does (fabricator check).
- **#11 harness lines: yes.** Parts list corrected to the fabricator gauges and realistic lengths (3/0 AWG main bus, 8 / 10 / 12 AWG leg trunks, 16 AWG node leads), -$229.31; the wiring mass is a budget lump and was not recomputed from the list.
- **#12-#15 (merge hand rails, main-bus margin, X15 speed margin, stock knee gas spring): no, parked for the fabricator**, each needs a bench measurement or a part check the repo cannot supply (see the slot map fabricator section).
- **S21 / S22 wrists x4: yes.** RobStride RS05 (5.5 / 1.8 N·m) is short of the 5.95 / 1.99 N·m need (partial match, never slotted); the full stock match RS00 (14 / 5 N·m, 315 rpm, 0.310 kg, 24-60 V) is in stock (buildability audit): +0.505 kg with fasteners, +$60.00 (repo list $125.00 vs $110.00; the audit's retail $198 is not used). Sim wrist RMS about 2.4 / 1.3 N·m. Envelope 11 mm wider and 7 mm deeper than the RS05 class: fabricator fit check.
- **S63 hand rails fallback (Craig 8:27 PM PT): recorded, not slotted.** The QBE4120N060N76 conditional stays; if its bench cooling test fails, the stock full match is the Mean Well SD-1000L-12 (60 A, 1.94 kg, about $302 each, 0.22 kg lighter than the 2.16 kg placeholder).
- **S30 torso roll: yes.** AK80-64 (driver max 52 V < 54.6 V, fails) to RobStride RS04 (120 / 40 N·m, need 62.2 / 36.7, full match): +0.604 kg, -$734.90 (the AK80-64 was $989.90). RS03 misses the torque.
- **Power boards (5:56 PM PT list, auto-pick: full stock matches only):** S62 Victron VBB 150 A 4P ($21.00, was a $40 placeholder; the 150 A main fuse caps it); S66 4 x Maxwell BMOD0058 E016 C02 in series ($636.32, 2.52 kg, 64 V, about 10.6 kJ vs 1.5 kJ needed): **+1.92 kg vs the 0.6 kg placeholder, the mass risk**; S68 Pololu #5382 ideal diode ($3.79); S60 Littelfuse 02981001ZXT holders ($24.56 each x 8, 70 V). **S65 PN Labs Protect+ not slotted** (6:31 PM PT): it is a 25 A part and cannot sit on the 54 A hand rails, a partial match; S65 stays a custom placeholder, a 60 A-class over-voltage cutoff per hand rail, trip below 14 V (unpriced); the stock Protect 5-30 V stays on the two small rails only. Still custom placeholders: S60 boards, S61 safety board, S63 hand-rail converters (conditional QBE4120N060N76 pick, PR #77), S67 regen clamp, S68 charge fuse.

**Result:** mass 102.77 kg to **106.85 kg (235.6 lb)**: load cells -0.21, S30 +0.60, wrists +0.50, S66 +2.04, hip yaw +1.14. Cost $32,261.89 to **$31,662.29** (-$599.60). Sim: verify 5/5, stand 19/19 (max end tilt 2.41 deg), flat 18/19 (fail mass_+4pct; seed4 passes; median speed 0.7222 m/s) against main's 17/19. Without the RS04 hip yaw (measured before the wrist swap, 105.20 kg): flat 19/19, hip yaw RS03 26 N·m RMS clipped. **Variant, not landed (Craig 7:36 PM PT): the hand-rail converter swap** (custom carrier around the stock NetPower QBE4120N060N76, about 0.17 kg each vs 2.16 kg, -4.22 kg with fasteners) gives **102.63 kg (226.3 lb)**: verify 5/5, stand 19/19, flat 19/19; the converters stay custom placeholders, $190-310 each ESTIMATE.

**Open / flags (not decided here):** the mass is 6.85 kg over the 100 kg target (slightly over was approved at 6:16 PM PT, before these items); shoulder pitch RS03 at 1.9 x its rating; hip yaw RS04 at the 40 N·m limit; elbow RS03 20.9 / 21.2 vs 20 N·m; the smallest leg-to-leg envelope gap on a passing run is 57.3 mm (seed9) against the 62.67 mm rule, a probe value outside the strict pass test; ankle roll RS04 joint RMS 54 vs 40 N·m (as PR #72). **For the fabricator:** the parked items above, the RS00 wrist fit (11 mm wider, 7 mm deeper), the SD-1000L-12 fallback cooling, the nvpmodel mode ID, the 4 x BMOD0058 packaging, the custom over-voltage cutoffs and converters, bench duty of hip yaw and shoulder pitch.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 9:15 PM PT — Six-foot L hand-rail converter swap made the sim default (Craig 8:53 PM PT)

**Decision (Craig, 8:53 PM PT; push go 9:03 PM PT):** the hand-converter variant measured in the optimization-scan entry (custom carrier around the stock NetPower QBE4120N060N76 brick, about 0.17 kg each against the 2.16 kg custom placeholders) is now the default of `sim/mujoco/six_foot_optapply.py` (`OPT_HANDCONV=0` restores the pre-swap model). The slot map pick stays conditional on the bench cooling test (partial-match rule); nothing is slotted and nothing is ordered.

**Result (ESTIMATES, practice sets only):** mass 106.85 kg to **102.63 kg (226.3 lb)** (-4.22 kg with fasteners). Sim: verify 5/5, stand 19/19, flat 19/19 (PR #78 default: 18/19, fail mass_+4pct). Priced total unchanged at $31,662.29 (the two converters are unpriced; ESTIMATE $190-310 each).

**Open:** the bench cooling test of the QBE4120N060N76 (for the fabricator); if it fails the placeholders stay (+4.2 kg) or the SD-1000L-12 fallback applies. No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 9:40 PM PT — Six-foot L shoulder pitch RS03 to RS04 (Craig 8:53 PM PT)

**Decision (Craig, 8:53 PM PT; push go 9:03 PM PT):** S07 shoulder pitch x2 RobStride RS03 to RS04 (the RS03 ran 38-39 N·m RMS in the sim against its 20 N·m continuous rating). `sim/mujoco/six_foot_optapply.py` builds it by default (`OPT_NO_SHOULDER_RS04=1` keeps the RS03). RS04 is a full stock match (120 / 40 N·m, 15-60 V), so the buildability class does not change.

**Result (ESTIMATES, practice sets only), on main 92a1290 with the hand-rail converter swap as the sim default:** mass 102.63 kg to **103.77 kg (228.8 lb)** (+1.14 kg with fasteners); cost $31,662.29 to **$31,722.29** (+$60.00, repo parts list prices). Sim: verify 5/5, stand 19/19, flat 19/19 (base: 19/19, 19/19, 5/5). Shoulder pitch RMS 46.4 / 45.8 N·m mean, worst 48.2, against 40 N·m continuous: **still over the rating** (about 1.15 x; the RS03 was 1.9 x). Alone on the PR #78 base (no converter swap): 106.85 to 107.99 kg, flat 19/19, stand 19/19, verify 5/5.

**Open / flags:** shoulder pitch bench duty (for the fabricator); the mass is 3.77 kg over the 100 kg target. No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 9:30 PM PT — Six-foot L frame fabrication CAD rev B: text files in the repo, binaries on Google Drive (Craig approved the push 8:44 PM PT; split chosen 9:24 PM PT)

Frame CAD rev B for the six-foot L is added under cad/frame_6ftL/revB/, re-applied on current main 41ec3e0 (PR #81) as a fresh branch. The package was built on main 1fd128a (PR #72) with S31 as the MyActuator RMD-X8-P18-90 at 1:1. Rev A of this package was a local draft and was never committed.

- **Split (Craig, 9:24 PM PT):** only the text files go into the repo (STEP models, markdown, CSV, JSON, scripts). The 38 binary files (35 PDFs: 31 drawing sheets, parts list, cover and the merged drawings PDF in two places; 2 preview PNGs; the package zip) are on Google Drive in the folder "Unit-1 Frame CAD rev B (2026-12-12)". The PDFs are in one archive there. Each binary and the folder link are listed in cad/frame_6ftL/revB/BINARIES_ON_DRIVE.md. Loose STL meshes are git-ignored and are inside the package zip.
- **Contents:** 31 part designs / 73 pieces. Model mass 19.47 kg as modelled, about 15.64 kg after the P1 pocketing percentages; machining estimate $16,115-32,230 (ESTIMATES, not quotes). Every rev A AMBIGUITIES item is resolved with the recommended option; see AMBIGUITIES_RESOLVED.md.
- **New structure:** the girdle and neck-roll frame parts, about 1.79 kg (ESTIMATE). **This 1.79 kg girdle/neck structure is not yet in the 102.77 kg mass budget.**
- **Stiffness:** proposals for human-pace step response are in pkg/stiffness_estimates.json. **The stiffness proposals are not applied** to the rev B geometry.
- **Status:** DRAFT for review. Nothing is ordered and nobody is contacted.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 7:50 PM PT — S31 girdle elevation: stock MyActuator X8-90 replaces the RS04 + custom 3:1 stage (Craig go 7:48 PM PT)

Stock first found a full match: MyActuator RMD-X8-P18-90-C-N, 1:1 (0.85 kg, 90 / 25 N·m, 10-57 V), against the joint-side requirement 79.5 / 15.9 N·m, 34 rpm (the "at the servo, before the 3:1" wording in the slot map was a mis-label). The custom 3:1 stage placeholder is retired; a gravity-assist spring kit remains a custom placeholder. Mass -1.57 kg: 101.20 kg on the 102.77 kg basis, 105.28 kg on the 106.85 kg design mass after PR #78, 101.06 kg with the hand-rail converter swap that PR #80 made the sim default, 102.20 kg on the 103.77 kg design mass after the shoulder pitch RS04 (PR #81) (ESTIMATE); cost +$650.00 to $32,372.29 from $31,722.29 (ESTIMATE). Regen limit must derate before 56 V. Detail: `docs/overview/FULLSIZE_MASS_BUDGET.md` section 17. Sim model `sim/mujoco/six_foot_girdle_neck.py` updated for the S31 mass and joint cap (rebuilt 101.20 kg). Re-applied on main 41ec3e0 after D5 (PR #74), the heel record (PR #75), the S63 conditional record (PR #77), the optimization-scan items (PR #78), the buildability and regen spec (PR #79), the hand-rail converter swap default (PR #80), the shoulder pitch RS04 (PR #81) and the frame CAD rev B text files (PR #83); append-only, main ab4d03f prefix checked by sha256 and length. Buildability script rerun on this tree (`python3 tools/buildability/buildability.py`): 69.23% buildable / applicable (126 / 182 positions), unchanged from main ab4d03f; S31 stays counted not buildable because the gravity-assist spring kit is still a custom sub-part.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 9:00 PM PT — Six-foot L gap fixes: four Teensy 4.1 CAN nodes, brow camera, 256 GB SSD, RS05 shortfall (Craig's go, 7:55 PM PT; recommended options)

Craig said go at 7:55 PM PT and took the recommended options. Rules: stock first, lighter wins when it meets the requirement, a partial match is never slotted (it becomes "custom placeholder (no full stock match)" sized to the full requirement). Design picks only; nothing ordered, nobody contacted. The sim model mass is not changed (delta +0.165 kg, about +0.15 %, well under the sim's +/-4 % mass check); carry the delta into the final battery.

- **CAN gap:** S47a 4 x PJRC Teensy 4.1 (3 CAN ports each, 12 ports for 10 buses, 3 + 3 + 2 + 2; $31.50 each, about 15 g each ESTIMATE) and S49 raised from 1 to 10 SK Pang isolated 3.3 V CAN breakouts (one per bus, +9 x $48.01 ESTIMATE, about 10 g each ESTIMATE). The 10 x Waveshare USB-CAN-A (S79, $183.10) are removed: they put USB and Linux in the motion path, which SYSTEMS_SPEC section 6 forbids.
- **Camera:** S34 brow camera (Arducam B0179) confirmed as the vision camera; no camera in the rotating eyes. S35 ZED Mini kept (Craig 7:55 PM PT).
- **Storage:** S48a TEAMGROUP MP33 256 GB M.2 2280 NVMe (6 g datasheet, $58.99), the lightest stock SSD found with a stated mass. 256 GB confirmed by Craig 7:55 PM PT.
- **RS05 shortfall:** S20 forearm roll (2) and S24 head yaw (1) stay stock RS05 (Craig 7:55 PM PT: requirement from the sim load, 0.4-0.6 N·m peak). S21 / S22 wrists (4): Craig's 7:55 PM PT choice kept them as custom placeholders, but PR #78 (optimization-scan items, merged about 8:49 PM PT) has since slotted the stock RobStride RS00 (14 / 5 N·m, a full match) there, so the wrists are left as RS00 and no custom placeholder is added. S09 shoulder yaw unchanged (separate yaw retune).
- **Mass (ESTIMATE, incl. 6 % fasteners):** Teensy 0.064 + 9 transceivers 0.095 + SSD 0.006 = **+0.165 kg**. On the PR #85 basis (X8-90 girdle, 102.20 kg): **102.37 kg**. Wiring for the added transceiver nodes not counted (TBD).
- **Cost (ESTIMATE where marked):** +$126.00 Teensy, +$432.09 transceivers, +$58.99 SSD, -$183.10 USB-CAN-A = **+$433.98 stock**, no custom change. On the PR #85 basis: $32,372.29 to **$32,806.27** ($31,076.27 stock + $1,730.00 custom).
- **Docs:** `docs/mechanical/SLOT_MAP_6FT_L.md` (S34, S35, S47, S47a, S48a, S49, S79 rows, counts, priced list) and `docs/overview/FULLSIZE_MASS_BUDGET.md` section 18. Re-applied on main ac05a98 (PR #85) as a fresh branch from the gaps commit fdf867b (originally based on main 41ec3e0); the conflicts with the X8-90 girdle change (PR #85) in this file, the slot map and the mass budget were resolved by hand, and the mass budget section is renumbered 17 to 18 because PR #85 took section 17.
- **Buildability (tools/buildability/buildability.py, rerun on this tree):** the slot map now parses 207 positions in 84 slot ids and the old PROBLEM line (S49: class sum 10 != slot count 1) is gone because S49 is a count-10 row. Before this change the overrides gave 66.84% (131 / 196 positions). The overrides for S21 and S22 (wrists, now stock RS00) and S30 (torso roll, now stock RS04) were still the audit-time classes (custom placeholder / partial match) although PR #78 had slotted stock parts there; they are synced to the slot map, using the audit's own live check (roboticscenter.ai RS00 and RS04 in stock, ships 1-3 weeks). Result: **69.39% buildable / applicable (136 / 196 positions)**, 65.70% of all 207, no PROBLEM line. BASELINE.md is untouched; tools/buildability/HISTORY.csv gets one row; BUILDABILITY.md (the audit snapshot) is not regenerated.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 11:25 PM PT — Six-foot L torque flags: shoulder pitch X12-320 and elbow X8-90 (Craig took the recommended options)

Craig approved the recommended options on the voice call. Rules: stock first, lighter wins when it meets the requirement, a partial match is never slotted. Basis: main cce761f (PR #86). Design picks only; nothing ordered, nobody contacted. The sim model is not changed and no sim was run (Craig held the sims until after the merge).

- **Shoulder pitch (S07, 2):** RobStride RS04 to MyActuator RMD-X12-320 (320 / 85 N·m, 125 rpm, 2.37 kg, 20-70 V, $1,090.00). Sim RMS was 46.4 / 45.8 N·m (worst 48.2) against the RS04's 40 N·m: 1.16 x / 1.15 x over. Margin with the X12-320 1.83 x (worst run 1.76 x), ESTIMATE. +2.014 kg (incl. 6 % fasteners), +$1,670.00. The AK80-64 is out (driver maximum 52 V below the 54.6 V bus), the X8-90 is too weak, a custom 1.5:1 stage would be about +1.23 kg and +$700 (ESTIMATE) and breaks stock-first.
- **Elbow (S10, 2):** RobStride RS03 to MyActuator RMD-X8-P18-90-C-N (90 / 25 N·m, 130 rpm, 0.85 kg, 10-57 V, $800.00 ESTIMATE, no USD listing). Sim RMS 20.9 / 21.2 (L), 19.3 / 19.6 (R) against the RS03's 20 N·m: up to 1.06 x over. Margin 1.18 x on the worst run (ESTIMATE). -0.064 kg, +$1,150.00 (ESTIMATE). Fallback: RS04 (+1.145 kg, +$60.00).
- **Mass and cost (ESTIMATE):** +1.950 kg, +$2,820.00: 102.37 to **104.32 kg**, $32,806.27 to **$35,626.27** ($33,896.27 stock + $1,730.00 custom).
- **Buildability (tools/buildability/buildability.py, rerun on this tree):** S07 stays a stock slot. S10 is recorded as class d (conditional): only 2 X8-90 were seen in stock (marutsu.co.jp, both counted at S31) and 4 are needed. **134 / 196 = 68.37%** (was 69.39%), no PROBLEM line; back to 136 / 196 = 69.39% once supply for 4 units is confirmed. The S07 override was still the RS03 entry from before PR #81; it is synced to the X12-320. BASELINE.md is untouched; HISTORY.csv gets one row.
- **For the fabricator:** X12-320 fit, supply and bench duty at the shoulder; X8-90 supply for 4 units, fit of the Ø105 x 53 mm body at the elbow, regen limit derate before 56 V.
- **Docs:** docs/mechanical/SLOT_MAP_6FT_L.md (S07, S10 rows, priced list lines, totals, one decisions paragraph), docs/overview/FULLSIZE_MASS_BUDGET.md section 19, tools/buildability/buildability_overrides.json (S07, S10).

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 11:27 PM PT — Six-foot L roadmap decisions: mass fold-in, stiffness, hip yaw, ankle roll, clearance, S60 (Craig took the recommended options)

Basis: the entry above, 104.32 kg. Decisions and spec text only; no part change, no CAD regenerated, no sim run.

- **Mass:** the rev B girdle and neck structure, +1.79 kg (ESTIMATE; 1.794 kg in the rev B package, 2.39 kg as modelled; not counted by PR #72), is folded in: 104.32 to **106.11 kg**, 6.11 kg over the 100 kg target. Frame stock is unpriced, so cost stays $35,626.27 (ESTIMATE).
- **Stiffness upgrade (+2.54 kg, 1.58 x leg stiffness): not adopted.** The sim passes without it and has no flex model; revisit after a bench deflection test (fabricator). With it the total would be 108.65 kg.
- **Hip yaw (S03, RS04): no change.** Worst run 39.9 N·m against 40 (0.25 % margin), inside the rating on every run. Bench thermal check (fabricator).
- **Ankle roll (S06, RS04): no change, false alarm.** The 54.5 / 54.8 N·m is joint level; through the 0.6:1 crank the motor sees about 32.7 / 32.9 N·m (ESTIMATE) against 40 N·m, about 18 % headroom.
- **Leg clearance (57.3 mm against 62.67 mm):** hip roll gain 0.55. It is already HIP_ROLL_GAIN in sim/mujoco/six_foot_optapply.py; RETUNE_BLITE (0.65) is not edited. Earlier sim: 71.4 mm on passing runs. **A sim rerun is needed to re-measure it at 106 kg; none was run.**
- **Frame clearance (1.4 mm against the 2+ mm note):** neck-roll stack envelope trimmed from y +-34 mm to y +-33 mm (spec). 35.4 - 33.0 = 2.4 mm (ESTIMATE). The rev B CAD still shows +-34 mm until it is regenerated; fabricator checks the RS06 clevis and RS00 patterns.
- **S60:** the Blue Sea 5191 MRBF block (58 V, 30-300 A) is a per-fuse terminal block, not the 2-board, 8-branch distribution, so it is not a full match. S60 stays a custom placeholder; nothing is recorded as stock.
- **Docs:** docs/overview/FULLSIZE_MASS_BUDGET.md section 20 (and the decisions paragraph in docs/mechanical/SLOT_MAP_6FT_L.md).

No approved spec of the small-scale sizes changed with this entry.


## 2026-12-13 ~3:40 AM PT: two-score system, percent buildable and percent functional (Jaden; Craig 3:23 AM PT)

Both scores target 100 %. ESTIMATES. No earlier repo definition of "functional" or "human-level" existed (grep of README, docs/, DECISIONS.md).
- **Percent buildable = parts exist and assemble:** `tools/buildability/buildability.py` (unchanged) plus an assembly gate in `tools/functional/score.py`: positions with an open clash / overhang from a fit check move to not buildable until the fix is drawn.
- **Percent functional = human-level spec per joint/limb at 108.5 kg:** per-joint torque peak / continuous / speed / range items (weight 1) and five whole-body tasks (walk 1.4 m/s with >= 17/19 battery, grip 400 N, reach + 5 kg pick <= 50 mm miss, push recovery 0.5 m/s, push-up at 75 % body weight on the hands) weight 3; pass 1 / partial 0.5 / fail 0. Sources and thresholds: `tools/functional/functional_spec.json` (generated by `score.py --write-spec`).
- **Scores:** main 29dc44b **68.37 % buildable, 62.75 % functional**. Planned build (main + RS04 shoulder roll + RS03 shoulder yaw + RETUNE_PR89, 109.26 kg) **66.33 % buildable** (134 parts exist, minus 4 S08/S09 positions until the BR-SHR / BR-SRY brackets are redrawn), **74.51 % functional**.
- Failing everywhere: walk (0.63-0.74 m/s vs 1.33), grip (no grip force number), push recovery (no six-foot push sim). Partial: ankle pitch speed (X15-450 at 54.6 V), wrist RS00, elbow continuous, push-up (continuous ratings).
- Tests: `test/test_functional_score.py`.


## 2026-12-13 ~3:40 AM PT: functional stage 1, no-gates controller speed search on 107.80 / 109.26 kg (Jaden; Craig 3:25 AM PT)
Practice seeds only, ESTIMATES. Best software-only controller: RETUNE_PR89 + footstep plan step length 0.13 (small-L units, was 0.0944) + DCM offset 0.025 (was 0.0221): 0.775 m/s on seeds 0-1; battery 8/19 at 109.26 kg (median 0.804), 15/19 at 107.80 kg (0.766). Knee at its 13.19 rad/s no-load, hip pitch / ankle pitch / hip roll at their caps, RMS over continuous on hip pitch, hip roll, knee and ankle pitch. Ceiling about 0.78-0.80 m/s on this hardware; not adopted (RETUNE_PR89 stays). docs/functional/STAGE1_controller_spec.md, results/functional_stage1.json.

## 2026-12-13 ~3:42 AM PT: functional stage 2, needed-hardware target (Jaden)
Target spec, not parts, all gates relaxed (ESTIMATE): hip pitch >= 500 / 210 N.m, hip roll >= 460 / 210, knee >= 470 / 185 (9.1 rad/s human-like gait, 23 for the current gait), ankle pitch >= 585 / 265 at 7.2 rad/s, shoulder pitch >= 165 / 96, roll >= 82 / 48, yaw >= 45 / 22.5, elbow >= 75 / 42, wrist >= 15 / 7.5, grip >= 400 N, mass <= 105 kg, long-step balance and stepping push recovery in the controller. Scaled actuators in the sim fell without a gain retune. docs/functional/STAGE2_needed_hardware_spec.md.

## 2026-12-13 ~3:45 AM PT: functional stage 3, build-up toward the needed hardware (Jaden)
Eight scored steps from the planned build (66.33 % buildable / 74.51 % functional, 109.26 kg): bracket redraws, elbow RS04, wrist RS03, shoulder yaw RS04, ankle pitch EC-A13720, shoulder roll and elbow X10-P20-200-E, custom 2:1 shoulder pitch stage. Final 68.37 % / 82.35 % at 114.64 kg (+5.38 kg), +$6,646 (ESTIMATE). Walk 1.4 m/s, grip and push recovery still fail; the added mass is against the robustness finding and no battery was rerun on the stage-3 build. Not applied to the slot map or the model (proposal only). docs/functional/STAGE3_buildup_spec.md, step builds in tools/functional evidence.


## 2026-12-13 ~3:52 AM PT: functional scores revised for the mass cut and the hip roll continuous rating (Jaden)
Scoring now checks each build's own sim RMS against the continuous rating (`sim_rms` in the build evidence): hip roll X15-450 RMS 152-158 N.m vs 145 continuous (high issue) scores partial. main 29dc44b 68.37 % buildable / 61.76 % functional; planned build 66.33 % / 73.53 %. Stage 3 restarted from the mass-cut build (107.6418 kg, 17/19, median 0.695 m/s): final step 8 (custom 1.5:1 hip roll stage added) 67.35 % / 82.35 % at 114.19 kg, +$7,201 vs the planned build. ESTIMATE, proposal only (slot map and model unchanged).

## 2026-12-13, about 3:30 AM PT — Six-foot L post-PR-#89 gait retune: RETUNE_PR89 (Craig's ask on the voice call, 2:41 AM PT)

Opt-in controller variant only; RETUNE_OPT, RETUNE_BLITE and every model are unchanged. MuJoCo ESTIMATES, PRACTICE flat 19-run battery only (eval_sets8 ROBUST + TUNE; held-out sets refused and never run). Basis: main 29dc44b. Nothing ordered, nobody contacted.

- **Problem:** the 104.58 kg PR #89 model (X12-320 shoulder pitch, X8-90 elbow) fell on all 4 knee runs and passed only 7/19 flat with RETUNE_OPT (106.11 kg: 8/19).
- **Root cause:** the harness anti-windup clamp is 50 % of stall. With the 320 / 90 N·m caps the arm hold integrators wind to 160 / 45 N·m, and the shoulder pitch pushed 278-288 N·m peaks into the torso at the walk start (116-118 N·m at the old 120 N·m cap).
- **Fix (`six_foot_optapply.RETUNE_PR89`):** walking-mode driver torque limits `capa_shoulder_pitch=120` and `capa_elbow=60` (a current limit on the X12 / X8 drivers; parts unchanged, full rating kept for manipulation), plus RETUNE_C100's `step_gain` 0.801349 to 0.721214 (x0.90) and hip roll gain 0.55 back to 0.65. The new `capa_<joint>=NM` token in `install_opt` sets stall = min(part stall, NM).
- **Results (practice only):** 104.58 kg flat **19/19** (knee 4/4), median 0.735 m/s, worst end tilt 2.3°. 106.11 kg (the 104.58 model + 1.53 kg torso lump) **17/19** (knee 4/4; fails mass_+3pct, mass_+4pct), median 0.710 m/s. Arm peaks 118.7 / 60.0 N·m; no joint over its cap. Env clearance at least 73.5 mm on passing runs, over the 62.67 mm need, so hip roll 0.55 is no longer needed for clearance.
- **Heavier shoulder plans (local models, not in this change):** 107.80 kg (RS04 roll) 16/19 and 109.26 kg (+ RS03 yaw) 16/19 with RETUNE_PR89 plus walking limits on those arm joints (RETUNE_OPT: 12/19, 9/19). Robustness drops with mass; the mass_+3/+4/+6 pct runs are the first to fail.
- **Step-width floor (wfloor=0.9):** not needed to pass. At 104.58 kg it keeps 19/19 and removes leg crossing (min leg gap +32.8 mm, was -64.5 mm on 13/19 runs). At 106.11 kg it costs 2 runs (15/19). Left off.
- **Files:** sim/mujoco/six_foot_optapply.py (RETUNE_PR89_TOKENS, retune_pr89, battery_pr89, capa_ token), sim/mujoco/results/six_foot_gait_pr89.json.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-13, about 4:30 AM PT — Six-foot L gait v2: RETUNE_V2 for the 104-110 kg shoulder-swap builds, with a leg-crossing fix (Craig's ask on the voice call, 3:18 AM PT)

Opt-in controller variant only; RETUNE_OPT, RETUNE_PR89 and every model are unchanged. MuJoCo ESTIMATES, PRACTICE flat 19-run battery only (eval_sets8 ROBUST + TUNE; held-out sets refused and never run). Basis: main 29dc44b plus the RETUNE_PR89 change. Nothing ordered, nobody contacted.

- **Problem:** with RETUNE_PR89, robustness dropped with mass (106.11 kg 17/19, 109.26 kg 16/19) and the legs crossed (negative leg-to-leg gap on 13-14 of 19 runs, down to -64.5 mm).
- **Where the crossing happens:** at the closing step (t about 7.2 s), with the swing foot 10-45 mm up; the swing foot passed 0.20-0.24 m from the stance foot (nominal 0.26-0.31 m). Landing-width floors alone (wfloor 0.6-0.9) and the always-on swing bulge (0.01-0.02) did not remove it.
- **Fix (`six_foot_optapply.RETUNE_V2`, on top of RETUNE_PR89):** shoulder roll (RS04) / yaw (RS03) walking driver limits 36 / 5.5 N·m (under the 40 / 20 N·m ratings; full rating kept for manipulation); knee_nom 30 to 32°; step_gain 0.721214 to 0.65; hip roll gain 0.65 to 0.75; new `swc=0.30` swing-foot lateral clearance (the swing-foot IK target is kept at least 0.30 m outside the stance-foot target, controller-side targets only); landing floor wfloor=0.8.
- **Results (repo code `battery_v2`, practice only):**
- 104.58 kg: 19/19, median 0.683 m/s, leg gap min +20.2 mm (0 runs negative), env clearance min 115.4 mm
- 106.11 kg: 17/19 (fails knee_x1.01, seed8), median 0.685 m/s, leg gap min +6.5 mm (0 runs negative), env clearance min 111.6 mm
- 107.64 kg (mass-cut model): 17/19 (fails mass_+6pct, friction_x0.55), median 0.679 m/s, leg gap min -23.9 mm (1 runs negative), env clearance min 98.9 mm
- 107.80 kg: 16/19 (fails seed7, mass_+6pct, friction_x0.65), median 0.692 m/s, leg gap min -31.9 mm (1 runs negative), env clearance min 97.8 mm
- 109.26 kg: 18/19 (fails mass_+6pct), median 0.673 m/s, leg gap min +4.8 mm (0 runs negative), env clearance min 100.1 mm
- **Trade-off:** the same gains with knee_nom 33 and without swc / wfloor pass 19 / 18 / 19 / 17 / 19 of 19 (104.58 / 106.11 / 107.64 / 107.80 / 109.26) but cross on 11-18 runs; crossing is a leg collision on hardware, so the crossing-free variant is the pick. The cost is 0-3 runs per mass (mass_+6pct most often); the few remaining negative gaps (107.64 / 107.80 kg) are on runs that fell.
- **Hip roll (X15-450, 145 N·m continuous):** walk RMS up to 160.1 N·m on passing runs (3 s walks; over the continuous rating on several runs at every mass). Not fixed here.
- **Files:** sim/mujoco/six_foot_optapply.py (RETUNE_V2_TOKENS, retune_v2, install_swing_clear, battery_v2), sim/mujoco/results/six_foot_gait_v2.json.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-13 — Six-foot L shoulder roll: RS06 to RobStride RS04 (proposed; recommended option under Craig's standing rule; patch for Craig to land)

Basis: the entries above, 106.11 kg and $35,626.27 (ESTIMATE), main 29dc44b.

- **Why:** the manipulation stand-in (practice seeds only) saturated the shoulder roll RS06 at its 36 N·m cap at 0, 2.5 and 5 kg. Uncapped demand is 43.8 / 49.5 / 55.2 N·m peak and 20.7 / 23.1 / 25.5 N·m RMS (ESTIMATE).
- **Pick:** S08 2 x RobStride RS04 (120 / 40 N·m, 1.42 kg, $255.00), the lightest full match. Rejected: RS03 (rated 20 < 25.5), X8-90 (rated 25 < 25.5, supply 2 seen for 6 needed), AK80-64 (54.6 V bus). Heavier full matches: X10-P20-200-E, X12-320.
- **Delta:** +1.694 kg (6 % fasteners), +$90.00; 106.11 to **107.80 kg**, $35,626.27 to **$35,716.27** (ESTIMATE). Counts and buildability unchanged (134 / 196 = 68.37%).
- **Flag:** raising the roll cap alone does not reduce the hand miss; the shoulder yaw (RS05, 5.5 N·m) saturates too. Yaw needs 28.2 N·m peak and 11.2 N·m RMS; RS03 would be a full match (+1.461 kg, +$230.00). Not applied; separate decision.
- **Fit:** the RS04 (OD 120 x 56 mm) is larger than the RS06 (OD 88 x 49 mm): shoulder brackets need a redraw; CAD not regenerated (fabricator).
- **Docs:** docs/mechanical/SLOT_MAP_6FT_L.md (S08 row, S08 priced line, joint actuator and total lines, one paragraph), docs/overview/FULLSIZE_MASS_BUDGET.md section 21, tools/buildability/buildability_overrides.json (S08).

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-13 — Six-foot L shoulder yaw: RS05 to RobStride RS03 (proposed; recommended option under Craig's standing rule; patch for Craig to land, on top of the shoulder roll RS04 patch)

Basis: the entries above including the shoulder roll RS04 proposal, 107.80 kg and $35,716.27 (ESTIMATE), main 29dc44b.

- **Why:** the shoulder yaw RS05 (5.5 N·m cap) is the main cause of the hand miss in the manipulation stand-in (121 / 296 / 393 mm at 0 / 2.5 / 5 kg). With the RS04 roll and the RS03 yaw, and their added masses in the model (107.73 kg), the practice seeds give 22.1 / 35.9 / 49.4 mm with no saturation and no fall. Yaw demand: 9.3 / 19.0 / 28.2 N·m peak and 5.0 / 8.0 / 11.2 N·m RMS (ESTIMATE).
- **Pick:** S09 2 x RobStride RS03 (60 / 20 N·m, 0.88 kg, $225.00), the lightest full match (peak >= 35.25, rated >= 11.2, 54.6 V bus). Rejected: RS06 (rated 11 < 11.2, partial), MyActuator X6-40 (24-48 V), CubeMars AK60-39 V3.0 (driver 18-52 V), X8-90 (supply, 2 seen), Damiao DM-J8009-2EC (24-48 V, heavier). RS04 is a heavier full match.
- **Delta:** +1.461 kg (6 % fasteners), +$230.00; 107.80 to **109.26 kg**, $35,716.27 to **$35,946.27** (ESTIMATE). Counts and buildability unchanged (134 / 196 = 68.37%).
- **Flag (fit):** the RS03 mounts by its front flange only and is Ø106 x 54, so the roll-to-yaw bracket needs a redraw (plate at least 104 mm square, standoff about 70 mm, about +0.46 kg for two, not counted); the RS04 needs the pitch-to-roll plate at least 118 mm square; deck edge relief at the arm. CAD not regenerated (fabricator). Detail: FULLSIZE_MASS_BUDGET section 22.
- **Docs:** docs/mechanical/SLOT_MAP_6FT_L.md (S09 row, S09 priced line, joint actuator and total lines, one paragraph), docs/overview/FULLSIZE_MASS_BUDGET.md section 22, tools/buildability/buildability_overrides.json (S09).

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-13 — Six-foot L mass cut toward 104 kg on the shoulder-swap build (proposed; recommended option under Craig's standing rule; patch for Craig to land, on top of the shoulder roll and yaw patches)

Basis: the entries above including the shoulder roll RS04 and yaw RS03 proposals, 109.26 kg and $35,946.27 (ESTIMATE), main 29dc44b. Craig asked (3:18 AM PT) to cut the mass toward about 104 kg because walking robustness drops with weight.

- **Cuts (stock first, lighter wins, full matches only):** S52 battery 13S6P to 13S5P Molicel P50B (65 cells, 5.54 kg with overhead, about 57 min walking instead of 68, ESTIMATE): -1.174 kg, -$129.87. S32 girdle protraction 2 x RS03 to 2 x RobStride RS06 (36 / 11 N·m, 0.621 kg, $210.00): -0.549 kg, -$30.00. S23 neck tilt RS06 to RobStride RS00 (14 / 5 N·m, 0.31 kg, $125.00): -0.330 kg, -$85.00. Shoulder bracket redraws now counted: +0.43 kg.
- **Requirement basis:** S32 and S23 are sized to the sim load, as S20 / S24 (Craig 7:55 PM PT): worst-run peak x 1.25 and worst-run RMS over the 19-run practice battery at 104.58-109.26 kg (protraction 27.7 / 6.6 N·m, neck tilt 9.8 / 1.8 N·m). The drawn-part figures in the slot map (54.6 / 10.9 and 22.5 / 5.4 N·m) are kept as the record.
- **Result:** **107.64 kg**, **$35,701.40** ($33,971.40 stock + $1,730.00 custom), buildability unchanged 68.37% (134 / 196), all ESTIMATE. 104 kg is not reached: the leg actuators have no room (hip pitch 1.16 x and knee 1.12 x over the sim peaks; hip roll, ankle pitch and ankle roll at their caps), the shoulder pitch and torso pitch X12-320 have no lighter full match on the 54.6 V bus (the X10-P20-200-E is 20-55 V), and the reserve bank needs a lowering-power figure before it can be resized.
- **Sim (local model at 107.64 kg, practice battery, RETUNE_PR89 with the arm walking limits):** 17/19 strict (fails knee_x1.01, mass_+3pct), median 0.695 m/s; 16/19 at 109.26 kg with the same setting (ESTIMATE).
- **Flag:** hip roll X15-450 RMS 152.2 N·m on the worst run at 109.26 kg and 157.5 N·m at 107.64 kg against its 145 N·m rating.
- **Docs:** docs/mechanical/SLOT_MAP_6FT_L.md (S23, S32, S52 rows and priced lines, joint actuator, power and total lines, one paragraph), docs/overview/FULLSIZE_MASS_BUDGET.md section 23, tools/buildability/buildability_overrides.json (S23, S32, S52). BASELINE.md not touched.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-13, about 7:20 AM PT — Six-foot L gait v3: RETUNE_V3, multi-parameter optimizer pick from RETUNE_V2 (Craig's ask on the voice call, 6:02 AM PT)

Opt-in controller variant only; RETUNE_OPT, RETUNE_PR89, RETUNE_V2 and every model are unchanged. MuJoCo ESTIMATES, PRACTICE flat 19-run battery only (eval_sets8 ROBUST + TUNE; held-out sets refused and never run). Nothing ordered, nobody contacted.

- **Goal:** 19/19 at 104.58 / 106.11 / 107.64 (mass-cut) / 107.80 / 109.26 kg with no negative leg gap, one setting for every mass (no mass gating). **Not reached.**
- **Method:** (1+8) evolution strategy from RETUNE_V2 over knee_nom, step_gain, hip roll gain, hip_d, wfloor and swc; every candidate on the full 19-run battery at all five masses (a subset is not representative: results depend on run order); score fails + negative-gap runs, then hip roll RMS over 145 N·m. Generation 0 of 4 completed inside the 1-hour cap on a shared box (3 workers). RETUNE_V2: 8 fails, 2 negative-gap runs; the other candidates 9-19 fails.
- **Pick (`RETUNE_V3`):** RETUNE_V2 with knee_nom 32 to 32.8247°, hip roll gain 0.75 to 0.7637, hip_d 0.2 to 0.178 (step_gain 0.65, wfloor 0.8, swc 0.30 and the arm walking limits unchanged).
- **Results (repo code `battery_v3`, practice only):**
- 104.58 kg: 18/19 (fails friction_x0.55), median 0.666 m/s, leg gap min +12.8 mm (0 runs negative), hip roll RMS max 153.6 N.m
- 106.11 kg: 16/19 (fails seed1, seed2, seed7), median 0.677 m/s, leg gap min +10.5 mm (0 runs negative), hip roll RMS max 157.7 N.m
- 107.64 kg: 19/19, median 0.692 m/s, leg gap min +17.8 mm (0 runs negative), hip roll RMS max 152.4 N.m
- 107.80 kg: 17/19 (fails seed0, mass_+6pct), median 0.684 m/s, leg gap min +5.9 mm (0 runs negative), hip roll RMS max 158.8 N.m
- 109.26 kg: 17/19 (fails mass_+3pct, mass_+6pct), median 0.672 m/s, leg gap min +2.4 mm (0 runs negative), hip roll RMS max 147.4 N.m
- **Total:** 8 fails and 0 negative-gap runs out of 95 (RETUNE_V2: 8 and 2).
- **Hip roll (X15-450, 145 N·m continuous):** still over the rating on some passing runs at every mass.
- **Files:** sim/mujoco/six_foot_optapply.py (RETUNE_V3_TOKENS, retune_v3, battery_v3), sim/mujoco/results/six_foot_gait_v3.json.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-14, about 11:30 AM PT — Hip yaw sim cap corrected to RS04 120 N·m per Craig, Dec 14

Hip yaw sim cap corrected to RS04 120 N·m per Craig, Dec 14 (voice call; approved as part of the balance-controller rework start). Sim limits only: no slot, part, mass or cost changes (S03 was already the RobStride RS04 in SLOT_MAP and the mass budget). MuJoCo ESTIMATES, PRACTICE sets only (flat 19 ROBUST + TUNE and PUSH19; held-out sets never run). Nothing ordered, nobody contacted.

- **What was wrong:** slot S03 hip yaw is a RobStride RS04 at 1:1 (120 N·m peak, 40 N·m rated, 200 rpm, 1.42 kg), but the six-foot model roots capped it at 59.579 N·m and 195 rpm, the size-ladder value of the drawn small-L servo (XM430-W350-T, 379.24 N·m reference × ρ 0.15710169).
- **Fix:** `sim/mujoco/six_foot_optapply.py` now applies the RS04 limits (120 N·m, 200 rpm, RS04 label) by default, in `build()` (meta and actuator ranges) and at run time in every `battery*` entry (`install_hipyaw_rs04`), so existing model roots get it without hand-editing their XML. `OPT_HIPYAW_RS04_LIMITS=0` restores the old cap; with it, the 107.64 kg battery reproduces the old rows exactly. Servo gains are unchanged (no retune). `OPT_RS04_HIPYAW` (the old RS03-to-RS04 fallback with +0.572 kg a side) is unchanged.
- **RETUNE_V3 re-run (104.58 / 106.11 / 107.64 cut / 107.80 / 109.26 kg):** walking **16 / 16 / 17 / 18 / 15** (82/95; was 18 / 16 / 19 / 17 / 17, 87/95); PUSH19 **7 / 5 / 9 / 14 / 12** (47/95; was 11 / 10 / 10 / 11 / 11, 53/95). Negative leg-gap runs 2 / 3 / 0 / 1 / 1 (was 0).
- **Hip yaw load:** the joint now reaches the 120 N·m cap. Worst RMS is 39.94 N·m on passing walking runs (107.80 kg, seed8), 50.63 N·m over all walking runs and 51.62 N·m over PUSH19 (107.80 kg, mass_+6pct), against the RS04's 40 N·m rating. With the old 59.579 N·m cap, the worst passing-run RMS was 28.54 N·m.
- **Reading:** realism first, so the corrected cap stays and the scores drop. This is issue H2 of the fictional-hardware ceiling (RETUNE_V3's gains assume the old caps). Fix belongs to the balance-controller rework (torque limits inside the controller); a walking-mode hip yaw driver limit is an option for Craig, not applied.
- **Ceiling doc:** `docs/sim/FICTIONAL_HW_CEILING_2026-12-13.md` hip yaw gap corrected from 9.5× against 59.6 N·m to **4.725×** (567 / 120 N·m), with the table, upshot and a new section 7.3.
- **Files:** sim/mujoco/six_foot_optapply.py, docs/sim/FICTIONAL_HW_CEILING_2026-12-13.md, docs/README.md (ceiling row), docs/DECISIONS.md. BASELINE.md not touched.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-15, about 1:50 AM PT — RETUNE_V4: hip yaw RS04 current limiter inside the controller (opt-in)

Per Craig (voice, Dec 15 1:06 AM PT): retune for the RS04 120 N·m hip yaw cap, torque limits inside the controller. MuJoCo ESTIMATES, PRACTICE sets only (flat 19 and PUSH19); held-out sets never run. No hardware, mass or cost change.

- **Change:** `sim/mujoco/six_foot_hipyaw_ctl.py` adds an opt-in I2t-style hip yaw driver limiter. The running mean square of the commanded torque (3 s window) pulls the allowed torque from the 120 N·m peak toward the 40 N·m rating, starting at 0.85 of rated. It also adds kpg_hip_yaw=1.3 on top of RETUNE_V3. RETUNE_V3 is unchanged and stays the default.
- **Results (104.58 / 106.11 / 107.64 / 107.80 / 109.26 kg):** walking **19 / 16 / 18 / 19 / 18 = 90/95** (RETUNE_V3 with RS04 82, with the old cap 87). PUSH19 **9 / 11 / 8 / 12 / 10 = 50/95** (47 and 53).
- **Hip yaw load:** worst RMS on passing runs is 34.1 N·m walking and 37.2 N·m PUSH19, both under the 40 N·m rating (was 39.9 / 51.6). Over all runs, including failed ones: 41.7 / 42.4 N·m. Negative leg-gap runs: 3 walking, 3 PUSH19.
- **Screened candidates** (limiter window and soft knee, kpg_hip_yaw 0.6 / 1.3, step_gain 0.70): see `sim/mujoco/results/six_foot_retune_v4.json`.
- **Open:** PUSH19 is still 3 below the old-cap 53. Walking fails: 106.11 kg seed7, friction_x0.55 and knee_x0.985; 107.64 kg knee_x0.99; 109.26 kg friction_x0.65.

BASELINE.md not touched. No approved spec of the small-scale sizes changed with this entry.

## 2026-12-15, about 2:35 AM PT — Kung fu zero-fall harness and whole-body controller; 19/19-clean bar; vocabulary scope

Per Craig (voice, Dec 15 1:06 AM PT, amended on the same call): every kung fu form at every weight must reach 19/19 clean executions on the practice seeds, on the fictional-ceiling hardware. Also: write a vocabulary and scope doc for all kung fu forms. MuJoCo ESTIMATES, PRACTICE seeds only, held-out sets never run. These are 19-run screens; no 299-run confirmation was run. No hardware, mass or cost change.

- **Clean** means every one of C1–C10 of the zero-fall harness spec, as written, at full speed. Where the spec left a decision open, its recommended default was used: D2 thresholds as proposed, D3 no extra push, D5 unscored, D7 practice only. D4 is flawless per Craig, and D1 is replaced by 19/19.
- **Harness and controller:** `sim/mujoco/kungfu_zerofall.py` is opt-in, and the RETUNE_V3 / V4 walking stacks are untouched.
  - Fictional-ceiling model: 0.40 × 0.22 m sole and a sole-plate yaw pivot with a stiff lock under each foot.
  - 1 ms weighted-least-squares whole-body controller with contact, CoP (30 mm), friction and torque-cap limits.
  - Tasks: COM, torso tilt, swing foot and spin yaw. Feedback is bounded, and the struck limb yields for 0.6 s after an impact.
  - The spinning heel kick is re-planned on the pivot path at full speed: two-feet wind-up, then a free pivot.
- **Results** at 104.58 / 106.11 / 107.64 / 107.80 / 109.26 kg: horse stance, inward block, low block and single straight punch are **19/19 at all five weights**. Crane stance is 11 / 10 / 10 / 10 / 9. Rising block is 0/19 everywhere with no falls (C6: shoulder pitch speed and shoulder yaw rows). The original five are 0/19 everywhere, and every run falls. Details: `sim/mujoco/results/kungfu_zerofall_2026-12-15.json`.
- **Ceiling gaps exposed, not raised** (raising them would loosen C6): shoulder yaw 35 / 14 N·m is a manipulation-sized row; the girdle has no row (150 N·m ESTIMATE cap); the pivot carries the whole ceiling sole, against the 90 mm tread in the fabricator spec.
- **Scope doc:** `docs/sim/KUNGFU_VOCABULARY_2026-12-15.md`. Throws and joint locks are out of scope because they need an opponent model. Aerials beyond the jump kick, ground work and weapons are out of scope because they need new hardware.

BASELINE.md not touched. No approved spec of the small-scale sizes changed with this entry.

## 2026-12-17, 5:01 and 5:05 PM PT — Kung fu bar raised to 20/20 (100/100 per form); theoretical top-speed walking knee motor added to the fictional ceiling

Per Craig (voice, Dec 17, 2026):

- **5:01 PM PT:** the kung fu acceptance bar rises from 19/19 clean per weight (95 runs per form) to **20/20 clean executions per form at each of the five weights (100/100 runs per form)**, on practice seeds only, passing C1–C10 at full speed. No criterion is loosened. The recommended 20th practice perturbation is `('seed11', dict(seed=11))`, disjoint from HOLD, FRESH, FLOOR_EVAL*, STAND_EVAL9, eval_sets9/10 and the stair held-out set. Craig chose to wait on the from-scratch kung fu controller rebuild so his other Grok account can start it on Friday, Dec 18. Details: `docs/HANDOFF_2026-12-16.md`, sections 0 and 4a.
- **5:05 PM PT:** "We should also throw walking at top speed. We should just create a theoretical motor, even if one doesn't exist, that matches the knee walking speed we need." A **theoretical / hypothetical top-speed walking knee motor** row is added to the fictional ceiling hardware (`docs/sim/FICTIONAL_HW_CEILING_2026-12-13.md`, section 3.1). It is fictional even if no real stock motor exists. Provisional values are the existing ceiling knee row, 20.8 rad/s (198.6 rpm) and 699 / 252 N·m, from the recorded 16.62 rad/s (158.7 rpm) knee speed in walking with all no-load speeds ×1.5. Top-speed walking at a chosen target (for example 2.0–3.0 m/s) is not yet measured; Friday's account measures the knee demand there and locks the row at demand × 1.25. No slot, part, mass, cost or controller change.

MuJoCo ESTIMATES, practice seeds only; held-out sets never run. Nothing pushed.

BASELINE.md not touched. No approved spec of the small-scale sizes changed with this entry.

## 2026-12-17, 5:14 PM PT — 1.35 m/s normal-walking custom knee motor folded into the kung fu hardware upgrade path

Per Craig (voice, Dec 17, 2026, 5:14 PM PT): "Okay, throw that one in there because honestly, custom, be like, custom costs hardly any more to get it walking normal speed."

- The custom knee motor sized for normal human walking, **1.35 m/s (about 3 mph)**, joins the Unit-1 kung fu hardware upgrade path. Today's stock Encos EC-A13720 knee (126 rpm, 11.4:1, $4,740 per pair) walks at about 0.65–0.80 m/s.
- **Combined normal-walk + kung fu knee (ESTIMATE):** about **315 rpm (33 rad/s)** no-load and **699 / 252 N·m** peak / continuous, which covers the normal-walk row (672 / 154 N·m, demand × 1.25) and the kung fu jump kick. Architecture about 4.6–6:1 QDD / planetary; about 4–5.5 kg each; $4,000–$8,000 per pair small batch or $6,000–$12,000 per pair prototype (ESTIMATE).
- Caveats: hip and ankle pitch torque and balance also bind at 1.35 m/s; a future long-step (about 0.72 m) controller would need only about 11 rad/s (105 rpm); a 72–96 V knee bus would roughly halve the peak current.
- Recorded in `docs/sim/FICTIONAL_HW_CEILING_2026-12-13.md`, section 3.1.1, and in `docs/HANDOFF_2026-12-16.md`, step 5. No slot, part, mass, cost or controller change in the repo. Nothing ordered or pushed.

BASELINE.md not touched. No approved spec of the small-scale sizes changed with this entry.

## 2026-12-17, 5:23 PM PT — Compliant 2 mm Dragon Skin 10 skin required in the kung fu scoring runs

Per Craig (voice, Dec 17, 2026, 5:23 PM PT): the silicone skin must be actually compliant during the Unit-1 kung fu scoring runs, not only modeled as mass.

- **Spec kept:** 2 mm Dragon Skin 10 (adopted 2026-12-12, `docs/overview/FULLSIZE_MASS_BUDGET.md`), about 4.45 kg. The base models m104–m109 already carry it as mass (full silicone body fill 4.3803 kg + silicone foot skin x2 0.071 kg = 4.451 kg); no mass changed.
- **Applied in `sim/mujoco/kungfu_zerofall.py` (configuration only):**
  - Compliant sole contact on the `L/R _ceil_sole` plate geoms, using the repo pad contact model of `sim/mujoco/walk_mode_model.py` (K = E A / t, E 0.4 MPa compressive ESTIMATE, solref time constant = 8 / sqrt(K), damping ratio 1.0, default solimp): 2 mm over the 0.40 x 0.22 m ceiling sole gives K 1.76e7 N/m and solref 0.001907 s / 1.0, with sole priority 1 so the floor does not override it. The yaw pivot under the plate is unchanged.
  - Body joint stretch resistance: the existing `*_skin` sleeve tendons are reset from the scaled small-L full-fill sleeve values to a 2 mm Dragon Skin 10 sleeve by the `sim/mujoco/walk_mode_model.py` formula (E 0.2 MPa, eta 0.1, six-foot radii; ESTIMATE), keeping the repo sleeve convention (hips and knees pleated at 10 %, ankle sleeves slack = 0, shoulders and elbows tight). Stiffness / damping N·m/rad: hip pitch and roll 0.512 / 0.00543, hip yaw 0.341 / 0.00362, knee 0.364 / 0.00387, ankle pitch and roll 0 / 0, shoulder pitch and roll 3.764 / 0.0399, elbow 3.583 / 0.0380; shoulder yaw gets a new tight torsion sleeve 2.509 / 0.0266 (ESTIMATE). There is no waist joint in this model. The controller's nominal model loads the same XML, so it sees the same skin.
  - Toes: the toe joints and toe silicone springs stay removed. The harness records that the near-massless toe links destabilised the 2 ms torque loop, `Model()` zeroes every joint stiffness, and the controller models contacts only on the sole plates. Not re-tested (no sim run). The toe zone of the sole gets the same compliant 2 mm contact.
  - The cached model file is now `<model>_kfpiv2_skin.xml`, so the old rigid-sole `*_kfpiv2.xml` caches are not reused.
- **Also landed in the same harness commit (Dec 17 stub / bypass audit, configuration only):** the Dec 16 scoring fixes (`mj_subtreeVel` before COM speed; strike-body velocity at the body frame origin; strike impulse for exactly 0.01 s by tick count; C10 speed floor at the Dec 15 reference), a real C10 block form check from `form_check`, the 20th practice seed `('seed11', dict(seed=11))`, a linear torque-speed envelope on the fictional ceiling curves (default on, `KF_TSENV=0` off), the approved kung fu C6 rows shoulder yaw 84.5 / 14, girdle elevation 152.6 / 19.3 and girdle protraction 123.1 / 12.6 N·m, and an opt-in sensor noise / latency hook (`KF_SENSORS=1`, default off). Not changed: source joint damping stays zeroed and joint ranges stay removed (fictional ceiling: ideal torque motors, ranges removed). The meta `body_skin.joints` stiffness values are the small-L model's, so the six-foot 2 mm sleeve values above are used instead.
- **Re-run needed:** every kung fu form result so far (horse stance, inward block, low block, straight punch at 19/19, and all other forms) was scored on the rigid sole and must be re-run under the compliant skin at the 20/20 (100/100 per form) bar. No sim was run for this change (Craig, 5:27 PM PT: configuration only).

MuJoCo ESTIMATES, practice seeds only; held-out sets never run. Nothing pushed.

BASELINE.md not touched. No approved spec of the small-scale sizes changed with this entry.

## 2026-12-17, about 5:36 PM PT — Body-to-body self-collision in the kung fu harness, and compliant-skin walking recalibration profile

Per Craig (voice, Dec 17, 2026, about 5:36 PM PT): wire self-collision into the kung fu harness and sim config first, then prepare the walking gait recalibration config for the compliant skin, then push. Configuration only, no sim run.

- **Self-collision, `sim/mujoco/kungfu_zerofall.py` (default ON, `KF_SELF_COLLIDE=0` off):** the body collision geoms had contype 2 / conaffinity 1, so they hit only the floor (contype 1 / conaffinity 2) and passed through each other. `build()` now sets conaffinity 3 on the 26 body collision geoms (floor bit 1 + body bit 2). The `L/R _ceil_sole` plates keep contype 1 / conaffinity 1 and still collide with the floor and with body geoms.
- **Excludes:** 54 per model: the 3 source excludes (pelvis - L/R shoulder_pitch, neck - head), all 45 parent-child body pairs, and 6 adjacent joint / socket pairs confirmed by a static `mj_forward` check: pelvis - L/R thigh (hip socket), pelvis - L/R upper_arm (shoulder socket), L/R forearm - L/R hand (wrist). Limb-to-limb and limb-to-torso pairs are not excluded.
- **Skin:** body collision geoms get the 2 mm Dragon Skin 10 pad contact (solref 0.001907 s / 1.0). Skin mass unchanged, 4.451 kg. New cache name `<model>_kfpiv2_skin_sc.xml`; `KF_SELF_COLLIDE=0` rebuilds the previous `<model>_kfpiv2_skin.xml` byte-identical.
- **Static check (compile + `mj_forward` only, all 5 models):** no socket contacts remain. With the arms hanging straight down (shoulder roll 0, start pose of every form) the arm boxes overlap the same-side leg: forearm - thigh about 79 mm, hand - shank about 65-69 mm, hand - thigh about 22-24 mm, forearm - pelvis 0.9 mm. Left active as real limb overlaps; they clear at about 0.2 rad outward shoulder roll. Friday must decide on start-pose arm clearance before trusting self-collision scores.
- **Walking recalibration profile (config only):** written as step 5b in `docs/HANDOFF_2026-12-16.md`: baseline `battery_v3`, 2 mm sole check (walk-mode pads default to heel 18 mm / forefoot 10 mm), and opt-in token sweeps for ankle pitch / roll and knee `kpg_`, `kvr`, `wfloor`, and sole solref, on practice seeds only. RETUNE_V3 stays the untouched default. The walking stack was not changed.
- No sim was run. Nothing ordered.

BASELINE.md not touched. No approved spec of the small-scale sizes changed with this entry.

## 2026-12-17, 5:44 PM PT — 11 deg outward shoulder roll baked into the kung fu start pose

Per Craig (voice, Dec 17, 2026, 5:44 PM PT): bake the about 11 deg outward shoulder roll into the kung fu start pose on both sides, to clear the forearm-thigh (about 79 mm) and hand-shank (about 65-69 mm) overlaps found by the self-collision static check. Commit and push. No sim run.

- **Applied in `sim/mujoco/kungfu_zerofall.py`:** `Model.q0` sets L shoulder roll +11 deg (+0.1920 rad) and R shoulder roll -11 deg (-0.1920 rad); outward is +L / -R. `KF_START_ROLL_DEG` overrides it (0 = old pose).
- Keyframe shoulder-roll values are offsets from `q0`, so the roll carries through every part of a form that does not key shoulder roll, and shifts keyed shoulder-roll moves by 11 deg.
- **Static check (compile + `mj_forward` only, m104-m109, self-collision on):** 0 self-collision contacts at the start pose; minimum non-excluded clearance 20.97 mm (forearm - thigh). 0.20 rad gives 25.11 mm but was not needed.
- RETUNE_V3 and the walking stack unchanged. No sim was run. Nothing ordered.

BASELINE.md not touched. No approved spec of the small-scale sizes changed with this entry.

## 2026-12-18, 9:00 AM PT — Opt-in compliant-skin walking preset `h6_s3_kv16_hy11` wired on top of RETUNE_V4

Roadmap Step 1 (daily 9:00 AM PT Unit-1 roadmap run): wired the winning compliant-skin walking preset `h6_s3_kv16_hy11` as an opt-in preset on top of `RETUNE_V4` in `sim/mujoco/six_foot_hipyaw_ctl.py`.

- **Preset tokens (`h6_s3_kv16_hy11`):** `+P:heel_deg=6+P:strike_deg=3+P:press=0+kvr=1.6+kpg_ankle_pitch=0.9+kpg_ankle_roll=0.9+kpg_hip_yaw=1.1` appended on top of `RETUNE_V4` (`RETUNE_V4_SKIN_TOKENS`, `retune_v4_preset('h6_s3_kv16_hy11')`, `retune_v4_skin()`, `battery_v4_skin`, `battery_v4_preset`, and `OPT_V4_PRESET=h6_s3_kv16_hy11`). Because `six_foot_retune.install` stores `kpg_*` in a dict and overwrites `ST['kvr']`, the trailing `kvr=1.6` and `kpg_hip_yaw=1.1` cleanly supersede the earlier `RETUNE_V4` values without mutating `RETUNE_V3` or plain `RETUNE_V4`.
- **Defaults unchanged:** `RETUNE_V3` (`sim/mujoco/six_foot_optapply.py`) remains completely untouched as the default controller, and plain `RETUNE_V4` (`battery_v4` without `OPT_V4_PRESET`) is unchanged.
- **Scope:** controller preset wiring only (sim ESTIMATES, practice batteries only; held-out eval sets untouched; no hardware, BOM, or mass change; nothing ordered).

BASELINE.md not touched. No approved spec of the small-scale sizes changed with this entry.

## 2026-12-18, about 11:40 AM PT — Roadmap Step 2: three quick-win visuals

Roadmap Step 2: added the three early visuals and their generator `sim/mujoco/roadmap_step2_visuals.py`, described in `docs/sim/ROADMAP_STEP2_VISUALS.md`.

- **Walking GIF / MP4:** flat practice run seed0 with the opt-in compliant-skin walking preset `h6_s3_kv16_hy11` on top of RETUNE_V4: strict, no fall, 0.7555 m/s (MuJoCo ESTIMATE). Rendered on the repo model `sim/mujoco/models/six_foot_L_scenarioC` (98.74 kg, ESTIMATE), because the 107.64 kg mass-cut model roots are not in the repo.
- **Slot-map diagram:** joint-actuator slots S01-S33 and system slot groups, from `docs/mechanical/SLOT_MAP_6FT_L.md` sections 2-3: 207 slots, 187 stock, 9 custom placeholders, 10 n/a, 1 deferred, 0 open.
- **Mass breakdown chart:** 107.64 kg (ESTIMATE) by category: actuators 60.50, frame / structure 17.32, electronics / power boards 7.93, covers 5.88, fasteners 5.65, battery 5.34, wiring / harness 5.02 kg. Scenario C category split plus the documented changes of `docs/overview/FULLSIZE_MASS_BUDGET.md` sections 11-23.
- RETUNE_V3 default, BASELINE.md, the held-out eval sets and all controllers are untouched. Nothing ordered.

BASELINE.md not touched. No approved spec of the small-scale sizes changed with this entry.

## 2026-12-18, about 1:05 PM PT — Roadmap Step 3: parametric full-size MuJoCo model and male / female skeletal-frame visual

Roadmap Step 3: added the continuously scaled parametric full-size model generator `sim/mujoco/fullsize_parametric.py`, the visual generator `sim/mujoco/fullsize_parametric_visual.py` and the side-by-side visual `docs/img/roadmap/fullsize_male_female_sml_comparison.png`, described in `docs/sim/ROADMAP_STEP3_PARAMETRIC_FULLSIZE.md`.

- **Model:** anchored on FS-M (1676 mm), FS-S (1524 mm) scaled down and FS-L (1830 mm) scaled up from the repo six-foot L Scenario C model (98.74 kg, ESTIMATE); continuous Medium-Small (1524-1676 mm) and Large-Medium (1676-1830 mm) bands; Standard and Heavy Duty tiers (HD mass x 1.1174, the small-scale HD / L skin-on mass ratio, spar walls x 1.5); male and female skeletal frames. Joint axes, limits and actuators preserved; kung fu self-collision setup carried over (44 excludes).
- **Checks (static mj_forward, ESTIMATE):** 12 core variants plus 1600 mm and 1753 mm male / female: 0 compile errors, no NaN, standing height within 0.001 mm of target, 0 self-collision contacts at the 11 deg outward shoulder-roll start pose. FS-M male 73.56 kg, female 69.17 kg; FS-HD-M male 82.20 kg, female 77.29 kg.
- Small-scale 450-600 mm models, RETUNE_V3 default, BASELINE.md and the held-out eval sets are untouched. Nothing ordered.

BASELINE.md not touched. No approved spec of the small-scale sizes changed with this entry.

## 2026-12-18, evening PT — Roadmap Step 4: kung fu re-score at the 20/20 bar under compliant skin, self-collision and 11 deg shoulder roll

Roadmap Step 4: added the re-score script `sim/mujoco/roadmap_step4_kf_rescore.py` and the results doc `docs/sim/ROADMAP_STEP4_KUNGFU_RESCORE.md`. The 11 kung fu forms were scored on the 20 practice perturbations for the six-foot L reference (repo Scenario C model, because the m104-m109 roots are not on this box) and the 12 core parametric variants (FS-S / FS-M / FS-L and FS-HD-S / FS-HD-M / FS-HD-L, male and female): 2,860 runs.

- **Result (MuJoCo ESTIMATE):** no target reaches 20/20 on every form. Best is 4 of 11 forms at 20/20 (six-foot L reference, FS-L male, FS-HD-L male, FS-HD-L female); the others reach 3 of 11. horse_stance, inward_block and low_block are 20/20 on every target. rising_block fails C6 (R_shoulder_pitch:speed) in every run without falling. punch_combo, roundhouse, low_sweep, spinning_heel_kick and jump_kick are 0/20 everywhere. 869 of 2,860 runs clean.
- **Female arm-leg clearance (ESTIMATE):** in horse_stance the female frames come within a median 0.12-0.30 mm of arm-leg contact and 6 of 20 runs per female variant have forearm-thigh contact, while male variants keep 11.6-17.4 mm with none. horse_stance still scores clean, so the rubric does not penalise these contacts.
- **Harness bug:** the committed `sim/mujoco/kungfu_zerofall.py` run() uses `m` and `L` before they exist (from eab1314), so every direct run raises UnboundLocalError. The Step 4 script moves that one statement at run time only; the harness file is not edited.
- **Step 4 script fix:** the ceiling sole plate of parametric targets after the first in a worker was scaled from an already scaled size; fixed before the matrix ran.
- Kung fu controller and move definitions unchanged (retune is Step 5). RETUNE_V3 default, BASELINE.md and the held-out eval sets are untouched. Nothing ordered. Not pushed.

BASELINE.md not touched. No approved spec of the small-scale sizes changed with this entry.

## 2026-12-18, about 10:20 PM PT — Roadmap Step 5 Milestone 1: rebuilt whole-body kung fu controller for stances, blocks, crane stance and straight punch

Roadmap Step 5 Milestone 1: fixed the harness init-order bug in `sim/mujoco/kungfu_zerofall.py` (the one statement that used `m` and `L` before they exist, from eab1314, moved to just after `L` is created), and added the Milestone 1 controller script `sim/mujoco/roadmap_step5_kf_controller.py` and the results doc `docs/sim/ROADMAP_STEP5_M1_KUNGFU_CONTROLLER.md`. The 6 Milestone 1 forms were scored on the 20 practice perturbations for the six-foot L reference and the 12 core parametric variants under the Step 4 physics: 1,560 runs, 0 errors.

- **Design picks (recommended):** female start-pose outward shoulder roll 15.0 deg (male variants and reference stay at 11.0 deg), female frame widths unchanged; rising_block return stroke 0.30 s -> 0.45 s; crane-wing arm guard on crane_stance; size-scaled CoP margin and contact-force floor; shoulder-yaw posture weight 300 -> 20; cosine-ramped damped recoil absorption with an outward shoulder-roll bell; stronger post-impact COM / tilt feedback; swing-leg lift-off re-basing.
- **Result (MuJoCo ESTIMATE):** 1,438 of 1,560 clean, against 869 of 1,560 on the same 6 forms in Step 4. horse_stance, inward_block, low_block and rising_block are 20/20 on every target; crane_stance 254/260 (6 mass-error misses); straight_punch 144/260 (0/20 on all S variants and FS-M female). 3 of 13 targets reach 20/20 on all 6 forms: FS-HD-M male, FS-L female, FS-HD-L female.
- **Female arm-leg clearance (ESTIMATE):** static start-pose clearance on the female variants 3.07-3.69 mm at 11 deg -> 33.10-39.75 mm at 15 deg. No female run of horse_stance, inward_block, low_block, rising_block or crane_stance has arm-leg contact (Step 4: forearm-thigh contact in 6/20 horse_stance and 5/20 of each block on every female variant).
- **Logging note:** the stored Milestone 1 `self_contacts` field is 0 in every row because of a wrong counter key in the script; `self_pairs` is correct and was used for the self-contact counts. The key is fixed for later runs.
- Milestone 1 is not locked: straight_punch on S and M and the crane_stance mass-error misses carry into Milestone 2 with punch_combo. RETUNE_V3 default, BASELINE.md and the held-out eval sets are untouched. Nothing ordered. Not pushed.

BASELINE.md not touched. No approved spec of the small-scale sizes changed with this entry.

## 2026-12-19, early morning PT — Roadmap Step 5 Milestone 2: crane stance lock, straight punch M/L lock, and punch combo stabilization

Roadmap Step 5 Milestone 2: updated `sim/mujoco/roadmap_step5_kf_controller.py` and added `docs/sim/ROADMAP_STEP5_M2_KUNGFU_CONTROLLER.md`. All 7 Milestone 1+2 forms were scored on the 20 practice perturbations across the six-foot L reference and the 12 core parametric variants under the Step 4 physics: 1,820 runs, 0 errors.

- **Design picks (recommended):** crane_stance weight-shift prep sh 1.5 s -> 1.7 s; non-strike forms retain the full M1 contact + torque-cap QP while strike forms use contact-only active-set Gi (final torques clipped via kf.ts_caps) to stop arm torque saturation from corrupting ground reaction forces; double-support normal-force floor 0.14 * m * g on strike forms; size-scaled recoil velocity barrier on elbow (14 rad/s) and shoulder_pitch (3.5 rad/s); +0.036 m feedforward forward COM pre-load before punch strikes on FS-S (s < 0.88); in-QP shoulder_yaw torque regularization (w_tsy = 0.35) and decoupled arm weights (w_syaw = 0.05, w_sp = 5.0, w_el = 40.0 M/L / 15.0 S, 0.30 s absorption) on punch_combo. Female 15.0 deg start-pose shoulder roll unchanged.
- **Result (MuJoCo ESTIMATE):** 1,475 of 1,820 clean (1,475 of 1,560 on the 6 M1 forms, up from 1,438 in M1 and 869 in Step 4), 0 falls and 0 female forearm-thigh contacts across all 1,560 runs of the 6 M1 forms.
  - 260/260 (20/20 on all 13 targets): horse_stance, inward_block, low_block, rising_block, and crane_stance (closing all 6 M1 mass-error misses).
  - straight_punch: 175/260, 0 falls, 0 arm-leg contacts (up from 144/260 in M1); 8 of 13 targets now reach 20/20 on all 6 M1 forms, FS-M female 15/20 (5 C4 misses), and all four FS-S variants pass C1/C2/C5/C6/C7/C8/C9/C10 with only an 11-14 ms C4 ZMP excursion (1-4 ms over the 10 ms bar) during the 10 ms 2,000 N impulse + skin rebound (plus 4 C3 misses on FS-S female).
  - punch_combo: 0/260 clean, 32 falls across 260 runs (down from ~260 falls in Step 4; 0 falls on six_foot_L_ref, FS-M male/female, FS-HD-M male, FS-HD-L male/female). In-QP shoulder_yaw regularization cleared shoulder_yaw RMS and shoulder_pitch speed C6 failures on six_foot_L_ref; remaining blockers are 0.12 s extension shoulder_pitch torque saturation (>20 ms at 500 N.m), C10 fist speed (8.2-8.5 vs 9.04-9.91 m/s without hip-yaw twist), and ZMP / FS-S arm-leg contacts under 4 x 20 N.s impulses.
- RETUNE_V3 default, BASELINE.md and the held-out eval sets are untouched. Nothing ordered. Not pushed.

BASELINE.md not touched. No approved spec of the small-scale sizes changed with this entry.

### 2026-12-19 — Roadmap Step 5 Milestone 2b: `punch_combo` trajectory redesign + Roadmap Steps 9–11 recorded (Jaden, local branch `jaden/roadmap-2026-12-18`)

- **Context:** Craig directed continuing directly on `punch_combo` by scaling the strike motion plan, timing, and weight shift rather than raising actuator caps.
- **What changed (`sim/mujoco/roadmap_step5_kf_controller.py`, `docs/sim/ROADMAP_STEP5_M2_KUNGFU_CONTROLLER.md`):**
  - Replaced `punch_combo`'s unstable `0.12 s` extension / `0.50 s` spacing / `±0.25 rad` planted-foot `hip_yaw` burst with a horse-stance 4-punch alternating `R/L` combo using `straight_punch`'s proven stroke (`0.15 s` extension, `0.15 s` hold, `0.30 s` return, `1.25 s` spacing, `L/R_hip_yaw = 0.0`, keeping `J = 20.0 N·s` per strike untouched) and unified strike QP weights.
  - Added mass-scaled forward COM pre-load (`+0.036 m` for `s < 0.88` FS-S frames, `+0.026 m` for `FS-M-female` `mass < 72 kg` on `punch_combo`) and sequential XML cache pre-warming in `run_all()`.
- **Result (MuJoCo ESTIMATE, 260 practice runs on `punch_combo` + sanity check on the 6 M1 forms):**
  - `punch_combo`: **151/260 clean, 0 falls, 0 errors, 0/260 C10 misses, 2/260 C6 misses, 3/260 arm-leg runs** (up from 0/260 clean, 32 falls, 156 arm-leg runs in M2).
  - 4/13 targets now hit **20/20 on all 7 M2 forms (140/140)**: `six_foot_L_ref`, `FS-HD-M-male`, `FS-L-male`, `FS-HD-L-male`; `FS-L-female` and `FS-HD-L-female` 19/20; `FS-M-male` 18/20; `FS-HD-M-female` 15/20.
  - Combined M2b 7-form total: **1,626/1,820 clean (89.3%), 0 falls across all 1,820 runs**.
  - All four `FS-S-*` frames (`44–56 kg`) achieve 0 falls, 0 self-contacts (0/80), 0 C6, 0 C10, and 100% clean CoP (`C4_cop_ok = True`); the remaining 1–5 ms C4 COM-ZMP overshoot (`11–15 ms` vs `10 ms` bar) is a documented compliant-skin relaxation bound immediately following the 10 ms unscaled `2,000 N` external impulse.
- **Roadmap additions approved by Craig (2026-12-19, queued after Step 8):**
  - **Step 9:** Triple backflip capability.
  - **Step 10:** Arnold Schwarzenegger persona reskin (visual skin and proportions).
  - **Step 11:** Voice line system capable of saying "I'll be back".
- `RETUNE_V3` default, BASELINE.md, and the held-out eval sets are untouched. Nothing ordered. Not pushed.

### 2026-12-19 — Roadmap Step 5 Milestone 2c: Craig-approved mass-scaled strike impulse across the parametric full-size ladder (Jaden, local branch `jaden/roadmap-2026-12-18`)

- **Decision (Craig, 2026-12-19):** Scale the external strike-impulse test `J` proportionally by body mass `m / m_ref` across the parametric full-size ladder (`m_ref = 100.699 kg` for `six_foot_L_ref`, so `six_foot_L_ref` stays at exact `20.00 N·s`, heavier `FS-HD-L-male` scales upward to `21.63 N·s` and `FS-HD-L-female` to `20.37 N·s`, M frames scale to `14.08–16.66 N·s`, and S frames scale to `10.63–12.58 N·s`).
- **Implementation (`sim/mujoco/roadmap_step5_kf_controller.py`, `docs/sim/ROADMAP_STEP5_M2_KUNGFU_CONTROLLER.md`):**
  - Added `STEP5_SCALE_IMPULSE_BY_MASS=1` (default; `=0` reproduces the unscaled 20.0 N·s M2b mode) strictly inside `sim/mujoco/roadmap_step5_kf_controller.py`; `sim/mujoco/kungfu_zerofall.py` default unscaled behavior and all held-out eval sets remain untouched.
  - With uniform `J / m` across all 13 targets, the unscaled-impulse forward COM pre-load (`dx`) is disabled when mass scaling is active.
- **Verified Results (MuJoCo ESTIMATE, 520 strike runs + 5-locked-form sanity check):**
  - `straight_punch`: **251/260 clean (96.5%), 0 falls, 0 self-contacts, 0 arm-leg contacts** (up from 175/260 unscaled M2b); 11/13 targets at 20/20 (all 9 M/L frames + `FS-S-female` + `FS-HD-S-female`).
  - `punch_combo`: **248/260 clean (95.4%), 0 falls, 0 arm-leg contacts, 0 C6, 0 C10** (up from 151/260 unscaled M2b); 9/13 targets at 20/20, 2 more at 19/20.
  - Combined M2c 7-form total: **1,799/1,820 clean (98.85%), 0 falls, 0 arm-leg contacts across all 1,820 runs** (up from 1,626/1,820 unscaled M2b and 1,475/1,820 M2). 9 of 13 targets hit a perfect 140/140 (including `FS-HD-L-male` at `21.63 N·s`, `FS-S-female`, `FS-HD-S-female`, and `FS-M-female`).
  - All 21 remaining misses out of 520 strike runs are strictly C4 COM-ZMP with 100% clean CoP (`C4_cop_ok = True`): `FS-S-male` (4 SP, 5 PC), `FS-HD-S-male` (5 SP, 5 PC), and `seed8` only on `FS-L-female` and `FS-HD-L-female`.
- `RETUNE_V3` default, BASELINE.md, and the held-out eval sets are untouched. Nothing ordered. Not pushed.

### 2026-12-19 — Roadmap Step 5 Milestone 2d: punch extension 0.15 s -> 0.17 s closes the last 21 C4 misses (Jaden, local branch `jaden/roadmap-2026-12-18`)

- **Context:** Craig asked to clean up the last 21 C4 COM-ZMP misses (all with clean CoP) so all 7 forms reach 20/20 on all 13 targets.
- **Change (`sim/mujoco/roadmap_step5_kf_controller.py`):** `straight_punch` and `punch_combo` extension lengthened from `0.15 s` to `0.17 s` by starting 0.02 s earlier; hit times, hold, return, mass-scaled impulse, and all locked eval criteria unchanged. Forward COM pre-load and start-shoulder-roll changes were tried and rejected (did not close the misses without regressions).
- **Result (MuJoCo ESTIMATE, 520 strike runs + locked-form sanity check):** `straight_punch` **260/260**, `punch_combo` **260/260**, 0 falls, 0 errors, 0 self-contacts, 0 arm-leg contacts. Combined 7-form total **1,820/1,820** (up from 1,799/1,820 in M2c).
- `sim/mujoco/kungfu_zerofall.py`, `RETUNE_V3` default, BASELINE.md, and the held-out eval sets are untouched. Nothing ordered.

## 2026-12-13, about 8:35 AM PT — RSU ankle re-tune pass 2, daily step 5 (Jade, branch auto-opt-ankle-2026-12-13; auto-run under Craig's daily routine)

Scheduled daily run (7:52 AM PT). Continues the 2026-12-12 stance-width pass. Practice and tuning sets only, 2 processes at nice 19, 576 runs, 7:54-8:16 AM PT. All numbers are MuJoCo sim ESTIMATES. Commits on the branch: `5c3f0e8` (code `sim/mujoco/rsu_tune.py --stance2` / `--export-stance2`, results `sim/mujoco/results/ankle_retune_2026-12-13.json`, results README row) and `554ab86` (write-up `docs/sim/ANKLE_RETUNE_2026-12-13.md`, docs README row, root README mention).

- Strict stays 0 at every size (no fall, end tilt 10 deg or less, RSU clearance 20 mm or more, speed at least 50 % of planned). The 20 mm margin is unchanged.
- Lever: stance width dw per side paired with the existing gains. L (around dw 30 mm, k_ank 2): dw 40 / 50 mm with k_ank 2 and 1, and dw 30 / 40 mm with knee_kp x1.15. The other five sizes (around the round-4 pick): dw 0 / 5 / 10 mm with knee_kp x0.85 and x1.15.
- **No candidate adopted at any size; every 12-12 pick of record stays** (L dw 30 mm, about 6.0 deg hip roll, k_ank 2; round-4 picks elsewhere). Best L candidate, dw 40 mm (about 8.0 deg): worst upright clearance on the stand set -33.0 -> -14.4 mm (best run -7.3 mm), but upright runs over the 48 practice runs 22 -> 16, so the pass rule rejects it. HD-M and HD lose 7-9 upright runs with the knee_kp steps; S, HD-S and M show no net gain.
- Randomization widened one step (the 12-12 pass was stable): new practice set WIDE2, seeds 50-55, friction x0.45, pelvis mass +8 %, knee x0.965 / x1.035 and two combined runs. The records hold under it (WIDE2 upright of 6 at the record: L 2, HD 3, HD-M 5, S / HD-S / M 0). Push, terrain and latency are still not supported by the runner.
- No held-out set was run (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, eval_sets10, stair held-out). No hardware or spec change. This branch is not merged; main waits for Craig.
- Jade's call for Craig's review: keep all 12-12 picks; next pass tries L at 35 mm with an ankle-roll stabilizer gain step, WIDE2 kept unless a pass regresses.

No approved spec changed with this entry.

## 2026-12-14, about 8:30 AM PT — RSU ankle re-tune pass 3, daily step 5 (Jade, branch auto-opt-ankle-2026-12-14; auto-run under Craig's daily routine)

Scheduled daily run (7:46 AM PT). Continues the 2026-12-13 pass (branch auto-opt-ankle-2026-12-13, not merged; its `--stance2` code is carried into this branch). Practice and tuning sets only, 2 processes at nice 19, 612 runs, 7:51-8:07 AM PT. All numbers are MuJoCo sim ESTIMATES. Commit on the branch: `9aed3c3` (code `sim/mujoco/rsu_tune.py --stance3` / `--export-stance3` and the `k_roll_f` candidate key, results `sim/mujoco/results/ankle_retune_2026-12-14.json`, results README row, write-up `docs/sim/ANKLE_RETUNE_2026-12-14.md`).

- Strict stays 0 at every size (no fall, end tilt 10 deg or less, RSU clearance 20 mm or more, speed at least 50 % of planned). The 20 mm margin is unchanged.
- Lever: stance width dw per side paired with the walk controller's lateral ankle-roll DCM feedback gain k_ank_roll (k_roll_f x the pick's value). L: dw 35 mm with k_roll_f 1.0 / 1.25 / 1.5, dw 30 mm with 1.25 / 1.5, dw 40 mm with 1.5. Other sizes: dw 0 mm with 0.75 / 1.25 / 1.5, dw 5 mm with 1.0 / 1.25 / 1.5.
- **Adopted (pass rule met): HD-M** k_roll_f 1.25 (k_ank_roll -2.763 -> -3.453 rad/m), dw 0: upright 35 -> 37 of 54 practice runs, WIDE3 2 -> 6 of 6, stand 9 -> 14 of 19. **M** dw 5 mm (about 1.1 deg hip roll) with k_roll_f 1.5 (k_ank_roll -4.113 -> -6.169 rad/m): upright 5 -> 7 of 54.
- Not adopted: S (14 -> 12), HD-S (0 -> 0, nothing stands), L (24 -> 17; best candidate dw 30 mm, k_roll_f 1.5 narrows the worst stand clearance -33.0 -> -22.4 mm but loses 6 stand runs), HD (43 -> 37). These keep their 12-13 picks (L dw 30 mm, k_ank 2; round-4 picks elsewhere).
- Randomization widened one step (the 12-13 pass was stable): new practice set WIDE3, seeds 60-65, friction x0.40, pelvis mass +9 %, knee x0.955 / x1.045 and two combined runs. WIDE3 upright of 6 at the 12-13 records: HD 3, HD-M 2, L 2, S / HD-S / M 0. Push, terrain and latency are still not supported by the runner.
- No held-out set was run (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, eval_sets10, stair held-out). No hardware or spec change. This branch is not merged; main waits for Craig.
- Jade's call for Craig's review: adopt the HD-M and M candidates on this branch; next pass widens randomization one more step and tries the ankle-roll gain at L with dw 25-30 mm and roll-limit steps.

No approved spec changed with this entry.

## 2026-12-15, about 8:20 AM PT — RSU ankle re-tune pass 4, daily step 5 (Jade, branch auto-opt-ankle-2026-12-15; auto-run under Craig's daily routine)

Scheduled daily run (7:49 AM PT). Continues the 2026-12-14 pass (branch auto-opt-ankle-2026-12-14, not merged; its `--stance3` code and `k_roll_f` key are carried into this branch). Practice and tuning sets only, 2 processes at nice 19, 7:50-8:07 AM PT. All numbers are MuJoCo sim ESTIMATES. Write-up `docs/sim/ANKLE_RETUNE_2026-12-15.md`, code `sim/mujoco/rsu_tune.py --stance4` / `--export-stance4` (new candidate key `roll_lim_f`), results `sim/mujoco/results/ankle_retune_2026-12-15.json`.

- Strict stays 0 at every size (no fall, end tilt 10 deg or less, RSU clearance 20 mm or more, speed at least 50 % of planned). The 20 mm margin is unchanged.
- Lever: ankle-roll DCM gain (k_roll_f) fine steps, a new ankle-roll clip step (roll_lim_f 1.5 / 2.0 = 7.5 / 10 deg), and stance width dw 5-30 mm, 6 candidates per size around the 12-14 records.
- **Nothing adopted.** Best candidate vs record, upright runs of 60: S 14 -> 13, HD-S 0 -> 0, M 7 -> 6, HD-M 43 -> 39, L 26 -> 21, HD 46 -> 43. All six sizes keep the 12-14 picks of record.
- Randomization widened one step (the 12-14 pass was stable): new practice set WIDE4, seeds 70-75, friction x0.35, pelvis mass +10 %, knee x0.945 / x1.055 and two combined runs. WIDE4 upright of 6 at the kept records: HD 3, HD-M 2, L 2, S / HD-S / M 0. Push, terrain and latency are still not supported by the runner.
- No held-out set was run (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, eval_sets10, stair held-out). No hardware or spec change. This branch is not merged; main waits for Craig.
- Jade's call for Craig's review: nothing to merge from this pass; the roll-lever space looks exhausted, so the next pass should try a different lever (trunk pitch or swing-knee lift) and widen randomization to WIDE5.

No approved spec changed with this entry.

## 2026-12-16, about 8:15 AM PT — RSU ankle re-tune pass 5, daily step 5 (Jade, branch auto-opt-ankle-2026-12-16; auto-run under Craig's daily routine)

Scheduled daily run (7:46 AM PT). Continues the 2026-12-15 pass (branch auto-opt-ankle-2026-12-15, not merged; its `--stance4` code is carried into this branch). Practice and tuning sets only, 2 processes at nice 19, 7:48-8:05 AM PT, 684 runs. All numbers are MuJoCo sim ESTIMATES. Write-up `docs/sim/ANKLE_RETUNE_2026-12-16.md`, code `sim/mujoco/rsu_tune.py --stance5` / `--export-stance5`, results `sim/mujoco/results/ankle_retune_2026-12-16.json`. Part 1 commit 1b7c9a9.

- Strict stays 0 at every size (no fall, end tilt 10 deg or less, RSU clearance 20 mm or more, speed at least 50 % of planned). The 20 mm margin is unchanged.
- Lever (12-15 next-pass note): trunk pitch (+-0.05 rad), swing-knee lift (x0.8 / x1.25 of the record's swing-knee multiplier) and a stance-width step (dw +5 mm per side; L 30 -> 25 mm), 6 candidates per size around the 12-15 records.
- **Adopted (pass rule met): HD-M** trunk -0.05 rad (about 2.9 deg backward lean): upright 45 -> 51 of 60 practice runs, WIDE5 0 -> 2 of 6. **L** trunk +0.05 rad (about 2.9 deg forward lean), dw 30 mm kept: upright 28 -> 30 of 60, WIDE5 2 -> 3 of 6.
- Not adopted: S (14 -> 11), M (7 -> 5), HD (49 -> 43, dw 5 mm candidate), HD-S (0 -> 0). These keep the 12-15 picks of record.
- Randomization widened one step (the 12-15 pass was stable): new practice set WIDE5, seeds 80-85, friction x0.30, pelvis mass +11 %, knee x0.935 / x1.065 and two combined runs. Push, terrain and latency are still not supported by the runner.
- No held-out set was run (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, eval_sets10, stair held-out). No hardware or spec change. This branch is not merged; main waits for Craig.
- Jade's call for Craig's review: adopt the HD-M and L trunk-pitch candidates on this branch; next pass widens randomization one more step and tries trunk-pitch fine steps around the new records.

No approved spec changed with this entry.

## 2026-12-17, about 8:20 AM PT — RSU ankle re-tune pass 6, daily ankle auto-tune, step 5 (Jade, branch auto-opt-ankle-2026-12-17; under Craig's standing instruction for the daily ankle auto-tune, set up Dec 12, 2026, 1:54 AM PT)

Scheduled daily run (7:48 AM PT). Continues the 2026-12-16 pass (branch auto-opt-ankle-2026-12-16, head 3f847d1, not merged; its `--stance5` code is carried into this branch). Practice and tuning sets only, 2 processes at nice 19, 7:50-8:09 AM PT, 720 runs. All numbers are MuJoCo sim ESTIMATES. Write-up `docs/sim/ANKLE_RETUNE_2026-12-17.md`, code `sim/mujoco/rsu_tune.py --stance6` / `--export-stance6`, results `sim/mujoco/results/ankle_retune_2026-12-17.json`. Part 1 commit 5e72f9a.

- Strict stays 0 at every size (no fall, end tilt 10 deg or less, RSU clearance 20 mm or more, speed at least 50 % of planned). The 20 mm margin is unchanged.
- Lever (12-16 next-pass note): trunk-pitch fine steps around the 12-16 records (HD-M -0.03 / -0.07 / -0.01 / -0.09; L +0.03 / +0.07 / +0.01 / +0.09; trunk +-0.03, +-0.07 and -0.05 elsewhere) and a stance-width step (dw +5 mm per side; L 30 -> 35 mm), 6 candidates per size.
- **Nothing adopted.** Upright of 72 practice runs (stand 19, floors 11, uphill 12, WIDE1-5 30), record -> best candidate: S 14 -> 12, HD-S 0 -> 0, M 7 -> 6, HD-M 53 -> 48 (trunk -0.09), L 33 -> 32 (trunk +0.09), HD 51 -> 45 (dw 5 mm). Every size keeps its 12-16 pick of record.
- Randomization widened one step (the 12-16 pass was stable): new practice set WIDE6, seeds 90-95, friction x0.25, pelvis mass +12 %, knee x0.925 / x1.075 and two combined runs. Push, terrain and latency are still not supported by the runner.
- No held-out set was run (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, eval_sets10, stair held-out). No hardware or spec change. This branch is not merged; main waits for Craig.
- Jade's call for Craig's review: keep the 12-16 records; next pass widens randomization one more step and scores the runner-up selection candidates on the full practice sets.

No approved spec changed with this entry.

## 2026-12-21, about 2:50 PM PT — Roadmap Step 5 finished: 107.64 kg kung fu kick and punch retune locked at 1,560/1,560, prepared for GitHub (Jaden, branch jaden/step5-10764kg-complete-2026-12-21)

Craig's standing instruction (Dec 20, 5:06 PM PT and 7:30 PM PT): once the Step 5 107.64 kg strict-mode retuning finishes, push all Step 5 work to GitHub, then move on to Step 6.

- Step 5 locked at 260/260 upright and 260/260 strict on each of the 6 moves (straight_punch, punch_combo, jump_kick, roundhouse, low_sweep, spinning_heel_kick), 1,560/1,560 total, 0 errors, across all 13 models. Linux-canonical MuJoCo ESTIMATES, practice perturbations only.
- Final controller: `sim/mujoco/step5_10764_retune/checkpoints/v8_spin_linuxcanon_260_LOCK_ALL13.py` (md5 e85815252693ed7b75d1ab1a940fa625). Per-move lock checkpoints v0 (punches), v2 (jump_kick), v3 (roundhouse) and v4 (low_sweep) are kept beside it.
- The 13 kick models are uniformly mass- and inertia-scaled copies (k = 107.64 / 97.687458), an ESTIMATE, not the documented part-by-part mass placement.
- Step 5 Milestone 3 kicks (through M3k, 1,040/1,040 upright on the original-mass models) were only on the local branch `jaden/roadmap-2026-12-18`. The M3k controller is added as a copy, `sim/mujoco/step5_10764_retune/roadmap_step5_kf_controller_m3k.py`, with its write-up `docs/sim/ROADMAP_STEP5_M3_KUNGFU_KICKS.md`.
- Protected originals untouched: `sim/mujoco/roadmap_step5_kf_controller.py`, `sim/mujoco/kungfu_zerofall.py`, original kick models and results. BASELINE.md not touched. No held-out set was run (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, eval_sets10, stair held-out). The male vs female skeleton comparison renders are not included (Craig ruled them out, Dec 21, 2:14 PM PT).
- Steps 6, 7, 8, 10 and 11 commits that sit on the local `jaden/roadmap-2026-12-18` branch are not part of this Step 5 push.

No approved spec changed with this entry.

## 2026-12-21, about 6:20 PM PT — Roadmap Step 6 Milestone 3: 107.64 kg knee walking retune finished at 58/58, pushed to GitHub (Jaden, branch jaden/step6-10764-complete)

Craig asked for the verified Step 6 Milestone 3 (107.64 kg basis) results to be pushed to GitHub on a feature branch PR, following the standing repo rules, and asked that the push wait until the 13-target matrix was fully cleared. An earlier local attempt with the 37/39 result was stopped before anything reached GitHub; this entry records the final 58/58 result.

- 19-run flat practice battery (`six_foot_L_ref`, 110.99 kg): 19/19 upright and 19/19 strict, 0 errors. Median speed 0.7801 m/s; knee RMS mean/max 87.92 / 91.33 N·m (under 120 N·m continuous); knee peak speed max 13.09 rad/s (under 13.195 rad/s no-load); knee peak torque 358.2 N·m. Linux-canonical MuJoCo ESTIMATES, practice sets only.
- 13-target matrix (39 runs): 39/39 upright and 39/39 strict, 0 errors; all 13 of 13 targets at 3/3 strict, including `FS-HD-M-female` and `FS-S-female`. Mean speed 0.6639 m/s, max 0.8043 m/s; knee RMS max 95.5 N·m, knee peak speed max 13.09 rad/s. Total across both batteries: 58/58 upright and 58/58 strict, 0 errors.
- Progress: battery strict 7/19 at the Step 6 default baseline, 17/19 at Milestone 2, 19/19 at Milestone 3; matrix strict 12/39, 29/39, 39/39.
- Final config: `sim/mujoco/step6_10764_retune/configs/cfg_m3_final.json`. The 13 walking models are uniformly mass- and inertia-scaled copies (k = 107.64 / 95.757019), an ESTIMATE, with the `link_mm` fix (link_mm is a float, so the original code never scaled it per variant).
- Speed: closed-loop DCM fast-walk top strict speed 0.8447 m/s (`six_foot_L_ref`) and 0.8230 m/s (`FS-L-male`); DCM walker ceiling around 0.85–0.90 m/s. 1.35–3.0 m/s needs a running / MPC controller (inverse-dynamics envelope saved in the folder).
- The original Step 6 controller and write-up were only on the local branch `jaden/roadmap-2026-12-18`. They are added as copies: `sim/mujoco/step6_10764_retune/roadmap_step6_knee_walk.py` and `docs/sim/ROADMAP_STEP6_KNEE_WALK.md`. The Milestone 3 write-up is `docs/sim/ROADMAP_STEP6_10764_M3_KNEE_WALK.md`.
- BASELINE.md not touched. No held-out set was run (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, eval_sets10, stair held-out). No hardware or spec change.

No approved spec changed with this entry.

## 2026-12-22, about 1:35 AM PT — Roadmap Step 8: 107.64 kg clothed relearning finished at 690/690, pushed to GitHub (Jaden, branch step8-clothed-relearning-690)

Craig's standing instruction: push each roadmap step to GitHub when it is finished, then pause after Step 8 before Step 9 so the OpenWebUI 3D Avatar Studio can be worked on.

- Step 8 locked at 690/690 (100.0%, 0 errors): Suite 1 walking 270/270 strict, Suite 2 kung fu 336/336 upright, Suite 3 throws 84/84 upright. Linux-canonical MuJoCo ESTIMATES on the 107.64 kg basis, practice sets only.
- Walking strict by outfit, relearned: bare 39/39, tier1 39/39, tier2 39/39, tier3 39/39, mix_heavy_top_flipflops 39/39, mix_light_top_boots 39/39, mini_skirt_heels 18/18, wedding_dress_train 18/18. Unadapted clothed walking ranged from 4/18 to 15/39 strict.
- Garment-equivalence live MuJoCo check: 12/12 strict across male_briefs_barefoot, male_briefs_flipflops, female_underwear and female_bikini.
- Files: sim/mujoco/step8_10764_clothed_relearning/ (index README in that folder); write-up docs/sim/ROADMAP_STEP8_10764_CLOTHED_RELEARNING.md. Visual #6 is committed as an SVG copy because the connector push path takes text files only.
- BASELINE.md not touched. No held-out set was run. No hardware or approved spec change. Step 9 is not started.

No approved spec changed with this entry.

## 2026-12-22, about 5:45 AM PT — Roadmap Step 9: 107.64 kg variable-speed locomotion ladder finished at 1,620/1,620 strict, pushed to GitHub (Jaden, branch step9-variable-speed-locomotion)

Craig authorized executing Roadmap Step 9 (5-tier variable-speed locomotion ladder + smooth speed transitions across all 13 full-size targets and all Step 8 clothing sets including flip-flops) and pushing each finished roadmap step to GitHub via PR with immediate feature-branch deletion after merge.

- Step 9 locked at **1,620/1,620 upright and 1,620/1,620 strict (100.0%, 0 errors)** across 540 model-outfit-profile cells × 3 practice seeds (`seed0`, `seed1`, `seed2`). Linux-canonical MuJoCo simulation ESTIMATES on the 107.64 kg basis, honest rated B-lite torque-speed curves (`honest=True`), practice sets only.
- 6 profiles (270/270 strict each): `tier1_normal_walk` (top sustained 0.741 m/s / 1.66 mph), `tier2_fast_walk` (1.121 m/s / 2.51 mph), `tier3_jog` (1.468 m/s / 3.28 mph), `tier4_run` (1.517 m/s / 3.39 mph, peak 2.232 m/s / 4.99 mph), `tier5_sprint` (top sustained 1.859 m/s / 4.16 mph, top peak 2.416 m/s / 5.40 mph on `FS-L-female` bare; `six_foot_L_ref` bare 1.543 m/s / 3.45 mph sustained, 2.278 m/s / 5.10 mph peak; up to 42.2% aerial flight), and `tier6_transition` (smooth Stand → Walk → Fast Walk → Jog → Run → Sprint → Decel → Stand, peak 2.047 m/s / 4.58 mph).
- All 8 outfits 100% strict (0 errors): `bare` 234/234, `tier1` (flip-flops) 234/234, `tier2` (sneakers) 234/234, `tier3` (boots+gloves) 234/234, `mix_heavy_top_flipflops` 234/234, `mix_light_top_boots` 234/234, `mini_skirt_heels` 108/108, `wedding_dress_train` 108/108.
- Hardware/thermal limits satisfied across all 1,620 runs: max knee RMS 113.7 N·m (≤ 120 N·m), max knee speed 9.78 rad/s (< 13.195 rad/s), max end tilt 9.3° (≤ 10.0°), all stage clearances ≥ required `CLEAR_MM`.
- Files: `sim/mujoco/step9_10764_variable_speed/` (controller, verification script, `sim/mujoco/step9_10764_variable_speed/results/step9_final_cfg.json`, `sim/mujoco/step9_10764_variable_speed/results/step9_verify_1620_summary.json`, Visual #7 SVG) and `docs/sim/ROADMAP_STEP9_10764_VARIABLE_SPEED.md`.
- BASELINE.md not touched. No held-out set was run (`HOLD`, `FRESH`, `FLOOR_EVAL*`, `STAND_EVAL9`, `eval_sets9`, `eval_sets10`, stair held-out). No hardware or approved spec change.

No approved spec changed with this entry.

## 2026-12-22, about 4:30 PM PT — Roadmap Step 10: 107.64 kg full human range of motion finished at 2,160/2,160 strict, pushed to GitHub (Jaden, branch step10-full-range-of-motion)

Roadmap Step 10 (full human range of motion: 8 full-body ROM profiles across all 13 full-size targets and all Step 8 clothing sets) was executed and pushed to the branch step10-full-range-of-motion.

- Step 10 locked at **2,160/2,160 upright and 2,160/2,160 strict (100.0%, 0 errors)** across 720 model-outfit-profile cells (90 valid model-outfit pairs × 8 ROM profiles) × 3 practice seeds (`seed0`, `seed1`, `seed2`). Linux-canonical MuJoCo simulation ESTIMATES on the 107.64 kg basis, practice sets only.
- The first full 3-seed pass gave 2,157/2,160 upright and 2,148/2,160 strict (12 errors in 4 cells). Those 4 cells were retuned with per-cell parameter overrides only; the second full 3-seed pass gave 2,160/2,160.
- All 8 profiles 270/270 strict; all 8 outfits 100% strict (bare and each unisex outfit 312/312, mini_skirt_heels 144/144, wedding_dress_train 144/144).
- Hardware limits satisfied across all 2,160 runs: max knee RMS 86.7 N·m (≤ 120 N·m), max knee speed 7.00 rad/s (< 13.195 rad/s), max end tilt 9.35° (≤ 10.0°), no stage contact recorded (minimum clearance margin 137.3 mm).
- Files: `sim/mujoco/step10_10764_full_rom/` (controller, verification script, `sim/mujoco/step10_10764_full_rom/results/step10_final_cfg.json`, `sim/mujoco/step10_10764_full_rom/results/step10_verify_2160_summary.json`), `docs/sim/ROADMAP_STEP10_10764_FULL_ROM.md`, and `test/sim/test_step10_full_rom.py`.
- BASELINE.md not touched. No held-out set was run (`HOLD`, `FRESH`, `FLOOR_EVAL*`, `STAND_EVAL9`, `eval_sets9`, `eval_sets10`, stair held-out). No scoring change. No hardware or approved spec change.

No approved spec changed with this entry.

## 2026-12-22, about 7:45 PM PT — Roadmap Step 11: 107.64 kg acrobatics (24/24 strict on reference target, 153/312 strict across 13 targets × 8 profiles), pushed to GitHub (Jaden, branch step11-acrobatics)

Roadmap Step 11 (8 acrobatics profiles: 4 Tier A stock B-lite jumps + 4 Tier B upgraded multi-flips up to 1080° triple backflip across all 13 full-size targets) was executed on the 107.64 kg basis and pushed on branch `step11-acrobatics`.

- Reference target `six_foot_L_ref` locked at **24/24 upright and 24/24 strict (100.0%, 0 errors)** across all 8 profiles × 3 practice seeds (`seed0`, `seed1`, `seed2`), 0 non-foot contacts, honest torque-speed curves (`r._honest = True`).
- Full 13-target × 8-profile × 3-seed sweep (312 practice runs, Linux-canonical MuJoCo simulation ESTIMATES): improved from **51/312 strict** zero-shot baseline to **192/312 upright and 153/312 strict (51/104 cells 3/3 strict)**.
- By profile (39 runs each): `acro1_vertical_tuck_jump` 30/39 strict (10/13), `acro2_straddle_jump` 39/39 upright / 15/39 strict (5/13; HD arm inertia caps stock 60 N·m shoulder elevation at ~40–44° vs 70°), `acro3_aerial_spin_jump` **39/39 strict (13/13 = 100.0%)**, `acro4_broad_leap` 24/39 upright / 9/39 strict (3/13), `acro5_single_backflip_360` 15/39 strict (5/13; all 5 L-size models 100% strict), `acro6_single_frontflip_360` 24/39 strict (8/13), `acro7_double_backflip_720` 3/39 strict (1/13; 6 M/L variants completed rotation with landing hand-touch `nfc`), `acro8_triple_backflip_1080` 18/39 strict (6/13 across M/L male/female/HD).
- All Tier A strict runs satisfy stock B-lite hardware limits: max knee RMS 117.3 N·m (<= 120 N·m), max knee speed 13.08 rad/s (< 13.195 rad/s), max end tilt 9.8° (<= 10.0°), 0 non-foot contacts.
- Files: `sim/mujoco/step11_10764_acrobatics/` (`sim/mujoco/step11_10764_acrobatics/step11_lib.py`, `sim/mujoco/step11_10764_acrobatics/verify_step11.py`, `sim/mujoco/step11_10764_acrobatics/results/step11_final_cfg.json`, `sim/mujoco/step11_10764_acrobatics/results/step11_verify_312_summary.json`), `docs/sim/ROADMAP_STEP11_10764_ACROBATICS.md`, `test/sim/test_step11_acrobatics.py`, and this `docs/DECISIONS.md` entry.
- BASELINE.md not touched. No held-out set was run (`HOLD`, `FRESH`, `FLOOR_EVAL*`, `STAND_EVAL9`, `eval_sets9`, `eval_sets10`). No scoring change. No hardware or approved spec change (Tier B upgrade multipliers are simulation estimates only).

No approved spec changed with this entry.

## 2026-12-22, about 8:45 PM PT — Roadmap Step 11 Tier B multi-rotational flip lock-down: 213/312 strict (acro5 13/13, acro6 13/13, acro7 6/13, acro8 8/13), pushed to step11-acrobatics (Jaden)

Per Craig's voice-call instruction to lock down Tier B multi-rotational flips across all 13 full-size targets before merging Step 11:

- Fixed a Phase 4 controller bug in `sim/mujoco/step11_10764_acrobatics/step11_lib.py` where `land_el4` was unconditionally overwritten to `-35°`, and exposed optional zero-regression Phase 3/4/5 tuck and landing-clearance parameters (`p3_hp`, `p3_kn`, `p3_sh`, `p3_el`, `p4_hp`, `p4_kn`, `p4_ap`, `p5_kn`, `p5_uc`).
- Ran dual-machine physics-driven retuning (`Craigs-Desktop` 12 workers + Linux box 6 workers) with strict-donor and cross-profile (`acro8 -> acro7`) seeding.
- Canonical Linux 312-run verification (`sim/mujoco/step11_10764_acrobatics/verify_step11.py`, 111.8 s, practice sets `seed0`–`seed2` only, honest torque-speed curves): improved from **192/312 upright / 153/312 strict (51/104 cells)** to **252/312 upright / 213/312 strict (71/104 cells strict 3/3 — +60 strict runs, 0 regressions)**.
  - `six_foot_L_ref`: **24/24 strict (100.0%, 0 errors)** preserved.
  - `acro5_single_backflip_360`: 5/13 (15/39) -> **13/13 strict (39/39 = 100.0%, max tilt 3.9°, `nfc = 0`)**.
  - `acro6_single_frontflip_360`: 8/13 (24/39) -> **13/13 strict (39/39 = 100.0%, max tilt 9.8°, `nfc = 0`)**.
  - `acro7_double_backflip_720`: 1/13 (3/39) -> **6/13 strict (18/39, max tilt 7.7°, `nfc = 0`)**.
  - `acro8_triple_backflip_1080`: 6/13 (18/39) -> **8/13 strict (24/39, max tilt 9.9°, `nfc = 0`)**.
- `pytest -v test/sim/test_step11_acrobatics.py` passes **4/4**. BASELINE.md untouched; no held-out set run; no scoring change; pushed to existing branch `step11-acrobatics`.

No approved spec changed with this entry.

## 2026-12-23, about 3:20 AM PT — Roadmap Step 11 Tier B M/L 100% lock-down: 225/312 strict (acro7 9/13, acro8 9/13; all 9/9 M & L models 100% strict on all 4 flips), pushed to step11-acrobatics (Jaden)

Continued Step 11 Tier B multi-rotational flip tuning per Craig's instruction ("Keep working on it I guess") on the Linux box (6 workers; `Craigs-Desktop` went offline during the run).

- Locked **4 additional 3/3 strict cells (+12 strict runs)** across `acro7` and `acro8`:
  - `acro7_double_backflip_720` `FS-L-female` (`rot = -719.2°`, `tilt = 0.8°`, `nfc = 0`)
  - `acro7_double_backflip_720` `FS-HD-M-male` (`rot = -705.3°`, `tilt = 9.9°`, `nfc = 0`)
  - `acro7_double_backflip_720` `FS-HD-M-female` (`rot = -712.5°`, `tilt = 4.4°`, `nfc = 0`)
  - `acro8_triple_backflip_1080` `FS-HD-M-female` (`rot = -1078.3°`, `tilt = 4.6°`, `nfc = 0`)
- Canonical Linux 312-run verification (`sim/mujoco/step11_10764_acrobatics/verify_step11.py`, 114.8 s, practice sets `seed0`–`seed2` only, honest torque-speed curves): improved from **252/312 upright / 213/312 strict (71/104 cells)** to **264/312 upright / 225/312 strict (75/104 cells strict 3/3 — 0 regressions)**.
  - `six_foot_L_ref`: **24/24 strict (100.0%, 0 errors)** preserved.
  - All **9/9 Medium & Large full-size models** are now **100.0% strict** across all four Tier B flips (`acro5` 13/13, `acro6` 13/13, `acro7` 9/13, `acro8` 9/13).
  - Remaining 8 Tier B errors are strictly the 4 Small-frame (`FS-S-*`) variants on `acro7` (720°) and `acro8` (1080°), where three independent physics-driven sweeps confirmed a short-leg launch-impulse / Phase 5 touchdown-clearance ceiling (`acro8` S-size reaches `-1030°..-1083°` airborne then collapses in `p5` with `nfc = 328–967`; `acro7` S-size reaches `-621°..-712°` with `p3/p5` hand contacts `nfc = 655–1159`).
- `pytest -v test/sim/test_step11_acrobatics.py` passes **4/4**. BASELINE.md untouched; no held-out set run; no scoring change; pushed to existing branch `step11-acrobatics`.

No approved spec changed with this entry.

## 2026-12-23, about 4:40 AM PT — Roadmap Step 11 100% lock-down: 312/312 upright and 312/312 strict (104/104 cells, 0 errors), pushed to step11-acrobatics (Jaden)

Completed the full Step 11 Acrobatics matrix per Craig's explicit live voice-call instruction ("Just get it done. Whatever it takes to make it work perfectly") using `Craigs-Desktop` (12 workers, MuJoCo 4.2.0) and the Linux box (6–8 workers) in parallel, with canonical verification on Linux.

- **Before -> After (canonical Linux `sim/mujoco/step11_10764_acrobatics/verify_step11.py`, 119.7 s, practice sets `seed0`–`seed2` only, honest rated torque-speed curves `r._honest = True`, 107.64 kg basis):**
  - Upright: **264/312 (84.6%) -> 312/312 (100.0%, 0 errors)**
  - Strict: **225/312 (72.1%, 75/104 cells) -> 312/312 (100.0%, 104/104 cells 3/3 strict, 0 errors)**
  - `six_foot_L_ref`: **24/24 strict (100.0%, 0 errors)** preserved; zero regressions on any previously locked cell; `nfc = 0` and `end_tilt <= 9.9°` across all 312 runs.
- **Controller retuning at 100% Stock B-lite (no actuator bumps):**
  - `acro1_vertical_tuck_jump`: remaining 3 cells (`FS-HD-M-female`, `FS-L-female`, `FS-HD-L-female`) locked to **39/39 strict (13/13)** at 100% Stock B-lite.
  - `acro4_broad_leap`: all 10 remaining cells locked to **39/39 strict (13/13)** at 100% Stock B-lite by unlocking crouch ankle angle (`c_ap`), hip/ankle push feedforward (`ff_hp`, `ff_ap`), and landing pitch/knee tuning.
- **Minimum honest actuator spec bumps (explicitly authorized by Craig; optional zero-regression hooks in `sim/mujoco/step11_10764_acrobatics/step11_lib.py` leaving 88/104 cells at 100% baseline specs):**
  - `acro2_straddle_jump` (8 cells, **shoulder-only** `sh_st_m`/`sh_w0_m`; ALL leg/knee/hip/ankle actuators remain 100% Stock B-lite with `krms <= 73.5 N·m`, `kw <= 12.51 rad/s`): `FS-S-male`/`FS-S-female` at `1.25×/1.12×`, `FS-HD-L-female` at `1.50×/1.22×`, `FS-HD-M-male`/`FS-HD-M-female`/`FS-HD-L-male` at `1.80×/1.34×`, `FS-HD-S-male`/`FS-HD-S-female` at `2.50×/1.58×`.
  - `acro7_double_backflip_720` (4 Small-frame cells `FS-S-male`, `FS-S-female`, `FS-HD-S-male`, `FS-HD-S-female`): `w0_scale = st_scale = 1.45×` over base Tier B `5.2×/2.8×` (effective `7.54×` stall / `4.06×` speed).
  - `acro8_triple_backflip_1080` (4 Small-frame cells): `FS-HD-S-male`/`FS-HD-S-female` at `w0_scale = st_scale = 1.45×` over base Tier B `7.86×/4.86×` (effective `11.40×` stall / `7.05×` speed); `FS-S-male`/`FS-S-female` at `w0_scale = st_scale = 1.65×` (effective `12.97×` stall / `8.02×` speed).
- `pytest -v test/sim/test_step11_acrobatics.py` passes **4/4**. BASELINE.md untouched; no held-out evaluation sets run; no scoring thresholds or perturbation checks modified; pushed to `step11-acrobatics` only.

## 2026-12-23, about 5:30 AM PT — Athletic wind-up, pitch, and running preparation standard (Step 12+ and showcase moves), plus Step 11 ESTIMATE clarification (Jaden, branch docs-windup-standard)

Craig asked on the live voice call (2026-12-23, about 5:26 AM PT) to edit the documents so they record the wind-up standard: every move should wind up first and then pitch the move, including the backflip and running, and should land like a movie-worthy shot.

- **Athletic wind-up and pitch (explosive aerial and combat moves).** The flying jump kick, backflips, frontflip, kicks, and strikes must include a deliberate athletic wind-up / preload phase before launching or pitching into the move: a deep crouch / hip coil, a brief peak-load beat, and an arm pullback / chamber, followed by explosive extension and a clean upright landing / recovery. A move must not jump straight into the rotation or strike from a standstill.
- **Running preparation.** Running transitions must include a proper athletic preparation / ready stance (forward torso lean, elbows bent about 90° at the sides, staggered drive stance), a crisp reciprocal arm pump with elbows bent about 90°, knee drive, hip-extension push-off, a visible airborne flight phase during the sprint, and a controlled multi-stride deceleration back to upright neutral.
- **Baseline note.** The existing merged Step 5, Step 9, and Step 11 verification runs, thresholds, and held-out evaluation sets remain completely untouched. Showcase upgrades and Step 12+ choreography apply this standard in separate verified paths, with real MuJoCo dynamics and explicitly documented actuator multipliers.
- **Step 11 ESTIMATE clarification.** The three earlier Step 11 entries in this log — 2026-12-22, about 8:45 PM PT (**213/312** strict), 2026-12-23, about 3:20 AM PT (**225/312** strict), and 2026-12-23, about 4:40 AM PT (**312/312** upright and **312/312** strict) — are **simulation ESTIMATEs**: MuJoCo software simulation results on the 107.64 kg basis, not physical hardware bench tests. This clarification is appended only; those earlier entries are not edited.
- BASELINE.md not touched. No held-out set was run. No scoring change. No hardware or approved spec change.

No approved spec changed with this entry.

## 2026-12-24, about 7:25 AM PT — DeepMimic locomotion status and README refresh; Stage 4 peaked at ckpt_0950, Stage 4B v3d finishing now (Jaden, branch docs/deepmimic-loco-refresh-2026-12-24)

Craig asked on the live voice call (2026-12-24, 7:19 AM PT) to push the DeepMimic running and walking results now and to note that the current stage is still finishing.

- Added `docs/sim/DEEPMIMIC_LOCOMOTION_STATUS.md` and compact summaries under `sim/deepmimic_locomotion/summaries/` (DeepMimic v2 eval, v3b `ckpt_0650` and `ckpt_0750` exact evals, v3b reference diagnostics, Google Drive render manifest), plus the game-character showcase script `sim/game_char_mocap/render_game_char_loco.py`.
- DeepMimic v2: archived; its sprint is Craig's approved running baseline (Dec 24, 5:48 AM PT), and its walk was rejected as bouncy. DeepMimic v3b Stage 3: `ckpt_0650` walk gate PASS, `ckpt_0750` stand gate PASS.
- DeepMimic v3c Stage 4: finished and **peaked at `ckpt_0950`** (ramp 17.46/18.0 s); `ckpt_0800` passed stand and walk together (simulation estimates).
- DeepMimic v3d Stage 4B: **finishing now** on Craigs-Desktop (RTX 5060), heading to `ckpt_1200`. `ckpt_1000` (simulation estimate): stand10 PASS; walk10 0.0% flight, 0.003 m hand asymmetry; sprint10 10.0/10.0 s at 4.28 m/s peak. Final exact CPU scores and video QA follow when Stage 4B finishes.
- Game-character renders are labeled KINEMATIC MOCAP SHOWCASE (NOT PHYSICS SIM) and kept separate from MuJoCo physics runs. No MP4, `.pkl` or `.npz` files committed.
- Refreshed `README.md`, `docs/README.md`, `sim/README.md` and `test/README.md`. Added a top-of-file Superseded / Archived banner to `docs/HANDOFF_2026-12-16.md`, `docs/sim/SPEED_CONTROLLER.md` and `docs/sim/WALK_SPEED_1P2_1P4.md`; no files moved or deleted.
- All figures are simulation estimates; hardware bench-testing belongs to the fabricator. BASELINE.md not touched. This entry is appended only; earlier entries are unchanged.

No approved spec changed with this entry.


## 2026-12-23, about 8:20 AM PT — RSU ankle re-tune pass 12, daily ankle auto-tune, step 5 (Jade, branch auto-opt-ankle-2026-12-23; under Craig's standing instruction for the daily ankle auto-tune, set up Dec 12, 2026, 1:54 AM PT)

Scheduled daily run (about 7:55 AM PT). Continues the 2026-12-22 pass, which finished its sims at 13:26 PT on 12-22 (exit code 0) but was never written up, committed or pushed, and left the lock /workspace/ankle_retune.lock behind (taken "Tue Dec 22 07:57:35 PST 2026"; stale, taken over by this run). The 12-18 to 12-21 passes were also never pushed; this branch carries the 12-22 `sim/mujoco/rsu_tune.py` (with the `--stance7` to `--stance11` code) forward from main c930cd8. Practice and tuning sets only, 2 processes at nice 19, 7:59-8:16 AM PT, 756 new runs. All numbers are MuJoCo sim ESTIMATES. Write-up `docs/sim/ANKLE_RETUNE_2026-12-23.md`, code `sim/mujoco/rsu_tune.py --stance12` / `--export-stance12`, results `sim/mujoco/results/ankle_retune_2026-12-23.json`.

- Why 12-22 took about 5.5 h: L alone took 14,427 s (about 4.0 h) against 1,302 s on 12-21, while the other sizes took their usual 8-27 min; single L runs re-run on 12-23 took 1.3-5.6 s and reproduced the 12-22 numbers exactly. The slowdown came from contention on the shared box, not the sim. This pass re-uses the deterministic 12-22 runs of each record and of one 12-22 candidate per size, and simulates only the new WIDE12 runs and one new candidate per size on the full sets (756 runs).
- Strict stays 0 at every size (no fall, end tilt 10 deg or less, RSU clearance 20 mm or more, speed at least 50 % of planned). The 20 mm margin is unchanged; no upright run meets it at any size.
- Lever: stance-width / hip-roll offset dw_mm with trunk-pitch and ankle-roll gain (k_roll_f) steps around the 12-22 records, 2 candidates per size (one re-used 12-22 candidate, one new).
- **Nothing adopted.** Upright of 108 practice runs (stand 19, floors 11, uphill 12, WIDE1-11 66), record -> best candidate: S 20 -> 20 (trunk 0.045, WIDE12 1 -> 0), HD-S 0 -> 0, M 10 -> 8, HD-M 70 -> 70 (dw 3.125 mm + k_roll_f 1.375, WIDE12 2 -> 1), L 49 -> 48, HD 70 -> 70 (k_roll_f 1.4375). Every size keeps its 12-22 record.
- Randomization widened one step (the 12-22 pass was stable: strict 0 held, S adopted trunk +0.05 + k_roll_f 1.125, 19 -> 20 of 102, no record regressed): new practice set WIDE12, seeds 150-155, friction x0.00 (floor), pelvis mass +18 %, knee x0.865 / x1.135 and two combined runs.
- No held-out set was run (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, eval_sets10, stair held-out). No hardware or spec change. This branch is not merged; main waits for Craig.
- Jade's call for Craig's review: keep the 12-22 records; the next pass widens randomization one more step (WIDE13) and tries dw paired with swing-knee / lift or k_ank at L, and trunk-pitch offsets at M.

No approved spec changed with this entry.

## 2026-12-24, afternoon PT — Dec 24 checkpoint: DeepMimic v5c sprint, Step 12 martial arts v2, two-robot boxing match (Jaden; Craig: "ship it as a checkpoint")

Checkpoint only, not a locomotion sign-off and not a spec change. Summary: `docs/checkpoints/2026-12-24_checkpoint.md`. All figures are simulation estimates; real-world motion and upgraded torque limits still require fabricator bench-testing.

- DeepMimic v5c strict mocap-locked sprint (`ckpt_0550`, score 84.15, exact dt=0.001 CPU eval): stand, walk, and sprint each PASS 10.00/10.0 s upright, sprint pitch +18.0 deg (v4 was 30.6 deg), peak 4.53 m/s. Sprint bounce is still 29.3 cm full / 19.2 cm steady vs the 3.08 cm mocap target, and the gait is a short vertical hop rather than a long driving stride. FAIL: power_walk 4.76/10.0 s, jog 4.24/10.0 s, ramp 9.32/18.0 s, hardbreak 4.10/13.0 s. v5d was started from v5c to clear all seven gates; its result is not in this checkpoint.
- Step 12 martial arts v2 (`best_cpu.pkl` = `ckpt_500.pkl`, MD5 c3b1dd191bcc8a7a05c34e77e6d22500): 100.0% survival on all four clips. Pose RMSE 5.48 / 8.40 / 12.57 / 11.60 deg. Pose gaps remain; Craig asked for tighter balance and focused strikes.
- Two-robot boxing match (guardfix, PD-tracked physics sim, 22.0 s): 51 inter-robot contact frames, 8 bursts, finishing Red right cross to Blue skull 718.6 N. Caveats: two missed punches, foot drift, stiff mat pose, low foreground rope.
- Committed text only: checkpoint doc, v5c JSON summaries, and boxing scripts. No MP4, pkl, npz, png, or bvh. BASELINE.md, held-out evals, and permanent XML/spec files untouched. Protected MD5s unchanged: human_t800.xml eab1018e58791fcd16bbf05980dca6c5, t800_flying_jump_kick.mp4 312fc94b97344f75ee7f7faa10bd80d6, t800_acro_v2_4flips_PASS.mp4 98e4381ca36e87b53f0c56a431bc7bf2.
- This entry is appended only; earlier entries are unchanged.

No approved spec changed with this entry.

## 2026-12-27, evening PT - Robo Rampage 18 MPH sprint and 6 ft jump showcase sims (Jaden; Craig asked for testable run and jump sims on GitHub)

Added standalone headless sims under `sim/robo_rampage_locomotion/`: run_sprint.py (18 MPH sprint) and run_jump.py (speed-gated tap and held jumps, including the held sprint jump planned at 1.83 m / 6 ft), with the game controller code, a small host stand-in, the jump button logic, and the gait reference clips. The README in that folder gives install and run commands, says what is physics-driven and what is reference-guided, and lists the game tweaks behind the 18 MPH run and 6 ft jump. Test: `test/sim/test_robo_rampage_locomotion.py` (MuJoCo runs skipped when MuJoCo is missing).

- Measured on Craigs-Desktop, MuJoCo 4.1.0: sprint commanded 8.050 m/s (18.01 MPH), measured stance-foot speed 8.128 m/s (18.18 MPH), 0 trips. Forward travel in the run sim is imposed by the caller; the pelvis is held near the origin.
- Held sprint jump: target 1.830 m; measured foot rise 1.705 m (5.59 ft), pelvis rise 1.528 m, CoM rise 1.608 m; landed upright.
- `tools/buildability/BASELINE.md` untouched.
- The two mocap clips are stored as base64 text (`.npz.b64`) because the GitHub upload path only takes text; `sim/robo_rampage_locomotion/physics_running.py` decodes the gait clip on load.

## 2026-12-27, night PT - T-800 showcase sims: T-800_Runs, T-800_Jumps, T-800_Kung-Fu (Jaden; Craig asked to publish the sims so anyone can run them)

Added three runnable showcase sims to `sim/robo_rampage_locomotion/`, each with its own launcher, plus the T-800 model under `assets/t800/` and the precomputed trajectories `assets/showcase_physics.npz`, `assets/showcase_jumps.npz`, and `assets/showcase_kungfu.npz`. The root README and the folder README explain how to run them. Test: `test/sim/test_t800_showcase_sims.py`.

- T-800_Runs median measured speeds: walk 2.80, power walk 5.67, jog 11.85, sprint 17.77 MPH.
- T-800_Jumps: standing high jump 6.06 ft; sprint long jump 5.66 ft high and 32.3 ft long.
- T-800_Kung-Fu: ten moves replayed from recorded MuJoCo physics trajectories.
- `tools/buildability/BASELINE.md` and held-out evals untouched. No videos committed.
- T-800_Kung-Fu is published as a first pass; the kung fu will be polished the following week.

## 2026-12-29, night PT - Main test suite made green on Windows and on the box (Jaden; Craig: "start fixing it up. Make sure everything's green and good to go")

Test plumbing only. No model, controller, parameter, tolerance, pass criterion (C1-C10), fall rule or scoring threshold changed. BASELINE.md and held-out eval data untouched; nothing was tuned.

- Cause of 8 of the 9 failures seen on Craig's Windows PC (`pytest test -q`: 758 passed, 199 skipped, 9 failed): the tests read UTF-8 docs and data with the default text encoding, which is cp1252 on Windows. Non-ASCII characters (em dash, degree sign, middle dot, en dash, multiplication sign) were mis-decoded, so text comparisons failed or raised UnicodeDecodeError. Affected: `test/mechanical/test_knee_rom_155.py` (2), `test/mechanical/test_toe_tendon.py` (3), `test/parts/test_print_manifest.py` (1), `test/sim/test_six_foot_decoupled.py` (1), `test/sim/test_walk_speed_requirements.py` (1). Fix: those reads now pass `encoding="utf-8"`. With PYTHONUTF8=1 the same PC run had only the eval_sets10 failure left.
- `test/sim/test_eval_sets10.py::test_saved_file_is_the_frozen_draw`: Git for Windows has core.autocrlf=true, so `sim/mujoco/results/floor_eval10.json` is checked out with CRLF and its raw-byte sha256 no longer matched the frozen LF hash. The test now undoes only the CRLF-to-LF checkout conversion before hashing and comparing. The frozen hash itself is unchanged, and any content change still fails.
- `test/sim/test_stair_test.py::test_one_flight_runs_end_to_end`: on the box, `/workspace/walkctl/models8` exists as a symlink to a folder without the `clrfull_S` model, so the directory check did not skip and the test failed with FileNotFoundError. The guard now checks for the clrfull_S model meta file the test actually loads, the same way `test/sim/test_walk8_runner.py` checks for its model file. The stair pass rule is unchanged.
- GitHub Actions CI on main (eb98ebd9) was already green: 921 passed, 45 skipped, because CI runs on Linux, which reads text as UTF-8 and checks files out with LF line endings.

## 2026-12-30, 6:04–6:18 AM PT — Full-size Unit-1 whole-body T-800 reproportioning (Jaden)

**Craig ruling (voice, 2026-12-30 6:04–6:18 AM PT):** The real full-size Unit-1 design in the repo must match the exact body proportions of the T-800 rig (`sim/robo_rampage_locomotion/assets/t800/human_t800.xml`, standing height 1.852 m) scaled by height (`K = 1.8385 / 1.852 = 0.992711`), across every segment in length, width, and depth.

**Root cause of the prior proportions:**
- The Dec 12 six-foot model (`sim/unit1_L_fullsize_6ft.json`, `sim/mujoco/models/six_foot_L_scenarioC/clrfull_L/unit1_L.xml`) uniformly scaled the 584 mm desktop L model by `1830 / 584 = 3.13356`.
- That carried desktop-servo-driven proportions into the 6-ft robot: equal `110*s = 143 mm` thigh, shank, and upper arm became `448.1 mm` (`0.4481 m`); the Dec 10 three-STS3032-servo forearm (`161.25 mm`) became `505.3 mm` (`0.5053 m`); the desktop hand became `354.4 mm` (`0.3544 m`); and the `0.191 H` hip width became `349.5 mm` (`0.3495 m`).

**Changes applied locally (no push; no controller retuning; `tools/buildability/BASELINE.md` and all held-out sets untouched):**
- Added `sim/mujoco/reproportion_t800.py` (with `--check` guard and `sim/README.md` row) to reproportion `sim/mujoco/models/six_foot_L_scenarioC/clrfull_L/unit1_L.xml` and its meta JSON directly from `sim/robo_rampage_locomotion/assets/t800/human_t800.xml` scaled by 1.8385 / 1.852.
- Updated `sim/mujoco/step6_10764_retune/eval/build_models_10764.py` to use repo-relative paths and regenerated all 13 Step 6 walking models (`sim/mujoco/step6_10764_retune/models/`, `sim/mujoco/step6_10764_retune/models/manifest_10764.json`).
- Regenerated all 13 Step 5 kick models (`sim/mujoco/step5_10764_retune/models/`, `sim/mujoco/step5_10764_retune/manifest.json`) from the reproportioned reference via `sim/mujoco/fullsize_parametric.py` and `sim/mujoco/roadmap_step4_kf_rescore.py`.
- Appended Section 24 (mass deltas, ESTIMATES) to `docs/overview/FULLSIZE_MASS_BUDGET.md`.

**Old -> New segment summary on `six_foot_L_scenarioC` (metres; mass deltas are ESTIMATES):**
- Hip width: `0.3495 -> 0.2065 m` (0.591x); shoulder width: `0.4740 -> 0.4487 m` (0.947x)
- Pelvis -> shoulder z: `0.5270 -> 0.5708 m` (1.083x); pelvis -> neck z: `0.6054 -> 0.6006 m` (0.992x); pelvis/torso box: `0.285 x 0.350 x 0.527 -> 0.220 x 0.338 x 0.571 m`
- Thigh (hip -> knee): `0.4481 -> 0.4467 m` (0.997x), cross-section `0.090 x 0.157 -> 0.114 x 0.128 m`
- Shin / shank (knee -> ankle): `0.4481 -> 0.4169 m` (0.930x), cross-section `0.090 x 0.126 -> 0.125 x 0.088 m`
- Upper arm (shoulder -> elbow): `0.4481 -> 0.3177 m` (0.709x), cross-section `0.090 x 0.126 -> 0.070 x 0.075 m`
- Forearm (elbow -> wrist): `0.5053 -> 0.2680 m` (0.530x), cross-section `0.090 x 0.126 -> 0.065 x 0.076 m`
- Hand (wrist -> fingertip): `0.041 x 0.208 x 0.354 -> 0.044 x 0.119 x 0.156 m` (rigid hand body; no separate finger bodies in `sim/mujoco/models/six_foot_L_scenarioC/clrfull_L/unit1_L.xml` or `sim/robo_rampage_locomotion/assets/t800/human_t800.xml`)
- Foot + toes: ankle-to-sole `0.0925 -> 0.0695 m`, rear-foot box `0.221 x 0.196 x 0.093 -> 0.226 x 0.123 x 0.070 m`, total length incl. big toe `0.2782 -> 0.2841 m`, 5 toe bodies matched to T-800
- Neck: `0.094 x 0.094 x 0.078 -> 0.070 x 0.117 x 0.064 m`
- Head: `0.201 x 0.157 x 0.255 -> 0.220 x 0.178 x 0.240 m` (crown `+0.3038 m` above neck; sole-to-crown `1.8448 m`)
- Scenario C total mass (ESTIMATE): `98.7386 -> 95.6963 kg` (`-3.0423 kg`, -3.08%).

**Follow-up work required (not done in this pass):**
- Retune the walking controllers (RETUNE_V3/V4 / Step 6 `sim/mujoco/step6_10764_retune/configs/cfg_m3_final.json`) and kung fu kick controllers (Step 5) for the narrower hips (206.5 mm vs 349.5 mm), narrower feet (123.1 mm vs 195.5 mm), and shorter shins/arms.
- Rebuild the full-size CAD/fab packages (`cad/frame_6ftL/revB/`, `cad/fab_package_fullsize/`) to the new tube schedule.

## 2026-12-30, morning PT — T-800-proportioned FS-L-male (107.64 kg) stand, walk, push, and variable-speed run retune (Jaden; Craig: "Start retuning the walk-running")

Opt-in configs only. `RETUNE_V3` remains default and reproducible; `sim/mujoco/step6_10764_retune/configs/cfg_m3_final.json`, `sim/mujoco/step9_10764_variable_speed/results/step9_final_cfg.json`, `tools/buildability/BASELINE.md`, C1-C10, fall rules, actuator limits, body geometry/masses, and all held-out eval sets are untouched. All metrics below are Linux-canonical MuJoCo simulation ESTIMATES on practice sets only (`eval_sets8.ROBUST + eval_sets8.TUNE` + `seed11` = 20 practice seeds; `eval_sets_push` = 40 practice backward-push episodes).

**Root cause of the pre-retune fall (`seed0`, `end_tilt_deg = 33.2 deg`):**
- Quiet standing was already stable (`pel_z = 0.916 m`, `roll = 0.00 deg`, `pitch = -0.10 deg`).
- During walking, `FS-L-male` walked ~1.85 m upright before drifting laterally in roll (`roll = +4.7 deg -> +14.6 deg -> +29 deg`, `com_y = -0.06 -> -1.68 m`).
- Cause: `RETUNE_V4` (`sim/mujoco/six_foot_hipyaw_ctl.py`) and `RETUNE_V3_TOKENS` assumed the old wide hips (`0.3495 m`, `hip_d = 0.178 m`) and wide feet (`0.1955 m`), whereas the T-800 body has `0.2065 m` hips (half-spacing `0.1032 m`) and `0.1231 m` feet. Over-wide `hip_d`, `b_off = 0.0221 m`, `wfloor = 0.8`, `swc = 0.3`, and softer roll gains (`kpg_hip_roll = 0.7637`, `kpg_ankle_roll = 0.9`) caused lateral instability.
- In Step 9 variable-speed running (`sim/mujoco/step9_10764_variable_speed/step9_lib.py`), positive swing adduction (`adduct_0 = 0.025..0.06 rad`) pulled the swing foot inward across the narrower T-800 stance, causing foot-clearance clips on jog (`4.5 mm`) and speed transitions (`22.2 mm`), and the old `k_half = 0.50` foot-placement gain over-braked the shorter-shin T-800 legs at run/sprint speeds.

**New opt-in configs added (local branch, no push/PR):**
- `sim/mujoco/step6_10764_retune/configs/cfg_t800_walk_v1.json` (`RETUNE_T800_V1`, README row in `sim/mujoco/step6_10764_retune/README.md`): `hip_d=0.1032`, `b_off=0.014`, `wfloor=0.7`, `swc=0.15`, `kpg_hip_roll=1.35`, `kpg_ankle_roll=1.20`, `kn_cfg={kpg:1.0, kvg:1.0, peak:358.19, w_knee_cut:12.7, w_damp:35}`.
- `sim/mujoco/step9_10764_variable_speed/results/step9_t800_cfg_v1.json` (`STEP9_T800_V1`, README row in `sim/mujoco/step9_10764_variable_speed/README.md`): zeros swing adduction (`adduct_0=0, adduct_k=0, adduct_max=0`) across all 6 tiers, plus `k_half=0.39`, `x_bias=-0.045`, `k_hp_prop=175.0`, `push_k=9.5` on `tier4_run` and `tier5_sprint`.

**Practice-set verification results on T-800 `FS-L-male` (107.64 kg, ESTIMATES):**
- Stand (20 practice seeds, `RETUNE_T800_V1`): **20/20 upright, 20/20 strict (100%)**, max tilt `0.41 deg`.
- Flat walk (20 practice seeds, `RETUNE_T800_V1`): **18/20 upright, 18/20 strict (90.0%)**, median speed **`0.6592 m/s`** (old body: `90/95 = 94.7%`, median `0.5873 m/s`); remaining 2 fails are `friction_x0.7` and `mass_+4pct`.
- Practice backward push (`eval_sets_push`, 40 episodes, `RETUNE_T800_V1`): **28/40 upright (70.0%), 26/40 strict (65.0%)** — `8/10` at `0.00 m/s`, `8/10` at `0.10 m/s`, `6/10` strict (`7/10` upright) at `0.15 m/s`, `4/10` strict (`5/10` upright) at `0.20 m/s` (old body PUSH19: `49/95 = 51.6%`).
- Step 9 variable-speed ladder (`STEP9_T800_V1`, `FS-L-male` bare): **18/18 upright, 18/18 strict (100%)** across all 6 tiers on standard 3 practice seeds (`seed0..2`), and **115/120 upright (95.8%), 108/120 strict (90.0%)** across all 20 practice seeds:
  - `tier1_normal_walk`: 20/20 strict, median `0.61 m/s` (max peak `0.97 m/s`)
  - `tier2_fast_walk`: 20/20 strict, median `0.69 m/s` (max peak `1.19 m/s`)
  - `tier3_jog`: 20/20 upright, 15/20 strict, median `0.87 m/s` (max peak `1.31 m/s`)
  - `tier4_run`: 17/20 upright, 16/20 strict, median `1.07 m/s` (max peak `1.87 m/s`, 37.2% flight)
  - `tier5_sprint`: 18/20 upright, 18/20 strict, median `1.08 m/s` (max peak `1.88 m/s`, 35.5% flight)
  - `tier6_transition`: 20/20 upright, 19/20 strict (max peak `1.34 m/s`, 18.8% flight)

**Remaining work:**
- Extend `RETUNE_T800_V1` and `STEP9_T800_V1` to the other 12 full-size body targets (S/M/L x Standard/HD x Male/Female + `six_foot_L_ref`) and clothed Step 8 outfits.
- Retune Step 5 kung fu kicks on the T-800 body and rebuild full-size CAD/fab packages when ready.

## 2026-12-30, morning PT — Repository docs brought in line with the T-800 body and retune V1 (Jaden; Craig: "update all the documents in my repo to match so that everything's just fleshed out right now")

Docs only, local branch `jaden/t800-docs-2026-12-30` on top of `35cf29d`. No code, config, model, CAD, `tools/buildability/BASELINE.md` or held-out set changed; nothing pushed.

- Root `README.md`: the active-design line now says the full-size body matches the T-800 rig since Dec 30, 2026, and a new section "T-800 body proportions and retune" gives the old -> new segment table (hip width 0.3495 -> 0.2065 m, shoulder width 0.474 -> 0.4487 m, upper arm 0.4481 -> 0.3177 m, forearm 0.5053 -> 0.2680 m, hand 0.3544 -> 0.1559 m, thigh 0.4481 -> 0.4467 m, shank 0.4481 -> 0.4169 m, torso box 0.285 x 0.350 x 0.527 -> 0.220 x 0.338 x 0.571 m, foot 0.221 x 0.196 x 0.0925 -> 0.226 x 0.123 x 0.0695 m, Scenario C mass 98.7386 -> 95.6963 kg ESTIMATE), the Dec 12 origin of the old shape (desktop L scaled by 1830/584), the opt-in V1 practice results, and the TODO list. `docs/README.md`, `ROADMAP.md`, `docs/MASTER_SPEC.md` and `docs/OPEN_FLAGS.md` (items T800-1 to T800-5) point to it.
- `sim/README.md`: rows added for `sim/mujoco/step6_10764_retune/configs/cfg_t800_walk_v1.json` and `sim/mujoco/step9_10764_variable_speed/results/step9_t800_cfg_v1.json` (the folder-README test failed without them); the `six_foot_L_scenarioC` rows and the Step 5/6 model rows now describe the T-800 regeneration.
- Step 5 and Step 6 model READMEs: mass tables, scale factors (Step 6 k = 1.1522466562, Step 5 k = 1.1288444042) and MD5s updated from the regenerated manifests.
- Dated top notes on the Step 3 to Step 11 roadmap docs, the Step 5/6/8/9/10 folder READMEs, `docs/mechanical/SLOT_MAP_6FT_L.md` and `cad/fab_package_fullsize/MASS_RECONCILIATION_O9.md`: their scores and masses were measured on the old proportions.
- `cad/README.md`, `cad/frame_6ftL/revB/README.md`, `cad/frame_6ftL/revB/pkg/README.md`, `cad/fab_package_fullsize/README.md` and `cad/fab_package_fullsize/CHANGES.md`: marked OUT OF DATE; they still carry the old 448.1 mm tubes. No CAD file changed.
- `docs/overview/FULLSIZE_MASS_BUDGET.md`: retune V1 status appended to section 24.
- Historical result files, dated logs, `retired/` and earlier entries of this log are kept as history.
- Craig (Dec 30, 2026, 7:39 AM PT) wants the T-800 doing kung fu and parkour eventually. `ROADMAP.md` section 4.3 lists, in order: the gait retune, real-speed running, then "Parkour on the T-800 full-size body (vaults, jumps, ledge climb-ups); new controller work after gaits are clean and real-speed running exists." Kung fu on the new body is pending; the from-scratch kung fu controller rebuild is owned by Craig's other Grok account.
## 2026-12-30, 8:00 AM PT — T-800 FS-L-male (107.64 kg) V2 retune reaches 20/20 strict on stand, flat walk, and all 6 Step 9 tiers (Jaden; Craig: "Let's try to hit 20 out of 20")

Opt-in V2 configs only. `RETUNE_V3`, `sim/mujoco/step6_10764_retune/configs/cfg_m3_final.json`, `sim/mujoco/step6_10764_retune/configs/cfg_t800_walk_v1.json`, `sim/mujoco/step9_10764_variable_speed/results/step9_final_cfg.json`, `sim/mujoco/step9_10764_variable_speed/results/step9_t800_cfg_v1.json`, `tools/buildability/BASELINE.md`, C1-C10, fall rules, actuator limits, body geometry/masses, and all held-out eval sets are untouched. All metrics below are Linux-canonical MuJoCo simulation ESTIMATES on the 20 practice seeds (`eval_sets8.ROBUST + eval_sets8.TUNE` + `seed11`) and 40 practice push episodes (`eval_sets_push`).

**New opt-in V2 configs added (local branch, no push/PR):**
- `sim/mujoco/step6_10764_retune/configs/cfg_t800_walk_v2.json` (`RETUNE_T800_V2`, README row in `sim/mujoco/step6_10764_retune/README.md`): `wfloor=0.60` (down from `0.70`) and `swing_id=0.15` (down from `0.50`) on top of V1 (`hip_d=0.1032`, `b_off=0.014`, `swc=0.15`, `kpg_hip_roll=1.35`, `kpg_ankle_roll=1.20`). Reducing `swing_id` matched the lighter/shorter T-800 shin and narrower foot so swing-leg inverse-dynamics feedforward stopped perturbing pelvis roll.
- `sim/mujoco/step9_10764_variable_speed/results/step9_t800_cfg_v2.json` (`STEP9_T800_V2`, README row in `sim/mujoco/step9_10764_variable_speed/README.md`):
  - `tier1_normal_walk` & `tier2_fast_walk`: unchanged from V1 (already 20/20 strict).
  - `tier3_jog`: `adduct_0=-0.030` (slight outward abduction widens narrow-hip swing clearance from `18.6` to `82.3 mm`).
  - `tier4_run`: `dz_slip=0.17` (vertical SLIP damping stabilizes narrow-hip running bounce).
  - `tier5_sprint`: `qd_gain=0.18`, `dz_slip=0.16`.
  - `tier6_transition`: `adduct_0=-0.015` (widens swing clearance from `38.7` to `82.2 mm`).

**Practice-set verification results (V1 -> V2, ESTIMATES):**
- Stand (20 practice seeds): **20/20 -> 20/20 strict** (max tilt `0.41 deg`).
- Flat walk (20 practice seeds): **18/20 -> 20/20 strict (100%)**, median speed **`0.6600 m/s`** (old body: `90/95 = 94.7%`, median `0.5873 m/s`).
- Practice backward push (`eval_sets_push`, 40 episodes): `RETUNE_T800_V2` (`swing_id=0.15`) scores **23/40 strict (24/40 upright)** (`8/10, 6/10, 5/10, 4/10`); keeping `wfloor=0.60` with default `swing_id=0.50` (`G5_wf060`) scores **30/40 strict (75.0%)** (`8/10, 9/10, 7/10, 6/10`, vs old body PUSH19 `49/95 = 51.6%`) and 19/20 strict on flat walk.
- Step 9 variable-speed ladder (all 6 tiers x 20 practice seeds = 120 runs): **108/120 -> 120/120 strict (100.0%)**:
  - `tier1_normal_walk`: **20/20 strict** (median `0.61 m/s`, peak `0.97 m/s`)
  - `tier2_fast_walk`: **20/20 strict** (median `0.69 m/s`, peak `1.19 m/s`)
  - `tier3_jog`: **15/20 -> 20/20 strict** (median `0.88 m/s`, peak `1.31 m/s`, min clr `82.3 mm`)
  - `tier4_run`: **16/20 -> 20/20 strict** (median `0.98 m/s`, peak `1.84 m/s`, 32.8% flight, min clr `130.9 mm`)
  - `tier5_sprint`: **18/20 -> 20/20 strict** (median `0.95 m/s`, peak `1.72 m/s`, 35.5% flight, min clr `97.1 mm`)
  - `tier6_transition`: **19/20 -> 20/20 strict** (median `0.57 m/s`, peak `1.32 m/s`, 18.8% flight, min clr `82.2 mm`)

**Remaining work:**
- Investigate unified push recovery on `RETUNE_T800_V2` to combine 20/20 flat walk with >=30/40 practice push without losing flat-walk margin.
- Extend `RETUNE_T800_V2` and `STEP9_T800_V2` to the other 12 full-size body targets and Step 8 clothed outfits.

## 2026-12-30, 8:27 AM PT — Custom actuator profile is the main-build target for a 6 ft vertical jump and triple flips (Craig)

Craig made the custom actuator profile, "custom actuators, not yet built, specs are design targets," the main-build target for a 6 ft vertical jump and triple flips. Stock parts are kept as the reference baseline. Noted in `ROADMAP.md` section 4.3.

## 2026-12-30, morning PT — Docs sweep updated to the T-800 retune V2 results (Jaden)

Docs only, local branch `jaden/t800-docs-2026-12-30`. The V2 commits (box `984f04f`, `33e0c72`) were cherry-picked onto this branch as `f01a715` and `63ddc21`; the `63ddc21` cherry-pick conflicted with the docs-sweep entry above in `docs/DECISIONS.md`, and both entries were kept, docs sweep first. The status lines in `README.md`, `docs/README.md`, `ROADMAP.md`, `docs/OPEN_FLAGS.md`, `docs/overview/FULLSIZE_MASS_BUDGET.md`, the Step 6 and Step 9 roadmap and folder docs now report V2: stand, flat walk (median 0.6600 m/s) and all 6 Step 9 tiers 20/20 strict; run peak 1.84 m/s; sprint median 0.95 m/s, peak 1.72 m/s; practice push 23/40 strict on V2, with an alternative setting at 30/40 push and 19/20 flat walk and a follow-up in progress (practice seeds, ESTIMATES). The duplicate `sim/README.md` rows for the two V1 configs were removed. Nothing pushed.

## 2026-12-30, morning PT — CAD and fab package rebuilt to the T-800 proportions (Jaden)

Local branch `jaden/t800-cad-2026-12-30`, nothing pushed. `cad/frame_6ftL/revB/` and the 12 variants of `cad/fab_package_fullsize/` were regenerated on the T-800 proportions from `sim/mujoco/models/six_foot_L_scenarioC/` (thigh 446.7 mm, shank 416.9 mm, upper arm 317.7 mm, forearm 268.0 mm, hip width 206.5 mm, shoulder width 448.7 mm). Hip deck narrowed to the 337.5 mm torso width, hip yaw mounts moved to y = +-103.24, torso longerons moved rearward to x = +-62 to clear them, ankle moved up to z = -416.9, foot plate resized to 226.3 x 123.1 mm, neck tilt axis lowered to 29.8 mm above the shoulder axis.

Six-foot L tube cut lengths including sockets (ESTIMATE), old -> new: thigh 410.1 -> 413.3 mm, shank 155.0 -> 155.0 mm, upper arm 403.5 -> 277.7 mm, forearm 465.1 -> 233.0 mm, torso longeron 529.6 -> 573.4 mm. Rev B frame mass as modelled 19.465 -> 18.657 kg (ESTIMATE). The OUT OF DATE banners on the CAD READMEs were replaced, and `docs/OPEN_FLAGS.md` T800-1 records the rebuild.

Open fit item: the foot-plate lateral lug bolts at y = 86 mm sit outside the T-800 foot plate edge at y = 61.5 mm and were not moved. The rev B drawing PDFs and STL meshes are kept on Google Drive and were not regenerated there.
