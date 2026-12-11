// Unit-1 spine module (JAD-83, items 1 and 6 of the full-articulation list; concepts Craig approved 2026-12-10 4:05 AM PT).
// Units: mm. CONCEPT envelopes and interfaces, not stress-checked parts. Numbers: bom/articulation.py, docs/articulation/SPINE.md.
//
// Chain, bottom to top: pelvis (lower pod half: battery and heavy parts stay here) -> LOWER FLANGE on the torso floor ->
// hollow bearing ring (part TBD, for the fabricator) -> UPPER FLANGE with the ring gear -> waist YAW (+-45 deg, XM430-W350-T on the
// lower flange driving the ring gear through a 2.5:1 pinion) -> PITCH YOKE (two cheeks) -> spine PITCH axis (lateral, Y) ->
// CubeMars AK45-10 on the left cheek, plain bearing on the right cheek, balanced torsion-spring assist on the right cheek ->
// CHEST plate (upper pod half, finger servo pack, shoulder girdle, neck).
// The harness passes up the hollow ring bore (bore_d), then in front of the AK45 through a service loop at the pitch axis.
//
// Frame: X forward, Y left, Z up from the hip axis (the sim's pelvis origin). The waist plane is at 0.40 torso height
// (sim/mujoco/walk_mode_model.py waist_frac).
//
// Render: openscad --hardwarnings -D 'variant="M"' -D 'part="assembly"' -D yaw=30 -D bend=30 -o spine_M.png spine.scad
// part: "assembly", "lower_flange", "upper_flange", "yoke", "chest_plate", "servos" (envelopes), "printed" (all printed parts)

variant = "M";
part    = "assembly";
yaw     = 0;      // deg, waist yaw (+ = chest turns left), travel -45 .. +45
bend    = 0;      // deg, spine pitch (+ = flexion, chest forward), travel -20 .. +45
$fn = 48;

// [name, s, wall_k, H, torso depth, torso width, torso height] (sim/mujoco/build_model.py; S depth 116 = the accepted S torso)
VARIANTS = [
    ["S",    1.00,  1.0, 449, 116.0,  85.76, 129.31],
    ["HD-S", 1.075, 1.5, 483,  75.25, 92.25, 139.10],
    ["M",    1.15,  1.0, 516,  80.5,  98.56, 148.61],
    ["HD-M", 1.225, 1.5, 550,  85.75, 105.05, 158.40],
    ["L",    1.30,  1.0, 584,  91.0, 111.54, 168.19],
    ["HD",   1.30,  1.5, 584,  91.0, 111.54, 168.19],
];
V      = VARIANTS[search([variant], VARIANTS)[0]];
s      = V[1];
wall_k = V[2];
td     = V[4];
tw     = V[5];
th     = V[6];

// ---- parameters (ESTIMATES unless sourced) ----
yaw_rom   = 45;               // Craig 4:05 AM PT
flex_rom  = 45;  ext_rom = 20; // Jade's call (human thoracolumbar 90 / 30, VA reference)
z_waist   = 0.40 * th;        // waist plane above the hip axis
ring_od   = 0.70 * min(td, tw);   // flange OD; the hollow bearing ring sits inside it
bore_d    = 24.0 * s;         // harness bore through the ring (docs/mechanical/SPINE_OPENING.md sizes the bundle; TBD recheck)
flange_t  = 4.0 * s * wall_k;
ring_h    = 8.0 * s;          // bearing ring envelope height (part TBD)
gear_ratio = 2.5;             // pinion : ring gear (Jade's call)
// XM430-W350-T 28.5 x 46.5 x 34.0 (sim/mujoco/servos.py), shaft vertical, body hanging below the lower flange, behind the bore
xm = [28.5, 46.5, 34.0];
// CubeMars AK45-10 V3.0 53 x 53 x 43 (sim/mujoco/servos.py), axis along Y on the left cheek
ak_d = 53.0;  ak_l = 43.0;
cheek_t = 4.0 * s * wall_k;
cheek_h = 60.0 * s;   cheek_d = 40.0 * s;
pitch_z = z_waist + flange_t * 2 + ring_h + ak_d / 2 + 2;      // pitch axis height above the hip axis
chest_t = 4.0 * s * wall_k;

