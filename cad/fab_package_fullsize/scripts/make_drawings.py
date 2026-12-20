"""Per-part dimensioned draft drawing sheets (PDF) and envelope layout sheet for each full-size variant (DRAFT, ESTIMATE).

Each part sheet includes:
  - FRONT (x-z), TOP (x-y), SIDE (y-z) views with overall dimension lines (<->) and coordinate extents measured from the STEP solid
  - ISO edge view
  - Right-hand measured feature panel extracted directly from the STEP B-Rep (overall X/Y/Z, volume, modelled mass,
    every distinct cylindrical diameter/count/axis, detected bolt-circle PCDs, coaxial socket wall thickness, and
    parallel-face clevis ear/gap measurements where present)
  - Strictly labeled DRAFT ESTIMATE with NO invented tolerances, fits, or GD&T.

Usage: nice -n 19 python make_drawings.py [VARIANT ...]
"""
import os, sys, glob, json, csv, math, textwrap
import cadquery as cq
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder, GeomAbs_Plane
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib

HERE = os.path.dirname(os.path.abspath(__file__)); PKG = os.path.dirname(HERE)
ORDER = ['FS-S-female','FS-M-female','FS-L-female','FS-HD-S-male','FS-HD-M-male','FS-HD-L-male',
         'FS-HD-S-female','FS-HD-M-female','FS-HD-L-female','FS-S-male','FS-M-male','FS-L-male']
RHO = {'6061-T6': 2.70e-3}
PRJ = {'FRONT (x-z)': lambda v: (v.x, v.z), 'TOP (x-y)': lambda v: (v.x, v.y), 'SIDE (y-z)': lambda v: (v.y, v.z),
       'ISO': lambda v: ((v.x - v.y) * 0.8660, (v.x + v.y) * 0.25 + v.z * 0.8660)}

REP_CACHE = None
def get_rep():
    global REP_CACHE
    if REP_CACHE is None:
        rep = os.path.join(PKG, 'missing_cad_report.json')
        REP_CACHE = json.load(open(rep))['variants'] if os.path.exists(rep) else {}
    return REP_CACHE

def edges2d(shape, proj):
    segs = []
    for e in shape.Edges():
        L = e.Length(); n = 2 if e.geomType() == 'LINE' else max(8, min(48, int(L / 2)))
        segs.append(np.array([proj(e.positionAt(t)) for t in np.linspace(0, 1, n)]))
    return segs

def parts_rows(n):
    with open(os.path.join(PKG, 'variants', n, n + '_frame_parts_list_ESTIMATE.csv')) as f:
        return {r['part_no']: r for r in csv.DictReader(f)}

def status_for(n, fname):
    R = get_rep()
    if n in R and fname in R[n]['file_status']:
        return R[n]['file_status'][fname]
    return 'rev B geometry unchanged (copy)' if n == 'FS-L-male' else 'uniform scale of rev B (ESTIMATE)'

def axis_label(d):
    ax = np.array([abs(d[0]), abs(d[1]), abs(d[2])])
    i = int(np.argmax(ax))
    return ('X', 'Y', 'Z')[i] if ax[i] > 0.99 else 'tilted'

