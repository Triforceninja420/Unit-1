#!/usr/bin/env python3
"""Generate the Unit-1 fuse and distribution PCB KiCad project (text files, KiCad 6/7 format).

Boards (rear electronics pod, Craig 2026-12-09 11:56 PM PT; 32 positions after the 6S knee feeds):
  input board : 15 positions = 13 converter inputs + 2 AK45-10 knee feeds; two bar-fed positive buses
                (leg group 7, non-leg group 8), split so the group contactors isolate each group.
  output board: 17 positions, each with its own converter-side stud and load-side stud (nothing paralleled).
Holders: Keystone 3568 (KiCad library footprint, 4 pins, clip pitch 9.92 mm, body 16.0 x 6.73 mm).
Copper: 4 oz on both outer layers (approved spec).
Run: python3 hardware/fuse_pcb/gen_fuse_pcb.py   (writes the files next to itself)
"""
import os, uuid, json, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calc_fuse_pcb import INPUTS, OUTPUTS

HERE = os.path.dirname(os.path.abspath(__file__))
NS = uuid.UUID("6f1c2a52-7d1e-4c55-9a51-756e69743130")
def uid(*k): return str(uuid.uuid5(NS, "|".join(map(str, k))))

PITCH = 14.0
EDGE = 4.5
SPLIT = 10.0          # gap between the leg and non-leg bars on the input board
BOARD_H = 46.0
# y coordinates (mm from top edge)
Y_BAR = (3.0, 12.0)        # bus-bar landing band / input studs on the output board
Y_HOLD = 23.7              # holder centre: pins at y 18.74 and 28.66
Y_STUD = 39.5              # output studs (input board) / load studs (output board)
POUR_W = 13.0              # circuit pour width, centred on the holder
STUD_PAD, STUD_DRILL = 9.0, 4.3   # M4 clearance
MOUNT_DRILL = 3.2          # M3

LIB = open(os.path.join(HERE, "lib", "Fuseholder_Blade_Mini_Keystone_3568.kicad_mod")).read()

def holder_fp(ref, value, x, y, net1, net2, nets):
    """Embed the library footprint, rotated 90 deg so its long axis (clip-to-clip) runs along y."""
    s = LIB.replace("(module Fuseholder_Blade_Mini_Keystone_3568", f'(footprint "Unit1:Fuseholder_Blade_Mini_Keystone_3568"', 1)
    s = s.replace("(layer F.Cu) (tedit 5C39DE81)", "(layer F.Cu)", 1)
    # rotation: footprint placed at (x, y) with angle 90. In KiCad, positive angle is CCW; the local
    # coordinates are rotated. We instead pre-rotate the child coordinates by -90 (x, y) -> (y, -x)...
    # KiCad applies the footprint angle itself, so keep children as-is and add the angle on (at).
    s = s.replace("\n", f'\n  (at {x:.3f} {y:.3f} 270)\n', 1)
    s = s.replace("REF**", ref).replace('(fp_text value Fuseholder_Blade_Mini_Keystone_3568', f'(fp_text value "{value}"')
    out = []
    for line in s.splitlines():
        if line.strip().startswith("(pad 1 "):
            line = line.replace("(layers *.Cu *.Mask)", f'(layers *.Cu *.Mask) (net {nets[net1]} "{net1}")')
        elif line.strip().startswith("(pad 2 "):
            line = line.replace("(layers *.Cu *.Mask)", f'(layers *.Cu *.Mask) (net {nets[net2]} "{net2}")')
        if "(model " in line:
            break
        out.append(line)
    return "\n".join(out) + "\n)"

def rot_pt(px, py, angle):
    # KiCad footprint rotation: CCW for positive angle in a y-down coordinate system -> (x, y) -> (x cos + y sin, -x sin + y cos)
    import math
    a = math.radians(angle)
    return (px * math.cos(a) + py * math.sin(a), -px * math.sin(a) + py * math.cos(a))

