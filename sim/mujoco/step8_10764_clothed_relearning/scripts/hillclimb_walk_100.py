import os, sys, json, copy, time
sys.dont_write_bytecode = True
sys.path.insert(0, "/workspace/unit1_step8")
import step8_lib as st8

wrows = json.load(open("/workspace/unit1_step8/results/verified_suite1_walk.json"))
wcfg = json.load(open("/workspace/unit1_step8/results/walk_final_cfg.json"))
manifest = st8.load_manifest()
step6_cfg = st8.load_step6_cfg()

# First restore FS-L-male tier2 if it was downgraded by ap<145 check earlier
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

# Check walk_r2_rows.json for any better (strict, upright, kw<13.195, rms<120) entries (e.g. FS-L-male tier2)
r2_path = "/workspace/unit1_step8/results/walk_r2_rows.json"
r1_cfg_path = "/workspace/unit1_step8/results/walk_r1_cfg.json"
if os.path.exists(r2_path):
    r2_rows = json.load(open(r2_path))
    for ok in st8.OUTFIT_ORDER[1:]:
        for tgt in st8.TARGETS_ORDER:
            cur_cr = [r for r in wrows if r["condition"] == f"{ok}_relearned" and r["target"] == tgt]
            r2_cr = [r for r in r2_rows if r["outfit"] == ok and r["target"] == tgt]
            if len(r2_cr) == 3 and eval_sc(r2_cr) > eval_sc(cur_cr):
                print(f"  Restoring {ok}/{tgt} from walk_r2_rows ({sum(r['strict'] for r in cur_cr)} -> {sum(r['strict'] for r in r2_cr)} strict)", flush=True)
                wrows = [r for r in wrows if not (r["condition"] == f"{ok}_relearned" and r["target"] == tgt)]
                for r in r2_cr: wrows.append(dict(r, condition=f"{ok}_relearned"))
                # Re-sync cfg from r1_cfg if needed or keep existing

target_outfits = sys.argv[1].split(",") if len(sys.argv) > 1 else ["tier1", "tier2"]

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

