// Unit-1: printable vertical standing dock (SYSTEMS_SPEC.md section 1, docs/electrical/CHARGING_DOCK.md). Units: mm.
// Unit-1 stands on the base with its feet in the two locating recesses; the contact head meets the
// REAR FACE OF THE ELECTRONICS POD (Jade's call for Craig's review, 2026-12-10 1:21 AM PT: the contacts move
// from the spine to the pod's rear face, since the pod now covers the back). Spring contacts (3 + 3 power, 2 sense)
// sit in the pod's rear face; the dock carries flat target pads (copper tape or PCB pads, part TBD) on the head
// face: one 16 x 12 mm pad per power polarity (three contacts at 2.54 mm pitch land on it), two 10 x 12 mm sense
// pads, two alignment magnets of opposite polarity and two tapered guide pins that enter sockets in the pod face.
// An IR beacon (parts TBD) sits at the top of the column. The head face is pod_x behind the ankle axis, where
// pod_x = pelvis bay back wall + grown-pod depth with the second contactor - the ankle setback (bom/dock_study.py; S, HD-S and M use the 536 cm3 bank cap).
// The base is two sections (front with the foot recesses, rear with the column) because the pod pushes the column
// back past the 220 mm print bed.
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
// ankle axis to the pod's rear face, mm = pelvis-bay back wall + pod depth WITH the second series contactor - the ankle's 15 s setback behind the hip axis
// (bom/dock_study.py geometry(), docs/electrical/CONTACTOR_FIT.md; ESTIMATE: the pod has no CAD yet; checked by test/electrical/test_dock.py)
POD_X = [["S", 138.0], ["M", 118.3], ["L", 97.8], ["HD", 98.8], ["HD-S", 112.0], ["HD-M", 97.1]];
pod_x = POD_X[search([variant], POD_X)[0]][1];

// Body ratios (Drillis & Contini 1966 via Winter, Fig. 4.1): foot length 0.152 H, foot width
// 0.055 H, hip width 0.191 H, hip height 0.530 H, shoulder height 0.818 H.
foot_l      = 0.152 * H;
foot_w      = 0.055 * H;
hip_w       = 0.191 * H;
heel_back   = 0.20 * foot_l;             // ankle axis to the heel (sim/joint_stops.py layout 'heel')
contact_z   = (0.530 + 0.818) / 2 * H;   // mid-torso, back: 0.144 H above the hip axis, inside the pod's rear face at every size
plate_t     = 8.0;
plate_w     = min(219, hip_w + foot_w + 60);
recess_y0   = 20.0;                      // front of the foot recess
recess_d    = 2.0;                       // foot recess depth
recess_clr  = 3.0;                       // per side
col_w       = 40.0;
col_d       = 30.0;
head_w      = 90.0;
head_h      = 50.0;
head_d      = 25.0;
// target pads on the head face: [-V, S1, S2, +V] across, 4 mm gaps; the power pads take three 2.54 mm pitch contacts each
pad_pwr_w   = 16.0;
pad_sns_w   = 10.0;
pad_h       = 12.0;
pad_gap     = 4.0;
pad_x       = [-(pad_gap*1.5 + pad_sns_w + pad_pwr_w/2), -(pad_gap/2 + pad_sns_w/2), (pad_gap/2 + pad_sns_w/2), (pad_gap*1.5 + pad_sns_w + pad_pwr_w/2)];
pad_w       = [pad_pwr_w, pad_sns_w, pad_sns_w, pad_pwr_w];
row_w       = 2*pad_pwr_w + 2*pad_sns_w + 3*pad_gap;      // 64 mm
mag_x       = row_w/2 + 5.5;                              // magnet centres, clear of the pads
mag_dia     = 6.6;                       // D42-class 1/4 x 1/8 in magnet + 0.25 clearance (assumed)
mag_depth   = 3.3;
pin_x       = 40.0;                      // guide pins at +-40 mm, 16 mm above the pad row
pin_z       = 16.0;
pin_dia     = 5.0;
pin_len     = 8.0;
ir_dia      = 5.2;                       // 5 mm IR LED bores x 3, parts TBD
dowel_dia   = 6.2;
dowel_len   = 10.0;
cable_dia   = 8.0;
seg_max     = 200.0;                     // column section length, fits 250 mm Z on its side

