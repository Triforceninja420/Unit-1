// Two CubeMars AK45-10 V3.0 knee actuators on one CAN bus (MIT mode), host-testable.
// - Commands: MIT position + velocity + feed-forward torque per knee (PM section 4.2), every control
//   period, with the joint limits (ROM 0-135 deg) and a torque bound: the position error the driver may
//   see is limited so that Kp*|e| + Kd*|v error| + |t_ff| stays under the knee's torque cap.
// - Torque cap = min(thermal derate cap, shed level x peak); the controlled lowering uses the peak.
// - Feedback: 0x29 status frames (position, speed, current, temperature, error), optional 0x2A.
// - Faults: feedback timeout (CAN loss), bus-off after the recovery attempt, failed sends, driver error
//   codes, read-back outside the ROM, over-temperature. Any fault while driving starts the controlled
//   lowering; so do the kill switch, a BMS trip and a power-loss trigger.
// - Lowering: stance to 90 deg at 30 deg/s, 2 s hold, 90 to 135 deg at 10 deg/s, then disable (cut);
//   the 15 s watchdog cuts regardless.
// - Rest windows: at the rest threshold both knees move to the stage-1 spring stance at a slow rate and
//   stay there until the winding estimate has cooled and the minimum rest time has passed.
// Design and sources: docs/overview/SYSTEMS_SPEC.md section 16; constants: knee_ak45_config.h.
#pragma once
#include <stdint.h>
#include "ak_can.h"
#include "knee_thermal.h"

class KneeCanPort {
public:
    virtual ~KneeCanPort() {}
    virtual bool send(const AkCan::Frame &f) = 0;     // false = not queued
    virtual bool receive(AkCan::Frame &f) = 0;        // false = nothing waiting (non-blocking)
    virtual bool busOff() = 0;
    virtual bool recover() = 0;                       // start bus-off recovery; false = not possible
};

struct KneeCalibration {
    bool   valid;
    float  zero_out_deg[2];   // actuator output angle (read-back degrees) at knee flexion 0, left / right
    int8_t dir[2];            // +1 or -1: sign from output degrees to knee flexion
};

enum KneeState : uint8_t { KNEE_OFF = 0, KNEE_RUN = 1, KNEE_REST = 2, KNEE_LOWERING = 3, KNEE_CUT = 4 };

enum KneeFault : uint16_t {
    KF_CAN_LOSS_L = 1u << 0, KF_CAN_LOSS_R = 1u << 1, KF_BUS_OFF = 1u << 2, KF_TX = 1u << 3,
    KF_MOTOR_L = 1u << 4, KF_MOTOR_R = 1u << 5, KF_OVERTEMP = 1u << 6, KF_ROM = 1u << 7
};

enum LowerCause : uint8_t {
    LOWER_NONE = 0, LOWER_KILL = 1, LOWER_BMS = 2, LOWER_POWER = 3, LOWER_FAULT = 4, LOWER_OPERATOR = 5
};

// Stage-2 spring release (GAIT_GAP_PROPOSAL section 15.4; B29). Craig: the release is allowed only in
// supported postures. The gate is fail-engaged: no drive = latched, flexion limited to 100 deg.
enum Stage2State : uint8_t { STAGE2_ARMED = 0, STAGE2_RELEASING = 1, STAGE2_RELEASED = 2 };

struct KneeInputs {
    float   cmd_deg[2];        // knee flexion targets, left / right
    float   tff_nm[2];         // feed-forward torque (gravity, spring compensation), knee frame
    bool    kill_switch;       // kill switch pressed (controlled stop, GAIT_GAP section 14.4)
    bool    bms_trip;          // TinyBMS reported a trip (the bank keeps the legs powered)
    bool    power_loss;        // bus-loss trigger from the power monitor (threshold: power job)
    uint8_t shed_level;        // battery current-limit shed level 0-3
    float   rest_stance_deg;   // stage-1 spring stance flexion for this size (rest hand-off target)
    bool    stage2_release_request;  // from the sit / kneel behaviour only (caller)
    bool    supported_posture;       // the weight is carried by the ground or the seat (seat / contact sensing, TBD)
    bool    stage2_gate_open;        // gate-open confirmation (sensor TBD)
    bool    stage2_seat_confirmed;   // ferrule seated on return (seat sensor TBD)
};

struct KneeTelemetry {
    bool    seen;              // any status frame since start
    uint32_t last_fb_ms;
    float   flex_deg;          // read-back knee flexion
    float   speed_dps;         // knee speed
    float   iq_a;
    float   ntc_c;             // driver-reported temperature (0x29 Data[6])
    float   winding_c;         // model estimate
    float   cap_nm;            // torque cap applied this period
    float   setpoint_deg;      // knee setpoint sent this period
    uint8_t last_error;        // last non-zero driver error code
    bool    disable_ack;
    uint8_t disable_sent;
};

