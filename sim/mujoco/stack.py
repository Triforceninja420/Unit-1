"""Stacked speed search at S (stock ankle): long step + fast cadence + knee spring + retuned gains."""
import sys, json, math, random, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)   # repo copy: was sys.path.insert(0,'/workspace/walkctl/work'); sys.path.insert(0,'/workspace/walkctl/repo/sim/mujoco')
import numpy as np, mujoco
from multiprocessing import Pool
from try1 import mk, walk_steps
import dcm_walk as DW
SIZE=os.environ.get('SIZE','S')
STRUCT=('fb','knee_nom','knee_min','kv','z_ramp','step_fb','swing_id','tstart')
def set_knee(r,T):
    for s in 'LR':
        j=mujoco.mj_name2id(r.m,mujoco.mjtObj.mjOBJ_JOINT,f'{s}_knee'); a=r.m.jnt_qposadr[j]
        r.m.jnt_stiffness[j]*= T/0.95 if r.m.jnt_stiffness[j]>0 else 0
def run(L,tss,tds,p,kneeT,n=10,steps=None,on_step=None):
    r=mk(SIZE,os.environ.get('ANK','stock')); set_knee(r,kneeT); DW.set_leg_damping(r,p.get('kv',{}))
    W=DW.Walker(r,p); W.settle()
    st=steps or walk_steps(r,n,L,tss,tds)
    cb=None
    if on_step:
        bounds=np.cumsum([s['t_ss']+s['t_ds'] for s in st])+p.get('tstart',0.4)
        def cb(t):
            k=int(np.searchsorted(bounds,t)); on_step(W,min(k,len(st)-1))
    log,fell=W.run(st,t_start=p.get('tstart',0.4),on_tick=cb)
    return r,W,log,bool(fell) or lost_support(r,log)
def lost_support(r,log):
    # feet carry < 30% of the weight for > 0.1 s: the body is resting on something else (knees, shins, pod)
    ff=np.array(log['ff']).sum(1); mg=float(r.m.body_subtreemass[1])*9.81
    low=ff<0.3*mg; run=0
    for x in low:
        run=run+1 if x else 0
        if run>=10: return True
    return False
def speed(W,log,fell,p):
    ev=[e[0] for e in W.events]
    if fell or len(ev)<2: return 0.0
    t=np.array(log['t'])-log['t'][0]; com=log['com']
    i0=np.searchsorted(t,p.get('tstart',0.4)); i1=min(len(t)-1,np.searchsorted(t,ev[-1]))
    return float((com[i1,0]-com[i0,0])/max(t[i1]-t[i0],1e-3))
def diag(r,W,log,fell):
    q=np.array(log['q']); qd=np.array(log['qd']); tau=np.array(log['tau']); n=len(q)
    sl=slice(max(0,n-250),n) if fell else slice(0,n)
    o={}
    for j in ('hip_pitch','knee','ankle_pitch','hip_roll','ankle_roll'):
        ii=[r.idx[f'{s}_{j}'] for s in 'LR']; w0=r.w0[ii[0]]; st=r.stall[ii[0]]
        mot=(tau[sl][:,ii]*qd[sl][:,ii])>0; av=st*np.clip(1-np.abs(qd[sl][:,ii])/w0,0,1)
        u=np.where(mot,np.abs(tau[sl][:,ii])/np.maximum(av,1e-6),np.abs(tau[sl][:,ii])/st)
        o[j]=round(float((u>0.97).mean()),3)
    ia=[r.idx[f'{s}_ankle_pitch'] for s in 'LR']
    o['dorsi_stop']=round(float((q[sl][:,ia]<r.lo[ia[0]]+math.radians(1)).mean()),3)
    xe=np.array(log['xi'])-np.array(log['xi_ref'])
    o['dcm_err_max_mm']=round(float(np.abs(xe[sl,0]).max()*1000),1)
    ff=np.array(log['ff']); o['both_loaded']=round(float(((ff[sl,0]>0.1)&(ff[sl,1]>0.1)).mean()),3)
    o['tilt_max']=round(float(np.max(log['tilt'])),1)
    return o
def job(a):
    L,tss,tds,p,kT=a
    try:
        r,W,log,fell=run(L,tss,tds,p,kT)
        sp=speed(W,log,fell,p)
        return dict(L=L,tss=tss,tds=tds,p=p,kneeT=kT,fell=bool(fell),land=len(W.events),sp=round(sp,3),diag=diag(r,W,log,fell))
    except Exception as e:
        return dict(L=L,tss=tss,tds=tds,p=p,kneeT=kT,fell=True,land=0,sp=0.0,err=str(e)[:100])
