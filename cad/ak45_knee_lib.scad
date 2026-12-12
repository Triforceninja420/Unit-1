// Unit-1: CubeMars AK45-10 V3.0 knee block (Craig-approved 2026-12-09 11:37 PM PT; replaces the XH540-W150-T knee). Units: mm.
// Library only (no geometry, no `variant` assignment): the including file sets `variant`. Parts: cad/ak45_knee.scad.
// Every ak_* name is prefixed so this file can be included next to unit1_master.scad and femur_knee.scad.
//
// SOURCE (motor): CubeMars "AK45-10 V3.0 KV75" 2D drawing (Rev A, drawn 2026/12/7, scale 1:1, GB/T 1804-m), downloaded
// from https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html on 2026-12-09, and the same page's
// specification table (262 g, 10:1, rated 2.5 N.m at 120 rpm, peak 7 N.m, no-load 150 rpm at 24 V, rotor inertia
// 157.33 g.cm2, bearing basic dynamic / static load rating 2810 / 2760 N, CAN and power interface XT30PW(2+2)-M,
// UART A1257WR-S-3P, NTC MF51B 103F3950 temperature sensor, operating ambient -20 to 50 C).
//   Body       : diameter 53 +/- 0.15, overall length 45.2 +/- 0.3 including the output boss.
//   Output     : rotor boss diameter 37, 1 mm proud of the stator face; 3 x M2.5 x 6 deep on a 27 PCD (this face, rotor).
//   Output-side stator ring : 3 x M2.5 x 5 deep on a 47.5 PCD (not used here).
//   Rear face  : 4 x M2.5 x 5 deep on a 47 PCD (used: the floor plate bolts here).
//   Power plug : on the cylinder at the rear end, clocked 15 deg in the output-face view. Its axial position (about 5.8 to
//                13.6 mm from the rear face) is SCALED OFF THE DRAWING, not dimensioned: ESTIMATE. The clocking of the rear
//                4-hole pattern against the plug, the undimensioned extra holes on both faces (dowels?), the central bore and
//                the mating XT30 plug's protrusion are NOT in the views read: TBD for the fabricator (CubeMars STEP model).
//   Face roles (rotor vs stator) are read from the first-angle projection (GB standard) and the boss; confirm on the part.
//
// LAYOUT (knee frame): X = knee axis (+x LATERAL: the motor and cheek A are on the medial side, the drums and cheek B lateral,
// so the knee's medial extent is the short side and the knees keep their gap; Jade's call), origin on the axis at the rotor boss face; Y = along the leg, +y distal
// (the shank at 0 deg); Z = front (+z) to back. Flexion turns the shank toward -z (sim/unit1_sim.py rot()).
//   x  -tc .. 0        cheek A (shank side) bolted to the rotor boss: 3 x M2.5 on the 27 PCD carry the knee torque
//   x   0 .. 45.2      motor; stator held in the printed cup (bore 53.5) and by the floor plate
//   x 1.5 .. 45.2      printed cup wall (rim 0.5 mm behind the stator face; cheek A runs 1.0 mm off the stator ring)
//   x 45.2 .. 50.2     aluminium floor plate (4 x M2.5 into the rear face, 3 radial M2.5 into the cup), axle hub beyond
//   x 50.2 .. 60.7     plate hub, 10.5 mm (S: 6.5 mm spacer). The knee tube is glued through plate and hub (15.0 / 11.0 mm embedded).
//                      0.25-4.25: B29 release allowance (the 19 mm stack of docs/mechanical/GAIT_GAP_PROPOSAL.md section 15)
//   x 54.45 .. 60.45   drum 2 (stage 2, free on the hub; M, L, HD, HD-S, HD-M)
//   x 63.45 .. 69.45   drum 1 (stage 1, screwed to cheek B; S: x 57.2 .. 63.2)
//   x 69.45 .. +tc     cheek B on the knee tube (printed running fit +0.15, the repo rule; bushing optional, fabricator)
// Drums: radius 0.5 x bar depth (docs/mechanical/AK45_DEEP_KNEE_PROPOSAL.md section 5; was 0.4), same groove, dowel and lug as
// cad/knee_assist.scad; that file keeps the XH540-era drums the sim still models (item 5 switches the sim).
// The knee AXIS and the link lengths do not move: hip-knee and knee-ankle stay 110 x s (firmware L1 = L2), so the leg
// length is unchanged. The femur bar, its wire tunnel and the hip end are unchanged; the old knee-servo pocket is kept,
// shortened, as a lightening and cable bay. Power + CAN do not cross the joint (the plug is on the stator); the leg wiring
// below the knee crosses inside the knee tube (radial hole in the plate, cross-hole at the plate mid-plane where the tube
// moment is lowest, out the tube's lateral end with a service loop to cheek B).
// HARD STOPS (rule of the joint-stops job JAD-47, sim/joint_stops.py: soft = firmware limit, hard = soft + 5 deg):
// soft 0 / 135 deg (ROM kept), hard -5 deg (extension lug on the cup meets the yoke bridge) and 140 deg (the yoke's flat
// flexion face meets the femur neck's back face, a line contact along the whole block width). Elastomer pads optional.

