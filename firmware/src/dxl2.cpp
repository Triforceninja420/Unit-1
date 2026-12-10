#include "dxl2.h"

namespace Dxl2 {

uint16_t crc16(uint16_t crc, const uint8_t *data, size_t n) {
    for (size_t i = 0; i < n; i++) {
        crc ^= (uint16_t)((uint16_t)data[i] << 8);
        for (int b = 0; b < 8; b++) crc = (crc & 0x8000) ? (uint16_t)((crc << 1) ^ 0x8005) : (uint16_t)(crc << 1);
    }
    return crc;
}

size_t buildPacket(uint8_t *out, size_t cap, uint8_t id, uint8_t inst, const uint8_t *params, size_t n) {
    if (n > MAX_PARAMS) return 0;
    if (cap < 10 + 2 * n) return 0;                    // worst case: every parameter stuffed
    out[0] = 0xFF; out[1] = 0xFF; out[2] = 0xFD; out[3] = 0x00; out[4] = id;
    out[7] = inst;
    size_t k = 8;
    // stuffing window: the last three bytes written after the header's LEN (instruction and parameters)
    uint8_t w0 = 0, w1 = 0, w2 = inst;
    for (size_t i = 0; i < n; i++) {
        out[k++] = params[i];
        w0 = w1; w1 = w2; w2 = params[i];
        if (w0 == 0xFF && w1 == 0xFF && w2 == 0xFD) { out[k++] = 0xFD; w0 = w1 = w2 = 0; }
    }
    const uint16_t len = (uint16_t)(k - 7 + 2);        // instruction + (stuffed) parameters + CRC
    out[5] = (uint8_t)len; out[6] = (uint8_t)(len >> 8);
    const uint16_t crc = crc16(0, out, k);
    out[k++] = (uint8_t)crc; out[k++] = (uint8_t)(crc >> 8);
    return k;
}

size_t buildPing(uint8_t *out, size_t cap, uint8_t id) { return buildPacket(out, cap, id, INST_PING, 0, 0); }
size_t buildReboot(uint8_t *out, size_t cap, uint8_t id) { return buildPacket(out, cap, id, INST_REBOOT, 0, 0); }

size_t buildRead(uint8_t *out, size_t cap, uint8_t id, uint16_t addr, uint16_t len) {
    const uint8_t p[4] = {(uint8_t)addr, (uint8_t)(addr >> 8), (uint8_t)len, (uint8_t)(len >> 8)};
    return buildPacket(out, cap, id, INST_READ, p, 4);
}

size_t buildWrite(uint8_t *out, size_t cap, uint8_t id, uint16_t addr, const uint8_t *data, uint16_t n) {
    if (n + 2u > MAX_PARAMS) return 0;
    uint8_t p[MAX_PARAMS];
    p[0] = (uint8_t)addr; p[1] = (uint8_t)(addr >> 8);
    for (uint16_t i = 0; i < n; i++) p[2 + i] = data[i];
    return buildPacket(out, cap, id, INST_WRITE, p, (size_t)n + 2);
}

size_t buildSyncWrite(uint8_t *out, size_t cap, uint16_t addr, uint16_t n, const uint8_t *ids, const uint8_t *data, uint8_t count) {
    if (4u + (size_t)count * (n + 1u) > MAX_PARAMS) return 0;
    uint8_t p[MAX_PARAMS];
    p[0] = (uint8_t)addr; p[1] = (uint8_t)(addr >> 8); p[2] = (uint8_t)n; p[3] = (uint8_t)(n >> 8);
    size_t k = 4;
    for (uint8_t i = 0; i < count; i++) {
        p[k++] = ids[i];
        for (uint16_t b = 0; b < n; b++) p[k++] = data[(size_t)i * n + b];
    }
    return buildPacket(out, cap, BROADCAST_ID, INST_SYNC_WRITE, p, k);
}

size_t buildSyncRead(uint8_t *out, size_t cap, uint16_t addr, uint16_t n, const uint8_t *ids, uint8_t count) {
    if (4u + (size_t)count > MAX_PARAMS) return 0;
    uint8_t p[MAX_PARAMS];
    p[0] = (uint8_t)addr; p[1] = (uint8_t)(addr >> 8); p[2] = (uint8_t)n; p[3] = (uint8_t)(n >> 8);
    for (uint8_t i = 0; i < count; i++) p[4 + i] = ids[i];
    return buildPacket(out, cap, BROADCAST_ID, INST_SYNC_READ, p, (size_t)4 + count);
}

ParseResult parseStatus(const uint8_t *buf, size_t len, Status &out, size_t &consumed) {
    consumed = 0;
    size_t s = 0;
    while (s + 4 <= len && !(buf[s] == 0xFF && buf[s + 1] == 0xFF && buf[s + 2] == 0xFD && buf[s + 3] == 0x00)) s++;
    if (s + 4 > len) {
        // keep up to three trailing bytes that could start a header
        size_t keep = len >= 3 ? len - 3 : 0;
        consumed = keep > s ? keep : s;
        if (consumed > len) consumed = len;
        return PARSE_NONE;
    }
    consumed = s;
    if (len - s < 7) return PARSE_INCOMPLETE;
    const uint16_t plen = Dxl2::getLe16(buf + s + 5);
    if (plen < 4 || plen > 2 * MAX_PARAMS + 8) { consumed = s + 4; return PARSE_BAD_CRC; }
    const size_t total = (size_t)7 + plen;
    if (len - s < total) return PARSE_INCOMPLETE;
    const uint16_t want = getLe16(buf + s + total - 2);
    if (crc16(0, buf + s, total - 2) != want) { consumed = s + total; return PARSE_BAD_CRC; }
    consumed = s + total;
    out.id = buf[s + 4];
    out.inst = buf[s + 7];
    out.err = plen >= 4 && out.inst == INST_STATUS ? buf[s + 8] : 0;
    const size_t first = (out.inst == INST_STATUS) ? s + 9 : s + 8;
    const size_t end = s + total - 2;
    out.nparams = 0;
    uint8_t w0 = 0, w1 = 0;
    for (size_t i = first; i < end; i++) {
        const uint8_t c = buf[i];
        if (w0 == 0xFF && w1 == 0xFF && c == 0xFD && i + 1 < end && buf[i + 1] == 0xFD) {
            // FF FF FD FD -> FF FF FD: store the first FD, skip the stuffed one
            if (out.nparams < MAX_PARAMS) out.params[out.nparams++] = c;
            i++; w0 = w1 = 0; continue;
        }
        if (out.nparams < MAX_PARAMS) out.params[out.nparams++] = c;
        w0 = w1; w1 = c;
    }
    return PARSE_OK;
}

}  // namespace Dxl2
