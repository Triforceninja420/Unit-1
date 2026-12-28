# T-800 showcase sims

Three MuJoCo showcase sims of the T-800 that anyone can run. Each one opens the MuJoCo viewer and loops.

| Sim | What it shows |
| --- | --- |
| `T-800_Runs` | One continuous arc: idle, walk (aiming for 3 MPH), power walk (6 MPH), jog (12 MPH), sprint (18 MPH), then slowing back down. The on-screen speed is measured from the planted foot. |
| `T-800_Jumps` | A maximum standing high jump of about 6 ft, and a sprint long jump of about 32 ft that lands straight back into a sprint. |
| `T-800_Kung-Fu` | Ten martial-arts moves: flow combo, karate chop, boxing combo, elbow strike, front snap kick, side thrust kick, roundhouse kick, low sweep, spinning heel kick, and flying jump kick. |

> **Note:** `T-800_Kung-Fu` is a first pass. We are polishing up the kung fu next week.

## Run the showcase sims

Python 3.10 or newer. From the repository root:

```
pip install -r sim/robo_rampage_locomotion/requirements.txt
python sim/robo_rampage_locomotion/T-800_Runs.py
python sim/robo_rampage_locomotion/T-800_Jumps.py
python sim/robo_rampage_locomotion/T-800_Kung-Fu.py
```

On macOS, use `mjpython` instead of `python` so the MuJoCo viewer can open. Add `--headless` to print the results without opening a window.

The viewers replay trajectories that were computed ahead of time and stored in `assets/`:

- `showcase_physics.npz.b64`: the run arc. MuJoCo integrates gravity and foot-ground contact while PD actuators track a mocap gait. Facing, forward travel, and pelvis height are assisted toward the mocap. The walk segment is the mocap itself.
- `showcase_jumps.npz.b64`: the jumps. Takeoff comes from leg push-off and the flight is under gravity, with the takeoff and landing blended into sprint strides. The standing jump uses a boosted push-off to show the robot at its limit.
- `showcase_kungfu.npz.b64`: recorded MuJoCo physics trajectories from the Unit-1 kung fu work, retargeted onto the T-800 by joint name and grounded to the floor.

`assets/t800/` holds the T-800 model, meshes, and textures the viewers draw.

---

# Robo Rampage locomotion sims: 18 MPH run and 6 ft jump

Standalone, headless MuJoCo sims of the Robo Rampage game character (the T-800 rig used by the game).
They run the same controller code the game uses, outside the game:

- `physics_running.py`: `PhysicsRunner`, the 18 MPH running controller (walk 6 MPH, jog 12 MPH, sprint 18 MPH).
- `physics_jump.py`: `PhysicsJumper` and `compute_jump_plan`, the speed-gated jump (walk hop, 12 MPH leap, 18 MPH super jump, tap vs hold, 1.83 m = 6 ft maximum).
- `jump_input.py`: the game's jump button logic (0.12 s crouch wind-up, hold for 0.085 s or more = held jump, 0.18 s cooldown after landing).
- `host.py`: a small stand-in for the game character object that `PhysicsRunner` reads and writes.
- `run_sprint.py`, `run_jump.py`: command-line runners that print measured results.
- `assets/mocap/unit1_game_char_v4_ref.npz.b64`: gait reference clips (idle, walk, power_walk, jog, sprint; 64 frames each).
- `assets/mocap/cmu_jump_stand_16_02.npz.b64`: CMU subject 16 trial 02 standing jump, retargeted. It is used by the game's older jump animation path; `PhysicsJumper` does not read it, and it is included for reference.

## Setup

Python 3.10 or newer.

```
pip install mujoco numpy
```

Run the commands below from the repository root.

## Run the 18 MPH sprint

```
python sim/robo_rampage_locomotion/run_sprint.py
python sim/robo_rampage_locomotion/run_sprint.py --speed-mps 5.36 --seconds 10
python sim/robo_rampage_locomotion/run_sprint.py --json
python sim/robo_rampage_locomotion/run_sprint.py --viewer
```

## Run the jumps