AK_V = [   // [name, s, wall_k, knee tube OD, ID, height]  (tube: 304, 5/16 x 0.065 in at S and M, 3/8 x 0.065 in otherwise)
    ["S",    1.000, 1.0, 7.9375, 4.6355, 449],
    ["HD-S", 1.075, 1.5, 9.525,  6.223,  483],
    ["M",    1.150, 1.0, 7.9375, 4.6355, 516],
    ["HD-M", 1.225, 1.5, 9.525,  6.223,  550],
    ["L",    1.300, 1.0, 9.525,  6.223,  584],
    ["HD",   1.300, 1.5, 9.525,  6.223,  584],
];
AK_ROW = AK_V[search([variant], AK_V)[0]];
ak_s   = AK_ROW[1];
ak_k   = AK_ROW[2];
ak_pin = AK_ROW[3];
ak_pid = AK_ROW[4];

// motor (drawing)
ak_mot_d    = 53.0;
ak_mot_l    = 45.2;
ak_boss_d   = 37.0;
ak_boss_h   = 1.0;
ak_out_pcd  = 27.0;
ak_rear_pcd = 47.0;
ak_plug_x0  = 5.8;     // from the rear face, ESTIMATE (scaled)
ak_plug_x1  = 13.6;
ak_bore     = 53.5;    // pilot bore: +0.5 on the 53 +/- 0.15 body (Jade's call; tune on a test print)

// femur bar (same rules as unit1_master.scad)
ak_wall   = 3.4 * ak_s * ak_k;
ak_bw     = 41.2 + 2 * ak_wall;
ak_bd     = 22.0 * ak_s * (1 + (ak_k - 1) / 2);
ak_h      = ak_bd / 2;
ak_pin_y  = 100.0 * ak_s;          // knee axis from the femur's hip end (110 s link, 10 s beyond the old pin)
ak_tunnel = 7.0 * ak_s;
ak_or     = 6.0;

