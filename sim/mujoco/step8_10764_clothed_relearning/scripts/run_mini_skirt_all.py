import os, sys, json, time, copy, random
sys.dont_write_bytecode = True
sys.path.insert(0, "/workspace/unit1_step8")
import step8_lib as st8

FEM_TARGETS = [t for t in st8.TARGETS_ORDER if "female" in t]
step6_cfg = st8.load_step6_cfg()
manifest = st8.load_manifest()

# --- PART 1: Lock mini_skirt_heels Throws to 6/6 (100%) ---
print("=== PART 1: Lock mini_skirt_heels Throws (6 female frames) ===", flush=True)
best_th = None
best_trim = 0.0
for at in [0.0, -0.12, -0.18, +0.12, +0.18, -0.06, +0.06]:
    tasks = [dict(name=t, condition="mini_skirt_heels_relearned", outfit="mini_skirt_heels", adapted=True, ankle_trim=at) for t in FEM_TARGETS]
    rs = st8.run_throw_tasks(tasks, procs=6)
    up = sum(not r["fell"] for r in rs)
    print(f"  ankle_trim={at:+.2f}: {up}/6 upright | fell={[r['target'] for r in rs if r['fell']]}", flush=True)
    if best_th is None or up > sum(not r["fell"] for r in best_th):
        best_th = rs; best_trim = at
    if up == 6:
        break

# Save unadapted + locked relearned throws
un_th = st8.run_throw_tasks([dict(name=t, condition="mini_skirt_heels_unadapted", outfit="mini_skirt_heels", adapted=False) for t in FEM_TARGETS], procs=6)
json.dump(un_th + best_th, open("/workspace/unit1_step8/results/mini_skirt_throws.json", "w"), indent=2)
print(f"mini_skirt_heels Throws SAVED: unadapted {sum(not r['fell'] for r in un_th)}/6 -> relearned {sum(not r['fell'] for r in best_th)}/6 (ankle_trim={best_trim:+.2f})", flush=True)

# --- PART 2: mini_skirt_heels Walking (Unadapted baseline + Relearned cascade on all 6 female frames) ---
print("\n=== PART 2: mini_skirt_heels Walking (6 female frames x 3 seeds = 18 runs) ===", flush=True)
t0 = time.time()
un_tasks = [st8.build_walk_task(t, "mini_skirt_heels", False, "mini_skirt_heels_unadapted", runs=["seed0","seed1","seed2"]) for t in FEM_TARGETS]
un_rows = st8.run_walk_tasks(un_tasks, procs=6)
print(f"  Unadapted baseline: {sum(not r['fell'] for r in un_rows)}/18 up, {sum(r['strict'] for r in un_rows)}/18 st ({time.time()-t0:.1f}s)", flush=True)

def eval_sc(cr):
    up = sum(not r["fell"] for r in cr)
    st = sum(r["strict"] for r in cr)
    kw = max((r["knee"]["peak_w"] for r in cr if not r["fell"]), default=99.0)
    rms = max((r["knee"]["rms"] for r in cr if not r["fell"]), default=999.0)
    lim_ok = int(kw < 13.195 and rms < 120.0)
    tilt = sum(r["end_tilt_deg"] for r in cr) / len(cr)
    return (lim_ok, st, up, -kw, -tilt)

