// Joint soft limits, coupled limits and the approach-zone speed cap for the legs (non-knee), arms and head.
// Source: docs/mechanical/JOINT_STOPS.md section 3.4 (the generated block between its markers: degrees, sim sign convention for
// the LEFT side; the right side mirrors roll, yaw and deviation) and section 3.2 (the coupled limits, skin column).
// Hard stops are 5 deg beyond each soft limit (JOINT_STOPS.md). test/firmware/test_joint_limits.py parses the doc block and
// compares every number below, so a change to the doc fails CI until this table is regenerated.
// Pure C++; the knee is not in this table (the AK45-10 has its own limits in knee_ak45_config.h).
#pragma once
#include <stddef.h>
#include <stdint.h>
#include "servo_map.h"

namespace JointLimits {

enum SizeIdx : uint8_t { SZ_S = 0, SZ_HD_S = 1, SZ_M = 2, SZ_HD_M = 3, SZ_L = 4, SZ_HD = 5, SIZE_COUNT = 6 };

enum LimJoint : uint8_t {
    LJ_HIP_PITCH, LJ_HIP_ROLL, LJ_HIP_YAW, LJ_SHOULDER_ROLL, LJ_SHOULDER_PITCH, LJ_SHOULDER_YAW, LJ_ELBOW,
    LJ_FOREARM_ROLL, LJ_WRIST_FLEX, LJ_WRIST_DEV, LJ_NECK_TILT, LJ_HEAD_YAW, LJ_COUNT
};

// {min, max} per size, LEFT side (generated from JOINT_STOPS.md section 3.4).
static const float SOFT_DEG[LJ_COUNT][SIZE_COUNT][2] = {
    {{-103.0f, 30.0f}, {-96.0f, 30.0f}, {-101.0f, 30.0f}, {-92.5f, 30.0f}, {-98.0f, 30.0f}, {-91.0f, 30.0f}},  // HIP_PITCH
    {{-30.0f, 45.0f}, {-30.0f, 45.0f}, {-30.0f, 45.0f}, {-30.0f, 45.0f}, {-30.0f, 45.0f}, {-30.0f, 45.0f}},  // HIP_ROLL
    {{-45.0f, 45.0f}, {-45.0f, 45.0f}, {-45.0f, 45.0f}, {-45.0f, 45.0f}, {-45.0f, 45.0f}, {-45.0f, 45.0f}},  // HIP_YAW
    {{-40.0f, 180.0f}, {-40.0f, 180.0f}, {-40.0f, 180.0f}, {-40.0f, 180.0f}, {-40.0f, 180.0f}, {-40.0f, 180.0f}},  // SHOULDER_ROLL
    {{-180.0f, 60.0f}, {-180.0f, 60.0f}, {-180.0f, 60.0f}, {-180.0f, 60.0f}, {-180.0f, 60.0f}, {-180.0f, 60.0f}},  // SHOULDER_PITCH
    {{-70.0f, 90.0f}, {-70.0f, 90.0f}, {-70.0f, 90.0f}, {-70.0f, 90.0f}, {-70.0f, 90.0f}, {-70.0f, 90.0f}},  // SHOULDER_YAW
    {{-150.0f, 0.0f}, {-150.0f, 0.0f}, {-150.0f, 0.0f}, {-150.0f, 0.0f}, {-150.0f, 0.0f}, {-150.0f, 0.0f}},  // ELBOW
    {{-80.0f, 80.0f}, {-80.0f, 80.0f}, {-80.0f, 80.0f}, {-80.0f, 80.0f}, {-80.0f, 80.0f}, {-80.0f, 80.0f}},  // FOREARM_ROLL
    {{-80.0f, 70.0f}, {-80.0f, 70.0f}, {-80.0f, 70.0f}, {-80.0f, 70.0f}, {-80.0f, 70.0f}, {-80.0f, 70.0f}},  // WRIST_FLEX
    {{-30.0f, 20.0f}, {-30.0f, 20.0f}, {-30.0f, 20.0f}, {-30.0f, 20.0f}, {-30.0f, 20.0f}, {-30.0f, 20.0f}},  // WRIST_DEV
    {{-45.0f, 45.0f}, {-45.0f, 45.0f}, {-45.0f, 45.0f}, {-45.0f, 45.0f}, {-45.0f, 45.0f}, {-45.0f, 45.0f}},  // NECK_TILT
    {{-60.0f, 60.0f}, {-60.0f, 60.0f}, {-60.0f, 60.0f}, {-60.0f, 60.0f}, {-60.0f, 60.0f}, {-60.0f, 60.0f}},  // HEAD_YAW
};

// Ankle soft limits, LEFT side, sim sign convention (pitch + = plantarflexion; roll + = eversion for the left foot, the right mirrors
// roll). Same at all six sizes. Source: docs/mechanical/ANKLE_JOINT.md section 3 and bom/ankle_joint.py stops() (the ankle stops are drawn by
// cad/ankle_joint.scad, not by sim/joint_stops.py, so they are not rows of SOFT_DEG). Soft = bumper contact - 2 deg.
// Dorsiflexion soft limit 28 deg on the 30 deg contact stop: Craig 2026-12-10 6:31 AM PT (ankle pick A3; was 18 on 20).
// test/mechanical/test_ankle_joint.py checks these against bom/ankle_joint.py. Applying them in the leg command path is for the firmware owner.
constexpr float ANKLE_PITCH_SOFT_DEG[2] = {-28.0f, 48.0f};   // {dorsiflexion, plantarflexion}
constexpr float ANKLE_ROLL_SOFT_DEG[2] = {-33.0f, 13.0f};    // {inversion, eversion}, left foot

constexpr float APPROACH_ZONE_DEG = 10.0f;     // JOINT_STOPS.md SOFT_APPROACH_ZONE_DEG
constexpr float APPROACH_SPEED_FRAC = 0.30f;   // of the servo's no-load speed, SOFT_APPROACH_SPEED_FRAC
constexpr float HARD_STOP_BEYOND_SOFT_DEG = 5.0f;

// Coupled limits, skin column of JOINT_STOPS.md section 3.2 (the conservative one; the bare value is smaller).
// Hip adduction against the other (straight) leg: adduction is limited to this many degrees.
static const float COUPLED_HIP_ADDUCTION_DEG[SIZE_COUNT] = {9.0f, 9.8f, 12.5f, 13.0f, 15.5f, 14.5f};
// Shoulder minimum abduction to clear the torso / pelvis-bay side.
static const float COUPLED_SHOULDER_MIN_ABDUCTION_DEG[SIZE_COUNT] = {0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f};

// Joints whose right-side limits and commands are the negative of the left (JOINT_STOPS.md: "the right side mirrors
// roll, yaw and deviation").
inline bool mirroredOnRight(LimJoint j) {
    return j == LJ_HIP_ROLL || j == LJ_HIP_YAW || j == LJ_SHOULDER_ROLL || j == LJ_SHOULDER_YAW ||
           j == LJ_FOREARM_ROLL || j == LJ_WRIST_DEV;
}

// Map a servo-map joint to its limit row. false for joints with no soft-limit row (knee, ankle, toes, hand, eyes, jaw,
// thumb opposition): those are TBD or handled elsewhere.
inline bool limJointFor(ServoMap::Joint j, LimJoint &out) {
    switch (j) {
        case ServoMap::JOINT_HIP_PITCH: out = LJ_HIP_PITCH; return true;
        case ServoMap::JOINT_HIP_ROLL: out = LJ_HIP_ROLL; return true;
        case ServoMap::JOINT_HIP_YAW: out = LJ_HIP_YAW; return true;
        case ServoMap::JOINT_SHOULDER_ROLL: out = LJ_SHOULDER_ROLL; return true;
        case ServoMap::JOINT_SHOULDER_PITCH: out = LJ_SHOULDER_PITCH; return true;
        case ServoMap::JOINT_SHOULDER_YAW: out = LJ_SHOULDER_YAW; return true;
        case ServoMap::JOINT_ELBOW: out = LJ_ELBOW; return true;
        case ServoMap::JOINT_FOREARM_ROLL: out = LJ_FOREARM_ROLL; return true;
        case ServoMap::JOINT_WRIST_FLEX: out = LJ_WRIST_FLEX; return true;
        case ServoMap::JOINT_WRIST_DEV: out = LJ_WRIST_DEV; return true;
        case ServoMap::JOINT_NECK_TILT: out = LJ_NECK_TILT; return true;
        case ServoMap::JOINT_HEAD_YAW: out = LJ_HEAD_YAW; return true;
        default: return false;
    }
}

struct Range { float lo, hi; };

// Soft limits of one joint on one side, in that side's own command convention (right side already mirrored).
// With `coupled` true the hip-roll adduction side and the shoulder-roll abduction minimum are tightened to the
// skin-column coupled limits of section 3.2. Jade's call for Craig's review (conservative): the coupled limits are
// applied in every pose, because the pose dependence ("abducted or pitched clear first") is not measured (B35); this
// means the arm cannot hang at shoulder roll 0 and the hip cannot adduct past the coupled value even with the other
// leg out of the way.
Range softRange(SizeIdx size, LimJoint j, ServoMap::Side side, bool coupled);

// Clamp a goal angle (deg) to the soft range. `clamped` (optional) is set when the goal was changed.
float clampGoal(SizeIdx size, LimJoint j, ServoMap::Side side, float goal_deg, bool coupled, bool *clamped);

// Speed cap in the approach zone: 1.0 if the joint is outside the last APPROACH_ZONE_DEG before a soft limit or is
// moving away from it, APPROACH_SPEED_FRAC when the commanded motion (goal beyond current) heads for a soft limit that
// is within the zone of the current angle or of the goal. Fraction of the servo's no-load speed.
float approachSpeedFrac(SizeIdx size, LimJoint j, ServoMap::Side side, float current_deg, float goal_deg, bool coupled);

}  // namespace JointLimits
