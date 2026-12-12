"""Hip-yaw clearance between the two legs: what the swept-circle number means, and what a leg pair can really reach.

    python sim/hip_yaw_clearance.py            print the tables
    python sim/hip_yaw_clearance.py --doc      write docs/mechanical/HIP_YAW_CLEARANCE.md
    python sim/hip_yaw_clearance.py --firmware rewrite the per-leg hip-yaw table block of firmware/include/joint_limits.h

numpy only (no MuJoCo, no OpenSCAD). Geometry comes from sim/joint_stops.py layout() (the committed AK45-10 knee block plan boxes,
the femur bar, the hip spacing). All numbers are ESTIMATES from that layout, not a CAD fit check.

Part 1 (the defect this file closes). sim/joint_stops.py has always reported a "gap between full swept circles" for hip yaw: the
farthest point of the knee block's plan footprint about the yaw axis, as a circle, against the same circle of the other leg. At S it is
negative (-4.2 mm on main, -13.96 mm with the 78.50 mm knee block). That circle is not reachable: its farthest point is on the lateral
side of the block (polar angle about 22-24 deg off the lateral axis), so it only meets the midline after 156-158 deg of yaw, and the hard
stops are at 50 deg. The check that matches the hardware is the footprint rotated through the real yaw range, both legs at the worst yaw
(knee_gap_both_at_hard_stop_mm): 7.81 mm at S. This module recomputes both, per size, and the yaw each circle would need.

Part 2 (found while checking it). That planar check assumes the knee is directly below the yaw axis (hip flexion 0). Yaw is the outermost
hip axis (sim/mujoco/build_model.py: yaw, then roll, then pitch), so with the hip flexed the thigh and the knee block swing out forward and
toe-in yaw brings them toward the midline much sooner. Symmetric worst case (both legs at the same hip flexion, equal toe-in): the gap is
exactly spacing - 2 x (medial reach of the leg about the yaw axis), so it needs no pair search.

Part 3 (E113 resolved, Jade's delegated pick of 2026-12-11 9:59 PM PT: per-leg table, skin rule). firmware_table() turns Part 2 into the
firmware limit: for each leg, its own hip pitch picks a 2.5 deg band from -105 to +30 deg; the band's value is the smallest yaw limit
(skin rule, the other leg assumed at the same pitch, thigh + knee block and thigh + knee block + shank bar, whichever is smaller) found
at 0.25 deg steps across the whole band, capped at the 45 deg soft limit. A step table read this way is never above the computed limit
at any pitch in the band (test/mechanical/test_hip_yaw_clearance.py checks it at 0.25 deg steps).
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import joint_stops as js  # noqa: E402

SIZES = list(js.SIZES)
HARD_YAW = 50.0            # deg: soft 45 + the 5 deg hard-stop buffer (joint_stops.py BUFFER)
BARE_MIN = 0.5             # mm, bare-frame rule (DIMENSION_SHEET section 4a)
PITCHES = [0, -10, -20, -30, -45, -60, -75, -90, -100]   # hip pitch, deg, flexion negative (sim sign); soft range is -91 to -103 by size
EXT_PITCHES = [10, 20, 30]  # hip extension, deg (soft limit 30)
STEP = 0.25


def rz(a):
    a = math.radians(a)
    return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])


def ry(a):
    a = math.radians(a)
    return np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])


def box_corners(a0, a1, f, z0, z1):
    """Corners (x forward, y lateral, z up) of a box: lateral a0..a1 about the yaw axis, fore-aft +-f, z0..z1."""
    return np.array([(sx * f, a, z) for sx in (-1, 1) for a in (a0, a1) for z in (z0, z1)], float)


def leg_boxes(g, shank=False):
    """Left leg, hip at the origin, knee axis at z = -L. Thigh bar, then the AK45 knee block parts (plan boxes of ak45_knee()),
    and optionally the shank bar (ESTIMATE: same lateral plane as the femur bar; the tibia is not drawn)."""
    L, hw = g["L"], g["bone_w"] / 2
    boxes = [("thigh bar", box_corners(-hw, hw, g["bone_d"] / 2, -L, 0.0))]
    for k, (a0, a1, hz) in enumerate(g["knee"]["plan"]):
        boxes.append((f"knee block part {k}", box_corners(a0, a1, hz, -L - hz, -L + hz)))
    if shank:
        bw, bd = g["bar_w"] / 2, g["bar_d"] / 2
        boxes.append(("shank bar (ESTIMATE)", box_corners(-bw, bw, bd, -2 * L, -L)))
    return boxes


def medial_reach(boxes, yaw, pitch):
    """Largest distance any point of the left leg gets toward the midline (-y), measured from the yaw axis, mm."""
    R = rz(yaw) @ ry(pitch)
    return max(float(-(c @ R.T)[:, 1].min()) for _, c in boxes)


def sym_gap(g, boxes, yaw, pitch):
    """Gap between the two legs when both are at the same hip pitch and mirrored yaw (worst case), mm. Negative = overlap."""
    return 2 * g["hip_y"] - 2 * medial_reach(boxes, yaw, pitch)


def yaw_limit(g, boxes, pitch, need, toe_in=True):
    """Largest yaw magnitude (deg, 0..HARD_YAW) at which the symmetric gap stays >= need, scanning from 0. toe_in: internal rotation
    (sim sign negative); otherwise external rotation (positive)."""
    sgn = -1.0 if toe_in else 1.0
    if sym_gap(g, boxes, 0.0, pitch) < need:
        return 0.0
    y = 0.0
    while y + STEP <= HARD_YAW + 1e-9 and sym_gap(g, boxes, sgn * (y + STEP), pitch) >= need:
        y += STEP
    return y


def circle_report(g):
    """The full swept circle of the knee block plan footprint, and the yaw it would need to meet the midline."""
    sec = np.vstack([np.array([(x0, -hz), (x0, hz), (x1, -hz), (x1, hz)], float) for x0, x1, hz in g["knee"]["plan"]])
    rr = np.hypot(sec[:, 0], sec[:, 1])
    i = int(np.argmax(rr))
    rad = float(rr[i])
    polar = math.degrees(math.atan2(sec[i, 1], sec[i, 0]))   # off the lateral axis
    spacing = 2 * g["hip_y"]
    # the point reaches the medial axis (a < 0, b = 0) after rotating 180 - |polar| deg the short way
    need = 180.0 - abs(polar)
    sec_all = sec
    reach = max(float(np.max(-(sec_all @ np.array([[math.cos(math.radians(t)), math.sin(math.radians(t))],
                                                   [-math.sin(math.radians(t)), math.cos(math.radians(t))]]).T)[:, 0]))
                for t in np.arange(-HARD_YAW, HARD_YAW + 1e-9, STEP))
    return dict(radius=rad, circle_gap=spacing - 2 * rad, polar_deg=polar, yaw_to_meet_midline_deg=need,
                reach_in_range=reach, gap_in_range=spacing - 2 * reach)


def analyse(size):
    g = js.layout(size)
    skin = g["skin"]
    out = dict(size=size, spacing=2 * g["hip_y"], skin=skin, circle=circle_report(g))
    for tag, shank in (("thigh_knee", False), ("thigh_knee_shank", True)):
        boxes = leg_boxes(g, shank)
        rows = []
        for p in PITCHES:
            rows.append(dict(pitch=p, gap_at_zero=sym_gap(g, boxes, 0.0, p), gap_at_hard_toe_in=sym_gap(g, boxes, -HARD_YAW, p),
                             toe_in_bare=yaw_limit(g, boxes, p, BARE_MIN), toe_in_skin=yaw_limit(g, boxes, p, skin)))
        ext = []
        for p in EXT_PITCHES:
            ext.append(dict(pitch=p, gap_at_hard_ext=sym_gap(g, boxes, HARD_YAW, p), ext_bare=yaw_limit(g, boxes, p, BARE_MIN, False),
                            ext_skin=yaw_limit(g, boxes, p, skin, False)))
        out[tag] = dict(flex=rows, ext=ext)
    return out


# ---- Part 3: the firmware table (OPEN_FLAGS E113 option (a), skin rule; Jade's delegated pick, Craig delegated 2026-12-11 9:59 PM PT)
SOFT_YAW = 45.0            # deg, hip-yaw soft limit (JOINT_STOPS.md section 3.4)
FW_PITCH_MIN = -105.0      # deg, first band edge (deepest soft hip flexion is -103 at S)
FW_PITCH_MAX = 30.0        # deg, soft hip extension
FW_STEP = 2.5              # deg per band
FW_BANDS = int(round((FW_PITCH_MAX - FW_PITCH_MIN) / FW_STEP))   # 54
FW_SUB = 0.25              # deg, pitch sampling inside a band
FW_BEGIN = "// HIP_YAW_TABLE:BEGIN (generated by sim/hip_yaw_clearance.py --firmware; do not edit by hand)"
FW_END = "// HIP_YAW_TABLE:END"


_YAWS = np.arange(0.0, HARD_YAW + 1e-9, STEP)


def yaw_limit_fast(g, boxes, pitch, need, toe_in=True):
    """yaw_limit() for the same STEP grid, all yaws at once (numpy): the largest yaw magnitude whose every grid step from 0 keeps the
    symmetric gap >= need. Same rotation (rz(yaw) @ ry(pitch)); test_hip_yaw_clearance.py checks it against yaw_limit()."""
    c = np.vstack([cc for _, cc in boxes]) @ ry(pitch).T
    t = np.radians(-_YAWS if toe_in else _YAWS)
    y = np.outer(np.sin(t), c[:, 0]) + np.outer(np.cos(t), c[:, 1])
    gap = 2 * g["hip_y"] - 2 * (-y).max(axis=1)
    ok = gap >= need
    if not ok[0]:
        return 0.0
    bad = np.nonzero(~ok)[0]
    return float(_YAWS[-1] if bad.size == 0 else _YAWS[bad[0] - 1])


def computed_limit(g, box_sets, pitch, toe_in):
    """Skin-rule yaw limit at one hip pitch: the smaller of the drawn-parts and the with-shank leg (deg, 0..HARD_YAW)."""
    return min(yaw_limit_fast(g, b, pitch, g["skin"], toe_in) for b in box_sets)


def firmware_table(size):
    """{'toe_in': [...], 'toe_out': [...]}: FW_BANDS values each, deg, band k covers hip pitch FW_PITCH_MIN + k FW_STEP .. + FW_STEP.
    Toe-in = internal rotation (sim sign negative on the left leg), toe-out = external rotation."""
    g = js.layout(size)
    box_sets = [leg_boxes(g, False), leg_boxes(g, True)]
    n = int(round(FW_STEP / FW_SUB))
    out = {}
    for key, toe_in in (("toe_in", True), ("toe_out", False)):
        vals = []
        for k in range(FW_BANDS):
            a = FW_PITCH_MIN + k * FW_STEP
            vals.append(min(SOFT_YAW, min(computed_limit(g, box_sets, a + i * FW_SUB, toe_in) for i in range(n + 1))))
        out[key] = vals
    return out


def fw_lookup(vals, pitch):
    """What the firmware does: the band of the leg's own hip pitch (clamped to the table); a NaN pitch gets the smallest value."""
    if pitch != pitch:
        return min(vals)
    k = int(math.floor((pitch - FW_PITCH_MIN) / FW_STEP))
    return vals[max(0, min(FW_BANDS - 1, k))]


