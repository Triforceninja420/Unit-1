// Host harness for the AK45-10 knee firmware (ak_can.cpp, knee_thermal.cpp, knee_ak45.cpp), driven from
// test/firmware/test_knee_ak45.py through ctypes. A simulated CAN port plays the two drivers: it answers with
// 0x29 status frames (PM 4.3.1) and moves each actuator to the MIT position it was sent (or holds it).
#include <string.h>
#include <deque>
#include "ak_can.h"
#include "knee_thermal.h"
#include "knee_ak45.h"
#include "knee_ak45_config.h"

namespace C = KneeAk45Config;

extern "C" {

// ---------------- protocol ----------------
static AkCan::MitRanges ranges(const float *r) {
    AkCan::MitRanges m = { r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9] };
    return m;
}
static int out(const AkCan::Frame &f, uint8_t *data, uint32_t *id) {
    memcpy(data, f.data, 8);
    *id = f.id;
    return f.len;
}
int ak_f2u(float x, float lo, float hi, int bits) { return AkCan::floatToUint(x, lo, hi, (unsigned)bits); }
int ak_pack_mit(int id, const float *r, float p, float v, float kp, float kd, float t, uint8_t *data, uint32_t *fid) {
    AkCan::Frame f; AkCan::packMit(f, (uint8_t)id, ranges(r), p, v, kp, kd, t); return out(f, data, fid);
}
int ak_unpack_mit(uint32_t fid, const uint8_t *data, const float *r, float *o) {
    AkCan::Frame f; f.id = fid; f.len = 8; memcpy(f.data, data, 8);
    return AkCan::unpackMit(f, ranges(r), o[0], o[1], o[2], o[3], o[4]) ? 1 : 0;
}
// kind: 1 current, 2 position, 3 pos-spd, 4 rpm, 5 origin, 6 disable, 7 frame config
int ak_pack(int kind, int id, float a, int b, int c, uint8_t *data, uint32_t *fid) {
    AkCan::Frame f;
    switch (kind) {
        case 1: AkCan::packCurrent(f, (uint8_t)id, a); break;
        case 2: AkCan::packPosition(f, (uint8_t)id, a); break;
        case 3: AkCan::packPosSpd(f, (uint8_t)id, a, b, c); break;
        case 4: AkCan::packRpm(f, (uint8_t)id, b); break;
        case 5: AkCan::packSetOrigin(f, (uint8_t)id, (uint8_t)b); break;
        case 6: AkCan::packDisable(f, (uint8_t)id); break;
        default: AkCan::packFrameConfig(f, (uint8_t)id, (uint16_t)b); break;
    }
    return out(f, data, fid);
}
// o: driver, pos_deg, erpm, current, temp, error, ack, pos32
int ak_parse(uint32_t fid, const uint8_t *data, int len, float *o) {
    AkCan::Frame f; f.id = fid; f.len = (uint8_t)len; memset(f.data, 0, 8); memcpy(f.data, data, len > 8 ? 8 : len);
    AkCan::Feedback fb; memset(&fb, 0, sizeof fb);
    int k = AkCan::parse(f, fb);
    o[0] = fb.driver_id; o[1] = fb.pos_deg; o[2] = fb.speed_erpm; o[3] = fb.current_a; o[4] = fb.temp_c;
    o[5] = fb.error; o[6] = fb.disable_ack ? 1.0f : 0.0f; o[7] = fb.pos32_deg;
    return k;
}
float ak_out_rpm(float erpm) { return AkCan::outputRpm(erpm, C::POLE_PAIRS, C::GEAR_RATIO); }
void ak_mit_ranges(float *r) {
    r[0] = C::MIT.p_min; r[1] = C::MIT.p_max; r[2] = C::MIT.v_min; r[3] = C::MIT.v_max; r[4] = C::MIT.t_min;
    r[5] = C::MIT.t_max; r[6] = C::MIT.kp_min; r[7] = C::MIT.kp_max; r[8] = C::MIT.kd_min; r[9] = C::MIT.kd_max;
}
// constants: 0 rated A, 1 peak A, 2 dT rated, 3 tau, 4 derate start, 5 rated C, 6 floor C, 7 floor Nm,
// 8 rest enter, 9 rest exit, 10 rest min ms, 11 fault C, 12 peak Nm, 13 rated Nm, 14 fb timeout ms,
// 15 watchdog ms, 16 rate1, 17 mid, 18 hold ms, 19 rate2, 20 end, 21 handoff dps, 22 kp run, 23 kd run
float k_const(int i) {
    const float v[] = { C::CURRENT_RATED_A, C::CURRENT_PEAK_A, C::TH_DT_RATED_K, C::TH_TAU_S, C::TH_DERATE_START_C,
        C::TH_RATED_C, C::TH_FLOOR_C, C::TORQUE_FLOOR_NM, C::TH_REST_ENTER_C, C::TH_REST_EXIT_C,
        (float)C::REST_MIN_MS, C::TH_FAULT_C, C::TORQUE_PEAK_NM, C::TORQUE_RATED_NM, (float)C::FB_TIMEOUT_MS,
        (float)C::LOWER_WATCHDOG_MS, C::LOWER_RATE1_DPS, C::LOWER_MID_DEG, (float)C::LOWER_HOLD_MS,
        C::LOWER_RATE2_DPS, C::LOWER_END_DEG, C::REST_HANDOFF_DPS, C::KP_RUN, C::KD_RUN };
    return v[i];
}

