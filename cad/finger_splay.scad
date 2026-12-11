// Unit-1 full articulation item 2: finger splay at the MCP, key-pinch stop and fingertip touch sensor
// (JAD-83, docs/articulation/HANDS_WRISTS.md). Units: mm. CONCEPT envelopes, drawn at hand scale
// hs = 1 like cad/palm.scad and cad/finger_joint.scad (the hand CAD is drawn once and scaled per size).
//
// Frame: finger along +Y, palm plane XY, +Z dorsal (as cad/palm.scad). One finger module:
//   palm socket (fixed, replaces the palm's MCP clevis for that finger)
//   -> vertical splay pin (13 RW tube, the stock pivot pin) at the splay axis, 7 mm behind the MCP flexion axis
//   -> splay yoke: tendon drum around the splay pin, two cheeks that carry the MCP flexion pin (axis X)
//   -> proximal phalanx (cad/finger_joint.scad, unchanged).
// Splay is driven by one STS3032 per finger in the torso pack through a closed tendon loop on the drum.
// Hard stops: 0 deg (finger on the middle-finger line; the key pinch reacts here on the index) and
// splay_max away from the middle finger. The middle finger is drawn with side = 0: +-middle_max.
// The flexion tendons cross the splay axis in a slot at x = 0 (stacked in z), so splay hardly changes their length;
// the splay pin is therefore two stubs (bottom and top) with the tendon gap between them, and the drum sits on the bottom stub.
// Fingertip: distal pad pocket for a sealed MEMS barometer touch sensor potted in the fingertip silicone
// (TakkTile principle, Tenzer, Jentoft & Howe 2014); sensor part, flex tail and potting are for the fabricator.
//
// part = "assembly" | "socket" | "yoke" | "tip" | "hand_fan" | "printed"
// NOT VERIFIED: strength, the tendon routing past the pin, the sensor part and its response.

part      = "assembly";
splay     = 20;        // deg, pose shown (0 .. splay_max), away from the middle finger
side      = 1;         // +1 radial (index), -1 ulnar (ring, little), 0 = middle finger
hs        = 1.0;       // hand scale (1 = as cad/palm.scad)

splay_max   = 20;      // deg (Jade's call; MSD Manual MCP abduction 25)
middle_max  = 10;      // deg each way for the middle finger (Jade's call)
finger_w    = 12.0;    // cad/finger_joint.scad
finger_gap  = 1.0;     // cad/palm.scad
palm_d      = 10.0;    // cad/palm.scad
pin_od      = 2.41;    // 13 RW tube, cad/finger_joint.scad
pin_run     = 0.15;
clear       = 0.5;     // part clearance, cad/finger_joint.scad
yoke_len    = 7.0;     // splay axis to MCP flexion axis (ESTIMATE)
drum_r      = 4.0;     // splay drum radius (Jade's call)
drum_h      = 3.0;
cheek_t     = 1.6;     // = clevis_arm of cad/finger_joint.scad
slot_w      = 1.4;     // flexion-tendon crossing slot at the splay axis (fits one 1.2 mm channel)
stop_r      = 5.2;     // stop faces at this radius from the splay axis
sens_xy     = [3.0, 3.0];   // touch sensor package envelope (ESTIMATE, MEMS barometer class)
sens_h      = 1.2;
sens_cover  = 1.0;     // silicone over the sensor port, under the skin layer
tip_len     = 12.0;    // distal phalanx length, cad/finger_joint.scad
tip_d       = 8.0;

$fn = 48;
smax = side == 0 ? middle_max : splay_max;

drum_z  = 0.6;        // drum bottom
slot_z  = [3.9, 8.1]; // tendon crossing band (between the pin stubs)
module splay_pin() { color("silver") { translate([0, 0, -1]) cylinder(d = pin_od, h = slot_z[0] - 0.3 + 1); translate([0, 0, slot_z[1] + 0.3]) cylinder(d = pin_od, h = palm_d - slot_z[1] + 0.7); } }

// fixed palm socket: a block with the swing pocket, the pin bore and the two stop faces
module socket() {
    sl = 14.0;
    difference() {
        translate([-finger_w / 2, -sl + 2, 0]) cube([finger_w, sl, palm_d]);
        // swing pocket for the drum
        translate([0, 0, drum_z - clear]) cylinder(r = drum_r + clear, h = drum_h + 2 * clear);
        // pocket for the yoke tongue: a wedge that spans the stop range
        lo = side >= 0 ? (side == 0 ? -smax : 0) : -smax;
        hi = side >= 0 ? smax : 0;
        translate([0, 0, -1]) rotate([0, 0, 90 + lo - 2]) rotate_extrude(angle = hi - lo + 4) translate([0, 0]) square([stop_r + 6, palm_d + 2]);
        translate([0, 0, -1]) cylinder(d = pin_od + 0.05, h = palm_d + 2);
        // tendon crossing slot (lines stack in z at x = 0), runs back to the wrist face
        translate([-slot_w / 2, -sl, slot_z[0]]) cube([slot_w, sl + 3, slot_z[1] - slot_z[0]]);
        // splay tendon pair channels, tangent to the drum
        for (sx = [-1, 1]) translate([sx * drum_r, -sl, drum_z + drum_h / 2]) rotate([-90, 0, 0]) cylinder(d = 1.2, h = sl);
    }
}

