"""T-800 showcase sims (T-800_Runs, T-800_Jumps, T-800_Kung-Fu): the stored trajectories and model are present."""
import base64
import io
import os
import xml.etree.ElementTree as ET

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SIM = os.path.join(ROOT, "sim", "robo_rampage_locomotion")
ASSETS = os.path.join(SIM, "assets")


def _npz(name):
    np = pytest.importorskip("numpy")
    path = os.path.join(ASSETS, name)
    if os.path.isfile(path):
        return np.load(path)
    with open(path + ".b64", encoding="ascii") as f:
        return np.load(io.BytesIO(base64.b64decode(f.read())))


def test_launchers_exist():
    for name in ("T-800_Runs", "T-800_Jumps", "T-800_Kung-Fu"):
        assert os.path.isfile(os.path.join(SIM, name + ".py"))


def test_t800_model_files_present():
    base = os.path.join(ASSETS, "t800")
    tree = ET.parse(os.path.join(base, "human_t800.xml"))
    comp = tree.getroot().find("compiler")
    meshdir = (comp.get("meshdir") or "") if comp is not None else ""
    texdir = (comp.get("texturedir") or "") if comp is not None else ""
    for el in tree.iter("mesh"):
        if el.get("file"):
            assert os.path.isfile(os.path.join(base, meshdir, el.get("file"))), el.get("file")
    for el in tree.iter("texture"):
        if el.get("file"):
            tex = os.path.join(base, texdir, el.get("file"))
            assert os.path.isfile(tex) or os.path.isfile(tex + ".b64"), el.get("file")


def test_run_showcase_has_every_gait():
    z = _npz("showcase_physics.npz")
    assert z["P"].shape[1] == 45 and len(z["v"]) == len(z["P"]) == len(z["states"])
    states = {str(s) for s in z["states"]}
    assert {"walk", "power_walk", "jog", "sprint"} <= states


def test_jump_showcase_has_both_jumps():
    z = _npz("showcase_jumps.npz")
    for key in ("stand", "run"):
        assert z[key + "_P"].shape[1] == 45
        assert float(z[key + "_H"].max()) > 1.0


def test_kungfu_showcase_has_ten_moves():
    z = _npz("showcase_kungfu.npz")
    assert z["P"].shape[1] == 45 and len(z["labels"]) == len(z["P"])
    assert len({str(s) for s in z["labels"]}) == 10
