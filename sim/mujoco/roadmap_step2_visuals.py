"""Unit-1 roadmap Step 2 quick-win visuals for the six-foot L (Jaden, 2026-12-18). Read-only on the sim: nothing here
changes a model, controller, default or result. All sim and budget numbers are ESTIMATES.

  python3 roadmap_step2_visuals.py walk OUT_DIR [MODEL_ROOT]
      Renders the flat practice run seed0 with the opt-in compliant-skin walking preset h6_s3_kv16_hy11 on top of
      RETUNE_V4 (six_foot_hipyaw_ctl.battery_v4_skin) to OUT_DIR/six_foot_L_skin_walk_h6_s3_kv16_hy11.{gif,mp4} + a stats JSON.
      MODEL_ROOT default: the repo copy sim/mujoco/models/six_foot_L_scenarioC (98.74 kg scenario C model); the 107.64 kg
      mass-cut model roots of the recorded batteries are local box paths that are not in the repo.
  python3 roadmap_step2_visuals.py slotmap OUT_PNG
      Slot-map diagram from docs/mechanical/SLOT_MAP_6FT_L.md section 3 (joint actuator slots S01-S33 on a body outline)
      plus the slot counts of section 2.
  python3 roadmap_step2_visuals.py mass OUT_PNG
      Mass breakdown by category, 107.64 kg (ESTIMATE): scenario C category split (the light-frame budget behind the repo
      model, 98.74 kg) plus every documented change in docs/overview/FULLSIZE_MASS_BUDGET.md sections 11-23.
"""
import os, sys, json, subprocess
os.environ.setdefault('MUJOCO_GL', 'egl')
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
PRESET = 'h6_s3_kv16_hy11'


