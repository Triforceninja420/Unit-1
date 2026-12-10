# LOCKS.md — Unit-1 paper locks — 2026-09-15

Design owned by Craig.
Public kit = bare exposed-frame endoskeleton anyone can build.
This file stamps process. It does **not** change DittoBot geometry. It does **not** mint V2.0. It does **not** license any film character or costume.

## Stacks stay unmixed

| Stack | What it is | Where |
| :--- | :--- | :--- |
| DittoBot Phase 0 / 25 mm | Voxel latch coupons | `DittoBot/` |
| Unit-1 Frame | Public exposed-frame endoskeleton biped. Hobby servos. Open-loop gait | `FRAME.md`, `BUILD.md` |
| Unit-1 Voice | Optional local TTS | `CONSTITUTION.md`, `PHASE0.md` |
| Optional shell | Later cover / adult hang. Does not walk | `OPTIONAL_SHELL.md` |

Do not paste DittoBot coil / EPM / 28.8 N / 40 N into a hip.
Do not paste 32 kg soft-shell mass into the Frame torque box.
40 N is DittoBot docked shear. It is not a safe squeeze and it is not a gait number.

## Already frozen (8) — public kit

1. **Frame first.** Tube + hobby servos + gait table. That is the robot.
2. **Open-loop only** on this coupon. C-3PO wobble is the bar.
3. **Bare mass 8–14 kg.** Flag >16 kg. Light plates < 2 kg after the card.
4. **Ten steps or boom-on.** Boom-on is not a walk claim.
5. **E-stop cuts servo enable.** Software halt is extra.
6. **Likeness is style only.** No official marks, no film-accurate kit claim.
7. **Heavy soft shell does not walk** on these servos.
8. **DittoBot parts stay off the hips.**

## Active-scale locks (Craig, 2026-12-09)

These apply to the 450–600 mm frame in `SCALE.md`. They do not change the frozen items above; frozen item 3 (8–14 kg) is the 160 cm coupon and is unchanged.

- **Mass limit: ≤ 15 kg (about 33.1 lb).** Craig-decided 2026-12-09 (t320u), a hard lock change. Replaces ≤ 3.5 kg (t310u, same day), which replaced 1.2–1.8 kg (`SCALE.md`, `README.md`, `DESIGN.md`). It is a cap, not an estimate: the frame and servos alone are estimated at 3.24–3.68 kg (`SCALE.md`). The brain board, PCM brick, battery, speakers, eyes, jaw, fan and dock magnets count toward it (Craig, t319u). Whether the skin counts follows decision t319u (skin-on is the fully operational condition); the skin mass is TBD until Phase 4.
  - Observation, no change made: 15 kg is above the archived 160 cm coupon's 8–14 kg (frozen item 3, unchanged), for a 450–600 mm frame. Static leg-joint torque scales with total mass, so Phase 3 checks the legs at the estimated total, not at the cap.
- **Arms: 7 DoF per arm** (shoulder pitch, roll, yaw; elbow; forearm roll; two wrist axes). Frame DoF 66, 67 with head yaw.
- **Shoulders on a 12 V serial servo** (Feetech STS3250 class) on a separate fused 12 V rail cut by the same hardware E-stop.
- **Hand servos live in a torso pack**, tendons in Bowden sheaths down the arm.
- Knee servo: stronger 12 V class proposed, **PENDING Phase 3 sim confirmation**. Not a lock yet.
- Gate 6 below still applies: three actuator classes now (STS3215, STS3032, STS3250), brought up one at a time.

## Gates (8)

1. No walk claim on a blank Frame table.
2. No companion claim on this kit. That language lives only in `OPTIONAL_SHELL.md`.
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

## What to do next

1. Cut the Frame. Six or eight servos. Fill the Frame table.
2. Optional plates under 2 kg. Re-run ten steps.
3. Optional polite voice between steps.
4. Optional shell is later and separate. It does not inherit the walk.

## Proposed, not applied (needs Craig)

- Frozen item 2 still names a film character. Frozen text is not edited without Craig. Proposed wording: "**Open-loop only** on this coupon. Wobble is allowed; open-loop stand and shuffle is the bar." (2026-12-09)
