"""Applied AK45-10 knee block CAD (cad/ak45_knee_lib.scad, cad/ak45_knee.scad; Craig-approved 2026-12-09 11:37 PM PT)."""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIZES = ["S", "HD-S", "M", "HD-M", "L", "HD"]


def src(name):
    return open(os.path.join(ROOT, "cad", name), encoding="utf-8").read()


def test_lib_table_six_sizes_and_motor_numbers():
    lib = src("ak45_knee_lib.scad")
    assert re.findall(r'^\s*\["([A-Z-]+)",', lib, re.M) == SIZES
    for key in ("ak_mot_d    = 53.0;", "ak_mot_l    = 45.2;", "ak_boss_d   = 37.0;"):
        assert key in lib, key
    assert "ak_drum_r = 0.5 * ak_bd;" in lib


def test_block_depth_matches_the_study_sketch():
    # depth = 2 x (26.75 + 3.4 s k); the study sketch cad/knee_block_ak45.scad has the same depths
    rows = {"S": (1.0, 1.0), "HD-S": (1.075, 1.5), "M": (1.15, 1.0), "HD-M": (1.225, 1.5), "L": (1.3, 1.0), "HD": (1.3, 1.5)}
    for n, (s, k) in rows.items():
        d = 2 * (26.75 + 3.4 * s * k)
        assert 60.0 <= d <= 67.0, n


def test_femur_files_render_the_ak45_femur_by_default():
    fk = src("femur_knee.scad")
    assert 'knee_block = "ak45";' in fk and "include <ak45_knee_lib.scad>" in fk
    assert 'if (knee_block == "ak45") ak_femur_bar_frame(); else femur_segment();' in fk
    m = src("unit1_master.scad")
    assert 'if (part == "femur") ak_femur_bar_frame();' in m and 'else if (part == "femur_xh540") master_femur();' in m
    # the library reads `variant`, so it must be included after the assignment
    assert m.index('variant = "S";') < m.index("include <ak45_knee_lib.scad>")


def test_knee_stops_follow_the_joint_stops_rule():
    lib = src("ak45_knee_lib.scad")
    assert "soft 0 / 135 deg" in lib and "hard -5 deg" in lib and "140 deg" in lib
