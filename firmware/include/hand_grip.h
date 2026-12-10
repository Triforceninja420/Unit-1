// Hand grip definitions and contact detection (pure logic, no Arduino dependency).
// Grips are joint-angle targets (deg, flexion positive) plus the rule for what counts as a
// successful grasp. The motion toward each target is planned in hand.cpp (min-jerk, synergy timing)
// and stops per joint on contact. Design and limits: docs/mechanical/HANDS.md.
#pragma once
#include <stdint.h>
#include "hand_config.h"
#include "hand_math.h"

namespace HandGrip {

enum class GripType : uint8_t {
    OPEN = 0,    // all joints to the extension stop (0 deg)
    REST,        // natural rest curl (HandMath::REST_POSE_DEG, clamped to the joint ranges)
    POWER,       // all digits flex to the range limit; each joint stops on contact (wraps the object)
    PINCH,       // true fingertip pinch: the thumb swings across the palm on the opposition axis, then thumb
                 // and index flex toward each other; the other digits take the rest curl
    HOOK         // MCP stays open, PIP and DIP of the four fingers flex; the thumb stays open
};

struct GripSpec {
    float    target_deg[HandConfig::NUM_JOINTS];
    uint16_t active_mask;          // joints this grip commands (bit j = joint j)
    uint8_t  required_digits;      // digits that must be in contact (bit d = digit d) ...
    uint8_t  min_digits;           // ... and the minimum number of digits in contact overall
    bool     contact_stops;        // true for the grips that close on an object
};

inline GripSpec makeGrip(GripType g) {
    using namespace HandConfig;
    GripSpec s;
    for (int j = 0; j < NUM_JOINTS; ++j) s.target_deg[j] = 0.0f;
    s.active_mask = 0xFFFF;   // all 16 joints
    s.required_digits = 0;
    s.min_digits = 0;
    s.contact_stops = false;
    switch (g) {
    case GripType::OPEN:
        break;
    case GripType::REST:
        for (int j = 0; j < NUM_JOINTS; ++j)
            s.target_deg[j] = HandMath::clampf(HandMath::REST_POSE_DEG[j], ROM_MIN_DEG, ROM_MAX_DEG[j]);
        break;
    case GripType::POWER:
        for (int j = 0; j < NUM_JOINTS; ++j) s.target_deg[j] = ROM_MAX_DEG[j];
        s.target_deg[OPPOSITION_JOINT] = 0.0f;   // [none] power grasp keeps the thumb beside the palm; bench B25 decides
        s.contact_stops = true;
        s.min_digits = 2;                       // [none] at least two digits touch the object
        break;
    case GripType::PINCH:
        for (int j = 0; j < NUM_JOINTS; ++j)
            s.target_deg[j] = HandMath::clampf(HandMath::REST_POSE_DEG[j], ROM_MIN_DEG, ROM_MAX_DEG[j]);
        for (int j = jointIndex(INDEX, 0); j <= jointIndex(INDEX, 2); ++j) s.target_deg[j] = ROM_MAX_DEG[j];
        for (int j = jointIndex(THUMB, 0); j <= jointIndex(THUMB, 2); ++j) s.target_deg[j] = ROM_MAX_DEG[j];
        s.target_deg[OPPOSITION_JOINT] = PINCH_OPPOSITION_DEG;
        s.contact_stops = true;
        s.required_digits = (uint8_t)((1u << INDEX) | (1u << THUMB));   // thumb and index must both touch
        s.min_digits = 2;
        break;
    case GripType::HOOK:
        for (int d = 0; d < THUMB; ++d) {
            s.target_deg[jointIndex(d, 0)] = 0.0f;
            s.target_deg[jointIndex(d, 1)] = ROM_MAX_DEG[jointIndex(d, 1)];
            s.target_deg[jointIndex(d, 2)] = ROM_MAX_DEG[jointIndex(d, 2)];
        }
        s.contact_stops = true;
        s.min_digits = 2;                       // [none] at least two fingers hold the hooked object
        break;
    }
    return s;
}

// Is the set of digits in contact enough for this grip to count as a grasp?
inline bool graspSatisfied(const GripSpec &s, uint8_t digits_in_contact) {
    if ((digits_in_contact & s.required_digits) != s.required_digits) return false;
    uint8_t n = 0;
    for (uint8_t m = digits_in_contact; m; m = (uint8_t)(m >> 1)) n = (uint8_t)(n + (m & 1u));
    return n >= s.min_digits;
}

// Contact: the finger is pushing (present load magnitude at or above the threshold, or present
// current at or above its threshold when current feedback is enabled) AND lagging its command by at
// least the error threshold, for `samples` consecutive feedback samples. A free finger lags only
// slightly and carries a lower load; both thresholds are bench values (B20).
struct ContactParams {
    uint16_t load_permille;
    uint16_t error_counts;
    uint8_t  samples;
    uint16_t current_ma;       // used only when current feedback is enabled; 0 disables the current test
};

inline ContactParams defaultContactParams() {
    ContactParams p;
    p.load_permille = HandConfig::CONTACT_LOAD_PERMILLE;
    p.error_counts = HandConfig::CONTACT_ERROR_COUNTS;
    p.samples = HandConfig::CONTACT_SAMPLES;
    p.current_ma = 0;
    return p;
}

class ContactDetector {
public:
    ContactDetector() : run_(0) {}
    void reset() { run_ = 0; }
    // One feedback sample. load_mag and err_counts are magnitudes. Returns true once contact is confirmed.
    bool update(const ContactParams &p, uint16_t load_mag, uint16_t err_counts, bool have_current, uint16_t current_ma) {
        const bool pushing = load_mag >= p.load_permille ||
                             (have_current && p.current_ma != 0 && current_ma >= p.current_ma);
        if (pushing && err_counts >= p.error_counts) {
            if (run_ < 255) ++run_;
        } else {
            run_ = 0;
        }
        return run_ >= p.samples;
    }
private:
    uint8_t run_;
};

}  // namespace HandGrip
