#include "torso_session.h"
#include <math.h>

namespace TorsoSession {

void Monitor::reset() {
    session_ms_ = 0;
    last_ms_ = 0;
    lockout_ = false;
    out_ = Outputs{false, false, false, false, false, false, TRIP_NONE};
}

bool Monitor::sensorBad(float c, bool fault) {
    return fault || !isfinite(c) || c < -20.0f || c > 150.0f;
}

bool Monitor::bothBelowRestart(const Readings &r) {
    return !sensorBad(r.torso_c, r.torso_fault) && !sensorBad(r.pod_c, r.pod_fault) &&
           r.torso_c < RESTART_BELOW_C && r.pod_c < RESTART_BELOW_C;
}

void Monitor::update(uint32_t now_ms, const Readings &r) {
    // Powered-time counter: counts from power-up, never wraps backwards on a bad clock.
    if (now_ms > last_ms_) session_ms_ += now_ms - last_ms_;
    last_ms_ = now_ms;

    const bool bad = sensorBad(r.torso_c, r.torso_fault) || sensorBad(r.pod_c, r.pod_fault);
    const float hottest = (r.torso_c > r.pod_c) ? r.torso_c : r.pod_c;   // either sensor; a bad one is handled by `bad`
    const bool warn = !bad && hottest >= WARN_C;
    const bool hot_trip = !bad && hottest >= TRIP_C;
    const bool time_trip = session_ms_ >= SESSION_LIMIT_MS;

    TripReason reason = TRIP_NONE;
    if (bad) reason = TRIP_SENSOR_FAULT;
    else if (hot_trip) reason = TRIP_TEMPERATURE;
    else if (time_trip) reason = TRIP_SESSION_TIME;
    const bool trip_now = reason != TRIP_NONE;

    const bool was_locked = lockout_;
    if (trip_now) lockout_ = true;

    out_.warn = warn || bad;
    out_.trip = trip_now;
    out_.lower_request = trip_now && !was_locked;         // one-shot: the update that starts the trip
    out_.shed_heat_loads = lockout_;
    out_.block_new_session = lockout_ || warn || bad;
    out_.restart_allowed = !lockout_ && bothBelowRestart(r);
    if (trip_now) out_.reason = reason;
    else if (!lockout_) out_.reason = TRIP_NONE;
}

bool Monitor::tryResetAfterCooldown(const Readings &r) {
    if (!bothBelowRestart(r)) return false;
    session_ms_ = 0;
    lockout_ = false;
    out_.shed_heat_loads = false;
    out_.block_new_session = false;
    out_.trip = false;
    out_.lower_request = false;
    out_.reason = TRIP_NONE;
    out_.restart_allowed = true;
    return true;
}

}  // namespace TorsoSession
