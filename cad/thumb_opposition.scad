// Unit-1 thumb opposition axis (second thumb servo per hand, Craig-decided 2026-12-09).
// Units: mm. Assembly view: palm (cad/palm.scad) + thumb segments (cad/finger_joint.scad) + the
// opposition turret described here. Servos stay in the torso pack; the turret is tendon-driven by
// one more STS3032 per hand (docs/mechanical/HANDS.md, docs/electrical/pinout.md IDs 72 left / 73 right).
//
// Axis: Z (normal to the palm plane), through the thumb CMC axis of the palm
// (x = thumb_x0 + thumb_w/2 = -8, y = y_cmc = -10). Rotation about Z swings the thumb across the
// palm in a plane parallel to the palm. The thumb is carried on a riser that lifts it by
// opp_lift above the palm, so the thumb passes over the palm and the straight fingers.
// opp_angle: 0 = thumb beside the palm (as drawn today), positive = toward the fingers.
// opp_max = 70 deg is the AAOS thumb CMC abduction value (cad/finger_joint.scad thumb_cmc_abd).
//
// NOT VERIFIED: collision-free range, tendon routing through the turret, pulley radius, strength.
use <palm.scad>
use <finger_joint.scad>

opp_angle   = 0;        // deg, pose shown
opp_max     = 70;       // deg [doc] AAOS abduction, cad/finger_joint.scad
opp_lift    = 12.0;     // mm, palm top (z = 10) to thumb bottom: palm_d 10 + 2 mm gap [none] gap proposal
drum_r      = 6.0;      // mm, tendon drum radius on the turret [none] proposal, sized to the 14 mm thumb block
drum_h      = 4.0;      // mm [none]
turret_pin_len = 12.0 + 12.0 + 4.0;   // palm depth + lift + drum

px = -8;  py = -10;     // opposition axis (CMC of the palm)

module thumb_chain(dz) {
    translate([px - 7, py, dz]) phalanx(30, 12, 12, 11, 20, [-1.7, 1.7], 0, w=14);
    translate([px - 7, py + 30, dz]) phalanx(20, 11, 12, 10, 50, [1.7], -1.7, w=14);
    translate([px - 7, py + 50, dz]) phalanx(16, 10, 11, 10, 80, [], 1.7, tip=true, w=14);
}

module fingers() {
    for (k = [0:3]) translate([6 + 13*k - 6, 0, 0]) {
        phalanx(24, 10, 10, 9, 90, [-1.7, 1.7], 0);
        translate([0, 24, 0]) phalanx(15, 9, 10, 8, 100, [1.7], -1.7);
        translate([0, 39, 0]) phalanx(12, 8, 9, 8, 90, [], 1.7, tip=true);
    }
}

// Turret fixed to the palm: vertical 13 RW pin is the opposition axis; the moving drum turns on it.
module turret_fixed() {
    color("silver") translate([px, py, 0]) cylinder(d=2.41, h=turret_pin_len);
}
// Moving part: drum (tendon pulley) and the riser that carries the thumb.
module turret_moving(dz) {
    color("orange") translate([px, py, 10 + 0.5]) difference() {
        cylinder(r=drum_r, h=dz - 10 - 0.5);
        translate([0, 0, -1]) cylinder(d=2.41 + 0.15, h=dz);
    }
    color("orange") translate([px, py, dz - drum_h]) difference() {
        cylinder(r=drum_r, h=drum_h);
        translate([0, 0, -1]) cylinder(d=2.41 + 0.15, h=drum_h + 2);
    }
}

palm();
fingers();
turret_fixed();
translate([px, py, 0]) rotate([0, 0, -opp_angle]) translate([-px, -py, 0]) {
    turret_moving(opp_lift);
    thumb_chain(opp_lift);
}
