"""155 deg knee study (docs/mechanical/KNEE_ROM_155_STUDY.md, bom/knee_rom_155.py)."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, "bom"), os.path.join(ROOT, "sim")]
import knee_rom_155 as R  # noqa: E402


def test_doc_block_matches_script():
    txt = open(R.DOC, encoding="utf-8").read()
    a, b = txt.index(R.BEGIN), txt.index(R.END) + len(R.END)
    assert txt[a:b] == R.render(), "run python bom/knee_rom_155.py --write"


def test_block_overlap_as_drawn_and_with_stop_moved():
    i155 = R.SWEEP_ANGLES.index(155)
    for n in R.ORDER:
        assert R.FY[140][n][i155] > 3.0, n          # drawn stop face: large overlap at 155
    for n in ("S", "M", "L"):
        assert R.FY[160][n][i155] == 0.0, n
    for n in ("HD-S", "HD-M", "HD"):
        assert 0.0 < R.FY[160][n][i155] < 0.3, n
        assert R.CORNER_CUT[n][155] < 0.005, n


def test_calf_thigh_blocks_155_at_every_size():
    for n in R.ORDER:
        assert R.first_overlap(n, 0.0, 135.0) < 155.0, n
        assert R.first_overlap(n, R.SKIN, 110.0) < R.first_overlap(n, 0.0, 135.0), n
        soft, _, _ = R.rule_soft(n)
        assert 142.0 <= soft <= 147.5, (n, soft)


def test_stop_bridge_halved_when_stop_moved_to_160():
    for n in R.ORDER:
        assert 0.44 <= R.BRIDGE_CM3[160][n] / R.BRIDGE_CM3[140][n] <= 0.62, n


def test_verdict_text():
    txt = open(R.DOC, encoding="utf-8").read()
    assert "Verdict: no, not to 155°" in txt
    assert "proposal for that job" in txt


def test_knee_cord_rating_is_2x_135_latched():
    """SYSTEMS_SPEC 17.5 / SAFETY 6.3: cord, ferrule and crimp rated 2x the 135 deg latched tension."""
    import ak45_knee as K
    spec = {"S": 182, "HD-S": 151, "M": 222, "HD-M": 551, "L": 719, "HD": 708}
    assert K.CORD_RATING_N == spec
    for n in K.ORDER:
        assert abs(2 * K.cord_135(n) - spec[n]) <= 2.5, n  # HD: model 705.8 vs spec 708 (rounding of the inputs)
    doc = open(os.path.join(ROOT, "docs", "mechanical", "AK45_KNEE_BLOCK.md"), encoding="utf-8").read()
    assert "2x the 135 deg latched tension (SYSTEMS_SPEC 17.5, SAFETY 6.3)" in doc
    assert "S 182, HD-S 151, M 222, HD-M 551, L 719, HD 708 N" in doc
