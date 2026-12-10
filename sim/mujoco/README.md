# Unit-1 MuJoCo dynamic sim

Generated MJCF model of Unit-1 from the repo's CAD, mass budget (`bom/mass_budget.py`) and stance, plus a scripted
trajectory-controller harness and the Basic tier of the human-motion tests. Size M by default; S, L and HD also build.

## Run

    python3 -m venv .venv && .venv/bin/pip install mujoco numpy imageio     # MuJoCo 4.1.0, Python 3.13 used
    .venv/bin/python sim/mujoco/build_model.py                 # unit1_M.xml + unit1_M.meta.json (all sizes: --size)
    .venv/bin/python sim/mujoco/stand_test.py                  # 10 s servo-only standing hold, exit 0 = PASS
    .venv/bin/python sim/mujoco/basic_tier.py                  # Basic tier -> results/basic_results.json (several minutes)
    .venv/bin/python sim/mujoco/basic_report.py                # -> results/basic_results.md (pass/fail vs human baselines)
    .venv/bin/python sim/mujoco/knee_stance_study.py           # XH540 knee + assist, config vs trimmed stance, all sizes
    .venv/bin/python sim/mujoco/gain_study.py M                # ankle stiffness threshold, XM540 vs XH540 knee
    .venv/bin/python sim/mujoco/standing_check.py --seeds 0,1,2 # 30 s quiet standing, all sizes, ideal vs realistic sensing

`build_model.py` options: `--size S|M|L|HD --mass-case low|mid|high --kp-rad 0.05 --kv-ratio 0.015
--knee-servo XH540-W150-T|XM540-W270-T --no-knee-assist --stance trim|config --out DIR --tag SUFFIX`. The default stance
is the straighter one (`trim`, GAIT_GAP_PROPOSAL s9.5 candidate B: 25.0 / 20.0 / 15.5 / 14.5°), Craig 2026-12-09 22:40 PT.
`openscad` on the PATH is used for the hip / shoulder block volumes.

## Files

- `servos.py`: every servo with its manufacturer URL: stall torque and no-load speed (Dynamixels interpolated to the 11.5 V
  rail; Feetech at their published voltage), mass, envelope, continuous rating. The knee **in this model** is still an **XH540-W150-T stand-in**
  (Craig chose that knee on 2026-12-09 22:17; the design knee is now the AK45-10 V3.0, approved 2026-12-09 11:37 PM PT, and the swap in the sim is **pending**): 6.82 N.m stall and 67.8 rpm at 11.5 V (e-Manual 6.6 / 7.1 N.m and 66 / 70 rpm at 11.1 / 12 V). The Challenging-tier running check (`challenging_tier.py`) therefore compares against this 6.82 N·m stall, not the AK45-10's 7 N·m peak.
- `build_model.py`: generator. Every value not from the repo or a manufacturer is registered as ESTIMATE or TBD in
  `unit1_<size>.meta.json` under `estimates`. The total mass is reconciled to `sim/sim_mass.py` `total_kg()` =
  `bom/mass_budget.py` `final()` + the AK45-10 knee block + the drawn ankle joints (M 12.60-14.77 kg, `docs/sim/SIM_MASS.md`): the knee block, the ankle
  parts (at their drawn heights, axes not moved) and the rear pod are placed explicitly (pod aft of the torso), the rest of the difference to the item-by-item model is a torso lump
  (ESTIMATE placement). `--no-ak45-mass` builds the previous model (`final()` only, everything in one torso lump).
- `mass_com.py`: standing mass and CoM of every size before and after that fix, written to `sim/mujoco/results/mass_com.json` (needs mujoco).
- `harness.py`: `Robot` (servo model, toe tendon coupling, IK, gravity feed-forward), ZMP preview control.
- `sensors.py`: BNO085 and servo-bus timing, noise and quantization; CoM estimate from encoders + IMU (step 1); tilt
  estimator from leg kinematics + gyro (step 2).
