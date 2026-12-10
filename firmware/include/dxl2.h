// Dynamixel Protocol 2.0 packet layer for the hips and shoulders (docs/electrical/pinout.md: Dynamixel line, GPIO 10 / 11 / 12).
// Pure C++, no Arduino dependency: host-tested in test/firmware/test_dxl2.py.
// Sources (ROBOTIS e-Manual, fetched 2026-12-10): Protocol 2.0 packet format (header FF FF FD 00, ID, LEN = bytes from the
// instruction to the CRC, instruction, parameters, CRC-16 poly 0x8005 init 0 over everything before it, little endian;
// byte stuffing: FF FF FD in the instruction/parameter bytes is followed by an extra FD); control tables of the
// XM430-W350, XM540-W270 and MX-64(2.0): addresses below are the same in all three (checked on the three pages).
#pragma once
#include <stddef.h>
#include <stdint.h>

namespace Dxl2 {

constexpr uint8_t INST_PING = 0x01, INST_READ = 0x02, INST_WRITE = 0x03, INST_REG_WRITE = 0x04, INST_ACTION = 0x05,
                  INST_REBOOT = 0x08, INST_STATUS = 0x55, INST_SYNC_READ = 0x82, INST_SYNC_WRITE = 0x83;
constexpr uint8_t BROADCAST_ID = 0xFE;
constexpr size_t  MAX_PARAMS = 64;

// Control table (XM430-W350, XM540-W270, MX-64(2.0)): address, size in bytes.
namespace Reg {
constexpr uint16_t DRIVE_MODE = 10;            // 1
constexpr uint16_t OPERATING_MODE = 11;        // 1, 3 = position control (0 ~ 360 deg)
constexpr uint16_t HOMING_OFFSET = 20;         // 4
constexpr uint16_t TEMPERATURE_LIMIT = 31;     // 1
constexpr uint16_t MAX_POSITION_LIMIT = 48;    // 4
constexpr uint16_t MIN_POSITION_LIMIT = 52;    // 4
constexpr uint16_t TORQUE_ENABLE = 64;         // 1
constexpr uint16_t HARDWARE_ERROR = 70;        // 1
constexpr uint16_t PROFILE_ACCELERATION = 108; // 4
constexpr uint16_t PROFILE_VELOCITY = 112;     // 4
constexpr uint16_t GOAL_POSITION = 116;        // 4, pulses (4096 per revolution)
constexpr uint16_t PRESENT_POSITION = 132;     // 4
constexpr uint16_t PRESENT_INPUT_VOLTAGE = 144;// 2, 0.1 V
constexpr uint16_t PRESENT_TEMPERATURE = 146;  // 1, deg C
}
constexpr float COUNTS_PER_REV = 4096.0f;      // [doc] "Resolution 4096 [pulse/rev]" on all three e-Manual pages

// Hardware Error Status bits (X series; MX-64(2.0) uses the same bits except bit 3, which it does not set) [doc: e-Manual].
constexpr uint8_t HWERR_INPUT_VOLTAGE = 0x01, HWERR_OVERHEAT = 0x04, HWERR_ENCODER = 0x08, HWERR_ELECTRICAL = 0x10,
                  HWERR_OVERLOAD = 0x20;

uint16_t crc16(uint16_t crc, const uint8_t *data, size_t n);

// Build an instruction packet (parameters are stuffed). Returns the packet length, or 0 if `cap` is too small or
// `n` exceeds MAX_PARAMS.
size_t buildPacket(uint8_t *out, size_t cap, uint8_t id, uint8_t inst, const uint8_t *params, size_t n);
size_t buildPing(uint8_t *out, size_t cap, uint8_t id);
size_t buildRead(uint8_t *out, size_t cap, uint8_t id, uint16_t addr, uint16_t len);
size_t buildWrite(uint8_t *out, size_t cap, uint8_t id, uint16_t addr, const uint8_t *data, uint16_t n);
size_t buildReboot(uint8_t *out, size_t cap, uint8_t id);
// The same `n` bytes at `addr` for `count` servos; data holds count x n bytes in the order of ids.
size_t buildSyncWrite(uint8_t *out, size_t cap, uint16_t addr, uint16_t n, const uint8_t *ids, const uint8_t *data, uint8_t count);
// Ask `count` servos for `n` bytes at `addr`; they answer one status packet each, in the order of ids.
size_t buildSyncRead(uint8_t *out, size_t cap, uint16_t addr, uint16_t n, const uint8_t *ids, uint8_t count);

enum ParseResult { PARSE_NONE = 0, PARSE_INCOMPLETE = 1, PARSE_BAD_CRC = 2, PARSE_OK = 3 };
struct Status {
    uint8_t id;
    uint8_t inst;                  // INST_STATUS (0x55) for an answer
    uint8_t err;                   // bit 7 = hardware alert, bits 0..6 = error number (1 fail, 2 instruction, 3 CRC, 4 range, 5 length, 6 limit, 7 access)
    uint8_t params[MAX_PARAMS];
    size_t  nparams;
};
// Find and decode the first status packet in buf. `consumed` = bytes to drop (leading garbage + the packet; on
// PARSE_INCOMPLETE the garbage only, on PARSE_NONE all of buf).
ParseResult parseStatus(const uint8_t *buf, size_t len, Status &out, size_t &consumed);

inline uint32_t getLe32(const uint8_t *p) { return (uint32_t)p[0] | ((uint32_t)p[1] << 8) | ((uint32_t)p[2] << 16) | ((uint32_t)p[3] << 24); }
inline void putLe32(uint8_t *p, uint32_t v) { p[0] = (uint8_t)v; p[1] = (uint8_t)(v >> 8); p[2] = (uint8_t)(v >> 16); p[3] = (uint8_t)(v >> 24); }
inline uint16_t getLe16(const uint8_t *p) { return (uint16_t)(p[0] | ((uint16_t)p[1] << 8)); }

}  // namespace Dxl2
