# HUMAN ON DISPLAY — Firmware Compile & Upload Guide (Linux / Arduino IDE 2.x)

Verified compile target: **ESP32S3 Dev Module** (`esp32:esp32:esp32s3`) using `arduino-cli 1.6.0` on Ubuntu Linux.
Zero compile errors and zero warnings (`--warnings all`). No firmware source edits were required to compile on Arduino-ESP32 `4.0.0`.

> **ESP32-S3 Pinout & W25 Safety Refinements:**
> `firmware/human_on_display/hal_esp32.h` (`Esp32Pins`) selects verified safe **ESP32-S3-DevKitC-1** GPIOs automatically via `#if defined(CONFIG_IDF_TARGET_ESP32S3)` (matching `docs/WIRING.md`, avoiding flash/PSRAM `26–37`, USB `19–20`, and strapping pins `0, 3, 45, 46`). W25 adds MOSFET servo rail shutdown (`GPIO 47`) + TB6612 `STBY` (`GPIO 15`) power-down in `DEEP_IDLE`, external NTC thermistor vs internal silicon die thermal thresholds with `5 °C` hysteresis (`R3-M6`), 0–180° ribcage cam range (`R3-B7`), and configurable reveal endstop polarity (`reveal_endstop_enabled` / `reveal_endstop_active_low`).

---

## 1. Verified Toolchain & Library Versions

| Component | Exact Verified Version | Source |
|---|---|---|
| Arduino ESP32 Core (`esp32:esp32`) | `4.0.0` | `https://espressif.github.io/arduino-esp32/package_esp32_index.json` |
| Adafruit PWM Servo Driver Library | `3.0.3` | Arduino Library Manager |
| Adafruit BusIO (auto-installed dependency) | `1.17.4` | Arduino Library Manager |
| `Wire`, `Preferences` | Bundled with `esp32:esp32@4.0.0` | Built-in |
| CLI used for verification | `arduino-cli 1.6.0` | `arduino.cc` |

`hal_esp32.h` uses `#if defined(ESP_ARDUINO_VERSION_MAJOR) && (ESP_ARDUINO_VERSION_MAJOR >= 3)` guards for `esp_task_wdt` and `ledcAttach`/`ledcWrite`, so Arduino-ESP32 `2.x`, `3.x`, and `4.x` are all supported.

---

## 2. Verified Memory Usage

Compiled from `firmware/human_on_display/human_on_display.ino` with `--warnings all` (Default 4 MB partition scheme: `1,310,720` bytes app flash, `327,680` bytes dynamic RAM):

| Board / FQBN | Flash Used | Flash % | Global RAM Used | RAM % | Free RAM (locals/stack) |
|---|---|---|---|---|---|
| `esp32:esp32:esp32s3` (default `UART0 / HWCDC`) | `393,519` / `1,310,720` B | **30%** | `28,044` / `327,680` B | **8%** | `299,636` B |
| `esp32:esp32:esp32s3:CDCOnBoot=cdc` (Native USB) | `399,467` / `1,310,720` B | **30%** | `28,268` / `327,680` B | **8%** | `299,412` B |
| `esp32:esp32:esp32` (classic ESP32 Dev Module) | `372,203` / `1,310,720` B | **28%** | `28,468` / `327,680` B | **8%** | `299,212` B |

Host C++17 unit tests (`g++ -std=c++17 -Wall -Wextra -Werror -I firmware/human_on_display -I firmware/tests firmware/tests/test_firmware.cpp`) pass **7/7** suites (including variable freeze, reluctant eyes/refusal, 20 bpm breathing cap, `DEEP_IDLE` power-rail shutdown, thermal source/hysteresis, and endstop polarity).

---

## 3. Linux PC Setup (Arduino IDE 2.x)

### Step 1 — Grant USB Serial Port Permissions (one-time)
On Ubuntu/Debian/Mint/Pop!_OS, add your user to the `dialout` group so Arduino IDE can access `/dev/ttyUSB*` and `/dev/ttyACM*`:

```bash
sudo usermod -aG dialout "$USER"
```

**Log out and log back in** (or reboot) for the group change to take effect. Verify with `groups | grep dialout`.

