import runpy, sys, os, math, csv, json, datetime, textwrap
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
OUT = sys.argv[1]
G = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_parts.py'), run_name='gen')
PARTS = G['PARTS']; SRC = G['SRC']
RATE = {'3': (75, 150), '5': (125, 250)}
REV = 'rev B'; DRAFT = 'DRAFT for review: design choices resolved, vendor-STEP and stress checks pending (fabricator)'
COMMIT = 'main 1fd128a (PR #72)'
GEN_TOL = 'General tolerances ISO 2768-mK (G1 adopted). Bores as stated. Bolt patterns: true position D0.10 to datum A (mounting face) / B (pilot). Break edges 0.3 max. Internal corners R2 min unless noted, not modelled (G2 adopted).'
def is5(p): return '5-axis' in p['process'] and 'or 5-axis' not in p['process']
for p in PARTS:
    lo, hi = RATE['5'] if is5(p) else RATE['3']
    p['rate'] = ('5' if is5(p) else '3') + '-axis $' + str(lo) + '-' + str(hi) + '/h'
    p['cost_lo'] = round(p['hours'] * lo); p['cost_hi'] = round(p['hours'] * hi)
def edges2d(shape, proj):
    segs = []
    for e in shape.Edges():
        L = e.Length(); n = 2 if e.geomType() == 'LINE' else max(8, min(64, int(L / 2)))
        segs.append(np.array([proj(e.positionAt(t)) for t in np.linspace(0, 1, n)]))
    return segs
PRJ = {'FRONT (x-z)': lambda v: (v.x, v.z), 'TOP (x-y)': lambda v: (v.x, v.y), 'SIDE (y-z)': lambda v: (v.y, v.z),
       'ISO': lambda v: ((v.x - v.y) * 0.8660, (v.x + v.y) * 0.25 + v.z * 0.8660)}
def dimline(ax, a, b, off, horiz, txt):
    if horiz:
        ax.annotate('', (a, off), (b, off), arrowprops=dict(arrowstyle='<->', lw=0.6)); ax.text((a + b) / 2, off, txt, ha='center', va='bottom', fontsize=6.5)
    else:
        ax.annotate('', (off, a), (off, b), arrowprops=dict(arrowstyle='<->', lw=0.6)); ax.text(off, (a + b) / 2, txt, ha='right', va='center', fontsize=6.5, rotation=90)
