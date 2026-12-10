// Unit-1: torso shell (checklist item 37). Units: mm. Envelope and interfaces, not a stress-checked part.
// Box: shoulder span 0.259 H wide x shoulder-to-hip 0.288 H high x depth TD. TD = 70 s except where the rear pod is deeper: Craig (1:40 AM PT
// 2026-12-10) made the S shell deeper so the pod sits flush, and the second series contactor (docs/electrical/CONTACTOR_FIT.md, Jade's call, needs Craig's
// OK) deepens the pod at S, HD-S and M, so TD >= pod depth with the contactor at all six sizes (bom/torso_shell.py states the numbers; the
// asserts below enforce the rule). The BACK FACE IS FIXED at the pelvis-bay back wall (x = -35 s, the pod plane the dock uses) and the
// shell grows FORWARD by TD - 70 s; the spine axis, the pelvis bolt pattern and the neck bore stay at x = 0.
// Shell: front, two sides and top are printed, wall 2.0 x wall_k (the cad/pelvis_bay.scad wall, ESTIMATE). The back is open to the pod,
// which closes it (pod CAD not drawn: its fixing pattern is TBD, the rim below only reserves the land). The floor is a plate that
// bolts to the four M4 heat-set bosses of the pelvis bay top flange (cad/pelvis_bay.scad: x = +-(hip width / 2 - 4), y = +-(70 s / 2 - 4)).
// Openings: top service bore D30 for the neck post (docs/overview/DIMENSION_SHEET.md section 3), two speaker grilles on the chest (BOM: two
// drivers, <= 40 mm, stand-in Adafruit 3968), side cable slots at the shoulder blocks (shoulder bracket not drawn: slot position and the
// 30 Bowden sheaths per side are TBD), floor cable opening. Vents and the spine opening are separate parts (not drawn yet).
// Width: the shell is as wide as the shoulder span, so the shoulder pivots sit on its outer face. docs/mechanical/JOINT_STOPS.md open question 1
// (narrow the shell, move the pivots out, or arms-out rest) is not decided; "w_mode" = "arm" renders the narrowed alternative.
//
// openscad --hardwarnings -D 'variant="S"' -D 'part="shell"' -o torso_shell_S.stl torso_shell.scad
// part: "shell" (printed shell), "assembly" (shell + volume slabs of the contents, render check)
variant = "S";
part    = "assembly";
w_mode  = "span";            // "span" = 0.259 H (default, conservative: matches sim/variants.py); "arm" = skin-on arm-hang half-width x 2 (JOINT_STOPS 3.2)
$fn = 32;

// [name, s, H, wall_k, skin mm, pod depth mm (bank cap), arm-hang half-width skin-on mm (docs/mechanical/joint_stops/joint_stops_<size>.json), TD mm]
// pod depth = with the 327 cm3 second series contactor. TD = that depth rounded up to 0.1 at S, HD-S, M; 70 s at the others.
VARIANTS = [["S", 1.000, 449, 1.0, 3, 115.98, 36.6, 116.0], ["HD-S", 1.075, 483, 1.5, 5, 87.47, 35.9, 87.5],
            ["M", 1.150, 516, 1.0, 3, 93.27, 43.0, 93.3], ["HD-M", 1.225, 550, 1.5, 5, 69.60, 42.2, 85.75],
            ["L", 1.300, 584, 1.0, 3, 69.81, 49.5, 91.0], ["HD", 1.300, 584, 1.5, 5, 69.81, 45.5, 91.0]];
V = VARIANTS[search([variant], VARIANTS)[0]];
s = V[1]; H = V[2]; wall = 2.0 * V[3]; skin = V[4]; pod_d = V[5]; TD = V[7];
W  = (w_mode == "arm") ? 2 * V[6] : 0.259 * H;
Ht = 0.288 * H;
hip_w = 0.191 * H;                    // pelvis inner width (cad/pelvis_bay.scad)
bay_d = 70 * s;                       // pelvis inner depth
rim = 6;                              // pod land around the open back (ESTIMATE)
sh = (TD - bay_d) / 2;                // the shell grows forward: its centre is sh ahead of the spine axis (back face fixed at -bay_d/2)
floor_t = 3;                          // floor plate

