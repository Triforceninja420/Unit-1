import os, sys, json, copy, time, random
sys.dont_write_bytecode = True
sys.path.insert(0, "/workspace/unit1_step8")
import step8_lib as st8

FEM_TARGETS = [t for t in st8.TARGETS_ORDER if "female" in t]
wrows = json.load(open("/workspace/unit1_step8/results/verified_suite1_walk.json"))
wcfg = json.load(open("/workspace/unit1_step8/results/walk_final_cfg.json"))
ms_rows = json.load(open("/workspace/unit1_step8/results/mini_skirt_walk.json"))
ms_cfg = json.load(open("/workspace/unit1_step8/results/mini_skirt_walk_cfg.json"))
wed_rows = json.load(open("/workspace/unit1_step8/results/wedding_dress_walk.json"))
wed_cfg = json.load(open("/workspace/unit1_step8/results/wedding_dress_walk_cfg.json"))
step6_cfg = st8.load_step6_cfg()
manifest = st8.load_manifest()

def eval_sc(cr):
    up = sum(not r["fell"] for r in cr); st = sum(r["strict"] for r in cr)
    kw = max((r["knee"]["peak_w"] for r in cr if not r["fell"]), default=99.0)
    rms = max((r["knee"]["rms"] for r in cr if not r["fell"]), default=999.0)
    lim_ok = int(kw < 13.195 and rms < 120.0)
    tilt = sum(r["end_tilt_deg"] for r in cr) / len(cr)
    return (lim_ok, st, up, -kw, -tilt)

def merge_ov(base, delta):
    out = copy.deepcopy(base)
    for k, v in delta.items():
        if k in ("p_over", "g_over", "p_mult", "g_mult", "kn_cfg") and isinstance(v, dict):
            cur = dict(out.get(k) or {}); cur.update(v); out[k] = cur
        else:
            out[k] = v
    return out

pairs = []
# 1. mini_skirt_heels remaining (1 pair: FS-HD-M-female)
for tgt in FEM_TARGETS:
    cr = sorted([r for r in ms_rows if r["condition"] == "mini_skirt_heels_relearned" and r["target"] == tgt], key=lambda x: x["run"])
    if sum(r["strict"] for r in cr) < 3:
        bad = [r["run"] for r in cr if not r["strict"]]; good = [r["run"] for r in cr if r["strict"]]
        pairs.append((tgt, "mini_skirt_heels", cr, bad + good, ms_cfg[tgt]["override"], "mini"))
# 2. wedding_dress_train remaining (5 pairs)
for tgt in FEM_TARGETS:
    cr = sorted([r for r in wed_rows if r["condition"] == "wedding_dress_train_relearned" and r["target"] == tgt], key=lambda x: x["run"])
    if sum(r["strict"] for r in cr) < 3:
        bad = [r["run"] for r in cr if not r["strict"]]; good = [r["run"] for r in cr if r["strict"]]
        pairs.append((tgt, "wedding_dress_train", cr, bad + good, wed_cfg[tgt]["override"], "wed"))
# 3. Tier 1, Tier 2, Mix A final 4 seeds!
for ok in ["tier1", "tier2", "mix_heavy_top_flipflops"]:
    for tgt in st8.TARGETS_ORDER:
        cr = sorted([r for r in wrows if r["condition"] == f"{ok}_relearned" and r["target"] == tgt], key=lambda x: x["run"])
        if sum(r["strict"] for r in cr) < 3:
            bad = [r["run"] for r in cr if not r["strict"]]; good = [r["run"] for r in cr if r["strict"]]
            pairs.append((tgt, ok, cr, bad + good, wcfg[ok][tgt]["override"], "unisex"))

print(f"Pass 1 locking {len(pairs)} pairs x 44 cands:", [(t, o) for t, o, *_ in pairs], flush=True)

