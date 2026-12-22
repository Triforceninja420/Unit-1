import os, sys, json, copy, time, random
sys.dont_write_bytecode = True
sys.path.insert(0, "/workspace/unit1_step8")
import step8_lib as st8

wrows = json.load(open("/workspace/unit1_step8/results/verified_suite1_walk.json"))
wcfg = json.load(open("/workspace/unit1_step8/results/walk_final_cfg.json"))
manifest = st8.load_manifest()
step6_cfg = st8.load_step6_cfg()

mode = sys.argv[1] if len(sys.argv) > 1 else "3of2"   # "3of2", "2of2", "rest", or outfit list
round_id = int(sys.argv[2]) if len(sys.argv) > 2 else 1
n_cands = int(sys.argv[3]) if len(sys.argv) > 3 else 48

def eval_sc(cr):
    up = sum(not r["fell"] for r in cr)
    st = sum(r["strict"] for r in cr)
    kw = max((r["knee"]["peak_w"] for r in cr if not r["fell"]), default=99.0)
    rms = max((r["knee"]["rms"] for r in cr if not r["fell"]), default=999.0)
    lim_ok = int(kw < 13.195 and rms < 120.0)
    tilt = sum(r["end_tilt_deg"] for r in cr) / len(cr)
    return (lim_ok, st, up, -kw, -tilt)

def is_locked(cr):
    sc = eval_sc(cr)
    return sc[0] == 1 and sc[1] == 3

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

