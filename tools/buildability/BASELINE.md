# Unit-1 six-foot L buildability BASELINE (locked, do not edit)

- **Timestamp:** 2026-12-12 20:10:25 PST (America/Los_Angeles)
- **Main sha:** 393191a (Merge pull request #74, D5), the base of everything below.
- **Combined design evaluated:** local scratch repo /workspace/unit1_buildability/repo, HEAD 06d8d30 (local only, never pushed), made from main 393191a plus the staged changes:
  - Gap fixes: /workspace/unit1_gaps/patch/apply_gaps_patch.py applied to main (scratch commit 7e21d91; same edits as dc25db4 plus the 7:55 PM change that returns forearm roll S20 and head yaw S24, 3 units, to stock RS05, so only the 4 wrist units S21/S22 stay custom).
  - S63 conditional: commit 5d2a474 (scratch baa5eda), QBE4120N060N76 on a custom carrier, partial match pending the bench cooling test.
  - S31 girdle: commit 06e2c92 (scratch c6eb4aa), MyActuator RMD-X8-P18-90-C-N plus the custom gravity-spring placeholder.
  - Heel record: commits 5d67f8e + e4e1245 on branch six-foot-heel-ext-record2-2026-12-12 (scratch 4133e2d, 06d8d30). Docs and an opt-in sim module only; the 55.6 mm heel stays, no slot changes. (The branch named in the brief, six-foot-heel-ext-record-2026-12-12, is an older line in that repo; record2 is its current checked-out branch and is based on main 393191a.)
- **Unit:** slot positions. The slot map has 84 slot IDs and 207 positions (its own total).
- **Counts (positions):** a in stock now = 131; b orderable with a stated lead time = 0; c custom placeholder (main part) = 12; d partial match / conditional = 3; s stock main part holding a custom sub-part = 50; n/a = 10; deferred = 1. Total 207. Applicable (excluding n/a and deferred) = 196.
- **Rule applied (Craig, 7:59 PM PT):** partial/conditional slots (S30, S63 hand rails) and slots that hold a custom sub-part (S04, S05, S06, S12-S19, S27, S31, S52) are counted as NOT buildable. Custom placeholders (S21, S22, S60, S61, S62, S65 charge OVC, S66, S67, S77) are NOT buildable. Only a + b count as buildable.
- **Buildable = a + b = 131 positions.**
- **Percent buildable of applicable slots: 66.84 % (131 / 196).**
- **Percent buildable of all 207: 63.29 % (131 / 207).**
- **Verification caveat:** stock slots whose supplier page was not re-read tonight are counted as stock (they are standard catalog parts) but are flagged unverified in BUILDABILITY.md. Counting only slots with a live check this evening: 28.57 % of applicable (56 positions).
- **Sensitivities (not the headline):** if slots with only a custom sub-part counted as buildable: 92.35 %. If the whole S63 row (including its 2 stock converters) counted as not buildable: 65.82 %.
- Recompute: `python3 /workspace/unit1_buildability/buildability.py <repo_path>` (overrides: buildability_overrides.json; history: HISTORY.csv).

BASELINE_JSON: {"total":207,"a":131,"b":0,"c":12,"d":3,"s":50,"na":10,"defer":1,"applicable":196,"buildable":131,"not_buildable":65,"pct_applicable":66.84,"pct_all":63.29,"pct_verified_applicable":28.57,"pct_main_part_only":92.35,"pct_s63_whole_row_not_buildable":65.82}