def walk(out_dir, model_root=None, every=40, t0=1.2, t1=7.2, fps=25):
    import mujoco
    from PIL import Image, ImageDraw, ImageFont
    import six_foot_hipyaw_ctl as H
    model_root = model_root or os.path.join(HERE, 'models', 'six_foot_L_scenarioC')
    os.environ['SIX_FOOT_MODELS'] = model_root
    os.makedirs(out_dir, exist_ok=True)
    W, Hh = 560, 560
    frames, rows = [], []
    rend = {}
    orig = mujoco.mj_step

    def step(m, d, *a, **k):
        orig(m, d, *a, **k)
        step.n = getattr(step, 'n', 0) + 1
        if step.n % every or not (t0 <= d.time <= t1):
            return
        if rend.get('m') is not m:
            rend['m'] = m
            rend['r'] = mujoco.Renderer(m, height=Hh, width=W)
            cam = mujoco.MjvCamera(); cam.distance = 2.9; cam.azimuth = 70; cam.elevation = -6
            rend['cam'] = cam
            opt = mujoco.MjvOption(); opt.geomgroup[:] = [1, 0, 0, 0, 0, 0]   # solid collision geoms + floor
            rend['opt'] = opt
            # the heel sole cylinder (r 0.442 m rolling-sole contact surface) hides the legs in a side view: hidden for rendering only
            for g in range(m.ngeom):
                if (mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, g) or '').endswith('_sole_heel'):
                    m.geom_rgba[g][3] = 0.0
            rend['pelvis'] = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, 'pelvis')
        c = rend['cam']; p = d.xpos[rend['pelvis']]
        # the model's single light is fixed in the world, so the robot walks out of it: move it along with the pelvis (rendering only)
        m.light_pos[0] = rend.setdefault('l0', m.light_pos[0].copy()) + np.array([p[0] - rend.setdefault('p0', float(p[0])), 0.0, 0.0])
        c.lookat[:] = [p[0], p[1], 0.92]
        rend['r'].update_scene(d, camera=c, scene_option=rend['opt'])
        frames.append(rend['r'].render().copy())
        rows.append((float(d.time), float(p[0]), float(p[2])))
    mujoco.mj_step = step
    out_jsonl = os.path.join(out_dir, 'seed0_row.jsonl')
    if os.path.exists(out_jsonl): os.remove(out_jsonl)
    res = H.battery_v4_skin(out_jsonl, ['seed0'])
    mujoco.mj_step = orig
    mass = float(rend['m'].body_mass.sum())
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 16)
        small = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
    except Exception:
        font = small = ImageFont.load_default()
    ims = []
    x_start = rows[0][1]
    for f, (t, x, z) in zip(frames, rows):
        im = Image.fromarray(f); dr = ImageDraw.Draw(im)
        dr.rectangle([0, 0, W, 62], fill=(18, 22, 30))
        dr.text((10, 5), 'Unit-1 six-foot L walking: preset %s' % PRESET, fill=(255, 255, 255), font=font)
        dr.text((10, 25), 'compliant-skin preset on RETUNE_V4 (opt-in), MuJoCo ESTIMATE', fill=(220, 226, 236), font=small)
        dr.text((10, 43), 'flat practice run seed0  |  scenario C model %.2f kg (ESTIMATE)  |  t = %4.2f s  |  x = %+.2f m' % (mass, t, x - x_start), fill=(200, 210, 225), font=small)
        ims.append(im)
    base = os.path.join(out_dir, 'six_foot_L_skin_walk_%s' % PRESET)
    pal = [im.convert('P', palette=Image.ADAPTIVE, colors=64) for im in ims]
    pal[0].save(base + '.gif', save_all=True, append_images=pal[1:], duration=int(1000 / fps), loop=0, optimize=True)
    tmp = os.path.join(out_dir, '_frames'); os.makedirs(tmp, exist_ok=True)
    for i, im in enumerate(ims): im.save(os.path.join(tmp, 'f%04d.png' % i))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', os.path.join(tmp, 'f%04d.png'),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '23', '-movflags', '+faststart', base + '.mp4'], check=True)
    for fn in os.listdir(tmp): os.remove(os.path.join(tmp, fn))
    os.rmdir(tmp)
    r0 = res[0] if res else {}
    stats = dict(preset=PRESET, tokens=H.retune_v4_skin(), run='seed0', model_root=os.path.relpath(model_root, ROOT),
                 model_mass_kg=round(mass, 3), frames=len(ims), fps=fps, t_window_s=[t0, t1],
                 pelvis_travel_m=round(rows[-1][1] - rows[0][1], 3), pelvis_z_min_m=round(min(r[2] for r in rows), 3),
                 fell=r0.get('fell'), strict=r0.get('strict'), speed_mps=r0.get('sp'), frame_mean=[round(float(f.mean()), 1) for f in frames[::20]])
    print(json.dumps(stats, indent=1))
    return stats


