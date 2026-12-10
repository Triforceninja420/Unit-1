// CubeMars AK V3 CAN protocol: frame packing and parsing. See include/ak_can.h for the manual sections.
#include "ak_can.h"

namespace AkCan {

static void put32(uint8_t *b, int32_t v) {
    uint32_t u = (uint32_t)v;
    b[0] = (uint8_t)(u >> 24); b[1] = (uint8_t)(u >> 16); b[2] = (uint8_t)(u >> 8); b[3] = (uint8_t)u;
}
static void put16(uint8_t *b, int16_t v) {
    uint16_t u = (uint16_t)v;
    b[0] = (uint8_t)(u >> 8); b[1] = (uint8_t)u;
}
static int16_t get16(const uint8_t *b) {
    return (int16_t)(uint16_t)(((uint16_t)b[0] << 8) | (uint16_t)b[1]);
}
static int32_t get32(const uint8_t *b) {
    return (int32_t)(((uint32_t)b[0] << 24) | ((uint32_t)b[1] << 16) | ((uint32_t)b[2] << 8) | (uint32_t)b[3]);
}
static int32_t clamp32(double v, double lo, double hi) {
    if (v < lo) v = lo;
    if (v > hi) v = hi;
    return (int32_t)v;   // truncation toward zero, as the manual's (int32_t) casts
}
static float clampf(float x, float lo, float hi) { return x < lo ? lo : (x > hi ? hi : x); }
static void start(Frame &f, uint8_t mode, uint8_t id, uint8_t len) {
    f.id = makeId(mode, id);
    f.len = len;
    for (int i = 0; i < 8; i++) f.data[i] = 0;
}

int floatToUint(float x, float x_min, float x_max, unsigned bits) {
    float span = x_max - x_min;
    if (x < x_min) x = x_min;
    else if (x > x_max) x = x_max;
    int v = (int)((x - x_min) * ((float)((1 << bits) / span)));
    int top = (1 << bits) - 1;
    if (v > top) v = top;
    if (v < 0) v = 0;
    return v;
}

float uintToFloat(int x, float x_min, float x_max, unsigned bits) {
    float span = x_max - x_min;
    return ((float)x) * span / (float)(1 << bits) + x_min;
}

void packCurrent(Frame &f, uint8_t id, float amps) {
    start(f, MODE_CURRENT, id, 4);
    put32(f.data, clamp32((double)amps * 1000.0, -60000.0, 60000.0));
}

void packPosition(Frame &f, uint8_t id, float deg) {
    start(f, MODE_POS, id, 4);
    put32(f.data, clamp32((double)deg * 10000.0, -360000000.0, 360000000.0));
}

void packPosSpd(Frame &f, uint8_t id, float deg, int32_t erpm, int32_t erpm_per_s2) {
    start(f, MODE_POS_SPD, id, 8);
    put32(f.data, clamp32((double)deg * 10000.0, -360000000.0, 360000000.0));
    put16(f.data + 4, (int16_t)clamp32((double)erpm / 10.0, -32768.0, 32767.0));
    put16(f.data + 6, (int16_t)clamp32((double)erpm_per_s2 / 10.0, 0.0, 32767.0));
}

void packRpm(Frame &f, uint8_t id, int32_t erpm) {
    start(f, MODE_RPM, id, 4);
    put32(f.data, clamp32((double)erpm, -100000.0, 100000.0));
}

void packSetOrigin(Frame &f, uint8_t id, uint8_t permanent) {
    start(f, MODE_SET_ORIGIN, id, 1);
    f.data[0] = permanent ? 1 : 0;
}

void packDisable(Frame &f, uint8_t id) {
    start(f, MODE_DISABLE, id, 0);
}

void packFrameConfig(Frame &f, uint8_t id, uint16_t bits) {
    start(f, MODE_FRAME_CFG, id, 8);
    put16(f.data + 6, (int16_t)bits);
}

void packMit(Frame &f, uint8_t id, const MitRanges &r,
             float p, float v, float kp, float kd, float t) {
    start(f, MODE_MIT, id, 8);
    p  = clampf(p,  r.p_min,  r.p_max);
    v  = clampf(v,  r.v_min,  r.v_max);
    kp = clampf(kp, r.kp_min, r.kp_max);
    kd = clampf(kd, r.kd_min, r.kd_max);
    t  = clampf(t,  r.t_min,  r.t_max);
    int p_int  = floatToUint(p,  r.p_min,  r.p_max, 16);
    int v_int  = floatToUint(v,  r.v_min,  r.v_max, 12);
    int kp_int = floatToUint(kp, r.kp_min, r.kp_max, 12);
    int kd_int = floatToUint(kd, r.kd_min, r.kd_max, 12);
    int t_int  = floatToUint(t,  r.t_min,  r.t_max, 12);
    f.data[0] = (uint8_t)(kp_int >> 4);
    f.data[1] = (uint8_t)(((kp_int & 0xF) << 4) | (kd_int >> 8));
    f.data[2] = (uint8_t)(kd_int & 0xFF);
    f.data[3] = (uint8_t)(p_int >> 8);
    f.data[4] = (uint8_t)(p_int & 0xFF);
    f.data[5] = (uint8_t)(v_int >> 4);
    f.data[6] = (uint8_t)(((v_int & 0xF) << 4) | (t_int >> 8));
    f.data[7] = (uint8_t)(t_int & 0xFF);
}

bool unpackMit(const Frame &f, const MitRanges &r, float &p, float &v, float &kp, float &kd, float &t) {
    if (idFunction(f.id) != MODE_MIT || f.len != 8) return false;
    int kp_int = ((int)f.data[0] << 4) | (f.data[1] >> 4);
    int kd_int = ((int)(f.data[1] & 0xF) << 8) | f.data[2];
    int p_int  = ((int)f.data[3] << 8) | f.data[4];
    int v_int  = ((int)f.data[5] << 4) | (f.data[6] >> 4);
    int t_int  = ((int)(f.data[6] & 0xF) << 8) | f.data[7];
    kp = uintToFloat(kp_int, r.kp_min, r.kp_max, 12);
    kd = uintToFloat(kd_int, r.kd_min, r.kd_max, 12);
    p  = uintToFloat(p_int,  r.p_min,  r.p_max, 16);
    v  = uintToFloat(v_int,  r.v_min,  r.v_max, 12);
    t  = uintToFloat(t_int,  r.t_min,  r.t_max, 12);
    return true;
}

ParseKind parse(const Frame &f, Feedback &out) {
    uint32_t fn = idFunction(f.id);
    if (fn == FN_STATUS && f.len >= 8) {
        out.driver_id   = idDriver(f.id);
        out.pos_deg     = (float)get16(f.data) * 0.1f;
        out.speed_erpm  = (float)get16(f.data + 2) * 10.0f;
        out.current_a   = (float)get16(f.data + 4) * 0.01f;
        out.temp_c      = (int8_t)f.data[6];
        out.disable_ack = (f.data[7] == DISABLE_ACK);
        out.error       = out.disable_ack ? (uint8_t)ERR_NONE : f.data[7];
        return PARSE_STATUS;
    }
    if (fn == FN_POS32 && f.len >= 4) {
        out.driver_id = idDriver(f.id);
        out.pos32_deg = (float)get32(f.data) * 0.01f;
        return PARSE_POS32;
    }
    if (fn == FN_START && f.len >= 4 && f.data[0] == 0xFA && f.data[1] == 0xFB &&
        f.data[2] == 0xFC && f.data[3] == 0xFD) {
        out.driver_id = idDriver(f.id);
        return PARSE_START;
    }
    return PARSE_NONE;
}

}  // namespace AkCan
