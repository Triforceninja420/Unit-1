import os, sys, json, copy, time
sys.dont_write_bytecode = True
sys.path.insert(0, "/workspace/unit1_step8")
import step8_lib as st8

wrows = json.load(open("/workspace/unit1_step8/results/verified_suite1_walk.json"))
wcfg = json.load(open("/workspace/unit1_step8/results/walk_final_cfg.json"))
manifest = st8.load_manifest()
step6_cfg = st8.load_step6_cfg()
outfits = st8.OUTFIT_ORDER[1:]

# Find Group 1 pairs: currently upright >= 2 (i.e. 3/2, 3/1, 2/2, 2/1) and strict < 3
g1_pairs = []
cur_by_pair = {}
for ok in outfits:
    for tgt in st8.TARGETS_ORDER:
        cr = [r for r in wrows if r["condition"] == f"{ok}_relearned" and r["target"] == tgt]
        cur_by_pair[(tgt, ok)] = cr
        up = sum(not r["fell"] for r in cr)
        st = sum(r["strict"] for r in cr)
        if st < 3 and up >= 2:
            g1_pairs.append((tgt, ok, up, st))

print(f"Group 1: {len(g1_pairs)} close pairs (up >= 2, st < 3):", [(t, o, f"{u}/{s}") for t, o, u, s in g1_pairs], flush=True)

def eval_sc(cr):
    up = sum(not r["fell"] for r in cr)
    st = sum(r["strict"] for r in cr)
    kw = max((r["knee"]["peak_w"] for r in cr if not r["fell"]), default=99.0)
    rms = max((r["knee"]["rms"] for r in cr if not r["fell"]), default=999.0)
    ap = sum(r["ankle_pitch"]["rms"] for r in cr if not r["fell"]) / max(up, 1)
    lim_ok = int(kw < 13.195 and rms < 120.0 and ap < 145.0)
    tilt = sum(r["end_tilt_deg"] for r in cr) / len(cr)
    return (lim_ok, st, up, -kw, -tilt)

def make_g1_cands(tgt, ok, up, st):
    base_ov = copy.deepcopy(wcfg[ok][tgt]["override"])
    base_off = float(base_ov.get("offset_m", step6_cfg[tgt].get("offset_m", 0.0)))
    base_L = float((base_ov.get("g_mult") or {}).get("L", (step6_cfg[tgt].get("g_mult") or {}).get("L", 1.0)))
    base_hd = float((base_ov.get("p_mult") or {}).get("hip_d", (step6_cfg[tgt].get("p_mult") or {}).get("hip_d", 1.0)))
    base_po = dict(base_ov.get("p_over") or {})
    base_gm = dict(base_ov.get("g_mult") or {})
    base_pm = dict(base_ov.get("p_mult") or {})
    cands = []
    def add(cid, ov): cands.append((cid, ov))

    if up == 3:
        # Already 3/3 upright! Sweep stop-phase pre-load & posture & yaw0
        for cid, pa, ph, sn in [
            ("st_a-25_h-15_n4", -2.5, -1.5, 4),
            ("st_a-30_h-20_n4", -3.0, -2.0, 4),
            ("st_a-20_h-10_n5", -2.0, -1.0, 5),
            ("st_a-15_h+15_n4", -1.5,  1.5, 4),
            ("st_a-25_h+00_n4", -2.5,  0.0, 4),
            ("st_a-35_h-15_n5", -3.5, -1.5, 5),
            ("st_a-10_h-25_n4", -1.0, -2.5, 4),
            ("st_a+00_h-15_n4",  0.0, -1.5, 4),
        ]:
            ov = copy.deepcopy(base_ov)
            ov["p_over"] = dict(base_po, pre_ank_deg=pa, pre_hip_deg=ph, stop_n=sn)
            add(cid, ov)
        for cid, dy in [("st_yaw0", {"pelvis_yaw_deg": 0, "torso_yaw_deg": 0, "pre_ank_deg": -2.5, "pre_hip_deg": -1.5, "stop_n": 4}),
                        ("st_lean05", {"lean_per_mps": 0.5, "pre_ank_deg": -2.5, "pre_hip_deg": -1.5, "stop_n": 4}),
                        ("st_post4", {"posture": [4, 1.2], "pre_ank_deg": -2.5, "pre_hip_deg": -1.5, "stop_n": 4}),
                        ("st_off-8", None)]:
            ov = copy.deepcopy(base_ov)
            if dy is not None:
                ov["p_over"] = dict(base_po, **dy)
            else:
                ov["offset_m"] = round(base_off - 0.008, 4)
                ov["p_over"] = dict(base_po, pre_ank_deg=-2.5, pre_hip_deg=-1.5, stop_n=4)
            add(cid, ov)
    else:
        # 2/2 or 2/1: sweep local neighborhood around current best (offset_m, L, hip_d, step_gain, t_min/max, yaw0, stop-trim)
        for doff in [-0.012, -0.006, +0.006, +0.012]:
            ov = copy.deepcopy(base_ov)
            ov["offset_m"] = round(base_off + doff, 4)
            ov["p_over"] = dict(base_po, pre_ank_deg=-2.5, pre_hip_deg=-1.5, stop_n=4)
            add(f"off{doff:+.3f}", ov)
        for lfac in [0.92, 0.96, 1.05]:
            ov = copy.deepcopy(base_ov)
            ov["g_mult"] = dict(base_gm, L=round(base_L * lfac, 3))
            ov["p_over"] = dict(base_po, pre_ank_deg=-2.5, pre_hip_deg=-1.5, stop_n=4)
            add(f"L{lfac:.2f}", ov)
        for hd_f in [0.97, 1.03]:
            ov = copy.deepcopy(base_ov)
            ov["p_mult"] = dict(base_pm, hip_d=round(base_hd * hd_f, 4))
            ov["p_over"] = dict(base_po, pre_ank_deg=-2.5, pre_hip_deg=-1.5, stop_n=4)
            add(f"hd{hd_f:.2f}", ov)
        for cid, extra_p in [
            ("yaw0_sg70", {"pelvis_yaw_deg": 0, "torso_yaw_deg": 0, "step_gain": 0.70, "lean_per_mps": 0.5, "pre_ank_deg": -2.5, "pre_hip_deg": -1.5, "stop_n": 4}),
            ("yaw0_sg80", {"pelvis_yaw_deg": 0, "torso_yaw_deg": 0, "step_gain": 0.80, "lean_per_mps": 0.5, "pre_ank_deg": -2.5, "pre_hip_deg": -1.5, "stop_n": 4}),
            ("sg62_kn30", {"step_gain": 0.62, "knee_nom": 30, "pre_ank_deg": -2.5, "pre_hip_deg": -1.5, "stop_n": 4}),
        ]:
            ov = copy.deepcopy(base_ov)
            ov["p_over"] = dict(base_po, **extra_p)
            add(cid, ov)
    return cands

