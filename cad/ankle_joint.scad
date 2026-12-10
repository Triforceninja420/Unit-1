// Unit-1: ankle joint (pitch over roll), two Feetech STS3250 in direct drive, with hard stops and bumpers. Units: mm.
// docs/mechanical/ANKLE_JOINT.md has the layout, per-size table, stop angles, mass, fit check and bench tests; bom/ankle_joint.py
// repeats the layout formulas and test/mechanical/test_ankle_joint.py keeps the two equal. The 2.5:1 stage (cad/ankle_stage.scad) on the PITCH
// servo is Craig's call for all six sizes (2026-12-10 6:31 AM PT, ankle pick A1; roll stays direct). It is DRAWN here in the lateral layout
// Craig picked at 7:53 AM PT (D9): P moves 35 mm forward with its long side pointing back, the gear pair stands lateral of the roll servo's
// end (stage_on, default true), the output shaft is the pitch axis and the fork's lateral arm clamps it outboard of the outer plate
// (docs/mechanical/ANKLE_JOINT.md section 15). stage_on = false draws the earlier direct-drive joint for comparison.
//
// Chain (sim/mujoco/build_model.py order): shank -> FORK -> pitch axis -> P servo (body on the CRADLE) -> CRADLE ->
// roll axis -> R servo (body on the HEEL BASE) -> HEEL BASE (foot) -> forefoot (cad/forefoot.scad) bolted in front.
//   P = ankle pitch STS3250 (ID 5 / 11), shaft along +Y (horn lateral), body lying, long side forward.
//   R = ankle roll STS3250 (ID 6 / 12), shaft along +X (horn forward), body lying, long side lateral, fixed to the foot.
// Each idler side carries an external 688ZZ on an 8 mm stub, so the joint does not hang on the servo's own idler.
//
// Frame (LEFT foot; the right foot is the mirror in Y): X forward from the back of the heel, Y lateral (+Y = outside of
// the left foot), Z up from the ground. Foot centreline y = 0. Signs as the sim: pitch + = plantarflexion (about +Y),
// roll + = eversion for the left foot (about +X).
//
// Servo data (Feetech ST-3250-C001 drawing, ftservo wiki, read 2026-12-09): body 45.22 x 24.72, case 31.6 along the
// shaft plus the 3.4 mm spline boss (35 total), shaft 9.0 mm from one end (+-0.5, repo value; the bottom view reads
// about 10.3: TBD on a sample), idler boss d6 with an M3 screw, idler-face M2 holes at 8.2 and 32.5 mm from the shaft,
// +-10.25 mm across (pixel-read, TBD on a sample), two 5264 3P plugs on the idler face 10.3-17.8 mm from the shaft.
// ASSUMED (not sourced): horn seat face 6.0 mm above the case (boss 3.4 + 2.6 horn plate), horn d20, plug keep-out
// 12 mm off the idler face. Bumper material: TBD.
//
// Render:  openscad --hardwarnings -D 'variant="M"' -D 'part="assembly"' -o ankle_M.stl ankle_joint.scad
// part: "assembly" (pose by pitch / roll), "fork", "cradle", "heel_base", "bumpers", "servos", "foot_env",
//       "moving" / "fixed" (collision-check groups), "plugs_P" / "plugs_R".
// HD-S and HD-M are PROPOSALS (docs/overview/SIZE_LADDER_PROPOSAL.md), drawn parametrically, not in the size table.

variant = "S";
part    = "assembly";
stage_on = true;      // Craig 7:53 AM PT (D9): the 2.5:1 pitch stage drawn in the lateral layout (false = the earlier direct drive)
stage_mode = "off";   // "off" (direct drive as drawn, the default), "pitch": reserve the decided 2.5:1 pitch stage space (A1), "keepout": both servos (study)
stage_p_flip = false; // gear side of P's stage: false = forward (+X, long side forward), true = rearward
stage_r_flip = false; // gear side of R's stage: false = lateral (+Y), true = medial
pitch   = 0;      // deg, + plantarflexion; travel -20 .. +50
roll    = 0;      // deg, + eversion (left foot); travel -35 .. +15
$fn = 40;

// [name, s, wall_k, H]   (S/M/L/HD: cad/unit1_master.scad; HD-S/HD-M: proposals)
VARIANTS = [
    ["S",    1.00,  1.0, 449],
    ["M",    1.15,  1.0, 516],
    ["L",    1.30,  1.0, 584],
    ["HD",   1.30,  1.5, 584],
    ["HD-S", 1.075, 1.5, 483],
    ["HD-M", 1.225, 1.5, 550],
];
V      = VARIANTS[search([variant], VARIANTS)[0]];
s      = V[1];
wall_k = V[2];
H      = V[3];

// --- travel (Craig 2026-12-09 11:45 PM PT: 20 up / 50 down; roll from the sim's AAOS stand-in) ---
dorsi_deg   = 30.0;  // Craig 2026-12-10 6:31 AM PT (ankle pick A3): 30 deg bumper-contact stop, 28 deg firmware soft limit, all six sizes (was 20)
p_corner_deg = -1;   // study only: angle used for the fork crossbar height (-1 = the stop angle dorsi_deg; the drawn geometry)
plantar_deg = 50.0;
inv_deg     = 35.0;     // human-textbook stand-in (goniometer.io AAOS chart, sim ROM)
ev_deg      = 15.0;     // human-textbook stand-in

