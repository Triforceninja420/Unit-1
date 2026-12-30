# ROADMAP_STEP8_10764_CLOTHED_RELEARNING.md — Roadmap Step 8: clothed relearning on the 107.64 kg basis, 690/690 (ESTIMATE)

> **Dec 30, 2026 note:** the underlying models were regenerated with T-800 proportions. The 690/690 result below was measured on the old proportions, and the Step 8 clothed outfits have not been retuned on the T-800 body yet (TODO).

Roadmap Step 8 checks whether Unit-1 can relearn its locked Step 5 kung fu and Step 6 walking controllers while wearing clothes, across bare, three clothing tiers, two cross-tier mixes, and two women's special outfits (mini skirt with heels, and a wedding gown with a floor train, walking only).

**Result: 690/690 (100.0%, 0 errors).** Linux-canonical MuJoCo simulation ESTIMATES on the 107.64 kg basis, practice sets only, held-out sets untouched.

| Suite | Result |
| :--- | ---: |
| Suite 1 walking, strict form (bare + 7 clothed outfits, relearned) | 270/270 |
| Suite 2 kung fu, upright (bare + 6 clothed outfits, relearned) | 336/336 |
| Suite 3 throws, upright (bare + 6 clothed outfits, relearned) | 84/84 |
| Garment-equivalence live MuJoCo check, strict (4 presets x 3 seeds) | 12/12 |

Unadapted, the clothed outfits lose most walking runs (for example Tier 3 at 9/39 strict and Mix B at 6/39 strict). With per-outfit, per-model relearning (`sim/mujoco/step8_10764_clothed_relearning/results/walk_final_cfg.json`), every outfit reaches 100% strict walking with 0 errors, and kung fu and throws reach 100% upright.

The garment-equivalence layer maps near-identical garments (for example briefs, underwear or a bikini) onto a locked canonical outfit and reuses its locked per-model controller with delta scaling. All four presets pass 3/3 strict.

![Visual #6: bare vs clothed relearning](../../sim/mujoco/step8_10764_clothed_relearning/results/bare_vs_clothed_relearning_10764.svg)

Folder index and file list: `sim/mujoco/step8_10764_clothed_relearning/README.md`.

BASELINE.md is not changed. No hardware or approved spec change.
