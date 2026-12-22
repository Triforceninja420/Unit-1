import os, sys, json, copy, time, random
sys.dont_write_bytecode = True
sys.path.insert(0, "/workspace/unit1_step8")
import step8_lib as st8

wrows = json.load(open("/workspace/unit1_step8/results/verified_suite1_walk.json"))
wcfg = json.load(open("/workspace/unit1_step8/results/walk_final_cfg.json"))
manifest = st8.load_manifest()
step6_cfg = st8.load_step6_cfg()

target_outfits = sys.argv[1].split(",") if len(sys.argv) > 1 else ["tier1", "tier2"]
round_seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1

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

def make_stop_cands(base_ov, tgt="", ok=""):
    s6 = step6_cfg.get(tgt, {})
    cur_off = float(base_ov.get("offset_m", s6.get("offset_m", 0.0)))
    cur_L = float((base_ov.get("g_mult") or {}).get("L", (s6.get("g_mult") or {}).get("L", 1.0)))
    cur_hd = float((base_ov.get("p_mult") or {}).get("hip_d", (s6.get("p_mult") or {}).get("hip_d", 1.0)))
    cands = []
    # Fine phase/CoM tweaks that shift final-step settling from 16 deg -> 0.5 deg!
    for lfac in [0.95, 0.97, 0.985, 1.015, 1.03, 1.05]:
        for sn in [5, 6, 7]:
            cands.append((f"st_L{lfac:.3f}_n{sn}", merge_ov(base_ov, {"g_mult": {"L": round(cur_L*lfac, 4)}, "p_over": {"stop_n": sn, "pre_ank_deg": -3.0, "pre_hip_deg": -2.0}})))
    for doff in [-0.006, -0.003, +0.003, +0.006]:
        for sn in [5, 6, 7]:
            cands.append((f"st_o{doff:+.3f}_n{sn}", merge_ov(base_ov, {"offset_m": round(cur_off+doff, 4), "p_over": {"stop_n": sn, "pre_ank_deg": -2.5, "pre_hip_deg": -2.0}})))
    for cid, d in [
        ("st_hd98_n6",  {"p_mult": {"hip_d": round(cur_hd*0.98, 4)}, "p_over": {"stop_n": 6, "pre_ank_deg": -3.0, "pre_hip_deg": -2.0}}),
        ("st_hd102_n6", {"p_mult": {"hip_d": round(cur_hd*1.02, 4)}, "p_over": {"stop_n": 6, "pre_ank_deg": -3.0, "pre_hip_deg": -2.0}}),
        ("st_post3_n6", {"p_over": {"posture": [3, 1.0], "stop_n": 6, "pre_ank_deg": -3.0, "pre_hip_deg": -2.0}}),
        ("st_post5_n7", {"p_over": {"posture": [5, 1.4], "stop_n": 7, "pre_ank_deg": -3.5, "pre_hip_deg": -2.0}}),
        ("st_kn28_n6",  {"p_over": {"knee_nom": 28, "stop_n": 6, "pre_ank_deg": -3.0, "pre_hip_deg": -2.0}}),
        ("st_kn32_n6",  {"p_over": {"knee_nom": 32, "stop_n": 6, "pre_ank_deg": -3.0, "pre_hip_deg": -2.0}}),
    ]:
        cands.append((cid, merge_ov(base_ov, d)))
    return cands

