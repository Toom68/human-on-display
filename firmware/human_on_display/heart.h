#pragma once
#include <math.h>
#include "config.h"
#include "motion.h"

namespace hod {

// ============================================================================
// Physiologic Heartbeat & HRV Generator
//
// Normal mode: naturalistic RR interval variability combining:
//   - Respiratory Sinus Arrhythmia (RSA): heart accelerates on lung inhale,
//     slows on exhale
//   - Baroreflex Mayer wave (~0.1 Hz slow autonomic oscillation)
//   - Deterministic chaotic logistic map (x_{n+1} = r * x_n * (1 - x_n))
//     so intervals never sound like either a metronome or harsh white noise.
//
// Takeover mode:
//   - METRONOME: HRV collapses to 0.0 -> dead-flat exact mechanical period
//   - FIGHTBACK: ectopic premature beats + chaotic bursts bucking the clamp
// ============================================================================

enum class HeartMode : uint8_t {
    NORMAL    = 0,
    METRONOME = 1,
    FIGHTBACK = 2
};

struct HeartOutput {
    bool  beat_triggered;    // true on the single tick a beat fires
    float beat_envelope;     // 0..1 fast systole + diastolic decay (for heart actuator)
    float current_bpm;       // instantaneous BPM (60 / rr_s)
    float last_rr_s;         // last RR interval in seconds
    float pulse_intensity;   // 0..1 mechanical beat strength
};

class HeartGenerator {
public:
    HeartGenerator()
        : phase_s_(0.0f),
          next_rr_s_(1.0f),
          envelope_(0.0f),
          chaos_x_(0.371f),
          mayer_phase_(0.0f),
          beat_count_(0) {}

    HeartOutput step(float dt, float tension, float lung_inhale_signal,
                     HeartMode mode, const Config& cfg, Rng& rng) {
        HeartOutput out{};
        mayer_phase_ += dt * 2.0f * 3.14159265f * 0.105f; // ~0.1 Hz Mayer wave
        if (mayer_phase_ > 6.2831853f) mayer_phase_ -= 6.2831853f;

        // Systole/diastole envelope decay (sharp rise on beat, double-hump decay)
        envelope_ *= expf(-dt * 9.5f);

        phase_s_ += dt;
        if (phase_s_ >= next_rr_s_) {
            phase_s_ -= next_rr_s_;
            if (phase_s_ > 0.25f) phase_s_ = 0.0f;

            out.beat_triggered = true;
            ++beat_count_;

            // Compute next RR interval
            if (mode == HeartMode::METRONOME) {
                next_rr_s_ = 60.0f / fmaxf(cfg.heart_bpm_metronome, 30.0f);
                out.pulse_intensity = 0.85f;
            } else {
                float base_bpm = lerpf(cfg.heart_bpm_idle, cfg.heart_bpm_tense,
                                       clampf(tension, 0.0f, 1.0f));
                float base_rr = 60.0f / fmaxf(base_bpm, 30.0f);

                // Advance chaotic logistic map
                float r = clampf(cfg.heart_chaos_r, 3.57f, 3.96f);
                chaos_x_ = r * chaos_x_ * (1.0f - chaos_x_);
                if (chaos_x_ < 0.02f || chaos_x_ > 0.98f) chaos_x_ = 0.413f;
                float chaos_centered = (chaos_x_ - 0.5f) * 2.0f; // [-1, 1]

                // RSA: inhale shortens RR (faster HR), exhale lengthens RR
                float rsa = -0.35f * clampf(lung_inhale_signal, -1.0f, 1.0f);
                // Mayer wave: slow ~10s baroreflex oscillation
                float mayer = 0.25f * sinf(mayer_phase_);

                float hrv_scale = cfg.heart_hrv_amount * (1.0f - 0.35f * tension);
                float mod = hrv_scale * (0.50f * chaos_centered + 0.30f * rsa + 0.20f * mayer);

                if (mode == HeartMode::FIGHTBACK) {
                    // Ectopic premature beat followed by compensatory pause
                    if ((beat_count_ % 3) == 1) {
                        mod -= 0.28f; // premature beat bucking the clamp
                    } else if ((beat_count_ % 3) == 2) {
                        mod += 0.26f; // compensatory pause
                    }
                    mod += rng.range(-0.08f, 0.08f);
                }

                next_rr_s_ = clampf(base_rr * (1.0f + mod), 0.36f, 1.45f);
                out.pulse_intensity = clampf(0.65f + 0.35f * tension +
                                             (mode == HeartMode::FIGHTBACK ? 0.15f : 0.0f),
                                             0.0f, 1.0f);
            }
            envelope_ = out.pulse_intensity;
        }

        out.beat_envelope = envelope_;
        out.last_rr_s     = next_rr_s_;
        out.current_bpm   = 60.0f / fmaxf(next_rr_s_, 0.25f);
        return out;
    }

    uint32_t beatCount() const { return beat_count_; }

private:
    float    phase_s_;
    float    next_rr_s_;
    float    envelope_;
    float    chaos_x_;
    float    mayer_phase_;
    uint32_t beat_count_;
};

} // namespace hod
