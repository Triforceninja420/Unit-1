// AK45-10 V3.0 knee actuators over CAN: every constant of the knee module, with its source.
// Source tags as in docs/BENCH_PROCEDURES.md: [doc] quoted from a named document, [derived] computed
// from repo numbers, [none] no source: an estimate or a choice, to be fitted or confirmed on the bench
// (B32). Design and decisions: docs/SYSTEMS_SPEC.md section 16 and firmware/NOTES.md.
// Documents (all fetched 2026-12-09):
//   PM  = AK Series Product Manual V3.2.0, https://www.cubemars.com/data/cms/202602/
//         ak-series-prodcut-manual-v3-2-0-for-ak-3-0-robotic-actuator.pdf (sha256 ab1b62b9...20ea225)
//   SW  = V3 Drive Software User Manual V1.0.1 (2026-06-16, adds the AK45-10 MIT row),
//         https://www.cubemars.com/data/cms/202610/ak-series-motor-module-v3-driver-software-user-manual-en.pdf
//         (sha256 c54e3ec9...cfa3a567)
//   DRV = AK48-2405-2D-A2 Driver Manual V1.0.0 (the AK45-10 V3.0 driver), https://www.cubemars.com/data/cms/
//         202610/ak48-2405-2d-a2-drive-installation-instructions.pdf (sha256 bade8caa...434c4d8608b)
//   PP  = https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html (specification table)
#pragma once
#include <stdint.h>
#include "ak_can.h"

namespace KneeAk45Config {
    // ---- Bus and wiring ----
    constexpr uint32_t CAN_BITRATE      = 1000000;  // [doc] DRV 1.1 and PM 1.1: 1 Mbps
    constexpr int      PIN_CAN_TX       = 13;       // Jade's call for Craig's review: free pin (docs/pinout.md)
    constexpr int      PIN_CAN_RX       = 14;       // Jade's call for Craig's review: free pin (docs/pinout.md)
    constexpr uint8_t  CAN_ID_LEFT      = 4;        // Jade's call: same number as the old left knee servo ID
    constexpr uint8_t  CAN_ID_RIGHT     = 10;       // Jade's call: same number as the old right knee servo ID
    constexpr uint8_t  N_KNEES          = 2;

    // ---- Actuator data ----
    constexpr float POLE_PAIRS          = 14.0f;    // [doc] PP
    constexpr float GEAR_RATIO          = 10.0f;    // [doc] PP, 10:1
    constexpr float TORQUE_PEAK_NM      = 7.0f;     // [doc] PP
    constexpr float TORQUE_RATED_NM     = 2.5f;     // [doc] PP (continuous)
    constexpr float CURRENT_RATED_A     = 1.9f;     // [doc] PP (V3.0 row; the older single-encoder row says 2.1 A)
    constexpr float CURRENT_PEAK_A      = 5.0f;     // [doc] PP
    constexpr float PHASE_RESISTANCE_OHM = 2.2f;    // [doc] PP, 2200 mOhm (line or phase basis not stated: TBD)
    constexpr float KT_MIT_NM_PER_A     = 1.1286f;  // [doc] SW 2.2 table, AK45-10 torque coefficient (PP lists
                                                    // 0.127 N*m/A, motor side; 1.27 at the output: TBD, B32)
    constexpr float BUS_V_MIN_DRIVER    = 15.0f;    // [doc] DRV 1.1 allowable working voltage 15-28 V
    constexpr float BUS_V_MAX_DRIVER    = 28.0f;    // [doc] DRV 1.1
    constexpr float DRIVER_T_MAX_C      = 100.0f;   // [doc] DRV 1.1 maximum allowable driver board temperature
    constexpr float AMBIENT_T_MAX_C     = 50.0f;    // [doc] PP operating ambient -20..50 C

    // MIT ranges for the AK45-10. Speed and torque: [doc] SW 2.2 table (-20..20 rad/s, -8..8 N*m).
    // Position +-12.5 rad and Kp 0-500, Kd 0-5: TBD for the AK45-10. Neither manual lists them for this
    // model; they are the values that reproduce PM 4.4.1's MIT examples bit for bit (PM 4.2 lists 0-500 /
    // 0-5 for the AK80-9 only). B32 step (c) confirms them before any loaded test.
    constexpr AkCan::MitRanges MIT = { -12.5f, 12.5f, -20.0f, 20.0f, -8.0f, 8.0f, 0.0f, 500.0f, 0.0f, 5.0f };

    // ---- Joint geometry ----
    constexpr float KNEE_ROM_MIN_DEG    = 0.0f;     // knee ROM 0-135 deg (spec)
    constexpr float KNEE_ROM_MAX_DEG    = 135.0f;
    constexpr float FB_SANE_MIN_DEG     = -5.0f;    // [none] read-back outside ROM -5 / +5 deg = fault
    constexpr float FB_SANE_MAX_DEG     = 140.0f;
    constexpr float OUTPUT_PER_KNEE_DEG = 1.0f;     // TBD: actuator output deg per knee deg; 1.0 assumes the
                                                    // knee block couples the output 1:1 (item 2 CAD decides)
    constexpr float CMD_SLEW_DPS        = 600.0f;   // [none] above the 505-576 deg/s human target, so the
                                                    // gait is not limited; stops step commands

