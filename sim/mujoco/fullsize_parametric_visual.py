"""Roadmap Step 3 visual (visual #4 of 6): male vs female full-size skeletal frames at FS-S / FS-M / FS-L.
Called by: python3 fullsize_parametric.py visual OUT_PNG. MuJoCo orthographic front renders, composited on a common
floor and a 0-1900 mm height scale. All numbers are sim ESTIMATES."""
import os
os.environ.setdefault('MUJOCO_GL', 'egl')
import numpy as np
import mujoco
from PIL import Image, ImageDraw, ImageFont
import fullsize_parametric as F

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONTB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
TINT = {'male': np.array([0.62, 0.72, 0.88]), 'female': np.array([0.90, 0.66, 0.72])}
COL = {'male': (52, 84, 140), 'female': (160, 62, 92)}


def render_front(h_mm, sex, H=2400, W=1500, fovy=30.0, lookz=0.95):
    p, _ = F.write_variant(h_mm, 'standard', sex)
    s = open(p).read().replace('offwidth="1280" offheight="960"', 'offwidth="3000" offheight="3000"')
    p = p.replace('.xml', '_big.xml'); open(p, 'w').write(s)
    m = mujoco.MjModel.from_xml_path(p); d = mujoco.MjData(m)
    F.set_start_pose(m, d, stance=False)          # upright standing, 11 deg outward shoulder roll
    tint = TINT[sex]
    for g in range(m.ngeom):
        n = mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, g) or ''
        if n.endswith('_sole_heel') or n == 'floor':
            m.geom_rgba[g][3] = 0.0; continue
        if m.geom_group[g] != 0: m.geom_rgba[g][3] = 0.0; continue
        base = m.geom_rgba[g][:3].copy()
        m.geom_rgba[g][:3] = 0.45 * base + 0.55 * tint * float(base.mean()) / max(float(tint.mean()), 1e-6) * 0.9
    m.vis.global_.orthographic = 1; m.vis.global_.fovy = fovy
    r = mujoco.Renderer(m, H, W)
    cam = mujoco.MjvCamera(); cam.orthographic = 1
    cam.distance = 4.0; cam.azimuth = 180; cam.elevation = 0; cam.lookat[:] = [0, 0, lookz]
    opt = mujoco.MjvOption(); opt.geomgroup[:] = [1, 0, 0, 0, 0, 0]
    r.update_scene(d, cam, scene_option=opt)
    img = r.render().copy(); r.close()
    return img


def segment(img):
    a = img.astype(int)
    bg = a[5, 5]
    diff = np.abs(a - bg).sum(2)
    mask = diff > 40
    return mask


