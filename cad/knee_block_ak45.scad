// SUPERSEDED STUDY SKETCH (Jade's call for Craig's review, 2026-12-10): the applied AK45-10 knee CAD is cad/ak45_knee.scad with
// cad/ak45_knee_lib.scad (all six sizes; femur, floor plate, yoke, tube, drums; the femur also renders from cad/femur_knee.scad
// and cad/unit1_master.scad). Same block depths as this sketch (S 60.3, HD-S 64.47, M 61.32, HD-M 66.0, L 62.34, HD 66.76 mm),
// same 0.5 x bar-depth drums and 19 mm stage-2 stack; it differs in layout (motor MEDIAL, drums lateral, a two-cheek yoke) and
// has the hard stops. This file is kept only because bom/ak45_study.py and docs/mechanical/AK45_DEEP_KNEE_PROPOSAL.md report its renders.
// Unit-1: knee block for the CubeMars AK45-10 V3.0 KV75 knee actuator (DESIGN STUDY / adoption candidate).
// docs/mechanical/AK45_DEEP_KNEE_PROPOSAL.md. Craig approved the AK45-10 for the knees at all six sizes on 2026-12-09 11:37 PM PT,
// pending the fit, mass and thermal checks of that document. THIS FILE DOES NOT CHANGE THE ADOPTED DESIGN: the VARIANTS table in
// cad/unit1_master.scad, cad/femur_knee.scad, cad/knee_assist.scad and the BOM still describe the XH540-W150-T knee. Units: mm.
//
// Actuator (CubeMars 2D drawing "AK45-10 V3.0", rev A, 2026-12-07, downloaded 2026-12-09 from
// https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html): body D53 +/-0.15, length 45.2 +/-0.3 plus a 1 mm
// output pilot step of D37; output face 3 x M2.5 depth 6 on D27; front housing 3 x M2.5 depth 5 on D47.5; rear face 4 x M2.5
// depth 5 on D47; power plug (XT30PW 2+2) on the rear side wall. 262 g. Driver AK48-2405-2D-A2 inside the body.
//
// Layout (Jade's call for Craig's review): the actuator is coaxial with the knee axis, its housing held by the rear-face 4 x M2.5
// pattern in a closed lateral cup of the femur; its output flange drives a 4 mm aluminium tibia plate; the stage-1 drum (and at
// M, L, HD, HD-S, HD-M the stage-2 drum and the B29 release gate, 19 mm stack; S: 6 mm stage-1 drum only) sits medial of the
// plate on a stub axle (the existing knee pin tube) carried by a medial femur arm, so the joint has two supports. The tibia bar
// hangs from the plate on the medial side, so it never sweeps the actuator cup. Coordinates as unit1_master.scad: x across the
// leg (lateral = -x from the leg centre line), y along the bone from the hip end, z front to back; knee axis along x.
//
// Render:  openscad --hardwarnings -D 'variant="M"' -D 'part="femur"' -o femur_ak45_M.stl knee_block_ak45.scad
// part: "femur" (femur with the knee block; the old servo pocket kept as a lightening recess), "tibia_plate", "drum1" (re-sized stage-1 drum),
//       "motor" (actuator envelope, for checks only), "assembly" (femur + motor + plate + drum at flex angle `flex`).

variant = "S";
part    = "femur";
flex    = 0;      // knee flexion for "assembly", deg (0 to 135)
$fn = 72;

// [name, s, wall_k, pin_od, pin_id, height_mm, stage-2 drum present, notch: bar end above the axis in the plate and drum slabs (mm)]
// The notch is the smallest bar end that lets a full-depth tibia section swing from the plate edge (21.5 mm) to 140 deg (ROM 135 + 5),
// from the repo hinge sweep (sim/unit1_sim.py hinge_contact_angle) in bom/ak45_study.py.
// S, M, L, HD as cad/unit1_master.scad; HD-S and HD-M are the size-ladder PROPOSAL rows (docs/overview/SIZE_LADDER_PROPOSAL.md), not in VARIANTS.
AKV = [
    ["S",    1.000, 1.0, 7.9375, 4.6355, 449, false, 31.0],
    ["HD-S", 1.075, 1.5, 9.525,  6.223,  483, true,  37.0],
    ["M",    1.150, 1.0, 7.9375, 4.6355, 516, true,  36.0],
    ["HD-M", 1.225, 1.5, 9.525,  6.223,  550, true,  42.5],
    ["L",    1.300, 1.0, 9.525,  6.223,  584, true,  40.5],
    ["HD",   1.300, 1.5, 9.525,  6.223,  584, true,  45.0],
];
V      = AKV[search([variant], AKV)[0]];
s      = V[1];
wall_k = V[2];
pin_od = V[3];
pin_id = V[4];
stage2 = V[6];
notch  = V[7];