def stud(ref, x, y, net, nets):
    n = f' (net {nets[net]} "{net}")' if net else ""
    return f'''  (footprint "Unit1:Stud_M4" (layer F.Cu)
    (at {x:.3f} {y:.3f})
    (attr through_hole exclude_from_pos_files)
    (fp_text reference "{ref}" (at 0 -6) (layer F.SilkS) (effects (font (size 1 1) (thickness 0.15))))
    (fp_text value "M4 stud" (at 0 6) (layer F.Fab) (effects (font (size 1 1) (thickness 0.15))))
    (fp_circle (center 0 0) (end {STUD_PAD/2+0.5:.2f} 0) (layer F.CrtYd) (width 0.05) (fill none))
    (pad 1 thru_hole circle (at 0 0) (size {STUD_PAD} {STUD_PAD}) (drill {STUD_DRILL}) (layers *.Cu *.Mask){n})
  )'''

def mount(ref, x, y):
    return f'''  (footprint "Unit1:Mount_M3" (layer F.Cu)
    (at {x:.3f} {y:.3f})
    (attr through_hole exclude_from_pos_files exclude_from_bom)
    (fp_text reference "{ref}" (at 0 0) (layer F.SilkS) (hide yes) (effects (font (size 1 1) (thickness 0.15))))
    (fp_text value "M3" (at 0 0) (layer F.Fab) (hide yes) (effects (font (size 1 1) (thickness 0.15))))
    (pad "" np_thru_hole circle (at 0 0) (size {MOUNT_DRILL} {MOUNT_DRILL}) (drill {MOUNT_DRILL}) (layers *.Cu *.Mask))
  )'''

def text(t, x, y, layer="F.SilkS", size=1.2):
    return f'  (gr_text "{t}" (at {x:.2f} {y:.2f}) (layer {layer}) (effects (font (size {size} {size}) (thickness 0.2))))'

def line(x1, y1, x2, y2, layer="Edge.Cuts"):
    return f'  (gr_line (start {x1:.2f} {y1:.2f}) (end {x2:.2f} {y2:.2f}) (layer {layer}) (width 0.1))'

def zone(net, nets, layer, pts, name):
    p = " ".join(f"(xy {x:.2f} {y:.2f})" for x, y in pts)
    return f'''  (zone (net {nets[net]}) (net_name "{net}") (layer "{layer}") (name "{name}") (hatch edge 0.5)
    (connect_pads yes (clearance 0.5))
    (min_thickness 0.25) (filled_areas_thickness no)
    (fill yes (thermal_gap 0.5) (thermal_bridge_width 0.5))
    (polygon (pts {p}))
  )'''

def header(title):
    return f'''(kicad_pcb (version 20221018) (generator pcbnew)
  (general (thickness 1.6))
  (paper "A3")
  (title_block (title "{title}") (company "Unit-1") (comment 1 "4 oz Cu both outer layers; generated by hardware/fuse_pcb/gen_fuse_pcb.py"))
  (layers
    (0 "F.Cu" signal)
    (31 "B.Cu" signal)
    (36 "B.SilkS" user "B.Silkscreen")
    (37 "F.SilkS" user "F.Silkscreen")
    (38 "B.Mask" user)
    (39 "F.Mask" user)
    (44 "Edge.Cuts" user)
    (46 "B.CrtYd" user "B.Courtyard")
    (47 "F.CrtYd" user "F.Courtyard")
    (48 "B.Fab" user)
    (49 "F.Fab" user)
  )
  (setup
    (pad_to_mask_clearance 0)
    (stackup
      (layer "F.SilkS" (type "Top Silk Screen"))
      (layer "F.Mask" (type "Top Solder Mask") (thickness 0.01))
      (layer "F.Cu" (type "copper") (thickness 0.1397))
      (layer "dielectric 1" (type "core") (thickness 1.3) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
      (layer "B.Cu" (type "copper") (thickness 0.1397))
      (layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01))
      (layer "B.SilkS" (type "Bottom Silk Screen"))
      (copper_finish "None")
      (dielectric_constraints no)
    )
  )
'''