// --- STS3250 ---
sv_L = 45.22; sv_W = 24.72; sv_case = 31.6; sv_boss = 3.4; shaft_from_end = 9.0;
sv_long = sv_L - shaft_from_end;         // 36.22, shaft to the far end
sv_half = sv_W / 2;                      // 12.36
horn_top = 6.0;  horn_d = 20.0;          // ASSUMED
idler_d = 6.0;   idler_h = 1.5;
hole_u = [8.2, 32.5]; hole_v = 10.25;    // idler-face M2 holes (TBD on a sample)
plug_u0 = 10.3; plug_u1 = 17.8; plug_v = 9.5; plug_h = 12.0;

// --- stock parts ---
brg_od = 16; brg_id = 8; brg_w = 5;      // 688ZZ (docs/mechanical/ANKLE_STAGE.md section 5)
stub_d = 8;   stub_sock = 6;             // 8 mm steel stub, 6 mm socket in the mount plate (part TBD)
pin_d  = 4;                              // stop dowel (part TBD)
bump_t = 1.5;                            // bumper pad thickness, material TBD
clr    = 0.5;                            // Formlabs part clearance (repo convention)

// --- forefoot / foot (cad/forefoot.scad and cad/toe_joint.scad, scaled by s as sim/mujoco/build_model.py does) ---
ff_h    = 9.0 * s;
ff_w    = 48.0 * s;
ff_len  = 30.0 * s;
toe_len = 14.0 * s;
foot_l  = 0.152 * H;                     // cad/dock.scad (Drillis & Contini via Winter)
rear    = foot_l - toe_len;              // heel to MTP axis
x_ff    = rear - ff_len;                 // forefoot heel face
x_slot  = rear - 5.0 * s;                // toe slot zone starts (toe_d/2 + clearance)
toe_sweep_h = 19.2 * s;                  // big toe at 70 deg extension (toe_joint.scad geometry)
lap_t   = 2.0;                           // heel-base deck bonded on the forefoot top
// Craig 2026-12-10 12:48 AM PT: widen the foot so it covers R's lateral overhang (R's long side is lateral). The heel base grows a
// lateral wing: foot edge 1 mm past R's lateral end (= the crossbar's lateral end), medial edge unchanged (-ff_w / 2).
foot_lat = sv_long + 1.0;                // lateral foot edge from the centreline, 37.22 mm at every size
foot_w_new = foot_lat + ff_w / 2;        // new foot width at the heel base

// --- section sizes ---
t_a  = max(6.0, 6.0 * s * wall_k);       // arms (fork arms, cradle roll arms)
t_cb = 5.0 * s * wall_k;                 // cradle crossbar under P
t_mp = 8.0;                              // servo mount plates (stub socket + idler pocket)
t_fk = 6.0 * s * wall_k;                 // fork crossbar (shank interface plate)
r_bi = 9.5;                              // boss around a 688ZZ seat (1.5 mm wall; keeps the plug zone clear)
r_bh = horn_d / 2 + 1.0;                 // boss on a horn


// --- roll joint (R fixed to the foot) ---
z_deck = ff_h + lap_t;                   // R rests here
h_r    = z_deck + sv_half;               // roll axis height
X_F    = x_slot - clr;                   // front face of the cradle front arm
x_hf   = X_F - t_a;                      // R horn seat face
x_Rb   = x_hf - horn_top - sv_case;      // R idler face
x_mp0  = x_Rb - t_mp;                    // R mount plate rear face
x_ra1  = x_mp0 - clr;                    // cradle rear arm front face
x_ra0  = x_ra1 - t_a;                    // cradle rear arm back face
heel_overhang = max(0, -x_ra0);          // above-ground overhang behind the heel line
mp_top = sv_half + 1.0;                  // R mount plate top above the roll axis (1 mm proud of R: the plate is the stop)
// eversion stop: the plate's lateral top corner meets the bumper on the crossbar underside at ev_deg
ev_face = sv_long * sin(ev_deg) + mp_top * cos(ev_deg);
z_cb   = h_r + ev_face + bump_t;         // crossbar underside
// inversion stop: the plate's medial ear corner meets the bumper on the lug face at inv_deg
ear_y = -shaft_from_end; ear_z = 17.0; ear_y_med = -13.0; ear_r0 = 14.0;
ear_r = norm([ear_y, ear_z]);
ear_a = atan2(ear_z, ear_y);             // 117.9 deg
inv_face_a = ear_a - inv_deg;            // radial face angle in the cradle frame
lug_r0 = 18.0;
lug_a0 = 72.0;

