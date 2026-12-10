// Unit-1: joint hard stops for the joints that used AAOS stand-in ranges (hip pitch / roll / yaw, ankle pitch / roll,
// shoulder pitch / roll / yaw, elbow, forearm roll, wrist flex / deviation, neck tilt, head yaw). Units: mm, deg.
// Craig-approved follow-up, 2026-12-09 11:28 PM PT. Spec, per-joint numbers and limiting factors: docs/mechanical/JOINT_STOPS.md.
//
// One stop set per joint, same three parts at every joint (style of the knee / toe / finger stops: parameters with their
// source, asserts that fail the render if a stop cannot work):
//   "ring"   moving side. An annulus clamped under the servo horn (horn screws; the ROBOTIS / Feetech horn hole patterns
//            are NOT in the repo, so the screw circle is a parameter, TBD) carrying one hardened steel dowel as the lug.
//   "plate"  fixed side. An annulus on the servo case / parent bracket with a raised FENCE over the forbidden arc. The
//            fence's end faces are the RIGID stops, at the hard-stop angle.
//   "pad"    elastomer bumper in a pocket in each fence end face. It stands proud of the rigid face by the bumper arc
//            (hard - bumper = 3 deg), so the dowel touches the pad at the bumper angle and bottoms on the fence at the hard
//            angle. Pad material and part: for the fabricator (docs/mechanical/JOINT_STOPS.md section 6).
// Not here: the ankle (pitch / roll; drawn by the separate ankle CAD job, 20 deg up / 50 deg down) and the knee (changes with
// the AK45-10 knee block of another job; cad/femur_knee.scad keeps its 0-135 deg stop).
// The firmware soft limit sits 2 deg before the pad (soft = hard - 5 deg, the repo's 5 deg ROM buffer).
// The lug radius follows the servo class, not s (the ring sits under the horn); plate and fence thickness scale with
// s x wall_k. Angles come from the generated table cad/joint_stops_data_<size>.scad (sim/joint_stops.py --write).
//
// openscad --hardwarnings -D 'size="M"' -D 'part="set"' -D 'joint="hip_pitch"' -o hip_pitch_M.stl joint_stops.scad
// part: "ring", "plate", "pad", "set" (all three, ring at 0 deg), "overview" (every joint of the size),
//       "hip_context" (thigh with the AK45-10 knee cup vs the pelvis bay with its front-bottom hip relief, at 0, the
//       hip-flexion soft and hard stop), "shoulder_context" (upper arm vs the bay side at roll 0 with the moved-out pivot;
//       ghost: the old 0.259 H / 2 pivot), "neck_context" (raised neck, head at the flexion soft limit). size: S, HD-S, M,
//       HD-M, L, HD. Craig's 2026-12-10 joint-stop decisions: docs/DECISIONS.md.
size  = "M";
part  = "overview";
joint = "hip_pitch";
explode = 0;                  // display only: lift the ring by this much (renders use 14 mm so the fence and pads show)
$fn = 64;

include <joint_stops_data.scad>
SZ = JS_TABLE[search([size], JS_TABLE)[0]];
assert(SZ[0] == size, str("no joint-stop table for size ", size));
s      = SZ[1];
wall_k = SZ[2];
JS     = SZ[3];
C      = SZ[4];
JS_BAY_X = C[0]; JS_BAY_Y = C[1]; JS_HIP_DROP = C[2]; JS_BAY_TOP = C[3]; JS_HIP_Y = C[4]; JS_BONE_W = C[5]; JS_BONE_D = C[6];
JS_L = C[7]; JS_P_EXT = C[8]; JS_KNEE_RB = C[9]; JS_KNEE_ROUT = C[10]; JS_RELIEF = [C[11], C[21]]; JS_ANCHOR = [C[12], C[13], C[14]];
JS_SH_Y = C[15]; JS_TORSO_H = C[16]; JS_BAR_W = C[17]; JS_BAR_D = C[18]; JS_SKIN = C[19]; JS_SH_ABD = C[20];
JS_SH_Y0 = C[22]; JS_NECK_Z = C[23]; JS_HEAD_D = C[24]; JS_HEAD_H = C[25];
clear  = 0.5;                 // Formlabs minimum clearance between parts (docs/overview/DIMENSION_SHEET.md 4a)
plate_t = 3.0 * s * wall_k;   // fixed annulus thickness (ESTIMATE, not stress-checked)
ring_t  = 3.0 * s * wall_k;   // moving annulus thickness (ESTIMATE)
rim     = 1.5;                // fence / ring material either side of the dowel track
bump_arc = 3.0;               // hard - bumper (deg)
pad_min  = 2.0;               // thinnest pad (mm)
screw_d  = 2.2;               // M2 clearance; horn / case screw circle TBD (patterns not in the repo)

