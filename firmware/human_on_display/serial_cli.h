#pragma once
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "hal.h"
#include "behaviour.h"

namespace hod {

// ============================================================================
// Serial Command Interface & Runtime Config Editor (115200 baud, newline-ended)
//
// Commands (case-insensitive verbs):
//   HELP                          — list commands
//   STATUS                        — one-line live telemetry summary
//   DIAG                          — hardware faults vs artistic malfunctions
//   TEST <OFF|EYES|GEARS|LUNGS|PUMP|HEART|RIBCAGE|THROAT|RADAR>
//   TAKEOVER <NOW|ABORT>          — trigger or abort takeover overlay
//   RADAR SIM <x_mm> <y_mm> [spd] — inject virtual person (bench testing)
//   RADAR CLEAR                   — return to live LD2450 UART radar
//   SERVO <ch> <deg>              — direct calibration move (forces TEST OFF? No, moves target)
//   CONFIG DUMP                   — emit current config as JSON
//   CONFIG SET <key> <value>      — live-edit parameter without reflash
//   CONFIG SAVE                   — persist config to ESP32 NVS flash
//   CONFIG RESET                  — restore D5 factory defaults
// ============================================================================

class SerialCli {
public:
    SerialCli() : len_(0) {}

    void feedChar(char c, BehaviourEngine& eng, IHal& hal) {
        if (c == '\r') return;
        if (c == '\n') {
            line_[len_] = '\0';
            if (len_ > 0) executeLine(line_, eng, hal);
            len_ = 0;
            return;
        }
        if (len_ + 1 < sizeof(line_)) {
            line_[len_++] = c;
        }
    }

