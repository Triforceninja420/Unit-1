# LOCKS.md — Unit-1 paper locks — 2026-09-15

Design owned by Craig.
Public kit = bare exposed-frame endoskeleton anyone can build.
This file stamps process. It does **not** change DittoBot geometry. It does **not** mint V2.0. It does **not** license any film character or costume.

## Stacks stay unmixed

| Stack | What it is | Where |
| :--- | :--- | :--- |
| DittoBot Phase 0 / 25 mm | Voxel latch coupons | `DittoBot/` |
| Unit-1 Frame | Public exposed-frame endoskeleton biped. Hobby servos. Open-loop gait | `retired/superseded/docs/FRAME.md`, `retired/superseded/docs/BUILD.md` |
| Unit-1 Voice | Optional local TTS | `retired/superseded/docs/CONSTITUTION.md`, `docs/build/PHASE0.md` |
| Optional shell | Later cover / adult hang. Does not walk | `retired/superseded/docs/OPTIONAL_SHELL.md` |

Do not paste DittoBot coil / EPM / 28.8 N / 40 N into a hip.
Do not paste 32 kg soft-shell mass into the Frame torque box.
40 N is DittoBot docked shear. It is not a safe squeeze and it is not a gait number.

## Already frozen (8) — public kit

1. **Frame first.** Tube + hobby servos + gait table. That is the robot.
2. **Open-loop only on this coupon, the archived 160 cm Frame** (`retired/superseded/docs/FRAME.md`, `retired/superseded/docs/BUILD.md`): hobby servos, gait table. C-3PO wobble is the bar. This item governs that coupon only. The active 450–600 mm scale is **closed-loop** under the active-scale locks below (the sim balance controller, the AK45-10 knees over CAN, the IMU), and this item does not apply to it.
3. **Bare mass 8–14 kg.** Flag >16 kg. Light plates < 2 kg after the card.
4. **Ten steps or boom-on.** Boom-on is not a walk claim.
5. **E-stop cuts servo enable.** Software halt is extra.
6. **Likeness is style only.** No official marks, no film-accurate kit claim.
7. **Heavy soft shell does not walk** on these servos.
8. **DittoBot parts stay off the hips.**

## Active-scale locks (Craig, 2026-12-09)

These apply to the 450–600 mm frame in `docs/overview/SCALE.md`. They do not change the frozen items above; frozen item 3 (8–14 kg) is the 160 cm coupon and is unchanged.

- **Mass limit: ≤ 40.82 kg (90 lb).** Craig-decided 2026-12-10 at 3:02 PM PT, a hard lock change, all sizes ("it's heavier but this thing is supposed to walk on its own anyway"); margin at the complete high end S 25.15, HD-S 24.21, M 24.01, HD-M 22.32, L 22.88, HD 21.53 kg; re-checks before any added mass: `docs/OPEN_FLAGS.md` B16. Replaces ≤ 27.2 kg (60 lb), Craig-decided 2026-12-09 at 10:22 PM PT, which replaced ≤ 15 kg (t320u, earlier the same day), which replaced ≤ 3.5 kg (t310u), which replaced 1.2–1.8 kg (`docs/overview/SCALE.md`, `README.md`, `docs/overview/DESIGN.md`). It is a cap, not an estimate: the frame and servos alone are estimated at 4.48–4.93 kg and the full skin-on estimate at 7.25–8.95 kg (`docs/overview/SCALE.md`, `docs/overview/SYSTEMS_SPEC.md`). The brain board, PCM brick, battery, speakers, eyes, jaw, fan and dock magnets count toward it (Craig, t319u). The skin counts too: skin-on is the fully operational condition (t319u); its mass is estimated in `docs/overview/SYSTEMS_SPEC.md`.
  - Observation, no change made: the earlier 15 kg limit was above the archived 160 cm coupon's 8–14 kg (frozen item 3, unchanged), for a 450–600 mm frame. Static leg-joint torque scales with total mass, so Phase 3 checks the legs at the estimated total, not at the cap.
