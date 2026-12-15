#pragma once
#include <stdint.h>
#include <math.h>
#include "hal.h"
#include "config.h"
#include "motion.h"

namespace hod {

// ============================================================================
// Quiet-First Servo Manager
//
// 9g micro-servos emit an audible hunting buzz if held continuously under
// tiny command jitter. This manager eliminates buzz via:
//   1. Angle deadband (ignore changes < servo_deadband_deg)
//   2. Per-channel slew-rate limiting (smooth, quiet mechanical transit)
//   3. Auto-detach (writes pulse_us = 0 to PCA9685) after the servo stays
//      settled within deadband for `servo_detach_ms`.
// ============================================================================

class ServoManager {
public:
    static constexpr uint8_t  MAX_STARTS_PER_WINDOW = 4;   // R3-M1 / WIRING.md §5.6
    static constexpr uint16_t START_WINDOW_MS       = 50;

    ServoManager() : start_window_ms_(0), starts_in_window_(0) {
        for (uint8_t i = 0; i < NUM_SERVOS; ++i) {
            cur_deg_[i]     = 0.0f;
            target_deg_[i]  = 0.0f;
            settled_ms_[i]  = 0;
            detached_[i]    = true;
            initialized_[i] = false;
        }
    }

    void setTargetDeg(uint8_t ch, float deg) {
        if (ch >= NUM_SERVOS) return;
        target_deg_[ch] = deg;
    }

    void detachAll(IHal& hal) {
        for (uint8_t i = 0; i < NUM_SERVOS; ++i) {
            hal.setServoPulseUs(i, 0);
            detached_[i] = true;
        }
        start_window_ms_  = 0;
        starts_in_window_ = 0;
    }

    void step(float dt, float thermal_scale, const Config& cfg, IHal& hal) {
        uint16_t dt_ms = static_cast<uint16_t>(fmaxf(dt * 1000.0f, 1.0f));
        start_window_ms_ += dt_ms;
        if (start_window_ms_ >= START_WINDOW_MS) {
            start_window_ms_  = 0;
            starts_in_window_ = 0;
        }

        // Under thermal warning, detach servos faster to cut holding current
        uint16_t detach_limit = static_cast<uint16_t>(
            cfg.servo_detach_ms * clampf(thermal_scale, 0.35f, 1.0f));

        for (uint8_t i = 0; i < NUM_SERVOS; ++i) {
            const ServoCal& cal = cfg.servo[i];
            float clamped_tgt = clampf(target_deg_[i], cal.min_deg, cal.max_deg);

            if (!initialized_[i]) {
                if (starts_in_window_ >= MAX_STARTS_PER_WINDOW) {
                    continue; // stagger initial servo energisation across 50 ms windows
                }
                cur_deg_[i]     = clamped_tgt;
                initialized_[i] = true;
                settled_ms_[i]  = 0;
                detached_[i]    = false;
                ++starts_in_window_;
                hal.setServoPulseUs(i, degToPulseUs(cal, cur_deg_[i]));
                continue;
            }

            float err = clamped_tgt - cur_deg_[i];
            if (fabsf(err) <= cfg.servo_deadband_deg) {
                if (!detached_[i]) {
                    if (settled_ms_[i] + dt_ms >= detach_limit) {
                        hal.setServoPulseUs(i, 0); // zero PWM -> silent
                        detached_[i] = true;
                    } else {
                        settled_ms_[i] += dt_ms;
                    }
                }
            } else {
                if (detached_[i]) {
                    if (starts_in_window_ >= MAX_STARTS_PER_WINDOW) {
                        continue; // stagger re-attach to prevent PSU stall spike
                    }
                    ++starts_in_window_;
                }
                float max_step = cal.max_slew_deg_s * dt * clampf(thermal_scale, 0.4f, 1.0f);
                cur_deg_[i] += clampf(err, -max_step, max_step);
                settled_ms_[i] = 0;
                detached_[i]   = false;
                hal.setServoPulseUs(i, degToPulseUs(cal, cur_deg_[i]));
            }
        }
    }

    static uint16_t degToPulseUs(const ServoCal& cal, float deg) {
        float span = fmaxf(cal.max_deg - cal.min_deg, 1.0f);
        float u = clampf((deg - cal.min_deg) / span, 0.0f, 1.0f);
        if (cal.invert) u = 1.0f - u;
        float us = (u < 0.5f)
            ? lerpf(static_cast<float>(cal.min_us), static_cast<float>(cal.center_us), u * 2.0f)
            : lerpf(static_cast<float>(cal.center_us), static_cast<float>(cal.max_us), (u - 0.5f) * 2.0f);
        return static_cast<uint16_t>(clampf(us, 500.0f, 2500.0f));
    }

    float currentDeg(uint8_t ch) const { return (ch < NUM_SERVOS) ? cur_deg_[ch] : 0.0f; }
    bool  isDetached(uint8_t ch) const { return (ch < NUM_SERVOS) ? detached_[ch] : true; }

private:
    float    cur_deg_[NUM_SERVOS];
    float    target_deg_[NUM_SERVOS];
    uint16_t settled_ms_[NUM_SERVOS];
    bool     detached_[NUM_SERVOS];
    bool     initialized_[NUM_SERVOS];
    uint16_t start_window_ms_;
    uint8_t  starts_in_window_;
};

} // namespace hod
