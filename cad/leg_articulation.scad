// Unit-1 full articulation, leg items (JAD-83; concepts Craig approved 2026-12-10 4:05 AM PT):
//   item 3: swiveling subtalar ankle: the STS3250 roll axis re-clocked to a 40 deg oblique hinge (the D9 2.5:1 pitch stage is kept);
//   item 7: passive knee twist +-15 deg: an elastomer torsion stage at the top of the shank, hard stops at +-17 deg, removable lock pin.
// Item 8 (hip flexion 120) needs no new part here: it is the HIP_RELIEF_120 cuts of sim/joint_stops.py plus the deck moves.
// Units: mm. CONCEPT envelopes and interfaces, not stress-checked parts. Numbers: bom/articulation.py, docs/articulation/LEGS.md.
//
// Subtalar frame: X forward, Y left, Z up; origin on the oblique hinge axis at its rear (heel) end. The hinge axis rises
// forward at subtalar_axis (40) deg in the sagittal plane (human 41 +- 9 deg up, 23 +- 11 deg medial, Isman & Inman 1969; the medial
// angle is left out so the left and right feet mirror; Jade's call). The roll servo STS3250 stays flat in the cradle (tilting it
// along the axis would add 16.7 mm of height) and drives a lever on the hinge through a push rod, horn : lever = 1 : 1.3.
// Knee-twist frame: Z along the shank, origin at the top face of the shank bar.
//
// Render: openscad --hardwarnings -D 'variant="M"' -D 'part="subtalar"' -D inv=35 -o subtalar_M.png leg_articulation.scad
// part: "subtalar", "knee_twist", "subtalar_printed", "knee_printed", "printed"

variant = "M";
part    = "subtalar";
inv     = 0;       // deg of frontal roll shown (+ inversion, sole turns in), -15 .. +35
twist   = 0;       // deg of knee twist shown, -15 .. +15
lock    = false;   // knee-twist lock pin fitted (walk mode until the controller models the twist)
$fn = 48;

// [name, s, wall_k] (sim/mujoco/build_model.py)
VARIANTS = [["S", 1.00, 1.0], ["HD-S", 1.075, 1.5], ["M", 1.15, 1.0], ["HD-M", 1.225, 1.5], ["L", 1.30, 1.0], ["HD", 1.30, 1.5]];
V = VARIANTS[search([variant], VARIANTS)[0]];
s = V[1];
wall_k = V[2];

// ---- subtalar parameters ----
subtalar_axis = 40;                  // deg, Craig 4:05 AM PT ("~40 deg oblique")
inv_max = 35; ev_max = 15;           // deg frontal, AAOS subtalar inversion / eversion
axis_inv = 42.4; axis_ev = 19.3;     // deg about the hinge for those frontal angles (bom/articulation.py subtalar())
hinge_len = 34 * s;                  // pin length along the axis (ESTIMATE)
pin_d = 5 * s;                       // hinge pin (ESTIMATE; part for the fabricator)
lug_t = 4 * s * sqrt(wall_k);
knuckle_od = 12 * s;
horn_r = 10 * s;                     // servo horn radius (ESTIMATE)
lever_r = 1.3 * horn_r;              // 1 : 1.3 (bom/articulation.py D["subtalar_lever"])
sv = [45.22, 24.72, 35.0];           // STS3250 body (sim/mujoco/servos.py)
plate = [70 * s, 44 * s, 4 * s * wall_k];   // foot top plate stand-in (the real foot is cad/ankle_joint.scad + the toe job's files)

// ---- knee twist parameters ----
kt_max = 15; kt_stop = 17;           // deg, Craig 4:05 AM PT +-15; hard stop 2 deg past
disc_r = 14 * s; bore_r = 4 * s; disc_t = 3 * s * wall_k;
n_el = 6; el = [4 * s, 4 * s, 3 * s];   // elastomer blocks (6), shore and grade for the fabricator; k target 3.0 N.m/rad
gap = 3 * s;                          // between the discs, filled by the blocks' height
lock_d = 3 * s;

ax = [cos(subtalar_axis), 0, sin(subtalar_axis)];
function frontal_to_axis(f) = f >= 0 ? f / inv_max * axis_inv : f / ev_max * axis_ev;   // linear stand-in for the pose only

module along_axis() { rotate([0, -subtalar_axis, 0]) rotate([0, 90, 0]) children(); }   // local +Z -> hinge axis

module hinge_fixed() {   // two lugs on the cradle (fixed to the pitch fork's output), pin bores on the axis
    for (t = [0, hinge_len - lug_t]) translate(ax * t) along_axis() difference() {
        hull() { cylinder(d = knuckle_od + 4 * s, h = lug_t); translate([-knuckle_od, -knuckle_od / 2 - 2 * s, 0]) cube([1, knuckle_od + 4 * s, lug_t]); }
        translate([0, 0, -1]) cylinder(d = pin_d + 0.2, h = lug_t + 2);
    }
    // bridge back to the cradle
    hull() for (t = [0, hinge_len - lug_t]) translate(ax * t) along_axis() translate([-knuckle_od - 3 * s, -knuckle_od / 2 - 2 * s, 0]) cube([3 * s, knuckle_od + 4 * s, lug_t]);
}

