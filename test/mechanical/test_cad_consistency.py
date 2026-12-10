"""CAD parameter consistency: constants repeated across cad/*.scad must agree.

palm.scad and forefoot.scad repeat constants from finger_joint.scad and toe_joint.scad
(OpenSCAD cannot import variables without rendering the other file). These tests fail
if a shared value drifts. Values are parsed from top-level `name = number;` lines.
"""
import os
import re

CAD = os.path.join(os.path.dirname(__file__), "..", "..", "cad")


def params(fname):
    out = {}
    for line in open(os.path.join(CAD, fname), encoding="utf-8"):
        m = re.match(r"^([A-Za-z_]\w*)\s*=\s*(-?[\d.]+|\[[\d.,\s-]*\])\s*;", line)
        if m:
            v = m.group(2)
            out[m.group(1)] = float(v) if not v.startswith("[") else [float(x) for x in v[1:-1].split(",")]
    return out


def test_palm_matches_finger_joint():
    p, f = params("palm.scad"), params("finger_joint.scad")
    for k in ["finger_w", "palm_d", "thumb_w", "thumb_base_d", "clevis_arm", "part_clearance",
              "outer_radius", "tendon_dia", "tendon_col", "tendon_row", "wire_tunnel_dia",
              "pin_od", "pin_id", "pin_xhole_dia", "pin_fit_fix"]:
        assert p[k] == f[k], f"{k}: palm {p[k]} != finger_joint {f[k]}"
    assert p["finger_d0"] == f["finger_d"][0]


def test_forefoot_matches_toe_joint():
    p, t = params("forefoot.scad"), params("toe_joint.scad")
    for k in ["big_toe_w", "lesser_toe_w", "forefoot_arm", "part_clearance", "tendon_dia",
              "tendon_row", "wire_tunnel_dia", "pin_od", "pin_id", "pin_xhole_dia", "pin_fit_fix"]:
        assert p[k] == t[k], f"{k}: forefoot {p[k]} != toe_joint {t[k]}"
    assert p["toe_d"] == t["big_toe_d"] == t["lesser_toe_d"]


def test_pin_stock_shared():
    """Same 13 RW hypodermic tube in toe, finger, palm and forefoot."""
    for fn in ["toe_joint.scad", "finger_joint.scad", "palm.scad", "forefoot.scad"]:
        p = params(fn)
        assert (p["pin_od"], p["pin_id"]) == (2.41, 1.80), fn
        assert p["pin_id"] >= 1.35 and p["pin_xhole_dia"] >= 1.35, fn  # 4 x 0.559 mm bundle


def test_femur_servo_pocket_matches_mx64():
    """The knee pocket repeats the MX-64 envelope from dxl_servos.scad (ROBOTIS e-Manual)."""
    f, d = params("femur_knee.scad"), params("dxl_servos.scad")
    assert (d["mx64_w"], d["mx64_h"], d["mx64_d"]) == (40.2, 61.1, 41.0)
    assert (d["xl430_w"], d["xl430_h"], d["xl430_d"]) == (28.5, 46.5, 34.0)
    assert f["servo_body_w"] == d["mx64_w"]
    assert f["servo_body_l"] == d["mx64_h"]
    assert f["servo_body_d"] == d["mx64_d"]
    assert f["servo_clearance"] == d["dxl_clearance"] == 0.5
    pocket_w = f["servo_body_w"] + 2 * f["servo_clearance"]
    assert (f["bone_width"] - pocket_w) / 2 >= 3.0          # side wall


def test_femur_knee_pin_stock():
    """Knee pin: 5/16 in x 0.065 in wall 304 tube (OD 7.9375, ID 4.6355 mm); clevis span stays 27 mm."""
    f = params("femur_knee.scad")
    assert (f["pin_od"], f["pin_id"]) == (7.9375, 4.6355)
    assert f["pin_id"] >= f["pin_xhole_dia"] >= 1.35
    assert f["clevis_w"] == 31.0                              # span = 31 - 8 + 2 * 4 = 27 mm
    assert f["bone_depth"] / 2 - (f["pin_od"] + f["pin_fit_fix"]) / 2 >= 3.0   # wall above/below the bore


def test_servo_blocks_use_cluster():
    for fn, kinds in [("hip_block.scad", '["xm430", "xm540", "mx"]'), ("shoulder_block.scad", '["mx", "mx", "xm430"]')]:
        src = open(os.path.join(CAD, fn), encoding="utf-8").read()
        assert "include <servo_cluster.scad>" in src and kinds in src, fn