// block
ak_Rb     = ak_bore / 2 + ak_wall; // block radius: z depth 2 Rb = 53.5 + 2 wall
ak_xrim   = 1.5;
ak_tp     = 5.0;                   // floor plate, 6061-T6 (Jade's call)
ak_xfl    = ak_mot_l;
ak_xmed   = ak_xfl + ak_tp;
// Stage-1 assist (spring torque at the stance flexion): 0.95 / 0.95 / 1.15 / 1.15 / 1.15 / 1.15 N.m at S / HD-S / M / HD-M / L / HD
// (Craig 2026-12-10 12:47 AM PT, the in-between springs; replaces 1.25 / 0.85 / 1.25 / 1.25 / 1.25 / 1.25 of 12:30 AM PT). The drum
// radius below (0.5 x bar depth) does not depend on it: the torque is set by the spring preload (docs/mechanical/AK45_KNEE_BLOCK.md section 3).
ak_st2    = variant != "S";        // stage 2 at M 60, L 56, HD 52, HD-S 60, HD-M 56 deg (Craig 10:59 PM PT; HD-S, HD-M Jade's calls)
ak_engage = variant == "HD" ? 52.0 : (variant == "L" || variant == "HD-M") ? 56.0 : 60.0;
ak_hub_l  = ak_st2 ? 10.5 : 6.5;
ak_hub_od = ak_pin + 4.0;
ak_tc     = 4.0 * ak_s * ak_k;     // yoke cheek (old clevis-arm rule)
ak_drum_r = 0.5 * ak_bd;           // stage-1 and stage-2 drum radius (AK45 re-size; was 0.4 x bar depth)
ak_xd2    = ak_xmed + 4.25;           // drum 2 lateral of the 4 mm release allowance
ak_wide_s = variant == "S" ? 5.3 : 0;   // S knee block widened 73.20 -> 78.50 mm on the lateral side (Craig approved 2026-12-11 5:42 PM PT): drum 1 and cheek B move 5.3 mm lateral
ak_xd1    = (ak_st2 ? ak_xd2 + 6.0 + 3.0 : ak_xmed + ak_hub_l + 0.5) + ak_wide_s;
ak_xcb    = ak_xd1 + 6.0;
ak_ret    = 2.0;                   // tube retention beyond cheek B (collar or clip: fabricator)
ak_tube_x0 = ak_xfl + 0.5;
ak_tube_x1 = ak_xcb + ak_tc + ak_ret;
ak_xb0    = ak_xmed - ak_bw;       // bar medial face (-x side) (full-width bar, proximal of the neck)
ak_xn0    = max(ak_xrim, ak_xb0);  // neck medial face
ak_yt     = ak_Rb + 12.0 * ak_s;   // neck length from the axis
ak_bay_y0 = 15.0 * ak_s;           // bay from the hip end (old pocket_y0)
ak_bay_l  = min(62.1, ak_pin_y - ak_yt - 3.0 - ak_bay_y0);
ak_bay_w  = 41.2;
ak_bay_d  = 18.0;

// stops and yoke
ak_rin    = ak_Rb + 1.0;
ak_rout   = ak_rin + 6.0 * ak_s;
ak_beta1  = 20.0;                  // bridge extension face, deg from the shank axis
ak_hard_ext  = -5.0;
ak_hard_flex = 140.0;
ak_lug_w  = 15.0;                  // extension lug arc, deg
ak_yjoin  = ak_rout + 10.0 * ak_s; // yoke to tibia joint (tibia not drawn; joint TBD)
ak_rhub   = max(ak_out_pcd / 2 + 5.0, ak_drum_r + 2.0);   // cheek hub radius (rotor bolt circle + counterbore + wall; drum 1 face)
ak_xbar   = 8.0 * ak_s;           // lower crossbar of the yoke (tibia joint plate); open window between it and the stop bridge
ak_plug_psi = 225.0;               // plug clocked front-proximal (Jade's call)
ak_wire_psi = 180.0;               // leg-wire hole through the plate rim, proximal
ak_xmid_pl  = ak_xfl + ak_tp / 2;
ak_win_x0 = ak_mot_l - ak_plug_x1 - 2.0;
ak_win_x1 = ak_mot_l - ak_plug_x0 + 2.0;
ak_win_w  = 14.0;                  // tangential window for the XT30 plug and cable (plug size TBD)

// Toe-spring mounts (docs/mechanical/TOE_TENDON_REDESIGN.md section 12, request to this job; docs/mechanical/AK45_KNEE_BLOCK.md section 10).
// Cheek A cap: a Ø12 x 1.0 mm cap washer sits in a flush pocket on cheek A's medial face, on the knee axis, over the rotor-centre clearance hole.
// An M3 stud through the cap stands ak_stud_proud proud of the face; the eyelet post (cad/toe_tendon_spring.scad, M3 tap hole 2.0 mm deep) screws on.
// The pocket is flush so the post length is measured from the cheek face exactly as the toe job's table assumes. Cap and stud are bought or
// machined parts (fabricator). Femur anchor face: 2 x M3 pilot holes (Ø2.5) in the bar's medial wall at 20 mm from the hip end (5 mm below it, plus 15 mm along the
// thigh anchor plate), z = +-4.5 mm; the wall is 3.4 x s x k thick (3.4 mm at S): the holes run through the wall (into the cable bay at S, HD-S, M, where the bay
// starts at 15 x s mm; blind in solid at HD-M, L, HD where it starts at 18.4-19.5 mm), so self-tapping or nut-trap fit (fabricator).
ak_cap_d       = 12.0;
ak_cap_t       = 1.0;
ak_stud_d      = 3.0;
ak_stud_proud  = 2.5;
ak_anc_y       = 20.0;      // from the femur's hip end, along the bar
ak_anc_z       = 4.5;
ak_anc_d       = 2.5;       // M3 tap / self-tapping pilot through the medial wall

