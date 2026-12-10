# WALKING_CONTROLLER.md — DCM walking and balance controller (sim), Basic tier at all six sizes

Written 2026-12-10 about 4:24 AM PT by Jade. Code: `sim/mujoco/dcm_walk.py` (controller), `sim/mujoco/dcm_basic.py` (Basic tier with it, collect and ankle pick), `sim/mujoco/reach_bound.py` (static reach bound), `sim/mujoco/dcm_walk_params.json` (tuned settings per size), results `sim/mujoco/walking_controller_results.json` and `sim/mujoco/reach_bound.json`, test `test/test_walking_controller.py` (runs without MuJoCo). **Every number here is a sim ESTIMATE** (MuJoCo, no hardware data). Hardware as on main at the time of the run: stock STS3250 ankle (or the 2.5:1 stage where noted), 20° dorsiflexion stop, AK45-10 knee with the 135° limit, joint stops and masses from `sim/mujoco/build_model.py` on main (longer forearms included; the forearm mass is not yet in `bom/mass_budget.py` final(), so it is not in these models either), the thigh-mounted toe spring at every size (2.5 N/mm at S, 3.0 at the others, `sim/toe_tendon_params.json`). Realistic sensing (`sim/mujoco/sensors.py`: 100 Hz loop, delayed and quantised encoders, BNO085 gyro, 6 ms command delay), mid mass, seed 0. No spec, stop or mass was changed.

## 1. Result per size

Bars are `sim/mujoco/basic_report.py`'s size-scaled human bars (k = H / 1740 mm: slow walk 0.95 √k m/s, turn 1.53 √k s, reach 0.424 k m, arm swing 16° p2p and 57 / √k °/s at the Froude-scaled frequency 0.9 √(1740 / H) Hz, quiet standing CoP velocity 8.33 √k mm/s). Ankle: the per-size pick of section 6.

| Size | Ankle | Quiet standing | Slow walk | Turn 90° | Forward reach | Arm swing | Basic |
|---|---|---|---|---|---|---|---|
| S | stock | **PASS** 0.20 / ≤ 4.23 mm/s | FAIL 0.210 / ≥ 0.483 m/s | **PASS** 0.774 / ≤ 0.777 s | FAIL 0.075 / ≥ 0.109 m | **PASS** 32.7° / ≥ 16°, 135 / ≥ 112 °/s | FAIL (3 of 5) |
| HD-S | stock | **PASS** 1.75 / ≤ 4.39 mm/s | FAIL 0.216 / ≥ 0.501 m/s | **PASS** 0.802 / ≤ 0.806 s | FAIL 0.068 / ≥ 0.118 m | **PASS** 33.3° / ≥ 16°, 139 / ≥ 108 °/s | FAIL (3 of 5) |
| M | stock | **PASS** 0.36 / ≤ 4.54 mm/s | FAIL 0.238 / ≥ 0.517 m/s | **PASS** 0.830 / ≤ 0.833 s | FAIL 0.079 / ≥ 0.126 m | **PASS** 34.3° / ≥ 16°, 139 / ≥ 105 °/s | FAIL (3 of 5) |
| HD-M | stock | **PASS** 0.47 / ≤ 4.69 mm/s | FAIL 0.210 / ≥ 0.534 m/s | **PASS** 0.856 / ≤ 0.860 s | FAIL 0.078 / ≥ 0.134 m | **PASS** 34.6° / ≥ 16°, 143 / ≥ 101 °/s | FAIL (3 of 5) |
| L | stock | **PASS** 0.57 / ≤ 4.83 mm/s | FAIL 0.222 / ≥ 0.550 m/s | **PASS** 0.882 / ≤ 0.886 s | FAIL 0.090 / ≥ 0.142 m | **PASS** 35.6° / ≥ 16°, 143 / ≥ 98 °/s | FAIL (3 of 5) |
| HD | geared | **PASS** 0.55 / ≤ 4.83 mm/s | FAIL 0.131 / ≥ 0.550 m/s | **PASS** 0.882 / ≤ 0.886 s | FAIL 0.071 / ≥ 0.142 m | **PASS** 35.2° / ≥ 16°, 143 / ≥ 98 °/s | FAIL (3 of 5) |