module hinge_moving() {  // knuckle between the lugs, the lever, and the foot plate hung from it
    along_axis() translate([0, 0, lug_t + 0.5]) difference() {
        union() {
            cylinder(d = knuckle_od, h = hinge_len - 2 * lug_t - 1);
            translate([0, -3 * s, (hinge_len - 2 * lug_t - 1) / 2 - 3 * s]) cube([lever_r, 6 * s, 6 * s]);          // lever
            translate([knuckle_od / 2 - 2 * s, -knuckle_od / 2, 0]) cube([6 * s, knuckle_od, hinge_len - 2 * lug_t - 1]);  // foot web
        }
        translate([0, 0, -1]) cylinder(d = pin_d + 0.2, h = hinge_len);
        translate([lever_r - 2 * s, -4 * s, (hinge_len - 2 * lug_t - 1) / 2]) rotate([-90, 0, 0]) cylinder(d = 2.5 * s, h = 8 * s);   // rod-end bolt
    }
    // foot plate below the hinge
    translate([-12 * s, -plate[1] / 2, -knuckle_od / 2 - plate[2] - 1]) cube(plate);
}

module roll_servo() {    // stays flat in the cradle, horn axis horizontal (X), behind the hinge
    color("dimgray") translate([-sv[0] - 14 * s, -sv[1] / 2, 6 * s]) cube(sv);
    color("silver") translate([-14 * s, 0, 6 * s + sv[2] / 2]) rotate([0, 90, 0]) cylinder(r = horn_r, h = 2);
}
module push_rod() {
    p0 = [-14 * s + 2, 0, 6 * s + sv[2] / 2 + horn_r];
    p1 = ax * (hinge_len / 2) + [0, 0, lever_r];
    color("goldenrod") hull() { translate(p0) sphere(d = 3 * s); translate(p1) sphere(d = 3 * s); }
}

module subtalar(a) {
    color("lightsteelblue") hinge_fixed();
    color("silver") along_axis() cylinder(d = pin_d, h = hinge_len);
    color("orange") rotate(a = a, v = ax) hinge_moving();
    roll_servo();
    push_rod();
}

// ---- knee twist ----
module disc(top) difference() {
    cylinder(r = disc_r, h = disc_t);
    translate([0, 0, -1]) cylinder(r = bore_r, h = disc_t + 2);
    for (k = [0:n_el - 1]) rotate([0, 0, k * 360 / n_el + (top ? 30 : 0)]) translate([disc_r * 0.62 - el[0] / 2, -el[1] / 2, top ? -0.01 : disc_t - 1.0])
        cube([el[0], el[1], 1.01]);    // 1 mm seats for the blocks
    rotate([0, 0, 90]) translate([disc_r * 0.85, 0, -1]) cylinder(d = lock_d + 0.2, h = disc_t + 2);   // lock-pin hole
}
module stop_lugs(top) {   // the upper disc's rim lug; the lower disc's rim wall (in knee_twist) leaves it a +-kt_stop window
    if (top) translate([disc_r - 3 * s, -2 * s, -gap]) cube([3 * s, 4 * s, gap]);
}
module knee_twist(t) {
    color("lightsteelblue") { disc(false); }
    color("dimgray", 0.8) for (k = [0:n_el - 1]) rotate([0, 0, k * 360 / n_el + t / 2]) translate([disc_r * 0.62 - el[0] / 2, -el[1] / 2, disc_t - 1.0]) cube([el[0], el[1], gap + 2]);
    color("orange") translate([0, 0, disc_t + gap]) rotate([0, 0, t]) { disc(true); stop_lugs(true); }
    color("silver") translate([0, 0, -2]) cylinder(r = bore_r - 0.3, h = 2 * disc_t + gap + 4);   // centre pin / bearing (fabricator)
    if (lock) color("red") rotate([0, 0, 90]) translate([disc_r * 0.85, 0, -2]) cylinder(d = lock_d, h = 2 * disc_t + gap + 4);
    // stop: a rim wall on the lower disc leaves a 2 x kt_stop window for the upper lug
    color("lightsteelblue") difference() {
        translate([0, 0, disc_t]) difference() { cylinder(r = disc_r, h = gap - 0.5); translate([0, 0, -1]) cylinder(r = disc_r - 3.5 * s, h = gap + 2); }
        translate([0, 0, disc_t - 1]) rotate([0, 0, -kt_stop - atan(2 * s / disc_r)]) rotate_extrude(angle = 2 * (kt_stop + atan(2 * s / disc_r))) square([disc_r + 1, gap + 2]);
    }
}

echo(str("LEGS ", variant, ": subtalar axis ", subtalar_axis, " deg, horn r ", horn_r, " lever r ", lever_r, ", hinge len ", hinge_len,
         "; knee twist disc r ", disc_r, " t ", disc_t, ", gap ", gap, ", stack ", 2 * disc_t + gap, " mm, stop +-", kt_stop));

if (part == "subtalar") subtalar(frontal_to_axis(max(-ev_max, min(inv_max, inv))));
else if (part == "knee_twist") knee_twist(max(-kt_max, min(kt_max, twist)));
else if (part == "subtalar_printed") { hinge_fixed(); hinge_moving(); }
else if (part == "knee_printed") { disc(false); translate([0, 0, disc_t]) difference() { cylinder(r = disc_r, h = gap - 0.5); translate([0, 0, -1]) cylinder(r = disc_r - 3.5 * s, h = gap + 2); rotate([0, 0, -kt_stop - atan(2 * s / disc_r)]) translate([0, 0, -1]) rotate_extrude(angle = 2 * (kt_stop + atan(2 * s / disc_r))) square([disc_r + 1, gap + 2]); }
                                   translate([3 * disc_r, 0, 0]) { disc(true); translate([0, 0, gap]) stop_lugs(true); } }
else if (part == "printed") { hinge_fixed(); hinge_moving(); translate([0, 80 * s, 0]) { disc(false); translate([3 * disc_r, 0, 0]) disc(true); } }
