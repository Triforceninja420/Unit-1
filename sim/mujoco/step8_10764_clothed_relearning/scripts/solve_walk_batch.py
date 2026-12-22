import os, sys, json, copy, time
sys.dont_write_bytecode = True
sys.path.insert(0, "/workspace/unit1_step8")
import step8_lib as st8

wrows = json.load(open("/workspace/unit1_step8/results/verified_suite1_walk.json"))
wcfg = json.load(open("/workspace/unit1_step8/results/walk_final_cfg.json"))
manifest = st8.load_manifest()
step6_cfg = st8.load_step6_cfg()

target_outfits = sys.argv[1].split(",") if len(sys.argv) > 1 else ["tier1", "tier2"]

def eval_sc(cr):
    up = sum(not r["fell"] for r in cr)
    st = sum(r["strict"] for r in cr)
    kw = max((r["knee"]["peak_w"] for r in cr if not r["fell"]), default=99.0)
    rms = max((r["knee"]["rms"] for r in cr if not r["fell"]), default=999.0)
    ap = sum(r["ankle_pitch"]["rms"] for r in cr if not r["fell"]) / max(up, 1)
    lim_ok = int(kw < 13.195 and rms < 120.0 and ap < 145.0)
    tilt = sum(r["end_tilt_deg"] for r in cr) / len(cr)
    return (lim_ok, st, up, -kw, -tilt)

def is_locked(cr):
    sc = eval_sc(cr)
    return sc[0] == 1 and sc[1] == 3

