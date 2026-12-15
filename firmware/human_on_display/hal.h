#pragma once
#include <stdint.h>
#include <stddef.h>

namespace hod {

// ============================================================================
// Hardware Abstraction Layer (HAL) — keeps core behaviour 100% portable
// between ESP32 Arduino runtime and host C++17 unit-test / simulation harness.
// ============================================================================

constexpr uint8_t NUM_SERVOS = 13;
constexpr uint8_t NUM_MOTORS = 5;

enum ServoChannel : uint8_t {
    SERVO_DOM_PAN       = 0,
    SERVO_DOM_TILT      = 1,
    SERVO_DOM_LIDS      = 2,
    SERVO_REV4_PAN      = 3,
    SERVO_REV4_TILT     = 4,
    SERVO_CROSSED_PAN   = 5,
    SERVO_CROSSED_TILT  = 6,
    SERVO_TRAPPED_PAN   = 7,
    SERVO_HIDDEN_REVEAL = 8,
    SERVO_HIDDEN_PAN    = 9,
    SERVO_RIBCAGE       = 10,
    SERVO_THROAT        = 11,
    SERVO_CLAMP_ALT     = 12   // optional dedicated takeover clamp
};

enum MotorChannel : uint8_t {
    MOTOR_GEAR_A        = 0,   // Heart / escapement sub-train
    MOTOR_GEAR_B        = 1,   // Eye / REV4 occluding gear & worm sub-train
    MOTOR_GEAR_C        = 2,   // Lower machinery & cam-tapper sub-train
    MOTOR_LUNGS         = 3,   // Dedicated lung bellows crank drive
    MOTOR_PUMP          = 4    // Peristaltic circulation pump (behind board)
};

// Hardware fault bitmask — strictly separate from artistic simulated malfunctions
enum HardwareFault : uint32_t {
    FAULT_NONE            = 0,
    FAULT_I2C_PCA9685     = 1u << 0,
    FAULT_RADAR_TIMEOUT   = 1u << 1,
    FAULT_REVEAL_TIMEOUT  = 1u << 2,
    FAULT_THERMAL_WARN    = 1u << 3,
    FAULT_THERMAL_CRIT    = 1u << 4,
    FAULT_BROWNOUT_BOOT   = 1u << 5,
    FAULT_NVS_ERROR       = 1u << 6
};

// Temperature sensor source — ESP32 internal die temp runs 15-25 C above
// ambient, so firmware applies different Brisbane-safe thresholds per source.
enum class TempSensorSource : uint8_t {
    INTERNAL_DIE = 0, // ESP32-S3 built-in silicon die temperatureRead()
    EXTERNAL_NTC = 1  // External 10k NTC thermistor on heatsink / cavity
};

// Wrap-safe finite-width pulse timer using unsigned elapsed millis() math
struct HeartPulseTimer {
    bool     active   = false;
    uint32_t start_ms = 0;
    uint32_t width_ms = 0;

    void start(uint32_t now_ms, uint32_t width) {
        active   = true;
        start_ms = now_ms;
        width_ms = width;
    }

    // Returns true on the transition when the pulse expires and becomes inactive
    bool service(uint32_t now_ms) {
        if (active && static_cast<uint32_t>(now_ms - start_ms) >= width_ms) {
            active = false;
            return true;
        }
        return false;
    }
};

struct IHal {
    virtual ~IHal() = default;

    // Time
    virtual uint32_t millis() const = 0;

    // Servos: pulse_us == 0 means detach / zero-duty (quiet-first idle)
    virtual void setServoPulseUs(uint8_t ch, uint16_t pulse_us) = 0;

    // W22 high-side P-MOSFET servo power rail kill + PCA9685 OE gate
    virtual void setServoPowerEnabled(bool enabled) = 0;

    // Motors: duty in [-1.0, 1.0] (0 = coast/stop, negative = reverse if H-bridge)
    virtual void setMotorDuty(uint8_t ch, float duty) = 0;

    // TB6612 STBY / motor bridge power gate (full power-down in DEEP_IDLE / fault)
    virtual void setMotorPowerEnabled(bool enabled) = 0;

    // Heartbeat / ratchet tick pulse (0.0..1.0 intensity or trigger)
    virtual void triggerHeartBeat(float intensity, bool metronome) = 0;

    // Sensors & safety
    virtual bool readRevealEndstopRetracted(bool active_low = true) const = 0; // true when safely parked
    virtual float readTemperatureC() const = 0;
    virtual TempSensorSource temperatureSource() const { return TempSensorSource::INTERNAL_DIE; }
    virtual bool wasBrownoutReset() const = 0;
    virtual bool isPca9685Healthy() const = 0;

    // Watchdog
    virtual void feedWatchdog() = 0;

    // Radar UART byte stream
    virtual int radarAvailable() = 0;
    virtual int radarRead() = 0;

    // Serial CLI output
    virtual void serialPrint(const char* s) = 0;
    virtual void serialPrintln(const char* s) = 0;

    // Non-volatile storage (ESP32 Preferences / NVS)
    virtual bool nvsReadU32(const char* key, uint32_t& out) = 0;
    virtual bool nvsWriteU32(const char* key, uint32_t val) = 0;
    virtual bool nvsReadBlob(const char* key, void* buf, size_t len) = 0;
    virtual bool nvsWriteBlob(const char* key, const void* buf, size_t len) = 0;
};

} // namespace hod
