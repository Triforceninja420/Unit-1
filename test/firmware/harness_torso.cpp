// C ABI over torso_session for test/firmware/test_torso_session.py.
#include "torso_session.h"

static TorsoSession::Monitor g;
static TorsoSession::Readings rd(float t, float p, int tf, int pf) {
    TorsoSession::Readings r;
    r.torso_c = t; r.pod_c = p; r.torso_fault = tf != 0; r.pod_fault = pf != 0;
    return r;
}

extern "C" {
void ts_reset() { g.reset(); }
void ts_update(unsigned now_ms, float t, float p, int tf, int pf) { g.update(now_ms, rd(t, p, tf, pf)); }
int ts_try_reset(float t, float p, int tf, int pf) { return g.tryResetAfterCooldown(rd(t, p, tf, pf)) ? 1 : 0; }
unsigned ts_session_ms() { return g.sessionMs(); }
int ts_locked() { return g.lockedOut() ? 1 : 0; }
// out: warn, block_new_session, trip, shed, lower_request, restart_allowed, reason
void ts_out(int *o) {
    const TorsoSession::Outputs &x = g.out();
    o[0] = x.warn; o[1] = x.block_new_session; o[2] = x.trip; o[3] = x.shed_heat_loads;
    o[4] = x.lower_request; o[5] = x.restart_allowed; o[6] = x.reason;
}
float ts_const(int which) {
    switch (which) {
        case 0: return TorsoSession::SKIN_CAP_C;
        case 1: return TorsoSession::WARN_C;
        case 2: return TorsoSession::TRIP_C;
        case 3: return TorsoSession::RESTART_BELOW_C;
        default: return (float)TorsoSession::SESSION_LIMIT_MS;
    }
}
}
