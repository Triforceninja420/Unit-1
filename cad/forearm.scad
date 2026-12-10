// Unit-1: forearm, straight section that holds the three STS3032 (forearm roll, wrist flex, wrist deviation). Units: mm.
// Craig approved the longer forearm at 2:53 AM PT 2026-12-10 (docs/OPEN_FLAGS.md D4 option 1, "do all the bracket fixes"): the 150 deg elbow and the 110 s mm
// upper arm stay, the forearm link (elbow pivot to wrist axis) grows to `fl` per size. Numbers: bom/arm_wrist.py, docs/mechanical/ARM_WRIST.md; the table below is
// checked against them by test/mechanical/test_head_arm.py.
// Frame: z runs along the bar, 0 at the elbow pivot, negative toward the wrist (the sim's limb frame); x forward (bar depth), y left (bar width).
// Drawn here: the straight section only, from z = -tongue (the skin-on elbow setback of docs/mechanical/JOINT_STOPS.md 3.2) to z = -fl (the wrist axis): a hollow bar
// (wall 2.0 x wall_k) with three servo pockets in line, 1 mm ribs between them and 1 mm end walls; how the servos are inserted (side cover or end plate) is TBD (the stack of docs/mechanical/ARM_WRIST.md, 3 x 28.5 + 4 = 89.5 mm).
// NOT drawn (TBD): the elbow tongue and clevis, the wrist hinge and the deviation clevis, the tendon conduit and sheath path, the servo horn screw bosses
// (need the Feetech drawing), cable windows. The part is therefore an envelope plus the servo fit, not a finished print file.
//
// openscad --hardwarnings -D 'variant="S"' -D 'part="bar"' -o forearm_S.stl forearm.scad
variant = "S";
part    = "assembly";     // "bar" (printed section) or "assembly" (bar + servo ghosts)
$fn = 24;

// [name, s, wall_k, bar_w, bar_d, tongue (skin-on elbow setback), fl (forearm link, elbow pivot to wrist axis), old link 110 s]
VARIANTS = [["S",    1.000, 1.0, 31.000, 22.000, 56.75, 146.25, 110.00],
            ["HD-S", 1.075, 1.5, 33.325, 23.650, 65.25, 154.75, 118.25],
            ["M",    1.150, 1.0, 35.650, 25.300, 64.25, 153.75, 126.50],
            ["HD-M", 1.225, 1.5, 37.975, 26.950, 72.75, 162.25, 134.75],
            ["L",    1.300, 1.0, 40.300, 28.600, 71.75, 161.25, 143.00],
            ["HD",   1.300, 1.5, 40.300, 28.600, 76.50, 166.00, 143.00]];
V = VARIANTS[search([variant], VARIANTS)[0]];
wall_k = V[2]; bw = V[3]; bd = V[4]; tongue = V[5]; fl = V[6];
wall = 2.0 * wall_k;
srv = [23.2, 12.1, 28.5];          // STS3032: across the bar width, bar depth, along the bar (docs/overview/SCALE.md)
gap = 1.0;                          // rib and end wall (ESTIMATE, as bom/arm_wrist.py END_WALL)
len = 3 * srv[2] + 4 * gap;         // 89.5
iw = bw - 2 * wall; id = bd - 2 * wall;

assert(abs((fl - tongue) - len) < 1e-6, "straight section is not the servo stack length");
assert(iw >= srv[0] && id >= srv[1], "servo does not fit across the bar");
echo(str("FOREARM ", variant, " link ", fl, " (was ", V[7], "), straight section ", fl - tongue, ", bar ", bw, " x ", bd, ", wall ", wall));

module bar() {
    difference() {
        translate([-bd / 2, -bw / 2, -len]) cube([bd, bw, len]);
        translate([-id / 2, -iw / 2, -len - 1]) cube([id, iw, len + 2]);          // the hollow bar
    }
    for (i = [0 : 3])                                                              // 1 mm end walls and ribs between the three pockets
        translate([-id / 2 - 0.01, -iw / 2 - 0.01, -(i * (srv[2] + gap) + gap)]) cube([id + 0.02, iw + 0.02, gap]);
}
module ghosts() {
    for (i = [0 : 2]) %color("orange") translate([-srv[1] / 2, -srv[0] / 2, -(gap + i * (srv[2] + gap) + srv[2])]) cube([srv[1], srv[0], srv[2]]);
}
// z = 0 of the drawn section is z = -tongue of the limb frame
if (part == "bar") bar();
else {                       // "assembly": the bar cut open along its length (the +y half removed) so the pockets and servo ghosts show
    difference() { bar(); translate([-bd, 0.001, -len - 5]) cube([2 * bd, bw, len + 10]); }
    ghosts();
}