**Basic does not pass at any size.** Quiet standing and arm swing pass at every size. 
The 90° turn in two steps passes at S, HD-S, M, HD-M, L, HD. The slow walk falls short of the bar at every size: S 0.210 m/s (44% of the bar), HD-S 0.216 m/s (43% of the bar), M 0.238 m/s (46% of the bar), HD-M 0.210 m/s (39% of the bar), L 0.222 m/s (40% of the bar), HD 0.131 m/s (24% of the bar) (ten steps with start and stop, no fall, feet carrying the weight). **The forward reach cannot pass at any size on the current geometry** (section 5: a static upper bound, generous to the robot, is under the bar at every size), so by the brief's rule the Basic tier stops there for every size; the other movements are still reported. Intermediate and Challenging are **NOT RUN** (gated on Basic).

**Torque limits are not met even where the motion bar is.** With the picked ankle the worst load / limit over the slow walk and the turn is S 1.48, HD-S 2.60, M 1.66, HD-M 1.84, L 2.00, HD 1.28 (1.00 = at the limit; section 4 has each term). The stock ankle's RMS is over the 1.05 N·m bar in the turn at every size, and peaks pass the 4.90 N·m stall through the implicit D term (the sim's servo damping sits outside the torque clip, so the delivered torque can exceed stall in braking; a real STS3250 cannot). So the turn PASS above is a motion pass, not a thermal or torque pass; the turn needs a gentler profile or the D term moved inside the clip before it counts on hardware. ESTIMATE.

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
| S | 3 of 5 (walk 0.210, turn 0.774 s; worst load 1.48) | 3 of 5 (walk 0.000, turn 0.774 s; worst load 1.21) | 3 of 5 (walk 0.000, turn 0.774 s; worst load 1.23) | overlap 21.4 mm | **stock** | stage envelopes overlap at the stance width (-21.4 mm) |
| HD-S | 3 of 5 (walk 0.216, turn 0.802 s; worst load 2.60) | 3 of 5 (walk 0.000, turn 0.802 s; worst load 1.31) | 3 of 5 (walk 0.000, turn 0.802 s; worst load 1.37) | overlap 13.2 mm | **stock** | stage envelopes overlap at the stance width (-13.2 mm) |
| M | 3 of 5 (walk 0.238, turn 0.830 s; worst load 1.66) | 3 of 5 (walk 0.225, turn 0.830 s; worst load 1.29) | 3 of 5 (walk 0.000, turn 0.830 s; worst load 1.60) | overlap 5.0 mm | **stock** | stage envelopes overlap at the stance width (-5.0 mm) |
| HD-M | 3 of 5 (walk 0.210, turn 0.856 s; worst load 1.84) | 3 of 5 (walk 0.000, turn 0.856 s; worst load 1.48) | 3 of 5 (walk 0.000, turn 0.856 s; worst load 1.56) | clear by 3.2 mm | **stock** | margins (slow-walk speed) |
| L | 3 of 5 (walk 0.222, turn 0.882 s; worst load 2.00) | 3 of 5 (walk 0.187, turn 0.882 s; worst load 1.58) | 3 of 5 (walk 0.000, turn 0.882 s; worst load 1.73) | clear by 11.6 mm | **stock** | margins (slow-walk speed) |
| HD | 3 of 5 (walk 0.049, turn 0.882 s; worst load 2.15) | 3 of 5 (walk 0.131, turn 0.882 s; worst load 1.28) | 3 of 5 (walk 0.000, turn 0.882 s; worst load 1.82) | clear by 11.6 mm | **geared** | margins (slow-walk speed) |

The geared runs use the stage model of `build_model.py --ankle geared` (stall 12.26 N·m at η 1.0, 3.14 rad/s no-load, backlash) **with the CAD costs added**: +374 g per ankle placed at the ankle axes as the CAD has it (the model had it at 0.85 of the shank), which raises the shank-and-foot inertia about the knee ×1.59–2.06 over stock (the CAD's ×2.15–2.50 is the ankle assembly's own ratio). The envelope's 1.4–4.1 mm dip below the sole is a CAD fix (notch or higher mount, `docs/ANKLE_JOINT.md` 13.2) and is not modelled as ground contact. The envelope gap column uses the model's foot centres and the 13.2 medial overhang.

