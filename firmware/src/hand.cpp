// Hand controller implementation. Pure C++ (no Arduino headers): compiled into the firmware and,
// unchanged, into the host test harness. See include/hand.h and docs/mechanical/HANDS.md.
#include "hand.h"
#include "config.h"
#include <math.h>

using namespace HandConfig;
using HandMath::clampf;

namespace {
constexpr float DEG2RAD = 3.14159265358979f / 180.0f;
constexpr float RAD2DEG = 180.0f / 3.14159265358979f;
constexpr uint8_t SERVO_STATUS_FAULT_BITS = 0x2F;   // voltage, encoder, temperature, current, load (FEETECH wiki 3.2)
inline uint16_t iabs16(int32_t v) { return (uint16_t)(v < 0 ? -v : v); }
}

HandCalibration HandCalibration::designDefaults() {
    HandCalibration c;
    c.valid = false;
    for (int j = 0; j < NUM_JOINTS; ++j) {
        c.zero_count[j] = 2048;                     // placeholder: the real zero is measured on the bench
        c.dir[j] = 1;                               // placeholder: sign measured on the bench
        c.spool_deg_per_joint_deg[j] = DESIGN_SPOOL_DEG_PER_JOINT_DEG[j];
        c.torque_cap_permille[j] = DEFAULT_TORQUE_CAP_PERMILLE;
        c.hold_torque_permille[j] = HOLD_TORQUE_PERMILLE;
    }
    c.sheath_sign = 0;
    c.coupling_sign = 0;
    return c;
}

HandController::HandController(HandBus &bus, uint8_t first_id)
    : bus_(bus), first_id_(first_id),
      opp_id_(first_id == HandConfig::RIGHT_FIRST_ID ? HandConfig::RIGHT_OPPOSITION_ID : HandConfig::LEFT_OPPOSITION_ID),
      cal_(HandCalibration::designDefaults()),
      syn_(HandMath::defaultSynergy()), contact_(HandGrip::defaultContactParams()),
      use_current_(false), sheath_bend_deg_(0.0f), state_(HandState::TORQUE_OFF),
      grip_(HandGrip::GripType::OPEN), spec_(HandGrip::makeGrip(HandGrip::GripType::OPEN)),
      plan_s_(0.0f), poll_next_(0) {
    for (int j = 0; j < NUM_JOINTS; ++j) {
        JointRuntime &r = jr_[j];
        r.st = JointState::FREE; r.traj_active = false; r.closing = false;
        r.traj.init(0.0f, 0.0f, 0.0f, 0.0f, 1.0f);
        r.t_start_ms = 0; r.cmd_deg = 0.0f; r.vel = 0.0f; r.acc = 0.0f; r.cmd_counts = 2048;
        r.blank_until_ms = 0; r.fail_count = 0; r.fault_bits = 0; r.torque_written = 0;
        r.fb.valid = false; r.fb.position = 0; r.fb.speed = 0; r.fb.load = 0; r.fb.voltage_dv = 0;
        r.fb.temp_c = 0; r.fb.status = 0; r.fb.has_current = false; r.fb.current = 0;
    }
}

void HandController::setCalibration(const HandCalibration &cal) {
    cal_ = cal;
    for (int j = 0; j < NUM_JOINTS; ++j) {
        if (cal_.torque_cap_permille[j] > HARD_TORQUE_CEILING_PERMILLE) cal_.torque_cap_permille[j] = HARD_TORQUE_CEILING_PERMILLE;
        if (cal_.hold_torque_permille[j] > cal_.torque_cap_permille[j]) cal_.hold_torque_permille[j] = cal_.torque_cap_permille[j];
    }
}

void HandController::setTorqueCap(int joint, uint16_t permille) {
    if (joint < 0 || joint >= NUM_JOINTS) return;
    if (permille > HARD_TORQUE_CEILING_PERMILLE) permille = HARD_TORQUE_CEILING_PERMILLE;
    cal_.torque_cap_permille[joint] = permille;
    if (cal_.hold_torque_permille[joint] > permille) cal_.hold_torque_permille[joint] = permille;
}

