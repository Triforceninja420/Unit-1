"""Toe-tendon redesign study (docs/mechanical/TOE_TENDON_REDESIGN.md): make a tendon react on the SHANK so it unloads the ankle.

    python3 sim/toe_tendon_study.py spec              # per-size design numbers (pure Python, no MuJoCo)
    python3 sim/toe_tendon_study.py write             # regenerate sim/toe_tendon_params.json and the doc tables
    python3 sim/toe_tendon_study.py run --models DIR --repo DIR [--jobs FILE] [--out FILE.jsonl]   # MuJoCo runs

`run` needs MuJoCo (sim/mujoco/README.md) and the stock-ankle models (build_model.py --ankle stock --tag _stock,
mass cases mid and high) in DIR. It imports sim/mujoco from --repo and monkeypatches harness.Robot and gait.execute in
memory; no file under sim/mujoco/ is changed (the sim job owns them). The committed results
(sim/toe_tendon_results.json) were run on models built at commit 4920ccc (the step 3 ankle-study commit; HD-S and HD-M
did not build at main then), so the "base" rows reproduce sim/mujoco/results/ankle_study.md section 4 (stock).

Variants (all ESTIMATES):
  base  today's routing: toe loops in Bowden sheaths that end on the foot (no ankle moment).
  A     option (a): each toe's closed loop crosses the ankle on the shank side with arm r_a = k x r_m (flexor and
        extensor equal and opposite, so the loop length is kept); the toe servo's torque tau_t at the MTP gives
        k x tau_t of ankle plantarflexion. The servo error is taken on the spool coordinate q_toe + k q_ankle; firmware
        compensates from the ankle reference ("ref") or the measured angle ("meas").
  B     option (b), one shared servo per foot through a whiffletree: arithmetic only (spec()).
  C     option (c): a passive spring line from the shank, crossing the ankle at arm r_a, inserting on the toes
        (toe_ins, 1/5 of the toe moment each, whiffletree) or on the forefoot (no toe moment). Tension
        T = ks x max(0, x0 - r_a (q_a - q_a0) - [r_m (mean q_toe - q_t0)]); x0 sets T0 = M0 / r_a at the settled stance,
        M0 = Mkg x robot mass. The firmware ankle feed-forward subtracts T x r_a (it knows the angles).
"""
import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)
RESULTS = os.path.join(HERE, "toe_tendon_results.json")
PARAMS = os.path.join(HERE, "toe_tendon_params.json")
DOC = os.path.join(ROOT, "docs", "mechanical", "TOE_TENDON_REDESIGN.md")

SIZES = ("S", "HD-S", "M", "HD-M", "L", "HD")
S_OF = {"S": 1.0, "HD-S": 1.075, "M": 1.15, "HD-M": 1.225, "L": 1.3, "HD": 1.3}
KGCM = 0.0980665                      # N.m per kg.cm
# Feetech STS3032 product specification (2020-06-08), 6 V column: stall 4.5 kg.cm, rated 1.5 kg.cm / 400 mA, no-load
# 0.09 s / 60 deg (111 rpm), stall current 1.2 A, 360 deg position range (0-4096), overload protection after > 80 % of
# stall for 2 s, torque off above 70 C. https://www.feetechrc.com/Data/feetechrc/upload/file/20260622/6391772539739757769932408.pdf
STS3032 = dict(stall_nm=4.5 * KGCM, rated_nm=1.5 * KGCM, noload_rad_s=111.0 * 2 * math.pi / 60, mass_g=20.6,
               range_deg=360.0, overload_frac=0.80, overload_s=2.0, torque_off_c=70.0)
STS3250_RATED, STS3250_STALL = 1.569064, 4.903325      # N.m (sim/mujoco/servos.py, Feetech ST-3250-C001)
BAR = 1.05                                             # Craig's 1.5 x margin: RMS <= 0.67 x 1.57 N.m
SPOOL_R, SHEATH_EFF = 5.0, 0.8888651657803649          # mm; exp(-0.075 x pi/2) (build_model meta, ESTIMATE)
LINE_BREAK_N = 110 * 4.4482216                         # Leadertec PRO RIGGER 0.80 mm, 110 lb (BOM row)

# ---- chosen design (Jade's call for Craig's review) ----
RA_MM = 12.0          # idler line-centre radius = ankle moment arm (688ZZ inside: 8 mm bore radius + 3.6 mm wall + 0.4 line)
MKG = 0.040           # preload moment per kg of robot (high mass case), N.m/kg
KS = 3.0              # N/mm spring rate cap (1.5 and 6 sim-checked; 3 kept the HD-S sway lowest); S takes less, see rate_for()
T_PLANT_MIN = 4.6     # N that must remain at the 50 deg plantar stop (the lowest of the other sizes: M, 4.62 N at 3 N/mm)
INSERT = "forefoot"   # forefoot plate at the MTP line; "toes" (whiffletree) simulated as an alternative
CHOSEN = "CHOSEN_forefoot_ra12_M040_ks3"        # the shank-mount study's rows (k = 3 at every size); physically the same as THIGH_ks3_rk+0
SUSTAINED = ("stand", "oneleg_hold", "wshift")