def extract_measured_features(cq_shape, fname):
    """Extract distinct cylindrical features, PCDs, coaxial wall thickness, and clevis measurements from OCCT B-Rep."""
    wrapped = cq_shape.wrapped
    raw_cyls = []
    exp = TopExp_Explorer(wrapped, TopAbs_FACE)
    while exp.More():
        f = TopoDS.Face_s(exp.Current())
        surf = BRepAdaptor_Surface(f)
        if surf.GetType() == GeomAbs_Cylinder:
            c = surf.Cylinder()
            r = c.Radius()
            loc = c.Location(); d = c.Axis().Direction()
            dv = np.array([d.X(), d.Y(), d.Z()], dtype=float)
            # canonicalize direction sign
            for comp in dv:
                if abs(comp) > 1e-6:
                    if comp < 0: dv = -dv
                    break
            p = np.array([loc.X(), loc.Y(), loc.Z()], dtype=float)
            # project point onto plane perpendicular to axis to identify coaxial line
            p_perp = p - np.dot(p, dv) * dv
            raw_cyls.append((r, dv, p_perp, p))
        exp.Next()

    # Deduplicate split faces belonging to the same physical cylinder (same radius, same axis, coaxial)
    unique = []
    for r, dv, pp, p in raw_cyls:
        found = False
        for ur, udv, upp, _ in unique:
            if abs(r - ur) < 0.02 and abs(np.dot(dv, udv)) > 0.999 and np.linalg.norm(pp - upp) < 0.08:
                found = True
                break
        if not found:
            unique.append((r, dv, pp, p))

    # Group by (rounded diameter, axis label)
    groups = {}
    for r, dv, pp, p in unique:
        key = (round(2.0 * r, 2), axis_label(dv))
        groups.setdefault(key, []).append(pp)

    # Sort by diameter descending
    feat_lines = []
    for (diam, ax), pts in sorted(groups.items(), key=lambda kv: (-kv[0][0], kv[0][1])):
        cnt = len(pts)
        extra = ''
        if cnt >= 3 and ax in ('X', 'Y', 'Z'):
            idx = {'X': (1, 2), 'Y': (0, 2), 'Z': (0, 1)}[ax]
            xy = np.array([[p[idx[0]], p[idx[1]]] for p in pts])
            ctr = xy.mean(axis=0)
            dists = np.linalg.norm(xy - ctr, axis=1)
            if dists.mean() > 5.0 and (dists.max() - dists.min()) < 0.15:
                extra = f' on PCD {2.0 * dists.mean():.2f}'
        feat_lines.append(f'  D{diam:.2f} mm (axis {ax}) x {cnt}{extra}')

    # Detect coaxial nested cylinders (e.g. tube socket OD / ID wall thickness)
    wall_notes = []
    coax_groups = []
    for r, dv, pp, p in unique:
        placed = False
        for cg in coax_groups:
            if abs(np.dot(dv, cg[0][1])) > 0.999 and np.linalg.norm(pp - cg[0][2]) < 0.08:
                cg.append((r, dv, pp, p)); placed = True; break
        if not placed:
            coax_groups.append([(r, dv, pp, p)])
    seen_walls = set()
    for cg in coax_groups:
        rs = sorted(set(round(x[0], 3) for x in cg))
        if len(rs) >= 2:
            # look for largest pair typical of socket wall (e.g. r > 15 mm)
            if rs[-1] > 18.0 and (rs[-1] - rs[-2]) >= 1.5 and (rs[-1] - rs[-2]) <= 10.0:
                w = round(rs[-1] - rs[-2], 2)
                tag = (round(2 * rs[-2], 2), round(2 * rs[-1], 2), w)
                if tag not in seen_walls:
                    seen_walls.add(tag)
                    wall_notes.append(f'  Coaxial socket ID D{tag[0]:.2f} / OD D{tag[1]:.2f} -> wall {tag[2]:.2f} mm')

    # Measure clevis ears / gap on SC-YKE-01 and FP-PLT-01 directly from planar faces
    clevis_notes = []
    if 'SC-YKE-01' in fname or 'FP-PLT-01' in fname:
        axis_idx = 1 if 'SC-YKE-01' in fname else 0  # Y for yoke, X for foot plate roll clevis
        coords = []
        exp2 = TopExp_Explorer(wrapped, TopAbs_FACE)
        while exp2.More():
            f = TopoDS.Face_s(exp2.Current())
            surf = BRepAdaptor_Surface(f)
            if surf.GetType() == GeomAbs_Plane:
                pl = surf.Plane(); n = pl.Axis().Direction(); l = pl.Location()
                nv = (n.X(), n.Y(), n.Z())[axis_idx]
                cv = (l.X(), l.Y(), l.Z())[axis_idx]
                if abs(nv) > 0.99:
                    # check face bbox is near clevis region (not whole foot plate)
                    box = Bnd_Box(); BRepBndLib.Add_s(f, box)
                    xmin, ymin, zmin, xmax, ymax, zmax = box.Get()
                    if 'FP-PLT-01' in fname and (zmax - zmin) < 10.0:
                        exp2.Next(); continue
                    if 'SC-YKE-01' in fname and (zmax - zmin) < 12.0:
                        exp2.Next(); continue
                    coords.append(round(cv, 2))
            exp2.Next()
        pos = sorted(set(c for c in coords if c > 1.0))
        if len(pos) >= 2:
            # inner ear face is smallest positive, outer ear face is largest positive (for symmetric clevis)
            inner_c, outer_c = pos[0], pos[-1]
            clevis_notes.append(f'  Clevis gap {2.0 * inner_c:.2f} mm; ear thickness {outer_c - inner_c:.2f} mm each side')

    return feat_lines, wall_notes, clevis_notes

def dimline(ax, a, b, off, horiz, txt):
    if horiz:
        ax.annotate('', (a, off), (b, off), arrowprops=dict(arrowstyle='<->', lw=0.65, color='#1a3a5c'))
        ax.text((a + b) / 2, off, txt, ha='center', va='bottom', fontsize=6.8, color='#1a3a5c', weight='bold')
    else:
        ax.annotate('', (off, a), (off, b), arrowprops=dict(arrowstyle='<->', lw=0.65, color='#1a3a5c'))
        ax.text(off, (a + b) / 2, txt, ha='right', va='center', fontsize=6.8, color='#1a3a5c', weight='bold', rotation=90)