// --- femur bar (same rules as unit1_master.scad) ---
base_link   = 110.0;
outer_radius = 6.0;
bar_w_ref   = 41.2;                       // the bar keeps its present width (VARIANTS unchanged): 41.2 + 2 spar walls
spar_wall   = 3.4 * s * wall_k;
bone_length = base_link * s;
bone_width  = bar_w_ref + 2 * spar_wall;
bone_depth  = 22.0 * s * (1 + (wall_k - 1) / 2);
wire_tunnel = 7.0 * s;
pin_y       = bone_length - 10.0 * s;     // knee axis, as unit1_master.scad
xc          = bone_width / 2;             // leg centre line
zc          = bone_depth / 2;

// --- actuator envelope (vendor drawing) ---
m_dia     = 53.0;
m_dia_tol = 0.15;
m_len     = 45.2 + 0.3 + 1.0;            // body at its +0.3 tolerance plus the 1 mm D37 pilot step = 46.5
m_fit     = 0.25;                        // radial clearance to the cup bore (Jade's call)
m_bore    = m_dia + 2 * m_fit;           // 53.5
m_rear_bc = 47.0;  m_rear_n = 4;         // rear face 4 x M2.5 on D47
m_out_bc  = 27.0;  m_out_n  = 3;         // output 3 x M2.5 on D27
m_pilot   = 37.0;
m2_5_clear = 2.7;                        // M2.5 clearance hole

// --- stack across the knee (x), from the leg centre line ---
tp      = 4.0;                           // tibia plate, 6061-T6 aluminium (Jade's call; material for the fabricator)
r_tp    = 21.5;                          // plate radius: covers the D37 pilot and the D27 bolt heads
gap     = 0.5;                           // running clearance between parts (repo 0.5 mm rule)
stack   = stage2 ? 19.0 : 6.0;           // drums: 6 + 3 + 6 + 4 mm release gate (GAIT_GAP section 13.3), or the stage-1 drum alone
arm     = 4.0 * s * wall_k;              // medial arm, as the clevis arm rule
cup_w   = spar_wall;                     // cup wall (radial) and lateral cheek (axial)

x_plate0 = xc - tp / 2;
x_out    = x_plate0 - gap;               // actuator output face
x_m0     = x_out - m_len;                // actuator rear face
x_lat    = x_m0 - cup_w;                 // lateral face of the block
x_stack0 = xc + tp / 2 + gap;
x_arm0   = x_stack0 + stack + gap;
x_med    = x_arm0 + arm;                 // medial face of the block

r_cup    = m_bore / 2 + cup_w;           // outer radius of the actuator cup
block_d  = 2 * r_cup;                    // front-to-back depth of the knee block

// --- stage-1 drum, re-sized (docs/mechanical/AK45_DEEP_KNEE_PROPOSAL.md section 5): radius 0.5 x bar depth, cord on the femur front face ---
r_drum1  = 0.5 * bone_depth;
drum_t   = 6.0;
r_boss   = max(pin_od / 2 + 4.0, 8.0 * s);          // medial arm boss around the stub axle
r_sweep  = max(max(r_tp, r_drum1 + 1.0) + 1.0, notch); // the bar ends this far above the axis in the plate and drum slabs

// --- checks ---
assert(spar_wall >= 3.0, "spar wall under 3 mm");
assert(cup_w >= 3.0, "actuator cup wall under 3 mm");
assert(block_d >= 59.0 && block_d <= 67.5, "knee block depth outside the 59-67.5 mm study window");
assert(m_bore - m_dia - m_dia_tol >= 0.3, "cup bore too tight for the motor tolerance");
assert(r_tp >= m_pilot / 2 + 2.0, "tibia plate does not cover the output pilot");
assert(r_drum1 * 2 <= bone_depth + 0.01, "stage-1 drum deeper than the bar");
assert(r_drum1 - 1.0 - (pin_od + 0.15) / 2 >= 1.5, "drum web under 1.5 mm");
assert(r_boss - (pin_od + 0.05) / 2 >= 3.0, "medial boss wall under 3 mm");
assert(pin_id >= 2.4, "wire path through the stub axle is blocked");
assert(pin_y - r_sweep > 40.0 * s, "bar too short above the knee block");
assert(notch >= max(r_tp, r_drum1 + 1.0) + 1.0, "notch shallower than the plate and drum sweep");
echo(str("KNEE_BLOCK_AK45 ", variant, " s=", s, " block_d=", block_d, " block_w=", x_med - x_lat,
         " lateral_from_centre=", xc - x_lat, " medial_from_centre=", x_med - xc, " distal_below_axis=", r_cup,
         " r_drum1=", r_drum1, " r_sweep=", r_sweep, " stack=", stack, " bone_w=", bone_width, " bone_d=", bone_depth));

module m_bar(l, w, d, r) {
    hull() for (x = [r, w - r]) for (y = [r, l - r]) translate([x, y, 0]) cylinder(r=r, h=d);
}

module xcyl(r, x0, x1) {                 // cylinder along x on the knee axis
    translate([x0, pin_y, zc]) rotate([0, 90, 0]) cylinder(r=r, h=x1 - x0);
}

