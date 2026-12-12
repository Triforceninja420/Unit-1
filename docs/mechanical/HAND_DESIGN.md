# HAND_DESIGN.md — Unit-1 hands: grip force, fingers and DOF, tendon vs direct drive, mass and arm inertia (design study)

Written 2026-12-11, about 4:15 PM PT, by Jade for Craig's brief of 3:57 PM PT ("Design the hands for Unit One ..."). **Status: paper design and catalog screen. Nothing is built, measured or ordered.** **Craig approved all eight picks in section 11 on 2026-12-11 at 4:30 PM PT (1c, 2a, 3a, 4a, 5a, 6b, 7a, 8a). The recommended design is now the hand baseline.** Every robot number is an ESTIMATE from `bom/hands.py` (generated block in section 12) unless a source is named. Catalog numbers are typed from the datasheet pages listed in section 13.

**How this page relates to the other hand pages.** `docs/mechanical/HANDS.md` is the firmware module for the hand as drawn (grips, torque caps, contact rule). `docs/articulation/HANDS_WRISTS.md` and `docs/articulation/CHEST_AND_ARMS.md` hold the approved full-articulation hand: opposition, key pinch, splay, pad sensors, a bus per hand, the coupled DIP at S, HD-S and M, and the 1.5:1 wrist stage at HD-M, L and HD. This page adds grip force, the actuator approach, mass and inertia, task requirements, safety caps and a staged roadmap. It changes none of those approved items. The brief named the file `docs/mechanical/HANDS.md`, which already exists as the firmware doc, so this study is a new file (Jade's call for Craig's review).

## 1. Summary