- `balance.py`: step 2 standing balance controller (DCM -> ankle pitch / roll, active toes, hip damping) and the
  per-size standing gain set (`apply_gains`).
- `standing_check.py`: quiet standing at every size and mass case, ideal vs realistic sensing, balance controller
  (default) or the step-1 Basic-tier hold (`--controller basic`).
- `gait.py`: footstep plan -> ZMP reference -> preview CoM -> leg IK -> servo targets; `hold_plan` for pose tests.
- `metrics.py`: CoP sway (path, velocity, 95 % ellipse), torque load vs stall / continuous, saturation runs, walking
  speed and steps, swing amplitude and peak velocity, Froude speed.
- `baselines.py`: human baselines with citations (`BASIC`, `INTERMEDIATE`, `CHALLENGING`); unsourced values are `None` (TBD). Knee moment per kg, grip and pinch force: `bom/human_reference_values.py`.
- `basic_tier.py`, `basic_report.py`: the six Basic movements and the results table.
- `intermediate_tier.py`: the Intermediate tier (comfortable walk, 90 deg walking turn, squat depth, rise from a squat as the sit-to-stand proxy, bend to the floor, single-leg stance; stairs NOT RUN, no stair geometry). `python intermediate_tier.py [--only name,name] [--smoke]` writes `intermediate_results.json` / `.md` against the size-scaled bars of `baselines.py` `INTERMEDIATE`. Written 2026-12-10 and **not run for results**: only `--smoke` (short runs that prove the script executes) was run, and it writes nothing.
- `challenging_tier.py`: the Challenging tier (running as an analytic knee-torque and range check, vertical jump, jumping jack). **Parked by Craig's gate** (3 or more Basic failures; `sim/mujoco/results/basic_verdicts.json` has 4): it prints the gate and exits 3 without running anything unless `--override-gate` is given (smoke test, or Craig's go-ahead).
- `stand_test.py`, `gain_study.py`, `knee_stance_study.py`: standing checkpoint and studies; `*_result*.json`, `*.md`: outputs.

## Servo model (all 38 actuators, every Dynamixel and Feetech)

    tau = kp (q_ref - q) + ki * integral + kv qd_ref + tau_ff,   kp = stall / kp_rad (kp_rad 0.05 rad), ki = 0
    motoring (tau and qd same sign): |tau| <= stall (1 - |qd| / w_noload);  braking: |tau| <= stall
    plus implicit joint damping kv = 0.015 kp (in the MJCF), and the knee spring assist as a joint spring.

The torque-speed line runs from the manufacturer stall torque to the no-load speed, so speed gaps show (for example
the hip-roll XM540-W270-T tops out at 173 °/s, the knee XH540-W150-T at 407 °/s). The straight-line shape and the braking cap
are ESTIMATES (ROBOTIS N-T curves sit below the line). `tau_ff` is a static gravity feed-forward (current
feed-forward). Gains are tuned in the sim, not servo firmware values: ESTIMATE. Note: a large kv steals torque because
the implicit damping sits outside the torque clip; kv = 0.12 kp capped joints near 0.8 rad/s and made walking fail; at 12.6 kg, 0.03 kp let the servo-only hold fall after about 13 s while 0.015 kp held 30 s.

ki = 0 is the servo factory default (Dynamixel X / MX(2.0) Position I Gain defaults to 0, ROBOTIS e-Manual; Feetech STS
default I = 0). Until step 1 (2026-12-09 ~22:50 PT) `harness.py` had `ki_ratio = 3.0` (my ESTIMATE) although this README
said "off": that integral term was the 1.8 / 3.1 Hz standing limit cycle behind the 446 mm/s Basic-tier sway.
`tau_ff` is applied as a torque; on the real servos (no torque input in position mode) the firmware would apply it as a
goal-position offset tau_ff / kp, which is the same thing while kp is known (B-series bench item for the fabricator).

