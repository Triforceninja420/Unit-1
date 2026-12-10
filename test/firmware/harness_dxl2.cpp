// Host harness for firmware/src/dxl2.cpp (test/firmware/test_dxl2.py).
#include "dxl2.h"
extern "C" {
unsigned d_crc(const uint8_t *b, int n) { return Dxl2::crc16(0, b, (size_t)n); }
int d_ping(uint8_t *o, int cap, int id) { return (int)Dxl2::buildPing(o, (size_t)cap, (uint8_t)id); }
int d_read(uint8_t *o, int cap, int id, int addr, int len) { return (int)Dxl2::buildRead(o, (size_t)cap, (uint8_t)id, (uint16_t)addr, (uint16_t)len); }
int d_write(uint8_t *o, int cap, int id, int addr, const uint8_t *d, int n) { return (int)Dxl2::buildWrite(o, (size_t)cap, (uint8_t)id, (uint16_t)addr, d, (uint16_t)n); }
int d_sync_write(uint8_t *o, int cap, int addr, int n, const uint8_t *ids, const uint8_t *d, int count) {
    return (int)Dxl2::buildSyncWrite(o, (size_t)cap, (uint16_t)addr, (uint16_t)n, ids, d, (uint8_t)count); }
int d_sync_read(uint8_t *o, int cap, int addr, int n, const uint8_t *ids, int count) {
    return (int)Dxl2::buildSyncRead(o, (size_t)cap, (uint16_t)addr, (uint16_t)n, ids, (uint8_t)count); }
int d_reboot(uint8_t *o, int cap, int id) { return (int)Dxl2::buildReboot(o, (size_t)cap, (uint8_t)id); }
int d_packet(uint8_t *o, int cap, int id, int inst, const uint8_t *p, int n) { return (int)Dxl2::buildPacket(o, (size_t)cap, (uint8_t)id, (uint8_t)inst, p, (size_t)n); }
// out: [0]=id [1]=inst [2]=err [3]=nparams [4..]=params; returns ParseResult, *consumed
int d_parse(const uint8_t *b, int len, uint8_t *out, int *consumed) {
    Dxl2::Status st; size_t c = 0;
    st.id = st.inst = st.err = 0; st.nparams = 0;
    const int r = (int)Dxl2::parseStatus(b, (size_t)len, st, c);
    *consumed = (int)c;
    out[0] = st.id; out[1] = st.inst; out[2] = st.err; out[3] = (uint8_t)st.nparams;
    for (size_t i = 0; i < st.nparams; i++) out[4 + i] = st.params[i];
    return r;
}
int d_const(int which) {
    switch (which) { case 0: return Dxl2::Reg::TORQUE_ENABLE; case 1: return Dxl2::Reg::GOAL_POSITION; case 2: return Dxl2::Reg::PRESENT_POSITION;
        case 3: return Dxl2::Reg::PRESENT_TEMPERATURE; case 4: return Dxl2::Reg::HARDWARE_ERROR; case 5: return Dxl2::Reg::PROFILE_VELOCITY;
        case 6: return Dxl2::Reg::OPERATING_MODE; case 7: return Dxl2::Reg::PRESENT_INPUT_VOLTAGE; case 8: return (int)Dxl2::COUNTS_PER_REV; }
    return -1; }
}
