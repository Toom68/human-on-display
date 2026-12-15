#pragma once
#include <stdint.h>
#include <math.h>
#include "hal.h"
#include "config.h"
#include "motion.h"
#include "radar.h"
#include "heart.h"
#include "lungs.h"
#include "eyes.h"
#include "takeover.h"
#include "servo_mgr.h"

namespace hod {

// ============================================================================
// Master Behaviour Engine — The Mind of the Machine
//
// Core state machine:
//   IDLE     — alone, slow uneven heartbeat, independent wandering eyes,
//              idle micro-behaviours (gear twitches, cam-taps, hidden eye peek)
//   DEEP_IDLE— W22 long empty-room sleep: motors & servo MOSFET rail powered down
//   STARTLE  — person arrives: variable 1-6s freeze (weighted short, occasional
//              exhausted non-response skip), breath held, gears stop dead,
//              dominant eyelids flare wide, eyes reluctantly stagger lock-on
//   TENSE    — proximity-scaled fear cascade:
//              HEART (0s) -> RATCHET/TRAIN A (+0.45s) -> GEARS B/C (+0.90s)
//              -> LUNGS (+1.35s). Ribcage tightens, throat strains silently,
//              some gears race while Train C intermittently stalls.
//              Slow habituation to motionless people; spikes on sudden motion.
//   RECOVER  — person leaves: uneven settling with shudders, breath hitches,
//              eyes keep checking vacated spot before returning to IDLE.
//
// Overlay:
//   TAKEOVER — rare uptime-escalating event where clamp squeezes heart to
//              metronome-regular, then heart fights back to irregular.
// ============================================================================

enum class CreatureState : uint8_t {
    IDLE      = 0,
    STARTLE   = 1,
    TENSE     = 2,
    RECOVER   = 3,
    DEEP_IDLE = 4  // W22: long empty-room sleep, motors & servo rail powered down
};

enum class TestMode : uint8_t {
    OFF     = 0,
    EYES    = 1,
    GEARS   = 2,
    LUNGS   = 3,
    PUMP    = 4,
    HEART   = 5,
    RIBCAGE = 6,
    THROAT  = 7,
    RADAR   = 8
};

inline const char* stateName(CreatureState s) {
    switch (s) {
        case CreatureState::IDLE:      return "IDLE";
        case CreatureState::STARTLE:   return "STARTLE";
        case CreatureState::TENSE:     return "TENSE";
        case CreatureState::RECOVER:   return "RECOVER";
        case CreatureState::DEEP_IDLE: return "DEEP_IDLE";
    }
    return "UNKNOWN";
}

inline const char* takeoverPhaseName(TakeoverPhase p) {
    switch (p) {
        case TakeoverPhase::INACTIVE:  return "INACTIVE";
        case TakeoverPhase::CLAMPING:  return "CLAMPING";
        case TakeoverPhase::METRONOME: return "METRONOME";
        case TakeoverPhase::FIGHTBACK: return "FIGHTBACK";
    }
    return "UNKNOWN";
}

struct TelemetrySnapshot {
    CreatureState state;
    TakeoverPhase takeover_phase;
    TestMode      test_mode;
    float         tension_heart;
    float         tension_ratchet;
    float         tension_gears;
    float         tension_lungs;
    float         habituation;
    float         ribcage_tighten;  // 0..1
    float         throat_strain;    // 0..1
    float         motor_duty[NUM_MOTORS];
    HeartOutput   heart;
    LungOutput    lungs;
    EyesOutput    eyes;
    RadarFrame    radar;
    float            temp_c;
    TempSensorSource temp_source;
    float            thermal_scale;
    uint32_t         hardware_faults;
    bool             artistic_gear_c_stalled;
    bool             servo_power_enabled;
    bool             motor_power_enabled;
    float            active_startle_duration_s;
    bool             encounter_no_startle;
    float            eff_cascade_ratchet_s;
    float            eff_cascade_gears_s;
    float            eff_cascade_lungs_s;
    uint32_t         uptime_min;
    uint32_t         takeover_count;
};

class BehaviourEngine {
public:
    static constexpr size_t CASCADE_BUF_SIZE = 320; // 3.2 s @ 100 Hz

