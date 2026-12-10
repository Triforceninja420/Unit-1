// Unit-1: head shell (checklist item 38). Units: mm. Envelope and interfaces, not a stress-checked part. Numbers: bom/head_design.py, docs/mechanical/HEAD_DESIGN.md.
// Frame: x forward, y left, z up from the neck-tilt axis (the sim's head box, bom/component_data.py HEAD: 0.11 H deep x 0.086 H wide x to the top of H).
// Shell wall 2.0 x wall_k (ESTIMATE). Parts: "shell" (printed skull, open bottom plate with a harness bore), "jaw" (plate hinged at the lower front, with a
// slot for the neck link), "assembly" (shell + jaw at `jaw_open`, plus the eye hemispheres and the three STS3032 envelopes as % ghosts: render check).
// Openings: two eye sockets (diameter = eye + 1.0 mm, the 0.5 mm bare gap each side), a brow slot for the camera lens (12 x 8 mm, a GUESS: the Arducam B0191
// drawing was not read), the bottom bore D8 for the harness loop. The neck link interface (yaw servo flange) and the jaw servo horn pattern are TBD.
//
// openscad --hardwarnings -D 'variant="S"' -D 'part="shell"' -o head_shell_S.stl head_shell.scad
variant  = "S";
part     = "assembly";
jaw_open = 7.7;            // deg, the 18 mm mouth opening of docs/parts/COMPONENT_DATA.md (speech 4.6 deg at the mean gape)
$fn = 40;

// [name, s, d, w, h, wall_k, skin mm]  (d, w, h: bom/component_data.py HEAD box)
VARIANTS = [["S", 1.000, 49.4, 38.6, 56.7, 1.0, 3], ["HD-S", 1.075, 53.1, 41.5, 62.9, 1.5, 5], ["M", 1.150, 56.8, 44.4, 68.9, 1.0, 3],
            ["HD-M", 1.225, 60.5, 47.3, 75.1, 1.5, 5], ["L", 1.300, 64.2, 50.2, 81.3, 1.0, 3], ["HD", 1.300, 64.2, 50.2, 81.3, 1.5, 5]];
V = VARIANTS[search([variant], VARIANTS)[0]];
s = V[1]; d = V[2]; w = V[3]; h = V[4]; k = V[5]; wall = 2.0 * k;
de      = round(0.35 * w * 2) / 2;      // eye diameter (Jade's call)
pitch   = 0.21 * w;                     // eye centres +-pitch
eye_z   = 0.62 * h;
jaw_L   = 0.7 * d; jaw_W = 0.8 * w; jaw_t = 4.0 * s * (variant == "HD" ? 1.5 : 1.0);   // bom/component_data.py jaw()
hinge_x = d / 2 - jaw_L;                // plate runs forward from the hinge to the chin
srv = [23.2, 12.1, 28.5];               // STS3032 (docs/overview/SCALE.md)
neck_w = 12.1;                          // neck link (yaw servo) cross-section along x, 23.2 along y (ESTIMATE placement)

assert(pitch + de / 2 + 0.5 <= w / 2 - wall, "eye sockets outside the side walls");
assert(2 * pitch - de >= 1.5, "eyes touch");
assert(2 * pitch + srv[1] <= w - 2 * wall, "eye servos do not fit side by side");
assert(hinge_x - jaw_t > -d / 2 + wall, "jaw hinge behind the shell");
assert(abs(hinge_x) > neck_w / 2 + 1, "jaw hinge too close to the neck link");
echo(str("HEAD_SHELL ", variant, " box ", d, " x ", w, " x ", h, ", eye D", de, " at +-", pitch, ", height ", eye_z, ", jaw ", jaw_L, " x ", jaw_W, " x ", jaw_t, ", hinge x ", hinge_x));

module rbox(dx, dy, dz, r) {
    hull() for (x = [-1, 1], y = [-1, 1]) translate([x * (dx / 2 - r), y * (dy / 2 - r), 0]) cylinder(r = r, h = dz);
}
module shell() {
    difference() {
        rbox(d, w, h, 3);
        translate([0, 0, wall]) rbox(d - 2 * wall, w - 2 * wall, h - 2 * wall, 3 - wall / 2);        // cavity (open at the bottom by the bore only)
        // eye sockets through the front wall
        for (y = [-1, 1]) translate([d / 2 - wall - 1, y * pitch, eye_z]) rotate([0, 90, 0]) cylinder(d = de + 1.0, h = wall + 2);
        // camera lens slot on the brow (GUESS size)
        translate([d / 2 - wall / 2, 0, 0.86 * h]) cube([wall + 2, 12, 8], center = true);
        // harness bore in the bottom plate
        translate([0, 0, -1]) cylinder(d = 8, h = wall + 2);
    }
    // jaw hinge ears at the lower front sides (Ø2 pin, TBD with the jaw servo horn pattern)
    for (y = [-1, 1]) translate([hinge_x, y * (jaw_W / 2 + 1.5), 0]) difference() {
        translate([-3, -1.5, -4]) cube([6, 3, 8]);
        translate([0, 0, 0]) rotate([90, 0, 0]) cylinder(d = 2, h = 5, center = true);
    }
}
module jaw() {
    difference() {
        translate([hinge_x, -jaw_W / 2, -jaw_t]) cube([jaw_L, jaw_W, jaw_t]);
        // slot for the neck link where the plate passes under it
        translate([-(neck_w + 2) / 2, -(23.2 + 2) / 2, -jaw_t - 1]) cube([neck_w + 2, 23.2 + 2, jaw_t + 2]);
    }
}
module ghosts() {
    for (y = [-1, 1]) {
        translate([d / 2 - wall - de / 2, y * pitch, eye_z]) sphere(d = de);
        translate([d / 2 - wall - de - srv[0], y * pitch - srv[1] / 2, eye_z - srv[2] / 2]) cube(srv);
    }
}
if (part == "shell") shell();
else if (part == "jaw") jaw();
else {
    shell();
    translate([hinge_x, 0, 0]) rotate([0, jaw_open, 0]) translate([-hinge_x, 0, 0]) jaw();
    %ghosts();
}
