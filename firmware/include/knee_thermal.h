// AK45-10 knee thermal model, torque derate curve, rest windows and the shedding cap (host-testable).
// Model (estimate; parameters from the fast part of docs/thermal/KNEE_THERMAL.md's fit, refitted on the bench in B32):
//   winding estimate  T_w = T_ntc + dT   (the torque derate acts on it; rest and fault act on T_ntc)
//   d(dT)/dt = (dT_rated * (I / I_rated)^2 - dT) / tau
// i.e. a first-order copper-loss model scaled so that the rated (continuous) current gives the rise
// dT_rated in steady state; the peak current gives (I_peak / I_rated)^2 times that. Exact discrete step.
#pragma once
#include <stdint.h>

namespace KneeThermal {

struct ModelParams {
    float i_rated_a;
    float dt_rated_k;
    float tau_s;
};

class WindingModel {
public:
    explicit WindingModel(const ModelParams &p) : p_(p), rise_k_(0.0f) {}
    void reset(float rise_k = 0.0f) { rise_k_ = rise_k; }
    // Advance by dt_s with the measured (or commanded) current magnitude iq_a. Returns the new rise.
    float update(float iq_a, float dt_s);
    float rise() const { return rise_k_; }
    float steadyRise(float iq_a) const;
    float windingC(float ntc_c) const { return ntc_c + rise_k_; }
private:
    ModelParams p_;
    float rise_k_;
};

struct DerateParams {
    float t_start_c, t_rated_c, t_floor_c;     // breakpoints on the winding estimate
    float cap_peak_nm, cap_rated_nm, cap_floor_nm;
};

// Torque cap from the winding estimate: peak up to t_start, linear to rated at t_rated, linear to the
// floor at t_floor, the floor above. Monotonic non-increasing.
float thermalCapNm(float t_winding_c, const DerateParams &d);

// Leg factor for a battery current-limit shed level (0-3), never below the leg floor.
float shedFactor(uint8_t level, const float *factors, float floor);

// Final knee torque cap: the lower of the thermal cap and the shed share of the peak torque.
float kneeCapNm(float thermal_cap_nm, uint8_t shed_level, const float *factors, float floor, float peak_nm);

// Rest windows: enter at t_enter; leave only when the temperature is at or below t_exit AND the window
// has lasted at least min_ms.
class RestScheduler {
public:
    RestScheduler(float t_enter_c, float t_exit_c, uint32_t min_ms)
        : enter_(t_enter_c), exit_(t_exit_c), min_ms_(min_ms), active_(false), since_ms_(0), count_(0) {}
    bool update(float t_winding_c, uint32_t now_ms);
    bool active() const { return active_; }
    uint32_t count() const { return count_; }
    void reset() { active_ = false; count_ = 0; }
private:
    float enter_, exit_;
    uint32_t min_ms_;
    bool active_;
    uint32_t since_ms_;
    uint32_t count_;
};

// Battery-side current of one knee for the current limit's fallback estimate:
// (|torque x output speed| + loss_factor x R x Iq^2 + standby) / bus voltage. Estimate.
float busCurrentA(float iq_a, float kt_nm_per_a, float out_speed_rad_s, float r_ohm,
                  float loss_factor, float standby_w, float bus_v);

}  // namespace KneeThermal
