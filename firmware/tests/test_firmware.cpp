#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <vector>
#include <string>

#include "hal_mock.h"
#include "../human_on_display/behaviour.h"
#include "../human_on_display/serial_cli.h"

using namespace hod;

static uint16_t encodeSignMag(int16_t v) {
    if (v >= 0) return static_cast<uint16_t>(0x8000u | static_cast<uint16_t>(v));
    return static_cast<uint16_t>(-v); // MSB == 0 -> negative
}

static void buildLd2450Frame(uint8_t out[30],
                             int16_t x1, int16_t y1, int16_t s1, bool v1,
                             int16_t x2, int16_t y2, int16_t s2, bool v2) {
    memset(out, 0, 30);
    out[0] = 0xAA; out[1] = 0xFF; out[2] = 0x03; out[3] = 0x00;
    auto writeSlot = [&](int offset, int16_t x, int16_t y, int16_t s, bool valid) {
        if (!valid) return;
        uint16_t rx = encodeSignMag(x), ry = encodeSignMag(y), rs = encodeSignMag(s), res = 360;
        out[offset + 0] = rx & 0xFF;  out[offset + 1] = rx >> 8;
        out[offset + 2] = ry & 0xFF;  out[offset + 3] = ry >> 8;
        out[offset + 4] = rs & 0xFF;  out[offset + 5] = rs >> 8;
        out[offset + 6] = res & 0xFF; out[offset + 7] = res >> 8;
    };
    writeSlot(4,  x1, y1, s1, v1);
    writeSlot(12, x2, y2, s2, v2);
    out[28] = 0x55; out[29] = 0xCC;
}

static void stepSeconds(BehaviourEngine& eng, MockHal& hal, float seconds, float dt = 0.01f) {
    int n = static_cast<int>(roundf(seconds / dt));
    for (int i = 0; i < n; ++i) {
        hal.now_ms += static_cast<uint32_t>(dt * 1000.0f);
        eng.step(dt, hal);
    }
}

static void testLd2450Parser() {
    Ld2450Parser parser;
    uint8_t garbage[4] = {0x11, 0xAA, 0x00, 0xFF};
    uint8_t frame[30];
    buildLd2450Frame(frame, -450, 1200, -30, true, 800, 2100, 15, true);

    RadarTarget tgts[MAX_RADAR_TARGETS]{};
    uint8_t count = 0;
    for (uint8_t b : garbage) assert(!parser.feedByte(b, tgts, count));

    bool got = false;
    for (int i = 0; i < 30; ++i) {
        if (parser.feedByte(frame[i], tgts, count)) got = true;
    }
    assert(got);
    assert(count == 2);
    assert(tgts[0].valid && fabsf(tgts[0].x_mm - (-450.0f)) < 0.1f && fabsf(tgts[0].y_mm - 1200.0f) < 0.1f);
    assert(fabsf(tgts[0].speed_cms - (-30.0f)) < 0.1f);
    assert(tgts[1].valid && fabsf(tgts[1].x_mm - 800.0f) < 0.1f && fabsf(tgts[1].y_mm - 2100.0f) < 0.1f);
    assert(!tgts[2].valid);

    // Corrupted tail must be rejected
    frame[29] = 0x00;
    got = false;
    for (int i = 0; i < 30; ++i) {
        if (parser.feedByte(frame[i], tgts, count)) got = true;
    }
    assert(!got && parser.framesBad() == 1);
    printf("[PASS] testLd2450Parser\n");
}

