#pragma once
#include <math.h>
#include "config.h"
#include "motion.h"
#include "radar.h"

namespace hod {

// ============================================================================
// Five-Eye Personality & Gaze Engine (W25 Reluctant / Broken Refinement)
//
// Eyes NEVER snap in unison like a Halloween prop. Each eye is a distinct,
// damaged revision:
//   0. Dominant Eye: 0.4-1.2 s randomized stillness beat before locking on;
//                    smooth SpringDamper + organic drift + natural blinks
//   1. REV4 Eye:     1.5-2.5 s delayed ring buffer + quantized stepped angles
//                    + occasional mid-track off-target drift (sits behind gear)
//   2. Crossed Eye:  staggered acquire + stares past viewer's shoulder (large
//                    offset bias) + occasional sharp spasm twitches
//   3. Trapped Eye:  staggered acquire + 1-DOF narrow clamp + edge microtremor
//   4. Hidden Eye:   stays retracted when people are present; only peeks out
//                    after N seconds alone in IDLE; snap-retracts on arrival
//
// Per-eye refusal: on each encounter, any eye (0..3) may refuse to track at
// all for the entire encounter, remaining in detached wander.
// ============================================================================

struct EyeState {
    float  pan_deg;
    float  tilt_deg;
    float  lid_open;       // 0 = closed, 1 = normal open, 1.22 = wide startle flare
    float  reveal;         // 0 = hidden, 1 = fully peeking (Hidden eye only)
    bool   straining;      // true when Trapped eye is hitting its edge limit
    bool   refusing;       // true when this eye refused to track this encounter
    bool   waiting_lock;   // true during pre-lock stillness beat
    int8_t tracking_slot;  // -1 = wandering/refusing/waiting, 0..2 = radar target slot
};

struct EyesOutput {
    EyeState eye[5];
    bool     reveal_timeout_fault;
};

class EyeEngine {
public:
    static constexpr size_t REV4_BUF_SIZE = 300; // up to 3.0 s @ 100 Hz

