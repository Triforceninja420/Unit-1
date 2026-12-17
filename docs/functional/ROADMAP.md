# ROADMAP.md — Unit-1 functional roadmap: two scores and the three-stage optimization

Unit-1 (github.com/Triforceninja420/Unit-1, main 29dc44b). Jaden, 2026-12-13, Craig asks 3:23-3:26 AM PT. LOCAL ONLY: nothing committed or pushed, nobody contacted. Every figure is an ESTIMATE (MuJoCo practice sims, datasheet ratings, literature references).

## Two scores (both target 100 %)

| Score | Definition | How it is computed |
|---|---|---|
| **Percent buildable** | Parts exist **and** assemble. | The repo's `tools/buildability/buildability.py` (slot map + live-check overrides; buildable = classes a + b over applicable positions), then an **assembly gate**: positions listed in the build evidence 'assembly_open' (in `tools/functional/score.py`) with an open clash or envelope overhang (source: fit checks such as the shoulder fit check FIT_CHECK.md in the local night-work output folder (outside the repo), sim envelope gap >= 62.67 mm) are moved from buildable to not buildable until the fix is drawn and re-checked. |
| **Percent functional** | Meets a human-level spec per joint/limb at the target mass (~107-109 kg): walk ~1.4 m/s, grip, reach, balance recovery, push-up. | `tools/functional/score.py` with `tools/functional/functional_spec.json`: each item scores pass 1 / partial 0.5 / fail 0; per-joint items weight 1, whole-body tasks (walk, grip, reach, push recovery, push-up) weight 3; functional % = 100 x sum(w x s) / sum(w). Human reference values carry literature sources in the spec file. |

No earlier definition of "functional" or "human-level" exists in the repo (grep of README, docs/, DECISIONS.md, briefs on 29dc44b), so this is the first one.

## Sequence

| Order | Step | Output | Spec sheet |
|---|---|---|---|
| 0 | Two-score tool (Part A) | tools/functional/, patch /workspace/unit1-scores-2026-12-13.patch | (this doc, section above) |
| 1 | **Stage 1: no-gates controller optimization**, hardware fixed at 107.80 / 109.26 kg (RS04 roll, RS03 yaw) | the controller we need: max-speed gait parameters + the joints that saturate | STAGE1_controller_spec.md |
| 2 | **Stage 2: no-gates hardware optimization** (all gates off, stock and buildability included) | the hardware we need: per joint/limb torque, speed, ROM, mass distribution and geometry target | STAGE2_needed_hardware_spec.md |
| 3 | **Stage 3: hardware build-up** from main + roll/yaw patches + RETUNE_PR89 toward the stage-2 target with real stock-first parts | step table (step, change, dkg, d$, buildable %, functional %) and the final needed-vs-buildable gap | STAGE3_buildup_spec.md |

Both scores are reported after each stage. Final hardware + controller patch: /workspace/unit1-functional-final-2026-12-13.patch (+ .commit.txt); the scores patch stays separate.

## Fixed rules
- Practice seeds and the 19-run practice battery only; never HOLD, FRESH, FLOOR_EVAL*, STAND_EVAL9, eval_sets9/10 or stair held-out. Push tests use the frozen practice set eval_sets_push.RUNS_PUSH only.
- Stock-first, lighter wins, no partial matches; custom placeholder sized to the full requirement when no stock part matches.
- Local only. Another job owns gait2/ (robustness, feet crossing) and mass/ (mass cut); this work does not touch them.

## Commits (policy from Craig 3:33 AM PT: local commits allowed, NEVER push)
Local clone /workspace/unit1-scores-2026-12-13/ (git clone of the patched gait clone, checked out at 29dc44b), branch **jaden/functional-2026-12-13** (fresh from 29dc44b; not main; no auto-opt- prefix). House rules per commit: <= 4 hand-edited files, DECISIONS.md append-only (prefix check against 29dc44b), a README row for every new file, buildability run after any slot change, tools/buildability/BASELINE.md untouched. Every commit is exported as a .patch plus .commit.txt beside the outputs. **Never push.** Draft messages below are for Craig's review.