// ------------------------------------------------------------------ joint angle <-> servo counts
float HandController::couplingDeg(int j) const {
    if (cal_.coupling_sign == 0) return 0.0f;
    if (j >= NUM_BASE_JOINTS) return 0.0f;   // opposition joint: no coupling data (docs/mechanical/HANDS.md)
    const int d = j / JOINTS_PER_DIGIT, jj = j % JOINTS_PER_DIGIT;
    const CouplingEntry *tab = (d == THUMB) ? THUMB_COUPLING : FINGER_COUPLING;
    float sum = 0.0f;
    for (int i = 0; i < NUM_COUPLINGS_PER_FINGER; ++i)
        if (tab[i].distal == jj) sum += tab[i].deg_per_deg * jr_[d * JOINTS_PER_DIGIT + tab[i].proximal].cmd_deg;
    return (float)cal_.coupling_sign * sum;
}

float HandController::sheathSpoolDeg() const {
    if (cal_.sheath_sign == 0) return 0.0f;
    // firmware/NOTES.md: spool command += SHEATH_GAP_MM x bend (rad); mm at the spool to degrees.
    const float mm = EndoskeletonConfig::SHEATH_GAP_MM * sheath_bend_deg_ * DEG2RAD;
    return (float)cal_.sheath_sign * (mm / SPOOL_RADIUS_MM) * RAD2DEG;
}

float HandController::toCounts(int j, float joint_deg) const {
    const float eff = joint_deg - couplingDeg(j);
    const float spool_deg = cal_.spool_deg_per_joint_deg[j] * eff + sheathSpoolDeg();
    return (float)cal_.zero_count[j] + (float)cal_.dir[j] * spool_deg / DEG_PER_COUNT;
}

float HandController::countsToJointDeg(int j, uint16_t counts) const {
    const float spool_deg = (float)cal_.dir[j] * ((float)counts - (float)cal_.zero_count[j]) * DEG_PER_COUNT;
    const float k = cal_.spool_deg_per_joint_deg[j];
    return (k > 1e-3f ? (spool_deg - sheathSpoolDeg()) / k : 0.0f) + couplingDeg(j);
}

// ------------------------------------------------------------------ enable / disable
bool HandController::enable(uint32_t now_ms) {
    (void)now_ms;
    if (!cal_.valid) return false;
    HandJointFeedback fbs[NUM_JOINTS];
    for (int j = 0; j < NUM_JOINTS; ++j) {
        if (!bus_.readFeedback(id(j), false, fbs[j]) || !fbs[j].valid) return false;
    }
    for (int j = 0; j < NUM_JOINTS; ++j) {         // proximal first inside each digit (couplingDeg reads cmd_deg)
        JointRuntime &r = jr_[j];
        r.fb = fbs[j];
        r.st = JointState::FREE; r.traj_active = false; r.vel = 0.0f; r.acc = 0.0f;
        r.fail_count = 0; r.fault_bits = 0; r.torque_written = 0; r.det.reset();
        r.cmd_deg = clampf(countsToJointDeg(j, fbs[j].position), ROM_MIN_DEG, ROM_MAX_DEG[j]);
    }
    for (int j = 0; j < NUM_JOINTS; ++j) {
        float c = clampf(toCounts(j, jr_[j].cmd_deg), 0.0f, 4095.0f);
        jr_[j].cmd_counts = (uint16_t)(c + 0.5f);
    }
    state_ = HandState::IDLE;
    spec_ = HandGrip::makeGrip(HandGrip::GripType::OPEN);
    spec_.active_mask = 0;
    for (int j = 0; j < NUM_JOINTS; ++j) setTorque(j, capFor(j));
    sendGoals();                                   // hold the present pose before torque comes on
    for (int j = 0; j < NUM_JOINTS; ++j) {
        if (!bus_.writeTorqueEnable(id(j), true)) { disable(); return false; }
    }
    return true;
}

