"""Ball-of-foot yaw pivot, sim side (Jaden, 2026-12-14; Craig locked foot pivots, not slower spins, Dec 13 1:17 PM PT: decision L1;
balance-rework phase 4, the pivot contact model). OPT-IN: nothing here runs unless a model root is built with the pivot
(OPT_FOOT_PIVOT=1 in six_foot_optapply.build, or the build command below). Default-off models, controllers and results are unchanged.
Fabricator spec: docs/sim/FOOT_PIVOT_SPEC_2026-12-14.md. MuJoCo ESTIMATES; practice seeds only; no kung fu move is re-timed or redesigned here.

What it adds to each foot (L / R), ESTIMATE geometry:
  <s>_pivot_pad   child body of <s>_foot at the ball of the foot (the forefoot sole centre), carrying a 90 mm diameter tread disc
                  whose underside is flush with the forefoot sole (no change to the sole outline)
  <s>_foot_pivot  yaw hinge (axis z) between the foot and the pad: bearing drag PIVOT['drag_nm'] as joint friction loss, its own range
                  +-PIVOT['range_deg'] (one full turn either way plus 10 deg), its own damping
  <s>_pivot_lock  equality (joint) constraint holding the pivot at 0 deg: the walking lock (spring-engaged index pin), ACTIVE by default,
                  so a pivot model walks as a rigid foot until the controller releases it (set_mode)
Modes (set_mode, runtime): 'lock' (walking; equality on), 'free' (spin; equality off, bearing drag only), 'brake' (equality off,
friction loss = PIVOT['brake_nm'], the controlled-stop brake, sized to the pad's floor friction limit x 1.25, see the spec).
Usage: python3 six_foot_pivot.py build SRC_ROOT OUT_ROOT          (adds the pivot to an existing model root)
       python3 six_foot_pivot.py rig OUT_JSON [SEEDS]              (full-speed spin twist rig, practice seeds, default 0,1,2)"""
import sys, os, json, math
import numpy as np
import mujoco

# Requirement basis (fictional_hw/SUMMARY.md, Dec 13; FICTIONAL_HW_CEILING_2026-12-13.md section 3): spinning heel kick at full speed,
# stance yaw moment / Fz up to 0.53 m at about 1.1 kN -> 0.53 x 1100 x 1.25 = 728.75 N.m, about 730 N.m (lock and structure sizing).
REQ = dict(twist_nm=730.0, mz_over_fz_m=0.53, fz_n=1100.0, margin=1.25, spin_deg=360.0, spin_s=1.0)
PIVOT = dict(pad_r_m=0.045, pad_hh_m=0.0015, drag_nm=2.0, damping=0.05, range_deg=370.0, lock_nm=REQ['twist_nm'],
             brake_nm=62.0, pad_kg=0.30, foot_add_kg=0.68)
# drag 2.0 N.m: crossed-roller bearing + seal drag ESTIMATE; brake 62 N.m = 1.25 x the pad's rim friction limit mu 1.0 x 1.1 kN x 0.045 m
# (49.5 N.m): more brake than the floor can react only spins the pad. Masses: pad body 0.30 kg (tread disc, plate, bearing inner ring share)
# and 0.68 kg on the foot (bearing outer share, housing, index ring, pin, solenoid, encoder, wiring) = 0.98 kg per foot ESTIMATE.

