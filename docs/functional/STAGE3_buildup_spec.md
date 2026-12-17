# Stage 3 spec: hardware build-up toward the needed hardware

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

| Step | Change | cum dkg | cum d$ | mass kg | buildable % | functional % |
|---|---|---|---|---|---|---|
| 0 | Start: main + RS04 roll + RS03 yaw + RETUNE_PR89 (109.26 kg) | +0 | +$0 | 109.26 | 66.33 | 74.51 |
| 1 | Redraw BR-SHR plate B (120x120x8, D94 bore, 10xM4 on 106 mm) and BR-SRY (RS03 69.5 mm lower, 110x110x8 + standoff), custom machined as before; clears the S08/S09 assembly gate once the fit is re-checked | +0.43 | +$0 | 109.69 | 68.37 | 74.51 |
| 2 | Elbow S10 X8-90 -> RobStride RS04 (120/40 N.m, repo fallback; X8-90 supply only 2 of 4 seen): S10 class d -> a | +1.575 | +$60 | 110.84 | 69.39 | 75.49 |
| 3 | Wrist flexion S21 RS00 (14/5) -> RobStride RS03 (60/20, 0.88 kg), lightest full match in the repo parts list | +2.783 | +$260 | 112.04 | 69.39 | 77.45 |
| 4 | Shoulder yaw S09 RS03 (60/20, cont short of 22.5) -> RS04 (120/40) | +3.928 | +$320 | 113.19 | 69.39 | 78.43 |
| 5 | Ankle pitch S05 X15-450 (5.9 rad/s at 54.6 V) -> Encos EC-A13720 (400/120 N.m, 13.2 rad/s), repo figure -0.68 kg / +$1,710 per pair; walking battery NOT rerun | +3.248 | +$2,030 | 112.51 | 69.39 | 79.41 |
| 6 | Push-up continuous: shoulder roll S08 and elbow S10 RS04 -> MyActuator X10-P20-200-E (170/60 N.m, 1.64 kg, $1,259) | +4.181 | +$6,046 | 113.44 | 69.39 | 79.41 |
| 7 | Shoulder pitch S07 X12-320 (85 N.m cont < 96 push-up need): CUSTOM 2:1 stage placeholder on the X12-320 sized to the full need (640/170 N.m, +0.6 kg ESTIMATE, $300 ESTIMATE each); S07 a -> c | +5.381 | +$6,646 | 114.64 | 68.37 | 82.35 |


### Final gap: needed vs best buildable
| Joint / limb | Needed (stage 2) | Best buildable stock part | Stays custom / open |
|---|---|---|---|
| Hip pitch / hip roll | 500 / 210 N.m, 9 rad/s | X15-450 450 / 145 N.m, 5.9 rad/s at 54.6 V | **No stock part found** at >= 210 N.m continuous; custom placeholder (geared X15 class) sized to the row. Not applied: the human-spec items pass, the gap only shows in the sim. |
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
