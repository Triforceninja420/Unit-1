"""D9 drawn ankle stage in the sim models (Jade, walk-mode pass 2; Craig 7:53 AM PT D9, ankle job 5e97a81).

- The pitch servo P sits SG_CD - (SV_L - 2 x SHAFT_FROM_END) = 7.78 mm further forward in sim/mujoco/build_model.py (read from bom/ankle_joint.py).
- The stage mass in the generated model follows sim/sim_mass.py ankle_items (output gear and shaft on the shank, the rest on the pitch-to-roll body).
- The walk-mode ankle sleeve is slack / pleated with no tight-tube stiffness (sim/mujoco/walk_mode_model.py EST ankle_sleeve_k_frac = 0).
Runs without MuJoCo (CI)."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "sim"))
sys.path.insert(0, os.path.join(ROOT, "sim", "mujoco"))
sys.path.insert(0, os.path.join(ROOT, "bom"))

import ankle_joint as AJ  # noqa: E402
import build_model as BM  # noqa: E402
import sim_mass as SM  # noqa: E402
import variants as V  # noqa: E402


def test_pitch_servo_moved_forward_by_the_drawn_offset():
    fwd = AJ.SG_CD - (AJ.SV_L - 2.0 * AJ.SHAFT_FROM_END)
    assert abs(fwd - 7.78) < 1e-9
    for n in V.VARIANTS:
        BM.ESTIMATES.clear()
        bodies, _ = BM.build(n, "mid")
        by = {b.name: b for b in bodies}
        for side in "LR":
            p = [i for i in by[f"{side}_shank"].items if i[0].endswith(f"({side}_ankle_pitch)")]
            assert len(p) == 1, (n, side)
            assert abs(p[0][2][0] - fwd) < 1e-9, (n, side, p[0][2])


def test_stage_split_follows_the_mass_model():
    for n in V.VARIANTS:
        items, _ = SM.ankle_items(n)
        BM.ESTIMATES.clear()
        bodies, _ = BM.build(n, "mid")
        by = {b.name: b for b in bodies}
        for body in ("shank", "ankle"):
            want = sum(g for b, lab, g, *_ in items if b == body and "stage" in lab)
            got = sum(i[1] for i in by[f"L_{body}"].items if "stage" in i[0] and "(L ankle)" in i[0])
            assert want > 0 and abs(got - want) < 1e-6, (n, body, got, want)


def test_walk_mode_ankle_sleeve_is_slack():
    src = open(os.path.join(ROOT, "sim", "mujoco", "walk_mode_model.py"), encoding="utf-8").read()
    assert "ankle_sleeve_k_frac=0.0," in src
    assert 'fr = EST["ankle_sleeve_k_frac"] if jj.startswith("ankle_") else EST["pleat_k_frac"]' in src
