# retired/: retired material, one folder, one subfolder per reason (cleanup of 2026-12-11)

Written 2026-12-11, about 9:15 PM PT, by Jade for Craig's review (Craig's ask at 9:12 PM PT). Jade's call for Craig's review.

This is the one place for retired material in the repo. Each subfolder is a retirement category (see Moved files below). The branch records are a **record**, not a copy of working files; they cover the four branches from the Dec 11 cleanup whose content is already on `main`: `torque-picks-2026-12-11`, `getup-picks-2026-12-11`, `stair-picks-2026-12-11` and `s-knee-block-2026-12-11`.

- **No duplicate code, tests or docs.** Their content is on `main`. Copies of `.py` files or docs here could be picked up by pytest, break link checks, or drift from `main`.
- **`branches/*.patch`** holds one patch per branch, made with `git format-patch --stdout <base>..<tip>`, where `<base>` is the branch's merge-base with `main`. Each patch keeps the branch's own commits, messages and diffs, and applying it on `<base>` with `git am` reproduces the branch tip's tree exactly (checked for all four). Patch files are inert: nothing runs or collects them.
- **Decision records stay where they are.** `docs/DECISIONS.md` is append-only and is the log of record, so no entry was moved or edited. Its older links to the moved notes still resolve through `docs/MOVED_FILES.md`.
- The four branches themselves were **not deleted** by this change. Deleting them is a separate step. **Update 2026-12-11 (later that night, Craig approved):** that separate step is done. All 24 old branches were deleted from GitHub (22 of them are named in this file: the four below, the 16 fully merged ones, walk-runner-files and front-stack-raise; the other two were front-stack-docs-restore-2026-12-11 and retired-records-2026-12-11), and so was retire-move-2026-12-11 after it merged as PR #23. Only main is left on the remote. Each table below is kept as the historical record; the tip SHAs still identify the commits.

## Moved files

Moved on 2026-12-11 at Craig's request, with `git mv`, content unchanged, nothing deleted. A file went into a category only when it was explicitly marked (here: it sat in the `docs/archive/` folder, whose docs/README.md heading said "older notes, superseded numbers possible") and nothing imports it. Ambiguous files stayed where they are.

Categories (only categories that hold files exist):

- **`superseded/`**: files replaced by a newer design or document. The path under the category keeps a hint of where the file lived (`superseded/docs/` = from `docs/`).
- **`branches/`**: patch records of the four superseded branches (table below); not moved files.

| Old path | New path | Category | Reason |
| :--- | :--- | :--- | :--- |
| `docs/archive/BUILD.md` | `retired/superseded/docs/BUILD.md` | superseded | C-3PO-class 160 cm coupon build note, from before the 450–600 mm systems spec |
| `docs/archive/CONSTITUTION.md` | `retired/superseded/docs/CONSTITUTION.md` | superseded | optional protocol-droid voice note for the old public kit |
| `docs/archive/FAILURES.md` | `retired/superseded/docs/FAILURES.md` | superseded | known failure modes of the old public kit, from 2026-09-15 |
| `docs/archive/FRAME.md` | `retired/superseded/docs/FRAME.md` | superseded | 160 cm protocol coupon note; the active scale is 450–600 mm (docs/overview/SCALE.md) |
| `docs/archive/INDUSTRIAL.md` | `retired/superseded/docs/INDUSTRIAL.md` | superseded | industrial silicone-capable chassis note, from before the systems spec |
| `docs/archive/MASTER_DESIGN.md` | `retired/superseded/docs/MASTER_DESIGN.md` | superseded | early master design notes (2026-09-20) |
| `docs/archive/MIN_PARTS.md` | `retired/superseded/docs/MIN_PARTS.md` | superseded | one-bare-C-3PO parts list for the old public kit |
| `docs/archive/OPTIMUS_MAP.md` | `retired/superseded/docs/OPTIMUS_MAP.md` | superseded | research map of public Tesla numbers against the old coupons |
| `docs/archive/OPTIONAL_SHELL.md` | `retired/superseded/docs/OPTIONAL_SHELL.md` | superseded | later cover / adult hang note, not part of the kit |
| `docs/archive/PIPELINE.md` | `retired/superseded/docs/PIPELINE.md` | superseded | industrial pipeline note (talk first, move honest, chores later), from before the systems spec |
| `docs/archive/TORQUE.md` | `retired/superseded/docs/TORQUE.md` | superseded | 2026-09-15 hip and knee torque budget; replaced by the sizing and torque budget reports |
| `docs/archive/UBHP-1.md` | `retired/superseded/docs/UBHP-1.md` | superseded | UBHP-1 design brief rev 0.1.0, unvalidated |
| `docs/archive/VISION.md` | `retired/superseded/docs/VISION.md` | superseded | UBHP-1 north-star sketch, not the public build |