// positions behind the front edge of the base: toes at the front of the recess, heel at its back
ankle_y     = recess_y0 + recess_clr + foot_l - heel_back;
head_y      = ankle_y + pod_x;                  // head face = the pod's rear face
col_y       = head_y + head_d;
plate_d     = col_y + col_d + 5;
split_y     = 130.0;                            // seam between the front and rear base sections
col_h       = contact_z - plate_t + head_h/2 + 40;   // top 40 mm above the head for the IR beacon
n_seg       = ceil(col_h / seg_max);
seg_len     = col_h / n_seg;

assert(plate_w <= 220 && split_y <= 220 && plate_d - split_y <= 220, "a base section exceeds the 220 mm bed");
assert(plate_d <= 300, "base deeper than expected");
assert(seg_len <= 220, "column section exceeds the build volume");
echo(str("DOCK ", variant, " H=", H, " contact_z=", contact_z, " column=", col_h, " sections=", n_seg,
         " x ", seg_len, " pod_x=", pod_x, " head_y=", head_y, " plate=", plate_w, "x", plate_d, " seam=", split_y));

module base_full() {
    difference() {
        translate([-plate_w/2, 0, 0]) cube([plate_w, plate_d, plate_t]);
        for (sx = [-1, 1])
            translate([sx*hip_w/2 - foot_w/2 - recess_clr, recess_y0, plate_t - recess_d])
                cube([foot_w + 2*recess_clr, foot_l + 2*recess_clr, recess_d + 1]);
        // column socket
        translate([-col_w/2 - 0.2, col_y - 0.2, 2]) cube([col_w + 0.4, col_d + 0.4, plate_t]);
        // cable exit under the plate
        translate([0, col_y + col_d/2, -1]) cylinder(d=cable_dia, h=plate_t + 2);
        translate([-cable_dia/2, col_y, -1]) cube([cable_dia, col_d/2 + 1, 3]);
        // seam dowels, three across
        for (sx = [-1, 0, 1])
            translate([sx*plate_w/3, split_y, plate_t/2]) rotate([90, 0, 0]) cylinder(d=dowel_dia, h=2*dowel_len, center=true);
    }
}

module base() { base_full(); }
module base_front() { intersection() { base_full(); translate([-150, -1, -1]) cube([300, split_y + 1, 20]); } }
module base_rear()  { intersection() { base_full(); translate([-150, split_y, -1]) cube([300, plate_d - split_y + 1, 20]); } }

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
        union() {
            // the front face is the pod's rear face; the pins stand 8 mm proud of it
            hull() {
                translate([-head_w/2, head_y, contact_z - head_h/2]) cube([head_w, 1, head_h]);
                translate([-head_w/2, col_y, contact_z - head_h/2]) cube([head_w, 1, head_h]);   // 1 mm into the column, glued
            }
            for (sx = [-1, 1])
                translate([sx*pin_x, head_y + 0.01, contact_z + pin_z]) rotate([90, 0, 0]) cylinder(d1=pin_dia, d2=pin_dia*0.5, h=pin_len);
        }
        for (i = [0 : 3])
            translate([pad_x[i] - pad_w[i]/2, head_y - 0.01, contact_z - pad_h/2]) cube([pad_w[i], 0.6, pad_h]);
        for (sx = [-1, 1])
            translate([sx*mag_x, head_y - 0.01, contact_z]) rotate([-90, 0, 0]) cylinder(d=mag_dia, h=mag_depth);
        // pad wires through the head into the column cable channel
        translate([0, head_y + 2, contact_z]) rotate([-90, 0, 0]) cylinder(d=cable_dia/2, h=head_d + col_d/2);
    }
}

if (part == "assembly") { base_full(); column_full(); head(); }   // sections drawn whole for the render check
else if (part == "base") base();
else if (part == "base_front") base_front();
else if (part == "base_rear") base_rear();
else if (part == "head") head();
else if (part == "column") column_seg(seg);
