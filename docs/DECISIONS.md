# Decisions made for Craig (2026-12-09)

Running list, one line per call I made while Craig was away. Easy calls are decided and recorded here. Hard calls (locked items, safety-relevant power changes, new actuator classes, money) take the most conservative option and are marked **PROPOSED — needs Craig sign-off**. Each phase appends to this file.

## Craig-decided (2026-12-09)

These are Craig's own decisions, not mine and not PROPOSED.

| Ref | Decision | Where applied |
| :--- | :--- | :--- |
| t310u | 7 DoF per arm; 12 V shoulder servo; hand servos in a torso pack; stronger knee servo (pending sim) | commit C |
| t320u | **Mass limit raised from 3.5 kg to 15 kg (about 33.1 lb).** The earlier instruction to flag systems mass above 3.5 kg is superseded. The knee servo call stays PENDING the Phase 3 sim. Phase 3 checks the leg joints at the full skin-on estimated total, not at the cap, and flags any leg servo other than the knees that falls short | README, DESIGN, SCALE, LOCKS, FRAME |

## Decided

| Phase | Decision | Why |
| :--- | :--- | :--- |
| C | Shoulders (all 3 joints per arm): STS3250, 12 V | only stronger 12 V serial servo in the same body size; spec in docs/SCALE.md |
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

## PROPOSED — needs Craig sign-off

| Phase | Item | Conservative default used |
| :--- | :--- | :--- |
| C | Knee servo STS3250 (12 V) | pocket in femur_knee.scad unchanged; PENDING Phase 3 sim |
| C | Rewording of frozen item 2 in docs/LOCKS.md | proposal only, not applied |
| C | Shoulder yaw on the 12 V STS3215 variant, −39 g | not applied |
| E | Pin wall strength (0.305 mm wall, estimate about 287 MPa at the cross-hole) | bench-test one pin before relying on it |
