#pragma once
#include <stdint.h>
#include "hal.h"
#include "config.h"
#include "motion.h"

namespace hod {

// ============================================================================
// Rare Takeover Attempt Scheduler (Overlay State)
//
// The machine tries to claim the heart:
//   1. CLAMPING  (2.0 s) — ribcage / clamp tightens smoothly
//   2. METRONOME (~12 s) — heartbeat & gears lock to dead-even mechanical beat
//   3. FIGHTBACK (~5 s)  — heart bucks with irregular ectopic beats, clamp yields
//
// Probability / frequency increases slowly with cumulative uptime persisted
// in ESP32 NVS flash (every 5 minutes + on each takeover event).
// ============================================================================

enum class TakeoverPhase : uint8_t {
    INACTIVE  = 0,
    CLAMPING  = 1,
    METRONOME = 2,
    FIGHTBACK = 3
};

class TakeoverScheduler {
public:
    TakeoverScheduler()
        : phase_(TakeoverPhase::INACTIVE),
          phase_timer_s_(0.0f),
          uptime_accum_s_(0.0f),
          mins_since_persist_(0),
          total_uptime_min_(0),
          takeover_count_(0),
          next_check_s_(10.0f) {}

    void loadFromNvs(IHal& hal) {
        uint32_t up = 0, cnt = 0;
        if (hal.nvsReadU32("uptime_min", up))  total_uptime_min_ = up;
        if (hal.nvsReadU32("takeover_cnt", cnt)) takeover_count_ = cnt;
    }

    void triggerNow(IHal& hal) {
        if (phase_ == TakeoverPhase::INACTIVE) {
            phase_         = TakeoverPhase::CLAMPING;
            phase_timer_s_ = 0.0f;
            ++takeover_count_;
            hal.nvsWriteU32("takeover_cnt", takeover_count_);
        }
    }

    void abort() {
        phase_ = TakeoverPhase::INACTIVE;
        phase_timer_s_ = 0.0f;
    }

    // Account for cumulative wall-clock uptime independently of active state (e.g. DEEP_IDLE)
    void accumulateUptime(float dt, IHal& hal) {
        // Track cumulative uptime and persist every 5 minutes (flash-wear friendly)
        uptime_accum_s_ += dt;
        while (uptime_accum_s_ >= 60.0f) {
            uptime_accum_s_ -= 60.0f;
            ++total_uptime_min_;
            if (++mins_since_persist_ >= 5) {
                mins_since_persist_ = 0;
                hal.nvsWriteU32("uptime_min", total_uptime_min_);
            }
        }
    }

    void step(float dt, bool allow_new_trigger, const Config& cfg, IHal& hal, Rng& rng) {
        if (phase_ == TakeoverPhase::INACTIVE) {
            if (!allow_new_trigger) return;
            next_check_s_ -= dt;
            if (next_check_s_ <= 0.0f) {
                next_check_s_ = 5.0f; // evaluate Poisson hazard every 5 s
                float interval_min = currentMeanIntervalMin(cfg);
                float lambda_per_check = 5.0f / fmaxf(interval_min * 60.0f, 30.0f);
                if (rng.nextFloat() < lambda_per_check) {
                    triggerNow(hal);
                }
            }
            return;
        }

        phase_timer_s_ += dt;
        switch (phase_) {
            case TakeoverPhase::CLAMPING:
                if (phase_timer_s_ >= 2.0f) {
                    phase_ = TakeoverPhase::METRONOME;
                    phase_timer_s_ = 0.0f;
                }
                break;
            case TakeoverPhase::METRONOME:
                if (phase_timer_s_ >= cfg.takeover_metronome_s) {
                    phase_ = TakeoverPhase::FIGHTBACK;
                    phase_timer_s_ = 0.0f;
                }
                break;
            case TakeoverPhase::FIGHTBACK:
                if (phase_timer_s_ >= cfg.takeover_fightback_s) {
                    phase_ = TakeoverPhase::INACTIVE;
                    phase_timer_s_ = 0.0f;
                }
                break;
            default:
                break;
        }
    }

    float currentMeanIntervalMin(const Config& cfg) const {
        float hours = static_cast<float>(total_uptime_min_) / 60.0f;
        float frac  = clampf(hours / fmaxf(cfg.takeover_escalation_hours, 0.5f), 0.0f, 1.0f);
        return lerpf(cfg.takeover_base_interval_min, cfg.takeover_min_interval_min, frac);
    }

    // Clamp engagement 0..1
    float clampAmount(const Config& cfg) const {
        switch (phase_) {
            case TakeoverPhase::INACTIVE:  return 0.0f;
            case TakeoverPhase::CLAMPING:  return easeInOutCubic(phase_timer_s_ / 2.0f);
            case TakeoverPhase::METRONOME: return 1.0f;
            case TakeoverPhase::FIGHTBACK:
                return 1.0f - easeOutCubic(phase_timer_s_ / fmaxf(cfg.takeover_fightback_s, 0.5f));
        }
        return 0.0f;
    }

    TakeoverPhase phase()           const { return phase_; }
    bool          isActive()        const { return phase_ != TakeoverPhase::INACTIVE; }
    uint32_t      totalUptimeMin()  const { return total_uptime_min_; }
    uint32_t      takeoverCount()   const { return takeover_count_; }

    // For testing escalation directly
    void setUptimeMinutesForTest(uint32_t mins) { total_uptime_min_ = mins; }

private:
    TakeoverPhase phase_;
    float         phase_timer_s_;
    float         uptime_accum_s_;
    uint8_t       mins_since_persist_;
    uint32_t      total_uptime_min_;
    uint32_t      takeover_count_;
    float         next_check_s_;
};

} // namespace hod