// ---------------- thermal ----------------
float th_model_run(float iq, float dt, int steps, float rise0) {
    KneeThermal::ModelParams p = { C::CURRENT_RATED_A, C::TH_DT_RATED_K, C::TH_TAU_S };
    KneeThermal::WindingModel m(p);
    m.reset(rise0);
    for (int i = 0; i < steps; i++) m.update(iq, dt);
    return m.rise();
}
float th_cap(float t) {
    KneeThermal::DerateParams d = { C::TH_DERATE_START_C, C::TH_RATED_C, C::TH_FLOOR_C,
                                    C::TORQUE_PEAK_NM, C::TORQUE_RATED_NM, C::TORQUE_FLOOR_NM };
    return KneeThermal::thermalCapNm(t, d);
}
float th_shed(int level) { return KneeThermal::shedFactor((uint8_t)level, C::SHED_LEG_FACTOR, C::SHED_LEG_FLOOR); }
float th_knee_cap(float thermal, int level) {
    return KneeThermal::kneeCapNm(thermal, (uint8_t)level, C::SHED_LEG_FACTOR, C::SHED_LEG_FLOOR, C::TORQUE_PEAK_NM);
}
void th_rest_run(const float *temps, const uint32_t *times, int n, int *outv) {
    KneeThermal::RestScheduler r(C::TH_REST_ENTER_C, C::TH_REST_EXIT_C, C::REST_MIN_MS);
    for (int i = 0; i < n; i++) outv[i] = r.update(temps[i], times[i]) ? 1 : 0;
}
float th_bus_current(float iq, float w, float v) {
    return KneeThermal::busCurrentA(iq, C::KT_MIT_NM_PER_A, w, C::PHASE_RESISTANCE_OHM, C::LOSS_R_FACTOR,
                                    C::STANDBY_W, v);
}
float k_profile(float start, float t, float *rate) { return KneeAk45::lowerProfileDeg(start, t, rate); }
float k_profile_end(float start) { return KneeAk45::lowerProfileEndS(start); }

// ---------------- controller on a simulated bus ----------------
struct SimPort : public KneeCanPort {
    std::deque<AkCan::Frame> rx;
    std::deque<AkCan::Frame> tx;
    bool bus_off = false, tx_fail = false, recover_ok = true;
    int recoveries = 0;
    bool send(const AkCan::Frame &f) override { if (tx_fail) return false; tx.push_back(f); return true; }
    bool receive(AkCan::Frame &f) override { if (rx.empty()) return false; f = rx.front(); rx.pop_front(); return true; }
    bool busOff() override { return bus_off; }
    bool recover() override { recoveries++; if (recover_ok) bus_off = false; return recover_ok; }
};

