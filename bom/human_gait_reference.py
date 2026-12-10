"""Human gait reference values derived from the public Rehazenter adult walking dataset (not run in CI).

Source data: Schreiber C, Moissenet F. A multimodal dataset of human gait at different walking speeds established on
injury-free adult participants. Sci Data 6:111 (2019), CC BY 4.0, https://doi.org/10.6084/m9.figshare.7734767
(381 MB zip, 50 adults, 100 Hz markers, one gait cycle per trial with the authors' foot-strike and foot-off events).

What it computes, per leg and trial (a trial holds one stride of each leg):
  stride time   = second foot strike - first foot strike of the same leg (the dataset's event times, 10 ms resolution)
  stance time   = foot off - first foot strike
  speed         = pelvis-marker centroid displacement over the stride / stride time
  knee angle    = sagittal angle between thigh (greater trochanter marker to the knee-epicondyle midpoint) and shank
                  (knee midpoint to the malleolus midpoint), projected on the plane of progression
  knee velocity = derivative of the knee angle after a zero-lag 2nd-order low-pass filter (default 10 Hz)
  KAV3          = knee velocity at foot off (the quantity of Hameau et al., The Knee 2026, Table 1; used to calibrate)
  peak extension velocity = most negative knee velocity between peak swing flexion and the next foot strike

Usage: python bom/human_gait_reference.py <folder holding the unzipped subject folders> [cutoff_hz] [--json out.json]
Needs: numpy, scipy, ezc3d (pip install ezc3d scipy). The tabulated results are in docs/HUMAN_GAIT_REFERENCE.md.
"""
import glob
import json
import sys

import numpy as np

GROUPS = ((0.0, 0.5), (0.5, 1.0), (1.0, 1.5), (1.5, 2.0), (2.0, 9.0))     # m/s, the groups of Hameau et al.
HAMEAU_KAV3 = {(1.0, 1.5): (292.7, 37.7), (1.5, 2.0): (365.6, 35.5)}      # published toe-off knee velocity, deg/s (mean, SD)
NEED = ["L_IAS", "R_IAS", "L_IPS", "R_IPS"] + [s + k for s in "LR" for k in ("_FTC", "_FLE", "_FME", "_FAL", "_TAM")]


def cycles(root, cutoff=10.0):
    import ezc3d
    from scipy.signal import butter, filtfilt
    rows, skipped = [], 0
    b, a = butter(2, cutoff / 50.0)
    for f in sorted(glob.glob(root + "/*/*.c3d")):
        c = ezc3d.c3d(f)
        labs = c["parameters"]["POINT"]["LABELS"]["value"]
        if any(n not in labs for n in NEED):
            skipped += 1
            continue
        P = c["data"]["points"][:3].transpose(2, 1, 0)
        if np.isnan(P).any() or P.shape[0] < 30:
            skipped += 1
            continue
        m = lambda n: P[:, labs.index(n), :]
        pel = (m("L_IAS") + m("R_IAS") + m("L_IPS") + m("R_IPS")) / 4
        ev = c["parameters"]["EVENT"]
        ctx, lab, tm = ev["CONTEXTS"]["value"], ev["LABELS"]["value"], ev["TIMES"]["value"][1]
        sub = c["parameters"]["SUBJECT"]["VALUES"]["value"]
        for side, name in (("R", "Right"), ("L", "Left")):
            S = sorted(t for x, y, t in zip(ctx, lab, tm) if x == name and y.startswith("Foot Strike"))
            O = [t for x, y, t in zip(ctx, lab, tm) if x == name and y == "Foot Off"]
            if len(S) != 2:
                continue
            off = [t for t in O if S[0] < t < S[1]]
            i1, i2 = int(round(S[0] * 100)), int(round(S[1] * 100))
            if len(off) != 1 or i2 >= P.shape[0]:
                continue
            d = pel[i2, :2] - pel[i1, :2]
            fwd = np.append(d / np.linalg.norm(d), 0.0)
            up = np.array([0, 0, 1.0])
            hip, kn = m(side + "_FTC"), (m(side + "_FLE") + m(side + "_FME")) / 2
            an = (m(side + "_FAL") + m(side + "_TAM")) / 2
            ang = lambda v: np.degrees(np.arctan2(v @ fwd, -(v @ up)))
            flex = filtfilt(b, a, ang(kn - hip) - ang(an - kn))
            vel = np.gradient(flex, 0.01)
            t = np.arange(len(flex)) / 100.0
            io = int(round(off[0] * 100))
            ipk = io + int(np.argmax(flex[io:i2 + 1]))
            rows.append(dict(f=f.split("/")[-1], subj=f.split("/")[-2], side=side, height_m=float(sub[3]), age=float(sub[0]),
                             speed=float(np.linalg.norm(d) / (S[1] - S[0]) / 1000), stride=S[1] - S[0], stance=off[0] - S[0],
                             stance_pct=100 * (off[0] - S[0]) / (S[1] - S[0]), kav3=float(np.interp(off[0], t, vel)),
                             ext_peak=float(vel[ipk:i2 + 1].min()) if i2 > ipk else float("nan"), swing_flex=float(flex[ipk])))
    return rows, skipped


def summarize(rows):
    out = {}
    for lo, hi in GROUPS:
        r = [x for x in rows if lo <= x["speed"] < hi]
        if not r:
            continue
        g = lambda k: np.array([x[k] for x in r], float)
        st = lambda k: (float(np.nanmean(g(k))), float(np.nanstd(g(k), ddof=1)))
        out["%.1f-%.1f" % (lo, hi)] = dict(n_cycles=len(r), n_subjects=len({x["subj"] for x in r}), height_m=st("height_m")[0],
                                           **{k: st(k) for k in ("speed", "stride", "stance", "stance_pct", "kav3", "ext_peak", "swing_flex")})
    return out


def main():
    root = sys.argv[1]
    cutoff = float(sys.argv[2]) if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else 10.0
    rows, skipped = cycles(root, cutoff)
    s = summarize(rows)
    print("%d leg cycles, %d files skipped (missing markers), cutoff %.0f Hz" % (len(rows), skipped, cutoff))
    for k, v in s.items():
        print(k, json.dumps(v))
    for (lo, hi), (mean, sd) in HAMEAU_KAV3.items():
        mine = s["%.1f-%.1f" % (lo, hi)]["kav3"][0]
        print("KAV3 %.1f-%.1f m/s: here %.1f, Hameau %.1f +- %.1f, calibration factor %.3f" % (lo, hi, mine, mean, sd, mean / mine))
    if "--json" in sys.argv:
        json.dump(dict(summary=s, rows=rows), open(sys.argv[sys.argv.index("--json") + 1], "w"))


if __name__ == "__main__":
    main()