    void executeLine(const char* raw, BehaviourEngine& eng, IHal& hal) {
        char buf[160];
        strncpy(buf, raw, sizeof(buf) - 1);
        buf[sizeof(buf) - 1] = '\0';

        // Tokenize by spaces
        char* tok[6]{};
        int ntok = 0;
        char* p = buf;
        while (*p && ntok < 6) {
            while (*p == ' ' || *p == '\t') ++p;
            if (!*p) break;
            tok[ntok++] = p;
            while (*p && *p != ' ' && *p != '\t') ++p;
            if (*p) *p++ = '\0';
        }
        if (ntok == 0) return;

        if (eqi(tok[0], "HELP")) {
            hal.serialPrintln("HOD Serial CLI: HELP | STATUS | DIAG | TEST <OFF|EYES|GEARS|LUNGS|PUMP|HEART|RIBCAGE|THROAT|RADAR>");
            hal.serialPrintln("  TAKEOVER <NOW|ABORT> | RADAR SIM <x_mm> <y_mm> [spd_cms] | RADAR CLEAR");
            hal.serialPrintln("  SERVO <0..12> <deg> | CONFIG <DUMP|SET key val|SAVE|RESET>");
            return;
        }

        if (eqi(tok[0], "STATUS")) {
            const auto& s = eng.snapshot();
            char out[240];
            snprintf(out, sizeof(out),
                     "STATE=%s TAKEOVER=%s T_HRT=%.2f T_LNG=%.2f HAB=%.2f HR=%.1fbpm LUNGS=%.1fbpm TGT=%u TEMP=%.1fC(%s) PWR=(S:%d,M:%d) FAULTS=0x%02X",
                     stateName(s.state), takeoverPhaseName(s.takeover_phase),
                     s.tension_heart, s.tension_lungs, s.habituation,
                     s.heart.current_bpm, s.lungs.breaths_per_min,
                     static_cast<unsigned>(s.radar.count), s.temp_c,
                     (s.temp_source == TempSensorSource::EXTERNAL_NTC) ? "NTC" : "DIE",
                     s.servo_power_enabled ? 1 : 0, s.motor_power_enabled ? 1 : 0,
                     static_cast<unsigned>(s.hardware_faults));
            hal.serialPrintln(out);
            return;
        }

        if (eqi(tok[0], "DIAG")) {
            const auto& s = eng.snapshot();
            char out[240];
            snprintf(out, sizeof(out),
                     "HW_FAULTS=0x%02X (I2C=%d RADAR_TO=%d REVEAL_TO=%d THERM_W=%d THERM_C=%d BROWNOUT=%d) TEMP_SRC=%s ENDSTOP=%s/%s",
                     static_cast<unsigned>(s.hardware_faults),
                     (s.hardware_faults & FAULT_I2C_PCA9685) ? 1 : 0,
                     (s.hardware_faults & FAULT_RADAR_TIMEOUT) ? 1 : 0,
                     (s.hardware_faults & FAULT_REVEAL_TIMEOUT) ? 1 : 0,
                     (s.hardware_faults & FAULT_THERMAL_WARN) ? 1 : 0,
                     (s.hardware_faults & FAULT_THERMAL_CRIT) ? 1 : 0,
                     (s.hardware_faults & FAULT_BROWNOUT_BOOT) ? 1 : 0,
                     (s.temp_source == TempSensorSource::EXTERNAL_NTC) ? "NTC" : "DIE",
                     eng.config().reveal_endstop_enabled ? "ON" : "OFF",
                     eng.config().reveal_endstop_active_low ? "ACT_LO" : "ACT_HI");
            hal.serialPrintln(out);
            snprintf(out, sizeof(out),
                     "ARTISTIC_SIM: REV4_LAG=%.2fs CROSSED_BIAS=(%.1f,%.1f) REFUSE=%d%d%d%d TRAPPED_STRAIN=%d GEAR_C_STALL=%d TAKEOVER=%s UP=%umin CNT=%u",
                     eng.config().rev4_delay_s, eng.config().crossed_bias_pan_deg,
                     eng.config().crossed_bias_tilt_deg,
                     s.eyes.eye[0].refusing ? 1 : 0, s.eyes.eye[1].refusing ? 1 : 0,
                     s.eyes.eye[2].refusing ? 1 : 0, s.eyes.eye[3].refusing ? 1 : 0,
                     s.eyes.eye[3].straining ? 1 : 0,
                     s.artistic_gear_c_stalled ? 1 : 0, takeoverPhaseName(s.takeover_phase),
                     static_cast<unsigned>(s.uptime_min), static_cast<unsigned>(s.takeover_count));
            hal.serialPrintln(out);
            return;
        }

        if (eqi(tok[0], "TEST") && ntok >= 2) {
            if      (eqi(tok[1], "OFF"))     eng.setTestMode(TestMode::OFF);
            else if (eqi(tok[1], "EYES"))    eng.setTestMode(TestMode::EYES);
            else if (eqi(tok[1], "GEARS"))   eng.setTestMode(TestMode::GEARS);
            else if (eqi(tok[1], "LUNGS"))   eng.setTestMode(TestMode::LUNGS);
            else if (eqi(tok[1], "PUMP"))    eng.setTestMode(TestMode::PUMP);
            else if (eqi(tok[1], "HEART"))   eng.setTestMode(TestMode::HEART);
            else if (eqi(tok[1], "RIBCAGE")) eng.setTestMode(TestMode::RIBCAGE);
            else if (eqi(tok[1], "THROAT"))  eng.setTestMode(TestMode::THROAT);
            else if (eqi(tok[1], "RADAR"))   eng.setTestMode(TestMode::RADAR);
            else { hal.serialPrintln("ERR unknown test mode"); return; }
            hal.serialPrintln("OK TEST");
            return;
        }

        if (eqi(tok[0], "TAKEOVER") && ntok >= 2) {
            if (eqi(tok[1], "NOW")) {
                eng.takeover().triggerNow(hal);
                hal.serialPrintln("OK TAKEOVER TRIGGERED");
            } else if (eqi(tok[1], "ABORT")) {
                eng.takeover().abort();
                hal.serialPrintln("OK TAKEOVER ABORTED");
            } else {
                hal.serialPrintln("ERR usage: TAKEOVER <NOW|ABORT>");
            }
            return;
        }

        if (eqi(tok[0], "RADAR") && ntok >= 2) {
            if (eqi(tok[1], "CLEAR")) {
                eng.radar().clearSimulatedTargets();
                hal.serialPrintln("OK RADAR LIVE");
                return;
            }
            if (eqi(tok[1], "SIM") && ntok >= 4) {
                float x_mm = 0.0f, y_mm = 0.0f, spd = 0.0f;
                if (!parseFiniteFloat(tok[2], x_mm) || !parseFiniteFloat(tok[3], y_mm) ||
                    (ntok >= 5 && !parseFiniteFloat(tok[4], spd))) {
                    hal.serialPrintln("ERR invalid numeric value");
                    return;
                }
                RadarTarget tgts[MAX_RADAR_TARGETS]{};
                tgts[0].valid     = true;
                tgts[0].x_mm      = x_mm;
                tgts[0].y_mm      = y_mm;
                tgts[0].speed_cms = spd;
                eng.radar().setSimulatedTargets(tgts, 1);
                hal.serialPrintln("OK RADAR SIM");
                return;
            }
            hal.serialPrintln("ERR usage: RADAR SIM <x_mm> <y_mm> [spd] | RADAR CLEAR");
            return;
        }

        if (eqi(tok[0], "SERVO") && ntok >= 3) {
            int ch = atoi(tok[1]);
            float deg = 0.0f;
            if (!parseFiniteFloat(tok[2], deg)) {
                hal.serialPrintln("ERR invalid numeric value");
                return;
            }
            if (ch < 0 || ch >= NUM_SERVOS) {
                hal.serialPrintln("ERR servo ch out of range (0..12)");
                return;
            }
            eng.servos().setTargetDeg(static_cast<uint8_t>(ch), deg);
            hal.serialPrintln("OK SERVO");
            return;
        }

        if (eqi(tok[0], "CONFIG") && ntok >= 2) {
            if (eqi(tok[1], "DUMP")) {
                dumpConfigJson(eng.config(), hal);
                return;
            }
            if (eqi(tok[1], "SAVE")) {
                hal.serialPrintln(eng.saveConfig(hal) ? "OK CONFIG SAVED" : "ERR NVS SAVE FAILED");
                return;
            }
            if (eqi(tok[1], "RESET")) {
                eng.resetConfig();
                hal.serialPrintln("OK CONFIG RESET (run CONFIG SAVE to persist)");
                return;
            }
            if (eqi(tok[1], "SET") && ntok >= 4) {
                float val = 0.0f;
                if (!parseFiniteFloat(tok[3], val)) {
                    hal.serialPrintln("ERR invalid numeric value");
                    return;
                }
                if (applyConfigKey(eng.config(), tok[2], val)) {
                    hal.serialPrintln("OK CONFIG SET");
                } else {
                    hal.serialPrintln("ERR unknown config key");
                }
                return;
            }
        }

        hal.serialPrintln("ERR unknown command (type HELP)");
    }

private:
    static bool eqi(const char* a, const char* b) {
        while (*a && *b) {
            char ca = (*a >= 'a' && *a <= 'z') ? (*a - 32) : *a;
            char cb = (*b >= 'a' && *b <= 'z') ? (*b - 32) : *b;
            if (ca != cb) return false;
            ++a; ++b;
        }
        return *a == '\0' && *b == '\0';
    }

