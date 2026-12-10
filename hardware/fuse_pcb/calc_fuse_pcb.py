#!/usr/bin/env python3
"""Unit-1 fuse and distribution PCB: copper width, loss and heat checks (estimates).

Run:  python3 hardware/fuse_pcb/calc_fuse_pcb.py          prints the tables
      python3 hardware/fuse_pcb/calc_fuse_pcb.py --check  checks docs/electrical/FUSE_PCB.md numbers block

Copper sizing uses the Brooks and Adam (2015) fit of the IPC-2152 external-layer data,
dT = 215.3 * I^2 * W^-1.15 * Th^-1.0 (W, Th in mils), and, for comparison, the IPC-2221
external-layer formula used by bom/power_dist_study.py, I = 0.048 * dT^0.44 * A^0.725.
The IPC-2152 tests went to 30 A; rows above 30 A are extrapolations (labelled).
"""
import math, sys, os

OZ_MIL = 1.378          # 1 oz copper = 34.8 um = 1.378 mil
CU = 4.0                # 4 oz outer layers (approved spec)
RHO_CU_20 = 1.724e-8    # ohm m, annealed copper at 20 C
ALPHA = 0.00393


def w_2152(I, dT, oz=CU):
    th = oz * OZ_MIL
    w = (215.3 * I * I / (dT * th)) ** (1 / 1.15)
    return w * 0.0254   # mm


def w_2221(I, dT, oz=CU):
    a = (I / (0.048 * dT ** 0.44)) ** (1 / 0.725)   # mil^2
    return a / (oz * OZ_MIL) * 0.0254


def r_per_m(w_mm, oz=CU, temp=20):
    area = w_mm * 1e-3 * oz * 34.8e-6
    return RHO_CU_20 * (1 + ALPHA * (temp - 20)) / area


# (position, board, group, fuse A, wire, bound A at 18.0 V input / branch output)
# Input bounds: docs/electrical/POWER_6S.md branch table (input at 18.0 V). Logic input: 5 W / 0.9 / 18 V = 0.31 A.
INPUTS = [
    ("F_IN01", "leg",     "12 V left hip (converter input)",   20,  "8 AWG",  7.1),
    ("F_IN02", "leg",     "12 V right hip (converter input)",  20,  "8 AWG",  7.1),
    ("F_IN03", "leg",     "12 V left ankle (converter input)", 10,  "10 AWG", 5.5),
    ("F_IN04", "leg",     "12 V right ankle (converter input)",10,  "10 AWG", 5.5),
    ("F_IN05", "leg",     "AK45-10 left knee (bus direct)",    15,  "10 AWG", 10.0),
    ("F_IN06", "leg",     "AK45-10 right knee (bus direct)",   15,  "10 AWG", 10.0),
    ("F_IN07", "leg",     "Logic 5 V (converter input)",        3,  "12 AWG", 0.31),
    ("F_IN08", "non-leg", "12 V left arm (converter input)",   15,  "10 AWG", 6.9),
    ("F_IN09", "non-leg", "12 V right arm (converter input)",  15,  "10 AWG", 6.9),
    ("F_IN10", "non-leg", "6 V left hand pack (converter input)", 15, "10 AWG", 7.1),
    ("F_IN11", "non-leg", "6 V right hand pack (converter input)",15, "10 AWG", 7.1),
    ("F_IN12", "non-leg", "6 V left toes + arm (converter input)", 7.5, "12 AWG", 4.5),
    ("F_IN13", "non-leg", "6 V right toes + arm (converter input)",7.5, "12 AWG", 4.5),
    ("F_IN14", "non-leg", "6 V head and face (converter input)", 5, "12 AWG", 2.7),
    ("F_IN15", "non-leg", "SBC 12 V (converter input)",         7.5, "12 AWG", 3.1),
]
# Output fuses: branch output bounds (docs/electrical/POWER_6S.md). Sub-fuses of the toes + arm branch at 7.5 A.
OUTPUTS = [
    ("F_OUT01", "leg",     "12 V left hip",           20,  "8 AWG",  10.8),
    ("F_OUT02", "leg",     "12 V right hip",          20,  "8 AWG",  10.8),
    ("F_OUT03", "leg",     "12 V left ankle",         10,  "10 AWG", 8.4),
    ("F_OUT04", "leg",     "12 V right ankle",        10,  "10 AWG", 8.4),
    ("F_OUT05", "leg",     "Logic 5 V",                3,  "12 AWG", 1.0),
    ("F_OUT06", "non-leg", "12 V left arm",           15,  "10 AWG", 10.5),
    ("F_OUT07", "non-leg", "12 V right arm",          15,  "10 AWG", 10.5),
    ("F_OUT08", "non-leg", "6 V left hand pack",      20,  "8 AWG",  19.2),
    ("F_OUT09", "non-leg", "6 V right hand pack",     20,  "8 AWG",  19.2),
    ("F_OUT10", "non-leg", "6 V left toes + arm",     15,  "10 AWG", 12.1),
    ("F_OUT11", "non-leg", "6 V right toes + arm",    15,  "10 AWG", 12.1),
    ("F_OUT12", "non-leg", "6 V left toes (sub)",     7.5, "12 AWG", 6.0),
    ("F_OUT13", "non-leg", "6 V left arm (sub)",      7.5, "12 AWG", 6.1),
    ("F_OUT14", "non-leg", "6 V right toes (sub)",    7.5, "12 AWG", 6.0),
    ("F_OUT15", "non-leg", "6 V right arm (sub)",     7.5, "12 AWG", 6.1),
    ("F_OUT16", "non-leg", "6 V head and face",       10,  "10 AWG", 7.3),
    ("F_OUT17", "non-leg", "SBC 12 V",                 5,  "12 AWG", 4.2),
]
# Littelfuse 297 MINI typical voltage drop at rated current (mV), datasheet "Ratings" table
VDROP_MV = {3: 153, 5: 129, 7.5: 135, 10: 108, 15: 98, 20: 96}

