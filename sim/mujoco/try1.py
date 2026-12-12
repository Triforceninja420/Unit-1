import sys, math, json, time, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)   # repo copy: was sys.path.insert(0,'/workspace/walkctl/repo/sim/mujoco')
import numpy as np
from harness import Robot
import dcm_walk as DW

def mk(size, ankle='stock', case='mid'):
    suf='' if case=='mid' else '_'+case
    r=Robot(size, case, xml=os.path.join(os.environ.get('UNIT1_WALKCTL', '/workspace/walkctl'), os.environ.get('MROOT','models2'))+f'/{ankle}/unit1_{size}{suf}.xml')
    if os.environ.get('NOSPRING')!='1': DW.add_thigh_spring(r)
    return r

def walk_steps(r, n, L, T_ss, T_ds, hw=None):
    _,_,feet,_=r.stand_kinematics()
    hw = hw or abs(feet['L'][0][1]-feet['R'][0][1])
    st=[]; side='L'
    for k in range(n):
        dx = L if k==0 else (2*L if k<n-1 else L)
        if k==0: dx=L
        if k==n-1: dx=0.0
        else: dx=L if k==0 else L
        st.append(dict(side=side, dxy=(dx if k<n-1 else 0.0, hw if side=='L' else -hw), yaw=0.0, t_ss=T_ss, t_ds=T_ds))
        side='R' if side=='L' else 'L'
    return st

if __name__=='__main__':
    size=sys.argv[1]; L=float(sys.argv[2]); tss=float(sys.argv[3]); tds=float(sys.argv[4])
    params=json.loads(sys.argv[5]) if len(sys.argv)>5 else {}
    r=mk(size)
    if params.get('kv'): DW.set_leg_damping(r, params['kv'])
    else: DW.set_leg_damping(r, {})
    W=DW.Walker(r, params)
    W.settle()
    t0=time.time()
    log,fell=W.run(walk_steps(r,10,L,tss,tds))
    com=log['com']
    print('fell',fell,'t',round(log['t'][-1],2),'x',round(com[-1,0]-com[0,0],3),'events',len(W.events),'wall',round(time.time()-t0,1))
    tau=np.abs(log['tau']); 
    for j in ['L_ankle_pitch','L_knee','L_hip_pitch','L_hip_roll','L_ankle_roll']:
        i=r.idx[j]; print(j, 'peak',round(tau[:,i].max(),2),'rms',round(np.sqrt((log['tau'][:,i]**2).mean()),2))
