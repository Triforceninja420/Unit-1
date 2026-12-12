# OPTIONAL_SHELL.md — later cover / adult hang (not the kit)

Design owned by Craig. Started 2026-09-15. Expanded 2026-09-16.
This file is **not** required to build a C-3PO-style protocol droid.

The public project is the Frame (`FRAME.md`). Anyone can build that.
This page is only if you later hang a different cover on a finished, card-filled armature
— or if you build a *static* adult companion chassis that never inherits the walk.

UBHP-1 closed-loop / harmonic / 35 kg dressed numbers live in `VISION.md` as a north star.
They do not change Frame torque, mass, or gait.

---

## Split (do not mix)

| Stack | What it is | Walks? |
| :--- | :--- | :--- |
| Public kit | Rigid biped, hobby servos, open-loop shuffle | Only after Frame card |
| Optional plates | PETG / foam / vac-form < 2 kg | Yes, if ten-step retest passes |
| Optional voice | Local TTS, polite or adult constitution | Voice does not walk |
| Optional shell (this file) | Soft / adult cover, heat, tactile, sleeves | **No** |

No companion claim until this stack’s own measurement rows are filled.
Childlike sculpt or voice is not a variant.

---

## Rules that do not move

- The Frame walk claim does **not** transfer to a heavy soft shell.
- 32–38 kg silicone stays poseable / stand-locked. No dressed walk on hobby servos.
- Skin contact cap **41 °C**. Sleeve internal cap **42 °C** hardware fuse, firmware \~40 °C.
- Human-contact interrupt **35 N** on any clamp, pinch, or closing actuator.
- Soft safety skin on any human-proximate surface that has a heater or motor behind it.
- Bus for this hang: **12 V** chassis heaters / compute brick, fused. GFCI on wall supplies.
- Never mains in the pelvis.
- Adult-only if the cover is adult. Operator 18+. Appearance adult.
- Skills / LLM cannot override E-stop, brownout, heater fuse, or the 35 N interrupt.
- Cloud girlfriend is not the servo brain. Local-first. WAN opt-in and off by default.

---

## What you may hang

- PETG / foam protocol plates (preferred, < 2 kg) — still the public kit
- Bought or cast soft body as a **static** costume on a locked stand / yoga skeleton
- Removable platinum sleeves (separate parts, washable)
- Zoned 5–12 V heat pads with NTC on the skin-facing side
- Sparse FSR / piezoresistive pads for pressure log (start with one pad, then a small grid)
- Local voice with a different constitution (`CONSTITUTION.md` adult register, off by default)
- Optional local brain (Pico is enough for heat/FSR; Jetson only if you already proved Phase 0 voice)

## What you may not hang on the gait rail

- A full doll asked to shuffle
- Mains heaters
- Cloud girlfriend as the servo / gait brain
- Closed-loop UBHP-1 harmonics billed as this coupon
- DittoBot EPM / cap-dump / 25 mm cell parts as hips

---

## Feel-me research (optional, not a SKU)

Parked so the “toy” ideas survive without rewriting `FRAME.md`.

Intent: a human can touch the hang, the hang can log pressure / temperature / a slow “pulse” cue,
and a local stack can change voice or heat set-point. None of this is a walk claim.

1. **Tactile layer** — start with one FSR coupon (`docs/build/PHASE0.md`). Later a multiplexed grid
   (the old UBHP-1 64-channel piezoresistive note is a target, not a day-one BOM).
   Log newtons. Software halt at **35 N** if a clamp exists.
2. **Heat** — 12 V graphene or silicone pad, NTC on the face, firmware drop at 41 °C,
   hardware fuse ≤ 45 °C. 30 min soak on the card.
3. **Pulse cue** — optional low-force periodic haptic or LED/audio metronome in the chest.
   Not a medical device. Not a heartbeat claim. Keep force under the 35 N cap.
4. **Smart-control** — Jetson / local LLM interprets touch + temp + voice.
   Session machine if you use it: Idle → Preheat → Attend → Intimate → Cleanup (+ Fault).
   Safe-reserve: if pack or thermal headroom dies, heaters and sleeve motors drop; voice may stay.
5. **Intimate cartridge** — removable sleeves only. Wash + dry time on the card.
   Leak-down 30 min. Separate parts. No permanent plumbing on the Frame.

Do not invent closed-loop bedroom walking from this list.

---

## Phase map for this hang (after Frame card if you share an armature)

| Step | Prove | Where |
| :--- | :--- | :--- |
| Phase 0 | Local voice latency, 41 °C coupon, E-stop, mute, one FSR log | `docs/build/PHASE0.md` |
| Phase 1 | Removable sleeve wash/dry, leak-down, 42 °C sleeve cutout | this file + card |
| Phase 2 | Bought/cast chassis on a stand, nape E-stop, zoned heat, more FSRs | this file |
| Phase 3 | Owned brain on-body or umbilical. Cloud stays optional and off | this file |

V2.0 walking dressed shell is **not this repo**.

---

## Measurement rows

Fill the Optional shell tables in `docs/build/MEASUREMENT_CARD.md`.
No companion language on a blank card.

One row per build. Add rows. Do not overwrite.

---

## Path 1 notes from the first companion draft

Kept here as research, not as the README:

- Height 160–168 cm preferred if it shares the Frame envelope
- Mass 32–38 kg dressed target; flag >42 kg
- Platinum-cure silicone preferred; TPE prototype-only
- Stainless / yoga-class skeleton if you are not hanging on the hobby-servo Frame
- Gel soft tissue optional
- 25+ appearance, 18+ operator

Frame numbers stay in `FRAME.md`.
DittoBot numbers stay in `Triforceninja420/DittoBot`.