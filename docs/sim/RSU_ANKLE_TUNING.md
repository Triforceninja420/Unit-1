# RSU_ANKLE_TUNING.md — RSU ankle tuning pass on practice sets (branch only)

Written 2026-12-11 (PT) by Jade. Craig approved the pass at 5:28 PM PT (OPEN_FLAGS E89, E90), the stab_gait grid at 5:44 PM PT and the uphill and posture picks at 5:50 PM PT, and the +17 mm heel variant at 6:13 PM PT. At 6:30 PM PT Craig approved a deeper controller re-tune (round 4, section 11) and kept the serial ankle as the sim of record until the RSU robot walks. This work is on branch `rsu-ankle-tuning-2026-12-11` only. It is not merged to main without Craig's explicit go. All numbers are MuJoCo sim ESTIMATES on the full RSU model (stops, coupled limits, armature and motor mass), from `sim/mujoco/rsu_tune.py`, written to `sim/mujoco/results/rsu_ankle_tuning.json`.

## 1. Verdict

- **The tuning pass did not make the RSU robot pass at any size.** After three rounds of gait search, strict stand is 0 of 19, practice floors 0 of 11 and 1 deg uphill 0 of 12 at every size. The strict rule is no fall, end tilt 10 deg or less, and clearance 20 mm or more.
- **There is partial progress.** The robot stays upright (does not fall) in 11 of 19 stand runs at HD-M and 7 of 19 at HD, up from 0 of 19 before. HD-M also stays upright in all 12 uphill runs. But the upright runs barely step (seed 0 speed 0.077 m/s at HD-M, 0 at the other sizes), so they fail on clearance.
- **Correction (6:55 PM PT, round 4; measured at 7:20 PM PT, section 12):** the upright runs do not fail on measured clearance. The clearance probe measures the serial ankle's stage geoms against the other leg, and the RSU model has no stage geoms, so clearance is never measured on the RSU model (None in every run) and the strict rule cannot pass there. See section 11 and OPEN_FLAGS E112. The upright runs also move far slower than planned (0.00-0.09 m/s against 0.18-0.38 m/s planned), so they are not walking.
- **The driver is still the AK45-10 knee under the RSU shank mass.** At L the knee is saturated for 0.134 s at a time on the RSU model, against 0.006 s serial. Step length, timing, lift, knee flexion, heel strategy, ankle gain, CoM offset and trunk lean (the gait levers) do not fix this (new flag E107).
- **The in-gait stabilizer does not help.** stab_gait 0.03 and 0.075 give fewer upright runs than 0 at every size that has any. Serial picks stay at stab_gait 0.
- **The +17 mm longer heel does not change the result.** Practice floors stay strict 0 of 11 at every size with either heel. With the CoM 5 mm back, it adds 1 upright floor at HD and HD-M (6 -> 7 of 11) over the current heel (section 5).
- **The posture target was not reached.** No posture candidate kept upright stance 3-5 deg inside the 25 deg stop. Every candidate that stayed upright went past 22 deg. Upright runs sit at the stop (25.0-25.7 deg).

## 2. Per-size results

Strict pass counts. "Upright" means no fall. RSU before = pass-8 picks unchanged (`sim/mujoco/results/parallel_ankle_sim.json`). RSU after = the pick of record (round 2, section 4).

| Size | Serial stand /19 | Serial floors /11 | RSU before stand /19 | RSU before floors /11 | RSU after stand /19 (upright) | RSU after floors /11 | RSU after uphill /12 (upright) |
|---|---|---|---|---|---|---|---|
| S | 19 | 9 | 0 | 0 | 0 (1) | 0 | 0 (0) |
| HD-S | 17 | 5 | 0 | 0 | 0 (0) | 0 | 0 (0) |
| M | 19 | 5 | 0 | 0 | 0 (0) | 0 | 0 (0) |
| HD-M | 19 | 7 | 0 | 0 | 0 (11) | 0 | 0 (12) |
| L | 17 | 3 | 0 | 0 | 0 (0) | 0 | 0 (0) |
| HD | 19 | 8 | 0 | 0 | 0 (7) | 0 | 0 (4) |