module femur() {
    difference() {
        union() {
            // femur bar at its present section, ending r_sweep above the axis (the XH540 pocket stays as a lightening recess)
            m_bar(pin_y - r_sweep, bone_width, bone_depth, outer_radius);
            // actuator cup with the closed lateral cheek, coaxial with the knee axis
            xcyl(r_cup, x_lat, x_out);
            // transition from the bar to the cup, lateral slab only (the tibia never enters it)
            hull() {
                translate([x_lat, pin_y - r_sweep - 30.0 * s, 0]) cube([x_out - x_lat, 1, bone_depth]);
                xcyl(r_cup, x_lat, x_out);
            }
            // anterior bridge from the cup to the medial arm, in front of the plate and drum sweep (extension stop face)
            translate([x_out - 0.01, pin_y - r_sweep, zc + max(r_tp, r_drum1) + gap])
                cube([x_med - x_out + 0.01, r_sweep + 2.0, r_cup - max(r_tp, r_drum1) - gap]);
            // medial arm with the stub-axle boss
            hull() {
                translate([x_arm0, pin_y - r_sweep - 10.0 * s, zc - r_boss]) cube([arm, 1, 2 * r_boss]);
                xcyl(r_boss, x_arm0, x_med);
            }
            translate([x_arm0, pin_y - r_sweep - 0.01, zc - r_boss]) cube([arm, 0.02, 2 * r_boss]);
        }
        // actuator bore (open on the output side) and the rear-face screw and centre holes
        xcyl(m_bore / 2, x_m0, x_out + 1);
        for (i = [0 : m_rear_n - 1]) {
            a = 45 + i * 360 / m_rear_n;
            translate([x_lat - 1, pin_y + m_rear_bc / 2 * sin(a), zc + m_rear_bc / 2 * cos(a)])
                rotate([0, 90, 0]) cylinder(d=m2_5_clear, h=cup_w + 2);
        }
        xcyl(6.0, x_lat - 1, x_m0 + 1);                       // rear centre clearance
        // power-plug and cable window in the cup wall, rear end, posterior-proximal (exact clocking TBD from the STEP model)
        translate([x_m0 - 0.01, pin_y - m_bore / 2 - cup_w - 1, zc - 7]) cube([14, cup_w + 3, 14]);
        // stub-axle bore in the medial arm (the knee pin tube, glued)
        xcyl((pin_od + 0.05) / 2, x_arm0 - 1, x_med + 1);
        // the present 41.2 x 62.1 x 18 mm knee-servo pocket, kept as a lightening recess (no servo in it any more)
        translate([(bone_width - bar_w_ref) / 2, 15.0 * s, bone_depth - 18.0])
            cube([bar_w_ref, min(62.1, pin_y - r_sweep - 25.0 * s), 18.0 + 1]);
        // wire tunnel down the bar (wiring crosses the knee through the stub axle, as now)
        translate([xc, (pin_y - r_sweep) / 2, zc]) rotate([90, 0, 0])
            cylinder(r=wire_tunnel / 2, h=pin_y - r_sweep + 2, center=true);
    }
}

module tibia_plate() {
    difference() {
        union() {
            xcyl(r_tp, x_plate0, x_plate0 + tp);
            // tab carrying the tibia bar, distal of the axis, medial side
            translate([x_plate0, pin_y + r_tp - 6, zc - 11.0 * s]) cube([tp, 10, 22.0 * s]);
        }
        for (i = [0 : m_out_n - 1]) {
            a = i * 360 / m_out_n;
            translate([x_plate0 - 1, pin_y + m_out_bc / 2 * sin(a), zc + m_out_bc / 2 * cos(a)])
                rotate([0, 90, 0]) cylinder(d=m2_5_clear, h=tp + 2);
        }
        xcyl((pin_od + 0.05) / 2, x_plate0 - 1, x_plate0 + tp + 1);   // stub axle seat
    }
}

module drum1() {
    difference() {
        xcyl(r_drum1, x_stack0, x_stack0 + drum_t);
        xcyl((pin_od + 0.15) / 2, x_stack0 - 1, x_stack0 + drum_t + 1);
        // cord groove 2 x 1 mm
        difference() {
            xcyl(r_drum1 + 1, x_stack0 + drum_t / 2 - 1, x_stack0 + drum_t / 2 + 1);
            xcyl(r_drum1 - 1, x_stack0 + drum_t / 2 - 2, x_stack0 + drum_t / 2 + 2);
        }
    }
}

module motor() {
    union() {
        xcyl((m_dia + m_dia_tol) / 2, x_m0, x_out - 1.0);
        xcyl(m_pilot / 2, x_out - 1.0, x_out);
    }
}

module rot_knee(a) {                     // flexion about the knee axis (shank folds back, +z)
    translate([0, pin_y, zc]) rotate([a, 0, 0]) translate([0, -pin_y, -zc]) children();
}

if (part == "femur") femur();
else if (part == "tibia_plate") tibia_plate();
else if (part == "drum1") drum1();
else if (part == "motor") motor();
else if (part == "assembly") {
    femur();
    color("gray") motor();
    rot_knee(-flex) { color("silver") tibia_plate(); color("orange") drum1(); }
}