static void testStateMachineVariableFreezeAndCascade() {
    MockHal hal;
    BehaviourEngine eng;
    eng.begin(hal);
    eng.config().startle_skip_prob = 0.0f; // deterministic startle for baseline check

    // Starts in IDLE
    stepSeconds(eng, hal, 1.0f);
    assert(eng.snapshot().state == CreatureState::IDLE);
    assert(hal.watchdog_feeds >= 90);

    // Person arrives -> STARTLE (gears stop dead, lungs hold breath)
    RadarTarget t[MAX_RADAR_TARGETS]{};
    t[0] = {true, 200.0f, 1000.0f, 20.0f, 0.0f, 0.0f};
    eng.radar().setSimulatedTargets(t, 1);

    stepSeconds(eng, hal, 0.4f);
    assert(eng.snapshot().state == CreatureState::STARTLE);
    assert(hal.motor_duty[MOTOR_GEAR_A] == 0.0f);
    assert(hal.motor_duty[MOTOR_GEAR_B] == 0.0f);
    assert(hal.motor_duty[MOTOR_LUNGS]  == 0.0f);

    float dur = eng.snapshot().active_startle_duration_s;
    assert(dur >= 1.0f && dur <= 6.0f);

    // Check fear cascade ordering during rise: heart > lungs
    assert(eng.snapshot().tension_heart > eng.snapshot().tension_lungs);
    assert(eng.snapshot().eff_cascade_ratchet_s <= eng.snapshot().eff_cascade_gears_s);
    assert(eng.snapshot().eff_cascade_gears_s   <= eng.snapshot().eff_cascade_lungs_s);

    // Step past randomized startle duration -> TENSE
    stepSeconds(eng, hal, dur + 0.2f);
    assert(eng.snapshot().state == CreatureState::TENSE);
    assert(hal.motor_duty[MOTOR_GEAR_A] > 0.1f);
    assert(hal.motor_duty[MOTOR_LUNGS]  > 0.1f);
    assert(eng.snapshot().lungs.breaths_per_min <= 20.01f); // W25 breathing cap

    // Person leaves -> RECOVER after target_lost_timeout_s (1.8s)
    RadarTarget empty[MAX_RADAR_TARGETS]{};
    eng.radar().setSimulatedTargets(empty, 0);
    stepSeconds(eng, hal, 2.2f);
    assert(eng.snapshot().state == CreatureState::RECOVER);

    // After recover_duration_s (9.0s) -> back to IDLE
    stepSeconds(eng, hal, 9.5f);
    assert(eng.snapshot().state == CreatureState::IDLE);

    // Verify variable freeze distribution + exhausted non-response + cascade jitter across encounters
    eng.config().startle_skip_prob = 0.25f;
    eng.config().recover_duration_s = 1.0f;
    eng.config().target_lost_timeout_s = 0.2f;
    int skipped = 0;
    float min_dur = 99.0f, max_dur = 0.0f, sum_dur = 0.0f;
    float min_casc = 99.0f, max_casc = 0.0f;
    int startles = 0;
    for (int k = 0; k < 30; ++k) {
        eng.radar().setSimulatedTargets(t, 1);
        stepSeconds(eng, hal, 0.05f);
        const auto& snap = eng.snapshot();
        if (snap.encounter_no_startle) {
            assert(snap.state == CreatureState::TENSE);
            ++skipped;
        } else {
            assert(snap.state == CreatureState::STARTLE);
            ++startles;
            if (snap.active_startle_duration_s < min_dur) min_dur = snap.active_startle_duration_s;
            if (snap.active_startle_duration_s > max_dur) max_dur = snap.active_startle_duration_s;
            sum_dur += snap.active_startle_duration_s;
        }
        if (snap.eff_cascade_lungs_s < min_casc) min_casc = snap.eff_cascade_lungs_s;
        if (snap.eff_cascade_lungs_s > max_casc) max_casc = snap.eff_cascade_lungs_s;

        eng.radar().setSimulatedTargets(empty, 0);
        stepSeconds(eng, hal, 1.5f);
        assert(eng.snapshot().state == CreatureState::IDLE);
    }
    assert(skipped >= 2 && startles >= 10);
    assert((max_dur - min_dur) > 1.2f);          // genuinely variable 1-6s freeze
    assert((sum_dur / startles) < 3.6f);         // weighted toward short
    assert((max_casc - min_casc) > 0.25f);       // +/-30% cascade jitter active
    printf("[PASS] testStateMachineVariableFreezeAndCascade\n");
}

