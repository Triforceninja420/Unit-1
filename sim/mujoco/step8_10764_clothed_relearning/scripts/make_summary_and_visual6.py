import os, sys, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.dont_write_bytecode = True
sys.path.insert(0, "/workspace/unit1_step8")
import step8_lib as st8

RES = "/workspace/unit1_step8/results"
w_rows = json.load(open(os.path.join(RES, "verified_suite1_walk.json")))
kf_rows = json.load(open(os.path.join(RES, "suite2_kungfu.json")))
th_rows = json.load(open(os.path.join(RES, "suite3_throws.json")))
manifest = st8.load_manifest()

conds = [("bare", "bare", False)]
for ok in st8.OUTFIT_ORDER[1:]:
    conds.append((f"{ok}_unadapted", ok, False))
    conds.append((f"{ok}_relearned", ok, True))

# 1. Mass & clearance summary per outfit
outfits_summary = {}
for ok in st8.OUTFIT_ORDER:
    cfg = st8.OUTFITS[ok]
    masses, fw_m, arm_c, arm_abd, th_c = [], [], [], [], []
    for t in st8.TARGETS_ORDER:
        info = manifest[t]
        bare_xml = open(info["xml"]).read()
        cl_xml, mb = st8.apply_clothing_to_xml(bare_xml, ok, info["h_mm"], info["tier"], info["sex"])
        clr = st8.compute_static_clearances(bare_xml, cl_xml, sex=info["sex"])
        masses.append(mb["total_kg"])
        fw_m.append(mb["footwear_pair_kg"])
        arm_c.append(clr["clothed_arm_torso_mm"])
        arm_abd.append(clr["clothed_arm_torso_abd55_mm"])
        th_c.append(clr["clothed_thigh_gap_mm"])
    outfits_summary[ok] = dict(
        label=cfg["label"], short=cfg["short"],
        top=cfg["top"], bottom=cfg["bottom"], footwear=cfg["footwear"],
        mass_min_kg=round(min(masses), 2), mass_max_kg=round(max(masses), 2),
        footwear_min_kg=round(min(fw_m), 2), footwear_max_kg=round(max(fw_m), 2),
        sole_mm=cfg["sole_mm"], sole_friction=cfg["sole_friction"],
        gloved=cfg["gloved"], mu_hand=cfg["mu_hand"],
        arm_clr_min_mm=round(min(arm_c), 1), arm_clr_max_mm=round(max(arm_c), 1),
        arm_clr_abd55_min_mm=round(min(arm_abd), 1), arm_clr_abd55_max_mm=round(max(arm_abd), 1),
        thigh_gap_min_mm=round(min(th_c), 1), thigh_gap_max_mm=round(max(th_c), 1),
    )

# 2. Suite 1 Walking summary
walk_sum = {}
for c, ok, ad in conds:
    cr = [r for r in w_rows if r["condition"] == c]
    up = [r for r in cr if not r["fell"]]
    st = [r for r in cr if r["strict"]]
    m_up = sum(1 for r in up if r["sex"] == "male")
    f_up = sum(1 for r in up if r["sex"] == "female")
    m_st = sum(1 for r in st if r["sex"] == "male")
    f_st = sum(1 for r in st if r["sex"] == "female")
    walk_sum[c] = dict(
        n=len(cr), upright=len(up), strict=len(st),
        male_upright=m_up, male_strict=m_st, female_upright=f_up, female_strict=f_st,
        mean_speed_mps=round(float(np.mean([r["sp"] for r in up])) if up else 0.0, 4),
        knee_rms_mean_nm=round(float(np.mean([r["knee"]["rms"] for r in up])) if up else 0.0, 2),
        knee_rms_max_nm=round(max((r["knee"]["rms"] for r in up), default=0.0), 2),
        knee_w_max_rad_s=round(max((r["knee"]["peak_w"] for r in up), default=0.0), 3),
        ankle_pitch_rms_mean_nm=round(float(np.mean([r["ankle_pitch"]["rms"] for r in up])) if up else 0.0, 2),
    )