Toes (step 1): **10 toes**, 5 per foot, each on its own MTP joint with the CAD ROM (big toe 70° extension / 45° flexion,
lesser 40 / 40, `cad/toe_joint.scad`) and the CAD widths / lengths and slot layout (`cad/forefoot.scad`, big toe medial),
each driven by one STS3032 through its tendon loop (servo `TOE1`, built per size in `build_model.py`): joint torque =
servo torque x channel offset (0.30 x toe depth = 2.7 mm x s) / spool radius (5 mm plain-spool design value; the stepped
spool radii are not drawn: ESTIMATE) x sheath efficiency exp(-mu x bend) (mu 0.075, the midpoint of SCALE.md's assumed
0.05-0.1; 90° shin-to-forefoot bend ESTIMATE) = 0.21 / 0.24 / 0.28 N.m stall per toe at S / M / L-HD; speed scales the
other way. **Tendon coupling across the ankle** (SCALE.md flag B): each radian of ankle pitch or roll bends the toe
sheaths and shifts the line by the 0.2 mm sheath gap (`firmware/NOTES.md`), i.e. 0.074 / 0.064 / 0.057 rad of toe per
rad of ankle at S / M / L-HD, toward extension (sign ESTIMATE until bench B4). The controller compensates it the way
`firmware/NOTES.md` does for the hand (spool command + gap x measured ankle angle; `Robot.toe_comp`). Sheath friction
hysteresis and tendon stretch are not modelled. Fingers are still lumped into the hand.

Knee spring assist (docs/mechanical/GAIT_GAP_PROPOSAL.md section 9.4, option I): r (F0 + k r theta) opposing flexion, drum radius
8.8 / 10.1 / 11.4 / 14.3 mm, preload 39.4 / 34.2 / 30.3 / 24.0 N (S / M / L / HD), k = 0.2 N/mm (ASSUMED rate; spring part TBD).
The second assist spring that engages past 60° (Craig 22:26) is **not modelled** yet: its numbers are not on main.

## Sensing and bus timing (step 1, `sensors.py`)

