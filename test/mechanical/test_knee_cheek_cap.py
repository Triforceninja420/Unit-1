"""Knee CAD additions for the toe spring (docs/mechanical/TOE_TENDON_REDESIGN.md section 12, docs/mechanical/AK45_KNEE_BLOCK.md section 10):
a flush stud-cap pocket on cheek A's medial face on the knee axis, a stud proud of the face for the eyelet post, and two M3 pilot holes
in the femur bar's medial wall. Rendered with openscad --hardwarnings; skipped if openscad is missing (numpy only; no trimesh)."""
import os
import shutil
import subprocess
import tempfile

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCAD = os.path.join(ROOT, "cad", "ak45_knee.scad")
pytestmark = pytest.mark.skipif(shutil.which("openscad") is None, reason="openscad missing")

# variant: (tc = 4 s k, bar medial face x = 50.2 - (41.2 + 2 wall), pin_y = 100 s, wall = 3.4 s k, bar half depth)
V = {"S": (4.0, 1.0, 1.0), "L": (5.2, 1.3, 1.0), "HD": (7.8, 1.3, 1.5)}


class Mesh:
    """ASCII STL from openscad; contains() = ray parity along a slightly skewed direction (Moller-Trumbore, numpy)."""
    def __init__(self, path):
        v = []
        for line in open(path):
            if line.strip().startswith("vertex"):
                v.append([float(x) for x in line.split()[1:4]])
        self.t = np.array(v).reshape(-1, 3, 3)
        self.bounds = np.array([self.t.reshape(-1, 3).min(0), self.t.reshape(-1, 3).max(0)])

    def contains(self, pts):
        out = []
        d = np.array([0.5773, 0.3011, 0.7589])
        d /= np.linalg.norm(d)
        a, b, c = self.t[:, 0], self.t[:, 1], self.t[:, 2]
        e1, e2 = b - a, c - a
        h = np.cross(d, e2)
        det = (e1 * h).sum(1)
        ok = np.abs(det) > 1e-12
        for p in pts:
            s = p - a
            u = (s * h).sum(1) / np.where(ok, det, 1)
            q = np.cross(s, e1)
            v = (q * d).sum(1) / np.where(ok, det, 1)
            tt = (e2 * q).sum(1) / np.where(ok, det, 1)
            hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (tt > 1e-9)
            out.append(int(hit.sum()) % 2 == 1)
        return out


def render(variant, part, d):
    out = os.path.join(d, f"{variant}_{part}.stl")
    subprocess.run(["openscad", "--hardwarnings", "-D", f'variant="{variant}"', "-D", f'part="{part}"', "-o", out, SCAD],
                   check=True, capture_output=True)
    return Mesh(out)


@pytest.mark.parametrize("variant", sorted(V))
def test_cap_pocket_stud_and_anchor_holes(variant):
    tc, s, k = V[variant]
    wall = 3.4 * s * k
    xb0 = 50.2 - (41.2 + 2 * wall)
    with tempfile.TemporaryDirectory() as d:
        yoke, cap, fem = render(variant, "yoke", d), render(variant, "cap", d), render(variant, "femur", d)
    # yoke: the pocket at r = 5 (between the Ø8 clearance hole and the Ø12 pocket) is empty at the face, solid at r = 7
    assert not yoke.contains([[-tc + 0.5, 0.0, 5.0]])[0]
    assert yoke.contains([[-tc + 0.5, 0.0, 7.0]])[0]
    assert yoke.contains([[-tc + 1.5, 0.0, 5.0]])[0]                       # the cheek is still there behind the pocket (>= 2.5 mm left)
    # cap: disc flush with the face, stud 2.5 mm proud on the axis
    assert cap.bounds[0][0] == pytest.approx(-tc - 2.5, abs=0.02) and cap.contains([[-tc - 1.0, 0.0, 0.0]])[0]
    assert cap.contains([[-tc + 0.5, 0.0, 5.0]])[0] and not cap.contains([[-tc + 0.5, 0.0, 6.5]])[0]
    # femur: two pilot holes through the medial wall at 20 mm from the hip end, z = +-4.5; solid beside them
    y = -100.0 * s + 20.0
    for z in (-4.5, 4.5):
        assert not fem.contains([[xb0 + 1.0, y, z]])[0], z
    assert fem.contains([[xb0 + 1.0, y, 0.0]])[0]
    assert fem.contains([[xb0 + 1.0, y, 8.0]])[0]
