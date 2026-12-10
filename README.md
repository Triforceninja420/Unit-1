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
| Bare skeleton mass | ~1.2–1.8 kg (locked) | No elastomer skin. Estimate with extremities + proposed arms ≈ 2.85–3.19 kg, no battery; proposed 3.5 kg limit **PROPOSED — needs Craig sign-off** (`docs/SCALE.md`) |
| Lower body | 22 DoF = 12 legs (6 × 2) + 10 toes (5 × 2) | Leg IDs 1–12. 5 toes per foot (big toe + 4), one pivot each, tendon drive from shin-mounted servos |
| Hands | 30 DoF = 2 × (4 fingers × 3 + thumb × 3) | Fingers MCP/PIP/DIP, thumb CMC/MCP/IP. One actuator per joint, tendon drive from forearm |
| Frame DoF | **52** (53 with V1.1 head yaw) | Was 12 counted. Arithmetic, servo, wiring and power budget in `docs/SCALE.md` |
| Arms (proposal) | +14 DoF = 2 × (3 shoulder + 1 elbow + 1 forearm roll + 2 wrist) | Not locked. With arms: 66 DoF, 67 with head yaw |
| Joints | Serial bus digital servos | STS-style 1 Mbps, register 0x2A writes. Legs/arms Feetech STS3215 class, toes/hands Feetech STS3032 class |
| Skin clearance | Fillets, enclosed pivots, radiused edges | Prevents tear / friction lock on bare frame |
| Power | 3.3 V logic / 6.0–7.4 V regulated servo rail | STS3215 operating range 6–7.4 V. Fused, common ground. Extremity servos (STS3032) on a separate regulated 6.0 V rail (see `docs/SCALE.md`) |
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
