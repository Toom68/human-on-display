#pragma once
#include <stdint.h>
#include <string.h>
#include <string>
#include <vector>
#include <queue>
#include <map>
#include "../human_on_display/hal.h"

namespace hod {

class MockHal : public IHal {
public:
    uint32_t now_ms = 0;
    uint16_t servo_pulse[NUM_SERVOS]{};
    float    motor_duty[NUM_MOTORS]{};
    uint32_t heart_beats = 0;
    float    last_beat_intensity = 0.0f;
    bool     last_beat_metronome = false;
    bool     reveal_endstop_retracted = true;
    bool     reveal_endstop_pin_low = true;
    bool     use_raw_endstop_pin = false;
    bool     servo_power_enabled = true;
    bool     motor_power_enabled = true;
    float    temp_c = 26.0f;
    TempSensorSource temp_source = TempSensorSource::INTERNAL_DIE;
    bool     brownout_reset = false;
    bool     pca_healthy = true;
    uint32_t watchdog_feeds = 0;

    std::queue<uint8_t> radar_rx;
    std::vector<std::string> serial_lines;
    std::map<std::string, uint32_t> nvs_u32;
    std::map<std::string, std::vector<uint8_t>> nvs_blob;

    void pushRadarBytes(const uint8_t* data, size_t len) {
        for (size_t i = 0; i < len; ++i) radar_rx.push(data[i]);
    }

    uint32_t millis() const override { return now_ms; }

    void setServoPulseUs(uint8_t ch, uint16_t pulse_us) override {
        if (ch < NUM_SERVOS) servo_pulse[ch] = pulse_us;
    }

    void setServoPowerEnabled(bool enabled) override {
        servo_power_enabled = enabled;
        if (!enabled) {
            for (uint8_t i = 0; i < NUM_SERVOS; ++i) servo_pulse[i] = 0;
        }
    }

    void setMotorDuty(uint8_t ch, float duty) override {
        if (ch < NUM_MOTORS) motor_duty[ch] = duty;
    }

    void setMotorPowerEnabled(bool enabled) override {
        motor_power_enabled = enabled;
        if (!enabled) {
            for (uint8_t i = 0; i < NUM_MOTORS; ++i) motor_duty[i] = 0.0f;
        }
    }

    void triggerHeartBeat(float intensity, bool metronome) override {
        ++heart_beats;
        last_beat_intensity = intensity;
        last_beat_metronome = metronome;
    }

    bool readRevealEndstopRetracted(bool active_low = true) const override {
        if (use_raw_endstop_pin) {
            return active_low ? reveal_endstop_pin_low : !reveal_endstop_pin_low;
        }
        return reveal_endstop_retracted;
    }
    float readTemperatureC() const override { return temp_c; }
    TempSensorSource temperatureSource() const override { return temp_source; }
    bool wasBrownoutReset() const override { return brownout_reset; }
    bool isPca9685Healthy() const override { return pca_healthy; }
    void feedWatchdog() override { ++watchdog_feeds; }

    int radarAvailable() override { return static_cast<int>(radar_rx.size()); }
    int radarRead() override {
        if (radar_rx.empty()) return -1;
        uint8_t b = radar_rx.front();
        radar_rx.pop();
        return b;
    }

    void serialPrint(const char* s) override { serial_lines.emplace_back(s); }
    void serialPrintln(const char* s) override { serial_lines.emplace_back(s); }

    bool nvsReadU32(const char* key, uint32_t& out) override {
        auto it = nvs_u32.find(key);
        if (it == nvs_u32.end()) return false;
        out = it->second;
        return true;
    }

    bool nvsWriteU32(const char* key, uint32_t val) override {
        nvs_u32[key] = val;
        return true;
    }

    bool nvsReadBlob(const char* key, void* buf, size_t len) override {
        auto it = nvs_blob.find(key);
        if (it == nvs_blob.end() || it->second.size() != len) return false;
        memcpy(buf, it->second.data(), len);
        return true;
    }

    bool nvsWriteBlob(const char* key, const void* buf, size_t len) override {
        const auto* p = static_cast<const uint8_t*>(buf);
        nvs_blob[key].assign(p, p + len);
        return true;
    }
};

} // namespace hod