# per-size model data (models built at 4920ccc; sim/mujoco/build_model.py meta): toe channel r_m (0.30 x toe depth x s),
# settled stance ankle angle (deg, + plantarflexion), robot mass (high case), CoM height at stance (mm), sim ankle height
MODEL = {
    "S":    dict(rm=2.7, stance_deg=-16.4566, mass=12.2258, com_z=257.8, ankle_h=17.97, I_knee=0.005491),
    "HD-S": dict(rm=2.9025, stance_deg=-14.0376, mass=13.7820, com_z=271.8, ankle_h=19.49, I_knee=0.008442),
    "M":    dict(rm=3.105, stance_deg=-13.9152, mass=13.4350, com_z=292.5, ankle_h=20.48, I_knee=0.008928),
    "HD-M": dict(rm=3.3075, stance_deg=-12.0153, mass=15.5050, com_z=302.8, ankle_h=22.00, I_knee=0.013822),
    "L":    dict(rm=3.51, stance_deg=-11.7195, mass=15.0510, com_z=327.0, ankle_h=23.52, I_knee=0.014072),
    "HD":   dict(rm=3.51, stance_deg=-11.2587, mass=16.2960, com_z=319.6, ankle_h=23.52, I_knee=0.017418),
}
# docs/mechanical/ANKLE_JOINT.md section 2 (drawn ankle): pitch-axis height and shank left between the fork plate and the knee axis
ANKLE_CAD = {"S": (64.50, 32.22), "HD-S": (68.24, 34.58), "M": (66.60, 48.23), "HD-M": (70.71, 49.76),
             "L": (68.70, 64.77), "HD": (71.95, 57.62)}
# SHANK-MOUNT LAYOUT (superseded by the thigh mount, docs/mechanical/TOE_TENDON_REDESIGN.md section 12; kept because bom/mass_gaps.py and tools/print_manifest.py
# still read these until their jobs re-point them): added parts per leg: printed volumes from cad/toe_tendon_spring.scad (cm3, Tough 2000 1.20 g/cm3) and ESTIMATES
PRINTED_CM3 = dict(idler=2.2248, tensioner=3.512, slider=0.29, anchor=0.2017, fairlead=2 * 0.1704)
RESIN = 1.20
HW_G = {"688ZZ (ESTIMATE, docs/mechanical/ANKLE_JOINT.md)": 3.5, "M3 screw and nut (ESTIMATE)": 1.5,
        "spring (ESTIMATE: music wire d 1.4, D 7, 37 coils)": 10.4, "line 0.4 m and crimp (ESTIMATE)": 1.2}
SPRING_ENV = dict(od_mm=9.8, len_full_dorsi_mm=81.0)   # ESTIMATE for the 3 N/mm example spring


def rate_for(size, ra=RA_MM, mkg=MKG):
    """Spring rate (N/mm): the largest in 0.1 N/mm steps, capped at KS, that leaves T_PLANT_MIN at the 50 deg plantar stop.
    It scales with the size's preload (mass) and geometry (arm, settled stance angle): 2.5 at S, 3.0 elsewhere."""
    m = MODEL[size]
    t0 = mkg * m["mass"] / (ra / 1000)
    k = (t0 - T_PLANT_MIN) / (ra * math.radians(50.0 - m["stance_deg"]))
    return min(KS, math.floor(k * 10 + 1e-9) / 10)


def chosen_variant(size):
    """Results-file variant for the chosen layout at rk = 0 (the line through the knee axis). At the 3 N/mm sizes the shank-mount rows
    (CHOSEN) are physically the same model and carry the push cases; S has its own rows at 2.5 N/mm (THIGH_ks2.5_rk+0). The THIGH_ks3_rk+0
    rows reproduce CHOSEN (test_thigh_rows_reproduce_chosen)."""
    return CHOSEN if rate_for(size) == KS else thigh_variant(size, 0.0)


def thigh_variant(size, rk=0.0):
    """Thigh-mount rows: rk = the line's effective offset from the knee axis in mm (+ = in front, extends the knee)."""
    return f"THIGH_ks{rate_for(size):g}_rk{rk:+g}"


