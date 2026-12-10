// Unit-1 Bipedal Endoskeleton: Femur & Knee Segment
// AK45 KNEE APPLIED (Craig-approved 2026-12-09 11:37 PM PT): the femur rendered by this file is now the CubeMars AK45-10
// knee block femur (cad/ak45_knee_lib.scad, knee_block = "ak45", the default; all parts and six sizes: cad/ak45_knee.scad,
// docs/mechanical/AK45_KNEE_BLOCK.md). The XH540-era clevis femur below stays renderable with -D 'knee_block="xh540"' and in git
// (last commit with it as the default: 30d85d4). The parameters below are the XH540-era ones: they stay because
// the sim (sim/unit1_sim.py, sim/mujoco/build_model.py) and the CI sanity check still read them, until the sim and mass
// jobs switch to the AK45 numbers. bone_length, bone_depth and the 110 mm link are unchanged by the AK45 knee.
// Units: mm. The bone bar holds the knee servo pocket and ends in the knee clevis.
// KNEE SERVO CHANGE OPEN: the knee servo is now the Dynamixel XH540-W150-T (Craig-approved, 2026-12-09
// 10:17 PM PT; was the XM540-W270-T the same evening). Body 33.5 x 58.5 x 44 mm, 165 g: the same envelope
// and mass as the XM540 (ROBOTIS e-Manual; the robotis.us page says 45 mm depth, check). The pocket below is
// still sized to the MX-64AT; the XH540 fits inside it loosely (3.4 mm side play, 1.8 mm end play) and is 3 mm
// deeper. A fitted pocket or adapter plate and the X540-frame hole pattern are open items
// (docs/overview/POLISH_NOTES.md); see cad/unit1_master.scad. Stall 7.1 N.m (XM540: 10.6), 70 rpm (XM540: 30).
// This is the base (S) femur. The size variants (S / M / L / HD) are in unit1_master.scad, which
// repeats these numbers; test/mechanical/test_cad_consistency.py keeps the two equal.
// The six parameters below that CI checks are bone_length, bone_width, bone_depth,
// outer_radius, servo_pocket_w and pivot_pin_dia: keep their names and one-per-line form.

$fn = 48;
variant    = "S";
knee_block = "ak45";   // "ak45" (applied) or "xh540" (the old clevis femur)
include <ak45_knee_lib.scad>

// --- Parameters ---
bone_length     = 110.0;
bone_width      = 48.0;  // was 31.0 for the STS3215 pocket; the MX-64 pocket is 41.2 mm wide (clevis section stays 31 mm)
bone_depth      = 22.0;
outer_radius    = 6.0;   // Radiused corners prevent cutting or pinching skin

// Servo pocket sized to the ROBOTIS Dynamixel MX-64AT, 40.2 x 61.1 x 41 mm (W x H x D), 135 g
// (ROBOTIS e-Manual, emanual.robotis.com/docs/en/dxl/mx/mx-64/, fetched 2026-12-09), plus
// servo_clearance per side (0.5 mm = Formlabs minimum clearance between parts). The knee servo
// is a Dynamixel by Craig's decision (t322u); the sim (Phase 3) still verifies its torque.
// Replaces the Feetech STS3215 pocket (45.2 x 24.7 x 35 mm). Body W goes across the bone (X),
// body H along the bone (Y); the servo stands proud of the bone (pocket 18 mm deep, body 41 mm),
// as the STS3215 did. The output axis and linkage to the knee are not drawn.
servo_body_w    = 40.2;
servo_body_l    = 61.1;
servo_body_d    = 41.0;
servo_clearance = 0.5;
servo_pocket_w  = servo_body_w + 2*servo_clearance;  // 41.2
servo_pocket_l  = servo_body_l + 2*servo_clearance;  // 62.1
servo_pocket_d  = 18.0;

wire_tunnel_dia = 7.0;   // Internal conduit down the neutral bending axis

// Clevis section: the bar narrows to clevis_w over the last clevis_len mm so the knee pin span
// stays 27 mm (clevis_w - 8 slot + 2 x 4 mm arms) while the servo section is wider.
clevis_w        = 31.0;
clevis_len      = 50.0;

