// Unit-1: knee passive spring assist (docs/SIM_RESULTS.md section 1; Craig-approved t331u). Units: mm.
// An extension spring in series with a cord wraps a drum concentric with the knee pin. The drum is fixed to
// the tibia tongue (tibia not drawn yet, attachment screws TBD); the cord runs up the front of the femur to the
// spring, which sits in a printed anchor on the femur's front face. Constant moment arm = drum radius, so the
// assist torque is r x (F0 + k r theta): no over-center. Spring part TBD (rate assumed 0.2 N/mm).
// 2026-12-09 10:17 PM PT (Craig-approved knee change, docs/GAIT_GAP_PROPOSAL.md section 9.4): the knee is now the
// XH540-W150-T, so the assist is re-sized to 25 % of its 20 %-of-stall continuous rating, 0.25 x 0.2 x 7.1 =
// 0.355 N.m (3.62 kg.cm; was 3.06 kg.cm for the MX-64AT). The drum radius (0.4 x bone depth) is unchanged, so no
// printed part changes shape; the spring requirement does (cord tension at stance 40.3 / 35.1 / 31.0 / 24.8 N,
// straight-knee preload 39.4 / 34.2 / 30.3 / 24.0 N, travel at least 20.7 / 23.8 / 27.0 / 33.7 mm for S / M / L / HD).
//
// 2026-12-09 10:26 PM PT (Craig's design decisions, docs/GAIT_GAP_PROPOSAL.md section 9.6): deep two-leg knee bends stay
// at 90 deg on every size, so a SECOND, stiffer spring stage engages only past engage_deg (60 deg; 56 deg at L, 52 deg at HD) through
// a lost-motion dog on a second, free-turning drum on the same pin. It adds no torque below engage_deg, so it does not
// load the swing (toe-off flexion about 47.6 deg) and does not touch the stance assist above. S needs no second stage
// (90 deg margin 1.70x without it). The spring itself is TBD, for the fabricator to source to the section 9.6 spec;
// no second anchor is drawn (its rate and envelope are in the doc, not in a part). All second-stage numbers are estimates.
//
// openscad -D 'variant="M"' -D 'part="drum"' -o drum_M.stl knee_assist.scad
// part: "drum", "anchor", "assembly" (render check), "drum2", "assembly2" (drum with dog dowel + second drum)
variant = "S";
part    = "assembly";
$fn = 64;

// [name, s, bar depth factor]  (same table as unit1_master.scad: bone_depth = 22 s (1 + (wall_k - 1)/2))
VARIANTS = [["S", 1.00, 1.0], ["M", 1.15, 1.0], ["L", 1.30, 1.0], ["HD", 1.30, 1.25]];
V = VARIANTS[search([variant], VARIANTS)[0]];
s = V[1];
bone_depth = 22.0 * s * V[2];
drum_r     = 0.4 * bone_depth;     // 8.8 mm at S
drum_t     = 6.0;                  // axial thickness
pin_od     = (variant == "HD") ? 9.525 : 7.9375;
bore       = pin_od + 0.15;        // running fit on the pin (+0.15 mm, docs/SCALE.md)
groove_w   = 2.0;                  // cord groove width (cord 1 mm, assumed)
groove_d   = 1.0;
cord_hole  = 1.4;
screw_dia  = 2.2;                  // two M2 screws into the tibia tongue (TBD), 2 x on a 0.75 r circle

assist_nm   = 0.355;               // stance assist torque, 25 % of 0.2 x 7.1 N.m (XH540-W150-T stall)
spring_rate = 0.2;                 // N/mm, assumed (spring part TBD)
spring_od  = 6.0;                  // extension spring OD (assumed)
spring_len = 30.0;                 // body length at preload (assumed)
anchor_w   = 14.0;
anchor_l   = spring_len + 14;
anchor_h   = 11.0;

// ---- second assist stage (deep-bend spring; docs/GAIT_GAP_PROPOSAL.md section 9.6) ----
engage_deg = (variant == "HD") ? 52.0 : (variant == "L") ? 56.0 : 60.0;  // flexion at which the dog picks up drum 2 (L and HD earlier: their 60 deg margins are 1.48x and 1.36x)
dog_d      = 3.0;                  // steel dowel, pressed into the main drum, projecting dog_h from its +z face
dog_h      = 3.0;
dog_r      = 0.75 * drum_r;        // dowel radius from the pin axis, at 180 deg (screws sit at 90 and 270 deg)
dog_seat   = 1.4;                  // dowel hole depth in the main drum (blind, clear of the cord groove)
lug_w      = 4.0;                  // drum 2 lug width (tangential)
lug_h      = 3.0;                  // lug height from drum 2's facing side
drum_gap   = 3.0;                  // axial gap between the two drums (dowel and lug overlap by dog_h + lug_h - gap)
drum2_t    = 6.0;
stack      = drum_t + drum_gap + drum2_t;