def spring(size, ra=RA_MM, mkg=MKG, ks=None):
    ks = rate_for(size, ra, mkg) if ks is None else ks
    m = MODEL[size]
    M0 = mkg * m["mass"]
    T0 = M0 / (ra / 1000)
    st = m["stance_deg"]
    t_dorsi = T0 + ks * ra * math.radians(st + 20.0)          # at the 20 deg dorsiflexion stop
    t_plant = T0 - ks * ra * math.radians(50.0 - st)          # at the 50 deg plantarflexion stop (negative = slack)
    slack_deg = st + math.degrees(T0 / (ks * ra))
    return dict(M0_nm=M0, T0_n=T0, x0_mm=T0 / ks, T_dorsi_stop_n=t_dorsi, M_dorsi_stop_nm=t_dorsi * ra / 1000,
                T_plantar_stop_n=t_plant, slack_above_deg=slack_deg, stroke_mm=ra * math.radians(70.0),
                stiffness_nm_rad=ks * 1000 * (ra / 1000) ** 2, line_sf=LINE_BREAK_N / max(t_dorsi, T0))


def option_b(size, ra=RA_MM):
    """One STS3032 per foot through a whiffletree at Craig's margin (0.667 x rated)."""
    t = 0.667 * STS3032["rated_nm"] / (SPOOL_R / 1000) * SHEATH_EFF
    return dict(tension_n=t, ankle_nm=t * ra / 1000, stall_ankle_nm=STS3032["stall_nm"] / (SPOOL_R / 1000) * SHEATH_EFF * ra / 1000)


def option_a(size, k=3.0):
    rm = MODEL[size]["rm"]
    ra = k * rm
    deg_per_ankle = ra / SPOOL_R                       # servo rad per ankle rad
    travel = math.degrees(math.radians(70) * ra / SPOOL_R) + math.degrees(math.radians(115) * rm / SPOOL_R)
    return dict(ra_mm=ra, servo_rad_per_ankle_rad=deg_per_ankle, spool_travel_deg=travel,
                ankle_track_noload_rad_s=STS3032["noload_rad_s"] * SPOOL_R / ra)


def load_results():
    d = json.load(open(RESULTS))
    return {(r["size"], r["variant"], r["case"]): r for r in d["rows"]}, d


def sustained(R, size, var):
    st, ol, ws = R[(size, var, "stand")], R[(size, var, "oneleg")], R[(size, var, "wshift")]
    return dict(stand=st["pitch_rms"], stand_mid=R[(size, var, "stand_mid")]["pitch_rms"], oneleg_hold=ol["hold_pitch_rms"],
                wshift=ws["pitch_rms"], cont=max(st["pitch_rms"], ol["hold_pitch_rms"], ws["pitch_rms"]),
                roll_wshift=ws["roll_rms"], sway=st["sway_mm_s"], sway_mid=R[(size, var, "stand_mid")]["sway_mm_s"],
                push=[R[(size, var, "push_" + d)]["max_impulse_ns"] for d in ("fwd", "back", "lat")],
                push_peak=max(R[(size, var, "push_" + d)]["pitch_peak"] for d in ("fwd", "back", "lat")),
                swing_hold=ol.get("swing_hold_pitch_rms"), swing_peak=ol["swing_pitch_peak"],
                toe_rms=max(R[(size, var, c)]["toe_servo_rms_nm"] for c in ("stand", "oneleg", "wshift")),
                toe_peak=max(R[(size, var, c)]["toe_servo_peak_nm"] for c in ("stand", "oneleg", "wshift", "push_fwd", "push_back", "push_lat")),
                fell=any(R[(size, var, c)]["fell"] for c in ("stand_mid", "stand", "oneleg", "wshift")))


