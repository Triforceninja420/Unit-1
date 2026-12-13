# Rev B stiffness proposals for human-pace walking (about 1.3 m/s, ASSUMPTION). Hand calcs, every number an ESTIMATE.
import math, json
E_CF = 100e3     # MPa, IM roll-wrapped CF tube axial modulus (ESTIMATE; vendor data needed)
RHO_CF, RHO_AL = 1.55e-3, 2.81e-3   # g/mm3
BW = 102.77 * 9.81
def tube(od, idd): return math.pi / 64 * (od**4 - idd**4), math.pi / 4 * (od**2 - idd**2)
out = {}
# ---- tubes ----
cases = {
 'thigh': dict(now=(53.3, 50.8), new=(53.3, 49.3), L=448, n=4, per_leg=2, note='same OD, 2.0 mm wall instead of 1.25 (sockets and fittings unchanged); stock-first: same-OD heavier-wall IM tube, vendor check for the fabricator'),
 'shank': dict(now=(45.29, 41.28), new=(53.3, 49.3), L=155, n=4, per_leg=2, note='upsize to the thigh OD at 2.0 mm wall (socket bridge and SH fittings re-bored to 53.9)'),
 'longeron (pelvis to shoulder deck)': dict(now=(53.3, 50.8), new=(53.3, 49.3), L=600, n=4, per_leg=None, note='same OD, 2.0 mm wall'),
}
for k, c in cases.items():
    I0, A0 = tube(*c['now']); I1, A1 = tube(*c['new'])
    dm = (A1 - A0) * c['L'] * RHO_CF * c['n'] / 1000
    o = dict(EI_gain=round(I1 / I0, 2), mass_delta_kg=round(dm, 3), now=c['now'], new=c['new'], note=c['note'])
    if c['per_leg']:
        # lateral tip stiffness of the pair as a cantilever (k = 3EI/L^3), foot side force 0.3 x BW at 2 g impact
        for tag, I in (('now', I0), ('new', I1)):
            kk = 3 * E_CF * I * c['per_leg'] / c['L']**3; F = 0.6 * BW
            o[f'k_{tag}_N_per_mm'] = round(kk, 1); o[f'defl_{tag}_mm_at_{F:.0f}N'] = round(F / kk, 2)
    out[k] = o
# ---- pelvis (hip deck) ----
b, t0 = 1.0, 8.0
I_plate = b * t0**3 / 12 * 0.6            # 8 mm deck, rev B pockets (keeps about 60 % of the bending section, ESTIMATE)
t_s, h = 3.0, 40.0                         # twin-skin torsion box: 2 x 3 mm 7075 skins, 40 mm deep, 4 webs
I_box = b * (h**3 - (h - 2 * t_s)**3) / 12 * 0.7
mass_now = 1.159   # rev B pocketed hip deck (model)
mass_box = 450 * 220 * (2 * t_s) * RHO_AL / 1000 * 0.75 + 4 * 220 * (h - 2 * t_s) * 3 * RHO_AL / 1000
out['pelvis (hip deck)'] = dict(bending_gain=round(I_box / I_plate, 1), torsion_gain='about 20-40x (closed section, ESTIMATE)', mass_delta_kg=round(mass_box - mass_now, 2),
    note='replace the 8 mm pocketed plate with a 40 mm-deep twin-skin box (2 x 3 mm skins, 4 webs, skins pocketed 25 %); hip yaw RS03 mounts on the bottom skin, longerons on the top skin')
# ---- hip brackets HYR / HRP ----
out['hip brackets (HYR + HRP)'] = dict(stiffness_gain='about 1.9-2.5x (plates 8 -> 10 mm: t^3 = 1.95x; L web -> closed U channel with a second web)', mass_delta_kg=round(2 * (0.34 + 0.63) * 0.30, 2),
    note='mass delta = +30 % on the 4 brackets (model 0.34 / 0.63 kg each), before the 25 % pocketing estimate')
# ---- knee (thigh / shank tube-end fittings at the knee, A13720) ----
out['knee fittings (FT-TH / FT-SH at the knee)'] = dict(stiffness_gain='about 1.5-2x in joint rotation (flange 8 -> 12 mm, socket 1.0 -> 1.5 x OD, 4 -> 8 bolts once the A13720 pattern is pulled)', mass_delta_kg=round(8 * 0.10, 2),
    note='8 knee-end fittings (4 thigh, 4 shank) at about +0.10 kg each (ESTIMATE)')
# series combination: assumed leg compliance shares (ASSUMPTION)
share = {'thigh tubes': 0.30, 'shank tubes + taper box': 0.15, 'hip brackets': 0.30, 'knee fittings': 0.25}
gain = {'thigh tubes': out['thigh']['EI_gain'], 'shank tubes + taper box': 0.15 / (0.05 / out['shank']['EI_gain'] + 0.10), 'hip brackets': 2.0, 'knee fittings': 1.6}
comp = sum(share[k] / gain[k] for k in share)
out['leg_combined'] = dict(assumed_compliance_shares=share, per_item_gain=gain, leg_stiffness_gain=round(1 / comp, 2), natural_freq_gain=round(math.sqrt(1 / comp), 2),
    note='leg side-load stiffness gain if all four leg items land; frequency scales as sqrt(k) with mass roughly constant (mass deltas are small vs 102.8 kg)')
out['total_mass_delta_kg'] = round(sum(v['mass_delta_kg'] for v in out.values() if isinstance(v, dict) and 'mass_delta_kg' in v), 2)
json.dump(out, open('/workspace/unit1_cad_revB/pkg/stiffness_estimates.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
