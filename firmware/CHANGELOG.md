# Firmware Changelog

## W28 — Codex Firmware Review Fixes (`w28-codex-fixes`)

Addresses all four findings from `docs/CODEX_FIRMWARE_REVIEW.md` (2 HIGH, 2 MEDIUM):

### High
1. **Radar timeout target age-out (`firmware/human_on_display/radar.h`)**
   - `RadarTracker::updateFromHal()` now clears stale target frames via `clearFrame()` once the bounded `DEFAULT_TIMEOUT_MS` (3000 ms) hold expires without fresh LD2450 UART frames, allowing `BehaviourEngine` to exit `STARTLE`/`TENSE` through the normal `target_lost_timeout_s` → `RECOVER` → `IDLE` path.
   - `RadarTracker::clearSimulatedTargets()` also clears the active target frame immediately.
2. **Non-finite CLI rejection & NVS config validation (`firmware/human_on_display/serial_cli.h`, `config.h`, `behaviour.h`, `motion.h`)**
   - Replaced `atof()` in `SerialCli` (`CONFIG SET`, `RADAR SIM`, `SERVO`) with `parseFiniteFloat()` (`strtof` + full-token check + `isfinite()`), rejecting `nan`, `inf`, and malformed inputs with `ERR invalid numeric value`.
   - Added `isValidConfig(const Config&)` in `config.h` to validate magic/version, finite floats, ordered safety/timing bounds (including thermal warn/crit thresholds), and servo calibrations before accepting an NVS blob in `BehaviourEngine::begin()` or persisting in `BehaviourEngine::saveConfig()`.
   - Hardened `clampf()` against `NaN` and made `updateFaultsAndThermal()` fail-safe into `FAULT_THERMAL_CRIT` on non-finite temperature readings.

### Medium
3. **Wrap-safe heartbeat pulse deadline (`firmware/human_on_display/hal.h`, `hal_esp32.h`)**
   - Added `HeartPulseTimer` tracking `active`, `start_ms`, and `width_ms` with unsigned elapsed-time comparison `(uint32_t)(now_ms - start_ms) >= width_ms`, eliminating 32-bit `millis()` wrap truncation and the zero-sentinel lockup.
4. **Takeover uptime accumulation independent of `DEEP_IDLE` (`firmware/human_on_display/takeover.h`, `behaviour.h`, `simulator/behaviour_engine.py`)**
   - Split `TakeoverScheduler::accumulateUptime(dt, hal)` out of `TakeoverScheduler::step()` and invoked it unconditionally at the top of `BehaviourEngine::step()` so cumulative uptime (and NVS persistence / takeover escalation) continues advancing during `DEEP_IDLE`.
   - Mirrored cumulative `uptime_min` accumulation and `current_takeover_mean_interval_min()` in `simulator/behaviour_engine.py` (along with NaN-safe `clamp()`).

### Verification
- C++17 host unit tests (`firmware/tests/test_firmware.cpp`): 11/11 suites passing with `-Wall -Wextra -Werror`.
- Python simulator tests (`simulator/test_sim.py`): 3/3 suites passing.
