# Decisions made for Craig (2026-12-09)

Running list, one line per call I made while Craig was away. Easy calls are decided and recorded here. Hard calls (locked items, safety-relevant power changes, new actuator classes, money) take the most conservative option and are marked **PROPOSED — needs Craig sign-off**. Each phase appends to this file.

## Craig-decided (2026-12-09)

These are Craig's own decisions, not mine and not PROPOSED.

| Ref | Decision | Where applied |
| :--- | :--- | :--- |
| t310u | 7 DoF per arm; 12 V shoulder servo; hand servos in a torso pack; stronger knee servo (pending sim) | commit C |
| t317u | Craig's nine-point systems spec: charging dock, thermal, skin mount, eyeballs, battery, brain, jaw / lip-sync, emergency stop, voice (verbatim in `SYSTEMS_SPEC.md` sections 1–9) | systems spec commits |
| t319u | Two rails only (6 V and 12 V; each leg joint placed on one by its sourced rating, conservatively); battery 4S or larger; SBC, PCM, battery, speakers, eyes, jaw, fan and dock magnets count toward the mass limit; **skin-on is the fully operational condition** ("later add-on" wording removed) | systems spec commit |
| t322u / t323u | **Tiered servos:** DYNAMIXEL XL430 or MX-64 only on hips, shoulders and knees (knees Dynamixel by decision; sim still verifies torque); STS3032 stays on fingers, toes, hands, wrists, forearm roll, head; STS3215-class on the remaining leg joints (ankles). Approved corrections: keep STS3032 on fingers and toes; keep the STS serial bus (not PWM); hips on 12 V; the third controller line is Dynamixel data only, power from the 12 V rail | servo-tier commits |
| t320u | **Mass limit raised from 3.5 kg to 15 kg (about 33.1 lb).** The earlier instruction to flag systems mass above 3.5 kg is superseded. The knee servo call stays PENDING the Phase 3 sim. Phase 3 checks the leg joints at the full skin-on estimated total, not at the cap, and flags any leg servo other than the knees that falls short | README, DESIGN, SCALE, LOCKS, FRAME |

## Decided

| Phase | Decision | Why |
| :--- | :--- | :--- |
| C | Shoulders (all 3 joints per arm): STS3250, 12 V (SUPERSEDED by the Craig-decided DYNAMIXEL tier, t322u) | only stronger 12 V serial servo in the same body size at the time |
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
| S | Per-joint rail log: DYNAMIXEL (hips, shoulders, knees) and C018 ankles on 12 V; elbows STS3215 on 6 V (2.2× margin at 1.8 kg·cm static); all STS3032 on 6 V | sourced voltage ranges; see `SYSTEMS_SPEC.md` section 10 |
| S | MX-64 pocket in the femur: bone 31 → 48 mm wide, clevis section kept 31 mm | pin span stays 27 mm |
| S | Knee pin: 5/16 in × 0.065 in wall 304 tube (7.94 / 4.64 mm), replaces 6 RW 5.15 / 4.39 mm | 6 RW estimated about 707 MPa at the cross-hole under 259 N (3 × 8.79 kg); the new tube about 74 MPa against about 234 MPa yield (3.2×). Supersedes the E knee-pin row |
| S | Dynamixel pockets drawn as hip and shoulder blocks (3 pockets each, 123.9 × 68.1 × 44.5 mm); axles and links not drawn | servo bodies housed, structure TBD |
| S | Battery 4S1P 5.0 Ah proposed capacity; wire and fuse sizes from stall-current sums (main 2 AWG / 100 A) | sourced ampacity tables, conservative bundled column |
| S | Skin 3 mm body / 5 mm load patches (average 3.4 mm), Dragon Skin 10 | sourced Smooth-On data; no earlier thickness existed |
| P5 | Dock printed FDM in PETG, column split into sections on 6 mm dowels | not load-critical; too tall for the SLA build volume |
| P5 | Dock contact head at mid-torso height (0.530 + 0.818) / 2 × H; foot recesses at 0.191 H | Drillis & Contini ratios |
| P5 | Variant sim keeps the shank mass at the base value | lower shank mass gives a higher knee torque (conservative) |
| P4 | Variant scale factors S 1.00 / M 1.15 / L 1.30; Heavy-Duty = L geometry with walls × 1.5, bar depth × 1.25 | all inside the locked 450–600 mm class; S = the base size |
| P4 | Servo pockets do not scale; the MX-64AT knee pocket is used in all four variants | no larger sourced servo class in the repo |
| P4 | Heavy-Duty knee pin 3/8 × 0.065 in 304 tube (Speedy Metals 4468, 9.525 / 6.223 mm); S/M/L keep 5/16 in | sourced stock, same alloy as the approved pin |
| P4 | Skin weight classes Light 2.0 mm / Standard 3.4 mm avg / Heavy 5.0 mm, Dragon Skin 10 | Standard = the Craig-approved spec |
| P4 | Variant mass scaling rules as labelled in `sim/variants.py` | estimates; first weighed build replaces them |

