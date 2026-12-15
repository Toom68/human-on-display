# HUMAN ON DISPLAY — Master Electrical & Wiring Specification

**Owner:** W20 System Integration Reconciliation  
**Reconciles:** `research/electronics.md` (W1), `firmware/human_on_display/hal.h` & `hal_esp32.h` (W10), `firmware/COMPILE.md` (W21), `docs/DECISIONS.md`, and `docs/COMMUNITY_VALIDATION.md` (W22).  
**Primary MCU:** **ESP32-S3-DevKitC-1** (N8R8 / N16R8, 3.3 V logic) — supersedes W1's Raspberry Pi Pico 2 WH per `docs/DECISIONS.md`.  
**Primary Radar:** **Hi-Link HLK-LD2450** (24 GHz, 256000 baud UART, 5 V supply, 3.3 V logic) — Rd-03D remains pin-compatible fallback (requires parser swap in `radar.h`).

> **CRITICAL PINOUT FIX APPLIED:** The original `hal_esp32.h` used classic ESP32 pins (`GPIO 22, 25, 26, 27, 32, 33`, plus `GPIO 19` native USB D-) that **do not exist or are reserved for internal SPI flash/PSRAM/USB** on ESP32-S3-DevKitC-1. `hal_esp32.h` has been updated with `#if defined(CONFIG_IDF_TARGET_ESP32S3)` to use 100% verified safe ESP32-S3 GPIOs while preserving classic ESP32 fallback.

---

## 1. System Block Diagram

```text
AU Wall GPO (230–240 V AC, Type I)
  └─► 2 m IEC C13 Lead ─► Mean Well GST60A12-P1M (12 V 5 A, 60 W, external brick, verify RCM)
                            │ 5.5×2.5/2.1 mm DC plug
  ┌─────────────────────────┴────────── Printed Frame Extension Side Wall (bottom-right) ──┐
  │ [Panel DC Jack] ─► [5 A Blade Fuse] ─► [16 A Illuminated Rocker Switch] (SINGLE OFF)  │
  └─────────────────────────┬──────────────────────────────────────────────────────────────┘
                            │ 12 V+ (18 AWG) / GND (18 AWG)
                 ┌──────────┴────────── WAGO 221-415 Star Bus (12 V & GND) ──────────┐
                 │                          │                       │                │
         ┌───────┴───────┐          ┌───────┴───────┐       ┌───────┴───────┐        │
         │ BUCK A: 5.5 V │          │ BUCK B: 6.0 V │       │ BUCK C: 5.1 V │        │
         │ XL4015 (5 A)  │          │ XL4015 (5 A)  │       │ XL4015 (5 A)  │        │
         │ Eye Servos    │          │ Util Servos   │       │ Logic + Radar │        │
         └───────┬───────┘          └───────┬───────┘       └───┬───────┬───┘        │
                 │ [P-MOSFET]               │ [P-MOSFET]        │       │            │
                 │ (GPIO 47)                │ (GPIO 47)         │       │            │
         2200 µF ┤                  2200 µF ┤                   │       │            │
                 ▼ V+ Bank A                ▼ V+ Bank B         │       │            │
   ┌──────────────────────── PCA9685 @ 0x40 (50 Hz) ──────┐     │       │            │
   │ Ch 0–8: 9× Eye Servos  │ Ch 9–12: Util/Opt Servos    │     │       │            │
   │ VCC ◄── ESP32-S3 3V3 (3.3 V logic — NEVER 5 V!)      │     │       │            │
   │ OE  ◄── GPIO 21 (10 kΩ pull-up to 3V3 = OFF on boot) │     │       │            │
   └──────────────▲───────────────────────────────────────┘     │       │            │
                  │ I2C: SDA GPIO 8 / SCL GPIO 9 (3.3 V)        │       │            │
   ┌──────────────┴───────────────────────────────────────┐     │       │            │
   │               ESP32-S3-DevKitC-1                     │◄────┘ 5V    │            │
   │ UART2: TX GPIO 17 ─► LD2450 RX | RX GPIO 18 ◄─ TX    │  (Schottky) │            │
   │ Motors (20 kHz LEDC PWM + DIR, STBY = GPIO 15)       │       5V ───┴─► LD2450   │
   │   ├─► TB6612 #1 (Ch A: Gear A/M1, Ch B: Gear B/M2)   │◄──────── VM 12 V ────────┤
   │   ├─► TB6612 #2 (Ch A: Gear C/M3, Ch B: Lungs)       │◄──────── VM 12 V ────────┤
   │   └─► TB6612 #3 (Ch A: Pump,      Ch B: Spare/M4)    │◄──────── VM 12 V ────────┘
   │ ADC1: GPIO 4 (12V div) | GPIO 5 (6V div) | GPIO 6 (Leak)
   │ I/O:  GPIO 7 (Reveal Endstop) | GPIO 16 (Heart Pulse) | GPIO 2 (Test Btn) | GPIO 1 (LED)
   └──────────────────────────────────────────────────────┘
   ALL GROUNDS COMMON AT WAGO STAR BUS. Wet bay (pump + drip tray) strictly LOWER-LEFT, below electronics.
```

