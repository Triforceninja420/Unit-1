# CUSTOM_MODEL_SOFTWARE_TRACK.md — Unit-1 software improvement plan, the companion track to the custom model (CONTINGENT, not started)

*Jade, 2026-12-12. Craig ruled at about 4:48 AM PT that better software is a parallel workstream, not a blocker for the custom model (`sim/custom_model.json`, `retired/docs/sim/CUSTOM_MODEL.md`). This page is the plan card posted at about 4:28 AM PT, kept as written (source: the card, /workspace/sw-plan/card.md). **CONTINGENT: no implementation has been done.** Nothing was run, tuned or committed for it. All figures are simulation ESTIMATES from main 7707b8e on practice sets only.*

Status of the condition: the plan applies only if the unlimited-hardware run shows the controller, not the motors, is the ceiling. The card's "unverified early read" below dates from 4:28 AM PT, before the unlimited run's final table; it has not been updated here.

## The plan as posted (Unit-1 software improvement plan, CONTINGENT, NOT STARTED)

This plan applies only if the unlimited-hardware run shows the controller, not the motors, is the ceiling. Nothing was run, tuned or committed. Figures are sim estimates from main 7707b8e; practice sets only.

**Craig's numbers checked:** 0.19–0.42 m/s (WALK_SPEED_1P2_1P4 §1), 19–87° and ≥85° (WALK_MODE_PASS8 §4), 0/144 (STAIR_TEST §5, B25) and 20 mm (L heel margin 20.3 mm, L_STANDING_ANALYSIS §4) all match the repo.

**Unverified early read:** unlimited flat runs look no better than 2035-spec (M 7/19 vs 15/19, HD 0/19 vs 8/19, S 0/19 both; runs.jsonl, still being written). If the finished table agrees, the plan triggers, and the "void" section below applies.

| Area | Now | Try, in order | Success (practice) | Effort (est.) |
|---|---|---|---|---|
| 1 Speed | 1.2/1.4 m/s: 0/19. MPC v1: M 0.597 (12/19), HD-M 0.338 (18/19). Hip roll binds (SPEED_CONTROLLER) | Online MPC re-solve from measured DCM; lateral-DCM step width plus ankle-roll sharing; freer cadence; grounded run above Fr 0.5 (pick 1b); learned residual later | ≥0.6 m/s median at ≥15/19 per size, then ≥1.2 | 1–2 h sim per step |
| 2 Slopes | 1° up: 54/72, L 0/24 (UPHILL_FIX, E109). Downhill plan off. ±2° tuning unstable (B23 d) | Carry slope plan onto new ankle tuning; downhill plan (back lean, longer steps); ankle pre-tilt; raise gate past 2° in steps | ±2° up and down ≥12/19 per size, flat stays 110/114 | 1–3 h per direction |
| 3 HD turn | 3/23 strict; stance foot pivots back (PASS8 §4). Pass 9 running | Measured-yaw closing step; stance anti-pivot via hip yaw (±45° stop, joint_stops.py); 3–4 step turn; toe/heel pivot | ≥85° plus 3 s stand in ≥8/9 robust runs, ≥20 mm clearance | 1–2 h |
| 4 Stairs | Swing lift 27.8–52.0 mm vs risers 50.8–66.1 mm; foot targets blind to terrain (STAIR_TEST) | Single step with riser-clearing swing; step-height foot targets; flight up, then down; sensing from ankle contact, then head camera (E23). No stair sensor named in repo | Single step ≥9/12 per size, then strict flights ≥9/12 each way | 3–6 h |
| 5 L standing | Plateau: pushes 14/36, FLOOR_TUNE 48/99, ±1° 5/19 (§9). Craig: re-tune with +17 mm heel in sim first | Re-search with +17 mm heel; ankle admittance retune; CoM bias/lean; hip strategy | All four §6.2 targets together; draw heel only if it passes | 2–4 h |

**Trigger / void per item:** triggered if unlimited fails that item with low saturation; void if unlimited passes it. If unlimited fails it with binding stops or geometry limits, it becomes a design item.

**Dependencies:** ankle re-tune first (stairs B25; heel and slopes need RSU recheck, E89). Speed depends on hip roll (E105). L blocks L slopes.

**Sequencing:** L standing with the heel, and the ankle re-tune, first; then slopes; then stairs (already approved). Speed is its own lane. HD turn after pass 9. Two heavy processes max: L+heel with slopes, then stairs with speed.

**When unlimited lands:** compare baseline / 2035-spec / unlimited per area, mark each item triggered or void, then post the card with any picks as [recommended] widgets.

**What voids the whole plan:** unlimited passes most items (motors are the ceiling), or unlimited fails flat at most sizes. The early read points to the second: pass-8 tuning, geometry or model problems, needing a gait-level rebuild or design change rather than incremental tuning.

