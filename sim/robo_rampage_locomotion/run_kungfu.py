"""T-800 kung fu demonstration: replays recorded MuJoCo physics martial-arts moves."""
import argparse
import os
import sys
import time

import mujoco
import mujoco.viewer
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from showcase import load_showcase_npz, load_t800_model  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 60.0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--headless", action="store_true", help="print the move list without opening the viewer")
    args = p.parse_args(argv)
    z = load_showcase_npz(os.path.join(HERE, "assets", "showcase_kungfu.npz"))
    P, L = z["P"], [str(x) for x in z["labels"]]
    names = list(dict.fromkeys(L))
    print("T-800 kung fu showcase", flush=True)
    for n in names:
        print(f"  {n}", flush=True)
    if args.headless:
        return 0
    model = load_t800_model()
    model.vis.headlight.ambient[:] = 0.30
    model.vis.headlight.diffuse[:] = 0.45
    data = mujoco.MjData(model)
    data.qpos[:] = P[0]
    mujoco.mj_forward(model, data)
    view = mujoco.viewer.launch_passive(model, data, show_left_ui=False, show_right_ui=False)
    with view.lock():
        view.cam.lookat[:] = (0.0, 0.0, 1.0)
        view.cam.distance = 4.2
        view.cam.azimuth = 130.0
        view.cam.elevation = -8.0
    while view.is_running():
        start = time.perf_counter()
        for i, q in enumerate(P):
            if not view.is_running():
                break
            if hasattr(view, "set_texts"):
                n = names.index(L[i]) + 1
                view.set_texts((mujoco.mjtFontScale.mjFONTSCALE_150, mujoco.mjtGridPos.mjGRID_TOPLEFT,
                                f"{L[i]}   ({n}/{len(names)})\nMuJoCo physics martial-arts recording", ""))
            with view.lock():
                data.qpos[:] = q
                view.cam.lookat[0] = q[0]
                view.cam.lookat[1] = q[1]
                mujoco.mj_kinematics(model, data)
                mujoco.mj_camlight(model, data)
            view.sync()
            wait = start + (i + 1) / FPS - time.perf_counter()
            if wait > 0:
                time.sleep(wait)
    view.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