## 4. Loads against the limits (picked ankle)

Peak and RMS of the delivered joint torque (`harness` tau_net: the servo output after its torque-speed clip minus the implicit D term), worst leg. Limits: ankle pitch stall 4.90 N·m and RMS bar 1.05 N·m (stock; × 2.5 × η geared, ESTIMATE), knee 7 N·m peak and 2.5 N·m rated, `docs/KNEE_THERMAL.md` (S and HD turn-in-place duty limit 95 % per 10 min).

| Size | Ankle | Slow walk: ankle peak / RMS | knee peak / RMS | Turn: ankle peak / RMS | knee peak / RMS |
|---|---|---|---|---|---|
| S | stock | 6.14 / 1.55 | 7.32 / 1.54 | 5.37 / 1.32 | 3.81 / 1.10 |
| HD-S | stock | 6.73 / 1.52 | 7.59 / 1.56 | 6.34 / 2.73 | 5.33 / 2.30 |
| M | stock | 5.46 / 1.54 | 11.63 / 1.96 | 4.18 / 1.45 | 5.90 / 1.36 |
| HD-M | stock | 7.13 / 1.57 | 9.71 / 1.97 | 5.08 / 1.93 | 6.21 / 1.71 |
| L | stock | 8.19 / 2.11 | 11.54 / 2.24 | 6.02 / 2.00 | 6.71 / 1.37 |
| HD | geared | 14.54 / 3.31 | 8.94 / 2.29 | 12.15 / 2.26 | 7.10 / 1.76 |

Reading it: peaks above the stall are short landing-impact spikes through the D term (the harness reports the delivered torque, and in braking the clip allows the full stall plus damping); the RMS columns are the thermal-relevant ones. Knee RMS stays under the 2.5 N·m rating where shown under it; the turn is a two-step, sub-second movement, far from the 10-minute duty window of KNEE_THERMAL (no thermal limit is reached by these short runs; a continuous-walking duty number needs a walking gait that passes first). Ankle RMS against the 1.05 N·m bar is in the table; where it is over, it is over.

## 5. Forward reach: a static bound under the bar at every size

`sim/mujoco/reach_bound.py` searches poses kinematically on the model: feet flat where they stand, pelvis pitched by the lean (the trunk is rigid on the pelvis), both arms horizontal (the best a hand can do), pelvis height and fore-aft position free, every joint in range (20° dorsiflexion stop, knee 0–135°, hip pitch as built), and the whole-body CoM anywhere over the support up to the **front edge of the toe collision boxes** (generous: the CoP cannot reach that edge under load, and the ankle torque to put it there is not checked). Reach = hand travel from the standing, arms-raised start.

| Size | Bar, m | Bound with the 45° tilt fall test, m (lean) | Bound with no tilt limit, m (lean) | Controller, m |
|---|---|---|---|---|
| S | 0.1094 | 0.0875 (42.5°) | 0.1040 (77.5°) | 0.0754 |
| HD-S | 0.1177 | 0.0871 (42.5°) | 0.1041 (75.0°) | 0.0681 |
| M | 0.1257 | 0.0943 (42.5°) | 0.1132 (75.0°) | 0.0792 |
| HD-M | 0.1340 | 0.0882 (42.5°) | 0.1072 (70.0°) | 0.0776 |
| L | 0.1423 | 0.0937 (42.5°) | 0.1148 (75.0°) | 0.0895 |
| HD | 0.1423 | 0.0887 (42.5°) | 0.1072 (67.5°) | 0.0710 |

