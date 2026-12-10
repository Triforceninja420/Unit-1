// Host test harness for the hand module (compiled by test/firmware/test_hand.py with the real firmware
// sources firmware/src/hand.cpp and firmware/src/hand_bus_sts.cpp). Exposes a C API for ctypes and
// a simulated servo bus. The servo model is deliberately simple (first-order position follower with a
// speed limit, an object that blocks travel, load proportional to position error capped by the
// torque limit); it checks the module's logic, not the physics of a real STS3032.
#include <Arduino.h>
#include <string.h>
#include <math.h>
#include "hand.h"
#include "hand_bus_sts.h"
#include "hand_sts.h"

StubSerialState g_stub;
using namespace HandConfig;

// ------------------------------------------------------------------ simulated bus
struct SimBus : public HandBus {
    float    pos[NUM_JOINTS];
    uint16_t goal[NUM_JOINTS];
    uint16_t torque_limit[NUM_JOINTS];
    bool     torque_on[NUM_JOINTS];
    int      block[NUM_JOINTS];          // object surface in counts, -1 = none
    uint8_t  temp[NUM_JOINTS];
    uint8_t  volt[NUM_JOINTS];
    uint8_t  status[NUM_JOINTS];
    bool     fail[NUM_JOINTS];
    uint16_t speed_units;
    int      dir;                         // +1: flexion increases counts
    uint16_t max_torque_written[NUM_JOINTS];
    uint32_t torque_writes[NUM_JOINTS];
    uint32_t goal_writes;
    uint32_t sync_writes;

    void reset(int d) {
        dir = d; speed_units = 76; goal_writes = 0; sync_writes = 0;
        for (int j = 0; j < NUM_JOINTS; ++j) {
            pos[j] = 2048.0f; goal[j] = 2048; torque_limit[j] = 1000; torque_on[j] = false; block[j] = -1;
            temp[j] = 30; volt[j] = 60; status[j] = 0; fail[j] = false; max_torque_written[j] = 0; torque_writes[j] = 0;
        }
    }
    int idx(uint8_t id) const { return id == LEFT_OPPOSITION_ID ? OPPOSITION_JOINT : (int)id - 23; }
    bool writeGoals(const uint8_t *ids, const uint16_t *counts, uint8_t n, uint16_t su, uint8_t) override {
        ++sync_writes;
        speed_units = su;
        for (uint8_t i = 0; i < n; ++i) { goal[idx(ids[i])] = counts[i]; ++goal_writes; }
        return true;
    }
    bool writeTorqueLimit(uint8_t id, uint16_t p) override {
        const int j = idx(id);
        torque_limit[j] = p; ++torque_writes[j];
        if (p > max_torque_written[j]) max_torque_written[j] = p;
        return true;
    }
    bool writeTorqueEnable(uint8_t id, bool on) override { torque_on[idx(id)] = on; return true; }
    bool readFeedback(uint8_t id, bool, HandJointFeedback &fb) override {
        const int j = idx(id);
        fb.valid = false;
        if (fail[j]) return false;
        fb.valid = true;
        fb.position = (uint16_t)(pos[j] + 0.5f);
        fb.speed = 0;
        const float err = (float)goal[j] - pos[j];
        float load = fabsf(err) * 6.0f;                      // permille per count of error
        if (load > torque_limit[j]) load = torque_limit[j];
        if (!torque_on[j]) load = 0;
        fb.load = (int16_t)(err < 0 ? -load : load);
        fb.voltage_dv = volt[j]; fb.temp_c = temp[j]; fb.status = status[j];
        fb.has_current = false; fb.current = 0;
        return true;
    }
    // advance every servo by dt seconds
    void step(float dt) {
        const float vmax = (float)speed_units * SPEED_UNIT_DPS / DEG_PER_COUNT;   // counts/s
        for (int j = 0; j < NUM_JOINTS; ++j) {
            if (!torque_on[j]) continue;
            const float err = (float)goal[j] - pos[j];
            float v = err * 100.0f;                                              // 10 ms time constant
            if (v > vmax) v = vmax;
            if (v < -vmax) v = -vmax;
            pos[j] += v * dt;
            if (block[j] >= 0) {
                if (dir > 0 && pos[j] > block[j]) pos[j] = (float)block[j];
                if (dir < 0 && pos[j] < block[j]) pos[j] = (float)block[j];
            }
        }
    }
};

static SimBus g_bus;
static HandController *g_ctrl = nullptr;
static uint32_t g_now = 1000;
static const int HIST = 4000;
static float g_hist[NUM_JOINTS][HIST];
static int g_hist_n = 0;

