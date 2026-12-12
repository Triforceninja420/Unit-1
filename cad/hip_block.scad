// Unit-1: Hip block, AK45-10 hip pitch redraw (2026-12-11; DECISIONS 2026-12-11 9:59 PM PT pick A, OPEN_FLAGS E114 item 2).
// Hip yaw XM430-W350-T + hip roll XM540-W270-T (both unchanged) + hip pitch CubeMars AK45-10 V3.0 KV75 (replaces the
// Dynamixel MX-64AT pocket) at all six sizes. Units: mm. Design notes, changes and the fabricator list:
// docs/mechanical/HIP_BLOCK_AK45.md.
//
// Usage: openscad -D 'variant="S"' -D 'part="block"' -o hip_block.stl cad/hip_block.scad
//   variant: "S", "HD-S", "M", "HD-M", "L", "HD" (the AK_V table of cad/ak45_knee_lib.scad)
//   part:    "block"    the printed block (default; Tough 2000, SLA)
//            "plate"    the 6061-T6 floor plate with its pivot hub (machined; fabricator)
//            "assembly" block + plate + motor and servo envelopes (reference render, not a print)
//
// Motor numbers are NOT new: every AK45-10 dimension below is the ak_* constant of cad/ak45_knee_lib.scad, read from the
// CubeMars "AK45-10 V3.0 KV75" 2D drawing (Rev A) and spec table, https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html
// (downloaded 2026-12-09): body diameter 53 +/- 0.15, length 45.2 +/- 0.3 with the output boss; rotor boss diameter 37, 1 mm proud,
// 3 x M2.5 x 6 deep on a 27 PCD (output); rear face 4 x M2.5 x 5 deep on a 47 PCD; XT30PW(2+2)-M power + CAN plug on the cylinder at the
// rear end, its axial position 5.8-13.6 mm from the rear face SCALED OFF THE DRAWING (ESTIMATE). The pilot bore (53.5), the cup wall
// rule (3.4 x s x k), the 0.5 mm rim set-back, the 5 mm floor plate and the 14 mm plug window are the knee block's rules, reused.
// Servo pockets: cad/dxl_servos.scad (ROBOTIS e-Manual envelopes), exactly as the previous block.
//
// LAYOUT (block frame, the same frame as cad/servo_cluster.scad): X = block width = the hip pitch axis (lateral), Y = depth (pockets open at
// +Y, a cover plate closes them, not drawn), Z = the stack. z 0..88.0: the yaw (XM430) and roll (XM540) pockets of the previous block at
// the same Z and Y positions, centred in X as before. Above them the hip pitch cup: a bored cylinder along X, the bore tangent to the stack
// top, so the 3.0 mm roof of the roll pocket is the floor under the motor. Motor frame m (cad/ak45_knee_lib.scad x, 0 at the rotor boss
// face) maps to block x = m - 1.5: the printed cup runs m 1.5..50.2 (0.5 mm behind the stator face to the outer face of the floor plate),
// the plate sits in the end of the bore (m 45.2..50.2), the rotor boss stands 1.5 mm beyond the block's -X face. The thigh yoke (cheek A
// on the 27 PCD rotor pattern, cheek B on the plate hub, knee-yoke pattern) is NOT drawn. Axles of yaw and roll, links and the pelvis
// interface are not drawn (as before).
// Previous block (MX-64AT pitch, one size): 47.2 x 65.1 x 132.5 mm, 140.581 cm3 (docs/parts/PRINT_MANIFEST.md).

variant = "S";
part = "block";

include <servo_cluster.scad>
include <ak45_knee_lib.scad>

hb_wall = dxl_wall;                                        // 3.0, the previous block's pocket wall
hb_pw   = [pocket_w(xm430_w), pocket_w(xm540_w)];          // 29.5, 34.5 (yaw, roll)
hb_ph   = [pocket_h(xm430_h), pocket_h(xm540_h)];          // 47.5, 59.5
hb_dz   = [xm430_d + 0.5, xm540_d + 0.5];                  // 34.5, 44.5
hb_zs   = [hb_wall, 2 * hb_wall + hb_dz[0]];               // 3.0, 40.5 (unchanged)
hb_Dst  = hb_dz[0] + hb_dz[1] + 3 * hb_wall;               // 88.0: top of the yaw + roll stack
hb_Rb   = ak_Rb;                                           // cup outer radius: 53.5 / 2 + 3.4 s k
hb_W    = ak_xmed - ak_xrim;                               // 48.7: cup length along the pitch axis (knee rule)
hb_L    = max(hb_ph[1] + hb_wall, 2 * hb_Rb);              // 62.5, or the cup diameter where that is larger
hb_yc   = hb_L / 2;                                        // pitch axis, Y
hb_zc   = hb_Dst + ak_bore / 2;                            // pitch axis, Z (bore tangent to the stack top)
hb_D    = hb_zc + hb_Rb;                                   // overall stack height
hb_xoff = -ak_xrim;                                        // block x = motor m + hb_xoff
hb_win_x0 = ak_win_x0 + hb_xoff;                           // plug window (knee rule: plug span +/- 2.0 mm), block x
hb_win_x1 = ak_win_x1 + hb_xoff;
hb_xpl  = ak_xmid_pl + hb_xoff;                            // floor-plate mid-plane, block x (radial screws)
hb_scr_phi = [30, 90, 150];                                // radial plate screws, deg from +Y toward +Z (upper half; the stack is below)
hb_hub_l  = 6.5;                                           // plate hub for the yoke's cheek B (the knee S hub), Jade's call
hb_hub_od = ak_pin + 4.0;

