// C ABI over joint_limits for test/firmware/test_joint_limits.py.
#include "joint_limits.h"
#include <string.h>

extern "C" {

// ---- joint limits ----
void l_range(int size, int j, int side, int coupled, float *out) {
    JointLimits::Range r = JointLimits::softRange((JointLimits::SizeIdx)size, (JointLimits::LimJoint)j, (ServoMap::Side)side, coupled != 0);
    out[0] = r.lo; out[1] = r.hi;
}
float l_clamp(int size, int j, int side, float g, int coupled, int *clamped) {
    bool c = false; float v = JointLimits::clampGoal((JointLimits::SizeIdx)size, (JointLimits::LimJoint)j, (ServoMap::Side)side, g, coupled != 0, &c);
    *clamped = c; return v;
}
float l_approach(int size, int j, int side, float cur, float goal, int coupled) {
    return JointLimits::approachSpeedFrac((JointLimits::SizeIdx)size, (JointLimits::LimJoint)j, (ServoMap::Side)side, cur, goal, coupled != 0);
}
float l_soft(int j, int size, int k) { return JointLimits::SOFT_DEG[j][size][k]; }
float l_coupled(int which, int size) { return which == 0 ? JointLimits::COUPLED_HIP_ADDUCTION_DEG[size] : JointLimits::COUPLED_SHOULDER_MIN_ABDUCTION_DEG[size]; }
float l_yaw_in(int size, float pitch) { return JointLimits::hipYawToeInLimitDeg((JointLimits::SizeIdx)size, pitch); }
float l_yaw_out(int size, float pitch) { return JointLimits::hipYawToeOutLimitDeg((JointLimits::SizeIdx)size, pitch); }
void l_yaw_range(int size, int side, float pitch, float *out) {
    JointLimits::Range r = JointLimits::hipYawRange((JointLimits::SizeIdx)size, (ServoMap::Side)side, pitch);
    out[0] = r.lo; out[1] = r.hi;
}
float l_yaw_clamp(int size, int side, float pitch, float g, int *clamped) {
    bool c = false; float v = JointLimits::clampHipYaw((JointLimits::SizeIdx)size, (ServoMap::Side)side, pitch, g, &c);
    *clamped = c; return v;
}
int l_joint_for(int servo_joint) { JointLimits::LimJoint j; return JointLimits::limJointFor((ServoMap::Joint)servo_joint, j) ? (int)j : -1; }


}  // extern "C"
