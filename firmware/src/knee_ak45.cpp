// Two AK45-10 V3.0 knees over CAN (MIT mode): commands, feedback, faults, thermal derate, rest windows,
// shedding and the controlled lowering. See include/knee_ak45.h and docs/overview/SYSTEMS_SPEC.md section 16.
#include "knee_ak45.h"
#include "knee_ak45_config.h"
#include <math.h>

namespace C = KneeAk45Config;

static const float DEG2RAD = 0.017453292519943295f;
static const float RAD2DEG = 57.29577951308232f;

static float clampf(float x, float lo, float hi) { return x < lo ? lo : (x > hi ? hi : x); }
static float romClamp(float d) { return clampf(d, C::KNEE_ROM_MIN_DEG, C::KNEE_ROM_MAX_DEG); }
static float slew(float from, float to, float max_step) {
    if (to > from + max_step) return from + max_step;
    if (to < from - max_step) return from - max_step;
    return to;
}

static const KneeThermal::ModelParams kModel = { C::CURRENT_RATED_A, C::TH_DT_RATED_K, C::TH_TAU_S };
static const KneeThermal::DerateParams kDerate = {
    C::TH_DERATE_START_C, C::TH_RATED_C, C::TH_FLOOR_C,
    C::TORQUE_PEAK_NM, C::TORQUE_RATED_NM, C::TORQUE_FLOOR_NM };

KneeAk45::KneeAk45(KneeCanPort &port)
    : port_(port), state_(KNEE_OFF), faults_(0), cause_(LOWER_NONE),
      model_{KneeThermal::WindingModel(kModel), KneeThermal::WindingModel(kModel)},
      rest_(C::TH_REST_ENTER_C, C::TH_REST_EXIT_C, C::REST_MIN_MS),
      lower_t0_(0), last_update_ms_(0), have_update_(false), tx_fail_(0), recoveries_(0),
      single_{false, false}, single_start_{0.0f, 0.0f}, single_t0_{0, 0},
      lift_active_{false, false}, lift_started_{false, false}, lift_t0_{0, 0},
      stage2_(STAGE2_ARMED), release_refused_(false), arm_lift_blocked_(false) {
    cal_.valid = false;
    for (int i = 0; i < 2; i++) {
        cal_.zero_out_deg[i] = 0.0f;
        cal_.dir[i] = 1;
        KneeTelemetry &t = t_[i];
        t.seen = false; t.last_fb_ms = 0; t.flex_deg = 0.0f; t.speed_dps = 0.0f; t.iq_a = 0.0f;
        t.ntc_c = 0.0f; t.winding_c = 0.0f; t.cap_nm = 0.0f; t.setpoint_deg = 0.0f; t.last_error = 0;
        t.disable_ack = false; t.disable_sent = 0;
        sp_[i] = 0.0f; lower_start_[i] = 0.0f; returning_[i] = false;
        out_deg_[i] = 0.0f; out_rad_s_[i] = 0.0f; use_pos32_[i] = false;
    }
}

uint8_t KneeAk45::idOf(int i) const { return i == 0 ? C::CAN_ID_LEFT : C::CAN_ID_RIGHT; }

float KneeAk45::knee2out(int i, float flex) const {
    return cal_.zero_out_deg[i] + (float)cal_.dir[i] * flex * C::OUTPUT_PER_KNEE_DEG;
}
float KneeAk45::out2knee(int i, float out) const {
    return (float)cal_.dir[i] * (out - cal_.zero_out_deg[i]) / C::OUTPUT_PER_KNEE_DEG;
}

bool KneeAk45::fresh(int i, uint32_t now_ms) const {
    return t_[i].seen && (uint32_t)(now_ms - t_[i].last_fb_ms) <= C::FB_TIMEOUT_MS;
}

float KneeAk45::lowerProfileEndS(float s) {
    s = romClamp(s);
    float mid = s > C::LOWER_MID_DEG ? s : C::LOWER_MID_DEG;
    float t1 = s < C::LOWER_MID_DEG ? (C::LOWER_MID_DEG - s) / C::LOWER_RATE1_DPS : 0.0f;
    return t1 + C::LOWER_HOLD_MS / 1000.0f + (C::LOWER_END_DEG - mid) / C::LOWER_RATE2_DPS;
}

