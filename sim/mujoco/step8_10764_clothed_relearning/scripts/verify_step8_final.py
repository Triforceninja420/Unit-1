import os, sys, json, copy, time
sys.dont_write_bytecode = True
sys.path.insert(0, "/workspace/unit1_step8")
import step8_lib as st8

cfg = json.load(open("/workspace/unit1_step8/results/walk_final_cfg.json"))
r2_rows = json.load(open("/workspace/unit1_step8/results/walk_r2_rows.json"))
v0_rows = json.load(open("/workspace/unit1_step8/results/suite1_walk_v0.json"))
outfits = st8.OUTFIT_ORDER[1:]

# 1. Check any upright run with knee peak_w >= 13.195 and tighten w_knee_cut to 9.5 / 9.0
spikes = sorted({(r["target"], r["outfit"]) for r in r2_rows if (not r["fell"]) and r["knee"]["peak_w"] >= 13.195})
print("Targets with knee peak_w >= 13.195:", spikes, flush=True)

if spikes:
    fix_tasks = []
    fix_ovs = {}
    for tgt, ok in spikes:
        base_ov = copy.deepcopy(cfg[ok][tgt]["override"])
        for wcut in [10.5, 9.5, 9.0]:
            ov = copy.deepcopy(base_ov)
            kn = dict(ov.get("kn_cfg") or st8.load_step6_cfg()[tgt]["kn_cfg"])
            kn["w_knee_cut"] = wcut
            kn["w_damp"] = 35
            ov["kn_cfg"] = kn
            key = f"{tgt}|{ok}|wc{wcut}"
            fix_ovs[key] = ov
            fix_tasks.append(st8.build_walk_task(tgt, ok, True, key, runs=["seed0","seed1","seed2"], extra_override=ov))
    frows = st8.run_walk_tasks(fix_tasks, procs=8)
    by_k = {}
    for r in frows: by_k.setdefault(r["condition"], []).append(r)
    for tgt, ok in spikes:
        best = None
        for wcut in [10.5, 9.5, 9.0]:
            key = f"{tgt}|{ok}|wc{wcut}"
            cr = by_k[key]
            up = sum(not r["fell"] for r in cr); st = sum(r["strict"] for r in cr)
            kw = max((r["knee"]["peak_w"] for r in cr if not r["fell"]), default=99.0)
            rms = max((r["knee"]["rms"] for r in cr if not r["fell"]), default=999.0)
            sc = (int(kw < 13.195 and rms < 120.0), st, up, -kw)
            print(f"  fix {key:36s} | up {up}/3 st {st}/3 | kw {kw:5.2f} rms {rms:5.1f}", flush=True)
            if best is None or sc > best[0]:
                best = (sc, key, fix_ovs[key])
        cfg[ok][tgt] = dict(cid=best[1].split("|")[-1], override=best[2])
    json.dump(cfg, open("/workspace/unit1_step8/results/walk_final_cfg.json", "w"), indent=2)

# 2. Pure-import Linux-canonical verification of ALL 5 Relearned outfits (195 runs) from walk_final_cfg.json
t0 = time.time()
print("\n=== PURE-IMPORT LINUX-CANONICAL VERIFICATION (5 Relearned outfits x 39 runs = 195 runs) ===", flush=True)
re_rows = []
for ok in outfits:
    t1 = time.time()
    tasks = [
        st8.build_walk_task(t, ok, True, f"{ok}_relearned", runs=["seed0","seed1","seed2"], extra_override=cfg[ok][t]["override"])
        for t in st8.TARGETS_ORDER
    ]
    rows = st8.run_walk_tasks(tasks, procs=8)
    re_rows.extend(rows)
    up = [r for r in rows if not r["fell"]]
    st = [r for r in rows if r["strict"]]
    sp = sum(r["sp"] for r in up)/len(up) if up else 0.0
    kw = max((r["knee"]["peak_w"] for r in up), default=0.0)
    krms = max((r["knee"]["rms"] for r in up), default=0.0)
    aprms = sum(r["ankle_pitch"]["rms"] for r in up)/len(up) if up else 0.0
    print(f"  {ok+'_relearned':34s} | up {len(up):2d}/39 st {len(st):2d}/39 | sp {sp:.4f} | kw_max {kw:5.2f} rms_max {krms:5.1f} | ap_rms {aprms:5.1f} | {time.time()-t1:.1f}s", flush=True)

# Combine bare + 5 unadapted (from v0_rows, pure-import Linux canonical) + 5 verified relearned
base_rows = [r for r in v0_rows if r["condition"] == "bare" or r["condition"].endswith("_unadapted")]
verified_all = base_rows + re_rows
json.dump(verified_all, open("/workspace/unit1_step8/results/verified_suite1_walk.json", "w"), indent=2)
print(f"Saved verified_suite1_walk.json ({len(verified_all)} total runs) in {time.time()-t0:.1f}s", flush=True)
