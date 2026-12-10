// Unit-1: tendon take-up spring carrier (docs/sim/SIM_RESULTS.md section 5; Craig-approved t331u). Units: mm.
// One per closed tendon loop (40: 15 per hand, 5 per foot), in series with the loop at the spool end, in the
// torso pack (hands) or on the shin (toes). A slider on a compression-free tension spring travels in a slotted
// housing: the line ties to the slider's cross-hole, the spring's far end hooks the housing end post.
// The spring pulls the slider toward the spool end, so the loop stays taut as the loop length changes.
// Stroke 16 mm covers the largest own-loop error peak to peak (14.06 mm, finger PIP). Spring: assumed rate
// 0.10 N/mm, preload 2 N at mid-stroke, part TBD. Prints flat in SLA resin like the other frame parts.
//
// part: "housing", "slider", "assembly" (render check)
part    = "assembly";
$fn = 40;

stroke      = 16.0;
spring_od   = 2.4;             // extension spring OD (assumed)
spring_len  = 24.0;            // free body length (assumed)
bore        = spring_od + 0.6; // housing bore
wall        = 1.6;
slider_len  = 8.0;
slider_dia  = bore - 0.4;
line_hole   = 1.4;             // line 0.8 mm + knot clearance
slot_w      = 1.2;
body_w      = bore + 2*wall;   // 5.4 mm
body_l      = stroke + slider_len + 2*wall + 4;   // 29.6 mm
body_h      = body_w;

assert(spring_len >= stroke + 4, "spring shorter than stroke plus coil allowance");
echo(str("TAKEUP housing ", body_l, " x ", body_w, " x ", body_h, " stroke ", stroke));

module housing() {
    difference() {
        translate([0, -body_w/2, 0]) cube([body_l, body_w, body_h]);
        // bore along X
        translate([-1, 0, body_h/2]) rotate([0, 90, 0]) cylinder(d=bore, h=body_l - wall + 1);
        // slot on top for the line cross-pin, over the stroke
        translate([wall + 2, -slot_w/2, body_h/2]) cube([stroke + slider_len, slot_w, body_h]);
        // line exit at the open end
        translate([-1, 0, body_h/2]) rotate([0, 90, 0]) cylinder(d=line_hole, h=wall + 2);
        // hook post hole for the spring far end
        translate([body_l - wall - 1.5, 0, -1]) cylinder(d=1.2, h=body_h + 2);
    }
}

module slider() {
    difference() {
        translate([0, 0, 0]) rotate([0, 90, 0]) cylinder(d=slider_dia, h=slider_len);
        // line cross-hole
        translate([slider_len/2, 0, 0]) rotate([90, 0, 0]) cylinder(d=line_hole, h=slider_dia + 2, center=true);
        // spring hook hole
        translate([slider_len - 1.5, 0, 0]) rotate([90, 0, 0]) cylinder(d=1.0, h=slider_dia + 2, center=true);
    }
}

if (part == "assembly") { housing(); translate([wall + 2 + 1, 0, body_h/2]) slider(); }
else if (part == "housing") housing();
else if (part == "slider") slider();