Old links inside these notes are historical and were not repointed (nothing scans them any more). Live docs that cited them (`docs/overview/LOCKS.md`, `docs/overview/DESIGN.md`, `docs/overview/SCALE.md`, `docs/mechanical/PARALLEL_ANKLE_RSU.md`, `firmware/include/config.h`) now point at the new paths, and `docs/MOVED_FILES.md` has a row for each, which is how the older `docs/DECISIONS.md` entries still resolve.

## The four retired branches

| Branch | Tip SHA | Base (merge-base with main) | What it carried | Carried to main by | Restore command |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `torque-picks-2026-12-11` | `e083dc86b249d942c463fe4be2bd8e2ff042518c` | `cec904844fb9a276b4696cbadebda55f366f1c37` | Realistic torque picks, Craig approved 5:49 PM PT (3 commits, 8 files): the report marks picks 1–5 approved and adds section 5a and table R9; `sim/torque_budget_realistic.py` and its test updated; OPEN_FLAGS E86, E100, E101 and E103 updated; follow-up notes in MASTER_SPEC, PARALLEL_ANKLE_RSU and HAND_DESIGN; one DECISIONS entry | PR #14 "Rescue torque picks" (`rescue-torque-picks-2026-12-11`, merged 8:46 PM PT) | `git push origin e083dc86b249d942c463fe4be2bd8e2ff042518c:refs/heads/torque-picks-2026-12-11` (**branch deleted 2026-12-11; content on main / in retired/branches/**) |
| `getup-picks-2026-12-11` | `1787d860d198b8ecc24d4ec39bbd93bb789c56f2` | `cec904844fb9a276b4696cbadebda55f366f1c37` | Get-up picks, Craig approved 5:50 PM PT (2 commits, 5 files): palm-heel weight-bearing as a hand requirement with the 34–59 N palm load target; kneel pad at S and HD-S; assisted and half-kneel rises at HD-M, L and HD; GETUP_SKILLS, HAND_DESIGN, MASTER_SPEC and OPEN_FLAGS B26, B27 and B29; one DECISIONS entry | PR #17 "Rescue getup picks" (`rescue-getup-picks-2026-12-11`, merged 8:38 PM PT) | `git push origin 1787d860d198b8ecc24d4ec39bbd93bb789c56f2:refs/heads/getup-picks-2026-12-11` (**branch deleted 2026-12-11; content on main / in retired/branches/**) |
| `stair-picks-2026-12-11` | `433b91c173a7237ab6290546e5c7ff7384f60015` | `4beee3ed737aa25b7dba711031e1e611e9bc868d` | Stair picks, Craig approved 5:31 PM PT (1 commit, 3 files): Pick 1 = scaled stairs; Pick 2 = stair controller after RSU tuning; STAIR_TEST sections 6–8 and OPEN_FLAGS B25 updated; one DECISIONS entry | PR #18 "Rescue stair picks" (`rescue-stair-picks-2026-12-11`, merged 8:44 PM PT) | `git push origin 433b91c173a7237ab6290546e5c7ff7384f60015:refs/heads/stair-picks-2026-12-11` (**branch deleted 2026-12-11; content on main / in retired/branches/**) |
| `s-knee-block-2026-12-11` | `d97fedf782bda881f30600f16b45711cef409bb1` | `8766d3dcd7696b1f02ded62f14c66ee2d787f2bf` | One commit after PR #1 merged: regenerated `sim/audit/ankle_redesign_results.json` (float-level COM and mass fields only, 1 file). The S knee block design itself reached main earlier through PR #1 | PR #1 merged the branch at 7:58 PM PT; the tip's regenerated JSON is on main through PR #15 "Rescue: regenerate sim/audit/ankle_redesign_results.json" (merged 8:40 PM PT), and main's copy is identical to the tip's | `git push origin d97fedf782bda881f30600f16b45711cef409bb1:refs/heads/s-knee-block-2026-12-11` (**branch deleted 2026-12-11; content on main / in retired/branches/**) |