## Craig-approved (t327u)

Items I proposed that Craig signed off on 2026-12-09 (t327u). They are no longer PROPOSED.

| Item | Value |
| :--- | :--- |
| XL430 / MX-64 split | 10 × MX-64AT (hip pitch/roll, shoulder pitch/roll, knees) + 4 × XL430 (hip yaw, shoulder yaw) |
| Dynamixel cost | $3,794.60 for the 14 servos (ROBOTIS web shop, 2026-12-09) |
| New actuator class | DYNAMIXEL accepted under gate 6; bring-up order in `SYSTEMS_SPEC.md` section 10 |
| Third line | Dynamixel chain uses the third of the three ESP32-S3 UARTs; every MX-64 on MX(2.0) firmware |
| 12 V rail setpoint | 11.5 V nominal (XL430 maximum 12.0 V) |
| Battery | 4S1P, 5.0 Ah (72 Wh) |
| Harness | gauges and fuses as in `SYSTEMS_SPEC.md` section 11 (main 2 AWG / 100 A; 12 V trunk 4 AWG / 60 A; leg 8 AWG / 20 A; arm 10 AWG / 10 A; 6 V-A 6 AWG / 36 A; 6 V-B 6 AWG / 35 A; sub-branches 12 AWG / 7.5 A) |
| Knee pin | 5/16 in × 0.065 in wall 304 tube, 3 × body-weight load basis |
| Skin | Dragon Skin 10, 3 mm body, 5 mm load patches |
| MX-64 radial limit | separate load-bearing pivots at every Dynamixel leg and shoulder joint; servo supplies torque only |
| Ankles and elbows | ankles ST-3215-C018 on 12 V; elbows STS3215 on 6 V |
| Dock contacts | 3 + 3 power pogo contacts + 2 sense/data (part of the battery / charge item) |

## PROPOSED — needs Craig sign-off

Still open. The first three cannot be signed off until the work produces them.

