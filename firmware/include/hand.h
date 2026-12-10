// Hand controller: basic grips, stop-on-contact with a torque cap per finger servo, and
// human-like finger motion (min-jerk trajectories, proximal-to-distal timing, staggered closing)
// for the 15 STS3032 finger servos of one hand on STS bus B. No hardware is added or changed.
// The class talks to the servos only through HandBus, so the host tests drive it with a simulated
// bus (test/firmware/hand_harness.cpp) and the firmware uses HandBusSts (hand_bus_sts.h).
// Design, sources, limits and bench procedures: docs/mechanical/HANDS.md.
#pragma once
#include <stdint.h>
#include "hand_config.h"
#include "hand_math.h"
#include "hand_grip.h"

struct HandJointFeedback {
    bool     valid;
    uint16_t position;     // counts, 0 to 4095
    int16_t  speed;        // signed, 0.732 rpm per unit
    int16_t  load;         // signed, 0.1 % duty
    uint8_t  voltage_dv;   // 0.1 V
    uint8_t  temp_c;
    uint8_t  status;       // servo status register bits
    bool     has_current;
    int16_t  current;      // signed, 6.5 mA per unit; meaningful only when has_current
};

class HandBus {
public:
    virtual ~HandBus() {}
    // One SYNC WRITE of [acceleration, goal position, goal time 0, goal speed] for `count` servos.
    virtual bool writeGoals(const uint8_t *ids, const uint16_t *counts, uint8_t count,
                            uint16_t speed_units, uint8_t acceleration) = 0;
    virtual bool writeTorqueLimit(uint8_t id, uint16_t permille) = 0;
    virtual bool writeTorqueEnable(uint8_t id, bool on) = 0;
    virtual bool readFeedback(uint8_t id, bool want_current, HandJointFeedback &fb) = 0;
};

struct HandCalibration {
    bool    valid;                                           // false until the bench values are loaded (B19)
    int16_t zero_count[HandConfig::NUM_JOINTS];              // servo count at joint angle 0 (extended)
    int8_t  dir[HandConfig::NUM_JOINTS];                     // +1 or -1: count direction of flexion
    float   spool_deg_per_joint_deg[HandConfig::NUM_JOINTS];
    int8_t  sheath_sign;                                     // 0 off, +1 / -1 once the sign is fixed on the bench (B4)
    int8_t  coupling_sign;                                   // 0 off, +1 / -1 once the sign is fixed on the bench (B19)
    uint16_t torque_cap_permille[HandConfig::NUM_JOINTS];    // per finger servo
    uint16_t hold_torque_permille[HandConfig::NUM_JOINTS];
    static HandCalibration designDefaults();                 // design estimates, valid = false
};

enum class HandState : uint8_t {
    TORQUE_OFF = 0,    // torque off, no commands sent
    IDLE,            // at an open or rest pose, nothing moving
    CLOSING,         // a closing grip is in progress
    HOLDING,         // grasp established: the required digits are in contact
    CLOSED_EMPTY,    // the closing grip finished without the required contacts (closed on nothing)
    OPENING,         // moving to an open or rest pose
    FAULT            // a joint reported a thermal, voltage, status or communication fault
};

enum class JointState : uint8_t { FREE = 0, CONTACT, FAULT };

constexpr uint8_t HAND_FAULT_TEMP    = 1;
constexpr uint8_t HAND_FAULT_VOLTAGE = 2;
constexpr uint8_t HAND_FAULT_COMM    = 4;
constexpr uint8_t HAND_FAULT_SERVO   = 8;

class HandController {
public:
    HandController(HandBus &bus, uint8_t first_id);

