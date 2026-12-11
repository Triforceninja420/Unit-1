// Unit-1 full articulation, upper-body items (JAD-83; concepts Craig approved 2026-12-10 4:05 AM PT):
//   item 4: neck side bend +-30 deg: an STS3032 roll stage between the neck-tilt STS3215 and the head-yaw STS3032
//           (Craig: STS3032 if the head-load check passes; it passes at every size, bom/articulation.py neck());
//   item 9: head turn +-80 deg: the existing head-yaw STS3032 with a longer clock-spring cable loop (firmware limit 60 -> 80);
//   item 5: shoulder girdle, per side: a clavicle link with elevation (MX-64AT through 3:1, spring assist) and protraction
//           (XM430-W350-T direct) at its root, the existing shoulder block (cad/shoulder_block.scad) at its outer end.
// Units: mm. CONCEPT envelopes and interfaces, not stress-checked parts. Numbers: bom/articulation.py, docs/articulation/NECK_HEAD_GIRDLE.md.
//
// Frame: X forward, Y left, Z up. Neck: origin on the neck-tilt axis (the existing STS3215), head above.
// Girdle: origin at the torso midline on the shoulder line; the left side is drawn, the right mirrors.
//
// Render: openscad --hardwarnings -D 'variant="M"' -D 'part="neck"' -D roll=30 -D yaw=80 -o neck_M.png upper_articulation.scad
// part: "neck", "girdle", "neck_printed", "girdle_printed", "printed"

variant = "M";
part    = "neck";
roll    = 0;     // deg neck side bend shown (+ = head tilts to the left), -30 .. +30
yaw     = 0;     // deg head turn shown, -80 .. +80
elev    = 0;     // deg girdle elevation shown (+ = shrug), -8 .. +30
prot    = 0;     // deg girdle protraction shown (+ = shoulder forward), -25 .. +25
$fn = 48;

// [name, s, wall_k, shoulder width, head d, head w, head h] (sim/mujoco/build_model.py via bom/articulation.py SNAP)
VARIANTS = [
    ["S",    1.00,  1.0, 116.29, 49.39, 38.61, 56.72],
    ["HD-S", 1.075, 1.5, 125.10, 53.13, 41.54, 62.91],
    ["M",    1.15,  1.0, 133.64, 56.76, 44.38, 68.91],
    ["HD-M", 1.225, 1.5, 142.45, 60.50, 47.30, 75.10],
    ["L",    1.30,  1.0, 151.26, 64.24, 50.22, 81.29],
    ["HD",   1.30,  1.5, 151.26, 64.24, 50.22, 81.29],
];
V = VARIANTS[search([variant], VARIANTS)[0]];
s = V[1]; wall_k = V[2]; sh_w = V[3]; hd = V[4]; hw = V[5]; hh = V[6];

sts3032 = [23.2, 12.1, 28.5];     // sim/mujoco/servos.py
sts3215 = [45.2, 24.7, 35.0];
mx64    = [40.2, 61.1, 41.0];
xm430   = [28.5, 46.5, 34.0];

// ---- neck ----
roll_max = 30; yaw_max = 80;
roll_z   = 22 * s;                // roll axis above the tilt axis (ESTIMATE); the head-yaw stage sits 12 mm x s above it (bom/articulation.py)
yaw_z    = roll_z + 12 * s;
br_t     = 2.5 * s * wall_k;      // bracket wall
loop_r_in = 6 * s; loop_r_out = 14 * s; loop_h = 5 * s;   // clock-spring cable loop housing around the yaw axis

module neck_tilt_ref() { color("dimgray", 0.5) translate([-sts3215[1] / 2, -sts3215[0] / 2, -sts3215[2] + 6 * s]) cube([sts3215[1], sts3215[0], sts3215[2]]); }

module roll_bracket() {   // U bracket on the tilt output carrying the roll pin (axis X)
    difference() {
        union() {
            translate([-sts3032[0] / 2 - br_t, -sts3032[1] / 2 - br_t - 1, 6 * s]) cube([sts3032[0] + 2 * br_t, sts3032[1] + 2 * br_t + 2, br_t]);
            for (sx = [-1, 1]) translate([sx > 0 ? sts3032[0] / 2 : -sts3032[0] / 2 - br_t, -6 * s, 6 * s]) cube([br_t, 12 * s, roll_z - 6 * s + 5 * s]);
        }
        translate([-sts3032[0], 0, roll_z]) rotate([0, 90, 0]) cylinder(d = 3 * s, h = 2 * sts3032[0]);
    }
}
module roll_stage() {     // moves with the roll: the STS3032 roll servo body sits on the bracket side, the yaw base on top
    color("dimgray") translate([-sts3032[0] / 2, -sts3032[1] / 2, roll_z - sts3032[2] / 2]) cube(sts3032);
    color("orange") difference() {
        translate([-loop_r_out, -loop_r_out, yaw_z - loop_h]) cube([2 * loop_r_out, 2 * loop_r_out, br_t]);
        translate([0, 0, yaw_z - loop_h - 1]) cylinder(r = loop_r_in - 1, h = br_t + 2);
    }
    color("orange") translate([0, 0, yaw_z - loop_h + br_t]) difference() {   // cable loop housing
        cylinder(r = loop_r_out, h = loop_h);
        translate([0, 0, -1]) cylinder(r = loop_r_out - 1.2, h = loop_h + 2);
    }
}
module head_env() { color("wheat", 0.35) translate([-hd / 2, -hw / 2, yaw_z + br_t]) cube([hd, hw, hh]); }
module head_yaw_servo() { color("dimgray") translate([-sts3032[1] / 2, -sts3032[0] / 2, yaw_z - loop_h + br_t]) cube([sts3032[1], sts3032[0], sts3032[2] * 0.6]); }