# The lock as a near-hard constraint: MuJoCo's default equality softness scales with the pad's tiny yaw inertia and let the
# pivot creep a full turn at 730 N.m; with these values the creep is 0.013 deg at 730 N.m (rig lock_hold). Pin backlash and
# compliance are not modelled (fabricator bench test B3).
LOCK_SOLREF = [0.002, 1.0]; LOCK_SOLIMP = [0.9999, 0.9999, 0.001, 0.5, 2.0]
def add_pivot(spec, sides='LR'):
    """Add the pad body, pivot hinge and walking lock to each foot of an MjSpec (mass added: PIVOT pad_kg + foot_add_kg per foot)."""
    out = {}
    for s in sides:
        foot = spec.body(s + '_foot'); fb = spec.geom(s + '_sole_fore_bottom')
        x, y = float(fb.pos[0]), float(fb.pos[1]); zb = float(fb.pos[2]) - float(fb.size[2])
        m0 = float(foot.mass); c0 = np.array(foot.ipos, float); add = PIVOT['foot_add_kg']   # foot-side hardware at the ball, 20 mm up
        foot.ipos = (m0 * c0 + add * np.array([x, y, zb + 0.02])) / (m0 + add); foot.mass = m0 + add
        foot.inertia = np.array(foot.inertia, float) + add * 0.0025                              # ESTIMATE (moved ~50 mm from the foot COM)
        pad = foot.add_body(); pad.name = s + '_pivot_pad'; pad.pos = [x, y, zb + PIVOT['pad_hh_m']]
        j = pad.add_joint(); j.name = s + '_foot_pivot'; j.type = mujoco.mjtJoint.mjJNT_HINGE; j.axis = [0, 0, 1]
        j.frictionloss = PIVOT['drag_nm']; j.damping = [PIVOT['damping'], 0.0, 0.0]; j.armature = 0.002
        j.range = [-math.radians(PIVOT['range_deg']), math.radians(PIVOT['range_deg'])]; j.limited = mujoco.mjtLimited.mjLIMITED_TRUE
        g = pad.add_geom(); g.name = s + '_pivot_tread'; g.type = mujoco.mjtGeom.mjGEOM_CYLINDER; g.size = [PIVOT['pad_r_m'], PIVOT['pad_hh_m'], 0]
        g.friction = np.array(fb.friction); g.solref = np.array(fb.solref); g.solimp = np.array(fb.solimp); g.condim = fb.condim
        g.mass = PIVOT['pad_kg']; g.rgba = [0.9, 0.2, 0.2, 1]   # pad mass on the tread geom (inertia from the disc), so it survives to_xml
        e = spec.add_equality(); e.name = s + '_pivot_lock'; e.type = mujoco.mjtEq.mjEQ_JOINT; e.objtype = mujoco.mjtObj.mjOBJ_JOINT
        e.name1 = s + '_foot_pivot'; e.active = True; e.solref = LOCK_SOLREF; e.solimp = LOCK_SOLIMP
        out[s] = dict(ball_xyz=[round(x, 5), round(y, 5), round(zb, 5)], added_kg=PIVOT['pad_kg'] + PIVOT['foot_add_kg'])
    return out

def set_mode(m, d, mode, sides='LR'):
    """'lock' (walking), 'free' (spin) or 'brake' (controlled stop)."""
    for s in sides:
        e = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_EQUALITY, s + '_pivot_lock'); j = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, s + '_foot_pivot')
        d.eq_active[e] = 1 if mode == 'lock' else 0
        m.dof_frictionloss[m.jnt_dofadr[j]] = PIVOT['brake_nm'] if mode == 'brake' else PIVOT['drag_nm']

def build(src, out):
    os.makedirs(out + '/clrfull_L', exist_ok=True)
    spec = mujoco.MjSpec.from_file(src + '/clrfull_L/unit1_L.xml'); meta = json.load(open(src + '/clrfull_L/unit1_L.meta.json'))
    mb = float(sum(spec.compile().body_mass)); info = add_pivot(spec); m = spec.compile(); ma = float(sum(m.body_mass))
    meta.setdefault('six_foot_L', {})['foot_pivot'] = dict(pivot=PIVOT, req=REQ, feet=info, before_kg=mb, total_kg=ma)
    open(out + '/clrfull_L/unit1_L.xml', 'w').write(spec.to_xml()); json.dump(meta, open(out + '/clrfull_L/unit1_L.meta.json', 'w'), indent=1)
    return dict(out=out, before_kg=round(mb, 4), total_kg=round(ma, 4), delta_kg=round(ma - mb, 4), feet=info, neq=int(m.neq), nv=int(m.nv))

# ---- full-speed spin twist rig (component test, not a closed-loop kick) ----
# A 1.1 kN load column on a world yaw hinge ("drive") and a vertical slide stands on one pivot pad; the drive position servo follows the
# spinning heel kick's stance-foot turn at FULL speed (360 deg in 1.0 s, quintic, peak 11.78 rad/s; no slow-down). Only the tread touches
# the floor (ball-of-foot stance, heel up). Cases: 'lock' = today's rigid foot (the pad must scrub round on the floor), 'free' = pivot
# released. Column yaw inertia 4 kg.m2 ESTIMATE (standing robot). Reported: the floor's yaw moment on the tread about the pivot
# axis (from the contact forces), the tread's slip on the floor, the pivot travel. Practice seeds jitter floor friction (x0.8-1.2) and load (x0.95-1.05) with numpy default_rng(seed); no held-out set exists here.
RIG = '''<mujoco><option timestep="0.001" cone="elliptic" integrator="implicitfast"/>
<worldbody><geom name="floor" type="plane" size="2 2 0.1" friction="{mu} 0.005 0.0001" condim="3"/>
<body name="load" pos="0 0 {z0}"><joint name="lift" type="slide" axis="0 0 1" damping="200"/><joint name="drive" type="hinge" axis="0 0 1"/>
<inertial pos="0 0 0" mass="{mass}" diaginertia="4 4 4"/>
<body name="pad" pos="0 0 -0.0015"><joint name="pivot" type="hinge" axis="0 0 1" frictionloss="{drag}" damping="{damp}" armature="0.002"/>
<inertial pos="0 0 0" mass="{padkg}" diaginertia="1.6e-4 1.6e-4 3e-4"/>
<geom name="tread" type="cylinder" size="{r} 0.0015" friction="{mu} 0.005 0.0001" condim="3" solref="0.0354037 1"/></body></body></worldbody>
<equality><joint name="lock" joint1="pivot" active="{lock}" solref="0.002 1" solimp="0.9999 0.9999 0.001"/>{weld}</equality>
<actuator><position name="drv" joint="drive" kp="60000" kv="600" forcelimited="true" forcerange="-3000 3000"/>
<motor name="tq" joint="drive" gear="1" ctrllimited="false"/></actuator></mujoco>'''
def quintic(t, T):
    u = min(max(t / T, 0.0), 1.0); return 10 * u ** 3 - 15 * u ** 4 + 6 * u ** 5