cand_map = {}
s0_tasks = []
knobs = ["off", "L", "t", "hd", "boff", "sg", "stop", "lift", "kpm", "post", "lean"]
for tgt, ok, cr, s_ord, cur_ov, kind in pairs:
    rng = random.Random(hash((tgt, ok, 2026)) & 0xffffffff)
    s6 = step6_cfg[tgt]
    s_rat = manifest[tgt]["h_mm"] / 1830.0
    cur_off = float(cur_ov.get("offset_m", s6.get("offset_m", 0.0)))
    cur_L = float((cur_ov.get("g_mult") or {}).get("L", (s6.get("g_mult") or {}).get("L", 1.0)))
    cur_hd = float((cur_ov.get("p_mult") or {}).get("hip_d", (s6.get("p_mult") or {}).get("hip_d", 1.0)))
    cur_t = float((cur_ov.get("g_mult") or {}).get("t_min", 1.0))
    cur_boff = float((cur_ov.get("g_mult") or {}).get("b_off", (s6.get("g_mult") or {}).get("b_off", 1.0)))
    cur_sg = float((cur_ov.get("p_over") or {}).get("step_gain", (s6.get("p_over") or {}).get("step_gain", 0.75)))
    cur_sn = int((cur_ov.get("p_over") or {}).get("stop_n", 6))
    cur_pa = float((cur_ov.get("p_over") or {}).get("pre_ank_deg", -2.5))
    cur_ph = float((cur_ov.get("p_over") or {}).get("pre_hip_deg", -1.5))

    cands = []
    for i in range(44):
        if i < 28:
            # Micro-perturbation around cur_ov (including higher swing lift!)
            rad = 0.45 if i < 14 else 0.95
            kp = rng.sample(knobs, rng.choice([2, 3]))
            d = {}
            if "off" in kp: d["offset_m"] = round(cur_off + rng.uniform(-0.006*rad, 0.006*rad), 4)
            if "L" in kp: d.setdefault("g_mult", {})["L"] = round(cur_L * rng.uniform(1.0-0.035*rad, 1.0+0.035*rad), 4)
            if "t" in kp:
                nt = round(max(0.92, min(1.28, cur_t * rng.uniform(1.0-0.03*rad, 1.0+0.03*rad))), 3)
                d.setdefault("g_mult", {})["t_min"] = nt; d["g_mult"]["t_max"] = nt
            if "hd" in kp: d.setdefault("p_mult", {})["hip_d"] = round(cur_hd * rng.uniform(1.0-0.025*rad, 1.0+0.025*rad), 4)
            if "boff" in kp: d.setdefault("g_mult", {})["b_off"] = round(max(0.86, min(1.06, cur_boff + rng.uniform(-0.025*rad, 0.025*rad))), 4)
            if "sg" in kp: d.setdefault("p_over", {})["step_gain"] = round(max(0.55, min(0.95, cur_sg + rng.uniform(-0.05*rad, 0.05*rad))), 3)
            if "lift" in kp: d.setdefault("p_over", {})["lift"] = round(rng.uniform(0.042, 0.056) * s_rat, 4)
            if "stop" in kp:
                d.setdefault("p_over", {}).update({
                    "stop_n": rng.choice([max(3, cur_sn-1), cur_sn, min(8, cur_sn+1)]),
                    "pre_ank_deg": round(cur_pa + rng.uniform(-1.2*rad, 1.2*rad), 2),
                    "pre_hip_deg": round(cur_ph + rng.uniform(-1.2*rad, 1.2*rad), 2),
                })
            if "kpm" in kp: d.setdefault("p_over", {})["kp_mult"] = {"ankle_pitch": round(rng.uniform(0.90, 1.12), 3), "hip_pitch": round(rng.uniform(0.80, 1.02), 3), "knee": 1.0}
            if "post" in kp: d.setdefault("p_over", {})["posture"] = [round(rng.uniform(3.0, 5.5), 2), round(rng.uniform(0.9, 1.5), 2)]
            if "lean" in kp: d.setdefault("p_over", {})["lean_per_mps"] = round(rng.uniform(0.2, 2.0), 2)
            cands.append((f"p1m_{i}", merge_ov(cur_ov, d)))
        else:
            # High-lift + ffkc winning mini-skirt recipe applied directly around Step 6 base!
            s6_off = float(s6.get("offset_m", 0.0))
            s6_L = float((s6.get("g_mult") or {}).get("L", 1.0))
            s6_hd = float((s6.get("p_mult") or {}).get("hip_d", 1.0))
            nt = rng.choice([1.06, 1.10, 1.14, 1.18, 1.22])
            ov = {
                "ff_gain": 1.0, "ff_damp_gain": 1.0,
                "offset_m": round(s6_off + rng.uniform(-0.024, 0.018), 4),
                "g_mult": {"L": round(s6_L*rng.uniform(0.76, 0.96), 4), "t_min": nt, "t_max": nt, "t_ds": round(1.0+0.6*(nt-1.0), 3), "b_off": round(rng.uniform(0.88, 0.98), 3)},
                "p_mult": {"hip_d": round(s6_hd*rng.uniform(0.98, 1.08), 4)},
                "p_over": {"lift": round(rng.uniform(0.042, 0.056)*s_rat, 4), "step_gain": round(rng.uniform(0.62, 0.84), 3),
                           "stop_n": rng.choice([5,6,7]), "pre_ank_deg": rng.choice([-3.5,-2.5,-1.5]), "pre_hip_deg": rng.choice([-2.5,-1.5,0.0])},
            }
            if rng.random() < 0.4:
                ov["p_over"]["kp_mult"] = {"ankle_pitch": round(rng.uniform(0.90, 1.12), 3), "hip_pitch": round(rng.uniform(0.80, 1.02), 3), "knee": 1.0}
            cands.append((f"p1h_{i}", ov))
    cand_map[(tgt, ok)] = {cid: ov for cid, ov in cands}
    for cid, ov in cands:
        s0_tasks.append(st8.build_walk_task(tgt, ok, True, f"{tgt}|{ok}|{cid}", runs=[s_ord[0]], extra_override=ov))

