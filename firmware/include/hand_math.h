// Hand motion math: minimum-jerk (quintic) trajectories, speed-limited durations and the
// finger-synergy timing (proximal-to-distal lag, staggered finger closing).
// Header-only, no Arduino dependency, no heap, C++11. Tested on the host (test/firmware/test_hand.py).
// Design and sources: docs/mechanical/HANDS.md.
#pragma once
#include <math.h>
#include <stdint.h>
#include "hand_config.h"

namespace HandMath {

// Minimum-jerk rest-to-rest profile s(tau) = 10 tau^3 - 15 tau^4 + 6 tau^5 (Flash and Hogan 1985,
// J. Neurosci. 5(7):1688-1703). Peak speed 1.875 x distance / T, peak acceleration 5.7735 x
// distance / T^2 (10/sqrt 3), peak jerk 60 x distance / T^3: closed-form results of that profile.
constexpr float MJ_PEAK_VEL_FACTOR = 1.875f;
constexpr float MJ_PEAK_ACC_FACTOR = 5.7735f;

inline float clampf(float x, float lo, float hi) { return x < lo ? lo : (x > hi ? hi : x); }

inline float minJerk(float tau) {
    tau = clampf(tau, 0.0f, 1.0f);
    return tau * tau * tau * (10.0f - 15.0f * tau + 6.0f * tau * tau);
}

// Quintic from (p0, v0, a0) at t = 0 to (p1, 0, 0) at t = T. With v0 = a0 = 0 it is the
// minimum-jerk profile; with a non-zero start state it keeps position, velocity and acceleration
// continuous when a target changes mid-motion (no step in speed or acceleration).
struct Quintic {
    float p0, v0, a0, c3, c4, c5, T;

