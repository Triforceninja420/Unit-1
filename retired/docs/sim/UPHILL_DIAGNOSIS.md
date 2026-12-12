# UPHILL_DIAGNOSIS.md — why walk pass 8 fails the 1° uphill (root cause, practice floors only)

*Jade, Dec 11 2026, about 5:50 PM PT (JAD-99). Brief: Craig's go on the 1° uphill fix (5:03 PM PT), then Craig's 5:38 PM PT priority: deliver a root-cause diagnosis of E92 (0 of 72 uphill 1° in docs/sim/STABILIZER_ENVELOPE.md) before more fix attempts. **Branch uphill-diagnosis-2026-12-11 (deleted 2026-12-11; content on main).** **Every number is a MuJoCo sim ESTIMATE, not a measurement.** No approved spec changed. Code: sim/mujoco/uphill.py (practice sets and the opt-in uphill option). Runner: Jade's pass-8 walk runner (not in the repo, same gap as E96).*

**Update 2026-12-11 (JAD-99, after Craig approved fix 1 at 5:50 PM PT):** the 50-of-72 (and the 5 -> 50 fix numbers) in sections 1, 3 and 4 used a slope estimate taken with 0.3 s of extra pre-walk stand on the walk robot. That start-state change alone cost 12 level passes (110 -> 98) and flipped HD-M. With the estimate taken on a clone of the robot (final runner), the shared pick gives 40 of 72 on the tuning floors and 43 of 72 on the never-searched check floors, and the per-size lean gives 54 of 72 on both, with level 110 -> 110 of 114. The diagnosis itself (failure mode, causes a-d, shank-mass A/B) is unchanged. See docs/sim/UPHILL_FIX.md sections 1 and 5.

## 1. Answer

- **Failure mode and timing.** With the serial ankle, the robot falls **backward during the walk**, not after the stop: median 3–11 of 14 landings, about 1.9–3.7 s after the start (the walk starts at 0.6 s). The DCM runs **26–33 mm behind** its reference on average at HD-S, M, HD-M, L and HD. S is the exception: it finishes the walk and then falls **forward** in the stand (7 of 12). E92's "backward collapse after the stop" fits none of the sizes as well as this does.
- **Root cause: the gait reference is not slope-aware (cause d), plus the dorsiflexion stop (cause a, stop not torque).** The planner and the commanded LIPM assume level gravity. On 1°, the body leans back against a reference that never moves forward, the stance ankle runs onto its dorsiflexion stop, and the robot sits back. A slope-aware reference alone takes the serial robot from **5 to 50 of 72** on the practice tuning floors.
- **With the RSU ankle the mode changes.** The full RSU model (mass, ±25° stops, coupled limits) falls **forward** at S, HD-S, M, L and HD with the ankle pinned on the −25° stop. Its torque is not the limit: the joint peaks at 20–43 N·m against the 40.8–56.9 N·m limit, and the motors at 45–90 of 97 N·m.
- **The +1.5 kg per shank is the main contributor on the RSU model once the reference is fixed:** 0 of 72 with the RSU mass against 20 of 72 with the serial shank mass (same fix). With the pass-8 reference unchanged the mass matters only at S (0 → 11 of 12).

## 2. Data hygiene

- **Practice floors only.** I generated new uphill 1.0° practice floors because none existed. FLOOR_TUNE has 0.25 / 0.75 / 1.5°, and FLOOR_EVAL up1, FLOOR_EVAL9, FLOOR_EVAL10, HOLD, FRESH and the stair held-out set are all held out.
  - **Sets:** sim/mujoco/uphill.py has PRACTICE_UP1 (12 tuning episodes) and PRACTICE_UP1_CHECK (12 check episodes, never searched).
  - **Draw:** random.Random(20261219), walk seeds 700–799. Those seeds are disjoint from 0–10, 100–199, 200–299 and 300–399 (the frozen sets) and from 500–599 (the envelope practice set). The test checks this from the set definitions.
  - **Perturbations:** knee ×0.975–1.025, friction ×0.6–1.0, pelvis mass +0–6 %.
  - **Digest:** sha256 b7a5b09f….
- **Also used (practice, not held out):** FLOOR_TUNE up 0.75° × ROBUST, as a partial run.
- **Disclosure:** one held-out episode was run by mistake. FLOOR_EVAL up1 × seed 0 at S was the runner smoke test at about 5:08 PM PT, and it fell. Nothing was tuned or picked on it, and it is reported nowhere else.
- **Rule:** strict, meaning no fall, a 3 s stand after the last step, end tilt ≤ 10° and clearance ≥ 20 mm. N = 12 per size and configuration unless stated.

