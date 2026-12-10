# SAFETY.md — hazard analysis for Unit-1 (a robot of up to 40.82 kg) and the full-robot E-stop requirement

Written 2026-12-10 by Jade for Craig's review. **Status: design-level hazard analysis. Nothing here is measured, no hardware exists, and no bench procedure has been run.** Every number is a design value, a vendor figure or an estimate, tagged as in `docs/BENCH_PROCEDURES.md`: `[doc]` quoted from a named document, `[derived]` computed from numbers in this repository (the computation is shown), `[none]` a choice or estimate with no source. Anything unsourced is TBD. Nothing in this file changes an approved spec (sizes, the mass cap (40.82 kg since Craig 3:02 PM PT 2026-12-10; 27.2 kg when this file was written), AK45-10 knees, 6S packs, rear pod, joint-stop decisions, stock STS3250 ankle).

**Scope.** The robot is an engineering prototype: a 449–584 mm articulated biped with a Dragon Skin cover that is a mechanical and thermal covering. The robot and its skin are engineering only; this document covers no other use and no claim of regulatory compliance is made (section 2). Procurement and manufacturing items are in "For the fabricator" (section 12), not for Craig.

## 1. Facts the analysis rests on

| Item | S | HD-S | M | HD-M | L | HD | Source |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| Scale s / height H (mm) | 1.00 / 449 | 1.075 / 483 | 1.15 / 516 | 1.225 / 550 | 1.30 / 584 | 1.30 / 584 | `docs/overview/SPEC_SHEET.md` |
| High-end skin-on mass, kg (budget with 6S, pod and the AK45-10 knee block) | 13.44 | 14.98 | 14.70 | 16.90 | 16.40 | 17.72 | `docs/sim/SIM_MASS.md` table A `[doc]` |
| Pack | 6S1P, 108 Wh (approval of the S pack open) | 6S1P, 108 Wh | 6S1P, 108 Wh (open) | Nexus 6S2P, 216 Wh | Nexus 6S2P, 216 Wh | Nexus 6S2P, 216 Wh | `docs/electrical/POWER_6S.md` section 2 |
| Pack energy, kJ | 389 | 389 | 389 | 778 | 778 | 778 | 108 or 216 Wh × 3.6 `[derived]` |
| Knee stage-1 spring, N·m at the stance | 0.95 | 0.95 | 1.15 | 1.15 | 1.15 | 1.15 | Craig, 12:47 AM PT; `docs/mechanical/AK45_KNEE_BLOCK.md` section 3 (a291e8b) |
| Knee stage-2 spring engages at (deg) | none | 60 | 60 | 56 | 56 | 52 | `docs/mechanical/AK45_KNEE_BLOCK.md` section 8 |
| Controlled lowering, planned time to 135° (s) | 8.67 | 8.83 | 8.83 | 8.97 | 8.98 | 9.02 | `docs/overview/SYSTEMS_SPEC.md` 16.7 `[doc]` |

Other fixed facts. Pack voltage 18.0 V (cut) to 25.2 V (full) `[doc]` `docs/electrical/POWER_6S.md`. Worst real battery current 51.6 A, all-stall bound 91.6 A, 125 A MEGA main fuse `[doc]`. AK45-10 knee: 7 N·m peak, 2.5 N·m continuous, 0.1 N·m back-drive torque, driver 15–28 V, driver board maximum 100 °C `[doc]` `docs/overview/SYSTEMS_SPEC.md` section 16. Skin cap: the outside of the skin at or below **41 °C** (Craig, `docs/thermal/KNEE_THERMAL.md` section 7). Kill switch: a controlled stop, Craig 2026-12-09 11:23 PM PT (`docs/overview/SYSTEMS_SPEC.md` section 8). Reserve bank on 6S: 10S string of 350 F cells, 35 F, 27 V, 11.1 kJ at 25.2 V (the only sourced option; the chemistry and part of the backup bank are TBD and its envelope is 375 cm³) `[doc]` `docs/electrical/POWER_6S.md` section 7.

## 2. Standards: what was read, and how they are used

Only public summaries were read; none of the standards themselves was bought or read, so **no clause number is cited and no compliance is claimed**. They are used for vocabulary and for the hazard checklist only.

