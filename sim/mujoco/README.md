# Unit-1 MuJoCo dynamic sim

Generated MJCF model of Unit-1 from the repo's CAD, mass budget (`bom/mass_budget.py`) and stance, plus a scripted
trajectory-controller harness and the Basic tier of the human-motion tests. Size M by default; S, L and HD also build.

## Run

    python3 -m venv .venv && .venv/bin/pip install mujoco numpy imageio     # MuJoCo 4.1.0, Python 3.13 used
    .venv/bin/python sim/mujoco/build_model.py                 # unit1_M.xml + unit1_M.meta.json (all sizes: --size)
    .venv/bin/python sim/mujoco/stand_test.py                  # 10 s servo-only standing hold, exit 0 = PASS
    .venv/bin/python sim/mujoco/basic_tier.py                  # Basic tier -> basic_results.json (several minutes)
    .venv/bin/python sim/mujoco/basic_report.py                # -> basic_results.md (pass/fail vs human baselines)
    .venv/bin/python sim/mujoco/knee_stance_study.py           # XH540 knee + assist, config vs trimmed stance, all sizes
    .venv/bin/python sim/mujoco/gain_study.py M                # ankle stiffness threshold, XM540 vs XH540 knee

`build_model.py` options: `--size S|M|L|HD --mass-case low|mid|high --kp-rad 0.05 --kv-ratio 0.015
--knee-servo XH540-W150-T|XM540-W270-T --no-knee-assist --stance config|trim --out DIR --tag SUFFIX`.
`openscad` on the PATH is used for the hip / shoulder block volumes.

## Files

- `servos.py`: every servo with its manufacturer URL: stall torque and no-load speed (Dynamixels interpolated to the 11.5 V
  rail; Feetech at their published voltage), mass, envelope, continuous rating. The knee is the **XH540-W150-T**
  (Craig, 2026-12-09 22:17): 6.82 N.m stall and 67.8 rpm at 11.5 V (e-Manual 6.6 / 7.1 N.m and 66 / 70 rpm at 11.1 / 12 V).
- `build_model.py`: generator. Every value not from the repo or a manufacturer is registered as ESTIMATE or TBD in
  `unit1_<size>.meta.json` under `estimates`. The total mass is reconciled to `bom/mass_budget.py` `final()`
  (M 11.73-13.47 kg; the difference to the item-by-item model is a torso lump: ESTIMATE placement).
- `harness.py`: `Robot` (servo model, sensing, IK, gravity feed-forward), ZMP preview control.
- `gait.py`: footstep plan -> ZMP reference -> preview CoM -> leg IK -> servo targets; `hold_plan` for pose tests.
- `metrics.py`: CoP sway (path, velocity, 95 % ellipse), torque load vs stall / continuous, saturation runs, walking
  speed and steps, swing amplitude and peak velocity, Froude speed.
- `baselines.py`: human baselines with citations; unsourced values are `None` (TBD).
- `basic_tier.py`, `basic_report.py`: the six Basic movements and the results table.
- `stand_test.py`, `gain_study.py`, `knee_stance_study.py`: standing checkpoint and studies; `*_result*.json`, `*.md`: outputs.

## Servo model (all 30 actuators, every Dynamixel and Feetech)

    tau = kp (q_ref - q) + ki * integral (off by default) + kv qd_ref + tau_ff,   kp = stall / kp_rad (kp_rad 0.05 rad)
    motoring (tau and qd same sign): |tau| <= stall (1 - |qd| / w_noload);  braking: |tau| <= stall
    plus implicit joint damping kv = 0.015 kp (in the MJCF), and the knee spring assist as a joint spring.

The torque-speed line runs from the manufacturer stall torque to the no-load speed, so speed gaps show (for example
the hip-roll XM540-W270-T tops out at 173 °/s, the knee XH540-W150-T at 407 °/s). The straight-line shape and the braking cap
are ESTIMATES (ROBOTIS N-T curves sit below the line). `tau_ff` is a static gravity feed-forward (current
feed-forward). Gains are tuned in the sim, not servo firmware values: ESTIMATE. Note: a large kv steals torque because
the implicit damping sits outside the torque clip; kv = 0.12 kp capped joints near 0.8 rad/s and made walking fail; at 12.6 kg, 0.03 kp let the servo-only hold fall after about 13 s while 0.015 kp held 30 s.

