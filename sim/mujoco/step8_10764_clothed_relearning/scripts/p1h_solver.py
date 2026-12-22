import os, sys, json, copy, time, random
sys.dont_write_bytecode = True
sys.path.insert(0, "/workspace/unit1_step8")
import step8_lib as st8

FEM_TARGETS = [t for t in st8.TARGETS_ORDER if "female" in t]
wrows = json.load(open("/workspace/unit1_step8/results/verified_suite1_walk.json"))
wcfg = json.load(open("/workspace/unit1_step8/results/walk_final_cfg.json"))
wed_rows = json.load(open("/workspace/unit1_step8/results/wedding_dress_walk.json"))
wed_cfg = json.load(open("/workspace/unit1_step8/results/wedding_dress_walk_cfg.json"))
step6_cfg = st8.load_step6_cfg()
manifest = st8.load_manifest()

mode = sys.argv[1] if len(sys.argv) > 1 else "waveA"   # waveA = tier1,mixA,wed,tier3 | waveB = mixB,rem
nc = int(sys.argv[2]) if len(sys.argv) > 2 else 36
rid = int(sys.argv[3]) if len(sys.argv) > 3 else 1

def eval_sc(cr):
    up = sum(not r["fell"] for r in cr); st = sum(r["strict"] for r in cr)
    kw = max((r["knee"]["peak_w"] for r in cr if not r["fell"]), default=99.0)
    rms = max((r["knee"]["rms"] for r in cr if not r["fell"]), default=999.0)
    lim_ok = int(kw < 13.195 and rms < 120.0)
    tilt = sum(r["end_tilt_deg"] for r in cr) / len(cr)
    return (lim_ok, st, up, -kw, -tilt)

pairs = []
if mode == "waveA":
    check_unisex = ["tier1", "mix_heavy_top_flipflops", "tier3"]
    include_wed = True
elif mode == "waveB":
    check_unisex = ["tier1", "mix_heavy_top_flipflops", "tier3", "mix_light_top_boots"]
    include_wed = True
else:
    check_unisex = mode.split(",")
    include_wed = ("wedding_dress_train" in check_unisex)

for ok in check_unisex:
    if ok == "wedding_dress_train": continue
    for tgt in st8.TARGETS_ORDER:
        cr = sorted([r for r in wrows if r["condition"] == f"{ok}_relearned" and r["target"] == tgt], key=lambda x: x["run"])
        if sum(r["strict"] for r in cr) < 3:
            bad = [r["run"] for r in cr if not r["strict"]]; good = [r["run"] for r in cr if r["strict"]]
            pairs.append((tgt, ok, cr, bad + good, "unisex"))
if include_wed:
    for tgt in FEM_TARGETS:
        cr = sorted([r for r in wed_rows if r["condition"] == "wedding_dress_train_relearned" and r["target"] == tgt], key=lambda x: x["run"])
        if sum(r["strict"] for r in cr) < 3:
            bad = [r["run"] for r in cr if not r["strict"]]; good = [r["run"] for r in cr if r["strict"]]
            pairs.append((tgt, "wedding_dress_train", cr, bad + good, "wed"))

print(f"p1h_solver ({mode}, R{rid}, {nc} cands): {len(pairs)} pairs", flush=True)

