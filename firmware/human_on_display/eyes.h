#pragma once
#include <math.h>
#include "config.h"
#include "motion.h"
#include "radar.h"

namespace hod {

// ============================================================================
// Five-Eye Personality & Gaze Engine
//
// Each eye is a distinct revision with its own movement craft:
//   0. Dominant Eye: smooth SpringDamper + ballistic saccades + organic drift +
//                    spontaneous blinking & double-blinks + tension squint/flare
//   1. REV4 Eye:     300-600 ms delayed ring buffer + quantized stepped angles
//                    (laggy, jerky older revision; sits behind 5-tooth gear)
//   2. Crossed Eye:  systematic off-target angular bias + hesitant micro-twitch
//   3. Trapped Eye:  1-DOF pan clamped narrow; edge-strain microtremor when
//                    target exceeds physical gear obstruction limits
//   4. Hidden Eye:   stays retracted when people are present; only peeks out
//                    after N seconds alone in IDLE; snap-retracts on arrival
//
// Unanimous ONLY when tracking a person; independent desynced wander in IDLE.
// Multi-person: splits attention across Primary & Secondary radar targets!
// ============================================================================

struct EyeState {
    float pan_deg;
    float tilt_deg;
    float lid_open;       // 0 = closed, 1 = normal open, 1.25 = wide startle flare
    float reveal;         // 0 = hidden, 1 = fully peeking (Hidden eye only)
    bool  straining;      // true when Trapped eye is hitting its edge limit
    int8_t tracking_slot; // -1 = wandering, 0..2 = radar target slot index
};

struct EyesOutput {
    EyeState eye[5];
    bool     reveal_timeout_fault;
};

class EyeEngine {
public:
    static constexpr size_t REV4_BUF_SIZE = 100; // up to 1.0 s @ 100 Hz

    EyeEngine()
        : dom_pan_spring_(16.0f, 0.86f),
          dom_tilt_spring_(14.0f, 0.88f),
          blink_timer_(3.5f),
          blink_phase_(0.0f),
          blink_double_pending_(false),
          alone_timer_s_(0.0f),
          hidden_peek_active_(false),
          hidden_peek_timer_s_(0.0f),
          reveal_moving_ms_(0),
          reveal_fault_(false),
          last_vacated_valid_(false) {
        for (int i = 0; i < 5; ++i) {
            wander_pan_[i]   = 0.0f;
            wander_tilt_[i]  = 0.0f;
            wander_timer_[i] = 1.0f + i * 0.7f;
            noise_[i]        = ValueNoise1D(101 + i * 37);
        }
        rev4_pan_buf_.clear(0.0f);
        rev4_tilt_buf_.clear(0.0f);
    }

