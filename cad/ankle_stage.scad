// Unit-1: ankle 2.5:1 spur stage on the Feetech STS3250 (docs/mechanical/ANKLE_STAGE.md). Units: mm.
// CONCEPT envelope study, not a finished part. Status (2026-12-10): Craig's pick A1 at 6:31 AM PT puts the stage on the ankle PITCH servo
// at all six sizes (1 per ankle, 2 per robot; roll direct); it is in the BOM and the mass model and reserved as a keep-out in
// cad/ankle_joint.scad (stage_mode="pitch"), not yet drawn into the joint (docs/mechanical/ANKLE_JOINT.md section 14). Earlier: approved pending
// the sim at 2026-12-09 11:21 PM PT and failed Craig's condition per the parent's 11:46 PM PT relay (docs/DECISIONS.md sim step 3 entry).
//
// One stage per ankle servo as studied (4 per robot); Craig's A1 uses it on the pitch servo only (2 per robot): pinion (KHK SS1-20, module 1, 20 T) on the servo's 25T horn, output gear
// (50 T, module 1, lightened) on a 8 mm output shaft 35 mm from the servo axis. Ratio 2.5, centre distance 35 mm.
// Tooth form is drawn as a trapezoid (envelope only, NOT involute). Gear stock and ratings: docs/mechanical/ANKLE_STAGE.md section 5.
//
// Axes: servo output (shaft) axis = Z through the origin, +Z out of the horn face. The servo body is x -36.2 .. +9.0 (the
// shaft is 9.0 mm from one end of the 45.22 mm length: read from the Feetech wiki drawing, +-0.5 mm, to confirm on a sample),
// y +-12.36, z -31.6 .. +3.4 (35 mm incl. the 3.4 mm horn boss). The output gear sits at x = -centre_distance, over the
// servo body. The 4 x M2 ear holes are drawn at the pixel-measured positions of that drawing (TBD, confirm on a sample).
//
// openscad --hardwarnings -D 'part="assembly"' -o ankle_stage.stl ankle_stage.scad
// part: "assembly" (everything), "gear", "pinion", "plates", "envelope" (bounding box of the stage plus the servo)
part = "assembly";
$fn = 40;

m      = 1.0;          // module
z_in   = 20;           // pinion teeth
z_out  = 50;           // output gear teeth
ratio  = z_out / z_in;
cd     = m * (z_in + z_out) / 2;   // centre distance
face   = 10;           // face width (KHK SS1-20 / SS1-50)
// servo STS3250 (Feetech datasheet A/0)
sv_L = 45.22; sv_W = 24.72; sv_H = 35; shaft_from_end = 9.0; horn_h = 3.4;
// plates (6061, ESTIMATE thicknesses) and Z stack
in_t = 5;  in_z0 = 4.0;                   // inner plate, 4 mm standoff above the servo face (clears the 3.4 mm horn boss)
mesh_z0 = in_z0 + in_t + 0.5;             // gear plane
out_z0 = mesh_z0 + face + 0.5;            // outer plate
out_t = 5;
shaft_top = 35;                           // output shaft end (joint interface TBD)
brg_od = 16; brg_id = 8; brg_w = 5;       // 688ZZ
od_in = m * (z_in + 2); od_out = m * (z_out + 2);
post_xy = [[-14, 23], [-14, -23]];        // tie posts, outside both gear outlines
ear = [[-8.4, 9.2], [-8.4, -9.2], [-30.0, 9.2], [-30.0, -9.2]];   // M2 ear holes (TBD, from the drawing)

// ---- checks (envelope level)
assert(abs(cd - 35) < 1e-9, "centre distance should be 35 mm");
assert(abs(ratio - 2.5) < 1e-9, "ratio should be 2.5");
assert(od_in / 2 + od_out / 2 < cd + m * 2.5, "gear outside diameters overlap beyond the mesh depth");
for (p = post_xy) {
    assert(norm([p[0] + cd, p[1]]) - 3 > od_out / 2 + 1, "tie post touches the output gear");
    assert(norm(p) - 3 > od_in / 2 + 1, "tie post touches the pinion");
}
assert(mesh_z0 > horn_h, "gear plane must clear the horn boss");

