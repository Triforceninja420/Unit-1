"""Big toe on the inside of each foot (sim/mujoco/build_model.py; Jade, walk-mode round 3).

The left leg is at +y and the right leg at -y, so the medial (inside) side of the left foot is -y and of the right foot +y.
Before Dec 10 2026 the toe row was mirrored and the big toe (toe1) sat on the outside. Runs without MuJoCo (CI)."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "sim"))
sys.path.insert(0, os.path.join(ROOT, "sim", "mujoco"))

import build_model as BM  # noqa: E402
import variants as V  # noqa: E402


def _toes(size):
    BM.ESTIMATES.clear()
    bodies, _ = BM.build(size, "mid")
    by = {b.name: b for b in bodies}
    return by


def test_big_toe_is_medial_on_both_feet_at_every_size():
    for n in V.VARIANTS:
        by = _toes(n)
        lhip = next(b for b in by.values() if b.name == "L_hip_yaw").pos[1]
        rhip = next(b for b in by.values() if b.name == "R_hip_yaw").pos[1]
        assert lhip > 0 > rhip, n
        ly = [by[f"L_toe{i}"].pos[1] for i in range(1, 6)]
        ry = [by[f"R_toe{i}"].pos[1] for i in range(1, 6)]
        # toe1 (big) innermost, toe5 (little) outermost, in order
        assert ly == sorted(ly), (n, ly)                 # left foot: -y is medial, so y rises from big toe to little toe
        assert ry == sorted(ry, reverse=True), (n, ry)   # right foot: +y is medial
        assert ly[0] < 0 < ly[4] and ry[0] > 0 > ry[4], n
        # mirror symmetry between the feet
        for a, b in zip(ly, ry):
            assert abs(a + b) < 1e-9, n
        # the big toe is the widest
        assert by["L_toe1"].col[0]["size"][1] > by["L_toe2"].col[0]["size"][1], n
