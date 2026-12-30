"""Heavy Duty frame parts (ALL 31 part designs = 49 STEP files per HD variant), rebuilt parametrically (Design Release ESTIMATE).

Documented HD differences (cad/unit1_master.scad lines 65-70, docs/overview/SIZE_LADDER_PROPOSAL.md, FAB_GUIDE.md):
  - spar/socket/taper-box wall x wall_k (1.5): 3.0 -> 4.5 mm on FT-*, SC-BRG-01, SC-TBX-01; socket bores UNCHANGED
    (Craig decided Dec 20, 2026 4:14 AM PT: HD carbon tube walls grow INWARD, keeping standard OD and reducing ID)
  - clevis arms x wall_k (1.5) grown outward: SC-YKE-01 ears 10 -> 15 mm, FP-PLT-01 roll clevis ears 8 -> 12 mm;
    clevis gaps and D24 bearing bores UNCHANGED; female foot outlines and female y=80 lug bolts preserved
  - structural decks, brackets, cheeks, cranks, lugs, battery tray/pods, and cross block depth/thickness x 1.25
    (documented bar_depth factor 1 + (wall_k - 1)/2 = 1.25), preserving all actuator PCDs, pilot bores, bolt diameters,
    and mating clearances.
"""
import os
from gen_female_parts import female_source, _rep
from genlib import _orig

WK = 1.5

