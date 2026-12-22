import sys, os, json, time
sys.path.insert(0, "/workspace/unit1_step9")
import step9_lib as S9
S8 = S9.S8

bare = json.load(open("/workspace/unit1_step9/bare_78_locked.json"))
clothed = json.load(open("/workspace/unit1_step9/clothed_462_merged.json"))

TIERS = ["tier1_normal_walk", "tier2_fast_walk", "tier3_jog", "tier4_run", "tier5_sprint", "tier6_transition"]
ALL_OUTFITS = ["bare", "tier1", "tier2", "tier3", "mix_heavy_top_flipflops", "mix_light_top_boots", "mini_skirt_heels", "wedding_dress_train"]

# 1. Build unified step9_final_cfg.json (540 cells)
final_cfg = {}
for tgt in S8.TARGETS_ORDER:
    for ok in ALL_OUTFITS:
        if ok in ("mini_skirt_heels", "wedding_dress_train") and ("-female" not in tgt):
            continue
        S9.get_model_meta(tgt, ok)
        for tn in TIERS:
            if ok == "bare":
                sp = bare["cfg_db"][f"{tgt}|{tn}"]
            else:
                sp = clothed[f"{tgt}|{ok}|{tn}"]
            final_cfg[f"{tgt}|{ok}|{tn}"] = dict(cfg=sp["cfg"], profile=sp["profile"])

assert len(final_cfg) == 540, f"Expected 540 cells, got {len(final_cfg)}"
with open("/workspace/unit1_step9/step9_final_cfg.json", "w") as f:
    json.dump(final_cfg, f, indent=2)
print(f"Saved unified step9_final_cfg.json ({len(final_cfg)} cells). Launching 1,620-run Linux-canonical verification (540 cells x 3 practice seeds)...", flush=True)

tasks = []
for key in sorted(final_cfg):
    tgt, ok, tn = key.split("|")
    sp = final_cfg[key]
    tasks.append(S9.build_task(tgt, ok, sp["profile"], tier_label=key, runs=["seed0", "seed1", "seed2"], cfg_over=sp["cfg"]))

t0 = time.time()
rows = S9.run_tasks(tasks, procs=8)
dt = time.time() - t0
up = sum(not r["fell"] for r in rows)
st = sum(r["strict"] for r in rows)
errs = len(rows) - st
print(f"=== LINUX-CANONICAL 1,620-RUN VERIFICATION DONE in {dt:.1f}s ===", flush=True)
print(f"TOTAL: upright={up}/{len(rows)} strict={st}/{len(rows)} errors={errs}", flush=True)

# Summary by tier
tier_sum = {}
print("\n--- BY SPEED TIER ---")
for tn in TIERS:
    rs = [r for r in rows if r["tier_label"].endswith("|" + tn)]
    u_ = sum(not x["fell"] for x in rs); s_ = sum(x["strict"] for x in rs)
    vms = [x["v_mean"] for x in rs]; vps = [x["v_peak"] for x in rs]
    kns = [x["knee"]["rms"] for x in rs]; knws = [x["knee"]["peak_w"] for x in rs]
    ets = [x["end_tilt"] for x in rs]; clrs = [x["clr"] for x in rs]
    flts = [x["flight_pct"] for x in rs]
    tier_sum[tn] = dict(
        runs=len(rs), upright=u_, strict=s_, errors=len(rs)-s_,
        v_mean_avg=round(sum(vms)/len(vms), 4), v_mean_max=round(max(vms), 4),
        v_mean_max_mph=round(max(vms)*2.23694, 2),
        v_peak_avg=round(sum(vps)/len(vps), 4), v_peak_max=round(max(vps), 4),
        v_peak_max_mph=round(max(vps)*2.23694, 2),
        flight_avg_pct=round(sum(flts)/len(flts), 1), flight_max_pct=round(max(flts), 1),
        knee_rms_max=round(max(kns), 2), knee_w_max=round(max(knws), 2),
        end_tilt_max=round(max(ets), 2), clr_min=round(min(clrs), 1),
    )
    ts = tier_sum[tn]
    print(f"  {tn:18s}: up={u_:3d}/{len(rs)} strict={s_:3d}/{len(rs)} vm_avg={ts['v_mean_avg']:.3f} vm_max={ts['v_mean_max']:.3f} ({ts['v_mean_max_mph']:.2f}mph) vp_max={ts['v_peak_max']:.3f} ({ts['v_peak_max_mph']:.2f}mph) flt_max={ts['flight_max_pct']:4.1f}% kn_rms_max={ts['knee_rms_max']:5.1f} et_max={ts['end_tilt_max']:4.1f} clr_min={ts['clr_min']:5.1f}")

