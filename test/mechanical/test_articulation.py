"""Full articulation, the nine remaining joints (JAD-83, bom/articulation.py, docs/articulation/): the generated blocks are
fresh, every size stays under Craig's 40.82 kg cap and his 68.04 kg (150 lb) ceiling with all nine items, and the sizing picks
the docs state hold."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "bom"))
import articulation as A  # noqa: E402


def test_blocks_fresh():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "bom", "articulation.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_under_cap_and_ceiling():
    for n in A.SIZES:
        t = A.totals(n)
        assert t["new"][1] < A.CAP_KG, n
        assert t["new"][1] + t["side_opt"] < A.CEILING_KG, n
        assert 1.0 < t["added"] < 4.0, n     # all nine items: a few kg, not tens


def test_ceiling_is_150_lb():
    assert abs(A.CEILING_KG - 150 * 0.45359237) < 0.01
    assert abs(A.CAP_KG - 90 * 0.45359237) < 0.01


def test_sizing_claims():
    for n in A.SIZES:
        assert A.neck(n)["pick"] == "STS3032", n                   # the head-load check passes: Craig's STS3032 case
        assert A.spine_yaw(n)["margin_stall"] > 2.0, n
        assert A.spine_yaw(n)["total_rot"] == 90.0
        assert A.spine_pitch(n)["m_peak"] > 2.0, n
        assert A.girdle(n)["m_peak"] > 2.0, n
        assert A.neck(n)["yaw_stall_margin"] > 2.0, n
        h = A.hip120(n)
        assert h["at120"]["hip_h"] < h["today"]["hip_h"], n        # 120 deg is what limits the squat (Craig's check-first rule)
    t = A.subtalar("M")
    assert 42.0 < t["inv_axis"] < 43.0 and abs(t["frontal_factor"] - 0.766) < 0.001


def test_docs_have_markers():
    for name in A.BLOCKS:
        p = os.path.join(A.DOCDIR, name)
        if os.path.exists(p):
            b, e = A.markers(name)
            s = open(p, encoding="utf-8").read()
            assert b in s and e in s, name


def test_chest_packaging_flag():
    # the headline packaging finding the docs state: servo bodies alone fill 75-133 % of the chest above the waist
    f = {n: A.chest_fill(n)["frac"] for n in A.SIZES}
    assert f["HD-S"] > 1.0 and f["M"] > 1.0 and f["S"] >= 0.99, f
    assert 0.70 < f["L"] < 0.80 and f["L"] == f["HD"], f