The restore command works only while GitHub still holds the tip commit. If it no longer does, rebuild the branch from its patch: check out the base SHA above, run `git am retired/branches/<branch-name>.patch`, then push that branch.

### Known difference

- **`torque-picks-2026-12-11`, table R9, HD-S row:** the branch has `14.8 + 21.4 = 36.1`; main has `14.8 + 21.4 = 36.2`. Main's value comes from the later regeneration of the report's generated block on current main (commit `bfed9cc`, 8:25 PM PT). It is a rounding change, not lost content. Every other line the four branches added is on main, and every line they removed is gone from main.

## Other leftover branches (listed only, not moved, not deleted)

All SHAs are as of 9:13 PM PT, Dec 11, 2026.

**Fully merged into main (tip is an ancestor of main, nothing new), 16 branches:**

| Branch | Tip SHA |
| :--- | :--- |
| `ci-on-branches-2026-12-11` | `3fcc77041d09f879c19f96bc67e5e62d98d647b5` (branch deleted 2026-12-11; content on main) |
| `envelope-picks-2026-12-11` | `bd5ae8ed47761a85a159ed733918dcb511eefe51` (branch deleted 2026-12-11; content on main) |
| `fix-runner-mujoco-shadow-2026-12-11` | `8bbf355d5f11f41bfaaf96dbac6535f9d9f2d01a` (branch deleted 2026-12-11; content on main) |
| `fix-swing-speed-cap-2026-12-11` | `37d50789d8c18b4cf48cd4d0721d886d9a5e5e3b` (branch deleted 2026-12-11; content on main) |
| `hand-packing-2026-12-11` | `e51c4d383514b0417673971a4670ebe32c931e9a` (branch deleted 2026-12-11; content on main) |
| `l-retune-2026-12-11` | `1d1af3fe2542fcc464bd44068d7bbbb6e217624b` (branch deleted 2026-12-11; content on main) |
| `rescue-ankle-data-2026-12-11` | `0ed1035912540d12da1967f7f3ec6cf025693746` (branch deleted 2026-12-11; content on main) |
| `rescue-getup-picks-2026-12-11` | `e48f3c582a4f9511eefb500676a21b2536e1a349` (branch deleted 2026-12-11; content on main) |
| `rescue-stair-picks-2026-12-11` | `ca0701e8c5b72d1217f46627705ff29f2fea25bf` (branch deleted 2026-12-11; content on main) |
| `rescue-torque-picks-2026-12-11` | `d18f818fd76cad8d2d9e9d4e2da126abf4264b39` (branch deleted 2026-12-11; content on main) |
| `restore-rsu-decisions-2026-12-11` | `50adb36ee9a26bf34ff1ce481a2cd64cd9dfebae` (branch deleted 2026-12-11; content on main) |
| `rsu-ankle-tuning-2026-12-11` | `9d4d40127d257a6a3c7ff0bb14796b8f5082bed9` (branch deleted 2026-12-11; content on main) |
| `s-hipyaw-clearance-2026-12-11` | `ee66d800490d2a6e188e04935e408ac114ec2ca8` (branch deleted 2026-12-11; content on main) |
| `sim-fidelity-2026-12-11` | `8454587366c2784b6bc0bc51ae676c8ef8c0bd46` (branch deleted 2026-12-11; content on main) |
| `speed-picks-2026-12-11` | `1c7633b1e96eb6f455f9dc822534fff8eb814a37` (branch deleted 2026-12-11; content on main) |
| `uphill-diagnosis-2026-12-11` | `79d9d072d1fe2aff3b12a55162b1ad9389eca73b` (branch deleted 2026-12-11; content on main) |

