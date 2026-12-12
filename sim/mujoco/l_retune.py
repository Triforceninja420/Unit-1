"""L re-tune search (Jade, sim ESTIMATES; Craig 5:44 / 5:45 PM PT Dec 11 2026). PRACTICE SETS ONLY.
Starts from the approved setting (pass-8 A pick + trunk lean 2.9 deg/(m/s)) and searches, jointly:
lean_per_mps 1.5-4.5, speed cap (none or 0.34-0.40 m/s), stop_n 2/3, rec_gain, stabilizer ankle gains / limits,
IMU weight and hip gain. Never runs HOLD, FRESH, FLOOR_EVAL, eval_sets9 or FLOOR_EVAL10.
Practice objective (FULL, 228 runs): flat ROBUST+TUNE 3 s stand (19), FLOOR_TUNE x ROBUST (99), slope_episodes(2.0) (19),
slope_episodes(1.0, seed=909) (19), pushes 0.1/0.2 m/s x fwd/back/left/right x ROBUST (72).
Targets: flat >= 18/19, push 0.2 >= 20/36, FLOOR_TUNE >= 70/99, slope +-1 >= 10/19.
Stages: (0) lean-only sweep on FULL; (1+) CEM-style generations: QUICK subset screen (46 runs), best few on FULL.
Checkpoint: one JSON line per evaluation in l_retune.jsonl (resumable)."""
import sys, os, json, random, time, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import l_standing_diag as D, eval_sets8 as E
from multiprocessing import Pool
NP = int(os.environ.get('NP', '2'))
CK = os.environ.get('CK', 'l_retune.jsonl')
MASS = {"S": 15.52, "HD-S": 17.57, "M": 17.64, "HD-M": 20.45, "L": 20.43, "HD": 21.84}   # kg, pass-8 models (geo run, Dec 11)
SIZE = 'L'
BASE_OVER = dict(lean_per_mps=2.9)
TARGET = dict(flat=18, push02=20, ftune=70, slope1=10)
def full_set():
    J = [('flat', n, pv, None, None) for n, pv in E.ROBUST + E.TUNE]
    J += [('ftune', f + '@' + n, pv, fl, None) for f, fl in E.FLOOR_TUNE for n, pv in E.ROBUST]
    J += [('slope2', n, pv, fl, None) for n, pv, fl in E.slope_episodes(2.0)]
    J += [('slope1', n, pv, fl, None) for n, pv, fl in E.slope_episodes(1.0, seed=909)]
    for dv in (0.1, 0.2):
        for dn, u in (('fwd', (1, 0)), ('back', (-1, 0)), ('left', (0, 1)), ('right', (0, -1))):
            J += [('push01' if dv == 0.1 else 'push02', f'{dn}@{n}', pv, None, (dv, u)) for n, pv in E.ROBUST]
    return J
def quick_set():
    F = full_set(); R4 = {n for n, _ in E.ROBUST[:4]} | {n for n, _ in E.TUNE[:4]}
    Q = [j for j in F if j[0] == 'flat' and j[1] in R4]
    Q += [j for j in F if j[0] == 'ftune' and j[1].split('@')[1] in ('seed0', 'friction_x0.7')]
    Q += [j for j in F if j[0] == 'slope1'][:8]
    Q += [j for j in F if j[0] == 'push02' and j[1].split('@')[1] in ('seed0', 'mass_+3pct')]
    return Q
def job(a):
    grp, n, pv, fl, pu, over, gover = a
    push = None
    if pu: M = MASS[SIZE]; push = dict(F=[pu[0] * M * pu[1][0] / 0.1, pu[0] * M * pu[1][1] / 0.1], dur=0.1, delay=0.8)
    r = D.safe(SIZE, pv, floor=fl, push=push, over=over, gover=gover)
    return grp, bool(r.get('passed')), r.get('phase'), r.get('dir')
def evaluate(P, over, gover, which):
    J = (full_set() if which == 'full' else quick_set())
    res = P.map(job, [(*j, over, gover) for j in J], chunksize=2)
    c = {}
    for g, ok, ph, dr in res:
        a = c.setdefault(g, [0, 0]); a[0] += ok; a[1] += 1
    return c
def score(c):
    # normalized progress to each target (capped), flat is a hard floor (>= 17 on full / >= 7 of 8 on quick)
    def frac(g, tgt_frac):
        if g not in c: return 0.0
        return min(1.2, (c[g][0] / c[g][1]) / tgt_frac)
    s = frac('flat', 18 / 19) + frac('push02', 20 / 36) + frac('ftune', 70 / 99) + frac('slope1', 10 / 19)
    s += 0.25 * sum(v[0] / v[1] for k, v in c.items() if k in ('slope2', 'push01'))
    fl = c.get('flat', [0, 1]); 
    if fl[0] / fl[1] < 17 / 19 - 1e-9: s -= 2.0
    return round(s, 4)