def fw_header_block(fw):
    """C++ text from FW_BEGIN to FW_END (fw: {size: firmware_table(size)})."""
    o = [FW_BEGIN,
         "// Per-leg hip-yaw limit by the leg's own hip pitch (OPEN_FLAGS E113 option (a), skin rule; Jade's delegated pick, Craig",
         "// delegated 2026-12-11 9:59 PM PT). Band k covers hip pitch HIP_YAW_PITCH_MIN_DEG + k * HIP_YAW_PITCH_STEP_DEG up to the next",
         "// band edge (deg, sim sign, flexion negative). Values: the largest toe-in / toe-out (deg, magnitude) that keeps one skin thickness",
         "// between the legs with the other leg at the same pitch, capped at the 45 deg soft limit. ESTIMATES from the sim/joint_stops.py",
         "// layout (thigh bar, AK45 knee block, shank bar ESTIMATE); pelvis and feet are not modelled (docs/mechanical/HIP_YAW_CLEARANCE.md).",
         f"constexpr float HIP_YAW_PITCH_MIN_DEG = {FW_PITCH_MIN:.1f}f;",
         f"constexpr float HIP_YAW_PITCH_STEP_DEG = {FW_STEP:.1f}f;",
         f"constexpr int HIP_YAW_BANDS = {FW_BANDS};"]
    for key, name in (("toe_in", "HIP_YAW_TOE_IN_DEG"), ("toe_out", "HIP_YAW_TOE_OUT_DEG")):
        o.append(f"static const float {name}[SIZE_COUNT][HIP_YAW_BANDS] = {{")
        for z in SIZES:
            o.append("    {" + ", ".join(f"{v:.2f}f" for v in fw[z][key]) + "},  // " + z)
        o.append("};")
    o.append(FW_END)
    return "\n".join(o)