    EyesOutput step(float dt, float sim_time_s, const RadarFrame& rf,
                    bool is_idle, bool is_startle, bool is_recover,
                    float tension, const Config& cfg, Rng& rng,
                    bool reveal_endstop_retracted) {
        EyesOutput out{};
        const bool has_target = (rf.primary_idx >= 0);

        if (has_target) {
            last_vacated_target_ = rf.targets[rf.primary_idx];
            last_vacated_valid_  = true;
        }

        // Update independent wander targets for each eye
        for (int i = 0; i < 5; ++i) {
            wander_timer_[i] -= dt;
            if (wander_timer_[i] <= 0.0f) {
                wander_timer_[i] = rng.range(1.6f, 5.2f);
                wander_pan_[i]   = rng.range(-30.0f, 30.0f);
                wander_tilt_[i]  = rng.range(-14.0f, 14.0f);
            }
        }

        // Helper: compute desired pan/tilt for eye `idx` given state & multi-person routing
        auto computeDesired = [&](uint8_t idx, float& des_pan, float& des_tilt, int8_t& slot) {
            slot = -1;
            if (has_target) {
                // Multi-person split attention:
                //   Dominant (0) & REV4 (1) -> Primary target
                //   Crossed (2) -> Secondary target if present, else Primary
                //   Trapped (3) -> Secondary if present and closer to its X, else Primary
                int8_t chosen = rf.primary_idx;
                if (rf.secondary_idx >= 0) {
                    if (idx == 2) {
                        chosen = rf.secondary_idx;
                    } else if (idx == 3) {
                        float d_pri = fabsf((cfg.radar_x_mm + rf.targets[rf.primary_idx].x_mm) - cfg.eye_pos[3].x_mm);
                        float d_sec = fabsf((cfg.radar_x_mm + rf.targets[rf.secondary_idx].x_mm) - cfg.eye_pos[3].x_mm);
                        if (d_sec < d_pri) chosen = rf.secondary_idx;
                    }
                }
                slot = chosen;
                RadarTracker::computeEyeGazeDeg(cfg, idx, rf.targets[chosen], des_pan, des_tilt);
            } else if (is_recover && last_vacated_valid_) {
                // During RECOVER, eyes nervously keep glancing back at the vacated spot
                float glance_wave = noise_[idx].sample(sim_time_s * 0.45f + idx * 1.7f);
                if (glance_wave > -0.15f) {
                    RadarTracker::computeEyeGazeDeg(cfg, idx, last_vacated_target_, des_pan, des_tilt);
                } else {
                    des_pan  = wander_pan_[idx];
                    des_tilt = wander_tilt_[idx];
                }
            } else {
                // IDLE: completely independent, desynchronised wandering + slow organic drift
                des_pan  = wander_pan_[idx]  + 4.5f * noise_[idx].fbm2(sim_time_s * 0.22f);
                des_tilt = wander_tilt_[idx] + 2.5f * noise_[idx].fbm2(sim_time_s * 0.19f + 9.0f);
            }
        };

        // --------------------------------------------------------------------
        // 0. DOMINANT EYE — smooth spring-damper, micro-drift, natural blinks
        // --------------------------------------------------------------------
        {
            float dp = 0.0f, dtilt = 0.0f;
            int8_t slot = -1;
            computeDesired(0, dp, dtilt, slot);
            // Layered subtle micro-fixation noise so it feels alive, never frozen plastic
            float micro_p = 0.75f * noise_[0].fbm2(sim_time_s * 1.4f);
            float micro_t = 0.45f * noise_[0].fbm2(sim_time_s * 1.1f + 5.2f);
            // Faster spring when tracking / startled, softer when idle
            float omega = has_target ? lerpf(16.0f, 24.0f, tension) : 8.5f;
            dom_pan_spring_.setParams(omega, 0.85f);
            dom_tilt_spring_.setParams(omega * 0.9f, 0.88f);

            out.eye[0].pan_deg  = clampf(dom_pan_spring_.step(dp + micro_p, dt), -42.0f, 42.0f);
            out.eye[0].tilt_deg = clampf(dom_tilt_spring_.step(dtilt + micro_t, dt), -26.0f, 26.0f);
            out.eye[0].lid_open = stepDominantLids(dt, is_startle, tension, rng);
            out.eye[0].tracking_slot = slot;
        }

        // --------------------------------------------------------------------
        // 1. REV4 EYE — 300-600 ms delay buffer + quantized jerky steps
        // --------------------------------------------------------------------
        {
            float dp = 0.0f, dtilt = 0.0f;
            int8_t slot = -1;
            computeDesired(1, dp, dtilt, slot);
            rev4_pan_buf_.push(dp);
            rev4_tilt_buf_.push(dtilt);

            size_t delay_ticks = static_cast<size_t>(
                clampf(cfg.rev4_delay_s / fmaxf(dt, 0.005f), 1.0f, static_cast<float>(REV4_BUF_SIZE - 1)));
            float lagged_p = rev4_pan_buf_.getDelayed(delay_ticks, dp);
            float lagged_t = rev4_tilt_buf_.getDelayed(delay_ticks, dtilt);

            float q = fmaxf(cfg.rev4_quantize_deg, 0.5f);
            float qp = roundf(lagged_p / q) * q;
            float qt = roundf(lagged_t / q) * q;

            // Jerky mechanical snap toward quantized step
            rev4_cur_pan_  += clampf(qp - rev4_cur_pan_,  -90.0f * dt, 90.0f * dt);
            rev4_cur_tilt_ += clampf(qt - rev4_cur_tilt_, -75.0f * dt, 75.0f * dt);

            out.eye[1].pan_deg  = clampf(rev4_cur_pan_,  -40.0f, 40.0f);
            out.eye[1].tilt_deg = clampf(rev4_cur_tilt_, -25.0f, 25.0f);
            out.eye[1].lid_open = 1.0f;
            out.eye[1].tracking_slot = slot;
        }

        // --------------------------------------------------------------------
        // 2. CROSSED-OUT EYE — systematic off-target bias + hesitant twitch
        // --------------------------------------------------------------------
        {
            float dp = 0.0f, dtilt = 0.0f;
            int8_t slot = -1;
            computeDesired(2, dp, dtilt, slot);
            // Systematic off-target aiming error when tracking a person
            if (has_target) {
                dp    += cfg.crossed_bias_pan_deg;
                dtilt += cfg.crossed_bias_tilt_deg;
            }
            float twitch = (noise_[2].sample(sim_time_s * 3.8f) > 0.78f)
                         ? 1.8f * noise_[2].sample(sim_time_s * 17.0f) : 0.0f;

            crossed_cur_pan_  = lerpf(crossed_cur_pan_,  dp + twitch, clampf(dt * 7.5f, 0.0f, 1.0f));
            crossed_cur_tilt_ = lerpf(crossed_cur_tilt_, dtilt,       clampf(dt * 6.5f, 0.0f, 1.0f));

            out.eye[2].pan_deg  = clampf(crossed_cur_pan_,  -40.0f, 40.0f);
            out.eye[2].tilt_deg = clampf(crossed_cur_tilt_, -25.0f, 25.0f);
            out.eye[2].lid_open = 1.0f;
            out.eye[2].tracking_slot = slot;
        }

        // --------------------------------------------------------------------
        // 3. TRAPPED EYE — 1-DOF clamped narrow range + edge-strain microtremor
        // --------------------------------------------------------------------
        {
            float dp = 0.0f, dtilt = 0.0f;
            int8_t slot = -1;
            computeDesired(3, dp, dtilt, slot);
            float lim = fmaxf(cfg.trapped_limit_deg, 4.0f);
            bool straining = has_target && (fabsf(dp) > lim + 2.0f);
            float clamped_p = clampf(dp, -lim, lim);
            if (straining) {
                // 14 Hz microtremor fighting the surrounding gears
                clamped_p += cfg.trapped_tremor_deg * sinf(sim_time_s * 88.0f) *
                             (0.6f + 0.4f * noise_[3].sample(sim_time_s * 6.0f));
            }
            trapped_cur_pan_ = lerpf(trapped_cur_pan_, clamped_p, clampf(dt * 10.0f, 0.0f, 1.0f));

            out.eye[3].pan_deg  = clampf(trapped_cur_pan_, -lim - 3.0f, lim + 3.0f);
            out.eye[3].tilt_deg = 0.0f;
            out.eye[3].lid_open = 1.0f;
            out.eye[3].straining = straining;
            out.eye[3].tracking_slot = slot;
        }

        // --------------------------------------------------------------------
        // 4. HIDDEN EYE — peeks ONLY when alone in IDLE for N seconds
        // --------------------------------------------------------------------
        {
            float target_reveal = 0.0f;
            if (is_idle && !has_target) {
                alone_timer_s_ += dt;
                if (alone_timer_s_ >= cfg.hidden_alone_delay_s) {
                    if (!hidden_peek_active_) {
                        hidden_peek_active_  = true;
                        hidden_peek_timer_s_ = rng.range(4.5f, 9.5f);
                    }
                    hidden_peek_timer_s_ -= dt;
                    if (hidden_peek_timer_s_ <= 0.0f) {
                        hidden_peek_active_ = false;
                        alone_timer_s_      = cfg.hidden_alone_delay_s * 0.35f; // wait before next peek
                    }
                }
                target_reveal = hidden_peek_active_ ? 1.0f : 0.0f;
            } else {
                // Someone arrived — snap back into dark inlet!
                alone_timer_s_      = 0.0f;
                hidden_peek_active_ = false;
                target_reveal       = 0.0f;
            }

            // Safety timeout on reveal mechanism if retracting fails to hit endstop
            float prev_rev = hidden_cur_reveal_;
            float speed = (target_reveal < hidden_cur_reveal_) ? 3.2f : 0.65f; // fast hide, slow peek
            hidden_cur_reveal_ += clampf(target_reveal - hidden_cur_reveal_, -speed * dt, speed * dt);

            if (target_reveal < 0.05f && hidden_cur_reveal_ < 0.05f && !reveal_endstop_retracted) {
                reveal_moving_ms_ += static_cast<uint32_t>(dt * 1000.0f);
                if (reveal_moving_ms_ > cfg.reveal_timeout_ms) {
                    reveal_fault_ = true;
                }
            } else if (reveal_endstop_retracted || fabsf(hidden_cur_reveal_ - prev_rev) > 0.001f) {
                if (reveal_endstop_retracted) {
                    reveal_moving_ms_ = 0;
                    reveal_fault_     = false;
                }
            }

            // Wary slow glancing while peeking
            float hp = (hidden_cur_reveal_ > 0.35f)
                     ? clampf(wander_pan_[4] * 0.7f + 5.0f * noise_[4].fbm2(sim_time_s * 0.4f), -25.0f, 25.0f)
                     : 0.0f;
            hidden_cur_pan_ = lerpf(hidden_cur_pan_, hp, clampf(dt * 5.0f, 0.0f, 1.0f));

            out.eye[4].pan_deg       = hidden_cur_pan_;
            out.eye[4].tilt_deg      = 0.0f;
            out.eye[4].lid_open      = hidden_cur_reveal_;
            out.eye[4].reveal        = hidden_cur_reveal_;
            out.eye[4].tracking_slot = -1;
            out.reveal_timeout_fault = reveal_fault_;
        }

        return out;
    }

private:
    float stepDominantLids(float dt, bool is_startle, float tension, Rng& rng) {
        if (is_startle) {
            blink_phase_ = 0.0f;
            return 1.22f; // wide-eyed startle flare
        }

        // Base opening narrows slightly under high tension (wary squint)
        float base_open = lerpf(1.0f, 0.84f, clampf(tension, 0.0f, 1.0f));

        if (blink_phase_ > 0.0f) {
            blink_phase_ += dt / 0.17f; // 170 ms naturalistic blink
            if (blink_phase_ >= 1.0f) {
                blink_phase_ = 0.0f;
                if (blink_double_pending_) {
                    blink_double_pending_ = false;
                    blink_timer_ = rng.range(0.10f, 0.18f); // quick double-blink gap
                } else {
                    blink_timer_ = rng.range(2.6f, 6.8f) * lerpf(1.0f, 0.7f, tension);
                }
                return base_open;
            }
            // Fast close (0..0.38), slightly slower open (0.38..1.0)
            float close_amt = (blink_phase_ < 0.38f)
                            ? easeOutCubic(blink_phase_ / 0.38f)
                            : 1.0f - easeInOutQuad((blink_phase_ - 0.38f) / 0.62f);
            return base_open * (1.0f - close_amt);
        }

        blink_timer_ -= dt;
        if (blink_timer_ <= 0.0f) {
            blink_phase_ = 0.001f;
            blink_double_pending_ = (rng.nextFloat() < 0.16f);
        }
        return base_open;
    }

    SpringDamper dom_pan_spring_;
    SpringDamper dom_tilt_spring_;

    DelayRingBuffer<float, REV4_BUF_SIZE> rev4_pan_buf_;
    DelayRingBuffer<float, REV4_BUF_SIZE> rev4_tilt_buf_;
    float rev4_cur_pan_  = 0.0f;
    float rev4_cur_tilt_ = 0.0f;

    float crossed_cur_pan_  = 0.0f;
    float crossed_cur_tilt_ = 0.0f;

    float trapped_cur_pan_ = 0.0f;

    float blink_timer_;
    float blink_phase_;
    bool  blink_double_pending_;

    float    alone_timer_s_;
    bool     hidden_peek_active_;
    float    hidden_peek_timer_s_;
    float    hidden_cur_reveal_ = 0.0f;
    float    hidden_cur_pan_    = 0.0f;
    uint32_t reveal_moving_ms_;
    bool     reveal_fault_;

    float        wander_pan_[5]{};
    float        wander_tilt_[5]{};
    float        wander_timer_[5]{};
    ValueNoise1D noise_[5];

    RadarTarget  last_vacated_target_{};
    bool         last_vacated_valid_;
};

} // namespace hod