module lower_flange() {
    translate([0, 0, z_waist]) difference() {
        cylinder(d = ring_od, h = flange_t);
        translate([0, 0, -1]) cylinder(d = bore_d, h = flange_t + 2);
        // XM430 shaft hole, offset so the pinion meshes the ring gear (centre distance = ring pitch radius x (1 + 1/ratio))
        translate([-(ring_od / 2 - 6 * s), 0, -1]) cylinder(d = 8, h = flange_t + 2);
    }
}

module bearing_ring() {   // envelope of the hollow bearing ring (part for the fabricator)
    translate([0, 0, z_waist + flange_t]) difference() {
        cylinder(d = ring_od - 8 * s, h = ring_h);
        translate([0, 0, -1]) cylinder(d = bore_d + 4, h = ring_h + 2);
    }
}

module upper_flange() {
    translate([0, 0, z_waist + flange_t + ring_h]) difference() {
        union() {
            cylinder(d = ring_od, h = flange_t);
            // ring gear rim, under the flange edge (teeth not drawn; module and tooth count for the fabricator)
            translate([0, 0, -ring_h]) difference() {
                cylinder(d = ring_od, h = ring_h);
                translate([0, 0, -1]) cylinder(d = ring_od - 6 * s, h = ring_h + 2);
            }
        }
        translate([0, 0, -ring_h - 1]) cylinder(d = bore_d, h = flange_t + ring_h + 2);
    }
}

module xm430() {
    color("dimgray") translate([-(ring_od / 2 - 6 * s) - xm[0] / 2, -xm[1] / 2 + 10, z_waist - xm[2]]) cube(xm);
}

module yoke() {   // two cheeks standing on the upper flange; the pitch axis runs through both
    z0 = z_waist + 2 * flange_t + ring_h;
    for (sy = [-1, 1])
        translate([-cheek_d / 2, sy > 0 ? tw / 2 - 6 * s - cheek_t : -tw / 2 + 6 * s, z0])
            difference() {
                cube([cheek_d, cheek_t, cheek_h]);
                translate([cheek_d / 2, -1, pitch_z - z0]) rotate([-90, 0, 0]) cylinder(d = 8 * s, h = cheek_t + 2);
            }
}

module ak45() {
    color("silver") translate([0, tw / 2 - 6 * s - cheek_t, pitch_z]) rotate([90, 0, 0]) cylinder(d = ak_d, h = ak_l);
}

module spring_drum() {   // balanced torsion-spring assist on the right cheek (spring part TBD, for the fabricator)
    color("orange") translate([0, -tw / 2 + 6 * s + cheek_t, pitch_z]) rotate([-90, 0, 0]) cylinder(d = 24 * s, h = 8 * s);
}

module chest_plate() {   // the chest frame's floor ring, carried by the AK45 output and the right bearing; open in the middle
    fw = 8.0 * s;          // frame width (ESTIMATE)
    translate([-td / 2 + 2, -tw / 2 + 2, pitch_z + ak_d / 2 + 2]) difference() {
        cube([td - 4, tw - 4, chest_t]);
        translate([fw, fw, -1]) cube([td - 4 - 2 * fw, tw - 4 - 2 * fw, chest_t + 2]);
    }
}

module upper_moving() {   // everything above the yaw bearing turns with yaw
    upper_flange(); yoke(); ak45(); spring_drum();
    translate([0, 0, pitch_z]) rotate([0, bend, 0]) translate([0, 0, -pitch_z]) chest_plate();
}

module printed() { lower_flange(); upper_flange(); yoke(); chest_plate(); }

if (part == "assembly") {
    lower_flange(); bearing_ring(); xm430();
    rotate([0, 0, yaw]) upper_moving();
    // torso outline (ghost) for scale
    %translate([-td / 2, -tw / 2, 0]) cube([td, tw, th]);
} else if (part == "lower_flange") lower_flange();
else if (part == "upper_flange") upper_flange();
else if (part == "yoke") yoke();
else if (part == "chest_plate") chest_plate();
else if (part == "servos") { xm430(); ak45(); }
else if (part == "printed") printed();
else if (part == "printed_yaw") { lower_flange(); upper_flange(); }
else if (part == "printed_pitch") { yoke(); chest_plate(); }

echo(str("SPINE ", variant, ": waist z ", z_waist, " pitch axis z ", pitch_z, " (torso height ", th, "), chest plate z ",
         pitch_z + ak_d / 2 + 2, ", ring OD ", ring_od, ", bore ", bore_d));