- **Configuration (unchanged, Craig's earlier picks):** five digits per hand. Each long finger has MCP flexion, MCP splay, PIP and DIP. The thumb has CMC flexion, CMC opposition (the axis normal to the palm), MCP and IP. That is 20 DOF per hand at HD-M, L and HD. At S, HD-S and M the DIP is coupled to the PIP at 0.9 and one fan servo per arm drives all four splays, so 13 actuators per hand.
- **Actuator approach (baseline, picks 2a, 3a, 4a): tendon drive with every actuator in the chest pack, as today.** Nothing that drives a finger rides in the arm except printed parts, lines and sheaths. Each long finger's swinging mass is 18–38 g. Two changes for force:
  - (a) a 3 mm spool and a larger MCP pulley (4.0 s mm) and PIP pulley (3.5 s mm), in place of the 5 mm spool on the 2.4–3.0 mm channel offsets;
  - (b) a stronger "power flexor" actuator class on each long finger's MCP. The STS3215 class meets the requirement; picking the part is for the fabricator.
- **Grip force with the baseline, at every size:**
  - **41–57 N** power grip at the actuators' continuous rating;
  - **78 N** as a short squeeze, capped there by the stock 13 RW MCP pin;
  - stall would reach 169–237 N, but the pin cannot take it.
  - Against the targets: the knife grip (42.8 N) is met at the continuous rating (just under, at the lowest sheath efficiency). The robot-mass-scaled human grip (S 100 to HD 123 N, men) is met only by about two thirds, as a short squeeze. Today's hand makes 5.5–9.7 N.
  - **Realistic torque budget (Craig approved 5:49 PM PT, 2026-12-11; `docs/optimization/TORQUE_BUDGET_REALISTIC_2026-12-11.md`):** with the sheath capstan, palm channel, MCP pin friction, extensor preload and the STS3215 derated in the chest pack, the continuous grip is **19–34 N** net (was 41–57 N), below the 42.8 N knife need. **Craig approved (pick 4): the knife grip is a short-duty squeeze**, which the 78 N squeeze meets at every size; the continuous target stays at 19–34 N. **Craig approved (pick 5): a tendon stretch limit of 5 mm or less** at the 131 N continuous line tension (line stiffness EA 14.6–17.9 kN; the generic braided line stretches 7–18 mm).
- **Tendon vs direct drive: tendon.** The in-hand direct-drive build is light per finger (24–38 g, all in the arm), but:
  - It puts 85–100 g more at each wrist. That raises arm inertia about the shoulder by 19–34 % and drops the wrist payload to 0 g at L and HD.
  - Its MCP motor fits the palm only at HD-M, L and HD, and its DIP motor fits no size.
  - Its MCP gearmotor has no encoder and a 986:1 spur train, so it cannot be backdriven and its current cannot be read as torque.
- **Sub-100 g fingers: yes for the mass that swings, at every grip tendon drive can make here.** The swinging mass per finger is 18–38 g. Counting the chest actuators too, a finger is 98–101 g at S and HD-S and 104–153 g at M and up.
- **Human-comparable grip:** the robot-mass-scaled value is reachable as a short squeeze (up to the 78 N pin limit). The literal 538 N is not reachable at this scale:
  - It is 2.8–3.5 × the robot's own weight.
  - It would need 857 N in each finger's line and 1714 N on a pin that yields at about 500 N.
- **What binds the tasks is not the fingers:**
  - the **wrist** payload (57–135 g with the baseline) limits the knife and the laundry;
  - the **elbow** limits how hard the robot can cut (3.9–8.1 N rated push at the hand);
  - the **robot's own grip on the floor** limits the leash (it slides at 77–95 N).

## 2. Scale first

Unit-1 is 449–584 mm tall and weighs 15.7–19.3 kg (complete high end, `bom/articulation.py` SNAP). The hand is 87–113 mm long, 51–66 mm wide and 10–13 mm deep (`cad/palm.scad`, `cad/finger_joint.scad` × s). A long finger is 51–66 mm long, in three phalanges of 24 / 15 / 12 mm × s. Human references (sourced, section 13):

| Quantity | Human value | Source |
| :--- | :--- | :--- |
| Power grip, ages 20–29, right hand | men 538 N, women 322 N | Mathiowetz et al. 1985 (`bom/human_reference_values.py`) |
| Tip pinch / key (lateral) pinch / palmar pinch | men 81 / 117 / 117 N; women 51 / 79 / 78 N | same |
| Hand mass | 0.006 × body mass = 505 g at the repo's 84.1 kg adult; measured 408 g mean, 296–542 g (23 adults) | Dempster via Winter Table 4.1; Tsakonas et al. 2026, Table 1 |
| One finger's mass | **not found in a source this pass.** ESTIMATE 27 g for an index finger as a 9 mm-radius, 90 mm cylinder at the hand density 1.16 g/cm³ (dimensions assumed) | method of Tsakonas et al. eq. 1; density from Dempster |
| Peak finger joint speed in a fast grip | long-finger DIP 1110, PIP 1394, MCP 1260 deg/s; thumb IP 738, MCP 375 deg/s | Li et al. 2023 (`bom/human_reference_values.py`) |
| Grasp closing time | 480–654 ms | PMC2093960 (`docs/mechanical/HANDS.md` section 5) |

The literal human power grip is 2.8 (HD) to 3.5 (S) × the robot's weight (154–189 N). The repo's force rule scales human force by robot mass / 84.1 kg. That gives S 100 to HD 123 N for men and S 60 to HD 74 N for women (Table 1).

## 3. Requirements per task

Force needs are ESTIMATES built from the sourced loads with a silicone-pad friction coefficient μ = 0.5 (not sourced; bench), a safety factor of 2, and a two-sided friction grip: need = 2 × load / (2 μ).

| Task | Grip types | Load (source) | Force needed (Table 1) | DOF and speed | What binds first |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Folding laundry | tip and key pinch on a corner or edge; lateral pinch to slide; open-hand smoothing | one garment, 0.25 kg, half its weight lifted at a corner (ESTIMATE, unsourced) | pinch 2.5 N | opposition and key pinch (approved); splay to spread the hand; no fast motion | **wrist payload**: 125 g lifted against 57–135 g allowed (only S and HD-M near it; lighter items or table-supported sliding elsewhere) |
| Gripping a leash | hook (PIP and DIP flexed, loop on the middle phalanges), power grip on a handle | median dog walk: at least 28 lbf (125 N) peak; a quarter of walks at least 45 lbf (200 N) (Peebles et al. 2026) | hold to the release load, 38–47 N (9.6–11.8 N per finger) | hook needs PIP and DIP; MCP for a closed fist | **the robot itself**: at μ 0.5 it slides at 77–95 N and tips at 107–127 N, below the median dog pull |
| Holding a knife for cooking | power grip on the handle; index-on-spine precision grip | peak cutting force, cucumber 11.6–21.4 N, aubergine 79–285 N (Singh et al. 2016, test machine at 20–40 mm/min) | power grip 42.8 N (cucumber high end) | power grip plus wrist flex and deviation for the stroke; slow | **elbow**: 3.9–8.1 N rated push at the hand (STS3250 class, own forearm subtracted); 24–31 N at stall; the knife's mass must fit the wrist payload |
| Hair combing (2040) | power grip on the comb; wrist and forearm roll for the stroke | dry combing 12–13 gf per 4.75 g tress; wet 88–95 gf per 2.75 g tress (Newman et al. 1973) | comb grip 2.0 N at the 1.0 N pull cap | slow, force-controlled stroke; the wrist does the motion | **force control and head safety** (section 10), not force |

## 4. Fingers, DOF and the wrist interface

| | S, HD-S, M | HD-M, L, HD | Basis |
| :--- | :--- | :--- | :--- |
| Digits | 5 (thumb + 4) | 5 | `docs/overview/SCALE.md` |
| Long finger DOF | 4 motions: MCP flexion, MCP splay (fan), PIP, DIP coupled to PIP at 0.9 → 2 actuators + ¼ of the fan servo | 4: MCP flexion, MCP splay, PIP, DIP → 4 actuators | Craig picks 7 and 11, 2026-12-10 |
| Thumb DOF | 4: CMC flexion, CMC opposition (0–70°, axis normal to the palm), MCP, IP | 4 | `docs/mechanical/HANDS.md` section 10 |
| Actuators per hand | 13 | 20 | `docs/articulation/CHEST_AND_ARMS.md` |
| Hand mass today (full-body hand layer, splay, sensors) | 137 / 174 / 199 g | 246 / 277 / 288 g | `bom/articulation.py` hands() |

**Why not fewer fingers or DOF.** A three-finger hand drops the ring and little fingers. Those carry part of the power grip on a knife or leash handle, and the splay that spreads a hand across a garment. Removing them saves only printed grams, because the actuators sit in the chest. No change is recommended.

**Wrist interface.**
- Three DOF: forearm roll and wrist flex in the forearm, deviation at the wrist. The ranges are flex 80 / ext 70, radial 20 / ulnar 30, and pronation and supination 80 (`docs/mechanical/JOINT_STOPS.md`).
- The palm's flat wrist face holds the sheath seats. With splay and opposition that is 40 lines per hand at HD-M, L and HD, plus the hand node's three wires (6 V, ground, bus) (`docs/articulation/HANDS_WRISTS.md` section 7).
- The wrist-flex STS3032 is the binding mass limit of the hand. Holding the hand level uses 40 % (S) to 76 % (HD, with the 1.5:1 stage) of its rating, so every gram added to the hand costs about ⅔ g of payload.

## 5. Tendon vs direct drive

Per long finger unless stated. The direct-drive column uses the smallest catalog motors found that could fit a 12 s mm finger: the Pololu #3070 at the MCP in the palm, and the Pololu #2358 in the phalanges and for splay. A Dynamixel XL330 (20.0 × 34.0 × 26.0 mm) fits the palm at no size. The LEAP Hand puts 16 XC330-class motors at its joints and weighs 595 g for four fingers. It is a direct-drive reference at a far larger scale than Unit-1's hand.

| Row | Tendon, actuators in the chest pack (baseline, picks 3a + 4a: T1 geometry + T2 power flexor) | Direct drive in the hand (D1 MCP + D2 phalanx) |
| :--- | :--- | :--- |
| Distal mass per finger | finger (distal of the MCP) 10.6–20.3 g; swings with the arm 18–38 g; the actuators sit in the chest and do not swing | finger 12–24 g; swings 24–38 g; plus the thumb motors: +85 g (13-actuator hand) to +100 g (20-actuator hand) at the wrist |
| Grip force, per hand | continuous 41–57 N; short squeeze to the pin limit 78 N; stall would be 169–237 N (pin-limited) | 3070: 26–34 N at its maximum-efficiency point (2.2 kg·cm), 130–169 N at the extrapolated 11 kg·cm stall ("stalls could damage the motor or gearbox", Pololu) |
| Backdrivability / compliance | the servo gear train is not backdrivable, but the line, sheath and silicone pad add series compliance; the torque cap (register 0x30) sets the force a joint yields at | 986:1 spur train: not backdrivable, no series compliance; force is limited only by current or stall |
| Bandwidth and speed | MCP power flexor no-load 145–189 deg/s (90° in 0.48–0.62 s); PIP and DIP on the STS3032 with a 3 mm spool 439–571 deg/s; sheath friction and stretch add lag and hysteresis (not measured, TBD) | 3070 33 rpm = 198 deg/s at the MCP; 2358 500 rpm = 3000 deg/s with 1.7–2.2 N stall per finger; no line lag |
| Sensing | position, load (duty), temperature; the STS3215 reports current; STS3032 current is unverified (B20); MEMS-barometer pads in the five fingertips and the palm heel (approved, pick 5); fingertip force through the sheath is not observable, so the pads are the primary force signal | #3070 and #2358 have no encoder and no feedback; each needs an encoder and a current-sensing driver (parts TBD, ESTIMATE 1.0 g each) |
| Wear and maintenance | lines creep and sheaths wear (re-tension and recalibrate, B19); lines are replaceable without opening the finger | brushed motors (the 3070 has carbon brushes), plastic planetary on the 2358; a failed motor means opening the finger |
| Packaging | chest-pack volume: each STS3215-class power flexor is 39.1 cm³ against 8.0 cm³, +249 cm³ per robot (flag HN1; the chest pack is already the E61 re-check); 40 lines across the wrist | the 3070 needs palm depth ≥ 12 mm (S × 1.20): fits HD-M, L, HD only; the 2358 (19 mm long) does not fit any middle phalanx (needs scale 1.40); wires cross every joint |
| Cost (catalog, per hand, actuators only) | 20-actuator hand: today 19 × STS3032 ($36.99) + 1 × STS3215 ($26.99) = $729.80; baseline 15 × STS3032 + 5 × STS3215 = $689.80. 13-actuator hand: $470.87 → $430.87 (`docs/parts/BOM.md`) | 6 × #3070 ($37.95) + 14 × #2358 ($19.95) = $507.00 per 20-actuator hand, plus encoders and drivers (TBD) |

Realistic numbers (`docs/optimization/TORQUE_BUDGET_REALISTIC_2026-12-11.md`, Craig approved picks 4 and 5 at 5:49 PM PT, 2026-12-11): the tendon continuous grip is 19–34 N net with the tendon losses and the chest-pack derating; the knife grip is scored as a short-duty squeeze (78 N, pin-capped, holds at every size); the tendon stretch limit is 5 mm or less at 131 N line tension.

**Verdict.** Tendon drive with the actuators in the chest follows the ankle logic of `docs/mechanical/PARALLEL_ANKLE_RSU.md`: keep the mass close to the body, where it does not swing. It also gives the most force per hand at this scale and sizes the joint force with a torque cap. Direct drive loses on every row that matters here: wrist payload, arm inertia, fit at the three smaller sizes, sensing and compliance.

## 6. Mass per finger and the sub-100 g question

Table 4 in section 12. "Finger" is the printed finger distal of the MCP, plus its skin and pad sensor. "Swings" adds everything that moves with the arm for that finger (the sheaths). "Total" adds its share of the chest-pack actuators.

- **Swinging mass, baseline: 18.3 (S) to 38.1 g (L, HD)**, against Craig's 100 g. It meets the target at every size and at every grip the tendon can make, because a stronger actuator in the chest adds no swinging mass.
- **Total with the chest actuators, baseline:** 98.3 g at S and 100.9 g at HD-S (at the line). M is 103.7 g. HD-M, L and HD are 149–153 g, because each finger there has four actuators (MCP, PIP, DIP, splay).
- **Direct drive:** 24–38 g per finger, all of which swings, plus the thumb motors at the hand.
- **At what grip:**
  - Tendon: 10.3–14.4 N per finger continuous, 19.6 N per finger as a short squeeze (the pin limit).
  - Direct drive: 6.5–8.5 N per finger at the 3070's maximum-efficiency point.
  - The literal human grip (134.5 N per finger) is out of reach for both (section 1).

## 7. Per-size scaling

The finger forces in Table 2 are the same at every size, because the tendon moment arm and the finger lever both grow with s. The targets grow with robot mass (Table 1), so the gap widens from S to HD:
- the recommended continuous grip is 41–57 % of the mass-scaled human grip at S, and 33–47 % at HD;
- the pin-limited short squeeze is 78 % at S and 63 % at HD.

Speed falls with s: the MCP power flexor reaches 189 deg/s at S and 145 deg/s at L and HD. The wrist payload does not follow s (139, 98, 68, 104, 67, 60 g today), because the 1.5:1 wrist stage sits only at HD-M, L and HD.

## 8. Arm inertia and gait impact

Table 6 in section 12. One arm about the shoulder pitch axis: the upper arm, the forearm (the long forearm of 2026-12-10), the two wrist bodies and the hand. The swing amplitude and frequency come from the standing arm-swing sim in `docs/mechanical/ARM_WRIST.md` section 5 (32.7–35.6° peak-to-peak, 135–144 deg/s peak, about 8.0–8.4 rad/s). All ESTIMATES.

- **Every gram at the hand adds 90.5 (S) to 134.7 g·cm² (HD)** to the arm's inertia about the shoulder (the hand centre sits 300–366 mm out). It also adds 2.9–3.6 mN·m of static torque with the arm held out (g × r).
- **Today:** arm inertia 229–699 kg·cm². The peak inertial torque of the swing is 0.45–1.44 N·m, and gravity on the arm at the end of the swing is 0.27–0.75 N·m. Holding the arm horizontal takes 0.97–2.46 N·m (MX-64AT shoulder pitch: 1.14 N·m rated, 5.72 N·m stall).
- **Baseline tendon hand:** +5 g at the hand (larger pulleys). Inertia +0.2 % or less, and 3–4 g of wrist payload lost.
- **Direct drive:** +85–100 g at the hand. Arm inertia +19 % (HD) to +34 % (S). The swing's peak inertial torque rises by 0.15–0.28 N·m and the horizontal hold by 0.25–0.36 N·m. The wrist payload falls to 82 / 41 / 11 / 37 / 0 / 0 g.
- **Gait:** the arms swing against the legs' yaw. A heavier hand raises the shoulder torque the swing needs, and the yaw reaction it puts into the torso, in step with the inertia. The walk sims (`docs/sim/WALK_MODE_PASS8.md`) do not model the hand separately, so the direct-drive effect on walking is not simulated (TBD). The tendon recommendation leaves the sim's arm unchanged.

## 9. Recommendation and staged roadmap

**Baseline (Craig's picks of 2026-12-11 4:30 PM PT, section 11):**
- tendon drive, actuators in the chest pack;
- 3 mm spools, a 4.0 s mm MCP pulley and a 3.5 s mm PIP pulley;
- one power-flexor actuator per long finger at the MCP, meeting about 0.39 N·m continuous and 1.6 N·m stall at 6 V (the STS3215 class meets it), with a torque cap of 0.536 N·m that holds the MCP pin at half its yield;
- the STS3032 elsewhere, as approved;
- the approved thumb opposition on the STS3215 with a 10 mm drum (key pinch 6.7–12.2 N rated, `docs/articulation/HANDS_WRISTS.md`);
- grip targets set by the tasks (Table 1), with the mass-scaled human grip as the short-squeeze goal.

| Stage | Year (Craig's roadmap) | Hand capability | What it needs |
| :--- | :--- | :--- | :--- |
| 1. Basic grip | 2030 (walking) | power grip 41–57 N continuous; hook to the leash release load; key pinch; light laundry within the wrist payload; soft foods with a light knife | the baseline geometry and power flexors; the torque caps of section 10; pad sensors as the contact signal |
| 2. Dexterous | 2035 (full articulation; small sizes 2032) | all 20 DOF at HD-M, L and HD and the 13-actuator hand at S, HD-S and M; regrasp, folding with both hands, spreading a garment | pad force in the grip loop; flexor current feedback; sheath friction mapped per pose (B19, B4) |
| 3. Hair combing | 2040 | slow, force-limited comb strokes on a person's head | a measured comb force (a load sensor in the comb handle or at the wrist: TBD), the caps of section 10, and a head-region speed limit; tendon hysteresis means joint-side estimates alone are not enough |

## 10. Safety (engineering limits only)

**Leash: dog-yank loads.**
- The hand cannot hold the published walk loads. Half the measured walks peak at 125 N or more, and a quarter at 200 N or more (Peebles et al. 2026). The robot slides at 77–95 N and tips at 107–127 N (Table 1).
- So the hook grip must let go first. The design holds to half the slide load (38–47 N) and opens above it.
- The release is set by the PIP and DIP torque caps (register 0x30, already written for every hand servo), so it acts in the servo, not in the 30 ms feedback loop. The STS3032 at the PIP holds 19–27 N per finger at stall, so the cap sits at about 35–60 % of stall, depending on the sheath efficiency (Table 3).
- The leash is never looped around the wrist or hand, so a pull cannot trap the hand.
- After a release the robot stops and stands (pass 8 stabilizer).
- Dogs whose pulls stay under the release load: bench with a leash tension meter (for the fabricator).

**Knife: slip and drop.**
- Failure modes:
  - the handle rotates or pulls out of the grip during a stroke;
  - the knife drops after a sensor or servo fault;
  - the arm pushes harder than the grip holds.
- The limits:
  - the grip holds at least 42.8 N (2 × the cucumber peak);
  - the arm push is capped below the grip's hold (the elbow gives 3.9–8.1 N rated);
  - the knife's mass is within the wrist payload.
- On a slip (pad pressure drop or joint lag): stop the arm and keep the grip.
- On a drop: never try to catch the knife. Freeze, withdraw both hands upward and away, and let it fall.
- Cutting only on a board, with the edge pointed away from the other hand and the body. The robot never walks with a knife.
- Because the grip and the arm are both near their limits on harder foods (aubergine 79–285 N), the scope is soft foods (pick 8).

**Comb: a gentle cap near a person's head (2040).** ISO/TS 15066:2016 Table A.2 sets these pain-threshold limits:
- middle of forehead 130 N/cm² and 130 N quasi-static;
- temple 110 N/cm²;
- face 110 N/cm² and 65 N;
- no transient-contact allowance for the skull or face ("N/A").

The design caps sit far below them (Jade's call for Craig's review, pick 7):

| Cap | Value | Basis |
| :--- | ---: | :--- |
| Comb normal force on the head | 5 N | 3.8 % of the 130 N forehead limit |
| Comb contact pressure | 20 N/cm² (5 N over at least 0.25 cm² of rounded tooth tips) | 15 % of 130, 18 % of the 110 N/cm² temple limit |
| Pull along the hair | 1.0 N, then stop and back off | about the wet-tress peak (95 gf = 0.93 N, Newman et al. 1973) |
| Grip on the comb | about 4 N, so a snag pulls the comb out of the hand at about 4 N (μ 0.5) instead of pulling hair | 2 × the 2.0 N need |
| Approach speed near the head | 50 mm/s (ESTIMATE) | no transient contact is allowed to the head |
| Face | excluded from the comb path, with a margin | 65 N face limit; eyes |

## 11. Picks (decided by Craig, 2026-12-11, 4:30 PM PT)

**Decided: 1c, 2a, 3a, 4a, 5a, 6b, 7a, 8a.** Each chosen option is marked **DECIDED**. The picks below are kept as they were put to Craig; the bracketed recommendation was approved in every case. The approved design is the baseline in `bom/articulation.py` `hands()` and the hand mass (larger MCP / PIP pulleys, +10 g per robot) and chest-pack budgets (power flexors, +280 g and +249 cm³ of servo body per robot). The power-flexor part itself stays for the fabricator.

Logged in `docs/DECISIONS.md`, 2026-12-11. Flags HN1–HN7 in `docs/OPEN_FLAGS.md`.

1. **Grip-force target.** (a) literal human 538 / 322 N; (b) robot-mass-scaled human, 100–123 N (men), as a continuous target; (c) task-derived continuous targets (knife 42.8 N, leash hook to the 38–47 N release, pinch 2.5 N), with the mass-scaled grip as a short-squeeze goal. **[c] DECIDED**
2. **Finger actuator approach.** (a) tendon, actuators in the chest pack, as today; (b) direct drive in the hand (fits only HD-M, L, HD palms; +85–100 g per hand); (c) hybrid, direct drive at the MCP at HD-M, L and HD only. **[a] DECIDED**
3. **MCP power flexor.** (a) a stronger actuator class on each long finger's MCP (STS3215 class: +280 g and +249 cm³ in the chest pack per robot, $40 less per hand), torque-capped at 0.536 N·m; (b) keep the STS3032 with the new geometry only (knife grip at stall only); (c) keep today's hand (5.5–9.7 N). **[a] DECIDED**
4. **Finger force vs speed (spool and pulley).** (a) 3 mm spools with the 4.0 s / 3.5 s mm MCP / PIP pulleys: about 2.4 × the force at about 0.4 × the speed; (b) keep the 5 mm spools (949–1233 deg/s, 1.4–2.4 N per finger rated). **[a] DECIDED**
5. **Leash.** (a) hook grip with a torque-capped release at half the robot's slide load (38–47 N); (b) a pelvis-mounted leash point with a quick release, hands free; (c) hold with no release (not recommended: the robot is dragged or pulled over). **[a] DECIDED**
6. **Wrist payload (it limits the knife and the laundry).** (a) extend the approved 1.5:1 wrist-flex stage (pick 6) to S, HD-S and M; (b) keep pick 6 as approved and cap hand loads at the payload (57–135 g). **[b]**, the conservative option. (a) changes an approved pick. **(b) DECIDED**
7. **Comb caps for 2040.** (a) the caps in section 10 (5 N, 20 N/cm², 1.0 N pull, 4 N comb grip, 50 mm/s, face excluded); (b) other numbers. **[a] DECIDED**
8. **Knife scope for 2030.** (a) soft foods (cucumber class) with a light knife within the wrist payload; (b) a chef's-knife class with harder foods (needs elbow and wrist upgrades first). **[a] DECIDED**

**Palm weight-bearing requirement (Craig approved, 5:50 PM PT, Dec 11 2026; get-up pick 1a, `docs/sim/GETUP_SKILLS.md` section 10, OPEN_FLAGS B27):** the palm heel and the flat of the palm must carry a static push load with the fingers extended and unloaded and the wrist in extension. **Palm load target: 34–59 N per palm** (the palm stage loads of the get-up skills at the sim masses: bear stance 34–48 N, knee push-up 42–59 N). The load must go through the wrist's extension stop and the palm structure, not through the wrist-flex STS3032 (cap 39–51 N at stall, 13–17 N rated). This is separate from the wrist payload cap of 57–135 g, which is a lifting payload. The stop and palm structure ratings and the palm pad overpressure rating are **for the fabricator**; nothing is drawn or measured.

**Jade's calls for Craig's review:**
- the new file name;
- reading "sub-100-gram fingers" as the mass that swings with the arm (the total with the chest actuators is also given);
- the model constants: μ 0.5, safety factor 2, the power-grip resultant at half the finger length, the hook load at half of middle plus distal, the release at half the slide load, the pin kept at half its yield with a 180° wrap, and the 1.0 g per direct-drive motor for its electronics;
- the 3 mm spool and the 4.0 s / 3.5 s mm pulleys (approved as pick 4a);
- until 4:30 PM PT, no approved spec, servo, pick or joint stop was changed by this page; the picks above then made the design the baseline.

**Chest-pack effect of the baseline (picks 3a and 4a).** Per robot the power flexors add 280 g and 249 cm³ of servo body to the chest pack (497 cm³ packed at the re-check's 2 × hand-servo factor), and the larger pulleys add 10 g at the hands. `bom/articulation.py` now carries both in the hand mass and the mass as built, and adds a chest-pack table to `docs/articulation/CHEST_AND_ARMS.md` and `docs/articulation/ARTICULATION_OVERVIEW.md`. On the pick 1 packaging re-check the as-built chest fill goes from 85 / 89 / 98 / 94 / 89 / 89 % to **124 / 141 / 140 / 128 / 118 / 118 %** (S / HD-S / M / HD-M / L / HD), 305–472 cm³ over the space. **The chest volume budget is broken at every size**, even counting the 249 cm³ of body alone (103–119 %). The mass budget is not: the complete high mass is 16.59–20.84 kg, 19.98–24.23 kg under the 40.82 kg cap. The pick 1 build ranking is left as Craig approved it; the 5:35 PM PT packing picks below resolve the volume (HN1, HN8).

**Chest packing picks (Craig, 2026-12-11 5:35 PM PT; HN8 resolved; branch `hand-packing-2026-12-11` deleted 2026-12-11, content on main).**

1. **Pick 1, YES, option 2.** Tighter packing levers and a staggered layout by size. The levers are hand servos packed at **1.5 ×** (the screen's 2.0 ×) and structure and wiring **15 %** of the space (20 %): **UNMEASURED ESTIMATES**, checked by a bench pack (B71) and a 3D layout (E72), for the fabricator. The layout: **S** levers only; **HD-S** levers (and pick 2); **M** four power flexors in the pelvis bay; **HD-M, L, HD** two, three and two STS3032 servos per upper arm; **no forearm slots**. This approves actuators leaving the chest: the reading of pick 2a is now "the tendon-drive actuators sit in the chest pack, except these".
2. **Pick 2, option 1.** HD-S torso depth +11.6 mm (75.25 → 86.85 mm), levers on. **Superseded at 6:08 PM PT: Craig approved 6:08 PM PT: HD-S torso 87.5 mm (pod flush)** (75.25 → 87.5 mm, +12.25 mm).
3. **Pick 3.** The 3 mm spool is a **radius** (6 mm diameter), as the repo already has it. **Craig approved (5:35 PM PT, confirmed 5:37 PM PT): 3 mm spool = radius.** No change to pick 4a.

Result on the screen (generated in `docs/articulation/CHEST_AND_ARMS.md` and Table 7 below; ESTIMATES): chest fill **99.5 / 99.3 / 93.8 / 98.0 / 90.2 / 91.6 %** (S / HD-S / M / HD-M / L / HD; it was 124 / 141 / 140 / 128 / 118 / 118 %). The M pelvis bay holds the four flexors at 91 % of 258 cm³. Upper arm 76 / 66 / 42 / 75 / 76 / 59 % and forearm 72 / 72 / 52 / 52 / 39 / 45 % (arm compartments at the screen's 2.0 ×; the forearm is unchanged). **HD-S sits at 99.3 %** at the 87.5 mm torso (Craig approved 6:08 PM PT: pod flush); it was 99.97 % at 86.85 mm, with 0.4 cm³ to spare (flag HN9, resolved). The HD-S torso adds about 44 g of shell and skin (ESTIMATE, ±30 %). The upper-arm servos move mass, not add it: +0.6 to +1.1 % shoulder inertia per arm, none at the elbow, the 1.4 m/s shoulder swing stays at 45–56 % of stall (Table 7). At M the four flexors' lines run 90° further than the chest case (sheath friction is unsourced; the rated hand grip at M is about 4–7 % lower, ESTIMATE) and the CoM moves 1.2 mm lower.

## 12. Numbers (ESTIMATES, generated)

<!-- hands.py BEGIN (generated by bom/hands.py; do not edit by hand) -->

**Human reference** (sourced): power grip, ages 20-29, right hand, men 538 N, women 322 N; tip pinch 81 / 51 N; key pinch 117 / 79 N (Mathiowetz 1985). Hand mass 505 g at 0.006 of the 84.1 kg reference adult (Dempster via Winter); measured 408 g mean, 296-542 g, n = 23 (Tsakonas et al. 2026). One human index finger, cylinder ESTIMATE (R 9 mm, L 90 mm assumed, 1.16 g/cm3): 27 g.

**Table 1. Grip targets per size, N** (literal human; robot-mass-scaled human, the repo's force rule; task needs, ESTIMATES).

| Size | Literal human grip men / women | Mass-scaled grip men / women | Mass-scaled key pinch | Knife power grip need | Laundry pinch need | Comb grip need | Leash: robot slips / tips at | Leash release (0.5 x lower) | Elbow push at the hand, rated / stall | Wrist payload at rating, g |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 538 / 322 | 100.2 / 60.1 | 18.3 | 42.8 | 2.5 | 2.0 | 76.8 / 124.2 | 38.4 | 8.1 / 30.9 | 139 |
| HD-S | 538 / 322 | 106.2 / 63.7 | 19.4 | 42.8 | 2.5 | 2.0 | 81.4 / 127.0 | 40.7 | 6.4 / 28.0 | 98 |
| M | 538 / 322 | 107.5 / 64.5 | 19.6 | 42.8 | 2.5 | 2.0 | 82.4 / 112.7 | 41.2 | 6.6 / 28.3 | 68 |
| HD-M | 538 / 322 | 118.3 / 71.0 | 21.6 | 42.8 | 2.5 | 2.0 | 90.7 / 121.8 | 45.4 | 4.8 / 25.3 | 104 |
| L | 538 / 322 | 114.7 / 68.8 | 20.9 | 42.8 | 2.5 | 2.0 | 88.0 / 106.8 | 44.0 | 4.9 / 25.6 | 67 |
| HD | 538 / 322 | 123.4 / 74.0 | 22.5 | 42.8 | 2.5 | 2.0 | 94.6 / 119.8 | 47.3 | 3.9 / 24.0 | 60 |

**Table 2. Force per long finger (N, power grip at half the finger length; sheath efficiency 0.5-0.7) and joint speed.** Power grip of the hand = 4 x the finger value (thumb not counted). n/p = the maker publishes no continuous rating.

*T0: Tendon, today: STS3032, 5 mm spool, 2.4-3.0 mm channel*

| Size | Rated | Stall | Joint no-load deg/s | Line tension at stall, N |
| :--- | ---: | ---: | ---: | ---: |
| S | 1.4-2.4 | 4.2-7.3 | 1233 | 88 |
| HD-S | 1.4-2.4 | 4.2-7.3 | 1147 | 88 |
| M | 1.4-2.4 | 4.2-7.3 | 1072 | 88 |
| HD-M | 1.4-2.4 | 4.2-7.3 | 1007 | 88 |
| L | 1.4-2.4 | 4.2-7.3 | 949 | 88 |
| HD | 1.4-2.4 | 4.2-7.3 | 949 | 88 |

*T1: Tendon, new geometry: STS3032, 3 mm spool, 4.0 s mm MCP pulley*

| Size | Rated | Stall | Joint no-load deg/s | Line tension at stall, N |
| :--- | ---: | ---: | ---: | ---: |
| S | 3.8-5.4 | 11.5-16.2 | 500 | 147 |
| HD-S | 3.8-5.4 | 11.5-16.2 | 465 | 147 |
| M | 3.8-5.4 | 11.5-16.2 | 434 | 147 |
| HD-M | 3.8-5.4 | 11.5-16.2 | 408 | 147 |
| L | 3.8-5.4 | 11.5-16.2 | 384 | 147 |
| HD | 3.8-5.4 | 11.5-16.2 | 384 | 147 |

*T2: Tendon, power flexor (baseline, picks 3a + 4a): STS3215 class, 3 mm spool, 4.0 s mm pulley*

| Size | Rated | Stall | Joint no-load deg/s | Line tension at stall, N |
| :--- | ---: | ---: | ---: | ---: |
| S | 10.3-14.4 | 42.3-59.2 | 189 | 539 |
| HD-S | 10.3-14.4 | 42.3-59.2 | 176 | 539 |
| M | 10.3-14.4 | 42.3-59.2 | 164 | 539 |
| HD-M | 10.3-14.4 | 42.3-59.2 | 154 | 539 |
| L | 10.3-14.4 | 42.3-59.2 | 145 | 539 |
| HD | 10.3-14.4 | 42.3-59.2 | 145 | 539 |

*T3: Tendon: XL330-M288-T, 3 mm spool, 4.0 s mm pulley*

| Size | Rated | Stall | Joint no-load deg/s | Line tension at stall, N |
| :--- | ---: | ---: | ---: | ---: |
| S | n/p | 15.7-22.0 | 554 | 200 |
| HD-S | n/p | 15.7-22.0 | 515 | 200 |
| M | n/p | 15.7-22.0 | 481 | 200 |
| HD-M | n/p | 15.7-22.0 | 452 | 200 |
| L | n/p | 15.7-22.0 | 426 | 200 |
| HD | n/p | 15.7-22.0 | 426 | 200 |

*T4: Tendon: STS3250 class, 3 mm spool, 4.0 s mm pulley*

| Size | Rated | Stall | Joint no-load deg/s | Line tension at stall, N |
| :--- | ---: | ---: | ---: | ---: |
| S | 41.0-57.4 | 128.2-179.5 | 338 | 1634 |
| HD-S | 41.0-57.4 | 128.2-179.5 | 314 | 1634 |
| M | 41.0-57.4 | 128.2-179.5 | 293 | 1634 |
| HD-M | 41.0-57.4 | 128.2-179.5 | 276 | 1634 |
| L | 41.0-57.4 | 128.2-179.5 | 260 | 1634 |
| HD | 41.0-57.4 | 128.2-179.5 | 260 | 1634 |

*D1: Direct drive: Pololu 3070 at the MCP, in the palm*

| Size | Rated | Stall | Joint no-load deg/s | Line tension at stall, N |
| :--- | ---: | ---: | ---: | ---: |
| S | 8.5 | 42.3 | 198 | - |
| HD-S | 7.9 | 39.4 | 198 | - |
| M | 7.4 | 36.8 | 198 | - |
| HD-M | 6.9 | 34.5 | 198 | - |
| L | 6.5 | 32.5 | 198 | - |
| HD | 6.5 | 32.5 | 198 | - |

*D2: Direct drive: Pololu 2358 in the phalanx*

| Size | Rated | Stall | Joint no-load deg/s | Line tension at stall, N |
| :--- | ---: | ---: | ---: | ---: |
| S | n/p | 2.2 | 3000 | - |
| HD-S | n/p | 2.1 | 3000 | - |
| M | n/p | 1.9 | 3000 | - |
| HD-M | n/p | 1.8 | 3000 | - |
| L | n/p | 1.7 | 3000 | - |
| HD | n/p | 1.7 | 3000 | - |

**Table 3. Hook grip (leash) per finger with the PIP flexor, N, and the four-finger total against the release load.**

| Size | STS3032 PIP rated | STS3032 PIP stall | STS3215-class PIP rated | STS3215-class PIP stall | Needed per finger to hold to release |
| :--- | ---: | ---: | ---: | ---: | ---: |
| S | 6.4-8.9 | 19.1-26.7 | 16.9-23.7 | 69.9-97.9 | 9.6 |
| HD-S | 6.4-8.9 | 19.1-26.7 | 16.9-23.7 | 69.9-97.9 | 10.2 |
| M | 6.4-8.9 | 19.1-26.7 | 16.9-23.7 | 69.9-97.9 | 10.3 |
| HD-M | 6.4-8.9 | 19.1-26.7 | 16.9-23.7 | 69.9-97.9 | 11.3 |
| L | 6.4-8.9 | 19.1-26.7 | 16.9-23.7 | 69.9-97.9 | 11.0 |
| HD | 6.4-8.9 | 19.1-26.7 | 16.9-23.7 | 69.9-97.9 | 11.8 |

**Table 4. Mass per long finger, g** (finger = distal of the MCP; swings = everything that moves with the arm; total adds the chest-pack actuators).

| Size | Finger (today) | Swings, today | Total, today | Swings, baseline | Total, baseline | Finger, direct drive | Swings (= total), direct drive |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 9.6 | 17.3 | 62.3 | 18.3 | 98.3 | 11.8 | 23.9 |
| HD-S | 11.6 | 19.9 | 64.9 | 20.9 | 100.9 | 13.8 | 25.9 |
| M | 13.8 | 22.7 | 67.7 | 23.7 | 103.7 | 16.1 | 28.1 |
| HD-M | 16.4 | 33.2 | 113.2 | 34.2 | 149.2 | 20.9 | 34.6 |
| L | 19.3 | 37.1 | 117.1 | 38.1 | 153.1 | 23.8 | 37.5 |
| HD | 19.3 | 37.1 | 117.1 | 38.1 | 153.1 | 23.8 | 37.5 |

**Table 5. Direct-drive fit in the hand** (printed wall 1.0 mm each side, ESTIMATE).

| Size | Pololu 3070 in the palm depth | Pololu 2358 in the proximal phalanx | Pololu 2358 in the middle phalanx | XL330 in the palm depth |
| :--- | ---: | ---: | ---: | ---: |
| S | no | yes | no | no |
| HD-S | no | yes | no | no |
| M | no | yes | no | no |
| HD-M | yes | yes | no | no |
| L | yes | yes | no | no |
| HD | yes | yes | no | no |

The 3070 needs the palm 1.20 x the S depth; the 2358 in the middle phalanx needs scale 1.40 (largest size is 1.30).

**Table 6. Arm about the shoulder pitch axis, one arm** (point masses plus slender-rod terms; swing from the standing sim; MX-64AT rated 1.14 N.m, stall 5.72 N.m).

| Size | Hand g (today) | Hand centre from shoulder, mm | Arm inertia, today, kg.cm2 | Per gram at the hand, g.cm2 | Swing inertial torque peak, today, N.m | Arm horizontal static, today, N.m | Direct drive adds at the hand, g | Arm inertia change, direct drive, % | Swing inertial peak, direct drive, N.m | Static, direct drive, N.m | Wrist payload g: before the picks / baseline / direct drive |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 137 | 300 | 228.83 | 90.5 | 0.445 | 0.970 | 85 | 34 | 0.594 | 1.219 | 139 / 135 / 82 |
| HD-S | 174 | 320 | 354.54 | 103.0 | 0.718 | 1.448 | 85 | 25 | 0.895 | 1.714 | 98 / 95 / 41 |
| M | 199 | 330 | 377.52 | 109.9 | 0.742 | 1.440 | 85 | 25 | 0.925 | 1.714 | 68 / 64 / 11 |
| HD-M | 246 | 350 | 564.11 | 123.6 | 1.164 | 2.086 | 100 | 22 | 1.420 | 2.431 | 104 / 100 / 37 |
| L | 277 | 361 | 593.60 | 131.2 | 1.190 | 2.049 | 100 | 22 | 1.455 | 2.405 | 67 / 64 / 0 |
| HD | 288 | 366 | 698.84 | 134.7 | 1.437 | 2.464 | 100 | 19 | 1.715 | 2.825 | 60 / 57 / 0 |


**Table 7. Staggered layout, upper-arm STS3032 servos (pick 1, Craig 5:35 PM PT), one arm.** Shoulder swing peak at 1.4 m/s (inertial + gravity; the standing-sim swing x1.25 amplitude, x1.12 frequency, ESTIMATE, not simulated) against the MX-64AT rating; angular momentum change = the added first moment over the arm's.

| Size | Servos per upper arm | Added per arm, g | Shoulder inertia change, kg.m2 | Shoulder swing peak at 1.4 m/s, N.m | Arm angular momentum | Elbow inertia and hold change | Half-kneel push at the hand, rated / stall |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 0 | 0 | none | unchanged | 0 | 0 | 8.1 / 30.9 N, unchanged |
| HD-S | 0 | 0 | none | unchanged | 0 | 0 | 6.4 / 28.0 N, unchanged |
| M | 0 | 0 | none | unchanged | 0 | 0 | 6.6 / 28.3 N, unchanged |
| HD-M | 2 | 44 | 0.38e-3 (+0.7 %) | 2.59 -> 2.62 (46 % of stall, 2.3 x rated) | +1.9 % | 0 (above the elbow) | 4.8 / 25.3 N, unchanged |
| L | 3 | 67 | 0.63e-3 (+1.1 %) | 2.64 -> 2.69 (47 % of stall, 2.3 x rated) | +3.0 % | 0 (above the elbow) | 4.9 / 25.6 N, unchanged |
| HD | 2 | 45 | 0.42e-3 (+0.6 %) | 3.18 -> 3.21 (56 % of stall, 2.8 x rated) | +1.7 % | 0 (above the elbow) | 3.9 / 24.0 N, unchanged |

**Pin limit.** One 13 RW pin in double shear yields at about 500 N (ESTIMATE, 304 at 215 MPa). With the line wrapped 180 deg on the MCP pulley (pin load 2 T) and the pin kept at half its yield, the line at the finger stays at or under 125 N: 19.6 N per finger, **78 N per hand at every size** (the moment arm and the lever both scale with s). The power-flexor torque cap that holds it is 0.536 N.m at the actuator (33 % of the STS3215 stall). The literal human grip would need 857 N in each finger's line and 1714 N on its pin.

Per robot, the baseline power flexors (pick 3a) add 280 g in the chest pack (8 x (55 - 20) g), none of it in the arm.

<!-- hands.py END -->

**Note on Table 2 (realistic torque budget, Craig approved 5:49 PM PT, 2026-12-11; `docs/optimization/TORQUE_BUDGET_REALISTIC_2026-12-11.md`):** Table 2 is generated by `bom/hands.py` with a sheath efficiency of 0.5–0.7 only. With the capstan, channel, pin and preload losses and the chest-pack derating, the continuous power grip is 19–34 N per hand (report table R6). The knife grip (42.8 N) is a short-duty squeeze by Craig's pick 4, and the tendon stretch limit is 5 mm or less by pick 5 (line EA 14.6–17.9 kN). The generated numbers are left as the history of the 4:30 PM PT baseline.

## 13. Sources

- ROBOTIS XL330-M288-T e-Manual (docs.robotis.com): 18 g; 20.0 × 34.0 × 26.0 mm; 288.4:1; stall 0.60 N·m at 6.0 V and 1.74 A; 123 rpm at 6.0 V; input 3.7–6.0 V; current-based position control. Price $23.90 as listed on the LEAP Hand parts page (v1.leaphand.com/parts, which lists the XC330-M288-T at $89.99).
- Shaw, Agarwal and Pathak, LEAP Hand, RSS 2023, arXiv 2309.06440: "The 4-finger LEAP Hand weighs 595g"; 16 motors, one per joint.
- Pololu #3070, 1000:1 Micro Metal Gearmotor HPCB 6V (pololu.com/product/3070): 10 × 12 × 28.5 mm; 10.5 g; 986.41:1; 33 rpm and 0.15 A no-load; 11 kg·cm and 1.5 A stall (extrapolated); maximum efficiency 25 % at 26 rpm, 2.2 kg·cm, 0.39 A; no encoder; US$37.95 (1 piece).
- Pololu #2358, 136:1 Sub-Micro Plastic Planetary Gearmotor 6D × 19L mm (pololu.com/product/2358): 1.25 g; 500 rpm and 45 mA no-load; 8 oz·in and 400 mA stall at 6 V; US$19.95 (1 piece).
- Feetech STS3032 / STS3215 / STS3250: `sim/mujoco/servos.py` (datasheet URLs there); prices `docs/parts/BOM.md`.
- Mathiowetz et al., Arch Phys Med Rehabil 1985;66:69–74, via `bom/human_reference_values.py`.
- Dempster via Winter, Biomechanics and Motor Control of Human Movement, Table 4.1 (hand 0.006 of body mass; density 1.16 g/cm³).
- Tsakonas et al., "In-Vivo Hand Mass Determination and an Anthropometric Investigation on Segment Length and Radius for Prosthetic Segment Design", Healthcare Technology Letters 13 (2026) e70078, Table 1 (read through Europe PMC).
- Peebles et al., dog-leash pulling force and gait, Annals of Biomedical Engineering 2026 (PMID 41499011). Numbers as reported by the University of the District of Columbia, 2026-02-10 (the PubMed page was not readable this pass).
- Singh et al., "Effects of knife edge angle and speed on peak force and specific energy when cutting vegetables of diverse texture", International Journal of Food Studies 2016, abstract.
- Newman, Cohen and Hayes, "A Quantitative Characterization of Combing Force", J. Soc. Cosmet. Chem. 24, 773–782 (1973), Table I.
- ISO/TS 15066:2016 Table A.2, as excerpted in the DENSO COBOTTA manual ("Biomechanical Limits") and DGUV FB HM-080 (08/2017) Annex A.

## 14. For the fabricator (never Craig's)

- **Power-flexor actuator pick** to the requirement in section 9 (the STS3215 class is one part that meets it). If another part is chosen, rerun `python3 bom/hands.py --write`.
- **Chest-pack brackets** for the larger bodies (HN1).
- **Packing levers (bench check):** pack real servos with spools and sheath exits at the 1.5 × and 15 % levers (B71, E72); the numbers above are unmeasured. Chest fill at HD-S has no margin.
- **M pelvis-bay layout:** four power flexors in the pelvis bay (258 cm³ usable on the screen, 91 % full), their brackets, and the eight sheaths routed up the torso.
- **Upper-arm servo layout** at HD-M, L and HD (two, three and two STS3032 per arm): in-line and abreast placement in the bar (1.4 mm to spare at L), spools and line exits.
- **Line bend ratio and fatigue:** the 0.80 mm 1×7 line on the 3 mm radius spool (6 mm diameter, 7.5 × the line diameter): bend life at the 179 N pin cap.
- **Sheath friction** per path (torso to palm, pelvis to palm at M, upper arm to palm) on a tension meter, replacing the unsourced 410° split used for the M grip estimate.
- **Line and pulleys:** a line rated for the 0.536 N·m cap on a 3 mm spool (179 N at the actuator) with margin, and its terminations. Print and test the 4.0 s / 3.5 s mm MCP and PIP pulleys on the 13 RW pins (HN2).
- **Bench measurements:**
  - pad friction on wood, plastic, fabric and a comb (μ, HN3);
  - leash release force on a tension meter (HN4);
  - STS3032 current feedback (B20) and the power flexor's current-to-force map (HN5).
- **Comb (2040):** the comb force sensor (HN6), and the comb tooth-tip radius and contact area.
- **Direct drive:** if Craig picks it, encoders and drivers for the Pololu motors.

Nothing here is ordered, and no vendor is contacted.
