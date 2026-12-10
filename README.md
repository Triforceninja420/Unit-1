# Unit-1: Articulated Bipedal Doll Endoskeleton

Modular high-torque humanoid endoskeleton meant to sit inside a flexible elastomer / TPE skin (rubber doll / Terminator-style) without pinching or stalling actuators.

**Skin-on is the fully operational condition** (Craig-decided 2026-12-09, t319u). The removable elastomer skin is part of the operating robot from first power-up. Exposed-frame endoskeleton look (T-800-style brief; style reference only, original geometry, no film-accurate replica). The frame still has to pass full range of motion bare, before any skin goes on. Systems detail (power, battery, brain board, thermals, harness, skin, dock): `docs/SYSTEMS_SPEC.md`.

**Scale lock:** 450–600 mm class. See `SCALE.md`.  
**Firmware lock:** open-loop stand + IMU PD trim. Not a walk.  
**Not DittoBot.** Voxel latch numbers stay in the other repo.

**One-page spec sheet:** `docs/SPEC_SHEET.md`. **Build guide and printable dock:** `docs/FAB_GUIDE.md`. **Sim results:** `docs/SIM_RESULTS.md`.

---

## System Overview

| Parameter | Specification | Notes |
| :--- | :--- | :--- |
| Height | 450–600 mm | 1/3 to 1/4 scale. Four size variants S / M / L / Heavy-Duty (H ≈ 449 / 516 / 584 / 584 mm); CAD and firmware default to S, 110 mm links |
| Mass limit | **≤ 15 kg (about 33.1 lb)** (Craig, 2026-12-09, t320u; was 3.5 kg earlier the same day, before that 1.2–1.8 kg) | A cap, not an estimate. Frame and servos alone are estimated at 4.45–4.90 kg and the full skin-on estimate (battery, SBC, PCM, speakers, eyes, jaw, fan, magnets, harness, converters, skin) at 7.17–8.79 kg (`docs/SCALE.md`, `docs/SYSTEMS_SPEC.md`); per variant 7.20–8.47 (S) to 9.77–11.59 kg (Heavy-Duty); all of those count toward the limit |
| Lower body | 22 DoF = 12 legs (6 × 2) + 10 toes (5 × 2) | Leg IDs 1–12. 5 toes per foot (big toe + 4), one pivot each, tendon drive from shin-mounted servos |
| Hands | 30 DoF = 2 × (4 fingers × 3 + thumb × 3) | Fingers MCP/PIP/DIP, thumb CMC/MCP/IP. One actuator per joint. Servos in a torso pack, tendons in Bowden sheaths |
| Arms | 14 DoF = 2 × (3 shoulder + 1 elbow + 1 forearm roll + 2 wrist) | Locked 2026-12-09. Shoulders DYNAMIXEL (pitch and roll MX-64, yaw XL430, 12 V; Craig-decided tier, split Craig-approved t327u), elbow STS3215, forearm roll and wrist STS3032 |
| Frame DoF | **66** (67 with V1.1 head yaw) = 12 legs + 10 toes + 30 fingers + 14 arms | Was 12 counted. Arithmetic, servo, wiring and power budget in `docs/SCALE.md` |
| Joints | Tiered: DYNAMIXEL on hips, shoulders, knees; Feetech serial bus elsewhere | Feetech STS bus, 1 Mbps, register 0x2A writes: toes/hands/wrists/head STS3032, elbows STS3215, ankles ST-3215-C018 (12 V). DYNAMIXEL MX-64 (hip pitch/roll, shoulder pitch/roll, knees) and XL430 (hip/shoulder yaw) on a third data line (Craig-decided; MX(2.0) firmware, Craig-approved). Phase 3 sim: knee within stall, continuous stand FAIL (`docs/SIM_RESULTS.md`) |
| Skin clearance | Fillets, enclosed pivots, radiused edges | Prevents tear / friction lock on bare frame |
| Power | 3.3 V logic / two regulated servo rails, 12 V and 6 V (Craig-decided), from one 4S1P 5.0 Ah (72 Wh) LiPo brick (Craig-approved t327u), 12 V rail set to 11.5 V | 12 V class: DYNAMIXEL (14 servos) and C018 ankles. 6 V: STS3032 and STS3215 elbows. Each fused, all cut by the hardware E-stop, common ground. Stall-current sizing of wire and fuses in `docs/SYSTEMS_SPEC.md` |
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

