import os, sys, json, copy, time, random
sys.dont_write_bytecode = True
sys.path.insert(0, "/workspace/unit1_step8")
import step8_lib as st8

PROCS = min(8, int(sys.argv[1])) if len(sys.argv) > 1 else 8
ROUNDS = int(sys.argv[2]) if len(sys.argv) > 2 else 6
NC = int(sys.argv[3]) if len(sys.argv) > 3 else 120
START_RID = int(sys.argv[4]) if len(sys.argv) > 4 else 601
OUTFIT = sys.argv[5] if len(sys.argv) > 5 else "mix_light_top_boots"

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
    {"kp_ank": 0.8, "kd_ank": 0.12, "kp_hip": 0.8, "kd_hip": 0.12, "x_min": 2.6, "vx_thr": 0.12, "p_dead": 0.12, "lim": 0.28},
    {"kp_ank": 0.2, "kd_ank": 0.04, "kp_hip": -0.55, "kd_hip": -0.08, "x_min": 2.0, "vx_thr": 0.18, "p_dead": 0.09},
    {"kp_ank": 0.6, "kd_ank": 0.10, "kp_hip": -0.40, "kd_hip": -0.06, "x_min": 2.2, "vx_thr": 0.15, "p_dead": 0.10, "lim": 0.24},
    {"kp_ank": 0.4, "kd_ank": 0.06, "kp_hip": 0.4, "kd_hip": 0.06, "x_min": 2.0, "vx_thr": 0.16, "p_dead": 0.08, "lim": 0.25},
]
EXTRA_TOK_PRESETS = ["", "+kpg_hip_roll=1.25", "+kpg_hip_yaw=2.2", "+kpg_hip_roll=1.18", "+kpg_hip_roll=1.32"]

