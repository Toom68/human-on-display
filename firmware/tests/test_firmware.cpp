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

static void testStateMachineAndFearCascade() {
    MockHal hal;
    BehaviourEngine eng;
    eng.begin(hal);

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

    // Check fear cascade ordering during rise: heart > ratchet > gears > lungs
    const auto& mid = eng.snapshot();
    assert(mid.tension_heart > mid.tension_lungs);

    // After startle_duration_s (1.45s) -> TENSE
    stepSeconds(eng, hal, 1.5f);
    assert(eng.snapshot().state == CreatureState::TENSE);
    assert(hal.motor_duty[MOTOR_GEAR_A] > 0.1f);
    assert(hal.motor_duty[MOTOR_LUNGS]  > 0.1f);

    // Person leaves -> RECOVER after target_lost_timeout_s (1.8s)
    RadarTarget empty[MAX_RADAR_TARGETS]{};
    eng.radar().setSimulatedTargets(empty, 0);
    stepSeconds(eng, hal, 2.2f);
    assert(eng.snapshot().state == CreatureState::RECOVER);

    // After recover_duration_s (9.0s) -> back to IDLE
    stepSeconds(eng, hal, 9.5f);
    assert(eng.snapshot().state == CreatureState::IDLE);
    printf("[PASS] testStateMachineAndFearCascade\n");
}

static void testEyePersonalitiesAndMultiPerson() {
    MockHal hal;
    BehaviourEngine eng;
    eng.begin(hal);

    // Two people: Primary close on the right (+700mm, 900mm), Secondary further on the left (-800mm, 1700mm)
    RadarTarget t[MAX_RADAR_TARGETS]{};
    t[0] = {true,  700.0f,  900.0f, 15.0f, 0.0f, 0.0f};
    t[1] = {true, -800.0f, 1700.0f,  5.0f, 0.0f, 0.0f};
    eng.radar().setSimulatedTargets(t, 2);

    stepSeconds(eng, hal, 2.5f);
    const auto& s = eng.snapshot();
    assert(s.radar.primary_idx == 0);
    assert(s.radar.secondary_idx == 1);

    // Multi-person split attention: Dominant tracks slot 0 (+), Crossed tracks slot 1 (-)
    assert(s.eyes.eye[0].tracking_slot == 0);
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
    printf("[PASS] testEyePersonalitiesAndMultiPerson\n");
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

static void testQuietServoAutoDetachAndSafety() {
    MockHal hal;
    BehaviourEngine eng;
    eng.begin(hal);

    // ServoManager auto-detaches static servos to 0 us after servo_detach_ms
    ServoManager sm;
    sm.setTargetDeg(0, 15.0f);
    for (int i = 0; i < 150; ++i) sm.step(0.01f, 1.0f, eng.config(), hal);
    assert(sm.isDetached(0));
    assert(hal.servo_pulse[0] == 0);

    // Thermal critical safe-parks all motors and servos
    hal.temp_c = 75.0f;
    stepSeconds(eng, hal, 0.2f);
    assert(eng.snapshot().hardware_faults & FAULT_THERMAL_CRIT);
    for (int m = 0; m < NUM_MOTORS; ++m) assert(hal.motor_duty[m] == 0.0f);
    for (int s = 0; s < NUM_SERVOS; ++s) assert(hal.servo_pulse[s] == 0);
    printf("[PASS] testQuietServoAutoDetachAndSafety\n");
}

static void testSerialCliAndConfigPersistence() {
    MockHal hal;
    BehaviourEngine eng;
    SerialCli cli;
    eng.begin(hal);

    cli.executeLine("CONFIG SET rev4_delay_s 0.55", eng, hal);
    assert(fabsf(eng.config().rev4_delay_s - 0.55f) < 0.001f);
    cli.executeLine("CONFIG SAVE", eng, hal);

    // Reload into fresh engine from NVS mock
    BehaviourEngine eng2;
    eng2.begin(hal);
    assert(fabsf(eng2.config().rev4_delay_s - 0.55f) < 0.001f);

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

int main() {
    testLd2450Parser();
    testStateMachineAndFearCascade();
    testEyePersonalitiesAndMultiPerson();
    testHeartHrvVsTakeoverMetronome();
    testQuietServoAutoDetachAndSafety();
    testSerialCliAndConfigPersistence();
    printf("ALL 6 FIRMWARE C++ UNIT TEST SUITES PASSED.\n");
    return 0;
}
