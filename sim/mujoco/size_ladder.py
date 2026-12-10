"""Sim-only rows for the two proposed HD-class sizes, HD-S and HD-M (docs/overview/SIZE_LADDER_PROPOSAL.md, landed 0de5f81;
proposal, not BOM columns). register() adds them to the in-memory sim/variants.py and bom/mass_budget.py tables of
this process only; neither file is edited (the rows become real when the integration job adds them there).

Inputs, each with its source:
  geometry   s, H, femur volume, Heavy skin, 3/8 in pin, wall factor 1.5: SIZE_LADDER_PROPOSAL section 3
  stance     straighter candidate 20.0 deg (HD-S) and 16.0 deg (HD-M): section 6.1; ankle y from the same rule as the
             other sizes (hip-ankle distance 2 L cos(flex / 2), x = config.h STANCE_X_MM x s)
  knee assist  stage-1 drum radius and straight-knee preload: section 6.2 (11.83 mm / 29.2 N, 13.48 mm / 25.6 N)
  pack       HD-M: Nexus 4S3P 900 g (as L / HD). HD-S: 6S1P of 6 P50B, about 450 g (Craig 11:43 PM PT; was 4S2P 600 g, 2026-12-09
             11:21 PM PT; mass is an ESTIMATE until the pack is built)
  SBC        Orin dev kit at both (HD class, as in the proposal's mass method)
  HD-M pelvis  core set in the pelvis (Craig 11:09 PM PT): whole-robot CoM 1.3-1.5 mm lower (section 10.1); the
             model lowers the torso electrical lump to give 1.4 mm. HD-S pack placement: CoM shift not given (TBD)."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))

ROWS = {
    "HD-S": dict(s=1.075, wall_k=1.5, H=483, pin=(9.525, 6.223), femur_cm3=104.36, skin="Heavy"),
    "HD-M": dict(s=1.225, wall_k=1.5, H=550, pin=(9.525, 6.223), femur_cm3=155.59, skin="Heavy"),
}
STANCE_FLEX_DEG = {"HD-S": 20.0, "HD-M": 16.0}
KNEE_ASSIST = {"HD-S": (11.83, 29.2), "HD-M": (13.48, 25.6)}
PACK_G = {"HD-S": 450.0, "HD-M": 900.0}   # fallback only: main's bom/mass_budget.py BATTERY wins (HD-S 6S1P 450 g, Craig 11:43 PM PT)
COM_DROP_MM = {"HD-M": 1.4}
BASE_LINK_MM = 110.0
STANCE_X_MM = -15.0


def stance_y(name):
    s = ROWS[name]["s"]
    L, x = BASE_LINK_MM * s, STANCE_X_MM * s
    d = 2 * L * math.cos(math.radians(STANCE_FLEX_DEG[name] / 2))
    return -math.sqrt(d * d - x * x)


def register(V, mb=None):
    for n, row in ROWS.items():
        V.VARIANTS.setdefault(n, dict(row))
    if mb is not None:
        for n in ROWS:
            mb.BATTERY.setdefault(n, (PACK_G[n], PACK_G[n]))
        mb.DEVKIT_SIZES = tuple(sorted(set(mb.DEVKIT_SIZES) | set(ROWS)))


if __name__ == "__main__":
    sys.path.insert(0, os.path.join(REPO, "sim"))
    sys.path.insert(0, os.path.join(REPO, "bom"))
    import variants as V
    import mass_budget as mb
    register(V, mb)
    for n in ROWS:
        print(n, "stance y %.1f mm" % stance_y(n), "final %.2f-%.2f kg" % mb.final(n))
    mb.BATTERY["HD-S"] = (900.0, 900.0)
    print("HD-S with the Nexus pack (proposal check): %.2f-%.2f kg" % mb.final("HD-S"))
