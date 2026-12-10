#include "joint_zero.h"
#include <math.h>
#include <string.h>

namespace JointZero {

static const uint8_t MAGIC[4] = {'U', '1', 'J', 'Z'};
static const uint8_t VERSION = 1;

uint16_t crc16Ccitt(const uint8_t *data, size_t n) {
    uint16_t crc = 0xFFFF;
    for (size_t i = 0; i < n; i++) {
        crc ^= (uint16_t)data[i] << 8;
        for (int b = 0; b < 8; b++) crc = (crc & 0x8000) ? (uint16_t)((crc << 1) ^ 0x1021) : (uint16_t)(crc << 1);
    }
    return crc;
}

bool Table::usable(uint8_t id) {
    const ServoMap::ServoInfo *s = ServoMap::info(id);
    return s && s->line != ServoMap::LINE_CAN;
}

int8_t Table::defaultDir(uint8_t id) {
    const ServoMap::ServoInfo *s = ServoMap::info(id);
    if (!s || s->side != ServoMap::SIDE_RIGHT) return 1;
    // Mirrored on the right: roll, yaw, deviation (JOINT_STOPS.md). Ankle roll is a roll; the toe, finger and thumb
    // joints and the eyes follow the plain rule (+1), TBD at the hand and face bring-up.
    switch (s->joint) {
        case ServoMap::JOINT_HIP_YAW: case ServoMap::JOINT_HIP_ROLL: case ServoMap::JOINT_ANKLE_ROLL:
        case ServoMap::JOINT_SHOULDER_ROLL: case ServoMap::JOINT_SHOULDER_YAW: case ServoMap::JOINT_FOREARM_ROLL:
        case ServoMap::JOINT_WRIST_DEV:
            return -1;
        default:
            return 1;
    }
}

void Table::reset() {
    for (size_t i = 0; i <= ServoMap::SERVO_COUNT; i++) {
        zero_[i] = DEFAULT_ZERO;
        dir_[i] = (i == 0) ? 1 : defaultDir((uint8_t)i);
        captured_[i] = 0;
    }
}

bool Table::captureZero(uint8_t id, uint16_t present_counts) {
    if (!usable(id) || present_counts > 4095) return false;
    zero_[id] = present_counts;
    captured_[id] = 1;
    return true;
}

bool Table::setDir(uint8_t id, int8_t d) {
    if (!usable(id) || (d != 1 && d != -1)) return false;
    dir_[id] = d;
    return true;
}

bool Table::isCaptured(uint8_t id) const { return usable(id) && captured_[id] != 0; }
uint16_t Table::zero(uint8_t id) const { return usable(id) ? zero_[id] : DEFAULT_ZERO; }
int8_t Table::dir(uint8_t id) const { return usable(id) ? dir_[id] : 1; }

bool Table::degToCounts(uint8_t id, float deg, uint16_t &counts) const {
    if (!isCaptured(id) || !isfinite(deg)) return false;
    const float raw = (float)zero_[id] + (float)dir_[id] * deg * COUNTS_PER_DEG;
    if (raw < -0.5f || raw >= 4095.5f) return false;
    counts = (uint16_t)lroundf(raw);
    return true;
}

bool Table::countsToDeg(uint8_t id, uint16_t counts, float &deg) const {
    if (!isCaptured(id) || counts > 4095) return false;
    deg = (float)dir_[id] * ((float)counts - (float)zero_[id]) / COUNTS_PER_DEG;
    return true;
}

uint8_t Table::legServoId(ServoMap::Side side, int slot) {
    static const ServoMap::Joint J[LEG_SLOTS] = {ServoMap::JOINT_HIP_YAW, ServoMap::JOINT_HIP_ROLL, ServoMap::JOINT_HIP_PITCH,
                                                 ServoMap::JOINT_ANKLE_PITCH, ServoMap::JOINT_ANKLE_ROLL};
    if (slot < 0 || slot >= LEG_SLOTS || side == ServoMap::SIDE_CENTER) return 0;
    return ServoMap::legId(side, J[slot]);
}

bool Table::legCounts(ServoMap::Side side, const float deg[LEG_SLOTS], uint16_t out[LEG_SLOTS]) const {
    uint16_t tmp[LEG_SLOTS];
    for (int i = 0; i < LEG_SLOTS; i++) {
        const uint8_t id = legServoId(side, i);
        if (id == 0 || !degToCounts(id, deg[i], tmp[i])) return false;   // all five or none: no half-commanded leg
    }
    for (int i = 0; i < LEG_SLOTS; i++) out[i] = tmp[i];
    return true;
}

size_t Table::serialize(uint8_t *buf, size_t cap) const {
    if (cap < BLOB_SIZE) return 0;
    memcpy(buf, MAGIC, 4);
    buf[4] = VERSION;
    buf[5] = (uint8_t)ServoMap::SERVO_COUNT;
    for (size_t i = 1; i <= ServoMap::SERVO_COUNT; i++) {
        uint8_t *p = buf + 6 + 4 * (i - 1);
        p[0] = (uint8_t)(zero_[i] & 0xFF);
        p[1] = (uint8_t)(zero_[i] >> 8);
        p[2] = (uint8_t)dir_[i];
        p[3] = captured_[i];
    }
    const uint16_t crc = crc16Ccitt(buf, BLOB_SIZE - 2);
    buf[BLOB_SIZE - 2] = (uint8_t)(crc & 0xFF);
    buf[BLOB_SIZE - 1] = (uint8_t)(crc >> 8);
    return BLOB_SIZE;
}

bool Table::deserialize(const uint8_t *buf, size_t n) {
    Table t;
    bool ok = (n == BLOB_SIZE) && memcmp(buf, MAGIC, 4) == 0 && buf[4] == VERSION && buf[5] == ServoMap::SERVO_COUNT;
    if (ok) {
        const uint16_t crc = (uint16_t)(buf[BLOB_SIZE - 2] | ((uint16_t)buf[BLOB_SIZE - 1] << 8));
        ok = crc == crc16Ccitt(buf, BLOB_SIZE - 2);
    }
    if (ok) {
        for (size_t i = 1; i <= ServoMap::SERVO_COUNT && ok; i++) {
            const uint8_t *p = buf + 6 + 4 * (i - 1);
            const uint16_t z = (uint16_t)(p[0] | ((uint16_t)p[1] << 8));
            const int8_t d = (int8_t)p[2];
            ok = z <= 4095 && (d == 1 || d == -1) && p[3] <= 1;
            t.zero_[i] = z; t.dir_[i] = d; t.captured_[i] = p[3];
        }
    }
    if (!ok) { reset(); return false; }
    *this = t;
    return true;
}

}  // namespace JointZero
