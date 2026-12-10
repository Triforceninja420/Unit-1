"""CAD parameter consistency: constants repeated across cad/*.scad must agree.

palm.scad and forefoot.scad repeat constants from finger_joint.scad and toe_joint.scad
(OpenSCAD cannot import variables without rendering the other file). These tests fail
if a shared value drifts. Values are parsed from top-level `name = number;` lines.
"""
import os
import re

CAD = os.path.join(os.path.dirname(__file__), "..", "cad")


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
