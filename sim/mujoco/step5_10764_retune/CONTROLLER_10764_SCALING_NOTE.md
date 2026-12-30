# Unit-1 Step 5 controller scaled to the 107.64 kg kick models (MuJoCo ESTIMATE)

> **Dec 30, 2026 note:** the kick models in this folder were regenerated with T-800 proportions (mass scale now k = 1.1288444042, ESTIMATE). The k below and the results it describes are from the old proportions. The kung fu controllers have not been retuned on the T-800 body yet (TODO).

- Scaled controller copy: `/workspace/unit1_kick_models_10764/roadmap_step5_kf_controller_10764.py` (md5 69a6d25a900615146ae16b2eb2913c90)
- Source: repo `sim/mujoco/roadmap_step5_kf_controller.py` working tree (md5 e2689077f449456deb4205be96a114f6, unchanged), including the uncommitted jump-kick strict-form additions.
- Models: the 13 uniformly mass/inertia-scaled XMLs in this folder, k = 107.64 / 97.687458 = 1.1018814741, loaded from the private cache `eval/cache_10764/` (copies of the scaled XMLs plus the Step 4 meta/src files).
- Runner: `eval/run_10764.py`. It disables `roadmap_step4_kf_rescore.adapt_built` for this run only, because `prepare()` would otherwise reset the scaled foot-plate inertials to their unscaled values. The cached XMLs were checked byte-identical (md5) to the scaled XMLs after the run.

## What was scaled, and why

The controller is a whole-body inverse-dynamics QP. It builds its nominal model from the same XML as the plant, so the mass matrix, the bias/gravity term, and the body weight mg_tot = M.mass * 9.81 all come from the scaled model. Those terms therefore scale by k automatically once the controller is pointed at the scaled XMLs. Scaling them a second time would double-count.

Explicit edits in the copy:

| Parameter | Original | Scaled copy | Reason |
|---|---|---|---|
| fz_min_base (M2 punch controller, contact normal-force floor) | 30.0 * s^3 N | 30.0 * k * s^3 N | Absolute force floor sized to body weight through s^3; multiplied by k to keep the same fraction of body weight. |
| fz_min_base (M3 kick controller, contact normal-force floor) | 30.0 * s^3 N | 30.0 * k * s^3 N | Same as above. |
| punch_combo preload gate M.mass < 72.0 | 72.0 kg | 72.0 * k = 79.3355 kg | Absolute mass threshold; scaling it keeps every variant on the same branch it took on the original models. |

Left unchanged on purpose:
- Geometry, timing, trajectories, and kinematics, because the scaled XMLs keep the original geometry.
- COM/joint PD gains (kc, dc, kp, kd), which act on accelerations, not forces.
- Task weights and the QP regularization.
- Strike impulse scaling impulse_scale = m_cur / ref_mass. Both masses come from the scaled cache, so the ratio is the same as on the original models, and the absolute impulse J is unchanged.
- Physical actuator limits: torque caps and the torque-speed envelope are hardware limits and are not scaled.
- Scoring (kungfu_zerofall.py) and the knee perturbation values.

## Practice-grid results (MuJoCo ESTIMATES, 13 targets x 20 practice perturbations)

Upright = C1 and no C1_why. Strict = C1 and no C1_why and lean_max < 10 deg and C7. This is the same definition the earlier strict-form checks used.

| Move | Scaled models, scaled controller: upright / strict | Original models, original controller: upright / strict |
|---|---|---|
| jump_kick | 258 / 257 | 260 / 260 |
| low_sweep | 260 / 0 | 260 / 0 |
| roundhouse | 260 / 235 | 260 / 215 |
| spinning_heel_kick | 216 / 19 | 260 / 24 |
| straight_punch | 260 / 260 | 260 / 260 |
| punch_combo | 260 / 260 | 260 / 260 |

Logs: eval/scaled_<move>_260.jsonl, eval/summary_10764_scaled.json, eval/orig_baseline_spinning_heel_kick_260.jsonl, eval/orig_baseline_jump_kick_260.jsonl.
No retuning was done.