# ------------------------------------------------------------------------------------------------ slot map
# Current six-foot L pick per joint-actuator slot, read from docs/mechanical/SLOT_MAP_6FT_L.md section 3 (status + notes,
# later swaps applied: S06 RS04, S52 13S5P). (slot, joint, count, part)
JOINT_SLOTS = [
    ('S01', 'Hip pitch', 2, 'MyActuator X15-450'), ('S02', 'Hip roll', 2, 'MyActuator X15-450'),
    ('S03', 'Hip yaw', 2, 'RobStride RS04'), ('S04', 'Knee', 2, 'Encos EC-A13720'),
    ('S05', 'Ankle pitch', 2, 'MyActuator X15-450'), ('S06', 'Ankle roll', 2, 'RobStride RS04 + 0.6:1 crank'),
    ('S07', 'Shoulder pitch', 2, 'MyActuator X12-320'), ('S08', 'Shoulder roll', 2, 'RobStride RS04'),
    ('S09', 'Shoulder yaw', 2, 'RobStride RS03'), ('S10', 'Elbow', 2, 'MyActuator X8-90'),
    ('S11', 'Toes (big toe + 4)', 10, 'RobStride RS05'),
    ('S12-S14', 'Finger MCP / PIP / DIP flexion', 24, 'Feetech STS3215-C018'),
    ('S15', 'Finger splay', 8, 'Feetech STS3215-C018'),
    ('S16-S19', 'Thumb CMC / opp. / MCP / IP', 8, 'Feetech STS3215-C018'),
    ('S20', 'Forearm roll', 2, 'RobStride RS05'), ('S21', 'Wrist flexion', 2, 'RobStride RS00'),
    ('S22', 'Wrist deviation', 2, 'RobStride RS00'), ('S23', 'Neck tilt', 1, 'RobStride RS00'),
    ('S24', 'Head yaw', 1, 'RobStride RS05'), ('S25', 'Neck roll', 1, 'RobStride RS00'),
    ('S26', 'Eye gaze (horizontal)', 2, 'Feetech STS3032'), ('S27', 'Jaw', 1, 'RobStride RS05'),
    ('S28', 'Waist yaw', 1, 'RobStride RS03'), ('S29', 'Torso pitch', 1, 'MyActuator X12-320'),
    ('S30', 'Torso roll', 1, 'RobStride RS04'), ('S31', 'Girdle elevation', 2, 'MyActuator X8-90 + spring kit'),
    ('S32', 'Girdle protraction', 2, 'RobStride RS06'), ('S33', 'Knee stage-2 release', 2, 'RobStride RS05'),
]
SYSTEM_SLOTS = [
    ('S34-S46', 'Sensors / vision / audio', 28, 'brow camera, ZED Mini, BNO085 IMU, BMP585 pads, mics ...'),
    ('S47-S51', 'Compute / comms', 20, 'ESP32-S3, 4 x Teensy 4.1 CAN nodes, Jetson Orin Nano Super, SSD, CAN transceivers'),
    ('S52-S68', 'Power / battery', 36, 'S52 13S5P Molicel P50B, JK BMS, GV200 / EV100 contactors, fuses, converters'),
    ('S69-S75', 'Audio / indicators / thermal', 9, 'chest + head speakers, amps, eye LEDs, torso fan; S75 PCM deferred'),
    ('S76-S82', 'Harness / interconnect', 23, '54.6 V main feed, 8 fused branches, 10 CAN buses, E-stop loop, Bowden sheaths'),
]
COUNTS = [('Joint actuator', 91), ('Sensor / vision / audio', 28), ('Compute / comms', 20), ('Power / battery', 36),
          ('Audio / indicators / thermal', 9), ('Harness / interconnect', 23)]