float KneeAk45::lowerProfileDeg(float s, float t, float *rate) {
    s = romClamp(s);
    float mid = s > C::LOWER_MID_DEG ? s : C::LOWER_MID_DEG;
    float t1 = s < C::LOWER_MID_DEG ? (C::LOWER_MID_DEG - s) / C::LOWER_RATE1_DPS : 0.0f;
    float th = t1 + C::LOWER_HOLD_MS / 1000.0f;
    float t2 = th + (C::LOWER_END_DEG - mid) / C::LOWER_RATE2_DPS;
    float r = 0.0f, d;
    if (t < 0.0f) t = 0.0f;
    if (t < t1)      { r = C::LOWER_RATE1_DPS; d = s + r * t; }
    else if (t < th) { d = mid; }
    else if (t < t2) { r = C::LOWER_RATE2_DPS; d = mid + r * (t - th); }
    else             { d = C::LOWER_END_DEG; }
    if (rate) *rate = r;
    return d;
}

void KneeAk45::drainRx(uint32_t now_ms) {
    AkCan::Frame f;
    for (int n = 0; n < 32 && port_.receive(f); n++) {
        AkCan::Feedback fb;
        fb.disable_ack = false; fb.error = 0;
        AkCan::ParseKind k = AkCan::parse(f, fb);
        if (k == AkCan::PARSE_NONE || k == AkCan::PARSE_START) continue;
        int i = (fb.driver_id == C::CAN_ID_LEFT) ? 0 : (fb.driver_id == C::CAN_ID_RIGHT ? 1 : -1);
        if (i < 0) continue;
        KneeTelemetry &t = t_[i];
        if (k == AkCan::PARSE_POS32) {
            use_pos32_[i] = true;
            out_deg_[i] = fb.pos32_deg;
            t.flex_deg = out2knee(i, out_deg_[i]);
            continue;
        }
        if (!use_pos32_[i]) out_deg_[i] = fb.pos_deg;
        float out_rpm = AkCan::outputRpm(fb.speed_erpm, C::POLE_PAIRS, C::GEAR_RATIO);
        out_rad_s_[i] = out_rpm * 2.0f * 3.14159265f / 60.0f;
        t.flex_deg = out2knee(i, out_deg_[i]);
        t.speed_dps = (float)cal_.dir[i] * out_rpm * 6.0f / C::OUTPUT_PER_KNEE_DEG;
        t.iq_a = fb.current_a;
        t.ntc_c = (float)fb.temp_c;
        t.seen = true;
        t.last_fb_ms = now_ms;
        if (fb.disable_ack) t.disable_ack = true;
        if (fb.error != AkCan::ERR_NONE) {
            t.last_error = fb.error;
            faults_ |= (i == 0) ? KF_MOTOR_L : KF_MOTOR_R;
        }
    }
}

void KneeAk45::checkFaults(uint32_t now_ms) {
    for (int i = 0; i < 2; i++) {
        if (!fresh(i, now_ms)) {
            faults_ |= (i == 0) ? KF_CAN_LOSS_L : KF_CAN_LOSS_R;
            continue;
        }
        float fl = t_[i].flex_deg;
        if (fl < C::FB_SANE_MIN_DEG || fl > C::FB_SANE_MAX_DEG) faults_ |= KF_ROM;
        if (t_[i].ntc_c >= C::TH_FAULT_C) faults_ |= KF_OVERTEMP;   // NTC basis (KNEE_THERMAL.md)
    }
}

void KneeAk45::sendMit(int i, float sp, float v_dps, float kp, float kd, float tff, float cap, uint32_t now_ms) {
    sp = romClamp(sp);
    tff = clampf(tff, -cap, cap);
    float dir = (float)cal_.dir[i];
    float p_des = knee2out(i, sp) * DEG2RAD;
    float v_des = dir * v_dps * C::OUTPUT_PER_KNEE_DEG * DEG2RAD;
    float t_out = dir * tff / C::OUTPUT_PER_KNEE_DEG;
    if (fresh(i, now_ms) && kp > 0.0f) {
        float p_meas = out_deg_[i] * DEG2RAD;
        float allowed = cap - fabsf(tff) - kd * fabsf(v_des - out_rad_s_[i]);
        if (allowed < 0.0f) allowed = 0.0f;
        float w = allowed / kp;
        p_des = clampf(p_des, p_meas - w, p_meas + w);
    }
    AkCan::Frame f;
    AkCan::packMit(f, idOf(i), C::MIT, p_des, v_des, kp, kd, t_out);
    if (port_.send(f)) {
        tx_fail_ = 0;
    } else if (++tx_fail_ >= C::TX_FAIL_LIMIT) {
        faults_ |= KF_TX;
    }
    t_[i].setpoint_deg = out2knee(i, p_des * RAD2DEG);
    t_[i].cap_nm = cap;
}

