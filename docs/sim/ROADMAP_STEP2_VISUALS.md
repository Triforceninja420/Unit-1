# ROADMAP_STEP2_VISUALS.md — six-foot L roadmap Step 2 quick-win visuals

Jaden, 2026-12-18. Roadmap Step 2: three early visuals. Every sim or budget number here is an ESTIMATE; nothing has been built or measured. Generator: `sim/mujoco/roadmap_step2_visuals.py` (read-only on the sim; no model, controller, default or result changes).

| Visual | File | What it shows |
| :--- | :--- | :--- |
| Compliant-skin walking gait | `docs/img/roadmap/six_foot_L_skin_walk_h6_s3_kv16_hy11.gif`, `docs/img/roadmap/six_foot_L_skin_walk_h6_s3_kv16_hy11.mp4` | MuJoCo render of the flat practice run seed0 with the opt-in compliant-skin walking preset `h6_s3_kv16_hy11` on top of RETUNE_V4 (Roadmap Step 1). The run is strict and does not fall, 0.7555 m/s (ESTIMATE); the pelvis travels 3.74 m in the 1.2-7.2 s clip. Model: the repo copy `sim/mujoco/models/six_foot_L_scenarioC` (98.74 kg scenario C model, ESTIMATE), because the 107.64 kg mass-cut model roots used by the recorded batteries are local box paths that are not in the repo. Side / three-quarter view following the pelvis; the heel sole cylinder (the rolling-sole contact surface) and the fixed world light are adjusted for rendering only. RETUNE_V3 stays the default. |
| Slot-map diagram | `docs/img/roadmap/six_foot_L_slot_map.png` | Joint-actuator slots S01-S33 on a front-view body outline with the current pick per slot, the system slot groups S34-S82, and the slot counts, all from `docs/mechanical/SLOT_MAP_6FT_L.md` sections 2-3. 207 slots: 187 stock, 9 custom placeholders, 10 n/a, 1 deferred (S75), 0 open; 91 joint-actuator slots, all filled. |
| Mass breakdown chart | `docs/img/roadmap/six_foot_L_mass_breakdown_107kg.png` | Where the 107.64 kg (ESTIMATE) sits, by category: actuators 60.50 kg, frame / structure 17.32 kg, electronics / power boards 7.93 kg, covers (shell + 2 mm skin) 5.88 kg, fasteners (6 % allowance) 5.65 kg, battery pack 5.34 kg, wiring / harness 5.02 kg. Built from the scenario C category split (98.74 kg, the light-frame budget behind the repo model) plus every documented change in `docs/overview/FULLSIZE_MASS_BUDGET.md` sections 11-23; change deltas include the 6 % fastener allowance and are counted with the changed part. |

Regenerate (from `sim/mujoco`):

```
python3 roadmap_step2_visuals.py walk OUT_DIR
python3 roadmap_step2_visuals.py slotmap ../../docs/img/roadmap/six_foot_L_slot_map.png
python3 roadmap_step2_visuals.py mass ../../docs/img/roadmap/six_foot_L_mass_breakdown_107kg.png
```

For the fabricator: nothing here is a procurement or bench-test item.