Uphill = PRACTICE_UP1: 12 runs on a 1 deg uphill floor, seeds 700-799, generator seed 20261219, from the uphill script on branch `uphill-diagnosis-2026-12-11` (commit ae16c28; digest b7a5b09f9fcf...). The RSU before uphill count and serial uphill counts were not run in this pass.

## 3. stab_gait grid (Craig, 5:44 PM PT)

Round-2 pick at each size, all 19 ROBUST + TUNE runs. Strict / upright of 19, then peak dorsiflexion over all runs.

| Size | 0 | 0.03 | 0.075 |
|---|---|---|---|
| S | 0 / 1, 25.19 deg | 0 / 1, 25.25 deg | 0 / 0, 25.19 deg |
| HD-S | 0 / 0, 25.04 deg | 0 / 0, 25.04 deg | 0 / 0, 25.04 deg |
| M | 0 / 0, 24.97 deg | 0 / 0, 24.97 deg | 0 / 0, 24.96 deg |
| HD-M | 0 / 11, 25.14 deg | 0 / 4, 25.14 deg | 0 / 1, 25.14 deg |
| L | 0 / 0, 26.12 deg | 0 / 0, 26.11 deg | 0 / 0, 25.96 deg |
| HD | 0 / 7, 27.88 deg | 0 / 1, 29.82 deg | 0 / 3, 29.89 deg |

The optional variants (ankle feed-forward, roll-only, double-support-only) were not run, because the plain gain already makes things worse.

## 4. The search

- **Round 1:** step length, knee flexion, pelvis drop, heel, push and ankle gain k_ank. 12 candidates x 6 runs at HD and L. Nothing stood.
- **Round 2:** step length L, step time T, lift, swing knee, stance knee, trailing heel and k_ank at all six sizes. Selection on 6 ROBUST + TUNE runs; the pick is scored on all 19 stand runs and FLOOR_TUNE x seed 0. These are the picks of record.
- **Round 3 (posture, Craig 5:50 PM PT):** CoM offset (0 to -15 mm), trunk lean (-0.05 to +0.05 rad), stance knee and step length, 10 candidates per size. Selection used 4 stand runs + 2 uphill runs, with candidates whose upright runs pass 22 deg ranked last. The ranking let a candidate with no upright runs pass that gate, so its picks fell more than round 2. The `--finalize` step keeps the round-2 pick when the posture pick has fewer upright runs or upright dorsiflexion over 22 deg. That happened at every size, and the round-2 pick got its own 12 uphill runs.
- **Peak dorsiflexion after the gait change:** upright runs 25.0-25.7 deg (at the stop). Falling runs reach 28.7 deg at HD in round 2 and 29.9 deg in the stab_gait grid. Those are falls hitting the stop.
- **Slope-aware step plan (Craig 5:50 PM PT, item c):** not integrated. The uphill job's UP_PICK (up_lean 0.5, up_step 0.2, up_trunk 2.0, up_dead_deg 0.8, with slope estimation) is still on its own branch. It is left until the RSU robot walks on flat floor, since 0 of 19 flat stand runs pass.

## 5. Longer heel, +17 mm (Craig, 6:13 PM PT)

Practice floors only (FLOOR_TUNE x seed 0, 11 floors). The flat rear contact sits 6.0-7.5 mm behind the ankle axis today. The +17 mm variant lengthens the heel contact rearward at run time, the same change as the heel study script on branch `envelope-picks-2026-12-11` (the heelmid and heel_bottom boxes and the heel pad grow rearward, and the pad mass is added). The sole drawing does not change. At +17 mm, 4 candidates per size were tried around the pick of record: the pick, trailing heel toggled 0 <-> 6 deg, k_ank toggled 1 <-> 2, and CoM 5 mm back (x size scale). Where any of them stayed upright, the CoM-back candidate was also run on the current heel as a control.

Floors strict / upright of 11 (best +17 mm candidate in brackets):

| Size | Current heel, pick | Current heel, CoM 5 mm back | +17 mm, pick | +17 mm, best |
|---|---|---|---|---|
| S | 0 / 0 | 0 / 2 | 0 / 1 | 0 / 1 [heel 0 deg] |
| HD-S | 0 / 0 | not run | 0 / 0 | 0 / 0 [pick] |
| M | 0 / 0 | not run | 0 / 0 | 0 / 0 [k_ank 2] |
| HD-M | 0 / 4 | 0 / 6 | 0 / 4 | 0 / 7 [CoM back] |
| L | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 1 [k_ank 2] |
| HD | 0 / 3 | 0 / 6 | 0 / 3 | 0 / 7 [CoM back] |

