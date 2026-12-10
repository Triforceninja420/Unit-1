// Unit-1 Bipedal Endoskeleton: Finger Joint Stack (MCP / PIP / DIP)
// Units: mm. Active scale (450-600 mm frame, 110 mm leg links).
//
// Tendon-driven. Servos live in the torso pack, one servo per joint, with the tendons
// in Bowden sheaths (docs/overview/SCALE.md, docs/overview/DIMENSION_SHEET.md section 4a).
// Each joint is a closed tendon loop: a palmar (flexor) line and a dorsal
// (extensor) line on the same servo spool. Lines for distal joints pass through
// the proximal segments in their own channels and anchor in the segment they move.
//
// Conventions copied from femur_knee.scad: radiused edges (plan view and flex
// plane), central wire tunnel on the neutral bending axis, parts laid flat for
// printing (length along Y, width along X, depth along Z, pivots along X).
// The three phalanges print as separate parts, side by side, at 0 deg (extended).

$fn = 48;

// --- Joint range of motion (deg). Human values, AAOS normative flexion:
// American Academy of Orthopaedic Surgeons, Joint Motion: Method of Measuring
// and Recording (1965), as tabulated at goniometer.io/rom-chart.pdf
// (finger MCP 90, PIP 100, DIP 90; thumb MCP 50, IP 80).
// Extension stops are 0 deg (neutral) in V1; MCP hyperextension is not used.
finger_mcp_flex = 90;   finger_mcp_ext = 0;
finger_pip_flex = 100;  finger_pip_ext = 0;
finger_dip_flex = 90;   finger_dip_ext = 0;
thumb_mcp_flex  = 50;   thumb_mcp_ext  = 0;
thumb_ip_flex   = 80;   thumb_ip_ext   = 0;
// Thumb CMC. AAOS (1965): flexion 15, extension 20, abduction 70.
// Source: AAOS values as tabulated at motionarc.ai/resources/thumb-range-of-motion
// (fetched 2026-12-09; cites AAOS Joint Motion 1965 and Hendriks et al., Plast
// Reconstr Surg Glob Open 2020). These replace the earlier 15/20 placeholders;
// the numbers did not change.
// V1 actuates ONE CMC axis (flexion/extension), so knuckle_e uses 15 / 20.
thumb_cmc_flex  = 15;   thumb_cmc_ext  = 20;
// The human CMC has a second axis, abduction 0-70 (AAOS). NOT actuated in V1
// (locked DoF). Named here so adding it later is one parameter. Not used.
thumb_cmc_abd   = 70;
// Cross-check, Barakat, Field, Taylor (2013), 100 healthy adults, PMC3653006
// (fetched 2026-12-09), different measurement convention: CMC palmar abduction
// 61.2 deg (50-71), radial abduction 62.9 (53-71), retroposition 31 (25-38),
// adduction 10.2; thumb MCP flexion 60 (43-70) / extension 8.1; IP flexion 88
// (80-90) / extension 12 (0-45). AAOS values above are used for consistency
// with the other joints; V1 thumb MCP/IP extension stops stay at 0.

rom_margin_deg  = 5;    // geometric margin beyond ROM before segment contact
part_clearance  = 0.5;  // Formlabs minimum clearance between parts (mm)

// --- Finger 2-5 section (index-class). Lengths are build values, not anthropometry.
finger_w        = 12.0;                 // segment width (X)
finger_d        = [10.0, 9.0, 8.0];     // depth (Z): proximal, middle, distal
finger_len      = [24.0, 15.0, 12.0];   // pivot-to-pivot (tip for distal)
outer_radius    = 2.0;                  // plan-view corner radius
palm_d          = 10.0;                 // palm / metacarpal block depth at MCP - assumed, palm not drawn yet