### Step 2 — Install Arduino IDE 2.x
1. Download **Arduino IDE 2.x (Linux AppImage 64-bit)** from `https://www.arduino.cc/en/software`.
2. Make it executable and launch it:
   ```bash
   chmod +x arduino-ide_*_Linux_64bit.AppImage
   ./arduino-ide_*_Linux_64bit.AppImage
   ```
   *(On Ubuntu 22.04/24.04+, if the AppImage refuses to start with a FUSE error, install `libfuse2t64` or `libfuse2`, or use the Linux `.zip` package instead.)*

### Step 3 — Install the ESP32 Board Core (`esp32:esp32`)
1. Open **File → Preferences**.
2. In **Additional boards manager URLs**, paste:
   ```text
   https://espressif.github.io/arduino-esp32/package_esp32_index.json
   ```
   Click **OK**.
3. Open **Tools → Board → Boards Manager** (left sidebar icon).
4. Search `esp32`.
5. Find **esp32 by Espressif Systems**, select version **`4.0.0`** (verified), and click **Install**.

### Step 4 — Install Required Libraries
1. Open **Tools → Manage Libraries** (left sidebar book icon).
2. Search `Adafruit PWM Servo Driver`.
3. Find **Adafruit PWM Servo Driver Library by Adafruit**, select version **`3.0.3`**, and click **Install**.
4. When prompted to install dependencies, click **Install All** (this installs **Adafruit BusIO `1.17.4`**).

### Step 5 — Open the Sketch
1. Open **File → Open…** and select:
   ```text
   firmware/human_on_display/human_on_display.ino
   ```
2. Arduino IDE automatically loads all `.h` files in `firmware/human_on_display/` as tabs. Do not move `human_on_display.ino` out of its folder.

---

## 4. Board Selection & Upload Settings

Plug your **ESP32-S3-DevKitC-1** into your PC using a **data-capable USB-C cable** (not a charge-only cable).

ESP32-S3-DevKitC-1 has **two** USB-C ports:
- **`UART` port** (via onboard CP2102N/CH343 bridge, usually appears as `/dev/ttyUSB0`): recommended for beginners — reliable Serial Monitor across resets.
- **`USB` port** (native ESP32-S3 USB-CDC, usually appears as `/dev/ttyACM0`): requires **USB CDC On Boot: Enabled** for `Serial.println()` output to appear.

Set these exact options under **Tools**:

| Tools Menu Setting | Recommended Value | Notes |
|---|---|---|
| **Board** | `esp32` → **ESP32S3 Dev Module** | Exact FQBN: `esp32:esp32:esp32s3` |
| **Port** | `/dev/ttyUSB0` (UART port) or `/dev/ttyACM0` (USB port) | Run `ls /dev/ttyUSB* /dev/ttyACM*` to confirm |
| **USB CDC On Boot** | **Disabled** (if using `UART` port) / **Enabled** (if using `USB` port) | Must match the physical port you plugged into |
| **Upload Mode** | `UART0 / Hardware CDC` | Default |
| **USB Mode** | `Hardware CDC and JTAG` | Default |
| **Upload Speed** | `921600` (drop to `460800` or `115200` if upload flakes) | Default `921600` |
| **CPU Frequency** | `240MHz (WiFi)` | Default |
| **Flash Mode** | `QIO 80MHz` | Default |
| **Flash Size** | `4MB (32Mb)` (or `8MB`/`16MB` to match your board label) | Default `4MB` works on all modules |
| **Partition Scheme** | `Default 4MB with spiffs (1.2MB APP/1.5MB SPIFFS)` | Firmware uses 30% of app partition |
| **PSRAM** | `Disabled` | Firmware uses zero heap / no PSRAM |
| **Core Debug Level** | `None` | Default |
| **Erase All Flash Before Sketch Upload** | `Disabled` | Set `Enabled` only to wipe saved NVS config |

Click **Verify** (checkmark icon) to test-compile, then click **Upload** (right-arrow icon).
- If upload stalls on `Connecting...`, hold the **BOOT** button on the ESP32-S3, tap **RST**, and release **BOOT** once flashing starts.