def mass_com(size):
    """SHANK-MOUNT estimate (superseded; bom/mass_gaps.py still reads it). The chosen thigh layout is mass_com_thigh()."""
    m = MODEL[size]
    printed = {k: v * RESIN for k, v in PRINTED_CM3.items()}
    per_leg = sum(printed.values()) + sum(HW_G.values())
    L = 110.0 * S_OF[size]
    # heights in the sim frame: spring + tensioner at mid-shank, idler + fairleads at the ankle, anchor at 3 mm, line ~ankle
    parts = [(HW_G["spring (ESTIMATE: music wire d 1.4, D 7, 37 coils)"] + printed["tensioner"] + printed["slider"] + HW_G["M3 screw and nut (ESTIMATE)"], m["ankle_h"] + L / 2),
             (printed["idler"] + HW_G["688ZZ (ESTIMATE, docs/mechanical/ANKLE_JOINT.md)"] + printed["fairlead"] + HW_G["line 0.4 m and crimp (ESTIMATE)"], m["ankle_h"]),
             (printed["anchor"], 3.0)]
    dz = sum(2 * g * (z - m["com_z"]) for g, z in parts) / (m["mass"] * 1000 + 2 * per_leg)
    # knee inertia added by these parts (spring group at L/2 below the knee, the rest at L), and the effect of moving the
    # 5 toe servos (5 x 20.6 g) from mid-shank (L/2, where the sim puts them) up to L/4 (not part of this design)
    dI_add = sum(g / 1000 * ((L / 2 if z > m["ankle_h"] + 1 else L) / 1000) ** 2 for g, z in parts)
    dI_servo = 5 * STS3032["mass_g"] / 1000 * ((L / 2) ** 2 - (L / 4) ** 2) / 1e6
    return dict(per_leg_g=per_leg, per_robot_g=2 * per_leg, printed_g=sum(printed.values()), dcom_z_mm=dz,
                dI_knee_add=dI_add, dI_knee_add_pct=100 * dI_add / m["I_knee"], dI_servo_move=dI_servo,
                dI_servo_move_pct=100 * dI_servo / m["I_knee"])


def mass_com_thigh(size):
    """Thigh-mount parts (sim/toe_thigh_mount.py), plus the toe-servo move that is not part of this design."""
    import toe_thigh_mount as TM
    m, mc = MODEL[size], TM.mass_com(size)
    L = 110.0 * S_OF[size]
    dI_servo = 5 * STS3032["mass_g"] / 1000 * ((L / 2) ** 2 - (L / 4) ** 2) / 1e6
    return dict(per_leg_g=mc["per_leg_g"], per_robot_g=mc["per_robot_g"], printed_g=0.0, dcom_z_mm=mc["dcom_z_mm"],
                dI_knee_add=mc["dI_knee_add"], dI_knee_add_pct=mc["dI_knee_add_pct"], dI_servo_move=dI_servo,
                dI_servo_move_pct=100 * dI_servo / m["I_knee"])


def spec():
    R, _ = load_results()
    out = {}
    for s in SIZES:
        b, c = sustained(R, s, "base"), sustained(R, s, chosen_variant(s))
        out[s] = dict(spring=spring(s), option_b=option_b(s), option_a=option_a(s), base=b, chosen=c, mass=mass_com_thigh(s),
                      need_nm=max(0.0, b["cont"] - BAR), ankle_cad=dict(zip(("pitch_axis_mm", "shank_left_mm"), ANKLE_CAD[s])))
    return out


def params():
    sp = spec()
    return {
        "_doc": "docs/mechanical/TOE_TENDON_REDESIGN.md section 6. Ankle plantar spring line (option c, forefoot insertion). Apply in "
                "sim/mujoco/harness.py as a passive force each physics step: T = ks_N_per_mm*1000*max(0, x0_mm/1000 - ra_m*(q_ankle_pitch - q0_ankle_pitch)); "
                "qfrc_applied[ankle_pitch dof] += T*ra_m (plantarflexion +); the firmware feed-forward on ankle pitch subtracts the same T*ra_m. "
                "q0 = the settled stance ankle angle (set once after settle). Toe insertion (toes: true) adds T*rm_m/5 to each toe joint and "
                "-rm_m*(mean toe - q0_toe) to the stretch. ks is per size (sizes.<size>.ks_N_per_mm; 2.5 at S, 3 elsewhere). Knee crossing (thigh mount, section 12): "
                "add rk_m*(q_knee - q0_knee) to the stretch and qfrc_applied[knee dof] -= T*rk_m, rk = the line's effective offset from the knee axis "
                "(0 nominal, +-0.002 m bound; + = in front of the axis). All values are ESTIMATES.",
        "insertion": INSERT, "toes": False, "ra_m": RA_MM / 1000, "ks_N_per_mm_cap": KS, "preload_moment_per_kg_Nm": MKG,
        "sizes": {s: {"rm_m": round(MODEL[s]["rm"] / 1000, 6), "ks_N_per_mm": rate_for(s), "M0_Nm": round(sp[s]["spring"]["M0_nm"], 4),
                      "T0_N": round(sp[s]["spring"]["T0_n"], 3), "x0_mm": round(sp[s]["spring"]["x0_mm"], 3),
                      "q0_ankle_pitch_deg_sim": MODEL[s]["stance_deg"]} for s in SIZES},
        "thigh_mount": __import__("toe_thigh_mount").params_block(),
        "option_a_for_reference": {"k": 3.0, "ra_m": {s: round(3.0 * MODEL[s]["rm"] / 1000, 6) for s in SIZES},
                                   "toe_compensation": "spool command + k x ankle-pitch REFERENCE (measured gave 9-14 mm/s sway)"},
    }