t0 = time.time()
r0 = st8.run_walk_tasks(s0_tasks, procs=8)
by_k = {r["condition"]: [r] for r in r0}
s_ord_map = {(t, o): so for t, o, _, so, _, _ in pairs}
pass0 = []
for tgt, ok, cr, s_ord, _, _ in pairs:
    tr = [r for r in r0 if r["condition"].startswith(f"{tgt}|{ok}|")]
    st_r = [r for r in tr if r["strict"] and r["knee"]["peak_w"] < 13.195]
    if st_r:
        st_r.sort(key=lambda x: x["end_tilt_deg"])
        pass0.extend([r["condition"] for r in st_r[:14]])
    else:
        tr.sort(key=lambda x: (int(not x["fell"]), -x["end_tilt_deg"]), reverse=True)
        pass0.extend([r["condition"] for r in tr[:4]])
print(f"  Stage 1: {len(r0)} runs -> {len(pass0)} advance ({time.time()-t0:.1f}s)", flush=True)

r1 = st8.run_walk_tasks([st8.build_walk_task(k.split("|")[0], k.split("|")[1], True, k, runs=[s_ord_map[(k.split("|")[0], k.split("|")[1])][1]], extra_override=cand_map[(k.split("|")[0], k.split("|")[1])][k.split("|")[2]]) for k in pass0], procs=8) if pass0 else []
for r in r1: by_k[r["condition"]].append(r)

pass1 = []
for tgt, ok, *_ in pairs:
    tk = [k for k in pass0 if k.startswith(f"{tgt}|{ok}|")]
    st2 = [k for k in tk if sum(x["strict"] for x in by_k[k]) == 2 and all(x["knee"]["peak_w"] < 13.195 for x in by_k[k])]
    if st2: pass1.extend(st2[:10])
    else:
        tk.sort(key=lambda k: eval_sc(by_k[k]), reverse=True)
        pass1.extend(tk[:2])
print(f"  Stage 2: {len(r1)} runs -> {len(pass1)} advance ({time.time()-t0:.1f}s)", flush=True)

r2 = st8.run_walk_tasks([st8.build_walk_task(k.split("|")[0], k.split("|")[1], True, k, runs=[s_ord_map[(k.split("|")[0], k.split("|")[1])][2]], extra_override=cand_map[(k.split("|")[0], k.split("|")[1])][k.split("|")[2]]) for k in pass1], procs=8) if pass1 else []
for r in r2: by_k[r["condition"]].append(r)

