#include "arm_head.h"
#include <math.h>

namespace ArmHead {

PlanResult planMove(JointLimits::SizeIdx size, const JointZero::Table &zeros, uint8_t id, float goal_deg,
                    float current_deg, Move &out) {
    const ServoMap::ServoInfo *s = ServoMap::info(id);
    if (!s || s->line == ServoMap::LINE_CAN) return PLAN_BAD_ID;
    JointLimits::LimJoint lj;
    if (!JointLimits::limJointFor(s->joint, lj)) return PLAN_NO_LIMITS;
    // The legs' hip joints have rows here too, but the leg path is the IK path; arms and head are what this plans.
    if (!zeros.isCaptured(id)) return PLAN_UNCALIBRATED;
    if (!isfinite(goal_deg) || !isfinite(current_deg)) return PLAN_BAD_ANGLE;
    // The head and neck are CENTER: the left-side convention applies unchanged.
    const ServoMap::Side side = (s->side == ServoMap::SIDE_RIGHT) ? ServoMap::SIDE_RIGHT : ServoMap::SIDE_LEFT;
    bool clamped = false;
    const float g = JointLimits::clampGoal(size, lj, side, goal_deg, true, &clamped);
    uint16_t counts = 0;
    if (!zeros.degToCounts(id, g, counts)) return PLAN_RANGE;
    out.id = id;
    out.counts = counts;
    out.goal_deg = g;
    out.speed_frac = JointLimits::approachSpeedFrac(size, lj, side, current_deg, g, true);
    out.clamped = clamped;
    return PLAN_OK;
}

uint16_t speedUnits(ServoMap::Model, float) {
    return 1;   // no-load speeds TBD (see the header)
}

}  // namespace ArmHead
