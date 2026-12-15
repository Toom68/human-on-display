#pragma once
#include <stdint.h>
#include "hal.h"

namespace hod {

// ============================================================================
// Runtime-editable configuration (persisted in ESP32 NVS, editable over Serial
// without reflashing). Defaults match the approved D5 914x610 mm landscape board.
// ============================================================================

constexpr uint32_t CONFIG_MAGIC   = 0x484F4431u; // "HOD1"
constexpr uint16_t CONFIG_VERSION = 2;           // bumped for reconciled Trapped Eye (505,250)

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
    float startle_duration_s;      // 1.0 - 2.0 s freeze on arrival
    float recover_duration_s;      // uneven settling duration after departure
    float habituation_tau_s;       // slow settling time constant for motionless person
    float habituation_max;         // max tension reduction from habituation (0..1)

    // Fear cascade stage delays (seconds)
    float cascade_ratchet_delay_s; // HEART -> RATCHET/TRAIN A
    float cascade_gears_delay_s;   // HEART -> OUTER GEARS (TRAIN B/C)
    float cascade_lungs_delay_s;   // HEART -> LUNGS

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

    // Eye personality parameters
    float rev4_delay_s;            // 0.30 - 0.60 s lag buffer
    float rev4_quantize_deg;       // stepped/jerky angle quantization
    float crossed_bias_pan_deg;    // systematic off-target horizontal error
    float crossed_bias_tilt_deg;   // systematic off-target vertical error
    float trapped_limit_deg;       // narrow +/- range before edge strain
    float trapped_tremor_deg;      // edge-strain microtremor amplitude
    float hidden_alone_delay_s;    // seconds alone in IDLE before peeking

    // Takeover scheduler
    float takeover_base_interval_min;   // mean interval at 0h uptime
    float takeover_min_interval_min;    // floor interval at high uptime
    float takeover_escalation_hours;    // uptime hours to reach floor
    float takeover_metronome_s;         // duration of metronome phase
    float takeover_fightback_s;         // duration of fight-back phase
    bool  separate_takeover_clamp;      // true = use SERVO_CLAMP_ALT, false = share SERVO_RIBCAGE

    // Quiet servo & motor settings
    uint16_t servo_detach_ms;      // ms within deadband before cutting PWM pulse
    float    servo_deadband_deg;   // ignore tiny changes to stop hunting buzz
    float    motor_max_duty;       // global cap (0.2..1.0) for quietness
    uint16_t reveal_timeout_ms;    // safety timeout for hidden-eye reveal

    // Thermal protection
    float thermal_warn_c;
    float thermal_crit_c;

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

    // State machine
    c.startle_duration_s = 1.45f;
    c.recover_duration_s = 9.0f;
    c.habituation_tau_s  = 45.0f;
    c.habituation_max    = 0.55f;

    // Fear cascade (HEART -> RATCHET -> GEARS -> LUNGS)
    c.cascade_ratchet_delay_s = 0.45f;
    c.cascade_gears_delay_s   = 0.90f;
    c.cascade_lungs_delay_s   = 1.35f;

    // Heart
    c.heart_bpm_idle      = 58.0f;
    c.heart_bpm_tense     = 136.0f;
    c.heart_bpm_metronome = 84.0f;
    c.heart_hrv_amount    = 0.16f;
    c.heart_chaos_r       = 3.78f;

    // Lungs
    c.lung_bpm_idle     = 11.5f;
    c.lung_bpm_tense    = 34.0f;
    c.lung_phase_offset = 0.18f;
    c.lung_sigh_prob    = 0.08f;

    // Eye personalities
    c.rev4_delay_s          = 0.45f;
    c.rev4_quantize_deg     = 4.5f;
    c.crossed_bias_pan_deg  = 7.5f;
    c.crossed_bias_tilt_deg = -4.0f;
    c.trapped_limit_deg     = 18.0f;
    c.trapped_tremor_deg    = 1.6f;
    c.hidden_alone_delay_s  = 12.0f;

    // Takeover scheduler
    c.takeover_base_interval_min = 45.0f;
    c.takeover_min_interval_min  = 14.0f;
    c.takeover_escalation_hours  = 24.0f;
    c.takeover_metronome_s       = 12.0f;
    c.takeover_fightback_s       = 5.0f;
    c.separate_takeover_clamp    = false;

    // Quiet servo & motor settings
    c.servo_detach_ms    = 650;
    c.servo_deadband_deg = 0.35f;
    c.motor_max_duty     = 0.72f;
    c.reveal_timeout_ms  = 1500;

    // Thermal
    c.thermal_warn_c = 55.0f;
    c.thermal_crit_c = 70.0f;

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
    c.servo[SERVO_RIBCAGE]                      = {1100, 1500, 1900, 0.0f, 60.0f, 75.0f, false};
    c.servo[SERVO_THROAT]                       = {1150, 1500, 1850, 0.0f, 45.0f, 90.0f, false};
    c.servo[SERVO_CLAMP_ALT]                    = {1100, 1500, 1900, 0.0f, 60.0f, 95.0f, false};

    return c;
}

} // namespace hod
