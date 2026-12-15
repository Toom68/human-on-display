#pragma once
#ifdef ARDUINO_ARCH_ESP32

#include <Arduino.h>
#include <Wire.h>
#include <Preferences.h>
#include <Adafruit_PWMServoDriver.h>
#include <esp_task_wdt.h>
#include <esp_system.h>
#include <math.h>
#include "hal.h"

namespace hod {

// ============================================================================
// ESP32 Arduino Hardware Pinout (reconciled with docs/WIRING.md)
// ============================================================================
struct Esp32Pins {
#if defined(CONFIG_IDF_TARGET_ESP32S3)
    // Verified safe ESP32-S3-DevKitC-1 GPIOs (avoids strapping 0/3/45/46,
    // native USB 19/20, SPI flash/PSRAM 26-37, UART0 43/44, RGB LED 48)
    static constexpr int I2C_SDA = 8;
    static constexpr int I2C_SCL = 9;
    static constexpr int PCA_OE_PIN = 21;       // active-LOW, 10k pull-up
    static constexpr int SERVO_PWR_EN_PIN = 47; // W22 high-side P-MOSFET kill

    // UART2 to Hi-Link HLK-LD2450 mmWave radar (256000 baud)
    static constexpr int RADAR_TX = 17; // connect to LD2450 RX
    static constexpr int RADAR_RX = 18; // connect to LD2450 TX

    // 20 kHz ultrasonic PWM + unidirectional DIR (AIN1; AIN2 tied to GND)
    static constexpr int MOTOR_PWM[NUM_MOTORS] = {10, 11, 12, 13, 14};
    static constexpr int MOTOR_DIR[NUM_MOTORS] = {38, 39, 40, 41, 42};
    static constexpr int MOTOR_STBY_PIN = 15;   // shared TB6612 STBY, 10k pull-down

    // Heartbeat / ratchet tick pulse output
    static constexpr int HEART_PULSE_PIN = 16;

    // Hidden-eye reveal retracted endstop (active-low microswitch, INPUT_PULLUP)
    static constexpr int REVEAL_ENDSTOP_PIN = 7;

    // ADC1 safety monitors & user I/O (docs/WIRING.md)
    static constexpr int ADC_12V_PIN     = 4;   // 47k/10k divider
    static constexpr int ADC_SERVO_V_PIN = 5;   // 10k/10k divider
    static constexpr int ADC_LEAK_PIN    = 6;   // drip-tray strips, 100k pull-up
    static constexpr int TEST_BTN_PIN    = 2;   // active-LOW test button
    static constexpr int STATUS_LED_PIN  = 1;   // 330R status LED
#else
    // Classic ESP32 Dev Module fallback
    static constexpr int I2C_SDA = 21;
    static constexpr int I2C_SCL = 22;
    static constexpr int PCA_OE_PIN = -1;
    static constexpr int SERVO_PWR_EN_PIN = -1;

    // UART2 to Hi-Link HLK-LD2450 mmWave radar (256000 baud)
    static constexpr int RADAR_RX = 16; // connect to LD2450 TX
    static constexpr int RADAR_TX = 17; // connect to LD2450 RX

    // 20 kHz ultrasonic PWM outputs for TB6612FNG / DRV8871 motor drivers
    static constexpr int MOTOR_PWM[NUM_MOTORS] = {25, 26, 27, 14, 12};
    static constexpr int MOTOR_DIR[NUM_MOTORS] = {32, 33, 13, 15,  4};
    static constexpr int MOTOR_STBY_PIN = -1;

    // Heartbeat / ratchet tick pulse output (drives escapement solenoid/servo/stepper)
    static constexpr int HEART_PULSE_PIN = 18;

    // Hidden-eye reveal retracted endstop (active-low microswitch with internal pullup)
    static constexpr int REVEAL_ENDSTOP_PIN = 19;
#endif

