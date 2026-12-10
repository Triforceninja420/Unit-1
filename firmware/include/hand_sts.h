// Feetech STS bus packet helpers for the hand module: frame building, status parsing and the
// sign-magnitude decoding of the feedback registers. Header-only, no Arduino dependency.
// Frame format and instruction codes: FEETECH wiki "Bus Protocol"
// (https://ftservo.github.io/ftservo-wiki/en/reference/protocol/, fetched 2026-12-09):
//   instruction  0xFF 0xFF ID LEN INST [params] CHK       status  0xFF 0xFF ID LEN ERR [data] CHK
//   LEN counts INST/ERR + params/data + CHK; CHK = ~(ID + LEN + INST/ERR + params/data) & 0xFF.
// The existing sendBusServoPosition() in src/main.cpp builds the same WRITE frame.
#pragma once
#include <stddef.h>
#include <stdint.h>
#include "hand_config.h"

namespace HandSts {

inline uint8_t checksum(const uint8_t *frame, size_t first, size_t last_inclusive) {
    uint8_t sum = 0;
    for (size_t i = first; i <= last_inclusive; ++i) sum = (uint8_t)(sum + frame[i]);
    return (uint8_t)~sum;
}

inline void putLe16(uint8_t *p, uint16_t v) { p[0] = (uint8_t)(v & 0xFF); p[1] = (uint8_t)(v >> 8); }
inline uint16_t getLe16(const uint8_t *p) { return (uint16_t)(p[0] | ((uint16_t)p[1] << 8)); }

// WRITE `n` data bytes starting at `addr`. Returns the frame length (7 + n), or 0 if n is too large.
inline size_t buildWrite(uint8_t *out, uint8_t id, uint8_t addr, const uint8_t *data, uint8_t n) {
    if (n > 32) return 0;
    out[0] = 0xFF; out[1] = 0xFF; out[2] = id;
    out[3] = (uint8_t)(n + 3);
    out[4] = HandConfig::INST_WRITE;
    out[5] = addr;
    for (uint8_t i = 0; i < n; ++i) out[6 + i] = data[i];
    out[6 + n] = checksum(out, 2, 5 + n);
    return (size_t)7 + n;
}

// READ `n` bytes starting at `addr`. Returns the frame length (8).
inline size_t buildRead(uint8_t *out, uint8_t id, uint8_t addr, uint8_t n) {
    out[0] = 0xFF; out[1] = 0xFF; out[2] = id;
    out[3] = 4;
    out[4] = HandConfig::INST_READ;
    out[5] = addr;
    out[6] = n;
    out[7] = checksum(out, 2, 6);
    return 8;
}

// SYNC WRITE: the same `n` bytes at `addr` for `count` servos; data holds count x n bytes in the
// order of ids. LEN = (n + 1) x count + 4. Returns the frame length, or 0 if it does not fit `cap`.
inline size_t buildSyncWrite(uint8_t *out, size_t cap, uint8_t addr, uint8_t n,
                             const uint8_t *ids, const uint8_t *data, uint8_t count) {
    const size_t len = (size_t)(n + 1) * count + 4;
    const size_t total = len + 4;   // 0xFF 0xFF ID LEN precede the LEN-counted bytes
    if (len > 250 || total > cap) return 0;
    out[0] = 0xFF; out[1] = 0xFF; out[2] = HandConfig::BROADCAST_ID;
    out[3] = (uint8_t)len;
    out[4] = HandConfig::INST_SYNC_WRITE;
    out[5] = addr;
    out[6] = n;
    size_t k = 7;
    for (uint8_t i = 0; i < count; ++i) {
        out[k++] = ids[i];
        for (uint8_t b = 0; b < n; ++b) out[k++] = data[(size_t)i * n + b];
    }
    out[k] = checksum(out, 2, k - 1);
    return k + 1;
}

// Parse a status packet that answers a READ of `n` bytes. Returns true when the frame is complete,
// addressed from `expect_id`, has a good checksum and `n` data bytes. `err` gets the status byte
// (non-zero bits are servo-reported errors; the data is still returned).
inline bool parseStatus(const uint8_t *buf, size_t len, uint8_t expect_id, uint8_t n,
                        uint8_t &err, const uint8_t *&data) {
    if (len < (size_t)n + 6) return false;
    if (buf[0] != 0xFF || buf[1] != 0xFF || buf[2] != expect_id) return false;
    if (buf[3] != (uint8_t)(n + 2)) return false;
    if (buf[(size_t)n + 5] != checksum(buf, 2, (size_t)n + 4)) return false;
    err = buf[4];
    data = buf + 5;
    return true;
}

// Present load (0x3C): low 10 bits magnitude in 0.1 % duty, BIT10 = direction.
inline int16_t decodeLoad(uint16_t raw) {
    const int16_t mag = (int16_t)(raw & 0x03FF);
    return (raw & 0x0400) ? (int16_t)-mag : mag;
}
// Present speed (0x3A) and present position (0x38): magnitude low 15 bits, BIT15 = direction.
inline int16_t decodeSignMag15(uint16_t raw) {
    const int16_t mag = (int16_t)(raw & 0x7FFF);
    return (raw & 0x8000) ? (int16_t)-mag : mag;
}
// Present current (0x45): magnitude low 15 bits, BIT15 = direction (FEETECH wiki 4.7), 6.5 mA per unit.
inline int16_t decodeCurrent(uint16_t raw) { return decodeSignMag15(raw); }

}  // namespace HandSts
