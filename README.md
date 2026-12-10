# Unit-1: Articulated Bipedal Doll Endoskeleton

Modular high-torque humanoid endoskeleton meant to sit inside a flexible elastomer / TPE skin (rubber doll / Terminator-style) without pinching or stalling actuators.

**V1 is the bare frame.** Exposed-frame endoskeleton look (T-800-style brief; style reference only, original geometry, no film-accurate replica). The removable elastomer skin is a later add-on, not V1.

**Scale lock:** 450–600 mm class. See `SCALE.md`.  
**Firmware lock:** open-loop stand + IMU PD trim. Not a walk.  
**Not DittoBot.** Voxel latch numbers stay in the other repo.

---

## System Overview

| Parameter | Specification | Notes |
| :--- | :--- | :--- |
| Height | 450–600 mm | 1/3 to 1/4 scale. CAD / firmware use 110 mm links |
| Mass limit | **≤ 15 kg (about 33.1 lb)** (Craig, 2026-12-09, t320u; was 3.5 kg earlier the same day, before that 1.2–1.8 kg) | A cap, not an estimate. Frame and servos alone are estimated at 3.24–3.68 kg (`docs/SCALE.md`); the brain board, PCM, battery, speakers, eyes, jaw, fan and magnets count toward the limit (`docs/SYSTEMS_SPEC.md`) |
| Lower body | 22 DoF = 12 legs (6 × 2) + 10 toes (5 × 2) | Leg IDs 1–12. 5 toes per foot (big toe + 4), one pivot each, tendon drive from shin-mounted servos |
| Hands | 30 DoF = 2 × (4 fingers × 3 + thumb × 3) | Fingers MCP/PIP/DIP, thumb CMC/MCP/IP. One actuator per joint. Servos in a torso pack, tendons in Bowden sheaths |
| Arms | 14 DoF = 2 × (3 shoulder + 1 elbow + 1 forearm roll + 2 wrist) | Locked 2026-12-09. Shoulders Feetech STS3250 (12 V), elbow STS3215, forearm roll and wrist STS3032 |
| Frame DoF | **66** (67 with V1.1 head yaw) = 12 legs + 10 toes + 30 fingers + 14 arms | Was 12 counted. Arithmetic, servo, wiring and power budget in `docs/SCALE.md` |
| Joints | Serial bus digital servos | STS-style 1 Mbps, register 0x2A writes. Hips/ankles/elbows STS3215, toes/hands/wrists STS3032, shoulders STS3250; knees STS3250 pending sim |
| Skin clearance | Fillets, enclosed pivots, radiused edges | Prevents tear / friction lock on bare frame |
| Power | 3.3 V logic / three regulated servo rails: 12.0 V, 6.0–7.4 V, 6.0 V | 12.0 V: STS3250 (shoulders, knees pending sim). 6.0–7.4 V: STS3215 (STS3215 spec 6–7.4 V). 6.0 V: STS3032. Each fused, all cut by the hardware E-stop, common ground (`docs/SCALE.md`) |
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
