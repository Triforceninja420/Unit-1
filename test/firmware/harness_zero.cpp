// C ABI over joint_zero (zero table, mirroring, blob) for test/firmware/test_joint_zero.py.
#include "servo_map.h"
#include "joint_zero.h"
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
int z_set_dir(int id, int d) { return g_zero.setDir((uint8_t)id, (int8_t)d); }
int z_dir(int id) { return g_zero.dir((uint8_t)id); }
int z_default_dir(int id) { return JointZero::Table::defaultDir((uint8_t)id); }
int z_captured(int id) { return g_zero.isCaptured((uint8_t)id); }
int z_deg_to_counts(int id, float deg, int *counts) { uint16_t c = 0; bool ok = g_zero.degToCounts((uint8_t)id, deg, c); *counts = c; return ok; }
int z_counts_to_deg(int id, int counts, float *deg) { return g_zero.countsToDeg((uint8_t)id, (uint16_t)counts, *deg); }
int z_leg_counts(int side, const float *deg, int *out) {
    uint16_t o[JointZero::LEG_SLOTS]; if (!g_zero.legCounts((ServoMap::Side)side, deg, o)) return 0;
    for (int i = 0; i < JointZero::LEG_SLOTS; i++) out[i] = o[i];
    return 1;
}
int z_leg_id(int side, int slot) { return JointZero::Table::legServoId((ServoMap::Side)side, slot); }
int z_serialize(uint8_t *buf, int cap) { return (int)g_zero.serialize(buf, (size_t)cap); }
int z_deserialize(const uint8_t *buf, int n) { return g_zero.deserialize(buf, (size_t)n); }
int z_blob_size() { return (int)JointZero::BLOB_SIZE; }
int z_crc(const uint8_t *d, int n) { return JointZero::crc16Ccitt(d, (size_t)n); }


}  // extern "C"
