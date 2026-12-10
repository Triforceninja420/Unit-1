// Unit-1: ankle plantar spring line (docs/mechanical/TOE_TENDON_REDESIGN.md), the parts this job draws. Units: mm.
// THIGH MOUNT (Craig's decision, 2026-12-10, 2:01 AM PT for S; Jade's conservative call for the other sizes): the spring sits
// on the MEDIAL face of the thigh, its axis on the knee's medial plane x = x_E; the line runs straight down that plane to the
// EYELET POST on the knee axis (medial face of cheek A), then down the medial side of the shank in free space to the IDLER,
// which is coaxial with the ankle pitch axis (moment arm = line-centre radius RA at every pitch angle) -> FAIRLEAD on the cradle
// in the idler plane -> FAIRLEAD at the roll axis -> along the roll axis through the heel base's rear stub (2.0 mm bore, ankle
// job) -> heel-base guide -> along the sole -> ANCHOR under the forefoot at the MTP line.
// Tension T gives a plantarflexion moment T x RA on the foot. A line through the knee axis gives no knee torque and no length
// change (section 12 of the doc gives the effect of the real eyelet radius). The spring is a bought part, TBD for the
// fabricator, drawn only as an envelope (spring_env, per-size OD and length from sim/toe_thigh_mount.py). The preload adjuster
// (a miniature turnbuckle or line clamp, part TBD) is drawn only as the envelope adjuster_env.
//
// Stock parts referenced (not drawn): 688ZZ 8 x 16 x 5 mm bearing (the bearing docs/mechanical/ANKLE_STAGE.md section 5 sourced;
// one per idler), M3 screws (repo screw kits), 0.80 mm tendon line (BOM row), crimp sleeve (TBD).
// The parts do not scale with s: the line, bearing and screws do not scale (same as the ankle stops).
//
// Render: openscad --hardwarnings -D 'part="idler"' -o idler.stl toe_tendon_spring.scad
// part: "idler", "eyelet_post", "thigh_anchor", "anchor", "fairlead", "spring_env", "adjuster_env", "all"; superseded: "tensioner", "slider"

part = "all";
variant = "S";   // S, HD-S, M, HD-M, L, HD: sets the eyelet post length and the thigh anchor arm (sim/toe_thigh_mount.py layout, doc section 12)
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

// Eyelet post: screws into cheek A's medial face (shank yoke, knee job's part; a boss and an M3 tap there are a request to the knee job),
// on the knee axis. Local frame: z = the knee axis (pointing medial), base at z = 0. The cross bore along Y is the line eyelet:
// its centre is E, POST = 4.0 mm from the cheek face (2.75 mm at S, so the S legs clear each other with 3 mm skin on each facing
// surface, docs/mechanical/TOE_TENDON_REDESIGN.md 12.8), with a 1.0 mm bell-mouth radius at both ends (the line bears on the bell).
POST   = variant == "S" ? 2.75 : 4.0;
HEAD_D = 7.0;
HEAD_T = 3.0;
module eyelet_post() {
    difference() {
        union() {
            cylinder(d = 8, h = POST - HEAD_T / 2);
            translate([0, 0, POST - HEAD_T / 2]) cylinder(d = HEAD_D, h = HEAD_T);
        }
        translate([0, 0, -0.01]) cylinder(d = 2.5, h = 2.0);                       // M3 tap hole (an M3 stud from a cheek A boss: the knee job's request)
        translate([0, 0, POST]) rotate([90, 0, 0]) cylinder(d = 1.4, h = HEAD_D + 1, center = true);   // line bore along Y through E
        for (sg = [-1, 1]) translate([0, sg * HEAD_D / 2, POST]) rotate([sg * 90, 0, 0]) translate([0, 0, -1.0])
            cylinder(d1 = 1.4, d2 = 3.4, h = 1.0 + 0.01);                          // bell mouth, 1.0 mm radius equivalent
    }
}

// Thigh anchor: bolts to the femur's medial face with 2 x M3 along X, an arm carries the spring's upper hook pin to the spring axis.
// Local frame: x = femur medial face normal (the plate's back face at x = 0, arm grows toward -x = medial), y along the femur (distal +),
// z front. ARM = distance from the femur medial face to the spring axis (x_E - fx0 per size, doc section 12).
// ARM by variant = |x_E - fx0| from sim/toe_thigh_mount.py layout (S 8.95, HD-S 8.48, M 9.78, HD-M 7.85, L 9.36, HD 7.54).
ARM_V = [["S", 8.95], ["HD-S", 8.48], ["M", 9.78], ["HD-M", 7.85], ["L", 9.36], ["HD", 7.54]];
ARM = ARM_V[search([variant], ARM_V)[0]][1];
module thigh_anchor(arm = ARM) {
    difference() {
        union() {
            translate([-3, 0, -8]) cube([3, 20, 16]);                              // plate on the femur face
            translate([-arm - 4, 0, -4]) cube([arm + 4, 10, 8]);                   // arm to the spring axis
        }
        for (z = [-4.5, 4.5]) translate([0.01, 15, z]) rotate([0, -90, 0]) cylinder(d = 3.4, h = 3.2);   // 2 x M3 clearance
        translate([-arm, 4.5, 0]) rotate([90, 0, 0]) translate([0, 0, -1]) cylinder(d = 1.6, h = 12, center = false); // hook cross pin hole along Y
    }
}

// SUPERSEDED shank-mount parts (kept so tools/print_manifest.py still renders them until the manifest job re-points it; the thigh
// mount does not use them: the preload adjuster is now the Ø4 x 30 mm turnbuckle envelope in the free span of the line).
// The spring's upper hook hung from SLIDER; an M3 screw moved the slider in a 16 mm slot (10 mm of travel) to set the preload.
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

// Spring envelope (ESTIMATE, not a part): per-size OD and hook-to-hook length at full working extension, from
// docs/mechanical/TOE_TENDON_REDESIGN.md section 12 (sim/toe_thigh_mount.py). Defaults are the S spring.
SP_OD = 12.4;
SP_L  = 59.0;
module spring_env() { cylinder(d = SP_OD, h = SP_L); }

// Preload adjuster envelope (ESTIMATE, not a part): a miniature turnbuckle or set-screw line clamp, in the free span of the
// line on the medial side of the shank. Sourcing is for the fabricator.
module adjuster_env() { cylinder(d = 4.0, h = 30); }

if (part == "idler") idler();
else if (part == "eyelet_post") eyelet_post();
else if (part == "thigh_anchor") thigh_anchor();
else if (part == "tensioner") tensioner();
else if (part == "slider") slider();
else if (part == "anchor") anchor();
else if (part == "fairlead") fairlead();
else if (part == "spring_env") spring_env();
else if (part == "adjuster_env") adjuster_env();
else {
    idler();
    translate([30, 0, 0]) eyelet_post();
    translate([75, 0, 0]) thigh_anchor();
    translate([95, 0, 0]) anchor();
    translate([115, 0, 0]) fairlead();
}
