// Arm and head joint code: turns a joint angle goal into a safe servo command. For the shoulders (Dynamixel), elbows,
// forearm roll, wrists (STS), neck tilt and head yaw (STS) it (1) clamps the goal to the firmware soft limit of
// docs/mechanical/JOINT_STOPS.md section 3.4 for the robot's size, with the coupled limits of section 3.2 in every pose
// (conservative, see joint_limits.h), (2) caps the speed to 30 % of no-load in the last 10 deg before a limit, and
// (3) converts to counts through the zero table (joint_zero.h), refusing if the servo is not calibrated. It does not
// talk to a bus: the caller sends the Move with dxl2.h or sts_bus.h. The eyes, jaw, thumb opposition, hands and toes
// have no soft-limit row in JOINT_STOPS.md, so planMove() refuses them (PLAN_NO_LIMITS): TBD until their limits exist.
// Also here: the lip-sync hook (an interface only) and the arm-payload call into the knee interlock.
#pragma once
#include <stdint.h>
#include "joint_limits.h"
#include "joint_zero.h"
#include "knee_ak45.h"

namespace ArmHead {

enum PlanResult : uint8_t {
    PLAN_OK = 0,
    PLAN_BAD_ID,        // not one of the 73 IDs, or a CAN knee
    PLAN_NO_LIMITS,     // no soft-limit row for this joint (eyes, jaw, hands, toes, thumb opposition, ankle, knee)
    PLAN_UNCALIBRATED,  // no captured zero for this servo
    PLAN_BAD_ANGLE,     // NaN or infinite goal or current angle
    PLAN_RANGE          // the clamped goal does not fit 0..4095 counts around the zero (re-mount the horn)
};

struct Move {
    uint8_t  id;
    uint16_t counts;       // goal position to send
    float    goal_deg;     // goal after clamping
    float    speed_frac;   // fraction of the servo's no-load speed (1.0 outside the approach zone, 0.30 inside)
    bool     clamped;      // the requested goal was outside the soft range
};

PlanResult planMove(JointLimits::SizeIdx size, const JointZero::Table &zeros, uint8_t id, float goal_deg,
                    float current_deg, Move &out);

// Speed field for the bus layer. The no-load speed of each model at the robot's supply voltage is NOT in the repo
// (TBD: servo datasheets at 12 V / 6 V, docs/overview/SYSTEMS_SPEC.md section 11), so until it is filled in this returns the
// slowest non-zero unit (1) instead of 0, which both protocols read as "maximum speed". Safe, and deliberately slow.
// Dynamixel profile velocity unit is 0.229 rpm [doc: ROBOTIS e-Manual]; STS speed unit is steps/s [doc: hand_config.h].
uint16_t speedUnits(ServoMap::Model model, float frac);

// Arm payload lift through the knee interlock (SYSTEMS_SPEC 16.7, Jade's call for Craig's review, 12:58 AM PT): the
// arm code passes its payload-lift request here with knees.armLiftBlocked(); it is 0 while a lifted-window knee
// lowering is active. This is a call to the knee code's gateArmLift(), not a second copy of the rule.
inline float payloadLiftRequest(bool knee_lift_blocked, float requested) { return gateArmLift(knee_lift_blocked, requested); }

// ---- Lip-sync hook: INTERFACE ONLY. Nothing here moves the jaw. ----
// A speech or audio source calls onFrame() with the mouth opening; a jaw driver implements it. The jaw servo is ID 70
// (servo_map.h) and its closed and open counts are not measured (TBD, jaw design and bring-up), so there is no
// implementation but the null one.
struct LipSyncFrame {
    uint32_t t_ms;       // source timestamp
    float    jaw_open;   // 0 = closed, 1 = fully open
};

class LipSyncHook {
public:
    virtual ~LipSyncHook() {}
    virtual void onFrame(const LipSyncFrame &f) = 0;
    virtual void onSpeechEnd() = 0;                  // jaw returns to closed
};

class NullLipSync : public LipSyncHook {
public:
    NullLipSync() : frames_(0) {}
    void onFrame(const LipSyncFrame &) override { frames_++; }
    void onSpeechEnd() override {}
    uint32_t frames() const { return frames_; }
private:
    uint32_t frames_;
};

}  // namespace ArmHead