function row(n) = JS[search([n], JS)[0]];
// fields: 0 joint, 1 hi name, 2 hi soft, 3 hi bumper, 4 hi hard, 5 lo name, 6 lo soft, 7 lo bumper, 8 lo hard, 9 lug r, 10 dowel d, 11 fence h

module sector(r0, r1, a0, a1, h) {
    // annular sector from angle a0 to a1 (deg, CCW), radii r0..r1, height h
    n = max(2, ceil(abs(a1 - a0) / 3));
    pts = concat([for (i = [0 : n]) let(a = a0 + (a1 - a0) * i / n) [r1 * cos(a), r1 * sin(a)]],
                 [for (i = [n : -1 : 0]) let(a = a0 + (a1 - a0) * i / n) [r0 * cos(a), r0 * sin(a)]]);
    linear_extrude(height = h) polygon(pts);
}

module annulus(r0, r1, h) { difference() { cylinder(r = r1, h = h); translate([0, 0, -1]) cylinder(r = r0, h = h + 2); } }

// derived geometry for one joint row R
function geo(R) = let(rl = R[9], dd = R[10], fh = R[11],
                      d_ang = asin((dd / 2 + clear) / rl),           // dowel half width as an angle at the lug radius
                      r0 = rl - dd / 2 - rim - clear, r1 = rl + dd / 2 + rim + clear,
                      a_hi = R[4] + d_ang, a_lo = 360 - R[8] - d_ang,   // fence faces (rigid stops)
                      pad_p = rl * bump_arc * PI / 180,                 // pad protrusion (mm of arc)
                      pad_t = max(pad_min, 2 * pad_p))                  // 50 % maximum compression
                 [rl, dd, fh, d_ang, r0, r1, a_hi, a_lo, pad_p, pad_t];

module plate(R) {
    G = geo(R);
    rl = G[0]; fh = G[2]; r0 = G[4]; r1 = G[5]; a_hi = G[6]; a_lo = G[7]; pad_p = G[8]; pad_t = G[9];
    pk = (pad_t - pad_p) / rl * 180 / PI;          // pocket depth as an angle
    assert(a_lo - a_hi > 2 * pk + 10, str(R[0], ": fence arc too short for the pad pockets"));
    assert(R[4] + R[8] + 2 * G[3] < 360, str(R[0], ": travel plus dowel exceeds one turn"));
    difference() {
        union() {
            annulus(r0 - 3, r1 + 3, plate_t);
            translate([0, 0, plate_t]) sector(r0, r1, a_hi, a_lo, fh);
        }
        // pad pockets in both fence end faces
        translate([0, 0, plate_t + 0.6]) sector(r0 + 0.6, r1 - 0.6, a_hi - 0.01, a_hi + pk, fh);
        translate([0, 0, plate_t + 0.6]) sector(r0 + 0.6, r1 - 0.6, a_lo - pk, a_lo + 0.01, fh);
        // three case screws (circle TBD), between the fence ends on the fence side
        for (a = [a_hi + (a_lo - a_hi) * 0.25, (a_hi + a_lo) / 2, a_hi + (a_lo - a_hi) * 0.75])
            rotate([0, 0, a]) translate([r1 + 1.2, 0, -1]) cylinder(d = screw_d, h = plate_t + 2);
    }
}