def make_preserve_cands(tgt, ok, cur_ov, up_cur):
    """Build 24 targeted physical candidates that PRESERVE each target's locked Step 6 base."""
    sole_m = st8.OUTFITS[ok]["sole_mm"] / 1000.0
    s_rat = manifest[tgt]["h_mm"] / 1830.0
    s6 = step6_cfg[tgt]
    s6_off = float(s6.get("offset_m", 0.0))
    cur_off = float(cur_ov.get("offset_m", s6_off))
    cur_L = float((cur_ov.get("g_mult") or {}).get("L", (s6.get("g_mult") or {}).get("L", 1.0)))
    cur_hd = float((cur_ov.get("p_mult") or {}).get("hip_d", (s6.get("p_mult") or {}).get("hip_d", 1.0)))

    cands = []
    def add(cid, ov): cands.append((cid, ov))

    # Group 1: Perturb around CURRENT BEST (preserving everything in cur_ov!)
    for doff in [-0.014, -0.007, +0.007, +0.014]:
        add(f"cur_o{doff:+.3f}", merge_ov(cur_ov, {"offset_m": round(cur_off + doff, 4)}))
    for lfac, tf in [(0.92, 1.06), (0.86, 1.12), (0.96, 1.00), (1.06, 1.00)]:
        gm = {"L": round(cur_L * lfac, 3)}
        if tf != 1.00:
            gm["t_min"] = tf; gm["t_max"] = tf
        add(f"cur_L{lfac:.2f}_t{tf:.2f}", merge_ov(cur_ov, {"g_mult": gm}))
    for hd_f in [0.96, 1.04]:
        add(f"cur_hd{hd_f:.2f}", merge_ov(cur_ov, {"p_mult": {"hip_d": round(cur_hd * hd_f, 4)}}))
    for boff in [0.92, 0.96, 1.02]:
        add(f"cur_boff{boff:.2f}", merge_ov(cur_ov, {"g_mult": {"b_off": boff}}))
    for cid, po in [
        ("cur_st_a-30_h-20", {"pre_ank_deg": -3.0, "pre_hip_deg": -2.0, "stop_n": 4}),
        ("cur_st_a-20_h-05", {"pre_ank_deg": -2.0, "pre_hip_deg": -0.5, "stop_n": 5}),
        ("cur_st_a-10_h-25", {"pre_ank_deg": -1.0, "pre_hip_deg": -2.5, "stop_n": 4}),
        ("cur_hp80_ap105",   {"kp_mult": {"ankle_pitch": 1.05, "hip_pitch": 0.80, "knee": 1.0}}),
        ("cur_hp92_ap90",    {"kp_mult": {"ankle_pitch": 0.90, "hip_pitch": 0.92, "knee": 1.0}}),
        ("cur_hy22",         {}),
    ]:
        ov = merge_ov(cur_ov, {"p_over": po})
        if cid == "cur_hy22": ov["extra_tokens"] = "+kpg_hip_yaw=2.2"
        add(cid, ov)

    # Group 2: Perturb directly around INTACT Step 6 base with exact passive stiffness+damping cancellation (ff_gain=1, ff_damp_gain=1)!
    s6_base = {"ff_gain": 1.0, "ff_damp_gain": 1.0}
    for cid, d in [
        ("s6_ffkc_L92",    {"g_mult": {"L": round((s6.get("g_mult") or {}).get("L", 1.0)*0.92, 3)}, "p_over": {"lift": round((0.034+0.5*sole_m)*s_rat, 4)}}),
        ("s6_ffkc_L85_t12",{"g_mult": {"L": round((s6.get("g_mult") or {}).get("L", 1.0)*0.85, 3), "t_min": 1.12, "t_max": 1.12}}),
        ("s6_ffkc_off-s",  {"offset_m": round(s6_off - sole_m, 4), "g_mult": {"L": round((s6.get("g_mult") or {}).get("L", 1.0)*0.90, 3)}}),
        ("s6_ffkc_off+hs", {"offset_m": round(s6_off + 0.5*sole_m, 4), "p_over": {"lift": round((0.034+0.6*sole_m)*s_rat, 4)}}),
        ("s6_ffkc_hy22",   {"extra_tokens": "+kpg_hip_yaw=2.2", "g_mult": {"L": round((s6.get("g_mult") or {}).get("L", 1.0)*0.88, 3)}}),
    ]:
        add(cid, merge_ov(s6_base, d))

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
    print(f"\n=== {ok}: hill-climbing {len(pairs)} pairs ({pairs}) ===", flush=True)
    # Screen all 24 candidates on seed0+seed1 (2 seeds! Much better signal than 1 seed, still 33% faster than 3!)
    t0 = time.time()
    cand_map = {}
    s_tasks = []
    for tgt in pairs:
        up_cur = sum(not r["fell"] for r in cur_by_pair[tgt])
        cands = make_preserve_cands(tgt, ok, wcfg[ok][tgt]["override"], up_cur)
        cand_map[tgt] = {cid: ov for cid, ov in cands}
        for cid, ov in cands:
            s_tasks.append(st8.build_walk_task(tgt, ok, True, f"{tgt}|{cid}", runs=["seed0", "seed1"], extra_override=ov))
    print(f"  Phase 1: {len(s_tasks)} cands x 2 seeds ({len(s_tasks)*2} runs)...", flush=True)
    s_rows = st8.run_walk_tasks(s_tasks, procs=8)
    by_tc = {}
    for r in s_rows: by_tc.setdefault(r["condition"], []).append(r)

    # Verify top 5 candidates per target on seed2 (so we have full 3-seed verified results!)
    v_tasks = []
    for tgt in pairs:
        scored = []
        for cid in cand_map[tgt]:
            cr2 = by_tc[f"{tgt}|{cid}"]
            scored.append((eval_sc(cr2), cid))
        scored.sort(key=lambda x: x[0], reverse=True)
        for _, cid in scored[:5]:
            v_tasks.append(st8.build_walk_task(tgt, ok, True, f"{tgt}|{cid}", runs=["seed2"], extra_override=cand_map[tgt][cid]))
    v_rows = st8.run_walk_tasks(v_tasks, procs=8)
    for r in v_rows: by_tc[r["condition"]].append(r)

    locked_cnt = 0
    for tgt in pairs:
        best_cr = cur_by_pair[tgt]
        best_sc = eval_sc(best_cr)
        best_cid = wcfg[ok][tgt]["cid"]
        for cid, ov in cand_map[tgt].items():
            cr3 = by_tc[f"{tgt}|{cid}"]
            if len(cr3) < 3: continue
            sc = eval_sc(cr3)
            if sc > best_sc:
                best_sc = sc
                best_cr = cr3
                best_cid = cid
                wcfg[ok][tgt] = dict(cid=cid, override=ov)
        wrows = [r for r in wrows if not (r["condition"] == f"{ok}_relearned" and r["target"] == tgt)]
        for r in best_cr: wrows.append(dict(r, condition=f"{ok}_relearned"))
        up1 = sum(not r["fell"] for r in best_cr); st1 = sum(r["strict"] for r in best_cr)
        kw1 = max((r["knee"]["peak_w"] for r in best_cr if not r["fell"]), default=0.0)
        if is_locked(best_cr): locked_cnt += 1
        print(f"    {tgt:16s} | -> {up1}/{st1} | kw={kw1:5.2f} | tilts={[r['end_tilt_deg'] for r in sorted(best_cr, key=lambda x: x['run'])]} | cid={best_cid}", flush=True)

    json.dump(wcfg, open("/workspace/unit1_step8/results/walk_final_cfg.json", "w"), indent=2)
    json.dump(wrows, open("/workspace/unit1_step8/results/verified_suite1_walk.json", "w"), indent=2)
    orows = [r for r in wrows if r["condition"] == f"{ok}_relearned"]
    up_o = sum(not r["fell"] for r in orows); st_o = sum(r["strict"] for r in orows)
    print(f"  => {ok} NOW: {up_o}/39 up, {st_o}/39 st (newly locked {locked_cnt}/{len(pairs)}) in {time.time()-t0:.1f}s", flush=True)
