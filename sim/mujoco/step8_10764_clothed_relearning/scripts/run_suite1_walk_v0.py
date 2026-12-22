import os, sys, json, time
sys.dont_write_bytecode = True
sys.path.insert(0, "/workspace/unit1_step8")
import step8_lib as st8

# Quick print of the 2 errors in mix_light_top_boots_relearned
kf_rows = json.load(open("/workspace/unit1_step8/results/suite2_kungfu.json"))
mixb_errs = [r for r in kf_rows if r["condition"] == "mix_light_top_boots_relearned" and r["fall"]]
print("MixB KF errors:", [(r["target"], r["move"], r["c1_why"]) for r in mixb_errs], flush=True)

# Run Suite 1 Walking baseline: bare + 5 unadapted + 5 relearned_v0 (clothed mass-matched + sole-stack offset_m compensation)
conds = [("bare", "bare", False)]
for ok in st8.OUTFIT_ORDER[1:]:
    conds.append((f"{ok}_unadapted", ok, False))
    conds.append((f"{ok}_relearned_v0", ok, True))

all_rows = []
t_all = time.time()
for c, ok, ad in conds:
    t0 = time.time()
    tasks = []
    for t in st8.TARGETS_ORDER:
        ov = None
        if ad and ok != "bare":
            # Physical sole-stack height compensation: shift nominal DCM offset_m & swing lift gently by sole_mm
            sole_m = st8.OUTFITS[ok]["sole_mm"] / 1000.0
            base_off = float(st8.load_step6_cfg()[t].get("offset_m", 0.0))
            # Apply -0.5 * sole_m to offset_m for heavy soles (>=20mm)
            if sole_m >= 0.020:
                ov = dict(offset_m=base_off - 0.5 * sole_m)
        tasks.append(st8.build_walk_task(t, ok, ad, c, runs=["seed0", "seed1", "seed2"], extra_override=ov))
    rows = st8.run_walk_tasks(tasks, procs=8)
    all_rows.extend(rows)
    up = [r for r in rows if not r["fell"]]
    st = [r for r in rows if r["strict"]]
    sp = sum(r["sp"] for r in up)/len(up) if up else 0.0
    kw = max((r["knee"]["peak_w"] for r in up), default=0.0)
    krms = max((r["knee"]["rms"] for r in up), default=0.0)
    aprms = sum(r["ankle_pitch"]["rms"] for r in up)/len(up) if up else 0.0
    print(f"  {c:34s} | up {len(up):2d}/39 st {len(st):2d}/39 | sp {sp:.4f} | kn_w {kw:5.2f} kn_rms_max {krms:5.1f} | ap_rms {aprms:5.1f} | {time.time()-t0:.1f}s", flush=True)

json.dump(all_rows, open("/workspace/unit1_step8/results/suite1_walk_v0.json", "w"), indent=2)
print(f"DONE Suite 1 v0 ({len(all_rows)} runs) in {time.time()-t_all:.1f}s", flush=True)
