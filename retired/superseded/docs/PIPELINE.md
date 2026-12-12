# PIPELINE.md — industrial Unit-1: talk first, move honest, chores later

Design owned by Craig. Started 2026-09-17.

This is the followable path for the **industrial hang**
(`INDUSTRIAL.md`): platinum-silicone body, stand-locked skeleton,
12 V heat, local brain.

It is **not** the public Frame kit. The Frame already shuffles at 8–14 kg
(`FRAME.md`, `BUILD.md`). Do not put this 32–38 kg skin on that rail.

House chores are a north-star joke until there is a manipulator, a
balance loop, and a 35 N story that survives a dropped mug. Talk is
near. Assisted motion is near. Free walk and housework are not this coupon.

---

## What “done” means on each lane

| Lane | Honest done | Fake done |
| :--- | :--- | :--- |
| Body | Dressed 32–38 kg, pose 10 min, stand or foot bolts, dry tunnels | “Looks like she could walk” |
| Talk | Phase 0 card: local greeting < 0.7 s, 41 °C coupon, mute, E-stop | Cloud girlfriend app on a phone |
| Heat / touch | Zoned 12 V, skin ≤ 41 °C, FSR log, 35 N halt if anything clamps | Heating rod left in a wet tunnel |
| Motion | W3 hoist-share steps, then a **new** hip class | Shuffle on hobby servos under 35 kg |
| Chores | Not a SKU. Needs hands + walk + human-safe contact on a later chassis | “She can do the dishes” in a README |

No companion claim on a blank `docs/build/MEASUREMENT_CARD.md`.
Adult-only. Operator 18+. Appearance 25+. No childlike sculpt or voice.

---

## The one rule

**Safety MCU owns heat, E-stop, 35 N, motor PWM.**
Voice may announce. Voice may not raise a heater or catch a fall.
Girlfriend session machine is never the gait loop.

---

## Lane A — companion body (industrial SKU)

Follow `INDUSTRIAL.md`. Copy rows onto the card as you go.

| Gate | You do | Pass when |
| :--- | :--- | :--- |
| I0 | Pick Path A (factory platinum + yoga/EVO skeleton) or Path B (shop stainless). Stand exists. E-stop tether exists. Dressed-mass estimate written | Path + stand + estimate on the card |
| I1 | Bare chassis holds pose 10 min. Feet bolt to a plate **or** dedicated stand rated for dressed weight | No knee fold under estimated mass |
| I2 | Skin on. Foam between tube and platinum. Service hatch at nape/back. No exposed steel. Weigh **dressed** | 32–38 kg target, flag >42, hard-stop planning at 50 |
| I3 | Heat + one FSR + voice coupon per `docs/build/PHASE0.md`, then zoned pads 30 min ≤ 41 °C | Card numbers, not vibes |
| I4 | Removable sleeves or washable factory tunnels. Wash + **dry**. 30 min leak-down. Sleeve circuit ≤ 42 °C hardware | Hygiene is a spec |
| I5 | Local brain on-body or umbilical. WAN off until a down-row exists | Cloud is opt-in, not the chassis |

This lane is the sexdoll you can touch, heat, clean, and talk to.
It does not inherit a walk by finishing I5.

---

## Lane B — talking (start in parallel with I0)

Voice does not need a walking hip. Do this on the bench, then move the
box into the waist.

| Gate | You do | Pass when |
| :--- | :--- | :--- |
| T0 | Bench box: Jetson (or Phase 0 compute), mic, mute switch, speaker, 12 V brick on GFCI | Hardware mute kills STT |
| T1 | Local VAD + STT + ≥3B Q4 LLM + Piper/Kokoro. WAN unplugged | Greeting < 0.7 s cached; reply < 3.0 s local |
| T2 | 10-turn memory. Adult register of `CONSTITUTION.md` only when this hang is the active body | Turn 2 still known at turn 10 |
| T3 | Nape E-stop drops heater FET + any motor PWM ≤ 200 ms. Voice may stay in safe-reserve | Measured, not “the LLM noticed” |
| T4 | Session machine if you use it: Idle → Preheat → Attend → Intimate → Cleanup (+ Fault) | Preheat is a state. Unattended heat is off |

Talking is the first thing that makes the industrial hang feel alive.
Do it before you touch a walking actuator.

---

## Lane C — motion (W gates from INDUSTRIAL.md)