def slotmap(out_png):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch, Circle, Rectangle, Polygon
    fig = plt.figure(figsize=(18, 11), dpi=110, facecolor='white')
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 180); ax.set_ylim(0, 110); ax.axis('off')
    ax.text(90, 106.5, 'Unit-1 six-foot L (1830 mm) slot map: actuator slots S01-S33 and system slots', ha='center', fontsize=20, weight='bold')
    ax.text(90, 103.2, 'Source: docs/mechanical/SLOT_MAP_6FT_L.md sections 2-3 (current picks, later swaps applied). Design spec only; masses and requirements are ESTIMATES.',
            ha='center', fontsize=11, color='#444')
    # body outline (front view), drawing coordinates
    cx = 90
    body = '#dfe6ee'; edge = '#5b6b7c'
    ax.add_patch(FancyBboxPatch((cx - 6, 86), 12, 11, boxstyle='round,pad=0.3,rounding_size=3', fc=body, ec=edge, lw=1.5))   # head
    ax.add_patch(Rectangle((cx - 2.2, 82.5), 4.4, 3.8, fc=body, ec=edge))                                                     # neck
    ax.add_patch(FancyBboxPatch((cx - 13, 58), 26, 25, boxstyle='round,pad=0.2,rounding_size=2', fc=body, ec=edge, lw=1.5))  # torso
    ax.add_patch(FancyBboxPatch((cx - 10, 49), 20, 9, boxstyle='round,pad=0.2,rounding_size=2', fc=body, ec=edge, lw=1.5))   # pelvis
    for s in (-1, 1):
        ax.add_patch(Polygon([(cx + s * 13, 82.5), (cx + s * 19, 80), (cx + s * 18, 74), (cx + s * 13, 75)], fc=body, ec=edge))  # girdle
        ax.add_patch(FancyBboxPatch((cx + s * 19 - 2.5, 62), 5, 16, boxstyle='round,pad=0.1,rounding_size=1.5', fc=body, ec=edge))  # upper arm
        ax.add_patch(FancyBboxPatch((cx + s * 19 - 2.2, 48), 4.4, 14, boxstyle='round,pad=0.1,rounding_size=1.5', fc=body, ec=edge))  # forearm
        ax.add_patch(FancyBboxPatch((cx + s * 19 - 2.6, 41.5), 5.2, 6.5, boxstyle='round,pad=0.1,rounding_size=1.2', fc=body, ec=edge))  # hand
        ax.add_patch(FancyBboxPatch((cx + s * 5.5 - 3.2, 27), 6.4, 22, boxstyle='round,pad=0.1,rounding_size=1.8', fc=body, ec=edge))  # thigh
        ax.add_patch(FancyBboxPatch((cx + s * 5.5 - 2.8, 6.5), 5.6, 20, boxstyle='round,pad=0.1,rounding_size=1.6', fc=body, ec=edge))  # shank
        ax.add_patch(Polygon([(cx + s * 5.5 - 3, 6.5), (cx + s * 5.5 + 3, 6.5), (cx + s * 5.5 + 4.5, 3), (cx + s * 5.5 - 4.5, 3)], fc=body, ec=edge))  # foot
    ax.plot([cx - 16, cx + 16], [2.6, 2.6], color='#999', lw=1.5)
    ax.text(cx, 99.3, 'front view (schematic)', ha='center', fontsize=9, color='#666')

    J = {s[0]: s for s in JOINT_SLOTS}
    col = {'leg': '#1f6fb2', 'arm': '#c0501a', 'hand': '#8a4fbf', 'head': '#2e8b57', 'torso': '#b03060'}
    # callouts: (slot ids, anchor xy, label xy, side, group)
    left = [
        (['S23', 'S24', 'S25', 'S26', 'S27'], (cx - 6, 91), 60, 91.5, 'head'),
        (['S28', 'S29', 'S30'], (cx - 8, 62), 60, 71.5, 'torso'),
        (['S31', 'S32'], (cx - 16, 79), 60, 80.5, 'arm'),
        (['S07', 'S08', 'S09'], (cx - 18, 77), 60, 62.5, 'arm'),
        (['S10'], (cx - 19, 62), 60, 55.5, 'arm'),
        (['S20', 'S21', 'S22'], (cx - 19, 50), 60, 48, 'arm'),
        (['S12-S14', 'S15', 'S16-S19'], (cx - 19, 44), 60, 39.5, 'hand'),
    ]
    right = [
        (['S01', 'S02', 'S03'], (cx + 6, 53), 130, 62, 'leg'),
        (['S04', 'S33'], (cx + 5.5, 27), 130, 40, 'leg'),
        (['S05', 'S06'], (cx + 5.5, 7.5), 130, 22, 'leg'),
        (['S11'], (cx + 8, 4), 130, 12, 'leg'),
    ]
    def draw(items, label_x, align):
        for ids, anchor, lx, ly, grp in items:
            n = len(ids); h = 2.3 * n + 1.2
            bw = 54 if align == 'right' else 46
            x0 = lx - bw if align == 'right' else lx
            ax.add_patch(FancyBboxPatch((x0, ly - h / 2), bw, h, boxstyle='round,pad=0.2,rounding_size=0.8', fc='white', ec=col[grp], lw=1.6))
            for i, sid in enumerate(ids):
                s = J[sid]
                y = ly + h / 2 - 1.8 - 2.3 * i
                ax.text(x0 + 1.2, y, s[0], fontsize=10, weight='bold', va='center', color=col[grp])
                ax.text(x0 + 9.5, y, '%s  x%d' % (s[1], s[2]), fontsize=9.5, va='center')
                ax.text(x0 + bw - 1.2, y, s[3], fontsize=8.8, va='center', ha='right', color='#333')
            ex = x0 + bw if align == 'right' else x0
            ax.annotate('', xy=anchor, xytext=(ex, ly), arrowprops=dict(arrowstyle='-', color=col[grp], lw=1.2))
            ax.add_patch(Circle(anchor, 0.7, fc=col[grp], ec='white', zorder=5))
    draw(left, 56, 'right')
    draw(right, 130, 'left')
    # legend of groups
    # bottom band: system slots and counts
    ax.add_patch(FancyBboxPatch((3, 1.0 - 0.0), 0, 0, boxstyle='round,pad=0', fc='white', ec='white'))
    yb = -0.0
    fig2_y = None
    # system slots table at the bottom
    ax.set_ylim(-23.5, 110)
    ax.text(4, -2.5, 'System slots (not on the body outline)', fontsize=12, weight='bold')
    for i, (sid, name, n, desc) in enumerate(SYSTEM_SLOTS):
        y = -5.5 - 3.0 * i
        ax.text(4, y, sid, fontsize=10, weight='bold', va='center', color='#333')
        ax.text(15, y, '%s (%d slots)' % (name, n), fontsize=10, va='center')
        ax.text(50, y, desc, fontsize=9.3, va='center', color='#333')
    ax.text(118, -2.5, 'Slot counts (section 2)', fontsize=12, weight='bold')
    for i, (name, n) in enumerate(COUNTS):
        y = -5.5 - 2.4 * i
        ax.text(118, y, name, fontsize=9.5, va='center'); ax.text(160, y, str(n), fontsize=9.5, va='center', ha='right')
    ax.plot([118, 160], [-18.4, -18.4], color='#333', lw=0.8)
    ax.text(118, -19.8, 'Total slots', fontsize=10, weight='bold', va='center'); ax.text(160, -19.8, '207', fontsize=10, weight='bold', va='center', ha='right')
    ax.text(100, -22.0, 'Status: 187 stock, 9 custom placeholders, 10 n/a (13S), 1 deferred (S75), 0 open. Joint actuators: 91 slots, all filled.', fontsize=9, va='center')
    fig.savefig(out_png, facecolor='white')
    plt.close(fig)
    print('wrote', out_png)


