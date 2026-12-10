// Unit-1: optional carbon-fibre spar inserts for the HD-family femur bar (JAD-65, checklist item 46). Units: mm.
// "Spar" = the femur bar of cad/ak45_knee_lib.scad (two side walls of 3.4 s wall_k, a 41.2 x 18 mm bay open at the back face, a
// 22 s x (1 + (wall_k - 1) / 2) deep bar). The option (README.md, docs/parts/BOM.md: "HD carbon-fiber spar inserts", pultruded flat bar
// 10 x 1 mm) is four strips per femur, standing in closed slots in the two side walls: one near the back face, one near the front
// face, in each wall. Slots open at the hip end (the insertion end, filled with epoxy after the strips go in); they stop 8 mm short
// of the neck's corner rounding. The shared library is included unchanged. Only wall_k = 1.5 sizes (HD, HD-S, HD-M) have the wall
// thickness for the slots (wall >= 5 mm); the BOM option stays HD only. Numbers: bom/cf_spar.py, docs/mechanical/CF_SPAR_INSERTS.md.
//
// openscad --hardwarnings -D 'variant="HD"' -D 'part="femur"' -o femur_cf_HD.stl cad/cf_spar.scad
// part: "femur" (the AK45 femur with the slots), "strips" (the four strips), "assembly" (both), "section" (cut at y = mid slot).
variant = "HD";
part    = "assembly";
$fn = 48;
include <ak45_knee_lib.scad>

cf_w      = 10.0;      // strip width (pultruded flat bar 10 x 1 x 1000 mm, BOM)
cf_t      = 1.0;       // strip thickness
cf_clr    = 0.2;       // slot clearance on each of width and thickness (epoxy line)
cf_edge   = 1.5;       // resin left between a slot and the nearer bar face (z)
cf_end0   = 1.5;       // strip set back from the hip end face
cf_stop   = 8.0;       // slot ends this far before the neck's corner rounding start (y = -yt)
cf_slot_t = cf_t + cf_clr;
cf_slot_w = cf_w + cf_clr;
cf_x      = [ak_xb0 + ak_wall / 2, ak_xmed - ak_wall / 2];            // slot centre in each side wall
cf_z0     = [-ak_h + cf_edge, ak_h - cf_edge - cf_slot_w];            // slot z start: back and front
cf_y_end  = -(ak_yt + cf_stop);                                       // closed (neck) end of the slots, y
cf_len    = (cf_y_end + ak_pin_y) - cf_end0 - 1.0;                    // strip length: 1 mm short of the closed end
cf_wall_left = (ak_wall - cf_slot_t) / 2;                             // resin each side of the slot in the wall

assert(ak_k >= 1.5, "carbon-fibre slots only drawn for the wall_k 1.5 sizes (HD, HD-S, HD-M)");
assert(cf_wall_left >= 2.0, "less than 2 mm of resin beside a slot");
assert(cf_len > 40, "strip shorter than 40 mm");
assert(cf_z0[0] + cf_slot_w < cf_z0[1] - 2.0, "slots closer than 2 mm");

echo(str("CF_SPAR ", variant, " wall=", ak_wall, " bw=", ak_bw, " bd=", ak_bd, " pin_y=", ak_pin_y, " yt=", ak_yt, " len=", cf_len,
         " xslot=", cf_x, " z0=", cf_z0, " resin_beside=", cf_wall_left));

module cf_slots() {
    for (x = cf_x) for (z0 = cf_z0)
        translate([x - cf_slot_t / 2, -ak_pin_y - 1, z0]) cube([cf_slot_t, cf_y_end + ak_pin_y + 1, cf_slot_w]);
}
module cf_strips() {
    for (x = cf_x) for (z0 = cf_z0)
        translate([x - cf_t / 2, -ak_pin_y + cf_end0, z0 + cf_clr / 2]) cube([cf_t, cf_len, cf_w]);
}
module cf_femur() { difference() { ak_femur(); cf_slots(); } }

if (part == "femur") cf_femur();
else if (part == "strips") cf_strips();
else if (part == "assembly") { color("lightgray") cf_femur(); color("black") cf_strips(); }
else if (part == "section") intersection() { union() { color("lightgray") cf_femur(); color("black") cf_strips(); }
    translate([-100, -ak_pin_y + ak_bay_y0 + 20, -100]) cube([300, 200, 200]); }
