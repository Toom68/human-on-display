#pragma once
#include <math.h>
#include "config.h"
#include "motion.h"

namespace hod {

// ============================================================================
// Asymmetric Physiologic Lung Motion Shaper (W25 Breathing Cap Refinement)
//
// Never a sine wave, and never noisy 32 bpm panting! Suppressed fear is
// capped at 16-20 shallow, hitched, suffocated gasps per minute:
//   - Calm:  fast active inhale (~30%), brief hold (~8%), slow exhale (~48%), rest (~14%)
//   - Tense: clipped gasp inhale (~21%), tense catch/hold (~16%), choked exhale (~39%),
//            tense empty pause (~24%), shallower amplitude (~0.52 vs 0.80 calm)
//   - Two lungs running out of phase (configurable phase offset)
//   - Startle freeze (breath held immediately)
//   - Frequent catch/hitch mid-inhale during TENSE or RECOVER
//   - Occasional deep sigh in IDLE (full amplitude, extended slow exhale)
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
    static constexpr float MAX_SAFE_TENSE_BPM = 20.0f;

    LungShaper()
        : phase_(0.0f),
          sigh_active_(false),
          hitch_timer_(0.0f),
          hitch_cooldown_(3.0f),
          noise_(404) {}

    LungOutput step(float dt, float lung_tension, bool frozen, bool recovering,
                    bool metronome, const Config& cfg, Rng& rng, float sim_time_s) {
        LungOutput out{};
        const float t = clampf(lung_tension, 0.0f, 1.0f);
        const float max_bpm = clampf(cfg.lung_bpm_tense, 12.0f, MAX_SAFE_TENSE_BPM);
        float bpm = lerpf(cfg.lung_bpm_idle, max_bpm, t);
        if (metronome) {
            bpm = 15.0f; // mechanically even during takeover
            sigh_active_ = false;
            hitch_timer_ = 0.0f;
        }
        if (sigh_active_) {
            bpm *= 0.68f; // deeper, slower sigh
        }
        bpm = clampf(bpm, 5.0f, MAX_SAFE_TENSE_BPM);
        out.breaths_per_min = bpm;

        if (hitch_cooldown_ > 0.0f) hitch_cooldown_ -= dt;

        // Shallow, suffocated amplitude under high tension; full depth on idle sighs
        float depth = sigh_active_ ? 1.0f : lerpf(0.80f, 0.52f, t);

        if (frozen) {
            // STARTLE: hold breath right where it is
            out.lung1_inflate = clampf(shapeCycle(phase_, sigh_active_, t) * depth, 0.0f, 1.0f);
            out.lung2_inflate = clampf(shapeCycle(wrap01(phase_ - cfg.lung_phase_offset), sigh_active_, t) * depth, 0.0f, 1.0f);
            out.inhale_signal = 0.0f;
            out.crank_duty    = 0.0f;
            out.is_sighing    = sigh_active_;
            out.is_hitching   = false;
            return out;
        }

        // Frequent breath catch/hitch mid-inhale during TENSE or RECOVER (suffocated gasps)
        if (hitch_timer_ > 0.0f) {
            hitch_timer_ -= dt;
            out.is_hitching = true;
        } else if (!metronome && hitch_cooldown_ <= 0.0f &&
                   (recovering || t > 0.40f) &&
                   phase_ > 0.09f && phase_ < 0.25f) {
            float hitch_chance = recovering ? 0.32f : (0.16f + 0.18f * t);
            if (rng.nextFloat() < hitch_chance * dt * 4.5f) {
                hitch_timer_    = rng.range(0.24f, 0.60f);
                hitch_cooldown_ = rng.range(2.8f, 6.5f);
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
                if (!metronome && t < 0.25f && !recovering) {
                    sigh_active_ = (rng.nextFloat() < cfg.lung_sigh_prob);
                } else {
                    sigh_active_ = false;
                }
            }
        }

        float l1 = shapeCycle(phase_, sigh_active_, t);
        float l2 = shapeCycle(wrap01(phase_ - cfg.lung_phase_offset), sigh_active_, t);

        out.lung1_inflate = clampf(l1 * depth, 0.0f, 1.0f);
        out.lung2_inflate = clampf(l2 * depth, 0.0f, 1.0f);

        // Derivative approximation for RSA coupling (+1 inhaling, -1 exhaling)
        float dl = shapeCycle(phase_, sigh_active_, t) - shapeCycle(prev_phase, sigh_active_, t);
        out.inhale_signal = clampf(dl / fmaxf(dt, 0.001f) * 0.6f, -1.0f, 1.0f);

        // Crank motor duty: scaled cleanly to quiet 10-20 bpm range
        float speed_norm = clampf((bpm - 8.0f) / 14.0f, 0.0f, 1.0f);
        out.crank_duty = out.is_hitching ? 0.0f
                       : clampf(0.22f + 0.44f * speed_norm, 0.0f, cfg.motor_max_duty);
        out.is_sighing = sigh_active_;
        return out;
    }

    static float shapeCycle(float p, bool sigh, float tension = 0.0f) {
        p = wrap01(p);
        float t = clampf(tension, 0.0f, 1.0f);
        const float t_in   = sigh ? 0.34f : lerpf(0.30f, 0.21f, t);
        const float t_hold = sigh ? 0.43f : lerpf(0.38f, 0.37f, t);
        const float t_ex   = sigh ? 0.92f : lerpf(0.86f, 0.76f, t);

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
