// ============================================================================
// HUMAN ON DISPLAY — ESP32-S3 Behaviour Firmware (W10 / W25 Refined)
//
// Board:     ESP32S3 Dev Module (Arduino-ESP32 Core 2.x, 3.x, or 4.x)
// Libraries: Adafruit PWM Servo Driver Library (by Adafruit)
// Serial:    115200 baud, Newline line ending (type HELP for commands)
// Radar:     Hi-Link HLK-LD2450 on UART2 (S3: GPIO 18 RX / GPIO 17 TX, 256000 baud)
//
// See firmware/COMPILE.md & docs/WIRING.md for wiring, upload & tuning guide.
// ============================================================================

#include "hal.h"
#include "hal_esp32.h"
#include "config.h"
#include "behaviour.h"
#include "serial_cli.h"

static hod::Esp32Hal        g_hal;
static hod::BehaviourEngine g_engine;
static hod::SerialCli       g_cli;

static constexpr uint32_t TICK_MS = 10; // 100 Hz deterministic control loop
static uint32_t g_last_tick_ms    = 0;

void setup() {
    Serial.begin(115200);
    delay(250);
    Serial.println("\n=== HUMAN ON DISPLAY — Behaviour Firmware v1.0 ===");

    bool pca_ok = g_hal.begin();
    if (!pca_ok) {
        Serial.println("WARN: PCA9685 not detected at I2C 0x40 (check wiring/5V rail)");
    } else {
        Serial.println("OK: PCA9685 initialized @ 50 Hz (quiet auto-detach enabled)");
    }

    g_engine.begin(g_hal);
    if (g_hal.wasBrownoutReset()) {
        Serial.println("WARN: Previous reset was BROWNOUT — check 5V/12V PSU bulk capacitors");
    }

    Serial.println("Ready. Type HELP for serial commands and subsystem test modes.");
    g_last_tick_ms = millis();
}

void loop() {
    // Process incoming Serial CLI commands without blocking
    while (Serial.available() > 0) {
        g_cli.feedChar(static_cast<char>(Serial.read()), g_engine, g_hal);
    }

    // Service finite-width heartbeat actuator pulse
    g_hal.serviceHeartPulse();

    // Run deterministic 100 Hz behaviour loop
    uint32_t now = millis();
    if (now - g_last_tick_ms >= TICK_MS) {
        float dt = static_cast<float>(now - g_last_tick_ms) * 0.001f;
        g_last_tick_ms = now;
        g_engine.step(dt, g_hal);
    }
}