module pads(R) {
    G = geo(R);
    rl = G[0]; fh = G[2]; r0 = G[4]; r1 = G[5]; a_hi = G[6]; a_lo = G[7]; pad_p = G[8]; pad_t = G[9];
    pk = (pad_t - pad_p) / rl * 180 / PI;
    pa = pad_p / rl * 180 / PI;
    color("orange") {
        translate([0, 0, plate_t + 0.6]) sector(r0 + 0.7, r1 - 0.7, a_hi - pa, a_hi + pk - 0.1, fh - 0.7);
        translate([0, 0, plate_t + 0.6]) sector(r0 + 0.7, r1 - 0.7, a_lo - pk + 0.1, a_lo + pa, fh - 0.7);
    }
}

module ring(R, at = 0) {
    G = geo(R);
    rl = G[0]; dd = G[1]; fh = G[2]; r0 = G[4]; r1 = G[5];
    rotate([0, 0, at]) translate([0, 0, plate_t + fh + clear]) {
        difference() {
            annulus(r0 - 3, r1 + 3, ring_t);
            translate([rl, 0, -1]) cylinder(d = dd - 0.02, h = ring_t + 2);   // dowel press fit (assumed -0.02)
            for (a = [90, 180, 270]) rotate([0, 0, a]) translate([r0 - 1.5, 0, -1]) cylinder(d = screw_d, h = ring_t + 2);
        }
        // the steel dowel lug, reaching down into the fence layer
        color("silver") translate([rl, 0, -fh + 0.6]) cylinder(d = dd, h = fh - 0.6 + ring_t);
    }
}

module stop_set(R, at = 0) {
    color("lightsteelblue") plate(R);
    pads(R);
    translate([0, 0, explode]) color("steelblue") ring(R, at);
    // soft-limit markers (thin ghosts of the dowel at the hi / lo soft limits)
    %rotate([0, 0, R[2]]) translate([R[9], 0, plate_t]) cylinder(d = 0.8, h = R[11] + 6);
    %rotate([0, 0, -R[6]]) translate([R[9], 0, plate_t]) cylinder(d = 0.8, h = R[11] + 6);
}

module label(t) { color("black") linear_extrude(0.4) text(t, size = 3.2, halign = "center"); }

// ---------------------------------------------------------------- context renders (M layout of sim/joint_stops.py)
module bay_section(t) {
    // pelvis bay outer shell in the hip-pitch plane with the front-bottom relief (Craig 2026-12-10 decision 2)
    rotate([90, 0, 0]) linear_extrude(height = t, center = true)
        polygon(JS_RELIEF[0] > 0
            ? [[-JS_BAY_X, JS_HIP_DROP], [JS_BAY_X - JS_RELIEF[0], JS_HIP_DROP], [JS_BAY_X, JS_HIP_DROP + JS_RELIEF[1]], [JS_BAY_X, JS_BAY_TOP], [-JS_BAY_X, JS_BAY_TOP]]
            : [[-JS_BAY_X, JS_HIP_DROP], [JS_BAY_X, JS_HIP_DROP], [JS_BAY_X, JS_BAY_TOP], [-JS_BAY_X, JS_BAY_TOP]]);
}
module hip_context() {
    // sagittal section at the hip joint: x forward, z up, hip pitch axis at the origin; thigh shown at 0, soft and hard flexion
    R = row("hip_pitch");
    color([0.6, 0.6, 0.6, 0.7]) bay_section(4);
    for (k = [[0, [0.3, 0.5, 0.9]], [R[6], [0.2, 0.7, 0.3]], [R[8], [0.9, 0.3, 0.2]]])
        rotate([0, -k[0], 0]) color(k[1]) {
            translate([-JS_BONE_D / 2, -2, -JS_L]) cube([JS_BONE_D, 4, JS_L - JS_P_EXT]);
            translate([0, 0, -JS_L]) rotate([90, 0, 0]) cylinder(r = JS_KNEE_RB, h = 4, center = true);            // AK45 cup
            %translate([0, 0, -JS_L]) rotate([90, 0, 0]) cylinder(r = JS_KNEE_ROUT, h = 3, center = true);           // yoke bridge envelope
            translate([JS_BONE_D / 2, -2, -JS_ANCHOR[2]]) cube([JS_ANCHOR[0], 4, JS_ANCHOR[2] - JS_ANCHOR[1]]);
        }
    color("black") rotate([90, 0, 0]) cylinder(r = 2, h = 6, center = true);
}