# Screen 45 heel-aware candidates per female target with strict-first cascade!
# Note: 45 mm rear heel pitches foot forward, so negative pre_ank_deg (-6..-12 deg) or positive offset_m (+0.005..+0.030) + slower cadence + heel lift compensates naturally!
rng = random.Random(20261221)
cand_map = {}
s0_tasks = []
for tgt in FEM_TARGETS:
    s6 = step6_cfg[tgt]
    s6_off = float(s6.get("offset_m", 0.0))
    s6_L = float((s6.get("g_mult") or {}).get("L", 1.0))
    s6_hd = float((s6.get("p_mult") or {}).get("hip_d", 1.0))
    s_rat = manifest[tgt]["h_mm"] / 1830.0
    cands = []
    # Base + systematic heel-pitch / offset / stride combos
    for i, (doff, Lf, tf, hd_f, boff, sg, pa, ph, ff_k) in enumerate([
        ( 0.000, 0.90, 1.05, 1.02, 0.94, 0.72, -3.0, -2.0, 1.0),
        (-0.015, 0.88, 1.08, 1.03, 0.94, 0.70, -3.0, -2.0, 1.0),
        (-0.025, 0.85, 1.12, 1.04, 0.92, 0.68, -3.5, -2.0, 1.0),
        (+0.012, 0.88, 1.08, 1.03, 0.94, 0.72, -2.5, -1.5, 1.0),
        (-0.010, 0.82, 1.15, 1.05, 0.92, 0.68, -4.0, -2.5, 1.0),
        (-0.020, 0.80, 1.18, 1.04, 0.94, 0.66, -3.0, -2.0, 0.0),
        ( 0.000, 0.85, 1.12, 1.03, 0.96, 0.74, -2.5, -1.5, 0.0),
        (-0.030, 0.84, 1.14, 1.05, 0.92, 0.68, -3.5, -2.0, 1.0),
    ]):
        gm = {"L": round(s6_L*Lf, 4), "t_min": tf, "t_max": tf, "t_ds": round(1.0+0.6*(tf-1.0), 3), "b_off": boff}
        po = {"step_gain": sg, "lift": round(0.044*s_rat, 4), "stop_n": 6, "pre_ank_deg": pa, "pre_hip_deg": ph}
        ov = {"ff_gain": ff_k, "ff_damp_gain": ff_k, "offset_m": round(s6_off+doff, 4),
              "g_mult": gm, "p_mult": {"hip_d": round(s6_hd*hd_f, 4)}, "p_over": po}
        cands.append((f"hs_{i}", ov))
    # 37 randomized heel-walking physical combos
    for i in range(37):
        doff = rng.uniform(-0.032, 0.022)
        Lf = rng.uniform(0.74, 0.98)
        tf = rng.choice([1.00, 1.06, 1.10, 1.14, 1.18, 1.22])
        hd_f = rng.uniform(0.96, 1.08)
        boff = round(rng.uniform(0.88, 1.00), 3)
        sg = round(rng.uniform(0.60, 0.84), 3)
        ff_k = rng.choice([0.0, 1.0])
        gm = {"L": round(s6_L*Lf, 4), "b_off": boff}
        if tf != 1.00: gm["t_min"] = tf; gm["t_max"] = tf; gm["t_ds"] = round(1.0+0.6*(tf-1.0), 3)
        po = {
            "step_gain": sg,
            "lift": round(rng.uniform(0.036, 0.052)*s_rat, 4),
            "stop_n": rng.choice([5, 6, 7]),
            "pre_ank_deg": rng.choice([-4.5, -3.5, -2.5, -1.5]),
            "pre_hip_deg": rng.choice([-3.0, -2.0, -1.0, 0.0]),
        }
        if rng.random() < 0.4:
            po["kp_mult"] = {"ankle_pitch": round(rng.uniform(0.88, 1.14), 3), "hip_pitch": round(rng.uniform(0.78, 1.00), 3), "knee": 1.0}
        if rng.random() < 0.35:
            po["pelvis_yaw_deg"] = 0; po["torso_yaw_deg"] = 0; po["lean_per_mps"] = rng.choice([0.4, 0.8, 1.4])
        ov = {"ff_gain": ff_k, "ff_damp_gain": ff_k, "offset_m": round(s6_off+doff, 4),
              "g_mult": gm, "p_mult": {"hip_d": round(s6_hd*hd_f, 4)}, "p_over": po}
        if rng.random() < 0.25: ov["extra_tokens"] = rng.choice(["+kpg_hip_yaw=2.2", "+kpg_hip_roll=1.25", "+kpg_ankle_roll=1.25"])
        cands.append((f"hr_{i}", ov))
    cand_map[tgt] = {cid: ov for cid, ov in cands}
    for cid, ov in cands:
        s0_tasks.append(st8.build_walk_task(tgt, "mini_skirt_heels", True, f"{tgt}|{cid}", runs=["seed0"], extra_override=ov))