    static bool parseFiniteFloat(const char* s, float& out) {
        if (!s || !*s) return false;
        char* endp = nullptr;
        float v = strtof(s, &endp);
        if (endp == s || *endp != '\0' || !isfinite(v)) return false;
        out = v;
        return true;
    }

    static bool applyConfigKey(Config& c, const char* k, float v) {
        if (!isfinite(v)) return false;
        if (eqi(k, "detect_max_dist_mm"))        { c.detect_max_dist_mm = clampf(v, 500.0f, 6000.0f); if (c.close_dist_mm >= c.detect_max_dist_mm) c.close_dist_mm = fmaxf(200.0f, c.detect_max_dist_mm - 100.0f); return true; }
        if (eqi(k, "close_dist_mm"))             { c.close_dist_mm = clampf(v, 200.0f, fminf(2500.0f, c.detect_max_dist_mm - 100.0f)); return true; }
        if (eqi(k, "startle_min_s"))             { c.startle_min_s = clampf(v, 0.3f, 5.0f); if (c.startle_max_s < c.startle_min_s) c.startle_max_s = c.startle_min_s; return true; }
        if (eqi(k, "startle_max_s"))             { c.startle_max_s = clampf(v, c.startle_min_s, 10.0f); return true; }
        if (eqi(k, "startle_skip_prob"))         { c.startle_skip_prob = clampf(v, 0.0f, 0.5f); return true; }
        if (eqi(k, "recover_duration_s"))        { c.recover_duration_s = clampf(v, 2.0f, 30.0f); return true; }
        if (eqi(k, "habituation_tau_s"))         { c.habituation_tau_s = clampf(v, 5.0f, 300.0f); return true; }
        if (eqi(k, "deep_idle_timeout_s"))       { c.deep_idle_timeout_s = clampf(v, 0.0f, 7200.0f); return true; }
        if (eqi(k, "cascade_ratchet_delay_s"))   { c.cascade_ratchet_delay_s = clampf(v, 0.0f, 2.0f); return true; }
        if (eqi(k, "cascade_gears_delay_s"))     { c.cascade_gears_delay_s = clampf(v, 0.0f, 2.0f); return true; }
        if (eqi(k, "cascade_lungs_delay_s"))     { c.cascade_lungs_delay_s = clampf(v, 0.0f, 2.4f); return true; }
        if (eqi(k, "cascade_jitter_frac"))       { c.cascade_jitter_frac = clampf(v, 0.0f, 0.5f); return true; }
        if (eqi(k, "heart_bpm_idle"))            { c.heart_bpm_idle = clampf(v, 40.0f, 90.0f); return true; }
        if (eqi(k, "heart_bpm_tense"))           { c.heart_bpm_tense = clampf(v, 80.0f, 175.0f); return true; }
        if (eqi(k, "heart_bpm_metronome"))       { c.heart_bpm_metronome = clampf(v, 50.0f, 130.0f); return true; }
        if (eqi(k, "heart_hrv_amount"))          { c.heart_hrv_amount = clampf(v, 0.0f, 0.35f); return true; }
        if (eqi(k, "lung_bpm_idle"))             { c.lung_bpm_idle = clampf(v, 6.0f, 16.0f); return true; }
        if (eqi(k, "lung_bpm_tense"))            { c.lung_bpm_tense = clampf(v, 12.0f, 20.0f); return true; }
        if (eqi(k, "lung_phase_offset"))         { c.lung_phase_offset = clampf(v, 0.0f, 0.5f); return true; }
        if (eqi(k, "dom_lock_delay_min_s"))      { c.dom_lock_delay_min_s = clampf(v, 0.0f, 2.0f); if (c.dom_lock_delay_max_s < c.dom_lock_delay_min_s) c.dom_lock_delay_max_s = c.dom_lock_delay_min_s; return true; }
        if (eqi(k, "dom_lock_delay_max_s"))      { c.dom_lock_delay_max_s = clampf(v, c.dom_lock_delay_min_s, 3.0f); return true; }
        if (eqi(k, "rev4_delay_s"))              { c.rev4_delay_s = clampf(v, 0.10f, 2.80f); return true; }
        if (eqi(k, "rev4_delay_min_s"))          { c.rev4_delay_min_s = clampf(v, 0.10f, 2.80f); if (c.rev4_delay_max_s < c.rev4_delay_min_s) c.rev4_delay_max_s = c.rev4_delay_min_s; return true; }
        if (eqi(k, "rev4_delay_max_s"))          { c.rev4_delay_max_s = clampf(v, c.rev4_delay_min_s, 2.90f); return true; }
        if (eqi(k, "rev4_quantize_deg"))         { c.rev4_quantize_deg = clampf(v, 0.5f, 12.0f); return true; }
        if (eqi(k, "rev4_drift_prob"))           { c.rev4_drift_prob = clampf(v, 0.0f, 1.0f); return true; }
        if (eqi(k, "crossed_bias_pan_deg"))      { c.crossed_bias_pan_deg = clampf(v, -25.0f, 25.0f); return true; }
        if (eqi(k, "crossed_bias_tilt_deg"))     { c.crossed_bias_tilt_deg = clampf(v, -15.0f, 15.0f); return true; }
        if (eqi(k, "trapped_limit_deg"))         { c.trapped_limit_deg = clampf(v, 5.0f, 30.0f); return true; }
        if (eqi(k, "eye_refusal_prob"))          { c.eye_refusal_prob = clampf(v, 0.0f, 0.8f); return true; }
        if (eqi(k, "hidden_alone_delay_s"))      { c.hidden_alone_delay_s = clampf(v, 2.0f, 120.0f); return true; }
        if (eqi(k, "servo_detach_ms"))           { c.servo_detach_ms = static_cast<uint16_t>(clampf(v, 100.0f, 5000.0f)); return true; }
        if (eqi(k, "motor_max_duty"))            { c.motor_max_duty = clampf(v, 0.2f, 1.0f); return true; }
        if (eqi(k, "reveal_endstop_enabled"))    { c.reveal_endstop_enabled = (v >= 0.5f); return true; }
        if (eqi(k, "reveal_endstop_active_low")) { c.reveal_endstop_active_low = (v >= 0.5f); return true; }
        if (eqi(k, "thermal_warn_c"))            { c.thermal_warn_c = clampf(v, 40.0f, 80.0f); if (c.thermal_crit_c <= c.thermal_warn_c) c.thermal_crit_c = clampf(c.thermal_warn_c + 1.0f, 50.0f, 95.0f); return true; }
        if (eqi(k, "thermal_crit_c"))            { c.thermal_crit_c = clampf(v, 50.0f, 95.0f); if (c.thermal_warn_c >= c.thermal_crit_c) c.thermal_warn_c = clampf(c.thermal_crit_c - 1.0f, 40.0f, 80.0f); return true; }
        if (eqi(k, "thermal_die_warn_c"))        { c.thermal_die_warn_c = clampf(v, 55.0f, 90.0f); if (c.thermal_die_crit_c <= c.thermal_die_warn_c) c.thermal_die_crit_c = clampf(c.thermal_die_warn_c + 1.0f, 65.0f, 100.0f); return true; }
        if (eqi(k, "thermal_die_crit_c"))        { c.thermal_die_crit_c = clampf(v, 65.0f, 100.0f); if (c.thermal_die_warn_c >= c.thermal_die_crit_c) c.thermal_die_warn_c = clampf(c.thermal_die_crit_c - 1.0f, 55.0f, 90.0f); return true; }
        if (eqi(k, "thermal_hysteresis_c"))      { c.thermal_hysteresis_c = clampf(v, 1.0f, 15.0f); return true; }
        return false;
    }

