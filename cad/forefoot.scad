// Unit-1 Bipedal Endoskeleton: Forefoot (MTP clevis block + tendon routing)
// Units: mm. Active scale (450-600 mm frame, 110 mm leg links).
//
// Mounts the big toe and four lesser toes (cad/toe_joint.scad) on one 48 mm wide
// block, with a single stock axle tube through all six clevis arms and all five
// toes. One STS3032 per toe sits on the shin (docs/overview/SCALE.md toe-drive option B);
// each toe is a closed tendon loop of two lines (plantar flexor and dorsal
// extensor), each line in a PTFE Bowden sheath, generic 1 mm ID x 2 mm OD.
// The sheath runs from the shin, through the ankle, to a seat at this block's heel
// face; a bare 0.8 mm line continues in the channels below into the toe.
//   5 toes x 2 lines = 10 sheaths per foot.
//
// Ankle coupling: the sheath is fixed at both ends and is incompressible to first
// order, so the line length does not change with ankle angle as long as the sheath
// is continuous through the ankle. Ankle motion therefore does not drive the toes
// (to first order; friction and sheath bend are Phase 3 items).
//
// Axes as toe_joint.scad: X across the foot, Y toward the toe tips (heel face at
// y = -forefoot_len, MTP axis at y = 0), Z depth. Prints flat on z = 0.
// Shared constants are repeated here and checked by test/mechanical/test_cad_consistency.py.
//
// NOT DRAWN: the ankle / heel interface. The heel face is a flat interface.

$fn = 48;

// --- shared with toe_joint.scad (checked by test) ---
big_toe_w       = 10.0;
lesser_toe_w    = 6.0;
toe_d           = 9.0;                 // big_toe_d = lesser_toe_d = 9
forefoot_arm    = 1.5;
part_clearance  = 0.5;
outer_radius    = 2.0;
tendon_dia      = 1.2;
tendon_row      = 0.30;
wire_tunnel_dia = 1.5;
pin_od          = 2.41;
pin_id          = 1.80;
pin_xhole_dia   = 1.4;
pin_fit_fix     = 0.05;
pin_bore_fix    = pin_od + pin_fit_fix;

// --- forefoot parameters (assumed build values) ---
forefoot_len    = 30.0;                // heel face to MTP axis
sheath_seat_dia = 2.1;
sheath_seat_depth = 6.0;
rows_in         = [1.9, 7.1];          // seat rows at the heel face (staggered off the wire tunnel)
show_pins       = false;

toe_ws   = [big_toe_w, lesser_toe_w, lesser_toe_w, lesser_toe_w, lesser_toe_w];
// slot i spans toe_w + 2*clearance; slot_x(i) is its left edge
function slot_w(i) = toe_ws[i] + 2*part_clearance;
function slot_x(i) = i == 0 ? forefoot_arm : slot_x(i-1) + slot_w(i-1) + forefoot_arm;
function toe_xc(i) = slot_x(i) + slot_w(i)/2;
forefoot_w = slot_x(4) + slot_w(4) + forefoot_arm;

assert(abs(forefoot_w - (big_toe_w + 4*lesser_toe_w + 6*forefoot_arm + 10*part_clearance)) < 1e-6, "forefoot width budget mismatch with toe_joint.scad");
assert(toe_d*tendon_row - tendon_dia/2 - (pin_od + pin_fit_fix)/2 >= part_clearance, "pin bore too close to line channel");
assert(rows_in[0] - sheath_seat_dia/2 >= part_clearance && toe_d - rows_in[1] - sheath_seat_dia/2 >= part_clearance, "sheath seat too close to a face");
assert(toe_d/2 - rows_in[0] - sheath_seat_dia/2 - wire_tunnel_dia/2 >= part_clearance, "sheath seat too close to wire tunnel");
assert(toe_ws[1] + 2*part_clearance + forefoot_arm - sheath_seat_dia >= part_clearance, "sheath seats of neighboring toes too close");
assert(wire_tunnel_dia >= 1.35 && pin_id >= 1.35 && pin_xhole_dia >= 1.35, "wire bundle (4 x 0.559 mm) does not fit");

module seg_body(w, d, y0, y1, r) {
    intersection() {
        hull() for (x = [r, w - r]) for (y = [y0 + r, y1 - r]) translate([x, y, 0]) cylinder(r=r, h=d);
        hull() {
            translate([0, y0, 0]) cube([w, 0.01, d]);
            translate([0, y1 - d/2, d/2]) rotate([0, 90, 0]) cylinder(r=d/2, h=w);
        }
    }
}

module line_ch(x0, z0, y0, x1, z1, y1, dia) {
    hull() {
        translate([x0, y0, z0]) rotate([-90, 0, 0]) cylinder(d=dia, h=0.01);
        translate([x1, y1 - 0.01, z1]) rotate([-90, 0, 0]) cylinder(d=dia, h=0.01);
    }
}

module pivot_pin_ref(len, xcs) {
    difference() {
        rotate([0, 90, 0]) difference() {
            cylinder(d=pin_od, h=len);
            translate([0, 0, -1]) cylinder(d=pin_id, h=len + 2);
        }
        for (xc = xcs) translate([xc, 0, 0]) rotate([90, 0, 0]) cylinder(d=pin_xhole_dia, h=pin_od + 2, center=true);
    }
}

module forefoot() {
    rows_out = [toe_d*(0.5 - tendon_row), toe_d*(0.5 + tendon_row)];
    difference() {
        seg_body(forefoot_w, toe_d, -forefoot_len, toe_d/2, outer_radius);
        for (i = [0 : 4]) {
            xc = toe_xc(i);
            // toe slot; floor clears the knuckle's round end by part_clearance
            translate([slot_x(i), -toe_d/2 - part_clearance, -1])
                cube([slot_w(i), toe_d/2 + part_clearance + 8, toe_d + 2]);
            // two sheath seats and the line channels into the toe's plantar / dorsal channels
            for (j = [0, 1]) {
                translate([xc, -forefoot_len - 1, rows_in[j]]) rotate([-90, 0, 0])
                    cylinder(d=sheath_seat_dia, h=sheath_seat_depth + 1);
                line_ch(xc, rows_in[j], -forefoot_len + sheath_seat_depth - 0.01,
                        xc, rows_out[j], -toe_d/2 - part_clearance + 1, tendon_dia);
            }
            // neutral-axis wire tunnel, heel face to slot
            translate([xc, -forefoot_len - 1, toe_d/2]) rotate([-90, 0, 0])
                cylinder(d=wire_tunnel_dia, h=forefoot_len - toe_d/2 - part_clearance + 3);
        }
        // one axle bore through all six arms (fixed fit)
        translate([-1, 0, toe_d/2]) rotate([0, 90, 0]) cylinder(d=pin_bore_fix, h=forefoot_w + 2);
    }
    if (show_pins) translate([0, 0, toe_d/2]) pivot_pin_ref(forefoot_w, [for (i = [0 : 4]) toe_xc(i)]);
}

echo(str("forefoot_w=", forefoot_w, " forefoot_len=", forefoot_len,
         " toe_xc=", [for (i = [0 : 4]) toe_xc(i)], " sheath_seats=10"));

forefoot();