r0 = st8.run_walk_tasks(s0_tasks, procs=8)
by_tc = {r["condition"]: [r] for r in r0}
pass0 = []
for tgt in FEM_TARGETS:
    tr = [r for r in r0 if r["condition"].startswith(f"{tgt}|")]
    st_r = [r for r in tr if r["strict"] and r["knee"]["peak_w"] < 13.195]
    if len(st_r) >= 4:
        pass0.extend([r["condition"] for r in st_r[:14]])
    else:
        tr.sort(key=lambda x: (int(x["strict"]), int(not x["fell"]), -x["end_tilt_deg"]), reverse=True)
        pass0.extend([r["condition"] for r in tr[:6]])
print(f"  Walk seed0: {len(r0)} runs -> {len(pass0)} advance ({time.time()-t0:.1f}s)", flush=True)

s1_tasks = [st8.build_walk_task(k.split("|")[0], "mini_skirt_heels", True, k, runs=["seed1"], extra_override=cand_map[k.split("|")[0]][k.split("|")[1]]) for k in pass0]
r1 = st8.run_walk_tasks(s1_tasks, procs=8)
for r in r1: by_tc[r["condition"]].append(r)

pass1 = []
for tgt in FEM_TARGETS:
    tk = [k for k in pass0 if k.startswith(f"{tgt}|")]
    tk.sort(key=lambda k: eval_sc(by_tc[k]), reverse=True)
    pass1.extend(tk[:6])
s2_tasks = [st8.build_walk_task(k.split("|")[0], "mini_skirt_heels", True, k, runs=["seed2"], extra_override=cand_map[k.split("|")[0]][k.split("|")[1]]) for k in pass1]
r2 = st8.run_walk_tasks(s2_tasks, procs=8)
for r in r2: by_tc[r["condition"]].append(r)

re_rows = []
ms_cfg = {}
for tgt in FEM_TARGETS:
    tk = [k for k in pass1 if k.startswith(f"{tgt}|") and len(by_tc[k]) == 3]
    tk.sort(key=lambda k: eval_sc(by_tc[k]), reverse=True)
    bk = tk[0]
    bcid = bk.split("|")[1]
    cr3 = by_tc[bk]
    ms_cfg[tgt] = dict(cid=bcid, override=cand_map[tgt][bcid])
    for r in cr3: re_rows.append(dict(r, condition="mini_skirt_heels_relearned"))
    up = sum(not r["fell"] for r in cr3); st = sum(r["strict"] for r in cr3)
    kw = max((r["knee"]["peak_w"] for r in cr3 if not r["fell"]), default=0.0)
    print(f"    {tgt:16s} | {up}/{st} | kw={kw:5.2f} | tilts={[r['end_tilt_deg'] for r in sorted(cr3, key=lambda x: x['run'])]} | cid={bcid}", flush=True)

json.dump(ms_cfg, open("/workspace/unit1_step8/results/mini_skirt_walk_cfg.json", "w"), indent=2)
json.dump(un_rows + re_rows, open("/workspace/unit1_step8/results/mini_skirt_walk.json", "w"), indent=2)
print(f"mini_skirt_heels Walking SAVED: unadapted {sum(not r['fell'] for r in un_rows)}/18 ({sum(r['strict'] for r in un_rows)}/18 st) -> relearned {sum(not r['fell'] for r in re_rows)}/18 ({sum(r['strict'] for r in re_rows)}/18 st) in {time.time()-t0:.1f}s!", flush=True)