module neck(r, y) {
    neck_tilt_ref();
    color("lightsteelblue") roll_bracket();
    translate([0, 0, roll_z]) rotate([r, 0, 0]) translate([0, 0, -roll_z]) {
        roll_stage();
        rotate([0, 0, y]) { head_yaw_servo(); head_env(); }
    }
}

// ---- girdle (left side) ----
elev_max = 30; dep_max = 8; prot_max = 25;
piv_y   = 0.20 * sh_w;            // clavicle root at 0.20 shoulder width from the midline (bom/articulation.py D)
clav_l  = 0.5 * sh_w - piv_y;     // root to the shoulder block centre
clav_w  = 14 * s; clav_t = 6 * s * wall_k;
stage   = 3;                      // MX-64AT : elevation 3:1 (Jade's call)

module clavicle() {
    difference() {
        hull() { cylinder(d = clav_w, h = clav_t, center = true); translate([0, clav_l, 0]) cylinder(d = clav_w * 1.4, h = clav_t, center = true); }
        cylinder(d = 4 * s, h = clav_t + 2, center = true);
        translate([0, clav_l, 0]) cylinder(d = 6 * s, h = clav_t + 2, center = true);   // shoulder block mount boss
    }
}
module girdle_root() {           // fixed to the chest frame: protraction XM430 (vertical axis), elevation MX-64AT + 3:1 stage
    color("dimgray") translate([12 * s, piv_y - xm430[1] / 2, -xm430[2] - clav_t]) cube(xm430);   // protraction XM430 in front of the MX-64 (drives the root through a vertical shaft; fabricator)
    // MX-64AT laid with its 61.1 mm length front-to-back, so the left and right units do not meet at the midline
    color("dimgray") translate([-mx64[1] / 2 - 10 * s, piv_y - mx64[0] / 2 + 4 * s, -mx64[2] - clav_t / 2 - 2 * s]) cube([mx64[1], mx64[0], mx64[2]]);
    color("silver") translate([-6 * s, piv_y, 0]) rotate([0, 90, 0]) cylinder(r = 18 * s / stage * 3 / 2, h = 4 * s);   // stage gear envelope
}
module girdle(e, p) {
    girdle_root();
    translate([0, piv_y, 0]) rotate([0, 0, p]) rotate([e, 0, 0]) {
        color("orange") clavicle();
        color("dimgray", 0.5) translate([-20 * s, clav_l - 20 * s, -20 * s]) cube([40 * s, 40 * s, 40 * s]);   // shoulder block stand-in
    }
    color("goldenrod") translate([6 * s, piv_y + 6 * s, 2 * s]) rotate([0, 90, 0]) cylinder(r = 5 * s, h = 3 * s);   // spring drum (fabricator)
}

mx_inner = piv_y - mx64[0] / 2 + 4 * s;   // MX-64 inner face from the midline
echo(str("UPPER ", variant, ": MX-64 inner face ", mx_inner, " mm from the midline (gap to the other side ", 2 * mx_inner, ")"));
echo(str("UPPER ", variant, ": roll axis ", roll_z, " above tilt, yaw base ", yaw_z, ", loop housing r ", loop_r_in, "-", loop_r_out,
         "; girdle root y ", piv_y, ", clavicle ", clav_l, " mm, shoulder rise at 30 deg ", clav_l * sin(30), ", forward at 25 deg ", clav_l * sin(25)));

if (part == "neck") neck(max(-roll_max, min(roll_max, roll)), max(-yaw_max, min(yaw_max, yaw)));
else if (part == "girdle") girdle(max(-dep_max, min(elev_max, elev)), max(-prot_max, min(prot_max, prot)));
else if (part == "neck_printed") { roll_bracket(); translate([40 * s, 0, 0]) { difference() { translate([-loop_r_out, -loop_r_out, yaw_z - loop_h]) cube([2 * loop_r_out, 2 * loop_r_out, br_t]); translate([0, 0, yaw_z - loop_h - 1]) cylinder(r = loop_r_in - 1, h = br_t + 2); }
                                   translate([0, 0, yaw_z - loop_h + br_t]) difference() { cylinder(r = loop_r_out, h = loop_h); translate([0, 0, -1]) cylinder(r = loop_r_out - 1.2, h = loop_h + 2); } } }
else if (part == "girdle_printed") clavicle();
else if (part == "printed") { roll_bracket(); translate([0, 60 * s, 0]) clavicle(); }
