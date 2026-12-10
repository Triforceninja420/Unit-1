#!/usr/bin/env python3
"""Schematics for the Unit-1 fuse boards: input board (15 positions, two bar-fed buses) and output board (17 isolated circuits)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ksym import Sch
from calc_fuse_pcb import INPUTS, OUTPUTS

FP_H = "Unit1:Fuseholder_Blade_Mini_Keystone_3568"
FP_S = "Unit1:Stud_M4"

def input_sch():
    s = Sch("Unit-1 input fuse board: 15 mini-blade positions (13 converter inputs + 2 AK45-10 knee feeds)", "A2")
    s.text("Input fuse board, rear electronics pod. Two bar-fed positive buses: LEG_BUS (leg-group EV100 output, 7 positions) and NONLEG_BUS (non-leg-group EV100 output, 8 positions).", 20, 15)
    s.text("Returns go to the main negative bus bar (not on this board). Fuse values unchanged from docs/overview/SYSTEMS_SPEC.md section 11 and docs/electrical/POWER_6S.md section 4.", 20, 20)
    x0, dx = 30.48, 33.02
    ybar = 40
    yfuse = 60
    # bars as wires
    split = 7
    xs = [x0 + i * dx for i in range(15)]
    s.bus(ybar, xs[0] - 10.16, xs[:split], xs[split - 1] + 7.62)
    s.bus(ybar, xs[split] - 7.62, xs[split:], xs[-1] + 10.16)
    s.label("LEG_BUS", xs[0] - 10.16, ybar, 180)
    s.label("NONLEG_BUS", xs[-1] + 10.16, ybar, 0)
    # feed studs at the outer ends of each bar: connector pin is 5.08 left of its origin
    s.sym("Connector_Generic", "Conn_01x01", "J_LEG_A", "leg-group feed stud M4", xs[0] - 10.16 + 5.08, ybar + 12.7)
    s.wire(xs[0] - 10.16, ybar + 12.7, xs[0] - 10.16, ybar)
    s.sym("Connector_Generic", "Conn_01x01", "J_NLG_A", "non-leg-group feed stud M4", xs[-1] + 10.16 + 5.08, ybar + 12.7)
    s.wire(xs[-1] + 10.16, ybar + 12.7, xs[-1] + 10.16, ybar)
    for i, (p, x) in enumerate(zip(INPUTS, xs)):
        ref, grp, desc, fuse, wire, bound = p
        s.wire(x, ybar, x, yfuse - 3.81)
        s.junction(x, ybar)
        s.sym("Device", "Fuse", ref, f"{fuse:g} A MINI", x, yfuse, footprint=FP_H)
        s.wire(x, yfuse + 3.81, x, yfuse + 15)
        s.sym("Connector_Generic", "Conn_01x01", ref.replace("F_", "J_"), f"{desc} ({wire})", x + 5.08, yfuse + 15, footprint=FP_S)
        s.label(ref.replace("F_", "") + "_OUT", x, yfuse + 9)
    return s.dumps()

def output_sch():
    s = Sch("Unit-1 output fuse board: 17 mini-blade positions, one isolated feed per circuit", "A2")
    s.text("Output fuse board, rear electronics pod. Each circuit has its own converter-side stud (top) and load-side stud (bottom); no output circuit shares copper with another.", 20, 15)
    s.text("The 6 V toes + arm branches: F_OUT10/11 (15 A) then sub-fuses F_OUT12/13 and F_OUT14/15 (7.5 A) to toes and to arm, as in docs/overview/SYSTEMS_SPEC.md section 11.", 20, 20)
    x0, dx = 30.48, 30.48
    for i, p in enumerate(OUTPUTS):
        ref, grp, desc, fuse, wire, bound = p
        x = x0 + i * dx
        s.sym("Connector_Generic", "Conn_01x01", ref.replace("F_", "J_") + "_IN", f"{desc} converter side", x + 5.08, 40, footprint=FP_S)
        s.wire(x, 40, x, 56.19)
        s.label(ref.replace("F_", "") + "_IN", x, 48.26, 0)
        s.sym("Device", "Fuse", ref, f"{fuse:g} A MINI", x, 60, footprint=FP_H)
        s.wire(x, 63.81, x, 80)
        s.label(ref.replace("F_", "") + "_OUT", x, 71.12, 0)
        s.sym("Connector_Generic", "Conn_01x01", ref.replace("F_", "J_") + "_OUT", f"{desc} load side ({wire})", x + 5.08, 80, footprint=FP_S)
        s.text(f"{grp}", x - 3, 90, 1.27)
    return s.dumps()

if __name__ == "__main__":
    open(os.path.join(HERE, "input_fuse_board.kicad_sch"), "w").write(input_sch())
    open(os.path.join(HERE, "output_fuse_board.kicad_sch"), "w").write(output_sch())
    print("ok")
