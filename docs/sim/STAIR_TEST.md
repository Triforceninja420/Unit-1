# STAIR_TEST.md — Stair test for all six sizes: geometry, harness, frozen split and baseline

*Jade, Dec 11 2026, written after Craig's 4:23 PM PT brief (third priority, start today). Every number is a MuJoCo sim ESTIMATE of the pass-8 walk controller of record; nothing here is hardware data. Script: `sim/mujoco/stair_test.py`; tests: `test/sim/test_stair_test.py`; results: `sim/mujoco/results/stair_baseline_practice.json`.*

**Status in one paragraph.** Stairs were never scored (OPEN_FLAGS A13: "stairs are not counted until they have a baseline / geometry"). This job adds the geometry (a residential stair scaled to each size), a harness with a strict pass rule, a frozen practice / held-out split, and a baseline of the unchanged pass-8 picks on the practice set only. **The baseline is 0 of 144 practice flights strict (0 of 72 up, 0 of 72 down), 0 of 144 without a fall, at every size.** The same footsteps on a plain floor (the control) pass at all six sizes, so the failures come from the stairs. The held-out set is frozen by hash and was not run. No controller was changed or tuned, and no uphill-slope or walking-speed work was started.

## 1. Existing stair specs found (before this job)

| Where | What it says | Gap |
| :--- | :--- | :--- |
| `docs/sim/SIM_STEP5.md` line 29 | "Intermediate tier ... stairs NOT RUN: no stair geometry in the model" | no riser, tread or flight anywhere |
| `docs/OPEN_FLAGS.md` A13, `sim/mujoco/tier_revalidation.py` | Basic gate: "weight shift (no baseline) and stairs (no geometry) are not counted" | no baseline |
| `docs/sim/BODY_AUDIT.md` (per-size rows, "knee torque for stair ascent (analytic, per knee)") | analytic knee torque 3.0 to 5.1 N·m per knee against the 7.0 N·m AK45-10 peak: PASS (peak), 1.20 to 2.05 x rated | torque only, no geometry, no sim |
| `docs/mechanical/GAIT_GAP_PROPOSAL.md` section 2.1.3, `bom/human_reference_values.py` | human knee moment, stair ascent 0.910 and descent 1.059 N·m/kg (Zhang et al. 2020, PMC7160724), scaled by H / 1740 | torque only |
| `docs/MASTER_SPEC.md` section 8 (daily parts scan) | "stair climbing with 3-DOF ankles" is a named target | no number, no test |
| `docs/DECISIONS.md` (parallel RSU ankle entry) | "the 1.4 m/s, stair and balance requirements met" on paper for the RSU ankle | paper only |

So the repo had stair torque numbers and a target, and no rise, tread, flight or pass rule. This file supplies those.

## 2. Stair geometry per size

**Source.** The 2021 International Residential Code, R311.7.5.1 (riser height at most 7 3/4 in = 196.85 mm) and R311.7.5.2 (tread depth at least 10 in = 254 mm). A full-size riser cannot be used: the robots are 449 to 584 mm tall (a 220 to 286 mm leg), so 196.85 mm is 69 % (L, HD) to 89 % (S) of the leg, against 21 % for a person (196.85 mm over a 0.53 x 1740 mm leg).

