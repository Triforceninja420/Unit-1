# Decisions made for Craig (2026-12-09)

Running list, one line per call I made while Craig was away. Easy calls are decided and recorded here. Hard calls (locked items, safety-relevant power changes, new actuator classes, money) take the most conservative option and are marked **PROPOSED — needs Craig sign-off**. Each phase appends to this file.

## Craig-decided (2026-12-09)

These are Craig's own decisions, not mine and not PROPOSED.

| Ref | Decision | Where applied |
| :--- | :--- | :--- |
| t310u | 7 DoF per arm; 12 V shoulder servo; hand servos in a torso pack; stronger knee servo (pending sim) | commit C |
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
| S | Per-joint rail log: DYNAMIXEL (hips, shoulders, knees) and C018 ankles on 12 V; elbows STS3215 on 6 V (2.2× margin at 1.8 kg·cm static); all STS3032 on 6 V | sourced voltage ranges; see `SYSTEMS_SPEC.md` section 2 |
| S | MX-64 pocket in the femur: bone 31 → 48 mm wide, clevis section kept 31 mm | pin span stays 27 mm |
| S | Knee pin: 5/16 in × 0.065 in wall 304 tube (7.94 / 4.64 mm), replaces 6 RW 5.15 / 4.39 mm | 6 RW estimated about 690 MPa at the cross-hole under 252 N; the new tube about 72 MPa against about 234 MPa yield. Supersedes the E knee-pin row |
| S | Dynamixel pockets drawn as hip and shoulder blocks (3 pockets each, 123.9 × 68.1 × 44.5 mm); axles and links not drawn | servo bodies housed, structure TBD |
| S | Battery 4S1P 5.0 Ah proposed capacity; wire and fuse sizes from stall-current sums (main 2 AWG / 100 A) | sourced ampacity tables, conservative bundled column |
| S | Skin 3 mm body / 5 mm load patches (average 3.4 mm), Dragon Skin 10 | sourced Smooth-On data; no earlier thickness existed |

## PROPOSED — needs Craig sign-off

| Phase | Item | Conservative default used |
| :--- | :--- | :--- |
| C | Knee servo STS3250 (12 V) | SUPERSEDED by the Craig-decided DYNAMIXEL tier (MX-64 drawn); torque PENDING Phase 3 sim |
| C | Rewording of frozen item 2 in docs/LOCKS.md | proposal only, not applied |
| C | Shoulder yaw on the 12 V STS3215 variant, −39 g | moot (shoulder yaw is now XL430) |
| S | XL430 vs MX-64 split per joint: XL430 on hip yaw and shoulder yaw, MX-64 on the rest | MX-64 where weight is carried |
| S | 12 V rail setpoint 11.5 V nominal (XL430 maximum 12.0 V) | below the XL430 limit with tolerance |
| S | MX-64 pocket, hole pattern unverified | envelope pocket plus cover plate; screws TBD |
| S | Hip and shoulder block width 124 mm exceeds human hip width at this scale | layout to be settled in Phase 4 |
| S | Battery 4S1P 5.0 Ah, 3 + 3 power pogo contacts, 100 A main fuse, converter and contactor parts | no parts selected; sourced numbers only |
| S | Eye and jaw servos (4 × STS3032, IDs 68–71) | placeholders; actuation not specified |
| S | MX-64 knee hold torque exceeds the 20 %-of-stall continuous figure (0.66–0.86× on two legs) | PENDING Phase 3 sim and measurement card |
| E | Pin wall strength (0.305 mm wall, estimate about 287 MPa at the cross-hole) | bench-test one pin before relying on it |

## Conflicts with locked specs

The full list (a through m) with resolutions is in `SYSTEMS_SPEC.md` section 10. Resolved by Craig decisions: mass limit, two rails, skin-on, DYNAMIXEL tiers. Open and PROPOSED: gate 6 bring-up order, third controller line and the exhausted ESP32-S3 UARTs, 12 V setpoint against the XL430 maximum, hip and shoulder block width, MX-64 hole pattern, and the MX-64 continuous-torque shortfall at the knee (PENDING the Phase 3 sim).