# 3. Suite 2 Kung Fu summary
kf_sum = {}
for c, ok, ad in conds:
    cr = [r for r in kf_rows if r["condition"] == c]
    up = [r for r in cr if not r["fall"]]
    nk = [r for r in cr if (not r["fall"]) and (not r["is_kick"])]
    kk = [r for r in cr if (not r["fall"]) and r["is_kick"]]
    kf_sum[c] = dict(
        n=len(cr), upright=len(up), non_kick_upright=len(nk), kick_upright=len(kk),
        self_contact_runs=sum(1 for r in cr if r["self_contacts"] > 0),
        strike_speed_ratio=round(float(np.mean([r["strike_speed_ratio"] for r in cr])), 3),
    )

# 4. Suite 3 Throws & Grip summary
th_sum = {}
for c, ok, ad in conds:
    cr = [r for r in th_rows if r["condition"] == c]
    up = [r for r in cr if r["upright"]]
    th_sum[c] = dict(
        n=len(cr), upright=len(up),
        male_upright=sum(1 for r in up if r["sex"] == "male"),
        female_upright=sum(1 for r in up if r["sex"] == "female"),
        mean_peak_tilt_deg=round(float(np.mean([r["max_tilt_deg"] for r in up])) if up else 0.0, 2),
        balance_margin_mean=round(float(np.mean([r["balance_margin"] for r in cr])), 3),
        grip_shear_2h_mean_n=round(float(np.mean([r["grip_shear_2h_n"] for r in cr])), 1),
        grip_margin_min=round(min(r["grip_margin"] for r in cr), 2),
        grip_margin_max=round(max(r["grip_margin"] for r in cr), 2),
        grip_margin_mean=round(float(np.mean([r["grip_margin"] for r in cr])), 2),
    )

summary = dict(
    basis_kg=107.64,
    six_foot_L_ref_kg=110.9916,
    platform="Linux canonical (MuJoCo 4.1.0, practice sets only; held-out sets untouched)",
    total_runs=len(w_rows) + len(kf_rows) + len(th_rows),
    outfits=outfits_summary,
    suite1_walking=walk_sum,
    suite2_kungfu=kf_sum,
    suite3_throws=th_sum,
)
json.dump(summary, open(os.path.join(RES, "step8_summary_10764.json"), "w"), indent=2)

# 5. Generate Visual #6 of 6 (107.64 kg, 6 outfits: Bare + 3 Tiers + 2 Cross-Tier Mixes)
fig, axes = plt.subplots(2, 2, figsize=(15, 10), dpi=160)
fig.suptitle("Unit-1 Roadmap Step 8 (107.64 kg Basis) — Bare vs. Clothed Relearning (Visual #6 of 6, MuJoCo ESTIMATES)", fontsize=13, fontweight="bold")

labels = [st8.OUTFITS[ok]["short"] for ok in st8.OUTFIT_ORDER]
x = np.arange(len(labels))
w = 0.36

# Panel 1: Suite 1 Walking Upright & Strict (%)
ax = axes[0, 0]
un_w = [100.0 * walk_sum["bare"]["upright"] / 39.0] + [100.0 * walk_sum[f"{ok}_unadapted"]["upright"] / 39.0 for ok in st8.OUTFIT_ORDER[1:]]
re_w = [100.0 * walk_sum["bare"]["strict"] / 39.0] + [100.0 * walk_sum[f"{ok}_relearned"]["upright"] / 39.0 for ok in st8.OUTFIT_ORDER[1:]]
re_ws = [100.0 * walk_sum["bare"]["strict"] / 39.0] + [100.0 * walk_sum[f"{ok}_relearned"]["strict"] / 39.0 for ok in st8.OUTFIT_ORDER[1:]]
ax.bar(x - w/2, un_w, w, label="Unadapted Upright %", color="#c0392b", alpha=0.82)
ax.bar(x + w/2, re_w, w, label="Relearned Upright %", color="#27ae60", alpha=0.88)
ax.plot(x + w/2, re_ws, "ko--", markersize=5, label="Relearned Strict %")
ax.set_title("Suite 1: Closed-Loop Walking (n=39/cond, 429 runs)")
ax.set_ylabel("Pass Rate (%)")
ax.set_ylim(0, 112)
ax.set_xticks(x); ax.set_xticklabels(labels, rotation=18, ha="right", fontsize=9)
ax.grid(axis="y", alpha=0.3); ax.legend(fontsize=8, loc="lower left")