```
python sim/robo_rampage_locomotion/run_jump.py --all
python sim/robo_rampage_locomotion/run_jump.py --speed-mps 8.05 --held
python sim/robo_rampage_locomotion/run_jump.py --speed-mps 8.05 --button-hold-s 0.20
python sim/robo_rampage_locomotion/run_jump.py --speed-mps 8.05 --button-hold-s 0.03
python sim/robo_rampage_locomotion/run_jump.py --viewer --speed-mps 8.05 --held
```

`--viewer` opens the MuJoCo viewer and needs a display. Everything else is headless and finishes in a few seconds.

## What is physics and what is not

Read this before quoting the numbers.

**Run (18 MPH).** Forward travel is imposed. The game moves the character across the street itself and passes the current speed to `PhysicsRunner` as `move_speed`. Inside the runner the pelvis is held near the local origin by a horizontal spring (a treadmill frame), and the floor friction is set very low (0.02) so the stance foot is not dragged. The printed `imposed travel` is the commanded speed times time. It is not a distance produced by the legs pushing off the floor. The joint motion is MuJoCo physics: 38 joints driven by finite-torque PD actuators that track a speed-blended mocap reference, with real link masses, joint limits and foot-ground contacts. The vertical pelvis motion is partly assisted: the runner applies a gravity-compensated vertical force on the root (about 85% of body weight plus a spring toward a target pelvis height), so the running bounce is not pure ballistic flight. Root pitch, roll and yaw are held by a balance torque on the root.

**Jump.** Vertical motion is MuJoCo physics. No vertical force is applied to the root in any phase. The legs crouch, the hip, knee and ankle actuators extend against the floor, the foot-ground contact force launches the body, gravity governs the flight, and the legs absorb the landing. The airborne poses (hop, running leap, sprint super leap) are reference joint targets for the PD actuators. Root pitch and roll use a balance torque. The horizontal pelvis position is held near the origin by a soft spring, so the jump sim does not travel forward; in the game the forward travel during a jump comes from the game loop carrying the takeoff speed.

The jump height target is the planned pelvis rise. The measured pelvis, foot and centre-of-mass rises are printed separately and do not all equal the target.

## Measured results

Measured on Linux, Python 3.13, MuJoCo 4.1.0. Results can differ slightly across MuJoCo versions.

Run, 12 s at a commanded 8.05 m/s (18.01 MPH), sprint gait, 2.180 Hz cadence:

| quantity | value |
|---|---|
| measured speed (median backward speed of the stance foot relative to the pelvis) | 8.128 m/s (18.18 MPH) |
| imposed travel (commanded speed x time) | 96.60 m |
| steady pelvis height (after 3 s) | 0.771 to 1.358 m, mean 1.011 m |
| steady pelvis tilt | max 28.6 deg, mean 17.3 deg |
| max pelvis drift from the local origin | 0.326 m |
| trips | 0 |

Jumps (`--all`):

| speed | input | tier | target | foot rise | pelvis rise | CoM rise | takeoff vz | landing tilt | upright |
|---|---|---|---|---|---|---|---|---|---|
| 0.00 MPH | tap | hop | 0.350 m | 0.380 m | 0.340 m | 0.355 m | 2.52 m/s | 3.9 deg | yes |
| 5.93 MPH | tap | hop | 0.350 m | 0.354 m | 0.300 m | 0.315 m | 2.76 m/s | 7.0 deg | yes |
| 5.93 MPH | hold | hop | 0.620 m | 0.496 m | 0.447 m | 0.469 m | 3.19 m/s | 4.4 deg | yes |
| 11.99 MPH | tap | jog_leap | 0.650 m | 0.781 m | 0.605 m | 0.655 m | 3.67 m/s | 8.4 deg | yes |
| 11.99 MPH | hold | jog_leap | 1.150 m | 1.345 m | 1.200 m | 1.244 m | 5.66 m/s | 16.2 deg | yes |
| 18.01 MPH | tap | super_leap | 0.910 m | 1.206 m | 0.881 m | 0.964 m | 4.97 m/s | 14.5 deg | yes |
| 18.01 MPH | hold | super_leap | 1.830 m | 1.706 m | 1.531 m | 1.612 m | 6.97 m/s | 18.4 deg | yes |

