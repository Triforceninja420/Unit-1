[... earlier output omitted: 1513 lines, 253076 characters dropped from the start ...]
- **Reasoning:** the two simple options each hide something. Counting every shortfall as a failure would fail the hand on a limit Craig has already accepted, and every run would be red for a known reason. Quietly passing it would break the "meet or exceed human numbers" rule by omission. Three classes keep the known gap visible with its ratio (finger speed 2.2 to 3.1 times slower than the human 1110 to 1394 deg/s, thumb IP 418 against 738 deg/s, `[derived]` in `docs/HANDS.md` section 8), and still catch a regression.
- **Needs Craig:** nothing; the classes follow his 10:19 PM PT decision. **For the fabricator:** nothing.

**3. Reserve (backup) bank chemistry (SYSTEMS_SPEC and ELECTRONICS had "chemistry TBD").**

- **Call:** the bank is the pod decision, unchanged: **one 10S string of 350 F EDLC supercapacitor cells** (Maxwell BCAP0350, 350 F, 2.7 V, 0.60 kg and 536 cm³ per cell, bare, as in `docs/RESERVE_BANK_ELECTRONICS.md`), **35 F and 27 V rated for the string**, with passive cell balancing. At the 25.2 V pack ceiling each cell sits at 2.52 V, 0.18 V under its rating, and the string stores about 11.1 kJ (0.5 x 35 F x 25.2² `[derived]`). Not a battery chemistry: no LFP, LTO or Li-ion cell in the bank.
- **Reasoning:** this is the conservative choice because it is the one already approved for the pod, it matches the drawn envelope (the 536 cm³ cap, 1:42 AM PT entry) and the fuse and charge-path design in `docs/RESERVE_BANK_ELECTRONICS.md`, and a supercapacitor has no thermal-runaway mode, which is what the bank has to stay safe about in a fall. Any other chemistry would reopen the pod, the fuse rating and the charger.
- **Stale text, for the owners (not edited here):** "bank chemistry TBD" still appears in `docs/ELECTRONICS.md`, `docs/SAFETY.md`, `docs/SIM_MASS.md`, `docs/POWER_DIST_FIT_OPTIONS.md` and `docs/SYSTEMS_SPEC.md` (around line 352). **Older bank figures still in those files:** `docs/ELECTRONICS.md` line 25 and `docs/POWER_DIST_FIT_OPTIONS.md` say a 375 cm³ bank, and `docs/POWER_DIST_FIT_OPTIONS.md` and `docs/SYSTEMS_SPEC.md` line 355 say one 7S string at 0.42 kg; the pod decision, with the 536 cm³ cap, is one 10S string. For scale, the 2 A charge limiter in `docs/RESERVE_BANK_ELECTRONICS.md` (U4) takes the 35 F string from empty to 18.3 V in about 320 s `[derived]` (35 F x 18.3 V / 2 A). None of this is edited here.
- **Needs Craig:** nothing. **For the fabricator:** the cell and board stay TBD until the electronics job names sourced parts; nothing to order.

**4. Failover timeouts (local assistant and cloud assistant, `docs/SYSTEMS_SPEC.md` section 6).**

- **Call:** the race runs **only in TRAVEL mode**. LOCAL mode never opens a cloud connection. In TRAVEL mode a request goes to the local endpoint and the cloud endpoint at the same time, and the **first complete answer wins**; the slower request is cancelled at once. Timeouts: **connect 2 s**, **first token 5 s**, **total 30 s** per request. No automatic cloud retry, and **at most one local retry** (after 1 s, only if the local connection failed, not if it timed out). The first answer wins only when it is complete; a partial stream is not an answer. If nothing complete has arrived at 30 s, the robot says it could not get an answer and logs the event.
- **Reasoning:** a cloud call that is retried automatically can cost money and expose more data every time it fails, so it gets none; the local model is free and private, so it may retry once. A 2 s connect and a 5 s first-token limit keep a conversation from sitting silent for more than a few seconds; 30 s is a plain upper bound for a spoken answer. Racing means a dead connection costs nothing, because the local answer is already running.
- **Never on this path:** an answer, from either side, cannot command motion; motion stays on the on-robot controller and its limits, so a slow or failed answer can never be a safety issue.
- **All the values are estimates** until they are tuned on the bench with the companion app and the real network; they are one config block, not an architecture. **The cloud provider is still open for Craig** (the earlier delegated item was withdrawn; nothing here names or prices one).
- **Stale text, for the owner:** the "Cloud provider, timeouts and cancellation of the slower request: TBD" sentence in `docs/SYSTEMS_SPEC.md` section 6 (line 157) can point to this entry. **Needs Craig:** only the provider, as before. **For the fabricator:** nothing.

## 2026-12-10 2:30 AM PT: head design (item 38) and arm / wrist fit (item 40) (Jade)

**Head design (item 38): `docs/HEAD_DESIGN.md`, `cad/head_shell.scad` (six sizes × shell / jaw / assembly render with `--hardwarnings`), `bom/head_design.py`.** The head shell is the sim's head box (0.11 H × 0.086 H, from the neck-tilt axis up), wall 2.0 mm × wall_k, two eye sockets, a camera brow slot, a harness bore, a jaw plate and the three STS3032 envelopes. The neck stops are unchanged (same box). Fill is 19–48 % of the inner volume; the eyes are tight across the width at S and HD-S (2.4 and 1.8 mm eye-to-wall).
- **Jade's calls for Craig's review:** eye diameter 0.35 × head width (13.5 mm at S, 17.5 at L and HD), centres ±0.21 × head width, height 0.62 of the box; horizontal gaze on the eye servos (vertical from the shared neck tilt); jaw hinged at the lower front (−0.2 d) with a slot around the neck link, not at the rear as the sim text says (a rear hinge puts the plate under the neck link); brow slot 12 × 8 mm is a GUESS (the camera drawing was not read); the head shell mass (33–90 g) is already in the sim head mass, so nothing is added to the BOM.
- **Needs Craig's OK:** the face style (the renders show a skull-faced head; this is the engineering envelope, the look is skin or cosmetic plate, conservative: build the envelope and decide the look later); eyes at S and HD-S stay at 0.35 w or the head widens (a joint-stop re-run).
- **For the fabricator:** Feetech horn patterns, eye shell, lens and LED parts, camera mount and 22-pin cable, neck link flange.

**Arm and wrist (item 40): `docs/ARM_WRIST.md`, `bom/arm_wrist.py`. Result: the forearm cannot hold its three servos at any size, so it is not drawn.** After the elbow tongue the joint-stop numbers require for 150° (setback 56.75–76.5 mm skin-on), the straight section left is 53.0–71.3 mm; three STS3032 in line need 89.5 mm (short by 18.2–36.5 mm; the link would have to grow 13–33 %). Two wrist servos alone (60.0 mm) miss at S and HD-S by 6.8 and 7.0 mm. With the knee-style tongue three servos fit at M and above and still miss at S (+11.0) and HD-S (+5.1). The servo cross-section is not the limit (it fits across every bar). No joint-stop number, servo or link length was changed.
- **Needs Craig's OK (conservative option first):** keep the 110 s link and the 150° elbow, leave the forearm undrawn, and likely lengthen the forearm 13–33 % (the only option that closes S and HD-S), or accept the knee-style elbow (about 134–137°) which closes M and above; moving the roll servo into the upper arm is unchecked because the upper arm is not drawn.
- **Stale:** `docs/SCALE.md` kept the 110 mm forearm without checking the elbow tongue; `cad/palm.scad` still says the wrist is not drawn.
- **For the fabricator:** nothing to order; the STS3032 horn and case drawings are needed for the screw bosses.

## 2026-12-10, about 2:30 AM PT — Geared ankle stage and dorsiflexion study; Craig's goal: the full Basic tier passes at every size (Jade)

Docs: `docs/GEARED_ANKLE_STUDY.md` (generated by `sim/mujoco/geared_ankle_study.py report` from the saved `sim/mujoco/geared_ankle_results/`), runner `sim/mujoco/tier_revalidation.py`, test `test/test_geared_ankle_study.py`. All numbers are **sim ESTIMATES** (MuJoCo 1 ms, existing controller and gait search, seeds 0-2). **No spec, joint stop, design file or walking-sim file was changed**: sizes, the 27.2 kg cap, AK45-10, 6S, the pod, the joint stops and the stock STS3250 ankle stay as approved.

**Craig's decision (2:04 AM PT): the FULL Basic tier must pass at every size (hard requirement), and the design should reach as much of Intermediate and Challenging as possible. The geared ankle stage and the dorsiflexion stop are to be adopted wherever they are needed to pass Basic, not only where they clearly help.** Recorded as the goal. The study's answer to it:

| Size | Basic failures, stock → geared (of 6; weight shift has no baseline) | Slow walk, geared, m/s (bar) | Failing movements with the stage | Stage clearly improves Basic? |
| :--- | :--- | :--- | :--- | :--- |
| S | 4 → 4 | 0.076 (0.483) | slow walk, turn, forward reach, arm swing | no |
| HD-S | 4 → 4 | 0.092 (0.501) | slow walk, turn, forward reach, arm swing | no |
| M | 4 → 4 | 0.141, only 3 of 6 runs complete (0.517) | slow walk, turn, forward reach, arm swing | no |
| HD-M | 3 → 3 | 0.056 (0.534) | slow walk, turn, forward reach | no |
| L | 3 → 3 | 0.056, 3 of 6 runs complete (0.550) | slow walk, turn, forward reach | no |
| HD | 3 → 3 | 0.034, 4 of 6 runs complete (0.550) | slow walk, turn, forward reach | no |

- **What it takes to pass all six Basic movements: not a stage ratio and not a stop angle.** The 2.5:1 stage (12.26 / 3.92 N·m ideal; 11.65 / 3.73 at η 0.95) turns no failing movement into a pass at any size. An actuator probe (ankle torque × 10 with the speed restored; hip roll × 3; hip pitch and knee × 3) leaves every faster gait falling at step 2 at every size, so the blocker is the walking gait and balance controller. Slow walk: the best completed gait is 0.03-0.15 m/s against bars of 0.48-0.55 m/s. Turn in place: the fastest 90° turn that did not fall is 1.32 s at HD-S, 2.2-2.8 s at the other sizes, none at HD, against 0.78-0.89 s. Forward reach: 0.04-0.05 m with a pelvis lean up to 35-45° (it falls beyond) against 0.11-0.14 m. **Arm swing at S, HD-S and M fails only because `sim/mujoco/basic_tier.py` swings at a fixed 0.9 Hz while the peak-velocity bar scales with size; at the Froude-scaled frequency it passes at all six sizes** (hardware is not the cause).
- **Costs of adopting the stage anyway:** +0.374 kg per leg, +0.748 kg per robot (ESTIMATE; far under the cap); ankle no-load speed 180 °/s against 450 °/s; ankle RMS ÷ rated in the slow walk 0.49-0.98 geared against 0.85-1.66 stock (the stock ankle runs over its rating; no ankle thermal model exists, TBD); the 99 mm envelope and the HD-size keep-out of the 2 AM entry.
- **Intermediate and Challenging with this configuration: NOT RUN.** The gate (Basic must pass) is not met at any size; the last committed run (stock ankle, `docs/SIM_STEP5.md`) passed 1 of 6 Intermediate movements (one-leg stance) at every size; Challenging has no run, its analytic running check needs a knee moment of 5.9-10.1 N·m against the 7.0 N·m AK45-10 peak (over at 5 of 6 sizes).
- **Next limiting factor (per size):** S, HD-S, M: the gait and balance controller for slow walk, turn and reach, then the arm-swing test definition; HD-M, L, HD: the same three. HD also fails every 45°-per-step turn timing.
- **Dorsiflexion (sensitivity only; stop stays 20°):** the full 135° squat needs 51.5-53° of dorsiflexion with the hip stop as built (about 43-46° with a 120° hip stop, 22-24° with a free hip), a 90° squat 31.5-32.5°, the bend to the hip stop 5.0-9.5°. The drawn ankle can reach only 24.0-27.5° (safe stops 20.0-23.1°, 2 AM entry), so **the CAD cannot allow a 90° squat or the full squat at any size**; the deepest balanced squat is 60-65° of knee flexion at 20° and 70-80° at the mechanical maximum. The bend needs less than the 20° already built. No stop from 20° to 60° makes the tier squat, rise or bend pass at any size: the squat bar (154-157° of knee flexion) is above the 135° knee stop and the bend bar (120° of hip flexion) above the 91-102.5° hip stop, so those two cannot pass whatever the ankle does.
- **Gate wording for `sim/mujoco/tier_revalidation.py`:** Basic passes when quiet standing, slow walk, turn in place, forward reach and arm swing pass (weight shift: no baseline, not counted) and the swing-end knee speed bar (770/742/718/695/675/675 °/s) is met; Intermediate must pass all six movements (no verdict is not a pass) before Challenging runs. Stricter than `challenging_tier.gate_open()`. Run on the geared models at S, HD-S and M: Basic fails, Intermediate and Challenging NOT RUN (no numbers written).

**Jade's calls for Craig's review:** (1) the stage is judged as the ideal η 1.0 model the brief gave, η 0.95 as sensitivity; (2) a stage "clearly improves" Basic if all six runs complete at 1.25 × the stock speed or fewer Basic checks fail: none does, so the study does not adopt it on its own; (3) the gait search is re-run per model; (4) the gate wording above; (5) the arm-swing frequency should scale with size (the test change is Craig's to approve; it is not made in `sim/mujoco/basic_tier.py`); (6) the extra static-geometry and held-pose analyses in section 5 stand in for tier tests that cannot isolate the stop.

**Needs Craig's OK (conservative option taken: nothing changed):** (a) the goal cannot be met by the stage or the stop; it needs a new walking controller and gait (a faster gait with lateral and sagittal balance, a one- or two-step 90° turn, a reach that moves the pelvis back as the trunk leans), a job for the walking-sim work. Whether to adopt the 2.5:1 stage anyway for its lower ankle duty (+0.748 kg, 99 mm envelope) is his call. (b) Any ankle stop above 20°: a 90° squat would need 31.5-32.5° (above the CAD's 24.0-27.5°; needs the fork medial arm or plug zone relieved), the full squat 51.5-53° (the hip stop would have to move as well). (c) The arm-swing test change and the gate wording.

