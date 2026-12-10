// Unit-1 Bipedal Endoskeleton: Toe Joint Segment (MTP)
// Units: mm. Active scale (450-600 mm frame, 110 mm leg links).
//
// Drive: tendon (docs/overview/SCALE.md toe-drive decision, option B). One STS3032 per toe
// sits on the shin; a closed tendon loop (plantar flexor + dorsal extensor line
// on one spool) crosses the ankle and anchors in this segment. No servo or
// servo cable sits in the foot.
//
// One actuated joint per toe (MTP). The interphalangeal joints are fixed in V1,
// so each toe is one rigid segment. The segment's round knuckle sits between
// clevis arms on the forefoot plate (forefoot not drawn here).
//
// Conventions copied from femur_knee.scad: radiused edges, central wire tunnel
// on the neutral bending axis, part laid flat for printing (length along Y,
// width along X, depth along Z, pivot along X).

$fn = 48;

// --- Joint range of motion (deg).
// Great toe MTP: extension (dorsiflexion) 70, flexion (plantarflexion) 45.
// AAOS normative values, as tabulated in Hendriks et al., Plast Reconstr Surg
// Glob Open 2020, Supplemental Digital Content 1 (AAOS, Joint Motion:
// Method of Measuring and Recording, 1965).
big_toe_mtp_ext    = 70;
big_toe_mtp_flex   = 45;
// Lesser toes (2-5) MTP: normal passive extension 40, flexion 40.
// Sources (both fetched 2026-12-09):
//  - OrthopaedicsOne, "Lesser toe joints passive range of motion" (updated
//    2024-06-27): MTP 40 ext / 40 flex.
//  - Reider, The Orthopaedic Physical Examination, ch. 7 (Lower Leg, Foot, and
//    Ankle), lesser toes: normal passive MTP extension about 40, flexion about 40.
// These replace the earlier 40/40 placeholders; the numbers did not change.
lesser_toe_mtp_ext  = 40;
lesser_toe_mtp_flex = 40;
// Lesser toe PIP / DIP (same sources). NOT modeled: the interphalangeal joints
// are fixed in V1, so each toe is one rigid segment. Listed so a later
// articulated version has the numbers. PIP ext 0 / flex 35; DIP ext 30 / flex 60.
lesser_toe_pip_ext  = 0;   lesser_toe_pip_flex = 35;   // not used in V1
lesser_toe_dip_ext  = 30;  lesser_toe_dip_flex = 60;   // not used in V1
// Reider notes these motions vary considerably between individuals.

part_clearance  = 0.5;   // Formlabs minimum clearance between parts (mm)

// --- Section. Build values, sized for the channels and walls, not anthropometry.
big_toe_w       = 10.0;
big_toe_d       = 9.0;
big_toe_len     = 14.0;  // pivot to tip
lesser_toe_w    = 6.0;
lesser_toe_d    = 9.0;   // was 7.0; 9.0 keeps all toe axes collinear and clears the 2.4 mm pin bore
lesser_toe_len  = 10.0;
edge_radius     = 1.0;   // long-edge radius (inner faces toward neighboring toes)

// --- Hollow pivot pin (stock tube, one size for all toe and finger joints) ---
// 304 stainless hypodermic tube, gauge 13 regular wall: OD 2.41 mm, ID 1.80 mm,
// wall 0.305 mm. Size chart: New England Small Tube, metric hypodermic tubing
// sizes (nesmalltube.com/wp-content/uploads/2025/06/Metric_Chart_Web.pdf); same
// size on the Component Supply and Connecticut Hypodermics charts. Cut to length.
// The pin is fixed in the clevis arms (pin_fit_fix) and the other segment turns
// on it (pin_fit_run). A diametral cross-hole at mid-length lines up with the
// neutral-axis wire tunnel, so sensor wires pass straight through the pivot.
// Wires: Alpha Wire 2840/7, 32 AWG 7/40 PTFE, OD 0.559 mm (0.022 in). Conductor
// count per joint is TBD; sized for 4 (bundle 0.559 x (1 + sqrt 2) = 1.35 mm).
// Fit values below are assumptions to tune on a test print.
pin_od          = 2.41;
pin_id          = 1.80;
pin_xhole_dia   = 1.4;   // diametral cross-hole, axis along the wire tunnel
pin_fit_run     = 0.15;  // assumed running clearance on the bore diameter
pin_fit_fix     = 0.05;  // assumed fixed (glued) fit on the bore diameter
pivot_pin_dia   = pin_od;
pin_bore_run    = pin_od + pin_fit_run;
pin_bore_fix    = pin_od + pin_fit_fix;
forefoot_arm    = 1.5;   // forefoot clevis arm between toes (forefoot part, for the width budget)

