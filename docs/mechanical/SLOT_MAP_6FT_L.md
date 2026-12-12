# SLOT_MAP_6FT_L.md — six-foot L (1830 mm) slot map: every component mounting position and interface

Written 2026-12-12 by Jade for Craig (voice request, 5:34 AM PT). **Specification only:** nothing purchased, nobody contacted, no sim run. No approved spec is changed.

## 1. Scope and rules

- **Robot:** six-foot L, H 1830 mm, a straight duplication of the small-scale L (584 mm): k = 1830/584 = 3.1336, k² = 9.819, k³ = 30.769, k⁴ = 96.417, √k = 1.7702. Same morphology, joint count and topology; only dimensions and actuator sizes change (`sim/unit1_L_fullsize_6ft.json`).
- **Build rule:** STOCK FIRST (Craig, 5:46 AM PT): use a stock part wherever one meets the requirement; custom only when nothing stock fits. This replaces the custom-assemble-first rule of 5:06 AM PT.
- **Placeholder rule:** "assume custom until parts are slotted in" (Craig, 5:57 AM PT). Every OPEN slot is modeled as an ideal custom part sized to that slot's requirement (a placeholder) until a real stock part is chosen and slotted in. Stock-first (5:46 AM PT) is still the goal: a slot converts from the custom placeholder to the stock part only when one is picked and verified against the requirement. Requirement figures are in the "Scaled requirement" column; where a requirement is TBD, the placeholder is sized once it is set.
- **Slotted picks (Craig's standing auto-pick go-ahead, 5:58 AM PT; source: the non-leg parts report):** fingers/thumbs 32 × Feetech STS3215-C018 on a 12 V rail; eyes 2 × STS3032; jaw RobStride RS05; stereo eye cameras Stereolabs ZED Mini; head speaker Dayton PC83-8 with TPA3116D2 amplifier; binaural microphones 2 × SPH0645; waist on the 90 kg basis: torso pitch MyActuator X15-450, torso roll RS04 1:1, waist yaw RS03 1:1; wiring 2 × 13S8P at 54.6 V, 8 fused branches, 10 CAN buses. Leg and arm actuators remain config B for now; a 90 kg "B-lite" set is being sized. **Update 6:42 AM PT:** B-lite is now the six-foot L design (recommended pick, applied under Craig's standing rule that he takes the recommended option): single stock actuators, 1:1, on the leg and arm joints; wrists (plus forearm roll), toes and head yaw RS05 1:1; neck tilt RS03 1:1. Battery: 13S8P. Skin: 2 mm. Config B stays recorded below as the 628.5 kg baseline and is not edited. Mass budget: `docs/overview/FULLSIZE_MASS_BUDGET.md`. Every other open slot stays a custom placeholder (sized to requirement). **Update 7:40 AM PT (slot fill):** every open slot now has a pick (recommended, stock first; custom placeholders only where nothing stock fits), and every slot has a price (section 8). Counts: 175 stock, 8 custom placeholders, 10 n/a under 13S, 0 open. All-slots-filled mass 112.42 kg (ESTIMATE, section 5 item 9). **Update 8:10 AM PT (mass-reduction pass):** 7 stock actuator swaps (torso pitch MyActuator X12-320; torso roll, ankle roll and girdle elevation CubeMars AK80-64; shoulder roll and neck tilt RobStride RS06; neck roll RobStride RS00) and a 1.0 mm cover shell bring the budget to 106.53 kg (ESTIMATE), still 6.53 kg over the 100 kg ceiling; the priced list is $34,889.17. Reaching 100 kg needs a Craig design choice (section 5 item 13; `docs/overview/FULLSIZE_MASS_BUDGET.md` section 9). **Update 8:54 AM PT (scenario C):** deferred S25, S31, S32 and left out S75 (marked deferred to later phase, not deleted); budget **98.74 kg (ESTIMATE)**; priced list $31,565.37. 18 V question settled under the same rule: keep the finger and eye servos on the stepped-down 12 V and 6 V rails.
- **Locked actuator baseline:** trimmed config B, $18,010 list (actuators only), locked by Craig at 5:31 AM PT. RobStride RS04 ganged through custom gear stages, plus RS03 (shoulder roll) and RS05 (shoulder yaw). It covers hip pitch, hip roll, hip yaw, knee, ankle pitch, ankle roll, shoulder pitch, shoulder roll, shoulder yaw and elbow (20 joint slots). Everything else is OPEN.
- **Joint requirements:** from the six-foot derived requirements (req.json, block 1830) where present: hip pitch, hip roll, knee, ankle pitch, ankle roll. All other joints: the small-L drawn part's stall / continuous torque × k⁴ and no-load speed ÷ √k, labeled ESTIMATE. These are drawn-part capabilities carried up by similarity, not load calculations.
- **Non-joint slots:** envelope, voltage and interface. The 18 V minimum operating voltage (with firmware derating near the cut) applies. Envelopes that scale are small-L dimensions × k (ESTIMATE).
- **Counting:** a slot is one mounting position. Count = number of positions (L and R counted separately). Rows marked "n/a" record that the design has no such slot and count 0. Harness rows are system-level interfaces, counted once each.

## 2. Summary of counts

| Category | Slots | Filled (stock) | Filled (custom placeholder) | n/a under 13S | Deferred to later phase | Open |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Joint actuator | 91 | 86 | 0 | 0 | 5 | 0 |
| Sensor / vision / audio | 28 | 28 | 0 | 0 | 0 | 0 |
| Compute / comms | 6 | 6 | 0 | 0 | 0 | 0 |
| Power / battery | 36 | 19 | 7 | 10 | 0 | 0 |
| Audio / indicators / thermal | 9 | 8 | 0 | 0 | 1 | 0 |
| Harness / interconnect | 23 | 23 | 0 | 0 | 0 | 0 |
| **Total** | **193** | **170** | **7** | **10** | **6** | **0** |

**Scenario C adopted (8:54 AM PT):** the later-phase shoulder girdle (S31 elevation 2, S32 protraction 2) and neck roll (S25) are **deferred to later phase**, and the PCM brick (S75) is left out until a measured thermal need sizes it (also marked deferred to later phase). These 6 slots are kept in the map, not deleted. Counts: 170 stock, 7 custom placeholders, 10 n/a, 6 deferred, 0 open. Mass 98.74 kg (ESTIMATE), inside the 80-100 kg target. Priced total $31,565.37 (section 8).