def score(e): return e['sp']+(0 if not e['fell'] else -1+0.02*e['land'])
def mutate(rng,p,fix=None):
    q=json.loads(json.dumps(p))
    for k in ('k_adm',):
        q[k]=[min(-0.02,v*math.exp(rng.gauss(0,0.3))) for v in q[k]]
    for k,lo,hi in (('adm_tau',0.005,0.15),('adm_lim',0.01,0.08),('step_gain',0,1.5),('freeze',0.4,0.85),('lift',0.01,0.04),
                    ('land_ph',0.7,1.0),('hip_d',0,0.2),('k_xi',0.5,8),('swing_world',0,1),('press',0,0.006),('e_max',0.01,0.1)):
        if rng.random()<0.4: q[k]=float(np.clip(q.get(k,0.0)*math.exp(rng.gauss(0,0.3))+rng.gauss(0,0.05*(hi-lo)),lo,hi))
    if os.environ.get('HEEL'):
        if rng.random()<0.5: q['heel_deg']=float(np.clip(q.get('heel_deg',10)+rng.gauss(0,4),0,30))
        if rng.random()<0.4: q['heel_t']=float(np.clip(q.get('heel_t',0.15)*math.exp(rng.gauss(0,0.3)),0.05,0.3))
        if rng.random()<0.3: q['heel_dx']=float(np.clip(q.get('heel_dx',0.03)*math.exp(rng.gauss(0,0.3)),0.005,0.05))
        if rng.random()<0.3: q['heel_pre']=float(np.clip(q.get('heel_pre',0.0)+rng.gauss(0,0.03),0,0.12))
        if rng.random()<0.3: q['heel_ret']=float(np.clip(q.get('heel_ret',0.3)*math.exp(rng.gauss(0,0.3)),0.1,0.6))
    if os.environ.get('ROLL'):
        if rng.random()<0.4: q['strike_deg']=float(np.clip(q.get('strike_deg',5)+rng.gauss(0,3),0,20))
        if rng.random()<0.3: q['strike_ph']=float(np.clip(q.get('strike_ph',0.6)+rng.gauss(0,0.1),0.3,0.9))
        if rng.random()<0.3: q['flat_t']=float(np.clip(q.get('flat_t',0.08)*math.exp(rng.gauss(0,0.3)),0.02,0.25))
        if rng.random()<0.3: q['clear_deg']=float(np.clip(q.get('clear_deg',5)+rng.gauss(0,3),0,20))
        if rng.random()<0.3: q['k_ank_roll']=float(np.clip(q.get('k_ank_roll',0)+rng.gauss(0,2),-10,10))
        if rng.random()<0.4: q['push_deg']=float(np.clip(q.get('push_deg',5)+rng.gauss(0,3),0,20))
        if rng.random()<0.3: q['roll']=[float(np.clip(q['roll'][0]+rng.gauss(0,0.004),-0.025,0.01)),float(np.clip(q['roll'][1]+rng.gauss(0,0.004),0,0.035))]
    if os.environ.get('HUMAN'):
        for k,sd,lo,hi in (('swing_knee_deg',6,0,45),('pelvis_yaw_deg',1.5,-2,8),('pelvis_drop_deg',0.8,-3,5),('arm_amp_deg',3,0,20),
                           ('elbow_deg',4,0,30),('lean_per_mps',3,0,20),('torso_yaw_deg',1.5,0,8)):
            if rng.random()<0.25: q[k]=float(np.clip(q.get(k,0.0)+rng.gauss(0,sd),lo,hi))
    if rng.random()<0.3 and not os.environ.get('ROLL'): q['roll']=[float(np.clip(v+rng.gauss(0,0.003),0,0.02)) for v in q['roll']]
    if rng.random()<0.3: q['posture']=[float(np.clip(v+rng.gauss(0,0.4),0,3)) for v in q['posture']]
    if fix is None:
        if rng.random()<0.3: q['kv']={k:float(np.clip(v*math.exp(rng.gauss(0,0.3)),0.1,8)) for k,v in q['kv'].items()}
        if rng.random()<0.2: q['knee_nom']=rng.choice([25,30,34,38,42])
        if rng.random()<0.2: q['knee_min']=rng.choice([2,3,6])
        if rng.random()<0.15: q['step_fb']=rng.choice(['cmd','meas'])
        if rng.random()<0.15: q['swing_id']=rng.choice([0,1])
    else:
        for k in STRUCT:
            if k in fix: q[k]=fix[k]
    return q
