import os, sys, json, copy, time, random
sys.dont_write_bytecode = True
sys.path.insert(0, "/workspace/unit1_step8")
import step8_lib as st8

WROWS_P = "/workspace/unit1_step8/results/verified_suite1_walk.json"
WCFG_P = "/workspace/unit1_step8/results/walk_final_cfg.json"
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
        if k in ("p_over", "g_over", "p_mult", "g_mult", "kn_cfg", "stop_reflex") and isinstance(v, dict):
            cur = dict(out.get(k) or {}); cur.update(v); out[k] = cur
        else:
            out[k] = v
    return out

STOP_REFLEX_PRESETS = [
    None,
    {"kp_ank": 0.5, "kd_ank": 0.08, "kp_hip": 0.5, "kd_hip": 0.08, "x_min": 2.6, "vx_thr": 0.12, "p_dead": 0.12},
    {"kp_ank": 0.65, "kd_ank": 0.10, "kp_hip": 0.65, "kd_hip": 0.10, "x_min": 2.4, "vx_thr": 0.14, "p_dead": 0.08, "lim": 0.28},
    {"kp_ank": 0.8, "kd_ank": 0.12, "kp_hip": 0.8, "kd_hip": 0.12, "x_min": 2.2, "vx_thr": 0.15, "p_dead": 0.07, "lim": 0.28},
    {"kp_ank": 0.95, "kd_ank": 0.14, "kp_hip": 0.95, "kd_hip": 0.14, "x_min": 2.0, "vx_thr": 0.18, "p_dead": 0.06, "lim": 0.30},
    {"kp_ank": 0.2, "kd_ank": 0.04, "kp_hip": -0.55, "kd_hip": -0.08, "x_min": 2.0, "vx_thr": 0.18, "p_dead": 0.09},
    {"kp_ank": 0.5, "kd_ank": 0.08, "kp_hip": -0.45, "kd_hip": -0.07, "x_min": 2.2, "vx_thr": 0.15, "p_dead": 0.07, "lim": 0.26},
    {"kp_ank": 0.7, "kd_ank": 0.10, "kp_hip": 0.3, "kd_hip": 0.05, "x_min": 2.0, "vx_thr": 0.20, "p_dead": 0.05, "lim": 0.28},
]
EXTRA_TOK_PRESETS = ["", "+kpg_hip_roll=1.25", "+kpg_hip_yaw=2.2", "+kpg_hip_roll=1.18", "+kpg_hip_roll=1.32"]

