import os, sys, json, copy, time
sys.dont_write_bytecode = True
sys.path.insert(0, "/workspace/unit1_step8")
import step8_lib as st8

wrows = json.load(open("/workspace/unit1_step8/results/verified_suite1_walk.json"))
wcfg = json.load(open("/workspace/unit1_step8/results/walk_final_cfg.json"))
step6_cfg = st8.load_step6_cfg()

def eval_sc(cr):
    up = sum(not r["fell"] for r in cr)
    st = sum(r["strict"] for r in cr)
    kw = max((r["knee"]["peak_w"] for r in cr if not r["fell"]), default=99.0)
    rms = max((r["knee"]["rms"] for r in cr if not r["fell"]), default=999.0)
    lim_ok = int(kw < 13.195 and rms < 120.0)
    tilt = sum(r["end_tilt_deg"] for r in cr) / len(cr)
    return (lim_ok, st, up, -kw, -tilt)

def merge_ov(base, delta):
    out = copy.deepcopy(base)
    for k, v in delta.items():
        if k in ("p_over", "g_over", "p_mult", "g_mult", "kn_cfg") and isinstance(v, dict):
            cur = dict(out.get(k) or {})
            cur.update(v)
            out[k] = cur
        else:
            out[k] = v
    return out

# 1. The 4 pairs already 3/3 upright (just 0.5-1.9 deg over strict!): fine stop-phase grid
up3_pairs = [
    ("FS-HD-M-female", "tier1"),
    ("FS-HD-S-female", "tier2"),
    ("FS-HD-M-female", "tier3"),
    ("FS-HD-M-female", "mix_heavy_top_flipflops"),
]

# 2. The other 4 remaining Tier 1 pairs (locking Tier 1 -> 39/39!)
t1_other = [
    ("FS-S-female",    "tier1"),
    ("FS-HD-S-female", "tier1"),
    ("FS-M-female",    "tier1"),
    ("FS-HD-L-female", "tier1"),
]

all_tasks = []
cand_lookup = {}

# Stop-phase fine sweep for the 4 already-3/3-upright pairs (16 cands x 3 seeds each)
stop_grid = [
    ("st_a-35_h-25_n4", {"pre_ank_deg": -3.5, "pre_hip_deg": -2.5, "stop_n": 4}),
    ("st_a-35_h-20_n5", {"pre_ank_deg": -3.5, "pre_hip_deg": -2.0, "stop_n": 5}),
    ("st_a-40_h-20_n4", {"pre_ank_deg": -4.0, "pre_hip_deg": -2.0, "stop_n": 4}),
    ("st_a-40_h-25_n5", {"pre_ank_deg": -4.0, "pre_hip_deg": -2.5, "stop_n": 5}),
    ("st_a-25_h-25_n5", {"pre_ank_deg": -2.5, "pre_hip_deg": -2.5, "stop_n": 5}),
    ("st_a-20_h-30_n4", {"pre_ank_deg": -2.0, "pre_hip_deg": -3.0, "stop_n": 4}),
    ("st_a-15_h-20_n5", {"pre_ank_deg": -1.5, "pre_hip_deg": -2.0, "stop_n": 5}),
    ("st_a-30_h-10_n5", {"pre_ank_deg": -3.0, "pre_hip_deg": -1.0, "stop_n": 5}),
    ("st_a-30_h+05_n4", {"pre_ank_deg": -3.0, "pre_hip_deg":  0.5, "stop_n": 4}),
    ("st_a-25_h+10_n4", {"pre_ank_deg": -2.5, "pre_hip_deg":  1.0, "stop_n": 4}),
    ("st_a-10_h+15_n5", {"pre_ank_deg": -1.0, "pre_hip_deg":  1.5, "stop_n": 5}),
    ("st_a+00_h-25_n5", {"pre_ank_deg":  0.0, "pre_hip_deg": -2.5, "stop_n": 5}),
    ("st_post5_a-30",   {"posture": [5, 1.4], "pre_ank_deg": -3.0, "pre_hip_deg": -2.0, "stop_n": 4}),
    ("st_post6_a-25",   {"posture": [6, 1.5], "pre_ank_deg": -2.5, "pre_hip_deg": -1.5, "stop_n": 4}),
    ("st_n6_a-30",      {"pre_ank_deg": -3.0, "pre_hip_deg": -2.0, "stop_n": 6}),
    ("st_lean02_a-30",  {"lean_per_mps": 0.2, "pre_ank_deg": -3.0, "pre_hip_deg": -2.0, "stop_n": 5}),
]

for tgt, ok in up3_pairs:
    base_ov = wcfg[ok][tgt]["override"]
    for cid, po in stop_grid:
        ov = merge_ov(base_ov, {"p_over": po})
        key = f"{tgt}|{ok}|{cid}"
        cand_lookup[key] = ov
        all_tasks.append(st8.build_walk_task(tgt, ok, True, key, runs=["seed0","seed1","seed2"], extra_override=ov))