static SimPort *g_port = 0;
static KneeAk45 *g_knee = 0;
static uint32_t g_now = 0;
static struct Mot { float pos_deg; float iq; int temp; int err; bool fb; bool follow; bool ack_pending;
                    float mit[5]; int mit_count; int disable_count; } g_m[2];
static KneeCalibration g_cal;
static bool g_s2_req = false, g_s2_sup = false, g_s2_open = false, g_s2_seat = false;

static uint8_t sid(int i) { return i == 0 ? C::CAN_ID_LEFT : C::CAN_ID_RIGHT; }

static void put16(uint8_t *b, int v) { b[0] = (uint8_t)((v >> 8) & 0xFF); b[1] = (uint8_t)(v & 0xFF); }

static void motorsTx() {
    for (int i = 0; i < 2; i++) {
        Mot &m = g_m[i];
        if (!m.fb) { m.ack_pending = false; continue; }
        AkCan::Frame f; f.id = AkCan::makeId(AkCan::FN_STATUS, sid(i)); f.len = 8;
        put16(f.data, (int)(m.pos_deg * 10.0f + (m.pos_deg >= 0 ? 0.5f : -0.5f)));
        put16(f.data + 2, 0);
        put16(f.data + 4, (int)(m.iq * 100.0f));
        f.data[6] = (uint8_t)(int8_t)m.temp;
        f.data[7] = m.ack_pending ? AkCan::DISABLE_ACK : (uint8_t)m.err;
        m.ack_pending = false;
        g_port->rx.push_back(f);
    }
}
static void motorsRx() {
    AkCan::MitRanges r = C::MIT;
    while (!g_port->tx.empty()) {
        AkCan::Frame f = g_port->tx.front(); g_port->tx.pop_front();
        int i = (AkCan::idDriver(f.id) == C::CAN_ID_LEFT) ? 0 : 1;
        uint32_t fn = AkCan::idFunction(f.id);
        if (fn == AkCan::MODE_MIT) {
            float p, v, kp, kd, t;
            AkCan::unpackMit(f, r, p, v, kp, kd, t);
            Mot &m = g_m[i];
            m.mit[0] = p * 57.29577951f; m.mit[1] = v; m.mit[2] = kp; m.mit[3] = kd; m.mit[4] = t;
            m.mit_count++;
            if (m.follow) m.pos_deg = m.mit[0];
        } else if (fn == AkCan::MODE_DISABLE) {
            g_m[i].disable_count++;
            g_m[i].ack_pending = true;
        }
    }
}

void sim_reset(int calibrated, float z0, float z1, int d0, int d1) {
    delete g_knee; delete g_port;
    g_port = new SimPort();
    g_knee = new KneeAk45(*g_port);
    g_cal.valid = calibrated != 0;
    g_cal.zero_out_deg[0] = z0; g_cal.zero_out_deg[1] = z1;
    g_cal.dir[0] = (int8_t)d0; g_cal.dir[1] = (int8_t)d1;
    g_knee->setCalibration(g_cal);
    g_now = 1000;
    for (int i = 0; i < 2; i++) {
        Mot &m = g_m[i];
        m.pos_deg = 0; m.iq = 0; m.temp = 30; m.err = 0; m.fb = true; m.follow = true; m.ack_pending = false;
        for (int k = 0; k < 5; k++) m.mit[k] = 0;
        m.mit_count = 0; m.disable_count = 0;
    }
}
void sim_set_pos(int i, float out_deg) { g_m[i].pos_deg = out_deg; }
void sim_set_fb(int i, int on) { g_m[i].fb = on != 0; }
void sim_set_follow(int i, int on) { g_m[i].follow = on != 0; }
void sim_set_temp(int i, int c) { g_m[i].temp = c; }
void sim_set_iq(int i, float a) { g_m[i].iq = a; }
void sim_set_err(int i, int e) { g_m[i].err = e; }
void sim_set_busoff(int on, int recover_ok) { g_port->bus_off = on != 0; g_port->recover_ok = recover_ok != 0; }
void sim_set_txfail(int on) { g_port->tx_fail = on != 0; }
int sim_recoveries() { return g_port->recoveries; }