void KneeAk45::sendDisable(int i) {
    AkCan::Frame f;
    AkCan::packDisable(f, idOf(i));
    port_.send(f);
    t_[i].disable_sent++;
}

// Torque cap of a knee that is running the lowering profile. Craig 2026-12-10 12:13 AM PT: the heat
// throttle and the shed cap stay active. Craig 2026-12-10 12:23 AM PT: in the power-loss lowering,
// both are lifted (cap = LIFT_MAX_NM = the 7 N*m peak) from the profile setpoint LIFT_START_DEG for at
// most LIFT_TIME_CAP_MS (bounds: Jade's call for Craig's review, SYSTEMS_SPEC 16.7). Craig 2026-12-10
// 12:42 AM PT: the lift now applies to every lowering (power loss, kill, BMS trip, any fault including
// over-temperature and a one-knee CAN loss). The operator-requested lowering keeps the caps (Jade's call:
// it is a planned stop, not an emergency, so there is no reason to run past the heat and current limits).
float KneeAk45::loweringCap(int i, uint8_t shed_level, bool lift_allowed, uint32_t now_ms) {
    float th_cap = KneeThermal::thermalCapNm(t_[i].winding_c, kDerate);
    float cap = KneeThermal::kneeCapNm(th_cap, shed_level, C::SHED_LEG_FACTOR, C::SHED_LEG_FLOOR,
                                       C::TORQUE_PEAK_NM);
    lift_active_[i] = false;
    if (lift_allowed && sp_[i] >= C::LIFT_START_DEG) {
        if (!lift_started_[i]) { lift_started_[i] = true; lift_t0_[i] = now_ms; }
        if ((uint32_t)(now_ms - lift_t0_[i]) < C::LIFT_TIME_CAP_MS) {
            cap = C::LIFT_MAX_NM;
            lift_active_[i] = true;
        }
    }
    return cap;
}

void KneeAk45::startLowering(uint32_t now_ms, LowerCause c) {
    state_ = KNEE_LOWERING;
    cause_ = c;
    lower_t0_ = now_ms;
    single_[0] = single_[1] = false;
    for (int i = 0; i < 2; i++) lower_start_[i] = fresh(i, now_ms) ? romClamp(t_[i].flex_deg) : romClamp(sp_[i]);
}

bool KneeAk45::enable(uint32_t now_ms) {
    if (state_ != KNEE_OFF || !cal_.valid || faults_ != 0) return false;
    for (int i = 0; i < 2; i++) {
        if (!fresh(i, now_ms)) return false;
        float fl = t_[i].flex_deg;
        if (fl < C::FB_SANE_MIN_DEG || fl > C::FB_SANE_MAX_DEG) return false;
    }
    for (int i = 0; i < 2; i++) { sp_[i] = romClamp(t_[i].flex_deg); returning_[i] = false; }
    rest_.reset();
    state_ = KNEE_RUN;
    return true;
}

void KneeAk45::operatorDisable() {
    for (int i = 0; i < 2; i++) sendDisable(i);
    state_ = KNEE_OFF;
}

void KneeAk45::operatorLower(uint32_t now_ms) {
    if (state_ == KNEE_RUN || state_ == KNEE_REST) startLowering(now_ms, LOWER_OPERATOR);
}

bool KneeAk45::clearFaults() {
    if (state_ != KNEE_OFF && state_ != KNEE_CUT) return false;
    faults_ = 0; cause_ = LOWER_NONE; tx_fail_ = 0; recoveries_ = 0;
    for (int i = 0; i < 2; i++) { single_[i] = false; lift_active_[i] = false; lift_started_[i] = false; }
    for (int i = 0; i < 2; i++) { t_[i].last_error = 0; t_[i].disable_ack = false; t_[i].disable_sent = 0; }
    state_ = KNEE_OFF;
    return true;
}

void KneeAk45::refreshArmLiftBlock(uint32_t now_ms) {
    bool b = (state_ == KNEE_LOWERING && cause_ != LOWER_OPERATOR);
    for (int i = 0; i < 2; i++) {
        if (lift_active_[i]) b = true;
        if (single_[i] && !(lift_started_[i] && (uint32_t)(now_ms - lift_t0_[i]) >= C::LIFT_TIME_CAP_MS)) b = true;
    }
    arm_lift_blocked_ = b;
}

void KneeAk45::update(uint32_t now_ms, const KneeInputs &in) {
    updateCore(now_ms, in);
    refreshArmLiftBlock(now_ms);
}

