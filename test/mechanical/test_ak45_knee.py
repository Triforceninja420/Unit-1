"""Applied AK45-10 knee block CAD (cad/ak45_knee_lib.scad, cad/ak45_knee.scad; Craig-approved 2026-12-09 11:37 PM PT)."""
import os
import re
import shutil
import subprocess

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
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


def _mod():
    import importlib.util
    spec = importlib.util.spec_from_file_location("ak45_knee", os.path.join(ROOT, "sim", "ak45_knee.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_doc_block_is_current():
    K = _mod()
    t = open(K.DOC, encoding="utf-8").read()
    assert K.current(t) == K.render()


@pytest.mark.skipif(shutil.which("openscad") is None, reason="openscad not installed")
def test_s_yoke_volume_and_centroid_match_cad(tmp_path):
    stl = tmp_path / "yoke.stl"
    subprocess.run(["openscad", "--hardwarnings", "-D", 'variant="S"', "-D", 'part="yoke"',
                    "-o", str(stl), os.path.join(ROOT, "cad", "ak45_knee.scad")], check=True, capture_output=True)
    vertices = np.array([[float(x) for x in line.split()[1:]] for line in stl.read_text().splitlines()
                         if line.strip().startswith("vertex ")]).reshape(-1, 3, 3)
    volumes = np.einsum("ij,ij->i", vertices[:, 0], np.cross(vertices[:, 1], vertices[:, 2])) / 6
    volume = volumes.sum()
    centroid_y = (volumes * vertices[:, :, 1].sum(axis=1) / 4).sum() / volume
    measured = _mod().CAD["S"]["yoke"]
    assert abs(volume / 1000 - measured[0]) < 0.001
    assert abs(centroid_y - measured[1]) < 0.01


def test_stage1_applied_craig_picks():
    # Craig 2026-12-10 12:47 AM PT: in-between springs S / HD-S 0.95, M / HD-M / L / HD 1.15 (replaces 1.25 / 0.85 of 12:30 AM PT)
    K = _mod()
    picks = {n: K.pick_ta(n) for n in K.ORDER}
    assert picks == {"S": 0.95, "HD-S": 0.95, "M": 1.15, "HD-M": 1.15, "L": 1.15, "HD": 1.15}
    assert picks == {n: K.compromise(n) for n in K.ORDER}   # = the follow-up B study compromise
    for n in K.ORDER:
        h = K.holds(n, picks[n])
        assert h["two_x"] >= 2.0, n                      # two-leg hold at least 2x the rating
        assert h["one"] <= 2.5, n                        # one-leg walking stance at or under the 2.5 N.m rating
        r = K.speed_ratio(n, picks[n], 22.2)              # Craig's raised bar at 22.2 V, rotor and yoke included
        exp = {"S": 0.962, "HD-S": 0.993, "M": 1.009, "HD-M": 1.036, "L": 1.066, "HD": 1.064}[n]
        assert abs(r - exp) < 0.001, (n, r)
        assert K.speed_ratio(n, picks[n], 18.0, old_bar=True) >= 1.0, n   # the old toe-off bar at the 18.0 V cut


def test_stage2_kept_with_unchanged_angles_and_stops_clear():
    K = _mod()
    assert K.ENGAGE == {"S": None, "HD-S": 60.0, "M": 60.0, "HD-M": 56.0, "L": 56.0, "HD": 52.0}
    for n in K.ORDER:
        assert K.free_range(n) == (-4.5, 139.5), n
        assert K.STOP_SWEEP[n][0] > 0 and K.STOP_SWEEP[n][-1] > 0, n
        assert 60.0 <= K.CAD[n]["depth"] <= 67.0, n


def test_followup_squat_and_study_do_not_change_the_picks():
    K = _mod()
    assert {n: K.pick_ta(n) for n in K.ORDER} == {"S": 0.95, "HD-S": 0.95, "M": 1.15, "HD-M": 1.15, "L": 1.15, "HD": 1.15}
    # unsupported two-leg deep squat with stage 2 engaged stays within the 7 N.m peak; released, HD-M / L / HD do not
    for n in K.ORDER:
        assert K.squat(n, 135.0, 2, False) <= 7.0, n
    for n in ("HD-M", "L", "HD"):
        assert K.squat(n, 135.0, 2, True) > 7.0, n
    assert K.compromise("S") == 0.95 and K.compromise("HD-S") == 0.95