| Phase | Item | Conservative default used |
| :--- | :--- | :--- |
| S | MX-64 knee continuous thermal duty: hold torque is 0.64–0.79× of the 20 %-of-stall continuous figure on two legs; **Phase 3 sim: FAIL for a continuous stand** (hold allowed 41–63 % of the time) | PROPOSED: straighter stance (knee flexion ≤ 30.4–37.9°, stance target locked so not applied), or knee gear reduction / second MX-64 |
| S | Hip and shoulder block width 124 mm exceeds human hip width at this scale | **Open until the Phase 4 layout** |
| S | Unselected parts and TBDs (converters, OVP, contactor, fuses, cells, IR, speakers, LEDs, fan, SBC carrier) | sourced numbers only; `SYSTEMS_SPEC.md` section 15 |
| C | Rewording of frozen item 2 in docs/LOCKS.md | proposal only, not applied |
| E | Pin wall strength, toe and finger (0.305 mm wall, estimate about 287 MPa at the cross-hole) | bench-test one pin before relying on it |
| S | MX-64 pocket, hole pattern unverified | envelope pocket plus cover plate; screws TBD |
| S2 | Face servos: 2 eyes and jaw on STS3032, neck tilt on STS3215 (6 V, IDs 68–71) | STS3215 for the neck tilt (4.4–8.9× on a guessed head) |
| S2 | Aluminium heat spreaders, 1.5 mm, under the 20 large servos (148 g) | spreads to PCM and vents |
| S2 | 40 skin snap points (D42-class magnet + 10 × 1 mm steel disc, 55 g) | bench pull test before final count |
| S2 | E-stop breaks the battery main feed (switch or switch-held contactor), no firmware or bus in the path | stricter than frozen item 5 |
| S2 | Conflict d: frame stays printed resin; carbon fibre only as a Phase 4 option | locked mass numbers unchanged |
| S2 | Conflict e: skin opening over the spine contacts; snap-point keep-out around the dock magnets; alternating-polarity dock magnets | keep-out distance TBD by bench test |
| S2 | Conflict f: overvoltage protection on the 12 V rail below 12.0 V | protects the XL430 from a shorted buck at 16.8 V |
| S2 | Conflict g: Unit-1 E-stop text stands alone, cites the DittoBot convention by name only | DittoBot untouched |
| S2 | Conflict h: hand-placed docking until a walk is on the measurement card | walk-in deferred |
| S2 | Conflict i: torso volume likely overfull; PCM / battery may move to the pelvis | checked per size in Phase 4 |
| S2 | Default brain profile at power-up: LOCAL | privacy-first |
| S2 | Chest speaker array minimum: two full-range drivers | parts TBD |
| P3 | PCM brick fixed at 429 g (sim: ≥ 376 g for a 30 min standing scene; 129 g lasts 10–11 min) | budget low end +300 g, total 7.17–8.79 kg |
| P3 | Hip roll (MX-64AT) single-support hold below continuous (0.33–0.42×) | short-duty single-leg holds; shift CoM over the stance foot |
| P3 | Tendon closed loops: loop-length error 2.1–14.1 mm vs 0.5 mm (8 of 8 FAIL) | spring take-up in each loop, or split spools |
| P3 | Elbow and torso-to-palm sheath lost motion above the 0.377 mm limit | firmware elbow-angle compensation, tighter sheath clearance |
| P3 | Knee and elbow child setback 31.5 / 52.0 mm and tongue depth ≤ 21 mm | tibia / forearm CAD follows these (not drawn yet; TBD) |
| P4 | Hip and shoulder blocks: stacked layout, 47.2 × 65.1 × 129.5 mm (hips still 8.6 mm over at S) | committed blocks stay side-by-side until sign-off |
| P4 | Torso volume: S overfull 135–154 %; battery and converters to the pelvis at S | L and Heavy-Duty fit (62–70 %) |
| P4 | Variant-to-skin pairing: S/M/L Standard, Heavy-Duty Heavy | Heavy adds 352 g at L size |
| P4 | Carbon-fibre spar inserts as a Heavy-Duty option only | Heavy-Duty as drawn is resin |
| P5 | Knee one-leg stall margin under 1.5× for M (1.28×), L (1.02×), Heavy-Duty (0.91×): second MX-64AT per knee or knee gear reduction for L and Heavy-Duty | S keeps one MX-64AT (1.63×) |
| P5 | Hip roll one-leg under 1.5× (M 1.44×, L 1.25×, HD 1.07×); ankle C018 under continuous on one leg (L 0.97×, HD 0.87×) | short-duty single-leg holds |
| P5 | Dock contact head carries flat target pads; the spring contacts stay on the robot's spine | pad part TBD |

## Conflicts with locked specs

The full list, (a)–(g) from the brief and (h)–(o) found in the work, is in `SYSTEMS_SPEC.md` section 14. Resolved by Craig: (a) rails, (b) mass, (c) skin-on. Craig-approved: knee pin, gate 6 order, ESP32-S3 UARTs. Open and PROPOSED: (d) carbon-fibre wording, (e) spine contacts and magnets, (f) OVP for the 4S / 12 V buck, (g) DittoBot kill-switch duplication, (h) walk-in docking, (i) torso volume; open until later phases: hip / shoulder block width (Phase 4), knee continuous torque (Phase 3).