static void testReluctantEyesAndMultiPerson() {
    MockHal hal;
    BehaviourEngine eng;
    eng.begin(hal);
    eng.config().eye_refusal_prob  = 0.0f; // deterministic lock-on check first
    eng.config().startle_skip_prob = 0.0f;

    // Two people: Primary close on the right (+700mm, 900mm), Secondary further on the left (-800mm, 1700mm)
    RadarTarget t[MAX_RADAR_TARGETS]{};
    t[0] = {true,  700.0f,  900.0f, 15.0f, 0.0f, 0.0f};
    t[1] = {true, -800.0f, 1700.0f,  5.0f, 0.0f, 0.0f};
    eng.radar().setSimulatedTargets(t, 2);

    // At 0.25s (before 0.4-1.2s dominant stillness beat), dominant MUST be waiting, not snapping!
    stepSeconds(eng, hal, 0.25f);
    assert(eng.snapshot().eyes.eye[0].waiting_lock);
    assert(eng.snapshot().eyes.eye[0].tracking_slot == -1);

    // After 2.8s, dominant, crossed, and trapped have locked on
    stepSeconds(eng, hal, 2.55f);
    const auto& s = eng.snapshot();
    assert(s.radar.primary_idx == 0);
    assert(s.radar.secondary_idx == 1);
    assert(!s.eyes.eye[0].waiting_lock && s.eyes.eye[0].tracking_slot == 0);
    assert(s.eyes.eye[2].tracking_slot == 1);
    assert(s.eyes.eye[0].pan_deg > 10.0f);
    assert(s.eyes.eye[2].pan_deg < 0.0f);

    // Trapped eye hits clamp & strains when target is far to the right
    assert(s.eyes.eye[3].straining);
    assert(fabsf(s.eyes.eye[3].pan_deg) <= eng.config().trapped_limit_deg + 3.1f);

    // Hidden eye stays retracted while people are present
    assert(s.eyes.eye[4].reveal < 0.05f);

    // Clear room and wait > recover (9s) + hidden_alone_delay_s (12s) -> Hidden eye peeks!
    RadarTarget empty[MAX_RADAR_TARGETS]{};
    eng.radar().setSimulatedTargets(empty, 0);
    stepSeconds(eng, hal, 26.0f);
    assert(eng.snapshot().state == CreatureState::IDLE);
    assert(eng.snapshot().eyes.eye[4].reveal > 0.3f);

    // Person returns -> Hidden eye snap-retracts
    eng.radar().setSimulatedTargets(t, 1);
    stepSeconds(eng, hal, 1.0f);
    assert(eng.snapshot().eyes.eye[4].reveal < 0.05f);

    // Test per-eye refusal across encounters
    eng.config().eye_refusal_prob = 0.40f;
    eng.config().recover_duration_s = 0.5f;
    eng.config().target_lost_timeout_s = 0.2f;
    int refusal_hits = 0;
    for (int k = 0; k < 20; ++k) {
        eng.radar().setSimulatedTargets(empty, 0);
        stepSeconds(eng, hal, 1.0f);
        eng.radar().setSimulatedTargets(t, 1);
        stepSeconds(eng, hal, 2.2f);
        for (int e = 0; e < 4; ++e) {
            if (eng.snapshot().eyes.eye[e].refusing) {
                assert(eng.snapshot().eyes.eye[e].tracking_slot == -1);
                ++refusal_hits;
            }
        }
    }
    assert(refusal_hits >= 5);
    printf("[PASS] testReluctantEyesAndMultiPerson\n");
}

static void testBreathingCapAndDeepIdleSleep() {
    MockHal hal;
    BehaviourEngine eng;
    eng.begin(hal);

    // Even if user sets lung_bpm_tense = 40.0, hard safety cap enforces <= 20 bpm
    eng.config().lung_bpm_tense      = 40.0f;
    eng.config().startle_skip_prob   = 1.0f; // jump straight to TENSE
    eng.config().deep_idle_timeout_s = 5.0f; // short timeout for test

    RadarTarget t[MAX_RADAR_TARGETS]{};
    t[0] = {true, 0.0f, 550.0f, 5.0f, 0.0f, 0.0f};
    eng.radar().setSimulatedTargets(t, 1);
    stepSeconds(eng, hal, 4.0f);
    assert(eng.snapshot().state == CreatureState::TENSE);
    assert(eng.snapshot().lungs.breaths_per_min <= 20.01f);
    assert(eng.snapshot().lungs.breaths_per_min >= 15.0f);

    // Leave room -> RECOVER -> IDLE -> DEEP_IDLE (after 5s in IDLE)
    RadarTarget empty[MAX_RADAR_TARGETS]{};
    eng.radar().setSimulatedTargets(empty, 0);
    eng.config().target_lost_timeout_s = 0.5f;
    eng.config().recover_duration_s    = 1.0f;
    stepSeconds(eng, hal, 7.5f);

    assert(eng.snapshot().state == CreatureState::DEEP_IDLE);
    assert(!hal.servo_power_enabled);
    assert(!hal.motor_power_enabled);
    assert(!eng.snapshot().servo_power_enabled);
    assert(!eng.snapshot().motor_power_enabled);
    for (int m = 0; m < NUM_MOTORS; ++m) assert(hal.motor_duty[m] == 0.0f);
    for (int s = 0; s < NUM_SERVOS; ++s) assert(hal.servo_pulse[s] == 0);

    // Radar event wakes from DEEP_IDLE and re-energises rails
    eng.radar().setSimulatedTargets(t, 1);
    stepSeconds(eng, hal, 0.2f);
    assert(eng.snapshot().state != CreatureState::DEEP_IDLE);
    assert(hal.servo_power_enabled);
    assert(hal.motor_power_enabled);
    printf("[PASS] testBreathingCapAndDeepIdleSleep\n");
}