extern "C" {

// ---------------------------------------------------------------- math
float h_minjerk(float tau) { return HandMath::minJerk(tau); }
void h_quintic(float p0, float v0, float a0, float p1, float T, float t, float *out) {
    HandMath::Quintic q; q.init(p0, v0, a0, p1, T); q.eval(t, out[0], out[1], out[2]);
}
float h_duration(float dist, float vmax, float window) { return HandMath::durationForSpeed(dist, vmax, window); }
float h_delay(int digit, int joint, int closing) {
    return HandMath::jointDelayFrac(HandMath::defaultSynergy(), digit, joint, closing != 0);
}
float h_rom_max(int j) { return ROM_MAX_DEG[j]; }
float h_design_k(int j) { return DESIGN_SPOOL_DEG_PER_JOINT_DEG[j]; }
float h_rest(int j) { return HandMath::REST_POSE_DEG[j]; }
float h_const(int which) {
    switch (which) {
    case 0: return NO_LOAD_SPEED_DPS;
    case 1: return SPOOL_SPEED_LIMIT_DPS;
    case 2: return (float)DEFAULT_TORQUE_CAP_PERMILLE;
    case 3: return (float)HARD_TORQUE_CEILING_PERMILLE;
    case 4: return (float)HOLD_TORQUE_PERMILLE;
    case 5: return DEG_PER_COUNT;
    case 6: return SPEED_UNIT_DPS;
    }
    return -1.0f;
}
float h_grip_target(int grip, int j) { return HandGrip::makeGrip((HandGrip::GripType)grip).target_deg[j]; }
int h_grip_ok(int grip, int digits) { return HandGrip::graspSatisfied(HandGrip::makeGrip((HandGrip::GripType)grip), (uint8_t)digits); }

// ---------------------------------------------------------------- sts frames
int h_build_write(uint8_t *out, uint8_t id, uint8_t addr, const uint8_t *d, uint8_t n) { return (int)HandSts::buildWrite(out, id, addr, d, n); }
int h_build_read(uint8_t *out, uint8_t id, uint8_t addr, uint8_t n) { return (int)HandSts::buildRead(out, id, addr, n); }
int h_build_sync(uint8_t *out, int cap, uint8_t addr, uint8_t n, const uint8_t *ids, const uint8_t *d, uint8_t c) {
    return (int)HandSts::buildSyncWrite(out, (size_t)cap, addr, n, ids, d, c);
}
int h_parse(const uint8_t *buf, int len, uint8_t id, uint8_t n, uint8_t *err, uint8_t *data) {
    const uint8_t *p = nullptr;
    if (!HandSts::parseStatus(buf, (size_t)len, id, n, *err, p)) return 0;
    for (uint8_t i = 0; i < n; ++i) data[i] = p[i];
    return 1;
}
int h_decode_load(int raw) { return HandSts::decodeLoad((uint16_t)raw); }
int h_decode_mag15(int raw) { return HandSts::decodeSignMag15((uint16_t)raw); }

// ---------------------------------------------------------------- contact detector
int h_contact_first(const uint16_t *load, const uint16_t *err, int n) {
    HandGrip::ContactParams p = HandGrip::defaultContactParams();
    HandGrip::ContactDetector d;
    for (int i = 0; i < n; ++i) if (d.update(p, load[i], err[i], false, 0)) return i;
    return -1;
}

// ---------------------------------------------------------------- real HandBusSts over the stub serial
static HardwareSerial g_port;
static HandBusSts *g_sts = nullptr;
void stub_reset() { memset(&g_stub, 0, sizeof(g_stub)); delete g_sts; g_sts = new HandBusSts(g_port, PIN_STS_B_DIR); }
void stub_push_rx(const uint8_t *p, int n) { for (int i = 0; i < n; ++i) g_stub.pend[g_stub.pend_len++] = p[i]; }
int stub_tx_len() { return (int)g_stub.tx_len; }
void stub_tx_copy(uint8_t *out) { memcpy(out, g_stub.tx, g_stub.tx_len); }
int stub_dir_level() { return g_stub.dir_level; }
void stub_tx_clear() { g_stub.tx_len = 0; }
int stub_write_goals(const uint8_t *ids, const uint16_t *counts, int n, int speed, int acc) { return g_sts->writeGoals(ids, counts, (uint8_t)n, (uint16_t)speed, (uint8_t)acc); }
int stub_write_torque(int id, int permille) { return g_sts->writeTorqueLimit((uint8_t)id, (uint16_t)permille); }
int stub_write_enable(int id, int on) { return g_sts->writeTorqueEnable((uint8_t)id, on != 0); }
int stub_read_fb(int id, int *out) {
    HandJointFeedback fb;
    if (!g_sts->readFeedback((uint8_t)id, false, fb)) return 0;
    out[0] = fb.position; out[1] = fb.speed; out[2] = fb.load; out[3] = fb.voltage_dv; out[4] = fb.temp_c; out[5] = fb.status;
    return 1;
}

// ---------------------------------------------------------------- full controller on the simulated bus
void sim_init(int valid, int dir) {
    g_bus.reset(dir);
    delete g_ctrl;
    g_ctrl = new HandController(g_bus, LEFT_FIRST_ID);
    HandCalibration c = HandCalibration::designDefaults();
    c.valid = valid != 0;
    for (int j = 0; j < NUM_JOINTS; ++j) c.dir[j] = (int8_t)dir;
    g_ctrl->setCalibration(c);
    g_now = 1000; g_hist_n = 0;
}
void sim_set_calibration_extras(int sheath_sign, int coupling_sign) {
    HandCalibration c = g_ctrl->calibration();
    c.sheath_sign = (int8_t)sheath_sign; c.coupling_sign = (int8_t)coupling_sign;
    g_ctrl->setCalibration(c);
}
void sim_set_sheath_bend(float deg) { g_ctrl->setSheathBendDeg(deg); }
void sim_set_torque_cap(int j, int p) { g_ctrl->setTorqueCap(j, (uint16_t)p); }
void sim_set_block(int j, int counts) { g_bus.block[j] = counts; }
void sim_set_temp(int j, int c) { g_bus.temp[j] = (uint8_t)c; }
void sim_set_volt(int j, int dv) { g_bus.volt[j] = (uint8_t)dv; }
void sim_set_status(int j, int s) { g_bus.status[j] = (uint8_t)s; }
void sim_set_fail(int j, int f) { g_bus.fail[j] = f != 0; }
void sim_set_pos(int j, float counts) { g_bus.pos[j] = counts; g_bus.goal[j] = (uint16_t)counts; }
int  sim_enable() { return g_ctrl->enable(g_now); }
void sim_disable() { g_ctrl->disable(); }
int  sim_grip(int grip, float dur) { return g_ctrl->commandGrip((HandGrip::GripType)grip, g_now, dur); }
int  sim_clear_faults() { return g_ctrl->clearFaults(g_now); }
void sim_run_ms(int ms) {
    for (int t = 0; t < ms; t += (int)LOOP_PERIOD_MS) {
        g_bus.step(LOOP_PERIOD_MS * 0.001f);
        g_now += LOOP_PERIOD_MS;
        g_ctrl->update(g_now);
        if (g_hist_n < HIST) { for (int j = 0; j < NUM_JOINTS; ++j) g_hist[j][g_hist_n] = g_ctrl->commandedDeg(j); ++g_hist_n; }
    }
}
int   sim_state() { return (int)g_ctrl->state(); }
int   sim_id(int j) { return g_ctrl->id(j); }
int   sim_num_joints() { return NUM_JOINTS; }
int   sim_joint_state(int j) { return (int)g_ctrl->jointState(j); }
int   sim_contact_mask() { return g_ctrl->contactMask(); }
int   sim_digits() { return g_ctrl->digitsInContact(); }
int   sim_fault_mask() { return g_ctrl->faultMask(); }
int   sim_fault_bits(int j) { return g_ctrl->jointFaultBits(j); }
float sim_cmd_deg(int j) { return g_ctrl->commandedDeg(j); }
int   sim_cmd_counts(int j) { return g_ctrl->commandedCounts(j); }
float sim_pos(int j) { return g_bus.pos[j]; }
int   sim_goal(int j) { return g_bus.goal[j]; }
int   sim_torque_limit(int j) { return g_bus.torque_limit[j]; }
int   sim_torque_on(int j) { return g_bus.torque_on[j]; }
int   sim_max_torque_written(int j) { return g_bus.max_torque_written[j]; }
int   sim_speed_units() { return g_bus.speed_units; }
float sim_plan_s() { return g_ctrl->lastPlanSeconds(); }
int   sim_hist_n() { return g_hist_n; }
float sim_hist(int j, int i) { return g_hist[j][i]; }
unsigned sim_now() { return g_now; }
}