def part_page(pdf, p, sheet, nsheets):
    fig = plt.figure(figsize=(16.54, 11.69)); s = p['shape']; bb = s.BoundingBox()
    boxes = {'FRONT (x-z)': [0.03, 0.52, 0.30, 0.40], 'TOP (x-y)': [0.03, 0.09, 0.30, 0.40], 'SIDE (y-z)': [0.35, 0.52, 0.25, 0.40], 'ISO': [0.35, 0.09, 0.25, 0.40]}
    ext = {'FRONT (x-z)': ((bb.xmin, bb.xmax), (bb.zmin, bb.zmax), 'x', 'z'), 'TOP (x-y)': ((bb.xmin, bb.xmax), (bb.ymin, bb.ymax), 'x', 'y'), 'SIDE (y-z)': ((bb.ymin, bb.ymax), (bb.zmin, bb.zmax), 'y', 'z')}
    for nm, rect in boxes.items():
        ax = fig.add_axes(rect); ax.set_aspect('equal'); ax.set_title(nm, fontsize=8)
        for sg in edges2d(s, PRJ[nm]): ax.plot(sg[:, 0], sg[:, 1], 'k-', lw=0.45)
        ax.tick_params(labelsize=6)
        if nm in ext:
            (h0, h1), (v0, v1), hn, vn = ext[nm]; pad = 0.12 * max(h1 - h0, v1 - v0, 10)
            dimline(ax, h0, h1, v0 - pad * 0.6, True, f'{h1-h0:.1f}'); dimline(ax, v0, v1, h0 - pad * 0.6, False, f'{v1-v0:.1f}')
            ax.set_xlim(h0 - pad * 1.3, h1 + pad * 0.5); ax.set_ylim(v0 - pad * 1.3, v1 + pad * 0.5)
            ax.set_xlabel(f'{hn} [mm] (extents {h0:.1f}..{h1:.1f})', fontsize=6); ax.set_ylabel(f'{vn} [mm] ({v0:.1f}..{v1:.1f})', fontsize=6)
        else: ax.axis('off')
    tx = fig.add_axes([0.62, 0.06, 0.37, 0.88]); tx.axis('off')
    matl = p['material'] + (' (plate AMS-QQ-A-250/12 or bar AMS 4154)' if p['material'].startswith('7075') else ' (AMS-QQ-A-250/11)')
    lines = ['KEY DIMENSIONS AND SOURCES'] + ['- ' + d for d in p['dims']] + ['', 'RESOLVED IN REV B (see AMBIGUITIES_RESOLVED.md): ' + ', '.join(p['res'] or ['-']) + ('   [NEW PART IN REV B]' if p['new'] else '')] + [
        '', 'MATERIAL: ' + matl, 'FINISH: ' + p['finish'], 'PROCESS (est.): ' + p['process'],
        f'EST. MACHINING: {p["hours"]} h each @ {p["rate"]} = ${p["cost_lo"]}-{p["cost_hi"]} each (ESTIMATE, not a quote)',
        f'MODEL MASS: {p["mass_kg"]*1000:.0f} g each as modelled; est. {p["mass_est_kg"]*1000:.0f} g after {p["pocket_frac"]*100:.0f} % pocketing (ESTIMATE; budget ' + (f'{p["budget"]*1000:.0f} g' if p['budget'] else 'see note') + f'). {p["note"]}',
        '', 'GENERAL: ' + GEN_TOL, 'Frames: shank frame (knee axis z=0, x fwd, y outboard for LEFT leg) or foot frame (ankle origin); RIGHT = mirror in x-z.',
        'Every rev A TBD is resolved with the recommended option; values marked PLACEHOLDER or verify are interfaces to confirm against vendor STEP models (fabricator) before release.']
    out = []
    for l in lines: out += textwrap.wrap(l, 92) or ['']
    tx.text(0, 1, '\n'.join(out), va='top', fontsize=6.8, family='monospace')
    fig.text(0.02, 0.025, f'Unit-1 six-foot L — {p["name"]} — {REV} — {DRAFT}', fontsize=10, weight='bold', color='darkred')
    fig.text(0.02, 0.008, f'P/N {p["pn"]}   Qty {p["qty"]}   Handing: {p["handing"]}   Material: {p["material"]}   Model mass {p["mass_kg"]*1000:.0f} g each (est. {p["mass_est_kg"]*1000:.0f} g)   Units mm   Sheet {sheet}/{nsheets}   Jade, 2026-12-12 (rev B)   Basis {COMMIT}', fontsize=6.5)
    fig.add_artist(plt.Rectangle((0.005, 0.003), 0.99, 0.994, fill=False, lw=1.2, transform=fig.transFigure))
    pdf.savefig(fig); plt.close(fig)
os.makedirs(f'{OUT}/drawings', exist_ok=True)
for i, p in enumerate(PARTS):
    with PdfPages(f'{OUT}/drawings/{p["pn"]}_revB_DRAFT.pdf') as pdf: part_page(pdf, p, i + 1, len(PARTS))
hdr = ['part_no', 'name', 'family', 'qty', 'handing', 'material', 'finish', 'process', 'est_machining_h_each', 'rate_basis', 'est_fab_cost_each_usd_low', 'est_fab_cost_each_usd_high',
       'est_fab_cost_line_usd_low', 'est_fab_cost_line_usd_high', 'model_mass_each_kg', 'model_mass_line_kg', 'pocket_frac', 'est_mass_each_kg', 'est_mass_line_kg', 'budget_mass_each_kg', 'bbox_mm_xyz', 'step_files', 'dimension_sources', 'resolved_refs', 'note']
def srcs(p):
    t = ' '.join(p['dims']); s = []
    for k, w in [('repo', 'repo'), ('X15', 'X15 catalog'), ('RS04', 'RS04 manual'), ('RS03', 'RS03 manual'), ('vendor', 'tube vendor'), ('sim', 'sim model'), ('budget', 'mass budget'), ('DERIVED', 'derived'), ('ESTIMATE', 'estimate'), ('PLACEHOLDER', 'placeholders')]:
        if k in t: s.append(w)
    return '; '.join(dict.fromkeys(s))