// --- pitch joint ---
x_p  = 0.20 * foot_l;                    // sim/mujoco/build_model.py ankle_x_from_heel
h_p  = z_cb + t_cb + sv_half;            // P lies on the crossbar
y_Pi = -(sv_case + horn_top - t_mp - clr) / 2;    // P idler face (stack centred on y = 0)
y_fi1 = y_Pi - t_mp - clr;               // fork idler arm inner face
y_fi0 = y_fi1 - t_a;
// --- 2.5:1 pitch stage, lateral layout (Craig 7:53 AM PT, D9; gear data cad/ankle_stage.scad, docs/mechanical/ANKLE_STAGE.md section 4) ---
sg_cd = 35; sg_zin = 20; sg_zout = 50; sg_m = 1.0; sg_face = 10; sg_pt = 5; sg_gap = 0.5;
sg_tip_out = sg_m * (sg_zout + 2) / 2;   // 26.0 output gear tip radius
sg_tip_in  = sg_m * (sg_zin + 2) / 2;    // 11.0 pinion tip radius
sg_adapt_d = 12;                         // horn adapter (pinion shaft) diameter
sg_lat_c   = 2.0;                        // inner plate medial face past R's lateral end (sv_long)
sg_ring_out = 14; sg_ring_in = 12;       // plate rings around the output and pinion bearings
xPs = x_p + (stage_on ? sg_cd : 0);      // P shaft X (the pitch axis when direct)
dP  = stage_on ? -1 : 1;                 // P long side: +X direct, -X with the stage (body runs back toward the pitch axis)
cb_front = max(X_F, xPs + (dP > 0 ? sv_long : shaft_from_end) + 1.0);   // crossbar front: under P's front end
y_S0  = sv_long + sg_lat_c;              // stage inner plate medial face (38.22 mm)
y_Sg  = y_S0 + sg_pt + sg_gap;           // gear plane medial face
y_So  = y_Sg + sg_face + sg_gap;         // outer plate medial face
y_fh0 = stage_on ? y_So + sg_pt + sg_gap : y_Pi + sv_case + horn_top;   // fork lateral arm inner face (on the output shaft / on P's horn)
sg_posts = [[x_p - 24, h_p - 20], [x_p + 21, h_p - 23], [x_p + 38, h_p - 17]];   // M3 tie posts (d6), outside both gear tips, all below the
                                         // axis so the fork crossbar sweeping overhead (radius >= z_fk - h_p) passes the plate tops
y_fh1 = y_fh0 + t_a;
r_sp  = 20.0;                            // pitch stop pin radius (pin points backward, -X)
d_pin_a = asin((pin_d / 2) / r_sp);      // pin edge offset
d_end_a = asin((pin_d / 2 + bump_t) / r_sp);
r_pl  = r_sp + pin_d / 2 + clr + 1.75;   // P mount plate rear radius (24.25)
p_corner = sv_long * sin(p_corner_deg < 0 ? dorsi_deg : p_corner_deg) + sv_half * cos(p_corner_deg < 0 ? dorsi_deg : p_corner_deg);   // P front-top corner at full dorsiflexion
// 30 deg stop (A3): this rule raises the crossbar 4.56 mm over its 20 deg height at every size (p_corner 28.81 vs r_pl 24.25); the CAD check
// (part check_dorsi at pitch -34.34, the rigid stop, roll -35 / 0 / +15) is clear at all six sizes with it, and not clear at 4.0 mm (M, HD-M, L, HD).
z_fk  = h_p + max(p_corner, r_pl) + 1.0; // fork crossbar underside
z_if  = z_fk + t_fk;                     // shank interface plane
xf    = max(16.0, 11.0 * s + 5.0);       // fork crossbar half length (X)
// P mount plate top: clipped at P's top face (sv_half over the axis) up to a 20 deg stop; past that it rises so the wall over the pocket end
// stays the 0.96 mm of the 20 deg drawing (docs/mechanical/ANKLE_JOINT.md 13.1: +3.25 mm at 30 deg). Pocket outer radius r_sp + pin_d / 2 + 0.75.
plate_top = dorsi_deg <= 20 ? sv_half : max(sv_half, (r_sp + pin_d / 2 + 0.75) * sin(dorsi_deg + asin((pin_d / 2 + bump_t) / r_sp)) + (sv_half - (r_sp + pin_d / 2 + 0.75) * sin(20 + asin((pin_d / 2 + bump_t) / r_sp))));
bar_w = 31.0 * s; bar_d = 22.0 * s;      // assumed shank section (sim bar_w x bar_d, old-femur section)
ankle_h_sim = 0.530 * H - 2 * 110.0 * s; // sim ankle height (both axes)

assert(z_cb - h_r > sv_long * sin(ev_deg) + sv_half * cos(ev_deg), "R case reaches the crossbar before the stop");
assert(ear_r > lug_r0 && ear_r < lug_r0 + 3, "ear corner misses the inversion lug");
assert(inv_face_a > lug_a0 + 5, "inversion lug too thin");
assert(h_r - r_bh > z_deck + 1.0, "front arm boss too close to the deck");
assert(h_r - r_bi > z_deck, "rear arm boss below the deck");
assert(h_p - r_bh > z_cb + t_cb + 1.0, "fork horn boss too close to the crossbar");
assert(t_a >= brg_w + 1, "arm too thin for the 688ZZ seat");

echo(str("ANKLE ", variant, " s=", s, " wall_k=", wall_k, " H=", H, " foot_l=", foot_l, " x_ff=", x_ff, " x_slot=", x_slot,
         " h_r=", h_r, " h_p=", h_p, " z_cb=", z_cb, " z_fk=", z_fk, " plate_top=", plate_top, " z_if=", z_if, " x_p=", x_p,
         " x_ra0=", x_ra0, " X_F=", X_F, " heel_overhang=", heel_overhang, " width=", y_fh1 - y_fi0, " foot_w_new=", foot_w_new, " foot_lat=", foot_lat,
         " y_fi0=", y_fi0, " y_fh1=", y_fh1, " ankle_h_sim=", ankle_h_sim,
         " ev_face=", ev_face, " inv_face_a=", inv_face_a, " t_a=", t_a, " t_cb=", t_cb, " t_fk=", t_fk));