- **Neither heel passes a floor at any size (strict 0 of 11).**
- The longer heel alone (same pick) changes nothing: the upright counts are equal at every size.
- With the CoM 5 mm back, the +17 mm heel adds 1 upright floor at HD and HD-M (6 -> 7 of 11), and the current heel does better at S (2 against 1). Most of the gain comes from the CoM shift, not the heel.
- Peak dorsiflexion on the +17 mm floors: 24.96-30.09 deg (falls at HD reach 30.1 deg).

## 6. Data hygiene

Only ROBUST + TUNE, FLOOR_TUNE and PRACTICE_UP1 were run. HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, the stair held-out set and PRACTICE_UP1_CHECK were not run. Sets digest 3250de7988495a746ca6926c08cdb1ac9b43b49eb7779288cf0ec3d618c54f62. Compute: 2 worker processes; about 50 min in total, over the 30 min asked for.

## 7. Jade's calls for Craig's review

- Kept the round-2 picks as the RSU picks of record, instead of the round-3 posture picks (section 4).
- Did not run the optional stab_gait variants (section 3).
- Did not integrate the slope-aware step plan yet (section 4).
- Ran the +17 mm heel on practice floors only (no stand runs), with a 4-candidate tune and a CoM-back control on the current heel (section 5).
- Numbered the new flag E107, not E91, because main already goes up to E106.

## 8. Picks for Craig

Both answered by Craig at 6:30 PM PT as recommended (yes, yes).

- [x] **A deeper RSU controller re-tune that includes the torque layer, admittance and knee load, on practice sets.** Jade's pick: [yes]. The gait levers alone did not get any size to pass.
- [x] **Keep the serial STS3250 ankle as the sim of record until the RSU robot walks.** Jade's pick: [yes].

## 9. For the fabricator

- Whether the RSU motor mass on the shank can be moved up or reduced (cradles, cranks, rods). This is the main lever outside the controller (E107).

## 10. Open items

- E112 (6:55 PM PT, renumbered from E108): the RSU envelope clearance; measured in section 12.
- E107 (new): the AK45-10 knee saturates under the RSU shank mass, and gait-only levers do not fix it.
- E89 and E90: updated with these results. E95 (heel length): RSU +17 mm result added.

## 11. Round 4: controller re-tune (Craig, 6:30 PM PT)

Craig approved a deeper re-tune that includes the torque layer, admittance and knee load (E107). The serial STS3250 ankle stays the sim of record until the RSU robot walks. Practice and tuning sets only. All numbers are MuJoCo sim ESTIMATES.

**Search** (`rsu_tune.py --retune`): 16 candidates per size around the pick of record (candidate 0 is the pick itself). Every knob is a multiplier on the pick's value:
- torque layer: error clamp ef 0.6 / 1 / 1.5, speed governor kg 0.5 / 1 / 2, knee-only ef 0.5 / 0.75 / 1 and knee rate limit vf 0.2 / 0.5 / 1;
- admittance: k_adm 0.5 / 1 / 1.5, adm_lim 0.5 / 1 / 2, adm_tau 0.5 / 1 / 2;
- knee load: stance knee 0.5 / 0.7 / 1, knee kp 0.7 / 1 / 1.3, knee kv 0.5 / 1 / 2.

Selection used 6 runs per candidate (4 stand, 1 floor, 1 uphill). The key is: strict, then upright, then upright runs at 22 deg dorsiflexion or less, then shorter knee saturation. A run that fell never counts in the dorsiflexion term. The posture-round bug is fixed the same way: a candidate with no upright runs no longer passes the 22 deg check. The pick was then run on all 19 stand runs, 11 floors and 12 uphill runs, and the old pick was rerun on the 19 stand runs to measure its knee saturation. Wall time was 13.6 min at 2 worker processes, on a box with load about 8-12 on 8 cores.

**Results, strict / upright, before (pick of record) -> after (round-4 pick):**

