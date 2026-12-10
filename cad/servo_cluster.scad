// Unit-1: 3-DoF servo cluster block (shared by hip_block.scad and shoulder_block.scad).
// Three pockets stacked in Z, open at the +Y end.
// Geometry is a housing for the servo bodies only: the axle bearings, horns, links and pelvis /
// torso interface are NOT drawn (undrawn structure in docs/overview/SCALE.md).
include <dxl_servos.scad>

$fn = 48;
cluster_r = 4.0;   // plan-view corner radius

// Radiused block (plan corners), flat bottom.
module rblock(w, l, d, r) {
    hull() for (x = [r, w - r]) for (y = [r, l - r]) translate([x, y, 0]) cylinder(r=r, h=d);
}

// servos: list of kinds, "xl", "xm430", "xm540" or "mx". Stacked layout (Craig-approved t331u, replaces the side-by-side block of
// commit G): the pockets stack vertically in Z; each servo slides in along Y from the +Y end and a cover plate
// (not drawn) closes it. 47.2 mm wide instead of 123.9 mm (docs/overview/SCALE.md, "Hip and shoulder block width").
module servo_cluster(kinds) {
    // kinds: "xl" (XL430), "xm430" (XM430-W350, same envelope as the XL430), "xm540" (XM540-W270; the XH540-W150 knee has the same body), "mx" (MX-64)
    dims = [for (k = kinds) k == "xl" ? [xl430_w, xl430_h, xl430_d]
                           : k == "xm430" ? [xm430_w, xm430_h, xm430_d]
                           : k == "xm540" ? [xm540_w, xm540_h, xm540_d]
                           : [mx64_w, mx64_h, mx64_d]];
    maxw = max([for (d = dims) pocket_w(d[0])]);
    maxh = max([for (d = dims) pocket_h(d[1])]);
    dz = [for (d = dims) d[2] + 0.5];
    zs = [for (i = [0 : len(kinds) - 1]) dxl_wall + (i == 0 ? 0 : sum_to(dz, i - 1) + i*dxl_wall)];
    W = maxw + 2*dxl_wall;
    L = maxh + dxl_wall;
    D = sum_to(dz, len(kinds) - 1) + (len(kinds) + 1)*dxl_wall;
    echo(str("cluster W=", W, " L=", L, " D=", D, " kinds=", kinds));
    difference() {
        rblock(W, L, D, cluster_r);
        for (i = [0 : len(kinds) - 1])
            translate([(W - pocket_w(dims[i][0]))/2, dxl_wall, zs[i]])
                cube([pocket_w(dims[i][0]), maxh + 1, dz[i]]);
    }
}

function sum_to(v, i) = i < 0 ? 0 : v[i] + sum_to(v, i - 1);