def meets(c):
    return all(c.get(k, [0])[0] >= v for k, v in TARGET.items())
def log(rec):
    with open(CK, 'a') as f: f.write(json.dumps(rec) + '\n')
def done():
    if not os.path.exists(CK): return []
    return [json.loads(l) for l in open(CK) if l.strip()]
RNG = random.Random(20261211)
SPACE = dict(lean_per_mps=(1.5, 4.5), v_cap=(0.34, 0.40), stop_n=(2, 3), rec_gain=(0.6, 1.2), k_ank_x=(5.0, 9.0), k_ank_y=(-2.0, 0.0),
             lim_x=(8.0, 12.0), lim_y=(6.0, 10.0), stab_imu=(0.5, 1.0), k_hip_x=(-0.5, 0.0))
BASE = D.pick(SIZE)['p']
X0 = dict(lean_per_mps=2.9, v_cap=None, stop_n=2, rec_gain=1.0, k_ank_x=BASE['stab_k_ank'][0], k_ank_y=BASE['stab_k_ank'][1],
          lim_x=BASE['stab_ank_lim'][0], lim_y=BASE['stab_ank_lim'][1], stab_imu=BASE['stab_imu'], k_hip_x=BASE['stab_k_hip'][0])
def to_over(x):
    over = dict(lean_per_mps=x['lean_per_mps'], stop_n=int(x['stop_n']), rec_gain=x['rec_gain'], stab_k_ank=[x['k_ank_x'], x['k_ank_y']],
                stab_ank_lim=[x['lim_x'], x['lim_y']], stab_imu=x['stab_imu'], stab_k_hip=[x['k_hip_x'], BASE['stab_k_hip'][1]])
    gover = dict(v_cap=x['v_cap']) if x.get('v_cap') else None
    return over, gover
def sample(mu, sd):
    x = {}
    for k, (lo, hi) in SPACE.items():
        if k == 'stop_n': x[k] = mu[k] if RNG.random() < 0.7 else (5 - mu[k]); continue
        if k == 'v_cap':
            if mu[k] is None: x[k] = None if RNG.random() < 0.7 else round(RNG.uniform(lo, hi), 3)
            else: x[k] = None if RNG.random() < 0.2 else round(min(hi, max(lo, RNG.gauss(mu[k], 0.02))), 3)
            continue
        x[k] = round(min(hi, max(lo, RNG.gauss(mu[k], sd * (hi - lo)))), 3)
    return x
if __name__ == '__main__':
    stage = sys.argv[1] if len(sys.argv) > 1 else 'all'
    D_ = done(); seen = {json.dumps(r['x'], sort_keys=True) + r['set'] for r in D_}
    with Pool(NP) as P:
        if stage in ('all', 'lean'):
            for lean in (2.9, 1.5, 2.2, 3.6, 4.5):
                x = dict(X0, lean_per_mps=lean); key = json.dumps(x, sort_keys=True) + 'full'
                if key in seen: continue
                t0 = time.time(); c = evaluate(P, *to_over(x), 'full')
                log(dict(stage='lean', set='full', x=x, c=c, score=score(c), meets=meets(c), t=round(time.time() - t0), at=time.strftime('%H:%M')))
                print('lean', lean, c, score(c), flush=True)
        if stage in ('all', 'cem'):
            gens = int(os.environ.get('GENS', '8')); pop = int(os.environ.get('POP', '10')); topk = int(os.environ.get('TOPK', '2'))
            for g in range(gens):
                F = [r for r in done() if r['set'] == 'full']
                F.sort(key=lambda r: -r['score']); mu = F[0]['x']; sd = max(0.06, 0.18 * (0.8 ** g))
                Q = []
                for i in range(pop):
                    x = sample(mu, sd); t0 = time.time(); c = evaluate(P, *to_over(x), 'quick')
                    rec = dict(stage=f'cem{g}', set='quick', x=x, c=c, score=score(c), t=round(time.time() - t0), at=time.strftime('%H:%M')); log(rec); Q.append(rec)
                    print('q', g, i, score(c), flush=True)
                Q.sort(key=lambda r: -r['score'])
                for rec in Q[:topk]:
                    t0 = time.time(); c = evaluate(P, *to_over(rec['x']), 'full')
                    log(dict(stage=f'cem{g}', set='full', x=rec['x'], c=c, score=score(c), meets=meets(c), t=round(time.time() - t0), at=time.strftime('%H:%M')))
                    print('full', g, c, score(c), meets(c), flush=True)
    print('DONE', flush=True)