assert(ak_wall >= 3.0, "cup wall under 3 mm");
assert(ak_tc - ak_cap_t >= 2.5, "cheek A under 2.5 mm behind the cap pocket");
assert(ak_wall >= 3.0, "anchor holes: medial wall under 3 mm");
assert(ak_drum_r + 1.0 < ak_rin, "drum inside the bridge radius");
assert(!ak_st2 || ak_drum_r - 1.0 - (ak_hub_od + 0.15) / 2 >= 2.0, "drum 2 web on the hub under 2 mm");
assert(!ak_st2 || 0.75 * ak_drum_r - 1.5 - (ak_hub_od + 0.15) / 2 >= 1.2, "drum 2 lug web under 1.2 mm");
assert(3.0 + 3.0 - 3.0 >= 1.5, "dowel and lug overlap under 1.5 mm");
assert(ak_bay_l > 20, "bay too short");
assert(ak_xb0 + 0 <= ak_xn0, "neck wider than the bar");

echo(str("AK45_KNEE ", variant, " s=", ak_s, " k=", ak_k, " block_z=", 2 * ak_Rb, " block_x=", ak_xmed - ak_xrim,
         " knee_width=", ak_tube_x1 + ak_tc, " distal=", ak_Rb, " tc=", ak_tc, " rin=", ak_rin, " rout=", ak_rout,
         " neck=", ak_yt, " bay_l=", ak_bay_l, " drum_r=", ak_drum_r, " pin=", ak_pin, " stage2=", ak_st2, " engage=", ak_engage, " xd1=", ak_xd1, " xcb=", ak_xcb));

// ---------- helpers: 2D shapes in the (y, z) plane, extruded along x ----------
module ak_ext(x0, x1) { multmatrix([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]]) linear_extrude(height = x1 - x0) children(); }
// half-plane {p : p . n >= c}, n at angle psi_n (deg, psi measured from +y toward -z, the flexion direction)
module ak_hp(psi_n, c) { rotate(-psi_n) translate([c, -600]) square([1200, 1200]); }
module ak_ring(r0, r1) { difference() { circle(r = r1); circle(r = r0); } }
module ak_sector(r0, r1, a, b) { intersection() { ak_ring(r0, r1); ak_hp(a + 90, 0); ak_hp(b - 90, 0); } }
// cheek outline (shank frame at 0 deg): disc + strip. The cheeks lie outside the femur's x range, so they are not clipped;
// the bridge between them is clipped by the flexion face (flat on the neck's back face z = -h at 140 deg) and the extension face.
module ak_yoke2d() { union() { hull() { circle(r = ak_rhub); translate([0, -ak_h]) square([ak_yjoin, 2 * ak_h]); } ak_bridge2d(); } }
module ak_bridge2d() {
    intersection() {
        difference() { union() { circle(r = ak_rout); translate([ak_yjoin - ak_xbar, -ak_h]) square([ak_xbar, 2 * ak_h]); } circle(r = ak_rin); }
        ak_hp(90 - ak_hard_flex, ak_h);
        ak_hp(90 - ak_beta1, 0);
    }
}
module ak_extlug2d() { ak_sector(ak_Rb - 1.0, ak_rout - 0.5, -ak_beta1 + ak_hard_ext - ak_lug_w, -ak_beta1 + ak_hard_ext); }
function ak_dir(psi) = [cos(psi), -sin(psi)];   // (y, z) unit vector at psi

