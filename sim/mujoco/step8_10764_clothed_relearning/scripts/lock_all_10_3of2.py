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

# Collect all currently 3/3-upright, <3/3-strict pairs across all 5 outfits
pairs = []
for ok in st8.OUTFIT_ORDER[1:]:
    for tgt in st8.TARGETS_ORDER:
        cr = sorted([r for r in wrows if r["condition"] == f"{ok}_relearned" and r["target"] == tgt], key=lambda x: x["run"])
        up = sum(not r["fell"] for r in cr); st = sum(r["strict"] for r in cr)
        if up == 3 and st < 3:
            bad_runs = [r["run"] for r in cr if not r["strict"]]
            pairs.append((tgt, ok, bad_runs[0], [r["run"] for r in cr if r["run"] != bad_runs[0]]))

print(f"Found {len(pairs)} 3/3-upright pairs to lock to 3/3 strict:", [(t, o, br) for t, o, br, _ in pairs], flush=True)

cand_map = {}
s1_tasks = []
for tgt, ok, first_r, other_rs in pairs:
    base_ov = wcfg[ok][tgt]["override"]
    s6 = step6_cfg[tgt]
    cur_off = float(base_ov.get("offset_m", s6.get("offset_m", 0.0)))
    cur_L = float((base_ov.get("g_mult") or {}).get("L", (s6.get("g_mult") or {}).get("L", 1.0)))
    cur_hd = float((base_ov.get("p_mult") or {}).get("hip_d", (s6.get("p_mult") or {}).get("hip_d", 1.0)))
    cur_t = float((base_ov.get("g_mult") or {}).get("t_min", 1.0))
    cur_boff = float((base_ov.get("g_mult") or {}).get("b_off", (s6.get("g_mult") or {}).get("b_off", 1.0)))

    cands = []
    # Fine 1D & 2D neighborhood around current 3/3-upright config
    for lfac in [0.94, 0.96, 0.98, 0.99, 1.01, 1.02, 1.04, 1.06]:
        cands.append((f"fL{lfac:.2f}", merge_ov(base_ov, {"g_mult": {"L": round(cur_L*lfac, 4)}})))
    for doff in [-0.008, -0.005, -0.002, +0.002, +0.005, +0.008]:
        cands.append((f"fo{doff:+.3f}", merge_ov(base_ov, {"offset_m": round(cur_off+doff, 4)})))
    for tf in [0.96, 0.98, 1.02, 1.04]:
        nt = round(cur_t * tf, 3)
        cands.append((f"ft{tf:.2f}", merge_ov(base_ov, {"g_mult": {"t_min": nt, "t_max": nt}})))
    for hdf in [0.97, 0.985, 1.015, 1.03]:
        cands.append((f"fhd{hdf:.3f}", merge_ov(base_ov, {"p_mult": {"hip_d": round(cur_hd*hdf, 4)}})))
    for dbf in [-0.03, -0.015, +0.015, +0.03]:
        cands.append((f"fbf{dbf:+.3f}", merge_ov(base_ov, {"g_mult": {"b_off": round(cur_boff+dbf, 4)}})))
    for cid, d in [
        ("f_sn4",  {"p_over": {"stop_n": 4}}),
        ("f_sn5",  {"p_over": {"stop_n": 5}}),
        ("f_sn7",  {"p_over": {"stop_n": 7}}),
        ("f_sn8",  {"p_over": {"stop_n": 8}}),
        ("f_a-15", {"p_over": {"pre_ank_deg": -1.5, "pre_hip_deg": -1.5}}),
        ("f_a-35", {"p_over": {"pre_ank_deg": -3.5, "pre_hip_deg": -2.5}}),
        ("f_p45",  {"p_over": {"posture": [4.5, 1.3]}}),
        ("f_sg-5", {"p_over": {"step_gain": max(0.55, float((base_ov.get("p_over") or {}).get("step_gain", 0.75)) - 0.05)}}),
        ("f_sg+5", {"p_over": {"step_gain": min(0.95, float((base_ov.get("p_over") or {}).get("step_gain", 0.75)) + 0.05)}}),
        ("f_kn29", {"p_over": {"knee_nom": 29}}),
    ]:
        cands.append((cid, merge_ov(base_ov, d)))

    cand_map[(tgt, ok)] = {cid: ov for cid, ov in cands}
    for cid, ov in cands:
        s1_tasks.append(st8.build_walk_task(tgt, ok, True, f"{tgt}|{ok}|{cid}", runs=[first_r], extra_override=ov))

t0 = time.time()
print(f"Stage 1: {len(s1_tasks)} runs on non-strict seed...", flush=True)
r1 = st8.run_walk_tasks(s1_tasks, procs=8)
strict1 = [r["condition"] for r in r1 if r["strict"] and r["knee"]["peak_w"] < 13.195]
print(f"Stage 1 done in {time.time()-t0:.1f}s -> {len(strict1)} candidates became STRICT on the bad seed!", flush=True)

# Stage 2: Verify ALL strict1 candidates (up to 6 per pair) on the other 2 seeds!
s2_tasks = []
chosen_keys = []
for tgt, ok, first_r, other_rs in pairs:
    pk = [r for r in r1 if r["condition"].startswith(f"{tgt}|{ok}|") and r["strict"] and r["knee"]["peak_w"] < 13.195]
    pk.sort(key=lambda x: x["end_tilt_deg"])
    for r in pk[:6]:
        k = r["condition"]
        chosen_keys.append(k)
        cid = k.split("|")[2]
        s2_tasks.append(st8.build_walk_task(tgt, ok, True, k, runs=other_rs, extra_override=cand_map[(tgt, ok)][cid]))

print(f"Stage 2: verifying {len(s2_tasks)} strict candidates on remaining 2 seeds ({len(s2_tasks)*2} runs)...", flush=True)
r2 = st8.run_walk_tasks(s2_tasks, procs=8) if s2_tasks else []

by_k = {}
for r in r1 + r2:
    by_k.setdefault(r["condition"], []).append(r)

locked = 0
for tgt, ok, first_r, other_rs in pairs:
    cur_cr = [r for r in wrows if r["condition"] == f"{ok}_relearned" and r["target"] == tgt]
    best_cr = cur_cr; best_sc = eval_sc(cur_cr); best_cid = wcfg[ok][tgt]["cid"]
    for k in chosen_keys:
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
    if st1 == 3 and kw1 < 13.195: locked += 1
    print(f"  {ok:24s} | {tgt:16s} | -> {up1}/{st1} | kw={kw1:5.2f} | tilts={tilts} | cid={best_cid}", flush=True)

json.dump(wcfg, open("/workspace/unit1_step8/results/walk_final_cfg.json", "w"), indent=2)
json.dump(wrows, open("/workspace/unit1_step8/results/verified_suite1_walk.json", "w"), indent=2)
print(f"LOCKED {locked}/{len(pairs)} of the 3/2 pairs to 3/3 STRICT in {time.time()-t0:.1f}s!", flush=True)
for ok in st8.OUTFIT_ORDER[1:]:
    orows = [r for r in wrows if r["condition"] == f"{ok}_relearned"]
    print(f"  TOTAL {ok:24s}: {sum(not r['fell'] for r in orows)}/39 up, {sum(r['strict'] for r in orows)}/39 st", flush=True)