module tooth_outline(n, mod) {
    rp = mod * n / 2; ra = rp + mod; rr = rp - 1.25 * mod;
    a = 360 / n;
    polygon(points = [for (i = [0 : n - 1]) each [
        [rr * cos(i * a), rr * sin(i * a)],
        [ra * cos(i * a + a * 0.22), ra * sin(i * a + a * 0.22)],
        [ra * cos(i * a + a * 0.40), ra * sin(i * a + a * 0.40)],
        [rr * cos(i * a + a * 0.62), rr * sin(i * a + a * 0.62)]]]);
}

module pinion() {
    // KHK SS1-20 trimmed to a plain gear, 6 mm bore for the horn adapter; hub down to the horn, stub up to the outer bearing
    translate([0, 0, mesh_z0]) difference() {
        linear_extrude(face) tooth_outline(z_in, m);
        translate([0, 0, -1]) cylinder(d = 6, h = face + 2);
    }
    translate([0, 0, horn_h]) cylinder(d = 12, h = mesh_z0 - horn_h);           // adapter on the horn
    translate([0, 0, mesh_z0 + face]) cylinder(d = brg_id, h = out_z0 + 4.5 - (mesh_z0 + face));   // stub into the outer bearing
}

module output_gear() {
    translate([-cd, 0, 0]) {
        // rim 20..24.5 (tooth outline), web 3 mm with 5 holes, hub 16 mm OD
        translate([0, 0, mesh_z0]) difference() {
            union() {
                linear_extrude(face) difference() { tooth_outline(z_out, m); circle(r = 20); }
                translate([0, 0, face / 2 - 1.5]) linear_extrude(3) difference() { circle(r = 20.2); circle(r = 8); }
                cylinder(d = 16, h = face);
            }
            translate([0, 0, -1]) cylinder(d = brg_id, h = face + 2);
            for (k = [0 : 4]) rotate(72 * k + 36) translate([14, 0, face / 2 - 3]) cylinder(d = 9, h = 6);
        }
        // output shaft
        translate([0, 0, in_z0 + 1]) cylinder(d = brg_id, h = shaft_top - in_z0 - 1);
    }
}

module plate(z0, t, ring_r) {
    translate([0, 0, z0]) linear_extrude(t) difference() {
        hull() {
            circle(r = 12);
            translate([-cd, 0]) circle(r = ring_r);
            for (p = post_xy) translate(p) circle(r = 4.5);
            if (z0 < 10) for (e = ear) translate(e) circle(r = 3.5);
        }
        circle(r = 7);                                   // horn adapter clearance (inner) or bearing seat (outer)
        translate([-cd, 0]) circle(d = brg_od);
        for (p = post_xy) translate(p) circle(d = 3.2);  // M3 tie rods
        if (z0 < 10) for (e = ear) translate(e) circle(d = 2.2);   // M2 ear holes (standoffs)
    }
}

module plates() {
    plate(in_z0, in_t, 14);
    plate(out_z0, out_t, 14);
    for (p = post_xy) translate([p[0], p[1], in_z0 + in_t]) cylinder(d = 6, h = out_z0 - in_z0 - in_t);
}

module servo() {
    color("gray") translate([-(sv_L - shaft_from_end), -sv_W / 2, -(sv_H - horn_h)]) cube([sv_L, sv_W, sv_H - horn_h]);
    cylinder(d = 12, h = horn_h);
}

if (part == "assembly") { servo(); color("silver") pinion(); color("steelblue") output_gear(); color("goldenrod") plates(); }
else if (part == "gear") output_gear();
else if (part == "pinion") pinion();
else if (part == "plates") plates();
else if (part == "envelope") {
    // bounding box of servo + stage: x -(cd + od_out/2) .. +12 (plate ring), y +-27.5 (tie posts), z -31.6 .. shaft_top
    translate([-(cd + od_out / 2), -27.5, -(sv_H - horn_h)]) cube([cd + od_out / 2 + 12, 55, sv_H - horn_h + shaft_top]);
}
