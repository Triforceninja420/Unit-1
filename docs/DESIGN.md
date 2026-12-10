# DESIGN.md
Project: Unit-1 / Protocol Frame
Inventor: Craig Edward Ralls
Status: Public Frame kit locked (articulated extremities added)
Date: 2026-09-15 (updated 2026-12-09)

## 1. Core architecture

- Heterogeneous modules: Frame / Plates / Voice (optional)
- Servo rail 6–8.4 V. Logic 5 V / 3.3 V. Never mains in the pelvis
- 4-state machine: Idle → Stand → Shuffle → Halt (+ Fault)
- Safe-reserve: if pack voltage sags, gait freezes in a squat/lock, voice can stay
- E-stop cuts servo enable. Hardware, not an app button
- Protocol-droid *style*. Your plates. Not a licensed costume
- Articulated toes and fingers required on the bare frame for full range and rubber-doll / Terminator-style skinning

This is the project anyone builds if they want a C-3PO-like droid in the shop that can also take a flexible skin.

## 2. Version ladder

**V0.8 Frame — the robot (now)**
Rigid biped. Hobby servos. Open-loop gait. Articulated toes and fingers locked. See `FRAME.md`.

**V0.9 Voice (optional)**
Pico or small SBC + speaker + local TTS. Polite translator prompt in `CONSTITUTION.md`.
No heaters required. No cloud required.

**V1.0 Plates**
PETG / foam / vac-form covers, gold or whatever. Budget < 2 kg. Still the same gait.

**V1.1 Hands + head yaw + full extremities**
Articulated fingers (not solid mitts) and toes. One head servo. Still open-loop. All joints must move smoothly bare.

**V2.0**
Not this repo. Not closed-loop parkour. Not DittoBot programmable matter.

## 3. Locked envelopes (public kit)

| Item | Locked value |
| :--- | :--- |
| Height | 160–168 cm (coupon) / 450–600 mm (active) |
| Bare mass | 8–14 kg (coupon); ~1.2–1.8 kg (active scale) |
| Walk | Open-loop hobby-servo gait on Frame / light plates only |
| Extremities | Articulated toes (per foot) + articulated fingers (per hand) required |
| Heavy soft shell walk | Forbidden |
| Human interrupt | 35 N on clamp/pinch; E-stop on enable |
| Bus | Fused servo rail + GFCI on wall chargers |
| Brain default | Local MCU. Cloud optional and off |
| Likeness | Style homage only. No official marks |
| Skin target | Flexible elastomer / TPE (rubber doll / Terminator-style) over bare frame |

## 4. Optional stacks (not the kit)

Soft companion covers, heat pads, tactile / “feel-me” research, sleeves, and local
girlfriend brains live only in `OPTIONAL_SHELL.md`. They do not change Frame numbers.
They do not walk. UBHP-1 north star stays in `VISION.md` if present; do not paste it here.