with open(f'{OUT}/U1L_frame_parts_list_revB.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(hdr)
    for p in PARTS:
        w.writerow([p['pn'], p['name'], p['family'], p['qty'], p['handing'], p['material'], p['finish'], p['process'], p['hours'], p['rate'] + ' (ESTIMATE)', p['cost_lo'], p['cost_hi'],
                    p['cost_lo'] * p['qty'], p['cost_hi'] * p['qty'], p['mass_kg'], round(p['mass_kg'] * p['qty'], 3), p['pocket_frac'], p['mass_est_kg'], round(p['mass_est_kg'] * p['qty'], 3), p['budget'] or '', 'x'.join(map(str, p['bbox'])), ' '.join(x + '.step' for x in p['files']),
                    srcs(p), ' '.join(p['res']), p['note']])
fam = {}
for p in PARTS:
    f = fam.setdefault(p['family'], dict(designs=0, pieces=0, kg=0, kg_est=0, lo=0, hi=0, h=0))
    f['designs'] += 1; f['pieces'] += p['qty']; f['kg'] += p['mass_kg'] * p['qty']; f['kg_est'] += p['mass_est_kg'] * p['qty']; f['lo'] += p['cost_lo'] * p['qty']; f['hi'] += p['cost_hi'] * p['qty']; f['h'] += p['hours'] * p['qty']
tot = {k: sum(v[k] for v in fam.values()) for k in ['designs', 'pieces', 'kg', 'kg_est', 'lo', 'hi', 'h']}
json.dump(dict(families=fam, total=tot), open(f'{OUT}/summary.json', 'w'), indent=1)
from reportlab.lib.pagesizes import A3, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
st = getSampleStyleSheet(); sm = st['BodyText'].clone('sm'); sm.fontSize = 6.2; sm.leading = 7.4
def P(x): return Paragraph(str(x), sm)
doc = SimpleDocTemplate(f'{OUT}/U1L_frame_parts_list_revB.pdf', pagesize=landscape(A3), leftMargin=20, rightMargin=20, topMargin=20, bottomMargin=20)
el = [Paragraph(f'Unit-1 six-foot L — Frame fab parts list — {REV} — {DRAFT}', st['Title']),
      Paragraph('Masses: CAD model as modelled (decks pocketed in the model) / estimated after the P1 pocketing percentages for the other parts (ESTIMATE). Machining hours and costs are ESTIMATES, not quotes: rate basis 3-axis $75–150/h, 5-axis $125–250/h '
                '(FRAME_RESEARCH.md, quotedpart.com machine-shop-rates-2026). Raw aluminium stock, finish lots, bonding, CF tubes and first-article inspection are NOT in the per-part cost. Basis: ' + SRC['repo'], sm), Spacer(1, 6)]
cols = ['P/N', 'Name', 'Qty', 'Hand', 'Material', 'Finish', 'Process', 'h ea', 'Rate', '$ ea (est)', '$ line (est)', 'kg ea (model / est.)', 'kg budget ea', 'Dim sources', 'Resolved']
data = [cols] + [[P(p['pn']), P(p['name']), p['qty'], P(p['handing']), P(p['material']), P(p['finish']), P(p['process']), p['hours'], P(p['rate']), f'{p["cost_lo"]}–{p["cost_hi"]}',
                  f'{p["cost_lo"]*p["qty"]:,}–{p["cost_hi"]*p["qty"]:,}', f'{p["mass_kg"]:.3f} / {p["mass_est_kg"]:.3f}', p['budget'] or '—', P(srcs(p)), P(' '.join(p['res']) + (' NEW' if p['new'] else ''))] for p in PARTS]
data.append(['', P('<b>TOTAL</b>'), tot['pieces'], '', '', '', '', f'{tot["h"]:.0f} h', '', '', f'{tot["lo"]:,}–{tot["hi"]:,}', f'{tot["kg"]:.2f} / {tot["kg_est"]:.2f} kg', '', '', ''])
t = Table(data, repeatRows=1, colWidths=[62, 120, 22, 40, 48, 120, 95, 24, 58, 50, 62, 40, 38, 80, 110])
t.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), 0.3, colors.grey), ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey), ('FONTSIZE', (0, 0), (-1, -1), 6.2), ('VALIGN', (0, 0), (-1, -1), 'TOP')]))
el += [t, Spacer(1, 8)]
fd = [['Family', 'Designs', 'Pieces', 'Model / est. kg', 'Est. h', 'Est. machining $']] + [[k, v['designs'], v['pieces'], f'{v["kg"]:.2f} / {v["kg_est"]:.2f}', f'{v["h"]:.0f}', f'{v["lo"]:,}–{v["hi"]:,}'] for k, v in fam.items()]
ft = Table(fd); ft.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), 0.3, colors.grey), ('FONTSIZE', (0, 0), (-1, -1), 7)])); el += [ft, Spacer(1, 6)]
el.append(Paragraph('Stock CF tubes (bought, not machined; lengths from the mass budget, net of the 1.0 x OD socket depth, B1): thigh 4 x 447 mm, shank 4 x ~155 mm (knee fitting to cradle sockets; the T-800 shank shortening is taken in the taper box and ankle yoke), upper arm 2 x 318, forearm 2 x 268, torso longerons 4 x 467 (T-800 proportions, Dec 30 2026; cut lengths incl. sockets in cad/fab_package_fullsize/CARBON_TUBE_SCHEDULE_ESTIMATE.csv).', sm))
doc.build(el)
print(json.dumps(dict(families=fam, total=tot), indent=1))
