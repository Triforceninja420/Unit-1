"""Female-frame frame parts, rebuilt parametrically from the rev B generator copy (Design Release ESTIMATE).

Changes vs male of the same height:
  - hip deck DK-HIP-01: width and hip-yaw RS03 mount y follow hip joint spacing ratio (fh)
  - shoulder deck DK-SHO-01: width and girdle mount y follow shoulder joint spacing ratio (fs)
  - clavicle link GR-CLV-01 L/R: girdle root and shoulder-pitch end follow shoulder spacing ratio (fs)
  - girdle mounts GR-EMT-01 L/R and GR-EYK-01 L/R: translated in y to the female girdle root (fs)
  - foot plate FP-PLT-01 L/R: outline, toe-servo and corner holes follow foot length/width ratios (ffl, ffw);
    AK-LUG-01 M5C bolt row shifted inboard from y=86 to y=80 (6-ft L scale) so edge ligament is >= 8.21 mm (>=1.5D) on all female sizes including FS-S-female
  - lateral ankle lug AK-LUG-01 L/R: M5C mounting bolts shifted inboard to y=80 and base inner edge extended to y=69
    (matching female FP-PLT-01 while keeping pin axis LY=125.0 unchanged so roll-rod kinematics/skew are preserved)
Holes, bores and actuator patterns are cut as cylinders by the generator so they stay round.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'gen_parts_revB_copy.py')).read()

def _rep(src, old, new):
    n = src.count(old)
    if n != 1:
        raise RuntimeError('pattern count %d for %r' % (n, old))
    return src.replace(old, new)

def female_source(fh, fs, ffl, ffw):
    s = SRC
    # hip deck
    s = _rep(s, 'HD_L, HD_W, HD_T = 220.0, HD_W_T800, 8.0',
             'HD_L, HD_W, HD_T = 220.0, HD_W_T800 * %.10f, 8.0' % fh)
    s = _rep(s, 'c = (0, sy * HIP_Y, HD_T / 2)', 'c = (0, sy * HIP_Y * %.10f, HD_T / 2)' % fh)
    s = _rep(s, 'keep.append((0, sy * HIP_Y, 57))', 'keep.append((0, sy * HIP_Y * %.10f, 57))' % fh)
    # shoulder deck
    s = _rep(s, 'SD_X0, SD_X1, SD_W, SD_T, SD_ZT = -175.0, 110.0, HD_W_T800, 6.0, -90.0',
             'SD_X0, SD_X1, SD_W, SD_T, SD_ZT = -175.0, 110.0, HD_W_T800 * %.10f, 6.0, -90.0' % fs)
    s = _rep(s, 'GR_Y = round(0.20 * 2 * SHO_Y, 1) ', 'GR_Y = round(0.20 * 2 * SHO_Y * %.10f, 1) ' % fs)
    # clavicle link
    s = _rep(s, "CLV_Y0 = SHO_Y + RS03['L'] / 2", "CLV_Y0 = SHO_Y * %.10f + RS03['L'] / 2" % fs)
    # lateral ankle lug AK-LUG-01: shift M5C bolts y=86 -> y=80 and base inner edge y=75 -> y=69 for safe female edge ligament (>=1.5D on FS-S-female)
    s = _rep(s, 'lg = U(box(-15, 15, LY - 5, LY + 5, PZ0 + PT, 25), box(-25, 25, 75, LY + 5, PZ0 + PT, PZ0 + PT + 8))',
             'lg = U(box(-15, 15, LY - 5, LY + 5, PZ0 + PT, 25), box(-25, 25, 69, LY + 5, PZ0 + PT, PZ0 + PT + 8))')
    s = _rep(s, 'for xx in (-15, 15): lg = lg.cut(cyl(M5C / 2, (xx, 86, PZ0 + PT + 4), (0, 0, 1), 10))',
             'for xx in (-15, 15): lg = lg.cut(cyl(M5C / 2, (xx, 80, PZ0 + PT + 4), (0, 0, 1), 10))')
    # foot plate outline, toes, corners, and matching y=80 lug bolts
    s = _rep(s, "fp = box(T800['foot_x0'], T800['foot_x1'], -T800['foot_half_w'], T800['foot_half_w'], PZ0, PZ0 + PT)",
             "fp = box(T800['foot_x0'] * %.10f, T800['foot_x1'] * %.10f, -T800['foot_half_w'] * %.10f, T800['foot_half_w'] * %.10f, PZ0, PZ0 + PT)" % (ffl, ffl, ffw, ffw))
    s = _rep(s, 'TOES = [(146.9212, -48.1564), (126.1934, -18.4148), (109.2974, 5.6287), (92.4909, 29.7416), (75.6843, 53.7851)]',
             'TOES = [(a * %.10f, b * %.10f) for (a, b) in [(146.9212, -48.1564), (126.1934, -18.4148), (109.2974, 5.6287), (92.4909, 29.7416), (75.6843, 53.7851)]]' % (ffl, ffw))
    s = _rep(s, 'for (cx, cy) in [(-40, -53.5), (-40, 53.5), (132, -53.5), (132, 53.5)]:',
             'for (cx, cy) in [(a * %.10f, b * %.10f) for (a, b) in [(-40, -53.5), (-40, 53.5), (132, -53.5), (132, 53.5)]]:' % (ffl, ffw))
    s = _rep(s, 'for xx in (-15, 15): fp = fp.cut(cyl(M5C / 2, (xx, 86, PZ0 + PT / 2), (0, 0, 1), PT + 2))',
             'for xx in (-15, 15): fp = fp.cut(cyl(M5C / 2, (xx, 80, PZ0 + PT / 2), (0, 0, 1), PT + 2))')
    return s

def build_female(k, fh, fs, ffl, ffw):
    """Return {pn: part dict} for the rebuilt female parts, uniformly scaled by k."""
    import cadquery as cq
    from cadquery import Solid, Vector as V
    src = female_source(fh, fs, ffl, ffw)
    from genlib import _orig
    if abs(k - 1.0) > 1e-12:
        def makeBox(lx, ly, lz, pnt=None, dir=None):
            pnt = pnt if pnt is not None else V(0, 0, 0)
            return _orig['makeBox'](lx * k, ly * k, lz * k, V(pnt.x * k, pnt.y * k, pnt.z * k))
        def makeCylinder(radius, height, pnt=None, dir=None, angleDegrees=360):
            pnt = pnt if pnt is not None else V(0, 0, 0)
            p2 = V(pnt.x * k, pnt.y * k, pnt.z * k)
            if dir is None:
                return _orig['makeCylinder'](radius * k, height * k, p2, None, angleDegrees)
            return _orig['makeCylinder'](radius * k, height * k, p2, dir, angleDegrees)
        Solid.makeBox = staticmethod(makeBox); Solid.makeCylinder = staticmethod(makeCylinder)
    g = {'__name__': 'gen'}
    try:
        exec(compile(src, 'gen_parts_female', 'exec'), g)
    finally:
        Solid.makeBox = staticmethod(_orig['makeBox']); Solid.makeCylinder = staticmethod(_orig['makeCylinder'])
    return {p['pn']: p for p in g['PARTS']}
