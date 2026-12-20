"""Roadmap Step 4: kung fu re-score at the 20/20 (100/100 per form) bar under the new harness physics (Jaden, 2026-12-18).

Physics under test (committed harness sim/mujoco/kungfu_zerofall.py, unchanged):
  eab1314 compliant 2 mm Dragon Skin 10 skin (sole pad + joint sleeves), seed11 as the 20th practice perturbation,
          torque-speed envelope, Dec 16/17 audit fixes and the stricter C10 checks;
  ea87103 body-to-body self-collision (body geoms conaffinity 3, 2 mm skin pad solref, parent-child + socket excludes);
  bfa4a4c 11 deg outward shoulder roll in the start pose.
The kung fu controller and every move definition are used exactly as committed (no rebuild, no retune: that is Step 5).

Targets
  six-foot L reference: the kung fu harness reads its five weight models m104-m109 from out-of-repo folders
    (MODELS in kungfu_zerofall.py). Those folders are not on this box, so the reference run uses the repo six-foot L
    Scenario C model sim/mujoco/models/six_foot_L_scenarioC/clrfull_L (98.74 kg, ESTIMATE), the same root the Step 2 and
    Step 3 roadmap work uses, put through the harness build() unchanged. Override with STEP4_REF_ROOT=<dir containing
    clrfull_L/unit1_L.xml> if the m104-m109 roots are restored.
  12 core parametric variants of sim/mujoco/fullsize_parametric.py (FS-S/M/L and FS-HD-S/M/L, male and female).

Parametric adaptation (same harness build, same controller, same C1-C10 rubric; only size-dependent constants scale):
  * the variant XML from fullsize_parametric.build_xml() (with its own self-collision setup) goes through the harness
    build(): ceiling sole plates on yaw pivots, rigid toes / wrists / forearm rolls, unlimited joint ranges;
  * ceiling sole plate 0.40 x 0.22 m, its +30 mm forward offset, plate mass and inertia, and the harness sole pad
    stiffness scale with the variant sole-to-crown ratio s (lengths x s, mass x s^3, inertia x s^5);
  * 2 mm Dragon Skin 10 joint sleeves: sleeve radius x s (HD: skin thickness 5 mm instead of 2 mm);
  * absolute height thresholds of the rubric scale with s: C1 pelvis floor 0.538 m, early-stop pelvis 0.35 m,
    swing-foot lift 0.06 m; forces that are absolute in the harness (15 N / 30 N / 60 N contact sensing, 20 N non-foot
    contact, 30 N contact floor) scale with the weight ratio s^3.
  * fictional-ceiling torque / speed rows (C6) stay the six-foot L rows for every variant (no per-size ceiling exists).

Harness fix applied at run time only: eab1314 inserted `fcb = ...; L['fc'] = []` in run() before `m` and `L` exist, so
every committed run raises UnboundLocalError (evaluate() then records clean=False, fall=True). The script moves that one
statement to just after L is created; nothing else in run() changes and the harness file is not edited.

Self-collision logging: body-to-body contacts (neither geom is the floor) are counted every control tick.

All caches go to STEP4_CACHE (default /tmp/unit1_roadmap_step4), outside the repo. Practice perturbations only.
Every number is a MuJoCo ESTIMATE.

  python3 roadmap_step4_kf_rescore.py run OUT.jsonl [N_PERTURBATIONS] [PROCS]   score all targets x 11 forms x N runs
  python3 roadmap_step4_kf_rescore.py summarize OUT.jsonl OUT.json               aggregate per target and per form
"""
import os, sys, json, math, time, shutil, inspect, tempfile, fcntl
for _v in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ.setdefault(_v, '1')
import numpy as np, mujoco

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
CACHE = os.environ.get('STEP4_CACHE', os.path.join(tempfile.gettempdir(), 'unit1_roadmap_step4'))
os.environ['KF_CACHE'] = os.path.join(CACHE, 'kf')
os.environ['FULLSIZE_CACHE'] = os.path.join(CACHE, 'fs')
import kungfu_zerofall as kf
import fullsize_parametric as fp

FORMS = ['horse_stance', 'inward_block', 'low_block', 'straight_punch', 'crane_stance', 'rising_block',
         'punch_combo', 'roundhouse', 'low_sweep', 'spinning_heel_kick', 'jump_kick']
REF_XML = os.path.join(HERE, 'models', 'six_foot_L_scenarioC', 'clrfull_L', 'unit1_L.xml')

