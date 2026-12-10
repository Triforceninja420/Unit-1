# WALKING_CONTROLLER.md — DCM walking and balance controller (sim), Basic tier at all six sizes

Written 2026-12-10 about 5:28 AM PT by Jade. Code: `sim/mujoco/dcm_walk.py` (controller), `sim/mujoco/dcm_basic.py` (Basic tier with it, collect and ankle pick), `sim/mujoco/reach_bound.py` (static reach bound), `sim/mujoco/dcm_walk_params.json` (tuned settings per size), results `sim/mujoco/results/walking_controller_results.json` and `sim/mujoco/results/reach_bound.json`, test `test/sim/test_walking_controller.py` (runs without MuJoCo). **Every number here is a sim ESTIMATE** (MuJoCo, no hardware data). Hardware as on main at the time of the run: stock STS3250 ankle (or the 2.5:1 stage where noted), 20° dorsiflexion stop, AK45-10 knee with the 135° limit, joint stops and masses from `sim/mujoco/build_model.py` on main (longer forearms included; the forearm mass is not yet in `bom/mass_budget.py` final(), so it is not in these models either), the thigh-mounted toe spring at every size (2.5 N/mm at S, 3.0 at the others, `sim/toe_tendon_params.json`). Realistic sensing (`sim/mujoco/sensors.py`: 100 Hz loop, delayed and quantised encoders, BNO085 gyro, 6 ms command delay), mid mass, seed 0. No spec, stop or mass was changed.

## 1. Result per size

Bars are `sim/mujoco/basic_report.py`'s size-scaled human bars (k = H / 1740 mm: slow walk 0.95 √k m/s, turn 1.53 √k s, reach 0.424 k m, arm swing 16° p2p and 57 / √k °/s at the Froude-scaled frequency 0.9 √(1740 / H) Hz, quiet standing CoP velocity 8.33 √k mm/s). Ankle: the per-size pick of section 6.

| Size | Ankle | Quiet standing | Slow walk | Turn 90° | Forward reach | Arm swing | Basic |
|---|---|---|---|---|---|---|---|
| S | stock | **PASS** 0.20 / ≤ 4.23 mm/s | FAIL 0.210 / ≥ 0.483 m/s | **PASS** 0.619 / ≤ 0.777 s | FAIL 0.075 / ≥ 0.109 m | **PASS** 32.7° / ≥ 16°, 135 / ≥ 112 °/s | FAIL (3 of 5) |
| HD-S | stock | **PASS** 1.75 / ≤ 4.39 mm/s | FAIL 0.216 / ≥ 0.501 m/s | **PASS** 0.750 / ≤ 0.806 s | FAIL 0.068 / ≥ 0.118 m | **PASS** 33.3° / ≥ 16°, 139 / ≥ 108 °/s | FAIL (3 of 5) |
| M | stock | **PASS** 0.36 / ≤ 4.54 mm/s | FAIL 0.238 / ≥ 0.517 m/s | **PASS** 0.747 / ≤ 0.833 s | FAIL 0.079 / ≥ 0.126 m | **PASS** 34.3° / ≥ 16°, 139 / ≥ 105 °/s | FAIL (3 of 5) |
| HD-M | stock | **PASS** 0.47 / ≤ 4.69 mm/s | FAIL 0.206 / ≥ 0.534 m/s | **PASS** 0.768 / ≤ 0.860 s | FAIL 0.077 / ≥ 0.134 m | **PASS** 34.6° / ≥ 16°, 143 / ≥ 101 °/s | FAIL (3 of 5) |
| L | stock | **PASS** 0.57 / ≤ 4.83 mm/s | FAIL 0.222 / ≥ 0.550 m/s | **PASS** 0.750 / ≤ 0.886 s | FAIL 0.090 / ≥ 0.142 m | **PASS** 35.6° / ≥ 16°, 143 / ≥ 98 °/s | FAIL (3 of 5) |
| HD | geared | **PASS** 0.55 / ≤ 4.83 mm/s | FAIL 0.131 / ≥ 0.550 m/s | **PASS** 0.750 / ≤ 0.886 s | FAIL 0.071 / ≥ 0.142 m | **PASS** 35.2° / ≥ 16°, 143 / ≥ 98 °/s | FAIL (3 of 5) |

**Basic does not pass at any size.** Quiet standing and arm swing pass at every size. 
The 90° turn in two steps passes at S, HD-S, M, HD-M, L, HD. The slow walk falls short of the bar at every size: S 0.210 m/s (44% of the bar), HD-S 0.216 m/s (43% of the bar), M 0.238 m/s (46% of the bar), HD-M 0.206 m/s (39% of the bar), L 0.222 m/s (40% of the bar), HD 0.131 m/s (24% of the bar) (ten steps with start and stop, no fall, feet carrying the weight). **The forward reach cannot pass at any size on the current geometry** (section 5: a static upper bound, generous to the robot, is under the bar at every size), so by the brief's rule the Basic tier stops there for every size; the other movements are still reported. Intermediate and Challenging are **NOT RUN** (gated on Basic).