# ------------------------------------------------------------------------------------------------ mass breakdown
# Scenario C category split (98.74 kg) from the light-frame budget behind sim/mujoco/models/six_foot_L_scenarioC
# (meta six_foot_L.light_frame, variant MRC), then the documented changes of FULLSIZE_MASS_BUDGET.md sections 11-23.
# Change deltas include the 6 % fastener allowance and are counted with the changed part.
BASE_C = {'Actuators': 47.285, 'Frame / structure': 15.9803, 'Electronics / power boards': 9.399, 'Battery pack': 8.736,
          'Covers: shell + 2 mm skin': 7.0882, 'Fasteners (6 % allowance)': 5.589, 'Wiring / harness': 4.6611}
CHANGES = [
    ('11 shank taper + ankle linkage: frame', 'Frame / structure', 1.16), ('11 shank taper: fasteners', 'Fasteners (6 % allowance)', 0.06),
    ('12 shell 1.25 mm', 'Covers: shell + 2 mm skin', 0.70), ('12 pack 13S6P P50B', 'Battery pack', -2.22),
    ('12 hand-rail converter placeholders', 'Electronics / power boards', 0.76), ('12 stock longerons', 'Frame / structure', -0.40),
    ('12 pocketed 7075 fittings', 'Frame / structure', -1.64), ('12 S06 ankle roll RS04', 'Actuators', 1.21),
    ('13 S31 girdle elevation', 'Actuators', 3.75), ('13 S32 girdle protraction', 'Actuators', 1.87), ('13 S25 neck roll', 'Actuators', 0.33),
    ('13 girdle / neck wiring', 'Wiring / harness', 0.36), ('13 sandwich shell', 'Covers: shell + 2 mm skin', -1.91),
    ('14 load cells dropped', 'Electronics / power boards', -0.212), ('14 S30 torso roll RS04', 'Actuators', 0.604),
    ('14 wrists RS00', 'Actuators', 0.505), ('14 S66 reserve bank', 'Electronics / power boards', 2.035), ('14 hip yaw RS04 fallback', 'Actuators', 1.145),
    ('15 hand-rail converter swap', 'Electronics / power boards', -4.219), ('16 shoulder pitch RS04', 'Actuators', 1.145),
    ('17 S31 X8-90', 'Actuators', -1.57), ('18 gap fixes Teensy / CAN / SSD', 'Electronics / power boards', 0.165),
    ('19 shoulder pitch X12-320', 'Actuators', 2.014), ('19 elbow X8-90', 'Actuators', -0.064),
    ('20 rev B girdle + neck structure', 'Frame / structure', 1.79), ('21 shoulder roll RS04', 'Actuators', 1.694),
    ('22 shoulder yaw RS03', 'Actuators', 1.461), ('23 S52 pack 13S5P', 'Battery pack', -1.174),
    ('23 S32 protraction RS06', 'Actuators', -0.549), ('23 S23 neck tilt RS00', 'Actuators', -0.330), ('23 shoulder brackets', 'Frame / structure', 0.430),
]


