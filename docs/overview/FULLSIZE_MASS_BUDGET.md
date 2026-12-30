# FULLSIZE_MASS_BUDGET.md — six-foot L (1830 mm) bottom-up mass budget, light frame

Date: 2026-12-12, about 6:20 AM PT. Craig's target (5:52 AM PT): **80-100 kg total** with a hollow aluminium and carbon-tube frame. Rules in force: stock-first (5:46), and any part not yet slotted in is carried as an ideal custom part sized to its requirement (5:57). Config B ($18,010, locked 5:31) is **unchanged**; it is the baseline here and is reported only. Every number not read from a datasheet is an ESTIMATE. Practice sim sets only; no held-out set was used.

**Adopted (2026-12-12, 6:42 AM PT):** the three recommended picks in section 6 are applied under Craig's standing rule (he always takes the recommended option; auto-pick go-ahead 5:58 AM PT): (1) **B-lite** is the six-foot L design, 97.15 kg (ESTIMATE); config B stays recorded as the 628.5 kg baseline and is not edited. (2) Battery **13S8P** (104 Molicel P42A cells, 1,572 Wh nominal, 8.74 kg with overhead). (3) Skin **2 mm**. Slot map updated: `docs/mechanical/SLOT_MAP_6FT_L.md`. B-lite actuator cost (priced parts): $16,360 for the ten config-B joint groups; $18,455 including toes, forearm roll, wrists, head yaw and neck; $21,593.66 for all actuators and servos (plus waist, fingers, eyes, jaw). Unpriced: ankle transmissions, hand and jaw linkages, frame stock. Sim: B-lite still walks 0/19 with the unchanged controller (section 4).

**Update (2026-12-12, 7:40 AM PT): all 193 slots filled.** With every open slot picked (recommended, stock first) the budget is **112.42 kg (ESTIMATE), 12.42 kg over the 100 kg ceiling**; section 8. The sim at 112.42 kg: 5/5 verify checks pass, stand 19/19, flat 0/19, push 0/72 with the unchanged controller (same as B-lite at 97.15 kg); with the PR #51 re-tuned controller (RETUNE_BLITE) flat is 6/19, against 13/19 at 97.15 kg. Priced parts list: $31,784.67 ($29,344.67 stock list + $2,440.00 custom ESTIMATE), `docs/mechanical/SLOT_MAP_6FT_L.md` section 8.

**Update (2026-12-12, 8:10 AM PT): mass-reduction pass.** 7 stock actuator swaps and a 1.0 mm cover shell, less a datasheet correction (+1.06 kg for the Orion-Tr converters), bring the budget to **106.53 kg (ESTIMATE), 6.53 kg over the 100 kg ceiling**; stock swaps alone cannot reach 100 kg. Priced list $34,889.17 (+$3,104.50). Sim at 106.53 kg (capped): 5/5 verify, stand 19/19, flat 0/19 and push 0/72 with the unchanged controller; flat 6/19 with the PR #51 RETUNE_BLITE and 18/19 with the PR #54 per-joint gains. Recommended for Craig: defer the later-phase girdle and neck roll and hold out the PCM, 98.74 kg (flat 14/19 PR #51, 18/19 PR #54). Section 9.