// ---------- femur (bar + neck + cup), printed ----------
module ak_rbar(x0, x1, y0, y1, r) {   // rounded in x-y like unit1_master.scad m_bar, full depth in z
    hull() for (x = [x0 + r, x1 - r]) for (y = [y0 + r, y1 - r]) translate([x, y, -ak_h]) cylinder(r = r, h = ak_bd);
}
module ak_femur() {
    xc = ak_xmed - ak_bw / 2;
    difference() {
        union() {
            ak_rbar(ak_xb0, ak_xmed, -ak_pin_y, -ak_yt, ak_or);
            translate([ak_xn0, -ak_yt - ak_or, -ak_h]) cube([ak_xmed - ak_xn0, ak_yt + ak_or, ak_bd]);
            ak_ext(ak_xrim, ak_xmed) circle(r = ak_Rb);
            ak_ext(ak_xrim, ak_xmed) ak_extlug2d();
        }
        ak_ext(ak_xrim - 1, ak_xmed + 1) circle(d = ak_bore);                       // motor + plate bore
        // plug window through the cup wall, front-proximal
        ak_ext(ak_win_x0, ak_win_x1) intersection() { ak_ring(ak_bore / 2 - 1, ak_Rb + 1); rotate(-ak_plug_psi) translate([0, -ak_win_w / 2]) square([ak_Rb + 2, ak_win_w]); }
        // cable channel up the neck's front face from the window (plug cable, 2 power + 2 CAN)
        translate([ak_win_x0, -ak_yt - 1, ak_h - 6.0]) cube([ak_win_x1 - ak_win_x0, ak_yt + 1 - ak_Rb, 6.1]);
        // wire tunnel along the bar, then a drilled link to the plate's radial wire hole
        translate([xc, -ak_pin_y - 1, 0]) rotate([-90, 0, 0]) cylinder(d = ak_tunnel, h = ak_pin_y - ak_yt + 1 + 1);
        hull() { translate([xc, -ak_yt, 0]) sphere(d = 3.0); translate([ak_xmid_pl, -ak_Rb + 0.5, 0]) sphere(d = 3.0); }
        translate([ak_xmid_pl, 0, 0]) rotate([90, 0, 0]) cylinder(d = 2.4, h = ak_Rb + 1);
        // three radial countersunk M2.5 holes into the plate rim (psi 0, 120, 270)
        for (p = [0, 120, 270]) translate([ak_xmid_pl, 0, 0]) rotate([-p, 0, 0]) rotate([-90, 0, 0]) {
            cylinder(d = 2.9, h = ak_Rb + 1);
            translate([0, 0, ak_Rb - 1.5]) cylinder(d1 = 2.9, d2 = 5.9, h = 1.51);
        }
        // toe-spring thigh anchor face: 2 x M3 through the bar's medial wall (docs/mechanical/AK45_KNEE_BLOCK.md section 10)
        for (z = [-ak_anc_z, ak_anc_z]) translate([ak_xb0 - 1, -ak_pin_y + ak_anc_y, z]) rotate([0, 90, 0]) cylinder(d = ak_anc_d, h = ak_wall + 2);
        // lightening and cable bay (the old knee-servo pocket, shortened), open at the back face
        translate([xc - ak_bay_w / 2, -ak_pin_y + ak_bay_y0, -ak_h - 1]) cube([ak_bay_w, ak_bay_l, ak_bay_d + 1]);
    }
}