static void testHeartHrvVsTakeoverMetronome() {
    MockHal hal;
    BehaviourEngine eng;
    eng.begin(hal);

    // Collect RR intervals in normal IDLE mode -> must be irregular (non-zero spread)
    std::vector<float> normal_rr;
    for (int i = 0; i < 1200; ++i) {
        hal.now_ms += 10;
        eng.step(0.01f, hal);
        if (eng.snapshot().heart.beat_triggered) {
            normal_rr.push_back(eng.snapshot().heart.last_rr_s);
        }
    }
    assert(normal_rr.size() >= 8);
    float min_rr = 99.0f, max_rr = 0.0f;
    for (float r : normal_rr) { if (r < min_rr) min_rr = r; if (r > max_rr) max_rr = r; }
    assert((max_rr - min_rr) > 0.04f); // genuine irregular physiologic variability

    // Trigger TAKEOVER -> CLAMPING (2s) -> METRONOME (12s) -> FIGHTBACK (5s)
    eng.takeover().triggerNow(hal);
    stepSeconds(eng, hal, 2.2f);
    assert(eng.snapshot().takeover_phase == TakeoverPhase::METRONOME);
    // R3-B7: ribcage cam reaches full 180 deg (ribcage_tighten == 1.0) during takeover
    assert(eng.snapshot().ribcage_tighten > 0.98f);

    std::vector<float> metro_rr;
    for (int i = 0; i < 600; ++i) {
        hal.now_ms += 10;
        eng.step(0.01f, hal);
        if (eng.snapshot().heart.beat_triggered) {
            metro_rr.push_back(eng.snapshot().heart.last_rr_s);
        }
    }
    assert(metro_rr.size() >= 6);
    float expected_rr = 60.0f / eng.config().heart_bpm_metronome;
    for (float r : metro_rr) {
        assert(fabsf(r - expected_rr) < 0.0005f); // dead-flat metronome!
    }

    // Uptime escalation: higher uptime -> shorter mean interval
    float i0 = eng.takeover().currentMeanIntervalMin(eng.config());
    eng.takeover().setUptimeMinutesForTest(24 * 60);
    float i24 = eng.takeover().currentMeanIntervalMin(eng.config());
    assert(i24 < i0 && fabsf(i24 - eng.config().takeover_min_interval_min) < 0.1f);
    assert(hal.nvs_u32["takeover_cnt"] >= 1);
    printf("[PASS] testHeartHrvVsTakeoverMetronome\n");
}