OUTFIT = "tier3"
for rd in range(8):
    wrows = json.load(open(WROWS_P))
    wcfg = json.load(open(WCFG_P))
    # Build rich donor pool from ALL 6 locked Mix B female configs + locked Tier 3 female configs!
    donors = []
    for ok_d in ["mix_light_top_boots", "tier3"]:
        for tgt_d, dd in wcfg.get(ok_d, {}).items():
            if "female" in tgt_d:
                cr_d = [r for r in wrows if r["condition"] == f"{ok_d}_relearned" and r["target"] == tgt_d]
                if sum(r["strict"] for r in cr_d) == 3:
                    donors.append((f"{ok_d[:4]}_{tgt_d}", dd["override"]))

    rid = 801 + rd
    pairs = []
    for tgt in st8.TARGETS_ORDER:
        cr = sorted([r for r in wrows if r["condition"] == f"{OUTFIT}_relearned" and r["target"] == tgt], key=lambda x: x["run"])
        if sum(r["strict"] for r in cr) < 3:
            bad = [r["run"] for r in cr if not r["strict"]]; good = [r["run"] for r in cr if r["strict"]]
            pairs.append((tgt, OUTFIT, cr, bad + good, wcfg[OUTFIT][tgt]["override"]))
    print(f"\n=== TIER3 FINISH ROUND {rid} | {len(pairs)} pairs: {[t for t, *_ in pairs]} ===", flush=True)
    if not pairs:
        print("TIER 3 100% LOCKED 39/39!! STEP 8 690/690!!", flush=True)
        break

    t0 = time.time()
    nc = 120
    knobs = ["off", "L", "t", "hd", "boff", "sg", "stop", "lift", "kpm", "lean", "kn", "ha", "hp", "hr", "srx", "etok"]
    cand_map = {}; s_ord_map = {}; s0_list = []

    for tgt, ok, cr, s_ord, cur_ov in pairs:
        s_ord_map[(tgt, ok)] = s_ord
        rng = random.Random(hash((tgt, ok, rid, "t3_fin")) & 0xffffffff)
        s6 = step6_cfg[tgt]; s_rat = manifest[tgt]["h_mm"] / 1830.0
        cur_off = float(cur_ov.get("offset_m", s6.get("offset_m", 0.0)))
        cur_L = float((cur_ov.get("g_mult") or {}).get("L", (s6.get("g_mult") or {}).get("L", 1.0)))
        cur_hd = float((cur_ov.get("p_mult") or {}).get("hip_d", (s6.get("p_mult") or {}).get("hip_d", 1.0)))
        cur_t = float((cur_ov.get("g_mult") or {}).get("t_min", 1.0))
        cur_boff = float((cur_ov.get("g_mult") or {}).get("b_off", (s6.get("g_mult") or {}).get("b_off", 1.0)))
        cur_sg = float((cur_ov.get("p_over") or {}).get("step_gain", (s6.get("p_over") or {}).get("step_gain", 0.75)))
        cur_pa = float((cur_ov.get("p_over") or {}).get("pre_ank_deg", -2.5))
        cur_ph = float((cur_ov.get("p_over") or {}).get("pre_hip_deg", -1.5))
        s6_off = float(s6.get("offset_m", 0.0))
        s6_L = float((s6.get("g_mult") or {}).get("L", 1.0))
        s6_hd = float((s6.get("p_mult") or {}).get("hip_d", 1.0))

        cands = []
        # 1. Deterministic stop_reflex + trim sweeps (first 20)
        if rd == 0:
            for idx, sr in enumerate(STOP_REFLEX_PRESETS[1:]):
                cands.append((f"sr{rid}_{idx}", merge_ov(cur_ov, {"stop_reflex": copy.deepcopy(sr)})))
            for ha in (-0.010, -0.005, 0.005, 0.010, 0.016):
                cands.append((f"ha{rid}_{ha:+.3f}", merge_ov(cur_ov, {"heel_ank_rad": round(float(cur_ov.get("heel_ank_rad", 0.0)) + ha, 4)})))
            for hp in (-0.015, -0.008, 0.008, 0.015):
                cands.append((f"hp{rid}_{hp:+.3f}", merge_ov(cur_ov, {"hip_pitch_rad": round(float(cur_ov.get("hip_pitch_rad", 0.0)) + hp, 4)})))
            for hr in (-0.008, 0.008):
                cands.append((f"hr{rid}_{hr:+.3f}", merge_ov(cur_ov, {"hip_roll_rad": round(float(cur_ov.get("hip_roll_rad", 0.0)) + hr, 4)})))

        n_micro = int(nc * 0.50)
        n_donor = int(nc * 0.28)
        while len(cands) < nc:
            i = len(cands)
            if i < n_micro:
                rad = 0.35 if i < n_micro // 2 else 0.85
                kp = rng.sample(knobs, rng.choice([2, 3, 4]))
                d = {}
                if "off" in kp: d["offset_m"] = round(cur_off + rng.uniform(-0.009*rad, 0.009*rad), 4)
                if "ha" in kp: d["heel_ank_rad"] = round(float(cur_ov.get("heel_ank_rad", 0.0)) + rng.uniform(-0.020*rad, 0.022*rad), 4)
                if "hp" in kp: d["hip_pitch_rad"] = round(float(cur_ov.get("hip_pitch_rad", 0.0)) + rng.uniform(-0.018*rad, 0.018*rad), 4)
                if "hr" in kp: d["hip_roll_rad"] = round(float(cur_ov.get("hip_roll_rad", 0.0)) + rng.uniform(-0.012*rad, 0.012*rad), 4)
                if "L" in kp: d.setdefault("g_mult", {})["L"] = round(cur_L * rng.uniform(1.0-0.05*rad, 1.0+0.05*rad), 4)
                if "t" in kp:
                    nt = round(max(0.92, min(1.30, cur_t * rng.uniform(1.0-0.05*rad, 1.0+0.05*rad))), 3)
                    d.setdefault("g_mult", {})["t_min"] = nt; d["g_mult"]["t_max"] = nt
                if "hd" in kp: d.setdefault("p_mult", {})["hip_d"] = round(cur_hd * rng.uniform(1.0-0.04*rad, 1.0+0.04*rad), 4)
                if "boff" in kp: d.setdefault("g_mult", {})["b_off"] = round(max(0.84, min(1.06, cur_boff + rng.uniform(-0.035*rad, 0.035*rad))), 4)
                if "sg" in kp: d.setdefault("p_over", {})["step_gain"] = round(max(0.52, min(0.95, cur_sg + rng.uniform(-0.07*rad, 0.07*rad))), 3)
                if "lift" in kp: d.setdefault("p_over", {})["lift"] = round(rng.uniform(0.034, 0.058) * s_rat, 4)
                if "stop" in kp:
                    d.setdefault("p_over", {}).update({
                        "stop_n": rng.choice([4, 5, 6, 7, 8]),
                        "pre_ank_deg": round(cur_pa + rng.uniform(-1.6*rad, 1.6*rad), 2),
                        "pre_hip_deg": round(cur_ph + rng.uniform(-1.6*rad, 1.6*rad), 2),
                    })
                if "kpm" in kp:
                    d.setdefault("p_over", {})["kp_mult"] = {
                        "ankle_pitch": round(rng.uniform(0.86, 1.24), 3),
                        "hip_pitch": round(rng.uniform(0.85, 1.28), 3),
                        "knee": round(rng.uniform(0.94, 1.16), 3),
                    }
                if "lean" in kp: d.setdefault("p_over", {})["lean_per_mps"] = round(rng.uniform(0.1, 2.2), 2)
                if "kn" in kp:
                    d["kn_cfg"] = {"kpg": round(rng.uniform(0.84, 1.08), 2), "kvg": round(rng.uniform(0.86, 1.04), 2), "w_knee_cut": rng.choice([9.0, 9.5, 10.5, 11.5, 12.2])}
                if "srx" in kp:
                    sr = rng.choice(STOP_REFLEX_PRESETS)
                    d["stop_reflex"] = copy.deepcopy(sr) if sr else None
                if "etok" in kp:
                    d["extra_tokens"] = rng.choice(EXTRA_TOK_PRESETS)
                cands.append((f"t{rid}_{i}", merge_ov(cur_ov, d)))
            elif i < n_micro + n_donor and donors:
                _, dov = rng.choice(donors)
                base_d = copy.deepcopy(dov)
                base_d["offset_m"] = round(float(base_d.get("offset_m", cur_off)) + rng.uniform(-0.012, 0.012), 4)
                base_d.setdefault("g_mult", {})["L"] = round(float((base_d.get("g_mult") or {}).get("L", cur_L)) * rng.uniform(0.92, 1.08), 4)
                if rng.random() < 0.6:
                    base_d["stop_reflex"] = copy.deepcopy(rng.choice(STOP_REFLEX_PRESETS[1:]))
                if rng.random() < 0.4:
                    base_d["heel_ank_rad"] = round(float(base_d.get("heel_ank_rad", 0.0)) + rng.uniform(-0.012, 0.016), 4)
                cands.append((f"t{rid}_d{i}", base_d))
            else:
                nt = rng.choice([1.02, 1.08, 1.12, 1.16, 1.20, 1.24, 1.28])
                d = {
                    "ff_gain": rng.choice([0.0, 0.6, 1.0]),
                    "ff_damp_gain": rng.choice([0.0, 0.5, 1.0]),
                    "offset_m": round(s6_off + rng.uniform(-0.032, 0.018), 4),
                    "heel_ank_rad": rng.choice([0.0, 0.008, 0.014, 0.020]),
                    "hip_pitch_rad": rng.choice([0.0, -0.010, 0.010]),
                    "g_mult": {
                        "L": round(s6_L * rng.uniform(0.70, 1.04), 4),
                        "t_min": nt, "t_max": nt,
                        "t_ds": round(1.0 + 0.6 * (nt - 1.0), 3),
                        "b_off": round(rng.uniform(0.88, 1.02), 3),
                    },
                    "p_mult": {"hip_d": round(s6_hd * rng.uniform(0.96, 1.12), 4)},
                    "p_over": {
                        "lift": round(rng.uniform(0.034, 0.056) * s_rat, 4),
                        "step_gain": round(rng.uniform(0.56, 0.86), 3),
                        "stop_n": rng.choice([4, 5, 6, 7, 8]),
                        "pre_ank_deg": round(rng.uniform(-3.8, -1.0), 2),
                        "pre_hip_deg": round(rng.uniform(-2.5, 0.0), 2),
                        "kp_mult": {
                            "ankle_pitch": round(rng.uniform(0.88, 1.18), 3),
                            "hip_pitch": round(rng.uniform(0.85, 1.26), 3),
                            "knee": round(rng.uniform(0.96, 1.14), 3),
                        },
                    },
                }
                if rng.random() < 0.65:
                    d["stop_reflex"] = copy.deepcopy(rng.choice(STOP_REFLEX_PRESETS[1:]))
                cands.append((f"t{rid}_w{i}", d))

        cand_map[(tgt, ok)] = dict(cands)
        for cid, ov in cands:
            s0_list.append(st8.build_walk_task(tgt, ok, True, f"{tgt}|{ok}|{cid}", runs=[s_ord[0]], extra_override=ov))

    r0 = st8.run_walk_tasks(s0_list, procs=8)
    by_k = {}
    for r in r0: by_k.setdefault(r["condition"], []).append(r)
    pass0 = []
    for tgt, ok, *_ in pairs:
        tr = [r for r in r0 if r["condition"].startswith(f"{tgt}|{ok}|")]
        st_ok = [r["condition"] for r in tr if r["strict"] and r["knee"]["peak_w"] < 13.195]
        if st_ok: pass0.extend(st_ok[:28])
        else:
            tr.sort(key=lambda x: (int(not x["fell"]), -x["end_tilt_deg"]), reverse=True)
            pass0.extend([r["condition"] for r in tr[:6]])
    print(f"  Stage 1: {len(r0)} runs -> {len(pass0)} advance ({time.time()-t0:.1f}s)", flush=True)

    r1 = st8.run_walk_tasks([st8.build_walk_task(k.split("|")[0], k.split("|")[1], True, k, runs=[s_ord_map[(k.split("|")[0], k.split("|")[1])][1]], extra_override=cand_map[(k.split("|")[0], k.split("|")[1])][k.split("|")[2]]) for k in pass0], procs=8) if pass0 else []
    for r in r1: by_k[r["condition"]].append(r)
    pass1 = []
    for tgt, ok, *_ in pairs:
        tk = [k for k in pass0 if k.startswith(f"{tgt}|{ok}|")]
        st2 = [k for k in tk if sum(x["strict"] for x in by_k[k]) == 2 and all(x["knee"]["peak_w"] < 13.195 for x in by_k[k])]
        if st2: pass1.extend(st2[:16])
        else:
            tk.sort(key=lambda k: eval_sc(by_k[k]), reverse=True)
            pass1.extend(tk[:3])
    print(f"  Stage 2: {len(r1)} runs -> {len(pass1)} advance ({time.time()-t0:.1f}s)", flush=True)

    r2 = st8.run_walk_tasks([st8.build_walk_task(k.split("|")[0], k.split("|")[1], True, k, runs=[s_ord_map[(k.split("|")[0], k.split("|")[1])][2]], extra_override=cand_map[(k.split("|")[0], k.split("|")[1])][k.split("|")[2]]) for k in pass1], procs=8) if pass1 else []
    for r in r2: by_k[r["condition"]].append(r)

    for tgt, ok, cur_cr, s_ord, _ in pairs:
        best_cr = cur_cr; best_sc = eval_sc(cur_cr); best_cid = wcfg[ok][tgt]["cid"]
        for k in pass1:
            if not k.startswith(f"{tgt}|{ok}|"): continue
            cr3 = by_k[k]
            if len(cr3) == 3:
                sc = eval_sc(cr3)
                if sc > best_sc:
                    best_sc = sc; best_cr = cr3; best_cid = k.split("|")[2]
                    wcfg[ok][tgt] = dict(cid=best_cid, override=cand_map[(tgt, ok)][best_cid])
        wrows = [r for r in wrows if not (r["condition"] == f"{ok}_relearned" and r["target"] == tgt)]
        for r in best_cr: wrows.append(dict(r, condition=f"{ok}_relearned"))
        up1 = sum(not r["fell"] for r in best_cr); st1 = sum(r["strict"] for r in best_cr)
        kw1 = max((r["knee"]["peak_w"] for r in best_cr if not r["fell"]), default=0.0)
        print(f"  {ok:24s} | {tgt:16s} | -> {up1}/{st1} | kw={kw1:5.2f} | tilts={[r['end_tilt_deg'] for r in sorted(best_cr, key=lambda x: x['run'])]} | cid={best_cid}", flush=True)

    json.dump(wcfg, open(WCFG_P, "w"), indent=2)
    json.dump(wrows, open(WROWS_P, "w"), indent=2)
    print(f"Round {rid} done in {time.time()-t0:.1f}s", flush=True)
