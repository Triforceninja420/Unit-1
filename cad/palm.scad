// Unit-1 Bipedal Endoskeleton: Palm (MCP clevis block + thumb CMC mount + tendon routing)
// Units: mm. Active scale (450-600 mm frame, 110 mm leg links).
//
// Mounts the four finger MCP stacks (cad/finger_joint.scad) and the thumb CMC
// (the thumb metacarpal there), and routes every tendon sheath from the wrist face
// to its joint. Servos are NOT in the hand or forearm: they are the 30-servo
// STS3032 pack in the torso (docs/overview/SCALE.md). Each joint is a closed tendon loop,
// two lines per joint, each line in a PTFE Bowden sheath, generic 1 mm ID x 2 mm
// OD (docs/overview/SCALE.md). Sheaths end in a seat at the wrist face; bare 0.8 mm lines
// continue in the channels below to the finger channels.
//   4 fingers x 3 joints x 2 lines = 24 lines, thumb 3 joints x 2 = 6, total 30
//   sheaths per hand (= 15 joint loops).
//
// Axes: X across the palm (thumb side at -X), Y along the fingers (wrist at
// y = -palm_len, MCP pivot at y = 0), Z depth. Parts print flat on z = 0 (back of
// the hand down). Conventions as finger_joint.scad: radiused edges, neutral-axis
// wire tunnel per digit, anchored channels at the same column offsets as the
// finger so a line runs straight into the finger.
//
// Constants shared with finger_joint.scad are repeated here (OpenSCAD cannot
// import variables without also rendering the other file). test/mechanical/test_cad_consistency.py
// fails CI if they drift apart.
//
// NOT DRAWN: the wrist joint, forearm interface and thumb opposition. The wrist
// face is a flat interface. The thumb CMC axis is parallel to the finger axes
// (V1 actuates one CMC axis, docs/overview/SCALE.md), so this hand cannot oppose.

$fn = 48;

// --- shared with finger_joint.scad (checked by test) ---
finger_w        = 12.0;
finger_d0       = 10.0;                 // proximal phalanx depth (= finger_d[0])
palm_d          = 10.0;
thumb_w         = 14.0;
thumb_base_d    = 12.0;
clevis_arm      = 1.6;
part_clearance  = 0.5;
outer_radius    = 2.0;
tendon_dia      = 1.2;
tendon_col      = 1.7;
tendon_row      = 0.30;
wire_tunnel_dia = 1.5;
pin_od          = 2.41;                 // 13 RW hypodermic tube, see finger_joint.scad
pin_id          = 1.80;
pin_xhole_dia   = 1.4;
pin_fit_fix     = 0.05;
pin_bore_fix    = pin_od + pin_fit_fix;

// --- palm parameters (build values, assumed, not anthropometry) ---
finger_gap      = 1.0;                  // between adjacent finger bodies
n_fingers       = 4;
finger_pitch    = finger_w + finger_gap;                       // 13
palm_w          = n_fingers*finger_w + (n_fingers-1)*finger_gap; // 51
palm_len        = 36.0;                 // wrist face to MCP axis (assumed)
thumb_gap       = 1.0;                  // between thumb block and palm
thumb_cmc_off   = 26.0;                 // wrist face to CMC axis (assumed)
web_len         = 14.0;                 // thumb-to-palm web along Y

sheath_od       = 2.0;                  // generic PTFE sheath 1 mm ID x 2 mm OD
sheath_seat_dia = 2.1;                  // +0.1 mm on diameter (assumed fit)
sheath_seat_depth = 6.0;
seat_col_pitch  = 3.2;                  // seat spacing in X within a digit

tongue_w        = finger_w - 2*(clevis_arm + part_clearance);          // 7.8
slot_w          = tongue_w + 2*part_clearance;                         // 8.8
thumb_tongue_w  = thumb_w - 2*(clevis_arm + part_clearance);           // 9.8
thumb_slot_w    = thumb_tongue_w + 2*part_clearance;                   // 10.8

show_pins       = false;                // true: also draw the stock axle tubes (check only)

// Radiused block from y0 to y1, round end in the flex plane when round1 (same as finger_joint.scad).
module seg_body(w, d, y0, y1, r, round1=false) {
    intersection() {
        hull() for (x = [r, w - r]) for (y = [y0 + r, y1 - r]) translate([x, y, 0]) cylinder(r=r, h=d);
        hull() {
            translate([0, y0, 0]) cube([w, 0.01, d]);
            if (round1) translate([0, y1 - d/2, d/2]) rotate([0, 90, 0]) cylinder(r=d/2, h=w);
            else translate([0, y1 - 0.01, 0]) cube([w, 0.01, d]);
        }
    }
}

// Straight or slanted round channel between two points that lie on planes of constant y.
module line_ch(x0, z0, y0, x1, z1, y1, dia) {
    hull() {
        translate([x0, y0, z0]) rotate([-90, 0, 0]) cylinder(d=dia, h=0.01);
        translate([x1, y1 - 0.01, z1]) rotate([-90, 0, 0]) cylinder(d=dia, h=0.01);
    }
}

