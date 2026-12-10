// Unit-1: Shoulder servo block. Shoulder pitch MX-64 + roll MX-64 + yaw XM430-W350 (one side).
// Same caveats as hip_block.scad. Shoulder yaw is the XM430-W350-T (Craig-decided 2026-12-09, with two
// 12 V arm branches); its envelope equals the XL430's (28.5 x 46.5 x 34 mm), so the block size is unchanged.
// Shoulder pitch and roll stay MX-64AT (Craig-decided; an XM540 there is not a cost tradeoff: speed halves).
include <servo_cluster.scad>
servo_cluster(["mx", "mx", "xm430"]);
