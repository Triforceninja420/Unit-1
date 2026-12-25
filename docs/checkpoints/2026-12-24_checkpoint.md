# 2026-12-24_checkpoint.md — Unit-1 checkpoint, 2026-12-24 (afternoon)

Saved as a checkpoint at Craig's request on Dec 24, 2026 (afternoon PT): "ship it as a checkpoint." This is a progress snapshot, **not** a locomotion sign-off and **not** an approval of any spec change.

**All figures below are simulation estimates** (MuJoCo). Real-world motion, contact forces, and the upgraded shoulder/elbow/wrist torque limits still require **fabricator bench-testing**. No MP4, `.pkl`, `.npz`, `.png`, `.bvh`, or checkpoint weights are in this commit.

## Decision

- Ship the Dec 24 afternoon state as a checkpoint: DeepMimic `v5c` strict mocap-locked sprint, Step 12 martial arts `v2`, and the two-robot boxing match (`guardfix`).
- Locomotion is **not signed off**. `v5c` passes stand, walk, and sprint together, but the sprint is still a short, choppy vertical hop rather than a long driving stride, and power walk, jog, ramp, and hardbreak fail.
- `tools/buildability/BASELINE.md` stays locked. Held-out evals and permanent XML/spec files are untouched.

## DeepMimic v5c — strict mocap-locked sprint

Checkpoint `ckpt_0550`, selection score `84.15`. Exact `dt=0.001` 34-collider CPU eval. Simulation estimates.

| Test | Result | Upright | Notes |
| --- | --- | --- | --- |
| stand | **PASS** | 10.00/10.0 s | 0.04 m drift, +2.2 deg pitch (3.3 deg max), 0.8 deg yaw, 0.6 cm bounce, 100.0% flat-foot, 0.0% clamp |
| walk | **PASS** | 10.00/10.0 s | 13.53 m, 1.46 m/s peak (1.37 mean), +2.7 deg pitch, 7.0 deg yaw, 8.3 cm bounce, 90.4% flat-foot, 0.0% clamp, 3.61 deg joint RMS vs mocap |
| sprint | **PASS** | 10.00/10.0 s | 31.75 m, 4.53 m/s peak (3.22 mean; steady 2.97 mean / 3.55 peak), **+18.0 deg pitch** (18.15 deg steady; v4 was 30.6 deg), 28.7 deg full / 15.5 deg steady yaw, 29.3 cm full / 19.2 cm steady bounce vs 3.08 cm mocap target, 5.1% clamp, legs RMS 6.13 deg (arms 18.92 deg), cHF +0.920, cFF -0.939 |
| power_walk | FAIL | 4.76/10.0 s | 58.6 deg yaw |
| jog | FAIL | 4.24/10.0 s | 45.7 cm bounce, 43.2 deg yaw |
| ramp | FAIL | 9.32/18.0 s | 43.0 cm bounce, 43.8 deg yaw |
| hardbreak | FAIL | 4.10/13.0 s | 38.4 deg yaw |

Visual QA (simulation renders, not committed): zero twitching and no falls, upright posture, but the sprint is still a short, choppy vertical hop instead of a long driving stride. Craig's target remains matching the kinematic mocap (about 18 deg lean, low bounce, low yaw drift) across all seven gates at once: stand, walk, power_walk, jog, sprint, ramp, and hardbreak.

`v5d` was started on Craigs-Desktop (RTX 5060), warm-started from `v5c/best_cpu.pkl`, to clear all seven gates simultaneously. Its result is not part of this checkpoint.

JSON in this commit:

- `sim/deepmimic_locomotion/summaries/deepmimic_v5c_eval_best_cpu_summary.json` — seven-test exact CPU eval.
- `sim/deepmimic_locomotion/summaries/deepmimic_v5c_metrics_eval_best_cpu.json` — walk/sprint tracking vs mocap (steady windows, joint RMS).

## Step 12 martial arts v2

`best_cpu.pkl` = `ckpt_500.pkl`, MD5 `c3b1dd191bcc8a7a05c34e77e6d22500`, 600 updates. Exact `dt=0.001` CPU34 eval. 100.0% survival on all 4 clips. Simulation estimates. Weights are not committed.

| Clip | Survival | Pose RMSE | Clamp | HF jitter (ref) |
| --- | --- | --- | --- | --- |
| karate_front_kick | 100.0% (2.74/2.74 s) | 5.48 deg | 0.4% | 0.257 (0.135) |
| karate_roundhouse | 100.0% (2.74/2.74 s, up from 51.8%) | 8.40 deg | 2.3% | 0.412 (0.171) |
| karate_punch_kick_combo | 100.0% (4.04/4.04 s, up from 60.9%) | 12.57 deg | 5.3% | 0.901 (0.554) |
| kungfu_wushu_kick | 100.0% (2.90/2.90 s, up from 36.6%) | 11.60 deg | 4.9% | 0.703 (0.435) |

Visual review passed smoothness (zero twitch, no falls). Pose gaps remain: front kick and roundhouse sit lower than the reference, the combo leans back around 0:07, and the wushu kick has a wider forward lean and a deeper base knee. Craig asked for tighter balance control and focused, precise strikes (less arm waving) for boxing and martial arts.

## Two-robot Unit-1 boxing match (guardfix)

MuJoCo physics-simulated, PD-tracked sparring choreography. 22.0 s, 1280×720, 30 fps. Simulation estimates. Videos are not committed.

51 inter-robot contact frames across 8 exchange bursts:

| Time | Peak force (est.) | Contact |
| --- | --- | --- |
| 2.72–2.87 s | 433.3 N | Glove-to-glove exchange |
| 4.18–4.34 s | 487.9 N | Red right cross toward Blue; peak is glove-to-glove, skull contact 342.5 N |
| 5.43–5.45 s | 350.3 N | Blue left hook to Red upper arm |
| 9.69–11.61 s | 252.9–468.1 N | Four trade/parry bursts |
| 15.52–15.54 s | **718.6 N** | Finishing Red right cross to Blue skull (knockdown) |

Torque clamping: Red 1.48% mean (max 17.5% at a 12.1 Nm joint). Blue 2.65% mean (max 23.6% at a 12.1 Nm joint; 14.8% at the 788.0 Nm joint).

Caveats: Blue's body shot and Red's late left hook miss; moderate foot drift on impact; stiff bent-knee pose after Blue hits the mat; one foreground rope sits low in frame.

Scripts (source only; they still point at local work paths and load logs that are not in git):

- `sim/boxing_match/build_scene.py`, `sim/boxing_match/make_choreo.py`, `sim/boxing_match/posegen.py`, `sim/boxing_match/render_match.py`
- Local imports those scripts need: `sim/boxing_match/common.py`, `sim/boxing_match/ik.py`, `sim/boxing_match/choreo.py`

## Protected files (MD5 unchanged)

| File | MD5 |
| --- | --- |
| human_t800.xml | eab1018e58791fcd16bbf05980dca6c5 |
| t800_flying_jump_kick.mp4 | 312fc94b97344f75ee7f7faa10bd80d6 |
| t800_acro_v2_4flips_PASS.mp4 | 98e4381ca36e87b53f0c56a431bc7bf2 |

These media files are not added to git by this checkpoint.