for tgt, ok, cur_cr, s_ord, _, kind in pairs:
    best_cr = cur_cr; best_sc = eval_sc(cur_cr)
    best_cid = (wcfg[ok][tgt]["cid"] if kind == "unisex" else (ms_cfg[tgt]["cid"] if kind == "mini" else wed_cfg[tgt]["cid"]))
    for k in pass1:
        if not k.startswith(f"{tgt}|{ok}|"): continue
        cr3 = by_k[k]
        if len(cr3) < 3: continue
        sc = eval_sc(cr3)
        if sc > best_sc:
            best_sc = sc; best_cr = cr3; best_cid = k.split("|")[2]
            if kind == "unisex": wcfg[ok][tgt] = dict(cid=best_cid, override=cand_map[(tgt, ok)][best_cid])
            elif kind == "mini": ms_cfg[tgt] = dict(cid=best_cid, override=cand_map[(tgt, ok)][best_cid])
            else: wed_cfg[tgt] = dict(cid=best_cid, override=cand_map[(tgt, ok)][best_cid])
    if kind == "unisex":
        wrows = [r for r in wrows if not (r["condition"] == f"{ok}_relearned" and r["target"] == tgt)]
        for r in best_cr: wrows.append(dict(r, condition=f"{ok}_relearned"))
    elif kind == "mini":
        ms_rows = [r for r in ms_rows if not (r["condition"] == "mini_skirt_heels_relearned" and r["target"] == tgt)]
        for r in best_cr: ms_rows.append(dict(r, condition="mini_skirt_heels_relearned"))
    else:
        wed_rows = [r for r in wed_rows if not (r["condition"] == "wedding_dress_train_relearned" and r["target"] == tgt)]
        for r in best_cr: wed_rows.append(dict(r, condition="wedding_dress_train_relearned"))
    up1 = sum(not r["fell"] for r in best_cr); st1 = sum(r["strict"] for r in best_cr)
    kw1 = max((r["knee"]["peak_w"] for r in best_cr if not r["fell"]), default=0.0)
    print(f"  {ok:24s} | {tgt:16s} | -> {up1}/{st1} | kw={kw1:5.2f} | tilts={[r['end_tilt_deg'] for r in sorted(best_cr, key=lambda x: x['run'])]} | cid={best_cid}", flush=True)

json.dump(wcfg, open("/workspace/unit1_step8/results/walk_final_cfg.json", "w"), indent=2)
json.dump(wrows, open("/workspace/unit1_step8/results/verified_suite1_walk.json", "w"), indent=2)
json.dump(ms_cfg, open("/workspace/unit1_step8/results/mini_skirt_walk_cfg.json", "w"), indent=2)
json.dump(ms_rows, open("/workspace/unit1_step8/results/mini_skirt_walk.json", "w"), indent=2)
json.dump(wed_cfg, open("/workspace/unit1_step8/results/wedding_dress_walk_cfg.json", "w"), indent=2)
json.dump(wed_rows, open("/workspace/unit1_step8/results/wedding_dress_walk.json", "w"), indent=2)
print(f"\n=== TOTALS ({time.time()-t0:.1f}s) ===", flush=True)
for ok in st8.OUTFIT_ORDER[1:]:
    orows = [r for r in wrows if r["condition"] == f"{ok}_relearned"]
    print(f"  {ok:26s}: {sum(not r['fell'] for r in orows)}/39 up, {sum(r['strict'] for r in orows)}/39 st", flush=True)
msr = [r for r in ms_rows if r["condition"] == "mini_skirt_heels_relearned"]
wedr = [r for r in wed_rows if r["condition"] == "wedding_dress_train_relearned"]
print(f"  {'mini_skirt_heels (6 fem)':26s}: {sum(not r['fell'] for r in msr)}/18 up, {sum(r['strict'] for r in msr)}/18 st", flush=True)
print(f"  {'wedding_dress_train (6f)':26s}: {sum(not r['fell'] for r in wedr)}/18 up, {sum(r['strict'] for r in wedr)}/18 st", flush=True)
