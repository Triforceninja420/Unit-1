# DEEPMIMIC_LOCOMOTION_STATUS.md — DeepMimic locomotion (v2, v3b, v3c Stage 4, v3d Stage 4B) and the game-character mocap showcase, status Dec 24, 2026 (simulation estimates)

> **All numbers on this page are simulation estimates** from MuJoCo rollouts or from reference-clip measurements. None of them is a bench-tested hardware result. Hardware bench-testing belongs to the fabricator.
>
> **Two kinds of video, kept strictly separate.** DeepMimic v2, v3b and v3c are **MuJoCo physics-simulated** rollouts driven by trained policies. The game-character renders are a **KINEMATIC MOCAP SHOWCASE (NOT PHYSICS SIM)**: they play back and blend retargeted human mocap on the display rig, with no torques, contacts or balance solved.
>
> Written by Jaden on Dec 24, 2026 (PT). **DeepMimic v3c Stage 4 has finished and peaked at `ckpt_0950`; Stage 4B `v3d` is finishing now** on Craigs-Desktop (RTX 5060). `tools/buildability/BASELINE.md` is untouched.

## 1. Status at a glance

| Track | State (Dec 24, 2026) | Headline (simulation estimate) |
| :--- | :--- | :--- |
| DeepMimic v2 (`ckpt_0750`) | Archived; Craig's approved sprint benchmark | Sprint 10.0/10.0 s upright, 4.12 m/s mean, 4.35 m/s peak. Craig approved the sprint (Dec 24, 5:48 AM PT) and rejected the walk as too bouncy. Stand failed (2.24/5.0 s upright) |
| DeepMimic v3b Stage 3 | Done; evaluated exactly at `dt=0.001` on CPU | `ckpt_0650`: walk gate PASS. `ckpt_0750`: stand gate PASS. No single v3b checkpoint passed stand and walk together |
| DeepMimic v3c Stage 4 | Finished; peaked at `ckpt_0950` | `ckpt_0800` passed stand and walk together (stand 10.0/10.0 s, walk 10.0/10.0 s). Peak `ckpt_0950`: ramp 17.46/18.0 s |
| DeepMimic v3d Stage 4B | **Finishing now** (heading to `ckpt_1200`) | `ckpt_1000`: stand10 PASS; walk10 0.0% flight, 0.003 m hand asymmetry; sprint10 10.0/10.0 s upright at 4.28 m/s peak. Final exact CPU scores and video QA will come in a follow-up |
| Game-character kinematic mocap showcase | Rendered; 6 H.264 MP4s queued for Google Drive `Unit-1/` | **KINEMATIC MOCAP SHOWCASE (NOT PHYSICS SIM)**. Walk, sprint and full transition, each from side and 3/4 views |

## 2. DeepMimic v2 (archived, Craig's approved sprint benchmark)

Source: [`sim/deepmimic_locomotion/summaries/deepmimic_v2_eval_summary.json`](../../sim/deepmimic_locomotion/summaries/deepmimic_v2_eval_summary.json) (byte-identical copy of the v2 evaluation summary).

| Test | Duration (s) | Upright (s) | Distance (m) | v peak (m/s) | v mean (m/s) | Pitch mean (°) | Max abs yaw (°) | Flight (%) | Clamp (%) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stand | 5.0 | 2.24 | 1.12 | 1.40 | 0.50 | 13.4 | 3.6 | 0.0 | 3.2 |
| walk | 10.0 | 10.0 | 11.35 | 1.25 | 1.14 | 4.7 | 17.2 | 2.0 | 2.5 |
| power_walk | 10.0 | 10.0 | 19.37 | 2.03 | 1.94 | 11.8 | 11.0 | 0.6 | 1.2 |
| jog | 10.0 | 10.0 | 30.91 | 3.28 | 3.12 | 11.6 | 9.7 | 12.2 | 1.0 |
| sprint | 10.0 | 10.0 | 40.85 | 4.35 | 4.12 | 15.7 | 14.8 | 14.6 | 14.6 |
| ramp | 18.0 | 16.92 | 37.79 | 4.09 | 2.25 | 10.0 | 18.0 | 10.4 | 4.9 |
| hardbreak | 13.0 | 11.32 | 25.69 | 4.17 | 2.29 | 9.7 | 24.0 | 10.4 | 7.5 |