The held sprint jump is planned at 1.83 m (6 ft). In this standalone run the measured pelvis rise is 1.531 m (about 5.0 ft) and the foot rise is 1.706 m (about 5.6 ft). Every jump goes through load, push, flight and land and finishes upright.

Button check at 18.01 MPH: holding the button 0.20 s gives a held jump (target 1.830 m); holding it 0.03 s gives a tap jump (target 0.910 m).

## Game changes that enable the 18 MPH run and the 6 ft jump

Found by comparing the game's run and jump builds with the earlier game baseline. The baseline rig file `human_t800.xml` is byte-identical in the baseline, the run build and the jump build, so the rig changes are not in that file. They are in the physics models that `physics_running.py` and `physics_jump.py` build in code, which keep the same 40 bodies, 39 joints and 45 qpos values as `human_t800.xml`.

Rig and model:

- Masses: the baseline `human_t800.xml` gives every body a placeholder 0.1 kg (3.9 kg total) and no joint limits. Both physics models use real link masses, 97.52 kg total (pelvis 46.0, each thigh 10.2, each shank 4.8, each foot 1.4, head 5.0, and so on).
- Joint limits added, for example hip pitch -2.15 to 0.55 rad, knee 0 to 2.35 rad, ankle pitch -0.65 to 0.85 rad, shoulder pitch -2.75 to 1.05 rad, elbow -2.4 to 0.05 rad.
- Joint damping and armature added. Run model: armature 0.03; damping hip 1.36, knee 1.02, ankle 0.59, toes 0.34. Jump model: armature 0.025; damping hip 0.98, knee 0.70, ankle 0.42, toes 0.24. Toe joints get stiffness 8.
- Contacts: primitive collision shapes instead of the visual meshes. Run model uses implicitfast, low treadmill floor friction 0.02, and critically damped contacts. Jump model uses implicitfast, 0.004 s timestep, floor and foot friction 0.98, contact solref 0.010 / 1.0.
- No MuJoCo actuators (`nu = 0`). Joint torques are computed as PD torques and applied through `qfrc_applied`, clipped to per-joint torque limits.

Actuator strength and gains (PD, per joint):

- Run: hip pitch kp 950, kd 45, torque limit 850 N m; knee 850 / 40 / 750; ankle pitch 480 / 26 / 420; hip roll 340 / 28 / 260; hip yaw 280 / 24 / 220.
- Jump: hip pitch kp 950, kd 42, torque limit 1100 N m; knee 900 / 38 / 1000; ankle pitch 520 / 24 / 550; hip roll 360 / 26 / 300; hip yaw 280 / 22 / 240.

Gait and speed:

- Speed-blended gait reference from `unit1_game_char_v4_ref.npz`, with sprint amplification above 4.8 m/s (front knee drive, rear-leg hip extension and ankle push-off, forward lean of about 18 to 20 deg at 18 MPH).
- Cadence tied to speed: 1.42 Hz at 6 MPH, 1.85 Hz at 12 MPH, 2.18 Hz at 18 MPH.
- Game speeds stay walk 2.65, jog 5.36, sprint 8.05 m/s. The run build changed sprint acceleration to `6.4 * (1 - 0.42 * speed / 8.05)` so jog and sprint carry momentum, and allows full sprint only when moving forward.

Jump:

- `compute_jump_plan` gates the jump by takeoff speed and blends smoothly: hop at walking speed, running leap around 12 MPH, super leap around 18 MPH. Tap targets 0.35 / 0.65 / 0.91 m; hold targets 0.62 / 1.15 / 1.83 m. 1.83 m is the cap.
- Push-off drive comes from calibrated curves per tier (`_HOP_PUSH_CURVE`, `_JOG_PUSH_CURVE`, `_SPRINT_PUSH_CURVE`), mapping target pelvis rise to drive power.
- Game loop: grounded-only jump, 0.12 s wind-up, hold 0.085 s or more selects the held jump, 0.18 s landing cooldown, takeoff keeps the current ground speed with no artificial sprint boost.

## Tests

```
pip install pytest
python -m pytest test/sim/test_robo_rampage_locomotion.py -v
```

The tests check the jump plan heights and speed gates with numpy only, so they run in CI, which installs only pytest and numpy. The full MuJoCo runs are checked too when MuJoCo is installed, and skipped otherwise.
