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
    for fn, kinds in [("shoulder_block.scad", '["mx", "mx", "xm430"]')]:
        src = open(os.path.join(CAD, fn), encoding="utf-8").read()
        assert "include <servo_cluster.scad>" in src and kinds in src, fn


def test_hip_block_ak45_reuses_the_knee_motor_numbers():
    """cad/hip_block.scad (AK45-10 hip pitch, DECISIONS 2026-12-11 9:59 PM PT pick A): no motor number of its own; the AK45-10
    envelope, bore, cup wall rule, plate, bolt circles and plug window come from cad/ak45_knee_lib.scad, the yaw / roll pockets
    from cad/dxl_servos.scad (docs/mechanical/HIP_BLOCK_AK45.md)."""
    src = open(os.path.join(CAD, "hip_block.scad"), encoding="utf-8").read()
    code = "\n".join(l.split("//")[0] for l in src.splitlines())
    assert "include <servo_cluster.scad>" in code and "include <ak45_knee_lib.scad>" in code
    assert "mx64" not in code and '"mx"' not in code                     # the MX-64AT pocket is gone
    for k in ["ak_motor", "ak_bore", "ak_Rb", "ak_rear_pcd", "ak_tp", "ak_win_x0", "ak_win_x1", "ak_win_w", "ak_xrim", "ak_xmed"]:
        assert k in code, k
    for k in ["53", "45.2", "47.0", "27.0"]:                                # motor numbers are not re-typed here
        assert not re.search(r"=\s*" + re.escape(k) + r"\s*;", code), k
    p, a, d = params("hip_block.scad"), params("ak45_knee_lib.scad"), params("dxl_servos.scad")
    assert p["hb_hub_l"] == 6.5
    # numbers of the redraw (docs/mechanical/HIP_BLOCK_AK45.md section 2): width 48.7, stack 88.0, pitch axis 114.75 mm up
    W = a["ak_mot_l"] + a["ak_tp"] - a["ak_xrim"]
    Dst = (d["xm430_d"] + 0.5) + (d["xm540_d"] + 0.5) + 3 * d["dxl_wall"]
    assert (W, Dst, Dst + a["ak_bore"] / 2) == (48.7, 88.0, 114.75)
    walls = {"S": 3.4, "HD-S": 3.4 * 1.075 * 1.5, "M": 3.4 * 1.15, "HD-M": 3.4 * 1.225 * 1.5, "L": 3.4 * 1.3, "HD": 3.4 * 1.3 * 1.5}
    for size, w in walls.items():
        Rb = a["ak_bore"] / 2 + w
        assert w >= 3.0 and 2 * Rb <= 66.76 + 1e-9, size                 # deepest at HD: 66.76 mm
        # plan view: the two blocks never meet at any yaw (spacing 0.191 H, block 48.7 x max(62.5, 2 Rb), yaw about the block centre)
        H = {"S": 449, "HD-S": 483, "M": 516, "HD-M": 550, "L": 584, "HD": 584}[size]
        half = (W / 2, max(d["xm540_h"] + 2 * d["dxl_clearance"] + d["dxl_wall"], 2 * Rb) / 2)
        assert 0.191 * H - 2 * (half[0] ** 2 + half[1] ** 2) ** 0.5 >= 5.0, size


def test_hip_block_ak45_renders_at_every_size():
    import shutil
    import subprocess
    import tempfile
    import pytest
    if shutil.which("openscad") is None:
        pytest.skip("openscad not installed")
    want = {"S": (144.9, 62.5), "HD-S": (146.983, 64.465), "M": (145.41, 62.5), "HD-M": (147.748, 65.995), "L": (145.92, 62.5), "HD": (148.13, 66.76)}
    with tempfile.TemporaryDirectory() as tmp:
        for size, (D, L) in want.items():
            r = subprocess.run(["openscad", "--hardwarnings", "-D", 'variant="%s"' % size, "-o", os.path.join(tmp, "hb.stl"),
                                os.path.join(CAD, "hip_block.scad")], capture_output=True, text=True, timeout=300)
            assert r.returncode == 0, r.stderr[-800:]
            m = re.search(r"HIP_BLOCK (\S+) W=([\d.]+) L=([\d.]+) D=([\d.]+)", r.stderr)
            assert m and m.group(1) == size and float(m.group(2)) == 48.7, r.stderr[-400:]
            assert abs(float(m.group(3)) - L) < 1e-3 and abs(float(m.group(4)) - D) < 1e-3, (size, m.groups())