cand_map = {}
s0_tasks = []
for tgt, ok, cr, s_ord, kind in pairs:
    rng = random.Random(hash((tgt, ok, rid, "p1h")) & 0xffffffff)
    s6 = step6_cfg[tgt]
    s_rat = manifest[tgt]["h_mm"] / 1830.0
    s6_off = float(s6.get("offset_m", 0.0))
    s6_L = float((s6.get("g_mult") or {}).get("L", 1.0))
    s6_hd = float((s6.get("p_mult") or {}).get("hip_d", 1.0))
    cands = []
    for i in range(nc):
        nt = rng.choice([1.04, 1.08, 1.12, 1.16, 1.20, 1.24])
        ov = {
            "ff_gain": 1.0,
            "ff_damp_gain": rng.choice([1.0, 1.0, 0.5]),
            "offset_m": round(s6_off + rng.uniform(-0.026, 0.020), 4),
            "g_mult": {
                "L": round(s6_L * rng.uniform(0.74, 0.98), 4),
                "t_min": nt, "t_max": nt,
                "t_ds": round(1.0 + 0.6*(nt - 1.0), 3),
                "b_off": round(rng.uniform(0.87, 0.99), 3),
            },
            "p_mult": {"hip_d": round(s6_hd * rng.uniform(0.97, 1.09), 4)},
            "p_over": {
                "lift": round(rng.uniform(0.042, 0.058) * s_rat, 4),
                "step_gain": round(rng.uniform(0.60, 0.86), 3),
                "stop_n": rng.choice([5, 6, 7]),
                "pre_ank_deg": rng.choice([-3.5, -2.5, -1.5]),
                "pre_hip_deg": rng.choice([-2.5, -1.5, 0.0]),
            },
        }
        if rng.random() < 0.45:
            ov["p_over"]["kp_mult"] = {
                "ankle_pitch": round(rng.uniform(0.88, 1.14), 3),
                "hip_pitch": round(rng.uniform(0.78, 1.02), 3),
                "knee": 1.0,
            }
        if rng.random() < 0.30:
            ov["p_over"]["pelvis_yaw_deg"] = 0; ov["p_over"]["torso_yaw_deg"] = 0
            ov["p_over"]["lean_per_mps"] = rng.choice([0.4, 0.8, 1.4])
        if rng.random() < 0.25:
            ov["extra_tokens"] = rng.choice(["+kpg_hip_yaw=2.2", "+kpg_hip_roll=1.25", "+kpg_ankle_roll=1.25"])
        cands.append((f"h{rid}_{i}", ov))
    cand_map[(tgt, ok)] = {cid: ov for cid, ov in cands}
    for cid, ov in cands:
        s0_tasks.append(st8.build_walk_task(tgt, ok, True, f"{tgt}|{ok}|{cid}", runs=[s_ord[0]], extra_override=ov))

t0 = time.time()
r0 = st8.run_walk_tasks(s0_tasks, procs=8)
by_k = {r["condition"]: [r] for r in r0}
s_ord_map = {(t, o): so for t, o, _, so, _ in pairs}
pass0 = []
for tgt, ok, cr, s_ord, _ in pairs:
    tr = [r for r in r0 if r["condition"].startswith(f"{tgt}|{ok}|")]
    st_r = [r for r in tr if r["strict"] and r["knee"]["peak_w"] < 13.195]
    if st_r:
        st_r.sort(key=lambda x: x["end_tilt_deg"])
        pass0.extend([r["condition"] for r in st_r[:12]])
    else:
        tr.sort(key=lambda x: (int(not x["fell"]), -x["end_tilt_deg"]), reverse=True)
        pass0.extend([r["condition"] for r in tr[:3]])
print(f"  Stage 1: {len(r0)} runs -> {len(pass0)} advance ({time.time()-t0:.1f}s)", flush=True)

r1 = st8.run_walk_tasks([st8.build_walk_task(k.split("|")[0], k.split("|")[1], True, k, runs=[s_ord_map[(k.split("|")[0], k.split("|")[1])][1]], extra_override=cand_map[(k.split("|")[0], k.split("|")[1])][k.split("|")[2]]) for k in pass0], procs=8) if pass0 else []
for r in r1: by_k[r["condition"]].append(r)

pass1 = []
for tgt, ok, *_ in pairs:
    tk = [k for k in pass0 if k.startswith(f"{tgt}|{ok}|")]
    st2 = [k for k in tk if sum(x["strict"] for x in by_k[k]) == 2 and all(x["knee"]["peak_w"] < 13.195 for x in by_k[k])]
    if st2: pass1.extend(st2[:8])
    else:
        tk.sort(key=lambda k: eval_sc(by_k[k]), reverse=True)
        pass1.extend(tk[:2])
