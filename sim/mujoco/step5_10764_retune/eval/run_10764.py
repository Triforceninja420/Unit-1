"""Practice-grid verification of the 107.64 kg scaled kick models with the scaled controller copy.
MuJoCo ESTIMATES, practice perturbations only (the 20 RUNS in kungfu_zerofall.py)."""
import os, sys, json, time, importlib.util
for v in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'): os.environ.setdefault(v,'1')
ROOT = '/workspace/unit1_kick_models_10764'
CTRL = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'roadmap_step5_kf_controller_10764.py')
TAG = sys.argv[2] if len(sys.argv) > 2 else 'scaled'
PROCS = int(sys.argv[3]) if len(sys.argv) > 3 else 6
CACHE = sys.argv[4] if len(sys.argv) > 4 else os.path.join(ROOT, 'eval', 'cache_10764')
sys.path.insert(0, '/workspace/handoff/u1_review_1217/sim/mujoco')
os.environ['STEP5_CACHE'] = CACHE
spec_ = importlib.util.spec_from_file_location('ctrl10764', CTRL)
mod = importlib.util.module_from_spec(spec_); sys.modules['ctrl10764'] = mod; spec_.loader.exec_module(mod)
s4, kf = mod.s4, mod.kf
assert os.path.realpath(kf.CACHE) == os.path.realpath(os.path.join(CACHE, 'kf')), kf.CACHE
# prepare() -> source_root() re-applies the Step 4 size adaptation, which would reset the scaled foot-plate
# inertials to their unscaled values. The cached XMLs are already adapted, so skip that rewrite here.
s4.adapt_built = lambda name, S: None
from multiprocessing import Pool

targets = s4.targets()
runs = [r[0] for r in kf.RUNS][:20]
mod.ref_mass_kg()
moves = ('jump_kick', 'low_sweep', 'roundhouse', 'spinning_heel_kick', 'straight_punch', 'punch_combo')
jobs = [(tg, sp, mv, rn) for tg, sp in targets for rn in runs for mv in moves]
strict = lambda r: bool(r.get('C1') and not r.get('C1_why') and r.get('lean_max', 99) < 10.0 and r.get('C7'))
t0 = time.time()
with Pool(PROCS) as P:
    rows = P.map(mod.evaluate, jobs, chunksize=2)
outdir = os.path.join(ROOT, 'eval')
for mv in moves:
    sub = [r for r in rows if r.get('move') == mv]
    with open(os.path.join(outdir, f'{TAG}_{mv}_260.jsonl'), 'w') as f:
        for r in sub: f.write(json.dumps(r, default=float) + '\n')
    up = sum(bool(r.get('C1')) and not r.get('C1_why') for r in sub)
    st = sum(strict(r) for r in sub)
    print(f"{TAG} {mv}: n={len(sub)} upright={up} strict={st} errors={sum('err' in r for r in sub)} ({time.time()-t0:.0f}s)", flush=True)