    BehaviourEngine()
        : cfg_(makeDefaultConfig()),
          state_(CreatureState::IDLE),
          test_mode_(TestMode::OFF),
          state_timer_s_(0.0f),
          sim_time_s_(0.0f),
          target_absent_s_(0.0f),
          idle_alone_s_(0.0f),
          active_startle_duration_s_(1.5f),
          encounter_no_startle_(false),
          eff_cascade_ratchet_s_(0.45f),
          eff_cascade_gears_s_(0.90f),
          eff_cascade_lungs_s_(1.35f),
          tension_raw_(0.0f),
          tension_smooth_(0.0f),
          habituation_(0.0f),
          motionless_s_(0.0f),
          last_pri_x_(0.0f),
          last_pri_y_(0.0f),
          twitch_timer_s_(3.0f),
          twitch_active_s_(0.0f),
          gear_c_stall_timer_(0.0f),
          servo_power_enabled_(true),
          motor_power_enabled_(true),
          hardware_faults_(FAULT_NONE),
          rng_(0xC0FFEE42u),
          recover_noise_(777) {
        cascade_buf_.clear(0.0f);
        last_snap_ = {};
    }

    void begin(IHal& hal) {
        // Load saved config from NVS if valid (rejects corrupted / non-finite blobs)
        Config stored{};
        if (hal.nvsReadBlob("hod_cfg", &stored, sizeof(Config)) &&
            isValidConfig(stored)) {
            cfg_ = stored;
        }
        takeover_.loadFromNvs(hal);
        if (hal.wasBrownoutReset()) {
            hardware_faults_ |= FAULT_BROWNOUT_BOOT;
        }
    }