t0 = time.time()
all_tasks = []
cand_lookup = {}
for tgt, ok, up, st in g1_pairs:
    for cid, ov in make_g1_cands(tgt, ok, up, st):
        key = f"{tgt}|{ok}|{cid}"
        cand_lookup[key] = ov
        all_tasks.append(st8.build_walk_task(tgt, ok, True, key, runs=["seed0","seed1","seed2"], extra_override=ov))

print(f"Running {len(all_tasks)} candidates x 3 seeds ({len(all_tasks)*3} runs) on 8 cores...", flush=True)
rows = st8.run_walk_tasks(all_tasks, procs=8)
print(f"Group 1 done in {time.time()-t0:.1f}s", flush=True)

by_key = {}
for r in rows:
    by_key.setdefault(r["condition"], []).append(r)

locked = 0
for tgt, ok, up0, st0 in g1_pairs:
    best_cr = cur_by_pair[(tgt, ok)]
    best_sc = eval_sc(best_cr)
    best_cid = wcfg[ok][tgt]["cid"]
    for key, ov in cand_lookup.items():
        if not key.startswith(f"{tgt}|{ok}|"): continue
        cr = by_key[key]
        sc = eval_sc(cr)
        if sc > best_sc:
            best_sc = sc
            best_cr = cr
            best_cid = key.split("|")[-1]
            wcfg[ok][tgt] = dict(cid=best_cid, override=ov)
    # Replace rows in wrows
    wrows = [r for r in wrows if not (r["condition"] == f"{ok}_relearned" and r["target"] == tgt)]
    for r in best_cr:
        r2 = dict(r, condition=f"{ok}_relearned")
        wrows.append(r2)
    up1 = sum(not r["fell"] for r in best_cr)
    st1 = sum(r["strict"] for r in best_cr)
    kw1 = max((r["knee"]["peak_w"] for r in best_cr if not r["fell"]), default=0.0)
    if st1 == 3 and kw1 < 13.195: locked += 1
    print(f"  {tgt:16s} | {ok:24s} | {up0}/{st0} -> {up1}/{st1} | kw={kw1:5.2f} | cid={best_cid}", flush=True)

json.dump(wcfg, open("/workspace/unit1_step8/results/walk_final_cfg.json", "w"), indent=2)
json.dump(wrows, open("/workspace/unit1_step8/results/verified_suite1_walk.json", "w"), indent=2)
print(f"Group 1 summary: newly locked {locked}/{len(g1_pairs)} pairs to 3/3 strict!", flush=True)
for ok in outfits:
    orows = [r for r in wrows if r["condition"] == f"{ok}_relearned"]
    up = sum(not r["fell"] for r in orows); st = sum(r["strict"] for r in orows)
    print(f"  {ok:26s}: {up}/39 up, {st}/39 st", flush=True)
