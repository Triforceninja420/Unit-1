"""Regenerate the 12 variant sim-model envelope STEP files from the regenerated Step 6 T-800 variant models (Dec 30, 2026, ESTIMATE).
Uses build_fab_package.envelope_step unchanged. Layout reference only, not fabrication CAD.
Usage: python rebuild_t800_envelopes.py
"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mujoco
import build_fab_package as bfp

PKG = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(PKG, '..', '..'))
MODELS = os.path.join(REPO, 'sim', 'mujoco', 'step6_10764_retune', 'models')
ORDER = ['FS-S-male','FS-S-female','FS-HD-S-male','FS-HD-S-female','FS-M-male','FS-M-female','FS-HD-M-male','FS-HD-M-female',
         'FS-L-male','FS-L-female','FS-HD-L-male','FS-HD-L-female']
log = {}
for n in ORDER:
    xml = os.path.join(MODELS, n, 'clrfull_L', 'unit1_L.xml')
    m = mujoco.MjModel.from_xml_path(xml); d = mujoco.MjData(m); mujoco.mj_forward(m, d)
    out = os.path.join(PKG, 'variants', n, 'envelope', n + '_sim_envelope_ESTIMATE.step')
    cnt, skipped = bfp.envelope_step(m, d, out)
    log[n] = dict(source='sim/mujoco/step6_10764_retune/models/%s/clrfull_L/unit1_L.xml' % n, solids=cnt, skipped=skipped, mass_kg=round(float(m.body_mass.sum()), 4))
    print(n, cnt, skipped, log[n]['mass_kg'], flush=True)
json.dump(log, open(os.path.join(PKG, 't800_envelope_rebuild_log.json'), 'w'), indent=1)