    void setCalibration(const HandCalibration &cal);
    const HandCalibration &calibration() const { return cal_; }
    void setSynergy(const HandMath::SynergyParams &s) { syn_ = s; }
    void setContactParams(const HandGrip::ContactParams &p) { contact_ = p; }
    void setUseCurrent(bool on) { use_current_ = on; }
    void setTorqueCap(int joint, uint16_t permille);        // clamped to HARD_TORQUE_CEILING_PERMILLE
    // Total bend (deg) of the tendon sheath path from the torso to the palm (shoulder pitch + elbow +
    // wrist), for the SHEATH_GAP_MM lost-motion compensation (firmware/NOTES.md). Inactive while
    // calibration().sheath_sign is 0.
    void setSheathBendDeg(float deg) { sheath_bend_deg_ = deg; }

    // Reads every joint, takes the present pose as the commanded pose, sets the torque caps and
    // turns torque on. Returns false (and stays TORQUE_OFF) if the calibration is not valid or any
    // joint does not answer.
    bool enable(uint32_t now_ms);
    void disable();                                          // torque off on all 15 servos
    // Plans and starts a grip. duration_s = 0 uses the default; the planner lengthens it when the
    // servo speed limit needs more time. Returns false when TORQUE_OFF or FAULT.
    bool commandGrip(HandGrip::GripType grip, uint32_t now_ms, float duration_s = 0.0f);
    // Call every LOOP_PERIOD_MS: polls feedback, stops joints on contact, advances the trajectories,
    // sends the goals and updates the state.
    void update(uint32_t now_ms);
    bool clearFaults(uint32_t now_ms);                       // re-enables faulted joints that now read normal

    HandState  state() const { return state_; }
    JointState jointState(int j) const { return jr_[j].st; }
    uint16_t   contactMask() const;                          // bit j = joint j in contact
    uint8_t    digitsInContact() const;                      // bit d = digit d has a joint in contact
    uint16_t   faultMask() const;                            // bit j = joint j faulted
    uint8_t    jointFaultBits(int j) const { return jr_[j].fault_bits; }
    float      commandedDeg(int j) const { return jr_[j].cmd_deg; }
    uint16_t   commandedCounts(int j) const { return jr_[j].cmd_counts; }
    float      lastPlanSeconds() const { return plan_s_; }
    // Joints 0-14 are the contiguous IDs first_id_ .. first_id_+14; joint 15 (thumb opposition) has
    // its own ID (72 left, 73 right), which is not contiguous with them.
    uint8_t    id(int j) const { return j >= HandConfig::NUM_BASE_JOINTS ? opp_id_ : (uint8_t)(first_id_ + j); }
    void       setOppositionId(uint8_t id) { opp_id_ = id; }

private:
    struct JointRuntime {
        JointState st;
        bool     traj_active;
        bool     closing;                 // this joint's current move increases flexion
        HandMath::Quintic traj;
        uint32_t t_start_ms;
        float    cmd_deg, vel, acc;
        uint16_t cmd_counts;
        HandGrip::ContactDetector det;
        uint32_t blank_until_ms;
        uint8_t  fail_count;
        uint8_t  fault_bits;
        uint16_t torque_written;          // last value sent to register 0x30 (0 = none yet)
        HandJointFeedback fb;
    };

    float    toCounts(int j, float joint_deg) const;          // spool command for a joint angle
    float    couplingDeg(int j) const;                        // distal-joint drag from the commanded proximal joints
    float    sheathSpoolDeg() const;
    float    countsToJointDeg(int j, uint16_t counts) const;
    void     evalTrajectories(uint32_t now_ms);
    void     sendGoals();
    void     setTorque(int j, uint16_t permille);
    uint16_t capFor(int j) const;
    void     pollFeedback(uint32_t now_ms);
    void     onFeedback(int j, uint32_t now_ms);
    void     updateState();
    void     faultJoint(int j, uint8_t bits);

    HandBus &bus_;
    uint8_t  first_id_;
    uint8_t  opp_id_;
    HandCalibration cal_;
    HandMath::SynergyParams syn_;
    HandGrip::ContactParams contact_;
    bool     use_current_;
    float    sheath_bend_deg_;
    HandState state_;
    HandGrip::GripType grip_;
    HandGrip::GripSpec spec_;
    float    plan_s_;
    uint8_t  poll_next_;
    JointRuntime jr_[HandConfig::NUM_JOINTS];
};
