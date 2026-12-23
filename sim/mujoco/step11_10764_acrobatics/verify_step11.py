#!/usr/bin/env python3
"""Canonical Step 11 (Acrobatics) 13-target x 8-profile x 3-seed (312-run) verifier.

Runs practice sets only (seed0, seed1, seed2 from eval_sets8), honest torque-speed
curves (r._honest=True), zero seed/run-ID branching, full-trajectory substep metrics.
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import step11_lib as lib

PRACTICE_SEEDS = ["seed0", "seed1", "seed2"]


def main():
    ap = argparse.ArgumentParser(description="Verify Unit-1 Step 11 (107.64 kg basis) across 13 targets x 8 profiles x 3 practice seeds.")
    ap.add_argument("--cfg", default=str(HERE / "results" / "step11_final_cfg.json"), help="Path to 104-cell final config JSON.")
    ap.add_argument("--out", default=str(HERE / "results" / "step11_verify_312_summary.json"), help="Output summary JSON path.")
    ap.add_argument("--workers", type=int, default=int(os.environ.get("STEP11_MAX_WORKERS", "6")), help="Parallel subprocess workers.")
    args = ap.parse_args()

    cfg_map = json.loads(Path(args.cfg).read_text(encoding="utf-8"))
    tasks = []
    for p in lib.ALL_PROFILES:
        for t in lib.TARGETS_13:
            cfg = dict(cfg_map[p][t])
            tasks.append(lib.build_task(t, p, runs=list(PRACTICE_SEEDS), cfg_over=cfg))

    t0 = time.time()
    workers = max(1, min(args.workers, int(os.environ.get("STEP11_MAX_WORKERS", "8"))))
    print(f"Running Step 11 canonical verification: {len(tasks)} cells x {len(PRACTICE_SEEDS)} seeds = {len(tasks)*len(PRACTICE_SEEDS)} runs with {workers} workers...", flush=True)
    runs = lib.run_tasks(tasks, procs=workers)

    p_idx = {p: i for i, p in enumerate(lib.ALL_PROFILES)}
    t_idx = {t: i for i, t in enumerate(lib.TARGETS_13)}
    s_idx = {s: i for i, s in enumerate(PRACTICE_SEEDS)}
    runs.sort(key=lambda r: (p_idx[r["profile"]], t_idx[r["target"]], s_idx[r["run"]]))

    by_profile = {}
    for p in lib.ALL_PROFILES:
        pr = [r for r in runs if r["profile"] == p]
        st_pr = [r for r in pr if r["strict"]]
        t_strict3 = sum(
            1 for t in lib.TARGETS_13
            if sum(1 for r in pr if r["target"] == t and r["strict"]) == len(PRACTICE_SEEDS)
        )
        t_up3 = sum(
            1 for t in lib.TARGETS_13
            if sum(1 for r in pr if r["target"] == t and r["upright"]) == len(PRACTICE_SEEDS)
        )
        by_profile[p] = {
            "runs": len(pr),
            "upright": sum(1 for r in pr if r["upright"]),
            "strict": len(st_pr),
            "targets_upright_3of3": t_up3,
            "targets_strict_3of3": t_strict3,
            "strict_knee_rms_max": round(max((r["knee_rms_nm"] for r in st_pr), default=0.0), 3),
            "strict_knee_speed_max": round(max((r["knee_peak_w"] for r in st_pr), default=0.0), 3),
            "strict_end_tilt_max": round(max((r["end_tilt"] for r in st_pr), default=0.0), 3),
            "strict_nfc_max": max((r["nfc"] for r in st_pr), default=0),
        }

    by_target = {}
    for t in lib.TARGETS_13:
        tr = [r for r in runs if r["target"] == t]
        p_strict3 = sum(
            1 for p in lib.ALL_PROFILES
            if sum(1 for r in tr if r["profile"] == p and r["strict"]) == len(PRACTICE_SEEDS)
        )
        by_target[t] = {
            "runs": len(tr),
            "upright": sum(1 for r in tr if r["upright"]),
            "strict": sum(1 for r in tr if r["strict"]),
            "profiles_strict_3of3": p_strict3,
        }

    ref_runs = [r for r in runs if r["target"] == "six_foot_L_ref"]
    summary = {
        "basis": "107.64 kg (origin/main post-PR #103)",
        "eval_mode": "practice_only_seed0_to_seed2_honest_torque_speed",
        "seeds": list(PRACTICE_SEEDS),
        "total_cells": len(lib.ALL_PROFILES) * len(lib.TARGETS_13),
        "total_runs": len(runs),
        "upright_runs": sum(1 for r in runs if r["upright"]),
        "strict_runs": sum(1 for r in runs if r["strict"]),
        "cells_strict_3of3": sum(g["targets_strict_3of3"] for g in by_profile.values()),
        "ref_target_runs": len(ref_runs),
        "ref_target_upright": sum(1 for r in ref_runs if r["upright"]),
        "ref_target_strict": sum(1 for r in ref_runs if r["strict"]),
        "by_profile": by_profile,
        "by_target": by_target,
        "elapsed_s": round(time.time() - t0, 1),
        "runs": runs,
    }

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"DONE in {summary['elapsed_s']}s -> upright={summary['upright_runs']}/{summary['total_runs']}, strict={summary['strict_runs']}/{summary['total_runs']} ({summary['cells_strict_3of3']}/104 cells 3/3), ref={summary['ref_target_strict']}/24")
    for p, g in by_profile.items():
        print(f"  {p:28s}: up={g['upright']:2d}/39 st={g['strict']:2d}/39 ({g['targets_strict_3of3']:2d}/13 strict-3/3) | krms<={g['strict_knee_rms_max']:5.1f} kw<={g['strict_knee_speed_max']:5.2f} tilt<={g['strict_end_tilt_max']:4.1f} nfc<={g['strict_nfc_max']}")
    print(f"Saved: {out_path}")


if __name__ == "__main__":
    main()
