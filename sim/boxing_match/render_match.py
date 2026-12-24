import os
os.environ["MUJOCO_GL"] = "egl"
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np, mujoco, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
from common import *

L = np.load("/workspace/unit1_boxing_match/guardfix_log.npz")
Q, T = L["qpos"], L["t"]
m = mujoco.MjModel.from_xml_path(SCENE)
d = mujoco.MjData(m)
W, H = 1280, 720
ren = mujoco.Renderer(m, H, W)
mode = sys.argv[1]
out = sys.argv[2]
fps = 30
n = int(np.floor(T[-1] * fps)) + 1

def q_at(t):
    i = np.searchsorted(T, t)
    if i <= 0: return Q[0]
    if i >= len(T): return Q[-1]
    a = (t - T[i-1]) / (T[i] - T[i-1])
    q = (1-a)*Q[i-1] + a*Q[i]
    return q

rid = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "red_pelvis")
bid = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "blue_pelvis")
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
    font2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
except Exception:
    font = font2 = ImageFont.load_default()

cmd = ["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(fps),"-i","-",
       "-an","-c:v","libx264","-pix_fmt","yuv420p","-crf","23","-preset","veryfast","-threads","2","-movflags","+faststart", out]
proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
for k in range(n):
    t = k / fps
    d.qpos[:] = q_at(t)
    mujoco.mj_forward(m, d)
    rp = d.xpos[rid].copy(); bp = d.xpos[bid].copy()
    mid = 0.5*(rp+bp)
    cam = mujoco.MjvCamera(); cam.type = mujoco.mjtCamera.mjCAMERA_FREE
    if mode == "wide":
        cam.lookat[:] = [0.15, -0.15, 0.82]
        cam.distance = 3.9
        cam.azimuth = 58
        cam.elevation = -11
    else:
        # closer follow, slightly lower ringside angle
        cam.lookat[:] = [mid[0], mid[1], 1.05]
        cam.distance = 3.15
        cam.azimuth = 68
        cam.elevation = -7
    ren.update_scene(d, camera=cam)
    im = Image.fromarray(ren.render())
    dr = ImageDraw.Draw(im)
    dr.rectangle([16, 14, 760, 72], fill=(8, 12, 22))
    dr.text((26, 18), "Unit-1 boxing  |  RED corner vs BLUE corner", font=font, fill=(230, 235, 245))
    dr.text((26, 44), "MuJoCo physics contact  +  PD-tracked boxing choreography   t=%.1fs" % t, font=font2, fill=(170, 190, 220))
    proc.stdin.write(np.asarray(im).tobytes())
proc.stdin.close()
err = proc.stderr.read().decode()[-400:]
rc = proc.wait()
print("wrote", out, "frames", n, "rc", rc)
if rc: print(err)