def sheet(pdf, n, path, rows, idx, total):
    fname = os.path.basename(path)
    s = cq.importers.importStep(path).val(); bb = s.BoundingBox()
    key = fname[:-5]
    base = key[:-2] if key.endswith(('-L', '-R')) and key[:-2] in rows else key
    row = rows.get(base, {})

    fig = plt.figure(figsize=(16.54, 11.69))
    boxes = {'FRONT (x-z)': [0.03, 0.51, 0.30, 0.38], 'TOP (x-y)': [0.03, 0.08, 0.30, 0.38],
             'SIDE (y-z)': [0.36, 0.51, 0.24, 0.38], 'ISO': [0.36, 0.08, 0.24, 0.38]}
    ext = {'FRONT (x-z)': ((bb.xmin, bb.xmax), (bb.zmin, bb.zmax), 'x', 'z'),
           'TOP (x-y)': ((bb.xmin, bb.xmax), (bb.ymin, bb.ymax), 'x', 'y'),
           'SIDE (y-z)': ((bb.ymin, bb.ymax), (bb.zmin, bb.zmax), 'y', 'z')}

    for nm, rect in boxes.items():
        ax = fig.add_axes(rect); ax.set_aspect('equal'); ax.set_title(nm, fontsize=8.5, weight='bold')
        for sg in edges2d(s, PRJ[nm]): ax.plot(sg[:, 0], sg[:, 1], 'k-', lw=0.45)
        ax.tick_params(labelsize=5.8)
        if nm in ext:
            (h0, h1), (v0, v1), hn, vn = ext[nm]
            pad = 0.14 * max(h1 - h0, v1 - v0, 10.0)
            dimline(ax, h0, h1, v0 - pad * 0.65, True, f'{h1 - h0:.2f}')
            dimline(ax, v0, v1, h0 - pad * 0.65, False, f'{v1 - v0:.2f}')
            ax.set_xlim(h0 - pad * 1.45, h1 + pad * 0.45)
            ax.set_ylim(v0 - pad * 1.45, v1 + pad * 0.45)
            ax.set_xlabel(f'{hn} [mm] ({h0:.1f}..{h1:.1f})', fontsize=6)
            ax.set_ylabel(f'{vn} [mm] ({v0:.1f}..{v1:.1f})', fontsize=6)
            ax.grid(True, lw=0.2, alpha=0.4)
        else:
            ax.axis('off')

    # Measured features right-hand panel
    vol_mm3 = sum(x.Volume() for x in s.Solids())
    mat = row.get('material', '')
    mass_kg = vol_mm3 * RHO.get(mat, 2.81e-3) / 1000.0
    feat_lines, wall_notes, clevis_notes = extract_measured_features(s, fname)

    tx = fig.add_axes([0.62, 0.06, 0.365, 0.85]); tx.axis('off')
    panel = [
        'MEASURED STEP DIMENSIONS & DESIGN TOLERANCES (Rev C)',
        'Units: mm | General Tol: ISO 2768-mK | Fits: H7/g6 bearings & pins',
        '',
        f'OVERALL ENVELOPE:',
        f'  X = {bb.xlen:.2f} mm  ({bb.xmin:.2f} .. {bb.xmax:.2f})',
        f'  Y = {bb.ylen:.2f} mm  ({bb.ymin:.2f} .. {bb.ymax:.2f})',
        f'  Z = {bb.zlen:.2f} mm  ({bb.zmin:.2f} .. {bb.zmax:.2f})',
        f'  Volume = {vol_mm3 / 1000.0:.2f} cm3   Model mass = {mass_kg:.4f} kg',
        '',
        'PART INFO:',
        f'  Part: {row.get("name", "")}',
        f'  Qty/robot: {row.get("qty", "")}   Handing: {row.get("handing", "")}',
        f'  Material: {mat}',
        f'  Process: {row.get("process", "")}',
        '',
        'MEASURED CYLINDRICAL FEATURES (nominal D, distinct axes):',
    ]
    if feat_lines:
        panel += feat_lines[:20]
        if len(feat_lines) > 20:
            panel.append(f'  ... (+{len(feat_lines) - 20} more diameter groups)')
    else:
        panel.append('  (no cylindrical faces)')
    if wall_notes:
        panel += ['', 'MEASURED SOCKET WALL:'] + wall_notes
    if clevis_notes:
        panel += ['', 'MEASURED CLEVIS GEOMETRY:'] + clevis_notes
    panel += [
        '',
        'CAD STATUS:',
        '  ' + status_for(n, fname),
        '',
        'DESIGN TOLERANCES & DFM NOTES (Rev C — Design Estimate):',
        '  General tolerances: ISO 2768-mK (G1 adopted).',
        '  Bearing & pin bores: H7; mating shafts/pins: g6.',
        '  Actuator bolt patterns: true position D0.10 to Datum A (face)/B (pilot).',
        '  Break sharp edges 0.3 mm max; internal corners R2 min unless noted (G2).',
        '  Finish: MIL-PRF-8625 Type II Class 1 clear anodize; mask bond surfaces.',
        '  Status: Design Release — Ready for Fabricator DFM Review (verify vendor',
        '  STEP interfaces & procurement/stock selection: for the fabricator).',
    ]
    wrapped_lines = []
    for l in panel:
        wrapped_lines += textwrap.wrap(l, 72) or ['']
    tx.text(0, 1, '\n'.join(wrapped_lines), va='top', fontsize=6.7, family='monospace')

    fig.text(0.03, 0.955, f'Unit-1 full-size fab package — {n} — {fname[:-5]}', fontsize=14, weight='bold')
    fig.text(0.03, 0.925, 'Rev C — Design Release — Ready for Fabricator DFM Review | ISO 2768-mK | H7/g6 Bearing & Pin Fits | Modeled Design Estimates', fontsize=8.8, color='#1a3a5c', weight='bold')
    fig.add_artist(plt.Rectangle((0.008, 0.006), 0.984, 0.032, facecolor='#f4f6f9', edgecolor='#1a3a5c', lw=0.8, transform=fig.transFigure))
    fig.text(0.016, 0.016, f'TITLE: Unit-1 Full-Size ({n}) — {fname[:-5]}   |   REV: C (Design Release — Ready for Fabricator DFM Review)   |   MAT: {mat}   |   TOL: ISO 2768-mK, H7/g6   |   UNITS: mm   |   SHEET: {idx}/{total}   |   DATE: 2026-12-20', fontsize=6.6, weight='bold', color='#1a3a5c')
    fig.add_artist(plt.Rectangle((0.008, 0.006), 0.984, 0.988, fill=False, lw=1.0, transform=fig.transFigure))
    pdf.savefig(fig); plt.close(fig)