    // Optional external 10k NTC thermistor ADC1 pin (3.3V -> 10k -> pin -> 10k NTC B=3950 -> GND)
    // -1 = fall back to ESP32 internal silicon die temp (higher thresholds applied automatically)
    static constexpr int TEMP_ADC_PIN = -1;
    static constexpr float NTC_SERIES_OHM = 10000.0f;
    static constexpr float NTC_R25_OHM    = 10000.0f;
    static constexpr float NTC_BETA_K     = 3950.0f;

    // W22 high-side P-MOSFET servo rail control polarity (docs/WIRING.md §5.2:
    // GPIO 47 drives NPN inverter -> P-MOSFET gate, so HIGH = rail ON)
    static constexpr bool SERVO_PWR_ACTIVE_HIGH = true;
};

class Esp32Hal : public IHal {
public:
    Esp32Hal()
        : pca_(0x40),
          pca_ok_(false),
          servo_pwr_enabled_(false),
          motor_pwr_enabled_(false),
          heart_pulse_() {}

    bool begin() {
        // Watchdog: 4-second timeout, panic/reboot if main loop wedges
#if defined(ESP_ARDUINO_VERSION_MAJOR) && (ESP_ARDUINO_VERSION_MAJOR >= 3)
        esp_task_wdt_config_t wdt_cfg = {4000, 0, true};
        esp_task_wdt_init(&wdt_cfg);
#else
        esp_task_wdt_init(4, true);
#endif
        esp_task_wdt_add(nullptr);

        // NVS non-volatile storage
        prefs_.begin("hod", false);

        // Keep PCA9685 disabled and servo power rail off until initialized
        if (Esp32Pins::PCA_OE_PIN >= 0) {
            pinMode(Esp32Pins::PCA_OE_PIN, OUTPUT);
            digitalWrite(Esp32Pins::PCA_OE_PIN, HIGH); // disabled
        }
        if (Esp32Pins::SERVO_PWR_EN_PIN >= 0) {
            pinMode(Esp32Pins::SERVO_PWR_EN_PIN, OUTPUT);
            digitalWrite(Esp32Pins::SERVO_PWR_EN_PIN,
                         Esp32Pins::SERVO_PWR_ACTIVE_HIGH ? LOW : HIGH); // off until servos ready
        }
        if (Esp32Pins::MOTOR_STBY_PIN >= 0) {
            pinMode(Esp32Pins::MOTOR_STBY_PIN, OUTPUT);
            digitalWrite(Esp32Pins::MOTOR_STBY_PIN, LOW); // motors off during boot
        }

        // I2C + PCA9685 @ 50 Hz
        Wire.begin(Esp32Pins::I2C_SDA, Esp32Pins::I2C_SCL);
        Wire.setClock(400000);
        Wire.beginTransmission(0x40);
        pca_ok_ = (Wire.endTransmission() == 0);
        if (pca_ok_) {
            pca_.begin();
            pca_.setOscillatorFrequency(27000000);
            pca_.setPWMFreq(50);
            // Quiet start: detach all servo outputs
            for (uint8_t ch = 0; ch < 16; ++ch) {
                pca_.setPWM(ch, 0, 0);
            }
            setServoPowerEnabled(true);
        }

        // Motors: 20 kHz ultrasonic PWM (silent — above human hearing!)
        for (uint8_t m = 0; m < NUM_MOTORS; ++m) {
            pinMode(Esp32Pins::MOTOR_DIR[m], OUTPUT);
            digitalWrite(Esp32Pins::MOTOR_DIR[m], HIGH);
#if defined(ESP_ARDUINO_VERSION_MAJOR) && (ESP_ARDUINO_VERSION_MAJOR >= 3)
            ledcAttach(Esp32Pins::MOTOR_PWM[m], 20000, 10);
            ledcWrite(Esp32Pins::MOTOR_PWM[m], 0);
#else
            ledcSetup(m, 20000, 10);
            ledcAttachPin(Esp32Pins::MOTOR_PWM[m], m);
            ledcWrite(m, 0);
#endif
        }
        setMotorPowerEnabled(true);

        pinMode(Esp32Pins::HEART_PULSE_PIN, OUTPUT);
        digitalWrite(Esp32Pins::HEART_PULSE_PIN, LOW);

        if (Esp32Pins::REVEAL_ENDSTOP_PIN >= 0) {
            pinMode(Esp32Pins::REVEAL_ENDSTOP_PIN, INPUT_PULLUP);
        }
        if (Esp32Pins::TEMP_ADC_PIN >= 0) {
            analogSetPinAttenuation(Esp32Pins::TEMP_ADC_PIN, ADC_11db);
        }

        // Radar UART2 (HLK-LD2450 default 256000 baud 8N1)
        Serial2.begin(256000, SERIAL_8N1, Esp32Pins::RADAR_RX, Esp32Pins::RADAR_TX);

        return pca_ok_;
    }