    void step(float dt, IHal& hal) {
        dt = clampf(dt, 0.002f, 0.05f);
        sim_time_s_    += dt;
        state_timer_s_ += dt;
        const uint32_t now_ms = hal.millis();

        hal.feedWatchdog();

        // Accumulate cumulative takeover uptime independently of DEEP_IDLE / test / fault state
        takeover_.accumulateUptime(dt, hal);

        // 1. Update radar & check hardware health
        radar_.updateFromHal(hal, cfg_, now_ms);
        updateFaultsAndThermal(hal, now_ms);

        // If critical thermal fault -> safe park everything
        if (hardware_faults_ & FAULT_THERMAL_CRIT) {
            safePark(hal);
            return;
        }

        // 2. Subsystem test mode bypasses creature state machine cleanly
        if (test_mode_ != TestMode::OFF && test_mode_ != TestMode::RADAR) {
            setPowerRails(hal, true, true);
            stepTestMode(dt, hal);
            return;
        }

        const RadarFrame& rf = radar_.frame();
        const bool target_present = (rf.primary_idx >= 0);

        // 3. State machine transitions (W25: variable 1-6s freeze, exhausted non-response, DEEP_IDLE)
        if (target_present) {
            target_absent_s_ = 0.0f;
            idle_alone_s_    = 0.0f;
            if (state_ == CreatureState::DEEP_IDLE) {
                // Wake from deep sleep on radar event
                setPowerRails(hal, true, true);
            }
            if (state_ == CreatureState::IDLE ||
                state_ == CreatureState::DEEP_IDLE ||
                state_ == CreatureState::RECOVER) {
                habituation_  = 0.0f;
                motionless_s_ = 0.0f;
                sampleEncounterTimings();
                if (rng_.nextFloat() < clampf(cfg_.startle_skip_prob, 0.0f, 0.8f)) {
                    // Exhausted non-response: skip startle freeze completely
                    encounter_no_startle_ = true;
                    enterState(CreatureState::TENSE);
                } else {
                    encounter_no_startle_ = false;
                    enterState(CreatureState::STARTLE);
                }
            } else if (state_ == CreatureState::STARTLE &&
                       state_timer_s_ >= active_startle_duration_s_) {
                enterState(CreatureState::TENSE);
            }
        } else {
            target_absent_s_ += dt;
            if ((state_ == CreatureState::TENSE || state_ == CreatureState::STARTLE) &&
                target_absent_s_ >= cfg_.target_lost_timeout_s) {
                encounter_no_startle_ = false;
                enterState(CreatureState::RECOVER);
            } else if (state_ == CreatureState::RECOVER &&
                       state_timer_s_ >= cfg_.recover_duration_s) {
                enterState(CreatureState::IDLE);
                idle_alone_s_ = 0.0f;
            } else if (state_ == CreatureState::IDLE) {
                idle_alone_s_ += dt;
                if (cfg_.deep_idle_timeout_s > 0.0f &&
                    idle_alone_s_ >= cfg_.deep_idle_timeout_s) {
                    takeover_.abort();
                    enterState(CreatureState::DEEP_IDLE);
                }
            }
        }

        // DEEP_IDLE sleep: park all gear trains, detach & kill servo MOSFET rail + motor STBY
        if (state_ == CreatureState::DEEP_IDLE) {
            stepDeepIdle(hal, rf);
            return;
        }

        // Ensure power rails are energized when active (e.g. after recovering from thermal crit)
        setPowerRails(hal, true, true);

        // 4. Proximity-scaled tension + habituation + sudden-movement spike
        if (target_present) {
            const RadarTarget& pri = rf.targets[rf.primary_idx];
            float prox = 1.0f - clampf((pri.dist_mm - cfg_.close_dist_mm) /
                                       fmaxf(cfg_.detect_max_dist_mm - cfg_.close_dist_mm, 100.0f),
                                       0.0f, 1.0f);
            float pos_delta = sqrtf((pri.x_mm - last_pri_x_) * (pri.x_mm - last_pri_x_) +
                                    (pri.y_mm - last_pri_y_) * (pri.y_mm - last_pri_y_));
            last_pri_x_ = pri.x_mm;
            last_pri_y_ = pri.y_mm;

            // Sudden movement spike breaks habituation immediately
            if (rf.max_speed_cms >= cfg_.sudden_move_cms || pos_delta > 220.0f) {
                habituation_  = 0.0f;
                motionless_s_ = 0.0f;
                tension_raw_  = clampf(fmaxf(tension_raw_, prox + 0.30f), 0.0f, 1.0f);
            } else if (rf.max_speed_cms < 12.0f && pos_delta < 35.0f) {
                motionless_s_ += dt;
                float hab_target = cfg_.habituation_max *
                                   (1.0f - expf(-motionless_s_ / fmaxf(cfg_.habituation_tau_s, 5.0f)));
                habituation_ = lerpf(habituation_, hab_target, clampf(dt * 0.5f, 0.0f, 1.0f));
            } else {
                habituation_ = fmaxf(0.0f, habituation_ - dt * 0.08f);
            }

            float effective = clampf((0.28f + 0.72f * prox) * (1.0f - habituation_), 0.15f, 1.0f);
            if (encounter_no_startle_) {
                effective *= 0.55f; // exhausted, sluggish reactivity
            }
            tension_raw_ = lerpf(tension_raw_, effective, clampf(dt * 2.5f, 0.0f, 1.0f));
        } else if (state_ == CreatureState::RECOVER) {
            // Uneven recovery: exponential decay with shuddering bumps
            float base_decay = expf(-state_timer_s_ / fmaxf(cfg_.recover_duration_s * 0.42f, 1.0f));
            float shudder = 0.12f * fmaxf(0.0f, recover_noise_.fbm2(sim_time_s_ * 0.9f));
            tension_raw_ = clampf(base_decay * 0.75f + shudder * base_decay, 0.0f, 1.0f);
            habituation_ = 0.0f;
        } else {
            tension_raw_ = lerpf(tension_raw_, 0.0f, clampf(dt * 1.5f, 0.0f, 1.0f));
            habituation_ = 0.0f;
        }

        tension_smooth_ = lerpf(tension_smooth_, tension_raw_, clampf(dt * 4.0f, 0.0f, 1.0f));

        // 5. Fear cascade ring buffer: HEART (0s) -> RATCHET -> GEARS -> LUNGS
        cascade_buf_.push(tension_smooth_);
        auto delaySamples = [dt](float sec) -> size_t {
            return static_cast<size_t>(clampf(sec / fmaxf(dt, 0.005f), 0.0f,
                                              static_cast<float>(CASCADE_BUF_SIZE - 1)));
        };
        float t_heart   = tension_smooth_;
        float t_ratchet = cascade_buf_.getDelayed(delaySamples(eff_cascade_ratchet_s_), t_heart);
        float t_gears   = cascade_buf_.getDelayed(delaySamples(eff_cascade_gears_s_),   t_heart);
        float t_lungs   = cascade_buf_.getDelayed(delaySamples(eff_cascade_lungs_s_),   t_heart);

        // 6. Takeover overlay scheduler (allowed in IDLE or TENSE, not mid-STARTLE)
        bool allow_takeover = (state_ == CreatureState::TENSE || state_ == CreatureState::IDLE);
        takeover_.step(dt, allow_takeover, cfg_, hal, rng_);
        float clamp_amt = takeover_.clampAmount(cfg_);

        HeartMode hmode = HeartMode::NORMAL;
        if (takeover_.phase() == TakeoverPhase::METRONOME) hmode = HeartMode::METRONOME;
        else if (takeover_.phase() == TakeoverPhase::FIGHTBACK) hmode = HeartMode::FIGHTBACK;
        bool is_metronome = (hmode == HeartMode::METRONOME);

        // 7. Lungs (frozen during STARTLE)
        const bool is_startle = (state_ == CreatureState::STARTLE);
        const bool is_recover = (state_ == CreatureState::RECOVER);
        const bool is_idle    = (state_ == CreatureState::IDLE);

        LungOutput lout = lungs_.step(dt, t_lungs, is_startle, is_recover,
                                      is_metronome, cfg_, rng_, sim_time_s_);

        // 8. Heartbeat + staged ratchet/escapement tick
        HeartOutput hout = heart_.step(dt, t_heart, lout.inhale_signal, hmode, cfg_, rng_);
        if (hout.beat_triggered) {
            hal.triggerHeartBeat(hout.pulse_intensity, is_metronome);
        }

        // 9. Five Eyes with per-eye personalities + multi-person split attention
        EyesOutput eout = eyes_.step(dt, sim_time_s_, rf, is_idle, is_startle, is_recover,
                                     t_heart, cfg_, rng_,
                                     hal.readRevealEndstopRetracted(cfg_.reveal_endstop_active_low));
        if (eout.reveal_timeout_fault) hardware_faults_ |= FAULT_REVEAL_TIMEOUT;
        else                           hardware_faults_ &= ~FAULT_REVEAL_TIMEOUT;

        // 10. Motors: Gear Sub-Trains A/B/C, Lungs, Peristaltic Blood Pump
        float duties[NUM_MOTORS]{};
        bool gear_c_stalled = false;

        if (is_startle) {
            // STARTLE: all gears stop dead, breath held, only peristaltic trickles
            for (int m = 0; m < 4; ++m) duties[m] = 0.0f;
            duties[MOTOR_PUMP] = 0.10f;
        } else if (is_metronome) {
            // TAKEOVER METRONOME: eerie dead-even mechanical regularity
            duties[MOTOR_GEAR_A] = 0.42f;
            duties[MOTOR_GEAR_B] = 0.42f;
            duties[MOTOR_GEAR_C] = 0.42f;
            duties[MOTOR_LUNGS]  = lout.crank_duty;
            duties[MOTOR_PUMP]   = 0.48f;
        } else {
            // Idle micro-behaviours: occasional gear twitch / cam-tapper burst
            stepIdleMicroTwitch(dt, is_idle);
            float twitch_boost = (twitch_active_s_ > 0.0f) ? 0.22f : 0.0f;

            // Sub-Train A (Heart/Escapement): pulses subtly on each heartbeat + cascade
            duties[MOTOR_GEAR_A] = clampf(0.16f + 0.48f * t_ratchet + 0.14f * hout.beat_envelope + twitch_boost,
                                          0.0f, cfg_.motor_max_duty);

            // Sub-Train B (Eye/REV4 occluding gear & worm): races when tense
            duties[MOTOR_GEAR_B] = clampf(0.14f + 0.56f * t_gears, 0.0f, cfg_.motor_max_duty);

            // Sub-Train C (Lower machinery & cam-tapper): artistic intermittent STALL when tense!
            if (gear_c_stall_timer_ > 0.0f) {
                gear_c_stall_timer_ -= dt;
                duties[MOTOR_GEAR_C] = 0.0f;
                gear_c_stalled = true;
            } else {
                if (t_gears > 0.45f && rng_.nextFloat() < 0.25f * dt) {
                    gear_c_stall_timer_ = rng_.range(0.7f, 2.2f);
                    gear_c_stalled = true;
                    duties[MOTOR_GEAR_C] = 0.0f;
                } else {
                    duties[MOTOR_GEAR_C] = clampf(0.18f + 0.34f * t_gears + twitch_boost * 0.7f,
                                                  0.0f, cfg_.motor_max_duty);
                }
            }

            duties[MOTOR_LUNGS] = lout.crank_duty;

            // Peristaltic pump synced to heart BPM + pulsatile systole surge
            float bpm_norm = clampf((hout.current_bpm - 50.0f) / 95.0f, 0.0f, 1.0f);
            duties[MOTOR_PUMP] = clampf(0.20f + 0.48f * bpm_norm + 0.12f * hout.beat_envelope,
                                        0.0f, cfg_.motor_max_duty);
        }

        // Apply thermal throttle & write motors
        for (uint8_t m = 0; m < NUM_MOTORS; ++m) {
            duties[m] *= thermal_scale_;
            hal.setMotorDuty(m, duties[m]);
        }

        // 11. Ribcage tightening (W15 2-stage cam: 0=rest, 90=tense, 180=takeover) & Throat strain
        float ribcage_deg     = clampf(fmaxf(t_heart * 90.0f, clamp_amt * 180.0f), 0.0f, 180.0f);
        float ribcage_tighten = ribcage_deg / 180.0f;
        float throat_strain   = (state_ == CreatureState::TENSE)
                              ? clampf(t_heart * (0.65f + 0.35f * sinf(sim_time_s_ * 4.5f)), 0.0f, 1.0f)
                              : 0.0f;

        // 12. Map logical outputs to servos (quiet-first manager)
        servos_.setTargetDeg(SERVO_DOM_PAN,       eout.eye[0].pan_deg);
        servos_.setTargetDeg(SERVO_DOM_TILT,      eout.eye[0].tilt_deg);
        servos_.setTargetDeg(SERVO_DOM_LIDS,      clampf(eout.eye[0].lid_open * 70.0f, 0.0f, 90.0f));
        servos_.setTargetDeg(SERVO_REV4_PAN,      eout.eye[1].pan_deg);
        servos_.setTargetDeg(SERVO_REV4_TILT,     eout.eye[1].tilt_deg);
        servos_.setTargetDeg(SERVO_CROSSED_PAN,   eout.eye[2].pan_deg);
        servos_.setTargetDeg(SERVO_CROSSED_TILT,  eout.eye[2].tilt_deg);
        servos_.setTargetDeg(SERVO_TRAPPED_PAN,   eout.eye[3].pan_deg);
        servos_.setTargetDeg(SERVO_HIDDEN_REVEAL, eout.eye[4].reveal * 85.0f);
        if (cfg_.hidden_eye_has_pan) {
            servos_.setTargetDeg(SERVO_HIDDEN_PAN, eout.eye[4].pan_deg);
        }
        servos_.setTargetDeg(SERVO_RIBCAGE,       ribcage_deg);
        servos_.setTargetDeg(SERVO_THROAT,        throat_strain * 40.0f);
        if (cfg_.separate_takeover_clamp) {
            servos_.setTargetDeg(SERVO_CLAMP_ALT, clamp_amt * 180.0f);
        }

        servos_.step(dt, thermal_scale_, cfg_, hal);

        // 13. Record telemetry snapshot
        last_snap_.state                     = state_;
        last_snap_.takeover_phase            = takeover_.phase();
        last_snap_.test_mode                 = test_mode_;
        last_snap_.tension_heart             = t_heart;
        last_snap_.tension_ratchet           = t_ratchet;
        last_snap_.tension_gears             = t_gears;
        last_snap_.tension_lungs             = t_lungs;
        last_snap_.habituation               = habituation_;
        last_snap_.ribcage_tighten           = ribcage_tighten;
        last_snap_.throat_strain             = throat_strain;
        for (int m = 0; m < NUM_MOTORS; ++m) last_snap_.motor_duty[m] = duties[m];
        last_snap_.heart                     = hout;
        last_snap_.lungs                     = lout;
        last_snap_.eyes                      = eout;
        last_snap_.radar                     = rf;
        last_snap_.temp_c                    = last_temp_c_;
        last_snap_.temp_source               = last_temp_source_;
        last_snap_.thermal_scale             = thermal_scale_;
        last_snap_.hardware_faults           = hardware_faults_;
        last_snap_.artistic_gear_c_stalled   = gear_c_stalled;
        last_snap_.servo_power_enabled       = servo_power_enabled_;
        last_snap_.motor_power_enabled       = motor_power_enabled_;
        last_snap_.active_startle_duration_s = active_startle_duration_s_;
        last_snap_.encounter_no_startle      = encounter_no_startle_;
        last_snap_.eff_cascade_ratchet_s     = eff_cascade_ratchet_s_;
        last_snap_.eff_cascade_gears_s       = eff_cascade_gears_s_;
        last_snap_.eff_cascade_lungs_s       = eff_cascade_lungs_s_;
        last_snap_.uptime_min                = takeover_.totalUptimeMin();
        last_snap_.takeover_count            = takeover_.takeoverCount();
    }