def f2(x):
    return "-" if x is None else f"{x:.2f}"


COMPARE = [("base", "today (Bowden toes react on the foot)"), ("A_k3", "(a) toe loops cross the ankle, k = 3"),
           ("A_k3_alloc0.5", "(a) + offload allocator (half the ankle demand to the toes)"),
           ("C_toe_ra12_M040_ks3", "(c) spring line, toe insertion (whiffletree)"), (CHOSEN, "(c) spring line, forefoot insertion: CHOSEN")]


def compare_table():
    R, _ = load_results()
    w = ["| Size | Variant | Stand pitch RMS (high) | One-leg hold pitch RMS | Weight-shift pitch RMS | Stand sway mm/s | Toe servo RMS, worst sustained case (N·m) | Falls |",
         "| :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |"]
    for s in ("S", "M", "HD"):
        for v, label in COMPARE:
            v = chosen_variant(s) if v == CHOSEN else v
            st, ol, ws = R[(s, v, "stand")], R[(s, v, "oneleg")], R[(s, v, "wshift")]
            toe = max(st["toe_servo_rms_nm"], ol["toe_servo_rms_nm"], ws["toe_servo_rms_nm"])
            fell = any(x["fell"] for x in (st, ol, ws))
            w.append(f"| {s} | {label} | {st['pitch_rms']:.2f} | {ol['hold_pitch_rms']:.2f} | {ws['pitch_rms']:.2f} | {st['sway_mm_s']:.2f} | {toe:.3f} | {'yes' if fell else 'none'} |")
    return "\n".join(w)


