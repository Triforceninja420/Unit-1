#include "joint_limits.h"
#include <math.h>

namespace JointLimits {

Range softRange(SizeIdx size, LimJoint j, ServoMap::Side side, bool coupled) {
    if ((unsigned)j >= LJ_COUNT || (unsigned)size >= SIZE_COUNT) { const Range none = {0.0f, 0.0f}; return none; }   // bad index: no motion allowed
    Range r = {SOFT_DEG[j][size][0], SOFT_DEG[j][size][1]};
    if (coupled) {
        // Left-side convention first: hip roll adduction is negative, shoulder roll abduction is positive.
        if (j == LJ_HIP_ROLL && r.lo < -COUPLED_HIP_ADDUCTION_DEG[size]) r.lo = -COUPLED_HIP_ADDUCTION_DEG[size];
        if (j == LJ_SHOULDER_ROLL && r.lo < COUPLED_SHOULDER_MIN_ABDUCTION_DEG[size]) r.lo = COUPLED_SHOULDER_MIN_ABDUCTION_DEG[size];
    }
    if (side == ServoMap::SIDE_RIGHT && mirroredOnRight(j)) {
        const Range m = {-r.hi, -r.lo};
        return m;
    }
    return r;
}

float clampGoal(SizeIdx size, LimJoint j, ServoMap::Side side, float goal_deg, bool coupled, bool *clamped) {
    const Range r = softRange(size, j, side, coupled);
    float g = goal_deg;
    if (isnan(g)) g = (r.lo <= 0.0f && r.hi >= 0.0f) ? 0.0f : (r.lo + r.hi) * 0.5f;   // a NaN goal goes to zero (or the range middle), never to a limit
    if (g < r.lo) g = r.lo;
    if (g > r.hi) g = r.hi;
    if (clamped) *clamped = (g != goal_deg);
    return g;
}

float approachSpeedFrac(SizeIdx size, LimJoint j, ServoMap::Side side, float current_deg, float goal_deg, bool coupled) {
    const Range r = softRange(size, j, side, coupled);
    const float dir = goal_deg - current_deg;
    if (dir > 0.0f && (r.hi - current_deg) <= APPROACH_ZONE_DEG) return APPROACH_SPEED_FRAC;
    if (dir < 0.0f && (current_deg - r.lo) <= APPROACH_ZONE_DEG) return APPROACH_SPEED_FRAC;
    return 1.0f;
}

}  // namespace JointLimits
