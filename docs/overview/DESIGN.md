# DESIGN.md — Unit-1 design baseline
Project: Unit-1 / Protocol Frame
Inventor: Craig Edward Ralls
Status: Public Frame kit locked (articulated extremities added)
Date: 2026-09-15 (updated 2026-12-09: extremities, toe drive, rails, aesthetic wording, arms, mass limit 27.2 kg; updated 2026-12-10: mass limit now 40.82 kg)

## 1. Core architecture

- Heterogeneous modules: Frame / Plates / Voice (optional)
- Servo rails: two (Craig-decided, t319u): 12 V class (~~Dynamixel MX-64 and XL430 on hips, shoulders and knees; ST-3215-C018 ankles~~ **current: Dynamixel MX-64AT (shoulder pitch and roll), XM540-W270-T (hip roll) and XM430-W350-T (hip and shoulder yaw); STS3250 ankles**, worst case ≤ 12.0 V) and regulated 6.0 V (STS3032 extremities and head, STS3215 elbows), from ~~a 4S or larger LiPo~~ **one 6S pack (18.0–25.2 V, `docs/electrical/POWER_6S.md`)**. **The knees are CubeMars AK45-10 actuators on CAN, fed straight from the 6S pack** (Craig 2026-12-09 11:37 PM PT; `docs/mechanical/AK45_KNEE_BLOCK.md`), **and so is the hip pitch at all six sizes** (Jade's delegated pick, Craig delegated 2026-12-11 9:59 PM PT; DECISIONS 9:59 PM PT pick A; OPEN_FLAGS E114). Each fused, all cut by the hardware E-stop. Logic 5 V / 3.3 V. Never mains in the pelvis
- 4-state machine: Idle → Stand → Shuffle → Halt (+ Fault)
- Safe-reserve: if pack voltage sags, gait freezes in a squat/lock, voice can stay
- E-stop is a hardware kill switch on the battery main feed: it cuts all power, including servo enable. Not an app button (`docs/overview/SYSTEMS_SPEC.md` section 8)
- Bare exposed-frame endoskeleton look. Original geometry. Style reference only: no film-accurate replica, no official marks, not a licensed costume
- Articulated toes and fingers required on the bare frame for full range and rubber-doll / Terminator-style skinning
- Extremity lock (2026-12-09): 5 toes per foot (big toe + 4), one pivot and one actuator each; thumb + 4 fingers per hand, fingers MCP/PIP/DIP, thumb CMC/MCP/IP, one actuator per joint. Frame DoF 12 → 52. Toes tendon-driven from the shin; extremity servo STS3032. Budget in `docs/overview/SCALE.md`
- Arms (locked 2026-12-09): 7 DoF per arm (3 shoulder, elbow, forearm roll, 2 wrist) → 66 frame DoF, 67 with head yaw. Finger servos in a torso pack, tendons in Bowden sheaths. See `docs/overview/SCALE.md`
- Aesthetic: bare exposed-frame endoskeleton (T-800-style brief). Style reference only, original geometry. Skin-on is the fully operational condition (Craig-decided, t319u); the frame must still pass full range bare

This is the project anyone builds if they want a bare, exposed-frame humanoid endoskeleton in the shop that wears a flexible skin.

## 2. Version ladder

**V0.8 Frame — the robot (now)**
Rigid biped. Hobby servos. Open-loop gait. Articulated toes, fingers and arms locked (66 frame DoF). See `retired/superseded/docs/FRAME.md` and `docs/overview/SCALE.md`.

**V0.9 Voice (optional)**
Pico or small SBC + speaker + local TTS. Polite translator prompt in `retired/superseded/docs/CONSTITUTION.md`.
No heaters required. No cloud required.

**V1.0 Plates**
PETG / foam / vac-form covers, gold or whatever. Budget < 2 kg. Still the same gait.

**V1.1 Hands + head yaw + full extremities**
Articulated fingers (not solid mitts) and toes. One head servo (67 DoF with arms). Still open-loop. All joints must move smoothly bare.

**V2.0**
Not this repo. Not closed-loop parkour. Not DittoBot programmable matter.

## 3. Locked envelopes (public kit)

| Item | Locked value |
| :--- | :--- |
| Height | 160–168 cm (coupon) / 450–600 mm (active) |
| Mass limit | 8–14 kg (coupon); ≤ 40.82 kg (90 lb) at active scale, all sizes (Craig, 2026-12-10 3:02 PM PT; source of truth `bom/mass_budget.py` `CAP_KG`; was ≤ 27.2 kg (60 lb) from 2026-12-09 10:22 PM PT, ≤ 15 kg, t320u, earlier the same day; 3.5 kg and 1.2–1.8 kg before that). A cap, not an estimate; frame and servos alone are estimated at 4.48–4.93 kg and the full skin-on estimate at 7.25–8.95 kg (`docs/overview/SCALE.md`, `docs/overview/SYSTEMS_SPEC.md`) |
| Walk | Open-loop hobby-servo gait on Frame / light plates only |
| Extremities | 5 toes per foot + thumb and 4 fingers per hand (MCP/PIP/DIP; thumb CMC/MCP/IP), one actuator per joint |
| Frame DoF (active scale) | 66 = 12 legs + 10 toes + 30 fingers + 14 arms; 67 with head yaw. Arithmetic in `docs/overview/SCALE.md` |
| Bare-frame clearance | Every joint clears full range with zero skin: no binding, no segment clash, ≥ 0.5 mm gap through the sweep |
| Heavy soft shell walk | Forbidden |
| Human interrupt | 35 N on clamp/pinch; E-stop on enable |
| Bus | Fused servo rail + GFCI on wall chargers |
| Brain default | Local MCU. Cloud optional and off |
| Likeness | Style homage only. No official marks |
| Skin target | Flexible elastomer / TPE (rubber doll / Terminator-style) over bare frame. Removable; skin-on is the fully operational condition (t319u); estimated 444–789 g (`docs/overview/SYSTEMS_SPEC.md`) |
| V1 aesthetic | Bare exposed-frame endoskeleton (T-800-style brief); style reference only |

## 4. Optional stacks (not the kit)

Soft companion covers, heat pads, tactile / “feel-me” research, sleeves, and local
girlfriend brains live only in `retired/superseded/docs/OPTIONAL_SHELL.md`. They do not change Frame numbers.
They do not walk. UBHP-1 north star stays in `retired/superseded/docs/VISION.md` if present; do not paste it here.