// ================================================================ servo (local: shaft +Z, case z -31.6..0, long side +X)
module servo_body() {
    color("dimgray") translate([-shaft_from_end, -sv_half, -sv_case]) cube([sv_L, sv_W, sv_case]);
    color("silver") cylinder(d = 12, h = sv_boss);
    color("silver") translate([0, 0, sv_boss]) cylinder(d = horn_d, h = horn_top - sv_boss);
    color("silver") translate([0, 0, -sv_case - idler_h]) cylinder(d = idler_d, h = idler_h);
}
dorsi_relief_deg = 45;   // the fork's medial arm is relieved for this much dorsiflexion (or dorsi_deg, if larger); the stop stays at dorsi_deg
relief_c = 1.0;          // mm clearance around the swept plug keep-out
module plug_zone_c(c) { translate([plug_u0 - c, -plug_v - c, -sv_case - plug_h - c]) cube([plug_u1 - plug_u0 + 2 * c, 2 * plug_v + 2 * c, plug_h + 2 * c]); }
module plug_swept(to) {   // P's plug keep-out swept through 0..to deg of dorsiflexion, in the fork's own frame (roll 0 pose)
    for (a = [0 : 0.5 : to]) translate([x_p, 0, h_p]) rotate([0, -a, 0]) translate([-x_p, 0, -h_p]) to_P() plug_zone_c(relief_c);
}
module plug_zone() { translate([plug_u0, -plug_v, -sv_case - plug_h]) cube([plug_u1 - plug_u0, 2 * plug_v, plug_h]); }
module idler_holes(depth) {   // on the idler face, going -Z
    for (u = hole_u) for (v = [-hole_v, hole_v]) translate([u, v, -sv_case - depth]) cylinder(d = 2.4, h = depth + 0.01);
}
module to_P() { translate([xPs, y_Pi + sv_case, h_p]) rotate([-90, 0, 0]) rotate([0, 0, stage_on ? 180 : 0]) children(); }
module to_R() { multmatrix([[0, 0, 1, x_Rb + sv_case], [1, 0, 0, 0], [0, 1, 0, h_r], [0, 0, 0, 1]]) children(); }

// ================================================================ heel base (foot): sole block, deck, R mount plate
module heel_base() {
    color("goldenrod") difference() {
        union() {
            translate([0, -ff_w / 2, 0]) cube([x_ff, ff_w, z_deck]);                                   // sole block
            translate([x_ff - 0.01, -ff_w / 2, ff_h]) cube([X_F - t_a - 1.0 - x_ff, ff_w, lap_t]);    // deck on the forefoot top
            // lateral wing: R rests on it where it is wider than the forefoot; flush with the sole block, same height as the deck top
            translate([0, ff_w / 2 - 0.01, 0]) cube([X_F - t_a - 1.0, foot_lat - ff_w / 2 + 0.01, z_deck]);
            // R mount plate (YZ outline = R section, 1 mm proud at the top, plus the medial stop ear)
            translate([x_mp0, 0, 0]) rotate([90, 0, 90]) linear_extrude(t_mp) union() {
                translate([-shaft_from_end, z_deck - 4]) square([sv_L, h_r + mp_top - (z_deck - 4)]);
                // stop ear: its contact face is radial (angle ear_a, r ear_r0..ear_r), the ear body lies at larger angles
                translate([0, h_r]) polygon([[ear_r0 * cos(ear_a), ear_r0 * sin(ear_a)], [ear_y, ear_z], [ear_y_med, ear_z],
                                             [ear_y_med, 8.0], [ear_y, 8.0]]);
            }
        }
        // 10 sheath tunnels on the forefoot seat pattern (cad/forefoot.scad rows_in, toe_xc), heel face to forefoot face
        for (yc = [-17, -6.5, 2, 10.5, 19]) for (zr = [1.9, 7.1])
            translate([-1, yc * s, zr * s]) rotate([0, 90, 0]) cylinder(d = 2.1, h = x_ff + 2);
        // R mount plate: stub socket (rear), idler pocket (front), M2 screw holes with heads counterbored on the rear, plug window
        translate([x_mp0 - 0.01, 0, h_r]) rotate([0, 90, 0]) cylinder(d = stub_d, h = stub_sock);
        translate([x_Rb - 2, 0, h_r]) rotate([0, 90, 0]) cylinder(d = idler_d + 1, h = 2.01);
        for (u = hole_u) for (v = [-hole_v, hole_v]) {
            translate([x_mp0 - 1, u, h_r + v]) rotate([0, 90, 0]) cylinder(d = 2.4, h = t_mp + 2);
            translate([x_mp0 - 0.01, u, h_r + v]) rotate([0, 90, 0]) cylinder(d = 4.2, h = 2.2);
        }
        translate([x_mp0 - 1, plug_u0 - clr, h_r - plug_v]) cube([t_mp + 2, plug_u1 - plug_u0 + 2 * clr, 2 * plug_v]);
    }
}

