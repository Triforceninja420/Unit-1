// Unit-1: printable vertical standing dock (SYSTEMS_SPEC.md section 1). Units: mm.
// Unit-1 stands on the base with its feet in the two locating recesses; the spine contact head
// meets the back of the torso. Spring contacts sit in the robot's spine; the dock carries flat
// target pads (copper tape or PCB pads, part TBD) on the head face, two per polarity, and two
// alignment magnets of opposite polarity. An IR beacon (parts TBD) sits at the top of the column.
// Printed FDM in PETG (not load-critical; the part is too tall for the Form-class SLA volume):
// base plate, contact head and column sections each fit a 220 x 220 x 250 mm build volume;
// column sections join on two 6 mm dowels each.
//
// openscad -D 'variant="M"' -D 'part="assembly"' -o dock_M.stl dock.scad
// part: "assembly" (render check), "base", "head", "column" with seg = 0, 1, ...
variant = "S";
part    = "assembly";
seg     = 0;
$fn = 40;

// [name, height mm] as in unit1_master.scad / sim/variants.py
DOCK_VARIANTS = [["S", 449], ["M", 516], ["L", 584], ["HD", 584], ["HD-S", 483], ["HD-M", 550]];
H = DOCK_VARIANTS[search([variant], DOCK_VARIANTS)[0]][1];

// Body ratios (Drillis & Contini 1966 via Winter, Fig. 4.1): foot length 0.152 H, foot width
// 0.055 H, hip width 0.191 H, hip height 0.530 H, shoulder height 0.818 H.
foot_l      = 0.152 * H;
foot_w      = 0.055 * H;
hip_w       = 0.191 * H;
contact_z   = (0.530 + 0.818) / 2 * H;   // mid-torso, back
plate_t     = 8.0;
plate_w     = min(219, hip_w + foot_w + 60);
plate_d     = 160.0;
recess_d    = 2.0;                       // foot recess depth
recess_clr  = 3.0;                       // per side
col_w       = 40.0;
col_d       = 30.0;
col_y       = plate_d - col_d - 5;       // column near the back edge
head_w      = 70.0;
head_h      = 50.0;
head_d      = 25.0;
pad_pitch   = 12.0;                      // contact pad spacing
pad_w       = 8.0;                       // pad recess (8 x 8 x 0.6 mm), pads part TBD
mag_dia     = 6.6;                       // D42-class 1/4 x 1/8 in magnet + 0.25 clearance (assumed)
mag_depth   = 3.3;
ir_dia      = 5.2;                       // 5 mm IR LED bores x 3, parts TBD
dowel_dia   = 6.2;
dowel_len   = 10.0;
cable_dia   = 8.0;
seg_max     = 200.0;                     // column section length, fits 250 mm Z on its side
col_h       = contact_z - plate_t + head_h/2 + 40;   // top 40 mm above the head for the IR beacon
n_seg       = ceil(col_h / seg_max);
seg_len     = col_h / n_seg;

assert(plate_w <= 220 && plate_d <= 220, "base plate exceeds the 220 mm bed");
assert(seg_len <= 220, "column section exceeds the build volume");
echo(str("DOCK ", variant, " H=", H, " contact_z=", contact_z, " column=", col_h, " sections=", n_seg,
         " x ", seg_len, " plate=", plate_w, "x", plate_d));

module base() {
    difference() {
        translate([-plate_w/2, 0, 0]) cube([plate_w, plate_d, plate_t]);
        for (sx = [-1, 1])
            translate([sx*hip_w/2 - foot_w/2 - recess_clr, 20, plate_t - recess_d])
                cube([foot_w + 2*recess_clr, foot_l + 2*recess_clr, recess_d + 1]);
        // column socket
        translate([-col_w/2 - 0.2, col_y - 0.2, 2]) cube([col_w + 0.4, col_d + 0.4, plate_t]);
        // cable exit under the plate
        translate([0, col_y + col_d/2, -1]) cylinder(d=cable_dia, h=plate_t + 2);
        translate([-cable_dia/2, col_y, -1]) cube([cable_dia, col_d/2 + 1, 3]);
    }
}

module column_full() {
    difference() {
        translate([-col_w/2, col_y, 2.2]) cube([col_w, col_d, col_h - 0.2]);
        translate([0, col_y + col_d/2, 0]) cylinder(d=cable_dia, h=col_h + 10);
        // IR beacon bores, front face, fanned
        for (a = [-30, 0, 30])
            translate([0, col_y, 2 + col_h - 20]) rotate([0, 0, a]) rotate([90, 0, 0])
                cylinder(d=ir_dia, h=col_d, center=true);
    }
}

module column_seg(i) {
    z0 = 2 + i*seg_len;
    difference() {
        intersection() {
            column_full();
            translate([-100, -1, z0]) cube([200, plate_d + 2, seg_len]);
        }
        for (sx = [-1, 1]) {
            if (i > 0) translate([sx*12, col_y + col_d/2, z0 - 0.01]) cylinder(d=dowel_dia, h=dowel_len);
            if (i < n_seg - 1) translate([sx*12, col_y + col_d/2, z0 + seg_len - dowel_len + 0.01]) cylinder(d=dowel_dia, h=dowel_len);
        }
    }
}

module head() {
    difference() {
        // lead-in: the front face is chamfered so the back of the torso centers on it
        hull() {
            translate([-head_w/2, col_y - head_d, contact_z - head_h/2]) cube([head_w, 1, head_h]);
            translate([-head_w/2, col_y, contact_z - head_h/2]) cube([head_w, 1, head_h]);   // 1 mm into the column, glued
        }
        for (sx = [-1.5, -0.5, 0.5, 1.5])
            translate([sx*pad_pitch - pad_w/2, col_y - head_d - 0.01, contact_z - pad_w/2]) cube([pad_w, 0.6, pad_w]);
        for (sx = [-1, 1])
            translate([sx*(head_w/2 - 8), col_y - head_d - 0.01, contact_z]) rotate([-90, 0, 0]) cylinder(d=mag_dia, h=mag_depth);
        // pad wires through the head into the column cable channel
        translate([0, col_y - head_d + 2, contact_z]) rotate([-90, 0, 0]) cylinder(d=cable_dia/2, h=head_d + col_d/2);
    }
}

if (part == "assembly") { base(); column_full(); head(); }   // sections drawn whole for the render check
else if (part == "base") base();
else if (part == "head") head();
else if (part == "column") column_seg(seg);
