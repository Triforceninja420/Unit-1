// Unit-1 stand firmware V0.8 (ESP32-S3-DevKitC-1, PlatformIO).
// Open-loop stand with IMU PD trim; not a walk. Servo enable stays LOW until the IMU
// initialises. The servo bus is TX-only (no ack, current or temperature read-back).
// Pins and constants: config.h. Servo IDs and the other two controller lines: docs/electrical/pinout.md.
// Knees (Craig 2026-12-09 11:37 PM PT): two CubeMars AK45-10 V3.0 on the CAN bus (TWAI, GPIO 13 / 14),
// driven by KneeAk45 (knee_ak45.h); they no longer get STS frames. The knees refuse to enable until a
// bench calibration is loaded (docs/BENCH_PROCEDURES.md B32).
// Hip pitch (2026-12-11, OPEN_FLAGS E114 item 1): two AK45-10 on the same CAN bus (IDs 3 / 9), driven by HipPitchAk45
// (hip_pitch_ak45.h); AkCanSplit routes the bus feedback to the knees and the hips. They refuse to enable until a bench
// calibration is loaded, as the knees.
#include <Arduino.h>
#include <math.h>
#include "config.h"
#include "balance_controller.h"
#include "knee_ak45.h"
#include "knee_ak45_config.h"
#include "knee_can_twai.h"
#include "hip_pitch_ak45.h"
#include "hip_pitch_ak45_config.h"

uint32_t last_loop_time = 0;
bool imu_ok = false;
bool servos_enabled = false;

static KneeCanTwai knee_can;
static AkCanSplit can_split(knee_can);             // one TWAI bus: knee IDs 4 / 10, hip pitch IDs 3 / 9
static KneeAk45 knees(can_split.knees());
// The stand pose is the size-S stance (config.h STANCE_X_MM / STANCE_Y_MM), so the hip pitch soft range is the S row.
static HipPitchAk45 hips(can_split.hips(), JointLimits::SZ_S);
static bool knee_enable_logged = false;
static bool hip_enable_logged = false;
static float knee_cmd_deg = 0.0f;
static float hip_cmd_deg[2] = {0.0f, 0.0f};        // sim convention (JOINT_STOPS.md 3.4): flexion negative

// Kill-switch and power-loss sense inputs to the knee lowering (knee_ak45_config.h; docs/electrical/pinout.md).
// Fail-safe: HIGH = healthy; a LOW read (or a broken wire, internal pull-down) for SENSE_DEBOUNCE_LOOPS
// consecutive loops is a trip. The BMS trip has no wire of its own (BMS link optional, docs/electrical/pinout.md): a BMS
// trip opens the main contactor K1, so +B collapses and the kill sense (KILL_SENSE on +B) sees it, not the
// power sense (pack side); docs/electrical/ELECTRONICS.md section 6.
static uint8_t kill_low_loops = 0, power_low_loops = 0;
static bool senseTrip(int pin, uint8_t &low_loops) {
    if (digitalRead(pin) == LOW) { if (low_loops < 255) low_loops++; }
    else low_loops = 0;
    return low_loops >= KneeAk45Config::SENSE_DEBOUNCE_LOOPS;
}
static bool readKillSwitch() { return senseTrip(KneeAk45Config::PIN_KILL_SENSE, kill_low_loops); }
static bool readBmsTrip()    { return false; }
static bool readPowerLoss()  { return senseTrip(KneeAk45Config::PIN_POWER_SENSE, power_low_loops); }

static int16_t degToCounts(float deg) {
    float raw = (float)EndoskeletonConfig::SERVO_CENTER_COUNT
              + (deg * EndoskeletonConfig::STEPS_PER_DEGREE);
    if (raw < 0.0f) raw = 0.0f;
    if (raw > 4095.0f) raw = 4095.0f;
    return (int16_t)raw;
}

bool solveLegIK(float target_x, float target_y, LegAngles &out) {
    float r_sq = (target_x * target_x) + (target_y * target_y);
    float r = sqrtf(r_sq);
    float l1 = EndoskeletonConfig::L1;
    float l2 = EndoskeletonConfig::L2;
    float max_reach = l1 + l2;
    float min_reach = fabsf(l1 - l2);

    if (r > max_reach || r < min_reach || r < 1.0f) {
        return false;
    }

    float cos_knee = (r_sq - (l1 * l1) - (l2 * l2)) / (2.0f * l1 * l2);
    cos_knee = constrain(cos_knee, -1.0f, 1.0f);
    float knee_rad = acosf(cos_knee);

    float alpha = atan2f(target_x, -target_y);
    float beta = atan2f(l2 * sinf(knee_rad), l1 + (l2 * cos_knee));
    // Knee-forward solution for every target (the old `side` flip picked the backward-knee solution for x >= 0),
    // and a level sole: the shank is at (hip - knee) from vertical, so ankle = hip - knee in this frame
    // (was -(hip + knee), off by 2 x hip). Sim step 4 (2026-12-10, Jade's call, ref. docs/BENCH_PROCEDURES.md B25).
    float hip_rad = alpha + beta;
    float ankle_rad = hip_rad - knee_rad;

    const float rad2deg = 180.0f / (float)M_PI;
    out.hip_pitch_deg   = hip_rad * rad2deg;
    out.knee_deg        = knee_rad * rad2deg;
    out.ankle_pitch_deg = ankle_rad * rad2deg;
    return true;
}

