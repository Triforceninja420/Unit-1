// Unit-1: 3-DoF servo cluster block (shared by hip_block.scad and shoulder_block.scad).
// Three drop-in pockets side by side. Each part prints flat; pockets open upward.
// Geometry is a housing for the servo bodies only: the axle bearings, horns, links and pelvis /
// torso interface are NOT drawn (undrawn structure in docs/SCALE.md).
include <dxl_servos.scad>

$fn = 48;
cluster_r = 4.0;   // plan-view corner radius

// Radiused block (plan corners), flat bottom.
module rblock(w, l, d, r) {
    hull() for (x = [r, w - r]) for (y = [r, l - r]) translate([x, y, 0]) cylinder(r=r, h=d);
}

// servos: list of [kind, label] with kind "xl" or "mx"
module servo_cluster(kinds) {
    dims = [for (k = kinds) k == "xl" ? [xl430_w, xl430_h, xl430_d] : [mx64_w, mx64_h, mx64_d]];
    pw = [for (s = dims) pocket_w(s[0])];
    ph = [for (s = dims) pocket_h(s[1])];
    maxh = max(ph);
    maxd = max([for (s = dims) s[2]]);
    xs = [for (i = [0 : len(kinds) - 1]) dxl_wall + (i == 0 ? 0 : sum_to(pw, i - 1) + i*dxl_wall)];
    W = sum_to(pw, len(kinds) - 1) + (len(kinds) + 1)*dxl_wall;
    L = maxh + 2*dxl_wall;
    D = maxd + 0.5 + dxl_wall;               // floor wall below the deepest pocket
    echo(str("cluster W=", W, " L=", L, " D=", D, " kinds=", kinds));
    difference() {
        rblock(W, L, D, cluster_r);
        for (i = [0 : len(kinds) - 1])
            translate([xs[i], dxl_wall, D - dims[i][2] - 0.5])
                dxl_pocket(dims[i][0], dims[i][1], dims[i][2]);
    }
}

function sum_to(v, i) = i < 0 ? 0 : v[i] + sum_to(v, i - 1);
