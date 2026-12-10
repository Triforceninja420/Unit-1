// CubeMars AK series V3 driver protocol over CAN (extended frames), host-testable (no Arduino include).
// Source: CubeMars "AK Series Product Manual V3.2.0 (for AK 3.0 robotic actuators)",
// https://www.cubemars.com/data/cms/202602/ak-series-prodcut-manual-v3-2-0-for-ak-3-0-robotic-actuator.pdf
// (sha256 ab1b62b9...ea225, fetched 2026-12-09). Section numbers below are that manual's.
//   4.1   servo-mode control mode IDs; CAN ID bits [28:8] = mode, [7:0] = driver ID; DLC up to 8.
//   4.1.2 current loop: int32, mA (-60000..60000 = -60..60 A).
//   4.1.5 position loop: int32, deg x 10000 (-36000..36000 deg).
//   4.1.7 position-velocity loop: int32 pos (deg x 10000), int16 speed (1 unit = 10 ERPM),
//         int16 accel (1 unit = 10 ERPM/s^2, 0..32767).
//   4.1.8 disable: empty frame, mode 15; the driver answers once with 0x29 Data[7] = 0x77.
//   4.1.9 feedback message config: mode 16, uint16 in Data[6..7] (bit 15 adds the 0x2A frame);
//         writes flash, do not send repeatedly.
//   4.2   MIT (force control) mode: mode ID 8, 8 bytes: Kp 12 bit, Kd 12 bit, position 16 bit,
//         speed 12 bit, torque 12 bit, packed as in the manual's pack_cmd(); float_to_uint().
//   4.3.1 upload frames: 0x29 status (int16 position x 0.1 deg, int16 speed x 10 ERPM, int16 current
//         x 0.01 A, int8 temperature in deg C, uint8 error code), 0x2A optional int32 position
//         (x 0.01 deg), 0x2C start frame (FA FB FC FD). Output speed = ERPM / pole pairs / ratio.
//   4.4.1 CAN command examples (used as the unit-test vectors in test/firmware/test_knee_ak45.py).
// Byte order: big-endian (high byte first), as in every table of section 4.
#pragma once
#include <stdint.h>

namespace AkCan {

// Control mode IDs (section 4.1 and 4.2).
enum Mode : uint8_t {
    MODE_DUTY = 0, MODE_CURRENT = 1, MODE_CURRENT_BRAKE = 2, MODE_RPM = 3, MODE_POS = 4,
    MODE_SET_ORIGIN = 5, MODE_POS_SPD = 6, MODE_MIT = 8, MODE_DISABLE = 15, MODE_FRAME_CFG = 16
};

// Upload function IDs (section 4.3.1).
constexpr uint8_t FN_STATUS = 0x29;
constexpr uint8_t FN_POS32  = 0x2A;
constexpr uint8_t FN_START  = 0x2C;
constexpr uint8_t DISABLE_ACK = 0x77;   // 0x29 Data[7] after a disable command (section 4.1.8)

// Error codes in 0x29 Data[7] (section 4.3.1).
enum ErrorCode : uint8_t {
    ERR_NONE = 0, ERR_MOTOR_OVERTEMP = 1, ERR_OVERCURRENT = 2, ERR_OVERVOLTAGE = 3,
    ERR_UNDERVOLTAGE = 4, ERR_ENCODER = 5, ERR_MOSFET_OVERTEMP = 6, ERR_LOCKUP = 7
};

// One CAN frame. Every AK V3 frame is extended (29-bit ID).
struct Frame {
    uint32_t id;
    uint8_t  len;
    uint8_t  data[8];
};

inline uint32_t makeId(uint8_t mode, uint8_t driver_id) {
    return ((uint32_t)mode << 8) | (uint32_t)driver_id;
}
inline uint8_t idDriver(uint32_t id) { return (uint8_t)(id & 0xFFu); }
inline uint32_t idFunction(uint32_t id) { return (id >> 8) & 0x1FFFFFu; }

// MIT parameter ranges for one actuator model (section 4.2 table, plus Kp / Kd ranges).
struct MitRanges {
    float p_min, p_max;    // rad
    float v_min, v_max;    // rad/s
    float t_min, t_max;    // N*m
    float kp_min, kp_max;  // N*m/rad
    float kd_min, kd_max;  // N*m*s/rad
};

// float_to_uint() of section 4.2, computed in float exactly as the manual does (so the section 4.4.1
// examples reproduce bit for bit), but clamped to (1 << bits) - 1: the manual's version returns
// 1 << bits at x == x_max, which overflows the field.
int floatToUint(float x, float x_min, float x_max, unsigned bits);
// Inverse, for decoding a packed MIT frame (telemetry and tests).
float uintToFloat(int x, float x_min, float x_max, unsigned bits);

// Servo-mode commands.
void packCurrent(Frame &f, uint8_t driver_id, float amps);           // 4.1.2
void packPosition(Frame &f, uint8_t driver_id, float deg);           // 4.1.5
void packPosSpd(Frame &f, uint8_t driver_id, float deg, int32_t erpm, int32_t erpm_per_s2);  // 4.1.7
void packRpm(Frame &f, uint8_t driver_id, int32_t erpm);             // 4.1.4
void packSetOrigin(Frame &f, uint8_t driver_id, uint8_t permanent);  // 4.1.6 (0 temporary, 1 permanent)
void packDisable(Frame &f, uint8_t driver_id);                       // 4.1.8
void packFrameConfig(Frame &f, uint8_t driver_id, uint16_t bits);    // 4.1.9

// MIT command (section 4.2). Every input is clamped to its range before packing.
void packMit(Frame &f, uint8_t driver_id, const MitRanges &r,
             float p_rad, float v_rad_s, float kp, float kd, float t_nm);
// Decode a packed MIT command back to floats (quantized values).
bool unpackMit(const Frame &f, const MitRanges &r,
               float &p_rad, float &v_rad_s, float &kp, float &kd, float &t_nm);

// Parsed upload frame.
enum ParseKind : uint8_t { PARSE_NONE = 0, PARSE_STATUS = 1, PARSE_POS32 = 2, PARSE_START = 3 };
struct Feedback {
    uint8_t driver_id;
    float   pos_deg;        // 0x29: int16 x 0.1 deg
    float   speed_erpm;     // 0x29: int16 x 10 ERPM (electrical)
    float   current_a;      // 0x29: int16 x 0.01 A
    int8_t  temp_c;         // 0x29: int8 deg C (the manual calls it the driver board temperature)
    uint8_t error;          // 0x29: error code, 0 = none
    bool    disable_ack;    // 0x29 Data[7] == 0x77 (then error is reported as ERR_NONE)
    float   pos32_deg;      // 0x2A: int32 x 0.01 deg
};
// Returns the kind of frame parsed; fields not carried by that frame are left untouched.
ParseKind parse(const Frame &f, Feedback &out);

// Output-shaft speed from the electrical speed (section 4.3.1).
inline float outputRpm(float erpm, float pole_pairs, float ratio) {
    return erpm / pole_pairs / ratio;
}

}  // namespace AkCan
