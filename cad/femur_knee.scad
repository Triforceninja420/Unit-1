// Unit-1 Bipedal Endoskeleton: Femur & Knee Clevis Segment
// Units: mm

$fn = 48;

// --- Parameters ---
bone_length     = 110.0;
bone_width      = 31.0;  // was 28.0; widened so the STS3215 pocket keeps ~2.65 mm side walls
bone_depth      = 22.0;
outer_radius    = 6.0;   // Radiused corners prevent cutting or pinching skin

// Servo pocket sized to the Feetech STS3215 body, 45.2 x 24.7 x 35 mm
// (Feetech STS3215 spec: feetechrc.com/Data/feetechrc/upload/file/20260622/6391772523943436695270694.pdf),
// plus servo_clearance per side (0.5 mm = Formlabs minimum clearance between parts).
// Was 20.5 x 40.5, which fit no cited servo class.
servo_body_l    = 45.2;
servo_body_w    = 24.7;
servo_clearance = 0.5;
servo_pocket_w  = servo_body_w + 2*servo_clearance;  // 25.7
servo_pocket_l  = servo_body_l + 2*servo_clearance;  // 46.2
servo_pocket_d  = 18.0;  // unchanged; servo stands proud of the 22 mm bone as before

wire_tunnel_dia = 7.0;   // Internal conduit down the neutral bending axis
// Knee hinge: hollow pin, stock stainless hypodermic tube, gauge 6 regular wall:
// OD 5.15 mm, ID 4.39 mm, wall 0.38 mm (New England Small Tube metric hypodermic
// chart, nesmalltube.com/wp-content/uploads/2025/06/Metric_Chart_Web.pdf). Replaces
// the solid M4 bolt. The pin is glued in the two clevis arms (pin_fit_fix); the
// tibia (not drawn) turns on it. A diametral cross-hole at mid-length lines up
// with the 7 mm neutral-axis wire tunnel so leg sensor wiring crosses the knee
// through the pin. Wire: Alpha Wire 2840/7 32 AWG PTFE, OD 0.559 mm; conductor
// count TBD, hole sized for up to about 12 (packing estimate: 4.03 x 0.559 = 2.25 mm).
// Strength estimate (not a test): 110 N along the bone axis (3 x body weight at
// 3.7 kg, assumed) on a 27 mm span gives about 300 MPa at the cross-hole.
// pin_fit_fix = 0.05 mm is an assumption to tune on a test print.
pin_od          = 5.15;
pin_id          = 4.39;
pin_xhole_dia   = 2.4;
pin_fit_fix     = 0.05;
pivot_pin_dia   = pin_od;   // name kept: the CI SCAD sanity check looks for it
pin_bore_fix    = pin_od + pin_fit_fix;
assert(pin_id >= pin_xhole_dia && wire_tunnel_dia >= pin_xhole_dia, "wire path through the pin is blocked");

module smooth_bar(l, w, d, r) {
    hull() {
        translate([r, r, 0]) cylinder(r=r, h=d);
        translate([w - r, r, 0]) cylinder(r=r, h=d);
        translate([r, l - r, 0]) cylinder(r=r, h=d);
        translate([w - r, l - r, 0]) cylinder(r=r, h=d);
    }
}

module femur_segment() {
    difference() {
        // Outer bone body with smooth continuous fillets
        smooth_bar(bone_length, bone_width, bone_depth, outer_radius);

        // Internal central wire tunnel along neutral bending axis
        translate([bone_width/2, bone_length/2, bone_depth/2])
            rotate([90, 0, 0])
            cylinder(r=wire_tunnel_dia/2, h=bone_length + 2, center=true);

        // Knee joint clevis cutout (Dual-shear pocket)
        translate([bone_width/2, bone_length - 10, bone_depth/2])
            cube([bone_width - 8, 22, bone_depth + 2], center=true);

        // Transverse pivot hole for knee hinge pin
        translate([-1, bone_length - 10, bone_depth/2])
            rotate([0, 90, 0])
            cylinder(r=pin_bore_fix/2, h=bone_width + 2);

        // Recess for serial servo mounting
        translate([(bone_width - servo_pocket_w)/2, 15, bone_depth - servo_pocket_d])
            cube([servo_pocket_w, servo_pocket_l, servo_pocket_d + 1]);
    }
}

femur_segment();