- **Sprint:** on the Dec 24 voice call (5:48 AM PT) Craig said of the v2 sprint: "The running is perfect. The running is beautiful." The v2 sprint gait stays the approved running baseline while the walk is fixed (heel-to-toe, flat-foot, symmetric, zero bounce).
- **Walk:** stays upright for 10.0/10.0 s, but Craig judged it "still really bad" (bouncy). It is not accepted.
- **Stand:** not held (2.24/5.0 s upright).

## 3. DeepMimic v3b Stage 3 (`ckpt_0650` and `ckpt_0750`)

Sources: [`sim/deepmimic_locomotion/summaries/deepmimic_v3b_eval_0650_summary.json`](../../sim/deepmimic_locomotion/summaries/deepmimic_v3b_eval_0650_summary.json), [`sim/deepmimic_locomotion/summaries/deepmimic_v3b_eval_0750_summary.json`](../../sim/deepmimic_locomotion/summaries/deepmimic_v3b_eval_0750_summary.json), reference library diagnostics [`sim/deepmimic_locomotion/summaries/unit1_loco_v3b_diag.json`](../../sim/deepmimic_locomotion/summaries/unit1_loco_v3b_diag.json).

### 3.1 Seven-test comparison (exact evaluation, `dt=0.001`, CPU)

| Test | Ckpt | Upright / duration (s) | v mean (m/s) | v peak (m/s) | Pitch mean (°) | Max abs pitch (°) | Max abs yaw (°) | Flight (%) | Flat-foot (%) | Hip-pitch asym (°) | Hand asym (m) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stand | 0650 | 10.0 / 10.0 | 0.01 | 0.15 | 4.7 | 6.5 | 2.6 | 0.0 | 100.0 | 1.0 | 0.004 |
| stand | 0750 | 10.0 / 10.0 | 0.01 | 0.17 | 1.1 | 3.2 | 0.4 | 0.0 | 100.0 | 0.2 | 0.005 |
| walk | 0650 | 10.0 / 10.0 | 1.24 | 1.35 | 3.6 | 10.4 | 5.3 | 0.0 | 87.4 | 5.1 | 0.301 |
| walk | 0750 | 10.0 / 10.0 | 1.26 | 1.40 | 4.1 | 8.2 | 4.2 | 0.0 | 86.2 | 15.2 | 0.263 |
| power_walk | 0650 | 10.0 / 10.0 | 1.75 | 1.81 | 8.0 | 12.8 | 7.9 | 0.4 | 55.8 | 12.8 | 0.160 |
| power_walk | 0750 | 10.0 / 10.0 | 1.81 | 1.87 | 5.3 | 10.1 | 6.9 | 0.4 | 45.0 | 6.8 | 0.173 |
| jog | 0650 | 6.4 / 10.0 | 2.70 | 3.14 | 15.7 | 46.7 | 64.7 | 31.9 | 15.6 | 5.4 | 0.265 |
| jog | 0750 | 10.0 / 10.0 | 2.78 | 3.14 | 10.8 | 27.3 | 15.3 | 28.2 | 20.8 | 15.2 | 0.212 |
| sprint | 0650 | 10.0 / 10.0 | 3.86 | 4.25 | 14.4 | 36.6 | 25.1 | 13.0 | 26.2 | 4.6 | 0.076 |
| sprint | 0750 | 10.0 / 10.0 | 3.40 | 4.24 | 13.0 | 24.5 | 22.0 | 16.0 | 33.0 | 12.1 | 0.102 |
| ramp | 0650 | 8.36 / 18.0 | 1.47 | 3.49 | 6.0 | 48.0 | 10.6 | 8.4 | 58.6 | 2.7 | 0.050 |
| ramp | 0750 | 9.08 / 18.0 | 1.58 | 3.35 | 5.1 | 47.0 | 35.4 | 7.0 | 61.5 | 5.7 | 0.194 |
| hardbreak | 0650 | 5.42 / 13.0 | 0.61 | 1.58 | -5.6 | 48.3 | 26.4 | 17.3 | 62.0 | 15.4 | 0.258 |
| hardbreak | 0750 | 12.48 / 13.0 | 1.73 | 3.74 | 8.1 | 46.3 | 22.9 | 14.1 | 46.0 | 13.2 | 0.009 |

Gate flags recorded in the eval files:

| Gate | `ckpt_0650` | `ckpt_0750` |
| :--- | :--- | :--- |
| `stand_10s_upright` | false | **true** |
| `walk_10s_grounded_sym` | **true** | false |
| `sprint_10s_athletic_sym` | false | false |
| `ramp_18s_full` | false | false |
| `hardbreak_13s_full` | false | false |

So `ckpt_0650` passed the walk gate and `ckpt_0750` passed the stand gate, but neither passed both. Sprint, ramp and hardbreak gates failed on both.