if __name__=='__main__':
    mode=sys.argv[1]; out=sys.argv[2]; gens=int(sys.argv[3]); pop=int(sys.argv[4]); seed=int(sys.argv[5])
    rng=random.Random(seed)
    _ps=json.load(open(os.path.join(HERE, 'dcm_walk_params.json')))['sizes'][SIZE]; base=_ps['geared']['walk'] if os.environ.get('GEARED') else _ps['walk']
    b=base['ctrl']; fix=None
    if os.environ.get('TDSMAX'): pass
    if mode=='big':  Lr=(0.11,0.14); tr=(0.16,0.25); dr=(0.015,0.04); kTs=[0.0,0.95,1.5]
    elif mode=='cur':
        Lfix=float(sys.argv[6]); tr=(0.15,0.30); dr=(0.015,float(os.environ.get('TDSMAX','0.05'))); kTs=[float(x) for x in os.environ.get('KTS','0,0.95,1.5').split(',')]; Lr=(Lfix,Lfix)
        if len(sys.argv)>7:
            prev=[e for e in json.load(open(sys.argv[7])) if not e['fell']] or sorted(json.load(open(sys.argv[7])),key=lambda e:-e['land'])
            prev.sort(key=lambda e:-e['sp']); b=prev[0]['p']; t0=(prev[0]['tss'],prev[0]['tds'],prev[0]['kneeT'] if prev[0]['kneeT'] in kTs else kTs[0])
        else: t0=(base['t_ss'],base['t_ds'],0.95)
    else:
        big=json.load(open(sys.argv[6])); Lfix=float(sys.argv[7]); b=big['p']; fix=big['p']; kTs=[big['kneeT']]
        Lr=(Lfix,Lfix); tr=(0.15,0.30); dr=(0.015,0.05)
    cands=[]
    if mode=='cur':
        for kT in kTs:
            for kn in ([None] if (len(sys.argv)>7 or os.environ.get('HUMAN')) else [30,34,38]):
                bb=dict(b) if kn is None else dict(b,knee_nom=kn,knee_min=3)
                if os.environ.get('HUMAN'):
                    for hk in ({},{'swing_knee_deg':20},{'swing_knee_deg':20,'pelvis_yaw_deg':4},{'swing_knee_deg':20,'pelvis_yaw_deg':4,'arm_amp_deg':5,'elbow_deg':10,'torso_yaw_deg':3},
                               {'pelvis_yaw_deg':4,'arm_amp_deg':8,'elbow_deg':10,'torso_yaw_deg':3},{'swing_knee_deg':10,'arm_amp_deg':3,'elbow_deg':10,'lean_per_mps':5}):
                        for ka in (0,-5):
                            cands.append((Lfix,t0[0],t0[1],dict(bb,k_ank_roll=ka,**hk),kT))
                elif os.environ.get('ROLL'):
                    for sd in (0,6,12):
                        for pd in (0,6):
                            for hd in (0,10):
                              for ka in (0,-5):
                                cands.append((Lfix,t0[0],max(t0[1],0.04),dict(bb,heel_deg=hd,heel_t=0.08,heel_pre=0.0,strike_deg=sd,flat_t=0.08,clear_deg=5,push_deg=pd,roll=[-0.005,0.015],k_ank_roll=ka),kT))
                elif os.environ.get('HEEL'):
                    for hd in (0,8,16,24):
                        for tds_ in (t0[1],0.06,0.09):
                            cands.append((Lfix,t0[0],tds_,dict(bb,heel_deg=hd,heel_t=max(0.03,tds_),heel_pre=0.0),kT))
                else: cands.append((Lfix,t0[0],t0[1],bb,kT))
    for i in range(pop-len(cands)):
        cands.append((round(rng.uniform(*Lr),4),round(rng.uniform(*tr),3),round(rng.uniform(*dr),3),b if i==0 else mutate(rng,b,fix),rng.choice(kTs)))
    allr=[]
    with Pool(8) as P:
        for g in range(gens):
            res=P.map(job,cands); allr+=res
            res.sort(key=score,reverse=True); top=res[:max(4,pop//5)]
            print(g,[(e['L'],e['tss'],e['tds'],e['kneeT'],e['fell'],e['land'],e['sp']) for e in top[:4]],flush=True)
            json.dump(sorted(allr,key=score,reverse=True)[:40],open(out,'w'),default=float)
            cands=[]
            for i in range(pop):
                e=top[i%len(top)]
                if i<len(top): cands.append((e['L'],e['tss'],e['tds'],e['p'],e['kneeT'])); continue
                L=float(np.clip(e['L']+rng.gauss(0,0.006),*Lr)); tss=float(np.clip(e['tss']+rng.gauss(0,0.015),*tr)); tds=float(np.clip(e['tds']+rng.gauss(0,0.005),*dr))
                kT=e['kneeT'] if rng.random()<0.8 else rng.choice(kTs)
                cands.append((round(L,4),round(tss,3),round(tds,3),mutate(rng,e['p'],fix),kT))
    print('DONE')