def mass_table():
    t = dict(BASE_C)
    for _, c, d in CHANGES: t[c] += d
    return t


def mass(out_png):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    t = mass_table(); total = sum(t.values())
    assert abs(total - 107.64) < 0.01, total
    items = sorted(t.items(), key=lambda kv: kv[1])
    colors = ['#1f6fb2', '#5b9bd5', '#c0501a', '#e0a030', '#2e8b57', '#8a4fbf', '#b03060']
    fig, ax = plt.subplots(figsize=(13, 7.2), dpi=120)
    vals = [v for _, v in items]
    bars = ax.barh([k for k, _ in items], vals, color=colors[:len(items)], edgecolor='#333', height=0.68)
    for b, v in zip(bars, vals):
        ax.text(v + 0.6, b.get_y() + b.get_height() / 2, '%.2f kg   (%.1f %%)' % (v, 100 * v / total), va='center', fontsize=12)
    ax.set_xlim(0, max(vals) * 1.22)
    ax.set_xlabel('mass, kg (ESTIMATE, includes the 6 % fastener allowance on changed parts)', fontsize=11)
    fig.subplots_adjust(top=0.86)
    ax.set_title('Unit-1 six-foot L mass breakdown by subsystem: %.2f kg total (ESTIMATE)' % total, fontsize=16, weight='bold', loc='left')
    ax.text(0, 1.06, 'Scenario C category split (98.74 kg) + documented changes, docs/overview/FULLSIZE_MASS_BUDGET.md sections 11-23. Design budget, not a measured mass.',
            transform=ax.transAxes, fontsize=9.5, color='#444')
    ax.grid(axis='x', alpha=0.3); ax.spines[['top', 'right']].set_visible(False)
    fig.tight_layout(); fig.savefig(out_png); plt.close(fig)
    print(json.dumps({k: round(v, 3) for k, v in t.items()}), round(total, 3))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'walk': walk(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    elif cmd == 'slotmap': slotmap(sys.argv[2])
    elif cmd == 'mass': mass(sys.argv[2])
    else: raise SystemExit(__doc__)