    void init(float p0_, float v0_, float a0_, float p1, float T_) {
        p0 = p0_; v0 = v0_; a0 = a0_;
        T = T_ < 1e-3f ? 1e-3f : T_;
        const float h = p1 - p0 - v0 * T - 0.5f * a0 * T * T;   // distance left after the initial motion
        const float u = -v0 - a0 * T;                            // velocity still to gain
        const float w = -a0;                                     // acceleration still to gain
        c3 = (10.0f * h - 4.0f * u * T + 0.5f * w * T * T) / (T * T * T);
        c4 = (-15.0f * h + 7.0f * u * T - w * T * T) / (T * T * T * T);
        c5 = (6.0f * h - 3.0f * u * T + 0.5f * w * T * T) / (T * T * T * T * T);
    }
    // Evaluate at time t (s) from the start; t is clamped to [0, T].
    void eval(float t, float &p, float &v, float &a) const {
        t = clampf(t, 0.0f, T);
        const float t2 = t * t, t3 = t2 * t, t4 = t3 * t;
        p = p0 + v0 * t + 0.5f * a0 * t2 + c3 * t3 + c4 * t4 + c5 * t4 * t;
        v = v0 + a0 * t + 3.0f * c3 * t2 + 4.0f * c4 * t3 + 5.0f * c5 * t4;
        a = a0 + 6.0f * c3 * t + 12.0f * c4 * t2 + 20.0f * c5 * t3;
    }
};

// Duration so that the peak speed of a rest-to-rest minimum-jerk move over `dist` stays at or
// below vmax: T = 1.875 |dist| / vmax. `window` (0 to 1) is the fraction of the whole plan that
// this joint's move occupies (synergy delays shorten it), so the whole plan is T / window.
inline float durationForSpeed(float dist, float vmax, float window) {
    if (vmax <= 0.0f || window <= 0.0f) return 1e9f;
    return MJ_PEAK_VEL_FACTOR * fabsf(dist) / (vmax * window);
}

// ---- synergy timing ---------------------------------------------------------------------------
// A joint starts after a delay (fraction of the plan duration) and then runs its own minimum-jerk
// move for the remaining window, so every joint ends together at the end of the plan unless the
// window is shortened. Delays are fractions; window = 1 - delay.
//
// Ordering is from Li et al., "Finger Kinematics during Human Hand Grip and Release", Biomimetics
// 2023, 8(2):244 (22 healthy adults, rapid grip and release, sensory glove): in flexion the PIP
// joint moves before the DIP and MCP joints in most cases (their mutual order is not fixed);
// in extension the DIP and MCP joints move before the PIP; the thumb moves first at the start of
// a grip and the little finger last, with the four long fingers highly synchronized; the thumb
// MCP-before-IP order is the most frequent in flexion. The paper's numeric lags are in its
// supplementary tables, which this repository does not hold: the delay SIZES below are [none]
// design proposals to be tuned on the bench (B22) against those tables. They give the order only.
struct SynergyParams {
    float joint_delay_close[HandConfig::JOINTS_PER_DIGIT];   // fingers, closing:  MCP, PIP, DIP
    float joint_delay_open[HandConfig::JOINTS_PER_DIGIT];    // fingers, opening
    float thumb_delay_close[HandConfig::JOINTS_PER_DIGIT];   // thumb, closing:    CMC, MCP, IP
    float thumb_delay_open[HandConfig::JOINTS_PER_DIGIT];    // thumb, opening
    float digit_delay_close[HandConfig::NUM_DIGITS];         // index, middle, ring, little, thumb
    float digit_delay_open[HandConfig::NUM_DIGITS];
};

inline SynergyParams defaultSynergy() {
    SynergyParams s;
    // closing: PIP first, MCP and DIP follow together
    s.joint_delay_close[0] = 0.12f; s.joint_delay_close[1] = 0.00f; s.joint_delay_close[2] = 0.12f;
    // opening: MCP and DIP first, PIP follows
    s.joint_delay_open[0] = 0.00f;  s.joint_delay_open[1] = 0.12f;  s.joint_delay_open[2] = 0.00f;
    // thumb closing: CMC and MCP before IP
    s.thumb_delay_close[0] = 0.00f; s.thumb_delay_close[1] = 0.00f; s.thumb_delay_close[2] = 0.12f;
    // thumb opening: IP before MCP (the paper reports IP-MCP as the more likely extension order)
    s.thumb_delay_open[0] = 0.12f;  s.thumb_delay_open[1] = 0.06f;  s.thumb_delay_open[2] = 0.00f;
    // closing: thumb first, little finger last, the others together
    s.digit_delay_close[HandConfig::INDEX] = 0.06f;
    s.digit_delay_close[HandConfig::MIDDLE] = 0.06f;
    s.digit_delay_close[HandConfig::RING] = 0.06f;
    s.digit_delay_close[HandConfig::LITTLE] = 0.12f;
    s.digit_delay_close[HandConfig::THUMB] = 0.00f;
    // opening: the thumb moves first to release the fingers; the others together
    s.digit_delay_open[HandConfig::INDEX] = 0.06f;
    s.digit_delay_open[HandConfig::MIDDLE] = 0.06f;
    s.digit_delay_open[HandConfig::RING] = 0.06f;
    s.digit_delay_open[HandConfig::LITTLE] = 0.06f;
    s.digit_delay_open[HandConfig::THUMB] = 0.00f;
    return s;
}

// Delay fraction of one joint (digit stagger + joint lag), clamped below 0.9 so the window stays open.
inline float jointDelayFrac(const SynergyParams &s, int digit, int joint, bool closing) {
    if (joint >= HandConfig::JOINTS_PER_DIGIT) {
        // opposition joint (index 15): moves with the thumb, no extra lag [none]
        return clampf(closing ? s.digit_delay_close[HandConfig::THUMB] : s.digit_delay_open[HandConfig::THUMB], 0.0f, 0.9f);
    }
    const bool thumb = (digit == HandConfig::THUMB);
    const float *jd = thumb ? (closing ? s.thumb_delay_close : s.thumb_delay_open)
                            : (closing ? s.joint_delay_close : s.joint_delay_open);
    const float dd = closing ? s.digit_delay_close[digit] : s.digit_delay_open[digit];
    return clampf(dd + jd[joint], 0.0f, 0.9f);
}

// Largest delay over a set of joints (mask bit j = joint j active); 0 when none is active.
inline float maxDelayFrac(const SynergyParams &s, uint16_t mask, bool closing) {
    float m = 0.0f;
    for (int j = 0; j < HandConfig::NUM_JOINTS; ++j) {
        if (!(mask & (1u << j))) continue;
        const float d = jointDelayFrac(s, HandConfig::digitOfJoint(j), HandConfig::subJointOfJoint(j), closing);
        if (d > m) m = d;
    }
    return m;
}

// Natural rest posture (deg, flexion positive) clamped into the joint ranges.
// [doc] Lee and Jung 2014, "Flexion and Extension Angles of Resting Fingers and Wrist", Int. J.
// Occup. Saf. Ergon. 20(1):91-101, doi 10.1080/10803548.2014.11077038 (40 adults, Vicon; means over
// all forearm and shoulder postures, Tables 3 to 7): index MCP/PIP/DIP 28/30/11, middle 33/32/12,
// ring 25/36/10, little 31/39/13, thumb CMC/MCP/IP 47/39/11. The thumb CMC angle uses that
// study's marker convention, not the AAOS one of cad/finger_joint.scad, and exceeds the 15 deg CMC
// range, so it is clamped (flagged in docs/mechanical/HANDS.md).
constexpr float REST_POSE_DEG[HandConfig::NUM_JOINTS] = {
    28.0f, 30.0f, 11.0f,
    33.0f, 32.0f, 12.0f,
    25.0f, 36.0f, 10.0f,
    31.0f, 39.0f, 13.0f,
    47.0f, 39.0f, 11.0f,
    0.0f     // thumb opposition: no resting value in the source; 0 = thumb beside the palm [none]
};

}  // namespace HandMath
