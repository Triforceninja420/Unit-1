# SLOT_MAP_6FT_L.md — six-foot L (1830 mm) slot map: every component mounting position and interface

Written 2026-12-12 by Jade for Craig (voice request, 5:34 AM PT). **Specification only:** nothing purchased, nobody contacted, no sim run. No approved spec is changed.

## 1. Scope and rules

- **Robot:** six-foot L, H 1830 mm, a straight duplication of the small-scale L (584 mm): k = 1830/584 = 3.1336, k² = 9.819, k³ = 30.769, k⁴ = 96.417, √k = 1.7702. Same morphology, joint count and topology; only dimensions and actuator sizes change (`sim/unit1_L_fullsize_6ft.json`).
- **Build rule:** STOCK FIRST (Craig, 5:46 AM PT): use a stock part wherever one meets the requirement; custom only when nothing stock fits. This replaces the custom-assemble-first rule of 5:06 AM PT.
- **Locked actuator baseline:** trimmed config B, $18,010 list (actuators only), locked by Craig at 5:31 AM PT. RobStride RS04 ganged through custom gear stages, plus RS03 (shoulder roll) and RS05 (shoulder yaw). It covers hip pitch, hip roll, hip yaw, knee, ankle pitch, ankle roll, shoulder pitch, shoulder roll, shoulder yaw and elbow (20 joint slots). Everything else is OPEN.
- **Joint requirements:** from the six-foot derived requirements (req.json, block 1830) where present: hip pitch, hip roll, knee, ankle pitch, ankle roll. All other joints: the small-L drawn part's stall / continuous torque × k⁴ and no-load speed ÷ √k, labeled ESTIMATE. These are drawn-part capabilities carried up by similarity, not load calculations.
- **Non-joint slots:** envelope, voltage and interface. The 18 V minimum operating voltage (with firmware derating near the cut) applies. Envelopes that scale are small-L dimensions × k (ESTIMATE).
- **Counting:** a slot is one mounting position. Count = number of positions (L and R counted separately). Rows marked "n/a" record that the design has no such slot and count 0. Harness rows are system-level interfaces, counted once each.

## 2. Summary of counts

| Category | Slots | Covered | Open |
| :--- | ---: | ---: | ---: |
| Joint actuator | 90 | 20 | 70 |
| Sensor / vision / audio | 28 | 0 | 28 |
| Compute / comms | 6 | 0 | 6 |
| Power / battery | 36 | 0 | 36 |
| Audio / indicators / thermal | 9 | 0 | 9 |
| Harness / interconnect | 10 | 0 | 10 |
| **Total** | **179** | **20** | **159** |

Joint-actuator slots by group: covered 20 (legs incl. hip yaw 12, shoulders and elbows 8). Open 70: toes 10; hands 40 (per hand: 4 long fingers × MCP, PIP, DIP, splay = 16, plus thumb CMC, opposition, MCP, IP = 4; 20 per hand); forearm roll and wrists 6; neck tilt, head yaw, neck roll 3; eyes 2 and jaw 1; waist yaw 1 and spine bend 1; shoulder girdle 4; knee stage-2 release push actuators 2.

Small-L servo census for cross-check: 73 servo IDs (69 serial servos + 4 AK45-10) in `docs/electrical/pinout.md`, plus 8 splay servos from the full articulation = 81 actuated joints; plus the later-phase waist yaw, spine bend, neck roll and 4 girdle joints = 88; plus 2 knee stage-2 release actuators = 90 joint-actuator slots.

## 3. Slot map