def make_rich_cands(tgt, ok, base_ov):
    sole_m = st8.OUTFITS[ok]["sole_mm"] / 1000.0
    s_rat = manifest[tgt]["h_mm"] / 1830.0
    s6 = step6_cfg[tgt]
    base_off = float(base_ov.get("offset_m", s6.get("offset_m", 0.0)))
    base_L = float((base_ov.get("g_mult") or {}).get("L", (s6.get("g_mult") or {}).get("L", 1.0)))
    base_hd = float((base_ov.get("p_mult") or {}).get("hip_d", (s6.get("p_mult") or {}).get("hip_d", 1.0)))
    kn_soft = {"kpg": 0.85, "kvg": 0.90, "peak": 290, "w_knee_cut": 9.0, "w_damp": 30}
    kn_med  = {"kpg": 0.95, "kvg": 0.95, "peak": 330, "w_knee_cut": 10.5, "w_damp": 35}

    cands = []
    def add(cid, ov): cands.append((cid, ov))

    # 1. Yaw0 + lean0.5 + soft/med knee + step_gain + offset_m combos (the Step 6 female-lock recipe!)
    for cid, sg, doff, Lf, hd_f, tok, kpm in [
        ("y0_sg72_o0",      0.72,  0.000, 0.94, 1.00, None, None),
        ("y0_sg72_o-10",    0.72, -0.010, 0.92, 1.00, None, None),
        ("y0_sg72_o+10",    0.72, +0.010, 0.92, 1.00, None, None),
        ("y0_sg65_L86",     0.65, -0.005, 0.86, 1.03, None, None),
        ("y0_sg78_hd96",    0.78,  0.000, 0.90, 0.96, None, None),
        ("y0_hy22_L90",     0.75,  0.000, 0.90, 1.00, "+kpg_hip_yaw=2.2", None),
        ("y0_hy22_o-10",    0.72, -0.010, 0.88, 1.03, "+kpg_hip_yaw=2.2", None),
        ("y0_hy22_o+10",    0.72, +0.010, 0.88, 1.03, "+kpg_hip_yaw=2.2", None),
        ("y0_hp78_ap105",   0.75,  0.000, 0.90, 1.00, None, {"ankle_pitch": 1.05, "hip_pitch": 0.78, "knee": 1.0}),
        ("y0_hp85_ap90",    0.75, -0.008, 0.88, 1.03, None, {"ankle_pitch": 0.90, "hip_pitch": 0.85, "knee": 1.0}),
        ("y0_hp95_ap110",   0.70,  0.000, 0.86, 1.03, None, {"ankle_pitch": 1.10, "hip_pitch": 0.95, "knee": 1.0}),
        ("y0_boff94_L88",   0.72, -0.008, 0.88, 1.03, None, None),
    ]:
        gm = {"L": round(base_L * Lf, 3)}
        if "boff94" in cid: gm["b_off"] = 0.94
        po = {"pelvis_yaw_deg": 0, "torso_yaw_deg": 0, "lean_per_mps": 0.5, "step_gain": sg,
              "pre_ank_deg": -2.5, "pre_hip_deg": -1.5, "stop_n": 4}
        if kpm: po["kp_mult"] = kpm
        ov = dict(ff_gain=0.0, kn_cfg=kn_soft, offset_m=round(base_off + doff, 4),
                  g_mult=gm, p_mult={"hip_d": round(base_hd * hd_f, 4)}, p_over=po)
        if tok: ov["extra_tokens"] = tok
        add(cid, ov)

    # 2. Slower cadence + yaw0 + ff1 + boot/sole clearance combos
    for cid, tf, Lf, doff, sg, ff, kn in [
        ("sl110_y0_o0",     1.10, 0.88,  0.000, 0.72, 0.0, kn_soft),
        ("sl115_y0_o-12",   1.15, 0.84, -0.012, 0.70, 0.0, kn_med),
        ("sl118_y0_ff1",    1.18, 0.82, -0.010, 0.68, 1.0, kn_med),
        ("sl112_y0_o+12",   1.12, 0.86, +0.012, 0.72, 1.0, kn_soft),
        ("sl122_y0_L78",    1.22, 0.78, -0.015, 0.65, 0.0, kn_med),
        ("sl115_hy22_L84",  1.15, 0.84,  0.000, 0.72, 1.0, kn_med),
        ("sl110_kn30_l15",  1.10, 0.86, -0.008, 0.70, 0.0, kn_soft),
        ("sl115_boff93",    1.15, 0.84, -0.010, 0.72, 1.0, kn_soft),
    ]:
        gm = {"t_min": tf, "t_max": tf, "t_ds": round(1.0 + 0.7*(tf-1.0), 3), "L": round(base_L * Lf, 3)}
        if "boff93" in cid: gm["b_off"] = 0.93
        po = {"pelvis_yaw_deg": 0, "torso_yaw_deg": 0, "lean_per_mps": 0.5, "step_gain": sg,
              "lift": round((0.034 + 0.5*sole_m)*s_rat, 4),
              "pre_ank_deg": -2.5, "pre_hip_deg": -1.5, "stop_n": 4}
        if "kn30" in cid: po["knee_nom"] = 30; po["lean_per_mps"] = 1.5
        ov = dict(ff_gain=ff, kn_cfg=kn, offset_m=round(base_off + doff, 4),
                  g_mult=gm, p_mult={"hip_d": round(base_hd * 1.03, 4)}, p_over=po)
        if "hy22" in cid: ov["extra_tokens"] = "+kpg_hip_yaw=2.2"
        add(cid, ov)

    return cands

# Identify remaining < 3/3 strict pairs in target_outfits
pairs = []
cur_by_pair = {}
for ok in target_outfits:
    for tgt in st8.TARGETS_ORDER:
        cr = [r for r in wrows if r["condition"] == f"{ok}_relearned" and r["target"] == tgt]
        cur_by_pair[(tgt, ok)] = cr
        if not is_locked(cr):
            pairs.append((tgt, ok))

print(f"Batch ({','.join(target_outfits)}): {len(pairs)} pairs to lock", flush=True)