void KneeAk45::updateCore(uint32_t now_ms, const KneeInputs &in) {
    float dt = have_update_ ? (float)(uint32_t)(now_ms - last_update_ms_) / 1000.0f : 0.0f;
    last_update_ms_ = now_ms;
    have_update_ = true;

    drainRx(now_ms);

    if (port_.busOff()) {
        if (recoveries_ < C::BUS_OFF_RECOVERIES && port_.recover()) recoveries_++;
        else faults_ |= KF_BUS_OFF;
    }

    for (int i = 0; i < 2; i++) {
        if (!t_[i].seen) continue;
        model_[i].update(t_[i].iq_a, dt);
        t_[i].winding_c = model_[i].windingC(t_[i].ntc_c);
    }

    bool driving = (state_ == KNEE_RUN || state_ == KNEE_REST || state_ == KNEE_LOWERING);
    if (driving) checkFaults(now_ms);

    updateStage2(in);

    // Craig 2026-12-10 1:46 AM PT (replaces 12:23 AM PT "only the silent knee lowers"): a CAN loss of one knee
    // lowers BOTH knees, in sync, so the robot does not list to the lowered side. Both knees run the same
    // controlled lowering profile from the same start time and the same start angle: the larger of the two
    // knees' angles (the healthy knee's read-back, the silent knee's last setpoint), so neither is commanded to
    // extend and both setpoints are equal from the first step (Jade's call for Craig's review on the choice of the
    // larger angle). The lifted window is the one of every non-operator lowering (loweringCap lift_allowed = true),
    // and the arm-lift interlock stays active while either knee runs it. No leg-branch cut comes from it (as before).
    // Both knees silent, bus-off or any other fault still lowers both through startLowering().
    const uint16_t can_bits = KF_CAN_LOSS_L | KF_CAN_LOSS_R;
    const uint16_t can_f = faults_ & can_bits;
    const bool one_can = (can_f == KF_CAN_LOSS_L) || (can_f == KF_CAN_LOSS_R);

    if (state_ == KNEE_RUN || state_ == KNEE_REST) {
        if (in.kill_switch)       startLowering(now_ms, LOWER_KILL);
        else if (in.bms_trip)     startLowering(now_ms, LOWER_BMS);
        else if (in.power_loss)   startLowering(now_ms, LOWER_POWER);
        else if (faults_ & ~can_bits) startLowering(now_ms, LOWER_FAULT);
        else if (can_f == can_bits)   startLowering(now_ms, LOWER_FAULT);
        else if (one_can) {
            if (!single_[0] && !single_[1]) {
                float st[2];
                for (int i = 0; i < 2; i++)
                    st[i] = fresh(i, now_ms) ? romClamp(t_[i].flex_deg) : romClamp(sp_[i]);
                const float common = st[0] > st[1] ? st[0] : st[1];
                for (int i = 0; i < 2; i++) {
                    single_[i] = true;
                    single_t0_[i] = now_ms;
                    single_start_[i] = common;
                }
            }
        }
    }

    if (state_ == KNEE_RUN || state_ == KNEE_REST) {
        float hot = -1000.0f;
        for (int i = 0; i < 2; i++) if (t_[i].seen && t_[i].ntc_c > hot) hot = t_[i].ntc_c;   // NTC basis
        bool rest = rest_.update(hot, now_ms);
        if (state_ == KNEE_RUN && rest) state_ = KNEE_REST;
        else if (state_ == KNEE_REST && !rest) {
            state_ = KNEE_RUN;
            returning_[0] = returning_[1] = true;
        }
        for (int i = 0; i < 2; i++) {
            if (single_[i]) {
                uint32_t el = (uint32_t)(now_ms - single_t0_[i]);
                float rate = 0.0f;
                sp_[i] = lowerProfileDeg(single_start_[i], el / 1000.0f, &rate);
                sendMit(i, sp_[i], rate, C::KP_LOWER, C::KD_LOWER, in.tff_nm[i], loweringCap(i, in.shed_level, true, now_ms), now_ms);
                float end_s = lowerProfileEndS(single_start_[i]);
                if ((el / 1000.0f >= end_s + C::LOWER_DONE_GRACE_MS / 1000.0f || el >= C::LOWER_WATCHDOG_MS) &&
                    !t_[i].disable_ack && t_[i].disable_sent < C::DISABLE_RETRIES)
                    sendDisable(i);
                continue;
            }
            float target, rate;
            if (state_ == KNEE_REST) {
                target = romClamp(in.rest_stance_deg);
                rate = C::REST_HANDOFF_DPS;
            } else {
                target = romClamp(in.cmd_deg[i]);
                rate = returning_[i] ? C::REST_HANDOFF_DPS : C::CMD_SLEW_DPS;
            }
            if (target > flexionLimitDeg()) target = flexionLimitDeg();   // stage-2 gate armed: 100 deg
            sp_[i] = slew(sp_[i], target, rate * dt);
            if (returning_[i] && fabsf(sp_[i] - target) < 0.5f) returning_[i] = false;
            float th_cap = KneeThermal::thermalCapNm(t_[i].winding_c, kDerate);
            float cap = KneeThermal::kneeCapNm(th_cap, in.shed_level, C::SHED_LEG_FACTOR, C::SHED_LEG_FLOOR,
                                               C::TORQUE_PEAK_NM);
            sendMit(i, sp_[i], 0.0f, C::KP_RUN, C::KD_RUN, in.tff_nm[i], cap, now_ms);
        }
        return;
    }

    if (state_ == KNEE_LOWERING) {
        uint32_t el_ms = (uint32_t)(now_ms - lower_t0_);
        float t = el_ms / 1000.0f;
        bool done = true;
        float end_s = 0.0f;
        for (int i = 0; i < 2; i++) {
            float rate = 0.0f;
            sp_[i] = lowerProfileDeg(lower_start_[i], t, &rate);
            float e = lowerProfileEndS(lower_start_[i]);
            if (e > end_s) end_s = e;
            float cap = loweringCap(i, in.shed_level, cause_ != LOWER_OPERATOR, now_ms);
            sendMit(i, sp_[i], rate, C::KP_LOWER, C::KD_LOWER, in.tff_nm[i], cap, now_ms);
            if (!(fresh(i, now_ms) && t_[i].flex_deg >= C::LOWER_END_DEG - C::LOWER_DONE_TOL_DEG)) done = false;
        }
        bool cut = (t >= end_s && done) || (t >= end_s + C::LOWER_DONE_GRACE_MS / 1000.0f) ||
                   (el_ms >= C::LOWER_WATCHDOG_MS);
        if (cut) {
            state_ = KNEE_CUT;
            lift_active_[0] = lift_active_[1] = false;
            for (int i = 0; i < 2; i++) sendDisable(i);
        }
        return;
    }

    if (state_ == KNEE_CUT) {
        for (int i = 0; i < 2; i++)
            if (!t_[i].disable_ack && t_[i].disable_sent < C::DISABLE_RETRIES) sendDisable(i);
    }
}

