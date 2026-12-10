// C ABI over arm_head (planner, lip-sync hook, knee arm-lift gate) for test/firmware/test_arm_head.py.
#include "servo_map.h"
#include "joint_zero.h"
#include "arm_head.h"
#include <string.h>

extern "C" {

int m_info(int id, int *out) {   // line, model, joint, side, sub
    const ServoMap::ServoInfo *s = ServoMap::info((uint8_t)id);
    if (!s) return 0;
    out[0] = s->line; out[1] = s->model; out[2] = s->joint; out[3] = s->side; out[4] = s->sub;
    return 1;
}
static JointZero::Table g_zero;
void z_reset() { g_zero.reset(); }
int z_capture(int id, int counts) { return g_zero.captureZero((uint8_t)id, (uint16_t)counts); }
int a_plan(int size, int id, float goal, float cur, int *counts, float *goal_out, float *speed, int *clamped) {
    ArmHead::Move m;
    int r = ArmHead::planMove((JointLimits::SizeIdx)size, g_zero, (uint8_t)id, goal, cur, m);
    if (r == ArmHead::PLAN_OK) { *counts = m.counts; *goal_out = m.goal_deg; *speed = m.speed_frac; *clamped = m.clamped; }
    return r;
}
float a_payload(int blocked, float req) { return ArmHead::payloadLiftRequest(blocked != 0, req); }
int a_speed_units(int model, float f) { return ArmHead::speedUnits((ServoMap::Model)model, f); }
int a_lipsync(int frames) {
    ArmHead::NullLipSync n; ArmHead::LipSyncHook &h = n;
    for (int i = 0; i < frames; i++) { ArmHead::LipSyncFrame f = {(uint32_t)i, 0.5f}; h.onFrame(f); }
    h.onSpeechEnd();
    return (int)n.frames();
}


}  // extern "C"
