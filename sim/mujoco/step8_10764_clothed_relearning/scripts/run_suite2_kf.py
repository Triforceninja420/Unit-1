import os, sys, json, time
sys.dont_write_bytecode = True
sys.path.insert(0, "/workspace/unit1_step8")
import step8_lib as st8

os.makedirs("/workspace/unit1_step8/results", exist_ok=True)
kf_cache = "/workspace/unit1_step8/cache/kf_suite2"
forms = ["horse_stance", "straight_punch", "low_sweep", "roundhouse"]

conds = [("bare", "bare", False)]
for ok in st8.OUTFIT_ORDER[1:]:
    conds.append((f"{ok}_unadapted", ok, False))
    conds.append((f"{ok}_relearned", ok, True))

all_rows = []
t_all = time.time()
for c, ok, ad in conds:
    t0 = time.time()
    tasks = [
        dict(name=t, condition=c, outfit=ok, adapted=ad, forms=forms, run_name="seed0", kf_cache=kf_cache)
        for t in st8.TARGETS_ORDER
    ]
    rows = st8.run_kf_tasks(tasks, procs=8)
    all_rows.extend(rows)
    up_all = sum(1 for r in rows if not r["fall"])
    up_nk = sum(1 for r in rows if (not r["fall"]) and (not r["is_kick"]))
    up_k = sum(1 for r in rows if (not r["fall"]) and r["is_kick"])
    sc = sum(1 for r in rows if r["self_contacts"] > 0)
    sr = sum(r["strike_speed_ratio"] for r in rows) / len(rows)
    print(f"  {c:34s} | all {up_all:2d}/52 | non-kick {up_nk:2d}/26 | kick {up_k:2d}/26 | self_c {sc:2d}/52 | spd {sr:.3f} | {time.time()-t0:.1f}s", flush=True)

json.dump(all_rows, open("/workspace/unit1_step8/results/suite2_kungfu.json", "w"), indent=2)
print(f"DONE Suite 2 ({len(all_rows)} runs) in {time.time()-t_all:.1f}s", flush=True)