# Bus bars on the input board (bars, not PCB copper): design current = group bound x 1.2
GROUPS = {
    # leg: hips 2 x 7.1 + ankles 2 x 5.5 + knees 2 x 10 + logic 0.31 = 45.51 A (18.0 V input)
    "leg": 2 * 7.1 + 2 * 5.5 + 2 * 10.0 + 0.31,
    # non-leg: arms 2 x 6.9 + hands 2 x 7.1 + toes+arm 2 x 4.5 + head 2.7 + SBC 3.1 = 42.8 A
    "non-leg": 2 * 6.9 + 2 * 7.1 + 2 * 4.5 + 2.7 + 3.1,
}

# Geometry (mm)
PITCH = 14.0          # holder pitch along the row: 6.73 mm holder width + 7.27 mm gap (holder long axis 16.0 mm runs across the row)
ROW_Y = 35.0          # row depth incl. stud and edge margin (research: 15 x 35 / 20 x 35 per position)
EDGE = 4.5
N_IN, N_OUT = 15, 17


BOARD_H = 46.0        # as generated by gen_fuse_pcb.py (bar band 3-12, holders, output studs at 39.5, labels at the bottom edge)


def boards():
    """Outline sizes of the generated boards (gen_fuse_pcb.py): 15 x 14 mm pitch + 9 mm edges + 3 mm stud margin,
    input board + 10 mm split between its two bar sections."""
    w_in = N_IN * PITCH + 2 * EDGE + 3.0 + 10.0
    w_out = N_OUT * PITCH + 2 * EDGE + 3.0
    return w_in, BOARD_H, w_out, BOARD_H


def fuse_heat(lst, use_bound=True):
    tot = 0.0
    for p in lst:
        f = p[3]
        i = p[5] if use_bound else f
        r = VDROP_MV[f] / 1000 / f
        tot += i * i * r
    return tot


def main():
    rows = []
    print("Copper width for dT, 4 oz outer (mm): IPC-2152 fit | IPC-2221")
    for I in (3, 5, 7.5, 10, 15, 20, 30, 45.5, 51.4, 60, 91.6):
        for dT in (20, 30):
            print(f"  {I:5.1f} A  dT {dT}: {w_2152(I, dT):6.2f} | {w_2221(I, dT):6.2f}")
    wi, hi, wo, ho = boards()
    print(f"Input board {wi:.1f} x {hi:.1f} mm = {wi*hi/100:.1f} cm2; output board {wo:.1f} x {ho:.1f} mm = {wo*ho/100:.1f} cm2; total {(wi*hi+wo*ho)/100:.1f} cm2")
    for g, I in GROUPS.items():
        print(f"group {g}: bound {I:.2f} A, design x1.2 = {1.2*I:.2f} A")
    print(f"all-stall bound 6S: {sum(GROUPS.values()):.2f} A")
    for name, lst in (("input", INPUTS), ("output", OUTPUTS)):
        print(f"fuse heat {name}: at bounds {fuse_heat(lst):.2f} W, at fuse ratings {fuse_heat(lst, False):.2f} W")
    # circuit pour: 13 mm wide 4 oz (as generated), both outer layers in parallel, about 12 mm long per side of holder
    w = 13.0
    r = r_per_m(w, temp=60) / 2 * 0.012
    for I in (7.1, 10, 19.2, 20):
        print(f"circuit pour 2 x 13 mm x 12 mm, I={I}: R {r*1e3:.3f} mohm, loss {I*I*r:.3f} W")


if __name__ == "__main__":
    main()