assert(drum_r - groove_d - bore/2 >= 1.5, "drum web under 1.5 mm");
assert(drum_r*2 <= bone_depth, "drum wider than the bar");
assert(variant == "S" || dog_r - dog_d/2 - bore/2 >= 1.2, "dowel web under 1.2 mm");   // S has no second stage (dowel shown for completeness only)
assert(dog_h + lug_h - drum_gap >= 1.5, "dowel and lug overlap under 1.5 mm");
echo(str("KNEE_ASSIST ", variant, " drum_r=", drum_r, " bore=", bore, " anchor=", anchor_w, "x", anchor_l, "x", anchor_h));

module drum() {
    difference() {
        cylinder(r=drum_r, h=drum_t);
        translate([0, 0, -1]) cylinder(d=bore, h=drum_t + 2);
        // cord groove around the rim
        translate([0, 0, drum_t/2 - groove_w/2]) difference() {
            cylinder(r=drum_r + 1, h=groove_w);
            translate([0, 0, -1]) cylinder(r=drum_r - groove_d, h=groove_w + 2);
        }
        // cord anchor hole through the rim into the groove
        translate([drum_r - 3, 0, drum_t/2]) rotate([0, 90, 0]) cylinder(d=cord_hole, h=6, center=true);
        for (a = [90, 270])
            rotate([0, 0, a]) translate([0.75*drum_r, 0, -1]) cylinder(d=screw_dia, h=drum_t + 2);
    }
}

module anchor() {
    difference() {
        translate([-anchor_w/2, 0, 0]) cube([anchor_w, anchor_l, anchor_h]);
        // spring channel (open at the cord end), hook pocket at the far end
        translate([0, -1, anchor_h/2 + 1]) rotate([-90, 0, 0]) cylinder(d=spring_od + 0.6, h=spring_len + 2);
        translate([0, spring_len - 4, anchor_h/2 + 1]) cube([2.5, 8, anchor_h], center=false);
        translate([-1.25, spring_len + 2, -1]) cube([2.5, 4, anchor_h + 2]);
        // two M2 screw holes into the femur front face
        for (x = [-4, 4]) translate([x, anchor_l - 5, -1]) cylinder(d=screw_dia, h=anchor_h + 2);
    }
}

// Main drum with the dowel seat (blind hole in the +z face at 180 deg). The default "drum" part is unchanged.
module drum_dog() {
    difference() {
        drum();
        rotate([0, 0, 180]) translate([dog_r, 0, drum_t - dog_seat]) cylinder(d=dog_d, h=dog_seat + 1);
    }
}

// Second drum: free on the pin, cord groove as the main drum, one lug on its +z face (the face that faces the main drum once flipped, see assembly2). The lug sits engage_deg of
// flexion ahead of the dowel (plus the dowel and lug half widths), so the dowel picks it up at engage_deg. Rest stop
// (a femur-side pin against drum 2's rim) and the cord/spring to the second anchor are TBD.
module drum2() {
    ang = 180 + engage_deg + (dog_d/2 + lug_w/2) / dog_r * 180 / PI;
    union() {
        difference() {
            cylinder(r=drum_r, h=drum2_t);
            translate([0, 0, -1]) cylinder(d=bore, h=drum2_t + 2);
            translate([0, 0, drum2_t/2 - groove_w/2]) difference() {
                cylinder(r=drum_r + 1, h=groove_w);
                translate([0, 0, -1]) cylinder(r=drum_r - groove_d, h=groove_w + 2);
            }
            translate([drum_r - 3, 0, drum2_t/2]) rotate([0, 90, 0]) cylinder(d=cord_hole, h=6, center=true);
        }
        rotate([0, 0, ang]) translate([dog_r - lug_w/2, -lug_w/2, drum2_t - 0.01]) cube([lug_w, lug_w, lug_h + 0.01]);
    }
}

if (part == "assembly2") {
    // axial order along +z: main drum (dowel on its +z face), gap, drum 2 flipped so its lug faces the main drum
    drum_dog();
    color("silver") rotate([0, 0, 180]) translate([dog_r, 0, drum_t - dog_seat]) cylinder(d=dog_d, h=dog_seat + dog_h);
    translate([0, 0, drum_t + drum_gap + drum2_t]) mirror([0, 0, 1]) drum2();
}
else if (part == "drum2") drum2();
else if (part == "assembly") {
    rotate([0, 90, 0]) drum();
    translate([drum_t + 2, 0, 0]) anchor();
}
else if (part == "drum") drum();
else if (part == "anchor") anchor();