def make_visual(out_png):
    rows = {(r['height_mm'] if 'height_mm' in r else r['target_height_mm'], r['tier'], r['sex']): r for r in F.verify_rows()}
    figs = [(1524.0, 'male'), (1524.0, 'female'), (1676.0, 'male'), (1676.0, 'female'), (1830.0, 'male'), (1830.0, 'female')]
    renders = []
    ppm = None
    for h, sex in figs:
        img = render_front(h, sex)
        mask = segment(img)
        rr = np.where(mask.any(1))[0]; cc = np.where(mask.any(0))[0]
        top, bot, left, right = rr.min(), rr.max(), cc.min(), cc.max()
        if ppm is None:
            ppm = (bot - top + 1) / h          # px per mm, same camera for every render
        renders.append(dict(h=h, sex=sex, img=img, mask=mask, top=top, bot=bot, left=left, right=right))

    # layout
    SC = 0.92                                   # canvas px per render px
    ppm_c = ppm * SC
    W, Hh = 8500, 3380
    top_margin = 330
    scale_max = 1900.0
    floor_y = top_margin + int(round(scale_max * ppm_c))
    axis_x = 230
    left0 = 420
    col_w = (W - left0 - 80) / 6.0
    canvas = Image.new('RGB', (W, Hh), (255, 255, 255))
    dr = ImageDraw.Draw(canvas)
    f_title = ImageFont.truetype(FONTB, 84)
    f_sub = ImageFont.truetype(FONT, 46)
    f_lab = ImageFont.truetype(FONTB, 46)
    f_txt = ImageFont.truetype(FONT, 36)
    f_small = ImageFont.truetype(FONT, 32)
    f_tick = ImageFont.truetype(FONT, 34)

    dr.text((W / 2, 60), 'Unit-1 full-size skeletal frames: male vs female at FS-S / FS-M / FS-L', font=f_title, fill=(20, 20, 20), anchor='mm')
    dr.text((W / 2, 150), 'Roadmap Step 3 (visual #4 of 6)  -  MuJoCo orthographic front renders, upright standing pose, 11 deg outward shoulder roll', font=f_sub, fill=(60, 60, 60), anchor='mm')
    dr.text((W / 2, 210), 'Common floor and height scale 0-1900 mm.  Anchor FS-M 1676 mm.  All numbers are sim ESTIMATES.', font=f_sub, fill=(60, 60, 60), anchor='mm')

    # height scale and gridlines
    dr.line([(axis_x, floor_y), (axis_x, top_margin)], fill=(40, 40, 40), width=4)
    for mm in range(0, 1901, 100):
        y = floor_y - mm * ppm_c
        L = 26 if mm % 500 == 0 else 14
        dr.line([(axis_x - L, y), (axis_x, y)], fill=(40, 40, 40), width=3)
        if mm % 500 == 0:
            dr.line([(axis_x, y), (W - 60, y)], fill=(228, 228, 228), width=2)
        dr.text((axis_x - L - 10, y), str(mm), font=f_tick, fill=(40, 40, 40), anchor='rm')
    lab = Image.new('RGBA', (400, 60), (255, 255, 255, 0)); ImageDraw.Draw(lab).text((200, 30), 'height (mm)', font=f_tick, fill=(40, 40, 40), anchor='mm')
    lab = lab.rotate(90, expand=True); canvas.paste(lab, (18, int((floor_y + top_margin) / 2 - lab.height / 2)), lab)
    # rotate label
    # tier target lines
    tier_names = {1524.0: "FS-S  5'0\"  1524 mm", 1676.0: "FS-M  5'6\"  1676 mm (anchor)", 1830.0: "FS-L  6'0\"  1830 mm"}
    for h, col in ((1524.0, (120, 120, 120)), (1676.0, (120, 120, 120)), (1830.0, (120, 120, 120))):
        y = floor_y - h * ppm_c
        x = axis_x
        while x < W - 60:
            dr.line([(x, y), (min(x + 22, W - 60), y)], fill=col, width=3); x += 40
    # floor
    dr.line([(axis_x, floor_y), (W - 60, floor_y)], fill=(30, 30, 30), width=6)

    for b in (2, 4):
        xs = left0 + col_w * b
        dr.line([(xs, top_margin - 20), (xs, floor_y + 30 + 64 + 8 * 48 + 10)], fill=(205, 205, 205), width=3)
    tier_code = {1524.0: 'FS-S', 1676.0: 'FS-M', 1830.0: 'FS-L'}
    ft = {1524.0: "5'0\"", 1676.0: "5'6\"", 1830.0: "6'0\""}
    for i, R in enumerate(renders):
        cx = left0 + col_w * (i + 0.5)
        img = R['img'].astype(float); mask = R['mask']
        crop = img[R['top']:R['bot'] + 1, R['left']:R['right'] + 1]
        cm = mask[R['top']:R['bot'] + 1, R['left']:R['right'] + 1]
        ch, cw = crop.shape[:2]
        nw, nh = int(round(cw * SC)), int(round(ch * SC))
        im = Image.fromarray(crop.astype(np.uint8)).resize((nw, nh), Image.LANCZOS)
        mk = Image.fromarray((cm * 255).astype(np.uint8)).resize((nw, nh), Image.LANCZOS)
        x0 = int(round(cx - nw / 2)); y0 = int(round(floor_y - nh))
        canvas.paste(im, (x0, y0), mk)
        # height marker at crown
        sex = R['sex']; h = R['h']
        dr.line([(x0 - 6, y0), (x0 + nw + 6, y0)], fill=COL[sex], width=4)
        r_std = rows[(h, 'standard', sex)]; r_hd = rows[(h, 'hd', sex)]
        yb = floor_y + 30
        dr.text((cx, yb), '%s  %s' % (tier_code[h], sex.upper()), font=f_lab, fill=COL[sex], anchor='mt')
        lines = [
            "height %s = %d mm" % (ft[h], round(h)),
            'standing height %.1f mm' % r_std['standing_height_mm'],
            'mass: Std %.2f kg | HD %.2f kg' % (r_std['total_mass_kg'], r_hd['total_mass_kg']),
            'CoM height %.0f mm (%.3f H)' % (r_std['com_height_mm'], r_std['com_height_frac']),
            'shoulder %.0f | hip %.0f mm' % (r_std['shoulder_width_mm'], r_std['hip_width_mm']),
            'ribcage %.0f | knee span %.0f mm' % (r_std['ribcage_width_mm'], r_std['knee_spacing_mm']),
            'arm-leg clearance %.1f mm' % r_std['arm_leg_clearance_mm'],
            'ESTIMATE',
        ]
        for k, t in enumerate(lines):
            fnt = f_lab if t == 'ESTIMATE' else f_txt
            dr.text((cx, yb + 64 + k * 48), t, font=fnt, fill=(150, 40, 40) if t == 'ESTIMATE' else (35, 35, 35), anchor='mt')

    # tier labels on the dashed lines, right side
    for h in (1524.0, 1676.0, 1830.0):
        y = floor_y - h * ppm_c
        pass

    # legend / notes at the bottom
    yn = floor_y + 30 + 64 + 8 * 48 + 30
    fr = F.FRAMES['female']
    notes = [
        'Frame proportions (female / male, ESTIMATE): shoulder joint width %.2f, hip joint width %.2f, ribcage width %.2f, pelvis depth %.2f, '
        'Q-angle %.0f / %.0f deg, elbow carrying angle %.0f / %.0f deg, whole-body mass %.2f.' % (
            fr['shoulder_w'], fr['hip_w'], fr['ribcage_w'], fr['pelvis_d'], fr['q_angle_deg'], F.FRAMES['male']['q_angle_deg'],
            fr['carry_angle_deg'], F.FRAMES['male']['carry_angle_deg'], fr['mass_k']),
        'Female frame: narrower shoulders and ribcage, wider hips, knees drawn inward (larger Q-angle), smaller hands and feet. '
        'HD tier: spar walls x1.5 carried over from the small-scale HD spec, mass x%.4f (small-scale HD / L skin-on mass ratio).' % F.HD_MASS_K,
        'Masses from the repo six-foot L Scenario C model (98.74 kg, ESTIMATE) scaled by height^3; dashed lines: tier standing heights. '
        'Generator: sim/mujoco/fullsize_parametric.py. For the fabricator: nothing here is a procurement or bench-test item.',
    ]
    for k, t in enumerate(notes):
        dr.text((axis_x - 20, yn + k * 46), t, font=f_small, fill=(50, 50, 50), anchor='lt')
    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    canvas.save(out_png, dpi=(200, 200))
    print('wrote', out_png, canvas.size, 'ppm', ppm)
