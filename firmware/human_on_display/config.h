#pragma once
#include <stdint.h>
#include "hal.h"

namespace hod {

// ============================================================================
// Runtime-editable configuration (persisted in ESP32 NVS, editable over Serial
// without reflashing). Defaults match the approved D5 914x610 mm landscape board.
// ============================================================================

constexpr uint32_t CONFIG_MAGIC   = 0x484F4431u; // "HOD1"
constexpr uint16_t CONFIG_VERSION = 3;           // W25: reluctant eyes, breathing cap, deep idle, thermal/endstop/ribcage

struct ServoCal {
    uint16_t min_us;
    uint16_t center_us;
    uint16_t max_us;
    float    min_deg;
    float    max_deg;
    float    max_slew_deg_s;
    bool     invert;
};

struct EyeBoardPos {
    float x_mm;  // board-relative X from left edge (0..914 mm)
    float y_mm;  // board-relative Y from top edge (0..610 mm)
};

struct Config {
    uint32_t magic;
    uint16_t version;

    // Board geometry (mm) — radar assumed mounted at bottom-center of board
    float board_width_mm;
    float board_height_mm;
    float radar_x_mm;
    float radar_y_mm;
    float viewer_eye_height_offset_mm; // average viewer height relative to radar

    EyeBoardPos eye_pos[5]; // 0=dom, 1=rev4, 2=crossed, 3=trapped, 4=hidden

    // Radar detection & target scoring
    float detect_max_dist_mm;      // ignore people beyond this distance
    float close_dist_mm;           // distance at which proximity tension = 1.0
    float target_lost_timeout_s;   // debounce before declaring room empty
    float sudden_move_cms;         // speed threshold (cm/s) for startle/spike

    // State machine timing
    float startle_min_s;           // min randomized startle freeze (default 1.0 s)
    float startle_max_s;           // max randomized startle freeze (default 6.0 s, weighted short)
    float startle_skip_prob;       // prob of exhausted non-response (no startle freeze)
    float recover_duration_s;      // uneven settling duration after departure
    float habituation_tau_s;       // slow settling time constant for motionless person
    float habituation_max;         // max tension reduction from habituation (0..1)
    float deep_idle_timeout_s;     // W22: empty-room time in IDLE before DEEP_IDLE power-down (~600s)

    // Fear cascade stage delays (seconds) + per-encounter random jitter
    float cascade_ratchet_delay_s; // HEART -> RATCHET/TRAIN A
    float cascade_gears_delay_s;   // HEART -> OUTER GEARS (TRAIN B/C)
    float cascade_lungs_delay_s;   // HEART -> LUNGS
    float cascade_jitter_frac;     // +/- fractional jitter (default 0.30 = +/-30%)

    // Heartbeat parameters
    float heart_bpm_idle;
    float heart_bpm_tense;
    float heart_bpm_metronome;
    float heart_hrv_amount;        // 0..0.35 fractional RR variability
    float heart_chaos_r;           // logistic map r (3.57..3.95)

    // Lung parameters
    float lung_bpm_idle;           // breaths per minute when calm
    float lung_bpm_tense;          // breaths per minute when maximally tense
    float lung_phase_offset;       // phase offset between lung 1 & lung 2 (0..0.5)
    float lung_sigh_prob;          // probability per breath in IDLE of deep sigh

    // Eye personality parameters (W25 reluctant / broken personalities)
    float dom_lock_delay_min_s;    // 0.4 s min stillness beat before Dominant locks on
    float dom_lock_delay_max_s;    // 1.2 s max stillness beat before Dominant locks on
    float rev4_delay_s;            // 1.5 - 2.5 s nominal lag buffer (mean)
    float rev4_delay_min_s;        // per-encounter min REV4 lag (1.5 s)
    float rev4_delay_max_s;        // per-encounter max REV4 lag (2.5 s)
    float rev4_quantize_deg;       // stepped/jerky angle quantization
    float rev4_drift_prob;         // probability of drifting off-target mid-track
    float crossed_bias_pan_deg;    // off-target shoulder stare horizontal offset
    float crossed_bias_tilt_deg;   // off-target shoulder stare vertical offset
    float trapped_limit_deg;       // narrow +/- range before edge strain
    float trapped_tremor_deg;      // edge-strain microtremor amplitude
    float eye_refusal_prob;        // per-eye prob of refusing to track for whole encounter
    float hidden_alone_delay_s;    // seconds alone in IDLE before peeking
    bool  hidden_eye_has_pan;      // false = W7 fixed-gaze 1-servo swing arm (Ch 9 unused)