# Focused 16-cand neighborhood around current best for the other 4 Tier 1 pairs
for tgt, ok in t1_other:
    base_ov = wcfg[ok][tgt]["override"]
    s6 = step6_cfg[tgt]
    cur_off = float(base_ov.get("offset_m", s6.get("offset_m", 0.0)))
    cur_L = float((base_ov.get("g_mult") or {}).get("L", (s6.get("g_mult") or {}).get("L", 1.0)))
    cur_hd = float((base_ov.get("p_mult") or {}).get("hip_d", (s6.get("p_mult") or {}).get("hip_d", 1.0)))
    cands = [
        ("n_o-04",   {"offset_m": round(cur_off - 0.004, 4)}),
        ("n_o+04",   {"offset_m": round(cur_off + 0.004, 4)}),
        ("n_o-09",   {"offset_m": round(cur_off - 0.009, 4)}),
        ("n_o+09",   {"offset_m": round(cur_off + 0.009, 4)}),
        ("n_L94",    {"g_mult": {"L": round(cur_L * 0.94, 3)}}),
        ("n_L104",   {"g_mult": {"L": round(cur_L * 1.04, 3)}}),
        ("n_hd97",   {"p_mult": {"hip_d": round(cur_hd * 0.97, 4)}}),
        ("n_hd103",  {"p_mult": {"hip_d": round(cur_hd * 1.03, 4)}}),
        ("n_boff90", {"g_mult": {"b_off": 0.90}}),
        ("n_boff95", {"g_mult": {"b_off": 0.95}}),
        ("n_sg68",   {"p_over": {"step_gain": 0.68}}),
        ("n_sg80",   {"p_over": {"step_gain": 0.80}}),
        ("n_t108",   {"g_mult": {"t_min": 1.08, "t_max": 1.08}}),
        ("n_t116",   {"g_mult": {"t_min": 1.16, "t_max": 1.16}}),
        ("n_ffkc",   {"ff_gain": 1.0, "ff_damp_gain": 1.0}),
        ("n_kn31",   {"p_over": {"knee_nom": 31, "pre_ank_deg": -3.0, "pre_hip_deg": -2.0, "stop_n": 4}}),
    ]
    for cid, d in cands:
        ov = merge_ov(base_ov, d)
        key = f"{tgt}|{ok}|{cid}"
        cand_lookup[key] = ov
        all_tasks.append(st8.build_walk_task(tgt, ok, True, key, runs=["seed0","seed1","seed2"], extra_override=ov))

t0 = time.time()
print(f"Running {len(all_tasks)} cands x 3 seeds ({len(all_tasks)*3} runs) on 8 cores...", flush=True)
rows = st8.run_walk_tasks(all_tasks, procs=8)
print(f"Done in {time.time()-t0:.1f}s", flush=True)

by_k = {}
for r in rows: by_k.setdefault(r["condition"], []).append(r)

for tgt, ok in up3_pairs + t1_other:
    cur_cr = [r for r in wrows if r["condition"] == f"{ok}_relearned" and r["target"] == tgt]
    best_cr = cur_cr
    best_sc = eval_sc(cur_cr)
    best_cid = wcfg[ok][tgt]["cid"]
    for key, ov in cand_lookup.items():
        if not key.startswith(f"{tgt}|{ok}|"): continue
        cr = by_k[key]
        sc = eval_sc(cr)
        if sc > best_sc:
            best_sc = sc; best_cr = cr; best_cid = key.split("|")[-1]
            wcfg[ok][tgt] = dict(cid=best_cid, override=ov)
    wrows = [r for r in wrows if not (r["condition"] == f"{ok}_relearned" and r["target"] == tgt)]
    for r in best_cr: wrows.append(dict(r, condition=f"{ok}_relearned"))
    up1 = sum(not r["fell"] for r in best_cr); st1 = sum(r["strict"] for r in best_cr)
    kw1 = max((r["knee"]["peak_w"] for r in best_cr if not r["fell"]), default=0.0)
    tilts = [r["end_tilt_deg"] for r in sorted(best_cr, key=lambda x: x["run"])]
    print(f"  {ok:24s} | {tgt:16s} | -> {up1}/{st1} | kw={kw1:5.2f} | tilts={tilts} | cid={best_cid}", flush=True)

json.dump(wcfg, open("/workspace/unit1_step8/results/walk_final_cfg.json", "w"), indent=2)
json.dump(wrows, open("/workspace/unit1_step8/results/verified_suite1_walk.json", "w"), indent=2)
for ok in st8.OUTFIT_ORDER[1:]:
    orows = [r for r in wrows if r["condition"] == f"{ok}_relearned"]
    print(f"  TOTAL {ok:24s}: {sum(not r['fell'] for r in orows)}/39 up, {sum(r['strict'] for r in orows)}/39 st", flush=True)