    // Call each tick to clear finite-width heartbeat actuator pulse (wrap-safe)
    void serviceHeartPulse() {
        if (heart_pulse_.service(::millis())) {
            digitalWrite(Esp32Pins::HEART_PULSE_PIN, LOW);
        }
    }

    uint32_t millis() const override { return ::millis(); }

    void setServoPulseUs(uint8_t ch, uint16_t pulse_us) override {
        if (!pca_ok_ || ch >= 16) return;
        if (pulse_us == 0) {
            pca_.setPWM(ch, 0, 0); // zero duty -> completely silent idle
            return;
        }
        // Convert microseconds to 12-bit PCA9685 ticks at 50 Hz (20000 us period)
        uint16_t ticks = static_cast<uint16_t>((static_cast<uint32_t>(pulse_us) * 4096u) / 20000u);
        pca_.setPWM(ch, 0, ticks);
    }

    void setServoPowerEnabled(bool enabled) override {
        if (enabled == servo_pwr_enabled_) return;
        servo_pwr_enabled_ = enabled;
        if (!enabled) {
            // Detach all PCA channels and disable OE before cutting V+ MOSFET
            if (pca_ok_) {
                for (uint8_t ch = 0; ch < 16; ++ch) {
                    pca_.setPWM(ch, 0, 0);
                }
            }
            if (Esp32Pins::PCA_OE_PIN >= 0) {
                digitalWrite(Esp32Pins::PCA_OE_PIN, HIGH); // disabled
            }
            if (Esp32Pins::SERVO_PWR_EN_PIN >= 0) {
                digitalWrite(Esp32Pins::SERVO_PWR_EN_PIN,
                             Esp32Pins::SERVO_PWR_ACTIVE_HIGH ? LOW : HIGH);
            }
        } else {
            if (Esp32Pins::SERVO_PWR_EN_PIN >= 0) {
                digitalWrite(Esp32Pins::SERVO_PWR_EN_PIN,
                             Esp32Pins::SERVO_PWR_ACTIVE_HIGH ? HIGH : LOW);
            }
            if (pca_ok_ && Esp32Pins::PCA_OE_PIN >= 0) {
                digitalWrite(Esp32Pins::PCA_OE_PIN, LOW); // enable PCA outputs
            }
        }
    }

    void setMotorDuty(uint8_t ch, float duty) override {
        if (ch >= NUM_MOTORS) return;
        bool rev = (duty < 0.0f);
        float mag = rev ? -duty : duty;
        if (mag > 1.0f) mag = 1.0f;
        digitalWrite(Esp32Pins::MOTOR_DIR[ch], rev ? LOW : HIGH);
        uint32_t raw = static_cast<uint32_t>(mag * 1023.0f);
#if defined(ESP_ARDUINO_VERSION_MAJOR) && (ESP_ARDUINO_VERSION_MAJOR >= 3)
        ledcWrite(Esp32Pins::MOTOR_PWM[ch], raw);
#else
        ledcWrite(ch, raw);
#endif
    }