class KneeAk45 {
public:
    explicit KneeAk45(KneeCanPort &port);
    void setCalibration(const KneeCalibration &c) { cal_ = c; }
    bool enable(uint32_t now_ms);                  // OFF -> RUN; needs calibration, fresh feedback, no faults
    void operatorDisable();                        // disable both drivers now (robot must be supported)
    void operatorLower(uint32_t now_ms);           // start the controlled lowering by command
    bool clearFaults();                            // only in OFF or CUT
    void update(uint32_t now_ms, const KneeInputs &in);   // updateCore() + the arm-payload interlock

    KneeState state() const { return state_; }
    uint16_t faults() const { return faults_; }
    LowerCause lowerCause() const { return cause_; }
    bool cutRequested() const { return state_ == KNEE_CUT; }   // drive the leg-branch cut output
    // Craig 2026-12-10 1:46 AM PT (replaces 12:23 AM PT): a CAN loss of one knee lowers both knees, in sync.
    bool singleKneeLowering(int i) const { return single_[i]; }
    bool liftActive(int i) const { return lift_active_[i]; }
    // Arm-payload interlock (Jade's call for Craig's review, 2026-12-10 12:58 AM PT; SYSTEMS_SPEC 16.7): true from the
    // start of any emergency lowering (every cause but the operator's) until it ends, and for a one-knee CAN-loss
    // lowering until its lifted window has run out. The arm code must pass its payload-lift request through
    // gateArmLift(), which sheds the lift while this is true, so the lifted knees and an arm payload lift never
    // draw current together (the 62.6-67.4 A coincidence at S, HD-S and M against the 60 A limit).
    bool armLiftBlocked() const { return arm_lift_blocked_; }
    Stage2State stage2State() const { return stage2_; }
    bool stage2ReleaseRefused() const { return release_refused_; }   // a request arrived outside a supported posture
    float flexionLimitDeg() const;                                   // 100 armed / releasing, 135 released   // power-loss lowering, lifted window (16.7)
    bool restActive() const { return state_ == KNEE_REST; }
    uint32_t restCount() const { return rest_.count(); }
    const KneeTelemetry &knee(int i) const { return t_[i]; }
    float lowerElapsedS(uint32_t now_ms) const { return (now_ms - lower_t0_) / 1000.0f; }
    // Profile setpoint of the lowering for a start angle and elapsed time (also used by the tests).
    static float lowerProfileDeg(float start_deg, float t_s, float *rate_dps);
    static float lowerProfileEndS(float start_deg);
    float busCurrentA(float bus_v) const;          // both knees, fallback estimate for the current limit

private:
    void drainRx(uint32_t now_ms);
    void checkFaults(uint32_t now_ms);
    void startLowering(uint32_t now_ms, LowerCause c);
    void sendMit(int i, float sp_deg, float v_dps, float kp, float kd, float tff, float cap, uint32_t now_ms);
    void sendDisable(int i);
    void updateStage2(const KneeInputs &in);
    void updateCore(uint32_t now_ms, const KneeInputs &in);
    void refreshArmLiftBlock(uint32_t now_ms);
    float loweringCap(int i, uint8_t shed_level, bool lift_allowed, uint32_t now_ms);
    bool fresh(int i, uint32_t now_ms) const;
    float knee2out(int i, float flex_deg) const;
    float out2knee(int i, float out_deg) const;
    uint8_t idOf(int i) const;

    KneeCanPort &port_;
    KneeCalibration cal_;
    KneeState state_;
    uint16_t faults_;
    LowerCause cause_;
    KneeTelemetry t_[2];
    KneeThermal::WindingModel model_[2];
    KneeThermal::RestScheduler rest_;
    float sp_[2];
    float out_deg_[2];      // raw read-back, actuator output degrees
    float out_rad_s_[2];    // actuator output speed
    bool  use_pos32_[2];
    float lower_start_[2];
    bool returning_[2];
    uint32_t lower_t0_;
    uint32_t last_update_ms_;
    bool have_update_;
    uint8_t tx_fail_;
    uint8_t recoveries_;
    bool  single_[2];          // both knees run the lowering profile in sync after a one-knee CAN loss (Craig 1:46 AM PT); no leg cut
    float single_start_[2];
    uint32_t single_t0_[2];
    bool  lift_active_[2];
    bool  lift_started_[2];
    uint32_t lift_t0_[2];
    Stage2State stage2_;
    bool  release_refused_;
    bool  arm_lift_blocked_;
};

// Payload-lift request of an arm (N*m at the shoulder, or any payload measure >= 0) passed through the interlock:
// 0 while a lifted-window lowering is active (the lift is blocked, or shed if it was already running), else the request.
static inline float gateArmLift(bool blocked, float requested) { return blocked ? 0.0f : requested; }
