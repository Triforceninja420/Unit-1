// HandBus over an STS serial bus. Frame helpers are in include/hand_sts.h (host-tested).
#include "hand_bus_sts.h"
#include "hand_sts.h"

using namespace HandConfig;

void HandBusSts::begin(uint32_t baud, int8_t rx_pin, int8_t tx_pin) {
    if (dir_pin_ >= 0) { pinMode(dir_pin_, OUTPUT); digitalWrite(dir_pin_, LOW); }
    port_.begin(baud, SERIAL_8N1, rx_pin, tx_pin);
}

void HandBusSts::transmit(const uint8_t *frame, size_t len) {
    while (port_.available()) port_.read();                 // drop stale bytes before a request
    if (dir_pin_ >= 0) digitalWrite(dir_pin_, HIGH);
    port_.write(frame, len);
    port_.flush();
    if (dir_pin_ >= 0) digitalWrite(dir_pin_, LOW);
}

size_t HandBusSts::receive(uint8_t *buf, size_t cap, size_t want, uint32_t timeout_us) {
    size_t n = 0;
    const uint32_t t0 = micros();
    while (n < want && n < cap && (uint32_t)(micros() - t0) < timeout_us) {
        if (port_.available()) buf[n++] = (uint8_t)port_.read();
    }
    return n;
}

bool HandBusSts::writeGoals(const uint8_t *ids, const uint16_t *counts, uint8_t count,
                            uint16_t speed_units, uint8_t acceleration) {
    // Per servo, from register 0x29: acceleration, goal position (2), goal time (2, written 0), goal speed (2).
    uint8_t data[NUM_JOINTS * 7];
    uint8_t frame[4 + 4 + NUM_JOINTS * 8 + 2];
    if (count > NUM_JOINTS) return false;
    for (uint8_t i = 0; i < count; ++i) {
        uint8_t *d = data + (size_t)i * 7;
        d[0] = acceleration;
        HandSts::putLe16(d + 1, counts[i]);
        HandSts::putLe16(d + 3, 0);
        HandSts::putLe16(d + 5, speed_units);
    }
    const size_t len = HandSts::buildSyncWrite(frame, sizeof(frame), Reg::ACCELERATION, 7, ids, data, count);
    if (len == 0) return false;
    transmit(frame, len);
    return true;
}

bool HandBusSts::writeTorqueLimit(uint8_t id, uint16_t permille) {
    uint8_t d[2];
    uint8_t frame[9];
    HandSts::putLe16(d, permille);
    const size_t len = HandSts::buildWrite(frame, id, Reg::TORQUE_LIMIT, d, 2);
    if (len == 0) return false;
    transmit(frame, len);
    return true;
}

bool HandBusSts::writeTorqueEnable(uint8_t id, bool on) {
    uint8_t d[1] = { (uint8_t)(on ? 1 : 0) };
    uint8_t frame[8];
    const size_t len = HandSts::buildWrite(frame, id, Reg::TORQUE_SWITCH, d, 1);
    if (len == 0) return false;
    transmit(frame, len);
    return true;
}

// READ n bytes from addr. Skips an echo of our own request if the bus buffer loops TX back to RX.
bool HandBusSts::read(uint8_t id, uint8_t addr, uint8_t n, uint8_t *out) {
    uint8_t req[8];
    uint8_t buf[8 + 24];
    const size_t rlen = HandSts::buildRead(req, id, addr, n);
    transmit(req, rlen);
    const size_t want = (size_t)n + 6;
    size_t got = receive(buf, sizeof(buf), want + rlen, 3000);
    size_t off = 0;
    if (got >= rlen) {
        bool echo = true;
        for (size_t i = 0; i < rlen; ++i) if (buf[i] != req[i]) { echo = false; break; }
        if (echo) off = rlen;
    }
    uint8_t err = 0;
    const uint8_t *data = nullptr;
    if (!HandSts::parseStatus(buf + off, got - off, id, n, err, data)) return false;
    for (uint8_t i = 0; i < n; ++i) out[i] = data[i];
    return true;
}

bool HandBusSts::readFeedback(uint8_t id, bool want_current, HandJointFeedback &fb) {
    // 0x38..0x42: position(2) speed(2) load(2) voltage(1) temperature(1) async flag(1) status(1) moving(1)
    uint8_t b[11];
    fb.valid = false;
    fb.has_current = false;
    fb.current = 0;
    if (!read(id, Reg::PRESENT_POSITION, 11, b)) return false;
    fb.position = (uint16_t)(HandSts::getLe16(b) & 0x0FFF);
    fb.speed = HandSts::decodeSignMag15(HandSts::getLe16(b + 2));
    fb.load = HandSts::decodeLoad(HandSts::getLe16(b + 4));
    fb.voltage_dv = b[6];
    fb.temp_c = b[7];
    fb.status = b[9];
    if (want_current) {
        uint8_t c[2];
        if (read(id, Reg::PRESENT_CURRENT, 2, c)) {
            fb.current = HandSts::decodeCurrent(HandSts::getLe16(c));
            fb.has_current = true;
        }
    }
    fb.valid = true;
    return true;
}
