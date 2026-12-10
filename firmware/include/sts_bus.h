// Feetech STS serial-bus driver layer for the STS A (ankles, toes) and STS B (hands, arms, head, face) lines
// (docs/electrical/pinout.md). Builds on the frame helpers of hand_sts.h (FEETECH wiki "Bus Protocol"): this header adds PING,
// the torque / goal / feedback register map shared by STS3032, STS3215 and STS3250 (the registers used by the hand
// module, hand_config.h), the 7-byte goal block and a ping-answer parser. Pure C++, host-tested in test/firmware/test_sts_servo_map.py.
#pragma once
#include <stddef.h>
#include <stdint.h>
#include "hand_sts.h"

namespace StsBus {

constexpr uint8_t INST_PING = 0x01;
constexpr uint8_t BROADCAST_ID = 0xFE;
constexpr uint16_t COUNTS_PER_REV = 4096;       // [doc] STS spec sheet, hand_config.h
constexpr int16_t  CENTER_COUNT = 2048;
constexpr uint8_t  GOAL_BLOCK_LEN = 7;           // ACC, goal position (2), goal time (2), goal speed (2), written from 0x29

using namespace HandConfig::Reg;

inline size_t buildPing(uint8_t *out, uint8_t id) {
    out[0] = 0xFF; out[1] = 0xFF; out[2] = id; out[3] = 2; out[4] = INST_PING;
    out[5] = HandSts::checksum(out, 2, 4);
    return 6;
}

// Parse the status packet that answers a PING (no data): true for a good checksum from `expect_id`; err = status byte.
inline bool parsePingAnswer(const uint8_t *buf, size_t len, uint8_t expect_id, uint8_t &err) {
    if (len < 6) return false;
    if (buf[0] != 0xFF || buf[1] != 0xFF || buf[2] != expect_id || buf[3] != 2) return false;
    if (buf[5] != HandSts::checksum(buf, 2, 4)) return false;
    err = buf[4];
    return true;
}

inline size_t buildTorqueEnable(uint8_t *out, uint8_t id, bool on) {
    const uint8_t v = on ? 1 : 0;
    return HandSts::buildWrite(out, id, TORQUE_SWITCH, &v, 1);
}

// The 7-byte goal block (acceleration, position, time = 0, speed) for one servo; counts clamp to 0..4095.
inline void goalBlock(uint8_t *blk, uint16_t counts, uint16_t speed_units, uint8_t acceleration) {
    if (counts > 4095) counts = 4095;
    blk[0] = acceleration;
    HandSts::putLe16(blk + 1, counts);
    HandSts::putLe16(blk + 3, 0);
    HandSts::putLe16(blk + 5, speed_units);
}

inline size_t buildGoal(uint8_t *out, uint8_t id, uint16_t counts, uint16_t speed_units, uint8_t acceleration) {
    uint8_t blk[GOAL_BLOCK_LEN];
    goalBlock(blk, counts, speed_units, acceleration);
    return HandSts::buildWrite(out, id, ACCELERATION, blk, GOAL_BLOCK_LEN);
}

// SYNC WRITE of the goal block to `count` servos on one line. Returns the frame length, or 0 if it does not fit `cap`.
inline size_t buildSyncGoals(uint8_t *out, size_t cap, const uint8_t *ids, const uint16_t *counts, uint8_t count,
                             uint16_t speed_units, uint8_t acceleration) {
    uint8_t data[GOAL_BLOCK_LEN * 32];
    if (count > 32) return 0;
    for (uint8_t i = 0; i < count; i++) goalBlock(data + (size_t)i * GOAL_BLOCK_LEN, counts[i], speed_units, acceleration);
    return HandSts::buildSyncWrite(out, cap, ACCELERATION, GOAL_BLOCK_LEN, ids, data, count);
}

// Servo status byte (0x41) bits [doc: hand_config.h]: 1 voltage, 2 encoder, 4 temperature, 8 current, 32 load.
constexpr uint8_t STATUS_VOLTAGE = 1, STATUS_ENCODER = 2, STATUS_TEMPERATURE = 4, STATUS_CURRENT = 8, STATUS_LOAD = 32;

}  // namespace StsBus