    // ---- Control (starting values, tuned on the bench, B32) ----
    constexpr float KP_RUN   = 20.0f;   // [none] N*m/rad: 7 N*m at 0.35 rad (20 deg) of error
    constexpr float KD_RUN   = 0.5f;    // [none] N*m*s/rad
    constexpr float KP_LOWER = 20.0f;   // [none]
    constexpr float KD_LOWER = 0.8f;    // [none]
    constexpr uint32_t CONTROL_PERIOD_MS = 10;   // main loop (config.h LOOP_PERIOD_MS)

    // ---- Timeouts and CAN-loss fault ----
    constexpr uint32_t FB_TIMEOUT_MS     = 50;   // [none] 5 control periods; the drivers' periodic feedback is
                                                 // set to 500 Hz in CubeMars Tool (B32) [none]
    constexpr uint32_t ENABLE_WAIT_MS    = 200;  // [none] both knees must report within this before RUN
    constexpr uint8_t  TX_FAIL_LIMIT     = 5;    // [none] consecutive failed sends = CAN fault
    constexpr uint8_t  BUS_OFF_RECOVERIES = 1;   // [none] one TWAI recovery attempt, then CAN fault
    constexpr uint8_t  DISABLE_RETRIES   = 10;   // [none] disable frames per knee until the 0x77 answer

    // ---- Controlled lowering (Craig 2026-12-09 10:57 PM PT; docs/GAIT_GAP_PROPOSAL.md section 14) ----
    constexpr float    LOWER_RATE1_DPS   = 30.0f;   // stance to 90 deg
    constexpr float    LOWER_MID_DEG     = 90.0f;
    constexpr uint32_t LOWER_HOLD_MS     = 2000;    // hold at 90 deg
    constexpr float    LOWER_RATE2_DPS   = 10.0f;   // 90 to 135 deg
    constexpr float    LOWER_END_DEG     = 135.0f;
    constexpr uint32_t LOWER_WATCHDOG_MS = 15000;   // full cut 15 s after the trigger (Jade's call, section 14.4)
    constexpr float    LOWER_DONE_TOL_DEG = 3.0f;   // [none] read-back within 3 deg of 135 = done
    constexpr uint32_t LOWER_DONE_GRACE_MS = 500;   // [none] cut this long after the profile ends even if the
                                                    // read-back never arrives

    // ---- Thermal model (first order, winding rise over the NTC; estimates for the B32 fit) ----
    constexpr float TH_DT_RATED_K   = 25.0f;   // [none] steady winding rise over the NTC at the rated current
    constexpr float TH_TAU_S        = 60.0f;   // [none] winding-to-NTC time constant
    // Derate curve on the winding estimate (Jade's call for Craig's review; bench fit B32):
    constexpr float TH_DERATE_START_C = 70.0f; // full peak torque at or below
    constexpr float TH_RATED_C        = 85.0f; // linear down to the rated torque here
    constexpr float TH_FLOOR_C        = 90.0f; // linear down to the floor here
    constexpr float TORQUE_FLOOR_NM   = 2.0f;  // [none] above the 1.65-1.71 N*m two-leg stance hold without
                                               // the spring (AK45 study estimate), so the stance never sags
    constexpr float TH_REST_ENTER_C   = 85.0f; // rest window starts (hand-off to the stage-1 spring stance)
    constexpr float TH_REST_EXIT_C    = 70.0f; // rest window may end below this ...
    constexpr uint32_t REST_MIN_MS    = 60000; // ... and after at least this long [none]
    constexpr float REST_HANDOFF_DPS  = 10.0f; // [none] knee moves to the spring stance at this rate
    constexpr float TH_FAULT_C        = 95.0f; // winding estimate or NTC: fault and controlled lowering
                                               // (5 C under the driver's 100 C maximum [doc] DRV 1.1)

    // ---- Battery current-limit shedding (Craig-decided 2026-12-09 11:00 PM PT; docs/SYSTEMS_SPEC.md
    //      section 11). Leg factors per shed level 0-3; legs never below 85 %. The 6S thresholds are being
    //      recomputed by the power job (JAD-49): the amp thresholds live with the limit code, not here. ----
    constexpr float SHED_LEG_FACTOR[4] = { 1.0f, 1.0f, 1.0f, 0.85f };
    constexpr float SHED_LEG_FLOOR     = 0.85f;

    // ---- Bus current estimate for the limit's fallback path ----
    constexpr float LOSS_R_FACTOR   = 1.5f;   // [none] copper loss = 1.5 x R x Iq^2; within 7 % of the PP
                                              // test points (2.0 / 2.5 / 3.0 N*m) [derived], test_knee_ak45.py
    constexpr float STANDBY_W       = 1.0f;   // [doc] DRV 1.1 standby <= 1 W
}
