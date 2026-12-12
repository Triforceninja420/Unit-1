#pragma once
#include <stdint.h>

// Active scale: 450-600 mm class. See docs/overview/SCALE.md.
// Do not paste 160 cm / 8-14 kg retired/superseded/docs/FRAME.md numbers here.

namespace EndoskeletonConfig {
    constexpr float L1 = 110.0f;
    constexpr float L2 = 110.0f;

    // Stance target for the 110 mm links (size S): the straighter stance, Craig-approved default 2026-12-09
    // 10:40 PM PT (sim step 4): (-15, -214.3) mm = 25.0 deg knee flexion. Per size (links 110 mm x s, x = -15 mm x s):
    //   straighter (default): S -214.3 (25.0 deg); M -248.6 (20.0); L -282.7 (15.5); HD -283.0 (14.5);
    //                         HD-S -232.3 (20.0); HD-M -266.2 (16.0) mm
    //   previous (t331u):     S -212.0 (29.95 deg); M -246.9 (24.0); L -281.4 (19.0); HD -282.2 (17.0) mm
    // These need L1 / L2 scaled to match.
    constexpr float STANCE_X_MM = -15.0f;
    constexpr float STANCE_Y_MM = -214.3f;
    // Tendon sheath lost-motion compensation (Craig-approved t331u): sheath ID 1.0 mm over a 0.8 mm line.
    // Add SHEATH_GAP_MM per radian of sheath bend to the spool command (firmware/NOTES.md).
    constexpr float SHEATH_GAP_MM = 0.2f;

    constexpr uint32_t SERIAL_DEBUG_BAUD = 115200;
    constexpr uint32_t BUS_SERVO_BAUD    = 1000000;

    constexpr uint8_t PIN_BUS_RX         = 16;
    constexpr uint8_t PIN_BUS_TX         = 17;
    constexpr uint8_t PIN_BUS_DIR        = 18;
    constexpr bool    BUS_USE_DIR_PIN    = true;
    constexpr uint8_t PIN_I2C_SDA        = 8;
    constexpr uint8_t PIN_I2C_SCL        = 9;
    constexpr uint8_t PIN_STATUS_LED     = 2;
    constexpr uint8_t PIN_SERVO_ENABLE   = 5;
    constexpr bool    SERVO_ENABLE_ACTIVE_HIGH = true;

    constexpr float   STEPS_PER_DEGREE      = 4096.0f / 360.0f;
    constexpr int16_t SERVO_CENTER_COUNT    = 2048;
    constexpr uint8_t STS_REG_GOAL_POSITION = 0x2A;

    constexpr uint32_t LOOP_PERIOD_MS = 10;
}

struct LegJoints {
    uint8_t hip_yaw;
    uint8_t hip_roll;
    uint8_t hip_pitch;
    uint8_t knee;
    uint8_t ankle_pitch;
    uint8_t ankle_roll;
};

const LegJoints LEFT_LEG  = {1, 2, 3, 4, 5, 6};
const LegJoints RIGHT_LEG = {7, 8, 9, 10, 11, 12};

struct LegAngles {
    float hip_pitch_deg;
    float knee_deg;
    float ankle_pitch_deg;
};