    void setMotorPowerEnabled(bool enabled) override {
        if (enabled == motor_pwr_enabled_) return;
        motor_pwr_enabled_ = enabled;
        if (!enabled) {
            for (uint8_t m = 0; m < NUM_MOTORS; ++m) {
                setMotorDuty(m, 0.0f);
            }
            if (Esp32Pins::MOTOR_STBY_PIN >= 0) {
                digitalWrite(Esp32Pins::MOTOR_STBY_PIN, LOW);
            }
        } else {
            if (Esp32Pins::MOTOR_STBY_PIN >= 0) {
                digitalWrite(Esp32Pins::MOTOR_STBY_PIN, HIGH);
            }
        }
    }

    void triggerHeartBeat(float intensity, bool /*metronome*/) override {
        float clamped = (intensity < 0.0f) ? 0.0f : ((intensity > 1.0f) ? 1.0f : intensity);
        digitalWrite(Esp32Pins::HEART_PULSE_PIN, HIGH);
        uint32_t width_ms = 45u + static_cast<uint32_t>(clamped * 45.0f);
        heart_pulse_.start(::millis(), width_ms);
    }

    bool readRevealEndstopRetracted(bool active_low = true) const override {
        if (Esp32Pins::REVEAL_ENDSTOP_PIN < 0) return true;
        int lvl = digitalRead(Esp32Pins::REVEAL_ENDSTOP_PIN);
        return active_low ? (lvl == LOW) : (lvl == HIGH);
    }

    TempSensorSource temperatureSource() const override {
        return (Esp32Pins::TEMP_ADC_PIN >= 0)
             ? TempSensorSource::EXTERNAL_NTC
             : TempSensorSource::INTERNAL_DIE;
    }

    float readTemperatureC() const override {
        if (Esp32Pins::TEMP_ADC_PIN >= 0) {
            // 10k NTC Beta-equation: 3.3V -> 10k fixed -> ADC -> 10k NTC -> GND
            float mv = static_cast<float>(analogReadMilliVolts(Esp32Pins::TEMP_ADC_PIN));
            if (mv < 10.0f) mv = 10.0f;
            if (mv > 3290.0f) mv = 3290.0f;
            float r_ntc = Esp32Pins::NTC_SERIES_OHM * mv / (3300.0f - mv);
            float inv_t = (1.0f / 298.15f) +
                          (logf(r_ntc / Esp32Pins::NTC_R25_OHM) / Esp32Pins::NTC_BETA_K);
            return (1.0f / inv_t) - 273.15f;
        }
        // Fallback: ESP32-S3 built-in silicon die sensor (runs ~15-25 C above ambient)
        return temperatureRead();
    }

    bool wasBrownoutReset() const override {
        return esp_reset_reason() == ESP_RST_BROWNOUT;
    }

    bool isPca9685Healthy() const override { return pca_ok_; }

    void feedWatchdog() override { esp_task_wdt_reset(); }

    int radarAvailable() override { return Serial2.available(); }
    int radarRead()      override { return Serial2.read(); }

    void serialPrint(const char* s)   override { Serial.print(s); }
    void serialPrintln(const char* s) override { Serial.println(s); }

    bool nvsReadU32(const char* key, uint32_t& out) override {
        if (!prefs_.isKey(key)) return false;
        out = prefs_.getUInt(key, 0);
        return true;
    }

    bool nvsWriteU32(const char* key, uint32_t val) override {
        return prefs_.putUInt(key, val) > 0;
    }

    bool nvsReadBlob(const char* key, void* buf, size_t len) override {
        if (!prefs_.isKey(key)) return false;
        return prefs_.getBytes(key, buf, len) == len;
    }

    bool nvsWriteBlob(const char* key, const void* buf, size_t len) override {
        return prefs_.putBytes(key, buf, len) == len;
    }

private:
    Adafruit_PWMServoDriver pca_;
    Preferences             prefs_;
    bool                    pca_ok_;
    bool                    servo_pwr_enabled_;
    bool                    motor_pwr_enabled_;
    HeartPulseTimer         heart_pulse_;
};

} // namespace hod

#endif // ARDUINO_ARCH_ESP32