Even with no tilt limit and the CoM at the toe tip the bound is under the bar at every size, so **no controller passes the reach on this geometry**; the missing reach is a geometry question (where the hands can get relative to the feet), not a stop or an ankle question (at the bound's best pose the ankle is well inside its 20° stop). The hand travel does not grow with the longer forearms because the reach is measured from the arms-raised start.

## 6. Ankle per size (Craig's decision, 2:36 AM PT)

Rule: more Basic moves passed, then better margins against the limits, then the lighter ankle. Result in section 3. Where the stage envelopes of the two feet overlap at the robot's own stance width (S, HD-S, M), the stage cannot be fitted without a wider stance or a narrower stage: Jade counted that as excluding the stage there (conservative, needs Craig's OK).

- **S: stock** (stage envelopes overlap at the stance width (-21.4 mm); Basic moves passed stock 3, geared 3; worst load / limit stock 1.48, geared 1.21).
- **HD-S: stock** (stage envelopes overlap at the stance width (-13.2 mm); Basic moves passed stock 3, geared 3; worst load / limit stock 2.60, geared 1.31).
- **M: stock** (stage envelopes overlap at the stance width (-5.0 mm); Basic moves passed stock 3, geared 3; worst load / limit stock 1.66, geared 1.29).
- **HD-M: stock** (margins (slow-walk speed); Basic moves passed stock 3, geared 3; worst load / limit stock 1.84, geared 1.48).
- **L: stock** (margins (slow-walk speed); Basic moves passed stock 3, geared 3; worst load / limit stock 2.00, geared 1.58).
- **HD: geared** (margins (slow-walk speed); Basic moves passed stock 3, geared 3; worst load / limit stock 2.15, geared 1.28).

Dorsiflexion: the stop stays at 20°. Nothing here shows a higher stop is needed to pass Basic: the reach bound's best poses sit inside the stop, and the walking failures are not at the stop (the stance ankle is at the stop 0.4–6 % of the walking time). A trial with the stop opened to 30° at S with the 20°-tuned settings did not walk better (it fell earlier), so no needed angle is reported.

## 7. What limits the slow walk

Not proven to be a hardware limit; it is where this controller is today. The fastest settings that complete ten steps with start and stop, and the same settings with the step lengthened 25 % (which fall), against the actuators' torque-speed lines:

| Size | Measured / planned speed, m/s | Hip pitch peak / no-load, rad/s | Hip pitch on its torque-speed line | Hip roll on its line | Ankle at the 20° stop | Faster (+25 % step): fell after landings |
|---|---|---|---|---|---|---|
| S | 0.210 / 0.232 | 4.27 / 6.31 | 3.6 % of ticks | 0.1 % | 8.0 % | yes, 4 |
| HD-S | 0.216 / 0.240 | 4.76 / 6.31 | 4.7 % of ticks | 2.2 % | 6.6 % | yes, 5 |
| M | 0.238 / 0.248 | 4.64 / 6.31 | 5.2 % of ticks | 3.5 % | 5.6 % | yes, 3 |
| HD-M | 0.210 / 0.256 | 4.39 / 6.31 | 6.5 % of ticks | 8.9 % | 9.6 % | yes, 5 |
| L | 0.222 / 0.264 | 4.45 / 6.31 | 7.1 % of ticks | 7.1 % | 11.0 % | yes, 7 |
| HD | 0.131 / 0.264 | 4.08 / 6.31 | 10.2 % of ticks | 8.1 % | 6.2 % | yes, 6 |

