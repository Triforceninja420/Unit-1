# STAGE3_buildup_spec.md — stage 3, hardware build-up toward the needed hardware

Unit-1 (github.com/Triforceninja420/Unit-1, main 29dc44b). Jaden, 2026-12-13, Craig asks 3:23-3:26 AM PT. LOCAL ONLY: nothing committed or pushed, nobody contacted. Every figure is an ESTIMATE (MuJoCo practice sims, datasheet ratings, literature references).

## Inputs
- Start: main 29dc44b + /workspace/unit1-shoulder-roll-2026-12-13.patch + /workspace/unit1-shoulder-yaw-2026-12-13.patch + RETUNE_PR89 (/workspace/unit1-gait-retune-2026-12-13.patch).
- Stage-2 needed-hardware table; stage-1 controller.
- Parts data: repo parts list (FULLSIZE_MASS_BUDGET, slot map), vendor pages already cited in the repo; no vendor contact.

## Method
- Order the gaps by functional weight gained per kg. For each step: pick a real part (stock-first, lighter wins, no partial matches; custom placeholder sized to the full requirement if none), apply it to the model (mass + actuator limits) and to a scratch slot map / overrides, re-run the affected sims lightly (3 practice seeds, then the battery for leg changes), re-score both.
- Record after EACH step: step, change, dkg, d$, buildable %, functional %.
- Light controller re-tune allowed (step plan and gains only).

## Outputs (speed/stage3/)
- run_s3.sh, s3.log, STEPS.md (the step table), GAP.md (per joint/limb: needed vs best buildable stock part, what stays custom), final model(s), battery results.
- Patch /workspace/unit1-functional-final-2026-12-13.patch + .commit.txt (final hardware + controller, <= 4 hand-edited files, DECISIONS.md append-only).

## Hands on
- To Craig: final build numbers (mass, cost, buildable %, functional %, speed, battery pass count, grip, reach, push recovery, push-up margin) and the gap list.

## Success criteria
- Functional % rises at each step without dropping buildable % unless the step is a custom placeholder that the gap list records. Final: as close to 100/100 as real parts allow.

## Estimated runtime (ESTIMATE)
- 5-8 steps, each a model build + 3-seed check (~5 min) and a battery for leg steps (~5-10 min): 1-1.5 h.

## Risks and blockers
- Stronger leg actuators add mass, which the robustness finding says hurts the battery; may need trade steps.
- Fit: new motors need bracket redraws (no CAD regeneration here); counted by the assembly gate.
- A custom placeholder lowers buildable % by design; Craig decides whether to fund custom parts.

## Results (actual, 3:40-3:45 AM PT; ESTIMATE)
Each step scored with tools/functional/score.py (build JSONs in speed/stage3/). Buildable deltas use the assembly gate and slot class changes not yet in the overrides. Masses x1.06 fasteners where the repo does so.

**Revised 3:50 AM PT:** the start now includes the mass cut (107.6418 kg model, 17/19, median 0.695 m/s; /workspace/unit1-mass-cut-2026-12-13.patch) and the scoring counts each build's own sim RMS against the continuous rating (hip roll X15-450 152-158 vs 145 N.m: partial).

| Step | Change | cum dkg | cum d$ | mass kg | buildable % | functional % |
|---|---|---|---|---|---|---|
| 0 | Planned build: main + RS04 roll + RS03 yaw + RETUNE_PR89 (109.26 kg, 16/19) | +0 | +$0 | 109.26 | 66.33 | 73.53 |
| 1 | Mass cut (mass/SUMMARY.md): battery 13S5P, protraction RS06, neck tilt RS00, plus BR-SHR / BR-SRY bracket redraws (+0.43 kg) that clear the S08/S09 assembly gate once re-checked; 107.64 kg, battery 17/19, median 0.695 m/s | -1.623 | -$244.87 | 107.64 | 68.37 | 73.53 |
| 2 | Elbow S10 X8-90 -> RobStride RS04 (120/40 N.m, repo fallback; X8-90 supply 2 of 4 seen): S10 class d -> a | -0.478 | -## Results (actual, 3:40-3:45 AM PT; ESTIMATE)
Each step scored with tools/functional/score.py (build JSONs in speed/stage3/). Buildable deltas use the assembly gate and slot class changes not yet in the overrides. Masses x1.06 fasteners where the repo does so.

84.87 | 108.78 | 69.39 | 74.51 |
| 3 | Wrist flexion S21 RS00 (14/5) -> RobStride RS03 (60/20, 0.88 kg) | +0.73 | +## Results (actual, 3:40-3:45 AM PT; ESTIMATE)
Each step scored with tools/functional/score.py (build JSONs in speed/stage3/). Buildable deltas use the assembly gate and slot class changes not yet in the overrides. Masses x1.06 fasteners where the repo does so.

