# Unit-1: Articulated Bipedal Doll Endoskeleton

Modular high-torque humanoid endoskeleton meant to sit inside a flexible elastomer / TPE skin (rubber doll / Terminator-style) without pinching or stalling actuators.

**Skin-on is the fully operational condition** (Craig-decided 2026-12-09, t319u). The removable elastomer skin is part of the operating robot from first power-up. Exposed-frame endoskeleton look (T-800-style brief; style reference only, original geometry, no film-accurate replica). The frame still has to pass full range of motion bare, before any skin goes on. Systems detail (power, battery, brain board, thermals, harness, skin, dock): `docs/SYSTEMS_SPEC.md`.

**Scale lock:** 450–600 mm class. See `SCALE.md`.  
**Firmware lock:** open-loop stand + IMU PD trim. Not a walk.  
**Not DittoBot.** Voxel latch numbers stay in the other repo.

---

## System Overview

| Parameter | Specification | Notes |
| :--- | :--- | :--- |
| Height | 450–600 mm | 1/3 to 1/4 scale. CAD / firmware use 110 mm links |
| Mass limit | **≤ 15 kg (about 33.1 lb)** (Craig, 2026-12-09, t320u; was 3.5 kg earlier the same day, before that 1.2–1.8 kg) | A cap, not an estimate. Frame and servos alone are estimated at 4.45–4.90 kg and the full skin-on estimate (battery, SBC, PCM, speakers, eyes, jaw, fan, magnets, harness, converters, skin) at 7.17–8.79 kg (`docs/SCALE.md`, `docs/SYSTEMS_SPEC.md`); all of those count toward the limit |
| Lower body | 22 DoF = 12 legs (6 × 2) + 10 toes (5 × 2) | Leg IDs 1–12. 5 toes per foot (big toe + 4), one pivot each, tendon drive from shin-mounted servos |
| Hands | 30 DoF = 2 × (4 fingers × 3 + thumb × 3) | Fingers MCP/PIP/DIP, thumb CMC/MCP/IP. One actuator per joint. Servos in a torso pack, tendons in Bowden sheaths |
| Arms | 14 DoF = 2 × (3 shoulder + 1 elbow + 1 forearm roll + 2 wrist) | Locked 2026-12-09. Shoulders DYNAMIXEL (pitch and roll MX-64, yaw XL430, 12 V; Craig-decided tier, split PROPOSED), elbow STS3215, forearm roll and wrist STS3032 |
| Frame DoF | **66** (67 with V1.1 head yaw) = 12 legs + 10 toes + 30 fingers + 14 arms | Was 12 counted. Arithmetic, servo, wiring and power budget in `docs/SCALE.md` |
| Joints | Tiered: DYNAMIXEL on hips, shoulders, knees; Feetech serial bus elsewhere | Feetech STS bus, 1 Mbps, register 0x2A writes: toes/hands/wrists/head STS3032, elbows STS3215, ankles ST-3215-C018 (12 V). DYNAMIXEL MX-64 (hip pitch/roll, shoulder pitch/roll, knees) and XL430 (hip/shoulder yaw) on a third data line (Craig-decided; knee torque verified in the Phase 3 sim) |
| Skin clearance | Fillets, enclosed pivots, radiused edges | Prevents tear / friction lock on bare frame |
| Power | 3.3 V logic / two regulated servo rails, 12 V and 6 V (Craig-decided), from a 4S or larger LiPo | 12 V class: DYNAMIXEL (14 servos) and C018 ankles. 6 V: STS3032 and STS3215 elbows. Each fused, all cut by the hardware E-stop, common ground. Stall-current sizing of wire and fuses in `docs/SYSTEMS_SPEC.md` |
| Brain | ESP32-S3, 100 Hz loop | Enable pin defaults OFF |

Stand firmware solves sagittal IK, then adds pitch trim on ankle/hip and roll trim on ankle/hip roll (right side sign-flipped).

Articulated toes and fingers are required for full extremity motion and natural skinning. All joints must clear full range bare (no skin) without binding.

**Bare-frame clearance (locked):** every joint reaches its full range on the bare frame with zero skin: no binding, no segment clash, no tendon or wire pinch, and at least 0.5 mm between adjacent parts through the sweep. Details in `docs/SCALE.md`.

## Bench bar (V0.8+)

1. Enable pin stays LOW until IMU init succeeds.
2. IMU fail leaves the rail off and prints `[ERROR]`.
3. Packet is TX-only. No current/temp/ack yet. That is intentional.
4. Nothing is a walking robot until a measurement card is filled.
5. Toe and finger joints must demonstrate full range of motion on the bare frame with no collisions.
