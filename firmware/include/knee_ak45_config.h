// AK45-10 V3.0 knee actuators over CAN: every constant of the knee module, with its source.
// Source tags as in docs/BENCH_PROCEDURES.md: [doc] quoted from a named document, [derived] computed
// from repo numbers, [none] no source: an estimate or a choice, to be fitted or confirmed on the bench
// (B32). Design and decisions: docs/overview/SYSTEMS_SPEC.md section 16 and firmware/NOTES.md.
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
    constexpr int      PIN_CAN_TX       = 13;       // Jade's call for Craig's review: free pin (docs/electrical/pinout.md)
    constexpr int      PIN_CAN_RX       = 14;       // Jade's call for Craig's review: free pin (docs/electrical/pinout.md)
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

    // MIT ranges for the AK45-10 [doc] SW 2.2 "Parameter Range" table (page 31): speed -20..20 rad/s and
    // torque -8..8 N*m in the AK45-10 row; position -12.56..12.56 rad, Kp 0-500 and Kd 0-5 in merged cells
    // that span every model, the AK45-10 included (SW's pack_cmd example uses the same P_MIN/P_MAX).
    // PM 4.4.1's MIT examples reproduce with +-12.5 rad instead (an older range; test EX_RANGES); B32 step (c)
    // confirms on the drivers. A wrong range by 0.06 rad would put about 0.65 deg of error at 135 deg.
    constexpr AkCan::MitRanges MIT = { -12.56f, 12.56f, -20.0f, 20.0f, -8.0f, 8.0f, 0.0f, 500.0f, 0.0f, 5.0f };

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

    // ---- Controlled lowering (Craig 2026-12-09 10:57 PM PT; docs/mechanical/GAIT_GAP_PROPOSAL.md section 14) ----
    constexpr float    LOWER_RATE1_DPS   = 30.0f;   // stance to 90 deg
    constexpr float    LOWER_MID_DEG     = 90.0f;
    constexpr uint32_t LOWER_HOLD_MS     = 2000;    // hold at 90 deg
    constexpr float    LOWER_RATE2_DPS   = 10.0f;   // 90 to 135 deg
    constexpr float    LOWER_END_DEG     = 135.0f;
    constexpr uint32_t LOWER_WATCHDOG_MS = 15000;   // full cut 15 s after the trigger (Jade's call, section 14.4)
    constexpr float    LOWER_DONE_TOL_DEG = 3.0f;   // [none] read-back within 3 deg of 135 = done
    constexpr uint32_t LOWER_DONE_GRACE_MS = 500;   // [none] cut this long after the profile ends even if the
                                                    // read-back never arrives

    // ---- Lifted window at the end of the power-loss lowering (Craig 2026-12-10 12:23 AM PT: lift the heat
    //      throttle and the battery current-limit cap for the final part so the knee holds the profile to
    //      135 deg; 12:42 AM PT: in every lowering except an operator-requested one). Bounds, Jade's call for Craig's review (docs/overview/SYSTEMS_SPEC.md 16.7): ----
    constexpr float    LIFT_START_DEG    = 30.0f;   // profile setpoint at or past 30 deg knee flexion: the
                                                    // required torque first exceeds the 2.0 N*m floor at
                                                    // 32.75 deg at HD, the worst size (bom/ak45_study.py)
    constexpr float    LIFT_MAX_NM       = 7.0f;    // = the 7 N*m peak; the largest need is 6.42 N*m (M, 135 deg)
    constexpr uint32_t LIFT_TIME_CAP_MS  = 10000;   // from entering the window: planned 8.5 s (30 -> 90 at
                                                    // 30 deg/s 2 s, 2 s hold, 90 -> 135 at 10 deg/s 4.5 s) + 1.5 s

    // ---- Thermal model and thresholds (aligned 2026-12-10 with docs/thermal/KNEE_THERMAL.md, the two-exponential fit
    //      to CubeMars's AK45-10 V3.0 temperature-rise curves; every value is an estimate for the B32 / K1 fit) ----
    // Two signals per knee:
    //   NTC    = the driver-reported temperature (0x29 Data[6]); the quantity KNEE_THERMAL.md models.
    //            Rest window and over-temperature fault act on it.
    //   T_est  = NTC + dT, dT first order (below): a lead term for the winding above the sensor during
    //            current bursts. Only the torque derate acts on it.
    // dT steady at the rated 1.9 A = the fit's fast part at the rated 2.5 N*m without the moving-loss term:
    // 0.344 x 10.63 K/(N*m)^2 x 2.5^2 = 22.8 K [derived, KNEE_THERMAL.md section 2]; tau = the fit's fast
    // time constant t1 = 70.5 s (1.17 min) [derived, same]. Reading the fast part as the winding's lead over the sensor
    // is an estimate (CubeMars does not say where the NTC sits).
    constexpr float TH_DT_RATED_K   = 22.8f;
    constexpr float TH_TAU_S        = 70.5f;
    // Derate curve on T_est (Jade's call for Craig's review; bench fit B32):
    constexpr float TH_DERATE_START_C = 80.0f; // full peak torque at or below (KNEE_THERMAL.md placeholder throttle)
    constexpr float TH_RATED_C        = 90.0f; // linear down to the rated torque here
    constexpr float TH_FLOOR_C        = 95.0f; // linear down to the floor here
    constexpr float TORQUE_FLOOR_NM   = 2.0f;  // [none] above the 1.65-1.71 N*m two-leg stance hold without
                                               // the spring (AK45 study estimate), so the stance never sags
    // Rest window on the NTC reading (Jade's call for Craig's review): enter at the 80 C placeholder throttle
    // of KNEE_THERMAL.md, so a two-leg hold below 1.74 / 1.44 / 1.23 N*m (skin factor 1.0 / 1.5 / 2.0, 40 C
    // air) never rests, and a one-leg hold (2.8-3.0 N*m) rests after about 2.1-2.8 min.
    constexpr float TH_REST_ENTER_C   = 80.0f; // rest window starts (hand-off to the stage-1 spring stance)
    constexpr float TH_REST_EXIT_C    = 70.0f; // rest window may end at or below this ...
    constexpr uint32_t REST_MIN_MS    = 60000; // ... and after at least this long [none]
    constexpr float REST_HANDOFF_DPS  = 10.0f; // [none] knee moves to the spring stance at this rate
    constexpr float TH_FAULT_C        = 83.0f; // NTC: fault and controlled lowering. Craig 2026-12-10 12:42 AM PT: low
                                               // enough that a lowering which starts here ends under the driver's
                                               // 100 C maximum [doc] DRV 1.1 with the limits lifted, at every size
                                               // and skin factor, with at least 3 C margin: worst end 95.2 C
                                               // (96.2 C in the all-slow bound), bom/knee_lowering_window.py.
                                               // The drivers' own error codes 1 (motor over-temperature) and 6
                                               // (MOSFET) also fault, at their own, unpublished thresholds.

    // ---- Stage-2 spring release gate (GAIT_GAP_PROPOSAL section 15; B29). Craig: allowed only in supported postures. ----
    constexpr float STAGE2_ARMED_LIMIT_DEG = 100.0f;  // [doc] section 15.4: ARMED limits flexion to 100 deg
    constexpr float STAGE2_RELEASE_DEG     = 98.0f;   // [doc] section 15.4 sequence: reach 98 deg, hold, pulse

    // ---- Kill-switch and power-loss sense inputs (Jade's call for Craig's review; free pins in
    //      docs/electrical/pinout.md). Fail-safe: HIGH = healthy, LOW = trip, internal pull-down, so a broken or
    //      unplugged sense wire reads as a trip. The 3.3 V level shifting (optocoupler or divider) is for the
    //      fabricator. ----
    constexpr int      PIN_KILL_SENSE   = 15;   // main feed downstream of the hardware kill switch
    constexpr int      PIN_POWER_SENSE  = 21;   // battery bus present (pack side)
    // Leg-branch cut output (docs/electrical/ELECTRONICS.md section 6; Jade's call for Craig's review): active HIGH, LOW = run, with an
    // external 10 k pull-down so a reset or a dead MCU does not drop the legs. HIGH for 20 ms or more latches the leg
    // contactor K3 open; main.cpp drives it HIGH while KneeAk45::cutRequested() (state KNEE_CUT, latched).
    constexpr int      PIN_LEG_CUT      = 1;
    constexpr uint8_t  SENSE_DEBOUNCE_LOOPS = 3; // [none] 3 consecutive LOW reads (30 ms) = trip

    // ---- Battery current-limit shedding (Craig-decided 2026-12-09 11:00 PM PT; docs/overview/SYSTEMS_SPEC.md
    //      section 11). Leg factors per shed level 0-3; legs never below 85 %. The 6S thresholds are being
    //      recomputed by the power job (JAD-49): the amp thresholds live with the limit code, not here. ----
    constexpr float SHED_LEG_FACTOR[4] = { 1.0f, 1.0f, 1.0f, 0.85f };
    constexpr float SHED_LEG_FLOOR     = 0.85f;

    // ---- Bus current estimate for the limit's fallback path ----
    constexpr float LOSS_R_FACTOR   = 1.5f;   // [none] copper loss = 1.5 x R x Iq^2; within 7 % of the PP
                                              // test points (2.0 / 2.5 / 3.0 N*m) [derived], test_knee_ak45.py
    constexpr float STANDBY_W       = 1.0f;   // [doc] DRV 1.1 standby <= 1 W
}
