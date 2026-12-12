// Two AK45-10 V3.0 hip pitch actuators over CAN (MIT mode) and the shared-bus split. See include/hip_pitch_ak45.h and
// docs/DECISIONS.md (2026-12-11, hip pitch CAN driver, OPEN_FLAGS E114 item 1).
#include "hip_pitch_ak45.h"
#include "hip_pitch_ak45_config.h"
#include "knee_ak45_config.h"
#include <math.h>

namespace HC = HipPitchAk45Config;
namespace KC = KneeAk45Config;

static const float DEG2RAD = 0.017453292519943295f;
static const float RAD2DEG = 57.29577951308232f;

static float clampf(float x, float lo, float hi) { return x < lo ? lo : (x > hi ? hi : x); }
static float slew(float from, float to, float max_step) {
    if (to > from + max_step) return from + max_step;
    if (to < from - max_step) return from - max_step;
    return to;
}

// ---------------------------------------------------------------- shared-bus split
AkCanSplit::AkCanSplit(KneeCanPort &bus)
    : bus_(bus), dropped_(0), knee_view_(*this, false), hip_view_(*this, true) {
    knee_q_.head = knee_q_.n = 0;
    hip_q_.head = hip_q_.n = 0;
}

bool AkCanSplit::isHipId(uint8_t id) { return id == HC::CAN_ID_LEFT || id == HC::CAN_ID_RIGHT; }

void AkCanSplit::push(Queue &q, const AkCan::Frame &f) {
    if (q.n == QN) { q.head = (q.head + 1) % QN; q.n--; dropped_++; }
    q.f[(q.head + q.n) % QN] = f;
    q.n++;
}

bool AkCanSplit::pop(Queue &q, AkCan::Frame &f) {
    if (q.n == 0) return false;
    f = q.f[q.head];
    q.head = (q.head + 1) % QN;
    q.n--;
    return true;
}

void AkCanSplit::pump() {
    AkCan::Frame f;
    for (int n = 0; n < 2 * QN && bus_.receive(f); n++) push(isHipId(AkCan::idDriver(f.id)) ? hip_q_ : knee_q_, f);
}

bool AkCanSplit::View::receive(AkCan::Frame &f) {
    s_.pump();
    return s_.pop(hip_ ? s_.hip_q_ : s_.knee_q_, f);
}

// ---------------------------------------------------------------- hip pitch driver
static const KneeThermal::ModelParams kModel = { KC::CURRENT_RATED_A, KC::TH_DT_RATED_K, KC::TH_TAU_S };
static const KneeThermal::DerateParams kDerate = {
    KC::TH_DERATE_START_C, KC::TH_RATED_C, KC::TH_FLOOR_C, HC::TORQUE_PEAK_NM, HC::TORQUE_RATED_NM, KC::TORQUE_FLOOR_NM };

HipPitchAk45::HipPitchAk45(KneeCanPort &port, JointLimits::SizeIdx size)
    : port_(port), size_(size), state_(HIP_OFF), faults_(0), lower_req_(false),
      model_{KneeThermal::WindingModel(kModel), KneeThermal::WindingModel(kModel)},
      last_update_ms_(0), have_update_(false), tx_fail_(0) {
    cal_.valid = false;
    for (int i = 0; i < 2; i++) {
        cal_.zero_out_deg[i] = 0.0f;
        cal_.dir[i] = 1;
        HipTelemetry &t = t_[i];
        t.seen = false; t.last_fb_ms = 0; t.pitch_deg = 0.0f; t.speed_dps = 0.0f; t.iq_a = 0.0f; t.ntc_c = 0.0f;
        t.winding_c = 0.0f; t.cap_nm = 0.0f; t.setpoint_deg = 0.0f; t.goal_clamped = false; t.last_error = 0;
        t.disable_ack = false; t.disable_sent = 0;
        sp_[i] = 0.0f; out_deg_[i] = 0.0f; out_rad_s_[i] = 0.0f; use_pos32_[i] = false;
    }
}

uint8_t HipPitchAk45::idOf(int i) const { return i == 0 ? HC::CAN_ID_LEFT : HC::CAN_ID_RIGHT; }
float HipPitchAk45::hip2out(int i, float deg) const { return cal_.zero_out_deg[i] + (float)cal_.dir[i] * deg * HC::OUTPUT_PER_HIP_DEG; }
float HipPitchAk45::out2hip(int i, float out) const { return (float)cal_.dir[i] * (out - cal_.zero_out_deg[i]) / HC::OUTPUT_PER_HIP_DEG; }
bool HipPitchAk45::fresh(int i, uint32_t now_ms) const {
    return t_[i].seen && (uint32_t)(now_ms - t_[i].last_fb_ms) <= HC::FB_TIMEOUT_MS;
}