assert(ak_wall >= 3.0, "cup wall under 3 mm");
assert(hb_zc - ak_bore / 2 - (hb_zs[1] + hb_dz[1]) >= 3.0, "floor between the roll pocket and the motor under 3 mm");
assert(hb_win_x1 < hb_W - ak_tp, "plug window runs into the floor-plate seat");
assert(hb_L >= 2 * hb_Rb && hb_L >= hb_ph[1] + hb_wall, "depth too small");

echo(str("HIP_BLOCK ", variant, " W=", hb_W, " L=", hb_L, " D=", hb_D, " Rb=", hb_Rb, " cup_wall=", ak_wall,
         " axis_y=", hb_yc, " axis_z=", hb_zc, " axis_to_top=", hb_Rb, " win_x=", hb_win_x0, "..", hb_win_x1));

module hb_xcyl(x0, x1, d) { translate([x0, hb_yc, hb_zc]) rotate([0, 90, 0]) cylinder(d = d, h = x1 - x0); }
module hb_radial(phi) { translate([hb_xpl, hb_yc, hb_zc]) rotate([phi, 0, 0]) rotate([0, 0, 0]) children(); }   // local +Y = radial out

module hip_block() {
    difference() {
        union() {
            rblock(hb_W, hb_L, hb_Dst, cluster_r);                                        // yaw + roll stack
            translate([0, hb_yc - hb_Rb, hb_Dst - 1]) rblock(hb_W, 2 * hb_Rb, hb_zc - hb_Dst + 1, cluster_r);   // saddle
            hb_xcyl(0, hb_W, 2 * hb_Rb);                                                  // pitch cup
        }
        for (i = [0 : 1]) translate([(hb_W - hb_pw[i]) / 2, hb_wall, hb_zs[i]]) cube([hb_pw[i], hb_L + 1, hb_dz[i]]);
        hb_xcyl(-1, hb_W + 1, ak_bore);                                                   // pilot bore, through (plate closes the +X end)
        translate([hb_win_x0, hb_yc, hb_zc - ak_win_w / 2]) cube([hb_win_x1 - hb_win_x0, hb_L, ak_win_w]);   // XT30 plug window, toward +Y
        for (p = hb_scr_phi) hb_radial(p) rotate([-90, 0, 0]) {                           // 3 x M2.5 radial, countersunk, into the plate rim
            cylinder(d = 2.9, h = hb_Rb + 1);
            translate([0, 0, hb_Rb - 1.5]) cylinder(d1 = 2.9, d2 = 5.9, h = 1.51);
        }
    }
}

module hip_plate() {   // 6061-T6, sits in the end of the bore; 4 x M2.5 into the motor's rear face (47 PCD), 3 radial M2.5 from the cup
    difference() {
        union() {
            hb_xcyl(hb_W - ak_tp, hb_W, ak_bore - 0.2);
            hb_xcyl(hb_W - 0.01, hb_W + hb_hub_l, hb_hub_od);
        }
        hb_xcyl(hb_W - ak_tp - 1, hb_W + hb_hub_l + 1, ak_pin + 0.05);                   // pivot tube bore (tube, glued; knee pattern)
        for (a = [45, 135, 225, 315]) translate([0, ak_rear_pcd / 2 * cos(a), ak_rear_pcd / 2 * sin(a)]) {
            hb_xcyl(hb_W - ak_tp - 1, hb_W + 1, 2.7);
            hb_xcyl(hb_W - 2.6, hb_W + 1, 5.0);                                           // head counterbore
        }
        for (p = hb_scr_phi) hb_radial(p) rotate([-90, 0, 0]) translate([0, 0, ak_bore / 2 - 6]) cylinder(d = 2.05, h = 7);   // M2.5 tap
    }
}

if (part == "block") hip_block();
else if (part == "plate") hip_plate();
else if (part == "assembly") {
    hip_block();
    color("silver") hip_plate();
    color("dimgray") translate([hb_xoff, hb_yc, hb_zc]) rotate([ak_plug_psi, 0, 0]) ak_motor();   // plug clocked to +Y (psi 0)
    for (i = [0 : 1]) color("black")
        translate([(hb_W - hb_pw[i]) / 2 + dxl_clearance, hb_wall + dxl_clearance, hb_zs[i]])
            cube([[xm430_w, xm540_w][i], [xm430_h, xm540_h][i], [xm430_d, xm540_d][i]]);
}