// ---------- floor plate with hub, 6061-T6 (machined; fabricator) ----------
module ak_plate() {
    difference() {
        union() {
            translate([ak_xfl, 0, 0]) rotate([0, 90, 0]) cylinder(d = ak_bore - 0.2, h = ak_tp);
            translate([ak_xmed - 0.01, 0, 0]) rotate([0, 90, 0]) cylinder(d = ak_hub_od, h = ak_hub_l + 0.01);
        }
        translate([ak_xfl - 1, 0, 0]) rotate([0, 90, 0]) cylinder(d = ak_pin + 0.05, h = ak_tp + ak_hub_l + 2);   // tube, glued
        for (a = [45, 135, 225, 315]) translate([0, ak_rear_pcd / 2 * cos(a), -ak_rear_pcd / 2 * sin(a)]) {
            translate([ak_xfl - 1, 0, 0]) rotate([0, 90, 0]) cylinder(d = 2.7, h = ak_tp + 2);
            translate([ak_xmed - 2.6, 0, 0]) rotate([0, 90, 0]) cylinder(d = 5.0, h = 3);                         // head counterbore
        }
        translate([ak_xmid_pl, 0, 0]) rotate([90, 0, 0]) cylinder(d = 2.4, h = ak_bore);                        // leg-wire hole, psi 180
        for (p = [0, 120, 270]) translate([ak_xmid_pl, 0, 0]) rotate([-p, 0, 0]) rotate([-90, 0, 0])
            translate([0, 0, ak_bore / 2 - 6]) cylinder(d = 2.05, h = 7);                                          // M2.5 tap
        if (ak_st2) translate([ak_xmed - 3, ak_drum_r * 0.75 * cos(90), -ak_drum_r * 0.75 * sin(90)])
            rotate([0, 90, 0]) cylinder(d = 3.0, h = 4);                                                           // drum-2 rest pin seat (clocking set at assembly)
    }
}

// ---------- stud cap on cheek A (bought / machined; fabricator) and its M3 stud ----------
module ak_cap() {
    translate([-ak_tc, 0, 0]) rotate([0, 90, 0]) cylinder(d = ak_cap_d - 0.2, h = ak_cap_t);
    translate([-ak_tc - ak_stud_proud, 0, 0]) rotate([0, 90, 0]) cylinder(d = ak_stud_d, h = ak_stud_proud + ak_cap_t);
}

// ---------- knee tube (304, existing stock) ----------
module ak_tube() {
    difference() {
        translate([ak_tube_x0, 0, 0]) rotate([0, 90, 0]) cylinder(d = ak_pin, h = ak_tube_x1 - ak_tube_x0);
        translate([ak_tube_x0 - 1, 0, 0]) rotate([0, 90, 0]) cylinder(d = ak_pid, h = ak_tube_x1 - ak_tube_x0 + 2);
        translate([ak_xmid_pl, 0, 0]) rotate([90, 0, 0]) cylinder(d = 2.4, h = ak_pin);                           // cross-hole
    }
}

// ---------- shank yoke (printed): cheek A on the rotor, cheek B on the tube, bridge between them ----------
module ak_yoke() {
    difference() {
        union() {
            ak_ext(-ak_tc, 0) ak_yoke2d();
            ak_ext(ak_xcb, ak_xcb + ak_tc) ak_yoke2d();
            ak_ext(-0.01, ak_xcb + 0.01) ak_bridge2d();
        }
        for (a = [30, 150, 270]) translate([0, ak_out_pcd / 2 * cos(a), -ak_out_pcd / 2 * sin(a)]) {
            translate([-ak_tc - 1, 0, 0]) rotate([0, 90, 0]) cylinder(d = 2.9, h = ak_tc + 2);
            translate([-ak_tc - 1, 0, 0]) rotate([0, 90, 0]) cylinder(d = 5.0, h = 1 + 2.6);                      // head counterbore
        }
        translate([-ak_tc - 1, 0, 0]) rotate([0, 90, 0]) cylinder(d = 8.0, h = ak_tc + 2);                         // rotor centre clearance (bore TBD)
        translate([-ak_tc - 1, 0, 0]) rotate([0, 90, 0]) cylinder(d = ak_cap_d, h = 1 + ak_cap_t);               // flush pocket for the stud cap (toe spring eyelet post)
        translate([ak_xcb - 1, 0, 0]) rotate([0, 90, 0]) cylinder(d = ak_pin + 0.15, h = ak_tc + 2);               // running fit on the tube
        for (a = [90, 270]) translate([ak_xcb - 1, 0.75 * ak_drum_r * cos(a), -0.75 * ak_drum_r * sin(a)])
            rotate([0, 90, 0]) cylinder(d = 1.8, h = 6);                                                           // drum-1 M2 screws
    }
}


// The femur in the old bar frame of cad/femur_knee.scad and cad/unit1_master.scad: hip end at Y = 0, bar X 0 .. bar width,
// bay open at Z = bar depth (a 180 deg turn about Y, not a mirror, so the part keeps its hand).
module ak_femur_bar_frame() { translate([ak_xmed, ak_pin_y, ak_h]) rotate([0, 180, 0]) ak_femur(); }