    static void dumpConfigJson(const Config& c, IHal& hal) {
        char out[240];
        hal.serialPrintln("{");
        snprintf(out, sizeof(out), "  \"detect_max_dist_mm\": %.1f, \"close_dist_mm\": %.1f, \"startle_min_s\": %.2f, \"startle_max_s\": %.2f, \"startle_skip_prob\": %.2f,",
                 c.detect_max_dist_mm, c.close_dist_mm, c.startle_min_s, c.startle_max_s, c.startle_skip_prob);
        hal.serialPrintln(out);
        snprintf(out, sizeof(out), "  \"recover_duration_s\": %.2f, \"habituation_tau_s\": %.1f, \"deep_idle_timeout_s\": %.1f,",
                 c.recover_duration_s, c.habituation_tau_s, c.deep_idle_timeout_s);
        hal.serialPrintln(out);
        snprintf(out, sizeof(out), "  \"cascade_ratchet_delay_s\": %.2f, \"cascade_gears_delay_s\": %.2f, \"cascade_lungs_delay_s\": %.2f, \"cascade_jitter_frac\": %.2f,",
                 c.cascade_ratchet_delay_s, c.cascade_gears_delay_s, c.cascade_lungs_delay_s, c.cascade_jitter_frac);
        hal.serialPrintln(out);
        snprintf(out, sizeof(out), "  \"heart_bpm_idle\": %.1f, \"heart_bpm_tense\": %.1f, \"heart_bpm_metronome\": %.1f, \"heart_hrv_amount\": %.2f,",
                 c.heart_bpm_idle, c.heart_bpm_tense, c.heart_bpm_metronome, c.heart_hrv_amount);
        hal.serialPrintln(out);
        snprintf(out, sizeof(out), "  \"lung_bpm_idle\": %.1f, \"lung_bpm_tense\": %.1f, \"lung_phase_offset\": %.2f,",
                 c.lung_bpm_idle, c.lung_bpm_tense, c.lung_phase_offset);
        hal.serialPrintln(out);
        snprintf(out, sizeof(out), "  \"dom_lock_delay\": [%.2f, %.2f], \"rev4_delay_s\": %.2f, \"rev4_quantize_deg\": %.1f, \"eye_refusal_prob\": %.2f,",
                 c.dom_lock_delay_min_s, c.dom_lock_delay_max_s, c.rev4_delay_s, c.rev4_quantize_deg, c.eye_refusal_prob);
        hal.serialPrintln(out);
        snprintf(out, sizeof(out), "  \"crossed_bias_pan_deg\": %.1f, \"crossed_bias_tilt_deg\": %.1f, \"trapped_limit_deg\": %.1f, \"hidden_alone_delay_s\": %.1f,",
                 c.crossed_bias_pan_deg, c.crossed_bias_tilt_deg, c.trapped_limit_deg, c.hidden_alone_delay_s);
        hal.serialPrintln(out);
        snprintf(out, sizeof(out), "  \"servo_detach_ms\": %u, \"motor_max_duty\": %.2f, \"thermal_die_warn_c\": %.1f, \"thermal_die_crit_c\": %.1f, \"thermal_hyst_c\": %.1f",
                 static_cast<unsigned>(c.servo_detach_ms), c.motor_max_duty,
                 c.thermal_die_warn_c, c.thermal_die_crit_c, c.thermal_hysteresis_c);
        hal.serialPrintln(out);
        hal.serialPrintln("}");
    }

    char   line_[160]{};
    size_t len_;
};

} // namespace hod