void HandController::disable() {
    for (int j = 0; j < NUM_JOINTS; ++j) {
        bus_.writeTorqueEnable(id(j), false);
        jr_[j].traj_active = false;
        jr_[j].torque_written = 0;
    }
    state_ = HandState::TORQUE_OFF;
}

// ------------------------------------------------------------------ commanding a grip
bool HandController::commandGrip(HandGrip::GripType grip, uint32_t now_ms, float duration_s) {
    if (state_ == HandState::TORQUE_OFF || state_ == HandState::FAULT) return false;
    grip_ = grip;
    spec_ = HandGrip::makeGrip(grip);

    bool closing_j[NUM_JOINTS], moving_j[NUM_JOINTS];
    float delay_j[NUM_JOINTS];
    bool any_closing = false, any_moving = false;
    for (int j = 0; j < NUM_JOINTS; ++j) {
        closing_j[j] = false; moving_j[j] = false; delay_j[j] = 0.0f;
        if (!(spec_.active_mask & (1u << j))) continue;
        JointRuntime &r = jr_[j];
        if (r.st == JointState::FAULT) continue;
        const float target = clampf(spec_.target_deg[j], ROM_MIN_DEG, ROM_MAX_DEG[j]);
        spec_.target_deg[j] = target;
        r.st = JointState::FREE;                   // a new command releases a contact
        r.det.reset();
        if (fabsf(target - r.cmd_deg) < 0.05f) { r.traj_active = false; continue; }
        moving_j[j] = true;
        closing_j[j] = target > r.cmd_deg;
        any_moving = true;
        any_closing = any_closing || closing_j[j];
        const bool in_motion = fabsf(r.vel) > 0.5f || fabsf(r.acc) > 5.0f;   // a moving joint restarts at once
        delay_j[j] = in_motion ? 0.0f : HandMath::jointDelayFrac(syn_, digitOfJoint(j), subJointOfJoint(j), closing_j[j]);
    }
    float T = duration_s > 0.0f ? duration_s : (any_closing ? DEFAULT_CLOSE_TIME_S : DEFAULT_OPEN_TIME_S);
    for (int j = 0; j < NUM_JOINTS; ++j) {
        if (!moving_j[j]) continue;
        const float dist_spool = cal_.spool_deg_per_joint_deg[j] * fabsf(spec_.target_deg[j] - jr_[j].cmd_deg);
        const float need = HandMath::durationForSpeed(dist_spool, SPOOL_SPEED_LIMIT_DPS, 1.0f - delay_j[j]);
        if (need > T) T = need;
    }
    plan_s_ = T;
    for (int j = 0; j < NUM_JOINTS; ++j) {
        if (!moving_j[j]) continue;
        JointRuntime &r = jr_[j];
        const float window = 1.0f - delay_j[j];
        r.traj.init(r.cmd_deg, r.vel, r.acc, spec_.target_deg[j], window * T);
        r.t_start_ms = now_ms + (uint32_t)(delay_j[j] * T * 1000.0f);
        r.blank_until_ms = r.t_start_ms + CONTACT_BLANKING_MS;
        r.traj_active = true;
        r.closing = closing_j[j];
    }
    if (any_moving) state_ = (any_closing && spec_.contact_stops) ? HandState::CLOSING : HandState::OPENING;
    else state_ = spec_.contact_stops ? HandState::CLOSING : HandState::IDLE;
    for (int j = 0; j < NUM_JOINTS; ++j) setTorque(j, capFor(j));
    return true;
}

// ------------------------------------------------------------------ the control tick
void HandController::update(uint32_t now_ms) {
    if (state_ == HandState::TORQUE_OFF) return;
    pollFeedback(now_ms);
    evalTrajectories(now_ms);
    for (int j = 0; j < NUM_JOINTS; ++j) if (jr_[j].st != JointState::FAULT) setTorque(j, capFor(j));
    sendGoals();
    updateState();
}