def fw_doc_table(fw):
    o = ["\n### Firmware table: per-leg hip-yaw limit by the leg's own hip pitch (E113 option (a), skin rule; `firmware/include/joint_limits.h`)\n",
         "Each cell: toe-in / toe-out limit (deg, magnitude) for that hip-pitch band, the smallest skin-rule limit found at 0.25 deg steps "
         "across the band (thigh + knee block, or with the shank bar, whichever is smaller), capped at the 45 deg soft limit. The other leg "
         "is assumed at the same pitch (the worst case).\n",
         "| Hip pitch band (deg) | " + " | ".join(SIZES) + " |",
         "| :--- | " + " | ".join("---:" for _ in SIZES) + " |"]
    for k in range(FW_BANDS):
        a = FW_PITCH_MIN + k * FW_STEP
        o.append(f"| {a:.1f} to {a + FW_STEP:.1f} | " + " | ".join(f"{fmt(fw[z]['toe_in'][k], 2)} / {fmt(fw[z]['toe_out'][k], 2)}" for z in SIZES) + " |")
    return "\n".join(o)


def fmt(x, n=1):
    return f"{x:.{n}f}"


def tables(res, fw=None):
    o = []
    o.append("### Full swept circle versus the reachable yaw range (planar, hip flexion 0)\n")
    o.append("| Size | Hip spacing (mm) | Farthest plan point from the yaw axis (mm) | Full-circle gap (mm), not reachable | Yaw the circle needs to meet the midline (deg) | Yaw hard stop (deg) | Gap over the real yaw range, both legs at the worst yaw (mm) | Skin rule (mm) |")
    o.append("| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for r in res:
        c = r["circle"]
        o.append(f"| {r['size']} | {fmt(r['spacing'], 2)} | {fmt(c['radius'], 2)} | {fmt(c['circle_gap'], 2)} | {fmt(c['yaw_to_meet_midline_deg'])} | {HARD_YAW:.0f} | {fmt(c['gap_in_range'], 2)} | {fmt(r['skin'], 1)} |")
    for tag, title in (("thigh_knee", "thigh bar + AK45 knee block (drawn parts)"), ("thigh_knee_shank", "thigh bar + knee block + shank bar (shank is an ESTIMATE, the tibia is not drawn)")):
        o.append(f"\n### Both legs at the same hip flexion, equal toe-in: largest internal yaw that keeps the gap (deg), {title}\n")
        o.append("Each cell: yaw for bare gap 0.5 mm / yaw for the skin rule (gap of one skin thickness). Soft internal-rotation limit today: 45 deg; hard stop 50 deg.\n")
        o.append("| Hip pitch (deg, flexion negative) | " + " | ".join(r["size"] for r in res) + " |")
        o.append("| ---: | " + " | ".join("---:" for _ in res) + " |")
        for i, p in enumerate(PITCHES):
            o.append(f"| {p} | " + " | ".join(f"{fmt(r[tag]['flex'][i]['toe_in_bare'])} / {fmt(r[tag]['flex'][i]['toe_in_skin'])}" for r in res) + " |")
        o.append(f"\nSame, external yaw with the hips extended (the thigh swings back; soft hip extension 30 deg), {title}:\n")
        o.append("| Hip pitch (deg, extension positive) | " + " | ".join(r["size"] for r in res) + " |")
        o.append("| ---: | " + " | ".join("---:" for _ in res) + " |")
        for i, p in enumerate(EXT_PITCHES):
            o.append(f"| +{p} | " + " | ".join(f"{fmt(r[tag]['ext'][i]['ext_bare'])} / {fmt(r[tag]['ext'][i]['ext_skin'])}" for r in res) + " |")
    if fw is not None:
        o.append(fw_doc_table(fw))
    return "\n".join(o)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--doc", action="store_true")
    ap.add_argument("--firmware", action="store_true")
    a = ap.parse_args()
    res = [analyse(z) for z in SIZES]
    fw = {z: firmware_table(z) for z in SIZES}
    txt = tables(res, fw)
    if a.firmware:
        path = os.path.join(REPO, "firmware", "include", "joint_limits.h")
        with open(path) as f:
            cur = f.read()
        i, j = cur.index(FW_BEGIN), cur.index(FW_END) + len(FW_END)
        with open(path, "w") as f:
            f.write(cur[:i] + fw_header_block(fw) + cur[j:])
    if a.doc:
        path = os.path.join(REPO, "docs", "mechanical", "HIP_YAW_CLEARANCE.md")
        with open(path) as f:
            cur = f.read()
        b, e = "<!-- HIP_YAW_CLEARANCE:BEGIN (generated by sim/hip_yaw_clearance.py --doc) -->", "<!-- HIP_YAW_CLEARANCE:END -->"
        i, j = cur.index(b), cur.index(e)
        with open(path, "w") as f:
            f.write(cur[:i] + b + "\n" + txt + "\n" + cur[j:])
    elif not a.firmware:
        print(txt)


if __name__ == "__main__":
    main()