### Optional: Command-Line Compile / Upload (`arduino-cli`)
```bash
arduino-cli compile --fqbn esp32:esp32:esp32s3 --warnings all firmware/human_on_display
arduino-cli upload  --fqbn esp32:esp32:esp32s3 -p /dev/ttyUSB0 firmware/human_on_display
```
*(For the native `USB` port, append `:CDCOnBoot=cdc` to the FQBN and use `-p /dev/ttyACM0`.)*

---

## 5. First-Boot Serial Test Sequence

Open **Tools → Serial Monitor** and set:
- **Baud rate:** `115200`
- **Line ending:** `Newline`

Press the **RST** button on the ESP32-S3.

### 1. Confirm Boot Banner
You should see:
```text
=== HUMAN ON DISPLAY — Behaviour Firmware v1.0 ===
OK: PCA9685 initialized @ 50 Hz (quiet auto-detach enabled)
Ready. Type HELP for serial commands and subsystem test modes.
```
*(If no PCA9685 is wired yet, you will instead see `WARN: PCA9685 not detected at I2C 0x40 (check wiring/5V rail)` — that is expected for a bare-board bench test.)*

### 2. Verify CLI & Diagnostics
Send each command one at a time and check the response:

1. `HELP`
   - Prints the full command summary (`STATUS`, `DIAG`, `TEST`, `TAKEOVER`, `RADAR`, `SERVO`, `CONFIG`).
2. `DIAG`
   - Prints two lines:
     - `HW_FAULTS=0x.. (I2C=.. RADAR_TO=.. REVEAL_TO=.. THERM_W=.. THERM_C=.. BROWNOUT=..)` — real hardware faults (`0x00` once PCA9685 and radar are wired and healthy).
     - `ARTISTIC_SIM: REV4_LAG=0.45s CROSSED_BIAS=(7.5,-4.0) ...` — intentional artistic malfunctions (always reported separately from hardware faults).
3. `STATUS`
   - Prints one-line live telemetry: `STATE=IDLE TAKEOVER=NONE T_HRT=0.00 T_LNG=0.00 ... HR=... LUNGS=... TGT=0 TEMP=...C FAULTS=0x..`.

### 3. Bench-Test Behaviour Without Radar Wired
4. `RADAR SIM 400 1000 30`
   - Injects a virtual person 1.0 m in front of the board, 400 mm right of centre, moving at 30 cm/s.
5. Wait ~2 seconds and send `STATUS`
   - Confirm `STATE=STARTLE` (first ~1.45 s) transitioning to `STATE=TENSE`, `TGT=1`, rising `T_HRT` / `T_LNG`, and elevated `HR` / `LUNGS` BPM.
6. `TAKEOVER NOW` → `STATUS` → `TAKEOVER ABORT`
   - Confirm `TAKEOVER=CLAMPING` / `METRONOME`, then returns to `TAKEOVER=NONE` on abort.
7. `RADAR CLEAR`
   - Clears the simulated target; after ~1.8 s `STATE` transitions to `RECOVER`, then `IDLE` (~9 s later).

### 4. Subsystem Isolation Tests (Once Actuators Are Wired)
Run one subsystem at a time (keep power switch within reach, remove mechanical linkages before first servo sweep):
- `TEST EYES` — gentle sweep of all 10 eye/lid/reveal servo channels (motors off).
- `TEST GEARS` — Gear Sub-Trains A, B, C at 45% duty.
- `TEST LUNGS` — Lung bellows crank motor at 35–55% duty.
- `TEST PUMP` — Peristaltic pump at 50% duty (also used to bleed air bubbles).
- `TEST HEART` — Regular metronome heartbeat/ratchet pulses.
- `TEST RIBCAGE` — Ribcage tightening servo sweep.
- `TEST THROAT` — Silent throat-straining linkage sweep.
- `TEST RADAR` — Live HLK-LD2450 pass-through (poll `STATUS` to verify `TGT` count).
- `TEST OFF` — Return to normal autonomous behaviour.

### 5. Live Calibration & NVS Persistence Check
- `SERVO 0 0` — centres servo channel 0 (`0..12` supported) for linkage alignment.
- `CONFIG DUMP` — prints current JSON configuration.
- `CONFIG SET rev4_delay_s 0.50` → `CONFIG SAVE` — persists to ESP32 NVS flash across reboots (`CONFIG RESET` restores defaults).