JointLimits::Range HipPitchAk45::softRange() const {
    return JointLimits::softRange(size_, JointLimits::LJ_HIP_PITCH, ServoMap::SIDE_LEFT, false);
}

float HipPitchAk45::cap(int i, uint8_t shed_level) const {
    float th = KneeThermal::thermalCapNm(t_[i].winding_c, kDerate);
    float c = KneeThermal::kneeCapNm(th, shed_level, KC::SHED_LEG_FACTOR, KC::SHED_LEG_FLOOR, HC::TORQUE_PEAK_NM);
    return c < HC::CTRL_TORQUE_CAP_NM ? c : HC::CTRL_TORQUE_CAP_NM;
}

void HipPitchAk45::drainRx(uint32_t now_ms) {
    AkCan::Frame f;
    for (int n = 0; n < 32 && port_.receive(f); n++) {
        AkCan::Feedback fb;
        fb.disable_ack = false; fb.error = 0;
        AkCan::ParseKind k = AkCan::parse(f, fb);
        if (k == AkCan::PARSE_NONE || k == AkCan::PARSE_START) continue;
        int i = (fb.driver_id == HC::CAN_ID_LEFT) ? 0 : (fb.driver_id == HC::CAN_ID_RIGHT ? 1 : -1);
        if (i < 0) continue;
        HipTelemetry &t = t_[i];
        if (k == AkCan::PARSE_POS32) {
            use_pos32_[i] = true;
            out_deg_[i] = fb.pos32_deg;
            t.pitch_deg = out2hip(i, out_deg_[i]);
            continue;
        }
        if (!use_pos32_[i]) out_deg_[i] = fb.pos_deg;
        float out_rpm = AkCan::outputRpm(fb.speed_erpm, KC::POLE_PAIRS, HC::GEAR_RATIO);
        out_rad_s_[i] = out_rpm * 2.0f * 3.14159265f / 60.0f;
        t.pitch_deg = out2hip(i, out_deg_[i]);
        t.speed_dps = (float)cal_.dir[i] * out_rpm * 6.0f / HC::OUTPUT_PER_HIP_DEG;
        t.iq_a = fb.current_a;
        t.ntc_c = (float)fb.temp_c;
        t.seen = true;
        t.last_fb_ms = now_ms;
        if (fb.disable_ack) t.disable_ack = true;
        if (fb.error != AkCan::ERR_NONE) {
            t.last_error = fb.error;
            faults_ |= (i == 0) ? HF_MOTOR_L : HF_MOTOR_R;
        }
    }
}

void HipPitchAk45::checkFaults(uint32_t now_ms) {
    const JointLimits::Range r = softRange();
    for (int i = 0; i < 2; i++) {
        if (!fresh(i, now_ms)) { faults_ |= (i == 0) ? HF_CAN_LOSS_L : HF_CAN_LOSS_R; continue; }
        const float p = t_[i].pitch_deg;
        if (p < r.lo - HC::FB_SANE_MARGIN_DEG || p > r.hi + HC::FB_SANE_MARGIN_DEG) faults_ |= HF_ROM;
        if (t_[i].ntc_c >= KC::TH_FAULT_C) faults_ |= HF_OVERTEMP;
    }
}

void HipPitchAk45::sendMit(int i, float sp, float kp, float kd, float tff, float c, uint32_t now_ms) {
    tff = clampf(tff, -c, c);
    float dir = (float)cal_.dir[i];
    float p_des = hip2out(i, sp) * DEG2RAD;
    float t_out = dir * tff / HC::OUTPUT_PER_HIP_DEG;
    if (fresh(i, now_ms) && kp > 0.0f) {
        float p_meas = out_deg_[i] * DEG2RAD;
        float allowed = c - fabsf(tff) - kd * fabsf(out_rad_s_[i]);
        if (allowed < 0.0f) allowed = 0.0f;
        float w = allowed / kp;
        p_des = clampf(p_des, p_meas - w, p_meas + w);
    }
    if (kp <= 0.0f) p_des = out_deg_[i] * DEG2RAD;    // DAMP: no position term; keep the field at the read-back
    AkCan::Frame f;
    AkCan::packMit(f, idOf(i), HC::MIT, p_des, 0.0f, kp, kd, t_out);
    if (port_.send(f)) tx_fail_ = 0;
    else if (++tx_fail_ >= KC::TX_FAIL_LIMIT) faults_ |= HF_TX;
    t_[i].setpoint_deg = out2hip(i, p_des * RAD2DEG);
    t_[i].cap_nm = c;
}

