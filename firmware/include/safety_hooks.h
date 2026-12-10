// Caller-side hooks for the safety firmware requirements FR-1 and FR-4 (docs/overview/SAFETY.md section 13). They only READ the
// knee controller's public state and the torso / session monitor's outputs; they do not change the knee safety code,
// the stage-2 gate or main.cpp.
//
// FR-1: a torso / pod trip asks for the controlled lowering. The knee controller starts a lowering from its inputs
// (kill switch, BMS trip, power loss, faults; KneeInputs in knee_ak45.h). There is no dedicated torso-trip input, and
// adding one would be a change to the knee safety code, so the hook folds the trip into the existing power-loss input
// (same profile and lifted window as every emergency lowering, 16.7). Jade's call for Craig's review: the log will say
// "power loss" for a torso trip until a cause of its own exists.
//
// FR-4: one-knee CAN loss lowers BOTH knees in sync (Craig 2026-12-10 1:46 AM PT; replaces 12:23 AM PT). The caller must not
// command a gait while either knee lowers: gaitAllowed() is false while the knees are in the lowering or cut state, or
// while either knee alone is running the single-knee lowering.
#pragma once
#include "knee_ak45.h"
#include "torso_session.h"

namespace SafetyHooks {

// Fold the torso / session trip into the knee inputs' power-loss flag. Never clears a power loss the caller saw.
inline void foldTorsoTrip(KneeInputs &kin, const TorsoSession::Outputs &torso) {
    if (torso.shed_heat_loads) kin.power_loss = true;      // shed_heat_loads is latched with the trip until the cool-down reset
}

// FR-4: false while either knee is lowering (both-knee lowering, cut, or one-knee CAN-loss lowering).
inline bool gaitAllowed(KneeState s, bool single_left, bool single_right) {
    if (s == KNEE_LOWERING || s == KNEE_CUT) return false;
    return !(single_left || single_right);
}
inline bool gaitAllowed(const KneeAk45 &knees) {
    return gaitAllowed(knees.state(), knees.singleKneeLowering(0), knees.singleKneeLowering(1));
}

}  // namespace SafetyHooks