---

## 2. Motor & Driver Channel Reconciliation (Resolving the 6-Motor vs 4-Channel Shortfall)

Parallel worker packages produced **three conflicting motor counts**:

| Source | Motors Specified | Driver Channels Budgeted | Conflict |
|---|---|---|---|
| `research/electronics.md` (W1) | 3× N20 + 1× Pump = **4 DC** | 2× TB6612FNG = **4 ch** | Short by 1–2 channels vs W5/W9/W10 |
| `firmware/human_on_display/hal.h` (W10) | 3× Gear + 1× Lungs + 1× Pump = **5 DC** | Assumes 5 PWM + 5 DIR | Short by 1 channel vs W1's 2× TB6612 |
| `cad/gears/GEARMAP.md` (W5) + `PNEUMATICS.md` (W9) + `HYDRAULICS.md` (W11) | W5: 2× JGA25 + 2× N20; W9: +1× JGA25 lung motor; W11: +1× Pump = **6 DC** | None specified | Short by 2 channels vs W1, 1 channel vs W10 |
| `docs/COMMUNITY_VALIDATION.md` (W22) | Replace brushed N20s on continuous light trains with **28BYJ-48 steppers** | ULN2003 (4 GPIOs each) | Brush life (200–500 h) too short for months-long display |

### Reconciled Hardware Options

#### Option A (Primary — 3× TB6612FNG = 6 DC Channels, +A$8.25)
Add **one extra Pololu TB6612FNG** (A$8.25, Core Electronics, in stock) to the W1 BOM (3 boards total = 6 channels):
- **Unidirectional 2-pin wiring per channel**: Tie `AIN2` / `BIN2` to **GND** (none of the gear trains, lung crank, or peristaltic pump need reverse rotation). Drive `PWMA/PWMB` from `MOTOR_PWM[0..4]` (20 kHz ultrasonic LEDC) and `AIN1/BIN1` from `MOTOR_DIR[0..4]` (HIGH = run, LOW = brake/off). This matches `hal_esp32.h`'s 2-pin-per-motor HAL directly and avoids wasting 5 GPIOs.
- **Channel assignment (5 active + 1 spare)**:
  - `TB6612 #1 Ch A` → `MOTOR_GEAR_A` (`M1` Big Drive + heart-area cluster)
  - `TB6612 #1 Ch B` → `MOTOR_GEAR_B` (`M3` REV4 occluder + right field cluster)
  - `TB6612 #2 Ch A` → `MOTOR_GEAR_C` (`M4` left worm / secondary stall train)
  - `TB6612 #2 Ch B` → `MOTOR_LUNGS` (`M2` / W9 Lung Crank — **must be unified into ONE motor; see `INTEGRATION.md` BLOCKER B2**)
  - `TB6612 #3 Ch A` → `MOTOR_PUMP` (12 V Kamoer KPHM100 / CE10149 peristaltic pump)
  - `TB6612 #3 Ch B` → **Spare** (or split `M2` field train if lung crank stays separate from `c560` cluster)
- **Shared `STBY` pin**: Tie all 3× TB6612 `STBY` pins together to **`GPIO 15`** with a **10 kΩ pull-down to GND** so all motors remain dead during boot, reset, or MCU crash.

#### Option B (W22 Long-Life Stepper Path for Continuous Light Trains)
Per `docs/DECISIONS.md` (W22), brushed N20 motors have only ~200–500 h brush life. For continuous months-long display:
- Keep **2× TB6612FNG (4 DC channels)** for: `MOTOR_GEAR_A` (M1), `MOTOR_LUNGS` (crank), `MOTOR_PUMP` (peristaltic), + 1 spare.
- Drive continuous light trains (`M3`, `M4`) with **2× 28BYJ-48 5 V steppers + ULN2003** powered from Buck B/C, controlled via **1× MCP23017 16-bit I2C GPIO expander** (`0x20`) sharing the existing `GPIO 8/9` I2C bus (zero extra ESP32 pins required; requires adding an MCP23017 stepper driver to `hal_esp32.h`).

---

## 3. Master ESP32-S3-DevKitC-1 Pin Table