## 3. Candidate causes (PRACTICE_UP1, pass-8 A picks)

| Size | Serial, pass 8 | Friction ×3 (slip) | Ankle stall raised to RSU, plant only | Stabilizer in gait (stab_gait 1) | Heel +15 mm | Oracle CoM lean only | Slope-aware reference (UP_PICK) |
|---|---|---|---|---|---|---|---|
| S | 5 | 1 | 0 | 0 | 0 | 0 | 10 |
| HD-S | 0 | 0 | 0 | 0 | 0 | 0 | 5 |
| M | 0 | 3 | 0 | 0 | 0 | 0 | 12 |
| HD-M | 0 | 0 | 0 | 0 | 0 | 5 | 12 |
| L | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| HD | 0 | 0 | 0 | 0 | 2 | 0 | 11 |
| **Total /72** | **5** | **4** | **0** | **0** | **2** | **5** | **50** |

**(a) Ankle pitch torque, saturation and the stop**
- **Serial ankle:** the stance ankle reaches **−29.5 to −31.3°** of dorsiflexion (minimum over the runs, all six sizes), which is on the serial −30° stop. The net pitch torque is pinned at the 11.65 N·m stall. The command peaks at 1.4× (S) to 3.7× (HD-S) of stall, and the stance ankle sits at stall in 1–9 % of loaded ticks.
- **Raised stall alone fixes nothing:** with the plant stall raised to 40.7–56.5 N·m, the count is 0 of 72, because the stop and the reference stay the same.
- **RSU ankle:** the joint peaks at 20–43 N·m against 40.8–56.9 N·m, and the motors at 45–90 of 97 N·m. The median minimum ankle angle is −25.0°, which is on the ±25° stop in every size.
- **Verdict:** torque is **ruled out** as the root cause. The **dorsiflexion stop is confirmed** as a contributor: the uphill walk needs more than the 28.8–29.9° the level walk already uses (E90), and the RSU ±25° leaves less.

**(b) Foot contact geometry**
- **Toe stub:** not possible in this sim. A slope is modelled by rotating gravity, so the floor stays a flat plane under the feet. A real ramp could stub a toe; this model cannot test it (new flag).
- **Toe edge:** the CoP sits at the toe edge in 0–2 % of single-support ticks with the serial ankle.
- **Heel edge:** the CoP sits at the heel edge in 66 % of single-support ticks at HD-S, 19 % at HD-M and 12 % at M, against 1–5 % at S, L and HD. The sole box reaches 13.6–17.8 mm behind the ankle axis and 40.6–52.8 mm ahead (the collision box the controller uses).
- **Heel +15 mm ablation (sole box and controller CoP box):** 2 of 72, against 5 of 72 for the pass-8 walk.
- **Verdict:** the short heel is a real backward-authority limit at HD-S, but it is **ruled out as the main cause**.

**(c) CoM placement and lean**
- **CoM behind:** confirmed. The DCM runs 26–33 mm behind the reference (mean over the walk) at every size except S (10 mm).
- **CoM shift alone is not enough:** an oracle CoM shift of z_c·tan(1°) helps only HD-M (5 of 12). Shorter steps alone help only M (6 of 12).
- **Trunk lean plus CoM shift plus shorter steps works:** see (d). The CoM must move forward through the trunk and hips, not by shifting the pelvis over the feet.

**(d) Control tuning: the reference and the stabilizer are not slope-aware**
- **Confirmed as the root cause.**
  - **Planner and commanded LIPM:** they assume level gravity. The pass-8 stabilizer is gated off in the gait at most sizes (stab_gait 0), and switching it on (stab_gait 1) gives 0 of 72.
  - **Slope-aware option:** with the estimated slope, a trunk pitch of 2 × pitch_hat, a CoM lean of 0.5 × z_c·tan(pitch_hat) and steps 40 % shorter, the count goes from 5 to **50 of 72**.
  - **Check set (practice, never searched; partial because the run was stopped for this brief):** S 1 → 10 of 12, HD-S 0 → 4 of 12, M 0 → 2 of 2 run.
- **Estimator note:** pitch_hat (encoder flat-foot attitude minus the gravity-referenced IMU, with a residual bias of ±0.25° after a level-floor calibration) reads a 1.0° floor as **2.1–3.1°**. The heel pads compress, so the body really does lean back further than the floor slope. The gains act on that estimate, and a 0.8° dead band keeps the option off on level floors (estimates of −0.09 to +0.58° on level floors).