// One control period: the drivers report, the firmware runs, the drivers act on what was sent.
static void tick(const KneeInputs &in) {
    motorsTx();
    g_knee->update(g_now, in);
    motorsRx();
    g_now += C::CONTROL_PERIOD_MS;
}
void sim_run(int ms, float c0, float c1, float t0, float t1, int kill, int bms, int power, int shed, float rest) {
    KneeInputs in;
    in.cmd_deg[0] = c0; in.cmd_deg[1] = c1; in.tff_nm[0] = t0; in.tff_nm[1] = t1;
    in.kill_switch = kill != 0; in.bms_trip = bms != 0; in.power_loss = power != 0;
    in.shed_level = (uint8_t)shed; in.rest_stance_deg = rest;
    in.stage2_release_request = g_s2_req; in.supported_posture = g_s2_sup;
    in.stage2_gate_open = g_s2_open; in.stage2_seat_confirmed = g_s2_seat;
    for (int t = 0; t < ms; t += (int)C::CONTROL_PERIOD_MS) tick(in);
}
int sim_enable() {
    motorsTx();
    g_knee->update(g_now, KneeInputs{{0, 0}, {0, 0}, false, false, false, 0, 0, false, false, false, false});
    motorsRx();
    int ok = g_knee->enable(g_now) ? 1 : 0;
    g_now += C::CONTROL_PERIOD_MS;
    return ok;
}
void sim_operator_lower() { g_knee->operatorLower(g_now); }
void sim_operator_disable() { g_knee->operatorDisable(); motorsRx(); }
int sim_clear() { return g_knee->clearFaults() ? 1 : 0; }
int sim_state() { return g_knee->state(); }
void sim_set_stage2(int req, int sup, int open, int seat) { g_s2_req = req; g_s2_sup = sup; g_s2_open = open; g_s2_seat = seat; }
int sim_stage2() { return (int)g_knee->stage2State(); }
int sim_stage2_refused() { return g_knee->stage2ReleaseRefused() ? 1 : 0; }
int sim_single(int i) { return g_knee->singleKneeLowering(i) ? 1 : 0; }
int sim_lift(int i) { return g_knee->liftActive(i) ? 1 : 0; }
int sim_arm_blocked() { return g_knee->armLiftBlocked() ? 1 : 0; }
float sim_gate_arm(int blocked, float req) { return gateArmLift(blocked != 0, req); }
int sim_faults() { return g_knee->faults(); }
int sim_cause() { return g_knee->lowerCause(); }
uint32_t sim_now() { return g_now; }
float sim_flex(int i) { return g_knee->knee(i).flex_deg; }
float sim_sp(int i) { return g_knee->knee(i).setpoint_deg; }
float sim_cap(int i) { return g_knee->knee(i).cap_nm; }
float sim_winding(int i) { return g_knee->knee(i).winding_c; }
int sim_last_error(int i) { return g_knee->knee(i).last_error; }
float sim_mit(int i, int k) { return g_m[i].mit[k]; }
int sim_mit_count(int i) { return g_m[i].mit_count; }
int sim_disable_count(int i) { return g_m[i].disable_count; }
int sim_disable_ack(int i) { return g_knee->knee(i).disable_ack ? 1 : 0; }
int sim_rest_count() { return (int)g_knee->restCount(); }
int sim_cut() { return g_knee->cutRequested() ? 1 : 0; }
float sim_bus_current(float v) { return g_knee->busCurrentA(v); }
float sim_lower_elapsed() { return g_knee->lowerElapsedS(g_now); }

}  // extern "C"