static void testQuietServoThermalHysteresisAndEndstop() {
    MockHal hal;
    BehaviourEngine eng;
    eng.begin(hal);

    // ServoManager staggers initial energisation (<= 4 servos in first 10ms) & auto-detaches
    ServoManager sm;
    for (uint8_t i = 0; i < NUM_SERVOS; ++i) sm.setTargetDeg(i, 15.0f);
    sm.step(0.01f, 1.0f, eng.config(), hal);
    int started_first_tick = 0;
    for (uint8_t i = 0; i < NUM_SERVOS; ++i) if (!sm.isDetached(i)) ++started_first_tick;
    assert(started_first_tick <= ServoManager::MAX_STARTS_PER_WINDOW);

    for (int i = 0; i < 180; ++i) sm.step(0.01f, 1.0f, eng.config(), hal);
    assert(sm.isDetached(0));
    assert(hal.servo_pulse[0] == 0);

    // R3-M6: Internal silicon die temp uses 75C warn / 88C crit + 5C hysteresis
    hal.temp_source = TempSensorSource::INTERNAL_DIE;
    hal.temp_c = 70.0f; // normal die temp in Brisbane — must NOT trip crit!
    stepSeconds(eng, hal, 0.1f);
    assert((eng.snapshot().hardware_faults & FAULT_THERMAL_CRIT) == 0);
    assert((eng.snapshot().hardware_faults & FAULT_THERMAL_WARN) == 0);

    hal.temp_c = 89.0f; // >= 88C die crit -> safePark + kill rails
    stepSeconds(eng, hal, 0.1f);
    assert(eng.snapshot().hardware_faults & FAULT_THERMAL_CRIT);
    assert(!hal.servo_power_enabled && !hal.motor_power_enabled);
    for (int m = 0; m < NUM_MOTORS; ++m) assert(hal.motor_duty[m] == 0.0f);

    // Hysteresis: 85C (> 88 - 5 = 83C) must stay latched in crit!
    hal.temp_c = 85.0f;
    stepSeconds(eng, hal, 0.1f);
    assert(eng.snapshot().hardware_faults & FAULT_THERMAL_CRIT);

    // Cool below 83C -> crit clears (still in warn until <= 70C)
    hal.temp_c = 80.0f;
    stepSeconds(eng, hal, 0.1f);
    assert((eng.snapshot().hardware_faults & FAULT_THERMAL_CRIT) == 0);
    assert(eng.snapshot().hardware_faults & FAULT_THERMAL_WARN);
    assert(hal.servo_power_enabled && hal.motor_power_enabled);

    // Cool below 70C -> warn clears
    hal.temp_c = 68.0f;
    stepSeconds(eng, hal, 0.1f);
    assert((eng.snapshot().hardware_faults & FAULT_THERMAL_WARN) == 0);

    // External NTC thermistor uses 55C warn / 70C crit
    hal.temp_source = TempSensorSource::EXTERNAL_NTC;
    hal.temp_c = 72.0f;
    stepSeconds(eng, hal, 0.1f);
    assert(eng.snapshot().hardware_faults & FAULT_THERMAL_CRIT);
    hal.temp_c = 45.0f;
    stepSeconds(eng, hal, 0.1f);
    assert((eng.snapshot().hardware_faults & (FAULT_THERMAL_WARN | FAULT_THERMAL_CRIT)) == 0);

    // Configurable endstop polarity check
    hal.use_raw_endstop_pin = true;
    hal.reveal_endstop_pin_low = true;
    assert(hal.readRevealEndstopRetracted(true) == true);
    assert(hal.readRevealEndstopRetracted(false) == false);
    printf("[PASS] testQuietServoThermalHysteresisAndEndstop\n");
}

static void testSerialCliAndConfigPersistence() {
    MockHal hal;
    BehaviourEngine eng;
    SerialCli cli;
    eng.begin(hal);

    cli.executeLine("CONFIG SET rev4_delay_s 2.10", eng, hal);
    cli.executeLine("CONFIG SET deep_idle_timeout_s 420", eng, hal);
    cli.executeLine("CONFIG SET eye_refusal_prob 0.25", eng, hal);
    cli.executeLine("CONFIG SET reveal_endstop_active_low 0", eng, hal);
    assert(fabsf(eng.config().rev4_delay_s - 2.10f) < 0.001f);
    assert(fabsf(eng.config().deep_idle_timeout_s - 420.0f) < 0.1f);
    assert(fabsf(eng.config().eye_refusal_prob - 0.25f) < 0.001f);
    assert(eng.config().reveal_endstop_active_low == false);
    cli.executeLine("CONFIG SAVE", eng, hal);

    // Reload into fresh engine from NVS mock
    BehaviourEngine eng2;
    eng2.begin(hal);
    assert(fabsf(eng2.config().rev4_delay_s - 2.10f) < 0.001f);
    assert(fabsf(eng2.config().deep_idle_timeout_s - 420.0f) < 0.1f);
    assert(eng2.config().reveal_endstop_active_low == false);

    cli.executeLine("TEST EYES", eng, hal);
    assert(eng.testMode() == TestMode::EYES);
    stepSeconds(eng, hal, 0.3f);
    cli.executeLine("TEST OFF", eng, hal);
    assert(eng.testMode() == TestMode::OFF);

    hal.serial_lines.clear();
    cli.executeLine("DIAG", eng, hal);
    assert(hal.serial_lines.size() == 2);
    assert(hal.serial_lines[0].find("HW_FAULTS=") != std::string::npos);
    assert(hal.serial_lines[1].find("ARTISTIC_SIM:") != std::string::npos);
    printf("[PASS] testSerialCliAndConfigPersistence\n");
}

