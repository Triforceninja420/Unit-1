# Stage 1 spec: no-gates controller optimization (the controller we need)

Unit-1 (github.com/Triforceninja420/Unit-1, main 29dc44b). Jaden, 2026-12-13, Craig asks 3:23-3:26 AM PT. LOCAL ONLY: nothing committed or pushed, nobody contacted. Every figure is an ESTIMATE (MuJoCo practice sims, datasheet ratings, literature references).

## Inputs
- Hardware held fixed: models /workspace/unit1-night-2026-12-13_out/gait/models/m107_roll (107.80 kg, RS04 shoulder roll) and m109_rollyaw (109.26 kg, RS04 roll + RS03 yaw). Actuator stall / no-load limits as in each model's unit1_L.meta.json (harness torque-speed line: |tau| <= stall x (1 - |qd|/w0) when motoring).
- Baseline controller RETUNE_PR89 (RETUNE_OPT + shoulder pitch 120 N.m and elbow 60 N.m walking limits + step_gain 0.721214 + hip roll gain 0.65); its 104.58 kg median is 0.735 m/s.
- Code: the patched clone gait/repo_29dc44b (sim/mujoco), env /workspace/unit1-sim/.venv.

## Method
- Search space (controller software only): footstep plan (step length L, l0_frac, n_ramp, t_min, t_max, t_ds, DCM offset b_off: these live in the plan dict and get a new runner token `G:key=v`, small-L units, scaled like the base entry), walk parameters (`P:` tokens: lift, swing_knee_deg, knee_nom, hip_d, step_gain, lean_per_mps, k_xi, swing_id, posture), leg servo gains (kpleg / kpg_<group>). Hardware, masses and actuator limits are not touched.
- Objective: realised steady-window CoM speed (the repo's own 'sp'), averaged over practice seeds seed0-seed2, falls count as 0. **Relaxed gates during the search:** 19-run battery pass rate, end-tilt <= 10 deg, foot clearance, envelope clearance >= 62.67 mm, step-width floor, joint RMS vs continuous rating. Only "did not fall" is needed to read a speed.
- Search: staged coordinate / random search (my own driver, 4 processes in parallel under nohup, modest because gait2/ and mass/ jobs share the 8 cores): (a) step length x step time grid, (b) random perturbations of the best 5 over gains and swing parameters, (c) local refine.
- Then the best controller runs the full 19-run practice battery on both models anyway: pass count, median speed, and per-joint rating exceedances (peak torque vs part peak, RMS vs continuous, peak speed vs no-load).

## Outputs (speed/stage1/)
- run_s1.sh (driver), s1.log, runner run_s1.py, search results search_*.jsonl, best.json (token string), battery_m107.jsonl / battery_m109.jsonl, SUMMARY.md.

## Hands to stage 2
- The best controller token string (RETUNE_SPEED candidate), the speed it reaches on the fixed hardware, and the per-joint demand profile at that speed: which joints hit torque-speed saturation (torque, speed, % of samples saturated). That profile is what stage 2 sizes against.

## Success criteria
- Median speed on seeds 0-2 as high as possible, target 1.4 m/s; any increase over 0.735 m/s counts as progress. The battery result is reported, not gated.

## Estimated runtime (ESTIMATE)
- One 19-run battery ~150 s on an idle core (gait/full logs), ~8 s per walk; with the box shared, about 2x. Search ~150-250 walks: 60-100 min wall-clock. Battery x2 models: ~10 min. Total ~1.5-2 h.

## Risks and blockers
- The DCM plan caps step time by t_min/t_max and the LIPM period; long steps may hit the knee or hip no-load speed (hip pitch X15-450 7.8 rad/s in the model; the repo notes x0.76 at 54.6 V) and stop the speed climb regardless of software. That is a finding for stage 2, not a blocker.
- Without gates the fastest gait may be unrealistic (rating exceedances); reported explicitly.
- No true blocker expected.

## Commits
Checkpoint 1a (sheet) and 3 (results) on local branch jaden/functional-2026-12-13 (never main). Files: this sheet, DECISIONS.md, generated results JSON. Draft message for Craig's review: "Stage 1 results: no-gates controller speed search (Jaden)". Exported as .patch + .commit.txt next to the outputs. **Never push** (Craig 3:33 AM PT: local commits only).
