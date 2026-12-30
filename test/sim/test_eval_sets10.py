"""In-gait stabilizer pass: fresh frozen one-shot floor set FLOOR_EVAL10 (sim/mujoco/eval_sets10.py), committed before tuning."""
import hashlib
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "sim", "mujoco"))
import eval_sets8 as E8  # noqa: E402
import eval_sets9 as E9  # noqa: E402
import eval_sets10 as E10  # noqa: E402

FROZEN_SHA256 = "2167a28fa986d0f0badc72422f4073286882eda2024052e119e1ff44c63c509a"


def test_saved_file_is_the_frozen_draw():
    raw = open(E10.JSON_PATH, "rb").read()
    # Git for Windows checks text files out with CRLF by default (core.autocrlf=true). The frozen draw is the committed
    # LF bytes, so compare those: undo only the CRLF checkout conversion, nothing else (Jaden, 2026-12-29).
    raw = raw.replace(b"\r\n", b"\n")
    assert hashlib.sha256(raw).hexdigest() == FROZEN_SHA256
    assert raw.decode("utf-8") == E10.dumps(E10.draw_floor_eval10())
    assert E10.digest10() == FROZEN_SHA256


def test_size_names_and_plan():
    eps = E10.FLOOR_EVAL10
    assert len(eps) == 32 == sum(n for _, n in E10.PLAN)
    assert len({n for n, _, _ in eps}) == 32


def test_seeds_disjoint_from_every_earlier_set():
    used = E8.ROBUST + E8.TUNE + E8.HOLD + E8.FRESH + E9.RUNS9
    old = {pv.get("seed", 0) for _, pv in used}
    seeds = [pv["seed"] for _, pv, _ in E10.FLOOR_EVAL10]
    assert len(seeds) == len(set(seeds)) and all(300 <= s < 400 for s in seeds) and not old & set(seeds)


def test_floors_disjoint_from_practice_and_old_eval_levels():
    for _, pv, fl in E10.FLOOR_EVAL10:
        assert "mu" not in pv
        for fam, v in fl:
            if fam == "mu_abs":
                assert 0.32 <= v <= 0.58 and all(abs(v - o) >= 0.01 for o in E10.OLD_MU)
            else:
                assert fam == "grav2"
                angles = [abs(a) for a in v if a != 0.0]
                assert angles and all(0.3 <= a <= 1.4 and all(abs(a - o) >= 0.05 for o in E10.OLD_DEG) for a in angles)
    old = {fl for _, fl in E8.FLOOR_TUNE + E8.FLOOR_EVAL}
    assert not old & {tuple(f) for _, _, fl in E10.FLOOR_EVAL10 for f in fl}


def test_new_directions_present():
    pitch_tilt = [v for _, _, fl in E10.FLOOR_EVAL10 for f, v in fl if f == "grav2"]
    assert any(t < 0 and p == 0 for p, t in pitch_tilt)          # right side up
    assert any(p != 0 and t != 0 for p, t in pitch_tilt)         # diagonal
    assert any(p < 0 for p, t in pitch_tilt) and any(p > 0 for p, t in pitch_tilt)