| Size | Stand /19 | Floors /11 | Uphill /12 | Knee saturation on stand, longest / mean (s) | Speed of upright runs (m/s) / planned |
|---|---|---|---|---|---|
| S | 0/1 -> 0/0 | 0/0 -> 0/2 | 0/0 -> 0/12 | 0.093 / 0.009 -> 0.045 / 0.007 | 0.01-0.06 / 0.23 |
| HD-S | 0/0 -> 0/0 | 0/0 -> 0/0 | 0/0 -> 0/0 | 0.032 / 0.016 -> 0.015 / 0.007 | none upright / 0.38 |
| M | 0/0 -> 0/0 | 0/0 -> 0/1 | 0/0 -> 0/7 | 0.024 / 0.013 -> 0.017 / 0.013 | 0.03-0.04 / 0.36 |
| HD-M | 0/11 -> 0/15 | 0/4 -> 0/6 | 0/12 -> 0/0 | 0.063 / 0.031 -> 0.053 / 0.012 | 0.04-0.08 / 0.22 |
| L | 0/0 -> 0/3 | 0/0 -> 0/2 | 0/0 -> 0/0 | 0.231 / 0.169 -> 0.298 / 0.168 | 0.00-0.03 / 0.30 |
| HD | 0/7 -> 0/19 | 0/3 -> 0/7 | 0/4 -> 0/7 | 0.102 / 0.053 -> 0.074 / 0.070 | 0.02-0.05 / 0.18 |

"Knee saturation" is the longest continuous time either knee spends at 99 % of stall or more, taken from the harness. The 0.134 s figure in E107 came from an earlier single-run diagnosis. This instrument reads 0.231 s at L on the old pick.

**What it means:**
- **Upright counts rose at five sizes.** HD now stays upright in all 19 stand runs (from 7). S and M stay upright uphill (12 and 7 of 12). HD-M trades its 12 uphill for 15 stand.
- **Nothing passes strict, and that part is a measurement gap** (E112): the clearance probe has no geometry to measure on the RSU model. Every upright run has end tilt of 10 deg or less.
- **The robot is not walking.** Upright runs move at 0.00-0.09 m/s against 0.18-0.38 m/s planned. A strict pass from a fixed clearance probe would not show the RSU robot walks.
- **The knee is still the limit at L.** Knee saturation fell at S, HD-S, HD-M and HD. At L it got worse: longest 0.231 -> 0.298 s, mean unchanged. Controller knobs do not fix the L knee (E107).
- Upright stance still sits at the 25 deg stop (25.1-25.8 deg). No size reached the 22 deg target.

**Jade's calls for Craig's review:**
- The round-4 pick becomes the RSU pick of record at S, HD-S, M, L and HD. HD-M keeps its round-2 pick, because the round-4 pick loses all 12 uphill runs (27 upright runs in total before, 21 after).
- No new clearance geometry was invented for the RSU model. Strict counts on the RSU model stay "not measurable" until E112 is decided.

**Picks for Craig:**
- [ ] **How to check leg clearance on the RSU ankle** (E112): the distance from the front-stacked motor bays, cranks and rods to the other leg, with the same 20 mm margin as the serial stage. Jade's pick: [yes, bay envelope vs the other leg, 20 mm].
- [ ] **Add a walking-speed floor to the RSU pass rule** (for example at least 50 % of the planned speed), so standing still does not count as a walk. Jade's pick: [yes, 50 %].

**For the fabricator:** the L-size knee saturates with any controller setting tried. Whether L can use a higher-torque knee option or carry less shank mass is a fabricator question, not one for Craig.


## 12. Clearance check and walking-speed rule, re-scored (Craig, 6:56 PM PT)

Craig picked all three at 6:56 PM PT. (1) **RSU leg clearance** is the minimum distance from the RSU motor bays, cranks and rods to the other leg, with the same 20 mm margin as the serial stage. (2) The **RSU pass rule adds a minimum walking speed**: at least 50 % of the planned speed, so standing still does not pass. (3) The one-shot held-out push check (STAND_EVAL9) is **held** until the RSU ankle can pass; it and every other held-out set were not run. All numbers are MuJoCo sim ESTIMATES.