**Torque limits are not met even where the motion bar is.** With the picked ankle the worst load / limit over the slow walk and the turn is S 1.48, HD-S 1.45, M 1.66, HD-M 2.11, L 2.04, HD 1.28 (1.00 = at the limit; section 4 has each term). The stock ankle's RMS is over the 1.05 N·m bar in the turn at every size, and peaks pass the 4.90 N·m stall through the implicit D term (the sim's servo damping sits outside the torque clip, so the delivered torque can exceed stall in braking; a real STS3250 cannot). So the turn PASS above is a motion pass, not a thermal or torque pass; the turn needs a gentler profile or the D term moved inside the clip before it counts on hardware. ESTIMATE.

## 2. The controller (`sim/mujoco/dcm_walk.py`)

Scripted, model-based, no learning; every tick (100 Hz) on measured signals:

1. **State.** CoM from the encoders and the tilt estimate (`sensors.estimate_com`, anchored on the stance foot; re-anchored to the measured landing), filtered velocity (20 ms), DCM ξ = c + ċ / ω, ω = √(g / z_c).
2. **Plan.** Footsteps (side, x, y, yaw, single / double support time). ZMP reference: minimum-jerk shift onto the first stance foot (12 linear pieces, so ξ_ref starts at the standing CoM), ankle point plus a heel-to-toe roll in single support, linear transfer in double support, the midpoint at the end. DCM reference: the exact backward solution of ξ̇ = ω (ξ − p) per linear ZMP segment.
3. **DCM law and stabiliser.** A commanded LIPM runs on p_cmd = p_ref + (1 + k_ξ / ω)(ξ_c − ξ_ref), clipped to the stance support box and kept within e_max of the reference (no run-away behind a clipped ZMP). The measured DCM error offsets the commanded CoM (admittance-style, x_out = x_c + k_adm (ξ_meas − ξ_c), k_adm < 0, low-passed and clipped; no integrator on measured signals). This was the change that made stepping stable: feeding the measured DCM through the integrated LIPM was unstable, open loop drifted.
4. **Step adjustment.** The measured DCM error at touchdown (capture point, e^{ωτ}) moves the swing landing, clipped and frozen late in the swing; later footsteps shift with it.
5. **Body.** Pelvis height from a nominal walking knee bend, lowered so no loaded knee straightens past knee_min; two IK passes per tick on the kinematic CoM (the swing leg's mass is accounted for); trunk posture feedback on the loaded hips; optional hip-rate damping.
6. **Legs.** Damped least-squares IK for both feet; swing foot minimum-jerk in x, y and yaw with a sin² lift, landing by 0.75–0.95 of the swing and a small press; the swing ankle kept 1° off the 20° dorsiflexion stop (the foot pitches toe-down instead); optional swing-leg re-solve from the measured pelvis pose; static gravity feed-forward on the loaded legs and an inverse-dynamics feed-forward (mj_rne of the commanded motion) on the swing leg; the thigh spring's ankle moment is subtracted from the ankle feed-forward.
7. **Stand mode** (quiet standing, arm swing): no footsteps, CoM held over the feet, no admittance offset, stock servo D. **Forward reach**: the walking set, trunk lean ramped over 1 s (2.5° steps below the 45° tilt that `harness.Robot.fallen` counts as a fall), arms at 90° + lean (kept horizontal), the CoM moved 0, 10 or 20 mm (× size scale) toward the toes, best kept; the lean must hold 2 s.

**Turn.** Two footsteps about the stance midpoint: the left foot to 90°, then the right foot closes at 90° (hip yaw at its ±45° range in mid-turn). Duration = 2 × (t_ss + t_ds), the metric `sim/mujoco/basic_tier.py` uses.

**Tuning.** Settings per size were found by an evolutionary search in sim (work scripts, not committed): random sampling, then a speed curriculum (fixed planned speed per stage, the population carried over) with score = landings + no-fall + 40 × measured speed; the turn by the same search at its bar duration. Then re-tuned on the main models with the longer forearms. The committed settings are in `sim/mujoco/dcm_walk_params.json`.

### Jade's calls for Craig's review

1. **Leg servo D gain is a per-size setting (a servo register).** In the sim the servo D term is implicit joint damping outside the torque clip, so the stock kv = 0.015 kp caps the hip pitch near 2.2 rad/s. The walking set lowers the leg D (hip pitch, knee, ankle pitch multipliers in `sim/mujoco/dcm_walk_params.json`); where a multiplier is above 1 the extra D is applied inside the torque clip (the real servo cannot brake harder than its rating).
2. **Admittance-style stabiliser** (section 2, item 3) instead of measured-DCM feedback through the LIPM.
3. **Turn in two steps** at the hip-yaw range limit; **arms horizontal during the reach**; **stand mode** for standing and arm swing.
4. **Ankle pick tie-break:** "better margins" = the lower worst load / limit over slow walk and turn (ankle peak / stall, ankle RMS / 1.05 N·m bar, knee peak / 7 N·m, knee RMS / 2.5 N·m; geared ankle limits × 2.5 × efficiency, ESTIMATE), counted only when it differs by more than 0.05; when both ankles fail the slow walk, the margin compared first is the slow-walk speed as a fraction of the bar (a walk that falls has no meaningful load margin), again only past a 0.05 difference; the stage envelope's interference at the stance width (section 6) excludes it at a size (the conservative reading, needs Craig's OK).

## 3. All three ankles, Basic moves passed