# Summary by outfit
outfit_sum = {}
print("\n--- BY OUTFIT ---")
for ok in ALL_OUTFITS:
    rs = [r for r in rows if r["outfit"] == ok]
    u_ = sum(not x["fell"] for x in rs); s_ = sum(x["strict"] for x in rs)
    sp_rs = [x for x in rs if x["tier_label"].endswith("|tier5_sprint")]
    vp_max = max(x["v_peak"] for x in sp_rs); vm_max = max(x["v_mean"] for x in sp_rs)
    outfit_sum[ok] = dict(
        runs=len(rs), upright=u_, strict=s_, errors=len(rs)-s_,
        sprint_v_mean_max=round(vm_max, 4), sprint_v_mean_max_mph=round(vm_max*2.23694, 2),
        sprint_v_peak_max=round(vp_max, 4), sprint_v_peak_max_mph=round(vp_max*2.23694, 2),
        knee_rms_max=round(max(x["knee"]["rms"] for x in rs), 2),
        end_tilt_max=round(max(x["end_tilt"] for x in rs), 2),
    )
    os_ = outfit_sum[ok]
    print(f"  {ok:26s}: up={u_:3d}/{len(rs)} strict={s_:3d}/{len(rs)} sprint_vm_max={os_['sprint_v_mean_max']:.3f} ({os_['sprint_v_mean_max_mph']:.2f}mph) sprint_vp_max={os_['sprint_v_peak_max']:.3f} ({os_['sprint_v_peak_max_mph']:.2f}mph) kn_max={os_['knee_rms_max']:5.1f} et_max={os_['end_tilt_max']:4.1f}")

# Summary by target
target_sum = {}
print("\n--- BY TARGET ---")
for tgt in S8.TARGETS_ORDER:
    rs = [r for r in rows if r["target"] == tgt]
    u_ = sum(not x["fell"] for x in rs); s_ = sum(x["strict"] for x in rs)
    sp_rs = [x for x in rs if x["tier_label"].endswith("|tier5_sprint")]
    vp_max = max(x["v_peak"] for x in sp_rs); vm_max = max(x["v_mean"] for x in sp_rs)
    target_sum[tgt] = dict(
        runs=len(rs), upright=u_, strict=s_, errors=len(rs)-s_,
        sprint_v_mean_max=round(vm_max, 4), sprint_v_mean_max_mph=round(vm_max*2.23694, 2),
        sprint_v_peak_max=round(vp_max, 4), sprint_v_peak_max_mph=round(vp_max*2.23694, 2),
        knee_rms_max=round(max(x["knee"]["rms"] for x in rs), 2),
        end_tilt_max=round(max(x["end_tilt"] for x in rs), 2),
    )
    ts_ = target_sum[tgt]
    print(f"  {tgt:16s}: up={u_:3d}/{len(rs)} strict={s_:3d}/{len(rs)} sprint_vm_max={ts_['sprint_v_mean_max']:.3f} ({ts_['sprint_v_mean_max_mph']:.2f}mph) sprint_vp_max={ts_['sprint_v_peak_max']:.3f} ({ts_['sprint_v_peak_max_mph']:.2f}mph) kn_max={ts_['knee_rms_max']:5.1f} et_max={ts_['end_tilt_max']:4.1f}")

if errs > 0:
    print("\n--- ERRORS ---")
    for r in rows:
        if not r["strict"]:
            print(f"  ERR: {r['tier_label']} run={r['run']} fell={r['fell']} clr={r['clr']}/{r['clr_req']} et={r['end_tilt']} kn={r['knee']}")

summary = dict(
    basis="107.64 kg full-size (Linux-canonical MuJoCo simulation ESTIMATES, practice sets only, held-out sets untouched)",
    total_cells=540, total_runs=len(rows), upright=up, strict=st, errors=errs,
    wall_s=round(dt, 1),
    by_tier=tier_sum, by_outfit=outfit_sum, by_target=target_sum,
)
with open("/workspace/unit1_step9/step9_verify_1620_summary.json", "w") as f:
    json.dump(summary, f, indent=2)
with open("/workspace/unit1_step9/step9_verify_1620_rows.json", "w") as f:
    json.dump(rows, f)
print("\nSAVED step9_verify_1620_summary.json & step9_verify_1620_rows.json")