The controller (100 Hz, `config.h` LOOP_PERIOD_MS) no longer reads the true state. `gait.execute(..., sens=Sensors(r))`
gives it: BNO085 game rotation vector at 200 Hz with the datasheet's 3.7 ms typical latency (CEVA BNO08X datasheet
section 6.8), 0.05° per-sample noise (ESTIMATE) and a 1.5° roll / pitch bias (datasheet static non-heading error,
Figure 6-14), gyro 0.005 rad/s noise (ESTIMATE) + 0.01 rad/s bias; encoders quantized to 4096 counts / rev and aged
by the 1 Mbps SYNC READ (Dynamixel line 1.4 ms mean with Return Delay Time set to 0, 9.4 ms for the last servo at the
factory default 500 us; STS A 0.8 ms; STS B 2 ms); commands land 6 ms after the tick (reads + 1 ms compute + writes).
The CoM is estimated from encoders + IMU by kinematics, anchored on the planned stance feet (no ground-truth CoM or
foot position is used by the controller). Metrics (CoP, CoM) are still measured from the true state, like a force plate.
`basic_tier.py` uses the realistic sensing in every test. Joint stops: knee 0-135° (CAD geometry check,
`docs/sim/SIM_RESULTS.md` section 4) and the toe ROMs come from CAD; every other range is still the AAOS human ROM (the
robot's own stops are not in the CAD: TBD).

## Controllers (scripted, no learning)

Walking and turning: Kajita ZMP preview control (dt 10 ms, 1.6 s horizon) on the planned footsteps, cosine swing-foot
profile, damped-least-squares IK at 100 Hz, linear interpolation at 1 kHz. Stabilizers: ankle-pitch correction
proportional to the measured-minus-planned CoM (rad/m), stance-foot re-anchoring after slips, gravity feed-forward with
the planned load share. All gains ESTIMATE.

### Standing balance (step 2, `balance.py`; 2026-12-09 ~11:20 PM PT)

On measured signals only, at the 100 Hz tick, added to the gravity feed-forward (on the servos: a goal-position offset).

- **Tilt**: leg kinematics (loaded foot flat) + BNO085 gyro, complementary filter 0.3 s (`sensors.TiltEstimator`). The
  IMU orientation alone (0.05° per-sample noise x CoM height) drove the ankle torque: 150 mm/s sway.
- **Capture point**: DCM error xi = e + v / w0 (CoM from kinematics, velocity by low-passed finite difference, 30 ms).
  CoP target = K_XI x xi (2.0 sagittal, 0.5 lateral), low-passed 100 / 60 ms, clipped to heel..toe tip minus 25 %.
- **Ankle** pitch / roll torque = m g x load share x CoP target, capped at 85 % stall.
- **Toes, active**: compliant (STS P gain / 10) with a 25 % stall baseline grip that loads the 10 toe pads; the ankle
  carries forward demand alone up to 25 % of its cap, then the toes curl (up to 85 % toe stall). No toe help backward
  or sideways (a toe only pushes down ahead of the MTP line).
- **Hip** damping from the gyro (0.1 x m g z / w0).
- **Standing gain set** (`apply_gains`, before settle): servo D gain x 4 / 5 / 8 / 8 on hip roll and ankle roll and
  x 1 / 1 / 3.5 / 3.5 on ankle pitch at S / M / L / HD. This is what killed the 3 Hz side-to-side limit cycle; it also
  caps those joint speeds in the sim (about 0.4-0.8 rad/s roll, 1 rad/s ankle pitch at L / HD), so walking will need its
  own set. All gains ESTIMATE (tuned in sim).

Results (`sim/mujoco/results/standing_check.md`, 30 s, realistic sensing, seeds 0-2; before = `sim/mujoco/results/standing_check_basic.md`): every size and
mass case stands under the 4.54 mm/s bar: S 2.7-4.1, M 3.6-4.3, L 3.7-4.1, HD 2.7-3.4 mm/s (before: 172-438 mm/s);
lateral CoP RMS 0.1 mm (before 27-32 mm at S / M). Steady ankle-pitch peak 18-35 % stall, RMS / continuous 0.52-0.89.
Sensitivity (`scratch` runs, not committed): roll D +-25 % keeps 7 of 8 cases under the bar; ankle-pitch D +-25 % keeps 11
of 16 (worst 31 mm/s, S mid at x 1.25) - the bench tunes ankle-pitch D per size. Gyro noise 0.02 rad/s instead of 0.005
gives 12-13 mm/s at M high and HD. Push recovery (0.1 s push at the pelvis, mid mass, largest survived): forward
0.9 -> 1.2 (S), 1.6 -> 2.2 (M), 1.6 -> 1.6 (L), 1.9 -> 2.2 N·s (HD) toes off -> on; backward toes cost 0.3-0.4 N·s at
S / M (the grip shifts the CoP forward), none at L / HD; sideways no change except S (4.1 -> 3.8 N·s). Push numbers
are a 7-step bisection (about 3 N resolution): ESTIMATE.

### Ankle study (step 3, `ankle_study.py`; 2026-12-09 ~11:50 PM PT)

`python sim/mujoco/ankle_study.py` → `sim/mujoco/results/ankle_study.json` / `.md`. It covers all six sizes, including the size-ladder rows
HD-S and HD-M (`size_ladder.py`: in-memory rows, sim only, until the proposal is adopted). Two ankle models are compared:
- **stock STS3250** (`build_model.py --ankle stock`);
- **STS3250 + the 2.5:1 stage of `docs/mechanical/ANKLE_STAGE.md`** (`--ankle geared`).

Both include the STS3250 rotor inertia reflected through its 1/345 gearbox (ESTIMATE, 0.0119 kg·m²) and its 0.5°
backlash. The geared model adds the stage: efficiency 0.95, 3.6e-5 kg·m², 0.30° gear play that the servo encoder
does not see, and 2 × 187 g per leg on the shin. Both have the same output stiffness and damping.

The cases are:
- 30 s stand;
- one-leg stance with a 10 s hold;
- a slow weight shift;
- forward, backward and side push limits by bisection;
- toes on and off;
- a sensitivity run (η 0.92, 0.41°);
- a low-D push check.

Results are in `sim/mujoco/results/ankle_study.md`. With the stock STS3250 there are no falls in any case at any size. Standing and the
one-leg hold stay under its rated torque. Side pushes reach stall from M up, and forward pushes from HD-M up. Weight-shift roll RMS is
1.2–1.5 × rated at HD-S, HD-M, L and HD. Toe offload is +5–10 % on continuous pitch: with Bowden toes reacting on the
foot, the toes extend support rather than unload the ankle.

The 2.5:1 stage is out of scope (parent, 11:46 PM PT), so the robot keeps the stock STS3250; the geared rows are kept
as data. One-leg plans lower the pelvis as the CoM moves sideways (`gait.py` accepts a `pel_z` array) so that the
unloaded knee is not driven straight.

## Firmware leg IK fix (step 4, 2026-12-10)

`firmware/src/main.cpp` `solveLegIK` used to set `ankle = -(hip + knee)`. In its own frame the hip is forward-positive
and the knee (acos, >= 0) is flexion, so a level sole needs `ankle = hip - knee`. The old line was off by 2 × hip:
- S: -40.9° against -19.0° at the old stance;
- M: -31.9° against -16.0°.

It also used a `side` flip that picked the backward-knee solution for targets with x >= 0.

Step 4 makes three changes:
- It sets `ankle_rad = hip_rad - knee_rad`.
- It always uses the knee-forward solution (`hip = alpha + beta`).
- It sets the straighter stance from Craig's 10:40 PM PT decision: S `(-15, -214.3)` mm, 25° knee flexion. The other
  sizes are listed in `config.h`.

`test/firmware/test_unit1.py` mirrors the solver and checks that the sole is level and that forward kinematics close back to
the target. The sim is unchanged, since its own IK already used the consistent form. Still open for the bench (B25):
per-joint sign and zero constants, and mirroring the right leg's commands (it still gets the left leg's).