    // Takeover scheduler
    float takeover_base_interval_min;   // mean interval at 0h uptime
    float takeover_min_interval_min;    // floor interval at high uptime
    float takeover_escalation_hours;    // uptime hours to reach floor
    float takeover_metronome_s;         // duration of metronome phase
    float takeover_fightback_s;         // duration of fight-back phase
    bool  separate_takeover_clamp;      // true = use SERVO_CLAMP_ALT, false = share SERVO_RIBCAGE

    // Quiet servo, endstop & motor settings
    uint16_t servo_detach_ms;           // ms within deadband before cutting PWM pulse
    float    servo_deadband_deg;        // ignore tiny changes to stop hunting buzz
    float    motor_max_duty;            // global cap (0.2..1.0) for quietness
    uint16_t reveal_timeout_ms;         // safety timeout for hidden-eye reveal
    bool     reveal_endstop_enabled;    // false = W7 switchless swing arm (no false fault)
    bool     reveal_endstop_active_low; // true = active-LOW microswitch to GND (INPUT_PULLUP)

    // Thermal protection (R3-M6: separate external NTC vs ESP32 die thresholds + hysteresis)
    float thermal_warn_c;       // external NTC heatsink/cavity warn (Brisbane-safe)
    float thermal_crit_c;       // external NTC heatsink/cavity crit
    float thermal_die_warn_c;   // ESP32-S3 internal die warn (runs 15-25 C above ambient)
    float thermal_die_crit_c;   // ESP32-S3 internal die crit
    float thermal_hysteresis_c; // degrees below threshold required to clear fault