After the slot fill (2026-12-12, 7:40 AM PT, Craig's standing auto-pick rule: recommended, stock first): the 88 open slots became 70 stock, 8 custom placeholders and 10 n/a. The 10 n/a are 8 of the 12 small-L branch-converter positions and 2 of the 7 OVC positions: on the 13S pack every CAN actuator runs direct from 54.6 V, so only 4 converters (two 12 V hand rails, one 12 V SBC/logic/audio rail, one 6 V eye rail) and 4 + 1 OVC modules are needed. The girdle elevation slots count as stock (RS04) and carry a custom 3:1 stage. Every slot has a price in the Price column; the full priced list is section 8.

Before the slot fill (B-lite, 6:42 AM PT): filled 105, open 88. Before B-lite: covered 20, filled 67, open 106. Joint-actuator slots: filled 76 = the 20 leg and arm slots now on B-lite stock picks (legs incl. hip yaw 12, shoulders and elbows 8), fingers and thumbs 32, eyes 2, jaw 1, waist 3, toes 10, forearm roll and wrists 6, neck tilt 1, head yaw 1. Open 15: hands 8 (splay, not in the 32-servo pick), neck roll 1, shoulder girdle 4, knee stage-2 release push actuators 2.

Small-L servo census for cross-check: 73 servo IDs (69 serial servos + 4 AK45-10) in `docs/electrical/pinout.md`, plus 8 splay servos from the full articulation = 81 actuated joints; plus the later-phase waist yaw, spine bend, neck roll and 4 girdle joints = 88; plus 2 knee stage-2 release actuators = 90 joint-actuator slots.

## 3. Slot map

| ID | Category | Slot (joint or location) | Side | Count | Component type | Scaled requirement | Baseline status | Price (USD) | Notes |
| :--- | :--- | :--- | :--- | ---: | :--- | :--- | :--- | :--- | :--- |
| S01 | Joint actuator | Hip pitch | L/R | 2 | single stock actuator (1:1, no stage) | B-lite, 97.15 kg basis: peak 169 / cont 120 N·m, 72.2 rpm (ESTIMATE, 694.48 kg-basis requirement × 97.15/694.48). Scaled (628.5 kg) figure: req.json 1830: peak 1211.6 / cont 856.8 N·m, 72.2 rpm  (the six-foot sim model labels this joint's drawn part MX-64AT; the small-L part of record is the AK45-10) | FILLED (stock, B-lite): 1 × MyActuator RMD-X15-450 per side, 1:1; delivers peak / cont 450 / 145 N·m, 74.5 rpm no-load; X15-450 speed ×0.76 at 54.6 V (ESTIMATE) | $3,030.00 list | B-lite design (6:42 AM PT, recommended pick). Config B baseline was: 8 × RS04 per side, custom 2.7:1 stage; delivers peak 2462 / cont 821 N·m, 74.1 rpm no-load; short: cont |
| S02 | Joint actuator | Hip roll | L/R | 2 | single stock actuator (1:1, no stage) | B-lite, 97.15 kg basis: peak 167 / cont 87 N·m, 15.9 rpm (ESTIMATE, 694.48 kg-basis requirement × 97.15/694.48). Scaled (628.5 kg) figure: req.json 1830: peak 1196.2 / cont 619.4 N·m, 15.9 rpm | FILLED (stock, B-lite): 1 × MyActuator RMD-X15-450 per side, 1:1; delivers peak / cont 450 / 145 N·m, 74.5 rpm no-load; X15-450 speed ×0.76 at 54.6 V (ESTIMATE) | $3,030.00 list | B-lite design (6:42 AM PT, recommended pick). Config B baseline was: 2 × RS04 per side, custom 10.4:1 stage; delivers peak 2246 / cont 749 N·m, 19.2 rpm no-load |
| S03 | Joint actuator | Hip yaw | L/R | 2 | single stock actuator (1:1, no stage) | B-lite, 97.15 kg basis: peak 54 / cont 18 N·m, 40 rpm (ESTIMATE, 694.48 kg-basis requirement × 97.15/694.48). Scaled (628.5 kg) figure: not in req.json; ESTIMATE (small-L drawn XM430-W350-T scaled): stall 379.2 / cont 75.8 N·m, no-load 25.0 rpm; phase-two study used 384 peak / 129 cont N·m (assumed ≥ 40 rpm) | FILLED (stock, B-lite): 1 × RobStride RS03 per side, 1:1; delivers peak / cont 60 / 21 N·m, 195 rpm no-load | $450.00 list | B-lite design (6:42 AM PT, recommended pick). Config B baseline was: 1 × RS04 per side, custom 4.2:1 stage; delivers peak 454 / cont 151 N·m, 47.6 rpm no-load |
| S04 | Joint actuator | Knee | L/R | 2 | single stock actuator (1:1, no stage) | B-lite, 97.15 kg basis: peak 204 / cont 106 N·m, 104.2 rpm (ESTIMATE, 694.48 kg-basis requirement × 97.15/694.48). Scaled (628.5 kg) figure: req.json 1830: peak 1460.0 / cont 756.0 N·m, 104.2 rpm | FILLED (stock, B-lite): 1 × Encos EC-A13720 per side, 1:1; delivers peak / cont 400 / 120 N·m, 126 rpm no-load | $4,740.00 list + unpriced: Stage-1 knee assist spring, 110.9 N·m class | stage-1 knee assist spring scales ×k^4: 1.15 × 96.42 = 110.9 N·m at stance flexion (ESTIMATE, spring part for the fabricator); B-lite design (6:42 AM PT, recommended pick). Config B baseline was: 10 × RS04 per side, custom 2:1 stage; delivers peak 2280 / cont 760 N·m, 100.0 rpm no-load; short: speed |
| S05 | Joint actuator | Ankle pitch | L/R | 2 | single stock actuator, proximal mount + transmission | B-lite, 97.15 kg basis: peak 259 / cont 134 N·m, 69.0 rpm (ESTIMATE, 694.48 kg-basis requirement × 97.15/694.48). Scaled (628.5 kg) figure: req.json 1830: peak 1849.7 / cont 957.8 N·m, 69.0 rpm | FILLED (stock, B-lite): 1 × MyActuator RMD-X15-450 per side, 1:1; delivers peak / cont 450 / 145 N·m, 74.5 rpm no-load; X15-450 speed ×0.76 at 54.6 V (ESTIMATE) | $3,030.00 list + $300.00 custom (ESTIMATE) | KNOWN ISSUE: no RS04 fits at the ankle facing the other leg (62.67 mm rule; standing gap 106.5 mm), so the units mount in the shank or thigh with a transmission; B-lite design (6:42 AM PT, recommended pick). Config B baseline was: 9 × RS04 per side, custom 2.8:1 stage; delivers peak 2873 / cont 958 N·m, 71.4 rpm no-load |
| S06 | Joint actuator | Ankle roll | L/R | 2 | single stock actuator, proximal mount + transmission | B-lite, 97.15 kg basis: peak 76 / cont 40 N·m, n/a rpm (ESTIMATE, 694.48 kg-basis requirement × 97.15/694.48). Scaled (628.5 kg) figure: req.json 1830: peak 546.6 / cont 283.0 N·m, no speed req (TBD) | FILLED (stock, mass pass 8:10 AM PT): 1 × CubeMars AK80-64 per side, 1:1 (120 / 48 N·m, 75 rpm no-load, 0.85 kg); need at the 100 kg basis 78.2 / 41.2 N·m (ESTIMATE); 54.6 V input window to be confirmed (fabricator). Before the mass pass: FILLED (stock, B-lite): 1 × RobStride RS04 per side, 1:1; delivers peak / cont 120 / 40 N·m, 200 rpm no-load | $1,979.80 list + $200.00 custom (ESTIMATE) | KNOWN ISSUE: same ankle clearance limit as ankle pitch; small-L spec is a 3-DOF ankle (ankles are 3-DOF per Craig 2026-12-11), the six-foot model carries pitch + roll; B-lite design (6:42 AM PT, recommended pick). Config B baseline was: 2 × RS04 per side, custom 4.4:1 stage; delivers peak 950 / cont 317 N·m, 45.5 rpm no-load |
| S07 | Joint actuator | Shoulder pitch | L/R | 2 | single stock actuator (1:1, no stage) | B-lite, 97.15 kg basis: peak 58 / cont 13 N·m, 40 rpm (ESTIMATE, 694.48 kg-basis requirement × 97.15/694.48). Scaled (628.5 kg) figure: not in req.json; ESTIMATE (small-L drawn MX-64AT scaled): stall 551.7 / cont 110.3 N·m, no-load 34.0 rpm; phase-two study used 413 peak / 96 cont N·m | FILLED (stock, B-lite): 1 × RobStride RS03 per side, 1:1; delivers peak / cont 60 / 21 N·m, 195 rpm no-load | $450.00 list | B-lite design (6:42 AM PT, recommended pick). Config B baseline was: 1 × RS04 per side, custom 4.4:1 stage; delivers peak 475 / cont 158 N·m, 45.5 rpm no-load |
| S08 | Joint actuator | Shoulder roll | L/R | 2 | single stock actuator (1:1, no stage) | B-lite, 97.15 kg basis: peak 18 / cont 5 N·m, 40 rpm (ESTIMATE, 694.48 kg-basis requirement × 97.15/694.48). Scaled (628.5 kg) figure: not in req.json; ESTIMATE (small-L drawn MX-64AT scaled): stall 551.7 / cont 110.3 N·m, no-load 34.0 rpm; phase-two study used 131 peak / 34 cont N·m | FILLED (stock, mass pass 8:10 AM PT): 1 × RobStride RS06 per side, 1:1 (36 / 11 N·m, 480 rpm, 0.621 kg); need at the 100 kg basis 18.5 / 5.1 N·m, 40 rpm (ESTIMATE). Before the mass pass: FILLED (stock, B-lite): 1 × RobStride RS03 per side, 1:1; delivers peak / cont 60 / 21 N·m, 195 rpm no-load | $420.00 list | B-lite design (6:42 AM PT, recommended pick). Config B baseline was: 1 × RS03 per side, custom 3.4:1 stage; delivers peak 184 / cont 64 N·m, 57.4 rpm no-load |
| S09 | Joint actuator | Shoulder yaw | L/R | 2 | single stock actuator (1:1, no stage) | B-lite, 97.15 kg basis: peak 1 / cont 0 N·m, 40 rpm (ESTIMATE, 694.48 kg-basis requirement × 97.15/694.48). Scaled (628.5 kg) figure: not in req.json; ESTIMATE (small-L drawn XM430-W350-T scaled): stall 379.2 / cont 75.8 N·m, no-load 25.0 rpm; phase-two study used 4.8 peak / 1.0 cont N·m | FILLED (stock, B-lite): 1 × RobStride RS05 per side, 1:1; delivers peak / cont 5.5 / 1.8 N·m, 480 rpm no-load | $220.00 list | B-lite design (6:42 AM PT, recommended pick). Config B baseline was: 1 × RS05 per side, custom 3.4:1 stage; delivers peak 17 / cont 6 N·m, 141.2 rpm no-load |
| S10 | Joint actuator | Elbow | L/R | 2 | single stock actuator (1:1, no stage) | B-lite, 97.15 kg basis: peak 54 / cont 10 N·m, 40 rpm (ESTIMATE, 694.48 kg-basis requirement × 97.15/694.48). Scaled (628.5 kg) figure: not in req.json; ESTIMATE (small-L drawn STS3250 scaled): stall 472.8 / cont 151.3 N·m, no-load 42.4 rpm; phase-two study used 386 peak / 75 cont N·m | FILLED (stock, B-lite): 1 × RobStride RS03 per side, 1:1; delivers peak / cont 60 / 21 N·m, 195 rpm no-load | $450.00 list | B-lite design (6:42 AM PT, recommended pick). Config B baseline was: 1 × RS04 per side, custom 4.2:1 stage; delivers peak 454 / cont 151 N·m, 47.6 rpm no-load |
| S11 | Joint actuator | Toes (big toe + 4), tendon drive, one servo each | L/R | 10 | tendon servo in the shank + Bowden tendon | not in req.json; at the toe joint ESTIMATE (small-L drawn TOE1 scaled): stall 26.5 / cont 8.8 N·m, no-load 89.3 rpm | FILLED (stock, B-lite): RobStride RS05, 1:1 (5.5 / 1.8 N·m, 480 rpm) | $1,100.00 list | B-lite pick 6:42 AM PT; need at 97.15 kg about 3.71 N·m peak (ESTIMATE, scaled drawn-part figure × 97.15/694.48) |
| S12 | Joint actuator | Long-finger MCP flexion, power-flexor class, tendon | L/R | 8 | tendon servo in the chest pack | per human-hand sizing, TBD | FILLED (stock): Feetech STS3215-C018, 12 V rail | $239.92 list | hand baseline pick 3a; auto-pick 5:58 AM PT; STS3215 is a 12 V part (4–14 V), fed from a 48→12 V rail; hand tendon linkages for S12-S19: $200 custom (ESTIMATE), section 8 |
| S13 | Joint actuator | Long-finger PIP flexion, tendon | L/R | 8 | tendon servo in the chest pack | per human-hand sizing, TBD | FILLED (stock): Feetech STS3215-C018, 12 V rail | $239.92 list | auto-pick 5:58 AM PT; STS3215 is a 12 V part (4–14 V), fed from a 48→12 V rail |
| S14 | Joint actuator | Long-finger DIP flexion, tendon | L/R | 8 | tendon servo in the chest pack | per human-hand sizing, TBD | FILLED (stock): Feetech STS3215-C018, 12 V rail | $239.92 list | separate DIP actuator at L (coupled DIP only at S, HD-S, M); auto-pick 5:58 AM PT; STS3215 is a 12 V part (4–14 V), fed from a 48→12 V rail |
| S15 | Joint actuator | Finger splay (index, middle, ring, little), tendon | L/R | 8 | tendon servo in the torso/chest pack | per human-hand sizing, TBD | FILLED (stock, slot-fill 7:40 AM PT): 8 x Feetech STS3215-C018 (4 per hand), 12 V hand rail; splay torque is a fraction of the 2.94 N·m stall (ESTIMATE) | $239.92 list | full-articulation item 2 |
| S16 | Joint actuator | Thumb CMC flexion, tendon | L/R | 2 | tendon servo in the chest pack | per human-hand sizing, TBD | FILLED (stock): Feetech STS3215-C018, 12 V rail | $59.98 list | auto-pick 5:58 AM PT; part of the 32 finger/thumb servos (16 per hand) |
| S17 | Joint actuator | Thumb opposition (STS3215 on 10 mm drum), tendon | L/R | 2 | tendon servo in the chest pack | per human-hand sizing, TBD | FILLED (stock): Feetech STS3215-C018, 12 V rail | $59.98 list | key-pinch swap, full articulation; auto-pick 5:58 AM PT; part of the 32 finger/thumb servos (16 per hand: 5 MCP, 5 PIP, 5 DIP, 1 thumb opposition) |
| S18 | Joint actuator | Thumb MCP flexion, tendon | L/R | 2 | tendon servo in the chest pack | per human-hand sizing, TBD | FILLED (stock): Feetech STS3215-C018, 12 V rail | $59.98 list | auto-pick 5:58 AM PT; part of the 32 finger/thumb servos (16 per hand) |
| S19 | Joint actuator | Thumb IP flexion, tendon | L/R | 2 | tendon servo in the chest pack | per human-hand sizing, TBD | FILLED (stock): Feetech STS3215-C018, 12 V rail | $59.98 list | auto-pick 5:58 AM PT; part of the 32 finger/thumb servos (16 per hand) |
| S20 | Joint actuator | Forearm roll | L/R | 2 | servo in the forearm | not in req.json; ESTIMATE (small-L drawn STS3032 scaled): stall 42.5 / cont 14.2 N·m, no-load 62.7 rpm | FILLED (stock, B-lite): RobStride RS05, 1:1 (5.5 / 1.8 N·m, 480 rpm) | $220.00 list | B-lite pick 6:42 AM PT; need at 97.15 kg about 5.95 N·m peak (ESTIMATE, scaled drawn-part figure × 97.15/694.48) |
| S21 | Joint actuator | Wrist flexion (1.5:1 stage at L) | L/R | 2 | servo in the forearm + custom 1.5:1 stage | not in req.json; ESTIMATE (small-L drawn STS3032 scaled): stall 42.5 / cont 14.2 N·m, no-load 62.7 rpm at the servo, before the 1.5:1 stage | FILLED (stock, B-lite): RobStride RS05, 1:1 (5.5 / 1.8 N·m, 480 rpm) | $220.00 list | B-lite pick 6:42 AM PT; need at 97.15 kg about 5.95 N·m peak (ESTIMATE, scaled drawn-part figure × 97.15/694.48); RS05 drives the joint directly: the small-L 1.5:1 wrist stage is not needed at the light mass |
| S22 | Joint actuator | Wrist deviation | L/R | 2 | servo in the forearm | not in req.json; ESTIMATE (small-L drawn STS3032 scaled): stall 42.5 / cont 14.2 N·m, no-load 62.7 rpm | FILLED (stock, B-lite): RobStride RS05, 1:1 (5.5 / 1.8 N·m, 480 rpm) | $220.00 list | B-lite pick 6:42 AM PT; need at 97.15 kg about 5.95 N·m peak (ESTIMATE, scaled drawn-part figure × 97.15/694.48) |
| S23 | Joint actuator | Neck tilt | centre | 1 | servo in the torso | not in req.json; ESTIMATE (small-L drawn STS3215 scaled): stall 156.0 / cont 37.8 N·m, no-load 23.7 rpm | FILLED (stock, mass pass 8:10 AM PT): RobStride RS06, 1:1 (36 / 11 N·m, 480 rpm, 0.621 kg); need at the 100 kg basis 22.5 / 5.4 N·m, 23.7 rpm (ESTIMATE). Before the mass pass: FILLED (stock, B-lite): RobStride RS03, 1:1 (60 / 21 N·m, 195 rpm) | $210.00 list | B-lite pick 6:42 AM PT; need at 97.15 kg about 21.82 N·m peak (ESTIMATE, scaled drawn-part figure × 97.15/694.48) |
| S24 | Joint actuator | Head yaw | centre | 1 | servo in the neck link | not in req.json; ESTIMATE (small-L drawn STS3032 scaled): stall 42.5 / cont 14.2 N·m, no-load 62.7 rpm | FILLED (stock, B-lite): RobStride RS05, 1:1 (5.5 / 1.8 N·m, 480 rpm) | $110.00 list | head turn ±80° (full-articulation item 9) is a firmware limit on this servo; B-lite pick 6:42 AM PT; need at 97.15 kg about 5.95 N·m peak (ESTIMATE, scaled drawn-part figure × 97.15/694.48) |
| S25 | Joint actuator | Neck side bend (roll) | centre | 1 | servo, roll stage between neck tilt and head yaw | not in req.json; ESTIMATE (small-L drawn STS3032 scaled): stall 42.5 / cont 14.2 N·m, no-load 62.7 rpm | DEFERRED TO LATER PHASE (8:54 AM PT, scenario C adopted under Craig's standing rule that he always takes the recommended option; later-phase full-articulation joint). Last pick before deferral: FILLED (stock, mass pass 8:10 AM PT): RobStride RS00, 1:1 (14 / 5 N·m, 315 rpm, 0.31 kg, 24-60 V); need at the 100 kg basis 6.1 / 2.0 N·m, 62.7 rpm (ESTIMATE). Before the mass pass: FILLED (stock, slot-fill 7:40 AM PT): RobStride RS03, 1:1 (60 / 21 N·m, 195 rpm); need at 97.15 kg about 5.95 N·m peak (ESTIMATE) | deferred (not in the priced total; was $125.00 list) | full-articulation item 4; not in the six-foot sim model |
| S26 | Joint actuator | Eye gaze (horizontal) | L/R | 2 | servo per eye hemisphere in the head | no torque requirement in the repo; drawn STS3032; eye Ø 17.5 × k = 54.8 mm | FILLED (stock): Feetech STS3032-C001 ×2 (6 V rail) | $73.98 list | auto-pick 5:58 AM PT |
| S27 | Joint actuator | Jaw | centre | 1 | servo + linkage in the head | no torque requirement in the repo; drawn STS3032; ESTIMATE (small-L drawn STS3032 scaled): stall 42.5 / cont 14.2 N·m, no-load 62.7 rpm (drawn part capability) | FILLED (stock): RobStride RS05 | $110.00 list + $30.00 custom (ESTIMATE) | auto-pick 5:58 AM PT; jaw linkage |
| S28 | Joint actuator | Waist joint (waist yaw, spine rotation) | centre | 1 | servo + custom 2.5:1 pinion/ring on hollow bearing | requirement TBD in this map; parts report, 90 kg basis: 23 peak / 14 cont N·m, 19.1 rpm (ESTIMATE) | FILLED (stock): RobStride RS03, 1:1 (90 kg basis) | $225.00 list | added by Craig 5:45 AM PT; auto-pick 5:58 AM PT, 90 kg basis |
| S29 | Joint actuator | Spine / torso pitch | centre | 1 | actuator direct on lateral pitch axis + torsion spring | requirement TBD in this map; parts report, 90 kg basis: 89 peak / 54 cont N·m, 14.3 rpm (ESTIMATE) | FILLED (stock, mass pass 8:10 AM PT): MyActuator RMD-X12-320, 1:1 (320 / 85 N·m, 125 rpm, 2.37 kg, 20-70 V); need at the 100 kg basis 98.9 / 60.0 N·m, 14.3 rpm (ESTIMATE). Before the mass pass: FILLED (stock): MyActuator RMD-X15-450 (90 kg basis) | $1,090.00 list | added by Craig 5:45 AM PT; auto-pick 5:58 AM PT, 90 kg basis |
| S30 | Joint actuator | Torso roll | centre | 1 | actuator, lateral bend | requirement TBD in this map; parts report, 90 kg basis: 56 peak / 33 cont N·m, 9.5 rpm (ESTIMATE) | FILLED (stock, mass pass 8:10 AM PT): CubeMars AK80-64, 1:1 (120 / 48 N·m, 75 rpm, 0.85 kg); need at the 100 kg basis 62.2 / 36.7 N·m, 9.5 rpm (ESTIMATE); 54.6 V input window to be confirmed (fabricator). Before the mass pass: FILLED (stock): RobStride RS04, 1:1 (90 kg basis) | $989.90 list | waist joint set of the parts report (torso pitch, torso roll, waist yaw); auto-pick 5:58 AM PT |
| S31 | Joint actuator | Shoulder girdle elevation | L/R | 2 | servo + custom 3:1 stage + spring | not in req.json; ESTIMATE (small-L drawn MX-64AT scaled): stall 551.7 / cont 110.3 N·m, no-load 34.0 rpm at the servo, before 3:1 | DEFERRED TO LATER PHASE (8:54 AM PT, scenario C adopted under Craig's standing rule that he always takes the recommended option; later-phase full-articulation joint). Last pick before deferral: FILLED (stock, mass pass 8:10 AM PT): 1 × CubeMars AK80-64 per side at the servo (120 / 48 N·m, 0.85 kg; need at the 100 kg basis 79.5 / 15.9 N·m at the servo, ESTIMATE) + the same custom 3:1 stage and spring (0.35 kg, $250 per side, ESTIMATE); 54.6 V input window to be confirmed (fabricator). Before the mass pass: FILLED (stock actuator + custom stage, slot-fill 7:40 AM PT): 1 x RobStride RS04 per side at the servo (120 / 40 N·m vs need 77.2 / 15.4 N·m at the servo at 97.15 kg, ESTIMATE) + custom 3:1 stage and spring (placeholder: 0.35 kg, $250 per side, ESTIMATE) | deferred (not in the priced total; was $1,979.80 list + $500.00 custom (ESTIMATE)) | full-articulation item 5, paper design; not in the six-foot sim model; deferred by chest packaging |
| S32 | Joint actuator | Shoulder girdle protraction | L/R | 2 | servo, vertical axis | not in req.json; ESTIMATE (small-L drawn XM430-W350-T scaled): stall 379.2 / cont 75.8 N·m, no-load 25.0 rpm | DEFERRED TO LATER PHASE (8:54 AM PT, scenario C adopted under Craig's standing rule that he always takes the recommended option; later-phase full-articulation joint). Last pick before deferral: FILLED (stock, slot-fill 7:40 AM PT): 1 x RobStride RS03 per side, 1:1 (60 / 21 N·m, 195 rpm vs need 53.0 / 10.6 N·m, 25 rpm at 97.15 kg, ESTIMATE) | deferred (not in the priced total; was $450.00 list) | full-articulation item 5, paper design; not in the six-foot sim model; deferred by chest packaging |
| S33 | Joint actuator | Knee stage-2 release push actuator | L/R | 2 | solenoid or micro servo, keeper gate | small-L force at the actuator through a 4:1 lever 12 N at L; scales ×k^3 = 369 N (ESTIMATE); envelope 10 × 12 × 16 mm × k = 31.3 × 37.6 × 50.1 mm | FILLED (stock, slot-fill 7:40 AM PT): 1 x RobStride RS05 per side (5.5 N·m: about 550 N at a 10 mm arm vs need about 52 N at 97.15 kg, ESTIMATE = 369 N x 97.15/694.48) | $220.00 list | present at M, L, HD, HD-S, HD-M; not at S |
| S34 | Sensor / vision | Brow vision camera | centre | 1 | MIPI CSI-2 camera on the brow above the eyes | ≥ 120° horizontal FOV (Craig 2026-12-10), MIPI CSI-2 to the SBC, fixed focus, visible light with IR-cut, ≤ 10 g (small-L module limit, not scaled); brow slot 12 × 8 mm × k = 37.6 × 25.1 mm | FILLED (stock, slot-fill 7:40 AM PT): Arducam B0179 IMX219 175° (diagonal) wide-angle MIPI CSI-2, 8 MP | $21.04 list + unpriced: CSI cable 15-to-22-pin | eyes carry no camera |
| S35 | Sensor / vision | Stereo eye cameras | L/R | 2 | camera in each eye | stereo pair, one per eye; interface, FOV and resolution TBD (parts being picked) | FILLED (stock): Stereolabs ZED Mini (one stereo unit for the L/R pair) | $399.00 list | added by Craig 5:48 AM PT; auto-pick 5:58 AM PT; USB 3.0 to the SBC |
| S36 | Sensor / vision | IMU (9-DoF, fused, I2C) | centre | 1 | IMU on the controller board (upper pod half) | I2C on the IMU bus (GPIO 8/9 on the small L); 3.3 V from the controller board; scaling does not change the interface | FILLED (stock, slot-fill 7:40 AM PT): Adafruit BNO085 9-DoF (4754), I2C | $29.50 list |  |
| S37 | Sensor / vision | Fingertip + palm-heel pad sensors | L/R | 12 | sealed MEMS barometer in the pad silicone, 6 per hand | small-L pocket 3.0 × 3.0 × 1.2 mm × k = 9.4 × 9.4 × 3.8 mm; read by the palm hub | FILLED (stock, slot-fill 7:40 AM PT): 12 x Bosch BMP585 liquid-resistant MEMS barometer (6 per hand) | unpriced: Bosch BMP585 sealed MEMS barometer | full-articulation touch sensing |
| S38 | Sensor / vision | Palm sensor hub | L/R | 2 | small MCU per hand reading the 6 pad sensors, answers on the hand bus | interface: hand bus (STS-style serial); 6 V | FILLED (stock, slot-fill 7:40 AM PT): 1 x Seeed XIAO ESP32S3 per hand | $19.08 list |  |
| S39 | Sensor / vision | Dock IR receivers | L/R | 2 | demodulating IR receiver, back of the pelvis beside the pod contacts | 3.3 V supply, 3-core signal; interface to controller GPIO | FILLED (stock, slot-fill 7:40 AM PT): 2 x Adafruit TSOP38238 (157) | $3.90 list |  |
| S40 | Sensor / vision | Torso-skin and pod back-face temperature sensors | centre | 2 | temperature sensor, 39 °C cut-off / session limit | interface TBD (part not selected on the small L) | FILLED (stock, slot-fill 7:40 AM PT): 2 x Adafruit TMP117 (4821), I2C, ±0.1 °C | $23.00 list |  |
| S41 | Sensor / vision | BMS current sensor | centre | 1 | pack current sensor read by the BMS | range must cover the six-foot pack current (TBD) | FILLED (stock, slot-fill 7:40 AM PT): integrated current sensing of the JK PB2A16S20P BMS (S53), no separate part | $0 (in another line) |  |
| S42 | Sensor / vision | Main-feed current sensor | centre | 1 | bidirectional current sensor on the battery main feed | small L: ±2 %, ≥ 100 Hz, ±150 A; digital (I2C) output. Six-foot current scales ×k^3.5 = 54.5, so ±150 × 54.5 ≈ ±8170 A if the pack stays at the small-L 6S voltage (ESTIMATE; lower if the pack voltage class rises) | FILLED (stock, slot-fill 7:40 AM PT): Adafruit INA228 (5832), 85 V, 20-bit, I2C, + external 500 A-class shunt (unpriced); the 13S8P continuous rating is 360 A | $14.95 list + unpriced: External shunt for INA228, 500 A class |  |
| S43 | Sensor / vision | Knee stage-2 seat sensor | L/R | 2 | microswitch or Hall switch at the keeper | interface TBD | FILLED (stock, slot-fill 7:40 AM PT): 2 x TI DRV5032 Hall switch + keeper magnet | $0.66 list + unpriced: Keeper magnet |  |
| S44 | Sensor / vision | Joint position encoders | — | 0 | integrated in each actuator/servo | no separate encoder slot in the design; feedback comes from the actuators themselves | n/a (integrated) | — |  |
| S45 | Sensor / vision | Foot contact / force sensors | L/R | 0 | none specified | no foot sensor is specified in the current design (an archived design had a 4-zone FSR matrix per sole) | n/a (not in design) | — |  |
| S46 | Sensor / audio | Binaural microphones (one per ear) | L/R | 2 | microphone per ear in the head | per-ear binaural input to the SBC audio path; interface and sensitivity TBD (parts being picked) | FILLED (stock): 2 × Adafruit SPH0645LM4H (I2S MEMS) | $13.90 list | added by Craig 5:48 AM PT; auto-pick 5:58 AM PT |
| S47 | Compute / comms | Motion controller | centre | 1 | MCU controller board (upper pod half), servo buses + CAN | logic 5 V; interfaces: servo serial buses, CAN, USB to SBC, safety signals | FILLED (stock, slot-fill 7:40 AM PT): Espressif ESP32-S3-DevKitC-1-N8R8 (repo stand-in); the 10 CAN buses run from the SBC through 10 x USB-CAN-A (S79) | $14.25 list |  |
| S48 | Compute / comms | Onboard SBC | centre | 1 | Jetson Orin Nano-class SBC (upper pod half) | SBC branch 12.0 V on the small L; CSI camera input; USB host to controller and BMS | FILLED (stock, slot-fill 7:40 AM PT): NVIDIA Jetson Orin Nano Super Dev Kit, 12 V from the DDR-120C-12 | $399.00 list |  |
| S49 | Compute / comms | Isolated CAN transceiver | centre | 1 | CAN transceiver on the controller board | ISO 11898-2, ≥ 1 Mbps, 3.3 V logic, isolated; bus must reach all CAN actuators (count TBD for the locked set) | FILLED (stock, slot-fill 7:40 AM PT): SK Pang isolated CAN breakout (TI ISO1050, 2.5 kV isolation, 1 Mbps) | $48.01 list |  |
| S50 | Compute / comms | Half-duplex servo bus buffer | centre | 1 | bus buffer, controller UART to single-wire TTL servo bus | 3.3/5 V logic | FILLED (stock, slot-fill 7:40 AM PT): TI SN74LVC2G241DCUR (repo pick) + 3 x Waveshare Bus Servo Adapter (A) for the 2 hand buses and the head bus | $16.02 list |  |
| S51 | Compute / comms | Hand node | L/R | 2 | small MCU mastering its own hand bus, one device on the main servo bus | 6 V; hand bus carries 20 servos + palm hub per hand on the small L | FILLED (stock, slot-fill 7:40 AM PT): 1 x Seeed XIAO ESP32S3 per hand | $19.08 list |  |
| S52 | Power / battery | Battery pack | centre | 1 | main battery in the rear pod / pelvis | scaled energy 6646.1 Wh, scaled mass 27.69 kg (sim/unit1_L_fullsize_6ft.json, small-L 6S 216 Wh × k^3); must stay ≥ 18 V minimum operating voltage at the cut, with firmware derating near the cut; must also sit inside the locked actuators' input window (RS04 listing: 15–60 V, rated 48 V); pack is now 54.6 V (13S) (Craig 5:48 AM PT), which replaces 6S | FILLED (stock): 13S8P Molicel P42A, 54.6 V, 104 cells, 1,572 Wh nominal, 8.74 kg with pack overhead (ESTIMATE) | $830.96 list + $150.00 custom (ESTIMATE) | auto-pick 5:58 AM PT; replaces 6S; was 2 × 13S8P (= 13S16P); 13S8P adopted 6:42 AM PT (recommended pick); about 76 min continuous walking (ESTIMATE) |
| S53 | Power / battery | BMS | centre | 1 | BMS with contactor mode, balance leads, temperature sensors | series count and current to match the six-foot pack (TBD); contactor output drives the coil driver | FILLED (stock, slot-fill 7:40 AM PT): JK PB2A16S20P-V19, 200 A, set to 13S (one 13S8P string) | $190.00 list |  |
| S54 | Power / battery | Main contactor K1 + coil driver | centre | 1 | DC contactor, E-stop in coil loop, in the rear pod | current rating ≥ six-foot main-feed bound (TBD; small L 125 A class, scales ×k^3.5) | FILLED (stock, slot-fill 7:40 AM PT): Gigavac GV200MAB-1, 500 A, 12/24 V coil | $188.00 list |  |
| S55 | Power / battery | Second main contactor in series | centre | 1 | DC contactor, pack side of the reserve-bank tap | same rating class as K1 | FILLED (stock, slot-fill 7:40 AM PT): Gigavac GV200MAB-1 (same class as K1) | $188.00 list |  |
| S56 | Power / battery | Group contactors K2 (non-leg), K3 (leg) | centre | 2 | DC contactors for the controlled stop, rear pod | rating TBD for six-foot currents | FILLED (stock, slot-fill 7:40 AM PT): 2 x TE Kilovac EV100AAANA, 100 A (repo pick) | $425.40 list |  |
| S57 | Power / battery | E-stop switch | centre | 1 | latching mushroom, NC, in K1 coil loop | coil-loop rated | FILLED (stock, slot-fill 7:40 AM PT): 22 mm latching mushroom E-stop, 1NO + 1NC | $9.99 list |  |
| S58 | Power / battery | Service disconnect | centre | 1 | 3-pole manual disconnect | rating TBD | FILLED (stock, slot-fill 7:40 AM PT): ABB DC switch 1000 V, 32 A, 3-pole | $73.33 list |  |
| S59 | Power / battery | Main fuse + holder | centre | 1 | main fuse | small L 125 A; six-foot rating TBD (×k^3.5 ESTIMATE) | FILLED (stock, slot-fill 7:40 AM PT): Littelfuse MEGA 58 V 150 A + 02981001ZXT holder | $38.62 list |  |
| S60 | Power / battery | Fuse / distribution boards (input, output) + branch fuses | centre | 2 | custom heavy-copper fuse boards in the rear pod | branch count follows the six-foot actuator rails (TBD) | FILLED (custom placeholder, slot-fill 7:40 AM PT): 2 heavy-copper fuse / distribution boards ($120 each, ESTIMATE) carrying 8 stock Littelfuse MEGA 58 V branch fuses + holders | $308.96 list + $240.00 custom (ESTIMATE) |  |
| S61 | Power / battery | Safety board (watchdog, cut latch, K3 driver) | centre | 1 | custom board in the rear pod | 15 s watchdog on the small L | FILLED (custom placeholder, slot-fill 7:40 AM PT): safety board (15 s watchdog, cut latch, K3 driver), $150 (ESTIMATE) | $150.00 custom (ESTIMATE) |  |
| S62 | Power / battery | Battery distribution bus bar | centre | 1 | bus bar feeding converter input fuses | ≥ main-feed current, voltage class of the pack | FILLED (custom placeholder, slot-fill 7:40 AM PT): tinned-copper bus bar, 54.6 V class, $40 (ESTIMATE); the stock Blue Sea PowerBar bars found are rated 48 V DC | $40.00 custom (ESTIMATE) |  |
| S63 | Power / battery | Branch DC-DC converters | centre | 12 | one converter per branch (small L: 6 × 12 V-class, 5 × 6 V, 1 × SBC) | input must cover the pack range down to the 18 V minimum; branch rails depend on the chosen actuators/servos (TBD) | 4 FILLED (stock, slot-fill 7:40 AM PT): 2 x Victron Orion-Tr 48/12-30 (hand 12 V rails), 1 x Mean Well DDR-120C-12 (SBC, logic, audio 12 V), 1 x Pololu D36V28F6 (eye 6 V, from 12 V); 8 n/a under 13S (every CAN actuator runs direct from the 54.6 V pack) | $481.97 list | branch count may change with the locked actuator set |
| S64 | Power / battery | Logic 5 V converter | centre | 1 | 5 V regulator for controller + IMU | input covers pack range incl. 18 V minimum | FILLED (stock, slot-fill 7:40 AM PT): Mean Well DDR-15L-5 (18-75 V in, 5 V 3 A) | $20.50 list |  |
| S65 | Power / battery | Over-voltage cut-off modules | centre | 7 | OVC modules on branch outputs (6) and charge path (1) | trip points TBD for six-foot rails | 4 FILLED (stock, slot-fill 7:40 AM PT): PN Labs Protect 5-30 V on the 4 converter outputs; 1 FILLED (custom placeholder): 58 V-class charge-path OVC, $40 (ESTIMATE); 2 n/a under 13S | $99.96 list + $40.00 custom (ESTIMATE) |  |
| S66 | Power / battery | Reserve bank (controlled lowering) | centre | 1 | supercapacitor/reserve bank in the rear pod | energy scales with lowering power × time (TBD) | FILLED (custom placeholder, slot-fill 7:40 AM PT): supercapacitor bank, 54.6 V class, about 1.5 kJ usable from 54.6 to 39 V (about 2.05 F, ESTIMATE), 0.6 kg, $150 (ESTIMATE) | $150.00 custom (ESTIMATE) |  |
| S67 | Power / battery | Regen brake clamp | centre | 1 | resistor + switch + comparator on the leg bus | thresholds TBD | FILLED (custom placeholder, slot-fill 7:40 AM PT): regen clamp tripping below the 60 V actuator maximum, 0.3 kg, $60 (ESTIMATE) | $60.00 custom (ESTIMATE) |  |
| S68 | Power / battery | Robot-side dock charge contacts | centre | 1 | pogo contacts on the pod rear face + 7.5 A charge fuse + ideal diode + OVC | charge path rating TBD for a 6646 Wh-class pack | FILLED (stock, slot-fill 7:40 AM PT): 3 x Mill-Max 811-22-003-30-050101 pogo strips (repo pick); charge fuse + ideal diode unpriced | $10.29 list + unpriced: Charge fuse + ideal diode |  |
| S69 | Audio / indicators / thermal | Chest speaker drivers | L/R | 2 | full-range speaker drivers in the chest | 5 V aux from SBC; scaled driver size TBD | FILLED (stock, slot-fill 7:40 AM PT): 2 x Adafruit 40 mm 4 ohm 5 W (3968) (repo stand-in) | $9.90 list |  |
| S70 | Audio / indicators / thermal | Speaker amplifier | centre | 1 | 2-channel I2S class-D amplifier | I2S from SBC, 5 V | FILLED (stock, slot-fill 7:40 AM PT): 2 x Adafruit MAX98357A I2S (3006) (repo stand-in) | $11.90 list |  |
| S71 | Audio / indicators / thermal | Head speaker | centre | 1 | speaker in the head | power and interface TBD (parts being picked) | FILLED (stock): Dayton PC83-8 | $15.49 list | added by Craig 5:48 AM PT; auto-pick 5:58 AM PT |
| S72 | Audio / indicators / thermal | Head speaker amplifier | centre | 1 | amplifier for the head speaker | TBD (parts being picked) | FILLED (stock): TPA3116D2 amplifier board | $15.98 list | added by Craig 5:48 AM PT; auto-pick 5:58 AM PT |
| S73 | Audio / indicators / thermal | Eye pupil LEDs + lenses | L/R | 2 | LED behind clear lens per eye | PWM from controller, 5 V aux | FILLED (stock, slot-fill 7:40 AM PT): Adafruit NeoPixel 5 mm diffused (1938) + clear acrylic cabochon lenses (unpriced) | $4.95 list + unpriced: Clear acrylic cabochon lenses |  |
| S74 | Audio / indicators / thermal | Torso fan | centre | 1 | cooling fan | small L 40 × 40 × 10 mm × k = 125.3 × 125.3 × 31.3 mm envelope (ESTIMATE) | FILLED (stock, slot-fill 7:40 AM PT): Noctua NF-A12x25 PWM, 120 x 120 x 25 mm, 12 V (inside the 125.3 x 125.3 x 31.3 mm envelope) | $39.99 list |  |
| S75 | Audio / indicators / thermal | PCM brick + heat spreaders | centre | 1 | phase-change thermal store + aluminium spreaders | scaled ×k^3 mass (ESTIMATE); thermal need TBD | DEFERRED TO LATER PHASE (8:54 AM PT, scenario C adopted under Craig's standing rule that he always takes the recommended option; PCM left out until a measured thermal need sizes it). Last pick before deferral: FILLED (custom placeholder, slot-fill 7:40 AM PT): 2.04 kg PureTemp 37X (stock material, one 3.175 kg pack) in a custom enclosure with aluminium spreaders ($80, 0.5 kg, ESTIMATE); size = small-L 0.429 kg x 97.15/20.43 (ESTIMATE) | deferred (not in the priced total; was $189.00 list + $80.00 custom (ESTIMATE)) |  |
| S76 | Harness / interconnect (54.6 V rewire) | Main feed | robot | 1 | battery main-feed wiring, lugs, connectors, rated for the 54.6 V (13S) pack | 54.6 V (13S) pack; replaces the 6S main feed; gauge and current TBD | FILLED (stock): 54.6 V (13S) wiring, part of the rewire with 8 fused branches | $125.40 list | full rewire, Craig 5:48 AM PT; auto-pick 5:58 AM PT |
| S77 | Harness / interconnect (54.6 V rewire) | Power distribution | robot | 1 | distribution wiring from the bus / fuse boards | 54.6 V (13S) class; replaces the 6S distribution wiring; ratings TBD | FILLED (stock): 54.6 V (13S) wiring, part of the rewire with 8 fused branches | $300.00 custom (ESTIMATE) | full rewire, Craig 5:48 AM PT; auto-pick 5:58 AM PT |
| S78 | Harness / interconnect (54.6 V rewire) | Fused branches (8: left/right leg hip-knee, left/right leg ankle-toe, left arm, right arm, torso/waist/neck/head, logic) | robot | 8 | branch power wiring, one per limb group | 54.6 V (13S) class input to the limb rails; gauges TBD | FILLED (stock): 54.6 V (13S) wiring, part of the rewire with 8 fused branches | $523.79 list | full rewire, Craig 5:48 AM PT; auto-pick 5:58 AM PT |
| S79 | Harness / interconnect (54.6 V rewire) | CAN buses (10) | robot | 10 | CAN wiring to the CAN actuators | ISO 11898-2, 120 Ω twisted pair; topology TBD for the locked actuator set | FILLED (stock): 10 CAN buses (parts report layout: 95 CAN nodes, ESTIMATE) | $672.12 list + unpriced: CAN cable + 120 ohm terminators | full rewire, Craig 5:48 AM PT; auto-pick 5:58 AM PT |
| S80 | Harness / interconnect (54.6 V rewire) | Logic rail | robot | 1 | logic supply wiring (controller, IMU, SBC logic) | fed from the 54.6 V (13S) pack through converters; ratings TBD | FILLED (stock): 54.6 V (13S) wiring, part of the rewire with 8 fused branches | $0 (in another line) | full rewire, Craig 5:48 AM PT; auto-pick 5:58 AM PT |
| S81 | Harness / interconnect (54.6 V rewire) | E-stop wiring | robot | 1 | E-stop loop to the main contactor coil circuit | coil-loop rated at the 54.6 V class; replaces the 6S E-stop wiring | FILLED (stock): 54.6 V (13S) wiring, part of the rewire with 8 fused branches | $0 (in another line) | full rewire, Craig 5:48 AM PT; auto-pick 5:58 AM PT |
| S82 | Harness / interconnect | Bowden sheaths and tendon lines | robot | 1 | tendon transmission for hands, toes | lengths × k; line rating × k^3 force (ESTIMATE) | FILLED (stock, slot-fill 7:40 AM PT): PTFE Bowden sheath 2 mm ID x 4 mm OD, about 81 m (25.74 m x k, ESTIMATE), plus tendon line; prices not read | unpriced: PTFE Bowden sheath 2 mm ID x 4 mm OD, about 81 m, Tendon line |  |
| — | Structure | Frame | robot | 0 | hollow aluminum and carbon-tube frame | total robot mass target 80–100 kg (Craig 5:52 AM PT); frame not sized here, mass budget by a separate job | n/a (structure, not a component slot) | — |  |

## 4. Locked baseline detail (config B, per side; recorded 628.5 kg baseline, superseded as the design by B-lite at 6:42 AM PT, table unchanged)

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

### B-lite design detail (per side unless noted; 97.15 kg basis, ESTIMATE requirements)

| Joint | Pick (stock, 1:1) | Delivers peak / cont N·m | No-load rpm | Need peak / cont N·m at 97.15 kg | $ both sides |
| :--- | :--- | :--- | ---: | :--- | ---: |
| hip pitch | MyActuator RMD-X15-450 | 450 / 145 | 74.5 | 169 / 120 | 3,030 |
| hip roll | MyActuator RMD-X15-450 | 450 / 145 | 74.5 | 167 / 87 | 3,030 |
| knee | Encos EC-A13720 | 400 / 120 | 126 | 204 / 106 | 4,740 |
| ankle pitch | MyActuator RMD-X15-450 | 450 / 145 | 74.5 | 259 / 134 | 3,030 |
| ankle roll | RobStride RS04 | 120 / 40 | 200 | 76 / 40 | 510 |
| hip yaw | RobStride RS03 | 60 / 21 | 195 | 54 / 18 | 450 |
| shoulder pitch | RobStride RS03 | 60 / 21 | 195 | 58 / 13 | 450 |
| shoulder roll | RobStride RS03 | 60 / 21 | 195 | 18 / 5 | 450 |
| shoulder yaw | RobStride RS05 | 5.5 / 1.8 | 480 | 1 / 0 | 220 |
| elbow | RobStride RS03 | 60 / 21 | 195 | 54 / 10 | 450 |
| toes (10), forearm roll + wrists (6), head yaw (1) | RobStride RS05 | 5.5 / 1.8 | 480 | about 3.7 (toes) / 6.0 (wrists, head yaw) | 1,870 |
| neck tilt (1) | RobStride RS03 | 60 / 21 | 195 | about 21.8 | 225 |
| **Total (config B joint groups)** | | | | | **16,360** |
| **Total incl. toes, wrists, head yaw, neck** | | | | | **18,455** |

X15-450 no-load speed is ×0.76 at 54.6 V (ESTIMATE): hip pitch needs 72.2 rpm against about 74.5 rpm, a thin margin for the fabricator to verify.

## 5. Known issues and flags (no redesigns)

1. **Ankle packaging:** no RS04 (120 × 120 × 56 mm) fits at the ankle facing the other leg. The scaled clearance rule is 62.67 mm and the standing ankle-to-other-leg gap is 106.5 mm. The ankle pitch and roll units mount in the shank or thigh with a transmission. The walking ankle-to-other-leg shortfall (172–307 mm) is a separate open item; the gait-trajectory ankle-clip pick (option 2) is the chosen approach.
2. **Voltage:** the locked RS04 units are listed at 15–60 V input, rated 48 V (Seeed Studio product page). A 6S pack (18.0–25.2 V) is inside that input range but far below the rated 48 V, so torque and speed at 18–25 V are unverified. The pack is now 54.6 V nominal (13S) with a full rewire (Craig, 5:48 AM PT). 13S Li-ion spans about 39.0 V empty to 54.6 V full (3.0–4.2 V per cell), inside the RS04 15–60 V input window, so the 6S mismatch above no longer applies. The 18 V minimum operating voltage is still met.
3. **Articulation slots not in the six-foot sim model:** waist yaw, spine bend, neck roll and the shoulder girdle are paper designs from the later-phase full articulation (`docs/articulation/SPINE.md` and the other articulation pages). The six-foot model has no spine, finger, eye or jaw bodies. They are listed as OPEN slots because they exist in the small-L design; whether the six-foot straight duplication includes the later-phase joints is not stated by Craig. Craig added the spine and waist joints for the six-foot L at 5:45 AM PT. Spine side bend is an option only (Craig: no side bend).
4. **Upper-body requirements:** hip yaw, shoulders and elbow are not in req.json. The map gives the scaled drawn-part estimate and, beside it, the phase-two study's derived figures, which differ a lot for shoulder yaw (drawn MX-class scaled stall 379 N·m against 4.8 N·m derived peak). Treat the drawn-part figures as capability, not need.
5. **Currents and fusing:** six-foot power scales × k^3.5 = 54.47, so small-L current ratings (125 A main fuse, ±150 A current sensor) scale up by about 54× (ESTIMATE). Ratings are TBD for the fabricator.
6. **Mass and frame:** Craig set the six-foot L total mass target to 80–100 kg with a hollow aluminum and carbon-tube frame (5:52 AM PT), replacing the 628.5 kg scaled mass (694.48 kg with full skin in `sim/unit1_L_fullsize_6ft.json`). A separate job is building the mass budget; this map does not size the frame. The scaled joint requirements in this map were derived at the scaled mass, so they may change once the mass budget lands.
7. **No slot in the design:** foot contact/force sensors (none specified; an archived design had sole FSRs), separate joint encoders (integrated in the actuators).
8. **Slotted picks (5:58 AM PT auto-pick):** the 32 finger/thumb servos are Feetech STS3215-C018, a 12 V part (4–14 V) fed from a 48→12 V rail, and the eye servos STS3032 are 4–7.4 V; neither is natively ≥ 18 V. The parts report flags this against the 18 V rule as a Craig decision. The 8 finger-splay slots are not in the 32 and stay custom placeholders. Torso roll is added as the third axis of the parts report's waist set (torso pitch, torso roll, waist yaw); it was not a slot before. Config B's leg/arm actuators are about 98.7 kg by themselves, above the 80–100 kg total-mass target, which is why a 90 kg "B-lite" set is being sized (mass budget by a separate job).
9. **Slot fill mass (7:40 AM PT):** filling the 88 open slots adds 15.27 kg (ESTIMATE, incl. 6 % fasteners): **112.42 kg total, 12.42 kg over the 100 kg ceiling** of Craig's 80-100 kg target. Largest additions: shoulder girdle (2 x RS04 + 3:1 stage, 3.54 kg; 2 x RS03 protraction, 1.76 kg), PCM brick and enclosure 2.54 kg, pod electronics 2.34 kg, Bowden sheaths 1.67 kg, neck roll 0.88 kg, node wiring 0.61 kg. Frame tubes were not re-sized for the added mass. Sim at 112.42 kg: stand 19/19, flat 0/19 and push 0/72 with the unchanged controller; flat 6/19 with the PR #51 re-tuned controller (13/19 at 97.15 kg). Not decided here (design choice for Craig): the levers are the later-phase articulation joints (girdle x4 and neck roll, about 6.55 kg with fasteners, which are not in the six-foot sim model, item 3) and PCM sizing to a measured thermal need instead of the mass ratio.
10. **18 V minimum vs the 12 V finger rail and 6 V eye servos (flag, not decided):** the repo already feeds the STS3215 finger servos from stepped-down 12 V rails (2 x Victron Orion-Tr 48/12-30) and the STS3032 eye servos from a 6 V buck; the 8 new splay servos join the same 12 V rails. The 18 V minimum is met at the pack (39.0-54.6 V). The recommended fix stays: keep them on stepped-down rails. The native >= 18 V alternative (Feetech SM45BL, 24 V) is +$3,488 for the 32 finger servos (parts report). Craig's call is still open.
    - **Settled (8:54 AM PT):** keep the STS3215 finger and splay servos on the stepped-down 12 V rails and the STS3032 eye servos on the 6 V buck (the recommended option, taken under Craig's standing rule that he always takes the recommended option). The 18 V minimum is met at the 54.6 V pack.
11. **Pod fuse PCB at 54.6 V:** the approved pod's two-board mini-blade fuse PCB uses 32 V-class fuses, which are not rated for the 54.6 V pack. The six-foot boards (S60) carry 58 V MEGA fuses instead. The small sizes are unchanged.
12. **Parts basis double count:** the 6:42 AM PT re-based total of $29,198.84 counted the fingers, eyes and jaw ($1,143.66) twice; the corrected basis is $28,055.18 (section 8).
13. **Mass-reduction pass (8:10 AM PT):** 7 stock swaps and a 1.0 mm shell take the budget from 112.42 to 106.53 kg (ESTIMATE), still 6.53 kg over the 100 kg ceiling; the Orion-Tr 48/12-30 datasheet mass (1.8 kg each, not 1.3) adds 1.06 kg back. At 106.53 kg, B-lite picks fall short: ankle pitch X15-450 (need 283.7 / 146.9 N·m vs 450 / 145); shoulder pitch RS03 (need 63.4 / 14.7 N·m vs 60 / 20). Not decided here (Craig): defer the later-phase girdle and neck roll (101.43 kg) and hold out the PCM until a measured thermal need sizes it (98.74 kg, recommended). Detail: `docs/overview/FULLSIZE_MASS_BUDGET.md` section 9.
14. **Scenario C adopted (8:54 AM PT):** S25 neck roll, S31 and S32 shoulder girdle deferred to later phase; S75 PCM left out until a measured thermal need sizes it. Mass **98.74 kg (ESTIMATE)**, 1.26 kg under the 100 kg ceiling. Every B-lite joint meets its requirement at 98.74 kg. Sim at 98.74 kg (practice sets, capped): 5/5 verify, stand 19/19, flat 0/19 and push 0/72 with the unchanged controller; flat 14/19 with the PR #51 RETUNE_BLITE and 18/19 with the PR #54 per-joint gains. Detail: `docs/overview/FULLSIZE_MASS_BUDGET.md` section 10.

## 6. For the fabricator (not Craig)

Custom gear stages, bearings, shafts and transmissions for the ganged units; proximal ankle transmissions; tendon hardware for hands and toes; pack voltage class and BMS series count; fuse, contactor and harness ratings for the six-foot currents; sensor and electronics part picks. Nothing is ordered.

Slot fill (7:40 AM PT) checks, for the fabricator: BMP585 price and fit in the pad silicone; Arducam B0179 horizontal FOV against the 120° minimum (175° is diagonal); the INA228 shunt (500 A class) and the main fuse rating against the six-foot current; EV100AAANA 100 A against the leg-group current; ABB 32 A disconnect against the reserve circuit; the 02981001ZXT holder listing (32 VDC); XT90 40 A against the X15-450 and Encos phase currents; RS05 knee-release fit in the 31.3 x 37.6 x 50.1 mm envelope; 12 V-to-logic regulators for the XIAO hand nodes and palm hubs; a USB hub for the 10 USB-CAN-A adapters on the Jetson; supercapacitor bank, regen clamp and charge-path OVC design; PCM enclosure; Bowden routing over about 81 m; all masses marked "not read".

Mass pass (8:10 AM PT) checks, for the fabricator: CubeMars AK80-64 input window against the 54.6 V pack (rated 24/48 V, no maximum listed; fallback RS04, +0.57 kg per joint); mounting interfaces and the CAN protocol mix for X12-320, AK80-64, RS06 and RS00; 1.0 mm shell stiffness under the 2 mm skin; harness gauges against the branch currents (the priced 2/0 main feed and 12 AWG node leads are heavier than the budget wiring line); 7075 end fittings sized to the actuator flanges.

## 7. Sources

`sim/unit1_L_fullsize_6ft.json`; six-foot derived requirements and the similar-scaled model metadata (read-only workspace files); phase-two cost study configs (config B); `docs/build/FAB_GUIDE.md` section 4; `docs/parts/BOM.md`; `docs/electrical/pinout.md`; `docs/electrical/ELECTRONICS.md`; `docs/mechanical/HANDS.md`, `HAND_DESIGN.md`, `HEAD_DESIGN.md`, `ARM_WRIST.md`; `docs/articulation/ARTICULATION_OVERVIEW.md`, `docs/articulation/SPINE.md`, `docs/articulation/HANDS_WRISTS.md`, `docs/articulation/NECK_HEAD_GIRDLE.md`; `docs/overview/SCALE.md`.

## 8. Priced parts list (completed build, all 193 slots)

Written 2026-12-12, 7:40 AM PT (slot fill under Craig's standing auto-pick rule; pricing added on Craig's request, 7:23 AM PT). Stock lines are list prices (qty 1-9 unless noted) with the vendor where the price was read; custom lines are ESTIMATES. GBP prices are converted at 1.27 USD/GBP (ESTIMATE). Nothing is ordered and nobody was contacted. "unpriced" means no price was read: it is not in the totals.

| Category | Stock (list) | Custom (ESTIMATE) | Subtotal | Lines | Unpriced lines |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Joint actuators | $23,788.28 | $730.00 | $24,518.28 | 35 | 1 |
| Sensors / vision / audio | $525.03 | $0.00 | $525.03 | 14 | 4 |
| Compute / comms | $496.36 | $0.00 | $496.36 | 6 | 0 |
| Power / battery | $2,865.98 | $830.00 | $3,695.98 | 25 | 1 |
| Audio / indicators / thermal | $98.21 | $0.00 | $98.21 | 7 | 1 |
| Harness / interconnect | $1,321.31 | $300.00 | $1,621.31 | 11 | 3 |
| Structure / other | $610.20 | $0.00 | $610.20 | 5 | 2 |
| **Total** | **$29,705.37** | **$1,860.00** | **$31,565.37** | **103** | **12** |

Grand total of priced lines: **$31,784.67** ($29,344.67 stock list + $2,440.00 custom ESTIMATE). All joint actuators and servos: $23,238.58 (B-lite $21,593.66 + the 15 new joint slots $1,644.92). Unpriced, not in the total: frame stock (carbon tubes, 7075 fittings), covers (PETG-class shell, Dragon Skin 10), 12 BMP585 pad sensors, the INA228 shunt, PTFE sheath and tendon line, CAN cable and terminators, the knee assist springs, the CSI cable, keeper magnets, eye lenses, and the dock charge fuse and ideal diode.

**Mass-reduction pass (8:10 AM PT):** the table above now carries the 7 actuator swaps (S06, S08, S23, S25, S29, S30, S31), +$3,104.50 in total: grand total **$34,889.17** ($32,449.17 stock list + $2,440.00 custom ESTIMATE); all joint actuators and servos $26,343.08. Before the pass the grand total was $31,784.67 (the line above). Swap detail with Δkg and Δ$: `docs/overview/FULLSIZE_MASS_BUDGET.md` section 9.

**Scenario C (8:54 AM PT):** the table above now leaves out the deferred slots: S25 RS00 ($125.00), S31 2 x AK80-64 ($1,979.80) and the girdle 3:1 stages ($500.00 custom ESTIMATE), S32 2 x RS03 ($450.00), and S75 PCM ($189.00 stock + $80.00 custom ESTIMATE). Removed: -$2,743.80 stock, -$580.00 custom, -$3,323.80 total. Grand total **$31,565.37** ($29,705.37 stock list + $1,860.00 custom ESTIMATE); all joint actuators and servos $23,788.28. Before scenario C the grand total was $34,889.17. The node wiring lines (S78, S79) are not reduced for the 5 fewer CAN nodes, so the total is slightly conservative. Deferred lines are listed below and are not in the total.

| Deferred slot | Item (last pick) | Qty | Line (USD) | Stock / custom |
| :--- | :--- | ---: | ---: | :--- |
| S25 | RobStride RS00 (neck roll) | 1 | $125.00 | stock |
| S31 | CubeMars AK80-64 with driver board (girdle elevation) | 2 | $1,979.80 | stock |
| S31 | Girdle elevation 3:1 stage + spring | 2 | $500.00 (ESTIMATE) | custom |
| S32 | RobStride RS03 (girdle protraction) | 2 | $450.00 | stock |
| S75 | PureTemp 37X PCM, 3.175 kg pack | 1 | $189.00 | stock |
| S75 | PCM enclosure + aluminium heat spreaders | 1 | $80.00 (ESTIMATE) | custom |

Basis check: the 6:42 AM PT basis of $29,198.84 counted the fingers, eyes and jaw ($959.68 + $73.98 + $110 = $1,143.66) twice, once as parts-report lines and once inside the $21,593.66 actuator sum; the corrected basis is $28,055.18. From that, this list adds the 15 new joint actuators ($1,644.92), the 70 new stock electrical and sensor picks, and the custom ESTIMATES (ankle transmissions, linkages, girdle stages, pod boards, reserve bank, PCM enclosure); it drops the second BMS (one 13S8P string), one 58 V fuse and holder, and re-counts node wiring and connectors for 49 CAN nodes instead of config B's 95.

| Slot | Item | Qty | Unit (USD) | Line (USD) | Stock / custom | Source |
| :--- | :--- | ---: | ---: | ---: | :--- | :--- |
| **Joint actuators** | | | | | | |
| S01 | MyActuator RMD-X15-450 (hip pitch) | 2 | $1,515.00 | $3,030.00 | stock | torquemicro.com |
| S02 | MyActuator RMD-X15-450 (hip roll) | 2 | $1,515.00 | $3,030.00 | stock | torquemicro.com |
| S03 | RobStride RS03 (hip yaw) | 2 | $225.00 | $450.00 | stock | artilrobotics.com |
| S04 | Encos EC-A13720 (knee) | 2 | $2,370.00 | $4,740.00 | stock | torquemicro.com |
| S04 | Stage-1 knee assist spring, 110.9 N·m class (part for the fabricator) | 2 | unpriced | unpriced | stock | — |
| S05 | MyActuator RMD-X15-450 (ankle pitch) | 2 | $1,515.00 | $3,030.00 | stock | torquemicro.com |
| S05 | Ankle pitch proximal transmission (rods, rod ends, crank) | 2 | $150.00 (ESTIMATE) | $300.00 (ESTIMATE) | custom | — |
| S06 | CubeMars AK80-64 with driver board (ankle roll; mass pass) | 2 | $989.90 | $1,979.80 | stock | torquemicro.com |
| S06 | Ankle roll proximal transmission (rods, rod ends, crank) | 2 | $100.00 (ESTIMATE) | $200.00 (ESTIMATE) | custom | — |
| S07 | RobStride RS03 (shoulder pitch) | 2 | $225.00 | $450.00 | stock | artilrobotics.com |
| S08 | RobStride RS06 (shoulder roll; mass pass) | 2 | $210.00 | $420.00 | stock | robstride.com list |
| S09 | RobStride RS05 (shoulder yaw) | 2 | $110.00 | $220.00 | stock | robotopian.com |
| S10 | RobStride RS03 (elbow) | 2 | $225.00 | $450.00 | stock | artilrobotics.com |
| S11 | RobStride RS05 (toes) | 10 | $110.00 | $1,100.00 | stock | robotopian.com |
| S12 | Feetech STS3215-C018 (12 V rail) | 8 | $29.99 | $239.92 | stock | shop.babsco.com |
| S13 | Feetech STS3215-C018 (12 V rail) | 8 | $29.99 | $239.92 | stock | shop.babsco.com |
| S14 | Feetech STS3215-C018 (12 V rail) | 8 | $29.99 | $239.92 | stock | shop.babsco.com |
| S16 | Feetech STS3215-C018 (12 V rail) | 2 | $29.99 | $59.98 | stock | shop.babsco.com |
| S17 | Feetech STS3215-C018 (12 V rail) | 2 | $29.99 | $59.98 | stock | shop.babsco.com |
| S18 | Feetech STS3215-C018 (12 V rail) | 2 | $29.99 | $59.98 | stock | shop.babsco.com |
| S19 | Feetech STS3215-C018 (12 V rail) | 2 | $29.99 | $59.98 | stock | shop.babsco.com |
| S12-S19 | Hand tendon linkages, drums and palm parts | 2 | $100.00 (ESTIMATE) | $200.00 (ESTIMATE) | custom | — |
| S15 | Feetech STS3215-C018, finger splay (12 V rail) | 8 | $29.99 | $239.92 | stock | shop.babsco.com |
| S20 | RobStride RS05 (forearm roll) | 2 | $110.00 | $220.00 | stock | robotopian.com |
| S21 | RobStride RS05 (wrist flexion) | 2 | $110.00 | $220.00 | stock | robotopian.com |
| S22 | RobStride RS05 (wrist deviation) | 2 | $110.00 | $220.00 | stock | robotopian.com |
| S23 | RobStride RS06 (neck tilt; mass pass) | 1 | $210.00 | $210.00 | stock | robstride.com list |
| S24 | RobStride RS05 (head yaw) | 1 | $110.00 | $110.00 | stock | robotopian.com |
| S25 | RobStride RS00 (neck roll; mass pass) | 1 | $125.00 | $125.00 | stock, deferred to later phase | seeedstudio.com |
| S26 | Feetech STS3032-C001 (eyes, 6 V rail) | 2 | $36.99 | $73.98 | stock | shop.babsco.com |
| S27 | RobStride RS05 (jaw) | 1 | $110.00 | $110.00 | stock | robotopian.com |
| S27 | Jaw linkage | 1 | $30.00 (ESTIMATE) | $30.00 (ESTIMATE) | custom | — |
| S28 | RobStride RS03 (waist yaw) | 1 | $225.00 | $225.00 | stock | artilrobotics.com |
| S29 | MyActuator RMD-X12-320 (torso pitch; mass pass) | 1 | $1,090.00 | $1,090.00 | stock | torquemicro.com |
| S30 | CubeMars AK80-64 with driver board (torso roll; mass pass) | 1 | $989.90 | $989.90 | stock | torquemicro.com |
| S31 | CubeMars AK80-64 with driver board (girdle elevation, at the servo; mass pass) | 2 | $989.90 | $1,979.80 | stock, deferred to later phase | torquemicro.com |
| S31 | Girdle elevation 3:1 stage + spring | 2 | $250.00 (ESTIMATE) | $500.00 (ESTIMATE) | custom, deferred to later phase | — |
| S32 | RobStride RS03 (girdle protraction) | 2 | $225.00 | $450.00 | stock, deferred to later phase | artilrobotics.com |
| S33 | RobStride RS05 (knee stage-2 release push) | 2 | $110.00 | $220.00 | stock | robotopian.com |
| | **Subtotal Joint actuators** | | | **$24,468.58** | | |
| **Sensors / vision / audio** | | | | | | |
| S34 | Arducam IMX219 175° wide-angle CSI camera B0179 | 1 | $21.04 | $21.04 | stock | robotshop.com |
| S34 | CSI cable 15-to-22-pin (Arducam CB014) | 1 | unpriced | unpriced | stock | — |
| S35 | Stereolabs ZED Mini | 1 | $399.00 | $399.00 | stock | stereolabs.com |
| S36 | Adafruit BNO085 IMU (4754) | 1 | $29.50 | $29.50 | stock | adafruit.com |
| S37 | Bosch BMP585 sealed MEMS barometer (pads) | 12 | unpriced | unpriced | stock | digikey/mouser (price not read) |
| S38 | Seeed XIAO ESP32S3 (palm hub) | 2 | $9.54 | $19.08 | stock | tme.eu |
| S39 | Adafruit TSOP38238 IR receiver (157) | 2 | $1.95 | $3.90 | stock | adafruit.com |
| S40 | Adafruit TMP117 temperature sensor (4821) | 2 | $11.50 | $23.00 | stock | adafruit.com |
| S41 | BMS current sensing, integrated in the JK PB2A16S20P (no separate part) | 1 | $0.00 | $0.00 | stock | in S53 |
| S42 | Adafruit INA228 85 V I2C power monitor (5832) | 1 | $14.95 | $14.95 | stock | adafruit.com |
| S42 | External shunt for INA228, 500 A class | 1 | unpriced | unpriced | stock | — |
| S43 | TI DRV5032 Hall switch (seat sensor) | 2 | $0.33 | $0.66 | stock | digikey.com |
| S43 | Keeper magnet | 2 | unpriced | unpriced | stock | — |
| S46 | Adafruit SPH0645LM4H I2S mic (3421) | 2 | $6.95 | $13.90 | stock | adafruit.com |
| | **Subtotal Sensors / vision / audio** | | | **$525.03** | | |
| **Compute / comms** | | | | | | |
| S47 | Espressif ESP32-S3-DevKitC-1-N8R8 (motion controller) | 1 | $14.25 | $14.25 | stock | viridisflame.com (repo BOM) |
| S48 | NVIDIA Jetson Orin Nano Super Dev Kit | 1 | $399.00 | $399.00 | stock | sparkfun.com |
| S49 | SK Pang isolated CAN breakout (TI ISO1050), GBP 37.80 | 1 | $48.01 (ESTIMATE) | $48.01 (ESTIMATE) | stock | skpang.co.uk |
| S50 | TI SN74LVC2G241DCUR bus buffer | 1 | $0.21 | $0.21 | stock | ti.com |
| S50 | Waveshare Bus Servo Adapter (A), 2 hand buses + 1 head bus | 3 | $5.27 | $15.81 | stock | openelab.com |
| S51 | Seeed XIAO ESP32S3 (hand node) | 2 | $9.54 | $19.08 | stock | tme.eu |
| | **Subtotal Compute / comms** | | | **$496.36** | | |
| **Power / battery** | | | | | | |
| S52 | Molicel P42A cells, 13S8P | 104 | $7.99 | $830.96 | stock | team-legit.com |
| S52 | 13S8P pack hardware (holders, nickel, enclosure) LUMP | 1 | $150.00 (ESTIMATE) | $150.00 (ESTIMATE) | custom | — |
| S53 | JK PB2A16S20P-V19 BMS, 200 A (one 13S string) | 1 | $190.00 | $190.00 | stock | docanpower.com |
| S54 | Gigavac GV200MAB-1 main contactor K1 | 1 | $188.00 | $188.00 | stock | dc-components.com |
| S55 | Gigavac GV200MAB-1 second main contactor | 1 | $188.00 | $188.00 | stock | dc-components.com |
| S56 | TE Kilovac EV100AAANA group contactors K2, K3 | 2 | $212.70 | $425.40 | stock | newark.com (repo BOM) |
| S57 | 22 mm latching E-stop 1NO+1NC | 1 | $9.99 | $9.99 | stock | belmontwarehouse.com |
| S58 | ABB DC switch 1000 V 32 A 3-pole, GBP 57.74 | 1 | $73.33 (ESTIMATE) | $73.33 (ESTIMATE) | stock | ledandsolar.co.uk |
| S59 | Littelfuse MEGA 58 V 150 A main fuse | 1 | $27.23 | $27.23 | stock | solar-electric.com |
| S59 | Littelfuse 02981001ZXT holder (listing 32 VDC: verify) | 1 | $11.39 | $11.39 | stock | lvelectronics.com |
| S60 | Heavy-copper fuse / distribution boards (input, output) | 2 | $120.00 (ESTIMATE) | $240.00 (ESTIMATE) | custom | — |
| S60 | Littelfuse MEGA 58 V branch fuses (150 A price for all sizes, ESTIMATE) | 8 | $27.23 | $217.84 | stock | solar-electric.com |
| S60 | Littelfuse 02981001ZXT branch holders | 8 | $11.39 | $91.12 | stock | lvelectronics.com |
| S61 | Safety board (15 s watchdog, cut latch, K3 driver) | 1 | $150.00 (ESTIMATE) | $150.00 (ESTIMATE) | custom | — |
| S62 | Tinned-copper bus bar, 54.6 V class (no stock bar rated above 48 V found) | 1 | $40.00 (ESTIMATE) | $40.00 (ESTIMATE) | custom | — |
| S63 | Victron Orion-Tr 48/12-30 (hand 12 V rails L, R) | 2 | $181.06 | $362.12 | stock | solar-electric.com |
| S63 | Mean Well DDR-120C-12 (SBC / logic / audio 12 V) | 1 | $96.90 | $96.90 | stock | meanwellpowerstore.com |
| S63 | Pololu D36V28F6 (eye servo 6 V, from 12 V) | 1 | $22.95 | $22.95 | stock | robotshop.com |
| S64 | Mean Well DDR-15L-5 (logic 5 V, 18-75 V in) | 1 | $20.50 | $20.50 | stock | digikey.com |
| S65 | PN Labs Protect 5-30 V OVC (on the 4 converter outputs) | 4 | $24.99 | $99.96 | stock | pnlabs.ca (repo BOM) |
| S65 | Charge-path OVC, 58 V class | 1 | $40.00 (ESTIMATE) | $40.00 (ESTIMATE) | custom | — |
| S66 | Supercapacitor reserve bank, 54.6 V class (controlled lowering) | 1 | $150.00 (ESTIMATE) | $150.00 (ESTIMATE) | custom | — |
| S67 | Regen brake clamp (resistor, switch, comparator) | 1 | $60.00 (ESTIMATE) | $60.00 (ESTIMATE) | custom | — |
| S68 | Mill-Max 811-22-003-30-050101 pogo strips | 3 | $3.43 | $10.29 | stock | digikey.com (repo BOM) |
| S68 | Charge fuse + ideal diode | 1 | unpriced | unpriced | stock | — |
| | **Subtotal Power / battery** | | | **$3,695.98** | | |
| **Audio / indicators / thermal** | | | | | | |
| S69 | Adafruit 40 mm 4 ohm 5 W speaker (3968) | 2 | $4.95 | $9.90 | stock | adafruit.com |
| S70 | Adafruit MAX98357A I2S amp (3006) | 2 | $5.95 | $11.90 | stock | adafruit.com |
| S71 | Dayton PC83-8 | 1 | $15.49 | $15.49 | stock | parts-express.com |
| S72 | TPA3116D2 2x50 W amp board | 1 | $15.98 | $15.98 | stock | parts-express.com |
| S73 | Adafruit NeoPixel 5 mm diffused, 5-pack (1938) | 1 | $4.95 | $4.95 | stock | adafruit.com |
| S73 | Clear acrylic cabochon lenses | 2 | unpriced | unpriced | stock | — |
| S74 | Noctua NF-A12x25 PWM 120 mm fan | 1 | $39.99 | $39.99 | stock | newegg.com |
| S75 | PureTemp 37X PCM, 3.175 kg pack (2.04 kg used) | 1 | $189.00 | $189.00 | stock, deferred to later phase | puretemp.octochemstore.com (repo BOM) |
| S75 | PCM enclosure + aluminium heat spreaders | 1 | $80.00 (ESTIMATE) | $80.00 (ESTIMATE) | custom, deferred to later phase | — |
| | **Subtotal Audio / indicators / thermal** | | | **$367.21** | | |
| **Harness / interconnect** | | | | | | |
| S76 | 2/0 AWG tinned main feed, 12 ft (length ESTIMATE) | 12 | $10.45 | $125.40 | stock | customcableusa.com |
| S77 | Distribution LUMP (bus links, terminals) | 1 | $300.00 (ESTIMATE) | $300.00 (ESTIMATE) | custom | — |
| S78 | 12 AWG silicone node leads, 49 nodes x 3 m = 20 x 25 ft spools (ESTIMATE qty) | 20 | $17.59 | $351.80 | stock | powerwerx.com |
| S78 | AMASS XT90 pairs, 1 per CAN node | 49 | $3.51 | $171.99 | stock | robotshop.com |
| S79 | Deutsch DTM 2-way kits, in + out per node | 98 | $4.99 | $489.02 | stock | flagtronics.com |
| S79 | Waveshare USB-CAN-A (10 buses) | 10 | $18.31 | $183.10 | stock | waveshare.com |
| S79 | CAN cable + 120 ohm terminators | 1 | unpriced | unpriced | stock | — |
| S80 | Logic rail wiring (from the S78 spools) | 1 | $0.00 | $0.00 | stock | in S78 |
| S81 | E-stop loop wiring (from the S78 spools) | 1 | $0.00 | $0.00 | stock | in S78 |
| S82 | PTFE Bowden sheath 2 mm ID x 4 mm OD, about 81 m | 1 | unpriced | unpriced | stock | — |
| S82 | Tendon line | 1 | unpriced | unpriced | stock | — |
| | **Subtotal Harness / interconnect** | | | **$1,621.31** | | |
| **Structure / other** | | | | | | |
| — | Fasteners, 12.9 SHCS M3-M8 kits (need ESTIMATE) | 4 | $82.08 | $328.32 | stock | csldmcml.com |
| — | Foot load cell DYHW-116 1 t (parts report; no slot: S45 is n/a) | 2 | $135.99 | $271.98 | stock | belmontwarehouse.com |
| — | SparkFun HX711 load-cell amp (with the load cells) | 2 | $4.95 | $9.90 | stock | sparkfun.com |
| — | Frame: carbon tubes + 7075 fittings, decks, brackets | 1 | unpriced | unpriced | custom | — |
| — | Covers: 1.5 mm PETG-class shell + 2 mm Dragon Skin 10 | 1 | unpriced | unpriced | custom | — |
| | **Subtotal Structure / other** | | | **$610.20** | | |

