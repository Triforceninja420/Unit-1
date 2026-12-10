// Unit-1: AK45-10 knee flexion-stop pad (JAD-65, checklist item 45; seated-crouch end of the knee range). Units: mm.
// A cast elastomer bumper in a pocket in the femur neck's back face, where the yoke's flat flexion face lands at the 140 deg
// hard stop (cad/ak45_knee_lib.scad: soft 135 deg, hard 140 deg; the shared library is included unchanged). The rule is the one of
// docs/mechanical/JOINT_STOPS.md section 3.1: bumper (first pad contact) = soft + 2 deg = 137 deg, hard = soft + 5 deg = 140 deg, so the pad is
// proud of the rigid face by what the face-to-neck wedge opens in 3 deg, and at most 45 % compressed (rule: 50 %) when the face lands.
// Numbers and checks: bom/knee_pad.py, docs/mechanical/KNEE_PAD.md. All values are ESTIMATES from the drawn geometry; no tibia is drawn.
//
// openscad --hardwarnings -D 'variant="HD-M"' -D 'part="femur"' -o femur_pad_HD-M.stl cad/knee_pad.scad
// part: "femur" (the AK45 femur with the pad pocket and key holes), "pad" (the cast pad in place), "assembly" (femur, pad, yoke at
//       `knee` deg), "section" (assembly cut at x = mid pad).
// variant: "S", "HD-S", "M", "HD-M", "L", "HD".
variant = "S";
part    = "assembly";
knee    = 140;       // knee flexion for the assembly render, deg
$fn = 48;
include <ak45_knee_lib.scad>

pad_phi_b  = 3.0;                      // bumper arc, deg (hard 140 minus bumper 137)
pad_s0     = sqrt(ak_rin * ak_rin - ak_h * ak_h);      // flat face starts here along the face from the foot point (inner ring edge)
pad_s1     = sqrt(ak_rout * ak_rout - ak_h * ak_h);    // and ends here (outer ring edge)
pad_p      = pad_s0 * sin(pad_phi_b) - ak_h * (1 - cos(pad_phi_b));   // proud height: the wedge gap of the inner edge at 137 deg
pad_t      = max(2.0, ceil(2 * pad_p / 0.45) / 2);     // pad thickness: at least 2.0 mm and p / t <= 0.45 (5 % margin on the 50 % rule), up to 0.5 mm
pad_depth  = pad_t - pad_p;            // pocket depth into the neck
pad_ya     = -(pad_s0 * cos(pad_phi_b) - ak_h * sin(pad_phi_b)) + 0.5;   // pad edge nearest the axis (y), 0.5 mm past the first-contact line
pad_yb     = -(pad_s1 + 1.0);          // far edge
pad_x0     = ak_xn0 + 3.0;
pad_x1     = ak_xmed - 3.0;
pad_r      = 1.0;                      // corner radius
pad_nkey   = floor((pad_x1 - pad_x0) / 12);            // key holes (the cast fills them)
pad_key_d  = 2.0;
pad_key_h  = 1.5;
pad_zfloor = -ak_h + pad_depth;        // pocket floor

assert(pad_p >= 0.5 && pad_p <= 2.5, "pad proud height out of range");
assert(pad_t >= 2.0 && pad_p <= 0.45 * pad_t + 1e-9, "pad thinner than 2 mm or over 45 % compression");
assert(pad_yb < pad_ya - 3.0, "pad shorter than 3 mm");
assert(sqrt(pad_ya * pad_ya + pad_zfloor * pad_zfloor) >= ak_bore / 2 + 2.0, "pocket floor within 2 mm of the motor bore");
assert(pad_zfloor + pad_key_h < ak_h - 6.0 - 2.0, "key holes within 2 mm of the cable channel");
assert(pad_x1 - pad_x0 >= 20, "pad narrower than 20 mm");

echo(str("KNEE_PAD ", variant, " s0=", pad_s0, " s1=", pad_s1, " p=", pad_p, " t=", pad_t, " depth=", pad_depth, " ya=", pad_ya, " yb=", pad_yb,
         " x0=", pad_x0, " x1=", pad_x1, " nkey=", pad_nkey));

module pad_outline() {   // rounded rectangle in (x, y)
    hull() for (x = [pad_x0 + pad_r, pad_x1 - pad_r]) for (y = [pad_yb + pad_r, pad_ya - pad_r]) translate([x, y]) circle(r = pad_r);
}
module pad_keys(extra) {
    for (i = [0 : pad_nkey - 1]) translate([pad_x0 + (i + 0.5) * (pad_x1 - pad_x0) / pad_nkey, (pad_ya + pad_yb) / 2, pad_zfloor - 0.01])
        cylinder(d = pad_key_d + extra, h = pad_key_h + 0.01);
}
module pad_pocket() {
    translate([0, 0, -ak_h - 2]) linear_extrude(height = 2 + pad_depth) pad_outline();
    pad_keys(0);
}
module knee_pad_femur() { difference() { ak_femur(); pad_pocket(); } }
module knee_pad() {      // the cast pad in place: proud by pad_p below the neck back face
    translate([0, 0, -ak_h - pad_p]) linear_extrude(height = pad_t) pad_outline();
    pad_keys(0);
}
module knee_pad_assembly() {
    color("lightgray") knee_pad_femur();
    color("darkgreen") knee_pad();
    color("silver") ak_plate();
    color("gold") ak_tube();
    color("dimgray") ak_motor();
    rotate([-knee, 0, 0]) { color("steelblue") ak_yoke(); color("orange") ak_drum1(); }
    if (ak_st2) color("tan") ak_drum2();
}

if (part == "femur") knee_pad_femur();
else if (part == "pad") knee_pad();
else if (part == "assembly") knee_pad_assembly();
else if (part == "section") intersection() { knee_pad_assembly(); translate([(pad_x0 + pad_x1) / 2, -300, -300]) cube([200, 600, 600]); }