    // Accessors for CLI, testing, and simulator
    Config&                  config()        { return cfg_; }
    const Config&            config()  const { return cfg_; }
    RadarTracker&            radar()         { return radar_; }
    TakeoverScheduler&       takeover()      { return takeover_; }
    ServoManager&            servos()        { return servos_; }
    const TelemetrySnapshot& snapshot() const { return last_snap_; }
    TestMode                 testMode() const { return test_mode_; }
    void                     setTestMode(TestMode m) { test_mode_ = m; }

    bool saveConfig(IHal& hal) const {
        if (!isValidConfig(cfg_)) return false;
        return hal.nvsWriteBlob("hod_cfg", &cfg_, sizeof(Config));
    }

    void resetConfig() {
        cfg_ = makeDefaultConfig();
    }

private:
    void enterState(CreatureState next) {
        state_         = next;
        state_timer_s_ = 0.0f;
    }

    void stepIdleMicroTwitch(float dt, bool is_idle) {
        if (!is_idle) {
            twitch_active_s_ = 0.0f;
            return;
        }
        if (twitch_active_s_ > 0.0f) {
            twitch_active_s_ -= dt;
        } else {
            twitch_timer_s_ -= dt;
            if (twitch_timer_s_ <= 0.0f) {
                twitch_active_s_ = rng_.range(0.18f, 0.45f);
                twitch_timer_s_  = rng_.range(3.5f, 9.5f);
            }
        }
    }