void HandController::pollFeedback(uint32_t now_ms) {
    for (uint8_t k = 0; k < FEEDBACK_READS_PER_TICK; ++k) {
        const int j = poll_next_;
        poll_next_ = (uint8_t)((poll_next_ + 1) % NUM_JOINTS);
        JointRuntime &r = jr_[j];
        HandJointFeedback fb;
        if (bus_.readFeedback(id(j), use_current_, fb) && fb.valid) {
            r.fail_count = 0;
            r.fb = fb;
            onFeedback(j, now_ms);
        } else if (r.fail_count < 255 && ++r.fail_count >= FEEDBACK_FAIL_LIMIT) {
            faultJoint(j, HAND_FAULT_COMM);
        }
    }
}

void HandController::onFeedback(int j, uint32_t now_ms) {
    JointRuntime &r = jr_[j];
    const HandJointFeedback &fb = r.fb;
    if (r.st == JointState::FAULT) return;
    if (fb.temp_c >= TEMP_FAULT_C) { faultJoint(j, HAND_FAULT_TEMP); return; }
    if (fb.voltage_dv != 0 && (fb.voltage_dv < VOLTAGE_MIN_DV || fb.voltage_dv > VOLTAGE_MAX_DV)) { faultJoint(j, HAND_FAULT_VOLTAGE); return; }
    if (fb.status & SERVO_STATUS_FAULT_BITS) { faultJoint(j, HAND_FAULT_SERVO); return; }

    if (r.st == JointState::FREE && r.traj_active && r.closing && spec_.contact_stops &&
        now_ms >= r.t_start_ms && now_ms >= r.blank_until_ms) {
        const uint16_t err = iabs16((int32_t)fb.position - (int32_t)r.cmd_counts);
        const uint16_t load = iabs16(fb.load);
        const uint16_t cur_ma = (uint16_t)(iabs16(fb.current) * CURRENT_UNIT_MA);
        if (r.det.update(contact_, load, err, use_current_ && fb.has_current, cur_ma)) {
            // Stop on contact: freeze the command just past the contact position, drop to the hold torque.
            const float k = cal_.spool_deg_per_joint_deg[j];
            const float squeeze = k > 1e-3f ? SQUEEZE_COUNTS * DEG_PER_COUNT / k : 0.0f;
            const float at = countsToJointDeg(j, fb.position) + squeeze;
            r.cmd_deg = clampf(at < r.cmd_deg ? at : r.cmd_deg, ROM_MIN_DEG, ROM_MAX_DEG[j]);
            r.vel = 0.0f; r.acc = 0.0f;
            r.traj_active = false;
            r.st = JointState::CONTACT;
        }
    }
}

void HandController::evalTrajectories(uint32_t now_ms) {
    for (int j = 0; j < NUM_JOINTS; ++j) {                 // proximal joints first: couplingDeg uses their cmd_deg
        JointRuntime &r = jr_[j];
        if (r.st == JointState::FREE && r.traj_active && now_ms >= r.t_start_ms) {
            const float t = (float)(now_ms - r.t_start_ms) * 0.001f;
            float p, v, a;
            r.traj.eval(t, p, v, a);
            r.cmd_deg = clampf(p, ROM_MIN_DEG, ROM_MAX_DEG[j]);
            r.vel = v; r.acc = a;
            if (t >= r.traj.T) { r.traj_active = false; r.vel = 0.0f; r.acc = 0.0f; }
        }
    }
}

void HandController::sendGoals() {
    uint8_t ids[NUM_JOINTS];
    uint16_t counts[NUM_JOINTS];
    for (int j = 0; j < NUM_JOINTS; ++j) {
        ids[j] = id(j);
        counts[j] = (uint16_t)(clampf(toCounts(j, jr_[j].cmd_deg), 0.0f, 4095.0f) + 0.5f);
        jr_[j].cmd_counts = counts[j];
    }
    const uint16_t speed_units = (uint16_t)ceilf(SPOOL_SPEED_LIMIT_DPS / SPEED_UNIT_DPS);
    bus_.writeGoals(ids, counts, NUM_JOINTS, speed_units, 0);
}