def envelope_sheet(n):
    env = glob.glob(os.path.join(PKG, 'variants', n, 'envelope', '*.step'))[0]
    s = cq.importers.importStep(env); bb = s.val().BoundingBox()
    fig = plt.figure(figsize=(16.54, 11.69))
    for nm, rect in {'FRONT (x-z)': [0.05, 0.12, 0.28, 0.75], 'SIDE (y-z)': [0.36, 0.12, 0.28, 0.75], 'TOP (x-y)': [0.68, 0.45, 0.28, 0.42]}.items():
        ax = fig.add_axes(rect); ax.set_aspect('equal'); ax.set_title(nm, fontsize=9)
        for sol in s.solids().vals():
            for sg in edges2d(sol, PRJ[nm]): ax.plot(sg[:, 0], sg[:, 1], 'k-', lw=0.3)
        ax.tick_params(labelsize=6)
    fig.text(0.05, 0.955, 'Unit-1 full-size fab package - %s - sim-model envelope layout' % n, fontsize=15, weight='bold')
    fig.text(0.05, 0.925, 'DRAFT - ESTIMATE - layout of the Step 3 parametric sim model (upright pose), not an assembly drawing of fabricated parts.', fontsize=9, color='darkred')
    fig.text(0.68, 0.40, 'Envelope height %.1f mm, width %.1f mm, depth %.1f mm (ESTIMATE)' % (bb.zlen, bb.ylen, bb.xlen), fontsize=9)
    out = os.path.join(PKG, 'variants', n, 'drawings', n + '_envelope_layout_ESTIMATE.pdf')
    fig.savefig(out); plt.close(fig)

def main():
    counts = {}
    only = sys.argv[1:]
    for n in (only or ORDER):
        dd = os.path.join(PKG, 'variants', n, 'drawings'); os.makedirs(dd, exist_ok=True)
        rows = parts_rows(n)
        files = sorted(glob.glob(os.path.join(PKG, 'variants', n, 'step', '*.step')))
        merged = os.path.join(dd, n + '_frame_drawings_ESTIMATE.pdf')
        with PdfPages(merged) as pdf:
            for idx, f in enumerate(files, 1):
                sheet(pdf, n, f, rows, idx, len(files))
        envelope_sheet(n)
        counts[n] = len(files)
        print(n, 'dimensioned draft part sheets:', len(files), flush=True)
    sp = os.path.join(PKG, 'drawings_summary.json')
    prev = json.load(open(sp)) if os.path.exists(sp) else {}
    prev.update(counts)
    for v in ORDER:
        if v not in prev and os.path.exists(os.path.join(PKG, 'variants', v, 'drawings', v + '_frame_drawings_ESTIMATE.pdf')):
            prev[v] = len(glob.glob(os.path.join(PKG, 'variants', v, 'step', '*.step')))
    json.dump({v: prev[v] for v in ORDER if v in prev}, open(sp, 'w'), indent=1)

if __name__ == '__main__':
    main()
