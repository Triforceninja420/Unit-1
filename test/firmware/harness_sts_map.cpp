// C ABI over sts_bus.h and servo_map.h for test/firmware/test_sts_servo_map.py.
#include "sts_bus.h"
#include "servo_map.h"
#include <string.h>

extern "C" {

// ---- STS ----
int s_ping(uint8_t *o, int id) { return (int)StsBus::buildPing(o, (uint8_t)id); }
int s_ping_answer(const uint8_t *b, int n, int id, int *err) { uint8_t e = 0; bool ok = StsBus::parsePingAnswer(b, (size_t)n, (uint8_t)id, e); *err = e; return ok; }
int s_torque(uint8_t *o, int id, int on) { return (int)StsBus::buildTorqueEnable(o, (uint8_t)id, on != 0); }
int s_goal(uint8_t *o, int id, int counts, int speed, int acc) { return (int)StsBus::buildGoal(o, (uint8_t)id, (uint16_t)counts, (uint16_t)speed, (uint8_t)acc); }
int s_sync_goals(uint8_t *o, int cap, const uint8_t *ids, const uint16_t *counts, int n, int speed, int acc) {
    return (int)StsBus::buildSyncGoals(o, (size_t)cap, ids, counts, (uint8_t)n, (uint16_t)speed, (uint8_t)acc);
}

// ---- servo map ----
int m_count(int line) { return ServoMap::countOnLine((ServoMap::Line)line); }
int m_info(int id, int *out) {   // line, model, joint, side, sub
    const ServoMap::ServoInfo *s = ServoMap::info((uint8_t)id);
    if (!s) return 0;
    out[0] = s->line; out[1] = s->model; out[2] = s->joint; out[3] = s->side; out[4] = s->sub;
    return 1;
}
int m_leg_id(int side, int joint) { return ServoMap::legId((ServoMap::Side)side, (ServoMap::Joint)joint); }
int m_servo_count() { return (int)ServoMap::SERVO_COUNT; }


}  // extern "C"