| Checkpoint | Files | Draft commit message |
|---|---|---|
| 1a roadmap | docs/functional/ROADMAP.md, docs/functional/STAGE1_controller_spec.md, README.md (row) | Functional roadmap and stage 1 spec sheet: two scores (percent buildable = parts exist and assemble; percent functional = human-level spec per joint/limb), three-stage sequence, ESTIMATE runtimes. Docs only. (Jaden) |
| 1b specs | docs/functional/STAGE2_needed_hardware_spec.md, docs/functional/STAGE3_buildup_spec.md | Stage 2 (needed hardware) and stage 3 (build-up) spec sheets. Docs only. (Jaden) |
| 2 scores | tools/functional/score.py, test/test_functional_score.py, docs/DECISIONS.md, README.md (+ generated tools/functional/functional_spec.json) | Two-score tool: percent buildable (buildability.py + assembly gate) and percent functional (per joint/limb human spec, documented formula), tests. (Jaden) |
| 3 stage 1 | docs/functional/STAGE1_controller_spec.md (results), docs/DECISIONS.md (+ generated sim/mujoco/results/functional_stage1.json) | Stage 1 results: no-gates controller speed search on 107.80 / 109.26 kg. (Jaden) |
| 4 stage 2 | docs/functional/STAGE2_needed_hardware_spec.md (needed-hardware table), docs/DECISIONS.md | Stage 2 needed-hardware target spec. (Jaden) |
| 5 stage 3 | docs/functional/STAGE3_buildup_spec.md (step table + gap), tools/functional/score.py (build evidence), docs/DECISIONS.md, docs/functional/ROADMAP.md | Stage 3 build-up step table and needed-vs-buildable gap. (Jaden) |

## Status log
(updated as stages finish; runtimes are actual box wall-clock, America/Los_Angeles)

- 3:24-3:28 AM PT roadmap + spec sheets written; commits 36cc25a (1a) and d1a0058 (1b).
- 3:28-3:40 Part A two-score tool; commit cda0a42. main 68.37 % buildable / 62.75 % functional; planned build 66.33 % / 74.51 %.
- 3:29-3:40 Stage 1 (about 11 min actual): software-only ceiling about 0.78-0.80 m/s; best controller 8/19 (109.26 kg), 15/19 (107.80 kg); knee at no-load speed. Scores unchanged 66.33 / 74.51.
- 3:33-3:40 Stage 2 (about 7 min sim + analysis): needed-hardware table; scaled actuators fall without a controller retune.
- 3:40-3:45 Stage 3 first pass (commit 2f6f3c9): 8 steps, 68.37 / 82.35 % at 114.64 kg.
- 3:44-3:52 Revision (commit 6) for the finished mass cut (107.6418 kg start, 17/19) and the hip roll RMS rule (X15-450 152-158 vs 145 N.m now partial): main 68.37 / 61.76 %, planned 66.33 / 73.53 %; stage 3 final (step 8) **67.35 % buildable / 82.35 % functional at 114.19 kg, +$7,201 vs the planned build** (ESTIMATE). Walk 1.4 m/s, grip and push recovery still fail.

### Commits made (local branch jaden/functional-2026-12-13 from 29dc44b; NEVER pushed)
| # | Hash | Checkpoint | Files |
|---|---|---|---|
| 1a | 36cc25a | roadmap + stage 1 sheet | docs/functional/ROADMAP.md, docs/functional/STAGE1_controller_spec.md, README.md |
| 1b | d1a0058 | stage 2 + 3 sheets | docs/functional/STAGE2_needed_hardware_spec.md, docs/functional/STAGE3_buildup_spec.md |
| 2 | cda0a42 | two-score tool | tools/functional/score.py, test/test_functional_score.py, docs/DECISIONS.md, README.md (+ generated tools/functional/functional_spec.json) |
| 3 | 4293451 | stage 1 outputs | docs/functional/STAGE1_controller_spec.md, docs/DECISIONS.md, sim/mujoco/results/README.md (+ generated results/functional_stage1.json) |
| 4 | 4d442ef | stage 2 outputs | docs/functional/STAGE2_needed_hardware_spec.md, docs/DECISIONS.md |
| 5 | 2f6f3c9 | stage 3 outputs | docs/functional/STAGE3_buildup_spec.md, docs/functional/ROADMAP.md, tools/functional/score.py, docs/DECISIONS.md |
| 6 | e8b0e3b | mass-cut + hip roll RMS revision | same four as 5 |
| 7 | 8742e96 | housekeeping (folder READMEs, full paths) | README.md, docs/README.md, test/README.md |
| 8 | 1ec38b7 | doc headers, stage-1 mass-cut battery, this table | the four docs/functional/*.md |
| 9 | (this commit) | test fixes: results README row path, ROADMAP link | sim/mujoco/results/README.md, docs/functional/ROADMAP.md |
Standalone scores commit on a separate local branch jaden/scores-2026-12-13 (37584f6, cherry-pick of cda0a42 onto 29dc44b) for /workspace/unit1-scores-2026-12-13.patch. Patches + .commit.txt exported under roadmap/patches/, scores/commit/, speed/stage1|2|3/commit/.