// --- Thumb section (three actuated joints in V1: CMC one axis, MCP, IP).
thumb_w         = 14.0;
thumb_d         = [12.0, 11.0, 10.0];   // metacarpal, proximal, distal
thumb_len       = [30.0, 20.0, 16.0];
thumb_base_d    = 12.0;                 // palm-side CMC mount depth - assumed, palm not drawn yet

// --- Hollow pivot pin (stock tube, same stock as cad/toe_joint.scad) ---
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
clevis_arm      = 1.6;                  // clevis side-arm thickness
tongue_w        = finger_w - 2*(clevis_arm + part_clearance);   // 7.8

tendon_dia      = 1.2;                  // channel for 0.5-0.8 mm braided line / PTFE liner
tendon_col      = 1.7;                  // channel column offset from centerline (X); was 1.6, which left 0.4 mm between adjacent channels, 1.7 leaves 0.5
tendon_row      = 0.30;                 // channel row offset as a fraction of depth (Z), palmar / dorsal
anchor_dia      = 1.0;                  // cross-hole to knot / crimp a line
wire_tunnel_dia = 1.5;                  // neutral-axis conduit (fingertip sensor wiring)

// Required pivot-to-body distance so a joint reaches rom + margin before the
// child's full-width body meets the parent's clevis region (corner-sweep rule:
// contact angle = 180 - 2*atan(h/e) for half-depth h).
function knuckle_e(h, rom) = max(h + part_clearance,
                                 h / tan((180 - rom - rom_margin_deg) / 2));

// Radiused block from y=y0 to y=y1, rounded in plan (corners) and with full
// round ends in the flex plane when round0 / round1 are set.
module seg_body(w, d, y0, y1, r, round0=false, round1=false) {
    intersection() {
        hull() {
            for (x = [r, w - r]) for (y = [y0 + r, y1 - r])
                translate([x, y, 0]) cylinder(r=r, h=d);
        }
        hull() {
            if (round0) translate([0, y0 + d/2, d/2]) rotate([0, 90, 0]) cylinder(r=d/2, h=w);
            else translate([0, y0, 0]) cube([w, 0.01, d]);
            if (round1) translate([0, y1 - d/2, d/2]) rotate([0, 90, 0]) cylinder(r=d/2, h=w);
            else translate([0, y1 - 0.01, 0]) cube([w, 0.01, d]);
        }
    }
}