void sendBusServoPosition(HardwareSerial &bus, uint8_t servo_id, int16_t position_raw, uint16_t time_ms) {
    uint8_t packet[11];
    packet[0] = 0xFF;
    packet[1] = 0xFF;
    packet[2] = servo_id;
    packet[3] = 0x07;
    packet[4] = 0x03;
    packet[5] = EndoskeletonConfig::STS_REG_GOAL_POSITION;
    packet[6] = (uint8_t)(position_raw & 0xFF);
    packet[7] = (uint8_t)((position_raw >> 8) & 0xFF);
    packet[8] = (uint8_t)(time_ms & 0xFF);
    packet[9] = (uint8_t)((time_ms >> 8) & 0xFF);

    uint8_t checksum = 0;
    for (int i = 2; i <= 9; i++) {
        checksum += packet[i];
    }
    packet[10] = ~checksum;

    if (EndoskeletonConfig::BUS_USE_DIR_PIN) {
        digitalWrite(EndoskeletonConfig::PIN_BUS_DIR, HIGH);
    }
    bus.write(packet, sizeof(packet));
    bus.flush();
    if (EndoskeletonConfig::BUS_USE_DIR_PIN) {
        digitalWrite(EndoskeletonConfig::PIN_BUS_DIR, LOW);
    }
}

static void setServoEnable(bool on) {
    servos_enabled = on;
    uint8_t level = on
        ? (EndoskeletonConfig::SERVO_ENABLE_ACTIVE_HIGH ? HIGH : LOW)
        : (EndoskeletonConfig::SERVO_ENABLE_ACTIVE_HIGH ? LOW : HIGH);
    digitalWrite(EndoskeletonConfig::PIN_SERVO_ENABLE, level);
}

void setup() {
    Serial.begin(EndoskeletonConfig::SERIAL_DEBUG_BAUD);

    pinMode(EndoskeletonConfig::PIN_STATUS_LED, OUTPUT);
    pinMode(KneeAk45Config::PIN_KILL_SENSE, INPUT_PULLDOWN);
    pinMode(KneeAk45Config::PIN_POWER_SENSE, INPUT_PULLDOWN);
    digitalWrite(KneeAk45Config::PIN_LEG_CUT, LOW);   // LOW = run; set the level before the pin becomes an output
    pinMode(KneeAk45Config::PIN_LEG_CUT, OUTPUT);
    pinMode(EndoskeletonConfig::PIN_SERVO_ENABLE, OUTPUT);
    pinMode(EndoskeletonConfig::PIN_BUS_DIR, OUTPUT);
    digitalWrite(EndoskeletonConfig::PIN_BUS_DIR, LOW);
    setServoEnable(false);

    Serial1.begin(EndoskeletonConfig::BUS_SERVO_BAUD, SERIAL_8N1,
                  EndoskeletonConfig::PIN_BUS_RX, EndoskeletonConfig::PIN_BUS_TX);

    if (!knee_can.begin()) {
        Serial.println("[ERROR] Knee CAN (TWAI) start failed. Knees stay off.");
    }
    // No bench calibration exists yet (B32): KneeAk45::enable() and HipPitchAk45::enable() refuse until setCalibration() gets one.

    imu_ok = initIMU();
    if (!imu_ok) {
        Serial.println("[ERROR] IMU init failed. Enable stays OFF.");
    } else {
        Serial.println("[OK] IMU up. Asserting servo enable.");
        setServoEnable(true);
    }

    last_loop_time = millis();
}