def make_micro_cands(tgt, ok, cur_ov, up_cur, st_cur, rid, nc):
    rng = random.Random(hash((tgt, ok, rid, "micro")) & 0xffffffff)
    s6 = step6_cfg[tgt]
    sole_m = st8.OUTFITS[ok]["sole_mm"] / 1000.0
    s_rat = manifest[tgt]["h_mm"] / 1830.0
    cur_off = float(cur_ov.get("offset_m", s6.get("offset_m", 0.0)))
    cur_L = float((cur_ov.get("g_mult") or {}).get("L", (s6.get("g_mult") or {}).get("L", 1.0)))
    cur_hd = float((cur_ov.get("p_mult") or {}).get("hip_d", (s6.get("p_mult") or {}).get("hip_d", 1.0)))
    cur_t = float((cur_ov.get("g_mult") or {}).get("t_min", 1.0))
    cur_boff = float((cur_ov.get("g_mult") or {}).get("b_off", (s6.get("g_mult") or {}).get("b_off", 1.0)))
    cur_sg = float((cur_ov.get("p_over") or {}).get("step_gain", (s6.get("p_over") or {}).get("step_gain", 0.75)))
    cur_sn = int((cur_ov.get("p_over") or {}).get("stop_n", 5))
    cur_pa = float((cur_ov.get("p_over") or {}).get("pre_ank_deg", -2.5))
    cur_ph = float((cur_ov.get("p_over") or {}).get("pre_hip_deg", -1.5))

    cands = []
    if st_cur >= 2:
        # Micro-perturb ONLY 2 or 3 knobs at a time around cur_ov!
        knobs = ["off", "L", "t", "hd", "boff", "sg", "stop", "kpm", "post", "lean"]
        for i in range(nc):
            # Vary perturbation radius smoothly from ultra-tight (i<nc/2) to medium-tight
            rad = 0.45 if i < nc // 2 else 1.0
            k_pick = rng.sample(knobs, rng.choice([2, 3]))
            d = {}
            if "off" in k_pick:
                d["offset_m"] = round(cur_off + rng.uniform(-0.006*rad, 0.006*rad), 4)
            if "L" in k_pick:
                d.setdefault("g_mult", {})["L"] = round(cur_L * rng.uniform(1.0 - 0.035*rad, 1.0 + 0.035*rad), 4)
            if "t" in k_pick:
                nt = round(max(0.92, min(1.28, cur_t * rng.uniform(1.0 - 0.03*rad, 1.0 + 0.03*rad))), 3)
                d.setdefault("g_mult", {})["t_min"] = nt; d["g_mult"]["t_max"] = nt
            if "hd" in k_pick:
                d.setdefault("p_mult", {})["hip_d"] = round(cur_hd * rng.uniform(1.0 - 0.025*rad, 1.0 + 0.025*rad), 4)
            if "boff" in k_pick:
                d.setdefault("g_mult", {})["b_off"] = round(max(0.86, min(1.06, cur_boff + rng.uniform(-0.025*rad, 0.025*rad))), 4)
            if "sg" in k_pick:
                d.setdefault("p_over", {})["step_gain"] = round(max(0.55, min(0.95, cur_sg + rng.uniform(-0.05*rad, 0.05*rad))), 3)
            if "stop" in k_pick:
                d.setdefault("p_over", {}).update({
                    "stop_n": rng.choice([max(3, cur_sn-1), cur_sn, min(8, cur_sn+1), min(8, cur_sn+2)]),
                    "pre_ank_deg": round(cur_pa + rng.uniform(-1.2*rad, 1.2*rad), 2),
                    "pre_hip_deg": round(cur_ph + rng.uniform(-1.2*rad, 1.2*rad), 2),
                })
            if "kpm" in k_pick:
                d.setdefault("p_over", {})["kp_mult"] = {
                    "ankle_pitch": round(rng.uniform(0.90, 1.12), 3),
                    "hip_pitch": round(rng.uniform(0.80, 1.02), 3),
                    "knee": 1.0,
                }
            if "post" in k_pick:
                d.setdefault("p_over", {})["posture"] = [round(rng.uniform(3.0, 5.5), 2), round(rng.uniform(0.9, 1.5), 2)]
            if "lean" in k_pick:
                d.setdefault("p_over", {})["lean_per_mps"] = round(rng.uniform(0.2, 2.0), 2)
            cands.append((f"m{rid}_{i}", merge_ov(cur_ov, d)))
    else:
        # Broader multi-param search around cur_ov & s6_base for <2/2 pairs
        s6_off = float(s6.get("offset_m", 0.0))
        s6_L = float((s6.get("g_mult") or {}).get("L", 1.0))
        s6_hd = float((s6.get("p_mult") or {}).get("hip_d", 1.0))
        for i in range(nc):
            use_cur = (i < nc // 2)
            b_o = cur_off if use_cur else s6_off
            b_L = cur_L if use_cur else s6_L
            b_hd = cur_hd if use_cur else s6_hd
            nt = rng.choice([1.00, 1.05, 1.10, 1.15, 1.20])
            gm = {"L": round(b_L * rng.uniform(0.78, 1.02), 4), "b_off": round(rng.uniform(0.88, 1.02), 3)}
            if nt != 1.00: gm["t_min"] = nt; gm["t_max"] = nt; gm["t_ds"] = round(1.0 + 0.6*(nt-1.0), 3)
            po = {
                "step_gain": round(rng.uniform(0.60, 0.88), 3),
                "lift": round((0.034 + rng.choice([0.0, 0.4, 0.7])*sole_m)*s_rat, 4),
                "stop_n": rng.choice([5, 6, 7]),
                "pre_ank_deg": rng.choice([-3.0, -2.5, -1.5]),
                "pre_hip_deg": rng.choice([-2.0, -1.5, 0.0]),
            }
            if rng.random() < 0.4:
                po["kp_mult"] = {"ankle_pitch": round(rng.uniform(0.88, 1.12), 3), "hip_pitch": round(rng.uniform(0.78, 1.00), 3), "knee": 1.0}
            d = {"ff_gain": rng.choice([0.0, 1.0]), "ff_damp_gain": rng.choice([0.0, 1.0]),
                 "offset_m": round(b_o + rng.uniform(-0.020, 0.018), 4),
                 "g_mult": gm, "p_mult": {"hip_d": round(b_hd * rng.uniform(0.95, 1.08), 4)}, "p_over": po}
            if rng.random() < 0.25: d["extra_tokens"] = rng.choice(["+kpg_hip_yaw=2.2", "+kpg_hip_roll=1.25", "+kpg_ankle_roll=1.25"])
            cands.append((f"mb{rid}_{i}", merge_ov(cur_ov, d) if use_cur else d))
    return cands

# Select pairs according to mode
pairs = []
for ok in st8.OUTFIT_ORDER[1:]:
    for tgt in st8.TARGETS_ORDER:
        cr = sorted([r for r in wrows if r["condition"] == f"{ok}_relearned" and r["target"] == tgt], key=lambda x: x["run"])
        if is_locked(cr): continue
        up = sum(not r["fell"] for r in cr); st = sum(r["strict"] for r in cr)
        if mode == "3of2" and not (up == 3 and st < 3): continue
        if mode == "2of2" and not (up == 2 and st == 2): continue
        if mode == "rest" and not (st < 2): continue
        if mode not in ("3of2", "2of2", "rest", "all") and ok not in mode.split(","): continue
        # Order seeds: failing/non-strict seed FIRST!
        bad_rs = [r["run"] for r in cr if not r["strict"]]
        good_rs = [r["run"] for r in cr if r["strict"]]
        seed_order = bad_rs + good_rs
        pairs.append((tgt, ok, up, st, cr, seed_order))

print(f"micro_lock ({mode}, R{round_id}, {n_cands} cands): {len(pairs)} pairs", flush=True)

t0 = time.time()
cand_map = {}
s0_tasks = []
for tgt, ok, up, st, cr, s_ord in pairs:
    cands = make_micro_cands(tgt, ok, wcfg[ok][tgt]["override"], up, st, round_id, n_cands)
    cand_map[(tgt, ok)] = {cid: ov for cid, ov in cands}
    for cid, ov in cands:
        s0_tasks.append(st8.build_walk_task(tgt, ok, True, f"{tgt}|{ok}|{cid}", runs=[s_ord[0]], extra_override=ov))

# Stage 1: Failing seed FIRST!
r0 = st8.run_walk_tasks(s0_tasks, procs=8)
by_k = {r["condition"]: [r] for r in r0}
pass0 = []
for tgt, ok, up, st, cr, s_ord in pairs:
    tr = [r for r in r0 if r["condition"].startswith(f"{tgt}|{ok}|")]
    st_r = [r for r in tr if r["strict"] and r["knee"]["peak_w"] < 13.195]
    if st_r:
        st_r.sort(key=lambda x: x["end_tilt_deg"])
        pass0.extend([r["condition"] for r in st_r[:16]])
    else:
        tr.sort(key=lambda x: (int(not x["fell"]), -x["end_tilt_deg"]), reverse=True)
        pass0.extend([r["condition"] for r in tr[:4]])
print(f"  Stage 1 (bad seed): {len(r0)} runs -> {len(pass0)} advance ({time.time()-t0:.1f}s)", flush=True)

# Stage 2: Second seed
s_ord_map = {(t, o): so for t, o, _, _, _, so in pairs}
s1_tasks = []
for k in pass0:
    tgt, ok, cid = k.split("|")
    s1_tasks.append(st8.build_walk_task(tgt, ok, True, k, runs=[s_ord_map[(tgt, ok)][1]], extra_override=cand_map[(tgt, ok)][cid]))
r1 = st8.run_walk_tasks(s1_tasks, procs=8) if s1_tasks else []
for r in r1: by_k[r["condition"]].append(r)

pass1 = []
for tgt, ok, up, st, cr, s_ord in pairs:
    tk = [k for k in pass0 if k.startswith(f"{tgt}|{ok}|")]
    st2 = [k for k in tk if sum(x["strict"] for x in by_k[k]) == 2 and all(x["knee"]["peak_w"] < 13.195 for x in by_k[k])]
    if st2:
        pass1.extend(st2[:10])
    else:
        tk.sort(key=lambda k: eval_sc(by_k[k]), reverse=True)
        pass1.extend(tk[:2])
print(f"  Stage 2: {len(r1)} runs -> {len(pass1)} advance ({time.time()-t0:.1f}s)", flush=True)

# Stage 3: Third seed
s2_tasks = []
for k in pass1:
    tgt, ok, cid = k.split("|")
    s2_tasks.append(st8.build_walk_task(tgt, ok, True, k, runs=[s_ord_map[(tgt, ok)][2]], extra_override=cand_map[(tgt, ok)][cid]))
r2 = st8.run_walk_tasks(s2_tasks, procs=8) if s2_tasks else []
for r in r2: by_k[r["condition"]].append(r)

locked = 0
for tgt, ok, up0, st0, cur_cr, s_ord in pairs:
    best_cr = cur_cr; best_sc = eval_sc(cur_cr); best_cid = wcfg[ok][tgt]["cid"]
    for k in pass1:
        if not k.startswith(f"{tgt}|{ok}|"): continue
        cr3 = by_k[k]
        if len(cr3) < 3: continue
        sc = eval_sc(cr3)
        if sc > best_sc:
            best_sc = sc; best_cr = cr3; best_cid = k.split("|")[2]
            wcfg[ok][tgt] = dict(cid=best_cid, override=cand_map[(tgt, ok)][best_cid])
    wrows = [r for r in wrows if not (r["condition"] == f"{ok}_relearned" and r["target"] == tgt)]
    for r in best_cr: wrows.append(dict(r, condition=f"{ok}_relearned"))
    up1 = sum(not r["fell"] for r in best_cr); st1 = sum(r["strict"] for r in best_cr)
    kw1 = max((r["knee"]["peak_w"] for r in best_cr if not r["fell"]), default=0.0)
    tilts = [r["end_tilt_deg"] for r in sorted(best_cr, key=lambda x: x["run"])]
    if is_locked(best_cr): locked += 1
    print(f"  {ok:24s} | {tgt:16s} | {up0}/{st0} -> {up1}/{st1} | kw={kw1:5.2f} | tilts={tilts} | cid={best_cid}", flush=True)

json.dump(wcfg, open("/workspace/unit1_step8/results/walk_final_cfg.json", "w"), indent=2)
json.dump(wrows, open("/workspace/unit1_step8/results/verified_suite1_walk.json", "w"), indent=2)
print(f"LOCKED {locked}/{len(pairs)} pairs to 3/3 STRICT in {time.time()-t0:.1f}s!", flush=True)
for ok in st8.OUTFIT_ORDER[1:]:
    orows = [r for r in wrows if r["condition"] == f"{ok}_relearned"]
    print(f"  TOTAL {ok:24s}: {sum(not r['fell'] for r in orows)}/39 up, {sum(r['strict'] for r in orows)}/39 st", flush=True)