static void testRadarTimeoutClearsStaleTarget() {
    MockHal hal;
    BehaviourEngine eng;
    eng.begin(hal);
    eng.config().startle_skip_prob = 0.0f;

    // Feed a real LD2450 UART frame with a target (no sim override)
    uint8_t frame[30];
    buildLd2450Frame(frame, 150, 900, 25, true, 0, 0, 0, false);
    hal.pushRadarBytes(frame, 30);

    stepSeconds(eng, hal, 0.2f);
    assert(eng.snapshot().state == CreatureState::STARTLE);
    assert(eng.snapshot().radar.primary_idx == 0);
    assert((eng.snapshot().hardware_faults & FAULT_RADAR_TIMEOUT) == 0);

    // Within 3.0s bounded hold, stale target is still held and no timeout fault yet
    stepSeconds(eng, hal, 2.0f);
    assert(eng.snapshot().radar.primary_idx == 0);
    assert((eng.snapshot().hardware_faults & FAULT_RADAR_TIMEOUT) == 0);

    // Past 3.0s with no UART frames -> timeout fault raised AND target frame cleared
    stepSeconds(eng, hal, 1.2f);
    assert((eng.snapshot().hardware_faults & FAULT_RADAR_TIMEOUT) != 0);
    assert(eng.snapshot().radar.primary_idx == -1);
    assert(eng.snapshot().radar.count == 0);

    // Normal target_lost_timeout_s (1.8s) -> RECOVER -> IDLE (9.0s)
    stepSeconds(eng, hal, 2.0f);
    assert(eng.snapshot().state == CreatureState::RECOVER);
    stepSeconds(eng, hal, 9.5f);
    assert(eng.snapshot().state == CreatureState::IDLE);

    // Fresh UART frame clears timeout fault and re-acquires target
    hal.pushRadarBytes(frame, 30);
    stepSeconds(eng, hal, 0.1f);
    assert((eng.snapshot().hardware_faults & FAULT_RADAR_TIMEOUT) == 0);
    assert(eng.snapshot().radar.primary_idx == 0);
    assert(eng.snapshot().state == CreatureState::STARTLE);
    printf("[PASS] testRadarTimeoutClearsStaleTarget\n");
}

