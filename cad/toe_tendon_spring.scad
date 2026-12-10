// Unit-1: ankle plantar spring line (docs/TOE_TENDON_REDESIGN.md), the parts this job draws. Units: mm.
// The line reacts on the SHANK: spring on the shank -> line down the back of the leg -> wraps under the IDLER, which is
// coaxial with the ankle pitch axis (moment arm = line-centre radius RA at every pitch angle) -> FAIRLEAD on the cradle in
// the idler plane -> FAIRLEAD at the roll axis -> along the roll axis through the heel base's rear stub (2.0 mm bore,
// ankle job) -> heel-base guide -> along the sole -> ANCHOR under the forefoot at the MTP line.
// Tension T gives a plantarflexion moment T x RA on the foot. Spring rate, preload and stroke: docs/TOE_TENDON_REDESIGN.md
// section 4 (the spring itself is a bought part, TBD for the fabricator, drawn here only as an envelope).
//
// Stock parts referenced (not drawn): 688ZZ 8 x 16 x 5 mm bearing (the bearing docs/ANKLE_STAGE.md section 5 sourced;
// one per idler), M3 screw and M3 hex nut (repo screw kits), 0.80 mm tendon line (BOM row), crimp sleeve (TBD).
// The parts do not scale with s: the line, bearing and screws do not scale (same as the ankle stops).
//
// Render: openscad --hardwarnings -D 'part="idler"' -o idler.stl toe_tendon_spring.scad
// part: "idler", "tensioner", "slider", "anchor", "fairlead", "spring_env", "all"

part = "all";
$fn = 64;

RA        = 12.0;   // line-centre radius on the idler = ankle moment arm (mm)
LINE_D    = 0.8;    // tendon line (BOM: 0.80 mm nylon-coated 1x7)
BRG_OD    = 16.0;   // 688ZZ
BRG_W     = 5.0;
IDLER_W   = 6.0;
GROOVE_W  = 1.2;    // groove width at the line centre
FLANGE_R  = 14.0;   // flange (keeper) radius: 2.0 mm above the line centre
LIP_R     = 7.0;    // bearing retaining lip inner radius (one side, 0.5 mm thick)

module idler() {
    gb = RA - LINE_D / 2;          // groove bottom radius 11.6
    z1 = (IDLER_W - GROOVE_W) / 2; // 2.4
    z2 = z1 + GROOVE_W;            // 3.6
    rotate_extrude()
        polygon([[BRG_OD / 2, 0], [FLANGE_R, 0], [FLANGE_R, z1 - 0.4], [gb + 0.6, z1], [gb, z1 + 0.2],
                 [gb, z2 - 0.2], [gb + 0.6, z2], [FLANGE_R, z2 + 0.4], [FLANGE_R, IDLER_W],
                 [LIP_R, IDLER_W], [LIP_R, IDLER_W - 0.5], [BRG_OD / 2, IDLER_W - 0.5]]);
}

// Shank-side tensioner: the spring's upper hook hangs from SLIDER; an M3 screw from the top moves the slider in a
// 16 mm slot (10 mm of travel) to set the preload (+-5 mm of line = +-15 N at 3 N/mm). Two M3 holes along Y bolt it to the shank.
TB = [14, 12, 30];          // block X x Y x Z
SL = [8.4, 8.4, 16];        // slot for the slider (8.0 square slider + 0.2 clearance a side), travel 16 - 6 = 10 mm
module tensioner() {
    difference() {
        translate([-TB[0] / 2, -TB[1] / 2, 0]) cube(TB);
        translate([-SL[0] / 2, -SL[1] / 2, 6]) cube(SL);                     // slider slot
        translate([0, 0, 6 + SL[2] - 0.01]) cylinder(d = 3.4, h = 20);        // M3 adjusting screw, clearance
        translate([0, 0, -0.01]) cylinder(d = 5.0, h = 6.02);                 // spring hook passes down
        for (z = [4, 26]) translate([TB[0] / 2 - 4, -TB[1] / 2 - 0.01, z]) rotate([-90, 0, 0]) cylinder(d = 3.4, h = TB[1] + 0.02);
    }
}
module slider() {
    difference() {
        translate([-4, -4, 0]) cube([8, 8, 6]);
        translate([0, 0, -0.01]) cylinder(d = 2.6, h = 6.02);                 // M3 thread (tapped) or the nut below
        translate([0, 0, 3.6]) cylinder(d = 6.4, h = 2.5, $fn = 6);           // M3 hex nut trap (5.5 AF)
        translate([-4.01, 0, 1.6]) rotate([0, 90, 0]) cylinder(d = 1.6, h = 8.02); // spring hook cross hole
    }
}

// Forefoot anchor: saddle bonded under the forefoot at the MTP line; the line ends in a crimped loop held in the pocket.
module anchor() {
    difference() {
        translate([-5, -4, 0]) cube([10, 8, 3]);
        translate([-5.01, 0, 1.5]) rotate([0, 90, 0]) cylinder(d = 1.2, h = 6);   // line entry from behind
        translate([1.0, 0, 1.5]) rotate([0, 90, 0]) cylinder(d = 3.2, h = 4.02);  // crimp sleeve pocket
    }
}

// Fairlead: eyelet with a 1.4 mm bore and 0.6 mm entry radius; two per leg (cradle, idler plane; cradle, roll axis).
module fairlead() {
    difference() {
        translate([-3, -3, 0]) cube([6, 6, 5]);
        translate([0, 0, -0.01]) cylinder(d = 1.4, h = 5.02);
        translate([0, 0, -0.01]) cylinder(d1 = 2.6, d2 = 1.4, h = 0.6);
        translate([0, 0, 4.41]) cylinder(d1 = 1.4, d2 = 2.6, h = 0.6);
    }
}

// Spring envelope (ESTIMATE, not a part): docs/TOE_TENDON_REDESIGN.md section 4, OD 9.8 mm, 81 mm at full dorsiflexion.
module spring_env() { cylinder(d = 9.8, h = 81); }

if (part == "idler") idler();
else if (part == "tensioner") tensioner();
else if (part == "slider") slider();
else if (part == "anchor") anchor();
else if (part == "fairlead") fairlead();
else if (part == "spring_env") spring_env();
else {
    idler();
    translate([40, 0, 0]) tensioner();
    translate([40, 0, 8]) slider();
    translate([70, 0, 0]) anchor();
    translate([90, 0, 0]) fairlead();
}
