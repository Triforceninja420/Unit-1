# KUNGFU_VOCABULARY_2026-12-15.md — Unit-1 kung fu move vocabulary and scope (fictional-ceiling hardware)

Scope doc (Jaden, Dec 15, 2026, Craig on the voice call, 1:06 AM PT: "all forms of kung fu on the imaginary hardware"). Documentation of scope and status; the sim work it points to is in `sim/mujoco/kungfu_zerofall.py`. MuJoCo ESTIMATES, PRACTICE seeds only. Nothing ordered, nobody contacted.

## 1. Bar and order

- **Bar (Craig, Dec 15):** every form at every weight (104.58, 106.11, 107.64, 107.80 and 109.26 kg) reaches **19/19 clean executions** on the 19 practice perturbations. Clean means no fall and all of criteria C1–C10 of the zero-fall harness spec met, including C10 at full speed (strike time ±0.1 s, height or reach within 5 %, strike speed ≥ 95 % of the reference).
- **Order:** the original five moves first, then new forms by value, cheapest on the existing controller first: stances, then blocks, then basic strikes, then kicks, then footwork and transitions, then short form sequences.
- **Out of scope for now:** anything that needs an opponent model or new hardware (section 4).

## 2. Categories that apply to a six-foot humanoid

Standard categories in Chinese martial arts teaching (Changquan / Shaolin basics, from general knowledge, uncited): stances (bu xing), hand strikes and palm work (quan, zhang), blocks and parries, kicks (tui fa), sweeps, throws and takedowns (shuai), joint locks (qin na), footwork and transitions (bu fa), jumps and aerials, ground falls, short forms (tao lu) and weapons.

Priority key: **P0** the original five; **P1** stances; **P2** blocks; **P3** basic strikes; **P4** kicks; **P5** footwork and transitions; **P6** short forms; **OUT** out of scope for now.

Status key: **done** = 19/19 clean at all five weights; **in progress** = implemented in the harness, with counts in section 6; **planned** = not implemented yet.

## 3. Vocabulary

