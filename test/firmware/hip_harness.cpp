// Host harness for the AK45-10 hip pitch driver and the shared-bus split (hip_pitch_ak45.cpp), driven from
// test/firmware/test_hip_pitch_ak45.py through ctypes. A simulated CAN bus plays four drivers (hip pitch IDs 3 / 9, knee IDs 4 / 10):
// each answers an MIT command with a 0x29 status frame (PM 4.3.1) and moves to the commanded position (or stays silent).
#include <string.h>
#include <deque>
#include "ak_can.h"
#include "knee_ak45.h"
#include "knee_ak45_config.h"
#include "hip_pitch_ak45.h"
#include "hip_pitch_ak45_config.h"

namespace HC = HipPitchAk45Config;

struct Drv { uint8_t id; float pos_deg; bool fb; bool follow; int8_t temp; uint8_t err; int mit; int dis; float kp, kd, p; };

class SimBus : public KneeCanPort {
public:
    Drv d[4];
    std::deque<AkCan::Frame> rx;
    bool txfail = false;
    void reset() {
        const uint8_t ids[4] = {HC::CAN_ID_LEFT, HC::CAN_ID_RIGHT, KneeAk45Config::CAN_ID_LEFT, KneeAk45Config::CAN_ID_RIGHT};
        for (int i = 0; i < 4; i++) { d[i].id = ids[i]; d[i].pos_deg = 0; d[i].fb = true; d[i].follow = true; d[i].temp = 30; d[i].err = 0;
                                      d[i].mit = 0; d[i].dis = 0; d[i].kp = d[i].kd = d[i].p = 0; }
        rx.clear(); txfail = false;
    }
    void status(Drv &v, bool ack) {
        AkCan::Frame f; f.id = AkCan::makeId(AkCan::FN_STATUS, v.id); f.len = 8;
        int16_t p = (int16_t)(v.pos_deg * 10.0f);
        f.data[0] = (uint8_t)(p >> 8); f.data[1] = (uint8_t)p; f.data[2] = f.data[3] = 0; f.data[4] = f.data[5] = 0;
        f.data[6] = (uint8_t)v.temp; f.data[7] = ack ? AkCan::DISABLE_ACK : v.err;
        rx.push_back(f);
    }
    void tick() { for (int i = 0; i < 4; i++) if (d[i].fb) status(d[i], false); }
    bool send(const AkCan::Frame &f) override {
        if (txfail) return false;
        uint8_t id = AkCan::idDriver(f.id);
        uint32_t fn = AkCan::idFunction(f.id);
        for (int i = 0; i < 4; i++) {
            if (d[i].id != id) continue;
            if (fn == AkCan::MODE_MIT) {
                float p, v, kp, kd, t;
                AkCan::unpackMit(f, HC::MIT, p, v, kp, kd, t);
                d[i].mit++; d[i].kp = kp; d[i].kd = kd; d[i].p = p * 57.29577951308232f;
                if (d[i].follow) d[i].pos_deg = d[i].p;
            } else if (fn == AkCan::MODE_DISABLE) {
                d[i].dis++;
                if (d[i].fb) status(d[i], true);
            }
        }
        return true;
    }
    bool receive(AkCan::Frame &f) override {
        if (rx.empty()) return false;
        f = rx.front(); rx.pop_front(); return true;
    }
    bool busOff() override { return false; }
    bool recover() override { return false; }
};

static SimBus bus;
static AkCanSplit *split = nullptr;
static HipPitchAk45 *hips = nullptr;
static uint32_t now_ms = 0;
static HipInputs hin;

extern "C" {

void hs_reset(int size, int calibrated, float zero_l, float zero_r, int dir_l, int dir_r) {
    delete hips; delete split;
    bus.reset();
    split = new AkCanSplit(bus);
    hips = new HipPitchAk45(split->hips(), (JointLimits::SizeIdx)size);
    HipPitchCalibration c; c.valid = calibrated != 0; c.zero_out_deg[0] = zero_l; c.zero_out_deg[1] = zero_r;
    c.dir[0] = (int8_t)dir_l; c.dir[1] = (int8_t)dir_r;
    hips->setCalibration(c);
    now_ms = 1000;
    memset(&hin, 0, sizeof hin);
}
void hs_set_pos(int i, float deg) { bus.d[i].pos_deg = deg; }
void hs_set_fb(int i, int on) { bus.d[i].fb = on != 0; }
void hs_set_follow(int i, int on) { bus.d[i].follow = on != 0; }
void hs_set_temp(int i, int c) { bus.d[i].temp = (int8_t)c; }
void hs_set_err(int i, int e) { bus.d[i].err = (uint8_t)e; }
void hs_set_txfail(int on) { bus.txfail = on != 0; }
// n control periods of 10 ms; the bus answers before every period
void hs_run(int n, float cmd_l, float cmd_r, int kill, int knee_lowering, int leg_cut, int shed) {
    hin.cmd_deg[0] = cmd_l; hin.cmd_deg[1] = cmd_r; hin.tff_nm[0] = hin.tff_nm[1] = 0.0f;
    hin.kill_switch = kill != 0; hin.knee_lowering = knee_lowering != 0; hin.leg_cut = leg_cut != 0; hin.shed_level = (uint8_t)shed;
    for (int k = 0; k < n; k++) { bus.tick(); now_ms += 10; hips->update(now_ms, hin); }
}
int hs_enable() { return hips->enable(now_ms) ? 1 : 0; }
int hs_state() { return hips->state(); }
int hs_faults() { return hips->faults(); }
int hs_lower_req() { return hips->lowerRequested() ? 1 : 0; }
float hs_pitch(int i) { return hips->hip(i).pitch_deg; }
float hs_sp(int i) { return hips->hip(i).setpoint_deg; }
float hs_cap(int i) { return hips->hip(i).cap_nm; }
int hs_clamped(int i) { return hips->hip(i).goal_clamped ? 1 : 0; }
float hs_range(int hi) { JointLimits::Range r = hips->softRange(); return hi ? r.hi : r.lo; }
int hs_mit_count(int i) { return bus.d[i].mit; }
int hs_dis_count(int i) { return bus.d[i].dis; }
float hs_drv(int i, int what) { return what == 0 ? bus.d[i].kp : (what == 1 ? bus.d[i].kd : bus.d[i].p); }
// split: route the waiting frames; returns frames read through the knee view, writes the driver IDs it saw
int hs_split_knee_read(int *ids, int cap) {
    AkCan::Frame f; int n = 0;
    while (n < cap && split->knees().receive(f)) ids[n++] = AkCan::idDriver(f.id);
    return n;
}
int hs_split_hip_read(int *ids, int cap) {
    AkCan::Frame f; int n = 0;
    while (n < cap && split->hips().receive(f)) ids[n++] = AkCan::idDriver(f.id);
    return n;
}
void hs_bus_tick() { bus.tick(); }
int hs_is_hip_id(int id) { return AkCanSplit::isHipId((uint8_t)id) ? 1 : 0; }
int hs_hip_recover() { return split->hips().recover() ? 1 : 0; }
float hs_const(int k) {
    switch (k) {
        case 0: return HC::KP_RUN; case 1: return HC::KD_RUN; case 2: return HC::KD_DAMP; case 3: return HC::CTRL_TORQUE_CAP_NM;
        case 4: return HC::CMD_SLEW_DPS; case 5: return (float)HC::CAN_ID_LEFT; case 6: return (float)HC::CAN_ID_RIGHT;
        default: return (float)HC::FB_TIMEOUT_MS;
    }
}

}  // extern "C"