**Rule (Jade's call, below).**
- riser = 196.85 mm x H / 1740 mm (the Froude factor already used in GAIT_GAP_PROPOSAL and basic_report.py) x the variant's rise multiplier;
- tread = sole length + 20 mm margin at nominal (the IRC tread scaled by H / 1740 is shorter than the sole at every size, so the sole sets the tread);
- 4 risers per flight, square nosing (no nosing overhang), a level start floor, and a landing of 4 sole lengths beyond the last tread (longer if the footstep plan needs it); up flights climb from the floor, down flights start on a platform at the top;
- flight width 1.0 m; box geoms with the floor's contact settings (the robot geoms are contype 2, conaffinity 1) and the floor's friction, scaled by the variant's mu like pass 8's friction runs.

| Size | H (mm) | sole (mm) | leg (mm) | riser (mm) | tread (mm) | IRC tread x H/1740 (mm) | flight height, 4 risers (mm) | riser / leg | pass-8 swing lift (mm) | riser / lift |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 449 | 68.248 | 220.0 | 50.8 | 88.2 | 65.5 | 203.2 | 0.231 | 27.8 | 1.83 |
| HD-S | 483 | 73.416 | 236.5 | 54.6 | 93.4 | 70.5 | 218.4 | 0.231 | 33.5 | 1.63 |
| M | 516 | 78.432 | 253.0 | 58.4 | 98.4 | 75.3 | 233.6 | 0.231 | 34.8 | 1.68 |
| HD-M | 550 | 83.6 | 269.5 | 62.2 | 103.6 | 80.3 | 248.8 | 0.231 | 39.7 | 1.57 |
| L | 584 | 88.768 | 286.0 | 66.1 | 108.8 | 85.3 | 264.4 | 0.231 | 52.0 | 1.27 |
| HD | 584 | 88.768 | 286.0 | 66.1 | 108.8 | 85.3 | 264.4 | 0.231 | 35.5 | 1.86 |

Because the riser follows H / 1740 and the leg is about 0.49 H, riser over leg is 0.231 at every size, close to the 0.213 of a person on a full-size stair. The last two columns are the first reading of the baseline: the swing lift of the pass-8 pick (`lift` x size scale) is 1.27 to 1.86 times smaller than the riser at every size.

**Full-size stretch (analytic only, not simulated).**

| Size | full-size riser / leg (unscaled IRC, 196.85 mm) | scaled riser / leg |
| :--- | ---: | ---: |
| S | 0.895 | 0.231 |
| HD-S | 0.832 | 0.231 |
| M | 0.778 | 0.231 |
| HD-M | 0.73 | 0.231 |
| L | 0.688 | 0.231 |
| HD | 0.688 | 0.231 |

Even at L and HD the ratio is 0.69, three times a person's. See pick 1.

## 3. Harness (`sim/mujoco/stair_test.py`)

- **Scene.** The flight is injected into the XML of the size's walk-mode model (`clrfull_<size>`, the same pass-8 models) as extra world boxes; `sim/mujoco/build_model.py` is not touched (another job is adding the parallel ankle option there). A "flat" direction is the control: same footsteps, no flight.
- **Controller.** The pass-8 pick of record, unchanged: `picks.walk.<size>.A` of `sim/mujoco/results/walk_mode_pass8_results.json` (frozen 2026-12-11 14:58:14 PST; the file's sha256 is in the results JSON), run through the pass-8 servo law (rated-torque servo, thigh and knee springs of the pick, leg D gains, torque-aware layer, stabilizer on). The harness was checked against pass 8 first: the six picks hold their seed-0 flat walks with a 3 s stand (tilt 1.0 to 5.8 deg).
- **Footsteps.** `feas8.plan` with the pick's own gait genes and `n_steps = n_ramp + 4 + 1`, i.e. the ramp steps on the start floor, one step per riser, and the closing step. The planner is blind to the stairs: no terrain height in the foot targets, no riser-aware swing, no stride matched to the tread. That is the point of a baseline.
- **Probes (100 Hz).** Per foot, the contact force on each level (floor / tread geom); contacts with a near-vertical normal on a foot are riser or edge strikes; any other body touching the flight is counted; the sole's world extent against the tread it is loaded on (overhang); stage clearance between the legs (pass 8's probe).
- **Strict pass rule** (the pass-8 style; constants at the top of the script and in the digest):
  1. no fall (harness fall, or the feet carry under 30 % of the weight for 0.1 s);
  2. every tread 1..4 is loaded by a foot (at least 5 % of the weight), both feet are loaded together on the top landing (up) or bottom landing (down), and every loaded stance has the whole sole inside one tread (overhang at most 1 mm, no foot loaded on two levels);
  3. a 3.0 s stand after the last step (no fall through it);
  4. end trunk tilt at most 10 deg (mean of the last 20 ticks);
  5. stage clearance at least 20 mm.
- **Run.** `python3 sim/mujoco/stair_test.py --set practice --dir both --jobs 8 --out sim/mujoco/results/stair_baseline_practice.json` (about 2 min on 8 cores for 144 flights plus 6 control runs). It needs MuJoCo and the walk-mode model folder (`--models-dir`, default `/workspace/walkctl/models8`); the walk-mode model generation is not reproducible from the repo alone (same status as the pass-8 runner, OPEN_FLAGS B25). CI covers the geometry, split, digest, scene, rule and the committed results, not the runs.
- **Step-to gait tried and dropped.** The literal "both feet on each tread" reading needs a step-to gait (one foot to the tread, the other joins). On the plain floor, with no stairs at all, the pass-8 controller fell on 3 of 3 sizes tried (M, L, HD) with that footstep list, so it cannot be scored today. The alternating (step-over-step) list above holds on the plain floor at all six sizes. Rule item 2 is the reading used (Jade's call).

## 4. Frozen split

Each variant is (rise multiplier of the size's riser, tread margin over the sole in mm, floor and tread friction mu), run up and down at each of the six sizes: 12 variants x 2 directions = 24 practice flights per size, 144 in all.

- **PRACTICE (12 variants; may be run and used):**

| Variant | rise x | tread margin (mm) | mu |
| :--- | ---: | ---: | ---: |
| p01_nominal | 1.0 | 20.0 | 1.0 |
| p02_rise0.5 | 0.5 | 20.0 | 1.0 |
| p03_rise0.75 | 0.75 | 20.0 | 1.0 |
| p04_rise1.25 | 1.25 | 20.0 | 1.0 |
| p05_margin10 | 1.0 | 10.0 | 1.0 |
| p06_margin30 | 1.0 | 30.0 | 1.0 |
| p07_margin40 | 1.0 | 40.0 | 1.0 |
| p08_mu0.7 | 1.0 | 20.0 | 0.7 |
| p09_mu0.5 | 1.0 | 20.0 | 0.5 |
| p10_rise0.75_margin30_mu0.7 | 0.75 | 30.0 | 0.7 |
| p11_rise1.25_margin30_mu0.7 | 1.25 | 30.0 | 0.7 |
| p12_rise0.5_margin10_mu0.5 | 0.5 | 10.0 | 0.5 |

- **HELDOUT (12 variants; frozen, NOT RUN, NOT TUNED ON).** Drawn once from `random.Random(20261211)` (rise multiplier 0.4 to 1.5, margin 8 to 45 mm, mu 0.4 to 1.0), written out as constants in `sim/mujoco/stair_test.py` (`HELDOUT`), none equal to a practice variant, and hashed together with both directions, the geometry constants (heights, soles, legs, IRC numbers, risers, landing, tolerances) and the source of the pass rule:
  `HELDOUT_SHA256 = 98832c32a4bc08a51bca4b96048a6b49e95ca248ec9491d83e68375f5f95a263`
  Enforced three ways: `run_set("heldout", ...)` exits unless `STAIR_HELDOUT_ONE_SHOT=1` is set and the digest still matches; a test fails if the constants no longer match the draw or the hash; a test fails if the results file holds any held-out variant. It is for the one-shot check after a stair-capable controller is frozen, on practice sets only until then. The next check needs the held-out set untouched, as with FLOOR_EVAL (already used once, so it needs a fresh frozen set, see `sim/mujoco/eval_sets9.py`).
- Seeds: controller seed 0 for every flight. The variants carry the spread (rise, tread, friction); seed and mass spreads can be added the same way when a controller exists.

## 5. Baseline (practice set only; sim ESTIMATES)

Pass-8 picks, unchanged, 12 practice variants per size and direction.

| Size | Direction | Strict pass | No fall | Every tread loaded + both on landing + sole on tread | 3 s stand | End tilt <= 10 deg | Clearance >= 20 mm | Median end of run (s) | Median first riser / edge strike (s) | Reached level 0 / 1 / 2 (runs) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S | up | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 12/12 | 2.56 | 1.67 | 2/9/1 |
| S | down | 0/12 | 0/12 | 0/12 | 0/12 | 12/12 | 12/12 | 2.37 | 1.97 | 0/10/2 |
| HD-S | up | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 12/12 | 2.08 | 1.17 | 3/7/2 |
| HD-S | down | 0/12 | 0/12 | 0/12 | 0/12 | 12/12 | 12/12 | 1.98 | 1.62 | 0/10/2 |
| M | up | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 11/12 | 2.88 | 1.96 | 0/11/1 |
| M | down | 0/12 | 0/12 | 0/12 | 0/12 | 12/12 | 12/12 | 2.71 | 2.37 | 0/10/2 |
| HD-M | up | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 12/12 | 2.83 | 1.9 | 1/11/0 |
| HD-M | down | 0/12 | 0/12 | 0/12 | 0/12 | 11/12 | 12/12 | 2.82 | 2.46 | 2/9/1 |
| L | up | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 12/12 | 2.12 | 1.01 | 0/10/2 |
| L | down | 0/12 | 0/12 | 0/12 | 0/12 | 12/12 | 12/12 | 2.07 | 1.73 | 2/9/1 |
| HD | up | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 12/12 | 2.25 | 1.25 | 2/10/0 |
| HD | down | 0/12 | 0/12 | 0/12 | 0/12 | 12/12 | 12/12 | 2.46 | 2.03 | 1/9/2 |

Reached level = the highest level any foot was loaded on (0 = never left the start floor; 2 = tread 2). No flight got a foot beyond tread 2 and none completed the climb or descent.

**Control (same footsteps, plain floor, no flight):**

| Size | Strict (no flight) | End tilt (deg) | Clearance (mm) | Run length (s) |
| :--- | :--- | ---: | ---: | ---: |
| S | pass | 2.0 | 57.7 | 6.03 |
| HD-S | pass | 6.5 | 63.3 | 6.0 |
| M | pass | 5.9 | 54.1 | 6.29 |
| HD-M | pass | 1.6 | 50.6 | 6.25 |
| L | pass | 5.9 | 37.2 | 5.63 |
| HD | pass | 1.9 | 43.6 | 5.87 |

**Reading.**
1. **0 of 144.** Every flight falls (no-fall 0 of 144), at every size, in both directions and in every practice variant, including the half-rise variants (rise 25 to 33 mm, 12 flights, all fell).
2. **Up: the swing foot cannot clear the riser.** The pass-8 swing lift is 27.8 to 52.0 mm against risers of 50.8 to 66.1 mm. 71 of 72 up flights strike a riser (median first strike 1.0 to 2.0 s by size), 63 of 72 also touch the flight with a non-foot body, and the robot tips forward: end tilt is over 10 deg in 72 of 72 up runs.
3. **Down: the feet are commanded onto the start-floor height.** The foot targets have no terrain height, so the swing foot is commanded to the start-floor level while the treads fall away; the trunk stays level (end tilt under 10 deg in 71 of 72) but the feet lose support (no-fall 0 of 72), and 61 of 72 flights have an edge strike.
4. **Not the walk itself.** The control passes strict at all six sizes (end tilt 1.6 to 6.5 deg, clearance 37.2 to 63.3 mm), so the stair result is the stairs, not the short eight-step walk.
5. **Torque is not the limit yet.** The analytic knee torque for stair ascent in BODY_AUDIT passes at every size; this baseline fails earlier, on foot height and terrain blindness. Whether the AK45-10 and the ankle torque suffice with a stair-aware controller is not answered here.

## 6. Jade's calls for Craig's review

*Calls 1 and 3 were confirmed by Craig on the voice call at 5:31 PM PT, Dec 11 2026 (section 7). Calls 2, 4, 5 and 6 stay Jade's calls for Craig's review.*

1. **Stair scale: IRC x H / 1740, tread = sole + 20 mm** (section 2; **confirmed by Craig, 5:31 PM PT Dec 11**). Reason: the Froude factor already in use, a riser over leg ratio of 0.231 (person 0.213), and the sole longer than the scaled IRC tread.
2. **4 risers up and 4 down**, square nosing, solid blocks, 1.0 m wide. A longer flight needs a longer plan; 4 risers is 203 to 264 mm of rise, enough to expose the climb without a long run.
3. **Alternating gait, not step-to** (**confirmed by Craig, 5:31 PM PT Dec 11**), with the rule of section 3 (every tread loaded, sole wholly on one tread, both feet together on the landing). Step-to fails on the plain floor today.
4. **Strict rule mirrors pass 8** (no fall, 3.0 s stand, tilt 10 deg, clearance 20 mm) plus the tread-fit part.
5. **Held-out = 12 hashed variants, never run**; variants span rise 0.4 to 1.5 x, margin 8 to 45 mm, mu 0.4 to 1.0.
6. **Baseline controller = pass-8 picks unmodified**, so the result is what the controller of record does today.

## 7. Picks for Craig (both decided)

**Decided by Craig on the voice call at 5:31 PM PT, Dec 11 2026:** Pick 1 = scaled stairs (option 1); Pick 2 = yes, stair controller after RSU tuning lands (option 1). The options below are kept as the record of what was offered.

**1. What stairs must Unit-1 climb?** (the real design choice behind the geometry)
1. Scaled stairs (riser 50.8 to 66.1 mm by size), the target for all six sizes [recommended: 449 to 584 mm robots, and the only version that is in range for the legs].
2. Full-size residential stairs (196.85 mm riser) as the requirement: riser is 69 to 89 % of the leg, so the legs, hips and knee range would need a redesign; not feasible at any size today.
3. Scaled stairs now, and a full-size requirement only if a bigger frame is ever added.

**2. Start a stair-capable controller next?** (terrain-height foot targets, a riser-clearing swing, tread-centred strides, stance on the tread; to be tuned on the practice set only, then checked once on the held-out set) [1 = yes, after the parallel-ankle model lands; 2 = not yet, wait for slopes and walking speed].

## 8. What is left

- **A stair-capable controller** (pick 2: Craig said yes at 5:31 PM PT Dec 11, to start after the RSU ankle tuning on branch `rsu-ankle-tuning-2026-12-11` lands; not started yet). Nothing in the walker uses terrain height today; this is the whole gap in the baseline.
- **The one-shot held-out check** after a controller is frozen (`STAIR_HELDOUT_ONE_SHOT=1`).
- **Parallel-ankle model.** This baseline uses the pass-8 ankle (two hinges); the other job's `sim/mujoco/build_model.py` option changes the ankle's limits, mass and inertia, so the baseline should be rerun on it before any stair result is used for the RSU ankle decision.
- **Stair torque in the sim** (knee, ankle pitch and roll peak torque on the flight) once a flight completes; BODY_AUDIT's analytic numbers are the only torque numbers so far.
- **Step-to gait** (literal both feet on each tread) needs a controller that can march in place on the plain floor first.
- **Reproducibility:** the walk-mode model generation (stage-clearance envelope, full silicone body) is outside the repo; the harness takes `--models-dir`.
- **For the fabricator:** a physical stair at the scaled riser and tread of section 2 for the first bench test; no part picks, stock or ordering here.
- Not started, as instructed: uphill-slope work and 1.2 to 1.4 m/s walking work.

*Provenance:* picks file sha256 `89b45e689e425501f9d6135dc4bc94269179d416684eea7d72a2d9c24f5f0ea5`; results `sim/mujoco/results/stair_baseline_practice.json` (the picks hash, the held-out digest and the geometry table are inside it).