tendon_dia      = 1.2;   // flexor / extensor channel
tendon_row      = 0.30;  // channel offset from the pivot axis as a fraction of depth
anchor_dia      = 1.0;   // knot / crimp seat from the outer face
anchor_frac     = 0.6;   // anchor position along the segment
wire_tunnel_dia = 1.5;   // neutral-axis conduit (toe-pad sensor wiring)

// Radiused toe body: round knuckle about the pivot (y=0) and round tip in the
// flex plane, rounded corners in plan, rounded long edges in section.
module toe_body(w, d, len, r) {
    h = d / 2;
    intersection() {
        // side profile: knuckle and tip rounds
        hull() {
            translate([0, 0, h]) rotate([0, 90, 0]) cylinder(r=h, h=w);
            translate([0, len - h, h]) rotate([0, 90, 0]) cylinder(r=h, h=w);
        }
        // section: rounded long edges
        hull() {
            for (x = [r, w - r]) for (z = [r, d - r])
                translate([x, -h - 1, z]) rotate([-90, 0, 0]) cylinder(r=r, h=len + h + 2);
        }
    }
}

module toe_segment(w, d, len, rom_ext, rom_flex) {
    h = d / 2;
    rows = [d*(0.5 - tendon_row), d*(0.5 + tendon_row)];   // plantar, dorsal
    ya = len * anchor_frac;
    // With a fully round knuckle and the forefoot web behind y = -(h + clearance),
    // the segment clears the web for any rotation below 90 deg.
    assert(max(rom_ext, rom_flex) < 90, "toe ROM must stay below 90 deg for this knuckle form");
    // pin bore must clear the tendon channels by part_clearance, and the wire bundle must fit
    assert(d*tendon_row - tendon_dia/2 - pin_bore_run/2 >= part_clearance, "pin bore too close to tendon channel");
    assert(wire_tunnel_dia >= 1.35 && pin_id >= 1.35 && pin_xhole_dia >= 1.35, "wire bundle (4 x 0.559 mm) does not fit");
    difference() {
        toe_body(w, d, len, edge_radius);
        // pivot bore (toe turns on the fixed pin)
        translate([-1, 0, h]) rotate([0, 90, 0]) cylinder(r=pin_bore_run/2, h=w + 2);
        // neutral-axis wire tunnel, full length (as femur_knee.scad)
        translate([w/2, -h - 1, h]) rotate([-90, 0, 0]) cylinder(r=wire_tunnel_dia/2, h=len + h + 2);
        // plantar (flexor) and dorsal (extensor) channels: knuckle face to anchor
        for (z = rows)
            translate([w/2, -h - 1, z]) rotate([-90, 0, 0]) cylinder(r=tendon_dia/2, h=h + 1 + ya);
        // anchor seats from the plantar and dorsal faces into each channel
        translate([w/2, ya, -1]) cylinder(r=anchor_dia/2, h=rows[0] + 1);
        translate([w/2, ya, rows[1]]) cylinder(r=anchor_dia/2, h=d - rows[1] + 1);
    }
}

// Forefoot width budget, five toes, shared forefoot arms between toes:
// toes + 6 arms + 10 clearances.
forefoot_w = big_toe_w + 4*lesser_toe_w + 6*forefoot_arm + 10*part_clearance;
echo(str("pin_od=", pin_od, " pin_id=", pin_id, " wall=", (pin_od-pin_id)/2, " forefoot_w=", forefoot_w,
         " big_toe_flex_moment_arm=", big_toe_d*tendon_row,
         " lesser_toe_flex_moment_arm=", lesser_toe_d*tendon_row));

// Print layout: one big toe and four lesser toes, side by side, flat.
toe_segment(big_toe_w, big_toe_d, big_toe_len, big_toe_mtp_ext, big_toe_mtp_flex);
for (i = [0 : 3])
    translate([big_toe_w + 4 + i*(lesser_toe_w + 4), 0, 0])
        toe_segment(lesser_toe_w, lesser_toe_d, lesser_toe_len, lesser_toe_mtp_ext, lesser_toe_mtp_flex);
