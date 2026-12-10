// Unit-1: Hip servo block. Hip yaw XM430-W350 + hip roll XM540-W270 + hip pitch MX-64 (one side).
// Optimized variant and best parts (Craig-decided, 2026-12-09): the hip roll pocket is the XM540
// (3 mm deeper than the MX-64, so the stack grows from 129.5 to 132.5 mm) and the yaw pocket is the
// XM430 (same envelope as the XL430). Hole patterns not drawn (see dxl_servos.scad).
// Servo choice per joint (docs/overview/SCALE.md, docs/overview/SYSTEMS_SPEC.md):
//   - XL430 on yaw (gravity torque about the vertical axis is ~0 standing);
//   - MX-64 on roll and pitch (weight-bearing).
// Craig-approved (t327u, t331u): the XL430 / MX-64 split and the stacked layout
// (was 47.2 x 65.1 x 129.5 mm, 120.57 cm3 with the XL430 / MX-64 / MX-64 stack). Pocket sizes come from the ROBOTIS e-Manual
// envelope numbers in dxl_servos.scad. Axles, links and the pelvis interface are not drawn.
include <servo_cluster.scad>
servo_cluster(["xm430", "xm540", "mx"]);
