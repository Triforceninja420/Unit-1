# Unit-1 Roadmap Step 8 — Clothed Relearning on the 107.64 kg Basis: 690/690 (100.0%, 0 errors) (ESTIMATE)

> **Dec 30, 2026 note:** the Step 6 walking models this step builds on were regenerated with T-800 proportions. The 690/690 result below was measured on the old proportions. The Step 8 clothed outfits have **not** been retuned on the T-800 body yet (TODO).

- **Finished:** 2026-12-22, about 1:33 AM PT
- **Basis:** Linux-canonical MuJoCo, 107.64 kg mass basis (the Step 6 107.64 kg walking models in `sim/mujoco/step6_10764_retune/`). Practice sets only; held-out sets untouched.
- **All numbers are MuJoCo simulation ESTIMATES.** Misses are counted as errors.

## Final totals

| Suite | Relearned / bare result | Errors |
| :--- | ---: | ---: |
| Suite 1: closed-loop walking, strict form | **270/270** | 0 |
| Suite 2: kung fu (forms and kicks), upright | **336/336** | 0 |
| Suite 3: throws and grip envelope, upright | **84/84** | 0 |
| **Step 8 total** | **690/690 (100.0%)** | **0** |
| Garment-equivalence live MuJoCo check (4 presets) | **12/12 strict** | 0 |

## Suite 1 walking by outfit (strict form)

| Outfit | Runs | Unadapted strict | Relearned strict |
| :--- | ---: | ---: | ---: |
| Bare (baseline) | 39 | 39/39 | 39/39 |
| Tier 1: light clothes + flip-flops | 39 | 15/39 | 39/39 |
| Tier 2: jeans + sneakers | 39 | 11/39 | 39/39 |
| Tier 3: heavy clothes + boots (+ gloves) | 39 | 9/39 | 39/39 |
| Mix A: heavy jacket + light pants + flip-flops | 39 | 14/39 | 39/39 |
| Mix B: light shirt + heavy pants + boots | 39 | 6/39 | 39/39 |
| Mini skirt + 28 mm heels (6 female frames) | 18 | 4/18 | 18/18 |
| Wedding gown + train + heels (6 female frames, walking only) | 18 | 5/18 | 18/18 |

Every relearned walking run stays under the knee limits (peak knee speed below 13.195 rad/s, knee RMS below 120 N·m).

## Garment-equivalence ("sameness check") live verification

Near-identical garments are mapped to a locked canonical outfit and the locked per-model controller is reused, with clothed mass ratio and joint stiffness/damping compensation scaled for the candidate's small deltas.

| Preset | Model | Parent | Upright | Strict | Knee peak speed max (rad/s) |
| :--- | :--- | :--- | ---: | ---: | ---: |
| male_briefs_barefoot | FS-M-male | bare | 3/3 | 3/3 | 13.02 |
| male_briefs_flipflops | FS-M-male | tier1 | 3/3 | 3/3 | 12.91 |
| female_underwear | FS-M-female | bare | 3/3 | 3/3 | 12.30 |
| female_bikini | FS-M-female | bare | 3/3 | 3/3 | 12.49 |

The positive and negative equivalence checks (garments from different regimes must be rejected) also pass in `test_garment_equivalence.py`.

## Files

- `step8_lib.py`: clothing model, walk / kung fu / throws runners, and the garment-equivalence layer.
- `test_garment_equivalence.py`: equivalence checks plus the live MuJoCo smoke check (reads `results/walk_final_cfg.json`).
- `scripts/`: the retune, lock and verification scripts used during Step 8, kept as a record.
- `results/walk_final_cfg.json`: final locked per-outfit, per-model walking overrides.
- `results/verified_suite1_walk.json`: verified Suite 1 walking rows (bare, unadapted and relearned).
- `results/suite2_kungfu.json`, `results/suite3_throws.json`: Suite 2 and Suite 3 rows.
- `results/mini_skirt_kungfu.json`, `results/mini_skirt_throws.json`, `results/mini_skirt_walk.json`, `results/mini_skirt_walk_cfg.json`, `results/wedding_dress_walk.json`, `results/wedding_dress_walk_cfg.json`: women's special outfit rows and configs.
- `results/suite1_walk_v0.json`: initial Suite 1 walking rows before relearning.
- `results/garment_equivalence_verification.json`: saved equivalence verification.
- `results/step8_summary_10764.json`: summary with the 690/690 totals.
- `results/bare_vs_clothed_relearning_10764.svg`: Visual #6 chart, SVG copy of the PNG chart (the connector push path takes text files only; the PNG is kept on the build machine).
- Write-up: `docs/sim/ROADMAP_STEP8_10764_CLOTHED_RELEARNING.md`.

## Reproduction notes

The scripts were run on the build machine and keep its absolute paths: `REPO = "/workspace/handoff/u1_review_1217"` (simulation modules), `/workspace/unit1_step6/` (Step 6 107.64 kg manifest and final config), `/workspace/unit1_kick_models_10764/retune/` (Step 5 locked controller) and `/workspace/unit1_step8/` (working folder and results). Running them from this folder needs those paths adjusted. The saved result files are the verified record.
