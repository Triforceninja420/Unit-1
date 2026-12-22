import os, sys, json, time, xml.etree.ElementTree as ET
sys.dont_write_bytecode = True
sys.path.insert(0, "/workspace/unit1_step8")
import step8_lib as st8

print("=== 1. POSITIVE EQUIVALENCE TESTS (CRAIG'S EXAMPLES) ===")
pos_results = {}
for pk, pcfg in st8.EQUIVALENT_GARMENT_PRESETS.items():
    res = st8.resolve_equivalent_outfit(pcfg)
    pos_results[pk] = res
    assert res["matched"] is True, f"Expected match for {pk}, got {res}"
    print(f"  PASS {pk:24s} -> parent={res['parent_key']:8s} | score={res['score']:.3f} | dMass={res['deltas']['mass_ref_kg']:+.3f} kg | dStiff={res['deltas']['stiff_nm_rad']}")

# Verify female_underwear and female_bikini map to the EXACT SAME minimal-coverage category AND are mutually equivalent!
assert pos_results["female_underwear"]["parent_key"] == pos_results["female_bikini"]["parent_key"]
mut = st8.check_garment_equivalence(st8.EQUIVALENT_GARMENT_PRESETS["female_underwear"], st8.EQUIVALENT_GARMENT_PRESETS["female_bikini"])
assert mut["equivalent"] is True
print(f"  PASS female_underwear <-> female_bikini mutual equivalence: score={mut['score']:.3f}, dMass={mut['deltas']['mass_ref_kg']:+.3f} kg")

# Verify male_briefs_flipflops maps to tier1 (light_pants + flip_flops) as lighter/lower-stiffness shorts equivalent!
assert pos_results["male_briefs_flipflops"]["parent_key"] == "tier1"
assert pos_results["male_briefs_flipflops"]["deltas"]["mass_ref_kg"] < 0
print(f"  PASS male_briefs_flipflops -> tier1 (lighter by {pos_results['male_briefs_flipflops']['deltas']['mass_ref_kg']:+.3f} kg, lower stiffness)")

print("\n=== 2. NEGATIVE EQUIVALENCE TESTS (MUST REJECT DIFFERENT REGIMES) ===")
neg_cases = [
    ("boots vs flip_flops",      st8.OUTFITS["tier3"],               st8.OUTFITS["tier1"]),
    ("wedding_train vs mini",    st8.OUTFITS["wedding_dress_train"], st8.OUTFITS["mini_skirt_heels"]),
    ("gloved vs bare hands",     st8.OUTFITS["tier3"],               st8.OUTFITS["mix_heavy_top_flipflops"]),
    ("gloved_light vs tier1",    st8._make_preset_cfg("gloved_light","Gloved Light","GL", {"pelvis":0.45},{"pelvis":4.0},{},{}, footwear="flip_flops", gloved=True), st8.OUTFITS["tier1"]),
]
neg_results = {}
for name, ca, cb in neg_cases:
    r = st8.check_garment_equivalence(ca, cb)
    neg_results[name] = r
    assert r["equivalent"] is False, f"Expected REJECT for {name}, got {r}"
    print(f"  PASS REJECTED {name:24s} | reasons={r['reasons'][:2]}")

print("\n=== 3. LIVE MUJOCO PHYSICS VERIFICATION WITH DELTA SCALING ===")
# Register presets temporarily in st8.OUTFITS to build exact clothed XMLs, then run parent locked controller with delta scaling!
wcfg = json.load(open("/workspace/unit1_step8/results/walk_final_cfg.json"))
manifest = st8.load_manifest()
canon_keys = list(st8.OUTFITS.keys())
smoke_tasks = []
for pk, tgt in [("male_briefs_barefoot", "FS-M-male"), ("male_briefs_flipflops", "FS-M-male"), ("female_underwear", "FS-M-female"), ("female_bikini", "FS-M-female")]:
    pcfg = st8.EQUIVALENT_GARMENT_PRESETS[pk]
    res = st8.resolve_equivalent_outfit(pcfg, canonical_keys=canon_keys)
    parent = res["parent_key"]
    st8.OUTFITS[pk] = pcfg
    ov = wcfg[parent][tgt]["override"] if parent in wcfg else {}
    t_parent = st8.build_walk_task(tgt, pk, True, f"eq|{pk}|{tgt}", runs=["seed0","seed1","seed2"])
    inf = manifest[tgt]
    t_scaled = st8.apply_equivalent_delta_scaling(t_parent, pcfg, inf["h_mm"], inf["tier"], inf["mass_kg"], parent_override=ov)
    smoke_tasks.append(t_scaled)

t0 = time.time()
rows = st8.run_walk_tasks(smoke_tasks, procs=8)
smoke_summary = {}
for t in smoke_tasks:
    k = t["condition"]
    cr = [r for r in rows if r["condition"] == k]
    up = sum(not r["fell"] for r in cr); st = sum(r["strict"] for r in cr)
    kw = max((r["knee"]["peak_w"] for r in cr if not r["fell"]), default=0.0)
    smoke_summary[k] = dict(upright=up, strict=st, kw_max=round(kw,2), clothed_mass_ratio=t["clothed_mass_ratio"], stiff_comp=t["stiff_comp"])
    print(f"  MUJOCO {k:34s} | {up}/3 up, {st}/3 st | kw={kw:5.2f} | m_ratio={t['clothed_mass_ratio']:.5f}")
    assert up == 3 and st == 3 and kw < 13.195, f"Live MuJoCo smoke failed for {k}: {up}/3 up, {st}/3 st, kw={kw:.2f}"

out = dict(positive=pos_results, negative=neg_results, mujoco_smoke=smoke_summary, elapsed_s=round(time.time()-t0, 1))
json.dump(out, open("/workspace/unit1_step8/results/garment_equivalence_verification.json", "w"), indent=2)
print(f"\nALL GARMENT-EQUIVALENCE TESTS PASSED in {time.time()-t0:.1f}s! Saved to garment_equivalence_verification.json")
