// Torso and pod temperature cut-off and the 30 min session limit: docs/overview/SAFETY.md section 6.6 and firmware requirements
// FR-1 / FR-2 (section 13), docs/overview/SYSTEMS_SPEC.md 17.3. Jade's call for Craig's review (conservative option, parent relay
// 1:21 AM PT). STUB: this is the decision logic only. Nothing reads a sensor and nothing is wired into main.cpp; the
// caller (main loop) feeds the readings and acts on the outputs. Sensor type, accuracy and the sensor pins are TBD
// (fabricator), and so is which loads count as "non-essential heat loads".
//
// Thresholds (SAFETY 6.6): 38 C warn (log, indicate, block the start of a new session); 39 C trip, or 30 min of powered
// session, whichever comes first: shed the non-essential heat loads and start the controlled lowering to 135 deg (the
// over-temperature lowering, lifted window included); no restart until both sensors read below 36 C. A sensor fault
// (open or short, or a reading that is not a number) counts as a trip. The session timer counts powered time from
// power-up and is reset only when both sensors read below 36 C after a cool-down (FR-2).
#pragma once
#include <stdint.h>

namespace TorsoSession {

constexpr float    SKIN_CAP_C        = 41.0f;   // Craig's cap on the outside skin surface (SAFETY 6.6)
constexpr float    WARN_C            = 38.0f;   // warn, block a new session
constexpr float    TRIP_C            = 39.0f;   // trip: shed and lower
constexpr float    RESTART_BELOW_C   = 36.0f;   // both sensors must be below this to restart or reset the timer
constexpr uint32_t SESSION_LIMIT_MS  = 30u * 60u * 1000u;   // 30 min of powered session

struct Readings {
    float torso_c;        // inner face of the torso skin, back panel centre
    float pod_c;          // inner face of the skin on the pod's back face
    bool  torso_fault;    // open or short on the torso sensor
    bool  pod_fault;      // open or short on the pod sensor
};

enum TripReason : uint8_t { TRIP_NONE = 0, TRIP_TEMPERATURE = 1, TRIP_SESSION_TIME = 2, TRIP_SENSOR_FAULT = 3 };

struct Outputs {
    bool       warn;               // 38 C or more on either sensor: log and indicate
    bool       block_new_session;  // warn level, a trip, or a latched lockout
    bool       trip;               // a trip condition holds now (temperature, session time or sensor fault)
    bool       shed_heat_loads;    // latched with the trip until the lockout clears
    bool       lower_request;      // true on the update where the trip starts (one-shot): start the controlled lowering
    bool       restart_allowed;    // no lockout and both sensors healthy and below 36 C
    TripReason reason;             // what caused the (latched) trip
};

class Monitor {
public:
    Monitor() { reset(); }
    void reset();                                   // power-up: timer 0, no lockout

    // Call every control loop with the time since power-up (ms) and the two sensor readings.
    void update(uint32_t now_ms, const Readings &r);

    // Cool-down reset of the session timer and the lockout (FR-2): only if both sensors are healthy and below 36 C.
    // Returns false and changes nothing otherwise.
    bool tryResetAfterCooldown(const Readings &r);

    uint32_t sessionMs() const { return session_ms_; }
    bool lockedOut() const { return lockout_; }
    const Outputs &out() const { return out_; }

    static bool sensorBad(float c, bool fault);     // fault flag, NaN or a reading outside -20..150 C
    static bool bothBelowRestart(const Readings &r);

private:
    uint32_t session_ms_;
    uint32_t last_ms_;
    bool     lockout_;
    Outputs  out_;
};

}  // namespace TorsoSession