// ================================================================ cradle (P on top, roll arms down to R)
module cradle() {
    color("steelblue") difference() {
        union() {
            // crossbar under P, from the rear arm to the front arm, medial plate to past R's lateral end
            translate([x_ra0, y_Pi - t_mp, z_cb]) cube([cb_front - x_ra0, (stage_on ? y_S0 : sv_long + 1.0) - (y_Pi - t_mp), t_cb]);
            // P mount plate (XZ outline: P section + rear disc for the stop window), down to the crossbar
            translate([0, y_Pi, 0]) rotate([90, 0, 0]) linear_extrude(t_mp) intersection() {
                hull() {
                    translate([xPs - (dP > 0 ? shaft_from_end : sv_long), h_p - sv_half]) square([sv_L, sv_W]);
                    translate([x_p, h_p]) circle(r = r_pl);
                    translate([x_ra0, z_cb]) square([cb_front - x_ra0, 0.01]);
                }
                union() {   // raised top only behind the axis (the stop pocket); with the stage, P's top face in front of it (D9)
                    translate([x_ra0 - 50, z_cb]) square([(stage_on ? x_p - x_ra0 + 50 : 200), h_p + plate_top - z_cb]);
                    if (stage_on) translate([x_p - 0.01, z_cb]) square([150, h_p + sv_half - z_cb]);
                }
            }
            // front roll arm (on R's horn) and rear roll arm (688ZZ on the stub)
            for (a = [[x_hf, r_bh, 12], [x_ra0, r_bi, 12]]) translate([a[0], 0, 0]) rotate([90, 0, 90]) linear_extrude(t_a)
                hull() { translate([0, h_r]) circle(r = a[1]); translate([-a[2], z_cb]) square([a[2] + (a[0] == x_hf ? a[2] : 0), t_cb]); }
            // inversion lug under the crossbar, in the R mount plate's X slab
            translate([x_mp0 - 1, 0, 0]) rotate([90, 0, 90]) linear_extrude(t_mp + 2)
                translate([0, h_r]) polygon([[lug_r0 * cos(lug_a0), lug_r0 * sin(lug_a0)],
                    [lug_r0 * cos(inv_face_a - bump_t / ear_r * 180 / PI), lug_r0 * sin(inv_face_a - bump_t / ear_r * 180 / PI)],
                    [(z_cb - h_r) / tan(inv_face_a - bump_t / ear_r * 180 / PI), z_cb - h_r + 0.01],
                    [(z_cb - h_r) / tan(lug_a0), z_cb - h_r + 0.01]]);
        }
        // P mount plate: stub socket (medial), idler pocket, M2 holes (heads counterbored medially), plug window
        translate([x_p, y_Pi - t_mp - 0.01, h_p]) rotate([-90, 0, 0]) cylinder(d = stub_d, h = stub_sock);
        translate([xPs, y_Pi - 2, h_p]) rotate([-90, 0, 0]) cylinder(d = idler_d + 1, h = 2.01);
        for (u = hole_u) for (v = [-hole_v, hole_v]) {
            translate([xPs + dP * u, y_Pi - t_mp - 1, h_p + v]) rotate([-90, 0, 0]) cylinder(d = 2.4, h = t_mp + 2);
            translate([xPs + dP * u, y_Pi - t_mp - 0.01, h_p + v]) rotate([-90, 0, 0]) cylinder(d = 4.2, h = 2.2);
        }
        translate([(dP > 0 ? xPs + plug_u0 : xPs - plug_u1) - clr, y_Pi - t_mp - 1, h_p - plug_v]) cube([plug_u1 - plug_u0 + 2 * clr, t_mp + 2, 2 * plug_v]);
        // pitch stop pocket: annular sector for the fork pin, 6 mm deep from the medial face
        translate([0, y_Pi - t_mp - 0.01, 0]) rotate([-90, 0, 0]) linear_extrude(6.01) translate([x_p, -h_p])
            mirror([0, 1, 0]) sector(r_sp - pin_d / 2 - 0.75, r_sp + pin_d / 2 + 0.75, 180 - dorsi_deg - d_end_a, 180 + plantar_deg + d_end_a);
        // roll bearing seat in the rear arm, horn seat recess in the front arm
        translate([x_ra0 - 1, 0, h_r]) rotate([0, 90, 0]) cylinder(d = brg_od, h = t_a + 2);
        translate([x_hf - 0.01, 0, h_r]) rotate([0, 90, 0]) cylinder(d = horn_d + 0.5, h = 1.0);
    }
}

module sector(r0, r1, a0, a1) {
    n = 24;
    polygon(concat([for (i = [0 : n]) let(a = a0 + (a1 - a0) * i / n) [r1 * cos(a), r1 * sin(a)]],
                   [for (i = [n : -1 : 0]) let(a = a0 + (a1 - a0) * i / n) [r0 * cos(a), r0 * sin(a)]]));
}

