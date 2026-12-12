# FRAME.md — 160 cm protocol coupon (docs only)

Design owned by Craig. Locked 2026-09-15 as a full-size armature note. Updated 2026-12-09.

**Firmware and CAD in this repo do not build this envelope.**
Active scale is 450–600 mm in `docs/overview/SCALE.md` and `firmware/include/config.h`. The active-scale mass limit is ≤ 15 kg (Craig, 2026-12-09, t320u); it does not change this coupon's 8–14 kg.
Active-scale actuators, mass and power (15 kg limit; DYNAMIXEL on hips, shoulders and knees; two rails 6 V / 12 V; 4S battery) are in `docs/overview/SCALE.md` and `docs/overview/SYSTEMS_SPEC.md`, not here. Keep this file as the adult-height coupon spec. Do not copy 8–14 kg or 160 cm into `config.h`.

Rigid biped. Hobby servos. Open-loop gait. Wobbly C-3PO demo.
The shell hangs on later. The shell is not this coupon. (Active scale differs: skin-on is the fully operational condition there; see `docs/overview/SYSTEMS_SPEC.md`.)
Articulated toes and fingers are required for full extremity motion and rubber-doll / Terminator-style skinning.
Extremity layout is the same as the active scale (`docs/overview/SCALE.md`): 5 toes per foot, thumb + 4 fingers per hand with MCP/PIP/DIP (thumb CMC/MCP/IP), one actuator per joint. That adds 40 DoF on this coupon too. Actuator class at 160 cm is **TBD**: the micro servos cited in `docs/overview/SCALE.md` are sized for the 450–600 mm frame, not this envelope.
Aesthetic: bare exposed-frame endoskeleton (T-800-style brief; style reference only). The removable elastomer skin is not this coupon. At active scale skin-on is the operating condition (Craig-decided, t319u).

## Locked envelope (coupon, not firmware)

| Item | Locked value |
| :--- | :--- |
| Form | Rigid biped, adult proportions, 160–168 cm |
| Structure | Aluminum tube / plate, or printed joint blocks on metal spars |
| Actuation | Hobby digital servos. Position control. Open-loop gait |
| Extremities | 5 toes per foot; thumb + 4 fingers per hand (MCP/PIP/DIP, thumb CMC/MCP/IP). Bare frame must clear full range |
| Bare-frame clearance | Every joint clears full range with zero skin. No binding, no segment clash, ≥ 0.5 mm gap through the sweep |
| Quality bar | Ten consecutive steps on a flat floor. Wobble allowed |
| Balance | No force-torque ankles. No ZMP stack on this coupon |
| Bare mass | 8–14 kg including servos + pack. Flag if >16 kg |
| Shell | Off for the walk claim |
| Dressed / 32 kg walk | Forbidden on this coupon |
| Human path | E-stop on servo enable |
| Bus | 6–8.4 V servo rail and/or 12 V. Fused |
| Brain | MCU gait player. Jetson not required to walk |

## What this file does not do

- Does not make hobby servos a closed-loop humanoid
- Does not set torque for a heavy soft shell
- Does not mix DittoBot latch numbers into hip joints