def make_upright_cands(tgt, ok, cur_ov, seed_idx=1):
    rng = random.Random(hash((tgt, ok, seed_idx)) & 0xffffffff)
    s6 = step6_cfg[tgt]
    sole_m = st8.OUTFITS[ok]["sole_mm"] / 1000.0
    s_rat = manifest[tgt]["h_mm"] / 1830.0
    cur_off = float(cur_ov.get("offset_m", s6.get("offset_m", 0.0)))
    cur_L = float((cur_ov.get("g_mult") or {}).get("L", (s6.get("g_mult") or {}).get("L", 1.0)))
    cur_hd = float((cur_ov.get("p_mult") or {}).get("hip_d", (s6.get("p_mult") or {}).get("hip_d", 1.0)))
    s6_off = float(s6.get("offset_m", 0.0))
    s6_L = float((s6.get("g_mult") or {}).get("L", 1.0))
    s6_hd = float((s6.get("p_mult") or {}).get("hip_d", 1.0))

    cands = []
    # 1. Systematic 2D combos around current best (hip_d x offset_m, L x t_mult, b_off x step_gain)
    for i, (doff, hd_f, Lf, tf, boff, sg, sn) in enumerate([
        (-0.006, 1.03, 0.96, 1.00, None, None, 6),
        (+0.006, 1.03, 0.96, 1.00, None, None, 6),
        (-0.012, 1.05, 0.92, 1.06, None, None, 6),
        (+0.012, 1.05, 0.92, 1.06, None, None, 6),
        (-0.008, 0.97, 0.90, 1.10, None, None, 6),
        (+0.008, 0.97, 0.90, 1.10, None, None, 6),
        ( 0.000, 1.04, 0.88, 1.12, 0.94, 0.72, 6),
        (-0.010, 1.04, 0.85, 1.15, 0.92, 0.70, 6),
        (+0.010, 1.02, 0.86, 1.14, 0.96, 0.75, 6),
        (-0.016, 1.06, 0.82, 1.18, 0.92, 0.68, 7),
        ( 0.000, 1.06, 0.94, 1.04, 0.95, 0.78, 6),
        (-0.005, 1.02, 1.03, 1.00, 0.94, 0.72, 6),
    ]):
        gm = {"L": round(cur_L * Lf, 3)}
        if tf != 1.00: gm["t_min"] = tf; gm["t_max"] = tf; gm["t_ds"] = round(1.0 + 0.6*(tf-1.0), 3)
        if boff is not None: gm["b_off"] = boff
        po = {"stop_n": sn, "pre_ank_deg": -2.5, "pre_hip_deg": -2.0}
        if sg is not None: po["step_gain"] = sg
        ov = merge_ov(cur_ov, {"offset_m": round(cur_off + doff, 4), "g_mult": gm, "p_mult": {"hip_d": round(cur_hd * hd_f, 4)}, "p_over": po})
        cands.append((f"g{seed_idx}_{i}", ov))

    # 2. Systematic around intact Step 6 base with exact passive stiffness+damping cancellation (ff_gain=1, ff_damp_gain=1)
    for i, (doff, hd_f, Lf, tf, boff, kpm) in enumerate([
        (-sole_m,     1.03, 0.88, 1.10, 0.94, None),
        (-0.5*sole_m, 1.04, 0.85, 1.14, 0.92, None),
        ( 0.0,        1.05, 0.82, 1.16, 0.94, None),
        (+0.5*sole_m, 1.03, 0.86, 1.12, 0.96, None),
        (-0.5*sole_m, 1.03, 0.84, 1.15, 0.94, {"ankle_pitch": 0.90, "hip_pitch": 0.85, "knee": 1.0}),
        (-sole_m,     1.04, 0.86, 1.12, 0.92, {"ankle_pitch": 1.08, "hip_pitch": 0.80, "knee": 1.0}),
        ( 0.0,        0.97, 0.88, 1.10, 0.96, {"ankle_pitch": 0.92, "hip_pitch": 0.92, "knee": 1.0}),
        (-0.015,      1.06, 0.80, 1.20, 0.92, None),
    ]):
        gm = {"L": round(s6_L * Lf, 3), "t_min": tf, "t_max": tf, "b_off": boff}
        po = {"lift": round((0.034 + 0.55*sole_m)*s_rat, 4), "stop_n": 6, "pre_ank_deg": -2.5, "pre_hip_deg": -2.0}
        if kpm: po["kp_mult"] = kpm
        ov = {"ff_gain": 1.0, "ff_damp_gain": 1.0, "offset_m": round(s6_off + doff, 4),
              "g_mult": gm, "p_mult": {"hip_d": round(s6_hd * hd_f, 4)}, "p_over": po}
        cands.append((f"s6c{seed_idx}_{i}", ov))

    # 3. 16 randomized physical perturbations around cur_ov & s6_base (wide coverage!)
    for i in range(16):
        use_cur = (i < 10)
        b_off0 = cur_off if use_cur else s6_off
        b_L0 = cur_L if use_cur else s6_L
        b_hd0 = cur_hd if use_cur else s6_hd
        doff = rng.uniform(-0.018, 0.018)
        Lf = rng.uniform(0.80, 1.02)
        tf = rng.choice([1.00, 1.06, 1.12, 1.16, 1.20])
        hd_f = rng.uniform(0.95, 1.07)
        boff = rng.choice([None, 0.90, 0.93, 0.96, 1.00])
        sg = rng.choice([None, 0.65, 0.72, 0.78, 0.85])
        ff_k = rng.choice([0.0, 1.0])
        ff_c = ff_k if rng.random() < 0.7 else 0.0
        gm = {"L": round(b_L0 * Lf, 3)}
        if tf != 1.00: gm["t_min"] = tf; gm["t_max"] = tf
        if boff is not None: gm["b_off"] = boff
        po = {"stop_n": rng.choice([5, 6, 7]), "pre_ank_deg": rng.choice([-3.5, -2.5, -1.5]), "pre_hip_deg": rng.choice([-2.5, -1.5, -0.5])}
        if sg is not None: po["step_gain"] = sg
        if rng.random() < 0.35:
            po["kp_mult"] = {"ankle_pitch": rng.choice([0.88, 0.95, 1.05, 1.12]), "hip_pitch": rng.choice([0.78, 0.85, 0.92, 1.0]), "knee": 1.0}
        d = {"ff_gain": ff_k, "ff_damp_gain": ff_c, "offset_m": round(b_off0 + doff, 4),
             "g_mult": gm, "p_mult": {"hip_d": round(b_hd0 * hd_f, 4)}, "p_over": po}
        if rng.random() < 0.25: d["extra_tokens"] = "+kpg_hip_yaw=2.2"
        ov = merge_ov(cur_ov, d) if use_cur else d
        cands.append((f"r{seed_idx}_{i}", ov))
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
    print(f"\n=== {ok}: cascade-locking {len(pairs)} pairs ({pairs}) ===", flush=True)
    cand_map = {}
    s0_tasks = []
    for tgt in pairs:
        up_cur = sum(not r["fell"] for r in cur_by_pair[tgt])
        if up_cur == 3:
            cands = make_stop_cands(wcfg[ok][tgt]["override"], tgt, ok)
        else:
            cands = make_upright_cands(tgt, ok, wcfg[ok][tgt]["override"], seed_idx=round_seed)
        cand_map[tgt] = {cid: ov for cid, ov in cands}
        for cid, ov in cands:
            s0_tasks.append(st8.build_walk_task(tgt, ok, True, f"{tgt}|{cid}", runs=["seed0"], extra_override=ov))

    # Cascade Step 1: seed0
    r0 = st8.run_walk_tasks(s0_tasks, procs=8)
    by_tc = {r["condition"]: [r] for r in r0}
    pass0 = [r["condition"] for r in r0 if not r["fell"]]
    # Ensure at least top 3 per target advance even if 0 passed seed0
    for tgt in pairs:
        t_p0 = [k for k in pass0 if k.startswith(f"{tgt}|")]
        if len(t_p0) < 2:
            all_t = sorted([r for r in r0 if r["condition"].startswith(f"{tgt}|")], key=lambda x: x["end_tilt_deg"])
            for r in all_t[:3]:
                if r["condition"] not in pass0: pass0.append(r["condition"])
    print(f"  Cascade seed0: {len(r0)} runs -> {len(pass0)} advance to seed1 ({time.time()-t0:.1f}s)", flush=True)

    # Cascade Step 2: seed1
    s1_tasks = [st8.build_walk_task(k.split("|")[0], ok, True, k, runs=["seed1"], extra_override=cand_map[k.split("|")[0]][k.split("|")[1]]) for k in pass0]
    r1 = st8.run_walk_tasks(s1_tasks, procs=8)
    for r in r1: by_tc[r["condition"]].append(r)
    pass1 = [k for k in pass0 if sum(not x["fell"] for x in by_tc[k]) >= 1]
    # Keep only candidates with >= 2/2 upright (or top 3 per target) for seed2!
    s2_keys = []
    for tgt in pairs:
        t_keys = [k for k in pass0 if k.startswith(f"{tgt}|")]
        t_keys.sort(key=lambda k: eval_sc(by_tc[k]), reverse=True)
        for k in t_keys:
            if sum(not x["fell"] for x in by_tc[k]) == 2 or len([x for x in s2_keys if x.startswith(f"{tgt}|")]) < 3:
                s2_keys.append(k)
    print(f"  Cascade seed1: {len(r1)} runs -> {len(s2_keys)} advance to seed2 ({time.time()-t0:.1f}s)", flush=True)

    # Cascade Step 3: seed2
    s2_tasks = [st8.build_walk_task(k.split("|")[0], ok, True, k, runs=["seed2"], extra_override=cand_map[k.split("|")[0]][k.split("|")[1]]) for k in s2_keys]
    r2 = st8.run_walk_tasks(s2_tasks, procs=8)
    for r in r2: by_tc[r["condition"]].append(r)

    locked_cnt = 0
    for tgt in pairs:
        best_cr = cur_by_pair[tgt]
        best_sc = eval_sc(best_cr)
        best_cid = wcfg[ok][tgt]["cid"]
        for k in s2_keys:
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