| Form | Category | Priority | Hardware needs (ceiling) | Controller needs | Status (Dec 15) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Rapid punch combo (4 punches in 2.0 s) | Strike | P0 | Elbow 469 N·m / 31 rad/s, shoulder pitch 500 N·m / 7.9 rad/s; shoulder yaw above its 35 N·m ceiling row | Impact absorption, hip-yaw couple through both feet | in progress (0/95 clean) |
| Roundhouse kick | Kick | P0 | Hip roll ≥ 75° range, hip roll 662 N·m | Single-support momentum control, swing-foot return | in progress (0/95 clean) |
| Low sweep | Sweep | P0 | Deep single-leg crouch, hip yaw 567 N·m | Low single support, yaw arc clear of the floor | in progress (0/95 clean) |
| Spinning heel kick | Kick | P0 | Foot yaw pivot (sole plate on a bearing in this ceiling), 62 N·m brake, lock | Two-feet wind-up, free-pivot spin, re-plant and brake | in progress (0/95 clean) |
| Jump kick | Kick / aerial | P0 | Knee 699 N·m, ankle pitch 844 N·m | Take-off, flight, landing absorption (C9) | in progress (0/95 clean) |
| Horse stance (ma bu) | Stance | P1 | None beyond walking | Deep double-support hold | done (19/19 at all five weights) |
| Crane stance (du li bu) | Stance | P1 | None beyond walking | Static single support, swing knee raised | in progress (50/95 clean) |
| Bow stance (gong bu) | Stance | P1 | None | Step-out planner (the feet must move) | planned |
| Cat stance (xu bu) | Stance | P1 | None | Rear-leg weight shift, front toe touch | planned |
| Drop stance (pu bu) | Stance | P1 | Knee ≥ 135°, hip roll ≥ 75° | Very low single-leg crouch | planned |
| Cross stance (xie bu) | Stance | P1 | Hip yaw range | Crossed-feet support polygon, sole-gap check | planned |
| Rising block | Block | P2 | Shoulder pitch 7.9 rad/s; shoulder yaw above its 35 N·m row | Arm task while holding a horse stance | in progress (0/95 clean) |
| Inward block | Block | P2 | As rising block | As rising block | done (19/19 at all five weights) |
| Low (downward) block | Block | P2 | As rising block | As rising block | done (19/19 at all five weights) |
| Palm parry, cross block | Block | P2 | As rising block | As rising block | planned |
| Single straight punch (chong quan) | Strike | P3 | Elbow and shoulder pitch rows; shoulder yaw above its 35 N·m row | Impact absorption | done (19/19 at all five weights) |
| Palm strike, back fist, hook, uppercut | Strike | P3 | Shoulder roll and yaw rows | Impact absorption, torso turn | planned |
| Elbow strike | Strike | P3 | Shoulder and hip yaw rows | Close-range torso turn | planned |
| Front snap kick | Kick | P4 | Hip pitch 725 N·m, knee 20.8 rad/s | Single support | planned |
| Side kick | Kick | P4 | Hip roll ≥ 75° range | Single support with lateral lean | planned |
| Back kick, spinning back kick | Kick | P4 | Pivot (spinning version) | As the spinning heel kick | planned |
| Inside and outside crescent kicks | Kick | P4 | Hip roll and yaw ranges | Single support, yaw arc | planned |
| Axe (heel) kick | Kick | P4 | Hip flexion ≥ 105° | Single support, high leg | planned |
| Stepping forward, back and sideways in stance | Footwork | P5 | None | Stepping planner for kung fu stances (separate from the walking stack) | planned |
| 180° turn, stance changes | Transition | P5 | Pivot | Pivot use in double support | planned |
| Short form, e.g. Wu Bu Quan (five-stance form) | Form | P6 | All of the above | Sequencing and transitions | planned |
| Throws and takedowns (hip throw, shoulder throw, leg reap) | Throw | OUT | Gripping hands | **Needs an opponent / partner model** (mass, contact, grip) | out of scope |
| Joint locks (qin na) | Lock | OUT | Hand grip, wrist torque | **Needs an opponent model** | out of scope |
| Butterfly, tornado and 540 kicks, kip-up | Aerial / ground | OUT | Fall-safe body shell, more jump power than the ceiling knee row | Aerial rotation control, torso ground contact | out of scope (new hardware) |
| Falls, rolls, ground fighting | Ground | OUT | Fall-safe shell and padding | Whole-body ground contact | out of scope (new hardware) |
| Weapons forms (staff, sword) | Weapons | OUT | Grip and wrist torque, a weapon model | Tool dynamics | out of scope |

## 4. Out of scope, with reasons

- **Throws, takedowns and joint locks** need a partner model (mass, compliance, grip contact), which the sim does not have. Without one, a "throw" would only be a scripted arm motion and would test nothing real.
- **Aerial kicks beyond the jump kick, kip-ups, falls, rolls and ground work** need new hardware: a fall-safe shell and padding, and more jump power than the ceiling knee row. Today's ceiling covers one jump kick.
- **Weapons** need a gripping hand with wrist torque (the ceiling wrist row is 17 N·m) and a weapon model.

## 5. Hardware ceiling gaps the forms exposed (Dec 15 runs)

- **Shoulder yaw** is rated 35 / 14 N·m in the ceiling table. That row was sized for a manipulation stand-in, not kung fu. The rising block and the punch combo saturate it for more than 20 ms (C6). The single straight punch passes once the struck arm yields for 0.6 s after impact. The ceiling table needs a kung fu row (demand × 1.25, the method of the other rows). It was **not** raised in these runs.
- **Girdle and neck joints** have no ceiling row. The harness caps them at 150 N·m (ESTIMATE), and the arm forms saturate the girdle protraction joint.
- **Sole-plate pivot:** the sim's spin pivot carries the whole 0.40 × 0.22 m ceiling sole. The fabricator spec (`docs/sim/FOOT_PIVOT_SPEC_2026-12-14.md`) has a 90 mm tread, so the real spin would balance on a far smaller disc.