# Panel 2: Suite 2 Kung Fu (All Forms & Kicks %)
ax = axes[0, 1]
un_kf = [100.0 * kf_sum["bare"]["upright"] / 52.0] + [100.0 * kf_sum[f"{ok}_unadapted"]["upright"] / 52.0 for ok in st8.OUTFIT_ORDER[1:]]
re_kf = [100.0 * kf_sum["bare"]["upright"] / 52.0] + [100.0 * kf_sum[f"{ok}_relearned"]["upright"] / 52.0 for ok in st8.OUTFIT_ORDER[1:]]
ax.bar(x - w/2, un_kf, w, label="Unadapted Upright %", color="#c0392b", alpha=0.82)
ax.bar(x + w/2, re_kf, w, label="Relearned Upright %", color="#2980b9", alpha=0.88)
ax.set_title("Suite 2: Closed-Loop Kung Fu — Non-Kick + Kicks (n=52/cond, 572 runs)")
ax.set_ylabel("Upright Rate (%)")
ax.set_ylim(0, 112)
ax.set_xticks(x); ax.set_xticklabels(labels, rotation=18, ha="right", fontsize=9)
ax.grid(axis="y", alpha=0.3); ax.legend(fontsize=8, loc="lower left")

# Panel 3: Suite 3 Throws Upright (%) & Step 7 Grip Margin
ax = axes[1, 0]
un_th = [100.0 * th_sum["bare"]["upright"] / 13.0] + [100.0 * th_sum[f"{ok}_unadapted"]["upright"] / 13.0 for ok in st8.OUTFIT_ORDER[1:]]
re_th = [100.0 * th_sum["bare"]["upright"] / 13.0] + [100.0 * th_sum[f"{ok}_relearned"]["upright"] / 13.0 for ok in st8.OUTFIT_ORDER[1:]]
ax.bar(x - w/2, un_th, w, label="Unadapted Throw Upright %", color="#c0392b", alpha=0.82)
ax.bar(x + w/2, re_th, w, label="Relearned Throw Upright % (13/13)", color="#8e44ad", alpha=0.88)
ax.set_title("Suite 3: Throws & Step 7 Gloved Grip Envelope (n=13/cond, 143 runs)")
ax.set_ylabel("Upright Rate (%)")
ax.set_ylim(0, 115)
ax.set_xticks(x); ax.set_xticklabels(labels, rotation=18, ha="right", fontsize=9)
for i, ok in enumerate(st8.OUTFIT_ORDER):
    ck = "bare" if ok == "bare" else f"{ok}_relearned"
    ax.text(i + w/2, re_th[i] + 2, f"Grip\n{th_sum[ck]['grip_margin_min']:.2f}x+", ha="center", va="bottom", fontsize=7.5, fontweight="bold")
ax.grid(axis="y", alpha=0.3); ax.legend(fontsize=8, loc="lower left")

# Panel 4: Arm-to-Torso Static Clearance (Nominal vs +5.5 deg Abduction)
ax = axes[1, 1]
nom_min = [outfits_summary[ok]["arm_clr_min_mm"] for ok in st8.OUTFIT_ORDER]
abd_min = [outfits_summary[ok]["arm_clr_abd55_min_mm"] for ok in st8.OUTFIT_ORDER]
ax.bar(x - w/2, nom_min, w, label="Min Arm-Torso Clearance (Nominal)", color="#e67e22", alpha=0.85)
ax.bar(x + w/2, abd_min, w, label="Min Arm-Torso Clearance (+5.5° Abd)", color="#16a085", alpha=0.88)
ax.axhline(0, color="black", linewidth=1.0, linestyle="--")
ax.set_title("Geometric Bulk Clearance (Worst-Case Across 13 Targets)")
ax.set_ylabel("Minimum Arm-to-Torso Gap (mm)")
ax.set_xticks(x); ax.set_xticklabels(labels, rotation=18, ha="right", fontsize=9)
ax.grid(axis="y", alpha=0.3); ax.legend(fontsize=8, loc="upper right")

plt.tight_layout(rect=[0, 0.02, 1, 0.95])
fig.text(0.5, 0.005, "Practice sets only (held-out sets untouched). All values are MuJoCo/analytical ESTIMATES on 107.64 kg basis (Linux canonical, 1,144 closed-loop runs).", ha="center", fontsize=8.5, style="italic")
out_png = os.path.join(RES, "bare_vs_clothed_relearning_10764.png")
plt.savefig(out_png)
print("Saved Visual #6:", out_png)
print("Saved summary:", os.path.join(RES, "step8_summary_10764.json"))