void loop() {
    uint32_t now = millis();
    if ((now - last_loop_time) < EndoskeletonConfig::LOOP_PERIOD_MS) {
        return;
    }
    float dt = (now - last_loop_time) / 1000.0f;
    last_loop_time = now;

    if (imu_ok) {
        updateOrientation(dt);
    }

    BalanceOffsets trim = {0.0f, 0.0f};
    if (imu_ok) {
        trim = computeStabilizationTrim(0.0f, 0.0f, dt);
    }

    LegAngles left_leg, right_leg;
    bool ik_ok = solveLegIK(EndoskeletonConfig::STANCE_X_MM, EndoskeletonConfig::STANCE_Y_MM, left_leg);
    if (ik_ok) {
        knee_cmd_deg = left_leg.knee_deg;
    }

    // Knees: runs every period (feedback, faults, lowering) whether or not the STS servos are enabled.
    KneeInputs kin;
    kin.cmd_deg[0] = kin.cmd_deg[1] = knee_cmd_deg;
    kin.tff_nm[0] = kin.tff_nm[1] = 0.0f;          // gravity / spring feed-forward: TBD (sim, item 5)
    kin.kill_switch = readKillSwitch();
    kin.bms_trip = readBmsTrip();
    kin.power_loss = readPowerLoss();
    kin.shed_level = 0;                           // two-level current limit not implemented yet
    kin.rest_stance_deg = knee_cmd_deg;           // this stand pose is the stage-1 spring stance
    // Stage-2 release (B29): allowed only in supported postures. No sit / kneel request and no supported-
    // posture or gate / seat sensor inputs exist yet (TBD), so the gate stays ARMED (flexion limited to 100 deg
    // outside the lowering).
    kin.stage2_release_request = false;
    kin.supported_posture = false;
    kin.stage2_gate_open = false;
    kin.stage2_seat_confirmed = false;
    if (servos_enabled && knees.state() == KNEE_OFF && knees.faults() == 0) {
        if (!knees.enable(now) && !knee_enable_logged) {
            Serial.println("[WARN] Knees not enabled: calibration missing or no CAN feedback.");
            knee_enable_logged = true;
        }
    }
    knees.update(now, kin);
    // Leg-branch cut: HIGH (latched state KNEE_CUT) opens the leg contactor K3; LOW = run (pull-down at the pin).
    digitalWrite(KneeAk45Config::PIN_LEG_CUT, knees.cutRequested() ? HIGH : LOW);

    // Hip pitch goals: the IK's hip angle is flexion-positive; the driver takes the sim convention (flexion negative), so the
    // sign flips here. The pitch trim term is the same as before the swap. The bench direction check (B32) sets cal.dir.
    if (ik_ok) {
        hip_cmd_deg[0] = -(left_leg.hip_pitch_deg - (trim.pitch_trim_deg * 0.5f));
        hip_cmd_deg[1] = hip_cmd_deg[0];               // right_leg = left_leg below: the stand is symmetric
    }
    HipInputs hin;
    hin.cmd_deg[0] = hip_cmd_deg[0];
    hin.cmd_deg[1] = hip_cmd_deg[1];
    hin.tff_nm[0] = hin.tff_nm[1] = 0.0f;           // gravity feed-forward: TBD (sim)
    hin.shed_level = kin.shed_level;
    hin.kill_switch = kin.kill_switch;
    hin.knee_lowering = (knees.state() == KNEE_LOWERING) || knees.singleKneeLowering(0) || knees.singleKneeLowering(1);
    hin.leg_cut = knees.cutRequested();
    if (servos_enabled && hips.state() == HIP_OFF && hips.faults() == 0) {
        if (!hips.enable(now) && !hip_enable_logged) {
            Serial.println("[WARN] Hip pitch not enabled: calibration missing or no CAN feedback.");
            hip_enable_logged = true;
        }
    }
    hips.update(now, hin);
    if (hips.lowerRequested()) knees.operatorLower(now);   // a hip pitch fault while driving: lower the knees (planned-stop caps)

    if (!servos_enabled || !ik_ok) {
        return;
    }
    right_leg = left_leg;

    float l_ankle_p = left_leg.ankle_pitch_deg + trim.pitch_trim_deg;
    float l_hip_p   = left_leg.hip_pitch_deg   - (trim.pitch_trim_deg * 0.5f);
    float r_ankle_p = right_leg.ankle_pitch_deg + trim.pitch_trim_deg;
    float r_hip_p   = right_leg.hip_pitch_deg   - (trim.pitch_trim_deg * 0.5f);

    float l_ankle_r = trim.roll_trim_deg;
    float l_hip_r   = trim.roll_trim_deg * 0.5f;
    float r_ankle_r = -trim.roll_trim_deg;
    float r_hip_r   = -trim.roll_trim_deg * 0.5f;

    // Hip pitch (IDs 3 / 9) is a CubeMars AK45-10 on CAN since 2026-12-11 9:59 PM PT (hip_pitch_ak45_config.h): no STS / Dynamixel
    // frame goes to it; HipPitchAk45 drives it above (hips.update). l_hip_p / r_hip_p are kept for the log only.
    (void)l_hip_p;
    (void)r_hip_p;
    sendBusServoPosition(Serial1, LEFT_LEG.ankle_pitch, degToCounts(l_ankle_p), 10);
    sendBusServoPosition(Serial1, LEFT_LEG.hip_roll,    degToCounts(l_hip_r), 10);
    sendBusServoPosition(Serial1, LEFT_LEG.ankle_roll,  degToCounts(l_ankle_r), 10);

    sendBusServoPosition(Serial1, RIGHT_LEG.ankle_pitch, degToCounts(r_ankle_p), 10);
    sendBusServoPosition(Serial1, RIGHT_LEG.hip_roll,    degToCounts(r_hip_r), 10);
    sendBusServoPosition(Serial1, RIGHT_LEG.ankle_roll,  degToCounts(r_ankle_r), 10);

    static uint8_t hb_counter = 0;
    if (++hb_counter >= 50) {
        hb_counter = 0;
        digitalWrite(EndoskeletonConfig::PIN_STATUS_LED,
                     !digitalRead(EndoskeletonConfig::PIN_STATUS_LED));
    }
}
