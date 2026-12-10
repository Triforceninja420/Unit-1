# Unit-1: Articulated Bipedal Doll Endoskeleton

[![CI](https://github.com/Triforceninja420/Unit-1/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Triforceninja420/Unit-1/actions/workflows/ci.yml)

Unit-1 is a design for a 450–600 mm, 71-servo articulated humanoid endoskeleton (legs, five-toe feet, tendon-driven hands, seven-joint arms, eyes and jaw) that sits inside a removable elastomer / TPE skin without pinching or stalling its actuators. The repository holds the OpenSCAD CAD, the mass, torque and thermal simulations, the bill of materials, the ESP32-S3 stand firmware, and a builder's guide that orders the work from a first power-up to a skin-on unit.

**Status (2026-12-09):** design and simulation stage. No physical unit has been built or measured; every number is from CAD, simulation or a datasheet unless it is labeled as measured, and the open items are listed in `docs/POLISH_NOTES.md`. Firmware is V0.8: open-loop stand with IMU PD trim, not a walk. Main switched to the optimized, best-parts variant on 2026-12-09 (Craig-decided; `docs/DECISIONS.md`). Skin-on mass estimate 10.61–16.30 kg across the four size variants (includes 2 thumb opposition STS3032, +40 g, and the 11:11 PM PT BMS change, −76 to −156 g) against the 27.2 kg (60 lb) limit Craig set at 10:22 PM PT (was 15 kg; estimate, sim not re-run; **no size is over the limit**, the HD high end is 10.90 kg under it); bill of materials $10,532.41 (S) to $10,999.15 (HD) at pro-rata pack cost (AK45-10 knees, 1/0 AWG main feed and the rear electronics pod; 2026-12-10) (previous baseline $8,202.21 to $8,493.03).

**Contents:** [Quick links](#quick-links) · [Gallery](#gallery-craigs-renders) · [Scope and locks](#scope-and-locks) · [System Overview](#system-overview) · [Bench bar](#bench-bar-v08) · [Size variants](#size-variants) · [Repository layout](#repository-layout) · [Check it locally](#check-it-locally)

## Quick links

| To do this | Read |
| :--- | :--- |
| See the whole design on one page | `docs/SPEC_SHEET.md` |
| Build it | `docs/BUILDERS_GUIDE.md` (order of work, gates, what to buy), then `docs/FAB_GUIDE.md` (printing and assembly) |
| Buy the parts | `docs/BOM.md` (`docs/BOM.csv`) |
| Check the engineering | `docs/SYSTEMS_SPEC.md` (power, battery, brain, thermals, skin, dock), `docs/CURRENT_LIMIT_STUDY.md` (peak battery current per size; two-level limit approved by Craig), `docs/POWER_6S.md` (6S power system for the AK45-10 knees; HD-S 6S1P pack), `docs/REGEN_BRAKING.md` (knee and servo regeneration on the 6S bus: peak bus voltage per size, the brake clamp, why the pack never sees it), `docs/CHARGING_DOCK.md` (charging dock on the 6S system: charge current per pack, supply, contacts on the pod's rear face, alignment, charge fuse and OVP), `docs/SAFETY.md` (hazard analysis, the full-robot E-stop requirement and the safe first power-up), `docs/SKIN_SURFACE_MODEL.md` (skin surface temperature at 6S over the knees, the rear pod and the torso electronics against the 41 °C cap), `docs/KNEE_THERMAL.md` (AK45-10 knee thermal estimate under the skin: time to the throttle temperature, sustained torque, firmware parameters), `docs/BMS_FIT_OPTIONS.md` (BMS fit options, proposal needing Craig's OK), `docs/POWER_DIST_FIT_OPTIONS.md` (rear electronics pod: contactor and fuse distribution, confirmed by Craig 11:56 PM PT), `docs/SCALE.md` (sizes, masses, servos), `docs/SIM_RESULTS.md` |
| See what is decided and what is open | `docs/DECISIONS.md`, `docs/LOCKS.md`, `docs/POLISH_NOTES.md` |
| Wire it | `docs/pinout.md` (pins, servo IDs, power) |
| Measure it (open items) | `docs/BENCH_PROCEDURES.md` (what to measure, pass values, where to record) |

## Gallery (Craig's renders)

Craig's concept renders, stored in the repo root. They show the look: a bare T-800-style frame (style reference only). The renders show carbon-fiber and machined-metal panels; the frame as drawn in `cad/` is printed SLA resin (carbon fiber is an approved HD option, not drawn), and the CAD is original geometry and the source of truth for dimensions. Each caption below was written from the image itself and says whether a CAD part in `cad/` matches it; none matches exactly, because the CAD is a simplified printed design and these renders are a style reference.

| Frame | Upper torso | Knees |
| :---: | :---: | :---: |
| ![Unit-1 frame render](Unit-1_Frame_Render.jpg) | ![Unit-1 upper torso render](Unit-1_Upper_Torso_Render.jpg) | ![Unit-1 knee render](Unit-1_Knee_Render.jpg) |
| `Unit-1_Frame_Render.jpg`: full standing figure, three-quarter front view, white background. Skull-faced head, neck, ribbed chest with white and black panels, arms with five-fingered hands, legs with black textured shin panels, feet with toes. No matching CAD (there is no full assembly) | `Unit-1_Upper_Torso_Render.jpg`: head, neck column, chest and both shoulders, cropped at the upper abdomen and forearms. Skull-faced head, rib-like chest braces, carbon-weave shoulder plates. No matching CAD (torso and head are not drawn; `cad/shoulder_block.scad` is a servo block and does not look like these shoulders) | `Unit-1_Knee_Render.jpg`: both legs from the hip housings to the upper shins, cropped at mid-shin. A knee pivot on each leg, and a cylinder-and-rod member beside each thigh. No matching CAD (`cad/femur_knee.scad` is a bar with a knee clevis and `cad/knee_assist.scad` is a spring drum; neither has a cylinder-and-rod member) |

| Ankle and foot | Hand |
| :---: | :---: |
| ![Unit-1 ankle render](Unit-1_Ankle_Render.jpg) | ![Unit-1 hand render](Unit-1_Hand_Render.jpg) |
| `Unit-1_Ankle_Render.jpg`: side view of the lower shin, ankle joint and foot with five toes, each with several segments. Partial match: `cad/forefoot.scad` and `cad/toe_joint.scad` draw the five-toe forefoot, but each CAD toe is one rigid segment; the ankle is drawn in `cad/ankle_joint.scad` (direct-drive STS3250 pitch over roll, `docs/ANKLE_JOINT.md`), not as the render's linkage | `Unit-1_Hand_Render.jpg`: wrist cylinder, palm with strips across the back, four fingers and a thumb, each with several segments. Partial match: `cad/palm.scad` and `cad/finger_joint.scad` draw a palm with four fingers and a thumb, each finger with three joints; the look differs |

## Scope and locks

**Skin-on is the fully operational condition** (Craig-decided 2026-12-09, t319u). The removable elastomer skin is part of the operating robot from first power-up. Exposed-frame endoskeleton look (T-800-style brief; style reference only, original geometry, no film-accurate replica). The frame still has to pass full range of motion bare, before any skin goes on. Systems detail (power, battery, brain board, thermals, harness, skin, dock): `docs/SYSTEMS_SPEC.md`.

**Scale lock:** 450–600 mm class. See `docs/SCALE.md`.  
**Firmware lock:** open-loop stand + IMU PD trim. Not a walk.  
**Not DittoBot.** Voxel latch numbers stay in the other repo.

## System Overview

| Parameter | Specification | Notes |
| :--- | :--- | :--- |
| Height | 450–600 mm | 1/3 to 1/4 scale. Six size variants S / HD-S / M / HD-M / L / HD (HD-class = Heavy-Duty; H ≈ 449 / 483 / 516 / 550 / 584 / 584 mm; HD-S and HD-M adopted 2026-12-09 11:58 PM PT); CAD and firmware default to S, 110 mm links |
| Mass limit | **≤ 27.2 kg (60 lb)** (Craig, 2026-12-09 10:22 PM PT; was ≤ 15 kg, t320u) | A cap, not an estimate. Frame and servos alone are estimated at 4.48–4.93 kg and the full skin-on estimate (battery, SBC, PCM, speakers, eyes, jaw, fan, magnets, harness, converters, skin) at 7.25–8.95 kg (`docs/SCALE.md`, `docs/SYSTEMS_SPEC.md`); per variant 7.25–8.60 (S) to 9.84–11.75 kg (HD) in the previous baseline; after the 2026-12-09 switch, the re-derived harness and the selected electrical hardware, about S 11.72–13.72, M 12.80–14.96, L 14.26–16.62 (Nexus pack at L), HD 15.41–17.91 kg with the 6S power system, the grown rear pod (Craig 12:36/12:37 AM PT), the AK45-10 knee block and the drawn ankles (4S with the pod: 14.24–16.86 kg; AK45-10 knee mass not included) after the thumb opposition servos, the 11:11 PM PT BMS change and the rear electronics pod (Craig 11:56 PM PT; were S 10.61–12.23 … HD 14.03–16.30 kg before the pod) (were 10.72–12.26 … 14.14–16.33 kg before them; `docs/SYSTEMS_SPEC.md` section 12; every size is under the 27.2 kg limit, HD high end 9.29 kg under it; the 15 kg cap that HD would have exceeded was dropped); all of those count toward the limit |
| Lower body | 22 DoF = 12 legs (6 × 2) + 10 toes (5 × 2) | Leg IDs 1–12. 5 toes per foot (big toe + 4), one pivot each, tendon drive from shin-mounted servos |
| Hands | 30 DoF = 2 × (4 fingers × 3 + thumb × 3) | Fingers MCP/PIP/DIP, thumb CMC/MCP/IP. One actuator per joint. Servos in a torso pack, tendons in Bowden sheaths |
| Arms | 14 DoF = 2 × (3 shoulder + 1 elbow + 1 forearm roll + 2 wrist) | Locked 2026-12-09. Shoulders Dynamixel (pitch and roll MX-64AT, yaw XM430-W350-T, 12 V, two arm branches; Craig-decided 2026-12-09), elbow STS3215, forearm roll and wrist STS3032 |
| Frame DoF | **66** (67 with V1.1 head yaw) = 12 legs + 10 toes + 30 fingers + 14 arms | Was 12 counted. Arithmetic, servo, wiring and power budget in `docs/SCALE.md` |
| Joints | Tiered: Dynamixel on hips, shoulders, knees; Feetech serial bus elsewhere | Feetech STS buses (two branches, 1 Mbps, register 0x2A writes; one is wired in the V0.8 firmware): toes/hands/wrists/head STS3032, elbows STS3215, ankles STS3250 (12 V). Dynamixel MX-64AT (hip pitch, shoulder pitch/roll), XH540-W150-T (knees) and XM540-W270-T (hip roll) and XM430-W350-T (hip/shoulder yaw) on a third data line, wired as a star with one spur per limb (Craig-decided; IDs and pins in `docs/pinout.md`; MX(2.0) firmware, Craig-approved). Knee: straighter stance (29.95°) plus passive spring assist, passed stall and continuous duty in the Phase 3 / 5 sim with the previous MX-64AT knee (`docs/SIM_RESULTS.md`); the XM540 knee is not re-simulated |
| Skin clearance | Fillets, enclosed pivots, radiused edges | Prevents tear / friction lock on bare frame |
| Power | 5 V logic (3.3 V from the DevKit regulator) / two regulated servo rails, 12 V and 6 V (Craig-decided), from one 4S pack: Turnigy Rapid 5.0 Ah (74 Wh) at S/M, Nexus 4S3P Molicel P50B 15 Ah (216 Wh, 180 A) at L and HD (Panther 6.0 Ah at L until 10:25 PM PT 2026-12-09), with the Enepaq TinyBMS s516 150 A BMS (contactor mode, passive balancing; Craig, 11:11 PM PT), 12 V rail set to 11.5 V | 12 V class: Dynamixel (14 servos) and STS3250 ankles, on six branches (two hip/knee, two ankle, two arm); 125 A main fuse. 6 V: STS3032 and STS3215 elbows. Each rail is split into independent converter branches (none paralleled), each fused (standard ratings ≤ 20 A), all cut by the hardware E-stop, common ground; the SBC has its own 12.0 V branch. Stall-current sizing of wire and fuses in `docs/SYSTEMS_SPEC.md` |
| Brain | ESP32-S3, 100 Hz loop; Jetson-class SBC for inference (not in the motion loop) | Enable pin defaults OFF; `docs/SYSTEMS_SPEC.md` section 6 |

Stand firmware solves sagittal IK, then adds pitch trim on ankle/hip and roll trim on ankle/hip roll (right side sign-flipped).

Articulated toes and fingers are required for full extremity motion and natural skinning. All joints must clear full range bare (no skin) without binding.

**Bare-frame clearance (locked):** every joint reaches its full range on the bare frame with zero skin: no binding, no segment clash, no tendon or wire pinch, and at least 0.5 mm between adjacent parts through the sweep. Details in `docs/SCALE.md`.

## Bench bar (V0.8+)

1. Enable pin stays LOW until IMU init succeeds.
2. IMU fail leaves the rail off and prints `[ERROR]`.
3. Packet is TX-only. No current/temp/ack yet. That is intentional.
4. Nothing is a walking robot until a measurement card is filled.
5. Toe and finger joints must demonstrate full range of motion on the bare frame with no collisions.

## Size variants

One scale parameter drives the leg segment in `cad/unit1_master.scad`; servo pockets step only between real servo classes. Full table, skin weight classes, torso volume and block width: `docs/SCALE.md` (Size variants). Sim results per size: `docs/SIM_RESULTS.md` section 7.

| Variant | Scale | Height | Skin-on mass (est.) | Skin class | Stance knee flexion | Knee, one leg, stall margin (high mass) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| S | 1.00 | 449 mm | 7.25–8.60 kg | Standard | 29.95° | 2.92× |
| M | 1.15 | 516 mm | 7.97–9.48 kg | Standard | 24.0° | 2.85× |
| L | 1.30 | 584 mm | 8.81–10.51 kg | Standard | 19.0° | 2.86× |
| HD (Heavy-Duty) | 1.30, walls × 1.5 | 584 mm | 9.84–11.75 kg | Heavy | 17.0° | 2.85× |

The knee passes stall and a continuous two-leg stand at every size with a straighter stance and a passive spring assist (Craig-approved, t331u). **Update 2026-12-09 10:17 PM PT:** the knee margins and masses in this table come from the earlier sim run with the MX-64AT knee; the knee is now the XH540-W150-T (7.1 N·m stall, 70 rpm) with a re-sized assist, whose margins are in `docs/GAIT_GAP_PROPOSAL.md` and whose sim re-run is still to do. Weak spots are listed in `docs/POLISH_NOTES.md`.

## Repository layout

| Path | Contents |
| :--- | :--- |
| `cad/` | OpenSCAD parts: `femur_knee.scad` (CI-checked parameters), `unit1_master.scad` (S/M/L/HD variants), `hip_block.scad`, `head_shell.scad` (head shell, eyes, jaw), `torso_shell.scad` (torso shell, all six sizes), `shoulder_block.scad` (stacked layout), `servo_cluster.scad`, `dxl_servos.scad`, `knee_assist.scad`, `tendon_takeup.scad`, `toe_joint.scad`, `forefoot.scad`, `finger_joint.scad`, `palm.scad`, `dock.scad`, `ankle_joint.scad` (the ankle joint, all six sizes, hard stops; `docs/ANKLE_JOINT.md`), `ankle_stage.scad` (2.5:1 ankle stage concept, pending the sim), `ankle_linkage.scad` (parallel-linkage ankle, concept envelopes only, not the design of record), `joint_stops.scad` (joint hard-stop ring, plate and pads; table in `joint_stops_data.scad`), `ak45_knee.scad` + `ak45_knee_lib.scad` (the applied AK45-10 knee block: femur, floor plate, yoke, tube, drums, all six sizes), `knee_block_ak45.scad` (superseded AK45 study sketch, kept for the study's numbers), `toe_tendon_spring.scad` (toe flexor spring line: idler, tensioner, slider, anchor, fairlead; docs/TOE_TENDON_REDESIGN.md) |
| `bom/` | `head_design.py` (head shell, eye, jaw and camera fit), `arm_wrist.py` (forearm and wrist servo fit against the joint-stop numbers), `torso_shell.py` (torso shell depth, fill, S mass and CoM delta), `build_bom.py`: the bill of materials as data; `python3 bom/build_bom.py` regenerates `docs/BOM.md` and `docs/BOM.csv`; `mass_budget.py` (mass per size), `mass_gaps.py` (what final() does not carry yet: second contactor, 1/0 AWG feed, F_BANK, toe tendon, S torso deepening; mass and CoM per size; writes `docs/MASS_GAPS.md`), `pelvis_packaging.py` (pelvis and torso fit with the selected parts), `current_study.py` (peak-load battery current), `power_6s.py` (6S battery current and the HD-S pack check), `regen_study.py` (knee and servo regeneration, writes the tables of `docs/REGEN_BRAKING.md`), `dock_study.py` (charge current, dock supply and contacts against the grown pod, writes the tables of `docs/CHARGING_DOCK.md`), `knee_thermal.py` (AK45-10 knee thermal estimate), `ankle_joint.py` (ankle joint heights, stops, mass and CoM), `ankle_stage.py` (ankle stage numbers), `ankle_linkage_study.py` (parallel-linkage ankle: reach, torque, speed, backlash, mass and part count against the drawn ankle), `ankle_dorsi_stage.py` (ankle dorsiflexion headroom beyond 20° per size and the 2.5:1 stage keep-out numbers), `ak45_study.py` (AK45-10 deep knee block study tables), `swing_speed_bar.py` (raised swing-end knee speed bar and the AK45-10 pass/miss per size and voltage), `knee_skin_thermal.py` (skin surface over the AK45-10 knees against the 41 °C cap), `skin_surface_6s.py` (knees, pod and torso skin temperature at 6S; writes `docs/SKIN_SURFACE_MODEL.md`) |
| `sim/` | `budget.py` (mass and current budget), `unit1_sim.py` (models), `variants.py` (S/M/L/HD), `run_sim.py` (writes `docs/SIM_RESULTS.md`), `ak45_knee.py` (AK45 knee block numbers; writes `docs/AK45_KNEE_BLOCK.md`), `sim_mass.py` (the mass the sim carries per size: `mass_budget.final()` plus the AK45-10 knee block; writes `docs/SIM_STEP5.md` (sim step 5: walking speed, Basic and Intermediate tiers, ankle margins), `docs/SIM_MASS.md`), `joint_stops.py` (joint stop sweep; writes `docs/JOINT_STOPS.md` tables, the per-size JSON and `cad/joint_stops_data.scad`), `toe_tendon_study.py` (toe tendon redesign study: writes `sim/toe_tendon_params.json` for the sim job and the tables in `docs/TOE_TENDON_REDESIGN.md`; raw MuJoCo runs in `sim/toe_tendon_results.json`) |
| `firmware/` | ESP32-S3 stand firmware (PlatformIO); `NOTES.md` lists the approved firmware requirements; the hand module (`hand.h`, `hand.cpp` and friends) is described in `docs/HANDS.md` |
| `test/` | pytest: CAD consistency, docs, sim, variants, fab guide, links, BOM, bench procedures |
| `docs/` | Current: `docs/SYSTEMS_SPEC.md`, `docs/BRINGUP_GUIDE.md` (first power-on, bus scan, IMU, knees, first stand), `docs/AK45_KNEE_BLOCK.md` (applied AK45-10 knee block, springs, masses and CoM), `docs/KNEE_ROM_155_STUDY.md` (155° knee study: no to 155°, calf meets thigh at 142–148° with skin), `docs/JOINT_STOPS.md`, `docs/HEAD_DESIGN.md` (head shell, eyes, jaw and camera fit: `cad/head_shell.scad`, `bom/head_design.py`), `docs/ARM_WRIST.md` (forearm and wrist fit against the joint-stop numbers: the forearm cannot hold its three servos, options for Craig), `docs/TORSO_SHELL.md` (torso shell: S depth 100.1 mm so the rear pod sits flush, fill, mass and CoM delta, open fits), `docs/SCALE.md`, `docs/DECISIONS.md`, `docs/SIM_RESULTS.md`, `docs/FAB_GUIDE.md`, `docs/BUILDERS_GUIDE.md`, `docs/BENCH_PROCEDURES.md`, `docs/HANDS.md`, `docs/BOM.md`, `docs/BOM.csv`, `docs/SPEC_SHEET.md`, `docs/POLISH_NOTES.md`, `docs/LOCKS.md`, `docs/DESIGN.md`, `docs/pinout.md`, `docs/DIMENSION_SHEET.md`, `docs/PHASE0.md`, `docs/MEASUREMENT_CARD.md`, `docs/GAIT_GAP_PROPOSAL.md`, `docs/SIZE_LADDER_PROPOSAL.md`, `docs/ANKLE_JOINT.md`, `docs/ANKLE_STAGE.md`, `docs/ANKLE_LINKAGE_STUDY.md` (parallel-linkage ankle study: per-size comparison with the drawn direct-drive ankle, verdict: keep direct drive, option only), `docs/AK45_DEEP_KNEE_PROPOSAL.md` (AK45-10 knees in a deeper block on 6S: fit, mass, speed, thermal, adoption checklist), `docs/ELECTRONICS.md` (wiring: one-line diagram, 6S gauges, harness per size, labels, CAN bus, safety signals, USB link), `docs/TOE_TENDON_REDESIGN.md` (toe tendons that offload the ankle: options, chosen spring line, per-size ankle RMS, mass, CoM, Needs-OK items), `docs/FUSE_PCB.md` (custom two-board mini-blade fuse PCB, 32 positions: current paths, copper and heat estimates, pod fit), `docs/RESERVE_BANK_ELECTRONICS.md` (reserve-bank electronics for the 10S supercap string: ideal-diode OR-ing, bank feed fuse, 15 s watchdog, discharge, service disconnect), `docs/PRINT_MANIFEST.md` (every printed part per size: OpenSCAD command, material, infill, orientation, volume, mass and print-time estimates; generated from the CAD by `tools/print_manifest.py`, measurements in `docs/print_manifest.json`), `docs/COMPONENT_DATA.md` (sourced servo temperature limits, C018 idle and no-load current, skin material data, jaw / neck-tilt / eye load estimates and STS3032 speed against the syllable rate; every number cited, the rest TBD), `docs/KNEE_PAD.md` (135° seated-crouch knee flexion-stop pad: cast Dragon Skin 10 in a femur-neck pocket, first contact 137°, `cad/knee_pad.scad`, `bom/knee_pad.py`), `docs/CF_SPAR_INSERTS.md` (optional carbon-fibre spar inserts in the HD-family femur bar: four 10 x 1 mm strips, stiffness and mass, `cad/cf_spar.scad`, `bom/cf_spar.py`; option only, not in totals) |
| `sim/mujoco/` (geared ankle study) | `sim/mujoco/geared_ankle_study.py` runs the Basic-tier walking, the loads, the dorsiflexion-stop sensitivity and the actuator probe on the stock and the 2.5:1 geared ankle and writes `docs/GEARED_ANKLE_STUDY.md` from the saved `sim/mujoco/geared_ankle_results.json` (sim ESTIMATES; no spec changed); `sim/mujoco/tier_revalidation.py` is the gated Basic, Intermediate, Challenging runner (soft limits read from `docs/joint_stops_<size>.json`, swing-end bars 770/742/718/695/675/675 °/s, later tiers NOT RUN unless the earlier one passes); `test/test_geared_ankle_study.py` |
| `docs/img/` | PNG renders of the CAD (`joint_stops/`, `ak45_knee/`, `ankle/`), made by the manual workflow `.github/workflows/render-images.yml` (Actions, Run workflow: OpenSCAD under xvfb, committed by the workflow; the box cannot commit binary files) |
| `tools/` | `tools/print_manifest.py` exports every printed part with OpenSCAD, measures it and writes `docs/PRINT_MANIFEST.md` and `docs/print_manifest.json` (`--check` is the fast test); STL exports stay git-ignored |
| `hardware/schematics/` | `hardware/schematics/gen_interconnect.py` writes the KiCad-format system netlist `hardware/schematics/unit1_interconnect.net`, the per-size wire list `hardware/schematics/harness_wirelist.csv` and the generated tables of `docs/ELECTRONICS.md` (`--check` for CI) |
| `hardware/fuse_pcb/`, `hardware/reserve_bank/` | KiCad files of the two fuse boards (`docs/FUSE_PCB.md`) and of the reserve-bank electronics schematic (`docs/RESERVE_BANK_ELECTRONICS.md`), with their generator scripts |
| `docs/archive/` | Older design notes, moved here (only their file links were repointed; superseded numbers possible): `BUILD`, `FRAME`, `MASTER_DESIGN`, `OPTIMUS_MAP`, `UBHP-1`, `INDUSTRIAL`, `PIPELINE`, `TORQUE`, `MIN_PARTS`, `OPTIONAL_SHELL`, `VISION`, `CONSTITUTION`, `FAILURES` |
| `.github/` | `.github/workflows/ci.yml` (pytest and the SCAD parameter check) and issue templates |
| repo root | `Unit-1_*_Render.jpg` (Craig's renders), `.gitignore` (Python caches, STL exports, virtualenvs) |

## Check it locally

```
pip install pytest numpy
pytest test -q                      # same tests CI runs
python sim/run_sim.py               # regenerate docs/SIM_RESULTS.md
python sim/variants.py --write      # regenerate the variant block in docs/SCALE.md
python3 bom/build_bom.py            # regenerate docs/BOM.md and docs/BOM.csv
openscad --hardwarnings -D 'variant="M"' -o femur_M.stl cad/unit1_master.scad
```
