import os, sys, json, copy, time
sys.dont_write_bytecode = True
sys.path.insert(0, "/workspace/unit1_step8")
import step8_lib as st8

manifest = st8.load_manifest()
step6_cfg = st8.load_step6_cfg()
r1_cfg = json.load(open("/workspace/unit1_step8/results/walk_r1_cfg.json"))
r1_rows = json.load(open("/workspace/unit1_step8/results/walk_r1_rows.json"))
outfits = st8.OUTFIT_ORDER[1:]

# Identify pairs < 3/3 strict in R1
r1_by_pair = {}
for r in r1_rows:
    r1_by_pair.setdefault((r["target"], r["outfit"]), []).append(r)

pairs_r2 = []
for ok in outfits:
    for tgt in st8.TARGETS_ORDER:
        cr = r1_by_pair[(tgt, ok)]
        st = sum(r["strict"] for r in cr)
        if st < 3:
            pairs_r2.append((tgt, ok))

print(f"Round 2: targeting {len(pairs_r2)} pairs with < 3/3 strict", flush=True)

kn_s = {"kpg": 1.10, "kvg": 1.05, "peak": 358.19, "w_knee_cut": 12.5, "w_damp": 35}
kn_m = {"kpg": 1.00, "kvg": 1.00, "peak": 358.19, "w_knee_cut": 12.4, "w_damp": 35}

def make_r2_cands(tgt, ok):
    sole_m = st8.OUTFITS[ok]["sole_mm"] / 1000.0
    s_rat = manifest[tgt]["h_mm"] / 1830.0
    base_off = float(step6_cfg[tgt].get("offset_m", 0.0))
    base_L = float((step6_cfg[tgt].get("g_mult") or {}).get("L", 1.0))
    base_hd = float((step6_cfg[tgt].get("p_mult") or {}).get("hip_d", 1.0))
    r1_ov = copy.deepcopy(r1_cfg[ok][tgt]["override"])
    # 1. Stop-phase trim on top of R1 best (great for 3/1 or 2/1 upright-but-nonstrict!)
    c_stop = copy.deepcopy(r1_ov)
    c_stop["p_over"] = dict(c_stop.get("p_over") or {}, pre_ank_deg=-2.5, pre_hip_deg=-1.5, stop_n=4)
    return [
        ("r2_stop_trim",    c_stop),
        ("r2_slow115_L84",  dict(ff_gain=1.0, kn_cfg=kn_s, g_mult={"t_min": 1.15, "t_max": 1.15, "t_ds": 1.12, "L": round(base_L*0.84, 3)}, p_over={"pre_ank_deg": -2.5, "pre_hip_deg": -1.5, "stop_n": 4})),
        ("r2_slow122_L78",  dict(ff_gain=1.0, kn_cfg=kn_s, g_mult={"t_min": 1.22, "t_max": 1.22, "t_ds": 1.18, "L": round(base_L*0.78, 3)}, p_over={"pre_ank_deg": -2.5, "pre_hip_deg": -1.5, "stop_n": 4})),
        ("r2_slow122_ff0",  dict(ff_gain=0.0, kn_cfg=kn_m, g_mult={"t_min": 1.22, "t_max": 1.22, "t_ds": 1.18, "L": round(base_L*0.80, 3)}, p_over={"pre_ank_deg": -2.5, "pre_hip_deg": -1.5, "stop_n": 4})),
        ("r2_slow_offp12",  dict(ff_gain=1.0, kn_cfg=kn_s, offset_m=round(base_off + 0.012, 4), g_mult={"t_min": 1.15, "t_max": 1.15, "L": round(base_L*0.84, 3)}, p_over={"pre_ank_deg": -2.5, "pre_hip_deg": -1.5, "stop_n": 4})),
        ("r2_slow_offm15",  dict(ff_gain=1.0, kn_cfg=kn_s, offset_m=round(base_off - 0.015, 4), g_mult={"t_min": 1.15, "t_max": 1.15, "L": round(base_L*0.84, 3)}, p_over={"lift": round((0.034+0.6*sole_m)*s_rat, 4), "pre_ank_deg": -2.5, "pre_hip_deg": -1.5, "stop_n": 4})),
        ("r2_wide_slow",    dict(ff_gain=1.0, kn_cfg=kn_m, g_mult={"t_min": 1.18, "t_max": 1.18, "t_ds": 1.15, "L": round(base_L*0.82, 3)}, p_mult={"hip_d": round(base_hd*1.06, 4)}, p_over={"step_gain": 0.72, "pre_ank_deg": -2.5, "pre_hip_deg": -1.5, "stop_n": 4})),
        ("r2_yaw0_slow",    dict(ff_gain=0.0, kn_cfg=kn_m, g_mult={"t_min": 1.16, "t_max": 1.16, "L": round(base_L*0.84, 3)}, p_mult={"hip_d": round(base_hd*1.04, 4)}, p_over={"pelvis_yaw_deg": 0, "torso_yaw_deg": 0, "lean_per_mps": 0.5, "pre_ank_deg": -2.5, "pre_hip_deg": -1.5, "stop_n": 4})),
    ]