**Redundant, content on main:**

| Branch | Tip SHA | Note |
| :--- | :--- | :--- |
| `walk-runner-files-2026-12-11` | `78da1476bf257308ac1761766a4090e6dc2e2c69` | Merged as PR #10. Two later branch commits; their content (OPEN_FLAGS E96 text, `test/sim/test_walk8_runner.py`) is on main (branch deleted 2026-12-11) |

**Superseded rescue-era branches:** `rescue-torque-picks-2026-12-11`, `rescue-getup-picks-2026-12-11`, `rescue-stair-picks-2026-12-11`, `rescue-ankle-data-2026-12-11` and `restore-rsu-decisions-2026-12-11`. They did their job (PRs #14, #17, #18, #15 and #19) and are fully merged, so they are already in the table above.

**Active, not retired:** `front-stack-raise-2026-12-11` (kneel re-tune in progress). Left alone. **Update 2026-12-11 (later):** branch deleted; content on main. Its tip `cfdc23b841d9ed05435787e6c37b10532491fd4c` is a merge of main into the branch, and every other commit of the branch is already on main (checked with git log origin/main..cfdc23b on 2026-12-11).

Deleting any branch listed here needed Craig's okay; he gave it on 2026-12-11 and the branches are deleted.

## Audit of 2026-12-12: retired material checked, nothing moved

Written 2026-12-12, about 1:00 AM PT, by Jade at Craig's request (voice call: audit the repo and move retired designs, deprecated motors, old layouts and superseded decisions here; then three complete audit passes). Full results: `docs/AUDIT_2026-12-12.md`.

**No file was moved on 2026-12-12.** Every file the audit found with an explicit retired or superseded marker is still read by code, tests or CI by its path, so moving it would break the build or the tests. Each is listed below as **retired but referenced, left in place**, so this folder stays the one index of retired material. Superseded decisions stay in `docs/DECISIONS.md` (append-only); the entries below point at them by heading date and time.

| Item (left in place) | What superseded it | DECISIONS reference | Why it was not moved |
| :--- | :--- | :--- | :--- |
| `cad/knee_block_ak45.scad` (AK45-10 knee study sketch) | the applied knee CAD, `cad/ak45_knee.scad` with `cad/ak45_knee_lib.scad` (its own header: SUPERSEDED STUDY SKETCH) | 2026-12-10, about 12:40 AM PT, AK45-10 knee block applied, items 2 and 3 | rendered by `bom/ak45_study.py`; read by `test/mechanical/test_ak45_knee.py` and `test/mechanical/test_ak45_study.py` |
| `cad/tendon_takeup.scad` (tendon take-up spring carrier) | 40 stepped spools (CAD not drawn yet); `docs/parts/PRINT_MANIFEST.md` calls the carrier superseded | no dated entry found; the BOM tendon take-up row (40 stepped spools replace the 40 springs and carriers) | read by `sim/run_sim.py`, `sim/unit1_sim.py`, `bom/build_bom.py` and `test/mechanical/test_fab.py` |
| `docs/mechanical/AK45_DEEP_KNEE_PROPOSAL.md` sections 1 and 5 and the recommendation list | the applied stage-1 springs (its own banner) | 2026-12-10, about 1:03 AM PT, deep-knee proposal: 1.25 N·m stage-1 spring marked superseded; 12:47 AM PT, knee stage-1 springs switch | read by `sim/ak45_knee.py`, `bom/ak45_study.py` and tests; the rest of the doc is active |
| `docs/mechanical/GAIT_GAP_PROPOSAL.md` header (option I: XH540-W150-T knees) and its withdrawn AK60-6 recommendation | the CubeMars AK45-10 knee at all six sizes | 2026-12-09, 10:17 PM PT (option I) superseded by 2026-12-09, 11:37 PM PT (AK45-10 approved) | cited by firmware, sim and about 50 files; the doc still holds active decisions (speed bar, knee lowering) |
| `README.md` size-variant table (MX-64AT knee, four sizes; marked historical) | six sizes, AK45-10 knees on 6S | 2026-12-09, 11:37 PM PT | `test/repo/test_sweep.py` asserts its values are in `README.md` |

## Walk docs retired on 2026-12-12 (Craig approved)

Moved with `git mv` semantics (new path created, old path deleted), content unchanged except the path references inside them. Every code, test, doc and data-note reference was updated to the new path (path only: no value, threshold or logic changed). Old paths still resolve for the append-only `docs/DECISIONS.md` through `docs/MOVED_FILES.md`.

| Old path | New path | What superseded it | DECISIONS reference |
| :--- | :--- | :--- | :--- |
| `docs/sim/WALK_MODE_PASS2.md` | `retired/docs/sim/WALK_MODE_PASS2.md` | walk pass 3 and later (pass 8 is the walk of record) | 2026-12-10 entry, the three bracketed picks of `docs/sim/WALK_MODE_PASS2.md`; results of walk pass 3 |
| `docs/sim/WALK_MODE_PASS3.md` | `retired/docs/sim/WALK_MODE_PASS3.md` | walk pass 4 and later | 2026-12-10 PASS3 entries (results, full silicone body headline) |
| `docs/sim/WALK_MODE_PASS4.md` | `retired/docs/sim/WALK_MODE_PASS4.md` | walk pass 5 and later | 2026-12-10 / 2026-12-11 walk pass 4 entry (results of the 5:00 PM PT brief) |
| `docs/sim/WALK_MODE_PASS5.md` | `retired/docs/sim/WALK_MODE_PASS5.md` | walk pass 6 and later | walk pass 5 entry (write-up) |
| `docs/sim/WALK_MODE_PASS6.md` | `retired/docs/sim/WALK_MODE_PASS6.md` | walk pass 7 and later | walk pass 6 entry (write-up) |
| `docs/sim/WALK_MODE_PASS7.md` | `retired/docs/sim/WALK_MODE_PASS7.md` | walk pass 8 (`docs/sim/WALK_MODE_PASS8.md`) | walk pass 7 entry; 2026-12-11, 3:50 PM PT, walk pass 8 supersedes it as the walk of record |
| `docs/sim/UPHILL_DIAGNOSIS.md` | `retired/docs/sim/UPHILL_DIAGNOSIS.md` | the fix write-up `docs/sim/UPHILL_FIX.md` (slope-aware step plan) and walk pass 8 | 2026-12-11, 5:50 PM PT, uphill 1° diagnosis and fix 1 (Craig approved the sequence) |

The earlier note that these files were unclear and left in place no longer applies; the six results files `sim/mujoco/results/walk_mode_pass3_results.json` to `walk_mode_pass7_results.json` stay where they are (code and tests read them) and their note strings now cite the new doc paths.

## Retired 2026-12-12 (Craig, 5:36 AM PT): small-scale (449–584 mm era) documents

Context: the target sizes are now the full-size ladder FS-S 1524 / FS-M 1676 / FS-L 1830 mm (`docs/overview/FULLSIZE_SIZE_LADDER.md`, PR #41); the six-foot L is a straight duplication of the small L at k = 3.134 (`sim/unit1_L_fullsize_6ft.json`, PR #40). The earlier 450–600 mm class (README and SCALE.md pivot of 2026-09-20, commits 11a16ad and 6271e7f; 071aabf of 2026-12-09) was never signed off as a final target size. Moved with the same content (a banner line only), nothing deleted; old paths resolve through `docs/MOVED_FILES.md`.

| Old path | New path | Reason |
| :--- | :--- | :--- |
| `docs/build/ASSEMBLY_OUTLINE.md` | `retired/docs/build/ASSEMBLY_OUTLINE.md` | assembly map of the small-scale build; no code, test or CI reads it |
| `docs/sim/CUSTOM_MODEL.md` | `retired/docs/sim/CUSTOM_MODEL.md` | small-scale custom model prose with the $15,000 / $20,000 bands and $30,000 reference cost; no code or test reads it (its data `sim/custom_model.json` stays) |

### Left in place, retire-candidate: retire when

Not moved because code, tests or CI read the file, it is append-only, or it is the source of values the six-foot spec scales. Each row says when it can move.

| Item | Why it stays | Retire when |
| :--- | :--- | :--- |
| `docs/overview/SIZE_LADDER_PROPOSAL.md` (six sizes, 449–584 mm) | read by `sim/mujoco/build_model.py`, `size_ladder.py`, `sim/variants.py`, `bom/*` and 4 tests | the six-foot L has a standalone model that imports neither `sim/variants.py` nor `size_ladder.py`, and those readers are re-pointed |
| `docs/overview/SCALE.md` (450–600 mm scale lock) | cited by about 39 code files and 5 tests; source of the morphology the six-foot spec duplicates | a full-size scale doc exists, the small-L model is no longer the scaling source, and code citations are re-pointed |
| `README.md` scale lines (450–600 mm class, 449 / 483 / 516 / 550 / 584 mm) | live repo index; `test/repo/test_sweep.py` asserts its values | Craig signs off the full-size ladder as the repo's headline scale and the sweep test is updated |
| `docs/overview/SPEC_SHEET.md`, `SYSTEMS_SPEC.md`, `DIMENSION_SHEET.md`, `DESIGN.md`, `SAFETY.md`, `POLISH_NOTES.md` | generated blocks and pinned values read by 6–10 tests each; SYSTEMS_SPEC is cited by about 46 code files | the six-foot spec has its own spec sheet and the generators and tests are re-pointed |
| `docs/build/BUILDERS_GUIDE.md`, `docs/build/FAB_GUIDE.md` | `test_bom`, `test_mass`, `test_fab`, `test_sweep` assert on their content; `bom/build_bom.py` cites them | a full-size fab guide exists and those tests are re-pointed |
| `docs/build/BRINGUP_GUIDE.md` | cited by `firmware/include/imu.h`, `imu_mpu6050.h`, `joint_zero.h` and `firmware/NOTES.md` | the firmware bring-up is rewritten for the six-foot actuators and those comments are re-pointed |
| `docs/build/PHASE0.md`, `docs/build/MEASUREMENT_CARD.md` | the voice, heat and E-stop bench coupon, not size specific; `docs/overview/LOCKS.md` cites them as active | Craig drops the Phase 0 coupon, or its card is filled and closed |
| `docs/parts/BOM.md`, `BOM.csv`, `COMPONENT_DATA.md`, `MASS_GAPS.md`, `PRINT_MANIFEST.md`, `print_manifest.json` | generated by `bom/build_bom.py`, `bom/mass_gaps.py`, `tools/print_manifest.py` and read by tests | a six-foot BOM supersedes them and the generators are re-pointed or retired |
| `docs/mechanical/GAIT_GAP_PROPOSAL.md`, `AK45_DEEP_KNEE_PROPOSAL.md`, `ELBOW_UPGRADE_STUDY.md`, `ANKLE_STAGE.md`, `ANKLE_JOINT.md`, `GEARED_ANKLE_STUDY.md`, `ANKLE_LINKAGE_STUDY.md`, `KNEE_ROM_155_STUDY.md` | small-size proposals and studies cited by sim, bom, firmware and tests; they hold the drawn actuator specs the six-foot scaling reads | the six-foot L actuator sets (config B) have replaced them in the sim, and the porting review the size ladder spec promises is done |
| `docs/articulation/*` (joint list, per-joint sizing) | source of the joint list and drawn servo specs the six-foot spec scales | the six-foot joint list exists as its own file |
| `docs/articulation/ARTICULATION_BENCH.md`, `docs/BENCH_PROCEDURES.md` | bench procedures B-numbers for the small build; open flags in `docs/OPEN_FLAGS.md` point at them and `test_bench.py` reads BENCH_PROCEDURES | those open flags are closed or re-homed to full-size bench procedures |
| `docs/optimization/ACTUATOR_SIZING_1P4_2026-12-11.md`, `TORQUE_BUDGET_REALISTIC_2026-12-11.md` | requirement tables read by sim code and tests; the six-foot derived requirements start from them | the six-foot requirements are generated by their own script and the readers are re-pointed |
| `sim/custom_model.json`, `test/sim/test_custom_model.py`, `docs/sim/CUSTOM_MODEL_SOFTWARE_TRACK.md` | the json and doc are read by the test; the software track backs the running controller re-tune | the controller re-tune job (JAD-146) is merged and the six-foot L carries its own motor entry |
| `sim/variants.py`, `sim/mujoco/*`, controllers, `test/*`, results and practice and held-out data | the small L (584 mm) is the source being scaled, and the running sim and controller jobs read them | the six-foot L has a standalone model and the jobs are merged |
| `docs/DECISIONS.md`, `docs/OPEN_FLAGS.md`, `docs/MASTER_SPEC.md` | append-only history and live registers | never moved (DECISIONS); the other two when closed |

Branches: no stale remote branch contradicts a locked decision. `custom-model-2026-12-12`, `fullsize-6ft-L-2026-12-12` and `fullsize-size-ladder-2026-12-12` are all merged into main and are cleanup candidates once main CI is green on their merge commits (the Auto branch cleanup workflow deletes them then). The Sep 20 pivot, the body-type range exploration, the proportion map and the cancelled pivot-entry attempt exist only in git history or as scratch outside the repo (nothing in the repo to move).

## Stale branches recorded 2026-12-12 (repo cleanup phase 1, Craig approved 6:45 PM PT)

Six stale branches from 2026-12-12: superseded copies, closed-unmerged PRs, or content already on `main`. Each is recorded as one patch in `retired/branches/`, made with `git format-patch --stdout <base>..<tip>`, where `<base>` is the branch's merge-base with `main` at the time of recording (main `926ac31`, after PR #70). Applying the patch on `<base>` with `git am` reproduces the branch tip's tree exactly (checked for all six). Nothing was moved or deleted from the working tree; the patches are inert records.

| Branch | Patch | Tip SHA | Base (merge-base with main) | What it carried | Superseded by / content on main | Restore command |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `six-foot-seed4-stepgain-2026-12-12` | `retired/branches/six-foot-seed4-stepgain-2026-12-12.patch` | `e9cec8adb7c9df64b9d35dab6c472646a01ddfc4` | `99d0a529c6f21fea48616bfd79ee68b4328f0a62` | First copy of the six-foot L flat seed4 fix (1 commit, 4 files): opt-in `RETUNE_C100`, results JSON, README row, DECISIONS entry. PR #66, which conflicted with main | PR #68 (merged as `4f1fcdc`); its `six_foot_retune.py` and results JSON are identical to main | `git push origin e9cec8adb7c9df64b9d35dab6c472646a01ddfc4:refs/heads/six-foot-seed4-stepgain-2026-12-12` |
| `six-foot-decouple-d7-2026-12-12` | `retired/branches/six-foot-decouple-d7-2026-12-12.patch` | `a0e9fd2c4b2b3ac5a706c29e9cb8d7e3cfded7c1` | `99d0a529c6f21fea48616bfd79ee68b4328f0a62` | First try of the D7 decoupling guard (1 commit, 4 files). PR #67, which conflicted with main in `docs/DECISIONS.md` | D7c, PR #70 (merged as `926ac31`); same test files | `git push origin a0e9fd2c4b2b3ac5a706c29e9cb8d7e3cfded7c1:refs/heads/six-foot-decouple-d7-2026-12-12` |
| `six-foot-decouple-d7b-2026-12-12` | `retired/branches/six-foot-decouple-d7b-2026-12-12.patch` | `b00de80193db991b607753135d757f47017de7a2` | `1bd048c0bc4687e9dacb7e3b57b4b0fe06b4aeb2` | D7 guard re-applied on main `1bd048c` (1 commit, 4 files). PR #69, which conflicted with main after PR #68 in `docs/DECISIONS.md` | D7c, PR #70 (merged as `926ac31`); same test files | `git push origin b00de80193db991b607753135d757f47017de7a2:refs/heads/six-foot-decouple-d7b-2026-12-12` |
| `fullsize-mass-pass-2026-12-12` | `retired/branches/fullsize-mass-pass-2026-12-12.patch` | `545e42c39a82387e32a69b4e612f225cfd41537a` | `a3f3323d810b0bef4a41853e44ff82cee21edcd0` | Six-foot L mass-reduction pass, 112.42 to 106.53 kg (1 commit, 3 files). PR #55, closed without merging | PR #56 (`fullsize-mass-pass-r2-2026-12-12`), re-landed on main | `git push origin 545e42c39a82387e32a69b4e612f225cfd41537a:refs/heads/fullsize-mass-pass-2026-12-12` |
| `ankle-retune-merge-2026-12-12` | `retired/branches/ankle-retune-merge-2026-12-12.patch` | `25fb57c20edb351b029a71ebd11aef75073d61e0` | `9d38882b7f630ebe36833b999bad062c47ee25e1` | RSU ankle re-tune plus merges of main into it (11 commits, 20 files). PR #47, closed without merging | The ankle re-tune landed through PR #52; `rsu_tune.py`, the ANKLE_RETUNE doc and the results JSON are identical to main | `git push origin 25fb57c20edb351b029a71ebd11aef75073d61e0:refs/heads/ankle-retune-merge-2026-12-12` |
| `auto-opt-ankle-2026-12-12` | `retired/branches/auto-opt-ankle-2026-12-12.patch` | `e681d7e507f2c3ec881c9f228d3d10565901ea74` | `9d38882b7f630ebe36833b999bad062c47ee25e1` | RSU ankle re-tune branch (7 commits, 16 files); the Auto branch cleanup workflow skips `auto-opt-*` branches | The ankle re-tune landed through PR #52; its ankle files are identical to main | `git push origin e681d7e507f2c3ec881c9f228d3d10565901ea74:refs/heads/auto-opt-ankle-2026-12-12` |

The restore command works only while GitHub still holds the tip commit. Otherwise rebuild the branch from its patch: check out the base SHA above, run `git am retired/branches/<branch-name>.patch`, then push that branch.

## Recorded 2026-12-12, about 11:45 PM PT (local cleanup draft, not committed): PR #82 branch

Nothing on main was moved in this pass. Every file on main that carries a retired or superseded marker is still read by code, tests or CI at its current path (see the tables above), and no temp, backup, `.orig`, `.rej`, scratch or empty file was found on main `1a68b20`.

| Branch | Tip SHA | Base (merge-base with main) | Record | Why |
| :--- | :--- | :--- | :--- | :--- |
| `six-foot-frame-cad-revB-text-2026-12-12` | `4faa003dce63596e59809923207f12d72b679f56` | `92a129017a76e4cc7ac246377c663604aac95339` | `retired/branches/six-foot-frame-cad-revB-text-2026-12-12/DECISIONS_diff_vs_main_1a68b20.diff` | PR #82, closed without merging at 11:24 PM PT, Dec 12, 2026; its rev B content reached main through PR #83. All its files match versions in main's history except `docs/DECISIONS.md`, whose older wording of the rev B entry (re-applied on 92a1290) is kept here as a diff against main `1a68b20`. The branch still exists on GitHub; deleting it needs Craig's go |

`unit1-readme-handoff-2026-12-12` (PR #87, tip `5a0f133`; branch deleted from GitHub by 11:50 PM PT, commit still reachable through PR #87) is fully merged and its tree is identical to main `1a68b20`, so nothing from it is recorded here.
