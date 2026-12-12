// Two CubeMars AK45-10 V3.0 hip pitch actuators on the knee CAN bus (MIT mode), host-testable (OPEN_FLAGS E114 item 1).
// - Bus: the hips share the knees' TWAI bus (pins 13 / 14, 1 Mbps; Jade's call of 2026-12-11 9:59 PM PT). AkCanSplit reads the one
//   port and routes every upload frame by its driver ID (low byte of the CAN ID, PM 4.3.1): IDs 3 / 9 to the hips, all others
//   to the knees, so neither driver drops the other's feedback (KneeAk45::drainRx skips frames of other IDs).
// - Commands: MIT position + feed-forward torque per hip every control period. The goal is clamped to the per-size hip pitch soft
//   range of JointLimits (JOINT_STOPS.md section 3.4, LEFT-side sim sign, flexion negative; hip pitch is not mirrored), slewed,
//   and torque-bounded as the knee: Kp |e| + Kd |v error| + |t_ff| stays under the cap.
// - Cap = min(thermal derate cap, shed level x peak, CTRL_TORQUE_CAP_NM), with the knee's winding model and derate curve (same part).
// - Faults: feedback timeout (CAN loss), failed sends, driver error codes, read-back outside the soft range by more than
//   FB_SANE_MARGIN_DEG, over-temperature. A fault while driving puts both hips in DAMP and raises lowerRequested(), so the caller
//   starts the knees' controlled lowering. Bus-off is the knee driver's (it owns the one recovery attempt); for the hips it shows
//   up as a feedback timeout.
// - DAMP (Jade's call for Craig's review): MIT with Kp = 0, Kd = KD_DAMP, no feed-forward. The hips do not fight the knees'
//   controlled lowering; they only slow the trunk's fall into the sit. Entered on any hip fault, on the kill switch and while the
//   knees lower. The leg-branch cut (the knees' KNEE_CUT) disables both hips (disable frames until the 0x77 answer).
// Constants: hip_pitch_ak45_config.h. Bench bring-up: docs/BENCH_PROCEDURES.md B32 (knee CAN bring-up, the same steps for IDs 3 / 9).
#pragma once
#include <stdint.h>
#include "ak_can.h"
#include "knee_ak45.h"
#include "knee_thermal.h"
#include "joint_limits.h"

// One CAN port shared by the knee and hip drivers. Each view's receive() first moves every waiting frame of the real port into the
// view it belongs to (hip IDs to hips(), the rest to knees()), then hands out its own oldest frame. send() and busOff() pass through;
// only the knee view may start a bus-off recovery.
class AkCanSplit {
public:
    explicit AkCanSplit(KneeCanPort &bus);
    KneeCanPort &knees() { return knee_view_; }
    KneeCanPort &hips() { return hip_view_; }
    uint32_t dropped() const { return dropped_; }   // frames lost to a full view queue (oldest dropped first)
    static bool isHipId(uint8_t driver_id);

private:
    static const int QN = 32;
    struct Queue { AkCan::Frame f[QN]; int head; int n; };
    class View : public KneeCanPort {
    public:
        View(AkCanSplit &s, bool hip) : s_(s), hip_(hip) {}
        bool send(const AkCan::Frame &f) override { return s_.bus_.send(f); }
        bool receive(AkCan::Frame &f) override;
        bool busOff() override { return s_.bus_.busOff(); }
        bool recover() override { return hip_ ? false : s_.bus_.recover(); }
    private:
        AkCanSplit &s_;
        bool hip_;
    };
    void pump();
    void push(Queue &q, const AkCan::Frame &f);
    bool pop(Queue &q, AkCan::Frame &f);

    KneeCanPort &bus_;
    Queue knee_q_, hip_q_;
    uint32_t dropped_;
    View knee_view_, hip_view_;
};

struct HipPitchCalibration {
    bool   valid;
    float  zero_out_deg[2];   // actuator output angle (read-back degrees) at hip pitch 0 (sim convention), left / right
    int8_t dir[2];            // +1 or -1: sign from output degrees to hip pitch degrees (sim convention, flexion negative)
};

enum HipState : uint8_t { HIP_OFF = 0, HIP_RUN = 1, HIP_DAMP = 2, HIP_CUT = 3 };

enum HipFault : uint16_t {
    HF_CAN_LOSS_L = 1u << 0, HF_CAN_LOSS_R = 1u << 1, HF_TX = 1u << 3,
    HF_MOTOR_L = 1u << 4, HF_MOTOR_R = 1u << 5, HF_OVERTEMP = 1u << 6, HF_ROM = 1u << 7
};

struct HipInputs {
    float   cmd_deg[2];      // hip pitch goals, left / right, sim convention (JOINT_STOPS.md 3.4: flexion negative)
    float   tff_nm[2];       // feed-forward torque, joint frame (gravity: TBD, sim)
    uint8_t shed_level;      // battery current-limit shed level 0-3 (the knees' factors)
    bool    kill_switch;     // kill switch pressed: DAMP
    bool    knee_lowering;   // the knees run a controlled lowering (KNEE_LOWERING): DAMP
    bool    leg_cut;         // the leg branch is cut (KNEE_CUT): disable
};

struct HipTelemetry {
    bool    seen;
    uint32_t last_fb_ms;
    float   pitch_deg;       // read-back hip pitch, sim convention
    float   speed_dps;
    float   iq_a;
    float   ntc_c;
    float   winding_c;
    float   cap_nm;
    float   setpoint_deg;
    bool    goal_clamped;    // this period's goal was outside the soft range
    uint8_t last_error;
    bool    disable_ack;
    uint8_t disable_sent;
};

class HipPitchAk45 {
public:
    HipPitchAk45(KneeCanPort &port, JointLimits::SizeIdx size);
    void setCalibration(const HipPitchCalibration &c) { cal_ = c; }
    bool enable(uint32_t now_ms);            // OFF -> RUN: needs calibration, fresh feedback from both, read-back in range, no faults
    void operatorDisable();                  // both disabled now (robot supported)
    bool clearFaults();                      // only in OFF or CUT
    void update(uint32_t now_ms, const HipInputs &in);

    HipState state() const { return state_; }
    uint16_t faults() const { return faults_; }
    bool lowerRequested() const { return lower_req_; }   // a hip fault while driving: the caller starts the knees' lowering
    const HipTelemetry &hip(int i) const { return t_[i]; }
    JointLimits::Range softRange() const;    // the hip pitch soft range of this size (same on both sides)
    float busCurrentA(float bus_v) const;    // both hips, fallback estimate for the current limit

private:
    void drainRx(uint32_t now_ms);
    void checkFaults(uint32_t now_ms);
    void sendMit(int i, float sp_deg, float kp, float kd, float tff, float cap, uint32_t now_ms);
    void sendDisable(int i);
    bool fresh(int i, uint32_t now_ms) const;
    float hip2out(int i, float deg) const;
    float out2hip(int i, float out_deg) const;
    uint8_t idOf(int i) const;
    float cap(int i, uint8_t shed_level) const;

    KneeCanPort &port_;
    JointLimits::SizeIdx size_;
    HipPitchCalibration cal_;
    HipState state_;
    uint16_t faults_;
    bool lower_req_;
    HipTelemetry t_[2];
    KneeThermal::WindingModel model_[2];
    float sp_[2];
    float out_deg_[2];
    float out_rad_s_[2];
    bool  use_pos32_[2];
    uint32_t last_update_ms_;
    bool have_update_;
    uint8_t tx_fail_;
};
