// AK45-10 V3.0 hip pitch actuators over CAN (Jade's delegated pick, Craig delegated 2026-12-11 9:59 PM PT; docs/DECISIONS.md entry of
// 9:59 PM PT, pick A). Same actuator, driver and bus as the knees: every actuator constant is the knee's (knee_ak45_config.h, with its
// sources); only the bus IDs and the joint geometry differ. Source tags as in knee_ak45_config.h: [doc], [derived], [none].
// Driver: HipPitchAk45 (hip_pitch_ak45.h, OPEN_FLAGS E114 item 1, 2026-12-11), wired into the stand firmware (main.cpp) on the knee
// bus through AkCanSplit. The output coupling (OUTPUT_PER_HIP_DEG) waits for the hip block redraw (for the fabricator).
#pragma once
#include <stdint.h>
#include "knee_ak45_config.h"

namespace HipPitchAk45Config {
    // ---- Bus ----
    constexpr uint8_t  CAN_ID_LEFT      = 3;        // Jade's call: same number as the left hip pitch servo ID (servo_map.h)
    constexpr uint8_t  CAN_ID_RIGHT     = 9;        // Jade's call: same number as the right hip pitch servo ID
    constexpr uint8_t  N_HIPS           = 2;
    constexpr uint32_t CAN_BITRATE      = KneeAk45Config::CAN_BITRATE;   // shared TWAI bus with the knees (pins 13 / 14)

    // ---- Actuator data (the knee's: same part) ----
    constexpr float TORQUE_PEAK_NM      = KneeAk45Config::TORQUE_PEAK_NM;    // 7.0 [doc]
    constexpr float TORQUE_RATED_NM     = KneeAk45Config::TORQUE_RATED_NM;   // 2.5 [doc]
    constexpr float GEAR_RATIO          = KneeAk45Config::GEAR_RATIO;        // 10:1 [doc]
    constexpr AkCan::MitRanges MIT      = KneeAk45Config::MIT;

    // ---- Joint geometry ----
    // Soft limits per size are JointLimits::SOFT_DEG[LJ_HIP_PITCH] (joint_limits.h, from JOINT_STOPS.md); they do not change with the motor.
    constexpr float OUTPUT_PER_HIP_DEG  = 1.0f;     // TBD: actuator output deg per hip pitch deg; 1.0 assumes direct drive (hip block redraw decides)
    // Controller torque budget at zero speed (sim/torque_budget_realistic.py: AK45-10 7.0 N m at 22.2 V; the MX-64AT graph gave 2.75).
    constexpr float CTRL_TORQUE_CAP_NM  = 7.0f;     // [derived]
    constexpr float FB_SANE_MARGIN_DEG  = 5.0f;     // [none] read-back this far outside the soft range = fault (the hard stops are 5 deg out)

    // ---- Control (starting values, tuned on the bench, B32 steps for IDs 3 / 9) ----
    constexpr float KP_RUN   = 20.0f;   // [none] N*m/rad, the knee's starting value: 7 N*m at 0.35 rad (20 deg) of error
    constexpr float KD_RUN   = 0.5f;    // [none] N*m*s/rad, the knee's starting value
    constexpr float KD_DAMP  = 0.8f;    // [none] DAMP state (fault, kill switch, knee lowering): damping only, the knee's lowering Kd
    constexpr float CMD_SLEW_DPS = 900.0f;   // [none] above the 13.4-15.4 rad/s (768-882 deg/s) fast-walk hip pitch peak (ACTUATOR_SIZING_1P4 table 6b)
    constexpr uint32_t FB_TIMEOUT_MS = KneeAk45Config::FB_TIMEOUT_MS;   // 50 ms, as the knees
}