# Phase 1: screen all 8 R2 candidates on seed0
t0 = time.time()
cand_map = {}
s0_tasks = []
for tgt, ok in pairs_r2:
    cands = make_r2_cands(tgt, ok)
    cand_map[(tgt, ok)] = {cid: ov for cid, ov in cands}
    for cid, ov in cands:
        s0_tasks.append(st8.build_walk_task(tgt, ok, True, f"{tgt}|{ok}|{cid}", runs=["seed0"], extra_override=ov))

print(f"R2 Phase 1: running {len(s0_tasks)} seed0 screens on 8 cores...", flush=True)
s0_rows = st8.run_walk_tasks(s0_tasks, procs=8)
print(f"R2 Phase 1 done in {time.time()-t0:.1f}s", flush=True)

by_pair = {}
for r in s0_rows:
    tgt, ok, cid = r["condition"].split("|")
    by_pair.setdefault((tgt, ok), []).append((cid, r))

v_tasks = []
for tgt, ok in pairs_r2:
    lst = by_pair[(tgt, ok)]
    lst.sort(key=lambda x: (int(x[1]["strict"]), int(not x[1]["fell"]), int(x[1]["knee"]["peak_w"] < 13.195), int(x[1]["knee"]["rms"] < 120.0), -x[1]["end_tilt_deg"]), reverse=True)
    # Pick top 2 that passed upright (or top 2 overall)
    for cid, _ in lst[:2]:
        v_tasks.append(st8.build_walk_task(tgt, ok, True, f"{tgt}|{ok}|{cid}", runs=["seed0","seed1","seed2"], extra_override=cand_map[(tgt, ok)][cid]))

t1 = time.time()
print(f"R2 Phase 2: verifying {len(v_tasks)} candidates x 3 seeds ({len(v_tasks)*3} runs)...", flush=True)
v_rows = st8.run_walk_tasks(v_tasks, procs=8)
print(f"R2 Phase 2 done in {time.time()-t1:.1f}s", flush=True)

v_by_cand = {}
for r in v_rows:
    v_by_cand.setdefault(r["condition"], []).append(r)

final_cfg = copy.deepcopy(r1_cfg)
final_rows = []

def eval_score(cr):
    up = sum(not r["fell"] for r in cr)
    st = sum(r["strict"] for r in cr)
    kw = max((r["knee"]["peak_w"] for r in cr if not r["fell"]), default=99.0)
    rms = max((r["knee"]["rms"] for r in cr if not r["fell"]), default=999.0)
    lim_ok = int(kw < 13.195 and rms < 120.0)
    tilt = sum(r["end_tilt_deg"] for r in cr) / len(cr)
    return (st, up, lim_ok, -kw, -tilt)

for ok in outfits:
    ok_up = 0; ok_st = 0; rem = []
    for tgt in st8.TARGETS_ORDER:
        best_cr = r1_by_pair[(tgt, ok)]
        best_sc = eval_score(best_cr)
        if (tgt, ok) in cand_map:
            for cid, ov in cand_map[(tgt, ok)].items():
                key = f"{tgt}|{ok}|{cid}"
                if key not in v_by_cand: continue
                cr = v_by_cand[key]
                sc = eval_score(cr)
                if sc > best_sc:
                    best_sc = sc
                    best_cr = cr
                    final_cfg[ok][tgt] = dict(cid=cid, override=ov)
        final_rows.extend(best_cr)
        up = sum(not r["fell"] for r in best_cr); st = sum(r["strict"] for r in best_cr)
        ok_up += up; ok_st += st
        if st < 3: rem.append(f"{tgt}({up}/{st})")
    up_rows = [r for r in final_rows if r["outfit"] == ok and not r["fell"]]
    kw_m = max((r["knee"]["peak_w"] for r in up_rows), default=0.0)
    rms_m = max((r["knee"]["rms"] for r in up_rows), default=0.0)
    sp_m = sum(r["sp"] for r in up_rows)/len(up_rows) if up_rows else 0.0
    print(f"  {ok:26s} | R2 best: up {ok_up:2d}/39 st {ok_st:2d}/39 | sp {sp_m:.4f} | kw {kw_m:5.2f} rms {rms_m:5.1f} | <3: {', '.join(rem)}", flush=True)

json.dump(final_cfg, open("/workspace/unit1_step8/results/walk_final_cfg.json", "w"), indent=2)
json.dump(final_rows, open("/workspace/unit1_step8/results/walk_r2_rows.json", "w"), indent=2)
print("Saved walk_final_cfg.json and walk_r2_rows.json", flush=True)