static void testCliNonFiniteRejectionAndNvsValidation() {
    MockHal hal;
    BehaviourEngine eng;
    SerialCli cli;
    eng.begin(hal);

    const float orig_crit = eng.config().thermal_crit_c;
    const float orig_warn = eng.config().thermal_warn_c;
    const float orig_die_crit = eng.config().thermal_die_crit_c;
    const float orig_rev4 = eng.config().rev4_delay_s;

    const char* bad_cmds[] = {
        "CONFIG SET thermal_crit_c nan",
        "CONFIG SET thermal_warn_c -nan",
        "CONFIG SET thermal_die_crit_c inf",
        "CONFIG SET thermal_die_warn_c -inf",
        "CONFIG SET rev4_delay_s abc",
        "RADAR SIM nan 1000 10",
        "SERVO 0 inf"
    };
    for (const char* cmd : bad_cmds) {
        hal.serial_lines.clear();
        cli.executeLine(cmd, eng, hal);
        assert(!hal.serial_lines.empty());
        assert(hal.serial_lines.back().find("ERR invalid numeric value") != std::string::npos);
    }
    assert(eng.config().thermal_crit_c == orig_crit);
    assert(eng.config().thermal_warn_c == orig_warn);
    assert(eng.config().thermal_die_crit_c == orig_die_crit);
    assert(eng.config().rev4_delay_s == orig_rev4);

    // Inject corrupted NVS blob with NaN thermal_crit_c -> begin() must reject it
    Config bad = makeDefaultConfig();
    bad.thermal_crit_c = NAN;
    assert(!isValidConfig(bad));
    hal.nvsWriteBlob("hod_cfg", &bad, sizeof(Config));

    BehaviourEngine eng2;
    eng2.begin(hal);
    assert(isfinite(eng2.config().thermal_crit_c));
    assert(eng2.config().thermal_crit_c == orig_crit);

    // Thermal protection still trips normally after rejecting corrupted NVS blob
    hal.temp_source = TempSensorSource::EXTERNAL_NTC;
    hal.temp_c = 72.0f;
    stepSeconds(eng2, hal, 0.1f);
    assert((eng2.snapshot().hardware_faults & FAULT_THERMAL_CRIT) != 0);
    assert(!hal.servo_power_enabled && !hal.motor_power_enabled);

    // Non-finite sensor reading must fail-safe into FAULT_THERMAL_CRIT
    hal.temp_c = 25.0f;
    stepSeconds(eng2, hal, 0.1f);
    assert((eng2.snapshot().hardware_faults & FAULT_THERMAL_CRIT) == 0);
    hal.temp_c = NAN;
    stepSeconds(eng2, hal, 0.1f);
    assert((eng2.snapshot().hardware_faults & FAULT_THERMAL_CRIT) != 0);
    assert(!hal.servo_power_enabled && !hal.motor_power_enabled);

    // saveConfig() refuses to persist invalid in-memory config
    eng2.config().thermal_crit_c = NAN;
    assert(!eng2.saveConfig(hal));
    printf("[PASS] testCliNonFiniteRejectionAndNvsValidation\n");
}

static void testHeartPulseWrapSafety() {
    // Case A: deadline wraps past 32-bit UINT32_MAX
    HeartPulseTimer pt;
    pt.start(0xFFFFFFE0u, 50u); // expires at 0x00000012u
    assert(pt.active);
    assert(!pt.service(0xFFFFFFFFu) && pt.active);
    assert(!pt.service(0x00000000u) && pt.active);
    assert(!pt.service(0x00000011u) && pt.active);
    assert(pt.service(0x00000012u)  && !pt.active);
    assert(!pt.service(0x00000013u) && !pt.active);

    // Case B: wrapped deadline lands on exact 0x00000000u (former sentinel bug)
    pt.start(0xFFFFFFD3u, 45u); // 0xFFFFFFD3u + 45u == 0x00000000u
    assert(pt.active);
    assert(!pt.service(0xFFFFFFFFu) && pt.active);
    assert(pt.service(0x00000000u)  && !pt.active);
    printf("[PASS] testHeartPulseWrapSafety\n");
}

static void testTakeoverUptimeDuringDeepIdle() {
    MockHal hal;
    BehaviourEngine eng;
    eng.begin(hal);
    eng.config().deep_idle_timeout_s = 2.0f;

    // Enter DEEP_IDLE
    stepSeconds(eng, hal, 3.0f, 0.05f);
    assert(eng.snapshot().state == CreatureState::DEEP_IDLE);
    const float i0 = eng.takeover().currentMeanIntervalMin(eng.config());

    // Remain in DEEP_IDLE for > 5 minutes -> uptime advances and persists to NVS
    stepSeconds(eng, hal, 305.0f, 0.05f);
    assert(eng.snapshot().state == CreatureState::DEEP_IDLE);
    assert(eng.snapshot().uptime_min >= 5);
    assert(hal.nvs_u32["uptime_min"] >= 5);
    assert(eng.takeover().currentMeanIntervalMin(eng.config()) < i0);
    printf("[PASS] testTakeoverUptimeDuringDeepIdle\n");
}

int main() {
    testLd2450Parser();
    testStateMachineVariableFreezeAndCascade();
    testReluctantEyesAndMultiPerson();
    testBreathingCapAndDeepIdleSleep();
    testHeartHrvVsTakeoverMetronome();
    testQuietServoThermalHysteresisAndEndstop();
    testSerialCliAndConfigPersistence();
    testRadarTimeoutClearsStaleTarget();
    testCliNonFiniteRejectionAndNvsValidation();
    testHeartPulseWrapSafety();
    testTakeoverUptimeDuringDeepIdle();
    printf("ALL 11 FIRMWARE C++ UNIT TEST SUITES PASSED.\n");
    return 0;
}
