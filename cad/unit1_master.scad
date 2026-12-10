// Unit-1: parametric master. One scale parameter per size variant drives the leg segment
// (femur and knee clevis) and reports the per-variant table; the servo pockets do not scale,
// they step only between real servo classes (dxl_servos.scad). Units: mm.
//
// Render one variant:  openscad -D 'variant="M"' -D 'part="femur"' -o femur_M.stl unit1_master.scad
// part: "femur" (default; the AK45-10 knee femur), "femur_xh540" (the old clevis femur), "hip_block", "shoulder_block".
// AK45 KNEE APPLIED (Craig-approved 2026-12-09 11:37 PM PT): part "femur" is the AK45 knee block femur from
// cad/ak45_knee_lib.scad (all knee parts and all six sizes: cad/ak45_knee.scad; docs/mechanical/AK45_KNEE_BLOCK.md). The pocket and
// clevis numbers below are the XH540-era femur, kept for "femur_xh540", the sim and the variant table until those switch.
//
// Variant table (docs/overview/SCALE.md, "Size variants"):
//   S  = base size, s = 1.00, 110 mm links, H ~449 mm (bottom of the locked 450-600 mm class)
//   M  = s 1.15, H ~516 mm;  L = s 1.30, H ~584 mm
//   HD = Heavy-Duty: L geometry (s 1.30) with spar walls x1.5, deeper bar and the 3/8 in knee pin.
//   HD-S = HD parameters at s = 1.075, H ~483 mm;  HD-M = HD parameters at s = 1.225, H ~550 mm (adopted 2026-12-09 11:58 PM PT).
// What scales with s: link length, bar depth, spar wall, wire tunnel, clevis width and length.
// What does not: servo pockets, pocket depth, servo clusters.
// KNEE SERVO CHANGE OPEN (Craig-approved 2026-12-09 10:17 PM PT): the knee is now the XH540-W150-T, the same
// 33.5 x 58.5 x 44 mm body and 165 g as the XM540-W270-T it replaces (hip roll stays XM540-W270-T).
// The femur pocket below is still the MX-64AT pocket (41.2 x 62.1 x 18 mm, CI-checked keys); the XH540
// body fits inside it with 3.4 mm of side play and 1.8 mm of end play and stands 3 mm prouder (44 vs 41 mm).
// Needed: a fitted X540 pocket (34.5 x 59.5 mm) or an adapter plate, the X540-frame hole pattern (ROBOTIS
// drawing not read) and the knee pivot bearing seat; not changed here because the pocket width sets
// bone_width and the variant table in docs/overview/SCALE.md (sim/variants.py), which must be re-run with it.
include <dxl_servos.scad>
include <servo_cluster.scad>

variant = "S";
part    = "femur";
include <ak45_knee_lib.scad>   // after `variant` (the library reads it)
$fn = 48;

// [name, s, wall_k, pin_od, pin_id, height_mm]
// Knee pins: 304 tube. 5/16 x 0.065 in: Speedy Metals 4464 (OD 7.9375, ID 4.6355 mm).
// 3/8 x 0.065 in: Speedy Metals 4468, speedymetals.com/p-4468-38-od-x-0065-wall-tube-304-stainless-steel-annealed.aspx
// (OD 9.525, ID 6.223 mm, ASTM A269/A213; also Online Metals 12919, U.S. Plastic 32954).
VARIANTS = [
    ["S",  1.00, 1.0, 7.9375, 4.6355, 449],
    ["M",  1.15, 1.0, 7.9375, 4.6355, 516],
    ["L",  1.30, 1.0, 9.525,  6.223,  584],
    ["HD", 1.30, 1.5, 9.525,  6.223,  584],
    ["HD-S", 1.075, 1.5, 9.525, 6.223, 483],   // adopted 2026-12-09 11:58 PM PT: HD parameters at s = 1.075
    ["HD-M", 1.225, 1.5, 9.525, 6.223, 550],   // adopted 2026-12-09 11:58 PM PT: HD parameters at s = 1.225
];
function vrow(n) = VARIANTS[search([n], VARIANTS)[0]];

