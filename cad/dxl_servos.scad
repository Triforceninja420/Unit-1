// Unit-1: ROBOTIS Dynamixel servo envelopes and pocket helpers (library, no top-level geometry).
// Units: mm. Used by hip_block.scad and shoulder_block.scad. femur_knee.scad repeats the
// MX-64 numbers (the CI check needs its parameters in that file); test/mechanical/test_cad_consistency.py
// keeps the copies equal.
//
// Sources (ROBOTIS e-Manual, fetched 2026-12-09):
//  XL430-W250-T  emanual.robotis.com/docs/en/dxl/x/xl430-w250/
//    28.5 x 46.5 x 34 mm (W x H x D), 57.2 g, stall torque 1.5 N.m at 12.0 V / 1.4 A (1.4 N.m at 11.1 V / 1.3 A),
//    input 6.5-12.0 V (recommended 11.1 V), TTL half duplex, 5 V logic, JST EHR-03 connector, standby 52 mA.
//  MX-64AT/AR (TTL / RS-485)  emanual.robotis.com/docs/en/dxl/mx/mx-64/
//    40.2 x 61.1 x 41 mm, 135 g (MX-64T/R 126 g), stall torque 6.0 N.m at 12 V / 4.1 A
//    (5.5 N.m at 11.1 V / 3.9 A; 7.3 N.m at 14.8 V / 5.2 A), input 10.0-14.8 V (recommended 12.0 V),
//    Molex 50-37-5033 (TTL) connector, standby 100 mA, aluminum front housing on the AT/AR.
// The e-Manual stall torque is a momentary maximum, not a continuous rating; ROBOTIS says real
// performance is closer to the performance graph than to the stall figure.
//
// Mounting holes. The ROBOTIS drawing PDFs (XL430_new.pdf, MX-64AT_AR.pdf) could not be downloaded
// (the download links returned empty files). XL430: four bottom holes on a 16 x 12 mm pattern and a
// pair of side holes 12 mm apart on each side, M2.5, at most 4.0 mm deep (third-party summary of the
// ROBOTIS drawing: business.formada3d.com/parts/x-series-smart-servo-bracket-2020-extrusion/).
// MX-64: pattern NOT verified. The 2009 RX-64 drawing (generationrobots.com/media/servomoteur-dynamixel-mx-64R-robotis.pdf,
// "for reference only") shows 8 x M2.5 on a 22 mm PCD, 4 x dia 2 on a 16 mm PCD and 6 x dia 2.7 through holes,
// and the ROBOTIS frame table lists the same FR05 frames for RX-64 and MX-64, but that is not a
// confirmation. The pockets below therefore retain the servo by its body envelope plus a cover plate
// (screws TBD); the hole patterns are exposed as parameters for a later pass.

xl430_w = 28.5;
xl430_h = 46.5;
xl430_d = 34.0;
xl430_mass_g = 57.2;
mx64_w  = 40.2;
mx64_h  = 61.1;
mx64_d  = 41.0;
mx64_mass_g = 135;   // MX-64AT (aluminum front housing); MX-64T is 126 g

// Optimized variant and best parts (Craig-decided, 2026-12-09): XM540-W270-T on knees and hip roll,
// XM430-W350-T on hip and shoulder yaw (ROBOTIS e-Manual, fetched 2026-12-09):
//  XM430-W350-T  emanual.robotis.com/docs/en/dxl/x/xm430-w350/  28.5 x 46.5 x 34 mm (same envelope as the XL430),
//    82 g, stall 4.1 N.m at 12.0 V / 2.3 A, input 10.0-14.8 V, JST EHR-03 TTL connector.
//  XM540-W270-T  emanual.robotis.com/docs/en/dxl/x/xm540-w270/  33.5 x 58.5 x 44 mm, 165 g,
//    stall 10.6 N.m at 12.0 V / 4.4 A, input 10.0-14.8 V, JST EHR-03 TTL connector.
//  XH540-W150-T  emanual.robotis.com/docs/en/dxl/x/xh540-w150/  33.5 x 58.5 x 44 mm, 165 g (knees only, Craig-approved
//    2026-12-09 10:17 PM PT; same body as the XM540, so no pocket in this repo changes), stall 7.1 N.m at 12.0 V / 4.9 A,
//    70 rpm no load, input 10.0-14.8 V, JST EHR-03 TTL connector.
// Hole patterns for both are NOT in the repo (ROBOTIS drawings not read); pockets retain the body
// envelope plus a cover plate, as for the MX-64. The XM540 body is 3 mm deeper (44 vs 41 mm).
xm430_w = 28.5;
xm430_h = 46.5;
xm430_d = 34.0;
xm430_mass_g = 82;
xm540_w = 33.5;
xm540_h = 58.5;
xm540_d = 44.0;
xm540_mass_g = 165;

xl430_bottom_pattern = [16, 12];     // M2.5, <= 4.0 mm deep
xl430_side_pair      = 12;           // M2.5 pair spacing on each side face
dxl_clearance        = 0.5;          // Formlabs minimum clearance between parts, per side
dxl_wall             = 3.0;          // pocket wall, assumed
cable_slot           = [8, 6];       // connector clearance slot (width, height), assumed

// Pocket cut for a servo: body W (X) x H (Y) x D (Z). Open at the top (z = depth), floor at z = 0.
// Origin at the pocket's minimum corner. A cable slot is cut in the +Y end wall.
module dxl_pocket(w, h, d, depth_extra = 0.5) {
    translate([0, 0, 0]) cube([w + 2*dxl_clearance, h + 2*dxl_clearance, d + depth_extra]);
    // cable exit through the +Y wall
    translate([(w + 2*dxl_clearance - cable_slot[0])/2, h + dxl_clearance - 0.01, d - cable_slot[1] + depth_extra])
        cube([cable_slot[0], dxl_wall + 0.02, cable_slot[1] + 1]);
}

function pocket_w(w) = w + 2*dxl_clearance;
function pocket_h(h) = h + 2*dxl_clearance;