// Routing for one digit centered at x = xc: 3 columns x 2 rows of sheath seats at the
// wrist face, converging to the finger's channel columns (xc + {-col, 0, +col}) and rows
// (0.2 d, 0.8 d), plus the neutral-axis wire tunnel.
module digit_routing(xc, d, rows_in, y_wrist, y_floor) {
    rows_out = [d*(0.5 - tendon_row), d*(0.5 + tendon_row)];
    for (sc = [-1, 0, 1]) for (i = [0, 1]) {
        xs = xc + sc*seat_col_pitch;  xo = xc + sc*tendon_col;
        // sheath seat with a stop shoulder
        translate([xs, y_wrist - 1, rows_in[i]]) rotate([-90, 0, 0])
            cylinder(d=sheath_seat_dia, h=sheath_seat_depth + 1);
        // bare line channel to the slot floor (opens into the slot)
        line_ch(xs, rows_in[i], y_wrist + sheath_seat_depth - 0.01, xo, rows_out[i], y_floor + 1, tendon_dia);
    }
    translate([xc, y_wrist - 1, d/2]) rotate([-90, 0, 0])
        cylinder(d=wire_tunnel_dia, h=y_floor - y_wrist + 2.5);
}

// Stock axle tube with one cross-hole per digit (reference only; not printed).
module pivot_pin_ref(len, xcs) {
    difference() {
        rotate([0, 90, 0]) difference() {
            cylinder(d=pin_od, h=len);
            translate([0, 0, -1]) cylinder(d=pin_id, h=len + 2);
        }
        for (xc = xcs) translate([xc, 0, 0]) rotate([90, 0, 0]) cylinder(d=pin_xhole_dia, h=pin_od + 2, center=true);
    }
}

xk = [for (k = [0 : n_fingers-1]) finger_w/2 + k*finger_pitch];
rows_f = [2.6, 7.4];            // sheath seat rows at the wrist face, finger (palm_d = 10)
rows_t = [3.0, 9.0];            // thumb (thumb_base_d = 12)
thumb_x0 = -(thumb_gap + thumb_w);                  // -15
y_cmc    = -palm_len + thumb_cmc_off;               // -10

// --- clearance checks (mm) ---
assert(seat_col_pitch - sheath_seat_dia >= part_clearance, "sheath seats too close in X");
assert(palm_d/2 - rows_f[0] - sheath_seat_dia/2 - wire_tunnel_dia/2 >= part_clearance, "sheath seat too close to wire tunnel (finger)");
assert(thumb_base_d/2 - rows_t[0] - sheath_seat_dia/2 - wire_tunnel_dia/2 >= part_clearance, "sheath seat too close to wire tunnel (thumb)");
assert(rows_f[0] - sheath_seat_dia/2 >= part_clearance && palm_d - rows_f[1] - sheath_seat_dia/2 >= part_clearance, "sheath seat too close to a face (finger)");
assert(tendon_col - tendon_dia >= part_clearance, "adjacent line channels closer than part_clearance");
assert(palm_d*tendon_row - tendon_dia/2 - (pin_od + pin_fit_fix)/2 >= part_clearance, "pin bore too close to line channel (palm)");
assert(thumb_base_d*tendon_row - tendon_dia/2 - (pin_od + pin_fit_fix)/2 >= part_clearance, "pin bore too close to line channel (thumb)");
assert(wire_tunnel_dia >= 1.35 && pin_id >= 1.35 && pin_xhole_dia >= 1.35, "wire bundle (4 x 0.559 mm) does not fit");
assert(finger_d0 == palm_d, "palm depth must equal the proximal phalanx depth");

module palm() {
    difference() {
        union() {
            seg_body(palm_w, palm_d, -palm_len, palm_d/2, outer_radius, round1=true);
            translate([thumb_x0, y_cmc, 0])
                seg_body(thumb_w, thumb_base_d, -thumb_cmc_off, thumb_base_d/2, outer_radius, round1=true);
            // web joining the thumb block to the palm
            translate([-thumb_gap - 0.5, -palm_len, 0]) cube([thumb_gap + 1.0, web_len, palm_d]);
        }
        // finger MCP clevis slots, floor clears the tongue's round end by part_clearance
        for (xc = xk)
            translate([xc - slot_w/2, -palm_d/2 - part_clearance, -1])
                cube([slot_w, palm_d/2 + part_clearance + 8, palm_d + 2]);
        // MCP axle bore (one tube through all four fingers; fixed fit)
        translate([-1, 0, palm_d/2]) rotate([0, 90, 0]) cylinder(d=pin_bore_fix, h=palm_w + 2);
        // thumb CMC clevis slot and axle bore
        translate([thumb_x0 + (thumb_w - thumb_slot_w)/2, y_cmc - thumb_base_d/2 - part_clearance, -1])
            cube([thumb_slot_w, thumb_base_d/2 + part_clearance + 10, thumb_base_d + 2]);
        translate([thumb_x0 - 1, y_cmc, thumb_base_d/2]) rotate([0, 90, 0]) cylinder(d=pin_bore_fix, h=thumb_w + 2);
        // sheath seats, line channels, wire tunnels
        for (xc = xk) digit_routing(xc, palm_d, rows_f, -palm_len, -palm_d/2 - part_clearance);
        digit_routing(thumb_x0 + thumb_w/2, thumb_base_d, rows_t, -palm_len, y_cmc - thumb_base_d/2 - part_clearance);
    }
    if (show_pins) {
        translate([0, 0, palm_d/2]) pivot_pin_ref(palm_w, xk);
        translate([thumb_x0, y_cmc, thumb_base_d/2]) pivot_pin_ref(thumb_w, [thumb_w/2]);
    }
}

echo(str("palm_w=", palm_w, " palm_len=", palm_len, " thumb_x0=", thumb_x0, " y_cmc=", y_cmc,
         " slot_w=", slot_w, " thumb_slot_w=", thumb_slot_w, " sheath_seats=", 6*(n_fingers + 1)));

palm();
