import json, sys
from reportlab.lib.pagesizes import A3, landscape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
O = sys.argv[1]; st = getSampleStyleSheet()
s = json.load(open(O + '/summary.json')); mb = json.load(open(O + '/mass_vs_budget.json')); t_ = s['total']
el = [Paragraph('Unit-1 six-foot L — Frame fabrication drawings — rev B — DRAFT for review', st['Title']),
      Paragraph('Basis: Triforceninja420/Unit-1 main 1fd128a (PR #72: girdle S31/S32 + neck roll S25 + carbon-foam shell) and /workspace/unit1_hwdesign/S31_stage.md (S31 = MyActuator RMD-X8-P18-90 1:1; custom 3:1 stage retired). '
                '%d part designs / %d pieces. Mass %.2f kg as modelled (decks pocketed), about %.2f kg after the P1 pocketing percentages (ESTIMATE). Girdle + neck frame parts %.2f kg est., not in the 102.77 kg budget. '
                'Estimated machining %.0f h, $%s–%s (ESTIMATE, not a quote; 3-axis $75–150/h, 5-axis $125–250/h). Every rev A ambiguity is resolved with the recommended option: AMBIGUITIES_RESOLVED.md; changes: CHANGES.md. '
                'Local only: nothing pushed, ordered or sent.' % (t_['designs'], t_['pieces'], t_['kg'], t_['kg_est'], mb['girdle_neck_est_kg'], t_['h'], format(t_['lo'], ','), format(t_['hi'], ',')), st['BodyText']), Spacer(1, 8),
      Image(O + '/unit1_6ftL_frame_preview_revB.png', width=1000, height=500)]
d = [['Family', 'Designs', 'Pieces', 'Model kg', 'Est. pocketed kg', 'Est. h', 'Est. $']] + [[k, v['designs'], v['pieces'], '%.2f' % v['kg'], '%.2f' % v['kg_est'], '%.0f' % v['h'], '%s–%s' % (format(v['lo'], ','), format(v['hi'], ','))] for k, v in s['families'].items()]
t = Table(d); t.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), 0.3, colors.grey), ('FONTSIZE', (0, 0), (-1, -1), 8)])); el += [Spacer(1, 6), t]
SimpleDocTemplate(O + '/cover.pdf', pagesize=landscape(A3), topMargin=20, bottomMargin=20).build(el)