# ------------------------------------------------------------------------------------------------ runtime harness fix
def fix_run():
    src = inspect.getsource(kf.run)
    bad = "    fcb = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, D['form_check']['body']) if D.get('form_check') else None; L['fc'] = []\n"
    anchor = "    for b in sbodies: L['sb'][b] = []\n"
    if bad in src and src.index(bad) < src.index(anchor):
        src = src.replace(bad, '').replace(anchor, anchor + bad)
        exec(compile(src, 'kungfu_zerofall.run(step4 init-order fix)', 'exec'), kf.__dict__)
        return True
    return False
ORIG_RUN = inspect.getsource(kf.run); ORIG_CRIT = inspect.getsource(kf.criteria)
FIX_APPLIED = fix_run()
FIXED_RUN = ORIG_RUN
if FIX_APPLIED:
    _bad = "    fcb = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, D['form_check']['body']) if D.get('form_check') else None; L['fc'] = []\n"
    _anchor = "    for b in sbodies: L['sb'][b] = []\n"
    FIXED_RUN = ORIG_RUN.replace(_bad, '').replace(_anchor, _anchor + _bad)

# ------------------------------------------------------------------------------------------------ self-collision logging
SC = dict(on=False, ticks=0, ticks_hit=0, contacts=0, pairs={}, max_pen=0.0, al_min=(1e9, None, 0))
_step = mujoco.mj_step
def _log_step(m, d, *a, **k):
    _step(m, d, *a, **k)
    if not SC['on'] or abs(d.time / kf.DT - round(d.time / kf.DT)) > 1e-6: return
    # count once per control tick (mj_step runs CDT/DT physics steps per tick): only on the last physics step of a tick
    if round(d.time / kf.DT) % max(1, int(round(kf.CDT / kf.DT))) != 0: return
    SC['ticks'] += 1; hit = 0
    for c in range(d.ncon):
        con = d.contact[c]; g1, g2 = con.geom1, con.geom2
        if m.geom_bodyid[g1] == 0 or m.geom_bodyid[g2] == 0: continue
        hit += 1; SC['contacts'] += 1
        b1 = mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_BODY, m.geom_bodyid[g1]); b2 = mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_BODY, m.geom_bodyid[g2])
        key = '-'.join(sorted((b1, b2))); SC['pairs'][key] = SC['pairs'].get(key, 0) + 1
        SC['max_pen'] = max(SC['max_pen'], -float(con.dist))
    if hit: SC['ticks_hit'] += 1
    if SC['ticks'] % 10 == 1:   # arm-leg clearance sample every 10 control ticks (Step 3 metric, fullsize_parametric.arm_leg_clearance)
        dist, pair = fp.arm_leg_clearance(m, d)
        if dist < SC['al_min'][0]: SC['al_min'] = (float(dist), pair, SC['ticks'])
mujoco.mj_step = _log_step

def arm_leg_pairs(pairs):
    arm = ('upper_arm', 'forearm', 'hand'); leg = ('thigh', 'shank', 'pelvis', 'plate', 'foot', 'toe')
    out = {}
    for k, v in (pairs or {}).items():
        a, b = k.split('-', 1)
        if (any(x in a for x in arm) and any(x in b for x in leg)) or (any(x in b for x in arm) and any(x in a for x in leg)): out[k] = v
    return out

# ------------------------------------------------------------------------------------------------ targets
def ref_extent():
    return fp.ref().sole_to_crown_mm

def targets():
    out = [('six_foot_L_ref', None)]
    for h, t, s in fp.CORE: out.append((fp.variant_name(h, t, s), (h, t, s)))
    return out

def source_root(name, spec):
    """Directory with clrfull_L/unit1_L.xml (+ meta) that the harness build() reads."""
    os.makedirs(CACHE, exist_ok=True)
    with open(os.path.join(CACHE, 'build.lock'), 'w') as lk:   # one builder at a time: workers share the cache files
        fcntl.flock(lk, fcntl.LOCK_EX)
        try:
            root = _source_root(name, spec)
            if spec is not None:
                S = Scale(); S.s = extent_mm(os.path.join(root, 'clrfull_L', 'unit1_L.xml')) / extent_mm(REF_XML); S.hd = spec[1] == 'hd'
                adapt_built(name, S)
            return root
        finally: fcntl.flock(lk, fcntl.LOCK_UN)

