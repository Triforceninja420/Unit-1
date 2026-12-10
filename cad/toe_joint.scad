// Unit-1 Bipedal Endoskeleton: Toe Joint Segment (MTP)
// Units: mm. Active scale (450-600 mm frame, 110 mm leg links).
//
// Drive: tendon (docs/SCALE.md toe-drive decision, option B). One STS3032 per toe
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
lesser_toe_d    = 7.0;
lesser_toe_len  = 10.0;
edge_radius     = 1.0;   // long-edge radius (inner faces toward neighbouring toes)

pivot_pin_dia   = 2.0;   // Ø2 steel pin through forefoot clevis arms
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
    difference() {
        toe_body(w, d, len, edge_radius);
        // pivot bore
        translate([-1, 0, h]) rotate([0, 90, 0]) cylinder(r=pivot_pin_dia/2, h=w + 2);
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
echo(str("forefoot_w=", forefoot_w,
         " big_toe_flex_moment_arm=", big_toe_d*tendon_row,
         " lesser_toe_flex_moment_arm=", lesser_toe_d*tendon_row));

// Print layout: one big toe and four lesser toes, side by side, flat.
toe_segment(big_toe_w, big_toe_d, big_toe_len, big_toe_mtp_ext, big_toe_mtp_flex);
for (i = [0 : 3])
    translate([big_toe_w + 4 + i*(lesser_toe_w + 4), 0, 0])
        toe_segment(lesser_toe_w, lesser_toe_d, lesser_toe_len, lesser_toe_mtp_ext, lesser_toe_mtp_flex);
