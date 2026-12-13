# after draw.py: mass_vs_budget.json, then cover + merged PDF + zip are run by build.sh
import json, sys
O = sys.argv[1]
s = json.load(open(O + '/summary.json')); P = json.load(open(O + '/parts.json'))['parts']
A = json.load(open('/workspace/unit1_cad/pkg/summary.json'))['total']
gn = sum(p['mass_est_kg'] * p['qty'] for p in P if p['family'] == 'Girdle + neck' and p['new'])
gn_m = sum(p['mass_kg'] * p['qty'] for p in P if p['family'] == 'Girdle + neck' and p['new'])
json.dump(dict(model_total_kg=round(s['total']['kg'], 3), est_pocketed_total_kg=round(s['total']['kg_est'], 3), girdle_neck_new_parts_model_kg=round(gn_m, 3), girdle_neck_est_kg=round(gn, 3),
               revA_total=A, note='rev B masses: decks pocketed in the model; other parts carry P1 percentages as an estimate. Girdle / neck-roll frame parts are not in the repo 102.77 kg budget (PR #72 left clavicle and bracket structure out). ESTIMATES.'),
          open(O + '/mass_vs_budget.json', 'w'), indent=1)
print('ok', round(gn, 3))
