// Hand module constants: servo IDs, STS3032 registers, joint ranges, force limits.
// Pure constants, no Arduino dependency (the host tests include this file).
// Design and sources: docs/mechanical/HANDS.md. Servo IDs and pins: docs/electrical/pinout.md.
//
// Source tags used in the comments, same convention as docs/BENCH_PROCEDURES.md:
//   [doc]     quoted from the document or datasheet named on the line
//   [derived] computed from numbers in this repository (the computation is on the line)
//   [none]    no source exists; the value is a design proposal to be replaced by a bench
//             measurement (docs/BENCH_PROCEDURES.md B19 to B23) and is not a claim
#pragma once
#include <stdint.h>

namespace HandConfig {

// ---------------------------------------------------------------- topology
constexpr int NUM_DIGITS       = 5;   // index, middle, ring, little, thumb
constexpr int JOINTS_PER_DIGIT = 3;   // fingers MCP, PIP, DIP; thumb CMC, MCP, IP
constexpr int NUM_BASE_JOINTS  = NUM_DIGITS * JOINTS_PER_DIGIT;   // 15: the joints of the V1 hand
// Second thumb axis (Craig-decided 2026-12-09): one more STS3032 per hand turns the thumb about an
// axis normal to the palm (opposition, across the palm). It is joint index 15, appended after the
// 15 base joints so their indices and IDs do not change.
constexpr int OPPOSITION_JOINT = NUM_BASE_JOINTS;                  // 15
constexpr int NUM_JOINTS       = NUM_BASE_JOINTS + 1;              // 16 servos per hand

enum Digit : uint8_t { INDEX = 0, MIDDLE = 1, RING = 2, LITTLE = 3, THUMB = 4 };

constexpr int jointIndex(int digit, int joint) { return digit * JOINTS_PER_DIGIT + joint; }
// Digit and joint-within-digit of a joint index; the opposition joint belongs to the thumb and
// is reported as sub-joint JOINTS_PER_DIGIT (3).
constexpr int digitOfJoint(int j) { return j >= NUM_BASE_JOINTS ? (int)THUMB : j / JOINTS_PER_DIGIT; }
constexpr int subJointOfJoint(int j) { return j >= NUM_BASE_JOINTS ? JOINTS_PER_DIGIT : j % JOINTS_PER_DIGIT; }

// [doc] docs/electrical/pinout.md "Servo IDs and lines": left hand IDs 23-37 (index, middle, ring, little
// MCP/PIP/DIP, then thumb CMC/MCP/IP), right hand IDs 38-52, all STS3032 on STS bus B.
constexpr uint8_t LEFT_FIRST_ID  = 23;
constexpr uint8_t RIGHT_FIRST_ID = 38;
// [derived] docs/electrical/pinout.md: IDs 1-71 are assigned, so the two opposition servos take the next free
// IDs: 72 left thumb opposition, 73 right thumb opposition, both on STS bus B.
constexpr uint8_t LEFT_OPPOSITION_ID  = 72;
constexpr uint8_t RIGHT_OPPOSITION_ID = 73;

// [doc] docs/electrical/pinout.md: STS bus B is Serial2 on GPIO 4 (TX), 6 (RX), 7 (DIR, HIGH = TX), 1 Mbps.
// These are not in config.h (the pinout marks them "assigned, not yet in firmware").
constexpr uint8_t  PIN_STS_B_TX  = 4;
constexpr uint8_t  PIN_STS_B_RX  = 6;
constexpr uint8_t  PIN_STS_B_DIR = 7;
constexpr uint32_t STS_B_BAUD    = 1000000;

// ---------------------------------------------------------------- STS memory table
// [doc] FEETECH wiki, STS Memory Table, https://ftservo.github.io/ftservo-wiki/en/reference/parameter/memory-sts/
// (fetched 2026-12-09). 16-bit fields are little-endian (low byte first).
// The STS3032 is in the STS family (STS3032-C001 spec sheet, feetech.cn, "Specification of Product V1.0").
namespace Reg {
    constexpr uint8_t ID                 = 0x05;
    constexpr uint8_t MIN_ANGLE_LIMIT    = 0x09;  // EEPROM, 2 bytes, not written by this module
    constexpr uint8_t MAX_ANGLE_LIMIT    = 0x0B;  // EEPROM, 2 bytes, not written by this module
    constexpr uint8_t PROTECTION_CURRENT = 0x1C;  // EEPROM, 2 bytes, 6.5 mA per unit, not written
    constexpr uint8_t TORQUE_SWITCH      = 0x28;  // 0 off, 1 on, 2 damping, 128 = set current position to 2048 (never used here)
    constexpr uint8_t ACCELERATION       = 0x29;  // 1 byte, 8.79 deg/s^2 per unit, 0 = maximum
    constexpr uint8_t GOAL_POSITION      = 0x2A;  // 2 bytes, 0.0879 deg per count
    constexpr uint8_t GOAL_TIME          = 0x2C;  // 2 bytes (PWM open-loop speed in motor mode); written 0
    constexpr uint8_t GOAL_SPEED         = 0x2E;  // 2 bytes, 0.732 rpm per unit
    constexpr uint8_t TORQUE_LIMIT       = 0x30;  // 2 bytes, 0.1 % of maximum torque per unit, 0 to 1000
    constexpr uint8_t PRESENT_POSITION   = 0x38;  // 2 bytes
    constexpr uint8_t PRESENT_SPEED      = 0x3A;  // 2 bytes, BIT15 = direction
    constexpr uint8_t PRESENT_LOAD       = 0x3C;  // 2 bytes, 0.1 % duty, BIT10 = direction
    constexpr uint8_t PRESENT_VOLTAGE    = 0x3E;  // 1 byte, 0.1 V
    constexpr uint8_t PRESENT_TEMP       = 0x3F;  // 1 byte, deg C
    constexpr uint8_t SERVO_STATUS       = 0x41;  // 1 byte, bits: 1 voltage, 2 encoder, 4 temperature, 8 current, 32 load
    constexpr uint8_t PRESENT_CURRENT    = 0x45;  // 2 bytes, 6.5 mA per unit, BIT15 = direction
}

constexpr uint8_t INST_READ       = 0x02;
constexpr uint8_t INST_WRITE      = 0x03;
constexpr uint8_t INST_SYNC_WRITE = 0x83;   // [doc] FEETECH wiki, Bus Protocol
constexpr uint8_t BROADCAST_ID    = 0xFE;

constexpr float   COUNTS_PER_REV  = 4096.0f;                    // [doc] STS spec sheet: 360 deg = 0..4096
constexpr float   DEG_PER_COUNT   = 360.0f / COUNTS_PER_REV;    // 0.0879 deg
constexpr float   SPEED_UNIT_DPS  = 0.732f * 6.0f;              // [doc] 0.732 rpm per unit x 6 deg/s per rpm = 4.392 deg/s
constexpr float   CURRENT_UNIT_MA = 6.5f;                       // [doc] memory table, present current

// ---------------------------------------------------------------- STS3032 limits
// [doc] STS3032-C001 spec sheet (feetech.cn/Data/feetechrc/upload/file/20200611/6372749220559698399729459.pdf),
// at 6 V: no-load speed 0.09 s per 60 deg, peak stall torque 4.5 kg.cm, stall current 1.2 A,
// operating temperature -15 to 70 deg C. Feedback listed by the spec sheet: position, temperature,
// speed, voltage, load. Present current is NOT in that list (see CURRENT_FEEDBACK_VERIFIED below).
constexpr float NO_LOAD_SPEED_DPS     = 60.0f / 0.09f;   // [derived] 666.7 deg/s at the servo shaft
constexpr float STALL_TORQUE_KGCM     = 4.5f;
constexpr float RATED_TORQUE_KGCM     = 1.5f;            // [doc] docs/overview/SCALE.md servo table (rated 1.5 kg.cm / 400 mA at 6 V)
constexpr float MAX_OPERATING_TEMP_C  = 70.0f;
// [doc] docs/overview/SCALE.md flags 4.8-6 V (product page) against 4-7.4 V (spec sheet); design is 6.0 V.
constexpr uint8_t VOLTAGE_MIN_DV      = 48;   // 4.8 V in 0.1 V units: below the product-page minimum
constexpr uint8_t VOLTAGE_MAX_DV      = 74;   // 7.4 V: above the spec-sheet maximum

// Whether the STS3032 reports a usable present current is not established: the spec sheet's
// feedback list omits it, and the memory table's phase BIT5 marks an integrated H-bridge variant
// with "no current feedback". The module therefore decides contact from present load and position
// error, and reads current only when HandController::setUseCurrent(true) after bench B20.
constexpr bool CURRENT_FEEDBACK_VERIFIED = false;

// ---------------------------------------------------------------- joint ranges (deg, flexion positive)
// [doc] cad/finger_joint.scad: AAOS normative flexion (finger MCP 90, PIP 100, DIP 90; thumb MCP 50,
// IP 80; thumb CMC 15 flexion). Extension stops are 0 in V1 (MCP hyperextension not used).
// The thumb CMC CAD extension of 20 deg is not used: the range here is 0 to +15 (conservative).
constexpr float ROM_MAX_DEG[NUM_JOINTS] = {
    90.0f, 100.0f, 90.0f,    // index   MCP PIP DIP
    90.0f, 100.0f, 90.0f,    // middle
    90.0f, 100.0f, 90.0f,    // ring
    90.0f, 100.0f, 90.0f,    // little
    15.0f,  50.0f, 80.0f,    // thumb   CMC MCP IP
    70.0f                    // thumb opposition (second CMC axis): AAOS abduction 0-70 [doc] cad/finger_joint.scad thumb_cmc_abd
};
constexpr float ROM_MIN_DEG = 0.0f;
// Opposition angle commanded by the PINCH grip. [none] design proposal: the full AAOS abduction
// range (70 deg). The angle at which the thumb pad meets the index pad depends on the turret lift
// and the finger curl and is not simulated; bench B26 sets it. The joint stops on contact.
constexpr float PINCH_OPPOSITION_DEG = 70.0f;

// ---------------------------------------------------------------- spool mapping (design estimates)
// [doc] docs/overview/SCALE.md: 5 mm radius tendon spool. [doc] docs/sim/SIM_RESULTS.md section 5: flexor line
// length change over the ROM (finger MCP 6.17 mm / 90 deg, PIP 6.56 mm / 100 deg, DIP 5.12 mm /
// 90 deg; thumb CMC extensor 1.31 mm / 15 deg because the CMC flexor shows -0.05 mm, thumb MCP
// 3.26 mm / 50 deg, IP 5.57 mm / 80 deg). Spool deg per joint deg = (dL / 5 mm) in deg / ROM.
// [derived] These are linear design estimates for a plain 5 mm spool. Lock 4 replaces the springs
// with stepped printed spools whose CAD is not drawn (docs/DECISIONS.md), so the true ratios are
// unknown until the bench: HandCalibration::valid stays false until B19 fills them in.
constexpr float SPOOL_RADIUS_MM = 5.0f;
constexpr float DESIGN_SPOOL_DEG_PER_JOINT_DEG[NUM_JOINTS] = {
    0.7856f, 0.7517f, 0.6519f,   // 6.17/5 rad = 70.7 deg /90 ; 6.56/5 = 75.2 /100 ; 5.12/5 = 58.7 /90
    0.7856f, 0.7517f, 0.6519f,
    0.7856f, 0.7517f, 0.6519f,
    0.7856f, 0.7517f, 0.6519f,
    1.0008f, 0.7471f, 0.7978f,   // thumb: 1.31/5 = 15.0 deg /15 ; 3.26/5 = 37.4 /50 ; 5.57/5 = 63.8 /80
    1.2000f                     // opposition: drum radius 6 mm / spool radius 5 mm [none] drum radius is a CAD proposal
};

// [doc] docs/sim/SIM_RESULTS.md section 5 "Distal loop passes through" table: distal motion in degrees
// if uncompensated, divided by the proximal joint's ROM. [derived] Linear approximation. The sign
// is not known (firmware/NOTES.md says fix it on the bench), so HandCalibration::coupling_sign
// defaults to 0 (compensation off).
struct CouplingEntry { uint8_t distal; uint8_t proximal; float deg_per_deg; };
constexpr int NUM_COUPLINGS_PER_FINGER = 3;
constexpr CouplingEntry FINGER_COUPLING[NUM_COUPLINGS_PER_FINGER] = {
    {1, 0, 15.3f / 90.0f},     // PIP loop through MCP
    {2, 0, 17.2f / 90.0f},     // DIP loop through MCP
    {2, 1, 11.1f / 100.0f}     // DIP loop through PIP
};
constexpr CouplingEntry THUMB_COUPLING[NUM_COUPLINGS_PER_FINGER] = {
    {1, 0, 13.1f / 15.0f},     // thumb MCP loop through CMC
    {2, 0, 14.5f / 15.0f},     // thumb IP loop through CMC
    {2, 1, 10.8f / 50.0f}      // thumb IP loop through MCP
};

// ---------------------------------------------------------------- speed, timing
// Servo-side speed cap: 50 % of the spec-sheet no-load speed. [none] the 50 % derating is a design
// proposal; the 667 deg/s base is [derived] from the spec sheet.
constexpr float SPOOL_SPEED_LIMIT_DPS = NO_LOAD_SPEED_DPS * 0.5f;
// Default grip closing duration 0.5 s. [doc] human aperture closure time 480-654 ms (peak aperture
// to end of grasp), Table 1 of "Role of vision in aperture closure control during reach-to-grasp
// movements", PMC2093960. The planner lengthens it when the speed limit demands.
constexpr float DEFAULT_CLOSE_TIME_S = 0.5f;
constexpr float DEFAULT_OPEN_TIME_S  = 0.5f;   // [none] same as closing; human release timing is TBD
// Human peak joint speeds in a fast grip, for the later human-baseline test only (not used in
// control). [doc] Li et al., Biomimetics 2023, 8(2):244, Table 3, flexion peak velocity deg/s:
// long fingers DIP 1110, PIP 1394, MCP 1260; thumb IP 738, MCP 375.

constexpr uint32_t LOOP_PERIOD_MS = 10;        // [doc] config.h LOOP_PERIOD_MS
constexpr uint8_t  FEEDBACK_READS_PER_TICK = 5; // [none] 15 joints polled in 3 ticks (30 ms)

// ---------------------------------------------------------------- force limiting
// Torque cap per finger servo, in 0.1 % of maximum torque (register 0x30).
// [derived] rated / stall = 1.5 / 4.5 kg.cm = 0.333: the cap is the rated torque, so a stalled
// finger cannot exceed the servo's rated continuous torque.
constexpr uint16_t DEFAULT_TORQUE_CAP_PERMILLE = 333;
constexpr uint16_t HOLD_TORQUE_PERMILLE        = 250;   // [none] 75 % of the cap once in contact
constexpr uint16_t HARD_TORQUE_CEILING_PERMILLE = 500;  // [none] setters clamp here, below stall (1000)
// Contact detection (per joint): present load magnitude at or above the threshold, AND the finger
// lagging its commanded position by at least the error threshold, for N consecutive samples.
// All three are [none]; B20 measures the free-motion load and lag they must clear.
constexpr uint16_t CONTACT_LOAD_PERMILLE = 266;   // 80 % of the default cap
constexpr uint16_t CONTACT_ERROR_COUNTS  = 40;    // 3.5 deg at the spool
constexpr uint8_t  CONTACT_SAMPLES       = 3;
constexpr uint32_t CONTACT_BLANKING_MS   = 120;   // ignore the start-up transient after a new command
constexpr int16_t  SQUEEZE_COUNTS        = 30;    // commanded offset past the contact position (holds the object)
// Thermal: derate at 60 C, fault at 65 C (the spec-sheet limit is 70 C). [none] margins.
constexpr uint8_t  TEMP_DERATE_C = 60;
constexpr uint8_t  TEMP_FAULT_C  = 65;
constexpr uint8_t  FEEDBACK_FAIL_LIMIT = 5;        // [none] consecutive failed reads before a comm fault

}  // namespace HandConfig
