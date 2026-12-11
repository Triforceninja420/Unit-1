// Unit-1 full articulation, arm parts of Craig's 2026-12-10 5:04 PM PT picks (JAD-83):
//   pick 1 study: how many hand servos (STS3032) fit inside the upper-arm bar between the shoulder-yaw XM430 and the elbow end
//                 (part "upper_arm_pack"); the answer is 1 to 2 per arm against the 20 per hand that a full move would need;
//   pick 6: the 1.5:1 wrist-flexion stage at HD-M, L and HD (part "wrist_stage"): a module-0.5 spur pair, 12 T on the STS3032
//           output and 18 T on the wrist-flex shaft, beside the servo inside the forearm section (the forearm length is unchanged);
//   Craig 5:23 PM PT pick 11 (S, HD-S, M): the splay drive moves to the upper arm. One STS3032 fits per arm there, so it drives all four
//           fingers' spread through a fan (part "splay_fan": spool plus a whiffletree plate, index and little lines on the outer holes at
//           full lever, ring on the inner hole at half; the middle finger is the fixed reference); and each long finger's DIP is coupled
//           to its PIP (part "dip_coupler": crossed coupler link on the middle phalanx, DIP:PIP 0.9 so both reach 90 / 100 deg together).
// Units: mm. CONCEPT envelopes, not stress-checked parts. Numbers: bom/articulation.py, docs/articulation/CHEST_AND_ARMS.md.
//
// Upper arm frame: Z along the bar from the shoulder pivot (z = 0) down to the elbow pivot (z = -L), bar 31 s x 22 s, wall 2 x wall_k
// (the sim bar, docs/mechanical/JOINT_STOPS.md section 2), pivots 10 s from the bar ends; the shoulder-yaw XM430 (46.5 mm long)
// stands in the top of the bar (ESTIMATE); the elbow STS3215 is proud on the posterior face (JOINT_STOPS.md), not inside.
//
// Render: openscad --hardwarnings -D 'variant="M"' -D 'part="upper_arm_pack"' -o arm_M.png arm_articulation.scad
// part: "upper_arm_pack", "wrist_stage", "wrist_stage_printed", "splay_fan", "dip_coupler"

variant = "M";
part    = "upper_arm_pack";
$fn = 48;

// [name, s, wall_k, upper arm L] (sim/mujoco/build_model.py via bom/articulation.py SNAP)
VARIANTS = [["S", 1.00, 1.0, 110.0], ["HD-S", 1.075, 1.5, 118.25], ["M", 1.15, 1.0, 126.5], ["HD-M", 1.225, 1.5, 134.75], ["L", 1.30, 1.0, 143.0], ["HD", 1.30, 1.5, 143.0]];
V = VARIANTS[search([variant], VARIANTS)[0]];
s = V[1]; wall_k = V[2]; L = V[3];

bar = [31 * s, 22 * s]; wall = 2.0 * wall_k;
inner = [bar[0] - 2 * wall, bar[1] - 2 * wall];
sts = [23.2, 12.1, 28.5];            // STS3032 (sim/mujoco/servos.py)
xm = [28.5, 46.5, 34.0];             // XM430
pitch_z = sts[2] + 1.0;              // one servo per 29.5 mm of bar
free_len = L - 2 * 10 * s - xm[1];   // between the yaw XM430 and the elbow pivot zone
fits_cross = (inner[0] >= sts[0] + 1 && inner[1] >= sts[1] + 1) ? 1 : 0;
n_fit = fits_cross * floor(free_len / pitch_z);

module upper_arm_pack() {
    color("lightsteelblue", 0.35) difference() {
        translate([-bar[0] / 2, -bar[1] / 2, -L]) cube([bar[0], bar[1], L]);
        translate([-inner[0] / 2, -inner[1] / 2, -L - 1]) cube([inner[0], inner[1], L + 2]);
    }
    color("dimgray") translate([-xm[0] / 2, -min(xm[2], inner[1]) / 2, -10 * s - xm[1]]) cube([xm[0] > inner[0] ? inner[0] : xm[0], min(xm[2], inner[1]), xm[1]]);
    if (n_fit > 0) for (k = [0:n_fit - 1]) color("orange") translate([-sts[0] / 2, -sts[1] / 2, -10 * s - xm[1] - 1 - (k + 1) * pitch_z]) cube(sts);
}