def input_positions():
    xs, x = [], EDGE + PITCH / 2
    for i, p in enumerate(INPUTS):
        if i == 7:
            x += SPLIT
        xs.append(x)
        x += PITCH
    W = x - PITCH + PITCH / 2 + EDGE + 3.0
    return xs, W

def output_positions():
    xs, x = [], EDGE + PITCH / 2
    for p in OUTPUTS:
        xs.append(x)
        x += PITCH
    W = x - PITCH + PITCH / 2 + EDGE + 3.0
    return xs, W

def build_input():
    xs, W = input_positions()
    nets = {"": 0}
    names = ["LEG_BUS", "NONLEG_BUS"] + [f"{p[0]}_OUT" for p in INPUTS]
    for i, n in enumerate(names, 1):
        nets[n] = i
    o = [header("Unit-1 input fuse board: 15 mini-blade positions (13 converter inputs + 2 AK45-10 knee feeds)")]
    o.append('  (net 0 "")')
    for n in names:
        o.append(f'  (net {nets[n]} "{n}")')
    for (x1, y1, x2, y2) in ((0, 0, W, 0), (W, 0, W, BOARD_H), (W, BOARD_H, 0, BOARD_H), (0, BOARD_H, 0, 0)):
        o.append(line(x1, y1, x2, y2))
    # bars
    split_x = (xs[6] + xs[7]) / 2
    bars = {"leg": (EDGE, split_x - 1.5), "non-leg": (split_x + 1.5, W - EDGE)}
    for grp, (a, b) in bars.items():
        net = "LEG_BUS" if grp == "leg" else "NONLEG_BUS"
        for L in ("F.Cu", "B.Cu"):
            o.append(zone(net, nets, L, [(a, Y_BAR[0]), (b, Y_BAR[0]), (b, Y_BAR[1]), (a, Y_BAR[1])], f"{net}_bar_{L}"))
        o.append(text(f"{net} (bar-fed)", (a + b) / 2, (Y_BAR[0] + Y_BAR[1]) / 2))
    # bar feed studs: 2 per bar at the outer ends
    o.append(stud("J_LEG_A", split_x - 1.5 - 5.5, (Y_BAR[0] + Y_BAR[1]) / 2, "LEG_BUS", nets))
    o.append(stud("J_NLG_A", split_x + 1.5 + 5.5, (Y_BAR[0] + Y_BAR[1]) / 2, "NONLEG_BUS", nets))
    for i, (p, x) in enumerate(zip(INPUTS, xs), 1):
        bus = "LEG_BUS" if p[1] == "leg" else "NONLEG_BUS"
        out = f"{p[0]}_OUT"
        # holder centre: local (4.96, 1.7) is the body centre; with angle 90 it maps to (1.7, -4.96)
        cx, cy = rot_pt(4.96, 1.7, 270)
        o.append(holder_fp(p[0], f"{p[3]:g}A {p[2]}", x - cx, Y_HOLD - cy, bus, out, nets))
        for L in ("F.Cu", "B.Cu"):
            o.append(zone(bus, nets, L, [(x - POUR_W / 2, Y_BAR[1]), (x + POUR_W / 2, Y_BAR[1]), (x + POUR_W / 2, Y_HOLD), (x - POUR_W / 2, Y_HOLD)], f"{p[0]}_in_{L}"))
            o.append(zone(out, nets, L, [(x - POUR_W / 2, Y_HOLD), (x + POUR_W / 2, Y_HOLD), (x + POUR_W / 2, Y_STUD + 4), (x - POUR_W / 2, Y_STUD + 4)], f"{p[0]}_out_{L}"))
        o.append(stud(p[0].replace("F_", "J_"), x, Y_STUD, out, nets))
        o.append(text(f"{p[0]} {p[3]:g}A", x, BOARD_H - 1.8, size=1.0))
    for k, (mx, my) in enumerate(((3, 3), (W - 3, 3), (3, BOARD_H - 3), (W - 3, BOARD_H - 3)), 1):
        o.append(mount(f"H{k}", mx, my))
    o.append(")")
    return "\n".join(o) + "\n", W, nets