// ---------- drums (printed; drum 2, lug and dowel metal per docs/mechanical/GAIT_GAP_PROPOSAL.md section 9.6) ----------
module ak_groove(r, t) { translate([0, 0, t / 2 - 1.0]) difference() { cylinder(r = r + 1, h = 2.0); translate([0, 0, -1]) cylinder(r = r - 1.0, h = 4); } }
module ak_drum1() {   // stage 1, fixed to cheek B by 2 x M2 at 90 / 270 deg on 0.75 r; dowel seat for the stage-2 dog on its -x face
    translate([ak_xd1, 0, 0]) rotate([0, 90, 0]) difference() {
        cylinder(r = ak_drum_r, h = 6.0);
        translate([0, 0, -1]) cylinder(d = ak_pin + 0.15, h = 8);
        ak_groove(ak_drum_r, 6.0);
        translate([ak_drum_r - 3, 0, 3.0]) rotate([0, 90, 0]) cylinder(d = 1.4, h = 6, center = true);
        for (a = [90, 270]) rotate([0, 0, a]) translate([0.75 * ak_drum_r, 0, -1]) cylinder(d = 2.2, h = 8);
        if (ak_st2) rotate([0, 0, 180]) translate([0.75 * ak_drum_r, 0, -1]) cylinder(d = 3.0, h = 1 + 1.4);
    }
    if (ak_st2) color("silver") translate([ak_xd1 - 3.0, 0, 0]) rotate([180, 0, 0]) rotate([0, 90, 0]) translate([0.75 * ak_drum_r, 0, 0]) cylinder(d = 3.0, h = 4.4);
}
module ak_drum2() {   // stage 2, free on the hub; drive lug on its +x face (meets the dowel at ak_engage), rest lug on its -x face (plate pin)
    // S has no stage 2 (ak_st2 false: 6 mm hub stack, drum 1 at x 57.2-63.2, sim/ak45_knee.py drum2 = 0): the module draws nothing there. Before this guard
    // `part="drum2"` at S drew a drum at the M-style position, which sat inside drum 1 (0.706 cm3) and the yoke (0.004 cm3) at every knee angle,
    // the constant 0.72 cm3 "overlap" the 155 deg study found. The drawn S assembly never contained it.
    if (ak_st2) {
    ang = 180 + ak_engage + (1.5 + 2.0) / (0.75 * ak_drum_r) * 180 / PI;
    translate([ak_xd2, 0, 0]) rotate([0, 90, 0]) union() {
        difference() {
            cylinder(r = ak_drum_r, h = 6.0);
            translate([0, 0, -1]) cylinder(d = ak_hub_od + 0.15, h = 8);
            ak_groove(ak_drum_r, 6.0);
            translate([ak_drum_r - 3, 0, 3.0]) rotate([0, 90, 0]) cylinder(d = 1.4, h = 6, center = true);
        }
        rotate([0, 0, ang]) translate([0.75 * ak_drum_r - 2.0, -2.0, 5.99]) cube([4.0, 4.0, 3.01]);
        rotate([0, 0, ang]) translate([0.75 * ak_drum_r - 2.0, -2.0, -3.0]) cube([4.0, 4.0, 3.01]);
    }
    }
}

// ---------- motor envelope (from the drawing), for assembly renders ----------
module ak_motor() {
    translate([ak_boss_h, 0, 0]) rotate([0, 90, 0]) cylinder(d = ak_mot_d, h = ak_mot_l - ak_boss_h);
    rotate([0, 90, 0]) cylinder(d = ak_boss_d, h = ak_boss_h + 0.01);
    // plug envelope (ESTIMATE): 10 x 8 mm on the cylinder, mating plug 12 mm proud (ASSUMED)
    translate([ak_mot_l - ak_plug_x1, 0, 0]) rotate([-ak_plug_psi, 0, 0]) translate([0, ak_mot_d / 2 - 2, -4]) cube([ak_plug_x1 - ak_plug_x0, 14, 8]);
}