def hd_source(female=None):
    s = female_source(*female) if female else open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_parts_revB_copy.py')).read()

    # 1. Tube sockets (FT-* and SC-BRG-01) & shank taper box (SC-TBX-01): wall x 1.5 (3.0 -> 4.5 mm), bores unchanged
    s = _rep(s, 'WALL = 3.0 ', 'WALL = %.10f ' % (3.0 * WK))
    s = _rep(s, 'inner = cq.Solid.makeLoft([rect(-335.5, 70, 74, 18.0316), rect(-429.5 + DZ_ANK, 50, 52, 0.0)], True)',
             'inner = cq.Solid.makeLoft([rect(-335.5, 67, 71, 18.0316), rect(-429.5 + DZ_ANK, 47, 49, 0.0)], True)')

    # 2. Clevis arms x 1.5 grown outward (SC-YKE-01 10->15 mm, FP-PLT-01 8->12 mm), gaps & bearing bores unchanged
    s = _rep(s, 'EAR, RE, BB = 10.0, 18.0, 24.0', 'EAR, RE, BB = 15.0, 18.0, 24.0')
    s = _rep(s, 'box(-28, 28, -29, -29 + EAR, ANK_Z - RE, -436 + DZ_ANK), box(-28, 28, 29 - EAR, 29, ANK_Z - RE, -436 + DZ_ANK),',
             'box(-28, 28, -19 - EAR, -19, ANK_Z - RE, -436 + DZ_ANK), box(-28, 28, 19, 19 + EAR, ANK_Z - RE, -436 + DZ_ANK),')
    s = _rep(s, 'cyl(RE, (0, -29 + EAR / 2, ANK_Z), (0, 1, 0), EAR), cyl(RE, (0, 29 - EAR / 2, ANK_Z), (0, 1, 0), EAR))',
             'cyl(RE, (0, -19 - EAR / 2, ANK_Z), (0, 1, 0), EAR), cyl(RE, (0, 19 + EAR / 2, ANK_Z), (0, 1, 0), EAR))')
    s = _rep(s, 'yk = yk.cut(cyl(BB / 2, (0, 0, ANK_Z), (0, 1, 0), 70))',
             'yk = yk.cut(cyl(BB / 2, (0, 0, ANK_Z), (0, 1, 0), 80))')
    s = _rep(s, 'for xx in (-14, 14):\n    fp = fp.fuse(box(xx - 4, xx + 4, -18, 18, PZ0 + PT, 0)).fuse(cyl(18, (xx, 0, 0), (1, 0, 0), 8))',
             'for (x0, x1) in ((-22, -10), (10, 22)):\n    fp = fp.fuse(box(x0, x1, -18, 18, PZ0 + PT, 0)).fuse(cyl(18, ((x0 + x1) / 2, 0, 0), (1, 0, 0), x1 - x0))')

    # 3. Decks x 1.25 (DK-HIP-01 8->10 mm, DK-SHO-01 6->7.5 mm)
    if female:
        s = s.replace(', 8.0\n', ', 10.0\n', 1)
        s = s.replace(', 6.0, -90.0', ', 7.5, -90.0', 1)
    else:
        s = _rep(s, 'HD_L, HD_W, HD_T = 220.0, HD_W_T800, 8.0', 'HD_L, HD_W, HD_T = 220.0, HD_W_T800, 10.0')
        s = _rep(s, 'SD_X0, SD_X1, SD_W, SD_T, SD_ZT = -175.0, 110.0, HD_W_T800, 6.0, -90.0',
                 'SD_X0, SD_X1, SD_W, SD_T, SD_ZT = -175.0, 110.0, HD_W_T800, 7.5, -90.0')

    # 4. Hip & shoulder brackets x 1.25 (BR-HYR, BR-HRP, BR-SHR, BR-SRY)
    s = _rep(s, '\nT = 8.0\n', '\nT = 10.0\n')
    s = _rep(s, 'web = box(0, 86, -6, 6, -90 + 60, 0)', 'web = box(0, 86, -7.5, 7.5, -90 + 60, 0)')
    s = _rep(s, 'web = box(T / 2, 90, 0, 86, -6, 6)', 'web = box(T / 2, 90, 0, 86, -7.5, 7.5)')
    s = _rep(s, "pa = cyl(28, (0, 0, 0), (0, 1, 0), 8).cut(pattern((0, 0, 0), (0, 1, 0), RS03['out_pcd'], 6, M4C, 10)).cut(pattern((0, 0, 0), (0, 1, 0), RS03['out_pcd'], 3, 4.0, 10, 30))",
             "pa = cyl(28, (0, 0, 0), (0, 1, 0), 10).cut(pattern((0, 0, 0), (0, 1, 0), RS03['out_pcd'], 6, M4C, 14)).cut(pattern((0, 0, 0), (0, 1, 0), RS03['out_pcd'], 3, 4.0, 14, 30))")
    s = _rep(s, 'pb = U(box(40, 48, -50, 50, -50, 50))', 'pb = U(box(39, 49, -50, 50, -50, 50))')
    s = _rep(s, "pb = pb.cut(pattern((44, 0, 0), (1, 0, 0), RS06['h_pcd'], 8, M3C, 10, 22.5)).cut(cyl(RS06['pilot'] / 2, (44, 0, 0), (1, 0, 0), 10))", "pb = pb.cut(pattern((44, 0, 0), (1, 0, 0), RS06['h_pcd'], 8, M3C, 14, 22.5)).cut(cyl(RS06['pilot'] / 2, (44, 0, 0), (1, 0, 0), 14))")
    s = _rep(s, 'U(pa, pb, box(0, 44, -6, 6, -20, 20))', 'U(pa, pb, box(0, 44, -7.5, 7.5, -20, 20))')
    s = _rep(s, "pa = box(-35, 35, -35, 35, 0, 8).cut(pattern((0, 0, 4), (0, 0, 1), RS06['out_pcd'], 6, M4C, 10)).cut(pattern((0, 0, 4), (0, 0, 1), RS06['out_pcd'], 3, 4.0, 10, 30)).cut(cyl(5, (0, 0, 4), (0, 0, 1), 10))",
             "pa = box(-35, 35, -35, 35, 0, 10).cut(pattern((0, 0, 5), (0, 0, 1), RS06['out_pcd'], 6, M4C, 14)).cut(pattern((0, 0, 5), (0, 0, 1), RS06['out_pcd'], 3, 4.0, 14, 30)).cut(cyl(5, (0, 0, 5), (0, 0, 1), 14))")
    s = _rep(s, "pb = box(-35, 35, 27, 35, -60, 0).cut(pattern((0, 31, -30), (0, 1, 0), RS05['rear_pcd'], 4, M3C, 10, 45)).cut(cyl(10, (0, 31, -30), (0, 1, 0), 10))",
             "pb = box(-35, 35, 25, 35, -60, 0).cut(pattern((0, 30, -30), (0, 1, 0), RS05['rear_pcd'], 4, M3C, 14, 45)).cut(cyl(10, (0, 30, -30), (0, 1, 0), 14))")

    # 5. Neck stack & head frame x 1.25 (BR-NCK, NK-RLB, NK-HYB, BR-HED)
    s = _rep(s, 'EAR_Y0, EAR_Y1 = 21.0, 27.0', 'EAR_Y0, EAR_Y1 = 21.0, 28.5')
    s = _rep(s, 'nck = box(-50, 50, -32, 32, SD_ZT, SD_ZT + 6)\nnck = holes_at(nck, NK_BASE, M5C, 6, SD_ZT)',
             'nck = box(-50, 50, -32, 32, SD_ZT, SD_ZT + 7.5)\nnck = holes_at(nck, NK_BASE, M5C, 8, SD_ZT)')
    s = _rep(s, 'ear = U(box(-50, 50, EAR_Y0, EAR_Y1, SD_ZT + 6, NZ)', 'ear = U(box(-50, 50, EAR_Y0, EAR_Y1, SD_ZT + 7.5, NZ)')
    s = _rep(s, 'gus = box(-6, 6, -32, EAR_Y0, SD_ZT + 6, SD_ZT + 40)', 'gus = box(-7.5, 7.5, -32, EAR_Y0, SD_ZT + 7.5, SD_ZT + 42)')
    s = _rep(s, 'PY0, PY1 = 28.5, 33.5', 'PY0, PY1 = 28.5, 34.75')
    s = _rep(s, 'box(25.5, 31.5, -30, PY1, RZ - 30, RZ + 30)', 'box(25.5, 33.0, -30, PY1, RZ - 30, RZ + 30)')
    s = _rep(s, 'box(32, 38, -25, 25, RZ - 25, RZ + 56), box(25, 38, -12, 12, RZ + 50, RZ + 56), box(-30, 25, -30, 30, RZ + 50, RZ + 56)',
             'box(32, 39.5, -25, 25, RZ - 25, RZ + 57.5), box(25, 39.5, -12, 12, RZ + 50, RZ + 57.5), box(-30, 25, -30, 30, RZ + 50, RZ + 57.5)')
    s = _rep(s, 'hed = box(-60, 60, -50, 50, 0, 5)', 'hed = box(-60, 60, -50, 50, 0, 6.25)')

    # 6. Battery tray & pod bracket (BT-TRY, BT-POD): wall/floor x 1.25+ (inner cavity unchanged for 13S6P pack)
    s = _rep(s, 'tray = box(-145, 145, -70, 70, 0, 25).cut(box(-143, 143, -68, 68, 3, 26))',
             'tray = box(-146, 146, -71, 71, 0, 26).cut(box(-143, 143, -68, 68, 4, 27))')
    s = _rep(s, 'pod = U(box(0, 60, 0, 140, 0, 3), box(0, 3, 0, 140, 0, 40)).cut(pattern((30, 70, 1.5), (0, 0, 1), 40, 2, M5C, 5, 90)).cut(pattern((1.5, 70, 25), (1, 0, 0), 100, 2, M5C, 5, 90))',
             'pod = U(box(0, 60, 0, 140, 0, 4), box(0, 4, 0, 140, 0, 40)).cut(pattern((30, 70, 2.0), (0, 0, 1), 40, 2, M5C, 8, 90)).cut(pattern((2.0, 70, 25), (1, 0, 0), 100, 2, M5C, 8, 90))')

    # 7. Girdle mount, yoke, clavicle x 1.25 (GR-EMT, GR-EYK, GR-CLV)
    s = _rep(s, 'emt = U(cyl(56, (X8_X0 - 4, GR_Y, 0), (1, 0, 0), 8), box(X8_X0 - 8, X8_X0, GR_Y - 56, GR_Y + 56, SD_ZT + 8, 0),',
             'emt = U(cyl(56, (X8_X0 - 5, GR_Y, 0), (1, 0, 0), 10), box(X8_X0 - 10, X8_X0, GR_Y - 56, GR_Y + 56, SD_ZT + 8, 0),')
    s = _rep(s, 'SH_Z0, SH_Z1 = -35.0, -27.0', 'SH_Z0, SH_Z1 = -37.0, -27.0')
    s = _rep(s, 'box(HUB_X1, HUB_X1 + 8, GR_Y - 30, GR_Y + 30, -50, -24)', 'box(HUB_X1, HUB_X1 + 10, GR_Y - 30, GR_Y + 30, -50, -24)')
    s = _rep(s, 'box(-12, 12, GR_Y - 12, CLV_Y0 + 8, -68, -56), box(-12, 12, CLV_Y0, CLV_Y0 + 8, -68, 0), cyl(58, (0, CLV_Y0 + 4, 0), (0, 1, 0), 8))',
             'box(-12, 12, GR_Y - 12, CLV_Y0 + 10, -71, -56), box(-12, 12, CLV_Y0, CLV_Y0 + 10, -71, 0), cyl(58, (0, CLV_Y0 + 5, 0), (0, 1, 0), 10))')
    s = _rep(s, "clv = clv.cut(pattern((0, CLV_Y0 + 4, 0), (0, 1, 0), RS03['pcd'], RS03['n'], M4C, 10, 22.5)).cut(cyl(RS03['spigot'] / 2, (0, CLV_Y0 + 4, 0), (0, 1, 0), 10)).clean()",
             "clv = clv.cut(pattern((0, CLV_Y0 + 5, 0), (0, 1, 0), RS03['pcd'], RS03['n'], M4C, 14, 22.5)).cut(cyl(RS03['spigot'] / 2, (0, CLV_Y0 + 5, 0), (0, 1, 0), 14)).clean()")

    # 8. Shank cheeks x 1.25 (SC-CHA, SC-CHB: 5.0 -> 6.25 mm)
    s = _rep(s, 's = U(box(-44.8, 44.8, yc - 2.5, yc + 2.5, -335, -170), cyl(83, (0, yc, ZM), (0, 1, 0), 5))',
             's = U(box(-44.8, 44.8, yc - 3.125, yc + 3.125, -335, -170), cyl(83, (0, yc, ZM), (0, 1, 0), 6.25))')
    s = _rep(s, 's = s.cut(cyl(M5C / 2, (xx, yc, -320), (0, 1, 0), 7))', 's = s.cut(cyl(M5C / 2, (xx, yc, -320), (0, 1, 0), 10))')
    s = _rep(s, 's = s.cut(cyl(144.02 / 2, (0, yc, ZM), (0, 1, 0), 7)).cut(pattern((0, yc, ZM), (0, 1, 0), 154, 16, M5C, 7))',
             's = s.cut(cyl(144.02 / 2, (0, yc, ZM), (0, 1, 0), 10)).cut(pattern((0, yc, ZM), (0, 1, 0), 154, 16, M5C, 10))')
    s = _rep(s, 's = s.cut(cyl(11, (0, yc, ZM), (0, 1, 0), 7)).cut(pattern((0, yc, ZM), (0, 1, 0), 157, 12, M5C, 7, 15))',
             's = s.cut(cyl(11, (0, yc, ZM), (0, 1, 0), 10)).cut(pattern((0, yc, ZM), (0, 1, 0), 157, 12, M5C, 10, 15))')

    # 9. Ankle cranks, heel post, lateral lug, cross block x 1.25 (AK-PCR, AK-RCR, AK-HPT, AK-LUG, FP-XBK)
    s = _rep(s, 'pc = crank(120, 124, 88, 12, 32, 26, 100, 12, M5C, recess=115.03)',
             'pc = crank(120, 124, 88, 15, 40, 28, 100, 12, M5C, recess=115.03)')
    s = _rep(s, 'pc = pc.cut(pattern((0, 0, 0), (0, 1, 0), 100, 2, 5.0, 14, 15)).clean()',
             'pc = pc.cut(pattern((0, 0, 0), (0, 1, 0), 100, 2, 5.0, 18, 15)).clean()')
    s = _rep(s, "rc = crank(54, 50, 0, 10, 18, 20, RS04['out_pcd'], 9, M5C)",
             "rc = crank(54, 50, 0, 12.5, 22.5, 22, RS04['out_pcd'], 9, M5C)")
    s = _rep(s, "rc = rc.cut(pattern((0, 0, 0), (0, 1, 0), RS04['pin_pcd'], 3, 6.0, 12, 20))",
             "rc = rc.cut(pattern((0, 0, 0), (0, 1, 0), RS04['pin_pcd'], 3, 6.0, 16, 20))")
    s = _rep(s, 'hp = U(box(-135, -105, HY - 5, HY + 5, PZ0 + PT, 25), box(-135, -20, HY - 15, HY + 15, PZ0 + PT, PZ0 + PT + 8), box(-105, -40, HY - 4, HY + 4, PZ0 + PT + 8, PZ0 + PT + 24))',
             'hp = U(box(-135, -105, HY - 6.25, HY + 6.25, PZ0 + PT, 25), box(-135, -20, HY - 15, HY + 15, PZ0 + PT, PZ0 + PT + 10), box(-105, -40, HY - 5, HY + 5, PZ0 + PT + 10, PZ0 + PT + 26))')
    s = _rep(s, 'hp = hp.cut(cyl(3.4, (-120, HY, 10), (0, 1, 0), 14))', 'hp = hp.cut(cyl(3.4, (-120, HY, 10), (0, 1, 0), 18))')
    s = _rep(s, 'for dy in (-9, 9): hp = hp.cut(cyl(M5C / 2, (xx, HY + dy, PZ0 + PT + 4), (0, 0, 1), 10))',
             'for dy in (-9, 9): hp = hp.cut(cyl(M5C / 2, (xx, HY + dy, PZ0 + PT + 5), (0, 0, 1), 14))')
    if female:
        s = _rep(s, 'lg = U(box(-15, 15, LY - 5, LY + 5, PZ0 + PT, 25), box(-25, 25, 69, LY + 5, PZ0 + PT, PZ0 + PT + 8))',
                 'lg = U(box(-15, 15, LY - 6.25, LY + 6.25, PZ0 + PT, 25), box(-25, 25, 69, LY + 6.25, PZ0 + PT, PZ0 + PT + 10))')
        s = _rep(s, 'for xx in (-15, 15): lg = lg.cut(cyl(M5C / 2, (xx, 80, PZ0 + PT + 4), (0, 0, 1), 10))',
                 'for xx in (-15, 15): lg = lg.cut(cyl(M5C / 2, (xx, 80, PZ0 + PT + 5), (0, 0, 1), 14))')
    else:
        s = _rep(s, 'lg = U(box(-15, 15, LY - 5, LY + 5, PZ0 + PT, 25), box(-25, 25, 75, LY + 5, PZ0 + PT, PZ0 + PT + 8))',
                 'lg = U(box(-15, 15, LY - 6.25, LY + 6.25, PZ0 + PT, 25), box(-25, 25, 75, LY + 6.25, PZ0 + PT, PZ0 + PT + 10))')
        s = _rep(s, 'for xx in (-15, 15): lg = lg.cut(cyl(M5C / 2, (xx, 86, PZ0 + PT + 4), (0, 0, 1), 10))',
                 'for xx in (-15, 15): lg = lg.cut(cyl(M5C / 2, (xx, 86, PZ0 + PT + 5), (0, 0, 1), 14))')
    s = _rep(s, 'box(-9.5, 9.5, -18, 18, -15, 15).cut(cyl(6.01, (0, 0, 0), (1, 0, 0), 30))',
             'box(-9.5, 9.5, -18, 18, -18.75, 18.75).cut(cyl(6.01, (0, 0, 0), (1, 0, 0), 30))')
    return s

def build_hd(k, female=None):
    import cadquery as cq
    from cadquery import Solid, Vector as V
    src = hd_source(female)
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
        exec(compile(src, 'gen_parts_hd', 'exec'), g)
    finally:
        Solid.makeBox = staticmethod(_orig['makeBox']); Solid.makeCylinder = staticmethod(_orig['makeCylinder'])
    return {p['pn']: p for p in g['PARTS']}