    void sampleEncounterTimings() {
        // Weighted toward short: u^2 puts median at ~2.25s, rare 4-6s holds
        float u = rng_.nextFloat();
        float smin = clampf(cfg_.startle_min_s, 0.3f, 8.0f);
        float smax = fmaxf(smin, cfg_.startle_max_s);
        active_startle_duration_s_ = lerpf(smin, smax, u * u);

        // +/-30% cascade timing jitter while preserving HEART -> RATCHET -> GEARS -> LUNGS order
        float j = clampf(cfg_.cascade_jitter_frac, 0.0f, 0.5f);
        eff_cascade_ratchet_s_ = clampf(cfg_.cascade_ratchet_delay_s * rng_.range(1.0f - j, 1.0f + j), 0.0f, 3.0f);
        eff_cascade_gears_s_   = clampf(fmaxf(eff_cascade_ratchet_s_,
                                              cfg_.cascade_gears_delay_s * rng_.range(1.0f - j, 1.0f + j)), 0.0f, 3.0f);
        eff_cascade_lungs_s_   = clampf(fmaxf(eff_cascade_gears_s_,
                                              cfg_.cascade_lungs_delay_s * rng_.range(1.0f - j, 1.0f + j)), 0.0f, 3.1f);
    }

    void setPowerRails(IHal& hal, bool servo_en, bool motor_en) {
        if (servo_power_enabled_ != servo_en) {
            servo_power_enabled_ = servo_en;
            hal.setServoPowerEnabled(servo_en);
        }
        if (motor_power_enabled_ != motor_en) {
            motor_power_enabled_ = motor_en;
            hal.setMotorPowerEnabled(motor_en);
        }
    }