The hip pitch already runs at about three quarters of its no-load speed at less than half the bar, and the hip roll (XM540-W270, 3.03 rad/s no-load) spends time on its torque-speed line when the gait is pushed. These are the actuators to watch; whether a better controller can reach the bar on them is open (a cadence-independent estimate of the swing hip's peak speed at the bar is about 4.6 rad/s at S, under the 6.31 rad/s no-load speed, so it is not ruled out). The tuned settings are also fragile: a setting that walks on one model or seed can fall on the next (the forearm change needed a re-tune).

## 8. Firmware port (do not edit firmware here; for the firmware job)

- The 100 Hz loop of section 2: footstep plan and DCM reference (closed form, `Plan` in `sim/mujoco/dcm_walk.py`), commanded LIPM with e_max, the admittance offset (k_adm, adm_tau, adm_lim), the capture-point step adjustment, the pelvis-height rule, two-pass leg IK on a kinematic model with the CoM, swing trajectory, gravity and swing inverse-dynamics feed-forward (needs the leg mass properties), posture feedback, the thigh spring moment subtracted from the ankle feed-forward (from the ankle encoder), the swing-ankle clamp 1° off the dorsiflexion stop.
- State estimation: `sensors.estimate_com` (encoders + IMU tilt), the 20 ms velocity filter, re-anchoring at landing.
- Servo registers per size: the leg D-gain multipliers in `sim/mujoco/dcm_walk_params.json` (Dynamixel Position D Gain on the hips, Feetech D coefficient on the ankles, the AK45-10 kd on the knees) for walking, the stock values for standing.
- Per-size settings: `sim/mujoco/dcm_walk_params.json` (sim-tuned ESTIMATES; to be re-tuned on hardware).

## Step-length dial (operator input; S done, other sizes follow-up)

Craig asked (2026-12-10, about 3:50 AM PT) for step length to be one runtime input the operator can dial from about 6 to about 13 cm, instead of fixed modes. `sim/mujoco/dcm_walk.py` (StepLengthDial) takes tuned points `(L, t_ss, t_ds, ctrl)` from `sim/mujoco/dcm_walk_params.json` (`sizes.S.step_dial`), interpolates the cadence and the balance and foot-placement gains linearly between neighbouring points (`DIAL_KEYS`: admittance, DCM gain, step adjustment, swing lift and landing phase, posture, hip damping, e_max), clamps to the tuned range, and rate-limits the change to 2 cm per step. The dial is read when each footstep is planned; `sim/mujoco/dcm_walk.py` (walk_dial) switches the gains at each step boundary. The fixed settings (leg damping, nominal knee bend, feedback mode) come from the shortest point. Check: `python3 dcm_basic.py --size S --xml-dir <stock models> --dial` writes `sim/mujoco/step_dial_S.json`.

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

## 9. For the fabricator

- Nothing to order or build for this controller. The 2.5:1 ankle stage, where it is the per-size pick, still needs its parts drawn and the CAD fixes of `docs/ANKLE_JOINT.md` 13.2 (sole notch or higher mount, envelope against the foot); parts and costs stay as in `docs/ANKLE_STAGE.md` (TBD custom parts).

## 10. Needs Craig (design choices only)

1. **Forward reach bar vs the geometry.** The static bound (section 5) is under the bar at every size, so Basic cannot pass as defined with the current body. Options: accept the reach as a known shortfall, redefine the reach test (for example allow a heel rise or count the hand travel from the arms-down pose), or change the geometry that sets it (longer feet or a different arm/torso proportion). Each is a design call.
2. **Stage at S, HD-S, M.** Confirm the conservative reading: the 2.5:1 stage is excluded where its envelope overlaps at the stance width, unless the stance is widened or the stage narrowed.
3. **Slow walk:** keep developing the controller toward the bar (no hardware change is proven necessary; the next step is a trailing-foot heel rise, see the step-length dial section) or accept a lower Basic walking speed for now.
4. **Knee assist at S, 0.95 vs 1.5 N·m.** In the stacked search the step-length dial held only with 1.5 N·m at the standing knee (the applied S spring is 0.95 N·m, Craig 12:47 AM PT). The tuned 6.36 cm walk in the Basic table uses 0.95 N·m. Raising it is a design change (more constant flexion load in every hold, `docs/AK45_KNEE_BLOCK.md`), so it is listed here and not applied to the Basic runs.
5. **Stage pick at HD (geared) and HD-M / L (stock).** By the rule, ties on moves passed went to the slow-walk speed margin: HD geared (0.131 vs 0.049 m/s), HD-M and L stock. Neither ankle passes the slow walk anywhere, so this pick is weak evidence either way.

## 11. Reproduce

```
cd sim/mujoco
python3 build_model.py --size S            # and --ankle geared --stage-eff 1.0 / 0.95 into other folders
python3 dcm_basic.py --size S --xml-dir <folder> --out runs/S_stock.json   # one per size and ankle
python3 dcm_basic.py --collect runs --out walking_controller_results.json
python3 reach_bound.py --write
```
