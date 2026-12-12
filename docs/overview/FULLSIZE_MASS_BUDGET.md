# FULLSIZE_MASS_BUDGET.md — six-foot L (1830 mm) bottom-up mass budget, light frame

Date: 2026-12-12, about 6:20 AM PT. Craig's target (5:52 AM PT): **80-100 kg total** with a hollow aluminium and carbon-tube frame. Rules in force: stock-first (5:46), and any part not yet slotted in is carried as an ideal custom part sized to its requirement (5:57). Config B ($18,010, locked 5:31) is **unchanged**; it is the baseline here and is reported only. Every number not read from a datasheet is an ESTIMATE. Practice sim sets only; no held-out set was used.

**Adopted (2026-12-12, 6:42 AM PT):** the three recommended picks in section 6 are applied under Craig's standing rule (he always takes the recommended option; auto-pick go-ahead 5:58 AM PT): (1) **B-lite** is the six-foot L design, 97.15 kg (ESTIMATE); config B stays recorded as the 628.5 kg baseline and is not edited. (2) Battery **13S8P** (104 Molicel P42A cells, 1,572 Wh nominal, 8.74 kg with overhead). (3) Skin **2 mm**. Slot map updated: `docs/mechanical/SLOT_MAP_6FT_L.md`. B-lite actuator cost (priced parts): $16,360 for the ten config-B joint groups; $18,455 including toes, forearm roll, wrists, head yaw and neck; $21,593.66 for all actuators and servos (plus waist, fingers, eyes, jaw). Unpriced: ankle transmissions, hand and jaw linkages, frame stock. Sim: B-lite still walks 0/19 with the unchanged controller (section 4).

**Update (2026-12-12, 7:40 AM PT): all 193 slots filled.** With every open slot picked (recommended, stock first) the budget is **112.42 kg (ESTIMATE), 12.42 kg over the 100 kg ceiling**; section 8. The sim at 112.42 kg: 5/5 verify checks pass, stand 19/19, flat 0/19, push 0/72 with the unchanged controller (same as B-lite at 97.15 kg); with the PR #51 re-tuned controller (RETUNE_BLITE) flat is 6/19, against 13/19 at 97.15 kg. Priced parts list: $31,784.67 ($29,344.67 stock list + $2,440.00 custom ESTIMATE), `docs/mechanical/SLOT_MAP_6FT_L.md` section 8.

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


Scratch scripts and raw results (not in the repo) are in the box folder `/workspace/unit1_massbudget/`. Slot-fill scratch: `/workspace/slotfill88/sim/`.
