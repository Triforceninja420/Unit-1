// Parallel-linkage ankle, CONCEPT envelopes only (the linkage study). Not the design of record: the drawn ankle is
// cad/ankle_joint.scad. Universal joint at U (origin of this file), two STS3250 in the shank cage with shafts along X, a crank on
// each, a rod from each crank pin to the foot. Foot (heel base) is tilted about U by pitch th then roll ph (same order as the drawn ankle).
// Run:  openscad -D 'sz="S"' -D th=0 -D ph=0 -D al1=0 -D al2=0 cad/ankle_linkage.scad
// Crank angles for a pose: the study script with --pose SIZE TH PH prints al1 and al2 in deg.
// Sizes: s and H as cad/ankle_joint.scad. Servo, bearing and rod end shapes are envelopes, nothing here is a sourced part.
sz = "S";
th = 0;  ph = 0;  al1 = 0;  al2 = 0;     // deg; al1 for the +Y servo, al2 for the -Y servo, 0 = crank horizontal and outward
part = "all";                            // "all", or "foot", "cage"
SIZES = [["S", 1.0, 449], ["HD-S", 1.075, 483], ["M", 1.15, 516], ["HD-M", 1.225, 550], ["L", 1.3, 584], ["HD", 1.3, 584]];   // name, s, H mm (as cad/ankle_joint.scad)
function row(n, i = 0) = SIZES[i][0] == n ? SIZES[i] : row(n, i + 1);
R = row(sz);  s = R[1];  H = R[2];
foot_l = 0.152 * H;  x_p = 0.2 * foot_l;  ff_w = 48 * s;  z_deck = 9 * s + 2;
h_u = z_deck + 10.5;  a = 15 * s;  b = 15 * s;  rc = 18 * s;  ys = 13.4;  zs = 30;  c = 9.5;
$fn = 32;

module box(p0, p1) { translate([min(p0[0], p1[0]), min(p0[1], p1[1]), min(p0[2], p1[2])]) cube([abs(p1[0] - p0[0]), abs(p1[1] - p0[1]), abs(p1[2] - p0[2])]); }
module rod(p, q, d = 4) { hull() { translate(p) sphere(d = d); translate(q) sphere(d = d); } }

module foot() {   // heel base envelope: sole block, deck, two joint ears, two rod lugs
  color("SteelBlue") {
    box([-x_p, -ff_w / 2, -h_u], [foot_l - x_p, ff_w / 2, -h_u + z_deck]);
    for (sg = [-1, 1]) box([sg * 11, -9.5, -h_u + z_deck], [sg * (11 + 6 * s), 9.5, 9.5]);             // roll-axis ears (X), 6 s thick, 19 wide
    for (sg = [-1, 1]) box([a - 4, sg * b - 3, -h_u + z_deck], [a + 4, sg * b + 3, -c]);             // rod lugs
  }
}
module cage() {   // shank clevis + servo cage + the two servos
  color("Gainsboro") {
    for (sg = [-1, 1]) box([-9.5, sg * 11, -9.5], [9.5, sg * (11 + 6 * s), zs - 9 - 2]);               // pitch-axis clevis ears (Y)
    box([-9.5, -15, zs - 11], [a - 6, 15, zs - 9]);                                                     // bridge
    difference() {   // cage shell, open at the front (crank side) and at the bottom
      box([a - 6 - 31.6 - 3, -2 * 24.72 / 2 - 0.7 - 3, zs - 9 - 3], [a - 6 + 3.4, 2 * 24.72 / 2 + 0.7 + 3, zs - 9 + 45.22 + 3]);
      box([a - 6 - 31.6, -2 * 24.72 / 2 - 0.7, zs - 9 - 4], [a - 6 + 4, 2 * 24.72 / 2 + 0.7, zs - 9 + 45.22]);
    }
  }
  color("Orange") for (sg = [-1, 1]) box([a - 6 - 31.6, sg * ys - 12.36, zs - 9], [a - 6, sg * ys + 12.36, zs - 9 + 45.22]);   // STS3250 envelope
}
module cross() { color("Goldenrod") rotate([0, th, 0]) cube(22, center = true); }
module cranks_and_rods(al1, al2) {
  for (k = [0, 1]) {
    sg = k == 0 ? 1 : -1;  al = k == 0 ? al1 : al2;
    S = [a, sg * ys, zs];
    B = S + rc * [0, sg * cos(al), sin(al)];
    color("Crimson") rod(S, B, 5);
    Ap = [a, sg * b, -c];
    color("Gray") rod(B, rotate_pt(Ap), 3);
  }
}
function rotate_pt(p) = let(cy = cos(th), sy = sin(th), cx = cos(ph), sx = sin(ph),
    q = [p[0], p[1] * cx - p[2] * sx, p[1] * sx + p[2] * cx]) [q[0] * cy + q[2] * sy, q[1], -q[0] * sy + q[2] * cy];

echo(sz = sz, h_u = h_u, a = a, b = b, rc = rc, cage_width = 2 * 24.72 + 1.4 + 6);
if (part == "all" || part == "foot") rotate([ph, th, 0]) foot();
if (part == "all" || part == "cage") { cage(); cross(); cranks_and_rods(al1, al2); }
