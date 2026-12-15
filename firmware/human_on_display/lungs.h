#pragma once
#include <math.h>
#include "config.h"
#include "motion.h"

namespace hod {

// ============================================================================
// Asymmetric Physiologic Lung Motion Shaper
//
// Never a sine wave! Real fear-reactive breathing has:
//   - Fast active inhale (~30% of cycle, easeOutCubic)
//   - End-inspiratory pause (~8% hold at peak)
//   - Slower passive exhale (~48% of cycle, easeInOutQuad + tail)
//   - End-expiratory rest (~14% at trough)
//   - Two lungs running out of phase (configurable phase offset)
//   - Startle freeze (breath held immediately)
//   - Occasional catch/hitch during RECOVER or TENSE
//   - Occasional deep sigh in IDLE (1.35x amplitude, extended exhale)
// ============================================================================

struct LungOutput {
    float lung1_inflate;   // 0..1 (primary right lung)
    float lung2_inflate;   // 0..1 (secondary lower-center lung, out of phase)
    float inhale_signal;   // -1 (exhaling) .. +1 (inhaling) for Heart RSA coupling
    float crank_duty;      // 0..1 target motor duty for bellows crank drive
    float breaths_per_min;
    bool  is_sighing;
    bool  is_hitching;
};

class LungShaper {
public:
    LungShaper()
        : phase_(0.0f),
          sigh_active_(false),
          hitch_timer_(0.0f),
          hitch_cooldown_(4.0f),
          noise_(404) {}

    LungOutput step(float dt, float lung_tension, bool frozen, bool recovering,
                    bool metronome, const Config& cfg, Rng& rng, float sim_time_s) {
        LungOutput out{};
        float bpm = lerpf(cfg.lung_bpm_idle, cfg.lung_bpm_tense,
                          clampf(lung_tension, 0.0f, 1.0f));
        if (metronome) {
            bpm = 18.0f; // mechanically even during takeover
            sigh_active_ = false;
            hitch_timer_ = 0.0f;
        }
        if (sigh_active_) {
            bpm *= 0.68f; // deeper, slower sigh
        }
        out.breaths_per_min = bpm;

        if (hitch_cooldown_ > 0.0f) hitch_cooldown_ -= dt;

        if (frozen) {
            // STARTLE: hold breath right where it is
            out.lung1_inflate = shapeCycle(phase_, sigh_active_);
            out.lung2_inflate = shapeCycle(wrap01(phase_ - cfg.lung_phase_offset), sigh_active_);
            out.inhale_signal = 0.0f;
            out.crank_duty    = 0.0f;
            out.is_sighing    = sigh_active_;
            out.is_hitching   = false;
            return out;
        }

        // Occasional breath catch/hitch mid-inhale during RECOVER or high TENSE
        if (hitch_timer_ > 0.0f) {
            hitch_timer_ -= dt;
            out.is_hitching = true;
        } else if (!metronome && hitch_cooldown_ <= 0.0f &&
                   (recovering || lung_tension > 0.55f) &&
                   phase_ > 0.12f && phase_ < 0.28f) {
            float hitch_chance = recovering ? 0.30f : 0.12f;
            if (rng.nextFloat() < hitch_chance * dt * 4.0f) {
                hitch_timer_    = rng.range(0.22f, 0.55f);
                hitch_cooldown_ = rng.range(3.5f, 8.0f);
                out.is_hitching = true;
            }
        }

        float prev_phase = phase_;
        if (!out.is_hitching) {
            float rate_jitter = metronome ? 1.0f : (1.0f + 0.08f * noise_.fbm2(sim_time_s * 0.25f));
            phase_ += (bpm / 60.0f) * rate_jitter * dt;
            if (phase_ >= 1.0f) {
                phase_ -= 1.0f;
                // Decide whether the new breath is a sigh (only when calm/idle)
                if (!metronome && lung_tension < 0.25f && !recovering) {
                    sigh_active_ = (rng.nextFloat() < cfg.lung_sigh_prob);
                } else {
                    sigh_active_ = false;
                }
            }
        }

        float l1 = shapeCycle(phase_, sigh_active_);
        float l2 = shapeCycle(wrap01(phase_ - cfg.lung_phase_offset), sigh_active_);

        // Slight shallowing of depth at extreme panic (rapid shallow panting)
        float depth = sigh_active_ ? 1.0f : lerpf(0.76f, 0.92f, clampf(lung_tension, 0.0f, 1.0f));
        if (lung_tension > 0.85f) depth *= 0.90f;

        out.lung1_inflate = clampf(l1 * depth, 0.0f, 1.0f);
        out.lung2_inflate = clampf(l2 * depth, 0.0f, 1.0f);

        // Derivative approximation for RSA coupling (+1 inhaling, -1 exhaling)
        float dl = shapeCycle(phase_, sigh_active_) - shapeCycle(prev_phase, sigh_active_);
        out.inhale_signal = clampf(dl / fmaxf(dt, 0.001f) * 0.6f, -1.0f, 1.0f);

        // Crank motor duty: proportional to breathing velocity + gentle floor
        float speed_norm = clampf((bpm - 8.0f) / 30.0f, 0.0f, 1.0f);
        out.crank_duty = out.is_hitching ? 0.0f
                       : clampf(0.24f + 0.52f * speed_norm, 0.0f, cfg.motor_max_duty);
        out.is_sighing = sigh_active_;
        return out;
    }

    static float shapeCycle(float p, bool sigh) {
        p = wrap01(p);
        const float t_in   = sigh ? 0.34f : 0.30f;
        const float t_hold = sigh ? 0.43f : 0.38f;
        const float t_ex   = sigh ? 0.92f : 0.86f;

        if (p < t_in) {
            return easeOutCubic(p / t_in);
        } else if (p < t_hold) {
            return 1.0f;
        } else if (p < t_ex) {
            float u = (p - t_hold) / (t_ex - t_hold);
            return 1.0f - easeInOutQuad(u);
        } else {
            return 0.0f;
        }
    }

private:
    static float wrap01(float x) {
        while (x < 0.0f) x += 1.0f;
        while (x >= 1.0f) x -= 1.0f;
        return x;
    }

    float        phase_;
    bool         sigh_active_;
    float        hitch_timer_;
    float        hitch_cooldown_;
    ValueNoise1D noise_;
};

} // namespace hod