| ID | Category | Slot (joint or location) | Side | Count | Component type | Scaled requirement | Baseline status | Notes |
| :--- | :--- | :--- | :--- | ---: | :--- | :--- | :--- | :--- |
| S01 | Joint actuator | Hip pitch | L/R | 2 | ganged actuators + custom gear stage | req.json 1830: peak 1211.6 / cont 856.8 N·m, 72.2 rpm  (the six-foot sim model labels this joint's drawn part MX-64AT; the small-L part of record is the AK45-10) | COVERED: 8 × RS04 per side, custom 2.7:1 stage; delivers peak 2462 / cont 821 N·m, 74.1 rpm no-load; short: cont |  |
| S02 | Joint actuator | Hip roll | L/R | 2 | ganged actuators + custom gear stage | req.json 1830: peak 1196.2 / cont 619.4 N·m, 15.9 rpm | COVERED: 2 × RS04 per side, custom 10.4:1 stage; delivers peak 2246 / cont 749 N·m, 19.2 rpm no-load |  |
| S03 | Joint actuator | Hip yaw | L/R | 2 | actuator + custom gear stage | not in req.json; ESTIMATE (small-L drawn XM430-W350-T scaled): stall 379.2 / cont 75.8 N·m, no-load 25.0 rpm; phase-two study used 384 peak / 129 cont N·m (assumed ≥ 40 rpm) | COVERED: 1 × RS04 per side, custom 4.2:1 stage; delivers peak 454 / cont 151 N·m, 47.6 rpm no-load |  |
| S04 | Joint actuator | Knee | L/R | 2 | ganged actuators + custom gear stage | req.json 1830: peak 1460.0 / cont 756.0 N·m, 104.2 rpm | COVERED: 10 × RS04 per side, custom 2:1 stage; delivers peak 2280 / cont 760 N·m, 100.0 rpm no-load; short: speed | stage-1 knee assist spring scales ×k^4: 1.15 × 96.42 = 110.9 N·m at stance flexion (ESTIMATE, spring part for the fabricator) |
| S05 | Joint actuator | Ankle pitch | L/R | 2 | ganged actuators, proximal mount + transmission | req.json 1830: peak 1849.7 / cont 957.8 N·m, 69.0 rpm | COVERED: 9 × RS04 per side, custom 2.8:1 stage; delivers peak 2873 / cont 958 N·m, 71.4 rpm no-load | KNOWN ISSUE: no RS04 fits at the ankle facing the other leg (62.67 mm rule; standing gap 106.5 mm), so the units mount in the shank or thigh with a transmission |
| S06 | Joint actuator | Ankle roll | L/R | 2 | ganged actuators, proximal mount + transmission | req.json 1830: peak 546.6 / cont 283.0 N·m, no speed req (TBD) | COVERED: 2 × RS04 per side, custom 4.4:1 stage; delivers peak 950 / cont 317 N·m, 45.5 rpm no-load | KNOWN ISSUE: same ankle clearance limit as ankle pitch; small-L spec is a 3-DOF ankle (ankles are 3-DOF per Craig 2026-12-11), the six-foot model carries pitch + roll |
| S07 | Joint actuator | Shoulder pitch | L/R | 2 | actuator + custom gear stage | not in req.json; ESTIMATE (small-L drawn MX-64AT scaled): stall 551.7 / cont 110.3 N·m, no-load 34.0 rpm; phase-two study used 413 peak / 96 cont N·m | COVERED: 1 × RS04 per side, custom 4.4:1 stage; delivers peak 475 / cont 158 N·m, 45.5 rpm no-load |  |
| S08 | Joint actuator | Shoulder roll | L/R | 2 | actuator + custom gear stage | not in req.json; ESTIMATE (small-L drawn MX-64AT scaled): stall 551.7 / cont 110.3 N·m, no-load 34.0 rpm; phase-two study used 131 peak / 34 cont N·m | COVERED: 1 × RS03 per side, custom 3.4:1 stage; delivers peak 184 / cont 64 N·m, 57.4 rpm no-load |  |
| S09 | Joint actuator | Shoulder yaw | L/R | 2 | actuator + custom gear stage | not in req.json; ESTIMATE (small-L drawn XM430-W350-T scaled): stall 379.2 / cont 75.8 N·m, no-load 25.0 rpm; phase-two study used 4.8 peak / 1.0 cont N·m | COVERED: 1 × RS05 per side, custom 3.4:1 stage; delivers peak 17 / cont 6 N·m, 141.2 rpm no-load |  |
| S10 | Joint actuator | Elbow | L/R | 2 | actuator + custom gear stage | not in req.json; ESTIMATE (small-L drawn STS3250 scaled): stall 472.8 / cont 151.3 N·m, no-load 42.4 rpm; phase-two study used 386 peak / 75 cont N·m | COVERED: 1 × RS04 per side, custom 4.2:1 stage; delivers peak 454 / cont 151 N·m, 47.6 rpm no-load |  |
| S11 | Joint actuator | Toes (big toe + 4), tendon drive, one servo each | L/R | 10 | tendon servo in the shank + Bowden tendon | not in req.json; at the toe joint ESTIMATE (small-L drawn TOE1 scaled): stall 26.5 / cont 8.8 N·m, no-load 89.3 rpm | OPEN |  |
| S12 | Joint actuator | Long-finger MCP flexion, power-flexor class, tendon | L/R | 8 | tendon servo in the chest pack | per human-hand sizing, TBD | OPEN | hand baseline pick 3a |
| S13 | Joint actuator | Long-finger PIP flexion, tendon | L/R | 8 | tendon servo in the chest pack | per human-hand sizing, TBD | OPEN |  |
| S14 | Joint actuator | Long-finger DIP flexion, tendon | L/R | 8 | tendon servo in the chest pack | per human-hand sizing, TBD | OPEN | separate DIP actuator at L (coupled DIP only at S, HD-S, M) |
| S15 | Joint actuator | Finger splay (index, middle, ring, little), tendon | L/R | 8 | tendon servo in the torso/chest pack | per human-hand sizing, TBD | OPEN | full-articulation item 2 |
| S16 | Joint actuator | Thumb CMC flexion, tendon | L/R | 2 | tendon servo in the chest pack | per human-hand sizing, TBD | OPEN |  |
| S17 | Joint actuator | Thumb opposition (STS3215 on 10 mm drum), tendon | L/R | 2 | tendon servo in the chest pack | per human-hand sizing, TBD | OPEN | key-pinch swap, full articulation |
| S18 | Joint actuator | Thumb MCP flexion, tendon | L/R | 2 | tendon servo in the chest pack | per human-hand sizing, TBD | OPEN |  |
| S19 | Joint actuator | Thumb IP flexion, tendon | L/R | 2 | tendon servo in the chest pack | per human-hand sizing, TBD | OPEN |  |
| S20 | Joint actuator | Forearm roll | L/R | 2 | servo in the forearm | not in req.json; ESTIMATE (small-L drawn STS3032 scaled): stall 42.5 / cont 14.2 N·m, no-load 62.7 rpm | OPEN |  |
| S21 | Joint actuator | Wrist flexion (1.5:1 stage at L) | L/R | 2 | servo in the forearm + custom 1.5:1 stage | not in req.json; ESTIMATE (small-L drawn STS3032 scaled): stall 42.5 / cont 14.2 N·m, no-load 62.7 rpm at the servo, before the 1.5:1 stage | OPEN |  |
| S22 | Joint actuator | Wrist deviation | L/R | 2 | servo in the forearm | not in req.json; ESTIMATE (small-L drawn STS3032 scaled): stall 42.5 / cont 14.2 N·m, no-load 62.7 rpm | OPEN |  |
| S23 | Joint actuator | Neck tilt | centre | 1 | servo in the torso | not in req.json; ESTIMATE (small-L drawn STS3215 scaled): stall 156.0 / cont 37.8 N·m, no-load 23.7 rpm | OPEN |  |
| S24 | Joint actuator | Head yaw | centre | 1 | servo in the neck link | not in req.json; ESTIMATE (small-L drawn STS3032 scaled): stall 42.5 / cont 14.2 N·m, no-load 62.7 rpm | OPEN | head turn ±80° (full-articulation item 9) is a firmware limit on this servo |
| S25 | Joint actuator | Neck side bend (roll) | centre | 1 | servo, roll stage between neck tilt and head yaw | not in req.json; ESTIMATE (small-L drawn STS3032 scaled): stall 42.5 / cont 14.2 N·m, no-load 62.7 rpm | OPEN | full-articulation item 4; not in the six-foot sim model |
| S26 | Joint actuator | Eye gaze (horizontal) | L/R | 2 | servo per eye hemisphere in the head | no torque requirement in the repo; drawn STS3032; eye Ø 17.5 × k = 54.8 mm | OPEN |  |
| S27 | Joint actuator | Jaw | centre | 1 | servo + linkage in the head | no torque requirement in the repo; drawn STS3032; ESTIMATE (small-L drawn STS3032 scaled): stall 42.5 / cont 14.2 N·m, no-load 62.7 rpm (drawn part capability) | OPEN | jaw servo, horn and linkage not drawn on the small L (TBD) |
| S28 | Joint actuator | Waist joint (waist yaw, spine rotation) | centre | 1 | servo + custom 2.5:1 pinion/ring on hollow bearing | requirement TBD (sizing in progress) | OPEN | added by Craig 5:45 AM PT as a new joint for the six-foot L |
| S29 | Joint actuator | Spine joint (spine bend, pitch) | centre | 1 | actuator direct on lateral pitch axis + torsion spring | requirement TBD (sizing in progress) | OPEN | added by Craig 5:45 AM PT as a new joint for the six-foot L |
| S30 | Joint actuator | Shoulder girdle elevation | L/R | 2 | servo + custom 3:1 stage + spring | not in req.json; ESTIMATE (small-L drawn MX-64AT scaled): stall 551.7 / cont 110.3 N·m, no-load 34.0 rpm at the servo, before 3:1 | OPEN | full-articulation item 5, paper design; not in the six-foot sim model; deferred by chest packaging |
| S31 | Joint actuator | Shoulder girdle protraction | L/R | 2 | servo, vertical axis | not in req.json; ESTIMATE (small-L drawn XM430-W350-T scaled): stall 379.2 / cont 75.8 N·m, no-load 25.0 rpm | OPEN | full-articulation item 5, paper design; not in the six-foot sim model; deferred by chest packaging |
| S32 | Joint actuator | Knee stage-2 release push actuator | L/R | 2 | solenoid or micro servo, keeper gate | small-L force at the actuator through a 4:1 lever 12 N at L; scales ×k^3 = 369 N (ESTIMATE); envelope 10 × 12 × 16 mm × k = 31.3 × 37.6 × 50.1 mm | OPEN | present at M, L, HD, HD-S, HD-M; not at S |
| S33 | Sensor / vision | Brow vision camera | centre | 1 | MIPI CSI-2 camera on the brow above the eyes | ≥ 120° horizontal FOV (Craig 2026-12-10), MIPI CSI-2 to the SBC, fixed focus, visible light with IR-cut, ≤ 10 g (small-L module limit, not scaled); brow slot 12 × 8 mm × k = 37.6 × 25.1 mm | OPEN | eyes carry no camera |
| S34 | Sensor / vision | Stereo eye cameras | L/R | 2 | camera in each eye | stereo pair, one per eye; interface, FOV and resolution TBD (parts being picked) | OPEN | added by Craig 5:48 AM PT |
| S35 | Sensor / vision | IMU (9-DoF, fused, I2C) | centre | 1 | IMU on the controller board (upper pod half) | I2C on the IMU bus (GPIO 8/9 on the small L); 3.3 V from the controller board; scaling does not change the interface | OPEN |  |
| S36 | Sensor / vision | Fingertip + palm-heel pad sensors | L/R | 12 | sealed MEMS barometer in the pad silicone, 6 per hand | small-L pocket 3.0 × 3.0 × 1.2 mm × k = 9.4 × 9.4 × 3.8 mm; read by the palm hub | OPEN | full-articulation touch sensing |
| S37 | Sensor / vision | Palm sensor hub | L/R | 2 | small MCU per hand reading the 6 pad sensors, answers on the hand bus | interface: hand bus (STS-style serial); 6 V | OPEN |  |
| S38 | Sensor / vision | Dock IR receivers | L/R | 2 | demodulating IR receiver, back of the pelvis beside the pod contacts | 3.3 V supply, 3-core signal; interface to controller GPIO | OPEN |  |
| S39 | Sensor / vision | Torso-skin and pod back-face temperature sensors | centre | 2 | temperature sensor, 39 °C cut-off / session limit | interface TBD (part not selected on the small L) | OPEN |  |
| S40 | Sensor / vision | BMS current sensor | centre | 1 | pack current sensor read by the BMS | range must cover the six-foot pack current (TBD) | OPEN |  |
| S41 | Sensor / vision | Main-feed current sensor | centre | 1 | bidirectional current sensor on the battery main feed | small L: ±2 %, ≥ 100 Hz, ±150 A; digital (I2C) output. Six-foot current scales ×k^3.5 = 54.5, so ±150 × 54.5 ≈ ±8170 A if the pack stays at the small-L 6S voltage (ESTIMATE; lower if the pack voltage class rises) | OPEN |  |
| S42 | Sensor / vision | Knee stage-2 seat sensor | L/R | 2 | microswitch or Hall switch at the keeper | interface TBD | OPEN |  |
| S43 | Sensor / vision | Joint position encoders | — | 0 | integrated in each actuator/servo | no separate encoder slot in the design; feedback comes from the actuators themselves | n/a (integrated) |  |
| S44 | Sensor / vision | Foot contact / force sensors | L/R | 0 | none specified | no foot sensor is specified in the current design (an archived design had a 4-zone FSR matrix per sole) | n/a (not in design) |  |
| S45 | Sensor / audio | Binaural microphones (one per ear) | L/R | 2 | microphone per ear in the head | per-ear binaural input to the SBC audio path; interface and sensitivity TBD (parts being picked) | OPEN | added by Craig 5:48 AM PT |
| S46 | Compute / comms | Motion controller | centre | 1 | MCU controller board (upper pod half), servo buses + CAN | logic 5 V; interfaces: servo serial buses, CAN, USB to SBC, safety signals | OPEN |  |
| S47 | Compute / comms | Onboard SBC | centre | 1 | Jetson Orin Nano-class SBC (upper pod half) | SBC branch 12.0 V on the small L; CSI camera input; USB host to controller and BMS | OPEN |  |
| S48 | Compute / comms | Isolated CAN transceiver | centre | 1 | CAN transceiver on the controller board | ISO 11898-2, ≥ 1 Mbps, 3.3 V logic, isolated; bus must reach all CAN actuators (count TBD for the locked set) | OPEN |  |
| S49 | Compute / comms | Half-duplex servo bus buffer | centre | 1 | bus buffer, controller UART to single-wire TTL servo bus | 3.3/5 V logic | OPEN |  |
| S50 | Compute / comms | Hand node | L/R | 2 | small MCU mastering its own hand bus, one device on the main servo bus | 6 V; hand bus carries 20 servos + palm hub per hand on the small L | OPEN |  |
| S51 | Power / battery | Battery pack | centre | 1 | main battery in the rear pod / pelvis | scaled energy 6646.1 Wh, scaled mass 27.69 kg (sim/unit1_L_fullsize_6ft.json, small-L 6S 216 Wh × k^3); must stay ≥ 18 V minimum operating voltage at the cut, with firmware derating near the cut; must also sit inside the locked actuators' input window (RS04 listing: 15–60 V, rated 48 V); pack is now 54.6 V (13S) (Craig 5:48 AM PT), which replaces 6S | OPEN | 54.6 V (13S) pack per Craig 5:48 AM PT; BMS series count follows 13S |
| S52 | Power / battery | BMS | centre | 1 | BMS with contactor mode, balance leads, temperature sensors | series count and current to match the six-foot pack (TBD); contactor output drives the coil driver | OPEN |  |
| S53 | Power / battery | Main contactor K1 + coil driver | centre | 1 | DC contactor, E-stop in coil loop, in the rear pod | current rating ≥ six-foot main-feed bound (TBD; small L 125 A class, scales ×k^3.5) | OPEN |  |
| S54 | Power / battery | Second main contactor in series | centre | 1 | DC contactor, pack side of the reserve-bank tap | same rating class as K1 | OPEN |  |
| S55 | Power / battery | Group contactors K2 (non-leg), K3 (leg) | centre | 2 | DC contactors for the controlled stop, rear pod | rating TBD for six-foot currents | OPEN |  |
| S56 | Power / battery | E-stop switch | centre | 1 | latching mushroom, NC, in K1 coil loop | coil-loop rated | OPEN |  |
| S57 | Power / battery | Service disconnect | centre | 1 | 3-pole manual disconnect | rating TBD | OPEN |  |
| S58 | Power / battery | Main fuse + holder | centre | 1 | main fuse | small L 125 A; six-foot rating TBD (×k^3.5 ESTIMATE) | OPEN |  |
| S59 | Power / battery | Fuse / distribution boards (input, output) + branch fuses | centre | 2 | custom heavy-copper fuse boards in the rear pod | branch count follows the six-foot actuator rails (TBD) | OPEN |  |
| S60 | Power / battery | Safety board (watchdog, cut latch, K3 driver) | centre | 1 | custom board in the rear pod | 15 s watchdog on the small L | OPEN |  |
| S61 | Power / battery | Battery distribution bus bar | centre | 1 | bus bar feeding converter input fuses | ≥ main-feed current, voltage class of the pack | OPEN |  |
| S62 | Power / battery | Branch DC-DC converters | centre | 12 | one converter per branch (small L: 6 × 12 V-class, 5 × 6 V, 1 × SBC) | input must cover the pack range down to the 18 V minimum; branch rails depend on the chosen actuators/servos (TBD) | OPEN | branch count may change with the locked actuator set |
| S63 | Power / battery | Logic 5 V converter | centre | 1 | 5 V regulator for controller + IMU | input covers pack range incl. 18 V minimum | OPEN |  |
| S64 | Power / battery | Over-voltage cut-off modules | centre | 7 | OVC modules on branch outputs (6) and charge path (1) | trip points TBD for six-foot rails | OPEN |  |
| S65 | Power / battery | Reserve bank (controlled lowering) | centre | 1 | supercapacitor/reserve bank in the rear pod | energy scales with lowering power × time (TBD) | OPEN |  |
| S66 | Power / battery | Regen brake clamp | centre | 1 | resistor + switch + comparator on the leg bus | thresholds TBD | OPEN |  |
| S67 | Power / battery | Robot-side dock charge contacts | centre | 1 | pogo contacts on the pod rear face + 7.5 A charge fuse + ideal diode + OVC | charge path rating TBD for a 6646 Wh-class pack | OPEN |  |
| S68 | Audio / indicators / thermal | Chest speaker drivers | L/R | 2 | full-range speaker drivers in the chest | 5 V aux from SBC; scaled driver size TBD | OPEN |  |
| S69 | Audio / indicators / thermal | Speaker amplifier | centre | 1 | 2-channel I2S class-D amplifier | I2S from SBC, 5 V | OPEN |  |
| S70 | Audio / indicators / thermal | Head speaker | centre | 1 | speaker in the head | power and interface TBD (parts being picked) | OPEN | added by Craig 5:48 AM PT |
| S71 | Audio / indicators / thermal | Head speaker amplifier | centre | 1 | amplifier for the head speaker | TBD (parts being picked) | OPEN | added by Craig 5:48 AM PT |
| S72 | Audio / indicators / thermal | Eye pupil LEDs + lenses | L/R | 2 | LED behind clear lens per eye | PWM from controller, 5 V aux | OPEN |  |
| S73 | Audio / indicators / thermal | Torso fan | centre | 1 | cooling fan | small L 40 × 40 × 10 mm × k = 125.3 × 125.3 × 31.3 mm envelope (ESTIMATE) | OPEN |  |
| S74 | Audio / indicators / thermal | PCM brick + heat spreaders | centre | 1 | phase-change thermal store + aluminium spreaders | scaled ×k^3 mass (ESTIMATE); thermal need TBD | OPEN |  |
| S75 | Harness / interconnect (54.6 V rewire) | Main feed | robot | 1 | battery main-feed wiring, lugs, connectors, rated for the 54.6 V (13S) pack | 54.6 V (13S) pack; replaces the 6S main feed; gauge and current TBD | OPEN | full rewire, Craig 5:48 AM PT |
| S76 | Harness / interconnect (54.6 V rewire) | Power distribution | robot | 1 | distribution wiring from the bus / fuse boards | 54.6 V (13S) class; replaces the 6S distribution wiring; ratings TBD | OPEN | full rewire, Craig 5:48 AM PT |
| S77 | Harness / interconnect (54.6 V rewire) | Per-limb branches (legs L/R, arms L/R, head/torso) | robot | 4 | branch power wiring, one per limb group | 54.6 V (13S) class input to the limb rails; gauges TBD | OPEN | full rewire, Craig 5:48 AM PT |
| S78 | Harness / interconnect (54.6 V rewire) | CAN buses | robot | 1 | CAN wiring to the CAN actuators | ISO 11898-2, 120 Ω twisted pair; topology TBD for the locked actuator set | OPEN | full rewire, Craig 5:48 AM PT |
| S79 | Harness / interconnect (54.6 V rewire) | Logic rail | robot | 1 | logic supply wiring (controller, IMU, SBC logic) | fed from the 54.6 V (13S) pack through converters; ratings TBD | OPEN | full rewire, Craig 5:48 AM PT |
| S80 | Harness / interconnect (54.6 V rewire) | E-stop wiring | robot | 1 | E-stop loop to the main contactor coil circuit | coil-loop rated at the 54.6 V class; replaces the 6S E-stop wiring | OPEN | full rewire, Craig 5:48 AM PT |
| S81 | Harness / interconnect | Bowden sheaths and tendon lines | robot | 1 | tendon transmission for hands, toes | lengths × k; line rating × k^3 force (ESTIMATE) | OPEN |  |

## 4. Locked baseline detail (config B, per side)

| Joint | Units per side | Unit | Custom stage | Delivers peak / cont N·m | No-load rpm | Requirement peak / cont N·m / rpm |
| :--- | ---: | :--- | ---: | :--- | ---: | :--- |
| hip_pitch | 8 | RS04 | 2.7:1 | 2462.4 / 820.8 | 74.1 | 1211.6 / 856.8 / 72.2 |
| hip_roll | 2 | RS04 | 10.4:1 | 2246.4 / 748.8 | 19.2 | 1196.2 / 619.4 / 15.9 |
| knee | 10 | RS04 | 2:1 | 2280.0 / 760.0 | 100.0 | 1460.0 / 756.0 / 104.2 |
| ankle_pitch | 9 | RS04 | 2.8:1 | 2872.8 / 957.6 | 71.4 | 1849.7 / 957.8 / 69.0 |
| ankle_roll | 2 | RS04 | 4.4:1 | 950.4 / 316.8 | 45.5 | 546.6 / 283.0 / n/a |
| hip_yaw | 1 | RS04 | 4.2:1 | 453.6 / 151.2 | 47.6 | 384 / 129 / ≥ 40 assumed (phase-two study) |
| shoulder_pitch | 1 | RS04 | 4.4:1 | 475.2 / 158.4 | 45.5 | 413 / 96 / ≥ 40 assumed (phase-two study) |
| shoulder_roll | 1 | RS03 | 3.4:1 | 183.6 / 64.3 | 57.4 | 131 / 34 / ≥ 40 assumed (phase-two study) |
| shoulder_yaw | 1 | RS05 | 3.4:1 | 16.8 / 5.5 | 141.2 | 4.8 / 1.0 / ≥ 40 assumed (phase-two study) |
| elbow | 1 | RS04 | 4.2:1 | 453.6 / 151.2 | 47.6 | 386 / 75 / ≥ 40 assumed (phase-two study) |
| **Total** | | | | | | **$18,010** |

Config B shortfalls (nominal 200 rpm basis, from the phase-two cost study): hip pitch continuous −4.2 %, knee speed −4.0 %, ankle pitch continuous −0.02 %. Known issues, not redesigns.

## 5. Known issues and flags (no redesigns)

1. **Ankle packaging:** no RS04 (120 × 120 × 56 mm) fits at the ankle facing the other leg. The scaled clearance rule is 62.67 mm and the standing ankle-to-other-leg gap is 106.5 mm. The ankle pitch and roll units mount in the shank or thigh with a transmission. The walking ankle-to-other-leg shortfall (172–307 mm) is a separate open item; the gait-trajectory ankle-clip pick (option 2) is the chosen approach.
2. **Voltage:** the locked RS04 units are listed at 15–60 V input, rated 48 V (Seeed Studio product page). A 6S pack (18.0–25.2 V) is inside that input range but far below the rated 48 V, so torque and speed at 18–25 V are unverified. The pack is now 54.6 V nominal (13S) with a full rewire (Craig, 5:48 AM PT). 13S Li-ion spans about 39.0 V empty to 54.6 V full (3.0–4.2 V per cell), inside the RS04 15–60 V input window, so the 6S mismatch above no longer applies. The 18 V minimum operating voltage is still met.
3. **Articulation slots not in the six-foot sim model:** waist yaw, spine bend, neck roll and the shoulder girdle are paper designs from the later-phase full articulation (`docs/articulation/SPINE.md` and the other articulation pages). The six-foot model has no spine, finger, eye or jaw bodies. They are listed as OPEN slots because they exist in the small-L design; whether the six-foot straight duplication includes the later-phase joints is not stated by Craig. Craig added the spine and waist joints for the six-foot L at 5:45 AM PT. Spine side bend is an option only (Craig: no side bend).
4. **Upper-body requirements:** hip yaw, shoulders and elbow are not in req.json. The map gives the scaled drawn-part estimate and, beside it, the phase-two study's derived figures, which differ a lot for shoulder yaw (drawn MX-class scaled stall 379 N·m against 4.8 N·m derived peak). Treat the drawn-part figures as capability, not need.
5. **Currents and fusing:** six-foot power scales × k^3.5 = 54.47, so small-L current ratings (125 A main fuse, ±150 A current sensor) scale up by about 54× (ESTIMATE). Ratings are TBD for the fabricator.
6. **Mass:** 694.48 kg at constant density is ×17.0 over the approved 40.82 kg cap (unchanged; needs Craig). Recorded in `sim/unit1_L_fullsize_6ft.json`.
7. **No slot in the design:** foot contact/force sensors (none specified; an archived design had sole FSRs), separate joint encoders (integrated in the actuators).

## 6. For the fabricator (not Craig)

Custom gear stages, bearings, shafts and transmissions for the ganged units; proximal ankle transmissions; tendon hardware for hands and toes; pack voltage class and BMS series count; fuse, contactor and harness ratings for the six-foot currents; sensor and electronics part picks. Nothing is ordered.

## 7. Sources

`sim/unit1_L_fullsize_6ft.json`; six-foot derived requirements and the similar-scaled model metadata (read-only workspace files); phase-two cost study configs (config B); `docs/build/FAB_GUIDE.md` section 4; `docs/parts/BOM.md`; `docs/electrical/pinout.md`; `docs/electrical/ELECTRONICS.md`; `docs/mechanical/HANDS.md`, `HAND_DESIGN.md`, `HEAD_DESIGN.md`, `ARM_WRIST.md`; `docs/articulation/ARTICULATION_OVERVIEW.md`, `docs/articulation/SPINE.md`, `docs/articulation/HANDS_WRISTS.md`, `docs/articulation/NECK_HEAD_GIRDLE.md`; `docs/overview/SCALE.md`.