All 22 pins below are **verified safe on ESP32-S3-DevKitC-1 (N8R8 & N16R8)** — avoiding boot strapping pins (`0, 3, 45, 46`), native USB (`19, 20`), internal SPI flash / Octal PSRAM (`26–37`), UART0 debug bridge (`43, 44`), and onboard RGB LED (`48`).

| ESP32-S3 GPIO | Signal Name (`hal_esp32.h`) | Direction | Connected Hardware | Electrical Notes |
|---:|---|---|---|---|
| **GPIO 1** | `STATUS_LED_PIN` | Out | Rear-cavity status / accent LED | 330 Ω series resistor |
| **GPIO 2** | `TEST_BTN_PIN` | In (Pull-up) | Rear test-mode momentary button | Active-LOW to GND |
| **GPIO 4** | `ADC_12V_PIN` (`ADC1_CH3`) | In (Analog) | 12 V main rail monitor | 47 kΩ / 10 kΩ divider (12 V → 2.11 V) |
| **GPIO 5** | `ADC_SERVO_V_PIN` (`ADC1_CH4`) | In (Analog) | 6 V servo rail monitor | 10 kΩ / 10 kΩ divider (6 V → 3.00 V) |
| **GPIO 6** | `ADC_LEAK_PIN` (`ADC1_CH5`) | In (Analog) | Drip-tray copper leak strips | 100 kΩ pull-up to 3.3 V; wet pulls LOW |
| **GPIO 7** | `REVEAL_ENDSTOP_PIN` | In (Pull-up) | Hidden-eye retracted microswitch | Active-LOW to GND |
| **GPIO 8** | `I2C_SDA` | Bidir (I2C) | PCA9685 (`0x40`) + opt. MCP23017 | 400 kHz; keep run < 30 cm |
| **GPIO 9** | `I2C_SCL` | Out (I2C) | PCA9685 (`0x40`) + opt. MCP23017 | 400 kHz; 3.3 V logic |
| **GPIO 10** | `MOTOR_PWM[0]` | Out (LEDC 20 kHz) | TB6612 #1 `PWMA` (`MOTOR_GEAR_A`) | Ultrasonic 20 kHz, 10-bit |
| **GPIO 11** | `MOTOR_PWM[1]` | Out (LEDC 20 kHz) | TB6612 #1 `PWMB` (`MOTOR_GEAR_B`) | Ultrasonic 20 kHz, 10-bit |
| **GPIO 12** | `MOTOR_PWM[2]` | Out (LEDC 20 kHz) | TB6612 #2 `PWMA` (`MOTOR_GEAR_C`) | Ultrasonic 20 kHz, 10-bit |
| **GPIO 13** | `MOTOR_PWM[3]` | Out (LEDC 20 kHz) | TB6612 #2 `PWMB` (`MOTOR_LUNGS`) | Ultrasonic 20 kHz, 10-bit |
| **GPIO 14** | `MOTOR_PWM[4]` | Out (LEDC 20 kHz) | TB6612 #3 `PWMA` (`MOTOR_PUMP`) | Ultrasonic 20 kHz, 10-bit |
| **GPIO 15** | `MOTOR_STBY_PIN` | Out | TB6612 #1/#2/#3 `STBY` (shared) | **10 kΩ pull-down to GND** (fail-safe OFF) |
| **GPIO 16** | `HEART_PULSE_PIN` | Out | Heartbeat / escapement pulse trigger | 45–90 ms pulse (or migrate to PCA Ch 12) |
| **GPIO 17** | `RADAR_TX` (`UART2 TX`) | Out (UART) | HLK-LD2450 `RX` (256000 8N1) | 3.3 V logic; 5 V power from Buck C |
| **GPIO 18** | `RADAR_RX` (`UART2 RX`) | In (UART) | HLK-LD2450 `TX` (256000 8N1) | 3.3 V logic; foil-shield rear of radar (W22) |
| **GPIO 21** | `PCA_OE_PIN` | Out | PCA9685 `OE` (active-LOW) | **10 kΩ pull-up to 3.3 V** (servos OFF on boot) |
| **GPIO 38** | `MOTOR_DIR[0]` | Out | TB6612 #1 `AIN1` (`AIN2` → GND) | Unidirectional forward |
| **GPIO 39** | `MOTOR_DIR[1]` | Out | TB6612 #1 `BIN1` (`BIN2` → GND) | Unidirectional forward |
| **GPIO 40** | `MOTOR_DIR[2]` | Out | TB6612 #2 `AIN1` (`AIN2` → GND) | Unidirectional forward |
| **GPIO 41** | `MOTOR_DIR[3]` | Out | TB6612 #2 `BIN1` (`BIN2` → GND) | Unidirectional forward |
| **GPIO 42** | `MOTOR_DIR[4]` | Out | TB6612 #3 `AIN1` (`AIN2` → GND) | Unidirectional forward |
| **GPIO 47** | `SERVO_PWR_EN_PIN` | Out | P-channel MOSFET high-side servo kill | W22 silence guarantee (0 dB / 0 mA in sleep) |