    void stepDeepIdle(IHal& hal, const RadarFrame& rf) {
        for (uint8_t m = 0; m < NUM_MOTORS; ++m) {
            hal.setMotorDuty(m, 0.0f);
            last_snap_.motor_duty[m] = 0.0f;
        }
        servos_.detachAll(hal);
        setPowerRails(hal, false, false);

        last_snap_.state                   = CreatureState::DEEP_IDLE;
        last_snap_.takeover_phase          = TakeoverPhase::INACTIVE;
        last_snap_.test_mode               = test_mode_;
        last_snap_.tension_heart           = 0.0f;
        last_snap_.tension_ratchet         = 0.0f;
        last_snap_.tension_gears           = 0.0f;
        last_snap_.tension_lungs           = 0.0f;
        last_snap_.ribcage_tighten         = 0.0f;
        last_snap_.throat_strain           = 0.0f;
        last_snap_.heart.current_bpm       = 0.0f;
        last_snap_.heart.beat_triggered    = false;
        last_snap_.heart.beat_envelope     = 0.0f;
        last_snap_.lungs.breaths_per_min   = 0.0f;
        last_snap_.lungs.crank_duty        = 0.0f;
        last_snap_.eyes.eye[4].reveal      = 0.0f;
        last_snap_.radar                   = rf;
        last_snap_.temp_c                  = last_temp_c_;
        last_snap_.temp_source             = last_temp_source_;
        last_snap_.thermal_scale           = thermal_scale_;
        last_snap_.hardware_faults         = hardware_faults_;
        last_snap_.artistic_gear_c_stalled = false;
        last_snap_.servo_power_enabled     = servo_power_enabled_;
        last_snap_.motor_power_enabled     = motor_power_enabled_;
        last_snap_.uptime_min              = takeover_.totalUptimeMin();
        last_snap_.takeover_count          = takeover_.takeoverCount();
    }

