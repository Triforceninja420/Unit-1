// Unit-1: Shoulder servo block. Shoulder pitch MX-64 + roll MX-64 + yaw XL430 (one side).
// Same servo split and caveats as hip_block.scad (Craig-approved XL430 / MX-64 split, stacked layout).
include <servo_cluster.scad>
servo_cluster(["mx", "mx", "xl"]);