def _source_root(name, spec):
    root = os.path.join(CACHE, 'src', name); dst = os.path.join(root, 'clrfull_L'); os.makedirs(dst, exist_ok=True)
    if spec is None:
        src_dir = os.environ.get('STEP4_REF_ROOT')
        xml = os.path.join(src_dir, 'clrfull_L', 'unit1_L.xml') if src_dir else REF_XML
        shutil.copy(xml, os.path.join(dst, 'unit1_L.xml'))
    else:
        x, _ = fp.build_xml(*spec)
        open(os.path.join(dst, 'unit1_L.xml'), 'w').write(x)
    shutil.copy(REF_XML.replace('.xml', '.meta.json'), os.path.join(dst, 'unit1_L.meta.json'))
    kf.MODELS[name] = root
    kf.build(name)
    return root

def extent_mm(xml):
    m = mujoco.MjModel.from_xml_path(xml); d = mujoco.MjData(m); mujoco.mj_forward(m, d)
    lo, hi = fp.vertical_extent(m, d); return (hi - lo) * 1000.0

class Scale:
    pass

def prepare(name, spec):
    """Build the kung fu model for one target and install the size scaling. Returns dict of scale info."""
    root = os.path.join(CACHE, 'src', name)
    source_root(name, spec); kf.MODELS[name] = root
    S = Scale(); S.name = name
    src_xml = os.path.join(root, 'clrfull_L', 'unit1_L.xml')
    S.s = 1.0 if spec is None else extent_mm(src_xml) / extent_mm(REF_XML)
    S.hd = bool(spec is not None and spec[1] == 'hd')
    return S

def adapt_built(name, S):
    path = '%s/%s_kfpiv2_skin%s.xml' % (kf.CACHE, name, '_sc' if kf.SELF_COLLIDE else '')
    s = S.s; t_skin = 0.005 if S.hd else kf.SKIN_T_M
    tc = kf.SKIN_ALPHA / math.sqrt(kf.SKIN_E_SOLE * (2 * kf.HL * s) * (2 * kf.HW * s) / kf.SKIN_T_M)
    import xml.etree.ElementTree as ET
    tree = ET.parse(path); r_ = tree.getroot()
    f = lambda v: ' '.join('%.7g' % x for x in v)
    for g in r_.iter('geom'):
        if g.get('name') in ('L_ceil_sole', 'R_ceil_sole'):
            g.set('size', f([BASE['HL'] * s, BASE['HW'] * s, 0.0075 * s])); g.set('pos', f([0, 0, 0.0075 * s])); g.set('solref', '%.7g %g' % (tc, kf.SKIN_SOLE_ZETA))
    for b in r_.iter('body'):
        if b.get('name') in ('L_plate', 'R_plate'):
            side = b.get('name')[0]
            fg = next(g for g in r_.iter('geom') if g.get('name') == side + '_foot_col0')
            gp = [float(x) for x in fg.get('pos', '0 0 0').split()]; gs = [float(x) for x in fg.get('size').split()]
            b.set('pos', f([gp[0] + 0.03 * s, gp[1], gp[2] - gs[2]]))
            for ine in b.findall('inertial'):
                ine.set('pos', f([0, 0, 0.0075 * s])); ine.set('mass', '%.7g' % (0.49 * s ** 3)); ine.set('diaginertia', f(np.array([0.002, 0.007, 0.008]) * s ** 5))
    for t in r_.iter('fixed'):
        nm = t.get('name') or ''
        if not nm.endswith('_skin'): continue
        jj = nm[2:-5]
        if jj not in kf.SKIN_JOINTS: continue
        stem, kind, frac = kf.SKIN_JOINTS[jj]
        rr = kf.SKIN_R_SMALL_MM[stem] / 1000.0 * kf.SKIN_SIX_K * s
        k = (kf.SKIN_E_STRETCH * math.pi * rr ** 2 * t_skin / 2) if kind == 'bend' else (kf.SKIN_E_STRETCH / 3 * math.pi * rr ** 2 * t_skin)
        k *= frac; t.set('stiffness', '%.7g' % k); t.set('damping', '%.7g' % (kf.SKIN_ETA * k / (2 * math.pi * 1.5)))
    tree.write(path)

# ------------------------------------------------------------------------------------------------ scaled constants
BASE = dict(HL=kf.HL, HW=kf.HW)