| Standard | What the public summary says (read 2026-12-10) | How it is used here |
| :--- | :--- | :--- |
| ISO 13482:2014, personal care robots (the [ISO catalogue page](https://www.iso.org/standard/53820.html), abstract) | Safety requirements for personal care robots (mobile servant, physical assistant, person carrier); lists the hazards and the protective measures; covers human-robot physical contact; **not** for robot toys, industrial robots or medical robots; the page notes that no exhaustive, internationally recognised impact data (pain or injury limits) existed when it was published; the edition is marked "to be revised". | Source of the hazard categories checked in section 5. Unit-1 is not claimed to be a personal care robot; whether it falls inside the scope is a question for whoever intends to use it near people. **No contact-force or pain limit is quoted** because none was read. |
| ISO 13849-1:2023, safety-related parts of control systems (the [ISO catalogue page](https://www.iso.org/standard/73481.html), abstract) | A methodology for designing safety-related control parts; it does **not** specify which safety functions or which required performance level a given machine needs. | Vocabulary only. No performance level is assigned; the kill switch is hardware (no firmware in its path) by Craig's spec, and the firmware stop paths in section 8 are treated as non-safety-rated. |
| Stop categories 0, 1 and 2 (defined in IEC 60204-1, ISO 13850 for the emergency stop; read in public explainers, for example the [Schneider Electric FAQ](https://www.se.com/us/en/faqs/FA122781/) and [Tiza Group's guide](https://tizagrp.com/en/guides/emergency-stop-and-stop-categories-iec-60204-1/); the standards are paid and were not read) | Category 0: power to the actuators removed at once (uncontrolled stop). Category 1: a controlled stop with power available to the actuators, power removed when the stop is reached. Category 2: a controlled stop with power left on. An emergency stop is category 0 or 1 (never 2), chosen by a risk assessment: a load with inertia, or where a sudden cut adds risk, calls for category 1. | Craig's 11:23 PM PT decision is category 1 for the legs and category 0 for the non-leg loads (section 9). The names are used by analogy, as `docs/overview/SYSTEMS_SPEC.md` section 8 already says. |

## 3. Method: severity, likelihood, risk, residual risk

**Severity of the worst credible injury or loss:** 1 minor (bruise, no treatment); 2 moderate (cut, deep pinch or a burn needing first aid or a clinic); 3 serious (fracture, crush injury, second-degree or worse burn, eye injury, a fire that damages the room); 4 severe (permanent disability, death, a fire that spreads to the building).
**Likelihood during build, bring-up and testing, with the mitigations absent:** 1 improbable; 2 remote; 3 occasional; 4 frequent.
**Risk = severity × likelihood.** 1–3 low; 4–6 medium; 8–9 high; 12–16 unacceptable.
**Acceptance rule (Jade's call for Craig's review):** a bring-up gate (section 11) may be passed only if every hazard that applies at that gate has residual risk at most 6 (medium) **and** its verification has been run; any residual 8 or more stops the work at that gate. "Residual" is the rating after the listed mitigations, assuming they are built and verified; where a mitigation is not yet built, the table says so and the hazard stays at its inherent rating.

## 4. Pinch and crush points, joint by joint

The joint stop work (`docs/mechanical/JOINT_STOPS.md`) gives the travel and the load at every stop. The stall force is the servo's stall torque at the 11.5 V or 6 V rail pushing the stop dowel; the **run-away peak** is the joint arriving at its no-load speed with the subtree inertia, absorbed by the pad over its 3° arc (`docs/mechanical/JOINT_STOPS.md` section 3.3, estimates; HD-S and HD-M have no model row yet, TBD); the **capped peak** is the same with the firmware approach cap (30 % of no-load speed in the last 10° before a soft limit). Peaks below are for S, M, L and HD.

| Joint (servo) | Torque into the stop | Stall force at the lug (N) | Run-away peak, S / M / L / HD (N) | Capped peak, S / M / L / HD (N) | Pinch or crush point | Mitigation |
| :--- | :--- | ---: | :--- | :--- | :--- | :--- |
| Hip pitch (MX-64AT) | 5.72 N·m at 11.5 V `[derived]` | 318 | 1,316 / 1,910 / 2,768 / 3,302 | 408 / 461 / 538 / 586 | thigh against the pelvis bay edge (front-bottom, rear-bottom); the groin gap between thighs | rigid stop + pad, approach cap, coupled limit with the other leg, skin |
| Hip roll (XM540-W270-T) | 10.27 N·m `[derived]` | 570 | 802 / 938 / 1,135 / 1,258 | 591 / 603 / 621 / 632 | gap between the two thighs when adducting; thigh against the bay side | the hip-adduction coupled limit of `docs/mechanical/JOINT_STOPS.md` section 3.2 |
| Hip yaw (XM430-W350-T) | 3.93 N·m `[derived]` | 246 | 256 / 260 / 264 / 269 | 247 / 247 / 248 / 248 | thigh gap (3.7–23.9 mm at the swept thighs, bare) | stop and pad; the gap is small at S and HD-S: skin compression only |
| Knee (AK45-10) | **7 N·m peak** (2.5 N·m continuous) | not a stop load | the stops are in the CAD (soft 0 / 135°, hard −5 / 140°); no run-away row yet, TBD | n/a | hinge gap between thigh and shank (back of the knee on flexion), the cord and drums, the yoke cheeks | rigid stops at −5 / 140°; torque cap per knee; cover the cord and drums (fabricator); keep hands off while powered |
| Shoulder pitch and roll (MX-64AT) | 5.72 N·m | 318 | 968 / 1,477 / 2,265 / 2,566 (roll 962 / 1,472 / 2,262 / 2,565) | 376 / 422 / 493 / 520 | upper arm against the torso side (2.2–3.3 mm overlap at roll 0 until the shoulder pivot moves out); armpit | coupled limit blocks roll below the minimum abduction while the arm is beside the torso; Craig chose to move the pivot outward |
| Shoulder yaw (XM430-W350-T) | 3.93 N·m | 246 | 248 / 249 / 251 / 252 | 246 | forearm against the torso when the elbow is bent | coupled limit |
| Elbow (STS3215) | 1.62 N·m `[derived]` | 116 | 216 / 299 / 430 / 462 | 125 / 132 / 144 / 147 | forearm against the upper arm (a long tongue lets it reach 150°) | stop and pad |
| Forearm roll, wrist flex and deviation (STS3032) | 0.44 N·m | 44 | roll 51–67; flex 109 / 172 / 277 / 289; deviation 113 / 182 / 295 / 309 | 45–68 | wrist to palm gap, cable bundle twist | stop and pad |
| Neck tilt (STS3215), head yaw (STS3032) | 1.62 / 0.44 N·m | 116 / 44 | tilt 122–130; yaw 59–75 | 116–117 / 45–47 | chin against the chest; neck gap | stop and pad; neck limits per size |
| Ankle pitch and roll (stock STS3250) | 4.9 N·m (50 kg·cm) `[derived]` | stops at 20° up / 50° down | not yet in `docs/mechanical/JOINT_STOPS.md` (the ankle job owns it), TBD | n/a | foot against shin; sole against the floor; toes under the foot | ankle stops; keep fingers clear of the foot when placing it |
| Fingers, thumb, toes (STS3032 through tendons) | 0.44 N·m, tendon pull through 0.8 mm line | see `docs/mechanical/HANDS.md` | n/a | n/a | finger-to-palm, finger-to-finger and thumb gaps; toe under the sole | torque cap per hand joint (bench B21), stop-on-contact |

**Reading the table.**
- **Correction to an earlier figure.** The run-away stop peaks are not "0.9–1.9 kN". That range holds only at S and M (hip roll 0.80–0.94 kN, hip pitch 1.3–1.9 kN, shoulders 0.96–1.5 kN). At L and HD the hip and shoulder run-away peaks reach **2.3–3.3 kN** (hip pitch 2,768 and 3,302 N). They are estimates from the sim's inertias, and exist only if firmware or a command lets a joint arrive at its stop at no-load speed. With the approach cap the same joints peak at 376–632 N, which is the stall force plus a little: the cap, not the pad, is what keeps the hip and shoulder loads in the hundreds of newtons.
- **The firmware has no joint-limit table yet.** `docs/mechanical/JOINT_STOPS.md` section 7 says `firmware/include/config.h` was not changed and the approach cap does not exist in code. Until it does, any commanded move can arrive at a stop at full speed: treat the run-away column as the real load during bring-up (hazard H1).
- A pinched finger sees a force of the joint torque divided by its distance from the axis. Examples `[derived]`: the knee's 7 N·m is 140 N at 50 mm from the axis and 280 N at 25 mm; the hip pitch's 5.72 N·m is 114 N at 50 mm. These are not injury limits: none was sourced (section 2).
- Pinches the stop analysis does not cover: the knee cord and drums; the thigh and shank gap at the knee; the spine dock; the skin snap magnets (hazard H13); the toes under the sole; the neck cable loops; the gap between the thighs at S and HD-S (3.7–4.1 mm at hip yaw).

## 5. Hazard register

Ratings are severity (S), likelihood (L) and risk (R = S × L), inherent and then residual with the mitigations in the row built and verified. "Bench" lists the procedures in `docs/BENCH_PROCEDURES.md` that verify the mitigation; **B39** is the full-robot E-stop test added with this file (section 9).

| ID | Hazard | Inherent S × L = R | Mitigations | Residual S × L = R | Verification |
| :--- | :--- | :--- | :--- | :--- | :--- |
| H1 | Pinch or crush at a joint (section 4): finger, hand, hair, clothing or cable caught between limb parts | 3 × 3 = 9 (high) | Rigid stops with pads; firmware soft limits and the 30 % approach cap (not yet in code); bring-up torque at about 20 % of rated; hands clear of the limbs while any servo is powered; skin snug but compressible to half its thickness; kill switch within reach; ≥ 1 m clear zone (section 7) | 3 × 2 = 6 (medium) once the limit table exists; 9 until then | B33, B34, B35, B36, B21, B39 |
| H2 | Stored spring energy: knee stage-1 and stage-2 springs and cords; a cord or ferrule failure whips or snaps a knee open | 3 × 2 = 6 (medium) | Cord and ferrule rated for the 135° latched load, not the 100° design point (section 6.3); the keeper is fail-engaged; shield over the cord path; lift and handle as in H9 | 2 × 1 = 2 (low) | B2, B7, B29 |
| H3 | Tendon and sheath hand pinch; spool entanglement | 2 × 3 = 6 (medium) | Torque cap and stop-on-contact; spool covers; tendons routed in sheaths | 2 × 2 = 4 (medium) | B19, B20, B21, B23 |
| H4 | Lithium cell fire or venting (6S Li-ion, 108 or 216 Wh) from overcharge, over-discharge, over-current, damage or a short | 4 × 2 = 8 (high) | BMS with 4.20 V per cell charge cut and 3.0 V per cell discharge cut; two pack temperature sensors; 125 A MEGA fuse; 30 branch fuses; pack in a rigid holder away from the skin; charging rules in section 6.4; a fire-safe charging container; the extinguisher type for a lithium-ion fire is the cell maker's guidance (TBD, not sourced) | 4 × 1 = 4 (medium) | B24, B31, B27, B9 |
| H5 | Short circuit or arc at 18.0–25.2 V with a high available current; the prospective short-circuit current of the packs is not in the repo (TBD); the GV200's DC break rating at about 17 V and 125 A is unverified (`docs/electrical/POWER_DIST_FIT_OPTIONS.md`) | 3 × 2 = 6 (medium) | 125 A MEGA fuse next to the pack; insulated bus bar and covers; no loose metal in the pod; tools insulated; remove rings and watches; XT150 connector only | 3 × 1 = 3 (low) once the break rating is confirmed | B24, B12, B31 |
| H6 | Reserve bank: 11.1 kJ (10S string at 25.2 V) stays live after the pack and kill switch are off; a short downstream of the diode is fed by the bank (`docs/DECISIONS.md`, Jade review row 23: needs Craig's OK) | 3 × 2 = 6 (medium) | Switched bleeder (below 5 V in 10 min) and service discharge (below 5 V in 60 s); an indicator that shows below 5 V; a bank-side fuse (part and value TBD) | 3 × 1 = 3 (low) only with the bank-side fuse; 6 until it exists | B30 |
| H7 | Electric shock or burn from the 25.2 V DC bus, the exposed dock pogo contacts (power at up to 5 A) or the charger | 2 × 2 = 4 (medium) | Insulated terminals; the dock contacts live only when a robot is seated and sensed (design TBD); the charger on a GFCI outlet | 2 × 1 = 2 (low) | B24, gate 6 |
| H8 | Burn from a hot surface: knee, converter, pod or pack against the 41 °C skin cap | 2 × 3 = 6 (medium) | Knee NTC tiers (45 / 50 °C skin tiers, not yet in firmware; rest window at 80 °C; derate from 80 °C; fault and lowering at 83 °C, section 6.5); PCM brick; pod and converter vents; the skin surface model | 2 × 2 = 4 (medium); see the pod item in section 13 | B37, B32, B9 |
| H9 | Fall or tip-over of the robot: 29–52 J of energy and a 0.21–0.25 s drop in an uncontrolled leg cut (section 7) | 3 × 3 = 9 (high) | Gantry or harness for every powered test until the robot has stood on its own at its stance; clear zone; controlled lowering at 30°/s and 10°/s in place of a cut; the hardware cut only after 135°; first floor tests at the stance only | 2 × 2 = 4 (medium) | B28, B30, B39, B5 |
| H10 | Lifting injury or a dropped robot (13.4–17.7 kg high-end, up to the 40.82 kg cap) | 3 × 3 = 9 (high) | Lift only by the gantry points or two people under the pelvis and torso; never by a limb, the head or the skin; no manual lift above 15 kg alone (Jade's call, `[none]`) | 2 × 2 = 4 (medium) | B9 (weigh-in), harness check G1 |
| H11 | Gantry or harness failure; shock load when a powered robot is arrested | 3 × 2 = 6 (medium) | Rated at least 3 kN (7.5 × the 40.82 kg weight of 400 N; Jade's call, section 7; was 2 kN for the 27.2 kg cap, raised with Craig's 3:02 PM PT 2026-12-10 cap change); slack so the robot falls at most 25 mm before the line loads; inspect before each session | 3 × 1 = 3 (low) | harness check G1, B39 |
| H12 | Firmware or control failure (section 8) | 3 × 3 = 9 (high) | Fail-safe sense inputs, latched faults, controlled lowering, hardware watchdog, calibration required before the knees enable, current-limit shedding, kill switch independent of firmware | 3 × 1 to 3 × 2 = 3–6 | B32, B28, B36, B27, B39 |
| H13 | Magnets: 40 skin snap magnets (K&J D42-class pull 1.29 kg each, `docs/overview/SYSTEMS_SPEC.md` section 1) and the dock magnets pinch skin and fingers when parts snap together; they disturb implanted medical devices | 2 × 3 = 6 (medium) | Fit and remove the skin slowly with fingers clear; keep magnets away from implanted medical devices and magnetic media; magnet pockets recessed | 2 × 2 = 4 (medium) | FAB_GUIDE gate 7 |
| H14 | Remote or network command causes motion (TRAVEL profile, companion app, voice); the cloud failover design is on hold: TRAVEL is local-only until a provider is named and the companion app is deferred (Craig, 2:53 AM PT 2026-12-10) | 3 × 2 = 6 (medium) | The network is down by default (`docs/build/PHASE0.md`); no remote command may enable torque, clear a fault, raise a torque or speed limit or override the kill switch; remote commands go through the same limit table | 3 × 1 = 3 (low) | firmware review, B36 |
| H15 | Materials: resin printing, Dragon Skin casting, PCM (PureTemp 37), solder and fumes | 2 × 2 = 4 (medium) | Read each maker's safety data sheet before use (not read for this file: TBD); ventilation and gloves per the sheet | 2 × 1 = 2 (low) | fabricator |
| H16 | Infrared beacon on the dock: emitter power and class are TBD | 2 × 1 = 2 (low) | Choose a low-power emitter; no direct viewing at close range | 2 × 1 = 2 (low) | fabricator |
| H17 | **Torso overheating after the PCM brick is saturated**: 38–48 min of standing, then a steady skin temperature of 65–101 °C without a fan or vents (`docs/thermal/SKIN_SURFACE_MODEL.md`) | 3 × 3 = 9 (high) | Limit every powered session to 30 min (below the 38 min shortest PCM hold) and add a torso and pod temperature cut-off: warn at 38 °C, trip at 39 °C or 30 min (section 6.6; Jade's call for Craig's review, parent relay 1:21 AM PT); firmware requirements FR-1 and FR-2; PCM brick fitted before any skin | 3 × 2 = 6 (medium) with the sensor and the 30 min limit; 9 until then | B37 (e, f), B9 |

## 6. Stored energy, thermal, battery handling

### 6.1 Energy inventory

| Store | Item | S | HD-S | M | HD-M | L | HD | Source |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Pack, kJ | 389 | 389 | 389 | 778 | 778 | 778 | section 1 |
| Reserve bank (10S string), kJ at 25.2 V | 11.1 | 11.1 | 11.1 | 11.1 | 11.1 | 11.1 | `docs/electrical/POWER_6S.md`; ~~the pod's 375 cm³ envelope is smaller than this string (536 cm³) so the real bank is TBD (Jade review row 20)~~ the pod now carries the 536 cm³ bank envelope at S, HD-S and M (536–640 cm³ at HD-M, L, HD); the bank is one 10S string of Maxwell BCAP0350 (35 F, 27 V, 0.60 kg, 536 cm³ before mounting and balancing; `docs/electrical/POWER_6S.md` section 7, `docs/electrical/RESERVE_BANK_ELECTRONICS.md`) |
| Knee stage-1 spring, energy in the travel to 135°, J per knee | 2.3 | 2.3 | 2.8 | 2.8 | 2.8 | 2.9 | (F₀ + F₁₃₅) ÷ 2 × (drum radius × 135°) from `docs/mechanical/AK45_KNEE_BLOCK.md` table C `[derived]` |
| Knee stage-2 spring, energy to 135° with the keeper latched, J per knee | none | 0.10 | 0.17 | 2.4 | 2.7 | 3.7 | 5 N × x + ½ rate x², x = drum radius × (135° − engagement), rates of table C `[derived]` |
| Free-fall potential of the whole robot from the CoM height (0.6 H estimate, drop to 0.05 m), J | 29 | 35 | 37 | 46 | 48 | 52 | m g (0.6 H − 0.05) at the high-end mass `[derived]`; 88–120 J at the 40.82 kg cap (58–80 J at the earlier 27.2 kg cap) |
| Shoulder-roll arm kinetic energy at no load (run-away case), mJ | 304 | TBD | 544 | TBD | 916 | 1,059 | `docs/mechanical/JOINT_STOPS.md` section 3.3 (no HD-S or HD-M model row yet) |

### 6.2 Knee springs after power is cut

The firmware always lowers to 135° and then cuts power (`docs/overview/SYSTEMS_SPEC.md` section 16.7). At 135° the springs are still stretched: stage 1 is 1.0 to 1.3 N·m and stage 2 up to 5.04 N·m (HD), a total spring torque trying to open the knee of **1.00 N·m (S) up to 6.33 N·m (HD)** `[derived]` (HD-S 1.11, M 1.40, HD-M 4.64, L 5.15). The AK45-10's back-drive torque is only 0.1 N·m `[doc]`, so with the motor off nothing but the robot's weight keeps the seated crouch closed. **If the robot is lifted by the torso out of the seated crouch, or the shanks are lifted, the springs open the knees by themselves.** Rule: lift an unpowered robot only on the gantry with the shanks supported or strapped (H10, H2); never reach between thigh and shank.

### 6.3 Cord and spring failure (H2)

Figures are from `docs/mechanical/AK45_KNEE_BLOCK.md` table C after Craig's 12:47 AM PT springs (a291e8b): stage 1 at 0.95 / 0.95 / 1.15 N·m, stage 2 re-solved.

The cord rating basis in `docs/mechanical/AK45_KNEE_BLOCK.md` table C is 2 × the highest tension at stage 1 at 140° plus stage 2 at the **100°** release point (S 182, HD-S 151, M 213, HD-M 378, L 482, HD 474 N). But every lowering ends at 135° with the keeper latched. The cord tension there is `[derived]` (stage-1 load at 135° plus the stage-2 load 5 N + rate × travel): S 91, HD-S 75, M 111, **HD-M 275, L 360, HD 354 N**, so the table's 2× rating is only **2.00×, 2.01× and 1.92× at S, HD-S and M but 1.37×, 1.34× and 1.34× the 135° latched tension** at HD-M, L and HD. **Requirement (Jade's call for Craig's review; resolved by the parent relay of 1:21 AM PT):** the specification requires the cord, ferrule and crimp to be rated for at least **2× the 135° latched tension**: **S 182, HD-S 151, M 222, HD-M 551, L 719, HD 708 N**, not 2× the 100° release point. The same requirement is written in `docs/overview/SYSTEMS_SPEC.md`; `docs/mechanical/AK45_KNEE_BLOCK.md` table C and its line "rate it for 2× the highest tension" still use the 100° basis and are the knee job's to bring in line. I changed no spring number. The parts are in section 12.

### 6.4 Battery handling, charging and storage (H4, H5, H7)

- **Handling.** Treat every pack as live at all times; the terminals are protected by the XT150 and a cover. Do not charge or discharge a pack that is dented, swollen, hot or has damaged wrap. Remove metal jewellery. Never charge on or under the robot's skin or beside the PCM brick.
- **Charging.** Charge only through the BMS common port (P−), never at B−, with the BMS set to 6 cells, 4.20 V per cell (25.2 V) charge cut and 3.0 V per cell (18.0 V) discharge cut `[doc]` `docs/electrical/POWER_6S.md` section 5. The SkyRC B6neo (1–6 cells, 10–28 V input, 200 W `[doc]`) stops at 4.1 V per cell in its Li-ion program, so the charger's LiPo program (4.20 V) is needed for the P50B cells; the fabricator confirms this with the maker's manual (`docs/electrical/POWER_6S.md`). Charge current at most 0.5C (2.5 A at 5 Ah) at first and at most the dock's 5 A limit `[doc]` `docs/build/BUILDERS_GUIDE.md` section 7 gate 6; the pack's own charge limit is **TBD** (cell datasheet). **Never charge unattended** until the BMS, the temperature cut-off and the charger program have passed B24 and B31; a charging pack sits on a non-combustible surface in a container the fabricator selects.
- **Storage.** The cell maker's storage voltage and temperature are not in the repo: **TBD**. Until they are, store packs disconnected from the robot, in a cool place, away from combustibles, at a partial charge rather than full (a practice, not a sourced number).
- **Transport.** Lithium-ion cells have shipping rules that depend on the watt-hours per pack: the 108 and 216 Wh packs may fall in a regulated range (TBD, the carrier's rules were not read; for the fabricator).
- **Faults.** A BMS trip opens the contactor and starts the controlled lowering from the reserve (`docs/overview/SYSTEMS_SPEC.md` 16.7); after a trip, leave the pack alone for a cooling period, inspect it, and never reset it blindly.

### 6.5 Thermal (H8)

| Limit | Value | What it protects | Source |
| :--- | :--- | :--- | :--- |
| Skin outside surface | at most 41 °C | the person touching the skin | Craig, `docs/thermal/KNEE_THERMAL.md` section 7 |
| Knee NTC tier 1 / tier 2 | 45 °C start the rest window / 50 °C stop holding load on that leg | keeps the skin at 41 °C over the knee | `docs/thermal/KNEE_THERMAL.md` section 7 `[derived]`, not yet in firmware |
| Knee derate start, rated, floor | winding estimate 80 / 90 / 95 °C | the motor | `firmware/include/knee_ak45_config.h` (`TH_DERATE_START_C`, `TH_RATED_C`, `TH_FLOOR_C`) |
| Knee fault and lowering | **83 °C** NTC: `TH_FAULT_C` in `firmware/include/knee_ak45_config.h` on main at 9150ee2 (Craig, 12:42 AM PT; was 95 °C) | the driver board | see below |
| Driver board maximum | 100 °C | the driver | [doc] driver manual, `docs/overview/SYSTEMS_SPEC.md` 16.1 |
| Pod back face | 2.7 W of coils: 32–34 °C; 7.7 W: 45–51 °C | the skin over the pod | `docs/thermal/SKIN_SURFACE_MODEL.md` (the 7.7 W case exceeds the 41 °C cap: see section 13) |
| Torso | the PCM brick (429 g PureTemp 37, melts at 36.5 °C) holds the skin near 33.5 °C for **38–48 min** (39.6 or 43.9 W of heat); **after it is fully melted, with no fan or vents, the steady outside skin temperature is 65–101 °C** (S hottest) | the skin over the torso | `docs/thermal/SKIN_SURFACE_MODEL.md` section 3.3 `[derived]`, estimates |

**Why the fault threshold had to come down from 95 °C.** A lowering that started at an NTC of 95 °C ended 4.5–10.7 °C higher (99.5–105.7 °C): at every size but S that is past the driver's 100 °C maximum, and a lowering always runs to 135° (Craig: no free drop). Craig's 12:42 AM PT decision lowers the trigger to **83 °C**; the worst end NTC is then **95.2 °C** (M, skin factor 2.0) and **96.2 °C** in the all-slow upper bound, 4.8 and 3.8 °C under 100 °C (`docs/DECISIONS.md`, 12:42 AM PT entry; model `bom/knee_lowering_window.py`; estimates). **Requirement kept in this file:** `TH_FAULT_C` plus the lowering's NTC rise must stay at least 3 °C under `DRIVER_T_MAX_C` (100 °C); B32 steps (q) and (r) verify it on the real driver, and a rest hand-off slower than the 3 °C gap between the 80 °C rest threshold and the trigger (about 21–32 s in a no-spring one-leg hold) ends in a fault lowering (flagged there).

### 6.6 Torso and pod temperature: 30 min session limit and temperature cut-off (H17; Jade's call for Craig's review, conservative option, parent relay 1:21 AM PT)

**Facts** (`docs/thermal/SKIN_SURFACE_MODEL.md` section 3.3, estimates): while the PCM brick melts the torso skin outside sits near **33.5 °C**; the brick lasts **38–48 min** (39.6 / 43.9 W); after it is fully melted the steady outside skin is **65–101 °C**. The pod back face is 32–34 °C at 2.7 W of coils and **45–51 °C at 7.7 W**. Craig's cap is **41 °C** on the skin outside surface.

**Sensor locations.**
- **Torso:** one temperature sensor bonded to the **inner face of the torso skin** (the side facing the electronics and the PCM brick), at the centre of the back panel, away from a snap seam. The inner face is at or above the outside-surface temperature (the heat flows outward), so a limit on the inner reading is conservative for the outside.
- **Pod:** one temperature sensor bonded to the **inner face of the skin on the pod's back face**, at its centre (the face that can shed only 4.7–6.2 W at 41 °C).
- The sensor type and its accuracy are TBD (fabricator); take the accuracy into account by keeping the trip 2 °C under the cap.

**Thresholds.**
| Level | Reading on either sensor | Action |
| :--- | :--- | :--- |
| Warn | **38 °C** | log and indicate; block the start of a new session |
| Trip | **39 °C**, or **30 min** of powered session, whichever comes first | shed the non-essential heat loads and start the controlled lowering to 135° (the over-temperature lowering, lifted window included); no restart until both sensors are below 36 °C |
| Sensor fault | open or short | treat as a trip |

**Why these figures (estimate).** 39 °C is 2 °C under the 41 °C cap, and the inner face reads at least as warm as the outside, so the trip comes before the outside reaches the cap. The 30 min limit sits below the shortest PCM hold (38 min): at constant heat a 30 min session uses at most 30 ÷ 38.5 = **78 %** of the brick's latent heat, so the brick is still melting and the skin is near 33.5 °C. The pod is different: at 7.7 W its back face is 45–51 °C and does not wait for the PCM, so the **pod sensor, not the timer, is what protects the pod**; a coil economiser or PWM drive is the fix for the pod (thermal and fabricator jobs). The session timer counts from power-up.

**Firmware.** FR-1 and FR-2 in section 13; the code belongs to the firmware job.

## 7. Falls, tip-over, lifting and gantry or harness use (H9, H10, H11)

**Fall numbers `[derived]`, estimates.** CoM height taken as 0.6 H (Jade's call; no CoM height is in the repo, and the sim places the CoM only horizontally, `docs/sim/SIM_MASS.md` table D), dropping to a lying CoM of 0.05 m, free fall with no resistance:

| Size | CoM drop (m) | Fall time (s) | Impact speed (m/s) | Energy at the high-end mass (J) | Energy at 40.82 kg, the cap (J) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| S | 0.219 | 0.211 | 2.07 | 28.9 | 87.8 |
| HD-S | 0.240 | 0.221 | 2.17 | 35.2 | 96.0 |
| M | 0.260 | 0.230 | 2.26 | 37.4 | 104.0 |
| HD-M | 0.280 | 0.239 | 2.34 | 46.4 | 112.1 |
| L | 0.300 | 0.247 | 2.43 | 48.3 | 120.4 |
| HD | 0.300 | 0.247 | 2.43 | 52.2 | 120.4 |

Free-fall distance in a time t is ½ g t²: 0.49 mm in 10 ms and 9.9 mm in 45 ms. **Consequence:** an uncontrolled leg cut (stop category 0) puts the robot on the floor in about a fifth to a quarter of a second, with no time for anyone to react; that is why Craig chose a controlled lowering for the legs. The lowering moves the CoM down at most **0.040–0.052 m/s** (the hip-to-ankle height 2 L cos(θ/2) with the 30°/s and 10°/s rates, L = 110 s mm) `[derived]`, a landing energy of 0.011–0.024 J at the high-end mass: about 2,000 times less than the fall.

**Tip-over.** The robot's stance is a closed-loop balance (not a walk; `README.md`), and standing balance is under the repo's 1.5× margin (`docs/sim/SIM_RESULTS.md`). A fall must be expected during development; the mitigations are the gantry, the clear zone and the fact that the lowering ends in a seated crouch. **One-knee case:** with only one knee lowering (the CAN-loss case, section 8), the leg-length difference is `[derived]` 2 L (cos(θ₁/2) − cos(θ₂/2)); at 90° against a 20° stance it is 61 mm at S and 79 mm at L, and at 135° it is 132 mm (S) to 172 mm (L). The robot will topple toward the lowered side unless it is on the gantry. Jade's call: **run every CAN-loss test on the gantry or a rigid stand** until the driver's command-timeout behaviour is measured (B32 step k).

**Clear zone (Jade's call, `[none]`).** A powered robot stands inside a clear circle of radius 1 m, which is above its height (0.449–0.584 m), plus the arm reach; the people in the room are outside it except the operator at the kill switch. The operator wears no loose sleeves or jewellery near the limbs.

**Lifting.** Robot mass is 13.4–17.7 kg at the high end (40.82 kg is the cap). Lift by the gantry's lifting point or the harness only. Without a gantry, two people lift by the pelvis and the torso, never by a limb or the head. One person alone lifts at most 15 kg (Jade's call, `[none]`; the repo has no lifting standard) and so cannot lift an L or HD robot alone. Power is off and the shanks are strapped (section 6.2).

**Gantry and harness during bring-up (G1).**
- The harness holds the robot at the torso or pelvis hard points (TBD, the torso and the pelvis are not drawn, `docs/build/BUILDERS_GUIDE.md` section 8); it must not load a limb, the head or the skin.
- **Slack:** the robot falls at most 25 mm before the line loads (Jade's call): a 25 mm fall is 0.70 m/s and 10.0 J at 40.82 kg. A dynamic load factor of 1 + √(1 + 2 h ÷ δ) for a static stretch δ of 5–10 mm gives 3.4–4.3 times the weight, so **the rig is rated for at least 3 kN** (the 4.3× case at the 400 N weight of the 40.82 kg cap is 1.72 kN, so 3 kN carries a factor of 1.7, the factor 2 kN carried at the earlier 27.2 kg cap) `[derived]`.
- The gantry's rating, the line, the hoist and the frame are for the fabricator to choose to this requirement; they are not in the BOM.
- Walk the harness check (G1) before every powered session: line condition, hook latched, slack, floor clear, kill switch reachable.
- First floor test: at the stance target only (`docs/build/BUILDERS_GUIDE.md` section 7 gate 5), the gantry slack set to catch a fall, the line unloaded.

## 8. Firmware and control failure modes (H12)

Constants are read from `firmware/include/knee_ak45_config.h` on main at 9150ee2; the behaviours are in `docs/overview/SYSTEMS_SPEC.md` section 16. Since Craig's 12:42 AM PT decision the lifted window (heat throttle and shed cap lifted from the 30° profile setpoint, 7.0 N·m, 10 s cap) applies to the power-loss, kill-switch, BMS-trip, over-temperature and one-knee CAN-loss lowerings, so every lowering finishes to 135°; only an operator-requested lowering keeps the caps. The knee fault trigger is 83 °C.

| ID | Failure | What happens | Hazard it leaves | Mitigation and status | Bench |
| :--- | :--- | :--- | :--- | :--- | :--- |
| F1 | **Power loss** (pack, BMS cut, fuse, connector) | The knees run the lowering from the reserve: 30°/s to 90°, 2 s hold, 10°/s to 135°, then a disable frame, then the leg-branch cut; the heat throttle and shed cap are lifted from 30° (up to 7.0 N·m, at most 10 s), as in every lowering but the operator's | The reserve is the only power for 8.67–9.02 s; at some sizes the 135° margin is only 1.09–1.15× (M, HD-S) | Craig accepted the thinner margin (12:13 AM PT); bank sizing 24.8–28.5 F on 6S `[doc]` | B28 |
| F2 | **Kill switch pressed** | Non-leg loads dead by hardware; legs lowered from the reserve; leg-branch cut at 135° or at the 15 s hardware watchdog | the legs' 9 s of motion near people | section 9; the E-stop requirement | B30, B39 |
| F3 | **BMS trip** | Contactor opens; reserve runs the lowering | as F1; no wire carries the trip yet (`readBmsTrip()` returns false): the power-sense input sees the pack vanish | power sense GPIO 21 (fail-safe) | B31, B32 |
| F4 | **CAN loss of one knee** (50 ms without a 0x29 frame) | **Both knees lower, in sync**, on the controlled lowering profile with the lifted window; the arm-lift interlock stays active; no leg cut (Craig's decision 2026-12-10 1:46 AM PT, replacing 12:23 AM PT "only the faulted knee lowers") | The listing to the lowered side (leg-length difference 61–172 mm, section 7) is what the 1:46 AM PT decision removes: both legs shorten together. What the faulted driver does with no command is unmeasured: a driver that goes limp makes it sag; one that holds its last target might resist the lowering | Test on a gantry only; keep the caller from commanding a gait while either knee lowers (conservative; firmware change for the firmware job); B32 step k measures the driver's timeout | B32 |
| F5 | **CAN loss of both knees, bus-off or failed sends** | Lowering of both knees from the last known state, with no read-back: timed end, disable 0.5 s after the profile, 15 s watchdog | the knees cannot be commanded at all: only the drivers' own behaviour acts | the hardware watchdog and the kill switch; B32 | B32 |
| F6 | **Over-temperature** (NTC at 83 °C, driver codes 1 and 6) | Both knees lower (Craig: lower, not hold) to 135° with the lifted window; the winding estimate only derates | the lowering itself heats the knee: it ends at most 95.2 °C (96.2 °C all-slow bound), 3.8–4.8 °C under the driver's 100 °C (section 6.5); the kill-switch current on the pack is at most 15.8 A (`docs/DECISIONS.md`) | the 83 °C trigger; a hot start can still coincide with the arms-with-payload peak (62.6–67.4 A on the pack in that conservative sum, above the 60 A HD-S limit: the arm shedding steps act first) | B32 (q), (r), B37 |
| F7 | **Kill or power sense wire breaks** | Reads LOW = trip, 3 reads (30 ms): the knees lower at once | nuisance lowering; on the bench the pins must be wired or tied to 3.3 V or the knees lower immediately | fail-safe by design | B32 |
| F8 | **Main loop hang or crash** | The 15 s hardware watchdog forces the full leg cut; before it, the knees hold or follow the last command | up to 15 s of an uncontrolled knee, and then a fall from the stance (section 7) | the hardware watchdog (part TBD); a firmware watchdog that starts the lowering (firmware job's call) | B30 |
| F9 | **Joint soft limits absent** | Any command may run a joint into its stop at no-load speed (H1) | the run-away peaks of section 4 | write the limit table (the generated block of `docs/mechanical/JOINT_STOPS.md` section 3.4); B36 | B36 |
| F10 | **Wrong or missing knee calibration** | The knees stay off until a valid bench calibration (`docs/overview/SYSTEMS_SPEC.md` 16.4) | a robot that cannot stand | enable gated by calibration | B32 |
| F11 | **Torque limit not set on the servos** | Dynamixel PWM and Current Limit, Feetech torque limit left at their defaults | full stall force at every joint (section 4) | set before the first command, start at about 20 % of rated (`docs/build/BUILDERS_GUIDE.md` gate 5) | gate 5 |
| F12 | **Stage-2 keeper released while loaded** | The release is gated to supported postures (`docs/overview/SYSTEMS_SPEC.md` 16.7a); the lowering is never clamped by the 100° limit | a sudden step in the spring load | `KneeAk45::updateStage2()` gates; the release sensors are TBD | B29 |
| F13 | **Remote command** | see H14 | motion on a remote command | no remote enable of torque | review |

## 9. The kill switch and the full-robot E-stop requirement

### 9.1 What exists

Craig's spec (item 8): a physical hardware kill switch on the torso, independent of firmware and the three controller lines. Craig's 11:23 PM PT decision made it a controlled stop (stop category 1 by analogy for the legs, category 0 for everything else): on a press the non-leg loads (SBC, arms, hands, head and face, the 6 V branches) are cut at once through a contactor in their feeds; the leg branches and the logic converter stay on the reserve and run the lowering; the leg-branch contactor opens at the end; a hardware max-time watchdog forces the full cut at 15 s; a separate manual service disconnect removes everything, the bank included (`docs/overview/SYSTEMS_SPEC.md` section 8, `docs/mechanical/GAIT_GAP_PROPOSAL.md` section 14.4). `docs/build/BUILDERS_GUIDE.md` gate 1 notes that **no drop-time figure exists for the full robot**; the 200 ms in `docs/build/PHASE0.md` is for the Phase 0 heater coupon only (a different device) and is not used here. B30 carries two figures of 0.1 s `[none]` (non-leg branches dead, service disconnect) that are not derived from anything; the requirement below replaces them (Jade's call).

### 9.2 Requirement (Jade's call for Craig's review; every figure an estimate until B39 is run)

Time zero is the moment the kill switch contact starts to open (or, for the service disconnect, its handle moves), measured with a scope on the switch contacts and each branch.

| ID | Requirement | Figure | Derivation |
| :--- | :--- | :--- | :--- |
| E1 | Non-leg group contactor main contacts open | **at most 25 ms** | The EV100AAANA group contactor's release time is 10 ms `[doc]` (TE datasheet, read 2026-12-10); 25 ms leaves 15 ms for the switch, the coil-loop decay and the driver. The GV200 main contactor's release time is 12 ms including arc time at the maximum break current `[doc]` (Sensata/Gigavac GV200 sheet, Rev 9; the sheet is for the series, the PWM "M" coil is not listed separately, so B39 measures it) |
| E2 | Every non-leg servo rail (arms, hands, head, the 6 V branches, the SBC) below 10 % of its nominal voltage | **at most 50 ms** | Pinch hazard: an arm driven at no load keeps moving until the rail is gone. MX-64AT shoulder no-load speed 60.2 rpm = 361°/s at the 11.5 V rail `[derived]` (`sim/mujoco/servos.py`); a wrist at 220 s mm reach moves at 1.39 m/s (S) to 1.80 m/s (L, HD). In 50 ms that is **69–90 mm, less than one link length** (110 s = 110–143 mm). The earlier 0.1 s would allow 139–180 mm, more than one link length at every size. 50 ms is the largest round figure that keeps the extra travel under one link length; it is also 4–5 times the contactors' release times. |
| E3 | Leg supply continuity: no interruption of the leg branches at the changeover to the reserve | **at most 10 ms**, and the knee driver input never below 15.0 V and the leg converter input never below their 10 V minimum | Fall hazard: a gap t lets the CoM free-fall ½ g t²: 0.49 mm in 10 ms; 1 mm is 14 ms. The knee driver's working range starts at 15 V `[doc]` |
| E4 | First lowering command sent to a knee | **at most 50 ms** after time zero | `SENSE_DEBOUNCE_LOOPS` 3 × `CONTROL_PERIOD_MS` 10 ms = 30 ms, plus up to one loop (10 ms) of phase and 10 ms of CAN `[derived]`. The knees hold the stance until then; in 50 ms the CoM would free-fall 12 mm if unsupported, which they are not |
| E5 | Safe state: both knees at 135° ± 3°, knee torque off and the leg-branch contactor open | **at most the planned profile + 0.55 s**: S 9.22, HD-S 9.38, M 9.38, HD-M 9.52, L 9.53, HD 9.57 s; hard cap 15 s | The profile is 8.67–9.02 s `[doc]`; 0.5 s is the firmware's grace (`LOWER_DONE_GRACE_MS`) and 0.05 s is E4. The 15 s hardware watchdog is the backstop: **in B39 the full cut must come from the knees reaching 135°, not from the watchdog**, or the test fails |
| E6 | Service disconnect: all power, including the reserve bank, removed | **at most 50 ms**; bank below 5 V in 60 s | Same 50 ms as E2. With all power gone the robot is limp and falls in 0.21–0.25 s (section 7): use it only for fire or maintenance, with the robot on the gantry or already seated (Jade's call) |
| E7 | Firmware independence | the kill switch, the non-leg contactor, the leg contactor and the 15 s watchdog work with the MCU and SBC powered, hung or off | Craig's spec; B39 repeats E1–E5 with the firmware stopped on purpose |

**Why one figure is not enough.** A single "drop time" would hide the real hazards: the arms must be dead within a link length of travel (E1, E2), but the legs must not be dead at all until they are down (E3–E5). The legs' "drop" is the lowering time, and the figure that matters for a fall is E3.

### 9.3 Failure modes of the kill switch itself (H13 neighbours)

- **Two series main contactors (second series contactor added; Jade's call for Craig's review, conservative option, resolved by the parent relay of 1:21 AM PT).** The GV200 alone can weld, and then the switch does nothing to the pack side. A **second normally-open DC contactor of the same rating class** (continuous and DC break at least 125 A, as `docs/overview/SYSTEMS_SPEC.md` section 8 asks of the GV200) is added **in series with the GV200 on the battery main feed, on the pack side of the reserve-bank tap**, so opening either one disconnects the pack while the reserve bank still feeds the legs for the lowering. Both coils are held through the same kill-switch loop, the full-cut chain and the service disconnect, so no firmware is in the path, and each contactor's auxiliary contact reports its state to the firmware and the BMS. The part, its volume in the pod and its DC break rating are for the fabricator (section 12). Until the second contactor is fitted, the auxiliary-contact detection of a weld plus the fuse and the service disconnect are the only means (the earlier position).
- **Switch rating.** The kill switch carries the coil current (3.6 A pick-up at 25.2 V for the GV200 coil `[doc]` `docs/electrical/POWER_6S.md` section 5); its DC rating is TBD (B24 checks it).
- **Reachability.** Fit it where an operator at the clear-zone edge can reach it without reaching over the robot; a second, tethered switch for the gantry sessions is the fabricator's choice.
- **Reset.** One-way until manually reset; the firmware cannot re-enable it (`docs/overview/SYSTEMS_SPEC.md` section 8).

## 10. Verification matrix

| Hazard | Verified by |
| :--- | :--- |
| H1, F9 | B33 stop angles, B34 stop impact and pads, B35 clearance with skin, B36 soft limits and coupled limits |
| H2 | B2 (spring rate and preload), B7 (knee pin), B29 (release and re-arm) |
| H3 | B19, B20, B21, B23 |
| H4, H5, H6, H7 | B24 (BMS, contactor, pack, E-stop switch), B31 (BMS trip), B27 (current limit), B30 (bank discharge) |
| H8, H17 | B37 (skin surface), B32 (knee thermal), B9, **B40** (torso and pod cut-off) |
| H9, H11, F1–F6 | B28 (lowering), B30 (kill switch), B32 (CAN and thermal), **B39** (full-robot E-stop), G1 (harness check) |
| H10 | B9 (weigh-in), G1 |
| H12 | B32, B28, B36, B27, B39 |
| E1–E7 | **B39** |
| Second series contactor (9.3) | **B40** (c) |

## 11. Safe first power-up

Follow the gates of `docs/build/BUILDERS_GUIDE.md` section 7 in order (gate 0 inspection, gate 1 E-stop, 2 rails, 3 controller lines, 4 servo IDs, 5 first motion, 6 docking, 7 skin). Add these conditions; a gate is passed only when its list is done.

**P0. People and place.** Two people, one at the kill switch. Fire-safe surface, no combustibles within 1 m, a rated extinguisher and a way out. The clear zone of section 7. Both read this file. Rings, watches and loose sleeves off.

**P1. Before any power (gate 0).** The harness check G1 done and the robot hanging, feet off the floor. Pack disconnected. Every fuse out of the branch inputs. Joint stops and pads fitted (B33). The sense wires for the kill switch (GPIO 15) and the power loss (GPIO 21) wired, or tied to 3.3 V on the bench, so the knees do not lower at once.

**P2. Bench supply only (gates 1–3).** Current-limited supply, not the pack. Gate 1: run **B39 steps 1–3** (the contactor and the non-leg timing) before anything moves. Gate 2: one converter fuse at a time. Gate 3: firmware on with the servos unplugged.

**P3. One servo at a time (gate 4).** Torque limits set before the first command (F11), about 20 % of rated. Hands off the limb while a servo is powered.

**P4. First motion in the harness (gate 5).** Limited torque; a few degrees at a time; the knee on its stop first; the knee temperature logged. The knees stay disabled until the bench calibration is written (F10). Soft limits loaded before any move that could reach a stop at speed (F9). Do not walk.

**P5. Knee and lowering tests.** B32 on the gantry; B28 and the CAN-loss tests (F4) on the gantry only. Watch the leg-length asymmetry.

**P6. Full-robot E-stop (B39).** Run all of B39 on the gantry with the legs loaded, with the firmware running and again with it stopped.

**P7. Standing on the floor.** Only after P2–P6 pass and the temperature log is clean: the stance target only, the gantry slack set to catch a fall, nobody inside the clear zone. After a fall, stop; inspect the frame, the pins and the pack.

**P8. Charging and skin (gates 6 and 7).** Only after the above; charge attended; the skin goes on last and temperatures are re-logged.

**Stop rule.** Stop at the first anomaly: smell, smoke, a hot pack, a servo that does not follow, an unexpected move, a contactor that chatters. Press the kill switch first, then investigate.

## 12. For the fabricator (not Craig's items)

- The gantry or harness rig rated for at least 3 kN with 25 mm of slack, and the torso and pelvis hard points it hangs from.
- A second tethered kill switch for gantry sessions, and the switch's DC rating at 25.2 V.
- The reserve bank's bank-feed fuse **F_BANK, 30 A on 6 AWG** (Littelfuse 297 MINI 30 A: 26 / 24 / 22 / 20 A allowed at 20 / 40 / 60 / 80 °C, against the 18.5 A worst lifted-window current; `docs/DECISIONS.md`, about 1:15 AM PT entry; the fuse PCB and reserve-bank job resized it so it cannot open during a lowering). This is the bank short-circuit protection; the discharge resistors, the bleeder switch and the indicator stay (`docs/mechanical/GAIT_GAP_PROPOSAL.md` 14.4).
- A **second main contactor in series with the GV200** (section 9.3): same rating class, continuous and DC break at least 125 A, its DC break rating at 17–25 V, its mass and its volume in the rear pod to be found.
- A cord, ferrule and crimp rated for at least 2× the 135° latched tension (section 6.3): **S 182, HD-S 151, M 222, HD-M 551, L 719, HD 708 N**.
- A cord and drum cover at the knee; covers for the pod bus bars and the contactor terminals.
- The prospective short-circuit current of the packs and the GV200's DC break rating at about 17–25 V and 125 A (questions already on the fabricator list in `docs/electrical/POWER_DIST_FIT_OPTIONS.md`).
- Cell storage and charge data from the P50B datasheet; carrier rules for the 108 and 216 Wh packs; a charging container.
- Safety data sheets for the resin, Dragon Skin, PureTemp 37 and any adhesive.
- The scope, switch and rail probes for B39.
- Two temperature sensors for the torso and pod cut-off (section 6.6): one on the inner face of the torso skin, one on the pod back face.

## 13. Open items and Craig's list

**Jade's calls for Craig's review (made, easy):** the severity × likelihood scale and the acceptance rule (section 3); the CoM height of 0.6 H for fall energy (section 7); the 1 m clear zone and the 15 kg one-person limit; the harness rating of 3 kN (2 kN before the 40.82 kg cap) and 25 mm slack; the E-stop requirement E1–E7 with 25 ms, 50 ms, 10 ms, 50 ms and the per-size profile + 0.55 s (section 9), replacing the two 0.1 s figures of B30; using the GV200 auxiliary contact to detect a welded contact; the cord rating for the 135° latched load; "run CAN-loss tests on the gantry only"; the fault-threshold rule of section 6.5 (3 °C under the driver limit, kept); the "do not lift an unpowered robot out of the seated crouch" rule.

**Resolved by the parent relay of 1:21 AM PT (all logged as Jade's call for Craig's review, conservative option):**
1. **Bank short-circuit protection: resolved.** The fuse board job resized the bank-feed fuse F_BANK to 30 A on 6 AWG so it cannot open during a lowering (`docs/DECISIONS.md`, about 1:15 AM PT entry). Section 12.
2. **Second series contactor: added.** Section 9.3; the part is in section 12.
3. **Torso and pod temperature: the 30 min session limit plus a torso temperature cut-off.** Section 6.6 gives the sensor locations and the thresholds against the 41 °C cap, as a requirement for the firmware job.
3a. **Pod back face at 7.7 W (45–51 °C):** covered by the pod sensor of section 6.6; a coil economiser or PWM stays a fabricator and thermal-job item.
4. **One-knee CAN loss: Craig's decision 2026-12-10 1:46 AM PT** (replaces 12:23 AM PT): both knees lower, in sync. Tests on a gantry only (F4).

**Firmware requirements (for the firmware job, which owns the code; not implemented here):**
- **FR-1 Torso and pod temperature cut-off.** Read the torso skin sensor and the pod back-face sensor. At **38 °C** on either: warn (log and indicate) and block the start of a new session. At **39 °C** on either, or at **30 min** of powered session, whichever comes first: shed the non-essential heat loads and start the controlled lowering to 135° (the same lowering as the over-temperature fault, lifted window included); do not restart until both sensors read below 36 °C. Sensor fault (open or short): treat as over the threshold. Values in section 6.6.
- **FR-2 Session timer.** Count powered time from the pack or the bench supply coming up; reset only when both skin sensors read below 36 °C after a cool-down.
- **FR-3 Second contactor state.** Read the auxiliary contacts of both main contactors and report a welded contact (commanded open, contact closed) to the log; no firmware action opens a contactor in the kill path.
- **FR-4 One-knee CAN loss.** Craig's decision 2026-12-10 1:46 AM PT (replaces 12:23 AM PT): both knees lower, in sync, on the controlled lowering profile with the lifted window, and the arm-lift interlock stays active. Keep the caller from commanding a gait while either knee lowers.

**Stale text fixed by this file's 1:21 AM PT follow-up (parent relay):** `docs/build/BUILDERS_GUIDE.md` section 7 gate 1 steps 1 and 3 and its 4S wording (now 6S), and B30's two 0.1 s figures (now 50 ms, matching E2 and E6). **Still stale for its owner:** `docs/thermal/KNEE_THERMAL.md` still says the firmware's 95 °C fault (the thermal job, per the 12:42 AM PT entry); the JOINT_STOPS run-away range in the hand-off message ("0.9–1.9 kN") covers S and M only.

**Open (TBD):** the CoM height; the cell and BMS temperature limits; the packs' short-circuit current; the GV200's DC break rating at pack voltage; ~~the reserve bank's chemistry and part~~ (closed: one 10S string of BCAP0350 supercapacitor cells, `docs/DECISIONS.md` 2026-12-10 about 2:20 AM PT, item 3; cell price and balancing board stay TBD for the fabricator); the joint soft-limit table in firmware; the knee run-away loads and the HD-S and HD-M run-away loads; all bench results (every row of B39 is blank).
