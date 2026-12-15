# HUMAN ON DISPLAY — Firmware & Behaviour System (`W10`)

**Status:** DIGITALLY VALIDATED (host C++17 unit tests + Python 2D visual simulator). **NEEDS PHYSICAL BENCH TEST** on actual ESP32 + PCA9685 + HLK-LD2450 + servos/motors.

> **W26 / R2 Art-Direction Config Note (Recommended Default — User Confirms in Morning):**
> - **4-Eye Default (Trapped Eye Disabled):** The firmware (`eyes.h`, `config.h`) keeps all 5 eye-personality code paths intact so W25/future builds never lose capability, **but the recommended default build configuration cuts the Trapped eye** (leave PCA9685 channel `7` `SERVO_TRAPPED_PAN` unpopulated / disabled in config; active eyes = **Dominant, REV4, Crossed-Out, Hidden**). This matches the user's original 3–4 eye brief, eliminates the W9 bellows / W5 gear collision at `(505, 250)`, and saves ~A$30 + 1–2 servos.
> - **Behavioural Restraint Tuning Targets (`REVIEW_R2.md` P3-1, for W25):** Prefer reluctant/staggered eye-lock (Dominant locks after a beat, REV4 lags 1.5–2.5 s, occasional refusal), cap `lung_bpm_tense` at **16–20 bpm** (shallow, hitched, quiet suffocated gasps rather than 32–34 bpm noisy panting), and add occasional variable freeze holds (4–6 s) or non-response so the radar trigger cannot be "solved" in 30 seconds.

---

## 1. Platform Choice & Architecture

### Why Arduino-ESP32 (over raw ESP-IDF)?
- **Beginner-uploadable:** One `.ino` file (`firmware/human_on_display/human_on_display.ino`), zero CMake/toolchain setup, one-click Upload in Arduino IDE 2.x, built-in Serial Monitor at `115200` baud.
- **Full ESP32 hardware features still available:** Uses ESP-IDF `esp_task_wdt` watchdog, `Preferences` (NVS flash persistence), `esp_reset_reason()` brownout detection, 20 kHz ultrasonic LEDC motor PWM, and Hardware UART2 (`256000` baud).
- **Zero-compromise modularity:** All creature behaviour lives in portable, zero-heap C++17 headers (`behaviour.h`, `eyes.h`, `heart.h`, `lungs.h`, `radar.h`, `takeover.h`, `motion.h`, `servo_mgr.h`, `serial_cli.h`) behind a clean `IHal` interface (`hal.h`). The exact same C++ code runs on the ESP32 (`hal_esp32.h`) and in our Linux `g++` test harness (`firmware/tests/test_firmware.cpp`).

### Directory Layout
```text
firmware/
  human_on_display/
    human_on_display.ino   # Arduino IDE entry point (100 Hz deterministic loop)
    hal.h                  # Hardware Abstraction Layer + fault bitmask
    hal_esp32.h            # ESP32 PCA9685, 20 kHz LEDC motors, UART2, NVS, WDT
    config.h               # Runtime-editable config struct + D5 914x610mm defaults
    motion.h               # Layered motion primitives (SpringDamper, ValueNoise1D, easing, DelayRingBuffer)
    radar.h                # HLK-LD2450 binary parser + multi-target scorer + per-eye parallax math
    eyes.h                 # 5 revision-differentiated eye personalities + split attention
    heart.h                # Physiologic chaotic HRV (RSA + Mayer + logistic map) + metronome takeover
    lungs.h                # Asymmetric lung waveform shaper (inhale/hold/exhale, sigh, hitch, out-of-phase)
    takeover.h             # Uptime-escalating takeover scheduler (NVS persisted)
    servo_mgr.h            # Quiet-first servo manager (deadband, slew limit, auto-detach zero-PWM)
    behaviour.h            # Master state machine, habituation, fear cascade, test modes, safety
    serial_cli.h           # Serial command interface & live config editor (no reflash)
  config/
    default_config.json    # Human-editable config schema (used by simulator & serial tuning)
  tests/
    hal_mock.h             # Mock HAL for host verification
    test_firmware.cpp      # 6 C++17 unit test suites compiled with g++ -Wall -Wextra -Werror
simulator/
  behaviour_engine.py      # Python mirror of firmware core
  sim.py                   # Interactive + headless 2D visual simulator (D5 board + radar + telemetry)
  test_sim.py              # Automated Python behaviour verification
  demo_output/             # Keyframe verification PNGs across all states
```

