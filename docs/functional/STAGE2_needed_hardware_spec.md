# STAGE2_needed_hardware_spec.md — stage 2, no-gates hardware optimization (the hardware we need)

Unit-1 (github.com/Triforceninja420/Unit-1, main 29dc44b). Jaden, 2026-12-13, Craig asks 3:23-3:26 AM PT. LOCAL ONLY: nothing committed or pushed, nobody contacted. Every figure is an ESTIMATE (MuJoCo practice sims, datasheet ratings, literature references).

## Inputs
- Stage 1 best controller and its per-joint demand / saturation profile.
- Functional spec (tools/functional/functional_spec.json): walk 1.4 m/s, power grip 538 N (men 20-29, Mathiowetz 1985), reach and 5 kg pick at reach, push recovery, push-up at 107-109 kg.
- Current models (107.80 / 109.26 kg) and meta actuator limits; geometry from the model (leg segment lengths, foot size).

## Method
- **All gates relaxed**, including stock availability and buildability: actuators are free parameters (stall torque, no-load speed, continuous rating), as are mass distribution and geometry.
- Sim part: on m109 with the stage-1 controller, scale leg actuator stall and no-load speed per joint group (hip pitch, hip roll, knee, ankle pitch) and re-run the speed search briefly at each level; find the minimum per-joint torque / speed that reaches 1.4 m/s on practice seeds without falling. Mass distribution: sensitivity runs moving lumped mass from the shank/foot to the pelvis (leg inertia) at constant total. Geometry: report from literature scaling (Froude number: v = Fr^0.5 x (g L)^0.5 with leg length L) rather than rebuilding the CAD model.
- Analytic part: arm torques for push-up (Ebben 2011: 69-75 % of body weight on the hands), 5 kg at reach, grip force through the tendon hand, push recovery impulse.
- Objective: functional % = 100 with the least added actuator mass (target spec, not parts).

## Outputs (speed/stage2/)
- run_s2.sh, s2.log, sweep results, NEEDED_HARDWARE.md: the "needed hardware" table per joint/limb (peak torque, continuous torque, no-load speed, ROM, mass and its location, geometry), each with its basis (sim or analytic or literature).

## Hands to stage 3
- The needed-hardware table: per joint, the required peak / continuous torque and speed, which stage 3 matches against real parts.

## Success criteria
- A spec under which every functional item scores pass in the scoring tool (functional 100 %) or, where sim cannot show it, an analytic basis.

## Estimated runtime (ESTIMATE)
- ~20-40 sim batches of 3 walks: 30-60 min; analysis 20 min. Total ~1-1.5 h.

## Risks and blockers
- Scaled actuators in the sim ignore the extra mass of stronger motors (it is a target, not a part); stage 3 adds the mass back.
- Grip and push recovery have no six-foot sim of the hand / standing push in this sim; their targets come from literature and statics.

## Results (actual, 3:33-3:40 AM PT; ESTIMATE)
Sim sweep (m109, stage-1 controller, actuator stall / no-load scaled per joint group, 9 candidates x 2 seeds): **every stronger / faster variant fell** (only knee no-load x1.5 at L=0.13 / 0.17 kept one seed: 0.728 / 0.819 m/s). The servo gains are tied to the part limits, so stronger actuators without a controller retune destabilise the walk; the sim cannot show the needed hardware on its own tonight. The target below therefore combines the stage-1 saturation profile (sim) with literature scaling. Actual runtime about 7 min.

### Needed hardware (target spec, not parts; all gates relaxed; ESTIMATE)
| Joint / limb | Peak N.m | Continuous N.m | No-load rad/s (54.6 V) | Range | Basis |
|---|---|---|---|---|---|
| Hip pitch | >= 500 | >= 210 | >= 9 (human-like long steps) / 12.6 (current gait at 1.4 m/s) | 120 deg | sim: at the 386.8 cap and RMS 155-162 at 0.78 m/s; x1.3 for 1.4 m/s; human 1.1 N.m/kg peak, 4.5 rad/s (Winter) |
| Hip roll | >= 460 | >= 210 | >= 2.6 | 45 deg | sim cap 352.9, RMS 160; x1.3 |
| Knee | >= 470 | >= 185 | >= 9.1 (human-like) / 23 (current gait) | 120 deg | sim: no-load saturated (12.8-14.7 of 13.19); human 7 rad/s |
| Ankle pitch | >= 585 | >= 265 | >= 7.2 | 45 deg | sim cap 450, RMS 203; human 1.6 N.m/kg, 5.5 rad/s |
| Shoulder pitch | >= 165 | >= 96 | >= 3.9 | 150 deg | push-up 75 % BW: 402 N/arm x 0.34 m; x1.2 peak, x0.7 cont |
| Shoulder roll | >= 82 | >= 48 | >= 3.9 | 120 deg | push-up (0.17 m arm); human 65 N.m (Harbo) |
| Shoulder yaw | >= 45 | >= 22.5 | >= 3.9 | 120 deg | human strength (Harbo); pickup sim needs 35.25 / 11.2 |
| Elbow | >= 75 | >= 42 | >= 3.9 | 100 deg | human 75 N.m; push-up 60 N.m x0.7 |
| Wrist flexion | >= 15 | >= 7.5 | >= 3.9 | 100 deg | human strength |
| Hand (grip) | power grip >= 400 N (human mean 538 N) | | | | Mathiowetz 1985; current tendon hand about 15-20 N per finger class (SCALE.md), about 10x short |
| Whole body | mass <= 105 kg with distal leg mass minimised; leg length 0.95 m class (Froude 0.21 at 1.4 m/s, human-normal) | | | | robustness drops with mass (gait SUMMARY) |
| Controller | long-step (0.6-0.75 m) balance controller and a stepping push-recovery mode (dv 0.5 m/s) | | | | stage 1: steps >= 0.44 m fall |

**Scores after stage 2:** a target, not parts, so buildable is not scored; the hardware rows above are by construction 100 % on the per-joint items, and walk / push recovery still need the controller row.

## Commits
Checkpoint 1b (sheet) and 4 (results) on local branch jaden/functional-2026-12-13 (never main). Files: this sheet, DECISIONS.md. Draft message for Craig's review: "Stage 2 needed-hardware target spec (Jaden)". Exported as .patch + .commit.txt next to the outputs. **Never push** (Craig 3:33 AM PT: local commits only).
