// Unit-1: Hip servo block. Hip yaw XL430 + hip roll MX-64 + hip pitch MX-64 (one side).
// Servo choice per joint (docs/SCALE.md, docs/SYSTEMS_SPEC.md): XL430 on yaw (gravity torque about
// the vertical axis is ~0 standing); MX-64 on roll and pitch (weight-bearing). PROPOSED, needs
// Craig's sign-off on the XL430 / MX-64 split. Pocket sizes come from the ROBOTIS e-Manual envelope
// numbers in dxl_servos.scad. Axles, links and the pelvis interface are not drawn.
include <servo_cluster.scad>
servo_cluster(["xl", "mx", "mx"]);