**L** fails every variant (0 of 12), falling backward after 4–6 landings. That matches L's level-floor weakness (FLOOR_EVAL A 11 of 81, docs/sim/L_STANDING_ANALYSIS.md). It needs the L fix before an uphill fix can show.

## 4. Shank-mass A/B (RSU model, Craig's explicit check)

The models are JAD-94's conversions (sim/mujoco/rsu_ankle.py, commit 17152c1): rsu is the full model of record, and rsu_nomass is the same model with the shank mass left at the serial-ankle value. The stops, coupled limits, armature and controller ratings are identical between them.

| Size | rsu, pass-8 ref | rsu_nomass, pass-8 ref | rsu + UP_PICK | rsu_nomass + UP_PICK |
|---|---|---|---|---|
| S | 0 | **11** | 0 | 9 |
| HD-S | 0 | 0 | 0 | **8** |
| M | 0 | 0 | 0 | 0 |
| HD-M | 0 | 0 | 0 | 0 |
| L | 0 | 0 | 0 | 0 |
| HD | 0 | 0 | 0 | 3 |
| **Total /72** | **0** | **11** | **0** | **20** |

- **Fall direction:**
  - **rsu:** forward at S, HD-S, M, L and HD (0 backward falls out of 60), and backward at HD-M (9 of 12).
  - **rsu_nomass:** backward, like the serial robot (59 of 61 falls).
- **What this means:** the +1.5 kg per shank, 73–135 mm ahead of the toes, moves the robot from sitting back to pitching forward over the −25° stop.
- **FLOOR_TUNE up 0.75° × ROBUST (practice, partial):** S rsu 0/9, rsu_nomass 8/9, serial 2/9; HD-S 0/9 in all three.
- **Verdict:** the shank mass **is the main contributor on the RSU model**. Without it, the reference fix starts to work at S, HD-S and HD. It is not the cause of E92's serial-model failures, where the mass is not modelled.

## 5. Fixes, ranked by likely impact

1. **A slope-aware gait reference** (sim/mujoco/uphill.py UP_PICK): estimated slope → trunk lean, CoM lean and step shortening. Sim evidence: serial 5 → 50 of 72 (tuning) and 1 → 10 of 12 at S (check), and RSU-nomass 11 → 20 of 72. This is a controller change only. **[Recommended first.]**
2. **An RSU retune pass, with the mass and the ±25° stop in the loop** (practice sets only), aimed at a stance posture that keeps the ankle 3–5° inside the dorsiflexion stop (less knee and ankle flexion, or a forward trunk). Evidence: every RSU run sits on the −25° stop, while torque is only 35–76 % of the limit. Fix 1 alone gives 0 of 72 on the full RSU model, so fix 1 needs this pass too.
3. **Moving the RSU motor mass up or back on the shank** (a design question, E82/E90 territory). Evidence: 0 → 11 of 72 (pass-8 reference) and 0 → 20 of 72 (fix 1) when the shank mass is put back to the serial value. Worth a paper check before any drawing change.
- **Not recommended now:** a longer heel (+15 mm gives 2 of 72) and turning the stabilizer on in the gait (0 of 72).

## 6. Picks for Craig

1. **Fix order:** fix 1 (slope-aware reference) now on the serial model of record, then the RSU retune pass (fix 2) on practice sets. [Yes, in that order]
2. **E90 dorsiflexion:** keep ±25° and change the gait posture, or ask for a deeper RSU dorsiflexion stop (needs a kinematics check). [Keep ±25° and change the gait first]
3. **RSU motor mass position on the shank:** study moving the bay mass up or back (paper check only). [Yes, paper check after fix 2]

## 7. Jade's calls for Craig's review

- The practice floors are exactly 1.0°, the FLOOR_EVAL angle, but with new walk perturbations, so no held-out episode is reused. FLOOR_EVAL10 avoids 1.0 ± 0.05° by design.
- One shared UP_PICK for all six sizes instead of per-size picks, because N = 12 is too small for per-size tuning.
- The IMU's static bias is assumed calibrated out on a level floor at bring-up (±0.25° residual). Without that, sensors.py's 1.5° bias is larger than the slope itself (bench item for the fabricator).
- A held-out episode was run by mistake (section 2). It was disclosed and not used.
- The fix verification on the check set was stopped part-way for Craig's 5:38 PM PT priority.