**Total pins used:** 24 pins? Count carefully: `1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 21, 38, 39, 40, 41, 42, 47` = **24 safe GPIOs** — all 24 are broken out on the standard 44-pin ESP32-S3-DevKitC-1 header! (Check your specific board's silkscreen for `GPIO 47`; if absent on a 38-pin clone, tie `MOTOR_DIR[0..4]` HIGH via 10 kΩ for unidirectional motors and reuse `GPIO 38–42`.)

---

## 4. PCA9685 Servo Channel Reconciliation (`0x40`, 50 Hz)

Reconciles `research/electronics.md` (14 servos incl. MG996R), `cad/eyes/EYES.md` (9 servos), `cad/pneumatics/PNEUMATICS.md` (1 throat servo), `cad/gears/GEARMAP.md` (1 escapement servo), `origin/w15-ribcage:RIBCAGE.md` (1 micro servo for BOTH ribcage + takeover clamp), and `firmware/human_on_display/hal.h` (13 channels):

| PCA Ch | Firmware Enum (`hal.h`) | Physical Mechanism | Recommended Servo | Power Bank | Status / Reconciliation |
|---:|---|---|---|---|---|
| **0** | `SERVO_DOM_PAN` | Dominant eye pan | Feetech FS90MG | Buck A (5.5 V) | Match (W7 + W10) |
| **1** | `SERVO_DOM_TILT` | Dominant eye tilt | Feetech FS90MG | Buck A (5.5 V) | Match (W7 + W10) |
| **2** | `SERVO_DOM_LIDS` | Dominant eye eyelids (1-servo dual horn) | Feetech FS90MG | Buck A (5.5 V) | Match (W7 + W10) |
| **3** | `SERVO_REV4_PAN` | REV4 cloudy eye pan | Feetech FS90MG | Buck A (5.5 V) | Match (W7 + W10) |
| **4** | `SERVO_REV4_TILT` | REV4 cloudy eye tilt | Feetech FS90MG | Buck A (5.5 V) | Match (W7 + W10) |
| **5** | `SERVO_CROSSED_PAN` | Crossed-out eye pan | Feetech FS90MG | Buck A (5.5 V) | Match (W7 + W10) |
| **6** | `SERVO_CROSSED_TILT` | Crossed-out eye tilt | Feetech FS90MG | Buck A (5.5 V) | Match (W7 + W10) |
| **7** | `SERVO_TRAPPED_PAN` | Trapped eye pan-only | Feetech FS90MG | Buck A (5.5 V) | Match (W7 + W10) |
| **8** | `SERVO_HIDDEN_REVEAL` | Hidden eye rotate-out swing arm | Feetech FS90MG / SG90 | Buck A (5.5 V) | Match (W7 + W10) |
| **9** | `SERVO_HIDDEN_PAN` | *Unused by W7 (fixed gaze)* — leave unwired in current firmware | — *(future: FS90MG)* | Buck B (6.0 V) | Firmware drives Ch 9 as hidden-eye pan; do **not** wire Heart Beat Pusher here until `triggerHeartBeat()` is updated |
| **10** | `SERVO_RIBCAGE` | W15 Ribcage + Takeover Clamp (2-stage cam) | **Feetech FS90MG** (replaces MG996R!) | Buck B (6.0 V) | W15 peak torque is 0.03 kg·cm; saves A$8.66 & MG996R stall spike |
| **11** | `SERVO_THROAT` | W9 Throat strain eccentric cam (`B07`) | Feetech FS90MG | Buck B (6.0 V) | Match (W9 + W10) |
| **12** | `SERVO_CLAMP_ALT` | Optional separate takeover clamp (*unused when `separate_takeover_clamp=false`*) | — *(future: FS90MG)* | Buck B (6.0 V) | Firmware reserves Ch 12 for optional takeover clamp; do **not** wire W5 Escapement here until `triggerHeartBeat()` is updated |
| **13–15** | *(Spare)* | Optional dim cavity backlight PWM / future | — | — | 3 spare channels |

> **Heartbeat & Escapement Actuation (`triggerHeartBeat()`):** Current firmware drives heartbeat/escapement ticks via **`HEART_PULSE_PIN` (`GPIO 16`)** (45–90 ms digital pulse for a solenoid/driver), **not** PCA9685 Ch 9 or Ch 12. To use 9g servos on Ch 9 (Heart Beat Pusher) and Ch 12 (W5 Escapement) instead of `GPIO 16`, update `triggerHeartBeat()` in `hal_esp32.h` / `behaviour.h` to pulse those PCA9685 channels (keeping `separate_takeover_clamp=false` and disabling hidden-eye pan).

**Total active servos:** **11× 9g micro servos** on current firmware (`9` eyes + `1` ribcage/takeover + `1` throat), expandable to **13× 9g** once `triggerHeartBeat()` drives Ch 9 & Ch 12. **Zero MG996R required** (per W15 cam math), which cuts peak servo-rail current by ~1.5 A!

---

## 5. Power Budget & Buck Converter Allocation

**PSU:** Mean Well **GST60A12-P1M** (`12 V, 5.0 A, 60 W`, external fanless brick — **verify RCM mark on physical label before purchase**). Protected by **5 A blade fuse** + **16 A illuminated rocker kill switch** in the 12 V+ entry line.

| Rail / Buck | Module | Output V | Loads | Calm (W) | Tense (W) | Managed Peak (W) | Bulk Cap |
|---|---|---:|---|---:|---:|---:|---|
| **12 V Direct** | WAGO bus | 12.0 V | 4× Gear/Lung motors (under-volted PWM) + 1× Peristaltic pump | 3.0 | 8.5 | 14.0 | 470 µF @ TB6612 VM |
| **Buck A** | XL4015 #1 | **5.5 V** | PCA9685 Bank A: 9× Eye micro servos (Ch 0–8) | 1.5 | 5.0 | 10.0 | **2200 µF ≥10 V low-ESR** |
| **Buck B** | XL4015 #2 | **6.0 V** | PCA9685 Bank B: 4× Utility micro servos (Ch 9–12: heart, ribcage, throat, escapement) | 1.0 | 3.5 | 7.0 | **2200 µF ≥10 V low-ESR** |
| **Buck C** | XL4015 #3 | **5.1 V** | ESP32-S3-DevKitC-1 (via Schottky to 5V pin; its 3V3 regulator powers PCA9685 `VCC` <10 mA), HLK-LD2450 radar (≤200 mA), status LED | 1.5 | 1.8 | 2.5 | 470 µF @ 5 V bus |
| **Conversion Losses** | ~12% on Bucks A–C | — | Thermal dissipation inside 30 mm rear cavity | 0.5 | 1.4 | 2.6 | Mount bucks on PETG standoffs |
| **TOTAL** | — | — | **All subsystems active** | **7.5 W** | **20.2 W** | **36.1 W** | **40% headroom vs 60 W PSU** |

### Power Safety & Quietness Rules
1. **Split PCA9685 V+ Rail**: Cut or bypass the PCA9685 V+ trace between Ch 8 and Ch 9 (or power Ch 9–12 servo red wires directly from Buck B's WAGO bus while keeping signal+GND on PCA9685) so Bank A and Bank B never sag each other.
2. **W22 High-Side P-MOSFET Servo Kill (`GPIO 47`)**: Wire a logic-level P-channel MOSFET (e.g., IRF9540N / AO3401A / high-side switch module, driven via an NPN/2N2222 inverter from `GPIO 47`) between Buck A/B outputs and the servo V+ rails. Guarantees **0 dB / 0 mA** during `DEEP_IDLE` or sleep hours even if a servo batch ignores `pulse_us = 0` auto-detach.
3. **USB + External 5 V Back-Feed Protection**: Insert a **1N5819 / SS14 Schottky diode** in series between Buck C (`5.1 V`) and ESP32-S3 `5V` pin so plugging in USB-C for Serial CLI tuning never back-feeds Buck C.
4. **Pre-Set XL4015 Trim Pots**: Set Buck A = `5.50 V`, Buck B = `6.00 V`, Buck C = `5.10 V` with a multimeter **before** connecting any load, then lock each potentiometer with a drop of hot glue or nail polish.
5. **PCA9685 Logic `VCC` = 3.3 V Only**: Power PCA9685 `VCC` from the ESP32-S3 `3V3` output (never Buck C `5.1 V`). Breakout boards pull `SDA`/`SCL` up to `VCC`, so 5 V on `VCC` overvolts ESP32-S3 `GPIO 8/9`.
6. **Firmware Staggering**: Never accelerate more than 4 servos within the same 50 ms window; keep `motor_max_duty <= 0.72` (default in `config.h`) for acoustic quietness and thermal margin.