def doc_tables():
    sp = spec()
    w = [compare_table(), ""]
    w.append("| Size | Before: stand (mid / high) | Before: one-leg hold | Before: weight shift | **Before: continuous** | After: stand (mid / high) | After: one-leg hold | After: weight shift | **After: continuous** | vs 1.05 N·m bar |")
    w.append("| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
    for s in SIZES:
        b, c = sp[s]["base"], sp[s]["chosen"]
        w.append(f"| {s} | {f2(b['stand_mid'])} / {f2(b['stand'])} | {f2(b['oneleg_hold'])} | {f2(b['wshift'])} | **{f2(b['cont'])}** | "
                 f"{f2(c['stand_mid'])} / {f2(c['stand'])} | {f2(c['oneleg_hold'])} | {f2(c['wshift'])} | **{f2(c['cont'])}** | "
                 f"{'meets' if c['cont'] <= BAR else 'MISSES'} ({c['cont'] / BAR * 100:.0f} %) |")
    w.append("")
    w.append("| Size | Falls (after) | Sway high / mid, mm/s (before → after; bar 4.54) | Push survived fwd / back / side, N·s (before → after) | Push pitch peak, N·m (before → after; stall 4.90) | Weight-shift roll RMS (unchanged item) | Swing-ankle pitch, hold RMS / peak, N·m (before → after) |")
    w.append("| :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
    for s in SIZES:
        b, c = sp[s]["base"], sp[s]["chosen"]
        w.append(f"| {s} | {'yes' if c['fell'] else 'none'} | {f2(b['sway'])} / {f2(b['sway_mid'])} → {f2(c['sway'])} / {f2(c['sway_mid'])} | "
                 f"{' / '.join(f2(x) for x in b['push'])} → {' / '.join(f2(x) for x in c['push'])} | {f2(b['push_peak'])} → {f2(c['push_peak'])} | "
                 f"{f2(b['roll_wshift'])} → {f2(c['roll_wshift'])} | {f2(b['swing_hold'])} / {f2(b['swing_peak'])} → {f2(c['swing_hold'])} / {f2(c['swing_peak'])} |")
    w.append("")
    w.append("| Size | Robot kg (high) | M0 = 0.040 × kg (N·m) | T0 at stance (N) | Rate (N/mm) / x0 at that rate (mm) | T at 20° dorsi stop (N) / moment (N·m) | T at 50° plantar stop (N) | Line slack above (° plantar) | Stroke over 70° (mm) | Passive stiffness (N·m/rad) | Line safety factor (489 N) |")
    w.append("| :--- | ---: | ---: | ---: | ---: | :--- | ---: | ---: | ---: | ---: | ---: |")
    for s in SIZES:
        p = sp[s]["spring"]
        w.append(f"| {s} | {MODEL[s]['mass']:.2f} | {p['M0_nm']:.3f} | {p['T0_n']:.2f} | {rate_for(s):.1f} / {p['x0_mm']:.2f} | {p['T_dorsi_stop_n']:.2f} / {p['M_dorsi_stop_nm']:.3f} | "
                 f"{p['T_plantar_stop_n']:.2f} | {p['slack_above_deg']:.1f} | {p['stroke_mm']:.2f} | {p['stiffness_nm_rad']:.3f} | {p['line_sf']:.1f} |")
    w.append("")
    w.append("| Size | Toe servo RMS, N·m (before → after; rated 0.147, 0.67 × = 0.098) | Toe servo peak, N·m (before → after; stall 0.441) | Added per leg (g) | Added per robot (g) | CoM height change (mm) | Knee swing inertia added (%) | If the 5 toe servos moved from L/2 to L/4 below the knee: knee inertia (%) |")
    w.append("| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: |")
    for s in SIZES:
        b, c, m = sp[s]["base"], sp[s]["chosen"], sp[s]["mass"]
        w.append(f"| {s} | {b['toe_rms']:.3f} → {c['toe_rms']:.3f} | {b['toe_peak']:.3f} → {c['toe_peak']:.3f} | {m['per_leg_g']:.1f} | {m['per_robot_g']:.1f} | "
                 f"{m['dcom_z_mm']:+.2f} | +{m['dI_knee_add_pct']:.2f} | −{m['dI_servo_move_pct']:.1f} |")
    w.append("")
    w.append("| Size | Offload needed for the bar (before cont − 1.05, N·m) | (b) one STS3032 at 0.67 × rated: tension (N) / ankle moment (N·m) | (b) passes? | (a) k = 3: r_a (mm) | (a) servo turn per ankle turn | (a) spool travel (° of 360) | (a) ankle speed the spool tracks at no load (rad/s) |")
    w.append("| :--- | ---: | :--- | :--- | ---: | ---: | ---: | ---: |")
    for s in SIZES:
        a, bb = sp[s]["option_a"], sp[s]["option_b"]
        need = sp[s]["need_nm"]
        w.append(f"| {s} | {need:.2f} | {bb['tension_n']:.1f} / {bb['ankle_nm']:.3f} | {'yes' if bb['ankle_nm'] >= need else 'no'} | {a['ra_mm']:.2f} | {a['servo_rad_per_ankle_rad']:.2f} | "
                 f"{a['spool_travel_deg']:.0f} | {a['ankle_track_noload_rad_s']:.2f} |")
    return "\n".join(w)


def write_doc():
    import toe_thigh_mount as TM
    txt = open(DOC).read()
    for a, b, body in (("<!-- generated: toe_tendon_study.py -->", "<!-- end generated -->", doc_tables()),
                       ("<!-- generated: toe_thigh_mount.py -->", "<!-- end generated thigh -->", TM.tables())):
        i, j = txt.index(a), txt.index(b)
        txt = txt[:i + len(a)] + "\n" + body + "\n" + txt[j:]
    open(DOC, "w").write(txt)


def dump_params():
    with open(PARAMS, "w") as f:
        json.dump(params(), f, indent=1)
        f.write("\n")


# ------------------------------------------------------------------ MuJoCo runner (needs mujoco and a repo checkout)
def _runner(repo, models):
    import numpy as np
    sys.path.insert(0, os.path.join(repo, "sim", "mujoco"))
    import harness
    import ankle_study as AS
    import gait as G
    Base = harness.Robot
    cap = {}
    orig = G.execute

    def ex(robot, *a, **k):
        log, fell = orig(robot, *a, **k)
        cap["log"], cap["robot"] = log, robot
        return log, fell
    G.execute = ex

    def cls(var):
        class TRobot(Base):
            def __init__(self, *a, **kw):
                super().__init__(*a, **kw)
                self.var = var
                self.side_toes = {s: np.array([self.idx[f"{s}_toe{k}"] for k in range(1, 6)]) for s in "LR"}
                self.ap = {s: self.idx[f"{s}_ankle_pitch"] for s in "LR"}
                self.kn = {s: self.idx[f"{s}_knee"] for s in "LR"}
                if var["mode"] in ("A", "C"):
                    self.toe_c = 0.0          # no sheath bend across the ankle any more
                self.k_a = var.get("k", 0.0) if var["mode"] == "A" else 0.0
                self.spring, self.spring_m = None, {}
                if var["mode"] == "C" and "x0_mm" not in var:
                    var["T0_N"] = var["Mkg"] * float(self.m.body_subtreemass[1]) / (var["ra_mm"] / 1000)
                    var["x0_mm"] = var["T0_N"] / var["ks"]

            def toe_compensation(self, q_meas):
                out = super().toe_compensation(q_meas)
                if self.k_a and self.var.get("comp", "meas") == "meas":
                    for s in "LR":
                        out[self.side_toes[s]] += self.k_a * q_meas[self.ap[s]]
                return out

            def servo_tau(self, q_ref, qd_ref=None):
                if not self.k_a:
                    return super().servo_tau(q_ref, qd_ref)
                d = self.d
                q0, qd0 = d.qpos[self.qadr].copy(), d.qvel[self.vadr].copy()
                qs, qds = q0.copy(), qd0.copy()
                for s in "LR":
                    qs[self.side_toes[s]] += self.k_a * q0[self.ap[s]]
                    qds[self.side_toes[s]] += self.k_a * qd0[self.ap[s]]
                qd_ref = np.zeros_like(q0) if qd_ref is None else qd_ref
                e = q_ref - qs
                if self.backlash.any():
                    hb = 0.5 * self.backlash
                    e = e - np.clip(e, -hb, hb)
                tau = self.kp * e + self.kv * qd_ref + self.tau_ff
                for s in "LR":
                    tau[self.side_toes[s]] -= self.kv[self.side_toes[s]] * self.k_a * qd0[self.ap[s]]
                lim = np.where(tau * qds > 0, self.stall * np.clip(1 - np.abs(qds) / self.w0, 0, 1), self.stall)
                out = np.clip(tau, -lim, lim)
                sat = np.abs(out) >= 0.99 * self.stall
                self.sat_run = np.where(sat, self.sat_run + self.m.opt.timestep, 0)
                self.sat_time = np.maximum(self.sat_time, self.sat_run)
                return out

            def step(self, q_ref, qd_ref=None, tau_ff=None):
                v, d = self.var, self.d
                if tau_ff is not None:
                    tau_ff = np.array(tau_ff, float)
                    if v.get("alloc") and self.k_a:
                        td = self.meta["toe_drive"]
                        cap_j = v.get("toe_cont_frac", 0.667) * 1.5 * KGCM * td["channel_mm"] / td["spool_r_mm"] * td["efficiency"]
                        for s in "LR":
                            it = self.side_toes[s]
                            bal_toe = tau_ff[it].copy()
                            D = tau_ff[self.ap[s]]
                            if bal_toe.sum() <= 0:
                                tau_ff[it] = np.minimum(bal_toe, 0)
                                tau_ff[self.ap[s]] = D - self.k_a * tau_ff[it].sum()
                                continue
                            tt = float(np.clip(v["alloc"] * max(D, 0.0) / (5 * self.k_a), v.get("toe_min_frac", 0.0) * cap_j, cap_j))
                            tau_ff[it] = tt
                            tau_ff[self.ap[s]] = D - self.k_a * 5 * tt
                    elif v.get("ff_aware", True):
                        for s in "LR":
                            if self.k_a:
                                tau_ff[self.ap[s]] -= self.k_a * tau_ff[self.side_toes[s]].sum()
                            if self.spring is not None:
                                tau_ff[self.ap[s]] -= self.spring_m.get(s, 0.0)
                qfa = np.zeros(self.m.nv)
                q = d.qpos[self.qadr]
                if v["mode"] == "C":
                    ra, rm = v["ra_mm"] / 1000, v["rm_mm"] / 1000
                    rk = v.get("rk_mm", 0.0) / 1000       # knee crossing: effective offset of the line from the knee axis (+ = in front)
                    if self.spring is None:
                        self.spring = {s: (q[self.ap[s]], q[self.side_toes[s]].mean(), q[self.kn[s]]) for s in "LR"}
                    for s in "LR":
                        a0, t0, k0 = self.spring[s]
                        ti = v.get("toe_ins", True)
                        x = (v["x0_mm"] / 1000 - ra * (q[self.ap[s]] - a0) - (rm * (q[self.side_toes[s]].mean() - t0) if ti else 0.0)
                             + rk * (q[self.kn[s]] - k0))
                        T = max(0.0, v["ks"] * 1000 * x)
                        qfa[self.vadr[self.ap[s]]] += T * ra
                        qfa[self.vadr[self.kn[s]]] -= T * rk   # a line in front of the axis extends the knee (flexion is +)
                        if ti:
                            qfa[self.vadr[self.side_toes[s]]] += T * rm / 5
                        self.spring_m[s] = T * ra
                d.qfrc_applied[:] = qfa
                if self.k_a:
                    if tau_ff is not None:
                        self.tau_ff = tau_ff
                    q_ref = np.clip(q_ref, self.lo, self.hi)
                    self.q_ref_last = q_ref
                    if v.get("comp", "meas") == "ref":
                        q_ref = q_ref.copy()
                        for s in "LR":
                            q_ref[self.side_toes[s]] += self.k_a * q_ref[self.ap[s]]
                    if v.get("toe_kp", 1.0) != 1.0 and not getattr(self, "_kpdone", False):
                        self.kp[self.toe_ix] *= v["toe_kp"]
                        self._kpdone = True
                    d.ctrl[:] = self.servo_tau(q_ref, qd_ref)
                    for s in "LR":
                        d.qfrc_applied[self.vadr[self.ap[s]]] += self.k_a * d.ctrl[self.side_toes[s]].sum()
                    harness.mujoco.mj_step(self.m, d)
                    np.maximum(self.qd_peak, np.abs(d.qvel[self.vadr]), out=self.qd_peak)
                    return
                super().step(q_ref, qd_ref, tau_ff)
        return TRobot

    def stats(o):
        log, r = cap["log"], cap["robot"]
        tau = np.asarray(log["tau"])
        t = np.asarray(log["t"]) - log["t"][0]
        sel = t >= 1.0
        td = r.meta["toe_drive"]
        conv = td["spool_r_mm"] / (td["channel_mm"] * td["efficiency"])
        sides = "L" if o["scen"] == "oneleg" else "LR"
        it = [r.idx[f"{s}_toe{k}"] for s in sides for k in range(1, 6)]
        tt = tau[sel][:, it] * conv
        o["toe_servo_rms_nm"] = float(np.sqrt((tt ** 2).mean(0)).max())
        o["toe_servo_peak_nm"] = float(np.abs(tt).max())
        ik = [r.idx[f"{s}_knee"] for s in sides]
        o["knee_rms_nm"] = float(np.sqrt((tau[sel][:, ik] ** 2).mean(0)).max())
        o["knee_peak_nm"] = float(np.abs(tau[sel][:, ik]).max())
        if o["scen"] == "oneleg":
            ir = r.idx["R_ankle_pitch"]
            hs = (t >= 5.0) & (t < 14.0)
            o["swing_hold_pitch_rms"] = float(np.sqrt((tau[hs][:, ir] ** 2).mean()))
            itr = [r.idx[f"R_toe{k}"] for k in range(1, 6)]
            o["swing_toe_servo_rms_nm"] = float(np.sqrt(((tau[hs][:, itr] * conv) ** 2).mean(0)).max())
        o["stance_ankle_deg"] = r.meta.get("stance", {}).get("ankle_pitch_deg")
        return o

    def run_case(size, scen, kw, var):
        harness.Robot = cls(var)
        AS.HERE = models
        case = kw.pop("case", "high")
        return stats(AS.run(size, case, "stock", scen, kw))

    def one(size, case_name, var):
        if case_name.startswith("push"):
            lo, hi, best = 0.0, 400.0, None
            for _ in range(7):
                mid = 0.5 * (lo + hi)
                o = run_case(size, "push", dict(dir=case_name.split("_")[1], F=mid), dict(var))
                if o["fell"]:
                    hi = mid
                else:
                    lo, best = mid, o
            o = best or dict(fell=True, scen="push")
            o["max_impulse_ns"] = lo * 0.1
            return o
        if case_name == "stand_mid":
            return run_case(size, "stand", {"case": "mid"}, var)
        return run_case(size, case_name, dict(AS.ONELEG) if case_name == "oneleg" else {}, var)
    return one


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["spec", "write", "run", "one"])
    ap.add_argument("--models")
    ap.add_argument("--repo", default=ROOT)
    ap.add_argument("--jobs", help="file of lines 'SIZE CASE {json variant}'")
    ap.add_argument("--out", default="toe_tendon_runs.jsonl")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("args", nargs="*")
    a = ap.parse_args()
    if a.cmd == "spec":
        print(json.dumps(spec(), indent=1, default=float))
    elif a.cmd == "write":
        dump_params()
        write_doc()
    elif a.cmd == "one":          # one SIZE CASE VARIANT_JSON (subprocess worker)
        one = _runner(a.repo, a.models)
        o = one(a.args[0], a.args[1], json.loads(a.args[2]))
        o["var"], o["case_name"], o["size"] = json.loads(a.args[2]), a.args[1], a.args[0]
        print(json.dumps({k: v for k, v in o.items() if not isinstance(v, list) or k == "kw"}, default=str))
    else:
        import subprocess
        from concurrent.futures import ThreadPoolExecutor
        jobs = [ln.split(" ", 2) for ln in open(a.jobs).read().splitlines() if ln.strip()]

        def go(j):
            p = subprocess.run([sys.executable, __file__, "one", "--models", a.models, "--repo", a.repo] + j, capture_output=True, text=True)
            return p.stdout.strip() if p.returncode == 0 else "ERR " + " ".join(j) + " " + p.stderr[-300:]
        with ThreadPoolExecutor(a.workers) as ex, open(a.out, "a") as f:
            for r in ex.map(go, jobs):
                f.write(r + "\n")
                f.flush()


if __name__ == "__main__":
    main()