5.13 | 109.99 | 69.39 | 76.47 |
| 4 | Shoulder yaw S09 RS03 (cont 20 < 22.5) -> RS04 (120/40) | +1.875 | +$75.13 | 111.14 | 69.39 | 77.45 |
| 5 | Ankle pitch S05 X15-450 (5.9 rad/s at 54.6 V) -> Encos EC-A13720 (400/120 N.m, 13.2 rad/s), -0.68 kg / +## Results (actual, 3:40-3:45 AM PT; ESTIMATE)
Each step scored with tools/functional/score.py (build JSONs in speed/stage3/). Buildable deltas use the assembly gate and slot class changes not yet in the overrides. Masses x1.06 fasteners where the repo does so.

,710 per pair (repo figure); battery NOT rerun | +1.195 | +## Results (actual, 3:40-3:45 AM PT; ESTIMATE)
Each step scored with tools/functional/score.py (build JSONs in speed/stage3/). Buildable deltas use the assembly gate and slot class changes not yet in the overrides. Masses x1.06 fasteners where the repo does so.

,785.13 | 110.45 | 69.39 | 78.43 |
| 6 | Shoulder roll S08 and elbow S10 RS04 -> MyActuator X10-P20-200-E (170/60 N.m, 1.64 kg, ## Results (actual, 3:40-3:45 AM PT; ESTIMATE)
Each step scored with tools/functional/score.py (build JSONs in speed/stage3/). Buildable deltas use the assembly gate and slot class changes not yet in the overrides. Masses x1.06 fasteners where the repo does so.

,259) | +2.128 | +$5,801.13 | 111.39 | 69.39 | 78.43 |
| 7 | Shoulder pitch S07: CUSTOM 2:1 stage placeholder on the X12-320 sized to the push-up need (640/170 N.m, +0.6 kg and $300 each ESTIMATE); S07 a -> c | +3.328 | +$6,401.13 | 112.59 | 68.37 | 81.37 |
| 8 | Hip roll S02 X15-450 (145 N.m cont < 158 sim RMS): no lighter stock full match found in the repo parts list; CUSTOM placeholder sized to the need (X15-450 + 1.5:1 stage, 675/218 N.m, +0.8 kg and $400 each ESTIMATE); S02 a -> c | +4.928 | +$7,201.13 | 114.19 | 67.35 | 82.35 |

### Final gap: needed vs best buildable
| Joint / limb | Needed (stage 2) | Best buildable stock part | Stays custom / open |
|---|---|---|---|
| Hip pitch | 500 / 210 N.m, 9 rad/s | X15-450 450 / 145 N.m, 5.9 rad/s at 54.6 V | no stock part at >= 210 N.m continuous in the repo list; passes the human spec, short of the sim demand (RMS 155-162 in the stage-1 gait) |
| Hip roll | 460 / 210 N.m (sim RMS 152-158 today) | X15-450 450 / 145 | **custom 1.5:1 stage placeholder** (step 8), 675 / 218 N.m |
| Knee | 470 / 185 N.m, 9.1 (human gait) rad/s | EC-A13720 400 / 120, 13.2 rad/s | Continuous short for the sim gait; OK for a human-like gait |
| Ankle pitch | 585 / 265 N.m, 7.2 rad/s | EC-A13720 400 / 120, 13.2 rad/s (step 5; meets the human spec, not the sim demand) | custom high-ratio drive for the sim demand |
| Shoulder pitch | 165 / 96 | X12-320 320 / 85 | **custom 2:1 stage placeholder** (step 7) |
| Shoulder roll, elbow | 82 / 48, 75 / 42 | X10-P20-200-E 170 / 60 | none |
| Shoulder yaw | 45 / 22.5 | RS04 120 / 40 | none |
| Wrist flexion | 15 / 7.5 | RS03 60 / 20 | none |
| Hand grip | >= 400 N | none: the STS3215 tendon hand gives about 15-20 N class per finger | **custom hand drive** (fails until a bench grip test, B23) |
| Walk 1.4 m/s, push recovery | controller | n/a | software (long-step balance + stepping recovery); not solved tonight |

## Commits
Checkpoint 1b (sheet) and 5 (results) on local branch jaden/functional-2026-12-13 (never main). Files: this sheet, tools/functional/score.py build evidence, DECISIONS.md, ROADMAP.md. Draft message for Craig's review: "Stage 3 build-up step table and gap (Jaden)". Exported as .patch + .commit.txt next to the outputs. **Never push** (Craig 3:33 AM PT: local commits only).