    EyeEngine()
        : dom_pan_spring_(14.0f, 0.88f),
          dom_tilt_spring_(12.5f, 0.90f),
          rev4_eff_delay_s_(1.85f),
          rev4_drift_cooldown_s_(5.0f),
          rev4_drift_active_s_(0.0f),
          rev4_drift_pan_(0.0f),
          rev4_drift_tilt_(0.0f),
          crossed_twitch_cd_s_(3.2f),
          crossed_twitch_active_s_(0.0f),
          crossed_twitch_pan_(0.0f),
          crossed_twitch_tilt_(0.0f),
          blink_timer_(3.5f),
          blink_phase_(0.0f),
          blink_double_pending_(false),
          alone_timer_s_(0.0f),
          hidden_peek_active_(false),
          hidden_peek_timer_s_(0.0f),
          reveal_moving_ms_(0),
          reveal_fault_(false),
          prev_has_target_(false),
          encounter_time_s_(0.0f),
          last_vacated_valid_(false) {
        for (int i = 0; i < 5; ++i) {
            wander_pan_[i]     = 0.0f;
            wander_tilt_[i]    = 0.0f;
            wander_timer_[i]   = 1.0f + i * 0.7f;
            eye_lock_delay_[i] = 0.0f;
            eye_refusing_[i]   = false;
            hold_pan_[i]       = 0.0f;
            hold_tilt_[i]      = 0.0f;
            noise_[i]          = ValueNoise1D(101 + i * 37);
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

        // Detect new encounter vs departure for per-encounter reluctance & refusal
        if (has_target && !prev_has_target_) {
            encounter_time_s_ = 0.0f;
            // Staggered acquire delays so eyes never snap in unison
            float dmin = clampf(cfg.dom_lock_delay_min_s, 0.0f, 3.0f);
            float dmax = fmaxf(dmin, cfg.dom_lock_delay_max_s);
            eye_lock_delay_[0] = rng.range(dmin, dmax);   // Dominant: 0.4-1.2s stillness beat
            eye_lock_delay_[1] = 0.0f;                    // REV4: 1.5-2.5s delay buffer handles lag
            eye_lock_delay_[2] = rng.range(0.75f, 1.75f); // Crossed: hesitant late lock
            eye_lock_delay_[3] = rng.range(0.55f, 1.45f); // Trapped: stiff late lock
            eye_lock_delay_[4] = 0.0f;

            // Per-encounter REV4 lag in [rev4_delay_min_s, rev4_delay_max_s]
            float rmin = clampf(cfg.rev4_delay_min_s, 0.1f, 2.9f);
            float rmax = clampf(fmaxf(rmin, cfg.rev4_delay_max_s), rmin, 2.95f);
            rev4_eff_delay_s_ = rng.range(rmin, rmax);

            // Per-eye refusal roll for the whole encounter
            for (int i = 0; i < 4; ++i) {
                eye_refusing_[i] = (rng.nextFloat() < clampf(cfg.eye_refusal_prob, 0.0f, 0.95f));
            }
            eye_refusing_[4] = false;

            // Snapshot current gaze to hold motionless during each eye's stillness beat
            hold_pan_[0]  = dom_pan_spring_.position();
            hold_tilt_[0] = dom_tilt_spring_.position();
            hold_pan_[1]  = rev4_cur_pan_;
            hold_tilt_[1] = rev4_cur_tilt_;
            hold_pan_[2]  = crossed_cur_pan_;
            hold_tilt_[2] = crossed_cur_tilt_;
            hold_pan_[3]  = trapped_cur_pan_;
            hold_tilt_[3] = 0.0f;

            rev4_drift_cooldown_s_ = rng.range(3.5f, 7.5f);
            rev4_drift_active_s_   = 0.0f;
        } else if (!has_target && prev_has_target_) {
            encounter_time_s_ = 0.0f;
            for (int i = 0; i < 5; ++i) {
                eye_refusing_[i] = false;
            }
            rev4_drift_active_s_ = 0.0f;
        }
        prev_has_target_ = has_target;

        if (has_target) {
            encounter_time_s_ += dt;
            last_vacated_target_ = rf.targets[rf.primary_idx];
            last_vacated_valid_  = true;
        }

        // Update independent wander targets for each eye
        for (int i = 0; i < 5; ++i) {
            wander_timer_[i] -= dt;
            if (wander_timer_[i] <= 0.0f) {
                wander_timer_[i] = rng.range(1.8f, 5.6f);
                wander_pan_[i]   = rng.range(-30.0f, 30.0f);
                wander_tilt_[i]  = rng.range(-14.0f, 14.0f);
            }
        }

        // Helper: compute desired pan/tilt for eye `idx` given reluctance, refusal & multi-person
        auto computeDesired = [&](uint8_t idx, float& des_pan, float& des_tilt,
                                  int8_t& slot, bool& refusing, bool& waiting) {
            slot     = -1;
            refusing = false;
            waiting  = false;
            if (has_target) {
                if (eye_refusing_[idx]) {
                    // Refusal: ignores the viewer for the entire encounter
                    refusing = true;
                    des_pan  = wander_pan_[idx]  + 3.0f * noise_[idx].fbm2(sim_time_s * 0.18f);
                    des_tilt = wander_tilt_[idx] + 1.8f * noise_[idx].fbm2(sim_time_s * 0.15f + 9.0f);
                    return;
                }
                if (encounter_time_s_ < eye_lock_delay_[idx]) {
                    // Pre-lock stillness beat: hold current gaze motionless
                    waiting  = true;
                    des_pan  = hold_pan_[idx];
                    des_tilt = hold_tilt_[idx];
                    return;
                }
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
        // 0. DOMINANT EYE — 0.4-1.2s stillness beat, then measured spring lock
        // --------------------------------------------------------------------
        {
            float dp = 0.0f, dtilt = 0.0f;
            int8_t slot = -1;
            bool refusing = false, waiting = false;
            computeDesired(0, dp, dtilt, slot, refusing, waiting);
            float micro_scale = waiting ? 0.12f : 1.0f;
            float micro_p = micro_scale * 0.75f * noise_[0].fbm2(sim_time_s * 1.4f);
            float micro_t = micro_scale * 0.45f * noise_[0].fbm2(sim_time_s * 1.1f + 5.2f);
            // Measured, wary lock-on (never eager/snappy)
            float omega = (slot >= 0) ? lerpf(11.0f, 17.0f, tension) : 7.5f;
            dom_pan_spring_.setParams(omega, 0.90f);
            dom_tilt_spring_.setParams(omega * 0.9f, 0.92f);

            out.eye[0].pan_deg       = clampf(dom_pan_spring_.step(dp + micro_p, dt), -42.0f, 42.0f);
            out.eye[0].tilt_deg      = clampf(dom_tilt_spring_.step(dtilt + micro_t, dt), -26.0f, 26.0f);
            out.eye[0].lid_open      = stepDominantLids(dt, is_startle, tension, rng);
            out.eye[0].refusing      = refusing;
            out.eye[0].waiting_lock  = waiting;
            out.eye[0].tracking_slot = slot;
        }

        // --------------------------------------------------------------------
        // 1. REV4 EYE — 1.5-2.5s delay buffer + quantized steps + mid-track drift
        // --------------------------------------------------------------------
        {
            float dp = 0.0f, dtilt = 0.0f;
            int8_t slot = -1;
            bool refusing = false, waiting = false;
            computeDesired(1, dp, dtilt, slot, refusing, waiting);
            rev4_pan_buf_.push(dp);
            rev4_tilt_buf_.push(dtilt);

            // Use per-encounter jittered delay when tracking, or nominal rev4_delay_s
            float active_delay = has_target ? rev4_eff_delay_s_ : cfg.rev4_delay_s;
            size_t delay_ticks = static_cast<size_t>(
                clampf(active_delay / fmaxf(dt, 0.005f), 1.0f, static_cast<float>(REV4_BUF_SIZE - 1)));
            float lagged_p = rev4_pan_buf_.getDelayed(delay_ticks, dp);
            float lagged_t = rev4_tilt_buf_.getDelayed(delay_ticks, dtilt);

            // While encounter_time_s_ < active_delay, REV4 has not yet reacted to the new target
            bool rev4_lagging_pre_lock = (slot >= 0 && encounter_time_s_ < active_delay);
            if (rev4_lagging_pre_lock) {
                waiting = true;
            }

            // Occasional mid-track off-target drift (broken older revision loses attention)
            if (slot >= 0 && !rev4_lagging_pre_lock) {
                if (rev4_drift_active_s_ > 0.0f) {
                    rev4_drift_active_s_ -= dt;
                    lagged_p += rev4_drift_pan_;
                    lagged_t += rev4_drift_tilt_;
                } else {
                    rev4_drift_cooldown_s_ -= dt;
                    if (rev4_drift_cooldown_s_ <= 0.0f) {
                        if (rng.nextFloat() < cfg.rev4_drift_prob) {
                            rev4_drift_active_s_ = rng.range(1.6f, 3.6f);
                            float sign = (rng.nextFloat() < 0.5f) ? -1.0f : 1.0f;
                            rev4_drift_pan_  = sign * rng.range(10.0f, 20.0f);
                            rev4_drift_tilt_ = rng.range(-8.0f, 8.0f);
                        }
                        rev4_drift_cooldown_s_ = rng.range(4.0f, 8.5f);
                    }
                }
            }

            float q = fmaxf(cfg.rev4_quantize_deg, 0.5f);
            float qp = roundf(lagged_p / q) * q;
            float qt = roundf(lagged_t / q) * q;

            // Jerky mechanical snap toward quantized step
            rev4_cur_pan_  += clampf(qp - rev4_cur_pan_,  -75.0f * dt, 75.0f * dt);
            rev4_cur_tilt_ += clampf(qt - rev4_cur_tilt_, -60.0f * dt, 60.0f * dt);

            out.eye[1].pan_deg       = clampf(rev4_cur_pan_,  -40.0f, 40.0f);
            out.eye[1].tilt_deg      = clampf(rev4_cur_tilt_, -25.0f, 25.0f);
            out.eye[1].lid_open      = 1.0f;
            out.eye[1].refusing      = refusing;
            out.eye[1].waiting_lock  = waiting;
            out.eye[1].tracking_slot = rev4_lagging_pre_lock ? -1 : slot;
        }

        // --------------------------------------------------------------------
        // 2. CROSSED-OUT EYE — stares past viewer's shoulder + spasm twitches
        // --------------------------------------------------------------------
        {
            float dp = 0.0f, dtilt = 0.0f;
            int8_t slot = -1;
            bool refusing = false, waiting = false;
            computeDesired(2, dp, dtilt, slot, refusing, waiting);
            // Systematic off-target shoulder stare when tracking a person
            if (slot >= 0) {
                dp    += cfg.crossed_bias_pan_deg;
                dtilt += cfg.crossed_bias_tilt_deg;
            }

            // Occasional sharp involuntary spasm twitch
            if (crossed_twitch_active_s_ > 0.0f) {
                crossed_twitch_active_s_ -= dt;
            } else {
                crossed_twitch_cd_s_ -= dt;
                if (crossed_twitch_cd_s_ <= 0.0f) {
                    crossed_twitch_active_s_ = rng.range(0.10f, 0.22f);
                    float sgn = (rng.nextFloat() < 0.5f) ? -1.0f : 1.0f;
                    crossed_twitch_pan_  = sgn * rng.range(3.2f, 6.0f);
                    crossed_twitch_tilt_ = rng.range(-2.5f, 2.5f);
                    crossed_twitch_cd_s_ = rng.range(2.6f, 6.8f);
                }
            }
            float micro_tw = (noise_[2].sample(sim_time_s * 3.8f) > 0.78f)
                           ? 1.8f * noise_[2].sample(sim_time_s * 17.0f) : 0.0f;
            float spasm_p = (crossed_twitch_active_s_ > 0.0f) ? crossed_twitch_pan_ : 0.0f;
            float spasm_t = (crossed_twitch_active_s_ > 0.0f) ? crossed_twitch_tilt_ : 0.0f;

            crossed_cur_pan_  = lerpf(crossed_cur_pan_,  dp + micro_tw + spasm_p, clampf(dt * 6.5f, 0.0f, 1.0f));
            crossed_cur_tilt_ = lerpf(crossed_cur_tilt_, dtilt + spasm_t,         clampf(dt * 5.8f, 0.0f, 1.0f));

            out.eye[2].pan_deg       = clampf(crossed_cur_pan_,  -40.0f, 40.0f);
            out.eye[2].tilt_deg      = clampf(crossed_cur_tilt_, -25.0f, 25.0f);
            out.eye[2].lid_open      = 1.0f;
            out.eye[2].refusing      = refusing;
            out.eye[2].waiting_lock  = waiting;
            out.eye[2].tracking_slot = slot;
        }

        // --------------------------------------------------------------------
        // 3. TRAPPED EYE — 1-DOF clamped narrow range + edge-strain microtremor
        // --------------------------------------------------------------------
        {
            float dp = 0.0f, dtilt = 0.0f;
            int8_t slot = -1;
            bool refusing = false, waiting = false;
            computeDesired(3, dp, dtilt, slot, refusing, waiting);
            float lim = fmaxf(cfg.trapped_limit_deg, 4.0f);
            bool straining = (slot >= 0) && (fabsf(dp) > lim + 2.0f);
            float clamped_p = clampf(dp, -lim, lim);
            if (straining) {
                // 14 Hz microtremor fighting the surrounding gears
                clamped_p += cfg.trapped_tremor_deg * sinf(sim_time_s * 88.0f) *
                             (0.6f + 0.4f * noise_[3].sample(sim_time_s * 6.0f));
            }
            trapped_cur_pan_ = lerpf(trapped_cur_pan_, clamped_p, clampf(dt * 8.5f, 0.0f, 1.0f));

            out.eye[3].pan_deg       = clampf(trapped_cur_pan_, -lim - 3.0f, lim + 3.0f);
            out.eye[3].tilt_deg      = 0.0f;
            out.eye[3].lid_open      = 1.0f;
            out.eye[3].straining     = straining;
            out.eye[3].refusing      = refusing;
            out.eye[3].waiting_lock  = waiting;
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
                // Someone arrived (or DEEP_IDLE) — snap back into dark inlet!
                alone_timer_s_      = 0.0f;
                hidden_peek_active_ = false;
                target_reveal       = 0.0f;
            }

            // Safety timeout on reveal mechanism if optional endstop is enabled
            float prev_rev = hidden_cur_reveal_;
            float speed = (target_reveal < hidden_cur_reveal_) ? 3.2f : 0.65f; // fast hide, slow peek
            hidden_cur_reveal_ += clampf(target_reveal - hidden_cur_reveal_, -speed * dt, speed * dt);

            if (!cfg.reveal_endstop_enabled) {
                reveal_moving_ms_ = 0;
                reveal_fault_     = false;
            } else if (target_reveal < 0.05f && hidden_cur_reveal_ < 0.05f && !reveal_endstop_retracted) {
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

            // Wary slow glancing while peeking (if pan servo installed)
            float hp = (cfg.hidden_eye_has_pan && hidden_cur_reveal_ > 0.35f)
                     ? clampf(wander_pan_[4] * 0.7f + 5.0f * noise_[4].fbm2(sim_time_s * 0.4f), -25.0f, 25.0f)
                     : 0.0f;
            hidden_cur_pan_ = lerpf(hidden_cur_pan_, hp, clampf(dt * 5.0f, 0.0f, 1.0f));

            out.eye[4].pan_deg       = hidden_cur_pan_;
            out.eye[4].tilt_deg      = 0.0f;
            out.eye[4].lid_open      = hidden_cur_reveal_;
            out.eye[4].reveal        = hidden_cur_reveal_;
            out.eye[4].refusing      = false;
            out.eye[4].waiting_lock  = false;
            out.eye[4].tracking_slot = -1;
            out.reveal_timeout_fault = reveal_fault_;
        }

        return out;
    }

    float rev4EffectiveDelayS() const { return rev4_eff_delay_s_; }
    float dominantLockDelayS()  const { return eye_lock_delay_[0]; }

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
    float rev4_cur_pan_          = 0.0f;
    float rev4_cur_tilt_         = 0.0f;
    float rev4_eff_delay_s_;
    float rev4_drift_cooldown_s_;
    float rev4_drift_active_s_;
    float rev4_drift_pan_;
    float rev4_drift_tilt_;

    float crossed_cur_pan_       = 0.0f;
    float crossed_cur_tilt_      = 0.0f;
    float crossed_twitch_cd_s_;
    float crossed_twitch_active_s_;
    float crossed_twitch_pan_;
    float crossed_twitch_tilt_;

    float trapped_cur_pan_       = 0.0f;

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

    bool  prev_has_target_;
    float encounter_time_s_;
    float eye_lock_delay_[5]{};
    bool  eye_refusing_[5]{};
    float hold_pan_[5]{};
    float hold_tilt_[5]{};

    float        wander_pan_[5]{};
    float        wander_tilt_[5]{};
    float        wander_timer_[5]{};
    ValueNoise1D noise_[5];

    RadarTarget  last_vacated_target_{};
    bool         last_vacated_valid_;
};

} // namespace hod