Wanting her to walk the hall does not change hip moment.
32–38 kg on a friction / ratchet skeleton is a stand machine until W4.

| Gate | You do | Pass when | Walk claim? |
| :--- | :--- | :--- | :--- |
| W0 | Dressed mass, CoM height, foot polygon on the card | Numbers exist | No |
| W1 | Three-pad FSR (or cheap sole map) under one foot or the stand plate. Lean and log pressure center | You can draw where load sits | No |
| W2 | Ceiling hoist or boom. Padded straps on the **torso cage**. Two-person lift rule still on | She cannot free-fall 35 kg | No |
| W3 | Assisted steps. Hoist takes **≥ 50 %** of dressed weight. Knees may ratchet between plants | She planted the other foot without collapsing | **Motion only** |
| W4 | New hip / ankle actuator class sized from W0 numbers. Not DS-class hobby. Not DittoBot EPM. New fuse + stall-A row | Actuator holds dressed moment in single-support **on the hoist** | Still not free walk |
| W5 | Local MCU balance: IMU + sole wrench/FSR fusion. No cloud in the loop. Boom can slacken only after N captured falls-that-did-not-happen | Written test protocol + card | First *candidate* for a later walk SKU |

Boom-on or hoist-on steps after W3 are **motion**.
They are not “the industrial version walks.”

Silicone + foam is a lossy spring: kinder heel strike, worse state estimate.
Assisted gait uses that. Free gait has to model it.

---

## Lane D — house chores (parked, on purpose)

“Do the dishes / fetch a glass / make the bed” needs all of:

- W5-class balance, or a rolling base so she is not a 35 kg biped in the kitchen
- Hands that can grasp without exceeding **35 N** on a human who gets in the way
- A task planner that is **not** allowed to override E-stop, brownout, or heater fuse
- Dry silicone, no wet tunnels, no unattended heat while she “works”
- Adult workspace only. No child in the loop, no “nanny” variant

Until those exist, chores are a punchline and a north star, not a build step.
If you want a shop helper sooner, that is the **public Frame** with mitts,
or a wheeled cart that carries the industrial hang’s *voice box* — not the
35 kg body chasing a sponge.

---

## Suggested calendar if you are one builder

Not a promise. A sane order so you feel progress.

| When | Do | Why it feels like a win |
| :--- | :--- | :--- |
| Week 1–2 | I0 + T0 + T1 | Stand + she talks on the bench |
| Week 3–4 | I1 + T3 | Pose lock + E-stop is real |
| Next | I2 + I3 | Skin on, warm, one FSR, Phase 0 card |
| Next | I4 + T4 | Sleeves and a session machine. This is the companion |
| Only then | W0–W2 | You finally have mass and a hoist |
| After the card is ugly with numbers | W3 | First assisted step |
| Separate project / separate money | W4–W5 | Different hips. Different SKU |
| After W5 and a hand coupon | Lane D | Maybe fetch a cup. Maybe not |

Path A (buy factory platinum, industrialize it) is faster for Lane A+B.
Path B is only faster if you already weld.

---

## Stacks you must not mix

| Keep | Off this hang |
| :--- | :--- |
| 12 V fused heat / compute | Mains in the pelvis |
| 41 °C skin / 42 °C sleeve hardware | “Set the controller to 60 and hope” |
| 35 N human-contact interrupt | Skin tear as a force sensor |
| Local MCU for safety | Cloud girlfriend as servo brain |
| Water-based lube, wash + dry | Silicone oil on platinum |
| Industrial skeleton | Public Frame hobby servos under 35 kg |
| Unit-1 numbers | DittoBot 25 mm / Phase 0 20 mm / coil / cap-dump |

---

## Files this pipeline points at

- `INDUSTRIAL.md` — body, heat, sleeves, W notes
- `docs/build/PHASE0.md` — talk / heat coupon / mute / E-stop
- `CONSTITUTION.md` — voice registers (shop vs adult; do not mix)
- `OPTIONAL_SHELL.md` — lighter research hang; also does not walk
- `FRAME.md` / `BUILD.md` — the droid that *does* shuffle, light
- `docs/build/MEASUREMENT_CARD.md` — if it is blank, you do not have a companion or a walk
- `docs/overview/LOCKS.md` — paper locks

People can follow this without reading chat history.
Fill the card. Then argue about W4.