print(f"  Stage 2: {len(r1)} runs -> {len(pass1)} advance ({time.time()-t0:.1f}s)", flush=True)

r2 = st8.run_walk_tasks([st8.build_walk_task(k.split("|")[0], k.split("|")[1], True, k, runs=[s_ord_map[(k.split("|")[0], k.split("|")[1])][2]], extra_override=cand_map[(k.split("|")[0], k.split("|")[1])][k.split("|")[2]]) for k in pass1], procs=8) if pass1 else []
for r in r2: by_k[r["condition"]].append(r)

locked = 0
for tgt, ok, cur_cr, s_ord, kind in pairs:
    best_cr = cur_cr; best_sc = eval_sc(cur_cr)
    best_cid = (wcfg[ok][tgt]["cid"] if kind == "unisex" else wed_cfg[tgt]["cid"])
    for k in pass1:
        if not k.startswith(f"{tgt}|{ok}|"): continue
        cr3 = by_k[k]
        if len(cr3) < 3: continue
        sc = eval_sc(cr3)
        if sc > best_sc:
            best_sc = sc; best_cr = cr3; best_cid = k.split("|")[2]
            if kind == "unisex": wcfg[ok][tgt] = dict(cid=best_cid, override=cand_map[(tgt, ok)][best_cid])
            else: wed_cfg[tgt] = dict(cid=best_cid, override=cand_map[(tgt, ok)][best_cid])
    if kind == "unisex":
        wrows = [r for r in wrows if not (r["condition"] == f"{ok}_relearned" and r["target"] == tgt)]
        for r in best_cr: wrows.append(dict(r, condition=f"{ok}_relearned"))
    else:
        wed_rows = [r for r in wed_rows if not (r["condition"] == "wedding_dress_train_relearned" and r["target"] == tgt)]
        for r in best_cr: wed_rows.append(dict(r, condition="wedding_dress_train_relearned"))
    up1 = sum(not r["fell"] for r in best_cr); st1 = sum(r["strict"] for r in best_cr)
    kw1 = max((r["knee"]["peak_w"] for r in best_cr if not r["fell"]), default=0.0)
    if st1 == 3 and kw1 < 13.195: locked += 1
    print(f"  {ok:24s} | {tgt:16s} | -> {up1}/{st1} | kw={kw1:5.2f} | tilts={[r['end_tilt_deg'] for r in sorted(best_cr, key=lambda x: x['run'])]} | cid={best_cid}", flush=True)

json.dump(wcfg, open("/workspace/unit1_step8/results/walk_final_cfg.json", "w"), indent=2)
json.dump(wrows, open("/workspace/unit1_step8/results/verified_suite1_walk.json", "w"), indent=2)
json.dump(wed_cfg, open("/workspace/unit1_step8/results/wedding_dress_walk_cfg.json", "w"), indent=2)
json.dump(wed_rows, open("/workspace/unit1_step8/results/wedding_dress_walk.json", "w"), indent=2)
print(f"\nLOCKED {locked}/{len(pairs)} pairs in {time.time()-t0:.1f}s!", flush=True)
for ok in st8.OUTFIT_ORDER[1:]:
    orows = [r for r in wrows if r["condition"] == f"{ok}_relearned"]
    print(f"  {ok:26s}: {sum(not r['fell'] for r in orows)}/39 up, {sum(r['strict'] for r in orows)}/39 st", flush=True)
wedr = [r for r in wed_rows if r["condition"] == "wedding_dress_train_relearned"]
print(f"  {'wedding_dress_train (6f)':26s}: {sum(not r['fell'] for r in wedr)}/18 up, {sum(r['strict'] for r in wedr)}/18 st", flush=True)