**Update (2026-12-12, 8:55 AM PT): scenario C adopted.** The later-phase shoulder girdle (4 joints) and neck roll are deferred to later phase, and the PCM brick is left out until a measured thermal need sizes it (recommended option, Craig's standing rule). **Six-foot L design mass: 98.74 kg (ESTIMATE)**, 1.26 kg under the 100 kg ceiling. Priced list $31,565.37 ($29,705.37 stock + $1,860.00 custom ESTIMATE). Section 10.

**Update (2026-12-12, about 6:05 PM PT): mass-reduction stack + ankle roll RS04.** Craig approved the recommended stack (voice, about 5 PM PT) and added the ankle roll RS04 (5:13 PM PT); his 5:43 PM PT (no part over its continuous rating) and 5:54 PM PT (partial-match) rules removed the X12-320 hip roll and turned the SD-350C-12 hand rails into custom 54 A placeholders; the longerons are a stock tube. **Six-foot L design mass: 98.37 kg (ESTIMATE)**, -1.59 kg from 99.96 kg. Priced list $30,676.89 (-$1,145.68). Sim: verify 5/5, stand 19/19, flat 16/19 (PR #54 gains) / 19/19 (hip roll gain 0.55); section 12.

**Update (2026-12-12, about 6:35 PM PT): shoulder girdle + neck roll reinstated, sandwich shell.** Craig approved on the voice call at 6:00 PM PT (funded by the RS04 ankle-roll saving), set the target to "around 100 kg, slightly over OK" at 6:16 PM PT and chose the carbon/foam sandwich shell at 6:30 PM PT. **Six-foot L design mass: 102.77 kg (226.6 lb) (ESTIMATE)**, +6.31 kg for S25 / S31 / S32 and wiring, -1.91 kg for the shell (104.68 kg without it). Priced list $32,261.89 (+$1,585.00). Sim: verify 5/5, stand 19/19 (max end tilt 2.68 deg), flat 17/19 with the PR #68 setting (RETUNE_C100, step_gain 0.721214; fails: seed4, seed8; seed4 FAILS) and flat 17/19 with the hip roll gain at 0.55 (fails: seed7, knee_x1.015; seed4 passes); section 13.

**Update (2026-12-12, about 4:35 PM PT): lower-shank taper and ankle linkage.** The PR #58 ankle clearance fix added +0.09 kg (heel post, 98.83 kg). The taper, the motor cradle and the stock linkage (real rod ends, rods and cranks replace the 0.40 kg per shank linkage ESTIMATE) add +1.13 kg: **99.96 kg (ESTIMATE), 0.04 kg under the 100 kg ceiling**. Priced list $31,822.57 (+$257.20 stock). PCM: the thermal ESTIMATE shows no need at the 25 °C central room, so S75 stays out. Sim at 99.96 kg: verify 5/5, stand 19/19, flat 18/19 (PR #54 gains). Section 11.

Scale k = 1830/584 = 3.1336. The scaled sim model is 628.5 kg and the earlier budget estimate 694.5 kg; both come from mass x k^3 at the small model's density, not from real parts.

## 1. Answer

- **Config B as-is cannot meet 80-100 kg.** Its motors alone are 98.70 kg (68 RS04, 2 RS03 and 2 RS05 at datasheet masses). With the light frame, battery and covers, the budget is **209.97 kg** with the 13S16P pack, or 198.97 kg with 13S8P. That uses a 25 % ESTIMATE for the custom stages; the parts job puts B's steel gear stages at about 97 kg (ESTIMATE), which would push it near 270 kg.
- **B-lite, a stock-first actuator set sized for the light robot, meets the target: 97.15 kg (ESTIMATE)**, 2.85 kg under the 100 kg ceiling. Its actuators are all stock (X15-450, Encos EC-A13720, RS04, RS03, RS05, STS3215, STS3032); no custom stages.
- Lighter options: the same joints on RS04/RS03 with custom 1.3-4.2:1 stages come to 87.82 kg, and an all-custom ideal set to 82.59 kg (both ESTIMATES).
- Custom-sized legs with config B's other joints kept come to 100.93 kg (ESTIMATE).
- What has to change: (1) config B's ganged RS04 stacks (sized for 628.5-694.5 kg) are replaced by single actuators sized for the light robot; (2) the pack drops from 13S16P to 13S8P; (3) the frame is carbon tube with 7075 fittings.

## 2. Mass by segment

Per-side segments are shown for both sides. Columns: **B-lite** (main), config B as-is with the 13S16P pack, and custom-sized legs with the rest of config B (5:57 variant). Each column is solved to a fixed point: actuator sizing, frame tubes and wiring all follow the total mass.

| segment | B-lite kg | config B as-is kg | custom legs + rest of B kg |
|---|---:|---:|---:|
| Head + neck | 2.18 | 2.06 | 2.00 |
| Torso + pelvis (incl. battery, electronics, wiring, waist) | 35.37 | 60.77 | 37.97 |
| Shoulder (x2) | 3.12 | 3.69 | 3.69 |
| Upper arm (x2) | 3.57 | 5.71 | 5.46 |
| Forearm + wrist (x2) | 2.90 | 3.27 | 2.32 |
| Hand (x2) | 2.84 | 1.72 | 1.72 |
| Hip (x2) | 16.75 | 39.54 | 16.12 |
| Thigh (x2) | 10.48 | 42.05 | 11.06 |
| Shank (x2) | 14.76 | 46.94 | 16.37 |
| Foot + ankle (x2) | 5.19 | 4.23 | 4.23 |
| **Total** | **97.15** | **209.97** | **100.93** |

By category:

| category | B-lite kg | config B as-is kg | custom legs kg |
|---|---:|---:|---:|
| actuator | 50.08 | 143.65 | 56.08 |
| frame | 15.89 | 20.76 | 16.08 |
| battery | 8.74 | 17.47 | 8.74 |
| electronics | 5.81 | 3.20 | 3.20 |
| wiring | 2.72 | 4.59 | 2.72 |
| cover | 8.41 | 8.41 | 8.41 |
| fasteners | 5.50 | 11.88 | 5.71 |

### B-lite line items (per side for the x2 segments)

| segment | item | kg | basis |
|---|---|---:|---|
| head | frame: neck bracket + head frame | 0.600 | ESTIMATE |
| head | actuator head yaw: 1x RS05 1:1 (stock) | 0.191 | datasheet |
| head | actuator eyes 2x STS3032 (20 g) + jaw 1x RS05 (191 g) + jaw linkage | 0.311 | datasheet masses; linkage 0.08 ESTIMATE |
| head | electronics: ZED Mini (60 g) + PC83-8 + TPA3116 + 2x SPH0645 | 0.364 | ZED 60 g; speaker+amp masses not read: 0.30 kg ESTIMATE |
| head | cover: shell 1.5 mm PETG-class | 0.277 | ESTIMATE body area 2.08 m2 x 0.07 |
| head | cover: skin 2 mm Dragon Skin 10 | 0.311 | ESTIMATE body area 2.08 m2 x 0.07 |
| head | fasteners: bolts, bearings, inserts (6%) | 0.123 | ESTIMATE |
| torso | frame: 4x CF longeron 40x2.75 mm x 0.60 m | 1.197 | ESTIMATE sized |
| torso | frame: hip deck 7075 0.30x0.22 m x 8 mm, 50% pocketed | 0.742 | ESTIMATE |
| torso | frame: shoulder deck 7075 0.38x0.18 m x 6 mm, 50% pocketed | 0.577 | ESTIMATE |
| torso | frame: battery tray + pod brackets (6061) | 1.000 | ESTIMATE |
| torso | actuator hip_yaw: 1x RS03 r 1.0 (stock) (both sides) | 1.760 | datasheet 0.88 kg/unit |
| torso | actuator shoulder_pitch: 1x RS03 r 1.0 (stock) (both sides) | 1.760 | datasheet 0.88 kg/unit |
| torso | actuator neck tilt: 1x RS03 1:1 (stock) | 0.880 | datasheet 0.88 kg; need 21.8 N.m pk vs 60 |
| torso | actuator waist: X15-450 torso pitch + RS04 torso roll + RS03 waist yaw (parts job 90 kg picks) | 5.800 | 5.8 kg, $1,995 (parts job) |
| torso | electronics: 12 V hand rail, 2x Victron Orion-Tr 48/12-30 | 2.600 | mass not read: ESTIMATE 1.3 kg each |
| torso | battery 13S8P Molicel P42A (104 cells, 1,572 Wh nominal) + 20% pack overhead | 8.736 | datasheet 70 g/cell; overhead ESTIMATE |
| torso | electronics: compute (Jetson Orin Nano Super) + heatsink | 0.350 | ESTIMATE |
| torso | electronics: power pod (GV200, 2x EV100, fuse PCB, MEGA fuses, DC-DC) | 2.000 | ESTIMATE |
| torso | electronics: CAN adapters, IMU, load-cell amps | 0.300 | ESTIMATE |
| torso | wiring: 54.6 V trunk + daisy-chained node power/CAN (40 motors) + connectors | 2.720 | ESTIMATE |
| torso | cover: shell 1.5 mm PETG-class | 1.386 | ESTIMATE body area 2.08 m2 x 0.35 |
| torso | cover: skin 2 mm Dragon Skin 10 | 1.557 | ESTIMATE body area 2.08 m2 x 0.35 |
| torso | fasteners: bolts, bearings, inserts (6%) | 2.002 | ESTIMATE |
| shoulder | frame: shoulder roll/yaw brackets 7075 | 0.400 | ESTIMATE |
| shoulder | actuator shoulder_roll: 1x RS03 r 1.0 (stock) | 0.880 | datasheet 0.88 kg/unit |
| shoulder | actuator shoulder_yaw: 1x RS05 r 1.0 (stock) | 0.191 | datasheet 0.191 kg/unit |
| shoulder | fasteners: bolts, bearings, inserts (6%) | 0.088 | ESTIMATE |
| upper_arm | frame: 1x CF tube 40x1.25 mm x 0.448 m | 0.106 | ESTIMATE, sized to 1.5x mass-matched peak torque, 250 MPa, deflection <= 1% L |
| upper_arm | frame: 7075 end fittings/clamps x2 | 0.360 | ESTIMATE 0.18 kg each |
| upper_arm | actuator elbow: 1x RS03 r 1.0 (stock) | 0.880 | datasheet 0.88 kg/unit |
| upper_arm | cover: shell 1.5 mm PETG-class | 0.158 | ESTIMATE body area 2.08 m2 x 0.04 |
| upper_arm | cover: skin 2 mm Dragon Skin 10 | 0.178 | ESTIMATE body area 2.08 m2 x 0.04 |
| upper_arm | fasteners: bolts, bearings, inserts (6%) | 0.101 | ESTIMATE |
| forearm | frame: 1x CF tube 35x2.25 mm x 0.505 m | 0.181 | ESTIMATE, sized to 1.5x mass-matched peak torque, 250 MPa, deflection <= 1% L |
| forearm | frame: 7075 end fittings/clamps x2 | 0.360 | ESTIMATE 0.18 kg each |
| forearm | actuator forearm roll + wrist flex + wrist dev: 3x RS05 1:1 (stock) | 0.573 | datasheet 0.191 kg; need 6.0 N.m pk vs 5.5 |
| forearm | cover: shell 1.5 mm PETG-class | 0.119 | ESTIMATE body area 2.08 m2 x 0.03 |
| forearm | cover: skin 2 mm Dragon Skin 10 | 0.133 | ESTIMATE body area 2.08 m2 x 0.03 |
| forearm | fasteners: bolts, bearings, inserts (6%) | 0.082 | ESTIMATE |
| hand | actuator hand: 16x Feetech STS3215 (parts job pick) + linkages/palm | 1.130 | 55 g each (repo); linkages/palm 0.25 kg ESTIMATE |
| hand | cover: shell 1.5 mm PETG-class | 0.099 | ESTIMATE body area 2.08 m2 x 0.025 |
| hand | cover: skin 2 mm Dragon Skin 10 | 0.111 | ESTIMATE body area 2.08 m2 x 0.025 |
| hand | fasteners: bolts, bearings, inserts (6%) | 0.080 | ESTIMATE |
| hip | frame: hip yaw/roll/pitch brackets 7075 | 0.900 | ESTIMATE |
| hip | actuator hip_pitch: 1x X15 r 1.0 (stock) | 3.500 | datasheet 3.5 kg/unit |
| hip | actuator hip_roll: 1x X15 r 1.0 (stock) | 3.500 | datasheet 3.5 kg/unit |
| hip | fasteners: bolts, bearings, inserts (6%) | 0.474 | ESTIMATE |
| thigh | frame: 2x CF tube 50x1.25 mm x 0.448 m | 0.266 | ESTIMATE, sized to 1.5x mass-matched peak torque, 250 MPa, deflection <= 1% L |
| thigh | frame: 7075 end fittings/clamps x4 | 0.720 | ESTIMATE 0.18 kg each |
| thigh | actuator knee: 1x A13720 r 1.0 (stock) | 3.160 | datasheet 3.16 kg/unit |
| thigh | cover: shell 1.5 mm PETG-class | 0.376 | ESTIMATE body area 2.08 m2 x 0.095 |
| thigh | cover: skin 2 mm Dragon Skin 10 | 0.423 | ESTIMATE body area 2.08 m2 x 0.095 |
| thigh | fasteners: bolts, bearings, inserts (6%) | 0.297 | ESTIMATE |
| shank | frame: 2x CF tube 45x2.0 mm x 0.448 m | 0.375 | ESTIMATE, sized to 1.5x mass-matched peak torque, 250 MPa, deflection <= 1% L |
| shank | frame: 7075 end fittings/clamps x4 | 0.720 | ESTIMATE 0.18 kg each |
| shank | frame: ankle linkage rods + rod ends (actuators proximal) | 0.400 | ESTIMATE |
| shank | actuator ankle_pitch: 1x X15 r 1.0 (stock) | 3.500 | datasheet 3.5 kg/unit |
| shank | actuator ankle_roll: 1x RS04 r 1.0 (stock) | 1.420 | datasheet 1.42 kg/unit |
| shank | cover: shell 1.5 mm PETG-class | 0.257 | ESTIMATE body area 2.08 m2 x 0.065 |
| shank | cover: skin 2 mm Dragon Skin 10 | 0.289 | ESTIMATE body area 2.08 m2 x 0.065 |
| shank | fasteners: bolts, bearings, inserts (6%) | 0.418 | ESTIMATE |
| foot | frame: 7075 foot plate + CF sole + ankle cross block | 1.100 | ESTIMATE |
| foot | actuator toes: 5x RS05 1:1 (stock) | 0.955 | datasheet; need 3.7 N.m pk vs 5.5 |
| foot | electronics: foot load cell | 0.100 | ESTIMATE |
| foot | cover: shell 1.5 mm PETG-class | 0.139 | ESTIMATE body area 2.08 m2 x 0.035 |
| foot | cover: skin 2 mm Dragon Skin 10 | 0.156 | ESTIMATE body area 2.08 m2 x 0.035 |
| foot | fasteners: bolts, bearings, inserts (6%) | 0.147 | ESTIMATE |

### Frame sizing (ESTIMATE)

Tubes are sized to 1.5x the mass-matched peak joint torque as a bending moment. The limits are 250 MPa allowable for roll-wrapped carbon (ESTIMATE) and tip deflection under that moment of at most 1 % of length (E 70 GPa, ESTIMATE). Minimum wall is 1.0 mm. Fittings, decks and brackets are 7075-T6 (yield 503 MPa, SF 2). Firmware has to cap any actuator above the frame design moment (config B and X15-450 can exceed it).

| tube | count per segment | OD x wall mm | length m | kg each | design moment N.m | stress MPa | deflection mm |
|---|---:|---|---:|---:|---:|---:|---:|
| thigh | 2 | 50 x 1.25 | 0.448 | 0.133 | 153.2 | 67.3 | 3.86 |
| shank | 2 | 45 x 2.0 | 0.448 | 0.188 | 194.1 | 69.8 | 4.45 |
| upper_arm | 1 | 40 x 1.25 | 0.448 | 0.106 | 81.0 | 56.7 | 4.06 |
| forearm | 1 | 35 x 2.25 | 0.505 | 0.181 | 81.0 | 45.5 | 4.73 |
| torso | 4 | 40 x 2.75 | 0.6 | 0.299 | 127.1 | 45.3 | 5.82 |

## 3. Battery

- Molicel P42A: 70 g, 4.2 Ah, 3.6 V, 15.12 Wh per cell (datasheet). Pack overhead (BMS, holders, nickel, enclosure) is +20 % (ESTIMATE).
- The 13S16P proposal (208 cells, 3,145 Wh nominal; 2,571 Wh in the proposal's usable basis) is 17.47 kg. That is 18 % of a 97 kg robot, and it was sized for the 628.5 kg model's 13.3 kW walk.
- **B-lite pack: 13S8P** (104 cells, 1,572 Wh nominal, 1,336 Wh usable at 85 %), **8.74 kg**. Its continuous rating is 8 x 45 A = 360 A, about 16.8 kW at 46.8 V nominal, far above what the light robot needs.
- Runtime (ESTIMATE): electrical cost of transport 0.6 at 1.4 m/s plus a 250 W base load gives about 1,051 W walking, so about **76 min of continuous walking**. Standing at about 400 W gives about 3.3 h. Keeping 13S16P would double that (about 153 min walking) but adds 8.74 kg plus fasteners, for about 106.41 kg total (over 100 kg).

## 4. Sim: light-frame variants vs the 628.5 kg model

Method: new MuJoCo variants are built from the config-B scaled model. Per-body masses come from the budget above; per-body inertia is scaled by the same mass ratio (same radius of gyration, ESTIMATE). PD gains, joint stiffness, damping, friction loss, armature and the thigh spring are scaled by M_new/628.5 (dynamic similarity, Jade's call). The controller and gait are unchanged. Swing offset 0, 19 flat seeds, 72 practice pushes (0.1 and 0.2 m/s x sqrt(k) in 4 directions on the ROBUST set). Every variant passed the same 5 checks as the 628.5 kg verify files: geometry loads, joint limits/no interpenetration, clearance, actuators assigned, controller init plus 1 s standing.

| variant | mass kg | mass distribution | actuator limits | stand | flat (strict) | push (strict) | median saturation % (hip roll / hip pitch / knee / ankle pitch / ankle roll) |
|---|---:|---|---|---|---|---|---|
| configB_628.5 | 628.50 | scaled model | config B | 19/19 strict (fell 0) | 2/19 strict (fell 17) | 13/72 strict (fell 58) | 5.5 / 4.8 / 3.2 / 1.4 / 10.7 |
| lightBfull | 198.97 | budget | config B (as-is budget, 13S8P) | 19/19 strict (fell 0) | 0/19 strict (fell 19) | 0/72 strict (fell 72) | 0.2 / 0.3 / 0.0 / 0.0 / 1.0 |
| lightB | 100.93 | budget | config B | 19/19 strict (fell 0) | 0/19 strict (fell 19) | 0/72 strict (fell 72) | 0.0 / 0.0 / 0.1 / 0.0 / 0.3 |
| lightC | 100.93 | budget | custom legs sized to need | 19/19 strict (fell 0) | 0/19 strict (fell 18) | 0/72 strict (fell 72) | 23.7 / 28.9 / 27.8 / 3.3 / 26.6 |
| lightBL | 97.15 | budget | B-lite | 19/19 strict (fell 0) | 0/19 strict (fell 19) | 0/72 strict (fell 72) | 0.6 / 1.1 / 3.4 / 3.4 / 12.4 |
| lightUNI | 100.93 | scaled model (control) | config B | 19/19 strict (fell 0) | 0/19 strict (fell 19) | 0/72 strict (fell 72) | 0.0 / 0.0 / 2.2 / 0.0 / 0.3 |
| capBL | 97.15 | budget | B-lite, firmware cap at 628.5 kg stall x mass ratio | 19/19 strict (fell 0) | 0/19 strict (fell 19) | 0/72 strict (fell 72) | 6.4 / 4.4 / 6.0 / 0.9 / 13.4 |
| capB | 100.93 | budget | config B, same cap | 19/19 strict (fell 0) | 0/19 strict (fell 19) | 0/72 strict (fell 72) | 11.6 / 8.9 / 5.0 / 1.9 / 10.3 |
| capUNI | 100.93 | scaled model (control) | config B, same cap | 19/19 strict (fell 0) | 2/19 strict (fell 17) | 13/72 strict (fell 58) | 4.9 / 4.6 / 3.9 / 2.6 / 9.8 |

**What the sim shows:**

- **No light-frame variant walks with the current controller: flat 0/19 and push 0/72 for config B, B-lite and custom legs.** The 628.5 kg reference is 2/19 flat and 13/72 push. All variants stand 19/19.
- **Torque is not the limit.** Median leg saturation is 0.0-13.4 % with config B or B-lite limits.
- **Cause, part 1: the controller's torque-aware layer (an ESTIMATE-level controller choice).** Its error clamp (1.5 x stall / kp) and speed governor are tuned to the 628.5 kg stall/kp envelope. Keeping full config B or B-lite torque while kp drops with mass loosens that clamp about 6x, so even the control run (100.93 kg, the old mass distribution, uncapped) falls on every seed. The passive model is exactly similar: zero-control trajectories match to 4e-7 m over 0.8 s.
- **Fix for part 1: a firmware torque cap at the reference stall x mass ratio.** With it, the control run reproduces the reference exactly: 2/19 flat, 13/72 push.
- **Cause, part 2: the new mass distribution.** With the same cap, the budget distribution still falls 0/19 for both config B and B-lite. The light robot carries 35-38 % of its mass in the torso vs 48 % in the scaled model, with relatively heavier legs and actuators placed proximally. The unchanged controller is not tuned for that.
- **Next step:** re-tune the controller for the light-frame distribution (controller job). Models are at models_capBL, models_capB and models_lightBL in the scratch folder.

## 5. Config B torque headroom at the light mass (report only; B unchanged)

Requirement = the 694.48 kg-basis requirement x M/694.48, at constant geometry and gait (ESTIMATE). Shown at the B-lite mass, 97.15 kg. Peak and continuous are summed over all units on the joint. Costs are for both sides.

| joint | need peak / cont N.m | config B peak / cont N.m | B headroom (peak x) | B-lite pick (stock, 1:1) | B-lite peak / cont N.m / rpm | B $ | B-lite $ | B motors kg | B-lite kg |
|---|---|---|---:|---|---|---:|---:|---:|---:|
| hip_pitch | 169 / 120 | 2462 / 821 | 14.5 | MyActuator RMD-X15-450 | 450 / 145 / 74 | 4,080 | 3,030 | 22.72 | 7.00 |
| hip_roll | 167 / 87 | 2246 / 749 | 13.4 | MyActuator RMD-X15-450 | 450 / 145 / 74 | 1,020 | 3,030 | 5.68 | 7.00 |
| knee | 204 / 106 | 2280 / 760 | 11.2 | Encos EC-A13720 | 400 / 120 / 126 | 5,100 | 4,740 | 28.40 | 6.32 |
| ankle_pitch | 259 / 134 | 2873 / 958 | 11.1 | MyActuator RMD-X15-450 | 450 / 145 / 74 | 4,590 | 3,030 | 25.56 | 7.00 |
| ankle_roll | 76 / 40 | 950 / 317 | 12.4 | RobStride RS04 | 120 / 40 / 200 | 1,020 | 510 | 5.68 | 2.84 |
| hip_yaw | 54 / 18 | 454 / 151 | 8.4 | RobStride RS03 | 60 / 21 / 195 | 510 | 450 | 2.84 | 1.76 |
| shoulder_pitch | 58 / 13 | 475 / 158 | 8.2 | RobStride RS03 | 60 / 21 / 195 | 510 | 450 | 2.84 | 1.76 |
| shoulder_roll | 18 / 5 | 184 / 64 | 10.0 | RobStride RS03 | 60 / 21 / 195 | 450 | 450 | 1.76 | 1.76 |
| shoulder_yaw | 1 / 0 | 17 / 6 | 25.1 | RobStride RS05 | 6 / 2 / 480 | 220 | 220 | 0.38 | 0.38 |
| elbow | 54 / 10 | 454 / 151 | 8.4 | RobStride RS03 | 60 / 21 / 195 | 510 | 450 | 2.84 | 1.76 |
| **total** | | | | | | **18,010** | **16,360** | **98.70** | **37.58** |

- Config B has **8.2x to 25.1x** peak-torque headroom at 97.15 kg; it was sized for 628.5-694.5 kg.
- **Every config B joint can drop to a single stock actuator.** B-lite costs $16,360 vs $18,010 (saves $1,650) and needs none of B's custom/steel gear stages (about $32,235 and 97 kg on the stock-gear route per the parts job, ESTIMATE). Motor mass drops from 98.70 kg to 37.58 kg (-61.12 kg).
- Cheaper but not all stock: RS04/RS03 with custom 1.3-4.2:1 stages on hip pitch, hip roll, knee and ankle pitch (the rest stock 1:1) is $6,040 of motors plus unpriced stages, 29.06 kg of motors, 87.82 kg total (ESTIMATE).
- 5:57 variant, leg actuators custom-sized to the lighter robot (ideal custom at 84 N.m/kg peak and 32 N.m/kg continuous, cost $200 + $4 per N.m peak, all ESTIMATES), rest of config B kept: legs $9,283 + B rest $2,200 = **$11,483 vs config B $18,010** (ESTIMATE), 100.93 kg total. With every joint ideal custom: $11,215 (ESTIMATE), 82.59 kg.

Other B-lite parts carried in the budget (picks from the parts job, 6:06 AM PT): waist X15-450 (torso pitch) + RS04 (torso roll) + RS03 (waist yaw), $1,995, 5.8 kg. Fingers are 32x STS3215 ($959.68) on a 12 V rail (2x Victron Orion-Tr 48/12-30, $362.12). Eyes are 2x STS3032 ($73.98) and the jaw 1x RS05 ($110). Head sensing: ZED Mini ($399), PC83-8 + TPA3116 ($31.47) and 2x SPH0645 ($13.90). Wrists, forearm roll, toes and head yaw use 18x RS05 1:1 ($1,980) and the neck 1x RS03 1:1 ($225), Jade's stock picks at the light-mass requirement (ESTIMATE).
- B-lite actuators and listed parts together: about $22,510.15 (battery, frame, wiring, compute and covers not priced here).

## 6. Needs Craig

- Design choice: adopt B-lite as the actuator set for the 80-100 kg robot, keeping config B as the recorded baseline. Recommended: yes; config B cannot fit the target.
- Design choice: pack 13S8P (about 76 min walking, ESTIMATE) vs 13S16P (about 153 min, but over 100 kg). Recommended: 13S8P.
- Design choice: skin thickness (2 mm in this budget; 3.4 mm adds about 3.1 kg). Recommended: 2 mm.

## 7. For the fabricator

- Verify X15-450 speed on a 54.6 V pack (x0.76 is an ESTIMATE; hip pitch needs 72 rpm vs about 74 rpm) and the Encos EC-A13720 rated voltage and speed.
- Confirm masses not read: Orion-Tr 48/12-30, PC83-8 and TPA3116 board, Jetson heatsink, contactors. Confirm carbon tube allowables, end-fitting bonding, and firmware torque caps at the frame design moments.
- Packaging: X15-450 and Encos are about 3.2-3.5 kg large-diameter units; check clearance against the 62.67 mm rule at the hip and knee.

## 8. All slots filled (2026-12-12, 7:40 AM PT)

The 88 open slots of `docs/mechanical/SLOT_MAP_6FT_L.md` are filled under Craig's standing auto-pick rule (recommended, stock first). Their masses are added to the B-lite budget below; segments that changed get 6 % fasteners on the new total. Frame tubes are not re-sized (ESTIMATE). Practice sim sets only; no held-out set was used.

| segment | B-lite kg | all slots filled kg | added kg |
|---|---:|---:|---:|
| Head + neck | 2.18 | 3.12 | 0.95 |
| Torso + pelvis | 35.37 | 41.39 | 6.02 |
| Shoulder (x2) | 3.12 | 8.74 | 5.62 |
| Upper arm (x2) | 3.57 | 4.31 | 0.74 |
| Forearm + wrist (x2) | 2.90 | 3.64 | 0.74 |
| Hand (x2) | 2.84 | 3.35 | 0.51 |
| Hip (x2) | 16.75 | 16.75 | 0.00 |
| Thigh (x2) | 10.48 | 10.89 | 0.40 |
| Shank (x2) | 14.76 | 15.05 | 0.29 |
| Foot + ankle (x2) | 5.19 | 5.19 | 0.00 |
| **Total** | **97.15** | **112.42** | **15.27** |

| category | B-lite kg | all slots filled kg |
|---|---:|---:|
| actuator | 50.08 | 57.08 |
| frame | 15.89 | 15.89 |
| battery | 8.74 | 8.74 |
| electronics | 5.81 | 8.40 |
| thermal | 0.00 | 2.54 |
| wiring | 2.72 | 5.00 |
| cover | 8.41 | 8.41 |
| fasteners | 5.50 | 6.36 |

Added line items (per side for the x2 segments):

| segment | item | kg | basis |
|---|---|---:|---|
| head | actuator neck roll: 1x RS03 1:1 (stock) | 0.880 | datasheet 0.88 kg |
| head | electronics: brow camera Arducam IMX219 175 deg + eye NeoPixel LEDs | 0.012 | ESTIMATE (masses not read) |
| torso | electronics: 2nd GV200MAB-1, ABB 3-pole disconnect, DDR-15L-5, D36V28F6, 5 OVC, reserve bank, regen clamp, safety board, bus bar, dock contacts, INA228 + shunt, ESP32-S3, ISO1050, IR, TMP117 x2 | 2.339 | ESTIMATE (most masses not read) |
| torso | thermal: PCM 2.04 kg PureTemp 37X + enclosure/spreaders 0.5 kg | 2.540 | ESTIMATE: small-L 0.429 kg x 97.15/20.43 |
| torso | electronics: torso fan NF-A12x25 + 2 chest speakers + 2 MAX98357A | 0.194 | ESTIMATE (masses not read) |
| torso | wiring: 9 added CAN nodes (neck roll, 4 girdle, 2 knee release, ... ) node power/CAN | 0.610 | ESTIMATE 2.72 kg / 40 nodes x 9 |
| shoulder | actuator girdle elevation: 1x RS04 + custom 3:1 stage + spring | 1.770 | RS04 1.42 kg datasheet; stage + spring 0.35 kg ESTIMATE |
| shoulder | actuator girdle protraction: 1x RS03 1:1 (stock) | 0.880 | datasheet 0.88 kg |
| upper_arm | wiring: Bowden sheaths PTFE 2x4 mm (hand tendons) | 0.350 | ESTIMATE 20.7 g/m |
| forearm | wiring: Bowden sheaths PTFE 2x4 mm (hand tendons) | 0.350 | ESTIMATE 20.7 g/m |
| hand | actuator finger splay: 4x STS3215-C018 (12 V rail) | 0.220 | 55 g each (repo) |
| hand | electronics: palm hub + hand node (2x XIAO ESP32S3) + 6 BMP585 pads | 0.020 | ESTIMATE |
| thigh | actuator knee stage-2 release: 1x RS05 (stock) | 0.191 | datasheet 0.191 kg |
| shank | wiring: Bowden sheaths PTFE 2x4 mm (toe tendons) | 0.135 | ESTIMATE 20.7 g/m |

Sim (same method as section 4: per-body masses from this budget, inertia and gains scaled by mass, B-lite limits, controller unchanged, swing offset 0, 19 flat seeds, 72 practice pushes):

| variant | mass kg | verify (5 checks) | stand | flat (strict) | push (strict) | median saturation % (hip roll / hip pitch / knee / ankle pitch / ankle roll) |
|---|---:|---|---|---|---|---|
| lightBL (B-lite) | 97.15 | 5/5 | 19/19 strict (fell 0) | 0/19 strict (fell 19) | 0/72 strict (fell 72) | 0.6 / 1.1 / 3.4 / 3.4 / 12.4 |
| lightBLF (all slots filled) | 112.42 | 5/5 | 19/19 strict (fell 0) | 0/19 strict (fell 19) | 0/72 strict (fell 72) | 1.9 / 2.7 / 5.6 / 2.7 / 15.4 |
| capBLF (all slots filled, torque cap at ref stall x rho) with the PR #51 re-tuned controller (RETUNE_BLITE, tuned at 97.15 kg) | 112.42 | not run | not run | 6/19 strict (fell 13) | not run | - |

For comparison, PR #51 reports 13/19 flat for B-lite at 97.15 kg with the same controller settings; the extra 15.27 kg drops that to 6/19 (practice seeds, ESTIMATE). Run with `sim/mujoco/six_foot_retune.py battery` on the capped 112.42 kg model.

- **112.42 kg is 12.42 kg over the 100 kg ceiling** of the 80-100 kg target (ESTIMATE). The largest additions are the shoulder girdle (5.30 kg of actuators and stages), the PCM brick and enclosure (2.54 kg), pod electronics (2.34 kg), Bowden sheaths (1.67 kg) and neck roll (0.88 kg).
- Torque is still not the limit (median leg saturation 1.9-15.4 %); walking still needs the controller re-tune for the light-frame distribution.
- Needs Craig (design choice, not decided here): whether the six-foot L keeps the later-phase girdle and neck-roll joints (about 6.55 kg with fasteners), and whether the PCM is sized to a measured thermal need instead of the mass ratio.


## 9. Mass-reduction pass (2026-12-12, 8:10 AM PT)

Goal: bring the all-slots-filled six-foot L (112.42 kg, ESTIMATE) to 100 kg or less, about 95 kg for margin. Rule: stock first (custom only when nothing stock fits); every swap meets its slot's scaled requirement, re-checked at a **100 kg sizing basis** (the target ceiling; Jade's call, for margin). Craig's standing auto-pick rule covers the part swaps; nothing is ordered and nobody is contacted. Practice sim sets only; no held-out set was used. Prices are list prices read today: torquemicro.com (MyActuator, CubeMars), robstride.com list (RS06) and Seeed Studio (RS00).

**Result: 106.53 kg (ESTIMATE), 6.53 kg over the 100 kg ceiling (-5.89 kg from 112.42 kg).** Every slot with a lighter stock part that meets its requirement was swapped. The remaining mass sits in parts with no lighter stock fit (X15-450 hip pitch, hip roll and ankle pitch; Encos knee; RS03 hip yaw, shoulder pitch, elbow, waist yaw and girdle protraction; RS05 small joints; the 13S8P pack). **Stock part swaps alone cannot reach 100 kg; that needs one of Craig's design choices in 9.3.**

### 9.1 Swaps applied (Δkg per robot incl. 6 % fasteners; Δ$ against the $31,784.67 list)

| slot (count) | before | after | Δkg | Δ$ | requirement at 100 kg (peak / cont) |
|---|---|---|---:|---:|---|
| S29 torso pitch (1) | MyActuator RMD-X15-450, 3.50 kg, $1,515.00 | MyActuator RMD-X12-320, 2.37 kg, $1,090.00 (320 / 85 N·m, 125 rpm, 20-70 V input) | -1.20 | -$425.00 | 98.9 / 60.0 N·m, 14.3 rpm |
| S30 torso roll (1) | RobStride RS04, 1.42 kg, $255.00 | CubeMars AK80-64 (motor + driver board), 0.85 kg, $989.90 (120 / 48 N·m, 75 rpm) | -0.60 | +$734.90 | 62.2 / 36.7 N·m, 9.5 rpm |
| S06 ankle roll (2) | RobStride RS04, 1.42 kg, $255.00 each | CubeMars AK80-64, 0.85 kg, $989.90 each | -1.21 | +$1,469.80 | 78.2 / 41.2 N·m (RS04 40 N·m cont is short above 97.15 kg) |
| S31 girdle elevation (2) | RobStride RS04 at the servo, 1.42 kg, $255.00 each (+ custom 3:1 stage, unchanged) | CubeMars AK80-64 at the servo, 0.85 kg, $989.90 each (+ same custom 3:1 stage) | -1.21 | +$1,469.80 | 79.5 / 15.9 N·m at the servo, 34 rpm |
| S08 shoulder roll (2) | RobStride RS03, 0.88 kg, $225.00 each | RobStride RS06, 0.621 kg, $210.00 each (36 / 11 N·m, 480 rpm, 15-60 V) | -0.55 | -$30.00 | 18.5 / 5.1 N·m, 40 rpm |
| S23 neck tilt (1) | RobStride RS03, 0.88 kg, $225.00 | RobStride RS06, 0.621 kg, $210.00 | -0.27 | -$15.00 | 22.5 / 5.4 N·m, 23.7 rpm |
| S25 neck roll (1) | RobStride RS03, 0.88 kg, $225.00 | RobStride RS00, 0.31 kg, $125.00 (14 / 5 N·m, 315 rpm, 24-60 V) | -0.60 | -$100.00 | 6.1 / 2.0 N·m, 62.7 rpm |
| Covers, whole body (custom) | PETG-class shell 1.5 mm, 3.96 kg | PETG-class shell 1.0 mm, 2.64 kg (cover only; 2 mm skin unchanged; Jade's call for Craig's review) | -1.40 | unpriced (covers are unpriced) | cover, not structure; the frame carries the loads |
| **swaps subtotal** | | | **-7.05** | **+$3,104.50** | |

Corrections, not swaps: the two Victron Orion-Tr 48/12-30 hand-rail converters weigh **1.8 kg each** per Victron's isolated Orion-Tr datasheet (360-400 W class, 12 V output models), not the 1.3 kg ESTIMATE: **+1.06 kg**. Frame tubes re-sized at the 100 kg basis (shank wall 2.0 → 2.25 mm; thigh, arm and torso tubes unchanged): **+0.09 kg**. Net: -7.05 +1.06 +0.09 = **-5.89 kg**.

Priced parts list: **$34,889.17** ($32,449.17 stock list + $2,440.00 custom ESTIMATE), **+$3,104.50** from $31,784.67. The five AK80-64 swaps carry the cost (+$3,674.50 for -3.02 kg).

Checked and not swapped: hip roll X15-450 → X12-320 (85 N·m continuous is short of 89.6 N·m at 100 kg; it fits only at 94.9 kg or less); hip roll → Encos EC-A13720 (-0.68 kg for +$1,710.00; not applied, poor $/kg); toes RS05 → a 12 V STS-class servo (adds 12 V parts against the open 18 V flag); 7075 end fittings (0.18 kg each ESTIMATE; their size follows the actuator flange, not the tube, so no defensible trim without CAD); PCM, battery and later-phase joints (Craig's choices, 9.3).

### 9.2 Joint check at the new mass (requirements scale with mass)

At 106.53 kg these B-lite picks fall short: ankle pitch X15-450 (need 283.7 / 146.9 N·m vs 450 / 145); shoulder pitch RS03 (need 63.4 / 14.7 N·m vs 60 / 20). The B-lite set holds up to about 100.8 kg (shoulder pitch RS03, 60 N·m peak) and 105.2 kg (ankle pitch X15-450, 145 N·m continuous). The RS05 wrist, forearm roll and head yaw picks are already below their 6.1 N·m drawn-part figure at 100 kg (5.5 N·m; pre-existing; the drawn-part figure is a capability, not a load).

### 9.3 Reaching 100 kg: Craig's design choices (not decided here)

| scenario | mass kg (ESTIMATE) | Δ$ vs $34,889.17 | B-lite joints short at that mass |
|---|---:|---:|---|
| A: swaps applied (this pass) | 106.53 | 0 | ankle pitch X15-450 (need 283.7 / 146.9 N·m vs 450 / 145); shoulder pitch RS03 (need 63.4 / 14.7 N·m vs 60 / 20) |
| B: A without the later-phase shoulder girdle (4 joints) and neck roll, which are not in the six-foot sim model | 101.43 | -$3,054.80 | shoulder pitch RS03 (need 60.3 / 14.0 N·m vs 60 / 20) |
| C: B, and the PCM brick held out until a measured thermal need sizes it | 98.74 | -$3,323.80 | none |
| B with 13S6P instead of 13S8P (about 57 min walking instead of 76, ESTIMATE) | 99.12 | not priced | none |

Recommended: **C** (98.74 kg, 1.26 kg under the ceiling, keeps 13S8P). It needs Craig's OK because it defers joints from the full-articulation design and holds out the PCM.

### 9.4 Sim at the new mass

Same method as section 8: per-body masses from this budget, inertia and gains scaled by mass, torque cap at the 628.5 kg reference stall x mass ratio, controller unchanged, swing offset 0, 19 flat seeds, 72 practice pushes; plus flat with the PR #51 re-tuned controller (`sim/mujoco/six_foot_retune.py`, RETUNE_BLITE tuned at 97.15 kg: the PR #51 string and the PR #54 per-joint-gain string kpleg=4+kvleg=6+kvr=1+kpg_hip_pitch=0.5+kpg_hip_roll=0.65 with swing_id 0.5 and posture 3,0.8). Practice sets only.

| variant | mass kg | verify (5 checks) | stand | flat, unchanged controller | flat, PR #51 RETUNE_BLITE | flat, PR #54 RETUNE_BLITE (per-joint gains) | push, unchanged controller | median flat saturation % (hip roll / hip pitch / knee / ankle pitch / ankle roll) |
|---|---:|---|---|---|---|---|---|---|
| lightBLF / capBLF (all slots filled, section 8; its unchanged-controller runs were uncapped) | 112.42 | 5/5 | 19/19 | 0/19 | 6/19 strict (fell 13) | not run | 0/72 | - |
| capMRA (this pass, applied) | 106.53 | 5/5 | 19/19 strict (fell 0) | 0/19 strict (fell 19) | 6/19 strict (fell 13) | 18/19 strict (fell 1) | 0/72 strict (fell 72) | 3.5 / 2.6 / 2.7 / 1.1 / 15.8 |
| capMRC (scenario C, not applied) | 98.74 | 5/5 | 19/19 strict (fell 0) | 0/19 strict (fell 19) | 14/19 strict (fell 5) | 18/19 strict (fell 1) | 0/72 strict (fell 72) | 5.6 / 3.2 / 4.3 / 1.8 / 15.1 |

Reference at 97.15 kg: PR #51 RETUNE_BLITE flat 13/19; PR #54 RETUNE_BLITE flat 19/19. The unchanged controller falls on every walk at any light-frame mass (section 4); the re-tuned controller is the one that tracks mass.

### 9.5 For the fabricator

- CubeMars AK80-64: confirm the input window covers the 13S pack (39.0-54.6 V). CubeMars lists the rated voltage as 24/48 V and no maximum. If it does not, the fallback is RS04 (+0.57 kg per joint).
- MyActuator X12-320 (20-70 V listed), RobStride RS06 (15-60 V) and RS00 (24-60 V): confirm the mounting interfaces at the waist, shoulder and neck, and the CAN protocol mix (MyActuator, CubeMars and RobStride on shared buses).
- Shell 1.0 mm PETG-class: check panel stiffness and attachment under the 2 mm skin.
- Harness: the priced quantities (12 ft of 2/0 AWG main feed, 20 x 25 ft spools of 12 AWG node leads) imply more copper than this budget's 3.33 kg wiring line. Size gauges to the branch currents (the 150 A main fuse does not need 2/0) and re-weigh.
- 7075 end fittings: size them to the actuator flanges (0.18 kg each is an ESTIMATE).

## 10. Scenario C adopted: six-foot L design (2026-12-12, 8:55 AM PT)

Under Craig's standing rule that he always takes the recommended option (and his standing auto-pick go-ahead), **scenario C of section 9.3 is now the six-foot L design**: the later-phase shoulder girdle (S31 elevation x2, S32 protraction x2) and neck roll (S25) are **deferred to later phase**, and the PCM brick (S75) is left out until a measured thermal need sizes it. The slots stay in the slot map, marked deferred. 13S8P battery and 2 mm skin are unchanged. Nothing is ordered and nobody is contacted. Practice sim sets only.

**Mass: 98.74 kg (ESTIMATE), 1.26 kg under the 100 kg ceiling** of the 80-100 kg target, and 3.74 kg above the B-lite budget before the slot fill (97.15 kg). Change from the mass-pass budget (106.53 kg): -7.79 kg.

| segment | mass pass (106.53 kg) | scenario C (98.74 kg) | change kg |
|---|---:|---:|---:|
| Head + neck | 2.42 | 2.09 | -0.33 |
| Torso + pelvis | 39.88 | 36.83 | -3.05 |
| Shoulder (x2) | 6.98 | 2.57 | -4.41 |
| Upper arm (x2) | 4.20 | 4.20 | +0.00 |
| Forearm + wrist (x2) | 3.55 | 3.55 | +0.00 |
| Hand (x2) | 3.28 | 3.28 | +0.00 |
| Hip (x2) | 16.75 | 16.75 | +0.00 |
| Thigh (x2) | 10.62 | 10.62 | +0.00 |
| Shank (x2) | 13.75 | 13.75 | +0.00 |
| Foot + ankle (x2) | 5.09 | 5.09 | +0.00 |
| **Total** | **106.53** | **98.74** | **-7.79** |

| category | mass pass kg | scenario C kg |
|---|---:|---:|
| actuator | 51.75 | 47.28 |
| frame | 15.98 | 15.98 |
| battery | 8.74 | 8.74 |
| electronics | 9.40 | 9.40 |
| thermal | 2.54 | 0.00 |
| wiring | 5.00 | 4.66 |
| cover | 7.09 | 7.09 |
| fasteners | 6.03 | 5.59 |

Removed: girdle elevation 2 x (AK80-64 0.85 kg + stage and spring 0.35 kg), girdle protraction 2 x RS03 0.88 kg, neck roll RS00 0.31 kg, PCM 2.04 kg + enclosure 0.5 kg, 5 CAN nodes of wiring (0.34 kg), and the 6 % fasteners on those items.

**Priced parts list:** $31,565.37 ($29,705.37 stock list + $1,860.00 custom ESTIMATE), -$3,323.80 from $34,889.17 (slot map section 8). Node wiring prices are not reduced for the 5 fewer CAN nodes.

**Joint check:** at 98.74 kg every joint meets its scaled requirement (section 9.3, scenario C). The RS05 wrist, forearm roll and head yaw picks stay below their 6.1 N·m drawn-part figure (5.5 N·m; pre-existing, a capability figure, not a load).

**Sim at 98.74 kg** (section 9.4, capMRC): 5/5 verify checks, stand 19/19, flat 0/19 and push 0/72 with the unchanged controller; flat 14/19 with the PR #51 RETUNE_BLITE controller and **18/19 with the PR #54 per-joint gains** (19/19 for B-lite at 97.15 kg). Controller files not touched.

**18 V question, settled under the same rule:** keep the STS3215 finger and splay servos on the stepped-down 12 V rails and the STS3032 eye servos on the 6 V buck (the recommended option).

Scratch scripts and raw results (not in the repo) are in the box folder `/workspace/unit1_massbudget/`. Slot-fill scratch: `/workspace/slotfill88/sim/`. Mass-pass scratch: `/workspace/unit1_massred/`.

## 11. Lower-shank taper and ankle linkage (2026-12-12, about 4:35 PM PT)

Under Craig's standing auto-pick rule (recommended, stock first). Design picks only: nothing is ordered and nobody is contacted. Code: `sim/mujoco/six_foot_shank_taper.py`; results: `sim/mujoco/results/six_foot_shank_taper.json`. Practice sim sets only (ROBUST + TUNE, 19 flat); no held-out set was used. Every number is an ESTIMATE unless a source is given.

**Geometry (shank frame, knee z = 0, ankle z = -448.1 mm):** CF tubes 2 x 45 x 2.25 mm from the knee fitting to -170 mm (unchanged); 7075-T6 motor cradle -170 to -335 mm (two 5 mm cheek plates either side of the X15-450, 89.6 x 87.0 mm, 40 % pocketed); 7075-T6 closed box, 3 mm wall, tapering from 76.0 x 80.0 mm at -335 mm to 56.0 x 58.0 mm at -430 mm; yoke around the ankle pitch bearings below. The X15-450 moves from 260 to 245 mm below the knee and 20 mm to the outer side: at full plantarflexion the heel lug hit the motor (-5.2 mm in PR #58), now +8.3 mm. Pitch crank 120 mm (1:1, as the sim's joint-level X15-450 limits), roll crank 54 mm (0.6:1). Rod centres 194.2 mm (pitch) and 221.0 mm (roll).

**Loads (sim peaks, actuator-limited):** pitch rod 3.88 kN tension / 3.85 kN compression, roll rod 2.48 / 2.38 kN (the PR #58 figures of 2.2 / 1.5 kN were sized on the required torque, not on the 450 / 120 N.m actuator caps the sim reaches). Peak ground reaction 3.80 kN.

| part | pick | check | margin |
|---|---|---|---:|
| rod ends (8) | Aurora CW-M10, 22.75 kN ultimate radial static, 80 g, $24.39 (motion.com) | vs 3.88 / 2.48 kN | SF 5.87 / 9.19 |
| rods (4, one 1 m stock rod) | M10 x 1.5 class 8.8 (Grainger 25DL87), $15.20 | buckling over the full centres (conservative) | SF 2.96 / 3.69 |
| rods, tension | as above, 58 mm2 x 580 MPa proof | | SF 8.68 / 13.59 |
| pins (8) | shoulder screw 10 x 12 mm, M8, alloy steel, $3.10 | shear 49.3 MPa | large |
| jam nuts | M10 DIN 439, 100-pack $22.08 | | |
| pitch crank | 7075-T6, 120 mm, 12 x 32 mm at the hub (custom) | 465 N.m, 227 MPa | SF 2.22 on yield |
| roll crank | 7075-T6, 54 mm, 10 x 18 mm at the hub (custom) | 134 N.m, 248 MPa | SF 2.03 on yield |
| cradle | 7075-T6 cheeks 5 mm | von Mises 165 MPa | SF 3.04 |
| taper box | 7075-T6, 3 mm wall | 52-69 MPa | SF 7.26-9.70 |
| CF tubes | 45 x 2.25 | 72 MPa vs 250 MPa allowable | SF 3.47 |
| stiffness | whole shank | ankle deflection 2.92 mm sagittal, 0.31 mm frontal | rule 4.48 mm |

**Mass per leg (ESTIMATE):** shank +0.36 kg (removed: old linkage line 0.40, CF tube below the cradle 0.26, two lower end fittings 0.36; added: cradle 0.37, taper yoke 0.30, AK80-64 standoff 0.08, cranks 0.165 + 0.08, crank-side rod ends 0.16, rods 0.15, nuts and pins 0.06, fasteners 6 % 0.02); foot +0.25 kg (lug-side rod ends and pins 0.19, fasteners 0.01, the PR #58 heel post 0.045).

| segment | scenario C (98.74 kg) | this pass (99.96 kg) | change kg |
|---|---:|---:|---:|
| Shank (x2) | 13.75 | 14.48 | +0.73 |
| Foot + ankle (x2) | 5.09 | 5.58 | +0.49 |
| other segments | 79.90 | 79.90 | +0.00 |
| **Total** | **98.74** | **99.96** | **+1.22** |

Frame category 15.98 to 17.14 kg (linkage counts as frame, as before); fasteners 5.59 to 5.65 kg. Against the 98.83 kg after PR #58: +1.13 kg. The sim model now carries the same masses (99.96 kg).

**Sim at 99.96 kg (PR #54 per-joint gains, controller files not touched):** verify 5/5, stand 19/19 (max end tilt 1.12°), **flat 18/19** (fail: seed4). Leg-to-leg envelope gap **73.9 mm** minimum on the passing runs (rule 62.67 mm, +11.2 mm); 45.7 mm on the failing run before it fell. Bare foot-to-foot gap -44.6 mm (was -49.4 mm): the feet still cross, a foot-placement controller item, not fixed here. Control run with the same geometry at the PR #57 masses (98.74 kg): flat 18/19, gap 86.3 mm, so the geometry itself costs no clearance; the drop from 83.2 mm comes from the heavier legs changing the gait (the battery is chaotic, see the PR #58 note on k).

**PCM brick (S75), thermal ESTIMATE (no bench measurement exists):** torso heat 79.4 W standing and 103.2 W walking (Jetson Orin Nano Super 25 W MAXN, compute supply, two Orion-Tr no-load 8.7 W, 32 finger servos idle 19.2 W and their rail loss, sensors, fan and audio, 8 torso actuator drivers idle 8 W, pack I²R 2.6 / 18.2 W from Molicel P42A 16 mΩ DC, waist copper losses at assumed RMS torques). One lump with the repo method (four air faces 0.686 m², film 9 W/m²K, 2 mm skin and 1.0 mm shell at k 0.2, skin k unsourced), effective heat capacity 12.5 kJ/K, trip at 39 °C on the skin's inner face, 30 min session: **no trip in 30 min at 20 or 25 °C rooms, standing or walking**; standing also holds at 30 °C. A need appears only in warm rooms: walking 0.27 kg at 30 °C and 0.73 kg at 35 °C, standing 0.53 kg at 35 °C. **Result: not needed at the central 25 °C room; S75 stays out (not slotted).** Separate flag: the sim's walking duty on the torso-mounted RS03 / RS06 (hip yaw RMS 25.9-26.4 N.m and shoulder pitch 37.8-39.6 N.m against the RS03's 20 N.m rating) would put about 566 W of copper loss in the torso, above those actuators' own continuous ratings; that is an arm / hip-yaw duty item for the controller or the actuator picks, not something a PCM brick can cover.

**For the fabricator:** X15-450 output flange and the 120 mm crank hub; cradle bolting to the X15-450 housing; AK80-64 standoff; ankle pitch bearings in the yoke; rod-end thread engagement and jam-nut torque; real part masses; heel post and lug brackets; the torso heat bench measurement (30 min walking session at a known room temperature, PCM out) to confirm or replace the S75 estimate.

Scratch scripts and raw results (not in the repo): `/workspace/shank-taper-rodends/work/`.

## 12. Mass-reduction stack + ankle roll RS04 (2026-12-12, about 6:05 PM PT)

Craig approved the recommended stack of the mass-reduction card on the voice call (about 5 PM PT) and added the ankle roll swap at 5:13 PM PT. Applied with his standing rules: no part over its continuous rating (5:43 PM PT), no stock part that only partially meets its requirement (5:54 PM PT), stock first. Design picks only: nothing is ordered and nobody is contacted. Code: `sim/mujoco/six_foot_mass92.py` (per-body masses into the PR #59 model, full inertia tensors); results: `sim/mujoco/results/six_foot_mass92.json`. Practice sim sets only (ROBUST + TUNE, 19 flat); no held-out set was used. Every number is an ESTIMATE unless a source is given; every kg includes the 6 % fastener convention. Not applied: the aggressive items (smaller pack, skin changes, sandwich shell, fewer toes, torso roll delete, aluminium bus, custom stages).

| Item | Change | Δkg |
| :--- | :--- | ---: |
| Shell basis | PETG-class shell 1.0 to 1.25 mm with 65 mm rib bays (fabricator check fix); **rib mass not counted** | +0.70 |
| B6 | Pack 13S8P Molicel P42A (104 x 70 g) to 13S6P Molicel P50B (78 x 71 g, 5 Ah, 60 A; progressiverc.com listing), +20 % overhead | -2.22 |
| E1 (as custom) | 2 x Victron Orion-Tr 48/12-30 (1.8 kg, 30 A) to 2 x **custom 12 V 54 A converter placeholder** (2.16 kg each ESTIMATE); the card's SD-350C-12 (27.5 A) is only a partial match to the 54 A per hand requirement | +0.76 |
| F1 (stock tube) | 4 torso longerons CF 40 x 2.75 to stock Rock West 46414-IM, 53.3 OD x 1.26 mm, 0.342 kg/m, 0.60 m (EI/E 69,694 vs 56,121 mm^4); the card's 55 x 1.0 mm needs a custom roll-wrap | -0.40 |
| A1 | Hip roll X15-450 to X12-320: **not applied** (sim RMS 130.7 N·m vs 85 N·m continuous) | +0.00 |
| F2 | 7075 fittings (3.60 kg), hip brackets (1.80) and shoulder brackets (0.80) pocketed: **25 % removal ASSUMED** (needs CAD) | -1.64 |
| S06 | Ankle roll CubeMars AK80-64 (0.85 kg) to RobStride RS04 (1.42 kg) x 2 (Craig 5:13 PM PT) | +1.21 |
| **Total** | **99.96 to 98.37 kg** | **-1.59** |

**Mass 98.37 kg, 1.63 kg under the 100 kg ceiling.** The card's 92.29 kg is not reached: the X12-320 hip roll fails its continuous rating in the sim (+2.40 kg kept), the hand rails need 54 A per hand (+2.25 kg vs the SD-350C-12), the longerons are the stock 1.26 mm wall (+0.20 kg vs 55 x 1.0) and the RS04 adds 1.21 kg. Recorded variants: stack with the X12-320 and SD-350C-12, 92.32 kg; plus RS04, 93.53 kg; X15-450 kept with SD-350C-12 and 55 x 1.0, 95.93 kg.

**Per leg (thigh, shank, ankle, foot, toes):** 15.34 kg at PR #59, **15.76 kg now** (the RS04 adds 0.60 kg to each shank; F2 takes 0.13 kg off each thigh and 0.10 kg off each shank). Shank + foot 9.25 to 9.79 kg.

**Limits in the model:** hip roll unchanged (X15-450, cap 352.9 N·m); ankle roll cap 120 N·m at the joint (unchanged), no-load 200 rpm (was 75). Joint ranges unchanged.

**Sim at 98.37 kg (19 practice flat runs):** verify 5/5; stand 19/19, max end tilt 1.39 deg; flat 16/19 with the PR #54 gains (fail knee_x0.99, seed7, mass_+4pct; seed4 passes; a regression from PR #59's 18/19), **19/19 with only the hip roll gain at 0.55** (recommended for this design; opt-in through the module, six_foot_retune.py not changed; fail none; seed4 passes); envelope gap 71.4 mm on the passing runs at gain 0.55 (63.4 mm with the PR #54 gains; rule 62.67 mm; PR #59 73.9 mm), bare foot gap -53.6 mm (-65.9 mm; PR #59 -44.6 mm).

**Torque in the sim (mean over strict runs of the load probe's upright window):**
- hip roll X15-450 RMS 136.1 N·m mean / 149.4 worst run vs 145 N·m continuous with the PR #54 gains (worst run over the rating), 133.3 / 142.4 N·m with the hip roll gain at 0.55 (8.1 % / 1.8 % margin). The X12-320 variant (93.53 kg) ran 130.7 N·m against its 85 N·m (1.54 x) and the hip roll gain could not close the gap (0.55 / 0.65 / 0.80: 128.2 / 130.7 / 132.9 N·m), so it is not slotted.
- ankle roll RS04 joint RMS 55.5 N·m (max 59.0), motor side through the 0.6:1 crank 33.3 N·m (max 35.4) vs 40 N·m continuous (16.8 % margin); joint peak at the 120 N·m cap.
- RS03 hip yaw RMS 25.1-25.4 N·m (max 26.9), shoulder pitch 37.6-39.3 N·m (max 39.6) vs 20 N·m rated; copper about 444 W for the four (analysis only, unchanged from PR #59).

**RS04 packaging (envelopes +3 mm):** same mount as the AK80-64, 230 mm below the knee on the outer face, centre 94.1 mm out (was 97.05 mm; the RS04 is 56 mm thick vs 61.9 mm). Lateral gap to the X15-450 5.6 mm (unchanged); to the thigh at full knee flexion 40.7 mm (was 51.7); to the foot and lugs over the full ankle range 57.9 mm (was 67.3); outer face 125.1 mm from the shank centre (was 131.0); own-leg checks unchanged except rod to shank 18.5 mm (was 20.0). It fits; the standoff bracket must be redrawn for the 120 x 120 mm housing (fabricator).

**Hand-rail requirement:** 20 STS3215 per hand (16 finger and thumb + 4 splay) x 2.7 A stall = 54 A at 12 V per hand; the repo states no duty or diversity, so the full figure is the requirement. Custom placeholder 648 W per hand, 2.16 kg each at the SD-350C-12's listed power density (ESTIMATE).

**Power notes:** the AK80-64 54.6 V sub-rail is not needed for ankle roll (RS04 15-60 V). S30 torso roll is still an AK80-64, so the 52 V driver limit stays open there; no sub-rail is added here. The torso heat estimate of section 11 was not rerun.

**Cost:** -$1,145.68 to **$30,676.89** (S06 -$1,469.80, S52 -$51.74, S63 -$362.12 with the custom converters unpriced, longerons +$737.98).

**For the fabricator:** custom 54 A hand-rail converters; RS04 standoff and crank hub; longeron end fittings for the 53.3 mm tube; P50B pack build; F2 pocketing CAD; 1.25 mm shell ribs; real part masses.

Scratch scripts and raw results (not in the repo): `/workspace/unit1_mass92/work/`.

## 13. Shoulder girdle + neck roll reinstated, sandwich shell (2026-12-12, about 6:35 PM PT)

Craig approved the reinstatement on the voice call (6:00 PM PT, funded by the $1,469.80 RS04 ankle-roll saving), set the mass target to "around 100 kg, slightly over OK" (6:16 PM PT) and chose the carbon/foam sandwich shell (6:30 PM PT). No torso roll, load cell or other design change. Applied with the lighter-wins rule (Craig 5:13 PM PT), stock first, every actuator rated for the 54.6 V full-charge bus with regen margin. Design picks only: nothing is ordered and nobody is contacted. Code: `sim/mujoco/six_foot_girdle_neck.py` (adds the five joints to the PR #65 model; clavicle and bracket structure not counted, as the budget's pre-deferral girdle lines); results: `sim/mujoco/results/six_foot_girdle_neck.json`. Practice sim sets only (ROBUST + TUNE, 19 flat); no held-out set was used; `sim/mujoco/six_foot_retune.py` not changed; the new joints take the gains of the nearest existing joint (shoulder roll for the girdle, neck tilt for the roll), no other tuning.

| Slot | Part | Qty | kg each (datasheet) | Price each | Need (ESTIMATE) | Margin peak / cont / speed | Why it won |
| :--- | :--- | ---: | ---: | ---: | :--- | :--- | :--- |
| S31 elevation | RobStride RS04 at the servo, 120 / 40 N·m, 200 rpm, 15-60 V | 2 | 1.42 | $255.00 | 79.5 / 15.9 N·m at the servo, 34 rpm | 1.51 / 2.52 / 5.9 | lightest part that meets torque and the 54.6 V bus; the AK80-64 (0.85 kg, $989.90) fails the bus (driver max 52 V): -1.21 kg and +$1,469.80 if it were allowed |
| S31 stage | **Custom 3:1 stage + spring, custom placeholder (no stock match)** | 2 | 0.35 (ESTIMATE) | $250.00 (ESTIMATE) | 79.5 N·m class | sized to the requirement (Craig 5:52 PM PT) |
| S32 protraction | RobStride RS03, 60 / 20 N·m, 200 rpm, 15-60 V | 2 | 0.88 | $225.00 | 54.6 / 10.9 N·m, 25 rpm | 1.10 / 1.83 / 8.0 | no lighter part meets it: AK60-39 (0.75 kg) is rated 48 V with no 60 V maximum published; RS06 peaks at 36 N·m |
| S25 neck roll | RobStride RS00, 14 / 5 N·m, 315 rpm, 24-60 V | 1 | 0.31 | $125.00 | 6.1 / 2.0 N·m, 62.7 rpm | 2.3 / 2.5 / 5.0 | lightest that meets it (RS05 peaks at 5.5 N·m) |

**Mass (every kg incl. the 6 % fasteners):** S31 +3.75 kg, S32 +1.87, S25 +0.33, wiring for 5 CAN nodes +0.36 (the scenario C removal figure) = +6.31 kg: 98.37 to 104.68 kg. Shell: PETG-class 1.25 mm to a carbon/foam sandwich (0.2 mm faces, 3 mm core, about 0.72 vs 1.59 kg/m2; mass-reduction card C4, ESTIMATE, ribs not counted, impact and thermal to be checked by the fabricator): -1.91 kg. **Final 102.77 kg (226.6 lb), 2.77 kg over 100 kg**, inside Craig's "around 100 kg, slightly over OK". Without the shell swap 104.68 kg (230.8 lb). S30 torso roll (AK80-64, 52 V driver limit still open) and the foot load cells are kept.

**Cost:** +$1,585.00 ($1,085.00 stock + $500.00 custom ESTIMATE) to **$32,261.89**; the RS04 ankle swap saved $1,469.80, so the net is +$115.20 on that swap and +$696.52 on the $31,565.37 scenario C baseline. The sandwich shell is unpriced (TBD).

**Sim at 102.77 kg (primary: the PR #68 setting RETUNE_C100; secondary: hip roll gain 0.55 of PR #65):** verify 5/5, stand 19/19 (max end tilt 2.68 deg), flat 17/19 with the PR #68 setting (RETUNE_C100, step_gain 0.721214; fails: seed4, seed8; seed4 FAILS) and flat 17/19 with the hip roll gain at 0.55 (fails: seed7, knee_x1.015; seed4 passes). Envelope gap 68.8 mm minimum on the passing runs (rule 62.67 mm), bare foot gap -65.2 mm minimum. For comparison, the same joints without the shell swap (104.68 kg): verify 5/5, stand 19/19, flat 13/19 with hip roll 0.55 (fails seed1, seed4, seed7, mass_+4pct, mass_+6pct, knee_x0.985; seed4 falls; the PR #68 setting was not run on this variant). Main at 98.37 kg: flat 19/19 with either setting.

**Walking regression (open, not tuned here):** flat drops from 19/19 on main (98.37 kg) to 17/19 at 102.77 kg under both settings; the failing runs move (seed4 and seed8 with the PR #68 step_gain, seed7 and knee_x1.015 with hip roll 0.55). No gain tuning beyond the new joints was done. A re-tune, or lighter girdle options (S30 torso roll and foot load cell trims, card items), are follow-ups for Craig.

**Torque in the sim (mean over strict runs):** girdle elevation RMS 14.0 / 13.7 N·m (L / R mean), peak 56.5 / 51.7 at the joint; protraction 3.9 / 3.6 RMS, peak 26.8 / 30.1; neck roll 0.58 RMS, peak 2.9 N·m. RS03 shoulder pitch RMS 37.2-38.9 N·m and hip yaw 25.6-26.2 N·m against 20 N·m rated (analysis only; the girdle does not relieve the arm swing load). Hip roll X15-450 RMS 134.4-139.6 N·m vs 145 N·m continuous; ankle roll RS04 joint RMS 53.4-55.6 N·m.

**Not modelled / not counted:** the clavicle link, the roll bracket and the stage spring; the girdle range of motion is an ESTIMATE (elevation +30 / -5 deg, protraction +/-25 deg, neck roll +/-30 deg); the torso heat estimate of section 11 was not rerun.

**For the fabricator:** custom 3:1 girdle stages and springs; chest packaging for the RS04 pair and clavicle links; RS04 / RS03 / RS00 mounting and CAN node addressing; sandwich shell layup, impact and thermal check; real part masses. S30 torso roll AK80-64 remains at the 52 V driver limit (open).

Scratch scripts and raw results (not in the repo): `/workspace/unit1_girdle_neck/work/`.

## 14. S63 hand-rail converters: conditional pick, QBE4120N060N76 on custom carrier (2026-12-12, 7:41 PM PT)

Craig decided at 7:41 PM PT to adopt the NetPower **QBE4120N060N76** (12 V 60 A quarter brick, 36-75 V in, baseplate, 65 g per datasheet) on a custom carrier board as the S63 hand-rail pick, **contingent on the bench cooling test passing**. The bench test is for the fabricator and cannot run tonight. **Conditional line: nothing is slotted and no mass in this budget or the sim model changes until the test passes.** If it passes, the two replace the two custom 12 V 54 A converter placeholders (2.16 kg each, ESTIMATE); if it fails, the current placeholders stay and the reason is logged. The brick is a partial match to the requirement (output OVP 13.5-16.5 V above the STS3215 14 V max, so an external 60 A-class OVP is needed; no trim; no remote sense; sealed-pod cooling unproven).

| Line (conditional) | Qty | kg each | kg robot, incl. 6 % fasteners | Cost |
| :--- | ---: | ---: | ---: | :--- |
| S63 custom 12 V 54 A converter placeholder (current) | 2 | 2.16 (ESTIMATE) | 4.58 | unpriced (TBD) |
| S63 QBE4120N060N76 + custom carrier, if adopted | 2 | 0.165 (ESTIMATE; 0.125 if mounted straight on the pod wall) | 0.35 | about $205-340 each (ESTIMATE); brick $91.60 (sinlinelec listing, Dec 12 2026) |
| Change, if adopted | | | **-4.23** (-4.31 wall-mounted) | **+$410-680** for the pair (ESTIMATE) |

**Projected mass, if adopted: 102.77 - 4.23 = 98.54 kg (217.2 lb) (ESTIMATE)**; 98.46 kg (217.1 lb) if both are mounted straight on the pod wall. **Projected cost, if adopted: $32,261.89 + about $410-680 = about $32,672-32,942 (ESTIMATE)**, because the placeholders are unpriced. The sim model mass is not changed here. The part-picks job will also change the design mass, so the final figure depends on both.

**Bench cooling pass criteria (for the fabricator), on the intended pod-wall or spreader mount at the sealed-pod ambient (tested at 25 C and at a 45 C estimated pod ambient):** (1) 8 A continuous to steady state with the baseplate at or below 100 C; (2) 54 A peak held for the real hand-rail peak duration and duty with the baseplate at or below 100 C (until the repo states a duty, the assumed <= 2 s at 54 A, 10 % duty is used), with the longest 54 A hold that keeps the baseplate at or below 100 C recorded; (3) the external output OVP keeps the hand rail at or below 13.8 V. Baseplate limit: 100 C continuous (datasheet).

## 14. Optimization-scan items applied (2026-12-12, about 8:30 PM PT)

Craig approved the recommended items of the optimization scan (voice call, about 5:16 PM PT; refinements 5:18-7:36 PM PT). Rules: stock first, lighter wins, partial matches never slotted. Code: `sim/mujoco/six_foot_optapply.py`; results: `sim/mujoco/results/six_foot_optapply.json`. Basis: main 1fd128a (102.77 kg, $32,261.89). MuJoCo sim ESTIMATES, practice sets only.

| Item | Pick | Mass | Cost |
|---|---|---|---|
| #4 foot load cells | DYHW-116 x2 and HX711 x2 dropped | -0.212 kg | -$281.88 |
| S30 torso roll | CubeMars AK80-64 to RobStride RS04 (AK80-64 driver max 52 V < 54.6 V) | +0.604 kg | -$734.90 |
| S21 / S22 wrists x4 | RS05 to RobStride RS00 (14 / 5 N·m vs the 5.95 / 1.99 N·m need; RS05 5.5 / 1.8 was short) | +0.505 kg | +$60.00 |
| S66 reserve bank | 4 x Maxwell BMOD0058 E016 C02 (about 10.6 kJ vs 1.5 kJ need), was a 0.6 kg placeholder: MASS RISK | +2.035 kg | +$486.32 |
| #1 hip yaw (fallback) | RS03 to RS04 x2 (retune did not clear the RS03 rating) | +1.145 kg | +$60.00 |
| S60 / S62 / S68 | Littelfuse 02981001ZXT holders, Victron VBB bus bar, Pololu #5382 | in the pod lump | +$90.15 |
| S65 | stays custom placeholders on the 54 A hand rails; Protect 5-30 V x2 fewer | none | -$49.98 |
| #11 harness lines | fabricator gauges and realistic lengths | none (wiring is a lump) | -$229.31 |
| **Total** | | **+4.077 kg: 102.77 to 106.85 kg (235.6 lb)** | **-$599.60: $32,261.89 to $31,662.29** |

**Variant, not landed (Craig 7:36 PM PT):** the hand-rail converter swap (custom carrier around the stock NetPower QBE4120N060N76 brick, about 0.17 kg each against the 2.16 kg placeholders, POWER_BOARDS_SPEC 4.5) is -4.219 kg with fasteners: **102.63 kg (226.3 lb)** with it. The converters stay custom placeholders (the brick is a conditional match), $190-310 each ESTIMATE, unpriced here.

**Sim at 106.34 kg (practice sets only; base controller = the PR #68 setting RETUNE_C100, no retune tokens):** verify 5/5, stand 19/19 (max end tilt 2.41 deg), flat 18/19 (fail mass_+4pct; seed4 passes) against main's 17/19 at 102.77 kg. With the hand-converter variant (102.63 kg): verify 5/5, stand 19/19, flat 19/19. Without the RS04 hip yaw swap (measured before the wrist swap, 105.20 kg) flat was 19/19 but the hip yaw RS03 stays over its rating (26 N·m RMS, clipped by the 60 N·m cap).

**Controller retune (#1), tried and not landed:** arm swing 6 deg, elbow 10 deg and shoulder pitch kp x0.25 bring the shoulder pitch RMS from 38.9 / 37.3 to 19.2 / 18.8 N·m but flat falls to 16/19 (RS03 hip yaw with kp x0.35, hip yaw still 24.8 N·m), 14/19 (RS04 hip yaw) and 8/19 (RS04 hip yaw with kp x0.35). It does not clearly improve the design, so it is not landed.

**Torque flags (sim RMS, mean / worst run, vs continuous rating):** hip yaw RS04 35.0 / 37.7 (L) and 36.8 / 39.9 (R) vs 40 N·m (no margin); shoulder pitch RS03 39.3 / 39.7 and 37.6 / 37.8 vs 20 N·m (unchanged, open: RS04 would add +1.14 kg and cost $60.00); elbow RS03 20.9 / 21.2 and 19.3 / 19.6 vs 20 N·m; wrists RS00 about 2.4 / 1.3 N·m vs 5 N·m; hip roll X15-450 132.9 / 143.9 and 135.4 / 142.8 vs 145 N·m; ankle roll RS04 joint RMS 54.5 / 54.8 vs 40 N·m (joint level, as section 13).

**Thermal model (#3, #9):** Jetson capped at the 25 W reference mode (no change in the 25.0 W figure; it is now a bound), finger idle current 30 mA (was 50 mA ESTIMATE): torso base heat walking 103.2 to 94.4 W, standing 79.2 to 70.4 W; PCM need walking 0.27 to 0.20 kg at 30 C and 0.73 to 0.65 kg at 35 C, none at 20-25 C in 30 minutes. S75 stays deferred (#7).

## 15. Hand-rail converter swap made the sim default (2026-12-12, about 9:15 PM PT)

Craig asked (8:53 PM PT) that the hand-converter variant of section 14 become the default of `sim/mujoco/six_foot_optapply.py` (`OPT_HANDCONV=0` restores the pre-swap model); results: `sim/mujoco/results/six_foot_handconv_default.json`. Basis: main e035d46. MuJoCo sim ESTIMATES, practice sets only.

| Item | Mass | Cost |
|---|---|---|
| 2 x hand-rail converter: custom 2.16 kg placeholders to a custom carrier around the stock NetPower QBE4120N060N76 brick (about 0.17 kg each, POWER_BOARDS_SPEC 4.5) | -4.219 kg with fasteners | unpriced in the slot map (priced total unchanged, $31,662.29); ESTIMATE $190-310 each |
| **Total** | **106.85 to 102.63 kg (226.3 lb)** | **$31,662.29, unchanged** |

Sim: flat 19/19, stand 19/19 (max end tilt 1.8 deg), verify 5/5 (PR #78 default: flat 18/19, stand 19/19, verify 5/5). The slot stays conditional on the bench cooling test (partial-match rule); if it fails the placeholders stay (about +4.2 kg) or the stock SD-1000L-12 fallback applies (+/-0.22 kg each vs the placeholder).

## 16. Shoulder pitch RS03 to RS04 (2026-12-12, about 9:40 PM PT)

Craig asked (8:53 PM PT) to swap the shoulder pitch actuators from RobStride RS03 to RS04 because the RS03 ran 38-39 N·m RMS in the sim against its 20 N·m continuous rating (section 14). Code: `sim/mujoco/six_foot_optapply.py` (`OPT_NO_SHOULDER_RS04=1` keeps the RS03); results: `sim/mujoco/results/six_foot_shoulder_rs04.json`. Basis: main 92a1290 (hand-rail converter swap is the sim default: 102.63 kg, $31,662.29). MuJoCo sim ESTIMATES, practice sets only.

| Item | Mass | Cost |
|---|---|---|
| S07 shoulder pitch x2: RS03 (0.88 kg, 60 / 20 N·m) to RS04 (1.42 kg, 120 / 40 N·m) | +1.145 kg with fasteners | +$60.00 |
| **Total** | **102.63 to 103.77 kg (228.8 lb)** | **$31,662.29 to $31,722.29** |

Sim: flat 19/19, stand 19/19 (max end tilt 2.03 deg), verify 5/5 (base: flat 19/19, stand 19/19, verify 5/5). Shoulder pitch RMS with the RS04: 46.4 / 45.8 N·m mean (L / R), worst 48.2, against the RS04's 40 N·m continuous rating: still over (about 1.15 x; the RS03 was 1.9 x). Measured alone on the PR #78 base (no converter swap): 106.85 to 107.99 kg (238.1 lb), flat 19/19, stand 19/19, verify 5/5.

## 17. S31 shoulder girdle elevation: stock X8-90 replaces the RS04 + custom 3:1 stage (2026-12-12, Craig go 7:48 PM PT)

Design only; nothing is ordered and nobody is contacted. Full write-up, calc script and sketch: /workspace/unit1_hwdesign/S31_stage.md (not in the repo). All figures ESTIMATE unless sourced. Re-applied on main 41ec3e0 after D5 (PR #74), the heel record (PR #75), the S63 conditional record (PR #77, first section 14), the optimization-scan items (PR #78, second section 14), the buildability and regen spec (PR #79), the hand-rail converter swap default (PR #80, section 15) and the shoulder pitch RS04 (PR #81, section 16).

- **Finding:** the slot map labels the S31 need (79.5 / 15.9 N·m, 34 rpm) "at the servo, before the 3:1". Those figures are the drawn MX-64AT x 3:1 stall / continuous / no-load scaled to the 100 kg basis (551.7 x 100 / 694.48 = 79.4), i.e. joint-side. The sim girdle elevation joint is peak 56.5, RMS 14.0 N·m. A stock actuator at the joint needs no stage.
- **Pick (recommended, lighter wins, stock first): MyActuator RMD-X8-P18-90-C-N, 1:1**, 90 / 25 N·m, 130 rpm, 0.85 kg, Ø105 x 53 mm, 10 arcmin, 10-57 V (alarm 57-60 V): margins 1.13 / 1.57 / 3.8 x. Fits the 54.6 V full-charge bus with 2.4 V of regen headroom; the firmware regen limit must derate before 56 V.
- **Gravity-assist spring kit (custom placeholder, no full stock match), per side:** extension spring 8.1 N/mm, 88 N initial tension, 237 N at +30 deg, hook length 111.6 to 130.0 mm, Ø3.5 mm music wire, crank pin R48.7 mm, anchor 89.1 mm: assist 5.2 / 5.4 / 3.3 N·m at -5 / 0 / +30 deg against a hang moment of 9.5 N·m at 0 deg. Stops at -5 and +30 deg. 0.18 kg and $30.00 (ESTIMATE).
- **Mass:** 1.03 kg per side (was 1.77); pair with 6 % fasteners 2.18 kg (was 3.75): **-1.57 kg**. On the 102.77 kg basis of section 13 that is 101.20 kg (223.1 lb); on the current design mass after PR #78 (106.85 kg, second section 14) it is **106.85 - 1.57 = 105.28 kg (232.1 lb) (ESTIMATE)**. **Cost:** +$650.00 (X8-90 $800.00 ESTIMATE each, no USD listing): $31,662.29 -> **$32,312.29** (stock list $30,582.29 + custom estimates $1,730.00). On the current design after the shoulder pitch RS04 (PR #81, section 16: 103.77 kg, $31,722.29) this change gives **103.77 - 1.57 = 102.20 kg (225.3 lb)** and **$31,722.29 + $650.00 = $32,372.29** (stock list $30,642.29 + custom estimates $1,730.00) (ESTIMATE). The hand-rail converter swap that PR #80 made the sim default (section 15; the slot stays conditional) takes the design from 106.85 to 102.63 kg, so with this change it is **102.63 - 1.57 = 101.06 kg (222.8 lb) (ESTIMATE)**.
- **Sim model:** `sim/mujoco/six_foot_girdle_neck.py` carries the S31 mass per slot (RS04 1.42 kg + stage 0.35 kg per side) and the joint cap (RS04 120 N.m x 3:1 = 360 N.m). Updated to the X8-90 (0.85 kg) + spring kit (0.18 kg) per side, 1:1, cap 90 N.m, speed 130 rpm rated (no-load not published). Rebuilt on the PR #65 root (98.37 kg) with the sandwich trim: **101.20 kg** (the section 13 basis less 1.57 kg). The PR #78 optimization items are applied by sim/mujoco/six_foot_optapply.py on top of this model and are not changed here. The recorded results `sim/mujoco/results/six_foot_girdle_neck.json` stay as the RS04 record.
- **The retired 3:1 stage:** a bearing-supported planetary sized to 103 N·m peak weighs about 0.58 kg and costs about $350, not the 0.35 kg and $250.00 placeholder (RS06 + that stage is fallback A: 1.38 kg per side with the spring kit, -0.82 kg on the pair).
- **For the fabricator:** X8-90 availability and USD quote (clearance stock at two distributors), mounting pattern, thermal at a 4 N·m hold, CAN mapping, spring order, hub and stops, neck-base clearance of the Ø105 body.

## 18. Gap fixes: four Teensy 4.1, brow camera, SSD, RS05 shortfall (2026-12-12, about 7:50 PM PT)

Craig takes the recommended picks (four Teensy 4.1 for the CAN gap, the brow camera over eye cameras, a slotted SSD, the RS05 shortfall). Rules applied: stock first, the lighter part wins when it meets the requirement, a part that only partly matches is never slotted (it becomes "custom placeholder (no full stock match)" sized to the full requirement). Basis: main ac05a98 (PR #85, the X8-90 girdle, section 17), 102.20 kg; the gaps change was first built on main 1fd128a / 41ec3e0 and re-applied here. Specification only: nothing ordered, nobody contacted, sim model unchanged. Masses and prices are ESTIMATES unless a source is named.

| Slot | Part | Qty | kg each | Price each | Why it won |
| :--- | :--- | ---: | ---: | ---: | :--- |
| S47a | PJRC Teensy 4.1 (3 CAN ports, one with CAN FD) | 4 | 0.015 (ESTIMATE, retailer listings 8-15 g, highest taken) | $31.50 (SparkFun) | 4 boards give 12 ports for 10 buses (3 + 3 + 2 + 2); 3 boards give only 9. The ESP32-S3 has 1 CAN controller |
| S49 | SK Pang isolated CAN breakout 3.3 V (ISO1050) | 9 added (10 total) | 0.010 (ESTIMATE, mass not read) | $48.01 (ESTIMATE, GBP 37.80 inc VAT at 1.27) | the existing S49 pick, now one per bus; lighter non-isolated boards fail the isolated requirement; the 3.3 V board matches Teensy logic |
| S34 | Arducam B0179 IMX219 brow camera | 1 | unchanged | $21.04 | kept over eye cameras: two eye cameras would use both CSI ports of the dev kit |
| S48a | TEAMGROUP MP33 256 GB M.2 2280 NVMe, PCIe Gen3 x4, 3.3 V | 1 | 0.006 (datasheet) | $58.99 | lightest found with a stated mass: Apacer AS2280P4X 6.8 g, Kingston NV2 7 g. Capacity 256 GB confirmed by Craig 7:55 PM PT |
| S20 / S24 | RobStride RS05 (stock; kept, Craig 7:55 PM PT: requirement from the sim load, 0.4-0.6 N·m peak) | 3 | 0.191 | $110.00 | meets the sim-load requirement |
| S21 / S22 | RobStride RS00 (stock, already slotted by PR #78, optimization-scan items) | 4 | 0.310 | $125.00 | full match to 5.95 / 1.99 N·m; the earlier custom-placeholder plan is superseded, not changed here |

**Removed:** the 10 x Waveshare USB-CAN-A (S79, $183.10): they run the 10 buses from the SBC over USB, which puts Linux in the motion path (SYSTEMS_SPEC section 6 forbids it).

**Mass (every kg incl. the 6 % fasteners, ESTIMATE):** Teensy 0.064 + 9 transceivers 0.095 + SSD 0.006 = **+0.165 kg**. On the PR #85 basis (X8-90 girdle, 102.20 kg, ESTIMATE): **102.20 to 102.37 kg**. The sim model is not changed: +0.15 % is far below the sim's +/-4 % mass check; carry this delta into the final battery. Wiring for the 9 added transceiver nodes is not counted (TBD). The X8-90 girdle change (PR #85) is already in this basis; this delta is independent of it.

**Cost (ESTIMATE where marked):** +$126.00 Teensy, +$432.09 transceivers, +$58.99 SSD, -$183.10 USB-CAN-A = **+$433.98 stock**, no custom change. On the PR #85 basis: $32,372.29 to **$32,806.27** ($31,076.27 stock + $1,730.00 custom).

### 18.1 RS05 shortfall: requirement, sim torque log, stock search

Requirement (slot map S20-S22, S24; drawn small-L part scaled by 97.15/694.48, ESTIMATE): peak 5.95 N·m, continuous 1.99 N·m (14.2 x the same factor), 62.7 rpm. RobStride RS05: 5.5 peak / 1.8 rated N·m (the vendor page also shows 1.6), 480 rpm, 0.191 kg. Short by 0.45 N·m peak and 0.19 N·m continuous.

Sim torque log (six_foot_girdle_neck.json, 19 flat practice runs at 102.77 kg, mean over runs; the sim caps the RS05 at 5.5 N·m, so a peak of 5.5 means "at the cap", true demand unknown):

| Joint (RS05) | RMS L / R (N·m) | Peak L / R (N·m) | Reading |
| :--- | :--- | :--- | :--- |
| wrist flexion | 2.39 / 2.23 | 5.5 / 5.5 | at the cap; RMS above both the 1.8 rating and the 1.99 requirement |
| wrist deviation | 1.37 / 1.29 | 5.5 / 5.4 | at the cap |
| forearm roll | 0.10 / 0.10 | 0.5 / 0.4 | about 10x margin: the 5.95 is a drawn-part capability, not a load |
| head yaw | 0.12 | 0.6 | about 9x margin, same |
| **shoulder yaw (S09, also an RS05; not changed here)** | 2.36 / 2.28 | 5.5 / 5.5 | at the cap, RMS above 1.8; the slot map requirement for S09 (peak 1 / cont 0 N·m, ESTIMATE) disagrees with the sim |

Stock search at the time of the first draft (equal or lower mass than 0.191 kg and full cover of 5.95 / 1.99 N·m / 62.7 rpm): none at or below 0.191 kg. **Superseded:** PR #78 (merged about 8:49 PM PT) slotted the stock RobStride RS00 (0.310 kg, 14 / 5 N·m, 315 rpm, 24-60 V, $125.00), a full match, for the 4 wrist units, accepting +0.119 kg each. The table below is kept as the record of that search.

| Part | Mass | Peak / rated | Result |
| :--- | ---: | :--- | :--- |
| RobStride EduLite 05 (OpenELAB listing) | 0.242 kg | 6 / 1.8 N·m, 430 rpm, 48 V | heavier (+0.051 kg each), rated 1.8 < 1.99: partial, not slotted |
| CubeMars AKE40-6 KV90 | 0.140 kg | 5.5 / 1.8 N·m, 24 V | lighter but peak 5.5 < 5.95: partial |
| CubeMars AK40-10 V3.0 | 0.190 kg | 4.1 N·m peak | short |
| CubeMars AK45-10 V3.0 | 0.262 kg | 7 / 2.5 N·m, 24 V, 150 rpm | heavier, 24 V rated: not slotted |
| Dynamixel XM540-W150 | 0.165 kg | 7.3 N·m stall at 12 V, 53 rpm | 53 < 62.7 rpm, 12 V RS-485 not the 54.6 V CAN bus, no rated figure: partial |
| MyActuator RMD-X4-P36 | 0.36 kg | 10.5 N·m rated | heavier |

Placeholder sizing: RS05 mass x max(5.95 / 5.5, 1.99 / 1.8) = 0.191 x 1.106 = 0.211 kg, at the RS05's own torque density (28.8 N·m/kg). A lighter bound at the AKE40-6 density (39.3 N·m/kg) would be about 0.155 kg; not used because no stock part in the class reaches it with the full cover.

### 18.2 For the fabricator and Craig

- **Craig's design choices (7:55 PM PT, recommended):** (1) Forearm roll (S20, 2) and head yaw (S24, 1) requirements follow the sim load (0.4-0.6 N·m peak), so those 3 stay stock RS05. The wrist units were to stay custom placeholders, but PR #78 has since slotted the stock RS00 there (full match), so the wrists are left as RS00. (2) Shoulder yaw S09 unchanged; handled by a separate yaw retune. (3) ZED Mini kept (S35). (4) SSD 256 GB.
- **For the fabricator:** Teensy real mass, the CAN node board layout and the ESP32-S3 to Teensy link; SK Pang 3.3 V board stock; MP33 3.8 mm height against the dev kit slot; RS00 wrist fit; ZED Mini head position.
- **Not rerun:** the torso heat estimate (section 11), walking, and the sim torque log at the new masses.

## 19. Torque flags: shoulder pitch X12-320 and elbow X8-90 (2026-12-12, about 11:25 PM PT)

Craig took the recommended options on the voice call. Rules applied: stock first, lighter wins when it meets the requirement, a part that only partly matches is never slotted. Basis: main cce761f (PR #86, the gaps change, section 18), 102.37 kg and $32,806.27 (ESTIMATE). Specification only: nothing ordered, nobody contacted. The sim model is not changed and no sim was run; torque margins below are the recorded RS04 / RS03 sim RMS divided into the new continuous ratings (ESTIMATE).

| Slot | Was | Now | Requirement / sim load | Margin (ESTIMATE) | Mass (incl. 6 % fasteners) | Cost |
| :--- | :--- | :--- | :--- | :--- | ---: | ---: |
| S07 shoulder pitch (2) | RobStride RS04, 120 / 40 N·m, 1.42 kg, $255.00 | MyActuator RMD-X12-320, 320 / 85 N·m, 125 rpm, 2.37 kg, 20-70 V, $1,090.00 | sim RMS 46.4 / 45.8 N·m (worst 48.2): RS04 was 1.16 x / 1.15 x (worst 1.21 x) over | 85 / 46.4 = 1.83 x; worst run 1.76 x | +0.95 x 1.06 x 2 = **+2.014 kg** | +$835.00 x 2 = **+$1,670.00** |
| S10 elbow (2) | RobStride RS03, 60 / 20 N·m, 0.88 kg, $225.00 | MyActuator RMD-X8-P18-90-C-N, 90 / 25 N·m, 130 rpm, 0.85 kg, 10-57 V, $800.00 (ESTIMATE, no USD listing) | sim RMS 20.9 / 21.2 (L), 19.3 / 19.6 (R) N·m: RS03 was up to 1.06 x over; need about 55.6 / 10.3 N·m, 40 rpm at the 100 kg basis | 25 / 21.2 = 1.18 x on the worst run | -0.03 x 1.06 x 2 = **-0.064 kg** | +$575.00 x 2 = **+$1,150.00** |

**Net:** +1.950 kg, +$2,820.00 (ESTIMATE). **102.37 to 104.32 kg (230.0 lb)** and **$32,806.27 to $35,626.27** ($33,896.27 stock + $1,730.00 custom). Counts unchanged.

**Why these two:** the X12-320 is the only stock part that fully covers the shoulder load on the 54.6 V bus: the AK80-64 (48 N·m continuous, 0.85 kg) has a 52 V driver maximum, the X8-90 (25 N·m) is too weak. A custom 1.5:1 stage on the RS04 would be about +1.23 kg and +$700 (ESTIMATE) and would make S07 a custom sub-part (stock-first fails). The X8-90 is 1.21 kg lighter than the RS04 fallback (+1.145 kg, +$60.00) and meets the elbow load.

**Buildability:** S07 stays a stock slot (same part and listing as S29). S10 is recorded as class d (conditional, not a spec mismatch): only 2 X8-90 were seen in stock (marutsu.co.jp, both counted at S31) and 4 are needed. Result 134 / 196 = 68.37% (was 69.39%); it returns to 136 / 196 = 69.39% once supply for 4 units is confirmed (fabricator).

**Not done here:** sim rerun (the X12-320 adds 1.0 kg to each shoulder and the sim model still carries the RS04 and RS03 caps); the regen limit must derate before 56 V for the X8-90 (as S31).

**For the fabricator:** X12-320 fit, supply and bench duty at the shoulder; X8-90 supply for 4 units and the fit of the Ø105 x 53 mm body at the elbow; bench thermal at the elbow.

## 20. Roadmap decisions: mass fold-in, stiffness, hip yaw, ankle roll, clearance, S60 (2026-12-12, about 11:27 PM PT)

Basis: section 19, 104.32 kg (ESTIMATE).

- **Rev B girdle and neck structure folded in: +1.79 kg (ESTIMATE).** The rev B package estimates the girdle and neck-roll frame parts at 1.794 kg (2.39 kg as modelled; cad/frame_6ftL/revB/pkg/mass_vs_budget.json); PR #72 did not count the clavicle and bracket structure. No 6 % fasteners factor is added (it would be +0.11 kg). The frame stock is unpriced in this budget, so cost is unchanged. **104.32 to 106.11 kg (233.9 lb), 6.11 kg over the 100 kg target (slightly over was approved at 6:16 PM PT).**
- **Stiffness upgrade not adopted.** The proposal (cad/frame_6ftL/revB/pkg/stiffness_estimates.json) is +2.54 kg for 1.58 x leg stiffness (1.26 x natural frequency); with it the total would be 108.65 kg. The sim passes without it and has no flex model, so the benefit is unmeasured; revisit after a bench deflection test (fabricator).
- **Hip yaw (S03, RS04): no change.** Sim RMS 35.0 / 36.8 mean, worst 37.7 (L) and 39.9 (R) against 40 N·m: inside the rating on every run, 0.25 % margin on the worst run. Bench thermal check for the fabricator.
- **Ankle roll (S06, RS04): no change, false alarm.** The 54.5 / 54.8 N·m is a joint-level RMS. The RS04 sits behind a 0.6:1 crank, so the motor sees about 0.6 x 54.5 = 32.7 and 0.6 x 54.8 = 32.9 N·m (ESTIMATE) against its 40 N·m rating, about 18 % headroom (the recorded 98.37 kg run: 33.3 N·m motor side).
- **Leg clearance (57.3 mm against the 62.67 mm rule): hip roll gain 0.55.** 0.55 is already HIP_ROLL_GAIN in sim/mujoco/six_foot_optapply.py (the opt-in controller of the current design); the shared default RETUNE_BLITE (kpg_hip_roll=0.65) is not edited. In the earlier sim this setting gave a 71.4 mm envelope gap on passing runs. **A sim rerun with that controller is needed to re-measure the gap at 106 kg; none was run here.**
- **Frame clearance (1.4 mm against the 2+ mm drawing note): neck-roll stack envelope trimmed from y +-34 mm to y +-33 mm** (spec). Gap: 35.4 mm inboard sweep limit at +30 deg (clash_check.json) minus 33.0 = 2.4 mm (ESTIMATE; was 35.4 - 34.0 = 1.4 mm). The rev B CAD (gen_parts.py neck roll plate envelope, AMBIGUITIES_RESOLVED.md item 4) is **not** regenerated here and still shows +-34 mm / 1.4 mm until it is; the fabricator checks the RS06 clevis and RS00 patterns.
- **S60 fuse / distribution boards: left as a custom placeholder.** The Blue Sea 5191 MRBF block (58 V DC, 30-300 A) meets the voltage but is a per-fuse terminal block, not the 2-board, 8-branch distribution the slot needs (branch ratings are still TBD; the audit marks it "wrong form"). That is not a full match, so it is not recorded as stock. It only becomes a candidate with a design change to 8 per-fuse blocks plus a bus.

**Total after sections 19 and 20: 106.11 kg and $35,626.27 (ESTIMATE).**

## 21. Shoulder roll S08: RS06 to RobStride RS04 (proposed 2026-12-13; patch for Craig to land)

Basis: sections 19 and 20, 106.11 kg and $35,626.27 (ESTIMATE), main 29dc44b. Rules applied: stock first, lighter wins among parts that fully meet the requirement, no partial match, mass target about 100 kg (slightly over approved). Specification only: nothing ordered, nobody contacted, buying and bench tests are for the fabricator.

### 21.1 Sim: what the shoulder roll needs

Manipulation stand-in (not in the repo; local scripts stage_c_core.py / stage_c_diag.py): right hand reaches, lifts, carries 0.30 m and places 0 / 2.5 / 5 kg, model m6_pr89_actuators (104.58 kg, X12-320 shoulder pitch, X8-90 elbow), practice seeds 0-2 only (no held-out set). The seeds give identical numbers. Only the shoulder roll and shoulder yaw caps were changed; masses were not. MuJoCo ESTIMATES.

| Shoulder roll cap | Yaw cap | Roll peak 0 / 2.5 / 5 kg (N·m) | Worst hand miss 0 / 2.5 / 5 kg (mm) |
| :--- | :--- | :--- | :--- |
| 36 (RS06, as is) | 5.5 (RS05, as is) | 35.9 / 35.9 / 35.9 (capped) | 121 / 296 / 393 |
| 60, 90, 120 or 200 | 5.5 | 43.7 / 46.7 / 47.1 | 130 / 311 / 403 (no better) |
| 36 | 60 | 35.9 / 36.0 / 36.0 (capped) | 38 / 93 / 138 |
| 48 | 40 | 43.8 / 47.8 / 48.0 | 22.5 / 36.5 / 66.0 |
| 60, 120 | 40, 60 or 80 | **43.8 / 49.5 / 55.2** | **22.5 / 36.3 / 49.8** |

Roll RMS with both caps raised: 20.7 / 23.1 / 25.5 N·m. Yaw peak 9.3 / 18.9 / 28.2 N·m, yaw RMS 5.0 / 8.0 / 11.2 N·m. Elbow peak 85.2 / 85.2 / 88.8 against the X8-90's 90 N·m (unchanged). No run fell (worst tilt 1.61 deg).

**Finding:** raising the roll cap alone does not reduce the hand miss. The miss is mostly the shoulder yaw (RS05, 5.5 N·m cap) saturating: its error reaches 12.7 deg empty and 45.9 deg at 5 kg. With yaw freed and roll freed the miss drops to 22.5 / 36 / 50 mm. The roll still needs 55.2 N·m peak and 25.5 N·m RMS at 5 kg (it hit the 36 N·m cap at every payload).

**Requirement (ESTIMATE):** peak at least 55.2 x 1.25 = 69 N·m, continuous at least 25.5 N·m RMS (the 13 s cycle repeated), 54.6 V bus (60 V actuator maximum).

### 21.2 Candidates (roll joint, 1:1)

| Part | Peak / rated N·m | Mass | Price | Body | Result |
| :--- | :--- | ---: | ---: | :--- | :--- |
| RobStride RS06 (now) | 36 / 11 | 0.621 kg | $210.00 | Ø62 (manual); OD 88 x 49 in rev B CAD | fails: 0.65 x the 5 kg peak |
| RobStride RS03 | 60 / 20 | 0.88 kg | $225.00 | not read | fails: peak 1.09 x (needs 1.25 x), rated 20 < 25.5 |
| MyActuator RMD-X8-P18-90-C-N | 90 / 25 | 0.85 kg | $800.00 (ESTIMATE, no USD listing) | Ø105 x 53 | partial: rated 25 < 25.5 RMS; supply 2 seen, 6 would be needed; monotaro.com lists it "handling suspended" |
| CubeMars AK80-64 KV80 | 120 / 48 | 0.85 kg | $889.90 (+ driver board, repo $989.90) | Ø98 x 61.9 | fails the bus: rated 24 / 48 V, no maximum stated, repo driver maximum 52 V < 54.6 V |
| **RobStride RS04** | **120 / 40** (35 with a 220 x 200 mm sink) | **1.42 kg** | **$255.00** (Mouser; roboticscenter.ai $330) | Ø84 (manual); flange OD 120 x 56 in rev B CAD | **full match: 2.17 x peak, 1.57 x continuous (1.37 x on the small sink); 15-60 V** |
| MyActuator RMD-X10-P20-200-E | 170 / 60 | 1.64 kg | $1,259 | not read | full match, heavier and dearer than RS04 |
| MyActuator RMD-X12-320 | 320 / 85 | 2.37 kg | $1,090.00 | not read | full match, heavier |

**Pick: RS04.** It is the lightest full match (the X8-90 and AK80-64 are lighter but partial). Fit: not within the existing shoulder envelope. The RS06 is OD 88 x 49 mm in the rev B CAD; the RS04 is OD 120 x 56 mm, so the pitch-to-roll bracket (plate B 100 x 100 x 8) and the roll-to-yaw bracket (output PCD 24 to the RS04's 9 x M5 on PCD 36) need a redraw, and the clash against the neck stack (y +-33 mm) and the girdle sweep is not checked. The RS04's 40 N·m rating is for a 345 x 345 mm heat sink; bench duty at the arm is for the fabricator.

Sources: RobStride RS04 manual (https://raw.githubusercontent.com/RobStride/Product_Information/main/Product%20Literature/CAN2.0/RS04/RS04User%20Manual260713.pdf), RS06 manual (.../RS06/RS06User%20Manual260713.pdf), RS03 manual (https://raw.githubusercontent.com/RobStride/Product_Information/9dcbce6df00bfe5a887fd6839ec1f64b2a230778/Product%20Literature/CAN2.0/RS03/RS03User%20Manual261013.pdf), RS04 price and mass (https://www.mouser.com/datasheet/3/1361/1/100049824.pdf), X8-90 (https://www.monotaro.com/g/07990714/ and the MyActuator catalog https://brushless.a2v.fr/doc/myactuator/catalogue-rmd-x.pdf), AK80-64 (https://www.cubemars.com/product/ak80-64-kv80-robotic-actuator.html), X10-P20-200-E (https://trymaglev.com/parts/p/ac-myactuator-rmd-x10-p20-200-e/), X12-320 and the rev B body sizes (section 19, cad/frame_6ftL/revB/scripts/gen_parts.py).

### 21.3 Delta (both shoulders)

| | Before | After | Delta |
| :--- | ---: | ---: | ---: |
| S08 actuators (2) | 2 x RS06 0.621 kg, $210.00 | 2 x RS04 1.42 kg, $255.00 | +0.799 x 1.06 x 2 = **+1.694 kg**, **+$90.00** |
| Total mass | 106.11 kg | **107.80 kg** (237.7 lb), 7.80 kg over the 100 kg target | +1.69 kg |
| Priced parts | $35,626.27 | **$35,716.27** ($33,986.27 stock + $1,730.00 custom) | +$90.00 |
| Buildability | 68.37% (134 / 196), 64.73% of 207 | **68.37% (134 / 196)** | 0 (S08 stays class a) |

Bracket growth for the RS04 is not counted (ESTIMATE, CAD not regenerated).

### 21.4 Companion finding, not applied

Shoulder yaw S09 (RS05, 5.5 / 1.8 N·m) is the main cause of the hand miss. It needs 28.2 N·m peak and 11.2 N·m RMS at 5 kg. RobStride RS03 (60 / 20, 0.88 kg, $225.00) is a full match (2.1 x peak, 1.8 x continuous): +0.689 x 1.06 x 2 = +1.461 kg, +$230.00 (ESTIMATE). With it the total would be 109.27 kg and $35,946.27. RS06 is partial (11.2 RMS against 11 rated). Not applied here: separate decision for Craig.

### 21.5 Not done here

The sim model still carries the RS06 and the 104.58 kg mass; no sim was run with the RS04 mass. The earlier note that the step-width floor made some 93.5 kg knee runs worse was not re-checked here.

**For the fabricator:** RS04 fit and bracket redraw at the shoulder, RS04 thermal duty with the small heat sink, supply, and the real hand-load test with fingers.

## 22. Shoulder yaw S09: RS05 to RobStride RS03 (proposed 2026-12-13; patch for Craig to land, on top of section 21)

Basis: section 21 (roll RS06 to RS04 applied), 107.80 kg and $35,716.27 (ESTIMATE), main 29dc44b. Rules applied: stock first, lighter wins among parts that fully meet the requirement, no partial match, mass target about 100 kg (slightly over approved). Specification only: nothing ordered, nobody contacted, buying and bench tests are for the fabricator.

### 22.1 Sim: what the shoulder yaw needs

Manipulation stand-in (not in the repo; local scripts stage_c_core.py / stage_c_diag.py, driver night-spec run_sims.py): right hand reaches, lifts, carries 0.30 m and places 0 / 2.5 / 5 kg, practice seeds 0-2 only (no held-out set), MuJoCo ESTIMATES. Model m6_pr89_actuators (104.58 kg) with **both swaps and their added masses**: roll RS04 (cap 120 N·m, 200 rpm, +0.799 kg x 1.06 per side) and yaw RS03 (cap 60 N·m, 200 rpm, +0.689 kg x 1.06 per side) at the shoulder_roll body, 107.73 kg (+3.155 kg). The three seeds give identical numbers.

| Run | Hand miss 0 / 2.5 / 5 kg (mm) | Yaw peak (N·m) | Yaw RMS (N·m) | Roll peak (N·m) | Roll RMS (N·m) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Today (RS06 36, RS05 5.5; section 21.1) | 121 / 296 / 393 | capped at 5.5 | n/a | capped at 36 | n/a |
| Caps only, 120 / 60, no added mass (section 21.1) | 22.5 / 36.3 / 49.8 | 9.3 / 18.9 / 28.2 | 5.0 / 8.0 / 11.2 | 43.8 / 49.5 / 55.2 | 20.7 / 23.1 / 25.5 |
| **RS04 roll + RS03 yaw, with the added masses (107.73 kg)** | **22.1 / 35.9 / 49.4** | **9.3 / 19.0 / 28.2** | **5.0 / 8.0 / 11.2** | **44.1 / 49.8 / 55.5** | **20.9 / 23.3 / 25.7** |
| RS04 roll + RS06 yaw (cap 36), with masses (107.19 kg) | 22.2 / 36.0 / 49.5 | 9.3 / 18.9 / 28.2 | 5.0 / 8.0 / 11.2 | 44.1 / 49.7 / 55.4 | 20.9 / 23.2 / 25.7 |

No run fell (worst tilt 1.62 deg), no actuator saturated (0 saturated samples at roll or yaw), elbow peak 85.2 / 85.2 / 88.8 against the X8-90's 90 N·m (unchanged), shoulder pitch peak 20.3 / 33.1 / 54.1 N·m against 320. Running the same model with the controller scaled for 104.58 kg instead of 107.73 kg gives the same numbers, so the mass argument is not a factor.

**Requirement (ESTIMATE):** peak at least 28.2 x 1.25 = 35.25 N·m, continuous at least 11.2 N·m RMS (the 13 s cycle repeated), 54.6 V bus (60 V actuator maximum). The roll pick stands with the added masses: the roll needs 55.5 N·m peak and 25.7 N·m RMS at 5 kg; RS04 120 / 40 gives 2.16 x and 1.56 x (1.36 x on the 220 x 200 mm sink).

### 22.2 Candidates (yaw joint, 1:1)

| Part | Peak / rated N·m | Mass | Price | Body | Supply limit | Result |
| :--- | :--- | ---: | ---: | :--- | :--- | :--- |
| RobStride RS05 (now) | 5.5 / 1.8 | 0.191 kg | $110.00 | Ø41 (manual); OD 46 x 44 in rev B CAD | 15-60 V | fails: 0.20 x the 5 kg peak |
| RobStride RS00 | 14 / 5 | 0.31 kg | $125.00 | OD 57 x 51 (rev B CAD) | 24-60 V | fails: peak 14 < 35.25, rated 5 < 11.2 |
| MyActuator RMD-X6-P36-40-C-N (X6-40) | 40 / 18 | 0.59 kg | $525 (growbotics) to $625 (zennixtek) | 2D drawing, not read | 24-48 V (V2 manual) | fails the bus: 48 V maximum < 54.6 V |
| RobStride RS06 | 36 / 11 | 0.621 kg | $210.00 | Ø62; OD 88 x 49 | 15-60 V | partial: peak 36 >= 35.25, rated 11 < 11.2 RMS (0.98 x) |
| CubeMars AK60-39 V3.0 KV80 | 72 / 24 | 0.75 kg | $448.90 | Ø79 x 67 (store) | driver AK54-4810-2D-A2 18-52 V | fails the bus: 52 V < 54.6 V |
| MyActuator RMD-X8-P18-90-C-N (X8-90) | 90 / 25 | 0.85 kg | $800.00 (ESTIMATE, no USD listing) | Ø105 x 53 | 10-57 V (repo) | partial on supply: 2 seen, 4 already needed (S10, S31), 6 with the yaw |
| **RobStride RS03** | **60 / 20** (20 with a 215 x 220 mm sink) | **0.88 kg** | **$225.00** (artilrobotics.com; roboticscenter.ai $306) | **Ø106.1 x 54.1, front-flange mount only** | **24-60 V (manual); 15-60 V (Mouser)** | **full match: 2.13 x peak (1.70 x with the 1.25 margin), 1.79 x continuous** |
| Damiao DM-J8009-2EC | 40 / 20 | 0.896 kg | $780 (roboticscenter.ai) / $380 (aifitlab) | Ø98 x 61.7 | 24-48 V | fails the bus, and heavier than the RS03 |
| RobStride RS04 | 120 / 40 | 1.42 kg | $255.00 | OD 120 x 56 | 24-60 V | full match, heavier: +0.54 kg over the RS03 |

**Pick: RS03.** It is the lightest part that meets the torque and the 54.6 V bus. The three lighter parts fail: X6-40 and AK60-39 on the bus, RS06 on the continuous rating (11 against 11.2 N·m, partial). The X8-90 is 0.03 kg lighter (0.064 kg for two with fasteners) but only torque-matches: 2 units seen for 6 needed, and it costs $575.00 more per joint. Counts and buildability are unchanged (S09 stays class a, same part and listing as S28 and S32). Sensitivity (buildability script, S09 classed like S10): the X8-90 on S09 would cost 2 more class d positions, 67.35% (132 / 196).

Sources: RobStride RS03 manual (https://raw.githubusercontent.com/RobStride/Product_Information/9dcbce6df00bfe5a887fd6839ec1f64b2a230778/Product%20Literature/CAN2.0/RS03/RS03User%20Manual261013.pdf: 60 N·m peak, 20 N·m rated with 215 x 220 mm heat sink, 24-60 V, 200 rpm, 880 g, outline Ø106.1 x 54.1), RS03 mass and 15-60 V (https://www.mouser.com/datasheet/3/1361/1/100081690.pdf), RS03 price $225.00 (https://artilrobotics.com/producto/robstride-03) and $306 (https://www.roboticscenter.ai/store/product/robstride-03), RS05 manual (https://raw.githubusercontent.com/RobStride/Product_Information/main/Product%20Literature/CAN2.0/RS05/RS05User%20Manual260713.pdf), RS06 manual (https://raw.githubusercontent.com/RobStride/Product_Information/main/Product%20Literature/CAN2.0/RS06/RS06User%20Manual260713.pdf), RS04 manual (section 21 link), X6-40 (https://www.myactuator.com/_files/ugd/cab28a_c3ece44cd47843a3852eb1606061adcc.pdf V2 manual: X6 S2 36:1, 24-48 V, 600 g; catalog https://brushless.a2v.fr/doc/myactuator/catalogue-rmd-x.pdf: 40 / 18 N·m, 590 g, 48 V; price https://robotics.growbotics.ai/suppliers/products/rmd-x6-40-v2 and https://www.zennixtek.com/products/myactuator-rmd-x6-40-brushless-servo-motor), AK60-39 V3.0 (https://www.cubemars.com/product/ak60-39-v3-0-kv80-robotic-actuator.html and https://img.cubemars.com/products/cubemars-product-parameter/AK60-39-V3.0-datasheets.pdf; driver https://www.cubemars.com/data/cms/202610/ak54-4810-2d-a2-driver-installation-instructions.pdf: allowable 18-52 V), X8-90 (section 21 sources), DM-J8009-2EC (https://www.roboticscenter.ai/store/product/damiao-dm-j8009-2ec and https://aifitlab.com/products/damiao-dm-j8009-2ec-servo-motor), RS00 and the rev B body sizes (section 19, cad/frame_6ftL/revB/scripts/gen_parts.py).

### 22.3 Delta (both shoulders)

| | Before (section 21) | After | Delta |
| :--- | ---: | ---: | ---: |
| S09 actuators (2) | 2 x RS05 0.191 kg, $110.00 | 2 x RS03 0.88 kg, $225.00 | +0.689 x 1.06 x 2 = **+1.461 kg**, **+$230.00** |
| Total mass | 107.80 kg | **109.26 kg** (240.9 lb), 9.26 kg over the 100 kg target | +1.46 kg (+3.15 kg with the roll swap, from 106.11 kg) |
| Priced parts | $35,716.27 | **$35,946.27** ($34,216.27 stock + $1,730.00 custom) | +$230.00 (+$320.00 with the roll swap) |
| Buildability | 68.37% (134 / 196), 64.73% of 207 | **68.37% (134 / 196)** | 0 (S09 stays class a) |

Rounding: section 21.4 gives 109.27 kg for both swaps (the sum of the rounded deltas, 106.11 + 1.694 + 1.461 = 109.265); the unrounded sum is 106.11 + 1.69388 + 1.46068 = 109.2646, so **109.26 kg** is used here.

Bracket growth is not counted (ESTIMATE, CAD not regenerated): section 22.4 puts the redraw at about +0.46 kg for the two yaw brackets and about -0.02 kg for the two pitch-to-roll plates.

### 22.4 Fit (rev B CAD constants, no CAD regenerated)

Inputs are the dimension constants in cad/frame_6ftL/revB/scripts/gen_parts.py (BR-SHR-01, BR-SRY-01, DK-SHO-01), the RS03 / RS04 manuals and box / cylinder envelopes; the repo has no placed assembly of the two shoulder brackets, so the envelope part rests on an inferred placement (output hub toward the pitch-roll-yaw point, roll motor behind BR-SHR plate B). Details and numbers: night-spec fit/FIT_CHECK.md.

- **Roll RS04 on BR-SHR plate B (100 x 100 x 8):** the 10 x M4 on PCD 106 sit at radius 53 mm against a plate half-width of 50 mm: the best clocking still breaks out by 4.6 mm; the Ø94 spigot leaves a 3.75 mm ligament to the hole edge. Needs a plate of at least 118.2 mm square (1.5 x hole diameter to the edge): 120 x 120, flange overhang none. Mass about -0.011 kg each (the larger bore removes more than the plate adds).
- **Roll RS04 on BR-SRY plate A (70 x 70):** 9 x M5 on PCD 36 plus 3 x D6 pins fit (14.3 mm to the edge); only the hole pattern changes.
- **Roll RS04 lateral envelope:** the body edge reaches y = 177.0 mm (sim pitch joint at y = 236.985) against the shoulder deck edge at 190 mm (-13.0 mm; the RS06 had +3.0 mm) and 29.2 mm from the girdle protraction RS03 (45.2 mm with the RS06). In the sweep about the pitch axis the RS04 enters the deck at pitch angles 36 to 144 deg (a 4.5 cm3 voxel overlap), which falls inside the joint range at either sign convention; the RS06 never does. If the pitch output face (y = 264.0) is the true roll axis position the margin is +14.0 mm and no hit; the CAD has to say which.
- **Yaw RS03:** it mounts by the front flange only (8 x M4 on PCD 98, spigot Ø70; the rear has no mounting pattern), so the body sits on the proximal side of the plate, 39.5 mm behind it. On the existing plate position (s = 35 mm below the roll-yaw point) it overlaps the roll body, plate A, plate B and the web (11.0, 22.4, 26.8, 12.7 cm3). Clearing the RS04 cylinder needs the yaw plate 104.5 mm below the point (+69.5 mm) with a 110 x 110 x 8 plate and a 70 x 70 x 3 mm box standoff: about +0.23 kg per side (ESTIMATE, +0.46 kg both). The Ø106 yaw body also reaches y = 183.9 mm, 6.1 mm past the deck edge, and the roll sweep of the arm hits the deck at roll angles -68 to +2 deg (-68 to -14 deg with the output-face placement).
- **Yaw output:** the RS03 output (6 x M4 PCD 30.36, Ø70 spigot) has no mating part in rev B (BR-SRY carried the RS05 output only); the upper-arm fitting adapter is part of the redraw.

### 22.5 Not done here

The sim does not model the bracket growth. The earlier note that the step-width floor made some 93.5 kg knee runs worse is covered in the separate wfloor recheck, not here. The CAD is not regenerated; the shoulder pitch in rev B is still the RS03, not the X12-320.

**For the fabricator:** RS03 yaw bracket redraw (front-flange mount, standoff, upper-arm adapter), RS04 plate B redraw (120 x 120), shoulder-deck edge relief at the arm, a placed STEP assembly of the shoulder to confirm the envelope check, RS03 thermal duty (20 N·m is for a 215 x 220 mm heat sink), supply, and the real hand-load test with fingers.

## 23. Mass cut toward 104 kg on the shoulder-swap build (proposed 2026-12-13; patch for Craig to land, on top of sections 21 and 22)

Basis: section 22 (roll RS04 and yaw RS03 applied), 109.26 kg and $35,946.27 (ESTIMATE), main 29dc44b. Craig asked (3:18 AM PT) to cut the mass back toward about 104 kg, because walking robustness drops with weight (heavier builds fail the +3 / +4 / +6 % mass runs first). Rules applied: stock first, lighter wins among full matches, no partial match (a part without a full stock match becomes a custom placeholder sized to the full requirement), leg actuators keep at least 1.25 x over the sim peaks, practice sim sets only. Specification only: nothing ordered, nobody contacted.

### 23.1 Sim data used (ESTIMATE)

19-run practice flat battery (six_foot_shank_taper.battery, held-out sets refused), RETUNE_PR89 setting (RETUNE_OPT + shoulder pitch 120 N·m and elbow 60 N·m walking limits + step_gain 0.721214 + hip roll gain 0.65), models 104.58 kg (m6, PR #89 actuators), 106.11 kg and 109.26 kg (m6 plus the section 22 masses, arm walking limits). Worst run over the strict runs (local runs, not in the repo):

| Joint (part) | Peak N·m | RMS N·m (worst run) | Part peak / rated | Peak margin | Reading |
| :--- | ---: | ---: | :--- | ---: | :--- |
| hip pitch (X15-450) | 386.8 | 125.2 | 450 / 145 | 1.16 x | below 1.25 x already: no cut |
| hip roll (X15-450) | 352.9 (at the cap) | 152.2 at 109.26 kg | 450 / 145 (cap 352.9) | demand unknown | RMS over the 145 N·m rating at 109.26 kg (144.7 at 104.58 kg): no cut |
| knee (Encos EC-A13720) | 358.2 | 111.1 | 400 / 120 | 1.12 x | below 1.25 x already: no cut |
| ankle pitch (X15-450) | 450 (at the cap) | 143.6 | 450 / 145 | demand unknown | no cut |
| ankle roll (RS04, joint side) | 120 (at the cap) | 59.3 | 120 / 40 at the motor via 0.6:1 | demand unknown | no cut |
| hip yaw (RS04) | 59.6 | 27.1 | 120 / 40 | 2.01 x | RS03 rated 20 < 27.1: no lighter full match |
| shoulder pitch (X12-320) | 115.8 (at the 120 walking limit) | 48.2 | 320 / 85 | | see 23.3 |
| girdle protraction (RS03) | 27.7 | 6.6 | 60 / 20 | 2.17 x | **cut: RS06** |
| neck tilt (RS06) | 9.8 | 1.8 | 36 / 11 | 3.67 x | **cut: RS00** |
| wrist flexion (RS00) | 11.0 | 3.2 | 14 / 5 | 1.27 x | no lighter part |
| toes (RS05) | 1.5 | 0.2 | 5.5 / 1.8 | | no lighter stock part on the 54.6 V bus |

### 23.2 Cuts applied (Δkg per robot incl. 6 % fasteners)

| Item | Old part | New part | Δkg | Δ$ | Source | Margin check |
| :--- | :--- | :--- | ---: | ---: | :--- | :--- |
| S52 battery | Molicel P50B 13S6P, 78 cells, 1,404 Wh nominal, 6.65 kg with +20 % overhead | Molicel P50B **13S5P**, 65 cells (5 Ah, 60 A, 71 g, $9.99 each), 1,170 Wh nominal, 5.54 kg with the same overhead | -1.174 | -$129.87 | https://www.progressiverc.com/products/molicel-p50b-5000mah-21700-li-ion-battery | 5 x 60 A = 300 A cell limit against the 150 A main fuse; about 57 min walking at the 1,051 W ESTIMATE (was 68 min, 85 % usable); 13S unchanged, BMS unchanged |
| S32 girdle protraction (2) | RobStride RS03, 60 / 20 N·m, 0.88 kg, $225.00 | **RobStride RS06**, 36 / 11 N·m, 480 rpm, 15-60 V, 0.621 kg, $210.00 | -0.549 | -$30.00 | https://raw.githubusercontent.com/RobStride/Product_Information/main/Product%20Literature/CAN2.0/RS06/RS06User%20Manual260713.pdf | requirement from the sim load (as S20 / S24, Craig 7:55 PM PT): 27.7 x 1.25 = 34.6 N·m peak, 6.6 N·m continuous; RS06 1.04 x / 1.67 x (1.30 x on the raw peak) |
| S23 neck tilt (1) | RobStride RS06, 36 / 11 N·m, 0.621 kg, $210.00 | **RobStride RS00**, 14 / 5 N·m, 315 rpm, 24-60 V, 0.31 kg, $125.00 | -0.330 | -$85.00 | https://raw.githubusercontent.com/RobStride/Product_Information/main/Product%20Literature/CAN2.0/RS00/RS00User%20Manual260713.pdf, https://openelab.io/products/robstride00-qdd-14n-m-integrated-joint-motor-module | sim load 9.8 x 1.25 = 12.3 N·m peak, 1.8 N·m continuous, 23.7 rpm; RS00 1.14 x / 2.8 x / 13 x |
| Shoulder brackets | RS06 / RS05 brackets | redrawn BR-SHR plate B (120 x 120 x 8) and BR-SRY (110 x 110 x 8 with standoff) for the RS04 and RS03 (fit check) | +0.430 | unpriced | fit check, sections 21.2 and 22.4 | now counted |
| **Total** | | | **-1.623** | **-$244.87** | | |

**Result: 109.26 + 0.43 - 2.053 = 107.64 kg (237.3 lb) (ESTIMATE)**, 7.64 kg over the 100 kg target and 3.64 kg above the 104 kg aim. Priced parts **$35,701.40** ($33,971.40 stock + $1,730.00 custom), -$244.87. Buildability unchanged at 68.37% (134 / 196), 64.73% of 207 (S23, S32 and S52 keep their classes).

### 23.3 Checked and not cut

- **Leg actuators:** hip pitch (1.16 x) and knee (1.12 x) are already below 1.25 x over the sim peaks; hip roll, ankle pitch and ankle roll run at their caps. None can be downsized, and hip roll RMS exceeds its 145 N·m rating at 109.26 kg.
- **S07 shoulder pitch X12-320 (2.37 kg):** the only lighter candidate with at least the 48.2 N·m RMS rating, MyActuator RMD-X10-P20-200-E (170 / 60 N·m, 1.64 kg, $899.00 at https://myactuator.us/products/rmd-x-series/rmd-x10-p20-200-e; input 48 V rated, 20-55 V published at https://flowntro.com/robots/rmd-x10-p20-200-e), fails the 54.6 V bus with regen margin (55 V maximum). It would have been -1.548 kg. RS04 (40 rated) and AK80-64 (52 V driver) fail as before.
- **S29 torso pitch X12-320:** need 98.9 / 60.0 N·m at the 100 kg basis (62.4 at 104 kg); the X10-P20-200-E (60 rated, 55 V) fails.
- **S66 reserve bank (4 x Maxwell BMOD0058, 2.52 kg, 10.6 kJ against 1.5 kJ):** the largest oversize in the budget. A 16 V 20 F balanced module class (for example KAMCAP MK-16V-P20FDSB, 20 F, 16 V, 20 A rated, 98 x 53 x 62 mm, https://www.mantech.co.za/Datasheets/Products/mk-16v-p20fdsb%20.pdf) would give about 3.6 kJ in the 54.6 to 39 V window at 4 in series, but no module mass is published and the repo states no lowering power or current, so it is not a full match. Not changed; sizing the lowering power is the next step (estimated -1 to -1.5 kg, not counted).
- **Frame tubes and longerons:** torso longerons and thigh tubes are deflection-limited (5.82 of 6.0 mm and 3.86 of 4.48 mm), so no thinner stock wall is defensible without a flex model.
- **Skin 2 mm Dragon Skin 10 (about 4.45 kg):** 1.5 mm would save about 1.18 kg with fasteners, but skin thickness is a design choice (impact and feel), not a part pick; not applied.
- **Battery 13S4P:** -2.35 kg, about 45 min walking; not applied (runtime is Craig's call).

### 23.4 Sim model

Built from the 109.26 kg model with the masses placed where the parts sit (battery at the rear pod point in the pelvis, neck tilt at the neck axis, protraction split between the girdle elevation and protraction links, brackets on the shoulder roll links) and the new caps (neck tilt 14 N·m, protraction 36 N·m): **107.64 kg** (local, not in the repo). Practice 19-run battery on this model with RETUNE_PR89 and the arm walking limits (local run, ESTIMATE): **17/19 strict** (fails knee_x1.01 and mass_+3pct; mass_+4pct and mass_+6pct pass), median speed 0.695 m/s, against 16/19 for the same setting at 109.26 kg. On the new parts: neck tilt peak 9.9 N·m (14 N·m cap, not reached), protraction peak 28.5 N·m and RMS 7.06 N·m worst run (x 1.25 = 35.6 N·m, inside the RS06's 36 / 11). Hip roll RMS worst run 157.5 N·m, over the X15-450's 145 N·m rating. Feet still cross on 14 of 19 runs (leg gap down to -52.2 mm).

**For the fabricator:** RS06 protraction and RS00 neck tilt mounting and CAN addressing; 13S5P pack build; reserve bank lowering-power sizing; bracket redraws.

---

## 24. T-800 whole-body reproportioning (2026-12-30, ESTIMATE)

**Craig ruling (2026-12-30, 6:04–6:18 AM PT, voice):** match every body segment of the full-size Unit-1 design to the T-800 rig (`sim/robo_rampage_locomotion/assets/t800/human_t800.xml`, standing height 1.852 m) scaled by height (`K = 1.8385 / 1.852 = 0.992711`), in length, width, and depth.

**Origin of the prior proportions:** the Dec 12 six-foot model uniformly scaled the desktop 584 mm L model by `1830 / 584 = 3.13356`, inflating its equal 143 mm thigh/shank/upper-arm bars to 448.1 mm, its 3-servo forearm to 505.3 mm, its hand to 354.4 mm, and its 0.191 H hip width to 349.5 mm.

**Generator:** `sim/mujoco/reproportion_t800.py` updates `sim/mujoco/models/six_foot_L_scenarioC/clrfull_L/unit1_L.xml` and its meta JSON, from which `sim/mujoco/fullsize_parametric.py`, the 13 Step 6 walking models (`sim/mujoco/step6_10764_retune/models/`), and the 13 Step 5 kick models (`sim/mujoco/step5_10764_retune/models/`) are regenerated.

**Mass delta on the 98.74 kg Scenario C reference (all ESTIMATES; fixed catalog actuators, end fittings, battery, and electronics held constant while CF tubes, PETG shell, Dragon Skin 10 skin, and fasteners scale with segment geometry):**

| Segment | Old mass (kg) | New mass (kg, ESTIMATE) | Delta (kg) | Geometry driver |
| :--- | ---: | ---: | ---: | :--- |
| Pelvis / torso | 36.8325 | 36.2085 | -0.6240 | Hip width 349.5 -> 206.5 mm, torso box 285 x 350 x 527 -> 220 x 338 x 571 mm |
| Upper arm (x2) | 4.1960 | 3.6966 | -0.4994 | Length 448.1 -> 317.7 mm (0.709x), cross-section 90 x 126 -> 70 x 75 mm |
| Forearm (x2) | 3.3550 | 2.6558 | -0.6992 | Length 505.3 -> 268.0 mm (0.530x), cross-section 90 x 126 -> 65 x 76 mm |
| Hand (x2) | 3.2800 | 2.5220 | -0.7580 | 41 x 208 x 354 -> 44 x 119 x 156 mm (0.440x length, 0.571x width) |
| Thigh (x2) | 10.6216 | 10.6110 | -0.0106 | Length 448.1 -> 446.7 mm (0.997x), cross-section 90 x 157 -> 114 x 128 mm |
| Shank / shin (x2) | 13.7490 | 13.5092 | -0.2398 | Length 448.1 -> 416.9 mm (0.930x), cross-section 90 x 126 -> 125 x 88 mm |
| Foot + toes (x2) | 3.5210 | 3.2372 | -0.2838 | Rear-foot box 221 x 196 x 93 -> 226 x 123 x 70 mm; toes matched to T-800 |
| Head | 1.8426 | 1.9150 | +0.0724 | 201 x 157 x 255 -> 220 x 178 x 240 mm |
| **Total Scenario C ref** | **98.7386** | **95.6963** | **-3.0423** | **-3.08% (ESTIMATE); Step 5/6 107.64 kg basis remains anchored to FS-L-male = 107.64 kg** |

Note: CAD/fab packages (`cad/frame_6ftL/revB/`, `cad/fab_package_fullsize/`) still reflect the pre-reproportioning 448.1 mm tube schedule and require a CAD rebuild pass.

**Retune status on the T-800 body (Dec 30, 2026, practice seeds, MuJoCo simulation ESTIMATES):** opt-in `RETUNE_T800_V2` on `FS-L-male` (107.64 kg): stand 20/20 strict, flat walk 20/20 strict (median 0.6600 m/s), practice backward push 23/40 strict; an alternative setting (`wfloor=0.60`, default `swing_id=0.50`) gets 30/40 strict on push with flat walk 19/20, and a follow-up is in progress. Opt-in `STEP9_T800_V2`: all 6 tiers 20/20 strict (120/120); run median 0.98 m/s, peak 1.84 m/s; sprint median 0.95 m/s, peak 1.72 m/s. V1 scored flat walk 18/20 and push 26/40 strict. `RETUNE_V3` stays the default. Still TODO: the other 12 full-size body targets, the Step 8 outfits and kung fu.

## 25. T-800 CAD and fab package rebuild (2026-12-30, ESTIMATE)

The CAD and fab packages named in the note of section 24 were rebuilt on the T-800 proportions (local branch, nothing pushed).

| Item | Before (Dec 12 proportions) | After (T-800, ESTIMATE) |
| :--- | ---: | ---: |
| Six-foot L thigh tube cut length, incl. sockets | 410.1 mm | 413.3 mm |
| Six-foot L shank tube cut length, incl. sockets | 155.0 mm | 155.0 mm (shortening taken in the taper box and ankle yoke) |
| Six-foot L upper arm tube cut length, incl. sockets | 403.5 mm | 277.7 mm |
| Six-foot L forearm tube cut length, incl. sockets | 465.1 mm | 233.0 mm |
| Six-foot L torso longeron cut length, incl. sockets | 529.6 mm | 573.4 mm |
| rev B frame parts, as modelled | 19.465 kg | 18.657 kg |
| rev B frame parts, after P1 pocketing | 15.637 kg | 14.980 kg |
| Scenario C reference body | 98.7386 kg | 95.6963 kg (unchanged by this rebuild) |

The Step 5/6 basis stays anchored at FS-L-male = 107.64 kg. The Step 3 FS-L-male parametric sim mass on the T-800 proportions is 93.42 kg (ESTIMATE). Frame part masses are from the regenerated STEP volumes (7075-T651 at 2.81 g/cm3, 6061-T6 at 2.70 g/cm3).