**For the fabricator (not Craig's items):** nothing to order or build from this study; if the stage is adopted its parts stay TBD (`docs/ANKLE_STAGE.md`) and the CAD and BOM jobs own the envelope change.

## 2026-12-10, about 2:35 AM PT — Ankle addendum to the 2 AM entry: arm relief builds in more dorsiflexion; stage space reserved at all six sizes (Craig's 2:04 AM PT goal; Jade)

On main in `b663099`. **No stop was moved; the direct drive is still the default.** This supersedes the numbers of my 2 AM entry above where they differ (that entry's per-size limits were measured on the arm as first drawn).

| # | Craig's item | Result |
| :--- | :--- | :--- |
| 1 | Push the mechanical maximum dorsiflexion as far as the geometry allows, per size | The fork's medial arm is **relieved** (`dorsi_relief_deg = 45`, built in): it no longer meets P's plug keep-out (an ESTIMATE). **Mechanical maximum as built (stop at 20°, crossbar at its drawn height): S 33.0°, HD-S 32.0°, M 31.0°, HD-M 30.5°, L 29.5°, HD 29.5°** (was 27.5 / 25.0 / 27.0 / 24.5 / 26.5 / 24.0). Contact stop that keeps the crushed-bumper rigid stop clear: 28.6 / 27.6 / 26.6 / 26.1 / 25.1 / 25.1°. With the crossbar raised, **nothing touches up to 69.5°** (end of the scan) at any size, roll 0 / −35° / +15°. What has to follow a stop beyond the as-built limit: P plate top +3.3 mm (30°) to +7.3 mm (45°); crossbar +0 (≤ 28–31°) to +9.6 mm at S / +12.9 mm at L and HD (45°); toe spring reaches the 72 N design force at about 39° (worst case), so a stop above ~39° needs the spring re-specified or moved to the thigh. Relief costs −0.19 to −0.23 g per ankle. |
| 2 | Reserve the 2.5:1 stage space at all six sizes, or report exact numbers where it cannot fit | `stage_mode="keepout"` now works at all six sizes (default `"off"`). It fits at none without changes, worst at the small sizes: envelope 99 mm wide against a 61.2 / 63.0 / 64.8 / 66.6 / 68.4 / 68.4 mm foot; dips below the sole **4.1 / 3.5 / 2.8 / 2.1 / 1.4 / 1.4 mm** (S / HD-S / M / HD-M / L / HD); P box 2.2–2.3 mm above the crossbar underside; overlaps the forefoot block and toe sweep by 28.3 / 33.5 / 41.5 / 41.5 / 51.3 / 45.7 cm³; heel base clear. +374 g per ankle at every size (+748 g per robot, ESTIMATE), swing inertia about the knee ×2.50 / 2.34 / 2.37 / 2.21 / 2.26 / 2.15. |

**Jade's calls for Craig's review:** (1) The relief cuts the swept keep-out plus 1.0 mm; if the real plug is smaller the arm can be relieved less. (2) "As built" keeps the crossbar low so no shank or layout number moves; raising `dorsi_deg` in the CAD raises the crossbar and the plate pocket with it. (3) The 45° relief is a round number above squat range, not a sim result: the tier job's minimum angle still sets the stop.

**Needs Craig's OK:** nothing new.

**For the fabricator (not Craig's items):** nothing new.

## 2026-12-10, about 2:40 AM PT — Toe tendon spring on the thigh, S included; heel base ruled out (Jade; Craig's decisions 1:46 AM and 2:01 AM PT)

Study: `docs/TOE_TENDON_REDESIGN.md` section 12 (thigh mount) and section 9 item 1; numbers `sim/toe_thigh_mount.py`; MuJoCo rows `sim/toe_tendon_results.json` (`THIGH_*`); parts `cad/toe_tendon_spring.scad`. All numbers are ESTIMATES; CAD numbers are measured from the rendered CAD at d336a20.

**Craig's decisions:**
- 1:46 AM PT: if the 81 mm spring does not fit the heel base at every size, move the spring home to the thigh; the line crosses the knee on the knee axis. This **replaces the 1:27 AM PT heel-base pick** (option (iii)).
- 1:55 AM PT: the knee flexion limit stays 135° (hard stop 140°); the line does not restrict it.
- 2:01 AM PT: **S gets a toe spring on the thigh too**, sized for S, with a rate that scales with S's mass and geometry. Generic spring specs only (rate, free length, OD, wire); the part pick is the fabricator's.

**Heel base ruled out (Jade's call, needs Craig's OK):** the pocket needs 111.0 mm × Ø10.8 (81 mm spring plus the 30 mm tensioner), against a heel-base fore-aft of 44.60 / 44.60 / 48.18 / 47.80 / 54.77 / 50.87 mm at S / HD-S / M / HD-M / L / HD, short by 66.40 / 66.40 / 62.82 / 63.20 / 56.23 / 60.13 mm. A line routed inside the heel base reacts on the foot with a **moment arm of 0.0 mm**, so the ankle RMS stays at the base 0.90 / 1.06 / 1.08 / 1.32 / 1.38 / 1.49 N·m (above the 1.05 bar from HD-S to HD). The heel-base edits were discarded, never pushed.

**Layout (Jade's calls for Craig's review):**
- Spring on the **medial** face of the thigh, axis on the medial plane 4.0 mm outboard of the knee yoke's medial face; line straight down that plane to an **eyelet post on the knee axis** on cheek A's medial face; then in free space down the medial side of the shank to the medial ankle idler (unchanged; r_a 12.0 mm). Outside the knee: no hollow tube, no change to the knee tube or its wiring. The lateral alternative would cross 77–96 mm sideways below the knee.
- **Rate per size:** the largest in 0.1 N/mm steps, capped at 3, that leaves 4.6 N at the 50° plantar stop: **2.5 N/mm at S** (3 N/mm slackened the S line at 48.4°, inside the stop; 2.5 gives 61.4° and 5.96 N left), 3.0 at the others.
- **Springs that fit the stack** (hip end to cheek A's swept circle, less 5 mm at the hip, 4 mm anchor, 4 mm at the knee): stack 68.5 / 76.0 / 83.5 / 90.7 / 98.5 / 97.1 mm; Ø1.4 mm wire, mean coil Ø 11.0 / 8.5 / 7.75 / 7.5 / 7.0 / 7.25 mm, 11.4 / 20.7 / 27.3 / 30.1 / 37.0 / 33.3 active coils, OD 12.4 / 9.9 / 9.15 / 8.9 / 8.4 / 8.65 mm, longest 66.4 / 73.8 / 81.2 / 87.3 / 95.6 / 92.4 mm (spare 2.1–4.8 mm), 34–39 % of UTS at 67–90 N. The 81 mm shank example does not fit at HD-S, M or HD-M.
- **Preload adjuster** moved into the free span of the line: a Ø4 × 30 mm turnbuckle or line clamp (TBD), 1.15 mm from the yoke face at S and 2.0 mm from the fork arm; the 30 mm tensioner block no longer exists (superseded in the CAD file). The drawn shank has no room: the yoke already runs 14.9 / 15.9 / 1.8 / 3.8 mm past the ankle's interface plane at S / HD-S / M / HD-M.
- **Ankle pitch continuous RMS** (MuJoCo, same models): before 0.90 / 1.06 / 1.08 / 1.32 / 1.38 / 1.49 → **0.53 / 0.66 / 0.69 / 0.86 / 0.90 / 0.98 N·m**, all under 1.05; still under it at ±2 mm of eyelet offset (HD 1.00 at +2 mm). Nothing falls. Slack points 61.4 / 59.1 / 57.4 / 70.2 / 68.1 / 75.2°.
- **Knee effect:** the line through the axis gives no knee torque and no length change; with an eyelet offset r_k (expected −0.5…+1.5 mm, bound ±2 mm) the knee torque is T × r_k = 0.041–0.054 N·m per mm (±2 mm: 0.08–0.11 N·m, extending when in front), the line lengthens r_k × knee angle (+4.9 mm and +12–15 N at +2 mm, 140°; it never goes slack), AK45 sustained RMS changes by 4–5 % (lower in front, higher behind), the firmware thermal model's one-leg winding rise (about 41.7 K) by 2.3–3.2 K. The shank line stays at least 4.7 mm from the thigh spring over 0–140° and first touches it at 155–165°.
- Mass +21–26 g per leg (+43–52 g per robot), CoM −0.5 to −0.6 mm, +1.1–2.1 % shank-plus-foot inertia about the knee. Bench tests TT8 (eyelet friction) and TT9 (knee sweep) added.

**Needs Craig's OK (conservative option taken: built as drawn, flagged):**
1. **S legs 4.0 mm apart at the thigh spring** at the S hip width (85.8 mm; the knee blocks alone leave 25.4 mm, the ankle idlers 12.7 mm); the other sizes keep 12.3 / 19.9 / 25.7 / 33.3 / 32.3 mm. The S thighs have no abduction room. The alternative (a lateral spring at S with a 77 mm sideways crossing below the knee) is not drawn.
2. **Preload adjuster as a bought turnbuckle or line clamp** instead of the 30 mm printed tensioner block.
3. **Eyelet friction is not in the sim.** At μ 0.2 (ESTIMATE) the line loses or gains about 10.6–11.7 % of its tension at the stance knee; the margin before the 1.05 bar is 106 / 72 / 68 / 30 / 25 / 10 % of the spring moment, so HD has the least. Bench TT8 first; if friction is over 8 %, a pulley at the HD eyelet (3 mm radius, 0.16 N·m extending knee torque).

**For other jobs:** knee job: a boss and M3 stud on cheek A's medial face on the axis, a femur medial-face anchor face for 2 × M3, and the hip-end clearance (the hip block's end is not drawn; 5 mm assumed). Pelvis job: the S thigh-spring gap. Mass job: `bom/mass_gaps.py` still reads the shank-layout mass (49.0 g per robot) and `tools/print_manifest.py` still lists the tensioner and slider. BOM row text still names the tensioner; the tendon line price stays TBD.

**For the fabricator (not Craig's items):** the generic spring specs (rate, free length, OD, wire) and the hook stress and fatigue check; the adjuster part; the line's minimum bend radius over a 1.0 mm bell mouth; the 2.0 mm bore in the rear roll stub (ankle job); crimp sleeves.

## 2026-12-10 2:50 AM PT: second series contactor against the pod, the S pod position, SPEC_SHEET rows (Jade)

Steering from the BOM/mass job (`docs/MASS_GAPS.md`): the second series contactor deepens the pods by 10–16 mm. Study in `docs/CONTACTOR_FIT.md` (`bom/contactor_study.py`), ESTIMATES, no part chosen.

**Jade's calls for Craig's review:**
- **The second contactor stays in the pod** beside the GV200, on the pack side of the bank tap (option b of four: pelvis bay, deepen the torso, a smaller class, the torso interior). Reason: the kill path, the MEGA fuse, both contactors and the pod sensor stay in one enclosure with short runs; the pelvis would need a bay 72.7 / 62.9 / 55.0 mm taller at S / HD-S / M, and the torso interior would take the positive 1/0 AWG out of the pod and back (69–138 g).
- **The torso follows the pod:** torso depth = pod depth with the 327 cm³ contactor, rounded up to 0.1 mm: **S 116.0 mm, HD-S 87.5 mm, M 93.3 mm** (HD-M, L, HD unchanged). Shell and skin against 70 s: **S +97 g, HD-S +44 g, M +31 g** (ESTIMATES ±30 %). HD-S now passes the 100 % gross rule with the dev-kit SBC (90 %), and S is at 71–74 % of its inner volume, inside the 75 % packing rule. `cad/torso_shell.scad`, `bom/torso_shell.py`, `docs/TORSO_SHELL.md` and `test/test_torso_shell.py` are updated; the six sizes render with `--hardwarnings`.
- **One pod position (replaces my 1:50 AM PT symmetric growth):** the pod's front face is the pelvis-bay back wall at every size, the torso grows **forward** from a fixed back face, so the torso job no longer moves the pod. S CoM with the contactor in the pod: **−1.2 mm** from the ankle axis (high mass 15.08 kg, ESTIMATE; −3.9 under the symmetric convention, which is withdrawn). The added shell and skin move it 0.16 mm forward.
- **Dock `POD_X` is counted from the ankle axis now.** The old table counted from the hip axis and called it the ankle axis; the sim stance puts the ankle 15 s behind the hip. New values, ankle axis to the pod rear face: S 138.0, HD-S 112.0, M 118.3, HD-M 97.1, L 97.8, HD 98.8 mm (were 137.0 / 114.8 / 122.7 / 105.4 / 107.2 / 108.2), with the contactor in the pod. `cad/dock.scad`, `bom/dock_study.py`, `test/test_dock.py` and `docs/CHARGING_DOCK.md` carry them; the hip-extension clearance (S 16.9, HD-S 14.6 minimum, M 19.0, HD-M 18.0, L 21.1, HD 15.1 mm skin-on) does not change.
- **`docs/SPEC_SHEET.md`:** the Power row now describes the 6S system (packs per size, second series contactor, 91.6 A bound, 50/60 A and 1,200 W limits), the Stance row the sim stance (25.0 / 20.0 / 20.0 / 16.0 / 15.5 / 14.5°), and the two Knee sim rows the AK45-10 holds (`docs/AK45_KNEE_BLOCK.md` section B) and the MuJoCo quiet-standing knee peaks (`sim/mujoco/standing_check.md`). The Dock and Open rows are brought current in the same edit.

**Needs Craig's OK (conservative option first):**
- The torso depth: conservative is the torso following the pod (S 116.0 mm is 46 mm over 70 mm where he said about 30 mm at 1:40 AM PT). Alternatives: keep 100.1 mm at S and let the pod stand 15.9 mm deeper than the torso, or put the contactor in the torso (S torso 102.1 mm, CoM +2.1 mm, safety device away from the pack).
- The S CoM at −1.2 mm (12.4 mm in front of the heel). Ahead of the axis needs the torso-interior option or a pod CAD that nests the pod 7.5 mm into the torso; neither is applied.

**For the BOM / mass / sim jobs:** S torso shell and skin +97 g (not +63 g), HD-S +44 g, M +31 g are in no total; `bom/mass_gaps.py` `TORSO_D["S"]` is still 100.1 and its S CoM should use the pod-does-not-move case; `FRX_TORSO` (27 g) and the S skin (478 g) in `bom/build_bom.py` are the 100.1 mm figures; `sim/mujoco/build_model.py` `torso_d`, `sim/variants.py` `torso()` and `power_dist_study.pod()` use 70 s; `docs/print_manifest.json` pins `dock.scad` and `torso_shell.scad`, which changed.

**For the fabricator:** which normally-open DC contactor meets 125 A continuous and DC break at 17–25 V, its real box, mass and coil current (a part of about 115 cm³ would cut the S torso to 105.7 mm); whether the aux-contact wiring and the 1/0 AWG lugs fit in the pod; the pod CAD. Nothing to order.

## 2026-12-10, about 2:50 AM PT — Open-flag sweep: stale text fixed, `docs/OPEN_FLAGS.md` written (Jade)

Craig was away (back about 3:30 AM PT) and asked for a flag list with every flag fixed that does not need him. `docs/OPEN_FLAGS.md` sorts every open flag found into A (fixed here), B (owned by a running job), C (for the fabricator) and D (needs Craig). No approved spec changed (sizes, 27.2 kg cap, AK45-10, 6S packs, the rear pod, the joint-stop decisions, the stock STS3250 ankle, the 135° knee).

**Jade's calls for Craig's review (applied, each a documentation fix with a clear source of truth):**
1. Current-state docs that still described the 4S pack and the XH540 knees now say 6S and AK45-10 (README Power and Joints rows and size-table note, DESIGN, FAB_GUIDE, BUILDERS_GUIDE incl. gate 2 at 18.0–25.2 V; 6936d32). Old text is struck through or kept as history.
2. Reserve bank text: one 10S string of Maxwell BCAP0350 (35 F, 27 V, 0.60 kg, 536 cm³ before mounting) in SAFETY and POWER_DIST_FIT_OPTIONS (65d2f19), per `docs/POWER_6S.md` section 7 and the 2:20 AM PT entry item 3. The SYSTEMS_SPEC mass-block row is generated by `bom/mass_budget.py` and was restored (184e977); its text is for the BOM / mass job (OPEN_FLAGS B14).
3. SYSTEMS_SPEC section 6 points to the failover-timeouts entry; the cloud provider stays Craig's (65d2f19). B5 equipment names the fitted XM540-W270-T and STS3250 (65d2f19).
4. **Arm-swing test (`sim/mujoco/basic_tier.py`):** the default frequency is now Froude-scaled, 0.9 Hz × sqrt(1740 / H) (S 1.77 Hz), because `sim/mujoco/basic_report.py` already scales the bar by sqrt(1740 / H); at the fixed 0.9 Hz S, HD-S and M failed by test definition, and at the scaled frequency all six sizes pass (`docs/GEARED_ANKLE_STUDY.md` 4c). `freq=0.9` reproduces the old test. The saved Basic verdicts still hold the fixed-frequency run until the sim job re-runs them (8e18b04).
5. **Gate wording** (`sim/mujoco/tier_revalidation.py`, `docs/GEARED_ANKLE_STUDY.md` section 9) accepted as written: Basic passes only when quiet standing, slow walk, turn in place, forward reach and arm swing all pass and the swing-end speed bar is met; weight shift (no baseline) and stairs (no geometry) are not counted. It is stricter than the old Challenging gate, so it is the conservative choice.
6. Closed needs-OKs: KNEE_ROM_155_STUDY section 5 (Craig kept 135°); SKIN_SURFACE_MODEL torso and pod cap (closed by SAFETY 6.6 / FR-1); POWER_DIST_FIT_OPTIONS options table (option A, Craig 11:56 PM PT) (8e18b04, 65d2f19).

**Needs Craig (D in OPEN_FLAGS, conservative pick in brackets):** cloud provider [LOCAL only until named]; companion app [defer]; ankle dorsiflexion above 20° [hold 20°]; forearm and elbow fit [lengthen the forearm 13–33 %, keep 150°]; head face style and S / HD-S eyes [build the envelope, keep 0.35 w]. The ankle per size (stock or 2.5:1) was decided by Craig at 2:36 AM PT (whichever works best with the new walking controller) and is B1. The joint-stop questions 1–3 were decided at 12:15 AM PT and are being applied (B3).

**Noted for the parent, not a repo file:** `/workspace/unit1_common_rules.md` still lists the stage-1 springs as 1.25 / 0.85 / 1.25 / 1.25 / 1.25 / 1.25 N·m; the repo's current values are S 0.95, HD-S 0.95, M / HD-M / L / HD 1.15 N·m (Craig 12:47 AM PT).

**For the fabricator:** nothing new; OPEN_FLAGS table C collects the existing fabricator items.

## 2026-12-10, 12:15 AM PT — Craig's joint-stop decisions (answers to the five design questions of the 2026-12-09 11:28 PM PT joint-stops entry)

Applied in `sim/joint_stops.py`, `cad/pelvis_bay.scad`, `cad/joint_stops.scad`, `docs/joint_stops_<size>.json`, `docs/JOINT_STOPS.md` section 2a (per-size table) and new `firmware/include/joint_limits.h`. The same pass redid the hip-pitch, hip-roll and hip-yaw clearances against the applied AK45-10 knee block (`cad/ak45_knee_lib.scad`). These replace "needs Craig's OK" rows 1–5 of the 2026-12-09 entry.

### Craig's decisions (2026-12-10)

| # | Question | Craig's decision | As applied (S / HD-S / M / HD-M / L / HD) |
| :--- | :--- | :--- | :--- |
| 1 | Hanging arm overlaps the bay side by 2.2–3.3 mm | Move the shoulder pivot outward | Pivots 116.29 / 125.10 / 133.64 / 142.45 / 151.26 / 151.26 mm apart → **134.76 / 153.58 / 152.21 / 171.03 / 169.84 / 179.84 mm** (+9.23 / +14.24 / +9.28 / +14.29 / +9.29 / +14.29 mm per side); hanging-arm bare gap 7.0 mm (3 mm skin) or 11.0 mm (5 mm skin) |
| 2 | Hip flexion 91–102.5° against 120° | Chamfer or relieve the pelvis bay's front-bottom edge | Relief that fits the contents: hip flexion soft **103 / 96 / 101 / 92.5 / 98 / 91°** (was 102.5 / 95.5 / 98.5 / 92 / 95 / 91). 120° needs a bigger relief through the contents (open item below) |
| 3 | Head meets the bay at S, HD-S, M (0–21° of nodding) | Raise the neck | Neck rise **42.0 / 9.5 / 17.0 / 1.5 / 1.0 / 3.0 mm** with the 4S bay heights now in `cad/pelvis_bay.scad` (recomputed from that file; 6S preview S 0.0 / HD-S 9.5 / M 0.0 / HD-M 14.5 / L 3.5 / HD 6.5 mm); neck flexion and extension 45 / 45° at every size (HD-M, L, HD were 41.5 / 43 / 38.5°); standing height **491.0 / 492.5 / 533.0 / 551.5 / 585.0 / 587.0 mm** (H 449 / 483 / 516 / 550 / 584 / 584) |
| 4 | Elbow: 150° with a long forearm tongue, or about 133–137° with a setback | Keep 150° with the long forearm tongue | Confirmed; soft 150°, setbacks in `docs/JOINT_STOPS.md` section 3.2 |
| 5 | May the skin compress up to half its thickness at a soft limit? | Yes, up to half | Confirmed; the skin-on rule of the tables |

The bay in questions 2 and 3 is the same part: the pelvis electronics bay (`cad/pelvis_bay.scad`), which stands on the hip plane and at S, HD-S and M rises above the shoulder line. The 12:15 AM question called both the "pelvis bay"; that label was right.

### Jade's calls for Craig's review

- Shoulder: 1.0 mm of air between the two skins with the arm hanging straight down (bare gap = 2 × skin + 1.0 mm). The torso shell keeps its 0.259 H width; only the shoulder pivots move.
- Hip relief: the bay's +Y end is its front (the file gave none; +Y has the larger content gaps). The 5 mm under the contents (strap plate and floor bosses, not drawn) counts as content. The relief's inner face keeps the wall plus 0.5 mm to every content box. Per size, the face angle with the most flexion: S 1.00 × 0.58 mm (30°), HD-S 4.32 × 0.76 (10°), M 7.31 × 2.66 (20°), HD-M 7.20 × 1.27 (10°), L 10.46 × 7.32 (35°), HD none (no relief that fits gains anything). The two front floor bosses move back behind the relief: M 6.1 mm, L 9.0 mm; S and HD are unchanged, and HD-S and HD-M are not drawn in `cad/pelvis_bay.scad` yet.
- Neck: the smallest rise in 0.5 mm steps that reaches the 45° flexion and extension targets. The head keeps its size, so the standing height grows by the rise.
- AK45-10 knee block as a hip obstacle: the yoke bridge is taken as a full circle (conservative), the knee-assist anchor envelope is kept, and the hip-yaw axis is on the femur bar centre (ESTIMATE). Results:
  - The block does not bind in hip pitch.
  - Hip extension now meets nothing up to 80°, since the XH540 is gone.
  - Hip adduction against the other straight leg is tighter, at 9 / 9.75 / 12.5 / 13 / 15.5 / 14.5° skin-on (was 16.5–23°). It is a firmware coupled limit (`COUPLED_HIP_ADD_OTHER_LEG_DEG`).
  - The knees keep 7.8 / 13.8 / 20.5 / 26.4 / 33.3 / 32.8 mm with both hips at the worst yaw hard stop.
- `firmware/include/joint_limits.h` is a new generated header that is not included anywhere yet. `config.h` belongs to the firmware job, which is editing it now.

### Needs Craig's OK (design only; the conservative option is applied)

1. **Hip flexion to 120°.** The reliefs that reach 120° would cut into the bay contents:
   - S 24.6 × 35.1 mm: pack by 9.0 mm, TinyBMS 17.8, converter decks 19.0.
   - HD-S 39.4 × 39.4: TinyBMS 23.5, decks 22.7.
   - M 32.7 × 22.9: pack 7.8, TinyBMS 14.0, decks 11.9.
   - HD-M 50.9 × 29.4: pack 21.2, TinyBMS 19.7.
   - L 41.2 × 28.8: pack 17.6, TinyBMS 15.9.
   - HD 56.5 × 32.6: pack 22.6, TinyBMS 21.1.

   The choice is to move those contents back or up, or to accept 91–103°. Applied: the contents stay where they are.
2. **S standing height 491.0 mm with the current 4S bay.** The S bay (the Rapid pack on end) stands 46.3 mm above the shoulder line, so S needs a 42.0 mm neck rise and ends up taller than HD-S's 483 mm nominal. The rise is computed from `cad/pelvis_bay.scad`. Once that file takes the 6S core sets (S and M packs in the rear pod, Craig 12:36 AM PT), the preview is S 0.0 / HD-S 9.5 / M 0.0 / HD-M 14.5 / L 3.5 / HD 6.5 mm. HD-M, L and HD then grow, because their 6S2P core set is 145 mm tall. Applied: the rule as decided.
3. **Height labels.** H stays the scaling base everywhere, and the standing height is H + rise. The options are to rename the sizes by standing height or keep H as the label. Applied: H unchanged.

### Follow-ups for other jobs (not edited here because they are in flight)

- **`sim/mujoco/build_model.py`:**
  - ROM per size from `docs/joint_stops_<size>.json`: done by sim step 5 (`5d5dcba`).
  - `sh_w` set to the moved-out spacing.
  - `neck_z` raised by the rise, with the head unchanged.
  - The left `shoulder_yaw` range was mirrored ([−90, +70] instead of [−70, +90]). Sim step 5 (`5d5dcba`) fixed it.
- **`firmware/include/config.h`:** `firmware/include/joint_limits.h` (driver layer, `b759d9a`) now carries the new number tables, updated in place by `sim/joint_stops.py --firmware`. Still open: include it where the servo loop runs, then enforce the soft limits, the approach cap and the hip-adduction coupled limit.
- **`cad/pelvis_bay.scad`:** HD-S and HD-M rows (the `HIP_RELIEF` table already has them), and the 6S core-set heights and contents (rear-pod packs at S and M). After that, run `python sim/joint_stops.py --design` (relief), then `--write` for each size, then `--doc --scad --firmware`.

### For the fabricator (not Craig's items)

- Move the pack strap-plate holes to match the moved front floor bosses (M, L). The strap plate is not drawn.
- The neck spacer and the longer shoulder mounts: mass and parts are TBD (the neck and the shoulder-to-torso interface are not drawn).

**Update (about 1:30 AM PT, joint stops follow-up).**
- **Stop-load inertias.** `docs/SIM_MASS.md` noted that the run-away inertia table was low by the AK45-10 knee block and the drawn ankles. `sim/joint_stops.py` builds the MuJoCo model with `sim/mujoco/build_model.py`'s default mass model, which places both from `sim/sim_mass.py`. Each JSON now records this in `inertia_source`. Re-running `--write --doc` moved the stored inertias by −1.9 % to +1.0 %, so the stored tables already carried that mass. Against the old XH540-era mass model (`--no-ak45-mass`), the hip-pitch subtree inertia is 13–22 % higher. The mid mass case is kept, as before.
- **Ankle stops.** They belong to the ankle CAD job and are only referenced: `docs/ANKLE_JOINT.md` section 3 gives bumper contact at 20° up / 50° down and 35° inversion / 15° eversion, and firmware soft limits of 18 / 48° and 33 / 13°.
- **Knee springs** (Craig 12:47 AM PT: S and HD-S 0.95, others 1.15 N·m). These are assist torques and do not change the stop geometry or clearances here. The knee stops stay with the AK45-10 knee job.

## 2026-12-10, 1:55 AM PT — Craig's decision: knee flexion limit stays at 135°, no partial extension toward 142–147°

Craig decided at 1:55 AM PT, based on `docs/KNEE_ROM_155_STUDY.md` (verdict: no to 155°; the calf and foot meet the back of the thigh at 142.25–147.75° with skin), to **keep the knee flexion limit at 135°**. There is no partial extension toward 142–147°. This answers the study's needs-Craig item "say whether a partial extension toward 142° is worth a stop-face change": it is not.

- **Unchanged:** the knee firmware soft limit stays **135°** and the knee hard stop stays **140°** (the AK45-10 knee block as drawn, `cad/ak45_knee.scad`). No stop-face change.
- **Joint stops:** the joint-stops study does not set knee stops (they belong to the AK45-10 knee job) and does not use them as a limit, so no joint-stops number changes. The AK45-10 knee block stays an obstacle in the hip-pitch, hip-roll (other leg) and hip-yaw checks as before.

## 2026-12-10 3:55 AM PT: S legs at the thigh spring, toe mass, print manifest, knee mounts, yoke past the ankle plane (Jade; steering from the toe-spring job)

**Jade's calls for Craig's review:**
1. **S thigh spring: the skins collided; fixed with a 2.75 mm eyelet post at S.** At the S hip width the two legs were 4.0 mm apart at the medial thigh spring (bare). With 3 mm Standard skin on each facing surface the skin-on gap was 4.0 − 6.0 = **−2.0 mm** at rest (1.0 mm even with the skins compressed to half): real interference. The repo's bare clearance rule is 0.5 mm, so 6.5 mm of bare gap is needed. The S eyelet post goes from 4.0 to **2.75 mm** off cheek A's face (`POST_SIZE` in `sim/toe_thigh_mount.py`, `variant` in `cad/toe_tendon_spring.scad`): each spring axis moves 1.25 mm toward the leg centre, gap **6.5 mm, skin-on 0.5 mm**. Every other size already clears (HD-S 2.3 mm skin-on, M 13.9, HD-M 15.7, L 27.3, HD 22.3). Costs at S: line to cheek A 3.6 → 2.35 mm, spring pocket to femur face 3.5 → 2.25 mm, adjuster to yoke 1.15 → 0.82 mm, line drift +1.15 → −0.10 mm, anchor arm 10.2 → 8.95 mm; the spring, rate and sim inputs are unchanged. The toe test thresholds for S are 2.0 mm pocket-to-bar and 0.5 mm adjuster-to-yoke (S only; the others keep 2.5 / 1.0). Alternatives not chosen: a lateral spring (77-96 mm sideways line), a wider S hip (pelvis job), a Light 2 mm skin patch (a skin-class exception). **Unverified:** the 0.82 mm adjuster clearance is an envelope (Ø4 × 30 mm, part TBD); the skin bulge over the pocket (the skin job should follow it).
2. **Toe-tendon mass** in `bom/mass_gaps.py` is now the thigh mount's (42.5 / 45.8 / 48.6 / 49.3 / 52.0 / 50.4 g per robot at S / HD-S / M / HD-M / L / HD; was 49.0 everywhere, the superseded shank layout). `docs/MASS_GAPS.md` regenerated: complete S high end 15.07 kg (was 15.08), HD-S 15.98, M 16.26, HD-M 17.89, L 17.40, HD 18.68. `docs/BOM.md` `FRX_TOE` (15.8 g, upper bound) is not changed.
3. **Print manifest** re-pointed: the superseded tensioner and slider are gone, the eyelet post and the thigh anchor are in (per size: post 2.75 mm at S, anchor arm 8.95 / 8.48 / 9.78 / 7.85 / 9.36 / 7.54 mm), `docs/print_manifest.json` and `docs/PRINT_MANIFEST.md` regenerated (`--stale`: none). New test `test_bom_resin_covers_the_drawn_parts`: the BOM resin (1.634 / 2.036 / 2.546 / 3.277 / 2.298 / 2.920 L at S / M / L / HD / HD-S / HD-M) is at or above the drawn parts (1.572 / 1.822 / 2.118 / 2.583 / 2.035 / 2.386 L); the BOM job had already reconciled it, so the BOM resin item needs no BOM change.
4. **Knee CAD for the spring** (`cad/ak45_knee_lib.scad`, all six sizes render clean; `test/test_knee_cheek_cap.py`): a Ø12 × 1.0 mm flush pocket on cheek A's medial face on the axis for a stud cap (`part="cap"`, Ø3 M3 stud 2.5 mm proud: the eyelet post's tap hole is 2.0 mm deep), and two Ø2.5 pilot holes for the thigh anchor's 2 × M3 in the femur bar's medial wall, 20 mm from the hip end, z = ±4.5 mm. Flush on purpose: a raised boss would add to the post length and bring back the S skin collision. Cap, stud and the anchor screw fit are for the fabricator (unpriced). The cap closes the Ø8 rotor-centre hole on the medial side.
5. **Hip-end clearance (5 mm assumed): unverified; the hip block is not drawn and not mine.** Noted in `docs/AK45_KNEE_BLOCK.md` section 10 with the check to run when the hip block exists.

**Needs Craig's OK:**
- **The yoke runs past the ankle interface plane: real, and not fixable in the yoke at S and HD-S.** Past the plane: S 14.93, HD-S 15.85, M 1.83, HD-M 3.84 mm (L and HD clear). The shortest yoke that keeps its stop bridge (`rout`) is still 4.93 mm (S) and 5.10 mm (HD-S) past it: the knee block ring (radius 37.15 / 39.68 mm) is larger than the 32.22 / 34.58 mm of shank the ankle drawing leaves. Nothing changed: trimming M and HD-M by 1.8 / 3.8 mm would move `yoke_dist` in the toe CAD numbers and `yjoin` in `sim/joint_stops.py` (generated firmware tables) for a small gain while S and HD-S stay open. A decision for the ankle and knee jobs: a lower interface plane or a fork plate that straddles the yoke (approved link lengths are not touched).
- The S skin-on gap is exactly the 0.5 mm rule at rest; if Craig wants more, the next lever is the S hip width or a lateral spring.

**Proposal, not applied (parent's 2:56 AM PT question: can the S pack lie flat to recover the 42 mm neck rise?):** the pack is already flat and already out of the bay. Craig's 12:36 AM PT decision put the S and M 6S1P pack (6 × P50B, 67.65 × 46.1 × 73.15 mm, 450 g) in the rear pod, and `bom/pelvis_packaging.py` `core6()` already sizes the S bay without it. The 42.0 mm rise comes from `cad/pelvis_bay.scad`, which still has the 4S Rapid pack on end (136 mm) and the 150 mm bay. With the 6S core set the S bay is **106.0 mm** against the 129.3 mm torso, and the rule in `sim/joint_stops.py` `neck_rise()` gives **S 0.0 mm (standing height 449.0 mm, not 491.0), M 0.0, HD-S 9.5, HD-M 14.5, L 3.5, HD 6.5 mm** (the section 2a preview of `docs/JOINT_STOPS.md`). No mass or CoM change: the pack is already in the pod in the mass budget and in the pod CoM (`docs/POWER_6S.md` section 10, `docs/CONTACTOR_FIT.md`). Putting the pack back into the bay, even lying flat (46.1 mm high, so the height is not the limit), would need a **142.4 mm** S bay (the 75 % packing of the core set plus the pack is volume-bound) and a 13 mm neck rise: worse, and it would take the pack out of the pod the S pod depth now includes. **The fix is a data update for the joint-stops job:** put the `core6()` bay heights (S 106.0, M 106.0, HD-S 123.1, HD-M / L / HD 145.0 mm) into `cad/pelvis_bay.scad` `VARIANTS`, drop its Rapid-on-end asserts, then regenerate `docs/joint_stops_*.json`, the firmware `joint_limits.h` tables and the neck rise rows. Not applied here (the joint-stops job owns those files and their generated outputs). Hip flexion stays 91-103°; 120° still needs cuts into the pack, TinyBMS and converter decks (7.8-23.5 mm), which Craig deferred.

## 2026-12-10, about 3:10 AM PT — Craig's five bracket picks (2:53 AM PT) and two joint-stop picks (2:55 AM PT) applied (Jade)

Craig, 2:53 AM PT ("do all the bracket fixes", the recommended picks of `docs/OPEN_FLAGS.md` D1–D5):

1. **Travel mode runs local-only until Craig names a cloud provider (D1).** Nothing is built around a provider; the TRAVEL profile has no cloud endpoint until one is named, so it behaves as LOCAL. `docs/SYSTEMS_SPEC.md` section 6 and its open list, and `docs/SAFETY.md` H14, say so. The failover timeouts of the 2:20 AM PT entry (item 4) stay as the design for when a provider exists.
2. **The companion app is deferred (D2).** Marked deferred in `docs/SYSTEMS_SPEC.md` (profile toggle bullet and open list) and `docs/SAFETY.md` H14. The bench keeps using Dynamixel Wizard, CubeMars Tool and a serial console; LOCAL is the only profile until an app exists.
3. **Ankle dorsiflexion stays at the 20° stop (D3)** until the walking controller shows that the squat is the failing step. Logged only: no ankle file, stop or limit changed (the walking-controller job owns the sim and gait files; the CAD relief still allows S 33.0, HD-S 32.0, M 31.0, HD-M 30.5, L 29.5, HD 29.5° if it is ever raised).
4. **Forearm lengthened at every size, 150° elbow kept (D4).** New forearm link (elbow pivot to wrist axis) and growth, mm: S 146.25 (+36.25, +33.0 %), HD-S 154.75 (+36.50, +30.9 %), M 153.75 (+27.25, +21.5 %), HD-M 162.25 (+27.50, +20.4 %), L 161.25 (+18.25, +12.8 %), HD 166.00 (+23.00, +16.1 %). Each is the elbow setback of `docs/JOINT_STOPS.md` section 3.2 plus the 89.5 mm three-STS3032 stack, so the three servos fit with 0.0 mm to spare beyond the 1 mm ribs. The upper arm (110 s), the joint-stop JSON layouts, every joint-stop number and the elbow soft limit are untouched. New `cad/forearm.scad` draws the straight section at all six sizes (hollow bar, three pockets, ribs; render clean with `openscad --hardwarnings`); `bom/arm_wrist.py` carries the lengths, mass and torque numbers; `docs/ARM_WRIST.md` regenerated and rewritten; `sim/mujoco/build_model.py` takes the longer forearm (`FOREARM_LONG`); `test/test_head_arm.py` has the new tests. Effects, all ESTIMATES (`docs/ARM_WRIST.md` sections 2 and 5):
   - **Mass added, both arms:** S 77.7 g, HD-S 137.2, M 73.1, HD-M 123.3, L 58.6, HD 111.5 (printed bar at the budget's own rate, skin over the added length, sheaths at 5.2 g/m x 60). The 27.2 kg cap is not in question: the high-end headroom of `bom/mass_budget.py` `final()` before this change is 13.48 / 11.95 / 12.24 / 10.08 / 10.58 / 9.29 kg at S / HD-S / M / HD-M / L / HD and the forearms use at most 0.14 kg of it.
   - **Reach and arm swing in the sim:** the standing arm swing is unchanged (peak-to-peak −0.2 to −0.6°, peak velocity +1 to +3 deg/s, no falls), the shoulder-pitch peak load rises 8–29 % (still below 0.85 of stall). Forward reach is unchanged within 1.5 mm at HD-S, M, HD-M and L; S (41.6 → 30.0 mm) and HD (45.0 → 30.5 mm) each lose one 5° lean step. All reach values were already far under the Basic bars before the change (the controller is the blocker). Saved verdict files were not regenerated (the sim job owns them).
   - **Torque at S (base-size model of `docs/SCALE.md`):** shoulder pitch 5.18 → 6.10 kg·cm (margin 2.36× → 2.00×), elbow 1.68 → 2.26 kg·cm (2.38× → 1.77×).
5. **Head: the drawn envelope stays; the look stays open (D5).** `cad/head_shell.scad` already draws the envelope at all six sizes, so nothing changes in CAD; whether the face is a skull-style bare face or fully skinned is a later choice. The eye size stays 0.35 × head width. The S and HD-S eyes have only **2.4 mm and 1.8 mm** of wall (eye to inner wall); they must not be enlarged without widening the head (which would re-run the neck stops). `docs/HEAD_DESIGN.md` section 3 updated.

Craig, 2:55 AM PT (answers to the open items 1 and 2 of the 12:15 AM PT joint-stops entry; logged only, no geometry changed):

6. **Hip flexion soft limits stay at the current 91–103° per size** (S 103, HD-S 96, M 101, HD-M 92.5, L 98, HD 91). No cut into the bay for 120° now; revisit after the walking-controller tests (`docs/JOINT_STOPS.md`, d042c06).
7. **The S standing height of 491 mm is accepted for now** (the 42 mm neck rise from the Rapid pack standing on end); revisit if the backlog job finds a way to lay the pack flat. For the backlog job's own finding, recorded in the entry above this one: with the 6S core set in `cad/pelvis_bay.scad` the S rise would be 0.0 mm (449.0 mm), because the S pack already lies flat in the rear pod; that file is not changed here, so the 491 mm stands until it is.

**Jade's calls for Craig's review:**
- The new forearm links are the exact minimum that holds the stack; the wrist hinge hardware, the deviation clevis and the conduit are not drawn, so any room they need is added to the link when they are drawn (the S forearm would then be about that much longer than 146.25 mm).
- The forearm mass uses the budget's own printed rate (0.368 cm³ per mm at S), above the drawn bar's 0.22 cm³ per mm: conservative.
- **The longer forearms are not yet inside `bom/mass_budget.py` `final()`** or the blocks generated from it (`docs/SYSTEMS_SPEC.md` section 12, `docs/SIM_MASS.md`, `docs/MASS_GAPS.md`, the masses quoted in `docs/SPEC_SHEET.md` and `docs/SIZE_LADDER_PROPOSAL.md`, `sim/mujoco/mass_com.json`). Folding them in is a one-line change (`stage(..., forearm=True)`, prototyped and then backed out) that moves every one of those by +0.06 to +0.14 kg and fails seven tests that the mass and sim jobs own (`test_mass`, `test_mass_gaps`, `test_sim_mass`), so it is left for them; the generator and the per-size numbers are in `bom/arm_wrist.py` `mass_extra_g()` and the table in `docs/ARM_WRIST.md`.

**Needs Craig's OK:** nothing new. (The five D items and the two joint-stop items are decided; the elbow tongue, wrist hinge and conduit are not drawn yet and will bring their own design choices when they are.)

**For the fabricator (never Craig):** the forearm print orientation, supports and the servo insertion path (side cover or end plate) are the fabricator's; the Feetech STS3032 horn and case drawings are needed for the screw bosses; the forearm is not in `docs/PRINT_MANIFEST.md` yet (`tools/print_manifest.py --write`, about 5 min).

## 2026-12-10, 3:45 AM PT — Craig's five picks (3:27 AM PT) applied: S height data fix, S balance, three accepts (Jade)

Craig approved all five recommended picks of the toe-spring job's steering at 3:27 AM PT. Items 1 and 2 are applied; items 3 to 5 are logged only. Estimates are labelled; no approved spec changed (sizes, 27.2 kg cap, AK45-10, 6S packs, the pod, the joint-stop decisions, the stock STS3250 ankle).

**Craig's decision (3:27 AM PT):** (1) put the 6S core-set bay heights into `cad/pelvis_bay.scad` and drop the Rapid-on-end asserts; (2) move the S rear pod 7.5 mm forward so the CoM sits at 0 over the ankle axis; (3) accept the S torso depth of 116 mm for now; (4) leave the yoke past the ankle plane until the walking results are in; (5) accept the 0.5 mm S skin gap at the spring.

**1. S height data fix: applied.**
- `cad/pelvis_bay.scad` `VARIANTS` now carry `core6()` heights: S 106.0, M 106.0, L 145.0, HD 145.0 mm (were 150 / 142 / 117 / 117: the S and M bays held the 136 mm Rapid pack on end and L and HD the 4S Nexus flat). The Rapid-on-end asserts that fixed the S and M pack in the bay are guarded (`pack_in_bay`), and the pack box is not drawn at S and M (the pack is in the rear pod, Craig 12:36 AM PT). Renders clean at S, M, L, HD (bay and assembly). `sim/joint_stops.py` `EXTRA_SIZES` HD-M bay is 145.0 mm (was 131.5).
- Regenerated: `docs/joint_stops_<size>.json` (six), the generated block of `docs/JOINT_STOPS.md` (hand text updated), `cad/joint_stops_data.scad`; `firmware/include/joint_limits.h` was regenerated and **is already current: no number changes** (soft limits did not move). `test/test_joint_stops.py` and the neighbours updated.
- **Result:** neck rises S 0.0 / HD-S 9.5 / M 0.0 / HD-M 14.5 / L 3.5 / HD 6.5 mm (S was 42.0, M 17.0, HD-M 1.5, L 1.0, HD 3.0); **S standing height 449.0 mm** (was 491.0); standing heights 449.0 / 492.5 / 516.0 / 564.5 / 587.5 / 590.5 mm.
- **Limits rechecked:** hip flexion soft limits are unchanged at S 103, HD-S 96, M 101, HD-M 92.5, L 98, HD 91 deg (the hip relief is sized from the bay's front-bottom contents, which did not move; the pack was never the binding content at S and M). The neck flexion and extension soft limits stay 45 / 45 at every size. What moves: the neck-to-bay contact angles (skin-on S 53.0, HD-S 45.5, M 51.0, HD-M 45.0, L 46.0, HD 46.0 deg) and the impact tables in the generated block. The 120 deg hip option (still deferred) loses the pack as a conflict at S (was 9.0 mm) and M (was 7.8 mm): TinyBMS and converter decks remain.

**2. S balance: applied as a layout inside the pod, not as a rigid move. Resolved: Craig approved that reading at 4:01 AM PT (see the 4:01 AM PT entry below).**
- Moving the pod's mass 7.5 mm forward gives the S CoM **+0.007 mm** from the ankle axis (high mass 15.07 kg, ESTIMATE; was −1.177 mm with the contents centred).
- A rigid 7.5 mm move of the whole pod envelope does not fit (`docs/CONTACTOR_FIT.md` section C2): the pod's front face is the pelvis-bay back wall and the converter decks sit 2 mm behind it (the front would go 3.5 mm into the decks past the 2.0 mm wall); the pod face is 116.3 mm wide against the 112.3 mm torso interior (5.0 mm too wide to enter with the 0.5 mm clearance); and the hip-extension stop clearance to the pod would fall from 16.9 to about 9.4 mm skin-on (bound, not re-derived). The conservative reading (Jade's call): the pod envelope, `POD_X` (S 138.0 mm), the dock contacts, the torso shell and the skin do not move, and the pod's contents are laid out so their centroid is 7.5 mm forward of the envelope centre (50.5 mm from the pod's front face instead of 58.0 mm of its 115.98 mm depth). No pod CAD exists: this is a requirement on it. If Craig wants the envelope itself moved, the torso shell, the converter decks and the hip-extension clearance need a redesign first.
- One constant, `bom/power_dist_study.py` `POD_FWD_MM` = {S: 7.5}, read by `sim/sim_mass.py` `pod_geometry()` and `bom/mass_gaps.py` `pod_envelope()`. `sim/mujoco/mass_com.json` was regenerated by `sim/mujoco/mass_com.py` (S CoM from the ankle axis 6.33 → 7.36 mm in the sim record; the other five sizes unchanged) and `docs/MASS_GAPS.md` and `docs/CONTACTOR_FIT.md` by their generators, after pulling main; none was hand-merged. `docs/TORSO_SHELL.md` and `docs/CHARGING_DOCK.md` carry the note.
- **Not edited (other jobs; the layout requirement is theirs to carry):** `docs/ELECTRONICS.md`, the power-distribution doc and the fuse PCB doc should say that the S pod places the pack (450 g), the bank and the contactor (380 g) in the front half, so the contents centroid is 50.5 mm or less from the front face. No other change is needed there.

**3. S torso depth 116 mm: accepted for now** (Craig, 3:27 AM PT). Logged only. **4. Yoke past the ankle plane: left until the walking results are in** (S 14.93, HD-S 15.85, M 1.83, HD-M 3.84 mm past; no yoke, knee or toe file touched). **5. S skin gap at the thigh spring, 0.5 mm: accepted** (Craig, 3:27 AM PT). Logged only.

**Still stale for other jobs (not edited here):** `bom/mass_gaps.py` `TORSO_D` (S 100.1) and `TORSO_S_G`, and `bom/build_bom.py` `FRX_TORSO` / skin kit `SK[0]`, against the accepted 116 mm S torso (+97 g); the M skin kit passes the 910 g cliff (918 g, +$37.50); `cad/pelvis_bay.scad` draws the 4S Nexus flat at L and HD, not the 6S2P pack. **For the fabricator:** nothing new.

## 2026-12-10, 4:01 AM PT — Craig's call (voice): the S pod keeps the in-pod contents layout (Jade)

Craig approved this by voice at 4:01 AM PT, closing the "Needs Craig's OK on that reading" line of item 2 in the 3:45 AM PT entry above.

- **Decided:** the S pod's contents centroid sits **7.5 mm forward inside the unchanged envelope**. `POD_X` stays at **138.0**. The S CoM is **+0.007 mm** from the ankle axis (ESTIMATE; high mass 15.07 kg).
- **Why:** a rigid 7.5 mm move of the whole pod does not fit the converter decks, the width or the hip clearance (`docs/CONTACTOR_FIT.md` section C2).
- **Rejected by Craig:** centred contents with the CoM at **-1.2 mm** (-1.177 mm).
- **Records updated:** `docs/OPEN_FLAGS.md` E12 points to this entry; the "Needs Craig's OK" wording of item 2 above is resolved here (old text not rewritten; this entry supersedes it).
- **For the fabricator (never Craig):** nothing new; the layout requirement (pack 450 g, bank and contactors placed forward in the S pod) is for the fabricator's pod assembly.


## 2026-12-10, 4:05 AM PT — Craig's call (voice): later-phase articulation, parked, no design work yet (Jade)

Craig approved this at 4:05 AM PT (first sent at 4:04 AM PT as "Jade's call for Craig's review"; it is now **Craig's call**). He also approved the preferred option of every other item. **All of it stays parked: no CAD, sim or spec change is made by this entry.** Order of work when the phase opens is the ranking at the end.

1. **Hip flexion to 120°.** At S, HD-S and M, make the `HIP_RELIEF_120` cuts and move the TinyBMS and converter decks back by **19.0, 23.5 and 14.0 mm** (S, HD-S, M). At HD-M, L and HD the pack also conflicts, so relocate the TinyBMS and the decks into the pod or the torso instead. **Check in the sim first that hip flexion is what limits squat depth and bend-to-floor.** (Supersedes nothing: the 2:55 AM PT soft limits S 103, HD-S 96, M 101, HD-M 92.5, L 98, HD 91 deg stand until then.)
2. **Spine rotation.** Waist yaw at the torso floor, **±45°**, an **XM430 with a hollow bearing ring**, plus hip yaw ±45° to reach about **±90°** total. **Not** a yaw ring above the shoulders.
3. **Spine bending.** Forward and back only, on an **AK45-10 with a spring assist**. **No side bend.**
4. **One pod split for rotation and bending.** The lower half stays fixed in the pelvis and keeps the battery and the heavy parts, so the CoM stays low. The upper half rides the chest with the lighter electronics.
5. **Head turn ±80°.** A firmware limit change plus a longer cable loop.
6. **Neck side bend ±30°.** An **STS3215** roll stage, or an **STS3032 if the head-load check passes**.
7. **Swiveling ankle.** Re-clock the **STS3250** roll axis to about **40° oblique**.
8. **Knee twist.** A passive **±15°** elastomer or torsion stage.
9. **Hands.** One **STS3032 per finger** for splay, on tendons.
10. **Shoulder girdle.** Per side, an **MX-64 for elevation** and an **XM430 for protraction**.
11. **Masculine and feminine variants come last.**

**Ranking (first to last):** hip 120°, head ±80°, neck bend, ankle, knee twist, hands, spine bend, spine rotation, shoulder girdle; then the masculine and feminine variants.

All servo and actuator names are as Craig approved them; mass, torque and fit numbers for these are not worked and any figure that appears later is an ESTIMATE until a job runs them.

**For the fabricator (never Craig):** the hollow bearing ring and its bearing, the elastomer or torsion element for the knee twist, the spring for the spine assist, the tendon routing and sheaths for the finger splay, and the cable loop length for the head turn. Selecting, sourcing and ordering them is the fabricator's.


## 2026-12-10, 4:05 AM PT — Craig approved all earlier "Jade's call for Craig's review" entries (Jade)

Craig approved the low-stakes defaults he had been shown as "Jade's call for Craig's review" (his 3:45 AM PT approval of the smaller decision calls on the Unit-1 checklist). This entry records that approval for **81 paragraphs in 60 entries** of this file, listed by date and title below. **Old entries are not rewritten**; where one still reads "Jade's call for Craig's review", this entry is the approval. Any item Craig explicitly changed in a later entry (for example the 2:53, 2:55, 3:27 and 4:01 AM PT picks) keeps that later wording. Entries added after this one start a new batch.

| # | Entry (date, title) | Paragraphs |
| :--- | :--- | :--- |
| 1 | Switch to the optimized variant, best parts, two arm branches (2026-12-09, 9:37–9:45 PM PT) | 3 |
| 2 | Hand pass: basic grips and human-like finger movement (2026-12-09, no hardware change) | 1 |
| 3 | Follow-up: firmware build fix and CI build check (Jade's call for Craig's review, 2026-12-09) | 1 |
| 4 | Craig-decided (2026-12-09, 10:19 PM PT): the four hand questions | 1 |
| 5 | Sim gap fixes, step 1: realistic sim (2026-12-09, ~10:40–11:05 PM PT; no BOM or firmware change) | 1 |
| 6 | Size ladder proposal: HD-S and HD-M (Craig's request 2026-12-09, 10:36 PM PT; proposal only, no hardware file changed) | 1 |
| 7 | 2026-12-09, 11:09 PM PT — Craig's decisions on the size-ladder questions (HD-S pack, HD-M layout, stronger ankle) | 1 |
| 8 | Gait gap: Craig's decisions of 2026-12-09, 10:57 to 10:59 PM PT (fit check, power loss, steps 3 to 5) | 2 |
| 9 | Sim gap fixes, step 2: standing balance controller (2026-12-09, ~11:05–11:25 PM PT; no BOM or firmware change) | 1 |
| 10 | Gait gap: Craig's decisions of 2026-12-09, 11:23 PM PT, and the parent answers (logged as Jade's call for Craig's review) | 5 |
| 11 | Gait gap: reserve bank placement and mass/volume check (2026-12-09, ~11:40 PM PT) | 1 |
| 12 | 2026-12-09, 11:21 PM PT — Craig's picks: the HD-S pack and the ankle stage | 1 |
| 13 | 2026-12-09, 11:43 PM PT — Craig's decision: the HD-S pack on 6S is a 6S1P of 6 × Molicel P50B | 1 |
| 14 | Sim gap fixes, step 3: ankle sizing at every size (2026-12-09, ~11:30 PM–midnight PT; no BOM or firmware change) | 1 |
| 15 | 2026-12-09, 11:45 PM PT — Craig approved fixing the remaining open flags: log of the four items | 1 |
| 16 | 2026-12-09, 11:37 PM PT — Craig approved the AK45-10 V3.0 knees at all six sizes (pending the fit, mass and thermal checks) | 1 |
| 17 | 2026-12-09, 11:28 PM PT — Joint stops for the stand-in ranges (Craig-approved; all sizes at 11:46 PM PT) | 1 |
| 18 | Sim gap fixes, step 4: firmware ankle formula and the straighter stance (2026-12-10, ~12:10 AM PT) | 1 |
| 19 | 2026-12-10, 12:13 AM PT — Craig's decision: the knee lowering ends at 135° with the protections on (AK45-10 firmware) | 1 |
| 20 | 2026-12-09 — 6S power system for the AK45-10 knees (Jade's proposal; `docs/POWER_6S.md`, `bom/power_6s.py`) | 1 |
| 21 | 2026-12-10, 12:30 AM PT — The ankle joint drawn for the first time (Craig-approved 11:45 PM PT) | 1 |
| 22 | AK45-10 knee block applied, items 2 and 3 (2026-12-10, ~12:40 AM PT) | 1 |
| 23 | 2026-12-10, 12:23 AM PT — Craig's answers on the knee lowering and one-knee CAN loss (AK45-10 firmware) | 1 |
| 24 | 2026-12-10, 12:45 AM PT — sim mass fix: the sim carries the design mass (Jade's calls for Craig's review) | 1 |
| 25 | 2026-12-10, 12:35 AM PT — Craig delegated to Jade, 12:35 AM PT: frozen item 2 wording and the review of Jade's calls | 2 |
| 26 | 2026-12-10, 12:50 AM PT — Wiring and harness documentation (`docs/ELECTRONICS.md`, `hardware/schematics/`) | 1 |
| 27 | 2026-12-10, 12:42 AM PT — Craig's decision: knee over-temperature trigger lowered to 83 °C, and the lifted window in every lowering | 2 |
| 28 | 2026-12-10, about 12:50 AM PT — Toe tendons redesigned to unload the ankle (Craig approved the redesign at 12:08 AM PT; Jade's calls for Craig's review) | 2 |
| 29 | 2026-12-10, 12:48 AM PT — Craig's answers on the ankle layout (`docs/ANKLE_JOINT.md` section 8) | 1 |
| 30 | 2026-12-10, 12:55 AM PT — Safety: hazard analysis and the full-robot E-stop requirement (`docs/SAFETY.md`, B39; Jade's calls for Craig's review) | 2 |
| 31 | 2026-12-10, 12:58 AM PT — Arm-payload interlock during lifted-window lowerings (Jade's call for Craig's review, at Craig's request) | 1 |
| 32 | 2026-12-10, about 1:05 AM PT — Fuse and distribution PCB (32 positions) and reserve-bank electronics (`docs/FUSE_PCB.md`, `docs/RESERVE_BANK_ELECTRONICS.md`) | 2 |
| 33 | 2026-12-10, about 1:05 AM PT — Toe tendon spring home after Craig's 12:48 AM PT ankle layout decision (follow-up to the about 12:50 AM PT toe tendon entry) | 1 |
| 34 | 2026-12-10, 12:59 AM PT — Published mass columns carry the AK45-10 knee block and the drawn ankles (Jade's call for Craig's review) | 2 |
| 35 | 2026-12-10 1:07 AM PT: leg-cut pin and BMS-trip sense (Jade's call for Craig's review; from the electronics job, `docs/ELECTRONICS.md` section 6) | 1 |
| 36 | 2026-12-10, about 1:15 AM PT — Bank feed fuse resized to 30 A on 6 AWG (Jade's call for Craig's review; fuse PCB and reserve-bank job) | 3 |
| 37 | 2026-12-10, 1:20 AM PT — Intermediate and Challenging tier scripts and the missing human reference numbers (checklist items 123 and 124; Jade's calls for Craig's review) | 1 |
| 38 | 2026-12-10 1:40 AM PT: bring-up driver layer (Jade; parent job "firmware parts that do not depend on the knee safety logic") | 1 |
| 39 | 2026-12-10, about 1:25 AM PT — Ankle layout answers done: offset axes numbers, wider foot, linkage study (Craig's items 1 to 3 of 12:48 AM PT; Jade) | 1 |
| 40 | 2026-12-10, about 1:30 AM PT — Safety follow-up: the needs-Craig list resolved by the parent relay (1:21 AM PT) and stale text fixed (Jade's call for Craig's review, conservative option) | 1 |
| 41 | 2026-12-10 1:28 AM PT: knee lowering re-check at the in-between springs, pinout corrections, torso / session stub | 2 |
| 42 | 2026-12-10 1:45 AM PT: component data, knee flexion-stop pad and CF spar inserts (Jade; JAD-64 and JAD-65, checklist items 59, 60, 133, 45, 46) | 2 |
| 43 | 2026-12-10 1:36 AM PT: safety firmware requirements FR-1 to FR-4 as stubs (Jade's call for Craig's review) | 1 |
| 44 | 2026-12-10, about 1:35 AM PT: 155° knee study, and turn in place against the continuous rating with Craig's springs | 2 |
| 45 | 2026-12-10 1:47 AM PT: mouth skin = Ecoflex 00-30 lip patch (Craig's decision, 1:43 AM PT); C018 current cells in SCALE.md (Jade) | 1 |
| 46 | 2026-12-10 1:46 AM PT: one-knee CAN loss lowers both knees, in sync (Craig's decision) | 1 |
| 47 | 2026-12-10, about 2 AM PT — Ankle: dorsiflexion headroom beyond 20° and the 2.5:1 stage keep-out (Craig's 1:39 and 1:46 AM PT items; Jade) | 1 |
| 48 | 2026-12-10 1:42 AM PT: regen braking, charging dock on 6S, and the 536 cm³ bank cap (Jade; Craig's 1:21 AM PT job; JAD regen/dock) | 2 |
| 49 | 2026-12-10 1:50 AM PT: torso shell (checklist item 37) and the S torso depth for the flush rear pod (Jade; Craig's decision at 1:40 AM PT) | 2 |
| 50 | 2026-12-10, about 2 AM PT — BOM and mass update for the AK45-10 knee design, mass reconciliation, mass gaps (backlog 155), CoM per size (Jade) | 1 |
| 51 | 2026-12-10, about 2:20 AM PT: four open items closed as Jade's calls for Craig's review (JAD-67; the B5 hold time, hand scoring, the reserve-bank chemistry, the failover timeouts) | 2 |
| 52 | 2026-12-10 2:30 AM PT: head design (item 38) and arm / wrist fit (item 40) (Jade) | 1 |
| 53 | 2026-12-10, about 2:30 AM PT — Geared ankle stage and dorsiflexion study; Craig's goal: the full Basic tier passes at every size (Jade) | 1 |
| 54 | 2026-12-10, about 2:35 AM PT — Ankle addendum to the 2 AM entry: arm relief builds in more dorsiflexion; stage space reserved at all six sizes (Craig's 2:04 AM PT goal; Jade) | 1 |
| 55 | 2026-12-10, about 2:40 AM PT — Toe tendon spring on the thigh, S included; heel base ruled out (Jade; Craig's decisions 1:46 AM and 2:01 AM PT) | 1 |
| 56 | 2026-12-10 2:50 AM PT: second series contactor against the pod, the S pod position, SPEC_SHEET rows (Jade) | 1 |
| 57 | 2026-12-10, about 2:50 AM PT — Open-flag sweep: stale text fixed, `docs/OPEN_FLAGS.md` written (Jade) | 1 |
| 58 | 2026-12-10, 12:15 AM PT — Craig's joint-stop decisions (answers to the five design questions of the 2026-12-09 11:28 PM PT joint-stops entry) | 1 |
| 59 | 2026-12-10 3:55 AM PT: S legs at the thigh spring, toe mass, print manifest, knee mounts, yoke past the ankle plane (Jade; steering from the toe-spring job) | 1 |
| 60 | 2026-12-10, about 3:10 AM PT — Craig's five bracket picks (2:53 AM PT) and two joint-stop picks (2:55 AM PT) applied (Jade) | 1 |

## 2026-12-10, 4:15 AM PT — The six leftover backlog items closed: 39, 131, 132, 134, 141, 145 (Craig's call, approved 3:45 AM PT; Jade)

Craig approved closing the six leftovers at 3:45 AM PT with the conservative option wherever a design choice was needed. Each line is **Craig's call (approved 3:45 AM PT)**. Estimates are labelled in the pages named.

| Item | Done | Files |
| :--- | :--- | :--- |
| 39 Pelvis housing | `cad/pelvis_bay.scad` drew the 4S3P Nexus flat at L and HD; it now draws the **6S2P Nexus on end, 72 × 48 × 139 mm** (48 mm deep: the 72 mm depth cut into the approved hip relief). Decks beside the pack, bay height unchanged (145.0 mm). TinyBMS slot at L and HD is 9.344 mm, spare 0.344 mm (tight, flagged). Conservative: pack kept in the bay, bay not grown | `cad/pelvis_bay.scad`, `docs/PELVIS_HOUSING.md` |
| 131 Spine opening | The drawn **40 × 30 mm** torso floor opening holds the whole bundle at every size (case B, controller in the torso: 311.1 mm² of conductor, 32 % fill against the 40 % rule); no change to `cad/torso_shell.scad`. Edge frame and a 100 × 60 mm skin window over the dock head drawn as the conservative sizes | `bom/harness_bundle.py`, `bom/spine_opening.py`, `cad/spine_opening.scad`, `docs/SPINE_OPENING.md`, `test/test_openings.py` |
| 132 Vents | Two low side intakes and one 40 mm fan window on the right side; one fan carries 4.8–16.7 W and lengthens the PCM hold (38.1 to 56.2 min at S in a 25 C room), but cannot hold the 41 C cap alone at the full load (ESTIMATES) | `bom/torso_vents.py`, `cad/torso_vents.scad`, `docs/TORSO_VENTS.md` (committed earlier, 6257775) |
| 134 Skin outside temperature | Model against room temperature 20–35 C at the current geometry (S torso 116 mm, four air-touching faces, pod with the second contactor); skin conductivity bounded 0.1–1.0 | `bom/skin_outside_model.py`, `docs/SKIN_OUTSIDE_MODEL.md`, `test/test_thermal_paths.py` (6257775) |
| 141 Assembly outline | Module-by-module map with the document and the gate that closes each | `docs/ASSEMBLY_OUTLINE.md` |
| 145 Stale docs sweep | `docs/FAB_GUIDE.md` section 5 step 5 (battery and converters in the pelvis at S; S torso 110–115 % full) replaced with the current placement; `cad/pelvis_bay.scad` header comments; README rows added; the S pod "needs OK" line resolved in the 3:45 AM PT entry above | `docs/FAB_GUIDE.md`, `cad/pelvis_bay.scad`, `README.md` |

**Still stale, not edited here (other generators own them; named so nobody trusts them):** `bom/mass_gaps.py` `TORSO_D` (S 100.1) and `TORSO_S_G` against the accepted 116 mm S torso (+97 g); `bom/build_bom.py` `FRX_TORSO` and skin kit `SK[0]`; the M skin kit passing the 910 g cliff (918 g, +$37.50); `docs/BMS_FIT_OPTIONS.md` and `bom/pelvis_packaging.py` still call HD-M a Nexus-flat proposal; HD-S and HD-M are not drawn in `cad/pelvis_bay.scad` (their heights live in `sim/joint_stops.py`); `docs/ELECTRONICS.md`, the power-distribution doc and the fuse PCB doc should say the S pod places the pack, bank and contactors forward (7.5 mm layout, 4:01 AM PT entry).

**Jade's calls for Craig's review:** the 48 mm-deep orientation of the L and HD pack (against rotating it 90 degrees and cutting the hip relief); keeping the TinyBMS slot at 9.3 mm; the 100 × 60 mm skin window; the module order in the assembly outline.

**Needs Craig's OK:** nothing. **For the fabricator (never Craig):** the real pack and TinyBMS outlines, wire outside diameters, tie slots, the printed bay fit check.


## 2026-12-10, 4:30 AM PT — Walking and balance controller (sim): Craig's per-size ankle decision applied, Basic results (Jade)

Controller in `sim/mujoco/dcm_walk.py`, Basic tier and ankle pick in `sim/mujoco/dcm_basic.py`, write-up `docs/WALKING_CONTROLLER.md`. All numbers are sim ESTIMATES on the models built from main (longer forearms included). No spec, stop, mass or firmware was changed.

**Craig's decision (2:36 AM PT): best ankle per size**, stock vs the 2.5:1 stage (η 1.0 primary, 0.95 sensitivity, the 2:39 AM CAD costs in the model: +374 g per ankle at the ankle axis, swing inertia ×1.59–2.06 about the knee); rule: more Basic moves passed, then better margins, then the lighter. Result:

| Size | Stock | Geared η 1.0 | Stage envelope clearance at the stance width, mm | Pick | Rule |
|---|---|---|---|---|---|
| S | 3 of 5, walk 0.210 m/s | 3 of 5, walk 0.000 m/s | -21.4 | **stock** | stage envelopes overlap at the stance width (-21.4 mm) |
| HD-S | 3 of 5, walk 0.216 m/s | 3 of 5, walk 0.000 m/s | -13.2 | **stock** | stage envelopes overlap at the stance width (-13.2 mm) |
| M | 3 of 5, walk 0.238 m/s | 3 of 5, walk 0.225 m/s | -5.0 | **stock** | stage envelopes overlap at the stance width (-5.0 mm) |
| HD-M | 3 of 5, walk 0.210 m/s | 3 of 5, walk 0.000 m/s | +3.2 | **stock** | margins (slow-walk speed) |
| L | 3 of 5, walk 0.222 m/s | 3 of 5, walk 0.187 m/s | +11.6 | **stock** | margins (slow-walk speed) |
| HD | 3 of 5, walk 0.049 m/s | 3 of 5, walk 0.131 m/s | +11.6 | **geared** | margins (slow-walk speed) |

**Basic passes at no size**: 3 of 5 everywhere (quiet standing, 90° turn, arm swing pass; slow walk 0.13–0.24 m/s against 0.48–0.55; forward reach fails and is shown unreachable on the current geometry by a static bound, `sim/mujoco/reach_bound.json`). The 20° dorsiflexion stop is kept (no evidence a higher stop is needed). Intermediate and Challenging not run (gated on Basic).

**Jade's calls for Craig's review:** the admittance-style stabiliser; per-size leg servo D gains; the two-step turn at the hip-yaw limit; arms horizontal in the reach; the tie-break "better margins" read first as slow-walk speed against the bar when both ankles fail the walk, then worst load / limit; a walk counts as fallen when the feet carry under 30 % of the weight for 0.1 s; the step-length dial (`StepLengthDial`, 2 cm per step rate limit) in place of two fixed modes, per Craig's 3:50 AM PT ask.

**Needs Craig's OK (conservative option taken):** (1) the stage is excluded at S, HD-S and M because its envelopes overlap at the stance width (−21.4 / −13.2 / −5.0 mm); (2) the forward-reach bar against the geometry (accept the shortfall, redefine the test, or change the geometry); (3) the S knee assist at 1.5 N·m instead of 0.95 (the step-length dial held only with 1.5; not applied); (4) the turn passes on motion but the ankle RMS and peak are over the limits (section 1 of the doc), so it does not count on hardware yet.

**For the fabricator (never Craig):** nothing new.

## 2026-12-10, 1:09 AM PT — Craig decided G-1: 1/0 AWG main feed, 125 A MEGA kept

**Craig's decision (1:09 AM PT, Dec 10 2026, relayed by the parent):** the battery main feed is **1/0 AWG** and the **125 A MEGA** main fuse stays. This closes G-1 (`docs/ELECTRONICS.md` section 3; row 3 of the 1:05 AM PT fuse-PCB entry, which had left it HOLD).

- **Ampacity citation fixed:** `docs/SYSTEMS_SPEC.md` section 11 now cites the rftools.io **power-transmission column** with its own numbers: 1/0 AWG 150 A, 1 AWG 119 A, 2 AWG 94 A (rftools.io fetched 2026-12-10). The earlier "2 AWG 130 A" was the NEC 310.16 90 °C column. Fuse rule: 91.6 A bound (6S, with logic) ≤ 125 A fuse ≤ 150 A wire.
- **Applied in:** `docs/SYSTEMS_SPEC.md` sections 5, 8 and 11; `docs/ELECTRONICS.md` (G-1 marked decided; MAIN-FEED row 1/0 AWG / 125 A added to the generated tables); `hardware/schematics/gen_interconnect.py` and `hardware/schematics/harness_wirelist.csv` (MAIN-FEED, about 0.3 m, 300–390 mm S–HD); BOM (`bom/build_bom.py`, `docs/BOM.md`, `docs/BOM.csv`): the main-feed wire row is now 1/0 AWG, price TBD.
- **Copper mass (estimate, conductor only, supply + return, 0.3 m × s):** 1/0 AWG 53.49 mm² against 2 AWG 33.63 mm², 8.96 g/cm³. Added mass: **S +107 g, HD-S +115 g, M +123 g, HD-M +131 g, L +139 g, HD +139 g** bare (+143 / +154 / +165 / +175 / +186 / +186 g with the +34 % insulation guess at the high end). **Where the mass is carried:** `bom/mass_budget.py` `final()` is left at its 2 AWG copper (1,726 g at S). The later mass-gaps layer (`bom/mass_gaps.py`, `docs/MASS_GAPS.md`) states that final() is not changed and carries the 1/0 delta as an additive gap, and putting it into final() moved the S CoM off the +0.007 mm of Craig's 3:27 / 4:01 AM PT S balance. So the complete mass = final() + gaps includes this delta once.
- **Mass budget final() (unchanged by this entry, kg, low–high):** S 11.72–13.72, HD-S 13.09–15.25, M 12.80–14.96, HD-M 14.75–17.12, L 14.26–16.62, HD 15.41–17.91. With the gaps layer's 1/0 delta the complete mass is higher by the added-mass figures above; every size stays far under 27.2 kg.
- **BOM:** the BOM on main already lists the main-feed row as 1/0 AWG (BatteryCablesUSA S1/0BK stand-in) with the 2 AWG row marked SUPERSEDED and not in totals; not changed here.
- **For the fabricator:** the 1/0 AWG silicone wire and its price; tinned-copper 1/0 AWG ring lugs for the XT150 pigtail, K1 GV200, the MEGA holder and the bus-bar studs; a hydraulic crimper rated for 1/0 AWG; adhesive-lined heat-shrink for 1/0 AWG. The Nilight lug kit in the BOM covers 2–10 AWG only. Whether the XT150 and the MEGA holder accept 1/0 AWG is TBD.
- **Not edited (other owners):** `docs/POWER_6S.md` (203, 205), `docs/BUILDERS_GUIDE.md` (51, 76), `docs/FAB_GUIDE.md` (68), `docs/BENCH_PROCEDURES.md` (228) and `docs/POWER_DIST_FIT_OPTIONS.md` (34) still say the main feed is 2 AWG.

## 2026-12-10, 1:25 AM PT — MEGA fuse at the pack terminals on S and M (Jade's call for Craig's review, conservative)

- **Jade's call for Craig's review:** on **S and M** the pack now sits in the rear pod (Craig 12:36 AM PT, commit 53a38ac), so the **125 A MEGA fuse F0 is placed in the pod at the pack terminals**, ahead of K1 GV200. The unfused 1/0 AWG run from the pack terminals to F0 shrinks to **a few cm** (50 mm used, ESTIMATE) instead of the about 0.2–0.4 m co-located main feed. **HD-S keeps its pack in the pelvis**, so its unfused run stays about 0.3 m × s (322 mm). HD-M, L and HD are unchanged by this call.
- **Wire list:** `hardware/schematics/gen_interconnect.py` splits MAIN-FEED into **MAIN-UNFUSED** (pack → F0: S 50, HD-S 322, M 50, HD-M 368, L 390, HD 390 mm) and **MAIN-FUSED** (F0 → K1 → bus bars: S 250, M 295 mm; 0 listed for the pelvis-pack sizes, not separated, TBD). `hardware/schematics/harness_wirelist.csv` and the `docs/ELECTRONICS.md` section 11 tables are regenerated; `docs/ELECTRONICS.md` section 3 describes the call. Total 1/0 length and copper mass unchanged.
- **For the fabricator:** an in-pod MEGA holder position at the pack terminals on S and M, with 1/0 AWG lugs for it.

## 2026-12-10, 2:13 AM PT — Regen and dock job follow-ups (Jade; main 0d2d623)

- **Unfused run in the S and M pods: fused.** The note's "unfused 2 AWG run" is the main feed between the S/M pod pack and F0; it is 1/0 AWG since Craig's G-1 decision (1:09 AM PT). The 1:25 AM PT call puts the 125 A MEGA F0 in the pod at the pack terminals, so the unfused run is **50 mm** (few cm, ESTIMATE) instead of about 0.2–0.4 m. Loop resistance (supply + return, 1/0 AWG 53.49 mm²): 32 µΩ, **3.0 mV / 0.27 W at the 91.6 A bound** (0.3 m: 193 µΩ, 17.7 mV, 1.62 W). Faults past F0 are cleared by F0; a fault inside the 50 mm stub relies on the pack BMS (trip level and prospective short-circuit current TBD, `docs/SAFETY.md` H5). Written in `docs/ELECTRONICS.md` section 3.
- **Dock contacts:** `hardware/schematics/gen_interconnect.py`, `hardware/schematics/harness_wirelist.csv` and `hardware/schematics/unit1_interconnect.net` (CHARGE, DOCK-SENSE, J1, D2, FS2) now say **pod rear-face** contacts instead of "spine pogo" (`docs/CHARGING_DOCK.md`: contacts moved to the pod's rear face); the generated `docs/ELECTRONICS.md` tables and two prose mentions follow.
- **Pod depth tables:** `docs/FUSE_PCB.md` and `docs/POWER_DIST_FIT_OPTIONS.md` grown-pod tables updated to the current `grown_pod()` values at the 536 cm³ bank cap: **S 100.0 mm, M 80.4 mm, HD-S 74.2 mm**. The S pod is 30.0 mm deeper than the 70 mm torso; the flush fit comes from Craig's 1:40 AM PT S torso deepening, not from the bank cap.

## 2026-12-10, 2:25 AM PT — 125 A MEGA main fuse at S and M: in the pod at the pack terminals (Jade's call for Craig's review, conservative)

- **Jade's call:** at **S and M** the 125 A MEGA (F0) sits **in the rear pod at the pack terminals**, not in the pelvis. HD-S keeps its pack and F0 in the pelvis.
- **Unfused run (pack terminals → F0, 1/0 AWG since Craig's G-1 decision):** **50 mm** in the pod against **about 0.2–0.4 m** in the pelvis (POWER_6S section 10). Loop resistance (supply + return): 32 µΩ against 129–258 µΩ; at the 91.6 A bound 3.0 mV / 0.27 W against 11.8–23.6 mV / 1.1–2.2 W. A fault inside the unfused stub is not cleared by F0 and relies on the pack BMS; the packs' prospective short-circuit current is TBD (`docs/SAFETY.md` H5), so the shorter stub is the conservative choice.
- **Space:** MEGA + holder 98 cm³ (70 × 40 × 35 mm, GUESS) = **+4.8 mm pod depth at S, +3.8 mm at M** if not already in the pod demand. With the second series contactor the gaps layer has S 116.0 mm (torso 100.1) and M 93.3 mm (torso 80.5). Coordination: the backlog second-contactor study (`docs/CONTACTOR_FIT.md`, now on main) keeps the second contactor in the pod and makes the torso follow the pod (S 116.0, M 93.3 mm). With the MEGA added the pod is S 120.7 / M 97.1 mm, about 4.8 / 3.8 mm beyond that torso unless the MEGA is already in the pod demand. The unfused-length gain does not depend on that outcome.
- Written in `docs/ELECTRONICS.md` section 3. For the fabricator: in-pod MEGA holder position at the pack terminals on S and M.

## 2026-12-10, 4:19 AM PT — Craig's calls: TinyBMS slot about 1.0 mm spare at L and HD; HD-S and HD-M drawn in the pelvis bay (Jade)

**Craig's call (4:19 AM PT, from the 4:19 AM brackets):** (1) widen the TinyBMS slot in `cad/pelvis_bay.scad` at L and HD from 9.344 mm (spare 0.344 mm) to about 1.0 mm spare; (2) draw HD-S and HD-M in `cad/pelvis_bay.scad` with their current packs.

**Applied:**
- **L and HD slot:** the gap between the two converter decks along X is 1.344 mm (was 2.0). Outer bay, pack orientation (72 across, 48 deep), pack-to-deck gap (2 mm) and wall gaps (1 mm) unchanged. **Slot 10.000 mm, spare 1.000 mm** at L and HD. Bay height unchanged at 145.0 mm. Hip-relief keep unchanged (L pack 7.12, TinyBMS 2.24, decks 7.40; HD no relief).
- **HD-S drawn:** 6S1P build of 6 × P50B, 67.65 × 46.1 × 73.15 mm, about 450 g (ESTIMATE; Craig 11:43 PM PT), in the bay. The 12 converters sit in a 2 × 2 × 3 stack on top of the pack, flat on the 12.1 mm side (top 120.45 mm against the 123.1 mm bay). Slot **22.603 mm, spare 13.603**. Hip-relief keep pack 2.25, TinyBMS 0.61.
- **HD-M drawn:** Nexus 6S2P on end, 72 × 48 × 139 mm, as at L and HD (6S power entry: "HD-M stands it on end in the pelvis"; `docs/BMS_FIT_OPTIONS.md` and `bom/pelvis_packaging.py` still say Nexus-flat proposal). The 12 converters stand on end on the 33 mm side in one 12.1 mm column between the pack and the TinyBMS, 3 along Y × 4 levels (top 143.0 mm against the 145.0 mm bay). Slot **14.950 mm, spare 5.950**. Hip-relief keep pack 2.50, TinyBMS 1.03, decks 1.49.
- S and M unchanged: slot 11.559 / 2.559 and 24.356 / 15.356.
- Tests: new `test/test_pelvis_bay.py` renders all six sizes with `--hardwarnings` and checks the slot, bay height, relief keep and packs. Details: `docs/PELVIS_HOUSING.md` section 5.

**Jade's calls for Craig's review:** taking the 0.656 mm from the deck-to-deck X gap rather than growing the bay (growing it would move the side walls that set the shoulder pivots and start the thigh strips); the HD-S 2 × 2 × 3 flat stack on the pack and the HD-M single column of converters on end (the converter orientation on its 33 mm side is new; the maker's mounting orientation for the TDK i6A4W is not checked).

**Joint stops:** no limit changed. Flag for the joint-stops job: `sim/joint_stops.py` `bay_contents()` has no HD-S pack and models the L, HD and HD-M decks on top of the pack; the committed `relief_keep_mm` L 0.52 and HD-M 0.51 would read 2.24 and 1.03 on a re-run (already so on main before this change).

**Mass:** delta 0 g (no part added or removed).

**For the fabricator (never Craig):** the converter mounting orientation in the HD-S flat stack and the HD-M on-end column, the TinyBMS thickness tolerance in the 10.0 mm L / HD slot, and a fit check with real parts.


## 2026-12-10, 4:55 AM PT — Walking controller tightening pass (Craig's ask, 4:16 AM PT): timings and high-mass margins (Jade)

Controller-side levers only; no hardware change, no torque-limit raise, no stage at S, HD-S or M. Data in `sim/mujoco/tightening_results.json`, write-up in `docs/WALKING_CONTROLLER.md` ("Tightening pass"). Sim ESTIMATES.

- **90° turn, before → after (s):** S 0.774 → 0.619, HD-S 0.802 → 0.750, M 0.830 → 0.747, HD-M 0.856 → 0.768, L 0.882 → 0.750, HD 0.882 → 0.750 (spread 0.774–0.882 → 0.619–0.768; every size under its bar).
- **Slow walk:** cadence did not tighten at any size (5 % shorter step times fell); HD-M 0.210 → 0.206 m/s with settings that also hold at high mass.
- **High mass (HD-M, L, HD):** HD-M slow walk now holds at high mass (fell before). L and HD slow walk still fall at high mass, and the HD turn does not complete at high mass (before or after). Peak delivered torque stays 1.2–1.8 of the limit (implicit D term in braking), walk ZMP margin (5th percentile) under 1 mm, standing push recovery 0.19–0.22 m/s forward and 0.14–0.16 m/s backward (unchanged).

**Jade's calls for Craig's review:** turns set as fast as the full Basic run held (S at 0.619 s rather than near its 0.777 s bar), accepting less ZMP margin in the turn; HD-M walk retuned for high mass at a 0.004 m/s cost at mid mass.

**Needs Craig's OK:** nothing new (the L and HD high-mass walk and the HD high-mass turn stay open as controller work).

**For the fabricator (never Craig):** nothing.

## 2026-12-10, about 5:00 AM PT — Forearm loose ends: the longer forearms folded into final(), print manifest, SCALE.md and SPEC_SHEET (Jade)

Follow-up to the 3:10 AM PT entry (Craig's 2:53 AM PT pick: forearm lengthened at every size, 150° elbow kept). The backlog / mass job had finished, so its files were free.

- **Mass folded in.** `bom/mass_budget.py` `budget_final()` now adds the lengthened forearms (`stage(..., forearm=True)`, ladder step 10a), so `final()` and the sim total (`sim/sim_mass.py`, which builds on `budget_final()`) carry them. `sim/sim_mass.py` `lines_vs_budget()` got the matching line so the line-by-line sum still closes. Added per robot, both arms (ESTIMATE): S 77.7 g, HD-S 137.2, M 73.1, HD-M 123.3, L 58.6, HD 111.5.
- **Stale torso inputs fixed (parent's steer, 4:00 AM PT):** the accepted S torso is 116.0 mm (+97 g shell and skin against the 70 mm torso: shell +41 g, skin +55 g; `docs/TORSO_SHELL.md`). `bom/mass_gaps.py` `TORSO_D["S"]` 100.1 → 116.0 and `TORSO_S_G` (44.1, 81.9) → (67.9, 126.1) (±30 % of 97 g); `bom/build_bom.py` `FRX_TORSO[0]` 27 → 41 g and `SK[0]` 478 → 497 g (442 + 55). The BOM regenerated: S pro-rata $10,532.41 → $10,535.40, S whole packs $10,740.00 → $10,743.00; the S complete high end is 15.19 kg (was 15.07). HD-S and M torso shell deltas (+44 g, +31 g, `docs/TORSO_SHELL.md`) are still in no total; not asked for here.
- **Published figures, final(), kg low–high (was):** S 11.80–13.80 (11.72–13.72), HD-S 13.23–15.38 (13.09–15.25), M 12.87–15.04 (12.80–14.96), HD-M 14.87–17.25 (14.75–17.12), L 14.32–16.68 (14.26–16.62), HD 15.52–18.02 (15.41–17.91).
- **Complete design (final() + gaps, `docs/MASS_GAPS.md`), kg low–high (was high end):** S 12.46–15.19 (15.07), HD-S 13.64–16.12 (15.98), M 13.48–16.33 (16.26), HD-M 15.30–18.01 (17.89), L 14.76–17.46 (17.40), HD 15.96–18.80 (18.68). Smallest margin to the 27.2 kg cap at the complete high end: 8.40 kg (HD). The cap is not in question.
- **Regenerated by their generators:** SYSTEMS_SPEC section 12, SIM_MASS, MASS_GAPS, and the regen-braking, torso-shell, pelvis-packaging and contactor-fit blocks (each quotes a mass or CoM from the budget). `sim/mujoco/mass_com.json` re-run. Hand-edited (minimal): SPEC_SHEET (mass row, complete high ends, forearm Open row), SIZE_LADDER_PROPOSAL (size table), README (two mass lines), SCALE.md (the forearm length line and the torque-table note).
- **Tests whose expected values changed, with the reason (the longer forearms):** `test_mass_gaps.py` pinned final() (S 11.72–13.72 ... HD 15.41–17.91) → new final(); `test_mass.py` copper test compared `budget_final` with a `stage(..., cu_factor=0.5)` that did not carry the forearms, so the comparison now passes `forearm=True` on both sides; `test_contactor_fit.py` S CoM bounds moved about 0.1 mm forward (symmetric case −3.9 → −3.8, fixed pod −1.2 → −1.1), because the forearm mass sits in the arms forward of the ankle axis.
- **Print manifest:** `tools/print_manifest.py` gained a "Forearm" row (straight section with three STS3032 pockets, qty 2) and was re-measured (`--write`). The elbow tongue, wrist hinge and conduit are not drawn, so the volume is an envelope.
- **Doc corrections:** `docs/SCALE.md` no longer says the forearm "stays at the 110 mm built length"; SPEC_SHEET's Open row no longer says "forearm cannot hold three servos".

- **M skin kit against the 910 g kit line (flagged in the S-picks "still stale" note as 918 g, +$37.50):** not reproduced. `bom/build_bom.py` `SK` is S 497, M 583, L 747, HD 1099, HD-S 752, HD-M 975 g; with the +20 % waste the BOM uses, M is 699.6 g, one 0.91 kg (910 g) trial kit. The nearest size to the line is HD-S at 902.4 g, still under it. No skin-kit cost step at M.
- **S standing CoM after the torso input fix:** with the S pod contents centroid 7.5 mm forward (Craig 3:27 AM PT), the dock-convention case (pod stays at the pelvis-bay back wall) is +0.13 mm from the ankle axis (it was +0.08 mm at the 100.1 mm torso): the +34 g extra of torso shell and skin sits in front of the ankle axis. The symmetric-growth convention is -4.0 mm (was -2.6 mm). Test bounds widened from 0.1 to 0.2 mm with this reason.
- **README layout:** `docs/SKIN_OUTSIDE_MODEL.md` and `docs/TORSO_VENTS.md` (backlog 134 + 132, 6257775) were missing from the README repository layout, which failed `test_sweep::test_readme_layout_lists_everything` on main before this work; both are listed now.

**Jade's calls for Craig's review:** in the sim model the printed part of the forearm mass sits in the forearm body; the skin and sheath part of it is spread by the budget reconciliation, so a few grams of those lines sit in the torso lump.

**For the fabricator:** the forearm print orientation and supports, and the servo insertion path (side cover or end plate) are the fabricator's.

## 2026-12-10, about 5:00 AM PT — HD-M "Nexus-flat proposal" wording, and the M skin kit against the 910 g line (Jade)

- **HD-M wording brought up to current.** `bom/pelvis_packaging.py` (`EXTRA` comment and the generated TinyBMS slot note in `docs/SYSTEMS_SPEC.md`) and `docs/BMS_FIT_OPTIONS.md` called HD-M a "Nexus-flat proposal". HD-S and HD-M are adopted sizes (Craig, 2026-12-09 11:58 PM PT), and in the 6S system HD-M carries the Nexus 6S2P on end in the pelvis bay (72 mm across, 145.0 mm core set). The `EXTRA` `pack_w` 93.0 is kept as the 4S record because `slot()` and `test_packaging.py` pin it; the current 6S slot is `slot6()` (HD-M 31.0 mm, 22.0 mm spare after the 9 mm TinyBMS). `docs/BMS_FIT_OPTIONS.md` got a dated update note; its 4S rows stay as the record.
- **HD-S and HD-M in `cad/pelvis_bay.scad`:** not touched here (a separate job edited that file); that job drew HD-S with the 6S1P build and HD-M with the Nexus 6S2P on end (87ce509, Craig's calls 4:19 AM PT), so this item is no longer open.
- **Craig's call, 4:19 AM PT: trim the M skin kit back under the 910 g cliff (said to be 918 g, +$37.50). Not applied: the generator does not show 918 g.** `bom/build_bom.py` `SK` M is 583 g (Standard class, `sim/variants.py` `skin_g`); with the +20 % waste the BOM uses, M needs 699.6 g, one 0.91 kg trial kit ($37.50). Adding the skin over the lengthened forearms (M +28.9 g, `bom/arm_wrist.py`) gives 734.3 g. No reading of the generators reaches 918 g at M; the nearest size to the line is HD-S at 902.4 g. A skin trim would thin or shorten M skin panels with no measured overrun to fix, so none was made. If 918 g came from another source, it needs to be named before any trim.

## 2026-12-10, 4:43 AM PT — Craig's call: 125 A MEGA F0 in the pod at the pack terminals on S and M; 1/0 AWG copper delta stays in the mass-gaps layer (Jade)

**Craig's call (4:43 AM PT, Dec 10 2026, relayed by the parent):**

1. **MEGA position:** the **125 A MEGA F0 sits in the pod at the pack terminals on S and M**; **HD-S keeps F0 in the pelvis**. This upgrades the earlier Jade's call for Craig's review (1:25 and 2:25 AM PT entries above) to Craig's call. Order from the pack: pack → F0 → K1 (GV200) → bus bar, on **1/0 AWG** (Craig's G-1, 1:09 AM PT). The unfused 1/0 run on S and M is 50 mm (ESTIMATE).
2. **Mass accounting:** the **1/0 AWG copper delta stays in the mass-gaps layer** (`bom/mass_gaps.py`, `docs/MASS_GAPS.md`), **not in `bom/mass_budget.py` `final()`**, until a future mass re-baseline that redoes the S CoM. Added copper, bare (ESTIMATE): S +107, HD-S +115, M +123, HD-M +131, L +139, HD +139 g.

**Records updated:** the two "Jade's call for Craig's review" MEGA-position bullets in `docs/ELECTRONICS.md` section 3 now read "Craig's call, 4:43 AM PT"; `docs/OPEN_FLAGS.md` B5 marks the MEGA fuse location resolved. The 2 AWG main-feed sweep in `docs/POWER_6S.md`, `docs/BUILDERS_GUIDE.md`, `docs/FAB_GUIDE.md`, `docs/BENCH_PROCEDURES.md` and `docs/POWER_DIST_FIT_OPTIONS.md` says 1/0 AWG, 125 A MEGA, pack → F0 → K1.

**For the fabricator:** in-pod MEGA holder position at the pack terminals on S and M, with 1/0 AWG lugs.


## 2026-12-10, 5:06 AM PT — Craig's calls on the walking controller (Jade logging)

**Craig's call:**

- (a) Keep pushing walk speed through the controller; the Basic slow-walk bar is not lowered.
- (b) The 2.5:1 geared ankle stage stays off at S, HD-S and M (stage envelopes overlap at the stance width: −21.4 / −13.2 / −5.0 mm). Closes the needs-OK item of the 4:30 AM PT walking-controller entry.
- (c) The next walking round runs with the S knee assist spring at 1.5 N·m (stance). The S spring in the spec, joint/firmware files and docs is updated only if the run with 1.5 N·m is at least as good as with 0.95 N·m; reported either way.
- (d) A hip-lean forward-reach check is run first; Craig then decides the reach bar. The reach test definition is not changed.

Work that follows: trailing-heel rise (toe-off) in `sim/mujoco/dcm_walk.py`, the step-length dial re-run at S, and the hip-lean reach check (`docs/WALKING_CONTROLLER.md`).

## 2026-12-10, about 5:10 AM PT — Joint-stop content model synced to the pelvis-bay CAD at 87ce509 (Jade)

**Follow-up to the 4:19 AM PT pelvis-bay calls.** `sim/joint_stops.py` `bay_contents()` now reads the bay as `cad/pelvis_bay.scad` draws it: the HD-S 6S1P pack (`hds_pack`, 67.65 × 46.1 × 73.15) with its 2 × 2 × 3 flat converter stack on top of the pack; the HD-M 12.1 mm column of converters on end (3 along Y × 4 levels, on the floor, 2 mm off the rear wall); the L and HD decks beside the pack on the floor (deck-to-deck X gap 1.344). S and M unchanged.

**Regenerated:** `docs/joint_stops_HD-S.json`, `docs/joint_stops_HD-M.json`, `docs/joint_stops_L.json`, `docs/joint_stops_HD.json`, `docs/JOINT_STOPS.md`. `cad/joint_stops_data.scad` and `firmware/include/joint_limits.h` did not change.

**Soft limits:** none changed at any size. Hip flexion soft with the relief stays 103 / 96 / 101 / 92.5 / 98 / 91°.

**Hip-relief keep (least wall-less distance to a content corner, ≥ 0.5):** HD-M 0.51 → 1.03, L 0.52 → 2.24; S 0.73, HD-S 0.61, M 0.71, HD none unchanged. The HD-M and L change comes from the 6S2P Nexus on end (48 deep) drawn in `cd12899`, which the unmodified joint-stops code already computed; the committed files were stale.

**120° relief conflicts (parked item, cuts unchanged):** HD-S TinyBMS 23.5, decks 22.7 → pack 16.8, TinyBMS 23.5. HD-M pack 21.2, TinyBMS 19.7 → pack 15.4, TinyBMS 19.7, decks 18.3. L pack 17.6, TinyBMS 15.9 → pack 11.0, TinyBMS 15.9, decks 10.7. HD pack 22.6, TinyBMS 21.1 → pack 16.9, TinyBMS 21.1, decks 16.6. S and M unchanged. The pack-depth part of the HD-M, L and HD change also predates the sync (same `cd12899` cause).

**Flag (not applied):** `--design` now gives a deeper applied relief at HD-M (10°, 10.08 × 1.78 mm; stored 10°, 7.2 × 1.27) and L (45°, 13.44 × 13.44; stored 35°, 10.46 × 7.32), also on the unmodified code. The applied `HIP_RELIEF` and the approved hip-flexion limits are left as they are.

## 2026-12-10, about 5:45 AM PT — Heel lift, S knee spring 1.5 vs 0.95, hip-lean reach (Jade)

Follow-up to Craig's 5:06 AM PT calls. All numbers are MuJoCo sim ESTIMATES; details in `docs/WALKING_CONTROLLER.md` (sections "Heel lift" and "Hip-lean forward reach"), data in `sim/mujoco/heel_lift_results.json` and `sim/mujoco/hip_lean_reach.json`.

**Heel lift (call a, controller only).** Trailing-heel rise about the toe line added to `sim/mujoco/dcm_walk.py` (`heel_deg` 0 by default, so every existing run is unchanged). 20° dorsiflexion stop kept, no torque-limit raise, no new hardware, stricter fall check (feet under 30% of weight for 0.1 s). Result at S, stock ankle, 1.5 N·m knee: no improvement. Step-length dial 6 / 7.5 / 8 / 10 / 12 / 13 cm: flat 0.203 / 0.196 / fell ×4; heel 15° 0.199 / fell ×5; heel 8° fell at every point; the 6→13 cm switch fell in every case. Cadence ×0.9 and ×0.8 with heel lift fell everywhere. The best hold stays 0.203 m/s at 6 cm (flat), against the 0.483 m/s bar and the old 7.5 cm 0.197 m/s. Not ported to the other five sizes, since the brief made that conditional on S improving.
- Jade's call for Craig's review: the rise runs in double support only, because a single-support heel rise at S needs about 5.07 N·m at the ankle against the 4.90 N·m stall (estimate).

**S knee spring (call c).** 1.5 N·m is not at least as good as 0.95: with the Basic S gains, the slow walk fell after 7 of 10 steps and the 90° turn fell with 1.5, while both held with 0.95 (0.210 m/s walk). Retuned at 1.5, the dial walk is no faster (0.203 m/s). The S spring stays at 0.95 N·m; no change to the spec, joint or firmware files. `dcm_basic.py --knee-spring` was added for the comparison.

**Hip-lean reach (call d).** No size reaches its bar. Static bound with the 45° tilt rule: 0.089 / 0.089 / 0.097 / 0.086 / 0.089 / 0.090 m (S / HD-S / M / HD-M / L / HD) against 0.109 / 0.118 / 0.126 / 0.134 / 0.142 / 0.142 m. Without the tilt rule (informative only): 0.104 / 0.104 / 0.113 / 0.094 / 0.093 / 0.090 m. Limiters: the CoM reaching the foot front edge at S, HD-S and M; ankle stall and static hip pitch torque over its 5.72 N·m stall at HD-M, L and HD. The reach test definition is unchanged.
- Needs Craig (pick one; Jade recommends 1):
  1. Set the Basic reach bar to what the body reaches now (about 0.085–0.095 m).
  2. Keep the bar and change the geometry: a longer forefoot and a longer arm or a shoulder placed further forward.

## 2026-12-10, about 6:00 AM PT — Whole-body movement audit, Parts 1-2 (Jade)

Craig's 5:10 AM PT ask (one audit of every movement at all six sizes against an average adult scaled to each size), staged in three parts (Craig, 5:11 AM PT). Write-up `docs/BODY_AUDIT.md`, code and results in `sim/audit/`. All numbers are sim or analytic ESTIMATES.

- Jade's call for Craig's review: human scaling for the audit follows `sim/mujoco/basic_report.py` (k = H / 1740 mm; lengths × k, angles unchanged, times and speeds × √k) and adds forces × (robot mass / human mass) and torques × (robot mass / human mass) × k, with the human mass 84.1 kg (CDC FastStats, US adults 20+, 2021–2023, mean of men and women). The geometric k² force bar is shown as information only.
- Jade's call for Craig's review: the camera field of view is derived from the stand-in Arducam IMX219's 62.2° diagonal (`bom/build_bom.py`) as 51.5° × 39.8° for a 4:3 full-sensor readout; the eyes do not carry the camera, so they add no field of regard.
- Jade's call for Craig's review (easy fix, sim bug): `sim/mujoco/intermediate_tier.py` squat report printed "knee limit nan" when the first pelvis drop fell. `knee_limit_deg` is now set before the loop. Before: nan. After: 135° (the model's knee limit). The S squat case was re-run: same result (fell at the 4 cm drop), and the limit now prints. No results file of that tier was regenerated.
- No soft limit, head-yaw limit or CAD dimension was changed. Head yaw ±80° would need the 65° hard stop moved, which is a joint-stop decision, so it is listed as a pick for Craig in `docs/BODY_AUDIT.md`, not applied.
- Finding for the walking job (controller, not changed here): on the current models (after the forearm and torso mass fold), the slow walk at HD-M, L and HD loses foot support at the final stop at mid mass, and HD falls in the 90° turn on the stock ankle.

## 2026-12-10 5:33 AM PT — Craig's call: dance routine parked (Jade)

Craig's call: the dance routine is parked as a later-phase motion goal (side-step groove, arm waves, head bob, spins later). It starts after Basic walking passes. No design work yet. Logged as `docs/OPEN_FLAGS.md` E15.

## 2026-12-10, 5:42 AM PT — Craig's answers to the eight whole-body audit picks; 5:54 AM PT — the hybrid foot (Jade, logged about 6:45 AM PT)

Craig's calls on the picks of `docs/BODY_AUDIT.md` (his words in quotes):

1. **Ankle: "Open the design"** (more pitch torque, dorsiflexion past 20°). Study `docs/ANKLE_REDESIGN_STUDY.md` (`bom/ankle_redesign_study.py`, data `sim/audit/ankle_redesign_results.json`). **No spec, stop, CAD or mass value changed;** the stock STS3250 ankle and the 20° stop stay until Craig picks. Results (ESTIMATES, complete-design high mass): a single-support heel rise needs 6.08 / 6.95 / 7.51 / 8.83 / 9.11 / 9.80 N·m (S / HD-S / M / HD-M / L / HD, with both feet's silicone skin added; the walking job's 5.07 N·m is the S sim mid mass); the stock 4.90 N·m stall gives 0.50-0.81 of it. The 2.5:1 stage on pitch (11.65 N·m, +374 g per robot) gives 1.17-1.87 ×; an XM540-W270-T class direct pitch (10.27 N·m, +181 g) 1.04-1.67 ×; MX-64AT, XH540 and AK45-10 do not lift the heel above S; a parallel push-off spring alone overpowers the motor at a deeper stop at every size. Dorsiflexion: 25° fits every size with the P plate top raised; 30° needs the plate top +3.25 mm and the crossbar +0.0-1.3 mm (toe spring 66.1 N, under 72 N). New picks (`docs/OPEN_FLAGS.md` D6-D8): **[stage on pitch at all six sizes]**, **[accept the 1.17 × HD margin; bench A1]**, **[30° contact stop, 28° soft]**.
   - Jade's call for Craig's review: the torque target is stall ≥ 1.2 × the single-support heel-rise torque at the complete-design high mass.
2. **Hip actuators: "Hold until bench tested."** Logged (`docs/OPEN_FLAGS.md` E17); no change.
3. **Squat: "Controller first."** The heels-up squat mode goes to the walking-controller job (Craig told it). Nothing changed here.
4. **Elbow: "Upgrade."** Study `docs/ELBOW_UPGRADE_STUDY.md` (`bom/elbow_upgrade_study.py`). Class: **STS3250** (Jade's call for Craig's review; the only candidate in `sim/mujoco/servos.py` that fits the drawn elbow pocket, the same Feetech case). Own-forearm hold ÷ continuous 0.99-2.36 → 0.25-0.59 (continuous margin 0.42-1.01 → 1.69-4.03 ×; target 1.5 ×, Jade's call); stall ÷ human-scaled elbow torque 0.37-0.64 → 1.13-1.93; continuous payload at the grip 0 → 0.31-0.66 kg. Mass +39.0 g per robot (2 × (74.5 − 55.0) g), CoM +0.02 to +0.05 mm.
   - Applied: `bom/mass_gaps.py` gap line "Elbow servos STS3250 class" (+39.0 g, location "elbow"), `docs/MASS_GAPS.md` regenerated (complete design high end S 15.19 → 15.23, HD-S 16.12 → 16.16, M 16.33 → 16.37, HD-M 18.01 → 18.05, L 17.46 → 17.50, HD 18.80 → 18.83 kg; smallest cap margin 8.37 kg at HD). `bom/contactor_study.py` places the elbow line at the spine axis; `docs/CONTACTOR_FIT.md` regenerated (S CoM with the layout move +0.1 → +0.2 mm). `test/test_mass_gaps.py` accepts the "elbow" location. `final()` and the sim mass are unchanged (the gap layer keeps running sims' mass).
   - Not changed (follow-ups for their owners): the STS3250 is a 12 V part, so the elbows move from the 6 V arm branch to a 12 V STS line (+2 × 4.2 A stall on 12 V, −2 × 2.5 A on 6 V); `firmware/include/servo_map.h` IDs 57 / 64; `sim/mujoco/build_model.py` elbow servo key at the next model rebuild; the BOM row.
5. **Reach bar: "What the body reaches now."** `sim/mujoco/baselines.py` `BASIC_REACH_BAR_M` (with `basic_reach_bar_m()`): S 0.0875, HD-S 0.0871, M 0.0943, HD-M 0.0882, L 0.0937, HD 0.0887 m, the audit's static bound under the Basic 45° tilt rule (`sim/mujoco/reach_bound.json` `tilt_limit_45`, lean 42.5°), rounded to 0.1 mm (Jade's call for Craig's review). The human 0.424 m × H / 1740 stays the later-tier goal (`BASIC["forward_reach"]` unchanged). `sim/mujoco/basic_report.py` and `sim/audit/body_audit_report.py` use the new bar; `test/test_audit_picks.py` checks it. The committed controller runs reach 0.78-0.96 of the new bar (controller gap). Not changed (walking job's files): `sim/mujoco/dcm_basic.py` `bars()` / `verdicts()`, `sim/mujoco/reach_bound.py`, `sim/mujoco/walking_controller_results.json`, `sim/mujoco/hip_lean_reach.json`, `docs/WALKING_CONTROLLER.md`; the older `sim/mujoco/basic_results*.md` (balance controller) are historical and not regenerated.
6. **Camera: "Yes."** Spec: at least 120° horizontal FOV, in `docs/HEAD_DESIGN.md` section 4 and `docs/SYSTEMS_SPEC.md` section 6. Look radius (`sim/audit/upper_body.py`, `docs/BODY_AUDIT.md`): horizontal 0.54 → 0.75 of human, vertical 0.58 → 0.79.
   - Jade's call for Craig's review: the vertical FOV with the spec camera is taken as 88.5° (16:9 rectilinear at 120° horizontal, the lower of the common readouts).
7. **Head yaw ±80°: "Not now but later."** On the later-phase list (`docs/OPEN_FLAGS.md` E13, E19); the 65° hard stop is unchanged.
8. **Deeper hip reliefs at HD-M and L: "Hold it."** `docs/OPEN_FLAGS.md` E20; no change.

**The foot (Craig, 5:53 and 5:54 AM PT).** The skeletal foot is a **hybrid**: a curved carbon leaf-spring keel, a wide forefoot for lateral balance, and a passive windlass toe joint (a plantar cable tightens as the toes dorsiflex at push-off and stiffens the foot like an arch). It sits inside a silicone doll-like foot skin anchored at the heel, midfoot and toes so the skin does not slide. Skin thickness and mass are TBD. This settles the earlier "passive toe hinge if rigid plate" flag (`docs/OPEN_FLAGS.md` E24). The ankle study assumes this foot (its section 1b): the windlass-stiffened foot keeps the heel-rise torque need (whole robot over the toe line); the keel's rollover lowers the walking dorsiflexion need but not the squat need, so the stop pick is set by the squat; the leaf-spring return is not counted (layup TBD). No foot CAD exists yet.
- Jade's call for Craig's review (parent relay 6:05 AM PT, from Craig's "thick enough to be like a person"): the silicone foot-skin thickness matches human plantar soft tissue, scaled by k = H / 1740: heel pad about 18 mm, forefoot and toe sole about 10 mm, top of the foot about 3-5 mm (4 mm used), so S 4.6 / 2.6 / 1.0 mm up to L and HD 6.0 / 3.4 / 1.3 mm. Density 1.07 g/cm³ (Dragon Skin 10, the repo's sourced value in `docs/COMPONENT_DATA.md`). Mass per foot 19.4 / 24.2 / 29.5 / 35.7 / 42.8 / 42.8 g; swing inertia about the knee 235-876 × 10⁻⁶ kg·m² per foot (point mass at the shank end). All ESTIMATES. The ankle study counts both feet's skin in every torque, mass and CoM figure (it may overlap the body skin line of the budget, which has no separate foot share; conservative). Not added to `bom/mass_gaps.py`.

**For the fabricator:** the STS3250-class elbow part and the 12 V run to the elbows; the wide-angle camera part (≥ 120° horizontal) and its module drawing for the brow slot; the hip-servo continuous-torque bench; if D6-D8 are taken, the stage parts of `docs/ANKLE_STAGE.md`; the hybrid foot's keel material and layup, windlass cable part and skin-anchor hardware.

**Walk mode, round 2 (Jade, 6:50 AM PT, Dec 10 2026).** Sim-side only; no hardware, CAD, firmware-limit or mass-model file changed. Write-up `docs/WALK_MODE_FOOT_SKIN.md`.
- Craig's 6:31 AM PT adoption reflected in walk mode: the proposed ankle (2.5:1 stage, +374 g per robot, 30° hard stop) is the walk-mode default at every size, with the 28° soft limit applied in the controller (`dcm_walk.adopt_foot_pads`); the stock ankle is a comparison case only.
- Jade's call for Craig's review: the silicone foot pads are modeled as soft contact (MuJoCo solref from K = E·A/t, E 0.4 MPa ESTIMATE, damping ratio 1.0) calibrated to a stiffer setting than the estimate (about 2-4×), because softer contact made standing unstable; impact peaks are read at the 10 ms control tick and under-read.
- Jade's call for Craig's review: per-size skin and ankle comparisons run on the rigid keel (no plantar silicone) so they are not mixed with the sole-softness effect; the foot-skin sweep is at S only because it showed no clear trend.
- Jade's call for Craig's review: the walk-mode evaluation uses the search's knee-spring convention (model spring × kneeT / 0.95); non-S results from before this fix were re-run.
- Jade's call for Craig's review: the full silicone body is a human-outline fill per segment (ellipse of human depth/width aspect around the segment envelope, plus a soft layer of human subcutaneous thickness × H/1740) at 1.07 g/cm³; joint sleeves are silicone tubes (E 0.2 MPa ESTIMATE) as tendons at the standing pose.
- Needs Craig: foot-skin thickness [1× human-scaled baseline]; ball of the foot and oblique toe break [adopt both]; full silicone body [keep the current skin as the baseline, full body as an option].
- Flag for the sim job: `sim/mujoco/build_model.py` places the big toe on the lateral side of each foot (comment says medial).

**Walk-mode picks (Craig, 7:21 AM PT, Dec 10 2026; relayed by the parent).** Craig approved the four bracketed picks of `docs/WALK_MODE_FOOT_SKIN.md` section 7:
1. Foot skin: the 1× human-scaled baseline (heel / sole / top mm: S 4.6 / 2.6 / 1.0, HD-S 5.0 / 2.8 / 1.1, M 5.3 / 3.0 / 1.2, HD-M 5.7 / 3.2 / 1.3, L 6.0 / 3.4 / 1.3, HD 6.0 / 3.4 / 1.3; Dragon Skin 10).
2. Ball-of-foot pad and oblique toe hinge (28° from transverse, longer on the big-toe side): adopted.
3. The current skin is the baseline; the full silicone body is an option.
4. Joint sleeves at the hips, knees and ankles: pleated or slack (no tight-tube stretch penalty inside the range).
- Applied sim-side (Jade): `sim/mujoco/walk_mode_model.py` defaults are now the 1× foot skin with the ball pad and the oblique hinge; the flat-forefoot / square-hinge and rigid-keel cases stay as comparisons. Pleated sleeves are modeled at 10 % of the tight-tube stiffness inside the range (ESTIMATE, `pleat_k_frac`); shoulders, elbows and the waist keep the plain sleeve. The full-body silicone density is set to the sourced 1.07 g/cm³ (was 1.1).
- STS3250-class elbow in the sim (Jade, sim-side): `sim/mujoco/build_model.py` now puts the STS3250 on the elbow joints (12 V figures: 4.90 N·m stall, 75 rpm), the follow-up listed under Craig's 5:42 pick 4. The sim total stays pinned to `sim/sim_mass.py`, which does not carry the +39 g gap line of `bom/mass_gaps.py` yet, so the walk-mode models add it at the elbows (`sim/mujoco/walk_mode_model.py` `elbow_gap_kg`, to be set to 0 when the mass model carries it). Flag for the JAD-79 job: add the elbow line to `sim/sim_mass.py`.
- Not changed here: CAD, firmware limits and the mass model (JAD-79 job). For the fabricator: pleated sleeve moulds and the ball pad / oblique hinge parts once drawn.

## 2026-12-10, 6:31 AM PT — Craig's ankle picks A1–A3 applied; 6:34 AM PT — jumping jacks parked (Jade, logged about 7:40 AM PT)

**Craig's calls (parent relay, 6:31 AM PT), on the three picks of `docs/ANKLE_REDESIGN_STUDY.md` section 6 (`docs/OPEN_FLAGS.md` D6–D8, now E25–E27):**
1. **A1: the 2.5:1 gear stage on the ankle pitch servo at all six sizes** (study option B; roll stays direct). **This reverses his 5:06 AM PT call** that kept S, HD-S and M on the stock ankle, and it changes an approved spec (the stock STS3250 ankle) by his explicit call.
2. **A2: accept HD at 1.17× the heel-rise torque against the 1.20 target, and bench-test the stage's real efficiency first** (`docs/BENCH_PROCEDURES.md` B44: η ≥ 0.92, output stall ≥ 9.99 N·m at HD; η ≥ 0.92 gives about 1.13×, break-even η ≈ 0.815).
3. **A3: a 30° dorsiflexion hard stop (bumper contact) with a 28° firmware soft limit, at all sizes.** This also changes an approved spec (the 20° stop of the 11:45 PM PT drawing) by his explicit call.

**Applied:**
- CAD (`cad/ankle_joint.scad`): `dorsi_deg = 30.0`; rigid stop 34.34°; the P mount plate top rises 3.25 mm to keep the 0.96 mm wall over the pocket end; the fork crossbar and the shank interface plane rise **4.56 mm at every size** (the study estimated +0.0–1.3 mm; 3.0 mm collides at every size and 4.0 mm clears only S and HD-S). Shank interface plane now S 100.31, HD-S 107.73, M 103.31, HD-M 111.55, L 106.31, HD 113.46 mm. All clearance checks clear at all six sizes at −30° and −34.34° and at every roll; the rigid parts meet at −36° as intended (`docs/ANKLE_JOINT.md` sections 3 and 14.1). Rendered with `openscad --hardwarnings`.
- The stage is **reserved, not drawn** (`stage_mode="pitch"`): its keep-out overlaps the fork (5.2–26.7 cm³ over the pitch range), the cradle (13.8–26.2 cm³), the roll servo (up to 3.7 cm³ at 15° eversion) and the heel base (up to 1.1 cm³) at every size; ground and foot are clear. Not forced into the drawing; how to package it is a new pick for Craig (`docs/OPEN_FLAGS.md` D9).
- Firmware: `ANKLE_PITCH_SOFT_DEG = {-28, 48}` and `ANKLE_ROLL_SOFT_DEG = {-33, 13}` in `firmware/include/joint_limits.h`. `sim/joint_stops.py` ankle note and the six `docs/joint_stops_<size>.json` regenerated, `docs/JOINT_STOPS.md` regenerated.
- Mass: +374 g per robot (187 g per stage, ESTIMATE) in `sim/sim_mass.py` and so in `final()`. final() now S 12.18–14.17, HD-S 13.60–15.76, M 13.24–15.41, HD-M 15.24–17.62, L 14.69–17.06, HD 15.90–18.39 kg; with the undrawn items (`docs/MASS_GAPS.md`) the high ends are S 15.61, HD-S 16.53, M 16.75, HD-M 18.42, L 17.87, HD 19.21 kg, margins to the 27.2 kg cap 11.59 / 10.67 / 10.45 / 8.78 / 9.33 / 7.99 kg. Whole-robot CoM 4.5–5.4 mm lower and within ±0.15 mm fore-aft (`sim/mujoco/mass_com.json`).
- BOM: the stage rows are now 2 per robot at all sizes (2 pinions, 2 output gears, 6 × 688ZZ; stock KHK gears as the price reference), +$133.39 per robot: S $10,668.79, M $10,712.19, L $11,005.99, HD $11,132.54, HD-S $10,730.74, HD-M $11,057.58 (pro-rata). Custom stage parts stay TBD.
- Docs: `docs/ANKLE_JOINT.md` (status, sections 2, 3, new 14), `docs/ANKLE_STAGE.md` and `cad/ankle_stage.scad` status, `docs/ANKLE_REDESIGN_STUDY.md` status, `docs/SYSTEMS_SPEC.md`, `docs/SPEC_SHEET.md`, `docs/SIZE_LADDER_PROPOSAL.md`, README, the regenerated mass docs.
- **Interference made worse (needs Craig, `docs/OPEN_FLAGS.md` D10):** with the shank plane 4.56 mm higher the undrawn knee yoke reaches past it by S 19.49, HD-S 20.41, M 6.39, HD-M 8.40 and HD 2.16 mm (L 7.24 mm clear); it was S 14.93, HD-S 15.85, M 1.83, HD-M 3.84 past and L, HD clear (E10).
- Jade's calls for Craig's review: the stage mass is placed at the pitch-axis height on the shank in the mass model; the firmware ankle soft limits are hand-added constants beside the generated tables; the fork and cradle growth from the higher crossbar (+6 to +10 g per robot, ESTIMATE) is listed but not added to `final()`.
- **Not done here; flagged for the sim and walking job (JAD-74), whose files I did not edit:** (1) `sim/mujoco/build_model.py` ROM `ankle_dorsi` is still 20 (set it to 30; `test/test_ankle_joint.py` accepts 20 or 30 until then); (2) **possible double count of the +0.374 kg stage:** `sim/sim_mass.py` `total_kg()` now includes it (PITCH_STAGE_G) and `sim/mujoco/build_model.py` reconciles every model to that total, while `sim/mujoco/walk_mode_model.py` adds `prop_ankle_stage_kg` = 0.374 on top and the `--ankle geared` branch of `sim/mujoco/build_model.py` adds two stages per leg on top; with this change any sim model that adds the pitch stage separately counts it twice (the walking job said it is already fixing an HD double count: drop its own +0.374 kg, or the geared branch's pitch stage, now that the base has it); (3) a pitch-only geared actuator mode (the default is still stock) and rebuilding the committed `sim/mujoco/unit1_*.xml`; (4) the toe-tendon sheath table in `sim/unit1_sim.py` (still 20°; its worst case is the 50° plantar row, so the result does not change); (5) `sim/mujoco/mass_com.json` was regenerated here from the new mass model and may be regenerated again by the sim job.

**Jumping jacks (Craig, 6:34 AM PT).** Parked as a later-phase motion goal beside the dance routine (`docs/OPEN_FLAGS.md` E15, E28); it starts only after Basic walking passes. Craig's stated ambition is for Unit-1 to eventually "do more than any human ever could". No design work yet. Note for that phase: jumping needs flight phases, landing impact absorption, and much higher leg peak torque and power than walking, which is an actuator-class question for that phase.

**For the fabricator:** the pitch-stage parts at all six sizes (one per ankle; `docs/ANKLE_STAGE.md` section 9, `docs/OPEN_FLAGS.md` C5) and bench B44 before the stage is built into a robot.

## 2026-12-10, 7:26 AM PT — Chore roadmap picks (Craig; logged by Jade about 8:05 AM PT)

**Chore roadmap picks (Craig, 7:26 AM PT, Dec 10 2026: "Go with yours" to all seven).** Source: the chore roadmap Page (laundry, breakfast and mowing), section "Decided design picks". Design and spec decisions only; no hardware, CAD, firmware, sim or mass-model file changed.

1. **Reach:** laundry and breakfast are planned around a chore station or step-up platform at the L and HD sizes, settled after a Phase 1 reach study. A larger size class above 600 mm is opened only if that study fails. Basis: overhead grip reach 654-831 mm against a 981 mm washer top and a 914 mm counter.
2. **Mowing:** supervise a robotic mower first. Pushing a standard push mower (25.5-33.1 kg, handle about 973 mm) needs a robot taller than the handle and heavier than the mower.
3. **Hands:** keep the tendon-driven hands with servos in the torso. Add fingertip touch and force sensing, key pinch and thumb opposition first. Bench B23 and B26 judge the hand.
4. **Protection:** splash-resistant limbs through replaceable sleeves, with a sealed and serviceable core; no submersion rating; no mowing in rain.
5. **Session length:** chore sessions of 30 minutes or less, with dock and cool-down between them, matching the existing 30 min powered-session cap. Revisit active cooling once bench thermal data exists.
6. **Task AI:** LOCAL profile on the home network for chores; TRAVEL stays deferred (OPEN_FLAGS D1).
7. **Breakfast staging:** cold items, toaster and pouring first; the stovetop goes last, behind a heat-safety review, and after laundry is proven.

Craig's repairability principle (6:37 AM PT, "It can always be repaired if anything gets damaged too.") and the 6:39 AM PT note that skin repair means patching with fresh platinum silicone or a silicone adhesive from the Dragon Skin family are recorded on the same Page, "Repairability by design". Self-healing elastomers are noted as a future option only.

**For the fabricator:** robotic-mower choice and dock/boundary hardware; chore station or platform build; fingertip touch and force sensors; gaskets, seals and vent filters; platinum silicone and silicone adhesive picks for patching Dragon Skin 10; bench B23/B26 (grip and pinch).

## 2026-12-10, 7:53 AM PT — Ankle stage packaging and the knee-yoke overlap (Craig; logged by Jade about 8:55 AM PT)

**D9 (Craig, 7:53 AM PT, took the bracket pick): the 2.5:1 ankle pitch stage goes beside the ankle on the lateral side, with the fork, cradle and heel base redrawn around it.** Drawn at all six sizes in `cad/ankle_joint.scad` (`stage_on = true`; `docs/ANKLE_JOINT.md` section 15). The gear plane sits outboard of the roll servo's lateral end (the 26 mm output-gear tip would hit R in any plane over it); P moves 35 mm forward on the pinion side and turns end for end; the output gear and the fork's lateral arm share an 8 mm shaft on the pitch axis; the heel base needed no change. All interference checks are clear at full range at every size (fork, cradle, roll servo, heel base, foot, ground; 30° stop, rigid 34.34°, and roll −35 to +15°); the tightest margin is the fork crossbar over the plate top, 2.8–6.1° past the rigid dorsiflexion stop. The ankle is 36.67 mm wider (all lateral, 28.5–34.2 mm past the foot edge); the existing ankle sleeve does not fit over it and needs re-patterning with a pleat or slack (engineering note). Mass: +59.5 to +82.2 g per robot in `final()` (drawn stage 200.3–202.5 g against the 187 g estimate, plus fork and cradle growth); final() high ends S 14.23, HD-S 15.83, M 15.47, HD-M 17.70, L 17.12, HD 18.47 kg; HD complete high end 19.29 kg, 7.91 kg under the 27.2 kg cap. Whole-robot CoM 0.11–0.14 mm forward and 0.73–0.99 mm lower.

**D10 (Craig, 7:53 AM PT, took the bracket pick): the knee-yoke overlap past the shank interface plane is left as is until the walking results are in** (as E10; shared with the knee job). Unchanged by D9: S 19.49, HD-S 20.41, M 6.39, HD-M 8.40, HD 2.16 mm past; L 7.24 mm clear.

**Jade's calls for Craig's review:** the stage mass split between the shank (output gear and shaft) and the pitch-to-roll body (plates, pinion, adapter, bearings) at the drawn positions; the drawn fork and cradle growth now added to `final()`; solid 6061 for the horn adapter; tie posts below the axis; a 2 mm gap between R's end and the inner plate.

**For the fabricator:** the drawn 6061 plates and tie posts, the output shaft that also carries the fork arm (clamp or key TBD), the 20.67 mm horn adapter, M3 bolts from the inner plate into the cradle crossbar (count TBD), fork, cradle and P-plate reprints (`docs/OPEN_FLAGS.md` C5, `docs/ANKLE_JOINT.md` section 15.6).


## 2026-12-10, about 10:50 AM PT — Walk mode pass 2 summary (Jade, for Craig's review; all numbers are MuJoCo sim ESTIMATES)

Pass 2 (commits 9868718 through the 15/n push; `docs/WALK_MODE_PASS2.md`, `sim/mujoco/walk_mode_pass2_results.json`) reran the whole walk on the adopted, drawn ankle (2.5:1 pitch stage, 30° hard stop, 28° soft limit, D9 stage beside the ankle, pitch servo +7.78 mm, slack ankle sleeve, big toe on the inside) with Craig's 7:21 AM PT foot picks as the defaults (logged in d9ca6b3, not repeated here). Every walk is scored on three sensor-noise seeds and rerun under 8 perturbations.

**Outcome.** No size reaches the Basic slow-walk bar. The default walk is 0.276–0.311 m/s, 52–57 % of the bar (S 0.276 of 0.483, HD-S 0.290 of 0.501, M 0.277 of 0.517, HD-M 0.297 of 0.534, L 0.311 of 0.550, HD 0.287 of 0.550). A longer-step search (step length up to 1.4×) raised the best to 0.277–0.320 m/s, 52–60 % of the bar, with S +0.013, HD-M +0.023 and L +0.006 m/s and no change at HD-S, M and HD; S and L got less robust. Robustness of the defaults is 6/8 to 8/8 (HD-S 8/8 and L 8/8; S, M, HD-M and HD 6/8), so most walks are fragile: they fall under a ±1 % knee spring change, 30 % less floor friction or +3 % body mass. The Basic 90° turn passes at all six sizes (3/3 seeds, under the bar, 34.7 mm or more of stage clearance in the ranked turn; L fastest 0.748 s at 28.9 mm or more).

**Findings.** The ball pad and oblique hinge did not add speed against a flat forefoot and square hinge (0 to +0.026 m/s, within noise except at S, no more robust); their gain was contact quality in pass 1, so Craig's pick stands. Bare against current skin is within ±0.025 m/s. The full silicone body costs 17–24 % of speed at HD-M, L and HD (+3.8 to +4.5 kg). The stock pitch actuator without the stage is slower at every size and the least robust (HD-S 3/8, M 4/8), which supports the 2.5:1 stage. The stage keeps 61–97 mm from the other leg in the walk and 34.7 mm or more in the ranked turns.

**Jade's calls for Craig's review:** the walk-mode defaults stay the pass-2 defaults; the long-step gaits are recorded as results only and are not adopted (S and L are less robust, HD-M's is the one candidate worth another look); the Basic bar is not lowered to fit the sim; the committed turn settings in `sim/mujoco/dcm_walk_params.json` are unchanged and the searched turn settings live in the results JSON only.

**Open (design picks, bracketed in `docs/WALK_MODE_PASS2.md` section 6):** next lever on the speed gap [controller first, a walker that plans steps against the actuator torque limits, then a torque-headroom study on knee, hip pitch and hip roll]; slow-walk bar [keep, report the gap]; L turn clearance [keep the stage, require 20 mm clearance in every turn and step search].

**Not regenerated, on purpose:** `sim/mujoco/mass_com.json` was not regenerated after the pitch servo moved 7.78 mm (CoM +0.06–0.08 mm), because doing so would stale the ankle job's `docs/ANKLE_REDESIGN_STUDY.md` check. A regenerated copy is in the walk job's work files only. For the repo-cleanup job: leave it as is unless the ankle study is rerun with it.

**For the fabricator:** nothing new from the sim. Bench testing of the walk on hardware is still a gap: every number here is a sim estimate.

## 2026-12-10, about 11:50 AM PT — Repository reorganisation into topic folders, and housekeeping (Jade's call for Craig's review)

Craig asked (5:18 AM PT) for every file to sit in a proper folder and subfolder. Done in one scripted commit (cafe0fa) by a one-shot workflow that applied the tested move list with `git mv`, rewrote the references, checked the staged tree against the tree tested on the box and ran the suite before committing; the workflow was then deleted.

**Moves (213):** 69 docs into `docs/overview/`, `docs/build/`, `docs/parts/`, `docs/mechanical/` (joint-stop JSON in `docs/mechanical/joint_stops/`), `docs/electrical/`, `docs/thermal/`, `docs/sim/` (with `BODY_AUDIT.md`, `WALK_MODE_FOOT_SKIN.md`, `WALK_MODE_PASS2.md`); 81 test files into `test/repo/`, `test/firmware/` (with the C++ harnesses and `arduino_stub/`), `test/mechanical/`, `test/electrical/`, `test/thermal/`, `test/sim/`, `test/parts/`; 58 saved MuJoCo results into `sim/mujoco/results/` (the scripts now write there by default; `sim/mujoco/dcm_walk_params.json` stays beside the code as an input); Craig's 5 concept renders into `docs/img/concept/`. `docs/DECISIONS.md`, `docs/OPEN_FLAGS.md`, `docs/BENCH_PROCEDURES.md`, `docs/archive/`, `docs/img/` (render folders), `cad/`, `bom/`, `firmware/`, `hardware/`, `tools/` and `.github/` did not move.

**References:** 2,906 path edits in 283 files (markdown links and backticked paths, literal `docs/...` and `sim/mujoco/...` strings, `os.path.join(..., "docs", ...)` and `os.path.join(HERE, "results", ...)` forms), ROOT depth in 61 moved tests, the C++ harness paths, and 5 hand-written fixes (a recursive doc lookup, a temp-dir path, a sibling import, the gallery caption pattern, the README layout). Generated pages rerun after the rewrite: `docs/parts/BOM.md`, `hardware/schematics/unit1_interconnect.net`, `docs/parts/print_manifest.json` (source hashes only; the SCAD comments changed, the measurements did not).

**This file is append-only, so older entries keep the old paths.** `docs/MOVED_FILES.md` maps every old path to the new one, and `test/repo/test_links.py` accepts an old path here only when that table lists it. New: folder READMEs (`docs/README.md`, `sim/README.md`, `sim/mujoco/results/README.md`, `test/README.md`, `bom/README.md`, `cad/README.md`, `hardware/README.md`), each listing every file of its folder; `test/repo/test_folder_readmes.py` keeps them complete (add a row when you add a file).

**Not moved, on purpose:** `cad/` subfolders and splitting `bom/` into core and studies (about 250 path edits across `sys.path` imports and OpenSCAD calls; a later phase if wanted).

**Housekeeping before the move (commits 1d3c229, 0864cd3, 9a7704b, 993e1ae):** `sim/mujoco/mass_com.json` regenerated after the D9 pitch-servo move (same as the walk job's candidate; CoM x +0.07–0.08 mm), with `docs/MASS_GAPS.md`, `docs/ANKLE_REDESIGN_STUDY.md` (its check had gone stale: one 0.01 mm rounding change at M) and `docs/CONTACTOR_FIT.md` regenerated from it. The print manifest was regenerated with OpenSCAD `--hardwarnings` (the D9 fork and cradle grew: S frame resin 1,296.5 to 1,324.3 cm³). The BOM resin had fallen below the drawn parts at S (1.648 L against 1.655 L), so the resin quantity now uses the measured ankle parts: 226.2 / 264.5 / 309.1 / 419.6 / 330.0 / 387.0 g per robot (S / M / L / HD / HD-S / HD-M). The pro-rata subtotals are now S $10,674.01, M $10,717.55, L $11,011.51, HD $11,140.59, HD-S $10,738.19 and HD-M $11,065.33, which is $5.22–$8.05 more. ESTIMATES.

**For other jobs:** write to the new paths (`docs/MOVED_FILES.md`). Anything that still writes `sim/mujoco/<result>.json` or `docs/<NAME>.md` will recreate a file at the old path.

## 2026-12-10, 2:51 PM PT — Walk mode pass 3 picks (Craig, approved on the voice call; logged by Jade about 3:10 PM PT)

Craig approved the three bracketed picks of `docs/sim/WALK_MODE_PASS2.md` section 6:

1. **Turn clearance at L:** keep the 2.5:1 gear stage where it is (D9 / E36). The 20 mm stage clearance is a **hard requirement** in every walk-mode turn and step search: a run that comes within 20 mm of the other leg counts as a failed run, not as a penalty. Re-verify L's 90° turn on the finished ankle and report the margin per size.
2. **Next speed lever:** a smarter walking controller in sim first, **no hardware change** in this pass: plan against the rated servo torque, robustness first. Then a short torque-headroom study for the knee, hip pitch and hip roll (what peak torque would reach the bar), on paper only, with any procurement in "For the fabricator".
3. **Slow-walk bar:** unchanged (S 0.483, HD-S 0.501, M 0.517, HD-M 0.534, L 0.550, HD 0.550 m/s; `sim/mujoco/dcm_basic.py` `bars()`, 0.95 √(H / 1740) m/s); walk speed is reported as a gap per size.

Results: docs/sim/WALK_MODE_PASS3.md (walk mode pass 3).

## 2026-12-10, 3:00 PM PT — Speed goal: normal walking and sprinting (Craig; logged by Jade about 3:10 PM PT)

Craig: "it has a slow march. It needs to be able to sprint and walk normal speeds." Scope kept: the slow-walk bar stays milestone 1, the controller comes first and this pass changes no hardware. Added to docs/sim/WALK_MODE_PASS3.md: stretch targets per size for a normal walk (human 1.2–1.4 m/s) and a run with a flight phase, both scaled to each size; how far the sim controller gets toward the normal walk; and a paper actuator-requirements study (peak torque, speed and power at hip pitch, hip roll, knee and ankle for the slow bar, the normal walk and the sprint, against the current servos' rated and stall figures, with the mass and heat implications). The target numbers and the scaling rule are **Jade's call for Craig's review**. The study sets requirements only; part choices and prices are for the fabricator.

## 2026-12-10, 3:02 PM PT — Mass cap raised to 40.82 kg (90 lb), all sizes (Craig; logged by Jade about 3:10 PM PT)

Craig: raise the mass cap from 27.2 kg to 90 lb for all sizes ("it's heavier but this thing is supposed to walk on its own anyway"). 90 lb = 40.823 kg, written **40.82 kg**. This replaces the 27.2 kg (60 lb) cap of 2026-12-09 10:22 PM PT, which replaced 15 kg (t320u).

**Margin to the new cap at the complete high end** (`docs/parts/MASS_GAPS.md` totals): S 15.67 → 25.15 kg, HD-S 16.61 → 24.21 kg, M 16.81 → 24.01 kg, HD-M 18.50 → 22.32 kg, L 17.94 → 22.88 kg, HD 19.29 → 21.53 kg (it was 11.53 / 10.59 / 10.39 / 8.70 / 9.26 / 7.91 kg under 27.2 kg). No size gets heavier from this entry; the robot is unchanged.

**Source of truth:** `bom/mass_budget.py` `CAP_KG = 40.82`. The other scripts that carried their own 27.2 (`bom/power_6s.py`, `sim/variants.py`, `bom/ak45_study.py`) and the generated labels now read that constant, and the generated pages are rerun from it. Older entries in this file and older study pages that quote 27.2 kg are records of their time.

**Not re-checked yet (`docs/OPEN_FLAGS.md` B16):** nothing in the structure, feet, ankle stops, knee or servo heat has been checked at a mass above the current estimates. The cap is a ceiling, not a design mass; any mass added toward it (stronger leg actuators, battery, structure) needs those re-checks first.

## 2026-12-10, 3:29 PM PT — Full silicone body is the primary walking configuration (Craig; logged by Jade about 3:45 PM PT)

Craig: the full silicone body (the "full" skin case of walk pass 2: the current skin plus a human-outline silicone fill, with pleated sleeves at the hips and knees and a slack ankle sleeve) is now the **primary configuration** for walking and for the normal-walk and sprint targets, in place of the baseline skin. Walk pass 3 reports the controller results, the normal-walk progress and the sprint and actuator requirements with the full body as the headline configuration and the baseline skin as a second column. The actuator study carries the full-body mass, the sleeve stiffness and damping at the hip, knee and ankle, and the sleeves' effect on joint range and torque, against the 40.82 kg cap. Full-body sim masses (pass-2 walk-mode models, ESTIMATE): S 15.52, HD-S 17.57, M 17.64, HD-M 20.45, L 20.43, HD 21.84 kg, which is +2.22 to +4.50 kg over the baseline-skin models. No approved spec changes with this entry (sizes, AK45-10 knees, 6S, pod, joint stops, ankle). Results: docs/sim/WALK_MODE_PASS3.md.

## 2026-12-10, 3:30 PM PT — Ultimate goal: skin-on moves like a normal person (Craig; logged by Jade about 3:45 PM PT)

Craig: with the skin on (the full silicone body), Unit-1 must move like a normal person, so the human normal-walk and sprint targets are set for the **skin-on** configuration. Skin off (bare chassis) is lighter, so with the same actuators it should go faster than those targets. Walk pass 3 therefore sizes the leg actuator requirements for the full body at the human targets (normal walk and a run with a flight phase, each scaled to the size) and reports the bare-chassis and baseline-skin top speeds that the same actuators would give as second columns. All of those are sim or paper ESTIMATES. The requirements set no part choice; part picks and prices are for the fabricator.

## 2026-12-10, about 4:45 PM PT — Walk pass 3 results recorded (Jade; for Craig's review)

Results of Craig's 2:51 PM PT picks, with the full silicone body as the headline (`docs/sim/WALK_MODE_PASS3.md`; every number a sim or paper ESTIMATE). **Pick 1:** the 2.5:1 ankle stage stays, and 20 mm stage clearance is a hard rule in every pass-3 turn and walk search. The baseline-skin pass-3 turns hold 8/8 robust at all six sizes with 39.5–50.2 mm (L: 0.790 s, 48.6 mm, +28.6 mm). On the full body, with its own turn settings, S, HD-S and M hold 8/8 and 6/6, HD-M 6/8, L 8/8 robust but 3/6 held-out at 36.7 mm (+16.7 mm), and HD has no full-body turn yet. **Pick 2:** the robust-first search holds 8/8 at most sizes, but no walk holds on the rated-torque servo model, so the goal (8/8 with the servos under stall) is not met. Full-body walks: 0.157–0.339 m/s, 30–68 % of the slow bar and 23–54 % of the low end of the normal-walk target. Virtual 2× actuators do not speed up the sim walk, so the gait planner is the limit. **Pick 3:** the slow bars are unchanged. The normal-walk (0.61–0.81 m/s) and run (1.78–2.03 m/s, with a flight phase) targets are Jade's call for Craig's review. The paper study sets requirements only; part choices are for the fabricator. No approved spec changed with this entry. Open items: `docs/OPEN_FLAGS.md` B17.

## 2026-12-10, about 3:45 PM PT — Full articulated skeleton started; 150 lb ceiling (Craig; logged by Jade, JAD-83, about 4:55 PM PT)

Craig: "We should get the full articulated skeleton started... the 9 articles we haven't done yet": spine rotation (torso about ±90° with the feet planted), fully articulated hands and wrists (key pinch and opposition first, tendon-driven, touch and force sensing), swiveling subtalar ankle (the D9 gear stage kept), neck side bend, shoulder girdle (shrug and reach), spine bending, knee twist, hip flexion to about 120° and head turn to about ±80°. The masculine and feminine variants are out of scope.

**Mass ceiling: 68.04 kg (150 lb)** (Craig). The 40.82 kg (90 lb) cap of 3:02 PM PT stands as the design cap; the full articulation must also stay under the 150 lb ceiling. Result (`bom/articulation.py`, ESTIMATES): all nine items add 2.01–2.61 kg per robot; complete high mass S 17.78, HD-S 18.61, M 18.87, HD-M 20.90, L 20.39, HD 21.90 kg, so 18.92–23.04 kg under the cap and 46.14–50.26 kg under the ceiling.

Design pages: `docs/articulation/ARTICULATION_OVERVIEW.md` (summary, totals, chest packaging, controller impact, picks) and the four detail pages beside it; CAD `cad/spine.scad`, `cad/finger_splay.scad`, `cad/leg_articulation.scad`, `cad/upper_articulation.scad`; bench B60–B69 in `docs/articulation/ARTICULATION_BENCH.md`; open items E60–E69 in `docs/OPEN_FLAGS.md`. Each joint follows Craig's 4:05 AM PT concept; no approved spec is changed (sizes, AK45-10 knees, 6S, pod, joint stops, stock STS3250 ankle).

**Jade's calls for Craig's review** (details in the overview, section 5): (1) waist yaw through 2.5:1 at 90 deg/s; (2) spine bend 45° flexion / 20° extension, spring balanced per size against the full-body sleeve; (3) **side bend left out of the baseline, as Craig said at 4:05 AM PT, although the brief listed it; it is sized as an option (MX-64AT 2:1, ±20°, +0.16–0.21 kg)**; (4) key pinch on an STS3215 opposition servo with a 10 mm drum, reacting on the index's 0° splay stop; (5) MEMS-barometer pad sensors with a palm hub on bus B (IDs 82 / 83 proposed), splay servo IDs 74–81 proposed; (6) splay 0–20°, middle ±10°, tendons crossing at the splay axis; (7) subtalar axis in the sagittal plane, servo flat, 1 : 1.3 push rod; (8) knee twist 3.0 N·m/rad, stops ±17°; (9) neck-roll pass rule rated ≥ 2 × static, neck sleeve as a slack band (the STS3032 passes at every size); (10) girdle 3:1 elevation, spring at 0.6 of the hanging moment, 30 / 8 / ±25°.

**Headline finding:** servo bodies alone fill 75 % (L, HD) to 133 % (HD-S) of the chest above the waist with all nine items, so the chest does not hold them as drawn at S, HD-S and M. Ten design picks for Craig are in the overview, section 6.

## 2026-12-10, 5:00 PM PT — "Walks like a normal person" means human gait scaled to Unit-1's leg length (Craig; logged by Jade about 5:05 PM PT)

Craig approved both bracketed picks of walk pass 3. **Speed targets (skin-on, full silicone body):** human gait scaled to each size's leg length by dynamic similarity (same Froude number v² / (g l), Alexander & Jayes 1983; human hip height 922 mm), as derived in `docs/sim/WALK_MODE_PASS3.md` section 5 and `sim/walk_speed_requirements.py` `targets()`:

| Size | Normal walk m/s (human 1.2–1.4) | Run with a flight phase m/s (human 3.5) | Sprint m/s, higher tiers only (human 6.97) |
|---|---|---|---|
| S | 0.61–0.71 | 1.78 | 3.54 |
| HD-S | 0.63–0.74 | 1.84 | 3.67 |
| M | 0.65–0.76 | 1.91 | 3.80 |
| HD-M | 0.67–0.79 | 1.97 | 3.92 |
| L | 0.70–0.81 | 2.03 | 4.04 |
| HD | 0.70–0.81 | 2.03 | 4.04 |

Across sizes: normal walk 0.61–0.81 m/s, run 1.78–2.03 m/s, sprint 3.54–4.04 m/s (higher tiers). **The literal human 1.2–1.4 m/s at Unit-1's size is rejected** (on Unit-1's 0.24–0.31 m legs it is Fr 0.47–0.84, a fast walk at or past the human walk-to-run transition near Fr 0.5; a human normal walk is Fr 0.16–0.22). **The bare-chassis column is kept:** the leg actuators are sized skin-on at these targets and the bare-chassis top speeds with the same actuators are reported beside them (paper ESTIMATE, walk pass 3 section 6.5: walk 0.75–0.86 m/s, run 1.86–2.14 m/s). The slow-walk bars stay as **milestone 1** (S 0.483, HD-S 0.501, M 0.517, HD-M 0.534, L 0.55, HD 0.55 m/s). Pinned by `test/sim/test_walk_speed_requirements.py`; listed in `docs/overview/SPEC_SHEET.md` and `docs/OPEN_FLAGS.md` E43. No approved hardware spec changed with this entry.

## 2026-12-10, 5:04 PM PT — Full articulation picks: all ten bracketed recommendations approved (Craig; logged by Jade, JAD-83)

Craig approved every bracketed pick of `docs/articulation/ARTICULATION_OVERVIEW.md` section 6 ("Okay lets do all the stuff in the brackets"), and Jade's calls of the 4:55 PM PT entry stand:

1. **Chest packaging:** build in Craig's ranking order (hip 120, head 80, neck bend, ankle, knee twist, hands, spine bend, spine rotation, girdle) and stop adding chest servos when the packaging re-check fails; study moving the 40 hand servos into the upper arms before the girdle and spine bend are built.
2. **Spine pitch:** keep the AK45-10; switch to an MX-64AT through 3:1 at S and HD-S only if the packaging re-check fails there.
3. **Waist at S:** a looser waist band (7.5 % residual stiffness instead of 10 %), confirmed on bench B60; 3:1 only if B60 fails.
4. **Spine side bend:** stays out; it remains a sized option only.
5. **Touch sensors in the hands:** yes. The chore roadmap (E31) overrides the "none may be added" line of `docs/mechanical/HANDS.md` section 8, which is updated.
6. **Wrist flexion at HD-M, L and HD:** a 1.5:1 stage on the wrist-flex STS3032.
7. **Hand servos:** a separate STS bus per hand.
8. **New soft limits approved as targets** (hip 120°, head yaw ±80°, subtalar, waist ±45°, spine −20 / +45°, neck roll ±30°, girdle, splay); the firmware changes after the bench.
9. **Knee twist:** lock pin in for walk mode.
10. **Hip 120 at HD-S:** move the battery pack back as well; check the CoM shift and the clearance.

Implementation and results: `docs/articulation/ARTICULATION_OVERVIEW.md` (picks marked resolved) and the pages beside it; open items E70 on in `docs/OPEN_FLAGS.md`; bench B70 on in `docs/articulation/ARTICULATION_BENCH.md`.

## 2026-12-10, 5:23 PM PT — Full articulation picks 11 and 12: coupled hands at S, HD-S and M; 105° hip flexion at HD-S (Craig; logged by Jade, JAD-83)

11. **Hand motors at S, HD-S and M:** move only the four finger-spread (splay) servos per arm into the upper arm, and couple each finger's two distal joints (DIP and PIP driven by one servo through a linkage or tendon) to cut the hand servo count. HD-M, L and HD keep the full servo count where it already fits.
12. **HD-S hip flexion:** accept 105° at HD-S only, as a size-specific limit (walking and running need far less; 120° only matters for deep squats). Revisit if chores return (`docs/OPEN_FLAGS.md` E74). The battery pack-back move stays as designed.

**Finding while implementing pick 11 (Jade's call for Craig's review):** only one STS3032 fits per upper arm at S, HD-S and M. The bar's free length is 43.5–57.0 mm against the 118 mm four splay servos need. So the four splay servos per arm become **one per arm in the upper arm, driving all four fingers' spread through a fan linkage** (coupled splay). The DIP couples to the PIP at 0.9 on the four long fingers; the thumb is unchanged. Hand servos at S, HD-S and M: 26 in all, 24 in the chest (32 today). The question to Craig is in `docs/articulation/ARTICULATION_OVERVIEW.md` section 6.

Results: `docs/articulation/CHEST_AND_ARMS.md`. No approved spec changed with this entry (sizes, AK45-10, 6S, pod, joint-stop numbers, stock STS3250 ankle, forearm lengths and standing height are unchanged; the HD-S limit applies after the bench, like the other new soft limits).

## 2026-12-10, 5:40 PM PT — Full articulation pick 13: one coupled-splay servo per arm at S, HD-S and M approved (Craig; logged by Jade, JAD-83)

13. **Coupled splay at S, HD-S and M:** Craig approved the drawn design for these sizes. One splay STS3032 sits in each upper arm and spreads all four fingers through the fan linkage (`cad/arm_articulation.scad` part `splay_fan`; index and little on the outer holes at full lever, ring on the inner hole at half lever, middle finger as the fixed reference). This replaces four splay servos per arm, which do not fit in the upper arm (43.5–57.0 mm free against 118 mm). With the 5:23 PM PT DIP coupling, these sizes have 26 hand servos, 24 of them in the chest. HD-M, L and HD are unchanged (full count). `docs/OPEN_FLAGS.md` E73 is closed; bench B71 remains. No approved spec changed.

## 2026-12-10, 5:42 PM PT — Design principle: upgradeable as smaller and lighter motors appear (Craig; logged by Jade, JAD-83)

Craig: the design should be upgradeable as smaller and lighter motors appear. This is a design principle, not a new pick. The full articulation keeps the places where a smaller actuator would pay off documented with the envelope it must fit: individual finger splay and uncoupled DIP at S, HD-S and M, the chest fill that holds spine rotation and the shoulder girdle back, and HD-S hip flexion to 120° (a shallower pack). These are in `docs/articulation/CHEST_AND_ARMS.md` section 7, "Upgrade path". No approved spec changed.

## 2026-12-10, about 7:15 PM PT — Walk pass 4 results recorded (Jade; for Craig's review)

Results of the 5:00 PM PT brief (`docs/sim/WALK_MODE_PASS4.md`; every number a sim ESTIMATE; no hardware or motor change). **Gait planner** (`sim/mujoco/gait4.py`): stride ramp, energy-aware LIPM step timing (T = ln(1 + L / b) / ω at a held DCM offset), heel strike, heel-to-toe roll, heel rise and toe-off on the articulated toes and ball pad, pelvic rotation, arm and trunk counter-swing, searched as a stride ladder with robust-first ranking and the 20 mm rule, 14-step walks. **Full silicone body (headline):** S 0.286, HD-S 0.339, M 0.381, HD-M 0.304, L 0.268, HD 0.289 m/s steady speed (49–74 % of the slow bar, 38–58 % of the low end of the normal walk), robust 7–8/8 and held-out 5–6/6 under the rule, faster than pass 3 at five sizes; baseline skin 0.260–0.352 m/s. No walk holds on the rated-torque servo model, so the goal "8/8 with the servos under stall" is still not met. **Turns:** the full-body L turn is now 8/8 and 6/6 (49.8 mm); HD has a full-body turn (8/8 robust, 5/6 held-out). **HD-M:** the pass-3 6.9 mm was in the post-walk standing hold, and the pass-4 HD-M walk keeps 67.7 mm. No approved spec changed with this entry. Open items: `docs/OPEN_FLAGS.md` B18.

## 2026-12-10, 11:17 PM PT — Walk pass 5 approved: a torque-aware controller inside the servo ratings (Craig; logged by Jade about 11:20 PM PT)

Craig approved the bracketed next step of walk pass 4 ("no use passing along unfinished work"): a torque-aware walking controller that tracks the gait plan more tightly while keeping every leg servo inside its rating. Goal, in order: (1) walks that hold 8/8 robust on the **rated-torque servo model** (the servo's own D term inside the torque–speed clip, so delivered torque never exceeds the rating), with the 20 mm stage-clearance rule, robust-first ranking, 14-step walks and the held-out checks kept; (2) then speed toward the slow-walk bar (milestone 1) and the normal-walk target (0.61–0.81 m/s across sizes, `docs/OPEN_FLAGS.md` E43). The full silicone body is the headline configuration and the baseline skin the second column; the full-body L and HD turns are re-verified under the new controller. If the rated torque cannot hold a walk at some size, walk pass 5 reports it and gives the minimum torque per joint and size as paper numbers only (part choices and prices are for the fabricator). No approved spec changes with this entry. Write-up: docs/sim/WALK_MODE_PASS5.md.

## 2026-12-11, about 1:45 AM PT — Walk pass 5 results recorded: walks hold on the rated-torque servo model (Jade; Jade's call for Craig's review where marked)

Write-up `docs/sim/WALK_MODE_PASS5.md`, results `sim/mujoco/results/walk_mode_pass5_results.json`, layer `sim/mujoco/torque5.py` (all sim ESTIMATES). With the torque-aware joint layer (reference rate limit, error clamp with damping priority, speed governor; delivered torque never above the rating) and a re-searched gait4 plan, every size holds **8/8 robust** on the rated-torque servo model with the 20 mm stage-clearance rule, full silicone body and baseline skin (held-out 4–6/6). Full body 0.188–0.384 m/s (34–77 % of the slow bar, 27–61 % of the normal-walk low end); baseline 0.244–0.390 m/s (44–78 %, 35–62 %). Full-body turns on the rated model: L 8/8 robust, 6/6 held-out (72.2 mm, 0.752 s); HD 7/8 robust, 2/6 held-out (61.5 mm, 0.670 s). No torque upgrade is needed to hold a walk at any size; a paper stall ×1.3–×2.0 sweep did not close the HD turn gap. **Jade's call for Craig's review (`docs/OPEN_FLAGS.md` E44):** the rated-torque model is the reference servo model for ranking walks from pass 5 on; the pass-2 model walks of record (pass 4) stay in their write-up for comparison. No approved spec changes.

## 2026-12-11, about 11:00 AM PT — Plan for full articulation at every size (Craig, "We should also plan in how long it will take to make all sizes fully articulated not just the larger sizes"; logged by Jade; Jade's call for Craig's review where marked)

Write-up: `docs/articulation/CHEST_AND_ARMS.md` section 7.1; numbers from `bom/full_articulation_timeline.py` (same volume screen as section 2; all ESTIMATES, nothing built or measured). No approved spec changed.

**Finding.** "Fully articulated" is planned as three stages per size: S1 (40 hand servos, key-pinch swaps, spine bend), S2 (+ spine rotation), S3 (+ shoulder girdle). Today only L and HD have S1. The chest fill with today's parts is S1 89–142 %, S2 140–233 % and S3 177 % (L, HD) to 298 % (HD-S). Bringing S3 to 100 % needs every chest actuator at 0.40 (L, HD), 0.30 (HD-M), 0.31 (S), 0.21 (M) and 0.13 (HD-S) of today's volume at the same torque. The sourced small and announced actuators do not do that: the XM335 finger servo (Feb 2026) is 1.8 × the STS3032's volume, the SCS0009 is 11 % smaller at half the torque, the Dynamixel-Q QC050 (expected Q1 2027, 48 V) is 9 % smaller than the AK45-10, and the RS00 is 1.7 × its volume. Small-servo torque density grew 4.2 / 5.7 / 12.7 % a year (slow / mid / fast, from sourced datapoints); the larger class has been flat since 2016.

**Estimated timeline (Jade's call).** With a bench-proved hand pack and a 15 % structure share (levers 2 and 3, count from 2027) S1 is designable now at S, M and HD-M. With the upper pod contents out of the chest (pick 2 below) S1 fits at every size and S2 at L and HD. S3 is not reached by 2032 on the slow trend; on the mid trend only L and HD (2032, pod out); on the fast trend L and HD 2029, HD-M 2030, S 2031, M 2032, HD-S about 2034 (pod out). ROBOTIS's January 2027 "larger and smaller actuators" (CEO, 4 Nov 2026; no models published) is the one item to re-check when specs appear.

**Picks for Craig** (recommendation in brackets, not yet answered): (1) plan in stages S1, S2, S3 per size and build each when it fits, S3 the long-term target at every size [yes]; (2) study moving the upper pod contents (190–266 cm³) out of the chest, layout study only, no spec change until it shows it fits and keeps the CoM low [yes]; (3) keep S, HD-S and M on the coupled hands until S1 passes B71 and E72 at that size [yes]. Procurement and part questions are under "For the fabricator" in section 8 of that page.

## 2026-12-11, about 12:45 PM PT — Walk pass 6 results recorded: controller variation study (Jade; Jade's call for Craig's review where marked)

Write-up `docs/sim/WALK_MODE_PASS6.md`, results `sim/mujoco/results/walk_mode_pass6_results.json`, variants `sim/mujoco/walk_variation6.py` (all sim ESTIMATES). Baseline: the pass-5 full-skin walks of record (rated-torque servo model, torque-aware layer on), rerun exactly (S 0.337, HD-S 0.384, M 0.317, HD-M 0.240, L 0.228, HD 0.188 m/s, all 8/8). Three families, one knob at a time, 33 variants × 6 sizes, seed 0 + 8 robustness + 6 held-out runs, 20 mm rule. **Stride timing moves the needle most** (mean +0.010 m/s over sizes): S +0.044 m/s (+12.9 %, 0.381 m/s, step period × 0.77, 8/8, held-out 6/6) and HD-M +0.011 m/s (+4.6 %, 0.251 m/s, period × 1.3, 8/8, held-out 5/6). The hip–knee torque split and the arm-swing coupling give no gain beyond noise (≤ +0.003 m/s) and mostly break 8/8. Torque-aware layer active on 61–73 % of control steps. **Jade's call for Craig's review:** the S and HD-M walks of record take the two timing settings above (software settings only); the other sizes keep the pass-5 walks. **Pick for Craig:** next walk-pass focus, [recommended: per-size re-search of the stride timing with the robust test in the loop] vs more split / arm tuning vs the HD turn first. No approved spec changes.

## 2026-12-11, 11:46 AM PT — Full articulation plan: Craig approved all three picks ("Yes to all 3"; logged by Jade)

Craig answered the three picks of the 2026-12-11 plan entry (`docs/articulation/CHEST_AND_ARMS.md` section 7.1) with "Yes to all 3":

1. **Three stages per size, each built when it fits, with stage 3 as the long-term target everywhere.** S1 = 40 hand servos, key-pinch swaps and spine bend; S2 = + spine rotation; S3 = + shoulder girdle.
2. **Run a layout study on moving the upper pod contents (190–266 cm³ on the section 2 screen) out of the chest.** A study only: no spec change unless it shows the contents fit and the CoM stays low. The pod split of the 4:05 AM PT entry stands until then. The study write-up follows in a separate commit (Jade, same day).
3. **S, HD-S and M stay on the coupled hands until S1 passes bench B71 and the 3D layout E72 at that size.**

No approved spec changed with this entry.

## 2026-12-11 — Pod relocation layout study at all six sizes (Jade; results for Craig's three picks)

Craig approved the study at 11:46 AM PT ("Yes to all 3"). Result, in `docs/articulation/POD_RELOCATION_STUDY.md` (volume arithmetic from existing CAD echoes and packing rules; ESTIMATES; no pod CAD exists):

- **Fits with no outline change at HD-M, L and HD.** The SBC and three boards (424 cm³ with the dev-kit SBC) go into the free pelvis-bay volume (86 / 211 cm³), the free lower-band volume (58 / 165 cm³) and the rear pod's unused depth (280 / 49 cm³ of pod growth, 8.6 and 1.5 mm into margins of 16.1 and 21.2 mm). CoM height about 2 mm lower (0.34–0.42 % of H, upper bound), 2.4–2.6 g of harness. Shell-basis fill with the pod out: S2 111 % (HD-M) and 96 % (L, HD) against 148 and 127 % with it in; S3 144 % and 124 %.
- **Does not fit at S, HD-S and M** without deepening the torso by 9.8, 17.2 and 6.5 mm (a spec change); the bay and band are almost full (S, HD-S). Nothing changes there, as Craig's pick 3 holds those sizes on the coupled hands.
- **The head, thighs, upper arms and the back were rejected** (the head box is smaller than the demand and raises the CoM).
- **New finding (E76):** on the torso-shell basis (shoulder-width box, PCM brick, speakers, fan, dev-kit SBC) built today is 102–112 % full, against 85–98 % on the section 2 screen. With the pod out and a bench-proved hand pack and 15 % structure share, S3 at L and HD needs k 0.94 (2027–2028 on the sourced trends), M 0.73, HD-M 0.77, S 0.68, HD-S 0.54. E77: no pod CAD.

Jade's calls for Craig's review: shell basis as the planning basis (screen kept as the conservative bound); PCM brick in the lower band after the waist split; waist stack 20 mm; centroids 0.00 / 0.20 / 0.15; harness 1 g/m per conductor; greedy placement bay, band, pod.

Picks for Craig (in the study, section 7): design the pod-out at HD-M, L and HD [yes]; leave S, HD-S, M as they are [yes]; confirm the PCM brick in the lower band [yes]. Not answered yet.

## 2026-12-11, 12:09 PM PT — Pod relocation study: Craig approved all three picks ("Yes to all brackets"; logged by Jade)

Craig answered the three picks of `docs/articulation/POD_RELOCATION_STUDY.md` section 7 with "Yes to all brackets":

1. **Pod-out is the stage-2 route at HD-M, L and HD, as design only.** The SBC and boards (the upper pod contents) go into the free pelvis-bay and lower-band volume and the rear pod's unused depth, with no outline change. Hardware waits for the pod CAD, the thermal check and the 3D layout.
2. **S, HD-S and M stay unchanged, with no relocation and no deeper torso.** They remain on the coupled hands under the 11:46 AM PT pick 3.
3. **The PCM brick goes in the lower band at every size after the waist split.**

No approved outline or other spec changed with this entry.

## 2026-12-11, 12:22 PM PT — Craig's confirmed specs: master spec created (Craig's decisions; logged by Jade)

Craig confirmed these specs for the Unit-1 docs ("Craig confirmed: update the Unit One repo docs to match these specs", 12:22 PM PT). They are recorded in `docs/MASTER_SPEC.md`, the single source of truth for Craig's current specs; the other docs point there.

1. **Normal walking speed target: 1.2–1.4 m/s (human pace)**, replacing the leg-length-scaled 0.61–0.81 m/s of the 5:00 PM PT entry of 2026-12-10 (E43), which had rejected the literal 1.2–1.4 m/s. Older walk passes measured against the old bar and are kept as history. The milestone-1 slow-walk bars (S 0.483, HD-S 0.501, M 0.517, HD-M 0.534, L and HD 0.55 m/s) are unchanged; they come from the Basic tier's 0.95 √(H / 1740), not from the old normal target. The run and sprint targets of E43 were not part of this confirmation.
2. **Ankles are 3-DOF: plantarflexion, dorsiflexion and inversion-eversion**, no longer a single STS3250 servo. Open question: the shared rules file said "stock STS3250 ankle" while the walk specs use the AK45-10 at every leg joint, so which actuator drives the ankle is unresolved (flag E79); actuator selection is parked for the fabricator. 3-DOF ankles add mass and volume not yet budgeted.
3. **Roadmap targets (Craig's targets, not estimates):** walking by 2030; full articulation by 2035; small sizes fully articulated by 2032; L and HD possibly by 2027. Set beside the paper estimates of `docs/articulation/CHEST_AND_ARMS.md` 7.1 and `docs/articulation/POD_RELOCATION_STUDY.md`.
4. **Chassis: under 90 lb (40.82 kg), absolute ceiling 150 lb (68.04 kg), 6S battery** (unchanged).
5. **Size lineup: S (small), HD-S (HD small), M (medium), HD-M (medium HD), L (large), HD.** Walk results are taken only from the latest committed pass docs (pass 6, 21d7351, until pass 7 lands).
6. **Daily parts sweep as a standing process:** a daily routine around 8 AM PT over six part categories, logged to /workspace/unit1_parts_watch/log.md and reported to Craig in chat.

## 2026-12-11, 12:55 PM PT — Walk pass 7: per-size stride-timing re-search, picks adopted (Jade)

Craig approved pass 7 at 11:48 AM PT ("Yeah run another pass"). Result, in `docs/sim/WALK_MODE_PASS7.md` (all numbers sim ESTIMATES; rated-torque model, full silicone body, torque-aware layer on):

- **Every size improves and holds 8/8 robust and 6/6 held-out** (36/36, up from 32/36): S 0.381 → 0.393, HD-S 0.386 → 0.401, M 0.317 → 0.339, HD-M 0.251 → 0.257, L 0.228 → 0.235, HD 0.188 → 0.193 m/s. Gains are +2 to +7 %; no size reaches its slow-walk bar (best 80 %, HD-S).
- **Timing is not the limit:** the limiter rate stays 60–74 % and tracking at HD, L and HD-M stays 55–76 %.
- **HD turn:** with the pass-7 HD swing timing and double support it holds 8/8 robust (was 7/8) and 4/6 held-out (was 2/6) in 0.606 s. No turn-controller rework.

Jade's calls for Craig's review: the pass-7 picks become the walks of record at all six sizes; the HD turn uses the pass-7 HD swing timing and double support (0.0205 s); the final pick is chosen on the held-out runs, flagged as a selection caveat (B21 f).

Open items are in OPEN_FLAGS B21. No approved spec changed with this entry.

## 2026-12-11, 1:05 PM PT — Parallel RSU ankle spec: DAMIAO J6248P and J10010 pairs against the serial STS3250 ankle (Jade's calls for Craig's review)

Craig's brief (12:46 PM PT) asked for a spec of a parallel ankle: two actuators on the shank near the knee driving the foot through RSU chains (rods together pitch the foot, rods opposed roll it), with the DAMIAO DM-J6248P-2EC as primary and the DM-J10010-2EC as the heavy-duty option for L and HD, a ±25° workspace, and a comparison with the serial STS3250 ankle. Result in `docs/mechanical/PARALLEL_ANKLE_RSU.md` (script `bom/parallel_ankle_rsu.py`; all numbers ESTIMATES except the cited datasheet figures):

- Datasheets checked: J6248P 97 N·m peak, 30 N·m rated, 48:1, 24 V rated (20 V minimum), 660 g (manual V1.4; 628 g on the product page), $265.00; J10010 150 / 40 N·m, 10:1, 48 V rated, 1,485 g, $355.00 today (Craig's $357 is the Foxtech listing).
- On paper the RSU chain works with either pair: all 121 poses of ±25° × ±25°, transmission angle 76–111°, and the 1.4 m/s, stair and balance requirements met. Mass moving with the foot falls from 258–312 g to 90–129 g, and the estimated bandwidth rises from 5.7 Hz (serial pitch) to 21.6–28.9 Hz.
- Neither pair fits Unit-1's shank at any size (E82), and the speed requirement, not torque, sizes the actuator (E84).

Jade's calls for Craig's review: the drawn serial STS3250 ankle stays the design of record at all six sizes; the RSU chain is proposed as the 3-DOF ankle's target architecture with the actuator TBD (for the fabricator, against the stated requirement); the J10010 is not recommended at any size; the RSU geometry (U-joint 10.5 mm above the deck, lugs 22 s mm forward and ±16 s mm to the side, crank sized to the speed corner) is a paper concept. Craig's design choices are listed in section 9 of the doc. No approved spec changed with this entry.

## 2026-12-11, 1:20 PM PT — Floor generalization test and balance fixes (Jade; Craig's requests of 12:38 and 12:43 PM PT)

Craig asked for the current best walk settings of HD-M, L, HD-S and S to be run on unseen floors, then for three balance fixes to be tried. Result in `docs/sim/FLOOR_GENERALIZATION.md` (sim ESTIMATES; pass-7 picks, rated-torque model, full silicone body):

- **No fixes.** Every size is an OVERFITTING RISK. 0/9 runs pass on the 1° uphill at all four sizes, and only S holds 0.5° uphill. No size passes 2° uphill or downhill. Slick floors are graceful only at HD-M.
- **Fixes** (wider stance x1.3; a lean into the slope from an accelerometer-style standing estimate; +4° crouch with the ankle-roll clip at 10°). None removes the cliff, and every size still falls at 0.5° or 1°. The lean alone helps HD-M uphill (0.5°: 0/9 to 9/9) and L downhill (0.5° and 1°: 0/9 to 8/9) but costs runs in other directions. All three combined break level walking.

Jade's calls for Craig's review:
- Slopes and tilt are modelled by rotating gravity, and the controller is kept blind to them.
- 0.5° and 1° levels were added.
- Fix values were picked on HD-M seed-0 probes only and not tuned per size: torso pitch gain 0, a frozen standing estimate, crouch +4° (+6° and +12° fell on the level floor), ankle-roll gain x1.0 with the clip opened to 10°.
- The lean drives the shift through the whole-body IK. The shared walker `sim/mujoco/dcm_walk.py` is not edited.
- The ankle-roll joint already exists in the sim model (4.90 N·m, 7.85 rad/s, the model's assumption; the real 3-DOF ankle is E79).
- The walks of record are unchanged. The proposed next step is a search with the unseen floors inside the loop.

Open items are in OPEN_FLAGS B22. No approved spec changed with this entry.

## 2026-12-11, 1:19 PM PT — Parallel RSU ankle: Craig confirmed all four design calls (Craig; logged by Jade)

Craig confirmed 2026-12-11 1:19 PM PT: yes to all four ankle design calls of `docs/mechanical/PARALLEL_ANKLE_RSU.md` section 9:

1. **The RSU parallel linkage is the target 3-DOF ankle layout.** The serial STS3250 ankle stays the design of record until a fitting motor exists.
2. **Do not lengthen the knee-to-ankle distance.** The approved link lengths stay.
3. **±25° roll is a parallel-ankle-only target.** The serial ankle keeps its −35°/+15° roll stops.
4. **"3-DOF" means plantarflexion, dorsiflexion and inversion-eversion on two axes (pitch and roll), with no ankle twist.**

Status: target layout chosen, no production motor yet, open until 2030-class parts arrive. The motor-fit blockers stay open (E82 shank fit, E83 J6248P voltage window on 6S, E84 no catalogue actuator meets the 1.2–1.4 m/s ankle and fits). Recorded in `docs/MASTER_SPEC.md` section 3 and `docs/OPEN_FLAGS.md` E79. The actuator pick stays for the fabricator.

## 2026-12-11, 3:50 PM PT — Walk pass 8: 3 s stand rule, stabilizer walks of record, flat tuning kept, normal-walk target in the sim (Jade; for Craig's review)

Walk pass 8 (`docs/sim/WALK_MODE_PASS8.md`, results `sim/mujoco/results/walk_mode_pass8_results.json`; all sim ESTIMATES). Craig's 1:12, 1:32, 2:06 and 2:07 PM PT briefs.

1. **Jade's call for Craig's review: the walk and turn pass rule now includes a 3 s stand after the last step** (no fall, end tilt ≤ 10°, ≥ 20 mm clearance). With it, the pass-7 walks of record hold S 19/19, HD-S 12/19, M 10/19, HD-M 2/19, L 0/19 and HD 7/19 tuning runs, and the pass-7 HD turn falls in 23/23 runs. The pass-3 to pass-7 counts used a 1.5 s window that ended before the post-stop collapse.
2. **Jade's call for Craig's review: the pass-8 variant-A picks (continuous stabilizer plus the stop fixes the search kept, tuned flat) become the walks of record for all six sizes.** Stand 17–19/19 at every size; held-out (first run) HD 13/14, L 11/14, HD-M 14/14, S 13/14, HD-S 6/14, M 12/14; speeds within −0.006 to +0.014 m/s of pass 7.
3. **Jade's call for Craig's review: flat tuning (A) is kept over randomized-slope tuning (B, ±2°).** B is worse on the stand, held-out and floor test at HD, L and HD-M, and no randomization range was stable.
4. **Normal-walk target 1.2–1.4 m/s in the sim** (Craig 2026-12-11 12:22 PM PT; flag E78 closed): `sim/walk_speed_requirements.py` `targets()` and `test/sim/test_walk_speed_requirements.py`, commit d323d2f. The milestone-1 slow-walk bars are unchanged. Conservative option, needs Craig's OK: the paper actuator-sizing tables are not re-run at a literal 1.4 m/s.
5. **Needs Craig's OK (conservative option taken): the HD turn is recorded as not passed** (3/23 strict with the stabilizer); no turn of record is changed.
6. The pre-load is implemented as the corrective pre-load against the backward post-stop tip (Jade's reading of "pre-load backward / toward the expected tip").

Open items: OPEN_FLAGS B23. No approved spec changed with this entry.


## 2026-12-11, 4:05 PM PT — Parallel DAMIAO ankle is a HARD requirement; per-size motors and layout (Craig 3:04, 3:37 and 3:55 PM PT)

`docs/mechanical/PARALLEL_ANKLE_RSU.md` sections 13–18, `bom/rsu_shank_frame.py`, `cad/rsu_shank_frame_data.scad` (generated); all geometry is ESTIMATE.

1. **Craig, 3:04 PM PT: the parallel DAMIAO ankle layout is a HARD requirement, not a target.** The shank frame is reserved for the DAMIAO motors now, so the 2030-class swap needs no frame redesign. The serial STS3250 stays the interim placeholder actuator on an adapter. This **supersedes the "target layout" status of pick 1 of 1:19 PM PT**. Picks 2 (no knee-to-ankle lengthening), 3 (±25° roll, parallel only) and 4 (pitch and roll on two axes, no twist) stand. The "76 mm height" is the J6248P's diameter (Ø76 × 62.5 mm), which is the vertical extent with the axis along y.
2. **Craig, 3:37 PM PT: check the serial first at S and HD-S.** The STS3250 fails pitch torque (11.6 vs 13.1 / 14.8 N·m) and pitch speed (3.14 vs 15.7 / 14.8 rad/s) at S and HD-S; roll passes. More reduction cannot fix both together, so the parallel ankle is needed there.
3. **Craig, 3:55 PM PT: M, HD-M, L and HD use the front-stacked DM-J6248P-2EC pair.** Both bays sit ahead of the shin, one above the other. **Resolved:** this fits the yoke, foot, ground and thigh checks through the full 0–135° knee range and meets the requirement (121/121 poses, 48–55 % of peak). Open items (picks A and C in section 18):
   - the bays stand 73.0–113.3 mm beyond the toes
   - kneeling on the shin bears on the bays
   - the width is +1.9 mm (M) and +0.6 mm (L) over the knee block
4. **Craig, 3:55 PM PT: S and HD-S use the smaller DAMIAO in the RSU layout. CONDITIONAL, not resolved.** The model is the DM-J8006-2EC V1.1, the smallest catalogue model that clears pitch torque, roll and pitch speed with margin at both sizes (70–71 % of peak). Its datasheet [m3]: 8 / 20 N·m rated / peak, 194.2 rpm no-load at 24 V, Ø96 × 40 mm, 559 g. **Pending a package that clears the S and HD-S shank:**
   - Its bay is 102 mm tall, 64.0 / 58.9 mm over the band (8.0 / 2.9 mm with the axis vertical and an unanalysed bell-crank).
   - Its front stack would need a 92–93 mm lug lever on a foot that allows 49.6 / 53.7 mm.
   - It is not a smaller envelope than the J6248P (Ø96 vs Ø76 mm).

   Until Craig answers pick B, the CAD data reserves the J6248P front stack at S and HD-S, which does fit (135 mm beyond the toes). Craig's rationale that the smaller motor "costs less than the custom Beetle Motor route" is recorded as his; no J8006 price was sourced.
5. **The STS3250 stays the interim stand-in on all six frames** (Craig, 3:55 PM PT). Interface (section 17):
   - the serial ankle keeps its drawn bolt pattern on a spacer adapter to the frame's ankle interface plane
   - the bays stay empty and reserved
   - capped 6S and CAN pairs are pre-routed to each bay (the J6248P uses an XT30(2+2) cable [m1])
   - the DAMIAO bay bolt circle is TBD for the fabricator
6. **Jade's calls for Craig's review:**
   - the bay is OD + 3 mm cradle wall all round
   - both lugs sit ahead of U, level with it
   - ground clearance is 5 mm with the skin on, over stance pitch −15° to +25°
   - the U keep-out is 15 s mm
   - "with margin" means ≤ 90 % of peak

Flags: OPEN_FLAGS E82 (per-size conflict table), E83 (J8006 24 V supply on 6S), E84. No other approved spec changed with this entry: the sizes, the mass cap, the AK45-10 knees, the knee range, 6S and the 3-DOF spec are unchanged.

## 2026-12-11, 4:06 PM PT — Foundational fall-recovery / get-up skills added to the walk pass 8 spec (Craig; spec logged by Jade)

Craig's brief of 4:06 PM PT adds a foundational fall-recovery / get-up skill set to the pass-8 spec, written in `docs/sim/FALL_RECOVERY.md` and linked from `docs/sim/WALK_MODE_PASS8.md` section 8. Spec and docs only: nothing was trained or tuned.

1. **Three reusable primitives:** fall cushioning (detection from the stabilizer's IMU-fused attitude and measured DCM; forward, backward and side contact postures; arm and leg compliance at impact), roll-over from supine to prone, and self-rise (knees → squat → stand). Chain: cushion → (roll-over if supine) → knees → squat → stand → hand-off to the 3 s stand check and the stabilizer.
2. **Ordering (Craig 4:06 PM PT):** these primitives are **prerequisites for any future sparring or dynamic-movement work** and are trained as foundational skills **before** any dynamic movement.
3. **Data hygiene:** practice falls, poses and seeds for training; held-out fall poses and seeds kept clean for one-shot validation, as in `sim/mujoco/eval_sets8.py`.
4. **Torque shortfall (hand-calculation ESTIMATE):** quasi-static squat-to-stand knee torque is over the AK45-10 peak (7.0 N·m) at every size except S at 90° knee flexion, and at all sizes at 120°; HD-M, L and HD need 1.4–1.9 × peak. Open in OPEN_FLAGS B24, with picks for Craig in the doc section 8.

Open items: OPEN_FLAGS B24. No approved spec changed with this entry.


## 2026-12-11, 4:35 PM PT — Hand design study: open questions and picks for Craig (Jade; for Craig's review)

Craig's brief of 3:57 PM PT: design the hands (grip strength, finger count, DOF per finger, actuator approach for fine motor control) for folding laundry, gripping a leash, holding a knife for cooking and, by 2040, hair-combing. Mass matters by the ankle logic. Compare tendon-driven and direct-drive fingers, with a target of human-comparable grip and sub-100 g fingers. Study: `docs/mechanical/HAND_DESIGN.md`, numbers from `bom/hands.py`. All paper ESTIMATES; nothing built or ordered.

Findings:
- **Configuration:** unchanged from the approved picks. Five digits, four motions per long finger and four in the thumb; 20 actuators per hand at HD-M, L and HD, and 13 at S, HD-S and M (coupled DIP, splay fan).
- **Approach (recommended):** tendon drive with the actuators in the chest pack. Swinging mass is 18–38 g per finger.
- **Grip, recommended:** 41–57 N per hand at the rated torque; 78 N as a short squeeze, capped by the stock 13 RW MCP pin. Today's hand makes 5.5–9.7 N.
- **Targets:** the robot-mass-scaled human grip is 100–123 N (men). The literal 538 N is 2.8–3.5 × the robot's weight and would need 1714 N on a pin that yields at about 500 N.
- **Direct drive:** adds 85–100 g per hand at the wrist (arm inertia +19–34 %, wrist payload 0 g at L and HD). Its MCP motor fits only at HD-M, L and HD.
- **What binds the tasks:** the wrist payload, the elbow push and the robot's floor grip (leash), not the fingers.

**Open questions, numbered picks (my recommendation in [brackets]):**

1. Grip-force target: (a) literal human 538 / 322 N; (b) robot-mass-scaled human 100–123 N continuous; (c) task-derived continuous (knife 42.8 N, leash hook to the 38–47 N release, pinch 2.5 N), with the mass-scaled grip as a short-squeeze goal. **[c]**
2. Finger actuator approach: (a) tendon, actuators in the chest pack, as today; (b) direct drive in the hand; (c) direct drive at the MCP at HD-M, L and HD only. **[a]**
3. MCP power flexor: (a) a stronger actuator class on each long finger's MCP (STS3215 class, +280 g and +249 cm³ in the chest pack per robot), torque-capped at 0.536 N·m; (b) STS3032 with the new geometry only; (c) today's hand. **[a]**
4. Finger force vs speed: (a) 3 mm spools with 4.0 s / 3.5 s mm MCP / PIP pulleys (about 2.4 × the force, about 0.4 × the speed); (b) keep the 5 mm spools. **[a]**
5. Leash: (a) hook grip with a torque-capped release at half the robot's slide load (38–47 N); (b) a pelvis-mounted leash point with a quick release; (c) hold with no release. **[a]**
6. Wrist payload: (a) extend the approved 1.5:1 wrist-flex stage to S, HD-S and M; (b) keep pick 6 as approved and cap hand loads at the payload (57–135 g). **[b]**, conservative.
7. Comb caps for 2040: (a) 5 N normal, 20 N/cm², 1.0 N along-hair pull, 4 N comb grip, 50 mm/s near the head, face excluded (all far under ISO/TS 15066 Table A.2); (b) other numbers. **[a]**
8. Knife scope for 2030: (a) soft foods with a light knife within the wrist payload; (b) a chef's-knife class (needs elbow and wrist upgrades first). **[a]**

**Jade's calls for Craig's review:**
- a new file, because `docs/mechanical/HANDS.md` is the firmware doc;
- "sub-100 g fingers" read as the mass that swings with the arm (the total with the chest actuators is given too);
- the model constants (μ 0.5, safety factor 2, the contact and hook levers, the release at 0.5 × the slide load, the pin at half its yield);
- the 3 mm spool and the 4.0 s / 3.5 s mm pulleys.

For the fabricator (HN1–HN7 in `docs/OPEN_FLAGS.md`): the power-flexor part pick, chest-pack brackets, the line rating and pulley prints, pad friction, leash release, current feedback and the 2040 comb force sensor.

No approved spec, servo, pick or joint stop changed with this entry.