The `ckpt_0750` walk re-run on the mirrored reference clip 2 (`walk_clip2_sym`, simulation estimate): 10.0/10.0 s upright, 1.02 m/s mean, pitch mean -1.3°, 0.2% flight, 94.0% flat-foot, hip-pitch asymmetry 4.6°, hand asymmetry 0.056 m.

### 3.2 Root cause of the hand asymmetry: the raw LAFAN1 reference clips

The v3b reference library holds the raw retargeted LAFAN1 clips plus their left-right mirrors. Measured forward-axis (x) hand swing range per clip, from `unit1_loco_v3b.npz` `ee_rel` (reference-clip measurement, not a policy result):

| Mode | Original clips: left / right hand swing (m), and difference | Largest difference among the added clips (m) |
| :--- | :--- | ---: |
| walk | clip 0: 0.948 / 0.716, diff 0.232; clip 2: 0.589 / 0.393, diff 0.196; clip 4: 0.445 / 0.414, diff 0.032 (clips 1, 3, 5 are the mirrors) | 0.468 |
| power_walk | clip 0: 0.576 / 0.456, diff 0.121; clip 2: 0.743 / 0.604, diff 0.139 | 0.649 |
| jog | clip 0: 0.217 / 0.350, diff 0.133; clip 2: 0.509 / 0.051, diff 0.458 | 0.458 |
| sprint | clip 0: 1.184 / 0.955, diff 0.229; clip 2: 1.076 / 0.809, diff 0.267 | 0.267 |

The raw human clips are themselves left-right asymmetric in arm swing, and mirroring only swaps the sides. A policy that imitates them inherits that asymmetry, which matches the 0.263–0.301 m walk hand asymmetry seen at `ckpt_0650` and `ckpt_0750`. v3c Stage 4 therefore trains on a fully left-right symmetrized reference library (section 4).

## 4. DeepMimic v3c Stage 4: finished, peaked at `ckpt_0950`

- **Where:** Craigs-Desktop (RTX 5060). Launched from `v3b/ckpt_0750`.
- **Schedule:** 350 updates, 750 → 1100, `dt=0.002`, cosine learning rate 1.2e-4 → 3e-5, `sym_coef=2.0`.
- **Reference:** 100% left-right symmetrized `unit1_loco_v3c.npz` (0.000000 m hand difference and 0.0° hip difference across all 5 modes).
- **Targets and mix:** sprint target pitch +13.5°; 15% ramp and 15% hardbreak ladder episodes; yaw hold `20*yaw^2 + 1.2*wz^2`.

Early checkpoint snapshot `ckpt_0800` (simulation estimate, read from `pipeline.log` at 7:11 AM PT):

| Test | Result at `ckpt_0800` (simulation estimate) |
| :--- | :--- |
| stand (10 s) | **PASS**: 10.0/10.0 s upright, 0.08 m drift, 2.6° pitch, 4.5° max pitch |
| walk (10 s) | **PASS**: 10.0/10.0 s upright, 1.22 m/s, 3.7° pitch, 0.0% flight, 85.4% flat-foot, hip-pitch asymmetry 6.5°, hand asymmetry 0.012 m |
| ramp | 14.56/18.0 s upright |
| hardbreak | 9.8/13.0 s upright |
| sprint (10 s) | Early dip right after the clip symmetry switch: 1.46 s upright, peak 4.33 m/s, pitch 25.7°, yaw 28.1°, hand asymmetry 0.043 m |

Stand and walk pass together in this one checkpoint, which no v3b checkpoint did. Stage 4 then ran to completion and **peaked at `ckpt_0950`**, where ramp reached 17.46/18.0 s upright (simulation estimate).

## 4B. DeepMimic v3d Stage 4B: finishing now

v3d Stage 4B is running on Craigs-Desktop (RTX 5060) and heading to `ckpt_1200`. Snapshot at `ckpt_1000` (simulation estimate):

| Test | Result at v3d `ckpt_1000` (simulation estimate) |
| :--- | :--- |
| stand10 | **PASS** |
| walk10 | 0.0% flight, 0.003 m hand asymmetry |
| sprint10 | 10.0/10.0 s upright, 4.28 m/s peak |

**The final exact CPU scores (`dt=0.001`) and the video QA (keyframe strips and consecutive-frame checks) for v3c and v3d will come in a follow-up update once Stage 4B finishes.** Nothing here is signed off yet.

## 5. Game-character kinematic mocap showcase: KINEMATIC MOCAP SHOWCASE (NOT PHYSICS SIM)