---

## 2. State Machine & Fear Cascade

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> STARTLE : Radar target acquired
    STARTLE --> TENSE : startle_duration_s elapsed (1.45s)
    STARTLE --> RECOVER : Target lost > 1.8s
    TENSE --> RECOVER : Target lost > 1.8s
    RECOVER --> STARTLE : New target arrives
    RECOVER --> IDLE : recover_duration_s elapsed (9.0s)

    state "TAKEOVER Overlay (IDLE or TENSE)" as TO {
        [*] --> CLAMPING : Rare uptime-escalating trigger
        CLAMPING --> METRONOME : 2.0s clamp squeeze
        METRONOME --> FIGHTBACK : 12.0s dead-even 84 BPM
        FIGHTBACK --> [*] : 5.0s ectopic beats, clamp yields
    }
```

### Causal Fear Cascade (`HEART → MACHINE → LUNGS`)
Causation is staged via synchronised control using a fixed-capacity ring buffer (`DelayRingBuffer<float, 250>` at 100 Hz) so tension propagates visibly left-to-right across the 914 mm board:

```mermaid
sequenceDiagram
    participant R as mmWave Radar
    participant H as Heart (t + 0.00s)
    participant A as Ratchet & Train A (t + 0.45s)
    participant B as Gears B/C & REV4 (t + 0.90s)
    participant L as Bellows & Lungs (t + 1.35s)

    R->>H: Person detected -> STARTLE freeze (1.45s), then TENSE
    H->>A: Heartbeat accelerates (58 -> 136 BPM) -> ticks ratchet
    A->>B: Train B races; Train C intermittently stalls (artistic)
    B->>L: Lungs shift from slow sighing to rapid shallow panting
```

---

## 3. Hardware Pinout & Channel Map (Default)

All pins are centralized in `Esp32Pins` (`hal_esp32.h`) and can be reassigned without touching behaviour code.

| Subsystem | Interface | Default Pin / Channel | Notes |
|---|---|---|---|
| PCA9685 Servo Driver | I2C (`0x40`, 50 Hz) | SDA `GPIO 21`, SCL `GPIO 22` | 5V servo rail isolated from ESP32 USB power |
| HLK-LD2450 Radar | UART2 (`256000` 8N1) | RX `GPIO 16` ← TX, TX `GPIO 17` → RX | 5V supply, 3.3V UART logic |
| Gear Sub-Train A | LEDC 20 kHz PWM + DIR | PWM `GPIO 25`, DIR `GPIO 32` | Ultrasonic PWM = zero audible whine |
| Gear Sub-Train B | LEDC 20 kHz PWM + DIR | PWM `GPIO 26`, DIR `GPIO 33` | Drives REV4 occluding gear & worm |
| Gear Sub-Train C | LEDC 20 kHz PWM + DIR | PWM `GPIO 27`, DIR `GPIO 13` | Intermittent artistic stalls when tense |
| Lung Bellows Crank | LEDC 20 kHz PWM + DIR | PWM `GPIO 14`, DIR `GPIO 15` | Dedicated higher-torque 12V gearmotor (under-volted) |
| Peristaltic Pump | LEDC 20 kHz PWM + DIR | PWM `GPIO 12`, DIR `GPIO 4` | Synced to Heart BPM + systole pulse |
| Heart / Ratchet Tick | Digital Pulse Out | `GPIO 18` | 45–90 ms pulse per beat |
| Hidden-Eye Endstop | Digital Input Pullup | `GPIO 19` | Active-LOW microswitch when safely retracted |

### PCA9685 Servo Channels (`0..12`)
- `0`: Dominant Eye Pan | `1`: Dominant Eye Tilt | `2`: Dominant Eyelids
- `3`: REV4 Eye Pan | `4`: REV4 Eye Tilt
- `5`: Crossed-Out Eye Pan | `6`: Crossed-Out Eye Tilt
- `7`: Trapped Eye Pan (1-DOF, clamped ±18°)
- `8`: Hidden Eye Reveal | `9`: Hidden Eye Pan
- `10`: Ribcage Tighten (also shared as Takeover Clamp unless `separate_takeover_clamp = true`)
- `11`: Throat Strain (silent straining linkage)
- `12`: Optional dedicated Takeover Clamp servo

---

## 4. Beginner Upload Instructions (Arduino IDE 2.x)

1. **Install Arduino IDE 2.x** from [arduino.cc/en/software](https://www.arduino.cc/en/software).
2. **Add ESP32 Board Support:**
   - Open **File → Preferences** (or **Arduino IDE → Settings** on macOS).
   - In **Additional boards manager URLs**, paste:
     `https://espressif.github.io/arduino-esp32/package_esp32_index.json`
   - Click **OK**.
   - Open **Tools → Board → Boards Manager**, search `esp32`, and install **esp32 by Espressif Systems** (v2.0.14+ or v3.x — both are supported via `#if ESP_ARDUINO_VERSION_MAJOR >= 3` guards in `hal_esp32.h`).