| Size | Stock | Geared η 1.0 | Geared η 0.95 | Stage envelopes at the stance width (medial overhang both feet) | Pick | Rule |
|---|---|---|---|---|---|---|
| S | 3 of 5 (walk 0.210, turn 0.619 s; worst load 1.48) | 3 of 5 (walk 0.000, turn 0.774 s; worst load 1.21) | 3 of 5 (walk 0.000, turn 0.774 s; worst load 1.23) | overlap 21.4 mm | **stock** | stage envelopes overlap at the stance width (-21.4 mm) |
| HD-S | 3 of 5 (walk 0.216, turn 0.750 s; worst load 1.45) | 3 of 5 (walk 0.000, turn 0.802 s; worst load 1.31) | 3 of 5 (walk 0.000, turn 0.802 s; worst load 1.37) | overlap 13.2 mm | **stock** | stage envelopes overlap at the stance width (-13.2 mm) |
| M | 3 of 5 (walk 0.238, turn 0.747 s; worst load 1.66) | 3 of 5 (walk 0.225, turn 0.830 s; worst load 1.29) | 3 of 5 (walk 0.000, turn 0.830 s; worst load 1.60) | overlap 5.0 mm | **stock** | stage envelopes overlap at the stance width (-5.0 mm) |
| HD-M | 3 of 5 (walk 0.206, turn 0.768 s; worst load 2.11) | 3 of 5 (walk 0.000, turn 0.856 s; worst load 1.20) | 3 of 5 (walk 0.000, turn 0.856 s; worst load 1.33) | clear by 3.2 mm | **stock** | margins (slow-walk speed) |
| L | 3 of 5 (walk 0.222, turn 0.750 s; worst load 2.04) | 3 of 5 (walk 0.187, turn 0.882 s; worst load 1.58) | 3 of 5 (walk 0.000, turn 0.882 s; worst load 1.73) | clear by 11.6 mm | **stock** | margins (slow-walk speed) |
| HD | 3 of 5 (walk 0.049, turn 0.882 s; worst load 2.15) | 3 of 5 (walk 0.131, turn 0.750 s; worst load 1.28) | 3 of 5 (walk 0.000, turn 0.750 s; worst load 1.82) | clear by 11.6 mm | **geared** | margins (slow-walk speed) |

The geared runs use the stage model of `build_model.py --ankle geared` (stall 12.26 N·m at η 1.0, 3.14 rad/s no-load, backlash) **with the CAD costs added**: +374 g per ankle placed at the ankle axes as the CAD has it (the model had it at 0.85 of the shank), which raises the shank-and-foot inertia about the knee ×1.59–2.06 over stock (the CAD's ×2.15–2.50 is the ankle assembly's own ratio). The envelope's 1.4–4.1 mm dip below the sole is a CAD fix (notch or higher mount, `docs/mechanical/ANKLE_JOINT.md` 13.2) and is not modelled as ground contact. The envelope gap column uses the model's foot centres and the 13.2 medial overhang.

## 4. Loads against the limits (picked ankle)

Peak and RMS of the delivered joint torque (`harness` tau_net: the servo output after its torque-speed clip minus the implicit D term), worst leg. Limits: ankle pitch stall 4.90 N·m and RMS bar 1.05 N·m (stock; × 2.5 × η geared, ESTIMATE), knee 7 N·m peak and 2.5 N·m rated, `docs/thermal/KNEE_THERMAL.md` (S and HD turn-in-place duty limit 95 % per 10 min).

| Size | Ankle | Slow walk: ankle peak / RMS | knee peak / RMS | Turn: ankle peak / RMS | knee peak / RMS |
|---|---|---|---|---|---|
| S | stock | 6.14 / 1.55 | 7.32 / 1.54 | 5.70 / 1.18 | 4.80 / 1.15 |
| HD-S | stock | 6.73 / 1.52 | 7.59 / 1.56 | 4.21 / 1.27 | 5.30 / 1.14 |
| M | stock | 5.46 / 1.54 | 11.63 / 1.96 | 3.96 / 1.29 | 5.04 / 1.34 |
| HD-M | stock | 6.95 / 1.71 | 8.50 / 1.79 | 5.05 / 2.21 | 6.98 / 1.92 |
| L | stock | 8.19 / 2.11 | 11.54 / 2.24 | 6.34 / 2.15 | 7.25 / 1.96 |
| HD | geared | 14.54 / 3.31 | 8.94 / 2.29 | 13.38 / 2.68 | 8.20 / 1.98 |

Reading it: peaks above the stall are short landing-impact spikes through the D term (the harness reports the delivered torque, and in braking the clip allows the full stall plus damping); the RMS columns are the thermal-relevant ones. Knee RMS stays under the 2.5 N·m rating where shown under it; the turn is a two-step, sub-second movement, far from the 10-minute duty window of KNEE_THERMAL (no thermal limit is reached by these short runs; a continuous-walking duty number needs a walking gait that passes first). Ankle RMS against the 1.05 N·m bar is in the table; where it is over, it is over.

## 5. Forward reach: a static bound under the bar at every size

`sim/mujoco/reach_bound.py` searches poses kinematically on the model: feet flat where they stand, pelvis pitched by the lean (the trunk is rigid on the pelvis), both arms horizontal (the best a hand can do), pelvis height and fore-aft position free, every joint in range (20° dorsiflexion stop, knee 0–135°, hip pitch as built), and the whole-body CoM anywhere over the support up to the **front edge of the toe collision boxes** (generous: the CoP cannot reach that edge under load, and the ankle torque to put it there is not checked). Reach = hand travel from the standing, arms-raised start.