void HipPitchAk45::sendDisable(int i) {
    AkCan::Frame f;
    AkCan::packDisable(f, idOf(i));
    port_.send(f);
    t_[i].disable_sent++;
}

bool HipPitchAk45::enable(uint32_t now_ms) {
    if (state_ != HIP_OFF || !cal_.valid || faults_ != 0) return false;
    const JointLimits::Range r = softRange();
    for (int i = 0; i < 2; i++) {
        if (!fresh(i, now_ms)) return false;
        const float p = t_[i].pitch_deg;
        if (p < r.lo - HC::FB_SANE_MARGIN_DEG || p > r.hi + HC::FB_SANE_MARGIN_DEG) return false;
    }
    for (int i = 0; i < 2; i++) sp_[i] = clampf(t_[i].pitch_deg, r.lo, r.hi);
    lower_req_ = false;
    state_ = HIP_RUN;
    return true;
}

void HipPitchAk45::operatorDisable() {
    for (int i = 0; i < 2; i++) sendDisable(i);
    state_ = HIP_OFF;
}

bool HipPitchAk45::clearFaults() {
    if (state_ != HIP_OFF && state_ != HIP_CUT) return false;
    faults_ = 0; tx_fail_ = 0; lower_req_ = false;
    for (int i = 0; i < 2; i++) { t_[i].last_error = 0; t_[i].disable_ack = false; t_[i].disable_sent = 0; }
    state_ = HIP_OFF;
    return true;
}

void HipPitchAk45::update(uint32_t now_ms, const HipInputs &in) {
    float dt = have_update_ ? (float)(uint32_t)(now_ms - last_update_ms_) / 1000.0f : 0.0f;
    last_update_ms_ = now_ms;
    have_update_ = true;
    drainRx(now_ms);
    for (int i = 0; i < 2; i++) {
        if (!t_[i].seen) continue;
        model_[i].update(t_[i].iq_a, dt);
        t_[i].winding_c = model_[i].windingC(t_[i].ntc_c);
    }
    const bool driving = (state_ == HIP_RUN || state_ == HIP_DAMP);
    if (driving) checkFaults(now_ms);
    if (driving && in.leg_cut) {
        state_ = HIP_CUT;
        for (int i = 0; i < 2; i++) sendDisable(i);
        return;
    }
    if (state_ == HIP_RUN && (faults_ != 0 || in.kill_switch || in.knee_lowering)) {
        if (faults_ != 0) lower_req_ = true;
        state_ = HIP_DAMP;
    }
    if (state_ == HIP_RUN) {
        const JointLimits::Range r = softRange();
        for (int i = 0; i < 2; i++) {
            float goal = in.cmd_deg[i];
            if (!isfinite(goal)) goal = sp_[i];
            const float g = clampf(goal, r.lo, r.hi);
            t_[i].goal_clamped = (g != goal);
            sp_[i] = slew(sp_[i], g, HC::CMD_SLEW_DPS * dt);
            sendMit(i, sp_[i], HC::KP_RUN, HC::KD_RUN, in.tff_nm[i], cap(i, in.shed_level), now_ms);
        }
        return;
    }
    if (state_ == HIP_DAMP) {
        for (int i = 0; i < 2; i++) sendMit(i, sp_[i], 0.0f, HC::KD_DAMP, 0.0f, cap(i, in.shed_level), now_ms);
        return;
    }
    if (state_ == HIP_CUT) {
        for (int i = 0; i < 2; i++)
            if (!t_[i].disable_ack && t_[i].disable_sent < KC::DISABLE_RETRIES) sendDisable(i);
    }
}

float HipPitchAk45::busCurrentA(float bus_v) const {
    float a = 0.0f;
    for (int i = 0; i < 2; i++) {
        if (!t_[i].seen) continue;
        a += KneeThermal::busCurrentA(t_[i].iq_a, KC::KT_MIT_NM_PER_A, out_rad_s_[i], KC::PHASE_RESISTANCE_OHM,
                                      KC::LOSS_R_FACTOR, KC::STANDBY_W, bus_v);
    }
    return a;
}