## Walking, Basic and Intermediate tiers (step 5, 2026-12-10)

Results: `docs/sim/SIM_STEP5.md` (generated by `step5_report.py` from the files below). All numbers are sim ESTIMATES.

- **Run order.** Build (`build_model.py`, default = stock STS3250 ankle, AK45-10 knees, `sim/sim_mass.py` masses, soft limits read from `docs/mechanical/joint_stops/joint_stops_<size>.json`), then `standing_check.py --seeds 0,1,2`, `ankle_margin.py`, `walk_study.py`, `basic_tier.py --size X --out basic_results_X.json` + `basic_report.py basic_results_X.json`, then `step5_report.py`.
- **Reporting fix (the weight-shift roll "fight").** The logs recorded `ctrl`, which includes `kv * qd_ref`, so a moving joint read about `kv * qd` too high. `harness.Robot.tau_net = out - kv * qd` is the delivered servo torque and every log and report now uses it. The dynamics are unchanged (a clip on the net torque was tried and reverted: it broke M walking).
- **AK45-10 knee in the sim.** `servos.py` `AK45-10` (7 N.m peak, 2.5 rated, 150 rpm at 24 V scaled to 22.2 V on a linear line, reflected rotor inertia from `sim/ak45_knee.py`); the stage-1 spring (drum radius and the picked torque at the stance) is read from `sim/ak45_knee.py` when a model is built. Stage 2 is not modelled (not reached in these tests). `--knee-servo XH540-W150-T` rebuilds the old model.
- **Walking.** `walk_study.py`: ZMP preview plan (`gait.plan`), feet at the stance width, pelvis lowered as the CoM moves sideways, single-support ZMP inset (`zmp_in`), a walking D-gain set `(3, 1)` or `(5, 1)` (roll, ankle pitch multipliers) instead of the standing `SIZE_DAMPING`. Search over step length, timing, inset and D set at mid mass, then the top four per size re-run at seeds 0-2 and mid / high mass; the reported speed is the slowest of the six. Foot-placement feedback on the DCM error (`gait.execute step_fb`) is implemented and did not help (off).
- **Basic tier.** `basic_tier.py` now defaults to `--controller balance` (step 2 balance controller in the loop, the walk and turn use the `walk_study.py` setting of that size); `--controller legacy` is the step 1 scripted controller. `basic_report.py <file>` writes `basic_results_<size>.md` and `basic_verdicts_<size>.json`.
- **Intermediate tier.** `intermediate_tier.py --controller balance` (default; `legacy` = the step 1 scripted controller) for each size, results `intermediate_results_<size>.*`; the walk and turn use the `walk_study.py` setting. Squat, rise and bend fail at the first 4 cm of drop because the ankle's -20 deg dorsiflexion stop is reached (stance ankle about -14 deg).
- **Toe tendons.** `build_model.py --toe-anchor shin ...` (tendon reacting on the shin; parameters anchor, ankle arm, series spring, share) is kept as a parameter set and is OFF. The redesign that landed (`docs/mechanical/TOE_TENDON_REDESIGN.md`, a passive plantar spring line on the shank) is applied in `harness.py` when `UNIT1_SPRING_LINE=1` is set (`ankle_margin_springline.*`, `standing_check_springline.*`); default runs are without it.
- **Shoulder yaw sign.** The left shoulder-yaw range was mirrored; the left joint is now (-internal, +external) and the right side mirrors it.