# Stage 1: Screen all 20 candidates on seed0 for all pairs in this batch
t0 = time.time()
cand_map = {}
s0_tasks = []
for tgt, ok in pairs:
    cands = make_rich_cands(tgt, ok, wcfg[ok][tgt]["override"])
    cand_map[(tgt, ok)] = {cid: ov for cid, ov in cands}
    for cid, ov in cands:
        s0_tasks.append(st8.build_walk_task(tgt, ok, True, f"{tgt}|{ok}|{cid}", runs=["seed0"], extra_override=ov))

print(f"Stage 1: {len(s0_tasks)} seed0 screens on 8 cores...", flush=True)
s0_rows = st8.run_walk_tasks(s0_tasks, procs=8)
print(f"Stage 1 done in {time.time()-t0:.1f}s", flush=True)

by_pair = {}
for r in s0_rows:
    tgt, ok, cid = r["condition"].split("|")
    by_pair.setdefault((tgt, ok), []).append((cid, r))

# Stage 2: Verify top 5 seed0-passing candidates on all 3 seeds!
v_tasks = []
for tgt, ok in pairs:
    lst = by_pair[(tgt, ok)]
    lst.sort(key=lambda x: (int(x[1]["strict"]), int(not x[1]["fell"]), int(x[1]["knee"]["peak_w"]<13.195), -x[1]["end_tilt_deg"]), reverse=True)
    picks = [cid for cid, r in lst[:5]]
    for cid in picks:
        v_tasks.append(st8.build_walk_task(tgt, ok, True, f"{tgt}|{ok}|{cid}", runs=["seed0","seed1","seed2"], extra_override=cand_map[(tgt, ok)][cid]))

t1 = time.time()
print(f"Stage 2: {len(v_tasks)} candidates x 3 seeds ({len(v_tasks)*3} runs) on 8 cores...", flush=True)
v_rows = st8.run_walk_tasks(v_tasks, procs=8)
print(f"Stage 2 done in {time.time()-t1:.1f}s", flush=True)

v_by_k = {}
for r in v_rows:
    v_by_k.setdefault(r["condition"], []).append(r)

newly_locked = 0
for tgt, ok in pairs:
    best_cr = cur_by_pair[(tgt, ok)]
    best_sc = eval_sc(best_cr)
    best_cid = wcfg[ok][tgt]["cid"]
    for cid, ov in cand_map[(tgt, ok)].items():
        key = f"{tgt}|{ok}|{cid}"
        if key not in v_by_k: continue
        cr = v_by_k[key]
        sc = eval_sc(cr)
        if sc > best_sc:
            best_sc = sc
            best_cr = cr
            best_cid = cid
            wcfg[ok][tgt] = dict(cid=cid, override=ov)
    wrows = [r for r in wrows if not (r["condition"] == f"{ok}_relearned" and r["target"] == tgt)]
    for r in best_cr:
        wrows.append(dict(r, condition=f"{ok}_relearned"))
    up1 = sum(not r["fell"] for r in best_cr); st1 = sum(r["strict"] for r in best_cr)
    kw1 = max((r["knee"]["peak_w"] for r in best_cr if not r["fell"]), default=0.0)
    if is_locked(best_cr): newly_locked += 1
    print(f"  {ok:24s} | {tgt:16s} | -> {up1}/{st1} | kw={kw1:5.2f} | cid={best_cid}", flush=True)

json.dump(wcfg, open("/workspace/unit1_step8/results/walk_final_cfg.json", "w"), indent=2)
json.dump(wrows, open("/workspace/unit1_step8/results/verified_suite1_walk.json", "w"), indent=2)
print(f"Batch ({','.join(target_outfits)}) newly locked: {newly_locked}/{len(pairs)}", flush=True)
for ok in target_outfits:
    orows = [r for r in wrows if r["condition"] == f"{ok}_relearned"]
    up = sum(not r["fell"] for r in orows); st = sum(r["strict"] for r in orows)
    print(f"  {ok:26s}: {up}/39 up, {st}/39 st", flush=True)