module shoulder_context() {
    // coronal section at the left shoulder: y lateral, z up, shoulder roll axis (moved out, Craig 2026-12-10 decision 1) at
    // the origin; arm at roll 0 clears the bay side by 2 x skin + 1 mm; ghost: the old pivot at 0.259 H / 2
    color([0.6, 0.6, 0.6, 0.7]) translate([-JS_SH_Y - JS_BAY_Y, -2, JS_HIP_DROP - JS_TORSO_H]) cube([2 * JS_BAY_Y, 4, JS_BAY_TOP - JS_HIP_DROP]);
    color([0.9, 0.5, 0.5, 0.35]) translate([-JS_SH_Y + JS_BAY_Y, -1.5, JS_HIP_DROP - JS_TORSO_H]) cube([JS_SKIN, 3, JS_BAY_TOP - JS_HIP_DROP]);
    color([0.2, 0.7, 0.3]) translate([-JS_BAR_W / 2, -2, -JS_P_EXT - JS_L]) cube([JS_BAR_W, 4, JS_L]);
    color([0.9, 0.5, 0.5, 0.35]) translate([-JS_BAR_W / 2 - JS_SKIN, -1.5, -JS_P_EXT - JS_L]) cube([JS_SKIN, 3, JS_L]);
    %translate([-(JS_SH_Y - JS_SH_Y0) - JS_BAR_W / 2, -2, -JS_P_EXT - JS_L]) cube([JS_BAR_W, 4, JS_L]);
    color("black") rotate([90, 0, 0]) cylinder(r = 2, h = 6, center = true);
}

module neck_context() {
    // sagittal section at the neck: x forward, z up, hip pitch axis at the origin; bay + shoulder line, raised neck axis,
    // head box at 0 and at the flexion soft limit
    R = row("neck_tilt");
    color([0.6, 0.6, 0.6, 0.7]) translate([-JS_BAY_X, -2, JS_HIP_DROP]) cube([2 * JS_BAY_X, 4, max(JS_BAY_TOP, JS_TORSO_H) - JS_HIP_DROP]);
    for (k = [[0, [0.3, 0.5, 0.9, 0.6]], [R[2], [0.2, 0.7, 0.3]]])
        translate([0, 0, JS_NECK_Z]) rotate([0, k[0], 0]) color(k[1]) translate([-JS_HEAD_D / 2, -2, 0]) cube([JS_HEAD_D, 4, JS_HEAD_H]);
    color("black") translate([0, 0, JS_NECK_Z]) rotate([90, 0, 0]) cylinder(r = 2, h = 6, center = true);
}

// ---------------------------------------------------------------- dispatch
if (part == "ring") ring(row(joint));
else if (part == "plate") plate(row(joint));
else if (part == "pad") pads(row(joint));
else if (part == "set") stop_set(row(joint));
else if (part == "hip_context") rotate([-90, 0, 0]) hip_context();
else if (part == "shoulder_context") rotate([-90, 0, 0]) shoulder_context();
else if (part == "neck_context") rotate([-90, 0, 0]) neck_context();
else if (part == "overview") {
    for (i = [0 : len(JS) - 1]) {
        R = JS[i];
        translate([(i % 4) * 70, -floor(i / 4) * 75, 0]) {
            stop_set(R);
            translate([0, -R[9] - 13, 0]) label(str(R[0], "  +", R[4], " / -", R[8]));
        }
    }
}