| Size | Bar, m | Bound with the 45° tilt fall test, m (lean) | Bound with no tilt limit, m (lean) | Controller, m |
|---|---|---|---|---|
| S | 0.1094 | 0.0875 (42.5°) | 0.1040 (77.5°) | 0.0754 |
| HD-S | 0.1177 | 0.0871 (42.5°) | 0.1041 (75.0°) | 0.0681 |
| M | 0.1257 | 0.0943 (42.5°) | 0.1132 (75.0°) | 0.0792 |
| HD-M | 0.1340 | 0.0882 (42.5°) | 0.1072 (70.0°) | 0.0774 |
| L | 0.1423 | 0.0937 (42.5°) | 0.1148 (75.0°) | 0.0895 |
| HD | 0.1423 | 0.0887 (42.5°) | 0.1072 (67.5°) | 0.0710 |

Even with no tilt limit and the CoM at the toe tip the bound is under the bar at every size, so **no controller passes the reach on this geometry**; the missing reach is a geometry question (where the hands can get relative to the feet), not a stop or an ankle question (at the bound's best pose the ankle is well inside its 20° stop). The hand travel does not grow with the longer forearms because the reach is measured from the arms-raised start.

## 6. Ankle per size (Craig's decision, 2:36 AM PT)

Rule: more Basic moves passed, then better margins against the limits, then the lighter ankle. Result in section 3. Where the stage envelopes of the two feet overlap at the robot's own stance width (S, HD-S, M), the stage cannot be fitted without a wider stance or a narrower stage: Jade counted that as excluding the stage there (conservative, needs Craig's OK).

- **S: stock** (stage envelopes overlap at the stance width (-21.4 mm); Basic moves passed stock 3, geared 3; worst load / limit stock 1.48, geared 1.21).
- **HD-S: stock** (stage envelopes overlap at the stance width (-13.2 mm); Basic moves passed stock 3, geared 3; worst load / limit stock 1.45, geared 1.31).
- **M: stock** (stage envelopes overlap at the stance width (-5.0 mm); Basic moves passed stock 3, geared 3; worst load / limit stock 1.66, geared 1.29).
- **HD-M: stock** (margins (slow-walk speed); Basic moves passed stock 3, geared 3; worst load / limit stock 2.11, geared 1.20).
- **L: stock** (margins (slow-walk speed); Basic moves passed stock 3, geared 3; worst load / limit stock 2.04, geared 1.58).
- **HD: geared** (margins (slow-walk speed); Basic moves passed stock 3, geared 3; worst load / limit stock 2.15, geared 1.28).

Dorsiflexion: the stop stays at 20°. Nothing here shows a higher stop is needed to pass Basic: the reach bound's best poses sit inside the stop, and the walking failures are not at the stop (the stance ankle is at the stop 0.4–6 % of the walking time). A trial with the stop opened to 30° at S with the 20°-tuned settings did not walk better (it fell earlier), so no needed angle is reported.

## 7. What limits the slow walk

Not proven to be a hardware limit; it is where this controller is today. The fastest settings that complete ten steps with start and stop, and the same settings with the step lengthened 25 % (which fall), against the actuators' torque-speed lines:

| Size | Measured / planned speed, m/s | Hip pitch peak / no-load, rad/s | Hip pitch on its torque-speed line | Hip roll on its line | Ankle at the 20° stop | Faster (+25 % step): fell after landings |
|---|---|---|---|---|---|---|
| S | 0.210 / 0.232 | 4.27 / 6.31 | 3.6 % of ticks | 0.1 % | 8.0 % | yes, 4 |
| HD-S | 0.216 / 0.240 | 4.76 / 6.31 | 4.7 % of ticks | 2.2 % | 6.6 % | yes, 5 |
| M | 0.238 / 0.248 | 4.64 / 6.31 | 5.2 % of ticks | 3.5 % | 5.6 % | yes, 3 |
| HD-M | 0.206 / 0.245 | 4.45 / 6.31 | 7.4 % of ticks | 7.4 % | 9.5 % | yes, 6 |
| L | 0.222 / 0.264 | 4.45 / 6.31 | 7.1 % of ticks | 7.1 % | 11.0 % | yes, 7 |
| HD | 0.131 / 0.264 | 4.08 / 6.31 | 10.2 % of ticks | 8.1 % | 6.2 % | yes, 6 |