for rd in range(ROUNDS):
    wrows = json.load(open(WROWS_P))
    wcfg = json.load(open(WCFG_P))
    donors = []
    for ok_d in ["tier3", "mix_light_top_boots"]:
        for tgt_d, dd in wcfg.get(ok_d, {}).items():
            if "female" in tgt_d:
                cr_d = [r for r in wrows if r["condition"] == f"{ok_d}_relearned" and r["target"] == tgt_d]
                if sum(r["strict"] for r in cr_d) == 3:
                    donors.append(dd["override"])

    rid = START_RID + rd
    pairs = []
    for tgt in st8.TARGETS_ORDER:
        cr = sorted([r for r in wrows if r["condition"] == f"{OUTFIT}_relearned" and r["target"] == tgt], key=lambda x: x["run"])
        if sum(r["strict"] for r in cr) < 3:
            bad = [r["run"] for r in cr if not r["strict"]]; good = [r["run"] for r in cr if r["strict"]]
            pairs.append((tgt, OUTFIT, cr, bad + good, wcfg[OUTFIT][tgt]["override"]))
    print(f"\n=== LINUX ROUND {rid} ({OUTFIT}, procs={PROCS}, nc={NC}) | {len(pairs)} pairs: {[t for t, *_ in pairs]} ===", flush=True)
    if not pairs:
        print(f"ALL {OUTFIT} PAIRS LOCKED 3/3 ON LINUX!", flush=True)
        break

    knobs = ["off", "L", "t", "hd", "boff", "sg", "stop", "lift", "kpm", "post", "lean", "kn", "knom", "ha", "srx", "etok"]
    cand_map = {}
    s0_tasks = []
    s_ord_map = {}
    t0 = time.time()

    for tgt, ok, cr, s_ord, cur_ov in pairs:
        s_ord_map[(tgt, ok)] = s_ord
        rng = random.Random(hash((tgt, ok, rid, "lin_sfl")) & 0xffffffff)
        s6 = step6_cfg[tgt]
        s_rat = manifest[tgt]["h_mm"] / 1830.0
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
        n_micro = int(NC * 0.50)
        n_donor = int(NC * 0.20)
        for i in range(NC):
            if i < n_micro:
                rad = 0.35 if i < n_micro // 2 else 0.90
                kp = rng.sample(knobs, rng.choice([2, 3, 4]))
                d = {}
                if "off" in kp: d["offset_m"] = round(cur_off + rng.uniform(-0.009*rad, 0.009*rad), 4)
                if "ha" in kp: d["heel_ank_rad"] = round(float(cur_ov.get("heel_ank_rad", 0.0)) + rng.uniform(-0.024*rad, 0.028*rad), 4)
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
                if "post" in kp: d.setdefault("p_over", {})["posture"] = [round(rng.uniform(2.5, 5.8), 2), round(rng.uniform(0.8, 1.6), 2)]
                if "lean" in kp: d.setdefault("p_over", {})["lean_per_mps"] = round(rng.uniform(0.1, 2.2), 2)
                if "knom" in kp: d.setdefault("p_over", {})["knee_nom"] = rng.choice([26, 28, 30, 32, 34])
                if "kn" in kp:
                    d["kn_cfg"] = {"kpg": round(rng.uniform(0.84, 1.08), 2), "kvg": round(rng.uniform(0.86, 1.04), 2), "w_knee_cut": rng.choice([9.0, 9.5, 10.5, 11.5, 12.2])}
                if "srx" in kp:
                    sr = rng.choice(STOP_REFLEX_PRESETS)
                    if sr is None: d["stop_reflex"] = None
                    else: d["stop_reflex"] = copy.deepcopy(sr)
                if "etok" in kp:
                    d["extra_tokens"] = rng.choice(EXTRA_TOK_PRESETS)
                cands.append((f"l{rid}_{i}", merge_ov(cur_ov, d)))
            elif i < n_micro + n_donor and donors:
                base_d = copy.deepcopy(rng.choice(donors))
                base_d["offset_m"] = round(cur_off + rng.uniform(-0.012, 0.012), 4)
                base_d.setdefault("g_mult", {})["L"] = round(cur_L * rng.uniform(0.92, 1.08), 4)
                if rng.random() < 0.5:
                    sr = rng.choice(STOP_REFLEX_PRESETS[1:])
                    base_d["stop_reflex"] = copy.deepcopy(sr)
                cands.append((f"l{rid}_d{i}", base_d))
            else:
                nt = rng.choice([0.98, 1.04, 1.10, 1.14, 1.18, 1.22, 1.26, 1.30])
                d = {
                    "ff_gain": rng.choice([0.0, 0.6, 1.0]),
                    "ff_damp_gain": rng.choice([0.0, 0.5, 1.0]),
                    "offset_m": round(s6_off + rng.uniform(-0.032, 0.018), 4),
                    "heel_ank_rad": rng.choice([0.0, 0.010, 0.016, 0.022]),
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
                            "hip_pitch": round(rng.uniform(0.82, 1.25), 3),
                            "knee": round(rng.uniform(0.96, 1.12), 3),
                        },
                    },
                }
                if rng.random() < 0.55:
                    d["stop_reflex"] = copy.deepcopy(rng.choice(STOP_REFLEX_PRESETS[1:]))
                if rng.random() < 0.25:
                    d["extra_tokens"] = rng.choice(EXTRA_TOK_PRESETS[1:])
                cands.append((f"l{rid}_w{i}", d))
        cand_map[(tgt, ok)] = dict(cands)
        for cid, ov in cands:
            s0_tasks.append(st8.build_walk_task(tgt, ok, True, f"{tgt}|{ok}|{cid}", runs=[s_ord[0]], extra_override=ov))

    r0 = st8.run_walk_tasks(s0_tasks, procs=PROCS)
    by_k = {}
    for r in r0: by_k.setdefault(r["condition"], []).append(r)
    pass0 = []
    for tgt, ok, *_ in pairs:
        tr = [r for r in r0 if r["condition"].startswith(f"{tgt}|{ok}|")]
        st_ok = [r["condition"] for r in tr if r["strict"] and r["knee"]["peak_w"] < 13.195]
        if st_ok: pass0.extend(st_ok[:26])
        else:
            tr.sort(key=lambda x: (int(not x["fell"]), -x["end_tilt_deg"]), reverse=True)
            pass0.extend([r["condition"] for r in tr[:5]])
    print(f"  Stage 1: {len(r0)} runs -> {len(pass0)} advance ({time.time()-t0:.1f}s)", flush=True)

    r1 = st8.run_walk_tasks([st8.build_walk_task(k.split("|")[0], k.split("|")[1], True, k, runs=[s_ord_map[(k.split("|")[0], k.split("|")[1])][1]], extra_override=cand_map[(k.split("|")[0], k.split("|")[1])][k.split("|")[2]]) for k in pass0], procs=PROCS) if pass0 else []
    for r in r1: by_k[r["condition"]].append(r)
    pass1 = []
    for tgt, ok, *_ in pairs:
        tk = [k for k in pass0 if k.startswith(f"{tgt}|{ok}|")]
        st2 = [k for k in tk if sum(x["strict"] for x in by_k[k]) == 2 and all(x["knee"]["peak_w"] < 13.195 for x in by_k[k])]
        if st2: pass1.extend(st2[:14])
        else:
            tk.sort(key=lambda k: eval_sc(by_k[k]), reverse=True)
            pass1.extend(tk[:2])
    print(f"  Stage 2: {len(r1)} runs -> {len(pass1)} advance ({time.time()-t0:.1f}s)", flush=True)

    r2 = st8.run_walk_tasks([st8.build_walk_task(k.split("|")[0], k.split("|")[1], True, k, runs=[s_ord_map[(k.split("|")[0], k.split("|")[1])][2]], extra_override=cand_map[(k.split("|")[0], k.split("|")[1])][k.split("|")[2]]) for k in pass1], procs=PROCS) if pass1 else []
    for r in r2: by_k[r["condition"]].append(r)

    for tgt, ok, cur_cr, s_ord, _ in pairs:
        best_cr = cur_cr; best_sc = eval_sc(cur_cr)
        best_cid = wcfg[ok][tgt]["cid"]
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