## Gallery (Craig's renders)

Placeholders for Craig's concept renders, stored in the repo root. They show the look (bare T-800-style frame as a style reference only); the CAD in `cad/` is original geometry and is the source of truth for dimensions. Each image will be replaced or joined by a render of the matching CAD part when one exists.

| Frame | Upper torso | Knee |
| :---: | :---: | :---: |
| ![Unit-1 frame render](Unit-1_Frame_Render.jpg) | ![Unit-1 upper torso render](Unit-1_Upper_Torso_Render.jpg) | ![Unit-1 knee render](Unit-1_Knee_Render.jpg) |
| `Unit-1_Frame_Render.jpg` — CAD placeholder: full assembly (not drawn yet) | `Unit-1_Upper_Torso_Render.jpg` — CAD placeholder: `cad/shoulder_block.scad`, torso TBD | `Unit-1_Knee_Render.jpg` — CAD placeholder: `cad/femur_knee.scad` |

| Ankle | Hand |
| :---: | :---: |
| ![Unit-1 ankle render](Unit-1_Ankle_Render.jpg) | ![Unit-1 hand render](Unit-1_Hand_Render.jpg) |
| `Unit-1_Ankle_Render.jpg` — CAD placeholder: `cad/forefoot.scad`, `cad/toe_joint.scad` | `Unit-1_Hand_Render.jpg` — CAD placeholder: `cad/palm.scad`, `cad/finger_joint.scad` |

## Size variants

One scale parameter drives the leg segment in `cad/unit1_master.scad`; servo pockets step only between real servo classes. Full table, skin weight classes, torso volume and block width: `docs/SCALE.md` (Size variants).

| Variant | Scale | Height | Skin-on mass (est.) | Skin class | Phase 5 sim headline |
| :--- | :--- | :--- | :--- | :--- | :--- |
| S | 1.00 | 449 mm | 7.20–8.47 kg | Standard | legs within stall; torso overfull |
| M | 1.15 | 516 mm | 7.91–9.34 kg | Standard | one-leg knee 1.28× of stall at the high mass |
| L | 1.30 | 584 mm | 8.74–10.35 kg | Standard | one-leg knee 1.02× |
| Heavy-Duty (HD) | 1.30, walls × 1.5 | 584 mm | 9.77–11.59 kg | Heavy | one-leg knee 0.91× |

The knee fails a continuous 20–30 min stand at the locked stance target in every variant; fixes are PROPOSED (`docs/DECISIONS.md`).

## Repository layout

| Path | Contents |
| :--- | :--- |
| `cad/` | OpenSCAD parts: `femur_knee.scad` (CI-checked parameters), `unit1_master.scad` (variants), `hip_block.scad`, `shoulder_block.scad`, `servo_cluster.scad`, `dxl_servos.scad`, `toe_joint.scad`, `forefoot.scad`, `finger_joint.scad`, `palm.scad`, `dock.scad` |
| `sim/` | `budget.py` (mass and current budget), `unit1_sim.py` (models), `variants.py` (S/M/L/HD), `run_sim.py` (writes `docs/SIM_RESULTS.md`) |
| `firmware/` | ESP32-S3 stand firmware (PlatformIO) |
| `test/` | pytest: CAD consistency, docs, sim, variants, fab guide |
| `docs/` | `SYSTEMS_SPEC.md`, `SCALE.md`, `DECISIONS.md`, `SIM_RESULTS.md`, `FAB_GUIDE.md`, `SPEC_SHEET.md`, `POLISH_NOTES.md`, `LOCKS.md`, `DESIGN.md`, `pinout.md` and older design notes |

## Check it locally

```
pip install pytest numpy
pytest test -q                      # same tests CI runs
python sim/run_sim.py               # regenerate docs/SIM_RESULTS.md
python sim/variants.py --write      # regenerate the variant block in docs/SCALE.md
openscad --hardwarnings -D 'variant="M"' -o femur_M.stl cad/unit1_master.scad
```