// ================================================================ fork (shank end): crossbar + horn arm + idler arm (688ZZ, stop pin)
module fork() {
    color("indianred") difference() {
        union() {
            translate([x_p - xf, y_fi0, z_fk]) cube([2 * xf, y_fh1 - y_fi0, t_fk]);
            // horn arm (lateral)
            translate([0, y_fh1, 0]) rotate([90, 0, 0]) linear_extrude(t_a) hull() {
                translate([x_p, h_p]) circle(r = r_bh); translate([x_p - xf, z_fk]) square([2 * xf, t_fk]); }
            // idler arm (medial): bearing boss, pin boss, rear half of the crossbar (keeps P's plug zone clear)
            difference() {   // relieved where P's plug keep-out sweeps through dorsiflexion (section 13 of docs/mechanical/ANKLE_JOINT.md)
                translate([0, y_fi1, 0]) rotate([90, 0, 0]) linear_extrude(t_a) hull() {
                    translate([x_p, h_p]) circle(r = r_bi);
                    translate([x_p - r_sp, h_p]) circle(r = pin_d / 2 + 2);
                    translate([x_p - xf, z_fk]) square([xf - 3, t_fk]); }
                plug_swept(max(dorsi_relief_deg, dorsi_deg));
            }
            // stop pin (dowel) protruding into the cradle pocket
            translate([x_p - r_sp, y_fi1 - 3, h_p]) rotate([-90, 0, 0]) cylinder(d = pin_d, h = 3 + clr + 5.5);
        }
        translate([x_p, y_fi0 - 1, h_p]) rotate([-90, 0, 0]) cylinder(d = brg_od, h = t_a + 2);              // 688ZZ seat
        if (!stage_on) translate([x_p, y_fh0 - 0.01, h_p]) rotate([-90, 0, 0]) cylinder(d = horn_d + 0.5, h = 1.0);   // horn recess
        else translate([x_p, y_fh0 - 1, h_p]) rotate([-90, 0, 0]) cylinder(d = brg_id, h = t_a + 2);         // output shaft bore (8 mm)
        for (sx = [-1, 1]) for (sy = [-1, 1])                                                                  // shank interface, 4 x M3
            translate([x_p + sx * (bar_d / 2 - 4), sy * (bar_w / 2 - 4), z_fk - 1]) cylinder(d = 3.4, h = t_fk + 2);
    }
}

module bumpers() {
    color("black") {
        // pitch: pads at both pocket ends (radial faces), modelled as sectors
        translate([0, y_Pi - t_mp + 0.01, 0]) rotate([-90, 0, 0]) linear_extrude(5.98) translate([x_p, -h_p]) mirror([0, 1, 0]) {
            sector(r_sp - pin_d / 2 - 0.75, r_sp + pin_d / 2 + 0.75, 180 - dorsi_deg - d_end_a, 180 - dorsi_deg - d_pin_a);
            sector(r_sp - pin_d / 2 - 0.75, r_sp + pin_d / 2 + 0.75, 180 + plantar_deg + d_pin_a, 180 + plantar_deg + d_end_a);
        }
        // roll eversion pad on the crossbar underside, inversion pad on the lug face
        translate([x_mp0 - 1, 27.0, z_cb - bump_t]) cube([t_mp + 2, 9.5, bump_t]);   // contact at y = 31.5 at the stop
        translate([x_mp0 - 1, 0, 0]) rotate([90, 0, 90]) linear_extrude(t_mp + 2) translate([0, h_r])
            polygon([[lug_r0 * cos(inv_face_a - bump_t / ear_r * 180 / PI), lug_r0 * sin(inv_face_a - bump_t / ear_r * 180 / PI)],
                     [lug_r0 * cos(inv_face_a), lug_r0 * sin(inv_face_a)],
                     [(lug_r0 + 3) * cos(inv_face_a), (lug_r0 + 3) * sin(inv_face_a)],
                     [(lug_r0 + 3) * cos(inv_face_a - bump_t / ear_r * 180 / PI), (lug_r0 + 3) * sin(inv_face_a - bump_t / ear_r * 180 / PI)]]);
    }
}

module servos() { to_P() servo_body(); to_R() servo_body(); }

// ================================================================ 2.5:1 pitch stage, lateral layout (Craig 7:53 AM PT, D9)
// Fixed to the cradle: two 5 mm 6061 plates (inner plate bolted to the crossbar's lateral end face, M3, TBD), three d6 tie posts, the pinion
// on a 12 mm horn adapter from P's 25T horn out to the gear plane, its 8 mm stub in the outer plate's 688ZZ. On the fork: the 50 T output
// gear (drawn as its tip-radius disc, an envelope) on the 8 mm output shaft (the pitch axis), in a 688ZZ in each plate, clamped in the fork's
// lateral arm. Gear rim, web and teeth: cad/ankle_stage.scad. Plate thickness and post positions: ESTIMATE.
module xz_at(y0, t) { translate([0, y0 + t, 0]) rotate([90, 0, 0]) linear_extrude(t) children(); }   // XZ outline extruded y0 .. y0 + t
module sg_plate_outline() {
    difference() {
        hull() { translate([x_p, h_p]) circle(r = sg_ring_out); translate([xPs, h_p]) circle(r = sg_ring_in);
                 for (q = sg_posts) translate(q) circle(r = 4.5); }
        translate([x_p, h_p]) circle(d = brg_od);
        for (q = sg_posts) translate(q) circle(d = 3.2);
    }
}
module stage_fixed() {
    color("lightsteelblue") {
        xz_at(y_S0, sg_pt) difference() { sg_plate_outline(); translate([xPs, h_p]) circle(r = sg_adapt_d / 2 + 1); }
        xz_at(y_So, sg_pt) difference() { sg_plate_outline(); translate([xPs, h_p]) circle(d = brg_od); }
        for (q = sg_posts) translate([q[0], y_S0 + sg_pt - 0.01, q[1]]) rotate([-90, 0, 0]) cylinder(d = 6, h = y_So - y_S0 - sg_pt + 0.02);
    }
    color("silver") {
        translate([xPs, y_Pi + sv_case + horn_top, h_p]) rotate([-90, 0, 0]) cylinder(d = sg_adapt_d, h = y_Sg - (y_Pi + sv_case + horn_top));
        translate([xPs, y_Sg, h_p]) rotate([-90, 0, 0]) cylinder(r = sg_tip_in, h = sg_face);
        translate([xPs, y_Sg + sg_face, h_p]) rotate([-90, 0, 0]) cylinder(d = brg_id, h = y_So + sg_pt - 0.5 - (y_Sg + sg_face));
    }
}
module stage_out() {   // moves with the fork
    color("slategray") {
        translate([x_p, y_Sg, h_p]) rotate([-90, 0, 0]) difference() { cylinder(r = sg_tip_out, h = sg_face); translate([0, 0, -1]) cylinder(d = brg_id, h = sg_face + 2); }
        translate([x_p, y_S0 + 0.5, h_p]) rotate([-90, 0, 0]) cylinder(d = brg_id, h = y_fh1 - (y_S0 + 0.5));
    }
}
module stage_fixed_env() { stage_fixed(); translate([x_p, y_Sg, h_p]) rotate([-90, 0, 0]) cylinder(r = sg_tip_out, h = sg_face); }   // + gear disc