    void updateFaultsAndThermal(IHal& hal, uint32_t now_ms) {
        if (!hal.isPca9685Healthy()) hardware_faults_ |= FAULT_I2C_PCA9685;
        else                         hardware_faults_ &= ~FAULT_I2C_PCA9685;

        if (radar_.isTimedOut(now_ms, 3000)) hardware_faults_ |= FAULT_RADAR_TIMEOUT;
        else                                 hardware_faults_ &= ~FAULT_RADAR_TIMEOUT;

        // R3-M6: select thresholds matching sensor source (external NTC vs ESP32-S3 silicon die)
        last_temp_c_      = hal.readTemperatureC();
        last_temp_source_ = hal.temperatureSource();
        if (!isfinite(last_temp_c_)) {
            hardware_faults_ |= (FAULT_THERMAL_WARN | FAULT_THERMAL_CRIT);
            thermal_scale_ = 0.0f;
            return;
        }
        const float warn_c = (last_temp_source_ == TempSensorSource::EXTERNAL_NTC)
                           ? cfg_.thermal_warn_c : cfg_.thermal_die_warn_c;
        const float crit_c = (last_temp_source_ == TempSensorSource::EXTERNAL_NTC)
                           ? cfg_.thermal_crit_c : cfg_.thermal_die_crit_c;
        const float hyst_c = fmaxf(cfg_.thermal_hysteresis_c, 0.5f);

        bool was_crit = (hardware_faults_ & FAULT_THERMAL_CRIT) != 0;
        bool was_warn = (hardware_faults_ & FAULT_THERMAL_WARN) != 0;

        bool is_crit = was_crit ? (last_temp_c_ > (crit_c - hyst_c)) : (last_temp_c_ >= crit_c);
        bool is_warn = is_crit || (was_warn ? (last_temp_c_ > (warn_c - hyst_c)) : (last_temp_c_ >= warn_c));

        if (is_crit) {
            hardware_faults_ |= (FAULT_THERMAL_WARN | FAULT_THERMAL_CRIT);
            thermal_scale_ = 0.0f;
        } else if (is_warn) {
            hardware_faults_ |= FAULT_THERMAL_WARN;
            hardware_faults_ &= ~FAULT_THERMAL_CRIT;
            float frac = clampf((last_temp_c_ - warn_c) / fmaxf(crit_c - warn_c, 1.0f), 0.0f, 1.0f);
            thermal_scale_ = clampf(1.0f - 0.65f * frac, 0.35f, 1.0f);
        } else {
            hardware_faults_ &= ~(FAULT_THERMAL_WARN | FAULT_THERMAL_CRIT);
            thermal_scale_ = 1.0f;
        }
    }

    void safePark(IHal& hal) {
        for (uint8_t m = 0; m < NUM_MOTORS; ++m) hal.setMotorDuty(m, 0.0f);
        servos_.detachAll(hal);
        setPowerRails(hal, false, false);
        last_snap_.temp_c              = last_temp_c_;
        last_snap_.temp_source         = last_temp_source_;
        last_snap_.thermal_scale       = 0.0f;
        last_snap_.hardware_faults     = hardware_faults_;
        last_snap_.servo_power_enabled = servo_power_enabled_;
        last_snap_.motor_power_enabled = motor_power_enabled_;
    }

