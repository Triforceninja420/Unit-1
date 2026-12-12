// Zero calibration, direction (left/right mirroring) and degree <-> count conversion for every servo of the 73-ID map
// that is not on CAN (the AK45-10 knees keep their own zero in KneeAk45; the AK45-10 hip pitch, IDs 3 and 9 since 2026-12-11, will
// keep theirs in the hip pitch CAN driver, OPEN_FLAGS E114). One table, indexed by servo ID, stored as a
// 300-byte blob with a CRC-16: a bad blob means "uncalibrated" and every conversion refuses (the legs and arms must not
// move on guessed zeros; docs/build/BRINGUP_GUIDE.md section 8).
//
// Convention: a command is a joint angle in degrees in the LEFT-side sim convention of docs/mechanical/JOINT_STOPS.md section 3.4.
// counts = zero + dir * deg * 4096 / 360 for the Dynamixel (XM430, XM540, MX-64) and the Feetech STS (STS3032, STS3215,
// STS3250), which all have 4096 counts per revolution (docs/electrical/pinout.md protocol locks). Direct drive: no gear ratio (the
// ankle is the stock STS3250 in direct drive, docs/mechanical/ANKLE_JOINT.md). `dir` is +1 or -1. The default dir follows
// JOINT_STOPS.md ("the right side mirrors roll, yaw and deviation"): -1 for the right-side roll, yaw and deviation
// joints, +1 otherwise. That default is a design rule, NOT a measurement: the builder checks the direction of every
// joint at bring-up (BRINGUP_GUIDE.md section 8, bench B25) and overrides it with setDir().
#pragma once
#include <stddef.h>
#include <stdint.h>
#include "servo_map.h"

namespace JointZero {

constexpr float    COUNTS_PER_DEG = 4096.0f / 360.0f;
constexpr uint16_t DEFAULT_ZERO = 2048;               // mid-range, a placeholder until captureZero() is called
constexpr size_t   BLOB_SIZE = 4 + 1 + 1 + 4 * ServoMap::SERVO_COUNT + 2;

// Leg slots in the order hip yaw, hip roll, ankle pitch, ankle roll (hip pitch and knee are AK45-10 on CAN since 2026-12-11 9:59 PM PT).
constexpr int LEG_SLOTS = 4;

class Table {
public:
    Table() { reset(); }
    void reset();
    // Default direction for an ID: -1 for a mirrored joint on the right side, else +1.
    static int8_t defaultDir(uint8_t id);

    // Record the present position of a servo held at its marked zero pose. false for an unknown ID or a CAN actuator.
    bool captureZero(uint8_t id, uint16_t present_counts);
    bool setDir(uint8_t id, int8_t dir);               // +1 or -1 only
    bool isCaptured(uint8_t id) const;
    uint16_t zero(uint8_t id) const;
    int8_t dir(uint8_t id) const;

    // false when the servo is not calibrated, is a CAN knee, the angle is not finite, or the result falls outside
    // 0..4095 (re-mount the horn one spline tooth over, BRINGUP_GUIDE.md section 8 step 4).
    bool degToCounts(uint8_t id, float deg, uint16_t &counts) const;
    bool countsToDeg(uint8_t id, uint16_t counts, float &deg) const;

    // One leg's four serial-line joints (the slot order above) from shared-convention angles.
    bool legCounts(ServoMap::Side side, const float deg[LEG_SLOTS], uint16_t out[LEG_SLOTS]) const;
    static uint8_t legServoId(ServoMap::Side side, int slot);

    size_t serialize(uint8_t *buf, size_t cap) const;  // BLOB_SIZE bytes, or 0 if cap is too small
    bool deserialize(const uint8_t *buf, size_t n);    // false on size, magic, version or CRC; the table is reset then

private:
    uint16_t zero_[ServoMap::SERVO_COUNT + 1];
    int8_t   dir_[ServoMap::SERVO_COUNT + 1];
    uint8_t  captured_[ServoMap::SERVO_COUNT + 1];
    static bool usable(uint8_t id);
};

uint16_t crc16Ccitt(const uint8_t *data, size_t n);    // CRC-16/CCITT-FALSE (poly 0x1021, init 0xFFFF)

}  // namespace JointZero