module foot_env() {   // forefoot block and the toe sweep keep-out, for the fit check
    color("tan", 0.4) translate([x_ff, -ff_w / 2, 0]) cube([rear - x_ff, ff_w, ff_h]);
    color("tan", 0.25) translate([x_slot, -ff_w / 2, 0]) cube([foot_l - x_slot, ff_w, toe_sweep_h]);
}

// pose: foot fixed; the cradle turns -roll about the roll axis, the fork turns -pitch about the pitch axis on top of that
module at_roll()  { translate([0, 0, h_r]) rotate([-roll, 0, 0]) translate([0, 0, -h_r]) children(); }
module at_pitch() { at_roll() translate([x_p, 0, h_p]) rotate([0, -pitch, 0]) translate([-x_p, 0, -h_p]) children(); }

if (part == "assembly") {
    heel_base(); foot_env(); to_R() servo_body();
    at_roll() { cradle(); to_P() servo_body(); bumpers(); if (stage_on) stage_fixed(); }   // all pads ride on the cradle
    at_pitch() { fork(); if (stage_on) stage_out(); }
}
else if (part == "fork") fork();
else if (part == "cradle") cradle();
else if (part == "heel_base") heel_base();
else if (part == "bumpers") bumpers();
else if (part == "servos") servos();
else if (part == "foot_env") foot_env();
// collision groups for tools/ checks: "moving_fork" vs "pitch_rest"; "roll_moving" vs "roll_fixed"
else if (part == "moving_fork") at_pitch() fork();
else if (part == "pitch_rest") at_roll() { cradle(); to_P() { servo_body(); plug_zone(); } }
else if (part == "roll_moving") { at_roll() { cradle(); to_P() { servo_body(); plug_zone(); } } at_pitch() fork(); }
else if (part == "roll_fixed") { heel_base(); foot_env(); to_R() { servo_body(); plug_zone(); } }
// interference checks (empty result = clear): fork against everything below it; cradle + P against the foot
else if (part == "check_pitch") intersection() {
    at_pitch() fork();
    union() { at_roll() { cradle(); to_P() { servo_body(); plug_zone(); } } heel_base(); foot_env(); to_R() { servo_body(); plug_zone(); } }
}
else if (part == "check_roll") intersection() {
    at_roll() { cradle(); to_P() { servo_body(); plug_zone(); } }
    union() { heel_base(); foot_env(); to_R() { servo_body(); plug_zone(); } }
}

// ================================================================ dorsiflexion headroom beyond the stop (Craig 2026-12-10 1:46 and 2:04 AM PT)
// The fork's medial arm is relieved (plug_swept, dorsi_relief_deg) so it no longer meets P's 12 mm plug keep-out (an ESTIMATE) before 45 deg.
// dorsi_clear = last clear dorsiflexion per size from the CAD bisection (bom/ankle_dorsi_stage.py, docs/mechanical/ANKLE_JOINT.md section 13) with the
// crossbar at its 20 deg height: then the crossbar's front-bottom corner meets P's top face. (Measured with the 20 deg stop; the stop is now 30 deg, A3.)
// With the crossbar raised (dorsi_deg = the angle, p_corner follows) nothing touched up to 69.5 deg (end of the scan) at any size.
// To check a size at its limit:  openscad -D part=check_dorsi -D pitch=-DORSI_CLEAR -D dorsi_deg=DORSI_CLEAR -D p_corner_deg=20 ...  (empty = clear)
dorsi_clear = variant == "S" ? 33.0 : variant == "HD-S" ? 32.0 : variant == "M" ? 31.0 : variant == "HD-M" ? 30.5 : variant == "L" ? 29.5 : 29.5;
if (part == "check_dorsi") intersection() {   // the fork against everything below it
    at_pitch() fork();
    union() { at_roll() { cradle(); to_P() { servo_body(); plug_zone(); } } heel_base(); foot_env(); to_R() { servo_body(); plug_zone(); } }
}