// ---- wrist stage ----
m = 0.5; z1 = 12; z2 = 18;           // 1.5:1 (Craig pick 6)
r1 = m * z1 / 2; r2 = m * z2 / 2; cdist = r1 + r2;
gw = 4.0;                            // face width (ESTIMATE)
br_t = 2.0 * wall_k;
module gear(r, z) { difference() { union() { cylinder(r = r - m, h = gw); for (k = [0:z - 1]) rotate([0, 0, k * 360 / z]) translate([r - m - 0.3, -m * 0.8, 0]) cube([2 * m + 0.3, 1.6 * m, gw]); } translate([0, 0, -1]) cylinder(d = 2.0, h = gw + 2); } }
module wrist_stage_bracket() {   // plate tying the servo output bearing to the wrist-flex shaft bearing
    difference() {
        hull() { cylinder(r = r1 + 2, h = br_t); translate([cdist, 0, 0]) cylinder(r = 3.5, h = br_t); }
        translate([0, 0, -1]) cylinder(d = 6.2, h = br_t + 2);
        translate([cdist, 0, -1]) cylinder(d = 3.2, h = br_t + 2);
    }
}
module wrist_stage() {
    color("dimgray") translate([-sts[1] / 2, -sts[0] + 5, -sts[2]]) cube([sts[1], sts[0], sts[2]]);   // wrist-flex STS3032, output at the origin
    color("orange") gear(r1, z1);
    color("orange") translate([cdist, 0, 0]) rotate([0, 0, 180 / z2]) gear(r2, z2);
    color("lightsteelblue") translate([0, 0, gw + 0.5]) wrist_stage_bracket();
}

echo(str("ARM ", variant, ": upper-arm inner ", inner[0], " x ", inner[1], ", free length ", free_len, " mm, STS3032 that fit ", n_fit,
         "; wrist stage ", z1, ":", z2, " m", m, ", centre distance ", cdist, " mm"));

// ---- pick 11 parts ----
coupled = (variant == "S" || variant == "HD-S" || variant == "M");
fan_w = 18 * s; fan_t = 2.0 * wall_k;        // whiffletree plate (ESTIMATE)
module splay_fan() {
    color("dimgray") translate([-sts[0] / 2, -sts[1] / 2, -sts[2]]) cube(sts);                 // the upper-arm splay STS3032
    color("orange") translate([sts[0] / 2 - 6, 0, 0]) cylinder(r = 5, h = 4);                  // 5 mm spool (docs/overview/SCALE.md)
    color("lightsteelblue") translate([sts[0] / 2 - 6, 0, 6]) difference() {
        translate([-fan_w / 2, -3, 0]) cube([fan_w, 6, fan_t]);
        for (x = [-fan_w / 2 + 2, -fan_w / 4, fan_w / 2 - 2]) translate([x, 0, -1]) cylinder(d = 1.2, h = fan_t + 2);   // little, ring (half lever), index
    }
}
mid_ph = 24 * s * 0.55;                         // middle-phalanx length at hand scale (ESTIMATE, cad/finger_joint.scad proportions)
module dip_coupler() {   // printed crossed coupler: PIP-side and DIP-side horns 3 mm and 2.7 mm (0.9 ratio), link along the middle phalanx
    color("lightsteelblue") difference() {
        hull() { cylinder(r = 1.6, h = 1.2); translate([mid_ph, 0, 0]) cylinder(r = 1.6, h = 1.2); }
        translate([0, 0, -1]) cylinder(d = 1.0, h = 3.2);
        translate([mid_ph, 0, -1]) cylinder(d = 1.0, h = 3.2);
    }
}
echo(str("ARM ", variant, coupled ? ": pick 11 coupled hand (one splay STS3032 per upper arm, fits " : ": full hand count (splay in the chest; upper arm fits ", n_fit,
         "); DIP coupler ", mid_ph, " mm"));

if (part == "upper_arm_pack") upper_arm_pack();
else if (part == "wrist_stage") wrist_stage();
else if (part == "splay_fan") splay_fan();
else if (part == "dip_coupler") dip_coupler();
else if (part == "wrist_stage_printed") { gear(r1, z1); translate([cdist + 6, 0, 0]) gear(r2, z2); translate([0, 15, 0]) wrist_stage_bracket(); }