float KneeAk45::flexionLimitDeg() const {
    return stage2_ == STAGE2_RELEASED ? C::KNEE_ROM_MAX_DEG : C::STAGE2_ARMED_LIMIT_DEG;
}

// Stage-2 spring release (GAIT_GAP_PROPOSAL 15.4). Craig: allowed only in supported postures. Fail-engaged:
// the release needs a supported posture now, a request from the sit / kneel behaviour, no lowering, no
// latched fault, and the knee at the 98 deg release point. Losing the supported posture re-arms the gate.
void KneeAk45::updateStage2(const KneeInputs &in) {
    release_refused_ = false;
    bool lowering = (state_ == KNEE_LOWERING || state_ == KNEE_CUT || single_[0] || single_[1]);
    if (stage2_ == STAGE2_ARMED) {
        if (in.stage2_release_request) {
            bool at_release = true;
            for (int i = 0; i < 2; i++)
                if (!t_[i].seen || t_[i].flex_deg < C::STAGE2_RELEASE_DEG - 1.0f) at_release = false;
            if (in.supported_posture && !lowering && faults_ == 0 && at_release) stage2_ = STAGE2_RELEASING;
            else release_refused_ = true;
        }
    } else if (stage2_ == STAGE2_RELEASING) {
        if (!in.supported_posture || lowering) stage2_ = STAGE2_ARMED;
        else if (in.stage2_gate_open) stage2_ = STAGE2_RELEASED;
    } else {   // RELEASED: re-arm when the ferrule is seated again, or when support is lost
        if (in.stage2_seat_confirmed || !in.supported_posture) stage2_ = STAGE2_ARMED;
    }
}

float KneeAk45::busCurrentA(float bus_v) const {
    float a = 0.0f;
    for (int i = 0; i < 2; i++) {
        if (!t_[i].seen) continue;
        a += KneeThermal::busCurrentA(t_[i].iq_a, C::KT_MIT_NM_PER_A, out_rad_s_[i], C::PHASE_RESISTANCE_OHM,
                                      C::LOSS_R_FACTOR, C::STANDBY_W, bus_v);
    }
    return a;
}