// splay yoke: drum + tongue + two cheeks with the MCP flexion bore
module yoke() {
    difference() {
        union() {
            translate([0, 0, drum_z]) cylinder(r = drum_r, h = drum_h);
            translate([-stop_r + 0.8, 0, 1]) cube([2 * (stop_r - 0.8), 3.5, palm_d - 2]);            // tongue: its flanks hit the stop faces
            for (sx = [-1, 1]) translate([sx * (finger_w / 2 - cheek_t / 2) - cheek_t / 2, 0, 0]) cube([cheek_t, yoke_len + 3, palm_d]);
        }
        translate([0, 0, -1]) cylinder(d = pin_od + pin_run, h = palm_d + 2);   // both stub bores
        translate([-finger_w, yoke_len, palm_d / 2]) rotate([0, 90, 0]) cylinder(d = pin_od + pin_run, h = 2 * finger_w);
        translate([-slot_w / 2, -drum_r - 1, slot_z[0]]) cube([slot_w, yoke_len + drum_r + 5, slot_z[1] - slot_z[0]]);
        translate([-drum_r - 1, -0.6, drum_z + drum_h / 2 - 0.6]) cube([2 * drum_r + 2, 1.2, 1.2]);              // line anchor groove (crimp)
    }
}

// distal phalanx pad with the touch-sensor pocket (open on the palmar side; flex tail into the wire tunnel)
module tip() {
    difference() {
        hull() {
            translate([-finger_w / 2 + 1, 0, 0]) cube([finger_w - 2, tip_len - tip_d / 2, tip_d]);
            translate([0, tip_len - tip_d / 2, tip_d / 2]) scale([(finger_w - 2) / tip_d, 1, 1]) sphere(d = tip_d);
        }
        translate([-sens_xy[0] / 2, tip_len * 0.55 - sens_xy[1] / 2, -0.01]) cube([sens_xy[0], sens_xy[1], sens_h + 0.2]);
        translate([0, tip_len * 0.55, sens_h]) rotate([90, 0, 0]) cylinder(d = 1.5, h = tip_len);   // flex tail to the wire tunnel
    }
    // the potted silicone pad over the port (envelope only)
    %translate([-sens_xy[0] / 2 - 1, tip_len * 0.55 - sens_xy[1] / 2 - 1, -sens_cover]) cube([sens_xy[0] + 2, sens_xy[1] + 2, sens_cover]);
}

module finger_assembly(a) {
    color("lightsteelblue") socket();
    splay_pin();
    rotate([0, 0, a]) {
        color("orange") yoke();
        color("gainsboro", 0.6) translate([-finger_w / 2 + cheek_t + clear, yoke_len - 2, 0]) cube([finger_w - 2 * (cheek_t + clear), 24, palm_d]);   // proximal phalanx stand-in
    }
}

// four fingers at the palm pitch, fanned: index +, middle 0, ring and little -
module hand_fan(a) {
    p = finger_w + finger_gap;
    sides = [1, 0, -1, -1];
    for (k = [0:3]) translate([p * k, 0, 0]) rotate([0, 0, sides[k] * (k == 3 ? a : (k == 2 ? a / 2 : a))])
        color(k == 1 ? "khaki" : "gainsboro") translate([-finger_w / 2, 0, 0]) cube([finger_w, 51, palm_d]);
    echo(str("SPLAY fan: index +", a, ", ring -", a / 2, ", little -", a, "; tip spread index-middle ",
        round(51 * sin(a) * 10) / 10, " mm"));
}

echo(str("SPLAY hs ", hs, ": drum r ", drum_r * hs, ", yoke ", yoke_len * hs, ", stop r ", stop_r * hs, ", range ",
         side == 0 ? str("+-", middle_max) : str("0..", splay_max), " deg, sensor pocket ", sens_xy[0], " x ", sens_xy[1], " x ", sens_h));

scale(hs) {
    if (part == "assembly") finger_assembly(side == 0 ? max(-middle_max, min(middle_max, splay)) : side * max(0, min(splay_max, splay)));
    else if (part == "socket") socket();
    else if (part == "yoke") yoke();
    else if (part == "tip") tip();
    else if (part == "hand_fan") hand_fan(max(0, min(splay_max, splay)));
    else if (part == "printed") { socket(); translate([20, 0, 0]) yoke(); translate([40, 0, 0]) tip(); }
}