def apply_scale(S):
    s = S.s; w = s ** 3
    kf.HL = BASE['HL'] * s; kf.HW = BASE['HW'] * s
    for cls in (kf.Model,):
        if not hasattr(cls, '_pc_orig'): cls._pc_orig = cls.plate_corners
        def pc(self, sd, _o=cls._pc_orig):
            d = self.d; b = self.plate[sd]; R = d.xmat[b].reshape(3, 3); p = d.xpos[b]
            return np.array([p + R @ np.array([sx * kf.HL, sy * kf.HW, 0.0]) for sx in (-1, 1) for sy in (-1, 1)])
        cls.plate_corners = pc
    src = FIXED_RUN
    rep = [('> 15.0 or phase', '> %r or phase' % (15.0 * w)), ("fz['R'] > 30.0", "fz['R'] > %r" % (30.0 * w)),
           ('fz[s] > 60.0', 'fz[s] > %r' % (60.0 * w)), ("F['L'][2] > 15, F['R'][2] > 15", "F['L'][2] > %r, F['R'][2] > %r" % (15.0 * w, 15.0 * w)),
           ("F[s][2] > 15", "F[s][2] > %r" % (15.0 * w)), ('> 50: land_t', '> %r: land_t' % (50.0 * w)),
           ('d.xpos[P.pelvis][2] < 0.35', 'd.xpos[P.pelvis][2] < %r' % (0.35 * s)),
           ("lh = float(os.environ.get('KF_LIFT_H', '0.06'))", "lh = float(os.environ.get('KF_LIFT_H', %r))" % (0.06 * s))]
    new = src
    for a, b in rep:
        if s != 1.0:
            assert a in new, a; new = new.replace(a, b)
    exec(compile(new, 'kungfu_zerofall.run(step4 scaled)', 'exec'), kf.__dict__)
    csrc = ORIG_CRIT
    new = csrc
    if s != 1.0:
        assert '(pz < 0.538)' in new and '> 20, CDT' in new
        new = new.replace('(pz < 0.538)', '(pz < %r)' % (0.538 * s)).replace('> 20, CDT', '> %r, CDT' % (20.0 * w))
    exec(compile(new, 'kungfu_zerofall.criteria(step4 scaled)', 'exec'), kf.__dict__)


# ------------------------------------------------------------------------------------------------ summary
CRIT = ['C%d' % k for k in range(1, 11)]

def summarize(inp, out=None):
    rows = [json.loads(l) for l in open(inp) if l.strip()]
    names = [n for n, _ in targets()]
    res = dict(label='MuJoCo ESTIMATE; practice perturbations only', runs=len(rows), errors=sum('err' in r for r in rows), targets={})
    for n in names:
        R = [r for r in rows if r.get('target') == n]
        if not R: continue
        T = dict(mass_kg=next((r.get('mass_kg') for r in R if r.get('mass_kg')), None), scale=next((r.get('scale') for r in R if r.get('scale')), None), forms={}, runs=len(R), clean=sum(bool(r.get('clean')) for r in R),
                 falls=sum(bool(r.get('fall')) for r in R))
        for mv in FORMS:
            F = [r for r in R if r.get('move') == mv]
            if not F: continue
            fails = {c: sum(1 for r in F if not r.get(c, False)) for c in CRIT}
            c6 = {}; pairs = {}; c1 = {}
            for r in F:
                for w in r.get('C6_why', []) or []:
                    w = w.split(':saturation')[0]
                    c6[w] = c6.get(w, 0) + 1
                for w in r.get('C1_why', []) or []: c1[w] = c1.get(w, 0) + 1
                for k, v in (r.get('self_pairs') or {}).items(): pairs[k] = pairs.get(k, 0) + v
            T['forms'][mv] = dict(runs=len(F), clean=sum(bool(r.get('clean')) for r in F), falls=sum(bool(r.get('fall')) for r in F),
                                  crit_fails={c: v for c, v in fails.items() if v}, c1_why=c1,
                                  c6_why=dict(sorted(c6.items(), key=lambda kv: -kv[1])[:6]),
                                  self_runs=sum(1 for r in F if r.get('self_contacts', 0) > 0),
                                  self_contacts=sum(r.get('self_contacts', 0) for r in F),
                                  self_pairs=dict(sorted(pairs.items(), key=lambda kv: -kv[1])[:5]),
                                  self_max_pen_mm=max([r.get('self_max_pen_mm', 0) for r in F] or [0]),
                                  errors=sum('err' in r for r in F))
        T['forms_20_20'] = sum(1 for f in T['forms'].values() if f['clean'] == f['runs'] == 20)
        T['self_runs'] = sum(1 for r in R if r.get('self_contacts', 0) > 0)
        res['targets'][n] = T
    if out: json.dump(res, open(out, 'w'), indent=1)
    for n, T in res['targets'].items():
        print('%-16s mass %6.2f  clean %3d/%3d  falls %3d  forms 20/20: %d/%d  self-contact runs %d' % (n, T['mass_kg'] or 0, T['clean'], T['runs'], T['falls'], T['forms_20_20'], len(T['forms']), T['self_runs']))
        for mv, f in T['forms'].items():
            print('    %-20s clean %2d/%2d falls %2d  fails %s  C6 %s  self runs %d contacts %d %s' % (mv, f['clean'], f['runs'], f['falls'], f['crit_fails'], list(f['c6_why'].items())[:3], f['self_runs'], f['self_contacts'], list(f['self_pairs'].items())[:3]))
    return res