// ================================================================ 2.5:1 ankle stage keep-out (Craig 2026-12-10 1:46 AM PT)
// Reserves the bounding box of docs/mechanical/ANKLE_STAGE.md section 4 (73 x 55 x 66.6 mm per servo: servo + 2.5:1 spur stage, cad/ankle_stage.scad)
// at HD-M, L and HD, for both servos, so the stage can drop in if the geared walking test confirms it. Default off: stock direct drive.
// The stage's output shaft is 35 mm from the servo shaft, so for the joint axis to stay where it is drawn (the sim's) the servo moves 35 mm to
// the gear's other side; the box is drawn in that position. Local frame as servo_body(): long side +X, horn +Z; the stage box is
// x -12..61, y +-27.5, z -31.6..35 about the servo shaft, the output gear at x = +35. This is a keep-out only: no stage parts, no
// redrawn fork, cradle or heel base. The drawn structure that sits inside it is what the stage would replace (part "stage_report").
stage_ok = true;   // all six sizes (Craig 2026-12-10 2:04 AM PT: basic motion at every size is a hard requirement)
st_x = 73; st_y = 55; st_z = 66.6; st_cd = 35;
module stage_box(flip) {   // joint (output) axis at the local origin, servo moved st_cd to the other side
    translate([flip ? -61 + st_cd : -12 - st_cd, -st_y / 2, -31.6]) cube([st_x, st_y, st_z]);
}
module stage_P() { at_roll() to_P() stage_box(stage_p_flip); }
module stage_R() { to_R() stage_box(stage_r_flip); }
module stage_keepout() { if (stage_ok) { color("red", 0.25) stage_P(); if (stage_mode != "pitch") color("orange", 0.25) stage_R(); } }
ground_z = 0;   // raise the ground plane for a clearance bisection (checks only)
module ground_slab() { translate([-300, -300, -100 + ground_z]) cube([700, 600, 100]); }
if (stage_mode == "keepout" || stage_mode == "pitch") { assembly_placeholder(); }
if (part == "stage_P_fork") intersection() { stage_P(); at_pitch() fork(); }
if (part == "stage_P_foot") intersection() { stage_P(); foot_env(); }
if (part == "stage_P_ground") intersection() { stage_P(); ground_slab(); }
if (part == "stage_P_cradle") intersection() { stage_P(); at_roll() cradle(); }
if (part == "stage_P_R") intersection() { stage_P(); to_R() { servo_body(); plug_zone(); } }
module assembly_placeholder() { if (part == "assembly") stage_keepout(); }
if (part == "stage_env") stage_keepout();
if (part == "stage_ground") intersection() { stage_keepout(); ground_slab(); }
if (part == "stage_foot") intersection() { stage_keepout(); foot_env(); }
if (part == "stage_PR") intersection() { stage_P(); stage_R(); }
if (part == "stage_P_heel") intersection() { stage_P(); heel_base(); }
if (part == "stage_R_cradle") intersection() { stage_R(); at_roll() cradle(); }

// ================================================================ stage interference checks (Craig 7:53 AM PT, D9; empty = clear)
// check_stage_roll: everything on the cradle side of the stage (plates, posts, pinion, gear disc) against the foot side (heel base, R and its
// plug keep-out, forefoot and toe sweep, ground) at the pose roll. check_stage_fork: the fork against the cradle-mounted stage parts at the pose
// pitch / roll (the output gear and shaft turn with the fork). check_stage_cradle: the stage against the cradle, P and P's plug keep-out (the
// inner plate butts on the crossbar's lateral end face, so a zero-volume touch there is expected). check_gear_P: the output gear disc against P.
if (part == "stage") { stage_fixed(); stage_out(); }
if (part == "stage_plates") stage_fixed();
if (part == "check_stage_roll") intersection() { at_roll() stage_fixed_env(); union() { heel_base(); foot_env(); to_R() { servo_body(); plug_zone(); } ground_slab(); } }
if (part == "check_stage_fork") intersection() { at_pitch() fork(); at_roll() stage_fixed(); }
if (part == "check_stage_cradle") intersection() { stage_fixed_env(); union() { cradle(); to_P() { servo_body(); plug_zone(); } } }
if (part == "check_gear_P") intersection() { at_pitch() stage_out(); at_roll() { to_P() { servo_body(); plug_zone(); } cradle(); } }
if (part == "sg_plates") {   // the two plates and the tie posts only (mass: 6061)
    xz_at(y_S0, sg_pt) difference() { sg_plate_outline(); translate([xPs, h_p]) circle(r = sg_adapt_d / 2 + 1); }
    xz_at(y_So, sg_pt) difference() { sg_plate_outline(); translate([xPs, h_p]) circle(d = brg_od); }
    for (q = sg_posts) translate([q[0], y_S0 + sg_pt - 0.01, q[1]]) rotate([-90, 0, 0]) cylinder(d = 6, h = y_So - y_S0 - sg_pt + 0.02);
}
// check_ground: everything that moves with the leg (cradle, P, the stage, the fork and the output shaft) against the ground plane z = 0 at the pose
if (part == "check_ground") intersection() {
    union() { at_roll() { cradle(); to_P() servo_body(); if (stage_on) stage_fixed_env(); } at_pitch() { fork(); if (stage_on) stage_out(); } }
    ground_slab();
}