    ServoCal servo[NUM_SERVOS];
};

inline Config makeDefaultConfig() {
    Config c{};
    c.magic   = CONFIG_MAGIC;
    c.version = CONFIG_VERSION;

    // D5 approved landscape composition (914 x 610 mm)
    c.board_width_mm  = 914.0f;
    c.board_height_mm = 610.0f;
    c.radar_x_mm      = 457.0f;
    c.radar_y_mm      = 580.0f;
    c.viewer_eye_height_offset_mm = 0.0f;

    // Exact D5 eye coordinates from concepts/sketches/d5.py
    c.eye_pos[0] = {370.0f, 140.0f}; // Dominant eye
    c.eye_pos[1] = {795.0f, 330.0f}; // REV4 cloudy eye (behind 5T gear)
    c.eye_pos[2] = {110.0f, 470.0f}; // Crossed-out eye (X-staples)
    c.eye_pos[3] = {505.0f, 250.0f}; // Trapped eye in gear cluster (matches d5.py + W5 M2_02)
    c.eye_pos[4] = {440.0f, 330.0f}; // Hidden eye in dark inlet

    // Radar
    c.detect_max_dist_mm    = 3500.0f;
    c.close_dist_mm         = 650.0f;
    c.target_lost_timeout_s = 1.8f;
    c.sudden_move_cms       = 45.0f;

    // State machine (W25: variable 1-6s freeze weighted short, exhausted non-response, deep idle)
    c.startle_min_s       = 1.0f;
    c.startle_max_s       = 6.0f;
    c.startle_skip_prob   = 0.12f;
    c.recover_duration_s  = 9.0f;
    c.habituation_tau_s   = 45.0f;
    c.habituation_max     = 0.55f;
    c.deep_idle_timeout_s = 600.0f; // 10 minutes empty -> full motor/servo power-down

    // Fear cascade (HEART -> RATCHET -> GEARS -> LUNGS) with +/-30% jitter
    c.cascade_ratchet_delay_s = 0.45f;
    c.cascade_gears_delay_s   = 0.90f;
    c.cascade_lungs_delay_s   = 1.35f;
    c.cascade_jitter_frac     = 0.30f;

    // Heart
    c.heart_bpm_idle      = 58.0f;
    c.heart_bpm_tense     = 136.0f;
    c.heart_bpm_metronome = 84.0f;
    c.heart_hrv_amount    = 0.16f;
    c.heart_chaos_r       = 3.78f;

    // Lungs (W25: capped at 16-20 bpm shallow hitched gasps, never frantic panting)
    c.lung_bpm_idle     = 10.5f;
    c.lung_bpm_tense    = 18.0f;
    c.lung_phase_offset = 0.18f;
    c.lung_sigh_prob    = 0.08f;

    // Eye personalities (W25: reluctant, staggered, broken)
    c.dom_lock_delay_min_s  = 0.40f;
    c.dom_lock_delay_max_s  = 1.20f;
    c.rev4_delay_s          = 1.85f;
    c.rev4_delay_min_s      = 1.50f;
    c.rev4_delay_max_s      = 2.50f;
    c.rev4_quantize_deg     = 4.5f;
    c.rev4_drift_prob       = 0.35f;
    c.crossed_bias_pan_deg  = 12.5f; // stares past viewer's shoulder
    c.crossed_bias_tilt_deg = -5.5f;
    c.trapped_limit_deg     = 18.0f;
    c.trapped_tremor_deg    = 1.6f;
    c.eye_refusal_prob      = 0.18f;
    c.hidden_alone_delay_s  = 12.0f;
    c.hidden_eye_has_pan    = false; // W7 1-servo fixed-gaze swing arm

    // Takeover scheduler
    c.takeover_base_interval_min = 45.0f;
    c.takeover_min_interval_min  = 14.0f;
    c.takeover_escalation_hours  = 24.0f;
    c.takeover_metronome_s       = 12.0f;
    c.takeover_fightback_s       = 5.0f;
    c.separate_takeover_clamp    = false;

    // Quiet servo, endstop & motor settings
    c.servo_detach_ms           = 650;
    c.servo_deadband_deg        = 0.35f;
    c.motor_max_duty            = 0.72f;
    c.reveal_timeout_ms         = 1500;
    c.reveal_endstop_enabled    = false; // W7 swing-arm has no switch by default
    c.reveal_endstop_active_low = true;

    // Thermal (R3-M6: Brisbane 30-35 C summer safe + 5 C hysteresis)
    c.thermal_warn_c       = 55.0f; // external NTC on buck/motor heatsink
    c.thermal_crit_c       = 70.0f;
    c.thermal_die_warn_c   = 75.0f; // ESP32-S3 silicon die (~15-25 C above ambient)
    c.thermal_die_crit_c   = 88.0f;
    c.thermal_hysteresis_c = 5.0f;

    // Default 9g servo calibration (500..2500 us safe range -> 800..2200 us conservative)
    for (uint8_t i = 0; i < NUM_SERVOS; ++i) {
        c.servo[i] = {900, 1500, 2100, -45.0f, 45.0f, 160.0f, false};
    }
    // Tailored slew rates and limits per channel
    c.servo[SERVO_DOM_PAN].max_slew_deg_s       = 260.0f;
    c.servo[SERVO_DOM_TILT].max_slew_deg_s      = 220.0f;
    c.servo[SERVO_DOM_LIDS]                     = {1050, 1500, 1950, 0.0f, 90.0f, 520.0f, false};
    c.servo[SERVO_REV4_PAN].max_slew_deg_s      = 95.0f;
    c.servo[SERVO_REV4_TILT].max_slew_deg_s     = 85.0f;
    c.servo[SERVO_CROSSED_PAN].max_slew_deg_s   = 140.0f;
    c.servo[SERVO_CROSSED_TILT].max_slew_deg_s  = 120.0f;
    c.servo[SERVO_TRAPPED_PAN]                  = {1250, 1500, 1750, -22.0f, 22.0f, 110.0f, false};
    c.servo[SERVO_HIDDEN_REVEAL]                = {1000, 1500, 2000, 0.0f, 90.0f, 180.0f, false};
    c.servo[SERVO_HIDDEN_PAN].max_slew_deg_s    = 130.0f;
    c.servo[SERVO_RIBCAGE]                      = {500, 1500, 2500, 0.0f, 180.0f, 90.0f, false};
    c.servo[SERVO_THROAT]                       = {1150, 1500, 1850, 0.0f, 45.0f, 90.0f, false};
    c.servo[SERVO_CLAMP_ALT]                    = {500, 1500, 2500, 0.0f, 180.0f, 95.0f, false};

    return c;
}

} // namespace hod
