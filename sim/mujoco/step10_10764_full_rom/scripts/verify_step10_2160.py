"""Unit-1 Roadmap Step 10 (Full Human Range of Motion): Linux-canonical 2,160-run verification harness.

Runs all 720 locked (target, outfit, ROM profile) cells from results/step10_final_cfg.json on the 3
eval_sets8 practice seeds (seed0, seed1, seed2) = 2,160 MuJoCo runs, with at most 8 worker processes.
Held-out evaluation sets are never run (step10_lib refuses them).

Usage (from the repository root):
    python3 sim/mujoco/step10_10764_full_rom/scripts/verify_step10_2160.py [--procs 8] [--out-dir DIR]

Writes step10_verify_2160_summary.json and step10_verify_2160_rows.json to --out-dir
(default: a fresh temporary directory, so the committed results are not overwritten).
All numbers are MuJoCo simulation ESTIMATES on the 107.64 kg basis.
"""
import sys
import os
import json
import time
import argparse
import tempfile

sys.dont_write_bytecode = True
_HERE = os.path.dirname(os.path.abspath(__file__))
_STEP10_DIR = os.path.dirname(_HERE)
sys.path.insert(0, _STEP10_DIR)
import step10_lib as S10  # noqa: E402

SEEDS = ["seed0", "seed1", "seed2"]


def group_stats(rs):
    return dict(
        runs=len(rs),
        upright=sum(not r["fell"] for r in rs),
        strict=sum(bool(r["strict"]) for r in rs),
        errors=sum(not r["strict"] for r in rs),
        knee_rms_max=round(max(r["knee"]["rms"] for r in rs), 2),
        knee_speed_max=round(max(r["knee"]["peak_w"] for r in rs), 2),
        end_tilt_max=round(max(r["end_tilt"] for r in rs), 2),
        max_tilt_max=round(max(r["max_tilt"] for r in rs), 2),
        clr_min=round(min(r["clr"] for r in rs), 1),
        clr_margin_min=round(min(r["clr"] - r["clr_req"] for r in rs), 1),
    )


def summarize(rows, cfg, wall_s):
    up = sum(not r["fell"] for r in rows)
    st = sum(bool(r["strict"]) for r in rows)
    out = dict(
        basis="107.64 kg full-size (Linux-canonical MuJoCo simulation ESTIMATES, eval_sets8 practice seeds only, held-out sets untouched)",
        total_cells=len(cfg),
        total_runs=len(rows),
        seeds=SEEDS,
        upright=up,
        strict=st,
        errors=len(rows) - st,
        wall_s=round(wall_s, 1),
        overall=group_stats(rows),
        by_seed={s: group_stats([r for r in rows if r["run"] == s]) for s in SEEDS},
        by_profile={p: group_stats([r for r in rows if r["profile"] == p]) for p in S10.PROFILES_ORDER},
        by_outfit={o: group_stats([r for r in rows if r["outfit"] == o]) for o in S10.ALL_OUTFITS},
        by_target={t: group_stats([r for r in rows if r["target"] == t]) for t in S10.TARGETS_13},
    )
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cfg", default=os.path.join(_STEP10_DIR, "results", "step10_final_cfg.json"))
    ap.add_argument("--procs", type=int, default=8)
    ap.add_argument("--out-dir", default=None)
    a = ap.parse_args()
    procs = min(max(1, a.procs), 8)
    out_dir = a.out_dir or tempfile.mkdtemp(prefix="step10_verify_")
    os.makedirs(out_dir, exist_ok=True)

    cfg = json.load(open(a.cfg))
    assert len(cfg) == 720, f"expected 720 cells, got {len(cfg)}"
    tasks = []
    for key in sorted(cfg):
        tgt, ok, prof = key.split("|")
        tasks.append(S10.build_task(tgt, ok, prof, runs=list(SEEDS), cfg_over=cfg[key]))
    print(f"Launching 2,160-run verification: {len(tasks)} cells x {len(SEEDS)} practice seeds, procs={procs}", flush=True)
    t0 = time.time()
    rows = S10.run_tasks(tasks, procs=procs)
    dt = time.time() - t0
    summary = summarize(rows, cfg, dt)
    print(f"=== 2,160-RUN VERIFICATION DONE in {dt:.1f}s ===")
    print(f"TOTAL: upright={summary['upright']}/{len(rows)} strict={summary['strict']}/{len(rows)} errors={summary['errors']}")
    o = summary["overall"]
    print(f"knee RMS max={o['knee_rms_max']} N.m  knee speed max={o['knee_speed_max']} rad/s  end tilt max={o['end_tilt_max']} deg  clr min={o['clr_min']} mm (min margin {o['clr_margin_min']} mm)")
    for name in ("by_seed", "by_profile", "by_outfit", "by_target"):
        print(f"--- {name} ---")
        for k, g in summary[name].items():
            print(f"  {k:30s} up={g['upright']:4d}/{g['runs']} strict={g['strict']:4d}/{g['runs']} kn_rms_max={g['knee_rms_max']:6.2f} kn_w_max={g['knee_speed_max']:5.2f} et_max={g['end_tilt_max']:5.2f} clr_min={g['clr_min']:6.1f}")
    for r in rows:
        if not r["strict"]:
            print(f"  ERR: {r['target']}|{r['outfit']}|{r['profile']} run={r['run']} fell={r['fell']} hw_ok={r['hw_ok']} rom_ok={r['rom_ok']}")
    json.dump(summary, open(os.path.join(out_dir, "step10_verify_2160_summary.json"), "w"), indent=2)
    json.dump(rows, open(os.path.join(out_dir, "step10_verify_2160_rows.json"), "w"))
    print("Saved summary and rows to", out_dir)
    return 0 if summary["errors"] == 0 and len(rows) == 2160 else 1


if __name__ == "__main__":
    sys.exit(main())
