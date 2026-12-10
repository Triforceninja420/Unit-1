"""Unit-1 whole-body audit, Part 1 (upper body): shoulder, elbow, forearm, wrist, hand grip, pinch, finger ROM, arm
strength and reach, neck and look radius, at all six sizes, against an average adult scaled to each size
(sim/audit/human_ref.py). Analytic plus MuJoCo statics on the model built by sim/mujoco/build_model.py (no controller is
run; the sim has no fingers, so the hand is analytic). Every robot number is an ESTIMATE from repo data; nothing is
measured on hardware.

    python3 sim/audit/upper_body.py            # needs MuJoCo + built unit1_<size>.xml; writes sim/audit/upper_body_results.json
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.join(HERE, "..", "mujoco")
sys.path.insert(0, SIM)
sys.path.insert(0, HERE)
import human_ref as HR  # noqa: E402

SIZES = ("S", "HD-S", "M", "HD-M", "L", "HD")
G = 9.81
KGCM = 0.0980665

# ---- hand (cad/finger_joint.scad, cad/palm.scad, docs/mechanical/HANDS.md, docs/overview/SCALE.md, docs/sim/SIM_RESULTS.md section 5) ----------
STS3032_STALL_NM = 4.5 * KGCM          # Feetech STS3032 spec, 6 V
STS3032_RATED_NM = 1.5 * KGCM          # docs/overview/SCALE.md continuous rating = the firmware closing cap (333 / 1000, HANDS.md s6)
SPOOL_R_M = 0.005                      # docs/overview/SCALE.md 5 mm spool (stepped spools not drawn: ESTIMATE)
SHEATH_ETA = (0.49, 0.70)              # docs/overview/SCALE.md exp(-mu x 7.2 rad), mu 0.1 .. 0.05 (assumed, unsourced)
# flexor moment arms at s = 1 (m): flexor line change over the ROM / ROM, docs/mechanical/HANDS.md s3 from SIM_RESULTS s5
R_MCP, R_PIP, R_DIP = 6.17e-3 / math.radians(90), 6.56e-3 / math.radians(100), 5.12e-3 / math.radians(90)
L_SEG = (0.024, 0.015, 0.012)          # finger proximal / middle / distal at s = 1 (cad/finger_joint.scad finger_len)
FINGER_ROM = dict(finger_mcp=90, finger_pip=100, finger_dip=90, thumb_mcp=50, thumb_ip=80, thumb_cmc_flex=15, thumb_cmc_abd=0)
FINGER_SPEED_DEG_S = (424, 511)        # docs/mechanical/HANDS.md s8 item 4 (50 % servo speed register)
HUMAN_FINGER_SPEED_DEG_S = (1110, 1394)  # Li et al. 2023 Table 3 (bom/human_reference_values.py)
# Camera: Arducam IMX219 B0191 stand-in, 62.2 deg diagonal FOV (SparkFun page, bom/build_bom.py); 4:3 sensor (3280 x 2464)
CAM_DIAG_DEG = 62.2
# Camera spec (Craig 2026-12-10 5:42 AM PT, audit pick 6): at least 120 deg horizontal FOV. The vertical FOV depends on the part;
# the audit takes the lower of the two common readouts, 16:9 rectilinear at 120 deg horizontal (derived, ESTIMATE): 88.5 deg.
CAM_SPEC_H_DEG = 120.0
CAM_SPEC_V_DEG = 2 * math.degrees(math.atan(math.tan(math.radians(CAM_SPEC_H_DEG / 2)) * 9 / 16))


def cam_hv(diag=CAM_DIAG_DEG, aspect=(4, 3)):
    """Horizontal / vertical FOV from the diagonal for a rectilinear lens and a 4:3 full-sensor readout (derived)."""
    t = math.tan(math.radians(diag) / 2)
    a, b = aspect
    c = math.hypot(a, b)
    return 2 * math.degrees(math.atan(t * a / c)), 2 * math.degrees(math.atan(t * b / c))


def hand(eta):
    """Per-hand forces (N) at the firmware cap and at stall, for one sheath efficiency. Same hand at every size: the
    moment arms and the segment lengths both scale with s, so forces do not change with size."""
    out = {}
    for tag, tq in (("cap", STS3032_RATED_NM), ("stall", STS3032_STALL_NM)):
        T = tq / SPOOL_R_M * eta                                   # tendon tension at the finger
        tip_lo = T * R_MCP / sum(L_SEG)                            # straight finger, MCP-limited fingertip force
        tip_hi = T * R_DIP / L_SEG[2]                              # DIP-limited fingertip force (finger curled)
        seg_hi = T * (R_MCP / (L_SEG[0] / 2) + R_PIP / (L_SEG[1] / 2) + R_DIP / (L_SEG[2] / 2))   # each joint on its own segment
        hook = T * min(R_PIP / L_SEG[1], R_DIP / (L_SEG[2] / 2))   # load in the hooked middle/distal phalanx
        out[tag] = dict(tendon_n=T, grip_lo_n=4 * tip_lo, grip_hi_n=4 * seg_hi, tip_pinch_lo_n=tip_lo, tip_pinch_hi_n=tip_hi,
                        hook_payload_kg=4 * hook / G)
    return out


def arm_statics(size):
    """MuJoCo statics: gravity torque of the arm's own mass at the shoulder (arm straight forward, 90 deg flexion), the
    elbow (upper arm down, forearm horizontal) and the wrist (forearm and palm horizontal); lever to the grip point (wrist +
    palm length along the forearm line); shoulder height above the floor, standing pose."""
    import mujoco
    import numpy as np
    from harness import Robot
    r = Robot(size)
    m, d = r.m, r.d
    r.reset_stand()
    mujoco.mj_forward(m, d)
    floor = min(d.geom_xpos[g][2] - m.geom_size[g][2] for g in r.foot_col)
    sh_h = float(d.xanchor[r.jid["R_shoulder_pitch"]][2] - floor)
    layout = json.load(open(os.path.join(SIM, "..", "..", "docs", "mechanical", "joint_stops", f"joint_stops_{size}.json")))["layout"]
    palm = layout["palm_len"] / 1000.0
    s = float(r.meta["s"])

    def pose(qset):
        r.reset_stand()
        for j, v in qset.items():
            d.qpos[r.qadr[r.idx[j]]] = math.radians(v)
        mujoco.mj_kinematics(m, d)
        mujoco.mj_comPos(m, d)

    def grav_torque(joint, root):
        jid = r.jid[joint]
        a, ax = d.xanchor[jid].copy(), d.xaxis[jid].copy()
        b0 = r.body(root)
        tau = 0.0
        for b in range(m.nbody):
            p, ok = b, False
            while p > 0:
                if p == b0:
                    ok = True
                    break
                p = m.body_parentid[p]
            if ok:
                f = np.array([0, 0, -m.body_mass[b] * G])
                tau += float(np.dot(np.cross(d.xipos[b] - a, f), ax))
        return abs(tau), a

    def grip_point():
        e, w = d.xanchor[r.jid["R_elbow"]], d.xanchor[r.jid["R_wrist_flex"]]
        u = (w - e) / np.linalg.norm(w - e)
        return w + u * palm

    out = dict(s=s, H_mm=r.meta["H_mm"], mass_kg=float(m.body_subtreemass[1]), shoulder_h_m=sh_h, palm_m=palm)
    sh, el, wr = r.jid["R_shoulder_pitch"], r.jid["R_elbow"], r.jid["R_wrist_flex"]
    out["upper_arm_m"] = float(np.linalg.norm(d.xanchor[el] - d.xanchor[sh]))
    out["forearm_m"] = float(np.linalg.norm(d.xanchor[wr] - d.xanchor[el]))
    # find the sign of shoulder flexion that puts the arm forward (+x)
    for sgn in (-1, 1):
        pose({"R_shoulder_pitch": 90 * sgn})
        if grip_point()[0] - d.xanchor[sh][0] > 0.05:
            break
    t_sh, a = grav_torque("R_shoulder_pitch", "R_upper_arm")
    gp = grip_point()
    out["shoulder"] = dict(self_nm=t_sh, lever_m=float(abs(gp[0] - a[0])), flex_sign=sgn)
    for sgn_e in (-1, 1):
        pose({"R_elbow": 90 * sgn_e})
        if abs(grip_point()[0] - d.xanchor[el][0]) > 0.05 and grip_point()[2] > d.xanchor[el][2] - 0.03:
            break
    t_el, a = grav_torque("R_elbow", "R_forearm")
    gp = grip_point()
    out["elbow"] = dict(self_nm=t_el, lever_m=float(abs(gp[0] - a[0])))
    t_wr, a = grav_torque("R_wrist_flex", "R_hand")
    out["wrist"] = dict(self_nm=t_wr, lever_m=float(abs(grip_point()[0] - a[0])))
    pose({"neck_tilt": 45})
    t_nk, _ = grav_torque("neck_tilt", "head")
    out["neck"] = dict(self_nm_at_45=t_nk)
    out["stall"] = {j: float(r.stall[r.idx[j]]) for j in ("R_shoulder_pitch", "R_elbow", "R_wrist_flex", "neck_tilt", "head_yaw")}
    out["range_deg"] = {n: (math.degrees(r.lo[i]), math.degrees(r.hi[i])) for i, n in enumerate(r.names)
                        if n.startswith("R_") or n in ("neck_tilt", "head_yaw")}
    return out


def soft_rows(size):
    """Soft limits from docs/mechanical/joint_stops/joint_stops_<size>.json (generated by sim/joint_stops.py), plus the knee and ankle model ranges."""
    js = json.load(open(os.path.join(SIM, "..", "..", "docs", "mechanical", "joint_stops", f"joint_stops_{size}.json")))
    return {(r_["joint"], r_["dir"]): dict(soft=r_["soft"], hard=r_["hard"], limiter=r_["limiter"]) for r_ in js["rows"]}


def score(size, st):
    import servos as SV
    k = st["H_mm"] / HR.H_HUMAN_MM
    mr = st["mass_kg"] / HR.M_HUMAN_KG
    rows = []
    soft = soft_rows(size)

    def add(area, movement, robot, human, unit, verdict, limiter, ratio=None):
        if ratio is None and isinstance(robot, (int, float)) and isinstance(human, (int, float)) and human:
            ratio = robot / human
        rows.append(dict(area=area, movement=movement, robot=robot, human=human, unit=unit, ratio=ratio, verdict=verdict,
                         limiter=limiter))
    # 1. ROM, upper body
    for (j, dr), hv in HR.AAOS_ROM.items():
        if j not in ("shoulder_pitch", "shoulder_roll", "shoulder_yaw", "elbow", "forearm_roll", "wrist_flex", "wrist_dev",
                     "neck_tilt", "head_yaw"):
            continue
        sr = soft.get((j, dr))
        if sr is None:
            continue
        v = sr["soft"]
        ok = v >= hv - 0.5
        add("ROM", f"{j.replace('_', ' ')} {dr}", v, hv, "deg", "PASS" if ok else "FAIL",
            "meets AAOS" if ok else sr["limiter"])
    add("ROM", "neck side bend", 0, 45, "deg", "MISSING DOF", "no joint (parked later phase)")
    # 2. look radius
    ch, cv = cam_hv()
    yaw = soft[("head_yaw", "left")]["soft"] + soft[("head_yaw", "right")]["soft"]
    tilt = soft[("neck_tilt", "flexion")]["soft"] + soft[("neck_tilt", "extension")]["soft"]
    hum_h = min(360.0, HR.VF_H_BINOC_DEG + 2 * HR.AAOS_ROM[("head_yaw", "left")])
    hum_v = min(360.0, HR.VF_V_DEG + 2 * HR.AAOS_ROM[("neck_tilt", "flexion")])
    add("Look", "camera FOV horizontal (eyes still)", ch, HR.VF_H_BINOC_DEG, "deg", "BELOW", "fixed 62.2 deg diag lens (stand-in camera)")
    add("Look", "camera FOV vertical", cv, HR.VF_V_DEG, "deg", "BELOW", "lens")
    add("Look", "field of regard horizontal (head yaw + FOV)", yaw + ch, hum_h, "deg",
        "FAIL" if yaw + ch < 0.9 * hum_h else "PASS", f"head yaw +-{yaw / 2:.0f} (hard stop 65) + {ch:.1f} lens; eyes do not carry the camera")
    add("Look", "field of regard vertical (neck tilt + FOV)", tilt + cv, hum_v, "deg",
        "FAIL" if tilt + cv < 0.9 * hum_v else "PASS", f"neck tilt +-{tilt / 2:.0f} + {cv:.1f} lens")
    sh, sv = CAM_SPEC_H_DEG, CAM_SPEC_V_DEG
    add("Look", "field of regard horizontal, spec camera >= 120 deg (Craig 5:42 AM PT)", yaw + sh, hum_h, "deg",
        "FAIL" if yaw + sh < 0.9 * hum_h else "PASS", f"head yaw +-{yaw / 2:.0f} + {sh:.0f} lens (spec minimum)")
    add("Look", "field of regard vertical, spec camera (16:9 at 120 deg H)", tilt + sv, hum_v, "deg",
        "FAIL" if tilt + sv < 0.9 * hum_v else "PASS", f"neck tilt +-{tilt / 2:.0f} + {sv:.1f} lens (derived, ESTIMATE)")
    # 3. hand
    lo, hi = hand(SHEATH_ETA[0]), hand(SHEATH_ETA[1])
    gbar = HR.mean(HR.GRIP_N) * mr
    pbar = HR.mean(HR.TIP_PINCH_N) * mr
    kbar = HR.mean(HR.KEY_PINCH_N) * mr
    g_lo, g_hi = lo["cap"]["grip_lo_n"], hi["cap"]["grip_hi_n"]
    add("Hand", "power grip per hand (firmware cap)", f"{g_lo:.1f}-{g_hi:.1f}", gbar, "N",
        "KNOWN LIMIT" if g_hi < gbar else ("UNDETERMINED" if g_lo < gbar else "PASS"),
        "STS3032 1.5 kg.cm cap, 5 mm spool, sheath eta 0.49-0.70; wrap geometry not simulated", ratio=g_hi / gbar)
    add("Hand", "power grip per hand (servo stall)", f"{lo['stall']['grip_lo_n']:.1f}-{hi['stall']['grip_hi_n']:.1f}", gbar, "N",
        "info", "hardware ceiling, not a firmware setting", ratio=hi["stall"]["grip_hi_n"] / gbar)
    add("Hand", "tip pinch (firmware cap)", f"{lo['cap']['tip_pinch_lo_n']:.2f}-{hi['cap']['tip_pinch_hi_n']:.2f}", pbar, "N",
        "KNOWN LIMIT" if hi["cap"]["tip_pinch_hi_n"] < pbar else "UNDETERMINED",
        "thumb opposition is a design only (not simulated, B26)", ratio=hi["cap"]["tip_pinch_hi_n"] / pbar)
    add("Hand", "key (lateral) pinch", 0, kbar, "N", "FAIL", "not implemented: no thumb adduction (cad/palm.scad)")
    hk_lo, hk_hi = lo["cap"]["hook_payload_kg"], hi["cap"]["hook_payload_kg"]
    add("Hand", "hook-grip payload, arm hanging (firmware cap)", f"{hk_lo:.2f}-{hk_hi:.2f}", None, "kg", "info",
        "PIP / DIP tendon torque; human hook payload TBD (no source)")
    for j, hv in (("finger_mcp", 90), ("finger_pip", 100), ("finger_dip", 90), ("thumb_mcp", 50), ("thumb_ip", 80)):
        add("Hand", f"{j.replace('_', ' ')} flexion", FINGER_ROM[j], hv, "deg", "PASS", "cad/finger_joint.scad (design = AAOS)")
    add("Hand", "thumb CMC abduction / opposition", 0, 70, "deg", "FAIL", "one CMC flexion axis 0-15; opposition axis designed, not in CAD sim")
    add("Hand", "finger spread (MCP abduction)", 0, None, "deg", "MISSING DOF", "every finger joint flexes only")
    add("Hand", "finger peak flexion speed", f"{FINGER_SPEED_DEG_S[0]}-{FINGER_SPEED_DEG_S[1]}",
        f"{HUMAN_FINGER_SPEED_DEG_S[0]}-{HUMAN_FINGER_SPEED_DEG_S[1]}", "deg/s", "KNOWN LIMIT",
        "50 % STS3032 speed register (HANDS.md); 849-1023 at full no-load", ratio=FINGER_SPEED_DEG_S[1] / HUMAN_FINGER_SPEED_DEG_S[0])
    # 4. arm strength and reach
    sts = st["stall"]
    cont = {"R_shoulder_pitch": SV.SERVOS["MX-64AT"]["cont_nm"], "R_elbow": SV.SERVOS["STS3215"]["cont_nm"],
            "R_wrist_flex": SV.SERVOS["STS3032"]["cont_nm"], "neck_tilt": SV.SERVOS["STS3215"]["cont_nm"]}
    for key, jn, area in (("elbow", "R_elbow", "elbow flexion, forearm horizontal"),
                          ("shoulder", "R_shoulder_pitch", "shoulder flexion, arm straight forward"),
                          ("wrist", "R_wrist_flex", "wrist flexion, palm horizontal")):
        a = st[key]
        frac = a["self_nm"] / sts[jn]
        pay_stall = max(0.0, (sts[jn] - a["self_nm"]) / (a["lever_m"] * G))
        pay_cont = max(0.0, (cont[jn] - a["self_nm"]) / (a["lever_m"] * G))
        add("Arm", f"{area}: own-arm load", frac, None, "x stall", "info",
            f"{a['self_nm']:.3f} N.m of {sts[jn]:.2f} stall / {cont[jn]:.2f} continuous")
        add("Arm", f"{area}: payload at the grip (stall / continuous)", f"{pay_stall:.2f} / {pay_cont:.2f}", None, "kg",
            "info", f"lever {a['lever_m'] * 1000:.0f} mm")
        st[key].update(payload_stall_kg=pay_stall, payload_cont_kg=pay_cont, frac_stall_self=frac)
    ebar = HR.mean(HR.ELBOW_FLEX_NM) * mr * k
    add("Arm", "elbow flexion torque", sts["R_elbow"], ebar, "N.m", "PASS" if sts["R_elbow"] >= ebar else "FAIL",
        "STS3215 16.5 kg.cm stall at 6 V (spec PDF)")
    sbar = HR.SHOULDER_FLEX_NM_WOMEN * mr * k
    add("Arm", "shoulder flexion torque (vs women 20-26 y)", sts["R_shoulder_pitch"], sbar, "N.m",
        "PASS" if sts["R_shoulder_pitch"] >= sbar else "FAIL", "MX-64AT 5.72 N.m at 11.5 V; men's value TBD")
    reach = st["upper_arm_m"] + st["forearm_m"] + st["palm_m"]
    hreach = (HR.SEG["upper_arm"] + HR.SEG["forearm"] + 0.5 * HR.SEG["hand"]) * st["H_mm"] / 1000.0
    add("Arm", "arm-only forward reach (shoulder to grip)", reach, hreach, "m", "PASS" if reach >= 0.95 * hreach else "FAIL",
        "upper arm + forearm + palm")
    over = st["shoulder_h_m"] + reach
    hover = (HR.SEG["shoulder_h"] + HR.SEG["upper_arm"] + HR.SEG["forearm"] + 0.5 * HR.SEG["hand"]) * st["H_mm"] / 1000.0
    add("Arm", "overhead grip height (arm vertical)", over, hover, "m", "PASS" if over >= 0.95 * hover else "FAIL",
        "shoulder height + arm; shoulder flexion 180 reaches vertical")
    add("Neck", "neck tilt: head load at 45 deg flexion", st["neck"]["self_nm_at_45"] / sts["neck_tilt"], None, "x stall", "info",
        f"{st['neck']['self_nm_at_45']:.3f} N.m of {sts['neck_tilt']:.2f} (STS3215)")
    return rows, dict(k=k, mass_ratio=mr, grip_bar_n=gbar, grip_bar_geometric_n=HR.mean(HR.GRIP_N) * k * k,
                      tip_pinch_bar_n=pbar, elbow_bar_nm=ebar, shoulder_bar_nm=sbar, cam_fov_hv_deg=(ch, cv),
                      hand_eta_lo=lo, hand_eta_hi=hi)


def main():
    out = dict(note="Part 1 upper body, analytic + MuJoCo statics; ESTIMATES (no hardware)", human_mass_kg=HR.M_HUMAN_KG,
               sources=dict(rom=HR.AAOS_URL, rom2=HR.AAOS_URL2, visual_field=HR.VF_URL, grip=HR.GRIP_URL, elbow=HR.ELBOW_URL,
                            shoulder=HR.SHOULDER_URL, mass=HR.M_HUMAN_URL, segments=HR.SEG_SRC), sizes={})
    for s in SIZES:
        st = arm_statics(s)
        rows, bars = score(s, st)
        out["sizes"][s] = dict(statics=st, bars=bars, rows=rows)
        print(s, "done", flush=True)
    json.dump(out, open(os.path.join(HERE, "upper_body_results.json"), "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
