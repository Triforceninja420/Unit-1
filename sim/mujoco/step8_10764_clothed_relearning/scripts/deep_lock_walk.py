import os, sys, json, copy, time, random
sys.dont_write_bytecode = True
sys.path.insert(0, "/workspace/unit1_step8")
import step8_lib as st8

wrows = json.load(open("/workspace/unit1_step8/results/verified_suite1_walk.json"))
wcfg = json.load(open("/workspace/unit1_step8/results/walk_final_cfg.json"))
manifest = st8.load_manifest()
step6_cfg = st8.load_step6_cfg()

target_outfits = sys.argv[1].split(",") if len(sys.argv) > 1 else ["tier1", "tier2", "mix_heavy_top_flipflops"]
round_id = int(sys.argv[2]) if len(sys.argv) > 2 else 1
n_cands = int(sys.argv[3]) if len(sys.argv) > 3 else 40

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

def make_cands(tgt, ok, cur_ov, up_cur, rid, nc):
    rng = random.Random(hash((tgt, ok, rid, "deep")) & 0xffffffff)
    s6 = step6_cfg[tgt]
    sole_m = st8.OUTFITS[ok]["sole_mm"] / 1000.0
    s_rat = manifest[tgt]["h_mm"] / 1830.0
    cur_off = float(cur_ov.get("offset_m", s6.get("offset_m", 0.0)))
    cur_L = float((cur_ov.get("g_mult") or {}).get("L", (s6.get("g_mult") or {}).get("L", 1.0)))
    cur_hd = float((cur_ov.get("p_mult") or {}).get("hip_d", (s6.get("p_mult") or {}).get("hip_d", 1.0)))
    cur_t = float((cur_ov.get("g_mult") or {}).get("t_min", 1.0))
    cur_boff = float((cur_ov.get("g_mult") or {}).get("b_off", (s6.get("g_mult") or {}).get("b_off", 1.0)))
    cur_sg = float((cur_ov.get("p_over") or {}).get("step_gain", (s6.get("p_over") or {}).get("step_gain", 0.75)))

    s6_off = float(s6.get("offset_m", 0.0))
    s6_L = float((s6.get("g_mult") or {}).get("L", 1.0))
    s6_hd = float((s6.get("p_mult") or {}).get("hip_d", 1.0))

    cands = []
    # Half tight multi-param perturbations around current best, half broader around cur/s6
    n_tight = int(nc * (0.75 if up_cur == 3 else 0.50))
    for i in range(nc):
        if i < n_tight:
            # Tight multi-param around cur_ov
            scale = 0.6 if up_cur == 3 else 1.0
            doff = rng.uniform(-0.010*scale, 0.010*scale)
            Lf = rng.uniform(1.0 - 0.07*scale, 1.0 + 0.07*scale)
            tf = rng.uniform(1.0 - 0.05*scale, 1.0 + 0.06*scale)
            hdf = rng.uniform(1.0 - 0.035*scale, 1.0 + 0.035*scale)
            boff = round(max(0.86, min(1.06, cur_boff + rng.uniform(-0.04*scale, 0.04*scale))), 4)
            sg = round(max(0.55, min(0.95, cur_sg + rng.uniform(-0.08*scale, 0.08*scale))), 3)
            nt = round(max(0.92, min(1.28, cur_t * tf)), 3)
            gm = {"L": round(cur_L * Lf, 4), "b_off": boff}
            if abs(nt - 1.0) > 0.005: gm["t_min"] = nt; gm["t_max"] = nt
            po = {
                "step_gain": sg,
                "stop_n": rng.choice([4, 5, 6, 7, 8]),
                "pre_ank_deg": rng.choice([-3.5, -3.0, -2.5, -2.0, -1.5, -1.0]),
                "pre_hip_deg": rng.choice([-2.5, -2.0, -1.5, -1.0, 0.0, 1.0]),
            }
            if rng.random() < 0.30:
                po["posture"] = rng.choice([[3, 1.0], [4, 1.2], [5, 1.4], [6, 1.5]])
            if rng.random() < 0.35:
                po["kp_mult"] = {
                    "ankle_pitch": rng.choice([0.88, 0.94, 1.0, 1.06, 1.12]),
                    "hip_pitch": rng.choice([0.78, 0.85, 0.92, 1.0]),
                    "knee": 1.0,
                }
            if rng.random() < 0.25:
                po["lean_per_mps"] = rng.choice([0.2, 0.5, 1.0, 1.5, 2.0])
            d = {"offset_m": round(cur_off + doff, 4), "g_mult": gm, "p_mult": {"hip_d": round(cur_hd * hdf, 4)}, "p_over": po}
            if rng.random() < 0.25:
                d["extra_tokens"] = rng.choice(["+kpg_hip_yaw=2.2", "+kpg_hip_roll=1.25", "+kpg_ankle_roll=1.25"])
            cands.append((f"dt{rid}_{i}", merge_ov(cur_ov, d)))
        else:
            # Broader exploration around intact Step 6 base with passive stiffness/damping compensation
            doff = rng.uniform(-0.022, 0.018)
            Lf = rng.uniform(0.76, 1.02)
            nt = rng.choice([1.00, 1.06, 1.10, 1.14, 1.18, 1.22])
            hdf = rng.uniform(0.95, 1.08)
            boff = rng.choice([0.88, 0.91, 0.94, 0.97, 1.00])
            sg = rng.choice([0.62, 0.68, 0.74, 0.80, 0.86])
            ff_k = rng.choice([0.0, 1.0])
            ff_c = ff_k if rng.random() < 0.75 else 0.0
            gm = {"L": round(s6_L * Lf, 4), "b_off": boff}
            if nt != 1.00: gm["t_min"] = nt; gm["t_max"] = nt; gm["t_ds"] = round(1.0 + 0.6*(nt-1.0), 3)
            po = {
                "step_gain": sg,
                "lift": round((0.034 + rng.choice([0.0, 0.4, 0.7])*sole_m)*s_rat, 4),
                "stop_n": rng.choice([5, 6, 7]),
                "pre_ank_deg": rng.choice([-3.0, -2.5, -1.5]),
                "pre_hip_deg": rng.choice([-2.0, -1.5, 0.0]),
            }
            if rng.random() < 0.40:
                po["pelvis_yaw_deg"] = 0; po["torso_yaw_deg"] = 0
                po["lean_per_mps"] = rng.choice([0.5, 1.0, 1.5])
            if rng.random() < 0.40:
                po["kp_mult"] = {
                    "ankle_pitch": rng.choice([0.88, 0.95, 1.05, 1.12]),
                    "hip_pitch": rng.choice([0.78, 0.85, 0.92, 1.0]),
                    "knee": 1.0,
                }
            d = {"ff_gain": ff_k, "ff_damp_gain": ff_c, "offset_m": round(s6_off + doff, 4),
                 "g_mult": gm, "p_mult": {"hip_d": round(s6_hd * hdf, 4)}, "p_over": po}
            if rng.random() < 0.30:
                d["extra_tokens"] = rng.choice(["+kpg_hip_yaw=2.2", "+kpg_hip_roll=1.25", "+kpg_ankle_roll=1.25"])
            cands.append((f"db{rid}_{i}", d))
    return cands