// One phalanx. Proximal end: tongue around pivot at y=0. Distal end: clevis
// with pivot at y=len (omitted for the tip).
// w:         segment width (finger_w for fingers 2-5, thumb_w for the thumb).
// d_parent:  depth of the part this segment pivots on (sets knuckle_e).
// pass_cols: X offsets of tendon loops passing through to distal joints.
// own_col:   X offset where this segment's own loop arrives and anchors.
// Each loop column keeps the same X offset in every segment it crosses, so a
// line runs straight through the stack at 0 deg.
module phalanx(len, d, d_parent, d_next, rom_prox, pass_cols, own_col, tip=false, w=finger_w) {
    finger_w = w;
    tongue_w = w - 2*(clevis_arm + part_clearance);
    h = d / 2;
    assert(d*tendon_row - tendon_dia/2 - pin_bore_run/2 >= part_clearance, "pin bore too close to tendon channel");
    assert(wire_tunnel_dia >= 1.35 && pin_id >= 1.35 && pin_xhole_dia >= 1.35, "wire bundle (4 x 0.559 mm) does not fit");
    e = knuckle_e(max(h, d_parent/2), rom_prox);      // body starts at y = e
    rows = [d*(0.5 - tendon_row), d*(0.5 + tendon_row)];   // palmar, dorsal
    difference() {
        union() {
            translate([(finger_w - tongue_w)/2, 0, 0])
                seg_body(tongue_w, d, -h, e + 0.01, 1.0, round0=true);
            seg_body(finger_w, d, e, len + (tip ? 0 : d/2), outer_radius, round1=true);
        }
        // proximal pivot bore: this segment turns on the pin (running fit)
        translate([-1, 0, h]) rotate([0, 90, 0]) cylinder(r=pin_bore_run/2, h=finger_w + 2);
        if (!tip) {
            // distal clevis slot; floor clears the next tongue by part_clearance
            translate([(finger_w - tongue_w)/2 - part_clearance, len - d_next/2 - part_clearance, -1])
                cube([tongue_w + 2*part_clearance, d + 2, d + 2]);
            // distal pivot bore: the pin is fixed in the clevis arms (glued fit)
            translate([-1, len, h]) rotate([0, 90, 0]) cylinder(r=pin_bore_fix/2, h=finger_w + 2);
        }
        // neutral-axis wire tunnel (full length, as femur_knee.scad)
        translate([finger_w/2, -h - 1, h]) rotate([-90, 0, 0])
            cylinder(r=wire_tunnel_dia/2, h=len + d + 2);
        // pass-through tendon channels, palmar and dorsal, full length
        for (c = pass_cols) for (z = rows)
            translate([finger_w/2 + c, -h - 1, z]) rotate([-90, 0, 0])
                cylinder(r=tendon_dia/2, h=len + d + 2);
        // own loop: blind channel from the proximal face to the anchor
        for (z = rows)
            translate([finger_w/2 + own_col, -h - 1, z]) rotate([-90, 0, 0])
                cylinder(r=tendon_dia/2, h=h + 1 + e + 1.5);
        // anchor holes: from each outer face into its own channel (knot / crimp seat)
        translate([finger_w/2 + own_col, e + 1.5, -1]) cylinder(r=anchor_dia/2, h=rows[0] + 1);
        translate([finger_w/2 + own_col, e + 1.5, rows[1]]) cylinder(r=anchor_dia/2, h=d - rows[1] + 1);
    }
}

module finger_stack() {
    // proximal: moves on MCP (own loop at center), passes PIP (-col) and DIP (+col)
    phalanx(finger_len[0], finger_d[0], palm_d, finger_d[1], finger_mcp_flex, [-tendon_col, tendon_col], 0);
    // middle: moves on PIP (own loop arrives at -col), passes DIP (+col)
    translate([finger_w + 4, 0, 0])
        phalanx(finger_len[1], finger_d[1], finger_d[0], finger_d[2], finger_pip_flex, [tendon_col], -tendon_col);
    // distal: moves on DIP (own loop arrives at +col), tip
    translate([2*(finger_w + 4), 0, 0])
        phalanx(finger_len[2], finger_d[2], finger_d[1], finger_d[2], finger_dip_flex, [], tendon_col, tip=true);
    // pivot-to-body distances actually used (mm)
    echo(str("knuckle_e MCP=", knuckle_e(max(finger_d[0], palm_d)/2, finger_mcp_flex),
             " PIP=", knuckle_e(max(finger_d[1], finger_d[0])/2, finger_pip_flex),
             " DIP=", knuckle_e(max(finger_d[2], finger_d[1])/2, finger_dip_flex),
             " tongue_w=", tongue_w));
}

module thumb_stack() {
    // metacarpal: moves on CMC (own loop center), passes MCP (-col) and IP (+col)
    phalanx(thumb_len[0], thumb_d[0], thumb_base_d, thumb_d[1], max(thumb_cmc_flex, thumb_cmc_ext),
            [-tendon_col, tendon_col], 0, w=thumb_w);
    translate([thumb_w + 4, 0, 0])
        phalanx(thumb_len[1], thumb_d[1], thumb_d[0], thumb_d[2], thumb_mcp_flex,
                [tendon_col], -tendon_col, w=thumb_w);
    translate([2*(thumb_w + 4), 0, 0])
        phalanx(thumb_len[2], thumb_d[2], thumb_d[1], thumb_d[2], thumb_ip_flex,
                [], tendon_col, tip=true, w=thumb_w);
}

// Print layout: finger stack in front, thumb stack behind it.
finger_stack();
translate([0, 45, 0]) thumb_stack();