    // Per-subsystem bench test modes (safe, isolated verification without full assembly)
    void stepTestMode(float dt, IHal& hal) {
        for (uint8_t m = 0; m < NUM_MOTORS; ++m) hal.setMotorDuty(m, 0.0f);
        float sweep = sinf(sim_time_s_ * 1.6f); // -1..+1 smooth test sweep

        switch (test_mode_) {
            case TestMode::EYES:
                servos_.setTargetDeg(SERVO_DOM_PAN,      sweep * 32.0f);
                servos_.setTargetDeg(SERVO_DOM_TILT,     cosf(sim_time_s_ * 1.2f) * 16.0f);
                servos_.setTargetDeg(SERVO_DOM_LIDS,     (sweep > 0.7f) ? 5.0f : 70.0f);
                servos_.setTargetDeg(SERVO_REV4_PAN,     sweep * 30.0f);
                servos_.setTargetDeg(SERVO_REV4_TILT,    cosf(sim_time_s_ * 1.2f) * 14.0f);
                servos_.setTargetDeg(SERVO_CROSSED_PAN,  sweep * 28.0f);
                servos_.setTargetDeg(SERVO_CROSSED_TILT, cosf(sim_time_s_ * 1.2f) * 12.0f);
                servos_.setTargetDeg(SERVO_TRAPPED_PAN,  sweep * cfg_.trapped_limit_deg);
                servos_.setTargetDeg(SERVO_HIDDEN_REVEAL, 75.0f);
                if (cfg_.hidden_eye_has_pan) {
                    servos_.setTargetDeg(SERVO_HIDDEN_PAN, sweep * 20.0f);
                }
                break;
            case TestMode::GEARS:
                hal.setMotorDuty(MOTOR_GEAR_A, 0.45f * thermal_scale_);
                hal.setMotorDuty(MOTOR_GEAR_B, 0.45f * thermal_scale_);
                hal.setMotorDuty(MOTOR_GEAR_C, 0.45f * thermal_scale_);
                break;
            case TestMode::LUNGS:
                hal.setMotorDuty(MOTOR_LUNGS, (0.35f + 0.20f * (0.5f + 0.5f * sweep)) * thermal_scale_);
                break;
            case TestMode::PUMP:
                hal.setMotorDuty(MOTOR_PUMP, 0.50f * thermal_scale_);
                break;
            case TestMode::HEART: {
                HeartOutput hout = heart_.step(dt, 0.4f, 0.0f, HeartMode::METRONOME, cfg_, rng_);
                if (hout.beat_triggered) hal.triggerHeartBeat(0.9f, true);
                break;
            }
            case TestMode::RIBCAGE:
                servos_.setTargetDeg(SERVO_RIBCAGE, (0.5f + 0.5f * sweep) * 180.0f);
                if (cfg_.separate_takeover_clamp) {
                    servos_.setTargetDeg(SERVO_CLAMP_ALT, (0.5f + 0.5f * sweep) * 180.0f);
                }
                break;
            case TestMode::THROAT:
                servos_.setTargetDeg(SERVO_THROAT, (0.5f + 0.5f * sweep) * 40.0f);
                break;
            default:
                break;
        }
        servos_.step(dt, thermal_scale_, cfg_, hal);
        last_snap_.test_mode       = test_mode_;
        last_snap_.hardware_faults = hardware_faults_;
    }

    Config            cfg_;
    CreatureState     state_;
    TestMode          test_mode_;
    float             state_timer_s_;
    float             sim_time_s_;
    float            target_absent_s_;
    float            idle_alone_s_;
    float            active_startle_duration_s_;
    bool             encounter_no_startle_;
    float            eff_cascade_ratchet_s_;
    float            eff_cascade_gears_s_;
    float            eff_cascade_lungs_s_;
    float            tension_raw_;
    float            tension_smooth_;
    float            habituation_;
    float            motionless_s_;
    float            last_pri_x_;
    float            last_pri_y_;
    float            twitch_timer_s_;
    float            twitch_active_s_;
    float            gear_c_stall_timer_;
    float            last_temp_c_         = 25.0f;
    TempSensorSource last_temp_source_    = TempSensorSource::INTERNAL_DIE;
    float            thermal_scale_       = 1.0f;
    bool             servo_power_enabled_;
    bool             motor_power_enabled_;
    uint32_t         hardware_faults_;

    RadarTracker      radar_;
    HeartGenerator    heart_;
    LungShaper        lungs_;
    EyeEngine         eyes_;
    TakeoverScheduler takeover_;
    ServoManager      servos_;
    Rng               rng_;
    ValueNoise1D      recover_noise_;
    DelayRingBuffer<float, CASCADE_BUF_SIZE> cascade_buf_;
    TelemetrySnapshot last_snap_;
};

} // namespace hod