uint16_t HandController::capFor(int j) const {
    const JointRuntime &r = jr_[j];
    uint16_t cap = cal_.torque_cap_permille[j];
    uint16_t hold = cal_.hold_torque_permille[j];
    uint16_t want = (r.st == JointState::FREE && r.traj_active) ? cap : hold;
    if (r.fb.valid && r.fb.temp_c >= TEMP_DERATE_C && want > hold) want = hold;   // thermal derate
    if (want > HARD_TORQUE_CEILING_PERMILLE) want = HARD_TORQUE_CEILING_PERMILLE;
    return want;
}

void HandController::setTorque(int j, uint16_t permille) {
    JointRuntime &r = jr_[j];
    if (permille > HARD_TORQUE_CEILING_PERMILLE) permille = HARD_TORQUE_CEILING_PERMILLE;
    if (permille == r.torque_written) return;
    if (bus_.writeTorqueLimit(id(j), permille)) r.torque_written = permille;
}

void HandController::faultJoint(int j, uint8_t bits) {
    JointRuntime &r = jr_[j];
    r.fault_bits |= bits;
    r.st = JointState::FAULT;
    r.traj_active = false;
    bus_.writeTorqueEnable(id(j), false);              // a faulted joint goes limp; the others keep holding
    state_ = HandState::FAULT;
}

void HandController::updateState() {
    if (state_ == HandState::TORQUE_OFF || state_ == HandState::FAULT) return;
    bool moving = false;
    for (int j = 0; j < NUM_JOINTS; ++j) if (jr_[j].traj_active) moving = true;
    if (moving) return;
    if (state_ == HandState::CLOSING) {
        state_ = HandGrip::graspSatisfied(spec_, digitsInContact()) ? HandState::HOLDING : HandState::CLOSED_EMPTY;
    } else if (state_ == HandState::OPENING) {
        state_ = HandState::IDLE;
    }
}

bool HandController::clearFaults(uint32_t now_ms) {
    (void)now_ms;
    bool all_ok = true;
    for (int j = 0; j < NUM_JOINTS; ++j) {
        JointRuntime &r = jr_[j];
        if (r.st != JointState::FAULT) continue;
        HandJointFeedback fb;
        const bool ok = bus_.readFeedback(id(j), false, fb) && fb.valid && fb.temp_c < TEMP_DERATE_C &&
                        (fb.voltage_dv == 0 || (fb.voltage_dv >= VOLTAGE_MIN_DV && fb.voltage_dv <= VOLTAGE_MAX_DV)) &&
                        (fb.status & SERVO_STATUS_FAULT_BITS) == 0;
        if (!ok) { all_ok = false; continue; }
        r.fb = fb; r.fail_count = 0; r.fault_bits = 0; r.st = JointState::FREE; r.det.reset();
        r.cmd_deg = clampf(countsToJointDeg(j, fb.position), ROM_MIN_DEG, ROM_MAX_DEG[j]);
        r.vel = 0.0f; r.acc = 0.0f; r.torque_written = 0;
        setTorque(j, capFor(j));
        bus_.writeTorqueEnable(id(j), true);
    }
    if (all_ok && state_ == HandState::FAULT) state_ = HandState::IDLE;
    return all_ok;
}

uint16_t HandController::contactMask() const {
    uint16_t m = 0;
    for (int j = 0; j < NUM_JOINTS; ++j) if (jr_[j].st == JointState::CONTACT) m = (uint16_t)(m | (1u << j));
    return m;
}
uint8_t HandController::digitsInContact() const {
    uint8_t m = 0;
    for (int j = 0; j < NUM_JOINTS; ++j) if (jr_[j].st == JointState::CONTACT) m = (uint8_t)(m | (1u << digitOfJoint(j)));
    return m;
}
uint16_t HandController::faultMask() const {
    uint16_t m = 0;
    for (int j = 0; j < NUM_JOINTS; ++j) if (jr_[j].st == JointState::FAULT) m = (uint16_t)(m | (1u << j));
    return m;
}
