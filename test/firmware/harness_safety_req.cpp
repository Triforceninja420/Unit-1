// C ABI over contactor_weld and safety_hooks for test/firmware/test_safety_requirements.py.
#include "contactor_weld.h"
#include "safety_hooks.h"

static ContactorWeld::Monitor g_w;

extern "C" {
void cw_reset() { g_w.reset(); }
void cw_update(unsigned now, int cmd_closed, int a0, int a1, int f0, int f1) {
    ContactorWeld::Inputs in;
    in.commanded_closed = cmd_closed != 0;
    in.aux_closed[0] = a0 != 0; in.aux_closed[1] = a1 != 0;
    in.aux_fault[0] = f0 != 0; in.aux_fault[1] = f1 != 0;
    g_w.update(now, in);
}
void cw_clear_log() { g_w.clearLog(); }
void cw_out(int *o) {
    const ContactorWeld::Outputs &x = g_w.out();
    for (int i = 0; i < 2; i++) { o[i] = x.welded_now[i]; o[2 + i] = x.welded_logged[i]; o[4 + i] = x.aux_fault[i]; }
    o[6] = x.log_event;
}
unsigned cw_qualify_ms() { return ContactorWeld::WELD_QUALIFY_MS; }

// FR-1 fold: returns the resulting power_loss flag
int sh_fold(int power_loss_in, int torso_latched) {
    KneeInputs k;
    k.power_loss = power_loss_in != 0;
    TorsoSession::Outputs t = {false, false, false, torso_latched != 0, false, false, TorsoSession::TRIP_NONE};
    SafetyHooks::foldTorsoTrip(k, t);
    return k.power_loss ? 1 : 0;
}
// FR-4
int sh_gait(int state, int single_l, int single_r) {
    return SafetyHooks::gaitAllowed((KneeState)state, single_l != 0, single_r != 0) ? 1 : 0;
}
}