def build_output():
    xs, W = output_positions()
    nets = {"": 0}
    names = []
    for p in OUTPUTS:
        names += [f"{p[0]}_IN", f"{p[0]}_OUT"]
    for i, n in enumerate(names, 1):
        nets[n] = i
    o = [header("Unit-1 output fuse board: 17 mini-blade positions, one isolated feed per circuit")]
    o.append('  (net 0 "")')
    for n in names:
        o.append(f'  (net {nets[n]} "{n}")')
    for (x1, y1, x2, y2) in ((0, 0, W, 0), (W, 0, W, BOARD_H), (W, BOARD_H, 0, BOARD_H), (0, BOARD_H, 0, 0)):
        o.append(line(x1, y1, x2, y2))
    for p, x in zip(OUTPUTS, xs):
        inn, out = f"{p[0]}_IN", f"{p[0]}_OUT"
        cx, cy = rot_pt(4.96, 1.7, 270)
        o.append(holder_fp(p[0], f"{p[3]:g}A {p[2]}", x - cx, Y_HOLD - cy, inn, out, nets))
        for L in ("F.Cu", "B.Cu"):
            o.append(zone(inn, nets, L, [(x - POUR_W / 2, Y_BAR[0]), (x + POUR_W / 2, Y_BAR[0]), (x + POUR_W / 2, Y_HOLD), (x - POUR_W / 2, Y_HOLD)], f"{p[0]}_in_{L}"))
            o.append(zone(out, nets, L, [(x - POUR_W / 2, Y_HOLD), (x + POUR_W / 2, Y_HOLD), (x + POUR_W / 2, Y_STUD + 4), (x - POUR_W / 2, Y_STUD + 4)], f"{p[0]}_out_{L}"))
        o.append(stud(p[0].replace("F_", "J_") + "_IN", x, (Y_BAR[0] + Y_BAR[1]) / 2 + 1.0, inn, nets))
        o.append(stud(p[0].replace("F_", "J_") + "_OUT", x, Y_STUD, out, nets))
        o.append(text(f"{p[0]} {p[3]:g}A", x, BOARD_H - 1.8, size=1.0))
    for k, (mx, my) in enumerate(((3, 3), (W - 3, 3), (3, BOARD_H - 3), (W - 3, BOARD_H - 3)), 1):
        o.append(mount(f"H{k}", mx, my))
    o.append(")")
    return "\n".join(o) + "\n", W, nets

def project():
    return json.dumps({"meta": {"filename": "fuse_pcb.kicad_pro", "version": 1},
                       "text_variables": {"COPPER": "4 oz outer layers", "POSITIONS": "32 (15 input + 17 output)"}}, indent=2) + "\n"

if __name__ == "__main__":
    a, wa, _ = build_input()
    b, wb, _ = build_output()
    open(os.path.join(HERE, "input_fuse_board.kicad_pcb"), "w").write(a)
    open(os.path.join(HERE, "output_fuse_board.kicad_pcb"), "w").write(b)
    open(os.path.join(HERE, "fuse_pcb.kicad_pro"), "w").write(project())
    print(f"input board {wa:.1f} x {BOARD_H:.1f} mm = {wa*BOARD_H/100:.1f} cm2")
    print(f"output board {wb:.1f} x {BOARD_H:.1f} mm = {wb*BOARD_H/100:.1f} cm2")
    print(f"total {(wa+wb)*0 + (wa*BOARD_H + wb*BOARD_H)/100:.1f} cm2")