assert(TD >= pod_d, "torso depth is under the pod depth: the pod does not sit flush");
assert(TD >= 70 * s - 0.001, "torso depth under 70 s");
assert(W > 2 * wall + 2 * rim && Ht > 2 * wall + 2 * rim, "shell too small");
assert(w_mode == "arm" || hip_w / 2 - 4 < W / 2 - wall - 5, "pelvis bolt circle outside the shell");
if (hip_w / 2 - 4 >= W / 2 - wall - 5) echo(str("TORSO_SHELL ", variant, " NOTE: the narrowed shell is narrower than the pelvis bolt circle (", hip_w, " mm hip width): the bay must be narrowed too (JOINT_STOPS open question 1)"));
echo(str("TORSO_SHELL ", variant, " outer ", W, " x ", Ht, " x ", TD, " mm, skin-on depth ", TD + 2 * skin, ", pod margin ", TD - pod_d, " mm"));
echo(str("TORSO_SHELL ", variant, " inner volume ", (W - 2 * wall) * (Ht - wall) * (TD - wall) / 1000, " cm3"));

module shell() {
  translate([sh, 0, 0]) {
    difference() {
        translate([-TD / 2, -W / 2, 0]) cube([TD, W, Ht]);                     // x = depth (+ front), y = width, z = up from the floor underside
        translate([-TD / 2 - 1, -W / 2 + wall, floor_t]) cube([TD - wall + 1, W - 2 * wall, Ht - floor_t - wall]);   // cavity, open to the back
        // neck bore D30 in the top (DIMENSION_SHEET section 3), centred on the spine axis
        translate([-sh, 0, Ht - wall - 1]) cylinder(d = 30, h = wall + 2);
        // speaker grilles: two patterns of five 30 x 2.5 mm slots (pitch 5 mm) on the front wall, centred 0.25 W either side, at 0.62 of the height
        for (y = [-1, 1]) for (j = [-2 : 2])
            translate([TD / 2 - wall / 2, y * W * 0.25, Ht * 0.62 + j * 5]) cube([wall + 2, 30, 2.5], center = true);
        // side cable slots toward the shoulder blocks (position TBD until the shoulder bracket is drawn)
        for (y = [-1, 1]) translate([-sh, y * (W / 2 - wall / 2), Ht * 0.8]) cube([16, wall + 2, 12], center = true);
        // floor opening for the harness up from the pelvis, and the four M4 holes on the pelvis flange pattern
        translate([-sh, 0, -1]) cube([min(40, hip_w - 20), min(30, bay_d - 20), floor_t + 2], center = true);
        for (x = [-1, 1], y = [-1, 1]) translate([-sh + y * (bay_d / 2 - 4), x * (hip_w / 2 - 4), -1]) cylinder(d = 4.5, h = floor_t + 2);
    }
    // pod land: the rim around the open back (flat, flush with the shell's aft edge)
    difference() {
        translate([-TD / 2, -W / 2, 0]) cube([wall, W, Ht]);
        translate([-TD / 2 - 1, -W / 2 + rim, floor_t + rim - floor_t]) cube([wall + 2, W - 2 * rim, Ht - 2 * rim]);
    }
  }
}

// contents as volume slabs (cm3 from sim/variants.py TORSO_CONTENTS; SBC at the dev-kit volume except S): front to back PCM, hand packs, SBC; check only
module slab(x0, vol, c) { t = vol * 1000 / ((W - 2 * wall) * (Ht - floor_t - wall)); color(c) translate([x0, -W / 2 + wall, floor_t]) cube([t, W - 2 * wall, Ht - floor_t - wall]); }
function thick(vol) = vol * 1000 / ((W - 2 * wall) * (Ht - floor_t - wall));
pcm = 466; hands = 480; sbc = (variant == "S") ? 166 : 324.4; misc = 96;       // speakers + fan high end 80 + 16
slab_total = thick(pcm) + thick(hands) + thick(sbc) + thick(misc);

module contents() {
  translate([sh, 0, 0]) {
    x = TD / 2 - wall;
    slab(x - thick(pcm), pcm, "white");
    slab(x - thick(pcm) - thick(hands), hands, "orange");
    slab(x - thick(pcm) - thick(hands) - thick(misc), misc, "gray");
    slab(x - thick(pcm) - thick(hands) - thick(misc) - thick(sbc), sbc, "green");
  }
}

echo(str("TORSO_SHELL ", variant, " slabs ", slab_total, " mm of ", TD - wall, " mm inner depth (", (variant == "HD-S" ? "HD-S with the dev kit does not fit: see docs/mechanical/TORSO_SHELL.md" : "fits"), ")"));
if (part == "shell") shell();
else { shell(); %contents(); }