The hip pitch already runs at about three quarters of its no-load speed at less than half the bar, and the hip roll (XM540-W270, 3.03 rad/s no-load) spends time on its torque-speed line when the gait is pushed. These are the actuators to watch; whether a better controller can reach the bar on them is open (a cadence-independent estimate of the swing hip's peak speed at the bar is about 4.6 rad/s at S, under the 6.31 rad/s no-load speed, so it is not ruled out). The tuned settings are also fragile: a setting that walks on one model or seed can fall on the next (the forearm change needed a re-tune).

## 8. Firmware port (do not edit firmware here; for the firmware job)

- The 100 Hz loop of section 2: footstep plan and DCM reference (closed form, `Plan` in `sim/mujoco/dcm_walk.py`), commanded LIPM with e_max, the admittance offset (k_adm, adm_tau, adm_lim), the capture-point step adjustment, the pelvis-height rule, two-pass leg IK on a kinematic model with the CoM, swing trajectory, gravity and swing inverse-dynamics feed-forward (needs the leg mass properties), posture feedback, the thigh spring moment subtracted from the ankle feed-forward (from the ankle encoder), the swing-ankle clamp 1° off the dorsiflexion stop.
- State estimation: `sensors.estimate_com` (encoders + IMU tilt), the 20 ms velocity filter, re-anchoring at landing.
- Servo registers per size: the leg D-gain multipliers in `sim/mujoco/dcm_walk_params.json` (Dynamixel Position D Gain on the hips, Feetech D coefficient on the ankles, the AK45-10 kd on the knees) for walking, the stock values for standing.
- Per-size settings: `sim/mujoco/dcm_walk_params.json` (sim-tuned ESTIMATES; to be re-tuned on hardware).

## Step-length dial (operator input; S done, other sizes follow-up)

Craig asked (2026-12-10, about 3:50 AM PT) for step length to be one runtime input the operator can dial from about 6 to about 13 cm, instead of fixed modes. `sim/mujoco/dcm_walk.py` (StepLengthDial) takes tuned points `(L, t_ss, t_ds, ctrl)` from `sim/mujoco/dcm_walk_params.json` (`sizes.S.step_dial`), interpolates the cadence and the balance and foot-placement gains linearly between neighbouring points (`DIAL_KEYS`: admittance, DCM gain, step adjustment, swing lift and landing phase, posture, hip damping, e_max), clamps to the tuned range, and rate-limits the change to 2 cm per step. The dial is read when each footstep is planned; `sim/mujoco/dcm_walk.py` (walk_dial) switches the gains at each step boundary. The fixed settings (leg damping, nominal knee bend, feedback mode) come from the shortest point. Check: `python3 dcm_basic.py --size S --xml-dir <stock models> --dial` writes `sim/mujoco/results/step_dial_S.json`.

Stacked speed levers (Craig 3:49 AM PT): longer step, faster cadence, the best knee assist (searched over 0, 0.95 and 1.5 N·m at the standing knee: **1.5 N·m** was the only one that held at the long-step end of the holding range), balance and foot-placement gains retuned per length by a curriculum search (6 → 7.5 → 9 → 10.5 → 12 → 13 cm, 8 generations × 48 per length). Raised torque limits and the geared ankle were left out (not real hardware; the stage envelopes overlap at S). Stock ankle, 20° stop, mid mass. 10 steps each; 'fell' includes the body resting on its knees or pod (feet carry under 30 % of the weight for 0.1 s).

| Dial | Balance over 10 steps | Measured speed, m/s | Planned speed, m/s |
|---|---|---|---|
| 0.060 m | **holds** | 0.204 | 0.204 |
| 0.075 m | **holds** | 0.197 | 0.229 |
| 0.080 m | fell after 4 steps | 0.050 | 0.267 |
| 0.100 m | fell after 3 steps | 0.157 | 0.377 |
| 0.120 m | fell after 3 steps | 0.141 | 0.410 |
| 0.130 m | fell after 3 steps | 0.141 | 0.516 |
| 0.060 → 0.130 at step 3 m | fell after 9 steps | 0.244 | 0.376 |
| 0.060 → 0.075 at step 3 m | **holds** | 0.189 | 0.223 |

**The long end does not hold.** The longest step that holds over 10 steps is **7.5 cm (0.197 m/s against the 0.483 m/s bar)**; 8 cm and longer fall within 3–4 steps from a standstill. The mid-walk change 6 → 13 cm (rate-limited: 6, 6, 6, 8, 10, 12, 13, 13, 13 cm) lands 9 of the 10 steps and then falls, so momentum carries a few long steps but they do not hold. The 6 → 7.5 cm change holds. What limits it, from the last 0.5 s before each fall at 9–13 cm (search logs): the trailing ankle sits on the 20° dorsiflexion stop 8–26 % of the ticks (vs 5–6 % in the walks that hold), hip pitch is on its torque-speed line 6–12 %, hip roll 7–26 % at 12 cm, and the DCM error grows to 170–315 mm before the 45° tilt. Geometry agrees: with flat feet in double support, a 13 cm step at S (110 mm links) needs 19.5° of trailing-ankle dorsiflexion with the trailing knee almost straight (3°) and the pelvis lowered to 0.210 m (stance knee about 34°), so the 20° stop leaves no margin; any knee bend at the trailing leg puts it past the stop. The controller keeps both feet flat (no heel rise). **The next controller step is a heel rise / toe-off on the trailing foot**, which removes that dorsiflexion need; it is not proven that the hardware cannot reach 13 cm. ESTIMATE: sim only.

## Tightening pass (Craig, 4:16 AM PT): timings and high-mass margins

Controller-side levers only (timings, gains, CoM height, swing): no hardware change, no torque-limit raise, no stage at S, HD-S or M. Picked ankle per size, mid mass unless marked. **All numbers are sim ESTIMATES.** Data: `sim/mujoco/results/tightening_results.json`; margins measured by `sim/mujoco/walk_margins.py`.

**Timings.** Walk: the step times scaled 1.0 → 0.7 in 5 % steps at the tuned step length, same gains; turn: the same scaling, then a turn search at 0.75 s where the scaling did not hold (HD-S, HD-M, L, HD). A setting counts only when the full Basic run (`sim/mujoco/dcm_basic.py`) holds with it.

| Size | Walk speed, m/s (bar) | Walk t_ss / t_ds, s | Turn 90°, s (bar) | Turn t_ss / t_ds, s |
|---|---|---|---|---|
| S | 0.210 → **0.210** (0.483) | 0.245 / 0.029 → 0.245 / 0.029 | 0.774 → **0.619** (0.777) | 0.285 / 0.102 → 0.228 / 0.082 |
| HD-S | 0.216 → **0.216** (0.501) | 0.242 / 0.038 → 0.242 / 0.038 | 0.802 → **0.750** (0.806) | 0.341 / 0.060 → 0.319 / 0.056 |
| M | 0.238 → **0.238** (0.517) | 0.299 / 0.042 → 0.299 / 0.042 | 0.830 → **0.747** (0.833) | 0.353 / 0.062 → 0.318 / 0.056 |
| HD-M | 0.210 → **0.206** (0.534) | 0.293 / 0.041 → 0.306 / 0.043 | 0.856 → **0.768** (0.860) | 0.364 / 0.064 → 0.327 / 0.057 |
| L | 0.222 → **0.222** (0.550) | 0.229 / 0.046 → 0.229 / 0.046 | 0.882 → **0.750** (0.886) | 0.375 / 0.066 → 0.319 / 0.056 |
| HD | 0.131 → **0.131** (0.550) | 0.175 / 0.073 → 0.175 / 0.073 | 0.882 → **0.750** (0.886) | 0.375 / 0.066 → 0.315 / 0.060 |

Turn spread across sizes: 0.774–0.882 s before, 0.619–0.768 s after. The walk cadence did not tighten (5 % shorter step times fell at S, HD-S, M and L; at HD-M the 5 % shorter set held in the screening run but fell in the full Basic run, so it was not kept; at HD 10 % shorter held but walked slower (0.072 m/s)), so the walk is at the edge of this controller's balance at its tuned step. The faster turns cost ZMP margin in the turn at mid mass (L 5.6 → 2.0 mm, HD 9.7 → 4.0 mm); the turn bar does not need them that fast, so a size can be set back toward its bar if a hardware test asks for more margin.

**High-mass margins** (HD-M, L, HD; high = the `build_model.py --mass-case high` model). Peak torque / limit is the worst joint over the run (ankle pitch 4.90 N·m stall, × 2.5 geared; knee 7 N·m; hip pitch 5.72 N·m; hip roll 10.27 N·m) on the delivered torque, which includes the sim's implicit D term outside the clip, so values over 1.00 mean the sim asked for more than the servo has. ZMP margin: the measured CoP's distance inside the convex hull of the foot collision boxes in contact, 5th percentile over the run (the minimum is 0 at every heel strike). Fall recovery: the largest forward / backward pelvis velocity kick (standing, no step) survived, m/s.

| Size | Mass | Case | Walk: holds, m/s | Turn: holds, s | Peak torque / limit (walk; turn) | ZMP margin p5, mm (walk; turn) | Push survived fwd / back, m/s |
|---|---|---|---|---|---|---|---|
| HD-M | mid | before | holds 0.210 | holds 0.856 | 1.46 ankle pitch; 1.27 hip pitch | 0.5; 0.7 | 0.202 / 0.145 |
| HD-M | mid | after | holds 0.206 | holds 0.768 | 1.42 ankle pitch; 1.24 hip pitch | 0.4; 1.5 | 0.202 / 0.145 |
| HD-M | high | before | fell | holds 0.856 | 1.80 knee; 1.37 hip pitch | 0.5; 0.7 | 0.197 / 0.141 |
| HD-M | high | after | holds 0.208 | holds 0.768 | 1.45 ankle pitch; 1.32 hip pitch | 0.5; 1.5 | 0.197 / 0.141 |
| L | mid | before | holds 0.222 | holds 0.882 | 1.67 ankle pitch; 1.23 ankle pitch | 0.6; 5.6 | 0.202 / 0.145 |
| L | mid | after | holds 0.222 | holds 0.750 | 1.67 ankle pitch; 1.29 ankle pitch | 0.6; 2.0 | 0.202 / 0.145 |
| L | high | before | fell | holds 0.882 | 1.52 ankle pitch; 1.28 ankle pitch | 0.7; 4.8 | 0.192 / 0.141 |
| L | high | after | fell | holds 0.750 | 1.52 ankle pitch; 1.27 ankle pitch | 0.7; 4.7 | 0.192 / 0.141 |
| HD | mid | before | holds 0.131 | holds 0.882 | 1.34 hip pitch; 1.38 hip roll | 0.4; 9.7 | 0.216 / 0.164 |
| HD | mid | after | holds 0.131 | holds 0.750 | 1.34 hip pitch; 1.39 hip pitch | 0.4; 4.0 | 0.216 / 0.164 |
| HD | high | before | fell | short (73°) | 1.52 knee; 1.34 hip pitch | 0.3; 7.0 | 0.206 / 0.159 |
| HD | high | after | fell | fell | 1.52 knee; 1.37 hip pitch | 0.3; 1.5 | 0.206 / 0.159 |

**What changed and what did not.** HD-M: the high-mass slow walk now holds (it fell before), from a search over the walking gains, nominal knee bend, swing lift and landing phase and the step times at mid and high mass; its turn went from 0.856 to 0.768 s. L and HD: no setting found in the same search (4 generations × 20 per size) holds the slow walk at high mass, and the HD turn does not complete 90° at high mass before or after (73° short before, falls at the tightened 0.75 s); both stay open. Peak torque over 1.0 of the limit is unchanged by the levers (1.2–1.8 of the limit; the largest are the ankle and knee through the implicit D term in braking), and the ZMP 5th-percentile margin during the walk stays under 1 mm at every size (the stabiliser works the CoP to the edge of the foot), so these are thin margins, not comfortable ones. Standing push recovery is unchanged (the stand mode was not touched): 0.19–0.22 m/s forward, 0.14–0.16 m/s backward, about the same at high mass. ESTIMATES.

## Heel lift / trailing-heel rise (Craig, 5:06 AM PT)

S, stock ankle with its 20° dorsiflexion stop kept, knee assist 1.5 N·m (Craig's call c), no torque-limit raise, no new hardware. The trailing foot pitches about its toe (MTP) line during double support so the ankle can leave the stop (`sim/mujoco/dcm_walk.py` `heel_deg`, `heel_t`, `heel_pre`, `heel_dx`, `heel_ret`; `heel_deg` 0 = flat feet, unchanged behaviour). A heel rise in single support needs about 12.72 kg × 9.81 × 0.0406 m ≈ 5.07 N·m at the ankle, above the 4.90 N·m stall (ESTIMATE), so the rise only happens while the other foot carries weight. Fall = harness fall or feet carrying under 30% of the weight for 0.1 s. Data: `sim/mujoco/results/heel_lift_results.json`. **All sim ESTIMATES.**

| Dial point | Flat (before) | Heel 8° | Heel 15° | Stop time before → 15° | Hip pitch / roll sat. before → 15° | DCM err max mm before → 15° |
|---|---|---|---|---|---|---|
| 0.06 | holds 0.203 | fell | holds 0.199 | 4.7% → 4.2% | 4/2% → 5/1% | 34 → 35 |
| 0.075 | holds 0.196 | fell | fell | 5.6% → 17.6% | 3/2% → 6/10% | 27 → 150 |
| 0.08 | fell | fell | fell | 7.1% → 5.3% | 5/3% → 6/2% | 130 → 106 |
| 0.1 | fell | fell | fell | 15.4% → 14.7% | 2/10% → 3/7% | 70 → 95 |
| 0.12 | fell | fell | fell | 12.3% → 17.4% | 3/9% → 2/7% | 85 → 69 |
| 0.13 | fell | fell | fell | 13.0% → 6.7% | 3/6% → 3/14% | 123 → 91 |
| 6→13 cm switch | fell | fell | fell | 7.8% → 7.7% | 5/10% → 5/9% | 92 → 64 |

Points are step length in m; speeds in m/s against the 0.483 m/s bar (old result: 7.5 cm holds 0.197). The heel angle is applied at the 6 and 7.5 cm dial keys; the 9–13 cm keys use the best heel setting the fixed-step search found at each length:

| Fixed step | Flat search best | Heel search best | Heel ° | Stop time flat → heel | DCM err mm flat → heel |
|---|---|---|---|---|---|
| 9.0 cm | fell | holds 0.051 | 12.5 | 18% → 17% | 171 → 206 |
| 10.5 cm | fell | fell | 13.9 | 19% → 20% | 249 → 206 |
| 12.0 cm | fell | fell | 5.6 | 8% → 10% | 315 → 249 |
| 13.0 cm | fell | fell | 7.9 | 11% → 23% | 297 → 414 |

Cadence with heel lift (heel 8°, all dial timings × 0.9 and × 0.8): every point fell, including 6 cm. Heel lift does not improve S: no dial point above 7.5 cm holds, 7.5 cm with heel falls, the best hold stays 0.203 m/s at 6 cm (flat), far under 0.483. Heel lift cuts the dorsiflexion-stop time on some points but DCM error and hip-roll saturation still grow and the walk falls; cadence with heel lift falls at every point. Not ported to the other sizes. The dorsiflexion stop is not the only limiter: with the stop time down, the DCM error and hip-roll saturation still grow on long steps (ankle torque cannot move the centre of pressure to the toe line in single support, estimate above).

**Knee assist at S, 1.5 vs 0.95 N·m (Craig's call c).** Basic S gains (tuned at 0.95): slow walk fell after 7 steps with 1.5 vs holds 0.210 m/s with 0.95; 90° turn fell with 1.5 vs holds with 0.95; quiet standing the same. With gains retuned at 1.5 the dial holds 0.203 m/s at 6 cm and 0.196 at 7.5 cm, no faster than the 0.95 Basic walk (0.210 m/s at 6.36 cm). 1.5 is not at least as good, so the S spring stays 0.95 N·m in the spec, joint and firmware files and docs.

## Hip-lean forward reach (Craig, 5:06 AM PT)

Forward lean at the hip within the hip pitch soft limits, ankle strategy allowed, standing still with the CoM inside the support polygon. Reach test definition unchanged. 'Tilt ≤ 45°' keeps the Basic test's tilt rule; 'no tilt cap' drops it (informative). Static = statics/kinematics bound (`reach_bound.py --hip-lean`); sim = MuJoCo 3 s hold, no tilt cap. Data: `sim/mujoco/results/hip_lean_reach.json`. Mid mass. **ESTIMATES.**

| Size | Bar m | Static, tilt ≤ 45° | Static, no tilt cap (lean, hip flex) | Sim, no tilt cap | Passes | Limiter |
|---|---|---|---|---|---|---|
| S | 0.109 | 0.089 | 0.104 (82.5°, 90.6°) | 0.084 | FAIL (95%) | CoM at the foot front edge; shoulder range at 90° |
| HD-S | 0.118 | 0.089 | 0.104 (75.0°, 78.4°) | 0.086 | FAIL (88%) | CoM at the foot front edge; hip range/leg IK past 75° |
| M | 0.126 | 0.097 | 0.113 (75.0°, 78.0°) | 0.096 | FAIL (90%) | CoM at the foot front edge; hip range/leg IK past 77.5° |
| HD-M | 0.134 | 0.086 | 0.094 (55.0°, 75.1°) | 0.097 | FAIL (72%) | ankle stall cap; static hip pitch torque over 5.72 N·m stall past 55° |
| L | 0.142 | 0.089 | 0.093 (50.0°, 69.6°) | 0.098 | FAIL (69%) | ankle stall cap; static hip pitch torque over stall past 50° |
| HD | 0.142 | 0.090 | 0.090 (40.0°, 56.1°) | 0.085 | FAIL (63%) | static hip pitch torque over stall past 40° (geared ankle) |

No size passes. Best is S at about 95% of its bar without the tilt rule (static); the sim holds less at S (the stand controller keeps the CoM back from the edge). At HD-M and L the sim slightly beats the static bound because the static check rejects any pose whose static hip torque passes stall, while the sim servo's damping term is outside its torque clip (known harness limit); the static figure is the one to trust.

## 9. For the fabricator

- Nothing to order or build for this controller. The 2.5:1 ankle stage, where it is the per-size pick, still needs its parts drawn and the CAD fixes of `docs/mechanical/ANKLE_JOINT.md` 13.2 (sole notch or higher mount, envelope against the foot); parts and costs stay as in `docs/mechanical/ANKLE_STAGE.md` (TBD custom parts).

## 10. Needs Craig (design choices only)

1. **Forward reach bar after the hip-lean check (pick one; Jade recommends 1).** (1) Set the Basic reach bar to what the current body reaches with the tilt rule, about 0.085–0.095 m by size (ESTIMATE, table above), and keep the full bar as a later-tier goal. (2) Keep the bar and change geometry: longer forefoot at S/HD-S/M (the CoM-at-front-edge limit) plus a longer arm or a shoulder further forward at every size; the shortfall is about 5–49 mm without the tilt rule, and HD-M, L and HD are also held by hip pitch stall, so geometry alone may not close it there. Dropping the 45° tilt rule alone does not pass any size.
2. **Stage at S, HD-S, M.** Decided (Craig, 5:06): stage stays off at S, HD-S and M because of the envelope overlap.
3. **Slow walk (Craig's call a, 5:06: keep pushing the controller).** Heel lift did not move S past 7.5 cm (section above). Next controller levers, all estimates: a forefoot centre-of-pressure roll during double support only, a longer double support with a slower cadence, and arm-swing angular-momentum help for hip roll. No hardware change is proposed here.
4. **Knee assist at S (Craig's call c, 5:06).** Run done: 1.5 N·m is not at least as good as 0.95 (the Basic walk and turn fall with 1.5 at their tuned gains; retuned at 1.5 the walk is no faster). The S spring stays 0.95 N·m; nothing changed in the spec, joint or firmware files.
5. **Stage pick at HD (geared) and HD-M / L (stock).** By the rule, ties on moves passed went to the slow-walk speed margin: HD geared (0.131 vs 0.049 m/s), HD-M and L stock. Neither ankle passes the slow walk anywhere, so this pick is weak evidence either way.

## 11. Reproduce

```
cd sim/mujoco
python3 build_model.py --size S            # and --ankle geared --stage-eff 1.0 / 0.95 into other folders
python3 dcm_basic.py --size S --xml-dir <folder> --out runs/S_stock.json   # one per size and ankle
python3 dcm_basic.py --collect runs --out walking_controller_results.json
python3 reach_bound.py --write
```

## 12. Walk mode (pointer)

Walk mode (Craig 5:32-5:38 AM PT: human-style foot roll, ankle, knee, hip/pelvis and upper-body patterns, the parked articulation items) and its second round (Craig 5:54-6:31 AM PT: hybrid foot, foot-skin thickness sweep, toe silicone, ball of the foot and oblique toe break, bare / current / full silicone body, and the proposed 2.5:1 ankle as the walk-mode default) are written up in `docs/sim/WALK_MODE_FOOT_SKIN.md`, with results in `sim/mujoco/results/walk_mode_results.json` and `sim/mujoco/results/foot_skin_results.json`. The Basic-tier results above are unchanged (stock ankle per the per-size pick in force when they were run). ESTIMATES (Jade).
