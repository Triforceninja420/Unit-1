"""Updates the per-variant frame parts lists and BOM status text for the 9 variants that gained frame STEP files,
and writes the HD tube-wall table. Reads STEP files; rewrites only files inside cad/fab_package_fullsize/."""
import os, csv, json, glob
import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__)); PKG = os.path.dirname(HERE)
R = json.load(open(os.path.join(PKG, 'missing_cad_report.json')))['variants']
NINE = ['FS-S-female','FS-M-female','FS-L-female','FS-HD-S-male','FS-HD-M-male','FS-HD-L-male','FS-HD-S-female','FS-HD-M-female','FS-HD-L-female']
RHO = {'6061-T6': 2.70e-3}

def step_info(n):
    out = {}
    for f in sorted(glob.glob(os.path.join(PKG, 'variants', n, 'step', '*.step'))):
        s = cq.importers.importStep(f); b = s.val().BoundingBox()
        v = sum(x.Volume() for x in s.solids().vals())
        key = os.path.basename(f)[:-5]
        out[key] = (v, (b.xlen, b.ylen, b.zlen))
    return out

def update_parts(n):
    p = os.path.join(PKG, 'variants', n, n + '_frame_parts_list_ESTIMATE.csv')
    rows = list(csv.DictReader(open(p))); fields = list(rows[0].keys())
    info = step_info(n); st = R[n]['file_status']
    for r in rows:
        pn = r['part_no']
        files = [k for k in info if k == pn or k in (pn + '-L', pn + '-R')]
        qty = float(r['qty'])
        v = info[files[0]][0]; bb = info[files[0]][1]
        rho = RHO.get(r['material'], 2.81e-3)
        m_each = v * rho / 1000.0
        r['bbox_mm_xyz_ESTIMATE'] = '%.1fx%.1fx%.1f' % bb
        r['model_mass_line_kg_ESTIMATE'] = '%.4f' % (m_each * qty)
        try:
            pf = None
        except Exception: pass
        r['est_mass_line_kg_ESTIMATE'] = 'see model mass (pocketing not re-estimated)'
        r['step_files'] = ' '.join(k + '.step' for k in sorted(files))
        sts = sorted(set(st[k + '.step'] for k in files))
        s = '; '.join(sts)
        if 'HD' in n and 'HD rebuilt' not in s:
            s += '; wall x1.5 not applied to this part (OPEN)'
        if 'HD rebuilt' in s:
            s = s.replace('clevis gap and bores kept', 'clevis gap kept, bearing bores kept at the standard diameter') if 'clevis gap and bores kept' in s else s.replace('bores kept', 'socket bores kept at the standard diameter')
        r['cad_status'] = 'DRAFT ESTIMATE: ' + s
        if n.endswith('female') and not n.startswith('FS-HD'):
            r['derivation'] = s
        elif n.startswith('FS-HD'):
            r['derivation'] = s
    with open(p, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
    tot = sum(float(r['model_mass_line_kg_ESTIMATE']) for r in rows)
    return tot

def update_bom(n):
    p = os.path.join(PKG, 'variants', n, n + '_BOM_ESTIMATE.csv')
    rows = list(csv.DictReader(open(p))); fields = list(rows[0].keys())
    for r in rows:
        base = 'OPEN DESIGN ITEM: six-foot L reference line shown for reference only; selection for this variant not designed'
        if r['category'].startswith('Structure'):
            base += '; frame STEP files for this variant are in variants/%s/step/ (DRAFT ESTIMATE, see parts list)' % n
            if n.startswith('FS-HD'):
                base += '; HD tube walls x1.5 derived in HD_TUBE_WALLS_ESTIMATE.csv (HD wall grows inward, standard OD kept; decided by Craig 4:14 AM PT); HD skin 5 mm'
        r['variant_status'] = base
    with open(p, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)

# HD tube walls: six-foot L tube OD / wall from the rev B parts list names and FULLSIZE_MASS_BUDGET
TUBES = [
    ('thigh', 2, 53.3, 50.8, 'Rock West 46414-IM (rev B parts list)'),
    ('shank', 2, 45.29, 41.28, 'Rock West 35054-U, 1.783 x 1.625 in (rev B parts list)'),
    ('upper arm', 1, 40.0, 37.0, 'Easy Composites 40/37 (rev B parts list)'),
    ('forearm', 1, 40.0, 37.0, 'Easy Composites 40/37 (rev B parts list; the earlier budget line said 35 x 2.25)'),
    ('torso longeron', 4, 53.3, 50.8, 'Rock West 46414-IM (FULLSIZE_MASS_BUDGET s.12 F1: 53.3 OD x 1.26 mm)'),
]
def hd_tubes():
    p = os.path.join(PKG, 'HD_TUBE_WALLS_ESTIMATE.csv')
    with open(p, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['tube', 'count', 'source_stock', 'standard_OD_mm', 'standard_ID_mm', 'standard_wall_mm_ESTIMATE',
                    'HD_wall_mm_x1.5_ESTIMATE', 'HD_ID_if_OD_kept_mm_ESTIMATE', 'HD_OD_if_ID_kept_mm_ESTIMATE', 'status'])
        for name, c, od, idd, src in TUBES:
            wall = (od - idd) / 2; hw = 1.5 * wall
            w.writerow([name, c, src, od, idd, '%.3f' % wall, '%.3f' % hw, '%.3f' % (od - 2 * hw), '%.3f' % (idd + 2 * hw),
                        'DECIDED by Craig, Dec 20 2026 4:14 AM PT: HD wall grows inward, standard OD kept, HD ID = HD_ID_if_OD_kept_mm_ESTIMATE; HD stock tube selection is for the fabricator'])

if __name__ == '__main__':
    for n in NINE:
        t = update_parts(n); update_bom(n); print(n, 'frame mass as modelled %.3f kg (ESTIMATE)' % t)
    hd_tubes()