- **Arms: 7 DoF per arm** (shoulder pitch, roll, yaw; elbow; forearm roll; two wrist axes). Frame DoF 66, 67 with head yaw.
- **Servo tiers (Craig-decided, t322u, t323u): Dynamixel XL430 or MX-64 only on hips, shoulders and knees**, on a third controller line (Dynamixel data only, power from the 12 V rail). STS3032 on fingers, toes, hands, wrists, forearm roll and head; STS3215-class on the remaining leg joints (ankles, C018 at 12 V) and elbows. The STS serial bus stays (not PWM). The XL430 / MX-64 split per joint is Craig-approved (t327u).
- **Hand servos live in a torso pack**, tendons in Bowden sheaths down the arm.
- **Control: closed-loop on the active scale** (restates the decided design; no new limit, and no frozen item changed). The sim balance controller, the AK45-10 knees over CAN with driver feedback and the IMU are all closed-loop. Frozen item 2's open-loop rule is the archived 160 cm coupon's only. The gates below (no walk claim on a blank Frame table, unattended gait off, and the rest) are unchanged. (Craig authorized this wording, 2026-12-10 12:35 AM PT.)
- Knee servo: Dynamixel by Craig's decision (MX-64 drawn). Phase 3 / 5 sim: stall and continuous duty pass with the straighter stance (y = −212 mm, 29.95°) and the passive spring assist (Craig-approved, t331u; `docs/sim/SIM_RESULTS.md`).
- **Emergency stop (Craig's spec, t317u item 8):** a physical kill switch on the torso cuts all power, independent of firmware and of all three controller lines. **Revised by Craig's decision of 2026-12-09 11:23 PM PT: the kill switch is a controlled stop (like stop category 1 of IEC 60204-1), not an instant cut (category 0).** On a press, all non-leg loads (SBC, arms, hands, head and face, 6 V toe/arm branches) are cut at once; the leg branches (hips, knees, ankles) and the logic converter stay powered from the reserve bank and run the controlled lowering of the knees to the seated crouch; then a full cut, forced by a hardware watchdog at 15 s at the latest. A separate **manual service disconnect** (Jade's call for Craig's review) cuts everything instantly, including the reserve bank, for maintenance and fire. Frozen item 5 ("E-stop cuts servo enable") still holds: the leg servo power is removed at the end of the lowering, and at once by the service disconnect. Details: `docs/overview/SYSTEMS_SPEC.md` section 8 and `docs/mechanical/GAIT_GAP_PROPOSAL.md` section 14.4.
- Two servo rails only, 6 V and 12 V (Craig-decided, t319u); no separate 6.0–7.4 V rail. Battery ~~4S or larger~~ **6S pack (18.0–25.2 V; Craig 2026-12-09 11:37 PM PT; `docs/electrical/POWER_6S.md`)**. Skin-on is the fully operational condition.
- Gate 6 below still applies: new actuator classes now include Dynamixel (XL430, MX-64) and the C018 ankle servo alongside STS3215 and STS3032, brought up one class at a time (order in `docs/overview/SYSTEMS_SPEC.md`). STS3250 is no longer in the design.

## Gates (8)

1. No walk claim on a blank Frame table.
2. No companion claim on this kit. That language lives only in `retired/superseded/docs/OPTIONAL_SHELL.md`.
3. Childlike sculpt/voice is not a variant of either stack.
4. Gait loop must not wait on a cloud API.
5. Skills / voice packs cannot override E-stop.
6. One new actuator class at a time until fuse / stall A is on the card.
7. Unattended gait is off.
8. Community voxel / V2.0 molecular paper stays in DittoBot.

## Explicitly not locked

- Exact servo brand
- Exact tube size (2020 vs 25 mm)
- Official costume accuracy
- Closed-loop balance
- ISO robot cert
- Soft-shell SKU

## What to do next (160 cm coupon plan)

1. Cut the Frame. Six or eight servos. Fill the Frame table.
2. Optional plates under 2 kg. Re-run ten steps.
3. Optional polite voice between steps.
4. Optional shell is later and separate. It does not inherit the walk.

## Applied edits to frozen text

- **Frozen item 2 reworded, 2026-12-10 12:35 AM PT (Craig authorized; logged in `docs/DECISIONS.md`).** Old text: "Open-loop only on this coupon. C-3PO wobble is the bar." The coupon meaning is kept; the wording now names the archived 160 cm Frame coupon and says the active scale is closed-loop. No other frozen item changed. The 2026-12-09 proposed wording that dropped the film character is superseded and was not used.