These renders play back and blend retargeted LAFAN1 human mocap cycles on the T-800 display rig. They are **not** MuJoCo physics rollouts and say nothing about actuator torque, contact or balance. Script: [`sim/game_char_mocap/render_game_char_loco.py`](../../sim/game_char_mocap/render_game_char_loco.py). It uses box-local input paths under `/workspace/unit1_step11_work/` and was checked for secrets before commit (none found).

| File (queued for Google Drive, top-level `Unit-1/`) | View | Duration | Format | Size (bytes) |
| :--- | :--- | ---: | :--- | ---: |
| `unit1_game_char_walk_side.mp4` | side | 9.33 s | H.264, 1280×720, 30 fps | 3,285,245 |
| `unit1_game_char_walk_3q.mp4` | 3/4 | 9.33 s | H.264, 1280×720, 30 fps | 3,690,652 |
| `unit1_game_char_sprint_side.mp4` | side | 7.90 s | H.264, 1280×720, 30 fps | 3,686,056 |
| `unit1_game_char_sprint_3q.mp4` | 3/4 | 7.90 s | H.264, 1280×720, 30 fps | 4,104,733 |
| `unit1_game_char_full_transition_side.mp4` | side | 18.03 s | H.264, 1280×720, 30 fps | 6,578,494 |
| `unit1_game_char_full_transition_3q.mp4` | 3/4 | 18.03 s | H.264, 1280×720, 30 fps | 7,419,937 |

Full manifest, including the DeepMimic v2 and v3b physics renders: [`sim/deepmimic_locomotion/summaries/google_drive_render_manifest_2026-12-24.md`](../../sim/deepmimic_locomotion/summaries/google_drive_render_manifest_2026-12-24.md). No MP4, `.pkl` or `.npz` files are committed to git.

## 6. Active and queued tracks

| Track | State | Notes |
| :--- | :--- | :--- |
| Walk fix (DeepMimic) | Active; Stage 4 peaked at `ckpt_0950`, Stage 4B `v3d` finishing now | Target: heel-to-toe, flat-foot, symmetric, zero bounce, while keeping the approved v2 sprint gait |
| Acrobatics wind-up and landing redo | Awaiting Craig's visual review | The `v3c` backflip/frontflip renders await Craig's visual sign-off. The approved `t800_flying_jump_kick.mp4` is unchanged |
| 15 lb (6.80 kg) per arm actuator upgrade study | In progress | Static estimates on `six_foot_L_ref_kfpiv2_skin_sc.xml` showed the 60 N·m limits top out at 14.0 lb on a curl and 4.0 lb on a straight-arm hold, on the 1.13 m XML arm lever. The upgrade targets of 150 N·m shoulder pitch/roll and 82 N·m elbow are being tested in memory before any permanent XML edit is proposed. Simulation estimates only; the fabricator bench-tests hardware |
| Alfred butler mode | Queued | Not started |
| Step 12 Christmas kung fu and karate, v3 fluid redesign | Queued | v2 was rejected on Dec 23 |
| Remaining showcase reels | Queued | 105 of 195 reels remaining |
| Hardware bench-testing | Open, for the fabricator | Nothing has been built or bench-tested. Every torque, gait and RL figure is a simulation estimate |

## 7. Files added by this refresh

| File | What it is |
| :--- | :--- |
| `docs/sim/DEEPMIMIC_LOCOMOTION_STATUS.md` | This page |
| `sim/deepmimic_locomotion/summaries/deepmimic_v2_eval_summary.json` | DeepMimic v2 seven-test eval summary (simulation estimate) |
| `sim/deepmimic_locomotion/summaries/deepmimic_v3b_eval_0650_summary.json` | DeepMimic v3b `ckpt_0650` exact eval summary with gate flags (simulation estimate) |
| `sim/deepmimic_locomotion/summaries/deepmimic_v3b_eval_0750_summary.json` | DeepMimic v3b `ckpt_0750` exact eval summary with gate flags (simulation estimate) |
| `sim/deepmimic_locomotion/summaries/unit1_loco_v3b_diag.json` | v3b reference library clip diagnostics (LAFAN1 sources, speeds, flat-foot, hip ranges) |
| `sim/deepmimic_locomotion/summaries/google_drive_render_manifest_2026-12-24.md` | Filenames and sizes of renders queued for Google Drive `Unit-1/` |
| `sim/game_char_mocap/render_game_char_loco.py` | KINEMATIC MOCAP SHOWCASE (NOT PHYSICS SIM) render script |
