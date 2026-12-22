import os, sys, json, copy, time
sys.dont_write_bytecode = True
sys.path.insert(0, "/workspace/unit1_step8")
import step8_lib as st8

manifest = st8.load_manifest()
step6_cfg = st8.load_step6_cfg()
outfits = st8.OUTFIT_ORDER[1:]  # tier1, tier2, tier3, mix_heavy_top_flipflops, mix_light_top_boots

def make_candidates(tgt, ok):
    sole_m = st8.OUTFITS[ok]["sole_mm"] / 1000.0
    s_rat = manifest[tgt]["h_mm"] / 1830.0
    base_off = float(step6_cfg[tgt].get("offset_m", 0.0))
    base_L = float((step6_cfg[tgt].get("g_mult") or {}).get("L", 1.0))
    base_hd = float((step6_cfg[tgt].get("p_mult") or {}).get("hip_d", 1.0))
    return [
        ("c0_base",        dict(ff_gain=0.0)),
        ("c1_ff1",         dict(ff_gain=1.0)),
        ("c2_off_ns",      dict(ff_gain=0.0, offset_m=round(base_off - sole_m, 4))),
        ("c3_off_ns_ff1",  dict(ff_gain=1.0, offset_m=round(base_off - sole_m, 4))),
        ("c4_lift_L90",    dict(ff_gain=0.0, g_mult={"L": round(base_L * 0.90, 3)}, p_over={"lift": round((0.034 + 0.6*sole_m)*s_rat, 4)})),
        ("c5_lift_L85_o",  dict(ff_gain=1.0, offset_m=round(base_off - 0.5*sole_m, 4), g_mult={"L": round(base_L * 0.85, 3)}, p_over={"lift": round((0.034 + 0.6*sole_m)*s_rat, 4)})),
        ("c6_hipd_sg75",   dict(ff_gain=0.0, offset_m=round(base_off - 0.5*sole_m, 4), p_mult={"hip_d": round(base_hd * 1.04, 4)}, p_over={"step_gain": 0.75, "lift": round((0.034 + 0.5*sole_m)*s_rat, 4)})),
        ("c7_gentle_boot", dict(ff_gain=1.0, offset_m=round(base_off - sole_m, 4), g_mult={"L": round(base_L * 0.82, 3)}, p_mult={"hip_d": round(base_hd * 1.05, 4)}, p_over={"step_gain": 0.70, "lift": round((0.034 + 0.8*sole_m)*s_rat, 4)})),
    ]

# Phase 1: screen all 8 candidates on seed0 (65 x 8 = 520 single-seed runs)
t0 = time.time()
cand_map = {}
s0_tasks = []
for ok in outfits:
    for tgt in st8.TARGETS_ORDER:
        cands = make_candidates(tgt, ok)
        cand_map[(tgt, ok)] = {cid: ov for cid, ov in cands}
        for cid, ov in cands:
            s0_tasks.append(st8.build_walk_task(tgt, ok, True, f"{tgt}|{ok}|{cid}", runs=["seed0"], extra_override=ov))

print(f"Phase 1: running {len(s0_tasks)} seed0 screens on 8 cores...", flush=True)
s0_rows = st8.run_walk_tasks(s0_tasks, procs=8)
print(f"Phase 1 done in {time.time()-t0:.1f}s", flush=True)

# Pick top 3 passing candidates per (tgt, ok) — or top 2 by lowest tilt if none passed seed0 — and run full 3 seeds!
by_pair = {}
for r in s0_rows:
    tgt, ok, cid = r["condition"].split("|")
    by_pair.setdefault((tgt, ok), []).append((cid, r))

v_tasks = []
for ok in outfits:
    for tgt in st8.TARGETS_ORDER:
        lst = by_pair[(tgt, ok)]
        def score_r(item):
            cid, r = item
            kw_ok = 1 if r["knee"]["peak_w"] < 13.195 else 0
            rms_ok = 1 if r["knee"]["rms"] < 120.0 else 0
            return (int(r["strict"]), int(not r["fell"]), kw_ok, rms_ok, -r["end_tilt_deg"])
        lst.sort(key=score_r, reverse=True)
        # Take top 3 (all that passed strict, capped at 3, or at least top 2)
        picks = [cid for cid, r in lst[:3]]
        for cid in picks:
            ov = cand_map[(tgt, ok)][cid]
            v_tasks.append(st8.build_walk_task(tgt, ok, True, f"{tgt}|{ok}|{cid}", runs=["seed0", "seed1", "seed2"], extra_override=ov))

t1 = time.time()
print(f"Phase 2: verifying {len(v_tasks)} candidates x 3 seeds ({len(v_tasks)*3} runs) on 8 cores...", flush=True)
v_rows = st8.run_walk_tasks(v_tasks, procs=8)
print(f"Phase 2 done in {time.time()-t1:.1f}s", flush=True)

# Select best candidate per (tgt, ok) on 3 seeds
v_by_cand = {}
for r in v_rows:
    v_by_cand.setdefault(r["condition"], []).append(r)

best_cfg = {}
best_rows = []
for ok in outfits:
    ok_up = 0; ok_st = 0; need_r2 = []
    for tgt in st8.TARGETS_ORDER:
        cands_for_pair = []
        for cid in cand_map[(tgt, ok)]:
            key = f"{tgt}|{ok}|{cid}"
            if key not in v_by_cand: continue
            cr = v_by_cand[key]
            up = sum(not r["fell"] for r in cr)
            st = sum(r["strict"] for r in cr)
            kw_max = max((r["knee"]["peak_w"] for r in cr if not r["fell"]), default=99.0)
            rms_max = max((r["knee"]["rms"] for r in cr if not r["fell"]), default=999.0)
            lim_ok = int(kw_max < 13.195 and rms_max < 120.0)
            tilt_mean = sum(r["end_tilt_deg"] for r in cr) / len(cr)
            cands_for_pair.append(((st, up, lim_ok, -kw_max, -tilt_mean), cid, cr))
        cands_for_pair.sort(key=lambda x: x[0], reverse=True)
        _, best_cid, cr = cands_for_pair[0]
        best_cfg.setdefault(ok, {})[tgt] = dict(cid=best_cid, override=cand_map[(tgt, ok)][best_cid])
        best_rows.extend(cr)
        up = sum(not r["fell"] for r in cr); st = sum(r["strict"] for r in cr)
        ok_up += up; ok_st += st
        if st < 3:
            need_r2.append(f"{tgt}({up}/{st})")
    print(f"  {ok:26s} | R1 best: up {ok_up:2d}/39 st {ok_st:2d}/39 | remaining: {', '.join(need_r2)}", flush=True)

json.dump(best_cfg, open("/workspace/unit1_step8/results/walk_r1_cfg.json", "w"), indent=2)
json.dump(best_rows, open("/workspace/unit1_step8/results/walk_r1_rows.json", "w"), indent=2)
print("Saved walk_r1_cfg.json and walk_r1_rows.json", flush=True)