Toes: one lumped toe joint per foot (range 40° each way from `cad/toe_joint.scad`), driven by a "TOE5" pseudo-servo:
5 STS3032 through the 5 mm spool / 2.7 mm toe channel (docs/SCALE.md), 1.19 N.m stall. Fingers are lumped into the hand.

Knee spring assist (docs/GAIT_GAP_PROPOSAL.md section 9.4, option I): r (F0 + k r theta) opposing flexion, drum radius
8.8 / 10.1 / 11.4 / 14.3 mm, preload 39.4 / 34.2 / 30.3 / 24.0 N (S / M / L / HD), k = 0.2 N/mm (ASSUMED rate; spring part TBD).
The second assist spring that engages past 60° (Craig 22:26) is **not modelled** yet: its numbers are not on main.

## Controllers (scripted, no learning)

Walking and turning: Kajita ZMP preview control (dt 10 ms, 1.6 s horizon) on the planned footsteps, cosine swing-foot
profile, damped-least-squares IK at 100 Hz, linear interpolation at 1 kHz. Stabilizers: ankle-pitch correction
proportional to the measured-minus-planned CoM (rad/m), stance-foot re-anchoring after slips, gravity feed-forward with
the planned load share. All gains ESTIMATE.

## Firmware finding to bench-check (not changed here)

`firmware/src/main.cpp` `solveLegIK` sets `ankle = -(hip + knee)`. In its own frame hip is forward-positive and knee
(acos, >= 0) is flexion, so a level sole needs `ankle = hip - knee`. The two differ by 2 x hip: S stance -40.9° vs -19.0°
(21.9° off), M -31.9° vs -16.0°. No fixed servo sign or zero offset can absorb a target-dependent 2 x hip term, so this
looks like a bug, not a convention difference; `degToCounts` has no per-joint sign or offset either, and the right leg
gets the left leg's commands. Second finding: the `side` term selects the backward-knee solution for x >= 0. The
sim uses `q_ankle = -(q_hip + q_knee)` in its own signed frame, where the knee is negative-sense (that is the same
formula with the signs made consistent). Physical check: `docs/BENCH_PROCEDURES.md` B25.

## Conventions

+x forward, +y robot left, +z up. Hinge axes: pitch +y, roll +x, yaw +z; positive pitch swings a hanging limb backward,
so hip, shoulder, elbow, neck and wrist flexion are negative and knee flexion is positive. Joint ranges are AAOS human
normal ROM placeholders, not the robot's mechanical stops (TBD).

## Known limits

No sensor noise or delay (quiet-standing sway is not comparable to a human's without them); no self-collision; foot
friction 1.0 (ESTIMATE); armature 0 (TBD); joint stops TBD; the servo-only standing hold is sensitive to the drop
transient near the gain threshold (M low mass falls at kp_rad 0.05 but stands at 0.04 and 0.06).

## Results in this commit (size M unless noted; 2026-12-09)

- `standing_result_{low,mid,high}.json` (M) and `standing_result_{S,L,HD}.json`: 30 s servo-only hold at kp_rad 0.05,
  kv 0.015 kp. M mid and high pass; M low, S, L and HD fall (the 10 s checks of the same settings vary run to run near the threshold).
- `knee_stance_study.json`: XH540-W150-T knee + assist, config.h stance vs the option-I trim, mid and high mass, 10 s.
- `gain_study.json`: ankle stiffness threshold, XM540 (no assist) vs XH540 (+ assist) knee, M mid. **Run at kv 0.03 kp**
  (before the damping change), 10 s.
- `basic_results.json`, `basic_results.md`, `basic_verdicts.json`: Basic tier, pass/fail against the size-scaled bar.
