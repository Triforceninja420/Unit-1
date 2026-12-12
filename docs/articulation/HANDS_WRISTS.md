# HANDS_WRISTS.md — fully articulated hands and wrists (full articulation item 2)

Written 2026-12-10 by Jade (JAD-83) for Craig. **Status: designed on paper and drawn as concept CAD; nothing built or measured.** Scope from Craig's chore-roadmap pick 3: tendon-driven hands with touch and force sensing, **key pinch and opposition first**; the 4:05 AM PT concept adds one STS3032 per finger for splay, on tendons (`docs/DECISIONS.md`). Starting point: the V1 tendon hand of `docs/mechanical/HANDS.md` (15 STS3032 per hand in the torso pack, closed tendon loops in Bowden sheaths, plus the opposition axis of section 10, IDs 72 / 73) and the three-STS3032 wrist of `docs/mechanical/ARM_WRIST.md`. Numbers: `bom/articulation.py` (generated block below). CAD: `cad/finger_splay.scad`. Primary configuration: the full silicone body.

**One change of direction to confirm.** `docs/mechanical/HANDS.md` section 8 item 5 says no fingertip sensors "may be added". The roadmap pick asks for touch and force sensing, so this page adds them; that HANDS.md line is left as written (not this job's file) and is flagged to be updated once Craig confirms (overview pick 5).

## 1. What changes, in build order

| Order | Feature | Target | Human reference | Mechanism |
| :--- | :--- | :--- | :--- | :--- |
| 1 | **Key pinch** (thumb pad on the side of the index) | size-scaled human force (table below) | Mathiowetz et al. 1985, Arch Phys Med Rehabil 66:69–74: key (lateral) pinch 26.4 lbf men / 17.7 lbf women, ages 20–29, right hand; scaled × robot mass / 84.1 kg, the repo's force rule | the opposition axis of `docs/mechanical/HANDS.md` section 10 swings the thumb across onto the index; its servo moves up from the STS3032 to an **STS3215** with a **10 mm drum** (was STS3032, 6 mm); the index presses against its own splay stop at 0°, so the pinch force goes into the palm, not into a servo |
| 2 | **Opposition** (thumb pad to finger pads) | 0–70° about the axis normal to the palm, as section 10 | AAOS thumb CMC abduction 70° | unchanged geometry (12 mm riser, pin axis); the same STS3215 drives it; pad-to-pad contact is still a bench finding (B26) |
| 3 | **Touch and force sensing** | contact and normal force at five pads per hand | — (no human force-resolution target set; TBD) | one sealed MEMS barometer per fingertip and one in the palm heel (six per hand), cast into the silicone, the TakkTile principle (Tenzer, Jentoft & Howe, "The Feel of MEMS Barometers: Inexpensive and Easily Customized Tactile Array Sensors", IEEE Robotics & Automation Magazine 21(3), 2014); a palm hub reads them |
| 4 | **Finger splay** at the MCP | index, ring, little 0–20° away from the middle finger; middle ±10° | MSD Manual: MCP abduction 25° | one STS3032 per finger in the torso pack (8 per robot), closed tendon loop on a 4 mm drum around a vertical splay pin, 7 mm behind the MCP flexion axis (`cad/finger_splay.scad`) |
| 5 | **Wrist** | flexion 80 / extension 70, radial 20 / ulnar 30, pronation and supination 80 (unchanged, `docs/mechanical/JOINT_STOPS.md`) | AAOS | three STS3032 in the forearm (unchanged); the full-body hand pushes wrist flexion past its rating at L and HD (pick 6) |

## 2. Key pinch first

The pinch force at the thumb pad is the tendon tension × the drum radius ÷ the thumb-pad lever (45 mm × s, ESTIMATE), after the sheath efficiency 0.5–0.7 of `docs/overview/SCALE.md`. With today's servo and drum the thumb pushes with 1.5–2.7 N rated: about a tenth of a scaled human key pinch. A 10 mm drum on the same STS3032 reaches 2.5–4.6 N. The **STS3215 on a 10 mm drum** reaches 6.7–12.2 N rated and 27.7–50.3 N at stall: the human target (18.3–22.5 N) is inside the stall band, so a full-force key pinch is a short squeeze (seconds, at a raised torque cap), and a sustained hold is about half of it. It costs 35 g per hand and a bigger servo body (45.2 × 24.7 × 35.0 mm, against 23.2 × 12.1 × 28.5 mm) in the torso pack, and the line takes 324 N at the servo's stall: the firmware torque cap (register 0x30, as for the other hand servos) must keep the line under its rating, which is TBD (for the fabricator; E62). STS3215 is already in the design (elbows) on the 6 V rail, so no new part family.

**Why the index stop.** In a key pinch the thumb pad presses the radial side of the index's middle phalanx toward the middle finger. That is the direction of the index splay's 0° stop, so the load goes through the stop face into the palm socket (contact at 5.2 mm from the splay axis; about 140 N on the face at a 22.5 N pinch, ESTIMATE) and the index splay servo only holds the finger against the stop.

## 3. Touch and force sensing

- **Sensor.** A sealed MEMS barometer per fingertip (and one under the palm heel for power grasps), potted in the silicone: pressing the pad raises the pressure the sensor sees. The pocket in `cad/finger_splay.scad` (part "tip") is a 3.0 × 3.0 × 1.2 mm envelope on the palmar side, 55 % of the way to the tip, with the flex tail running back into the existing 1.5 mm fingertip wire tunnel of `cad/finger_joint.scad` (already reserved for "fingertip sensor wiring"). The thumb pad gets one too, so the key pinch force is measured where it acts.
- **Why this principle** (Jade's call for Craig's review): it needs no stretchable electronics, works under the full-body silicone that is already there, and reads a force, not only a touch. The cast skin thickness over the port changes the response, so the calibration is per finger (B62).
- **Force.** The pad sensors give normal force at the pads. Tendon force stays inferred from the servo load (duty) and current, as today; there is no tendon load cell.
- **Wiring and controller.** A palm hub (one small microcontroller per hand, ESTIMATE 5 g with its board) reads the six sensors and answers on STS bus B as one more device per hand (proposed IDs 82 left, 83 right; Jade's call), so the wrist carries three more wires (6 V, ground, bus), not six sensor lines. The hand controller adds a contact rule on the pad force (stop on pad force, keep the duty-and-lag rule as a backup).

## 4. Finger splay

- **Mechanism** (`cad/finger_splay.scad`): each finger's palm clevis becomes a socket holding a vertical splay pin (13 RW tube, the stock pin). A yoke turns on it: a 4 mm tendon drum on the bottom stub of the pin, and two cheeks that carry the existing MCP flexion pin 7 mm forward. The proximal phalanx is unchanged.
- **Tendons stay put.** The finger's six flexion lines cross the splay axis in a 1.4 mm slot at x = 0, stacked in depth, between the two pin stubs, so splaying changes their length by almost nothing (a line 0.7 mm off the axis changes by 0.24 mm over 20°, ESTIMATE).
- **Stops.** Index, ring and little: 0° (on the middle-finger line) and 20° away from the middle finger. Middle: ±10°. The flanks of the yoke tongue hit stop faces in the socket at 5.2 mm radius.
- **No collisions in the fan.** With the 13 mm palm pitch and 1 mm gap, index +20, ring −10 and little −20 leave 1.1 mm between the middle and ring bases and 1.5 mm between the ring and little bases at the palm (checked in the "hand_fan" part); the firmware keeps the fan order (no finger splays toward a neighbour that is not already further out).
- **Drive.** STS3032 rated 0.147 N·m on the 5 mm spool gives 14.7–20.6 N at the drum after the sheath, so 0.059–0.082 N·m at the splay joint (1.2–1.6 N sideways at the fingertip, 51 mm out), and about 830 deg/s no-load. The design speed is 200 deg/s.
- **Skin.** The full-body hand layer bridges the fingers as a web; at 20° the fingertips open 17.4 (S) to 22.7 mm (L, HD) apart. The web pattern needs slack folds between the fingers (the "skin_web" line in the mass table); if the web is cast tight it fights the splay servo.

## 5. Numbers (ESTIMATES)

<!-- articulation.py BEGIN HANDS_WRISTS.md (generated by bom/articulation.py; do not edit by hand) -->

**Key pinch force at the thumb pad, N (rated – stall, at sheath efficiency 0.5 – 0.7), against the size-scaled human key pinch** (Mathiowetz 1985 men / women mean x robot mass / 84.1 kg, the repo's force rule).

| Size | Target N | Today: STS3032, 6 mm drum (rated / stall) | STS3032, 10 mm drum | STS3215, 10 mm drum (recommended) | STS3215 tendon at stall N | Joint no-load deg/s |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 18.3 | 2.0–2.7 / 5.9–8.2 | 3.3–4.6 / 9.8–13.7 | 8.7–12.2 / 36.0–50.3 | 324 | 126 |
| HD-S | 19.4 | 1.8–2.6 / 5.5–7.7 | 3.0–4.3 / 9.1–12.8 | 8.1–11.4 / 33.4–46.8 | 324 | 126 |
| M | 19.6 | 1.7–2.4 / 5.1–7.2 | 2.8–4.0 / 8.5–11.9 | 7.6–10.6 / 31.3–43.8 | 324 | 126 |
| HD-M | 21.6 | 1.6–2.2 / 4.8–6.7 | 2.7–3.7 / 8.0–11.2 | 7.1–10.0 / 29.4–41.1 | 324 | 126 |
| L | 20.9 | 1.5–2.1 / 4.5–6.3 | 2.5–3.5 / 7.5–10.6 | 6.7–9.4 / 27.7–38.7 | 324 | 126 |
| HD | 22.5 | 1.5–2.1 / 4.5–6.3 | 2.5–3.5 / 7.5–10.6 | 6.7–9.4 / 27.7–38.7 | 324 | 126 |

**Wrist flexion holding the hand level with the full-body hand layer (STS3032, rated 0.147 N.m).**

| Size | Hand g (with splay yokes and sensors) | of which hand layer g | Wrist torque N.m | of the STS3032 rating | Stage (Craig pick 6) | of the rating at the stage (x ratio x 0.95) | Wrist no-load deg/s | Payload left at rated, g (at 0.75 hand length) | Fingertip opening at 20° splay mm |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 142 | 13 | 0.061 | 41 % | none | 41 % | 666 | 135 | 17.4 |
| HD-S | 179 | 16 | 0.082 | 56 % | none | 56 % | 666 | 95 | 18.8 |
| M | 204 | 20 | 0.100 | 68 % | none | 68 % | 666 | 64 | 20.1 |
| HD-M | 251 | 24 | 0.131 | 89 % | 1.5:1 | 63 % | 444 | 100 | 21.4 |
| L | 282 | 28 | 0.156 | 106 % | 1.5:1 | 75 % | 444 | 64 | 22.7 |
| HD | 293 | 28 | 0.162 | 110 % | 1.5:1 | 77 % | 444 | 57 | 22.7 |

**Where the hand actuators sit (Craig 5:35 PM PT, picks 1 and 2; chest tables in CHEST_AND_ARMS.md, numbers in HAND_DESIGN.md section 11 and Table 7).** Chest pack, except four power flexors in the pelvis bay at M and 2 / 3 / 2 STS3032 per upper arm at HD-M / L / HD; no forearm slots. The wrist payload and pinch figures above are unchanged by it.

<!-- articulation.py END HANDS_WRISTS.md -->

**Reading the wrist table.** With the full-body hand layer and the splay yokes and sensors, holding the hand level takes 40 % (S) to 108 % (HD) of the wrist-flex STS3032's rating. At L and HD there is nothing left for a payload at rated torque; at HD-M 24 g. Pick 6 in the overview: a 1.5:1 wrist-flex stage at HD-M, L and HD [recommended], or an STS3215 there (it does not fit the forearm section drawn today; `docs/mechanical/ARM_WRIST.md`).

## 6. Mass and centre of mass

Per robot: 8 splay STS3032 (160 g) and the two STS3215 swaps (+70 g) sit in the torso pack (on the chest after the pod split, so they turn and bend with the spine). In the hand itself only the yokes, sensors, hub, wiring and the skin web are new (about 20–25 g per hand, ESTIMATE; the hand masses with them are in the wrist table), so the arm's CoM moves out a little toward the hand (not computed; small). The added total per size is in the overview.

## 7. Interference, bus and packaging

- **Sheath bundle across the wrist** grows from 16 closed loops per hand (15 joints plus opposition, 32 lines) to 20 loops (40 lines), plus the three hub wires: 25 % more bundle across the forearm roll and the wrist (`docs/mechanical/JOINT_STOPS.md` already flags the bundle twist and bend). Bench B63.
- **Torso pack**: +4 STS3032 and the larger STS3215 per hand: +63.1 cm³ of servo body per hand (4 × 8.0 cm³ for the splay servos plus 39.1 − 8.0 cm³ for the STS3215 swap), to be found in the chest pack (E61, the same torso packaging re-check as the spine).
- **STS bus B** carries 43 servos in B16's frame estimate (309 bytes), 45 with the opposition servos; the splay servos make 53, and the palm hubs two more devices to poll. At the hand's 7 data bytes per servo (`docs/mechanical/HANDS.md` section 6) one SYNC WRITE of 53 servos is 8 + 53 × 8 = 432 bytes, 4.32 ms against B16's 3.7 ms limit. A second hand bus (split per hand) is the likely fix (overview pick 7).
- **IDs** 74–81 proposed for the eight splay servos (next free after 73).
- **Round 2 (Craig, 5:04 and 5:23 PM PT).** Pick 7: each hand gets its own STS bus on a hand node (`docs/mechanical/HANDS.md` section 6). The nodes sit on bus B as IDs 82 / 83 and run `HandController` locally. Each hand bus carries 20 servos (168 bytes, 1.68 ms) at HD-M, L and HD, against B16's 3.7 ms. Bus B drops to about 2.3 ms (bench B70). Pick 11, at S, HD-S and M: each long finger's DIP is coupled to its PIP at 0.9, and one splay servo per arm sits in the upper arm and spreads all four fingers through a fan (only one fits there; Craig approved this at 5:40 PM PT, overview pick 13). That gives 13 servos per hand bus (112 bytes, 1.12 ms), 26 hand servos in all, 24 in the chest, and 4 fewer sheath loops per hand across the wrist. Pick 6: a 1.5:1 wrist-flex stage at HD-M, L and HD (table in section 5). Touch sensors are in (pick 5). Packaging and the build per size: `docs/articulation/CHEST_AND_ARMS.md`.

## 8. Controller impact

New joints per hand: 4 splay. The grip library gains a key pinch (thumb onto the index side, index at its 0° splay stop), a spread hand, and a pad-force stop. Grasp planning stays joint-space; the pad forces replace motor duty as the primary contact signal. The thumb's STS3215 needs its own torque cap and speed limit (it is stronger than the joints around it).

## 9. For the fabricator

Sensor part and its flex tail, potting and the cast skin over the port; the palm hub board; the splay pin stubs and the drum line anchor; the STS3215 drum and the line for 324 N (or the torque cap that keeps it under the line's rating); the sheath seats for the new loops at the wrist face; the torso-pack brackets for the splay servos. Bench: docs/articulation/ARTICULATION_BENCH.md B62–B63.