3. **Install the PCA9685 Library:**
   - Open **Tools → Manage Libraries**, search `Adafruit PWM Servo Driver`, and install **Adafruit PWM Servo Driver Library by Adafruit**.
4. **Open the Sketch:**
   - Open `firmware/human_on_display/human_on_display.ino`. All `.h` files in that folder load automatically as tabs.
5. **Select Board & Port:**
   - **Tools → Board → esp32 → ESP32 Dev Module**
   - **Tools → Port →** select your USB-serial port (e.g. `COM3` on Windows, `/dev/ttyUSB0` on Linux, `/dev/cu.usbserial-*` on macOS).
6. **Upload & Verify:**
   - Click **Upload** (right-arrow button). If the ESP32 waits on `Connecting...`, hold the **BOOT** button on the board for 2 seconds.
   - Open **Tools → Serial Monitor**, set baud rate to **115200** and line ending to **Newline**.
   - Type `HELP` and press Enter. You should see the command list.
   - Type `DIAG` to confirm `HW_FAULTS=0x00` (or verify which subsystem isn't wired yet).

---

## 5. Hi-Link HLK-LD2450 Radar Protocol Notes

- **Serial settings:** `256000` baud, 8N1, continuous 10 Hz output by default.
- **Fixed 30-byte binary frame:**
  - Header (4 bytes): `AA FF 03 00`
  - 3 target slots × 8 bytes (`x_mm`, `y_mm`, `speed_cms`, `dist_res_mm`, each little-endian `uint16_t`). All-zero 8 bytes = empty slot.
  - Tail (2 bytes): `55 CC`
- **Critical sign-magnitude gotcha:** `x`, `y`, and `speed` are **NOT** two's complement! Bit 15 (`0x8000`) is the sign flag where **`1` = positive** (`+(raw & 0x7FFF)`) and **`0` = negative** (`-(raw & 0x7FFF)`). For example, `x = -450 mm` encodes as `0x01C2`, while `x = +450 mm` encodes as `0x81C2`.
- **Target scoring:** Primary person = `0.55 * proximity + 0.25 * centrality + 0.20 * radial_speed`. When 2+ people are present, **Dominant + REV4** lock onto Primary while **Crossed-Out** (and **Trapped**, if closer) split attention onto Secondary.
- **Hardware-agnostic swap:** To use an LD2410, LD2451, or another sensor, only replace `Ld2450Parser::feedByte()` in `radar.h` — everything downstream consumes normalized `RadarTarget{x_mm, y_mm, speed_cms}`.

---

## 6. Serial Command Reference & Test Modes

Connect at `115200` baud, Newline ending. All commands work **without reflashing**.

| Command | Effect |
|---|---|
| `HELP` | Print command summary |
| `STATUS` | One-line live telemetry (state, takeover phase, tensions, BPM, targets, temp, faults) |
| `DIAG` | **Distinguishes real hardware faults** (`I2C`, `RADAR_TO`, `REVEAL_TO`, `THERM`, `BROWNOUT`) from **artistic simulated malfunctions** (`REV4_LAG`, `CROSSED_BIAS`, `TRAPPED_STRAIN`, `GEAR_C_STALL`, `TAKEOVER`) |
| `TEST EYES` | Smooth isolated sweep of all 10 eye/lid/reveal servos (motors off) |
| `TEST GEARS` | Run Gear Sub-Trains A, B, C at gentle 45% duty |
| `TEST LUNGS` | Run Lung bellows crank motor at modulated 35–55% duty |
| `TEST PUMP` | Run Peristaltic pump at 50% duty (for bleeding air bubbles!) |
| `TEST HEART` | Fire regular metronome heartbeat/ratchet pulses |
| `TEST RIBCAGE` | Sweep ribcage tightening (and alt clamp if enabled) |
| `TEST THROAT` | Sweep silent throat-straining linkage |
| `TEST RADAR` | Live radar pass-through (use with `STATUS` to check x/y tracking) |
| `TEST OFF` | Return to normal autonomous creature behaviour |
| `RADAR SIM <x_mm> <y_mm> [spd]` | Inject a virtual person (e.g. `RADAR SIM 400 1000 30`) for bench testing without radar |
| `RADAR CLEAR` | Return to live UART2 LD2450 radar |
| `TAKEOVER NOW` / `ABORT` | Immediately trigger or cancel a Takeover attempt |
| `SERVO <0..12> <deg>` | Move one servo channel to a specific degree for mechanical linkage calibration |
| `CONFIG DUMP` | Print current configuration as JSON |
| `CONFIG SET <key> <val>` | Live-edit any parameter (e.g. `CONFIG SET rev4_delay_s 0.55`) |
| `CONFIG SAVE` | Persist current configuration to ESP32 NVS flash |
| `CONFIG RESET` | Restore D5 factory defaults |

---

## 7. Behaviour & Movement-Craft Tuning Guide

- **Eliminating servo buzz (quiet-first):** `ServoManager` stops sending PWM (`pulse_us = 0`) after `servo_detach_ms` (default `650 ms`) within `servo_deadband_deg` (`0.35°`). If a linkage sags under gravity when detached (e.g. heavy eyelid or ribcage), increase `servo_detach_ms` or add mechanical counterbalance/friction.
- **Tuning eye personalities:**
  - `rev4_delay_s` (`0.30–0.60 s`) + `rev4_quantize_deg` (`3–6°`) control how obviously older/broken REV4 feels compared to the smooth spring-damped Dominant eye.
  - `crossed_bias_pan_deg` (`+7.5°`) & `crossed_bias_tilt_deg` (`-4.0°`) keep the stapled eye uncomfortably *almost* looking at you.
  - `trapped_limit_deg` (`18°`) should be set 2° inside the physical gear-tooth collision point so the microtremor never binds the servo horn.
  - `hidden_alone_delay_s` (`12 s` default; raise to `45–90 s` in a living room so it feels genuinely secret).
- **Tuning HRV & Takeover:** `heart_hrv_amount` (`0.16`) blends logistic-map chaos (`r = 3.78`), respiratory sinus arrhythmia (faster on inhale), and 0.1 Hz Mayer waves. During `TAKEOVER → METRONOME`, HRV drops to `0.0` at `heart_bpm_metronome` (`84 BPM`) — the contrast between living irregularity and mechanical clockwork is what sells the takeover.
- **Host Simulator:** Tune `firmware/config/default_config.json` and run:
  ```bash
  python3 simulator/sim.py --config firmware/config/default_config.json
  ```
  Move your mouse in the Radar panel to walk Person 1 past the board, click to toggle Person 2 (multi-person split attention), press `T` for Takeover, `S` for sudden-movement spike, `C` to clear the room and watch RECOVER → IDLE → Hidden Eye peek. To export validation keyframes & animated GIF headlessly:
  ```bash
  python3 simulator/sim.py --demo-out simulator/demo_output
  ```

---

## 8. Validation Register (Honesty Over Polish)

| Item | Status | Evidence |
|---|---|---|
| C++17 firmware core (LD2450 parser, state machine, fear cascade, 5 eye personalities, chaotic HRV vs metronome, asymmetric lungs, quiet servo auto-detach, thermal safe-park, serial CLI + NVS) | **DIGITALLY VALIDATED** | `g++ -std=c++17 -Wall -Wextra -Werror firmware/tests/test_firmware.cpp` — 6/6 test suites passed |
| Python 2D Host Simulator (D5 914×610 mm board, gaze rays, telemetry) | **DIGITALLY VALIDATED** | `simulator/test_sim.py` passed; 5 keyframe PNGs + 190-frame GIF generated & visually inspected |
| ESP32 Arduino IDE compilation (`hal_esp32.h` + `.ino`) | **NEEDS PHYSICAL / IDE COMPILE TEST** | `arduino-cli` / ESP32 SDK not installed on this VM; APIs guarded for both ESP32 Core 2.x and 3.x |
| Physical LD2450 through-wood/plastic tracking, servo horn linkages, reveal endstop, 20 kHz motor acoustics, rear-cavity thermal behaviour | **NEEDS PHYSICAL BENCH TEST** | Untested without hardware; use `TEST <SUBSYSTEM>` + `DIAG` during Phase 5 bring-up |