# ------------------------------------------------------------------------------------------------ jobs
_CUR = {}
def evaluate(job):
    name, spec, mv, rn = job
    try:
        if _CUR.get('name') != name:
            S = prepare(name, spec); apply_scale(S); _CUR.update(name=name, S=S)
        S = _CUR['S']
        for k in ('ticks', 'ticks_hit', 'contacts'): SC[k] = 0
        SC['al_min'] = (1e9, None, 0)
        SC['pairs'] = {}; SC['max_pen'] = 0.0; SC['on'] = True
        t0 = time.time()
        r = kf.run(name, mv, rn, dict(kf.RUNS)[rn])
        SC['on'] = False
        r['sec'] = round(time.time() - t0, 1)
        r['target'] = name; r['scale'] = round(S.s, 5)
        r['self_contacts'] = SC['contacts']; r['self_ticks_hit'] = SC['ticks_hit']; r['self_ticks'] = SC['ticks']
        r['self_pairs'] = dict(sorted(SC['pairs'].items(), key=lambda kv: -kv[1])[:8]); r['self_max_pen_mm'] = round(1000 * SC['max_pen'], 2)
        alp = arm_leg_pairs(SC['pairs']); r['arm_leg_contacts'] = sum(alp.values()); r['arm_leg_pairs'] = dict(sorted(alp.items(), key=lambda kv: -kv[1])[:5])
        r['arm_leg_min_mm'] = round(1000 * SC['al_min'][0], 2) if SC['al_min'][1] else None; r['arm_leg_min_pair'] = SC['al_min'][1]
        return r
    except Exception:
        import traceback
        SC['on'] = False
        return dict(target=name, move=mv, run=rn, clean=False, fall=True, err=traceback.format_exc()[-800:])

def run_all(out, npert=20, procs=8):
    names = [r[0] for r in kf.RUNS][:npert]
    jobs = [(n, sp, mv, rn) for n, sp in targets() for mv in FORMS for rn in names]
    only = os.environ.get('STEP4_TARGETS')   # optional comma list, to run the planned matrix in per-target batches
    if only: jobs = [j for j in jobs if j[0] in only.split(',')]
    done = set()
    if os.path.exists(out):   # resume: skip rows already written (errors are retried)
        keep = []
        for l in open(out):
            if not l.strip(): continue
            try: r = json.loads(l)
            except ValueError: continue   # partial line from an interrupted write
            if 'err' in r: continue
            done.add((r.get('target'), r.get('move'), r.get('run'))); keep.append(l if l.endswith('\n') else l + '\n')
        open(out, 'w').writelines(keep)
    jobs = [j for j in jobs if (j[0], j[2], j[3]) not in done]
    print('jobs to run', len(jobs), 'already done', len(done), flush=True)
    jobs.sort(key=lambda j: [n for n, _ in targets()].index(j[0]))
    import multiprocessing as mp
    t0 = time.time()
    with mp.get_context('spawn').Pool(procs) as pool, open(out, 'a') as fo:
        for i, r in enumerate(pool.imap_unordered(evaluate, jobs, chunksize=1)):
            fo.write(json.dumps(r, default=float) + '\n'); fo.flush()
            if i % 50 == 0: print(i + 1, '/', len(jobs), round(time.time() - t0), 's', flush=True)
    print('done', len(jobs), 'runs', round(time.time() - t0), 's', 'fix_applied', FIX_APPLIED)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'run':
        run_all(a[1], int(a[2]) if len(a) > 2 else 20, int(a[3]) if len(a) > 3 else 8)
    elif a[0] == 'summarize':
        summarize(a[1], a[2] if len(a) > 2 else None)
    else:
        print(__doc__)