// Knee hinge pin: 304 stainless seamless tube, 5/16 in OD x 0.065 in wall = OD 7.9375 mm,
// ID 4.6355 mm (0.183 in), annealed (Speedy Metals item 4464,
// speedymetals.com/p-4464-516-od-x-0065-wall-tube-304-stainless-steel-annealed.aspx; also
// U.S. Plastic Corp item 32948, ASTM A269/A213). Replaces the 5.15 x 4.39 mm hypodermic tube
// (6 RW, the largest size on the New England Small Tube metric chart), which reaches about
// 707 MPa at the cross-hole under the new load (259 N, estimate below). The pin is glued in the two
// clevis arms (pin_fit_fix); the tibia (not drawn) turns on it. A diametral cross-hole at
// mid-length lines up with the 7 mm neutral-axis wire tunnel so leg wiring crosses the knee
// through the pin. Wire: Alpha Wire 2840/7 32 AWG PTFE, OD 0.559 mm; conductor count TBD,
// cross-hole sized for up to about 12 (packing estimate 2.25 mm).
// Strength estimate (hand beam estimate, not a test): 259 N along the bone axis (3 x weight of
// 8.79 kg, the high estimate of the skin-on total in docs/overview/SYSTEMS_SPEC.md; the factor 3 is an
// assumption) on a 27 mm span gives about 74 MPa at the cross-hole. Yield of 304 tube is
// about 34,000 psi = 234 MPa (Metals Depot, 304 round tube listing), a 3.2x margin. pin_fit_fix = 0.05 mm
// is an assumption to tune on a test print.
pin_od          = 7.9375;
pin_id          = 4.6355;
pin_xhole_dia   = 2.4;
pin_fit_fix     = 0.05;
pivot_pin_dia   = pin_od;   // name kept: the CI SCAD sanity check looks for it
pin_bore_fix    = pin_od + pin_fit_fix;
assert(pin_id >= pin_xhole_dia && wire_tunnel_dia >= pin_xhole_dia, "wire path through the pin is blocked");
assert((bone_width - servo_pocket_w)/2 >= 3.0, "servo pocket side wall under 3 mm");

module smooth_bar(l, w, d, r) {
    hull() {
        translate([r, r, 0]) cylinder(r=r, h=d);
        translate([w - r, r, 0]) cylinder(r=r, h=d);
        translate([r, l - r, 0]) cylinder(r=r, h=d);
        translate([w - r, l - r, 0]) cylinder(r=r, h=d);
    }
}

module femur_segment() {
    cx = bone_width/2;
    difference() {
        union() {
            // servo section, full width, smooth continuous fillets
            smooth_bar(bone_length - clevis_len + 25, bone_width, bone_depth, outer_radius);
            // clevis section, narrower, overlapping the servo section by 25 mm
            translate([(bone_width - clevis_w)/2, bone_length - clevis_len, 0])
                smooth_bar(clevis_len, clevis_w, bone_depth, outer_radius);
        }

        // Internal central wire tunnel along neutral bending axis
        translate([cx, bone_length/2, bone_depth/2])
            rotate([90, 0, 0])
            cylinder(r=wire_tunnel_dia/2, h=bone_length + 2, center=true);

        // Knee joint clevis cutout (Dual-shear pocket)
        translate([cx, bone_length - 10, bone_depth/2])
            cube([clevis_w - 8, 22, bone_depth + 2], center=true);

        // Transverse pivot hole for knee hinge pin (through the clevis section only)
        translate([(bone_width - clevis_w)/2 - 1, bone_length - 10, bone_depth/2])
            rotate([0, 90, 0])
            cylinder(r=pin_bore_fix/2, h=clevis_w + 2);

        // Recess for the serial servo (Dynamixel MX-64)
        translate([(bone_width - servo_pocket_w)/2, 15, bone_depth - servo_pocket_d])
            cube([servo_pocket_w, servo_pocket_l, servo_pocket_d + 1]);
    }
}

if (knee_block == "ak45") ak_femur_bar_frame(); else femur_segment();