def rig_case(seed, case):
    rng = np.random.default_rng(seed); mu = 1.0 * rng.uniform(0.8, 1.2); fz = REQ['fz_n'] * rng.uniform(0.95, 1.05)
    xml = RIG.format(mu=mu, z0=0.0031, mass=fz / 9.81 - PIVOT['pad_kg'], drag=PIVOT['drag_nm'], damp=PIVOT['damping'], padkg=PIVOT['pad_kg'],
                     r=PIVOT['pad_r_m'], lock='true' if case == 'lock' else 'false', weld='')
    m = mujoco.MjModel.from_xml_string(xml); d = mujoco.MjData(m)
    jd, jp = m.joint('drive').qposadr[0], m.joint('pivot').qposadr[0]; T0, T = 0.3, REQ['spin_s']; th = math.radians(REQ['spin_deg'])
    tau, fzs = [], []; pb = m.body('pad').id
    while d.time < T0 + T + 0.2:
        d.ctrl[0] = th * quintic(d.time - T0, T); mujoco.mj_step(m, d)
        if T0 <= d.time <= T0 + T:
            f6 = np.zeros(6); fz_ = 0.0; mz = 0.0
            for i in range(d.ncon):
                c = d.contact[i]; mujoco.mj_contactForce(m, d, i, f6); fz_ += f6[0]
                fw = c.frame.reshape(3, 3).T @ f6[:3]; r = c.pos - d.xpos[pb]; mz += r[0] * fw[1] - r[1] * fw[0]
            tau.append(mz); fzs.append(fz_)
    pad_turn = math.degrees(d.qpos[jd] + d.qpos[jp]); body_turn = math.degrees(d.qpos[jd])
    return dict(seed=seed, case=case, mu=round(mu, 4), fz_n=round(float(np.mean(fzs)), 1), body_turn_deg=round(body_turn, 2),
                pad_slip_deg=round(pad_turn, 2), pivot_deg=round(math.degrees(d.qpos[jp]), 2),
                floor_mz_peak_nm=round(float(np.max(np.abs(tau))), 2), floor_mz_rms_nm=round(float(np.sqrt(np.mean(np.square(tau)))), 2),
                floor_limit_nm=round(mu * float(np.mean(fzs)) * PIVOT['pad_r_m'], 2))
def lock_hold(seed, nm=REQ['twist_nm']):
    """Pad welded to the floor, lock on, a motor twists the column to nm (ramp 0.2 s, hold 0.3 s): pivot creep at the 730 N.m sizing."""
    xml = RIG.format(mu=1.0, z0=0.0031, mass=REQ['fz_n'] / 9.81 - PIVOT['pad_kg'], drag=PIVOT['drag_nm'], damp=PIVOT['damping'], padkg=PIVOT['pad_kg'],
                     r=PIVOT['pad_r_m'], lock='true', weld='<weld body1="pad"/>')
    m = mujoco.MjModel.from_xml_string(xml); m.actuator_gainprm[0, 0] = 0; m.actuator_biasprm[0, :3] = 0; d = mujoco.MjData(m)
    jp = m.joint('pivot').qposadr[0]; mx = 0.0
    while d.time < 0.5:
        d.ctrl[1] = nm * min(d.time / 0.2, 1.0); mujoco.mj_step(m, d); mx = max(mx, abs(math.degrees(d.qpos[jp])))
    return dict(seed=seed, case='lock_hold', twist_nm=nm, pivot_creep_deg=round(mx, 4))
def rig(out_json, seeds=(0, 1, 2)):
    rows = [rig_case(s, c) for s in seeds for c in ('lock', 'free')] + [lock_hold(0)]
    json.dump(dict(req=REQ, pivot=PIVOT, rows=rows), open(out_json, 'w'), indent=1)
    for r in rows: print(json.dumps(r))
    return rows

if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'build': print(json.dumps(build(sys.argv[2], sys.argv[3]), indent=1))
    elif c == 'rig': rig(sys.argv[2], tuple(int(x) for x in sys.argv[3].split(',')) if len(sys.argv) > 3 else (0, 1, 2))