## Conventions

+x forward, +y robot left, +z up. Hinge axes: pitch +y, roll +x, yaw +z; positive pitch swings a hanging limb backward,
so hip, shoulder, elbow, neck and wrist flexion are negative and knee flexion is positive. Joint ranges are AAOS human
normal ROM placeholders, not the robot's mechanical stops (TBD).

## Known limits

No self-collision; foot friction 1.0 sliding / 0.005 torsional (ESTIMATE, sole material not selected); armature 0 (TBD);
joint stops other than knee and toes TBD; servo-internal encoder quantization and tendon stretch not modelled; the
hip / shoulder block volume is not scaled with s (pre-existing; total mass is reconciled to the budget, only its
placement is affected). The servo-only standing hold is sensitive to the drop transient near the gain threshold.

## Results in this commit (size M unless noted; 2026-12-09)

- `standing_result_{low,mid,high}.json` (M) and `standing_result_{S,L,HD}.json`: 30 s servo-only hold at kp_rad 0.05,
  kv 0.015 kp. M mid and high pass; M low, S, L and HD fall (the 10 s checks of the same settings vary run to run near the threshold).
- `sim/mujoco/results/knee_stance_study.json`: XH540-W150-T knee + assist, config.h stance vs the option-I trim, mid and high mass, 10 s.
- `sim/mujoco/results/gain_study.json`: ankle stiffness threshold, XM540 (no assist) vs XH540 (+ assist) knee, M mid. **Run at kv 0.03 kp**
  (before the damping change), 10 s.
- `sim/mujoco/results/basic_results.json`, `sim/mujoco/results/basic_results.md`, `sim/mujoco/results/basic_verdicts.json`: Basic tier, pass/fail against the size-scaled bar.
  **Pre-step-1** (ideal sensing, ki 3.0, config stance, lumped toes): superseded when the Basic tier is rerun.
- `sim/mujoco/results/standing_check.json` / `.md` (step 2): 30 s quiet standing at every size and mass case with the balance controller,
  ideal vs realistic sensing (seeds 0-2), straighter stance (Craig 22:40), 10 active tendon toes, loads after the first
  second in % stall and N·m. `sim/mujoco/results/standing_check_basic.json` / `.md`: the same with the step-1 Basic-tier hold (before).
  `basic_results*` still predate step 2 (the Basic tier is rerun in step 5).
