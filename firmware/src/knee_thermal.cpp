// AK45-10 knee thermal model, derate, rest windows and shedding cap. See include/knee_thermal.h.
#include "knee_thermal.h"
#include <math.h>

namespace KneeThermal {

float WindingModel::steadyRise(float iq_a) const {
    float r = iq_a / p_.i_rated_a;
    return p_.dt_rated_k * r * r;
}

float WindingModel::update(float iq_a, float dt_s) {
    if (dt_s <= 0.0f) return rise_k_;
    float ss = steadyRise(fabsf(iq_a));
    float a = 1.0f - expf(-dt_s / p_.tau_s);
    rise_k_ += (ss - rise_k_) * a;
    if (rise_k_ < 0.0f) rise_k_ = 0.0f;
    return rise_k_;
}

static float lerp(float x, float x0, float x1, float y0, float y1) {
    if (x1 <= x0) return y1;
    float f = (x - x0) / (x1 - x0);
    return y0 + (y1 - y0) * f;
}

float thermalCapNm(float t, const DerateParams &d) {
    if (t <= d.t_start_c) return d.cap_peak_nm;
    if (t <= d.t_rated_c) return lerp(t, d.t_start_c, d.t_rated_c, d.cap_peak_nm, d.cap_rated_nm);
    if (t <= d.t_floor_c) return lerp(t, d.t_rated_c, d.t_floor_c, d.cap_rated_nm, d.cap_floor_nm);
    return d.cap_floor_nm;
}

float shedFactor(uint8_t level, const float *factors, float floor) {
    if (level > 3) level = 3;
    float f = factors[level];
    return f < floor ? floor : f;
}

float kneeCapNm(float thermal_cap_nm, uint8_t shed_level, const float *factors, float floor, float peak_nm) {
    float shed_cap = shedFactor(shed_level, factors, floor) * peak_nm;
    return thermal_cap_nm < shed_cap ? thermal_cap_nm : shed_cap;
}

bool RestScheduler::update(float t, uint32_t now_ms) {
    if (!active_) {
        if (t >= enter_) {
            active_ = true;
            since_ms_ = now_ms;
            count_++;
        }
    } else if (t <= exit_ && (uint32_t)(now_ms - since_ms_) >= min_ms_) {
        active_ = false;
    }
    return active_;
}

float busCurrentA(float iq_a, float kt, float w, float r, float k, float standby_w, float bus_v) {
    if (bus_v <= 0.0f) return 0.0f;
    float mech = fabsf(kt * iq_a * w);
    float loss = k * r * iq_a * iq_a;
    return (mech + loss + standby_w) / bus_v;
}

}  // namespace KneeThermal
