import os, sys, json, time, importlib.util
for v in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'): os.environ.setdefault(v,'1')
sys.path.insert(0, '/workspace/handoff/u1_review_1217/sim/mujoco')
os.environ['STEP5_CACHE'] = '/workspace/unit1_kick_models_10764/eval/cache_10764'
ctrl_path, mv, out_jsonl, procs = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
only_targets = sys.argv[5].split(',') if len(sys.argv) > 5 and sys.argv[5] else None
sp = importlib.util.spec_from_file_location('ctrl_eval', ctrl_path)
mod = importlib.util.module_from_spec(sp); sys.modules['ctrl_eval'] = mod; sp.loader.exec_module(mod)
assert os.path.realpath(mod.kf.CACHE) == os.path.realpath('/workspace/unit1_kick_models_10764/eval/cache_10764/kf'), mod.kf.CACHE
mod.s4.adapt_built = lambda n, S: None
import mujoco
m_chk = float(mujoco.MjModel.from_xml_path(mod.kf.build('FS-L-male')).body_mass.sum())
assert abs(m_chk - 107.64) < 0.01, f"WRONG MODEL MASS: FS-L-male={m_chk} != 107.64"
mod.ref_mass_kg()
targets = [(t, spc) for t, spc in mod.s4.targets() if not only_targets or t in only_targets]
runs = [r[0] for r in mod.kf.RUNS][:20]
jobs = [(t, spc, mv, rn) for t, spc in targets for rn in runs]
strict = lambda r: bool(r.get('C1') and not r.get('C1_why') and r.get('lean_max', 99) < 10.0 and r.get('C7'))
up = lambda r: bool(r.get('C1')) and not r.get('C1_why')
from multiprocessing import Pool
t0 = time.time()
with Pool(procs) as P:
    rows = P.map(mod.evaluate, jobs, chunksize=2)
with open(out_jsonl, 'w') as f:
    for r in rows: f.write(json.dumps(r, default=float) + '\n')
# Verify mass of FS-L-male in output rows
fsl = [r['mass_kg'] for r in rows if r['target'] == 'FS-L-male' and r['run'] == 'seed0']
if fsl: assert abs(fsl[0] - 107.64) < 0.05, f"OUTPUT MASS MISMATCH: {fsl}"
n = len(rows); n_up = sum(up(r) for r in rows); n_st = sum(strict(r) for r in rows); n_err = sum('err' in r for r in rows)
print(f"{os.path.basename(ctrl_path)} {mv} (107.64kg verified): upright={n_up}/{n} strict={n_st}/{n} runtime_err={n_err} ({time.time()-t0:.0f}s)", flush=True)
bad_up = [(r['target'], r['run'], r.get('C1_why'), round(r.get('lean_max', -1), 2)) for r in rows if not up(r)]
bad_st = [(r['target'], r['run'], round(r.get('lean_max', -1), 2), r.get('C7')) for r in rows if up(r) and not strict(r)]
if bad_up: print(f"  upright_errors ({len(bad_up)}): {bad_up[:20]}", flush=True)
if bad_st: print(f"  strict_errors_among_upright ({len(bad_st)}): {bad_st[:20]}", flush=True)