for ok in target_outfits:
    pairs = []
    cur_by_pair = {}
    for tgt in st8.TARGETS_ORDER:
        cr = [r for r in wrows if r["condition"] == f"{ok}_relearned" and r["target"] == tgt]
        cur_by_pair[tgt] = cr
        if not is_locked(cr):
            pairs.append(tgt)
    if not pairs:
        print(f"=== {ok}: ALREADY 39/39 STRICT! ===", flush=True)
        continue

    t0 = time.time()
    print(f"\n=== {ok} (R{round_id}): strict-cascade {len(pairs)} pairs x {n_cands} cands ===", flush=True)
    cand_map = {}
    s0_tasks = []
    for tgt in pairs:
        up_cur = sum(not r["fell"] for r in cur_by_pair[tgt])
        cands = make_cands(tgt, ok, wcfg[ok][tgt]["override"], up_cur, round_id, n_cands)
        cand_map[tgt] = {cid: ov for cid, ov in cands}
        for cid, ov in cands:
            s0_tasks.append(st8.build_walk_task(tgt, ok, True, f"{tgt}|{cid}", runs=["seed0"], extra_override=ov))

    # Cascade 1: seed0 -> keep STRICT (and fallback to upright/lowest-tilt if <3 strict)
    r0 = st8.run_walk_tasks(s0_tasks, procs=8)
    by_tc = {r["condition"]: [r] for r in r0}
    pass0 = []
    for tgt in pairs:
        tr = [r for r in r0 if r["condition"].startswith(f"{tgt}|")]
        st_r = [r for r in tr if r["strict"] and r["knee"]["peak_w"] < 13.195]
        if len(st_r) >= 3:
            pass0.extend([r["condition"] for r in st_r])
        else:
            tr.sort(key=lambda x: (int(x["strict"]), int(not x["fell"]), -x["end_tilt_deg"]), reverse=True)
            pass0.extend([r["condition"] for r in tr[:max(4, len(st_r))]])
    print(f"  seed0: {len(r0)} runs -> {len(pass0)} advance to seed1 ({time.time()-t0:.1f}s)", flush=True)

    # Cascade 2: seed1 -> keep 2/2 STRICT (and fallback to top 2 per target if <2 strict)
    s1_tasks = [st8.build_walk_task(k.split("|")[0], ok, True, k, runs=["seed1"], extra_override=cand_map[k.split("|")[0]][k.split("|")[1]]) for k in pass0]
    r1 = st8.run_walk_tasks(s1_tasks, procs=8)
    for r in r1: by_tc[r["condition"]].append(r)
    pass1 = []
    for tgt in pairs:
        tk = [k for k in pass0 if k.startswith(f"{tgt}|")]
        st2 = [k for k in tk if sum(x["strict"] for x in by_tc[k]) == 2 and all(x["knee"]["peak_w"] < 13.195 for x in by_tc[k])]
        if st2:
            pass1.extend(st2)
        else:
            tk.sort(key=lambda k: eval_sc(by_tc[k]), reverse=True)
            pass1.extend(tk[:2])
    print(f"  seed1: {len(r1)} runs -> {len(pass1)} advance to seed2 ({time.time()-t0:.1f}s)", flush=True)

    # Cascade 3: seed2
    s2_tasks = [st8.build_walk_task(k.split("|")[0], ok, True, k, runs=["seed2"], extra_override=cand_map[k.split("|")[0]][k.split("|")[1]]) for k in pass1]
    r2 = st8.run_walk_tasks(s2_tasks, procs=8) if s2_tasks else []
    for r in r2: by_tc[r["condition"]].append(r)

    locked_cnt = 0
    for tgt in pairs:
        best_cr = cur_by_pair[tgt]; best_sc = eval_sc(best_cr); best_cid = wcfg[ok][tgt]["cid"]
        for k in pass1:
            if not k.startswith(f"{tgt}|"): continue
            cr3 = by_tc[k]
            if len(cr3) < 3: continue
            sc = eval_sc(cr3)
            if sc > best_sc:
                best_sc = sc; best_cr = cr3; best_cid = k.split("|")[1]
                wcfg[ok][tgt] = dict(cid=best_cid, override=cand_map[tgt][best_cid])
        wrows = [r for r in wrows if not (r["condition"] == f"{ok}_relearned" and r["target"] == tgt)]
        for r in best_cr: wrows.append(dict(r, condition=f"{ok}_relearned"))
        up1 = sum(not r["fell"] for r in best_cr); st1 = sum(r["strict"] for r in best_cr)
        kw1 = max((r["knee"]["peak_w"] for r in best_cr if not r["fell"]), default=0.0)
        tilts = [r["end_tilt_deg"] for r in sorted(best_cr, key=lambda x: x["run"])]
        if is_locked(best_cr): locked_cnt += 1
        print(f"    {tgt:16s} | -> {up1}/{st1} | kw={kw1:5.2f} | tilts={tilts} | cid={best_cid}", flush=True)

    json.dump(wcfg, open("/workspace/unit1_step8/results/walk_final_cfg.json", "w"), indent=2)
    json.dump(wrows, open("/workspace/unit1_step8/results/verified_suite1_walk.json", "w"), indent=2)
    orows = [r for r in wrows if r["condition"] == f"{ok}_relearned"]
    print(f"  => {ok} NOW: {sum(not r['fell'] for r in orows)}/39 up, {sum(r['strict'] for r in orows)}/39 st (newly locked {locked_cnt}/{len(pairs)}) in {time.time()-t0:.1f}s", flush=True)