V        = vrow(variant);
s        = V[1];
wall_k   = V[2];

// base (S) numbers equal cad/femur_knee.scad (test/mechanical/test_cad_consistency.py checks)
base_link   = 110.0;
base_wall   = 3.4;     // spar side wall beside the MX-64 pocket at S
base_depth  = 22.0;
base_tunnel = 7.0;
base_slot   = 23.0;    // clevis slot (tibia tongue + clearance)
base_arm    = 4.0;     // clevis arm thickness each side
outer_radius = 6.0;

servo_pocket_w = mx64_w + 2*dxl_clearance;   // 41.2, all variants
servo_pocket_l = mx64_h + 2*dxl_clearance;   // 62.1, all variants
servo_pocket_d = 18.0;                       // all variants

bone_length  = base_link * s;
spar_wall    = base_wall * s * wall_k;
bone_width   = servo_pocket_w + 2*spar_wall;
bone_depth   = base_depth * s * (1 + (wall_k - 1)/2);
wire_tunnel  = base_tunnel * s;
clevis_slot  = base_slot * s;
clevis_arm   = base_arm * s * wall_k;
clevis_w     = clevis_slot + 2*clevis_arm;
clevis_len   = 50.0 * s;
pocket_y0    = 15.0 * s;
pin_y        = bone_length - 10.0 * s;
pin_od       = V[3];
pin_id       = V[4];
pin_fit_fix  = 0.05;
pin_xhole    = 2.4;

assert(spar_wall >= 3.0, "spar wall under 3 mm");
assert(clevis_w <= bone_width, "clevis wider than the bar");
assert(pocket_y0 + servo_pocket_l < bone_length - clevis_len + 25*s, "pocket runs into the clevis section");
assert(pin_id >= pin_xhole, "wire path through the pin is blocked");

echo(str("VARIANT ", variant, " s=", s, " link=", bone_length, " H=", V[5], " spar_wall=", spar_wall,
         " bone_w=", bone_width, " bone_d=", bone_depth, " tunnel=", wire_tunnel, " clevis_w=", clevis_w,
         " pin=", pin_od, "/", pin_id, " pocket=", servo_pocket_w, "x", servo_pocket_l, "x", servo_pocket_d));

module m_bar(l, w, d, r) {
    hull() for (x = [r, w - r]) for (y = [r, l - r]) translate([x, y, 0]) cylinder(r=r, h=d);
}

module master_femur() {
    cx = bone_width/2;
    difference() {
        union() {
            m_bar(bone_length - clevis_len + 25*s, bone_width, bone_depth, outer_radius);
            translate([(bone_width - clevis_w)/2, bone_length - clevis_len, 0])
                m_bar(clevis_len, clevis_w, bone_depth, outer_radius);
        }
        translate([cx, bone_length/2, bone_depth/2]) rotate([90, 0, 0])
            cylinder(r=wire_tunnel/2, h=bone_length + 2, center=true);
        translate([cx, pin_y, bone_depth/2])
            cube([clevis_slot, 22*s, bone_depth + 2], center=true);
        translate([(bone_width - clevis_w)/2 - 1, pin_y, bone_depth/2]) rotate([0, 90, 0])
            cylinder(r=(pin_od + pin_fit_fix)/2, h=clevis_w + 2);
        translate([(bone_width - servo_pocket_w)/2, pocket_y0, bone_depth - servo_pocket_d])
            cube([servo_pocket_w, servo_pocket_l, servo_pocket_d + 1]);
    }
}

if (part == "femur") ak_femur_bar_frame();
else if (part == "femur_xh540") master_femur();
else if (part == "hip_block") servo_cluster(["xm430", "xm540", "mx"]);
else if (part == "shoulder_block") servo_cluster(["mx", "mx", "xm430"]);