## 6. Status (Dec 15 runs, 19-run screens; no 299-run confirmation was run)

| Form | 104.58 kg | 106.11 kg | 107.64 kg | 107.80 kg | 109.26 kg | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Rapid punch combo | 0/19 (falls 19) | 0/19 (falls 19) | 0/19 (falls 19) | 0/19 (falls 19) | 0/19 (falls 19) | in progress |
| Roundhouse kick | 0/19 (falls 19) | 0/19 (falls 19) | 0/19 (falls 19) | 0/19 (falls 19) | 0/19 (falls 19) | in progress |
| Low sweep | 0/19 (falls 19) | 0/19 (falls 19) | 0/19 (falls 19) | 0/19 (falls 19) | 0/19 (falls 19) | in progress |
| Spinning heel kick | 0/19 (falls 19) | 0/19 (falls 19) | 0/19 (falls 19) | 0/19 (falls 19) | 0/19 (falls 19) | in progress |
| Jump kick | 0/19 (falls 19) | 0/19 (falls 19) | 0/19 (falls 19) | 0/19 (falls 19) | 0/19 (falls 19) | in progress |
| Horse stance | 19/19 (falls 0) | 19/19 (falls 0) | 19/19 (falls 0) | 19/19 (falls 0) | 19/19 (falls 0) | done |
| Crane stance | 11/19 (falls 4) | 10/19 (falls 3) | 10/19 (falls 5) | 10/19 (falls 3) | 9/19 (falls 4) | in progress |
| Inward block | 19/19 (falls 0) | 19/19 (falls 0) | 19/19 (falls 0) | 19/19 (falls 0) | 19/19 (falls 0) | done |
| Low block | 19/19 (falls 0) | 19/19 (falls 0) | 19/19 (falls 0) | 19/19 (falls 0) | 19/19 (falls 0) | done |
| Rising block | 0/19 (falls 0) | 0/19 (falls 0) | 0/19 (falls 0) | 0/19 (falls 0) | 0/19 (falls 0) | in progress |
| Single straight punch | 19/19 (falls 0) | 19/19 (falls 0) | 19/19 (falls 0) | 19/19 (falls 0) | 19/19 (falls 0) | done |

Done: horse stance, inward block, low block and single straight punch (4 forms, 19/19 clean at all five weights).

In progress, with what blocks them:
- **Crane stance** (50/95 clean, 19 falls): single support now holds for the full 3.2 s on most runs (it fell on every run before Dec 15 iteration 3). Seeds 1, 2, 7 and 8 and +6 % mass still fall. The R arm winds up to its shoulder roll and girdle caps while the controller corrects torso tilt, and the solution then collapses. +4 % mass misses C3 by about 9 mm (COM lag).
- **Rising block** (0/95, no falls): every run fails C6 only, on the shoulder pitch speed row (7.9 rad/s) and shoulder yaw saturation (35 N·m row). Slowing the reference to 0.60 s did not clear the speed row, so the arm overshoots too. That is a controller issue on top of the ceiling row.
- **Original five** (0/95 each, every run falls): the punch combo falls at its first punch even with no impulse (the 0.12 s guard-to-extension motion destabilizes the whole-body solution). The roundhouse, low sweep, spinning heel kick and jump kick all fall in their single-support or flight phases. The crane fixes did not carry over to fast leg swings.

Remaining (planned, not implemented): the other P3 strikes, the P4 kicks, P5 footwork and transitions, and P6 short forms. Out of scope: section 4.

ESTIMATE to the bar for the in-scope list: the Dec 15 timeline (about 6 to 11 working weeks without throws) still stands. After 4 iterations, 4 of 11 implemented forms pass. All the passing forms are double support. Every single-support and flight form is still open, and those are the long pole.


The running log with every iteration is kept locally at /workspace/unit1-kungfu-2026-12-15/PROGRESS.md, and the Dec 15 DECISIONS entry summarises it.