**The clearance envelope** (`rsu_ankle.clearance_shapes`, from the same chains as `docs/mechanical/PARALLEL_ANKLE_RSU.md`): per leg, the two motor cradles (cylinders, radius 41 mm, length 68.5 mm), the two crank plates (18 mm wide, 4 mm thick boxes) and the two rods (capsules at the rod diameter). The cranks and rods follow the actual ankle pitch and roll at every probe tick (every 4th control tick, while upright); the right leg is the mirror image. The shapes have no mass and no contact, so the dynamics do not change. The probe measures them against the other leg's foot, toes, shank and ankle, and against the other leg's envelope. The envelope is conservative (the rod ends and the plate corners are rounded up), so a small shortfall may be CAD margin; a large one is not.

**The rule** (`rsu_ankle.strict_rsu`): no fall, end tilt 10 deg or less, clearance 20 mm or more, and measured speed at least 50 % of the planned speed. The serial rule (`strict`) is unchanged. The tuning scores in `sim/mujoco/rsu_tune.py` now use `strict_rsu`. Eight new tests pin it (`test/sim/test_rsu_ankle.py`).

**Re-score, no new tuning** (`sim/mujoco/rsu_tune.py --rescore`): the pick of record of each size and the other round's pick were rerun on the practice sets only (ROBUST + TUNE 19, FLOOR_TUNE x seed 0 11, PRACTICE_UP1 12), 2 worker processes, about 12 min wall. The converted models were regenerated with the envelope and differ from the first set by 0.1 g of total mass, and these walks are sensitive, so the upright counts moved by 0 to 2 runs from section 11.

Pick of record, strict under the new rule / upright (stand /19, floors /11, uphill /12):

| Size | Pick | Stand | Floors | Uphill | Worst clearance (mm) | Best speed, share of planned |
|---|---|---|---|---|---|---|
| S | round 4 | 0 / 0 | 0 / 2 | 0 / 12 | -35.5 | 32 % |
| HD-S | round 4 | 0 / 0 | 0 / 0 | 0 / 0 | -56.0 | 0 % |
| M | round 4 | 0 / 0 | 0 / 1 | 0 / 4 | -78.1 | 10 % |
| HD-M | round 2 | 0 / 9 | 0 / 6 | 0 / 11 | -56.9 | 37 % |
| L | round 4 | 0 / 2 | 0 / 1 | 0 / 0 | -75.6 | 9 % |
| HD | round 4 | 0 / 18 | 0 / 7 | 0 / 11 | -76.0 | 34 % |

The other round's pick (before the round-4 re-tune at all sizes but HD-M, where it is the round-4 pick) is also 0 strict everywhere: upright S 1 / 0 / 1, HD-S 0 / 0 / 0, M 0 / 0 / 0, HD-M 16 / 4 / 0, L 0 / 0 / 0, HD 6 / 2 / 7.

**Both new parts of the rule fail on their own.**
- **Clearance:** no upright run reaches 20 mm. The worst runs are 35-78 mm inside the envelope of the other leg. The legs swing together (hip roll about 0.27 rad, stance width down from 112 mm to 61 mm at HD in one run), so this is mostly the wobble of the walk, not the drawing alone.
- **Standing envelope gap, both legs at neutral (no walk):** S 8.3 mm, HD-S 14.3 mm, M 21.1 mm, HD-M 27.5 mm, L 34.0 mm, HD 34.0 mm. **S and HD-S are under the 20 mm margin before any step**, because the leg spacing there is 86 and 92 mm and each leg's stack is 68.5 mm wide plus the crank plates (E112).
- **Speed:** the best upright run reaches 37 % of the planned speed (HD-M), so no run passes the 50 % rule. Upright runs mostly shuffle.

**Jade's recommendation and picks for Craig:**
- [ ] **Add a stance-width lever to the RSU re-tune** (hip-roll offset that widens the feet, practice sets only, 2 processes), so the walk keeps the legs apart. This is the next lever that matters for clearance at M to HD. Jade's pick: [yes].
- [ ] **Keep the 20 mm clearance margin at every size**, including S and HD-S, where the standing gap is already under it. A looser margin at the small sizes would hide a real leg-spacing problem. Jade's pick: [yes, keep 20 mm].

**For the fabricator:** check the S and HD-S leg spacing against the RSU bays in CAD (standing envelope gap 8.3 mm and 14.3 mm against 20 mm), and whether a narrower cradle or crank plane is possible.
