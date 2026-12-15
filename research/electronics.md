
# HUMAN ON DISPLAY: Electronics + Sensing Research Pack

**Evidence date:** all listings were checked in a browser on **2026-12-16 (AEST)**. Prices are AUD inc GST unless noted. Anything I could not confirm on a live page is marked **UNVERIFIED**.

**Budget warning first:** the recommended electronics BOM comes to **A$319.24** before shipping and before the pump. With the pump it is **A$339.89**. That uses almost the whole A$200–350 build budget. The lean path in §8 brings it to about **A$215–270**. The orchestrator has to make a call on this; see §8.

---

## 0. Decisions at a glance

| Area | Recommendation | Fallback / alternative |
|---|---|---|
| Radar (X/Y + distance) | **Ai-Thinker Rd-03D** (Core Electronics, A$17.25, in stock) | **Hi-Link HLK-LD2450** (eBay AU, A$19.99, VIC stock) |
| Microcontroller | **Raspberry Pi Pico 2 WH** (RP2350, Core, A$14.30, in stock) | ESP32-S3-DevKitC-1 N16R8 (eBay AU, A$19.99) |
| Servo control | **PCA9685 16-channel I2C board** | Direct GPIO (not recommended at 14 servos) |
| Servos | **Feetech FS90MG** metal-gear micro ×13 + **MG996R** ×1 for the ribcage | MG90S (eBay AU A$5.95), Adafruit MG90D (A$19.50) for the dominant eye |
| Gear motors | **GA12-N20 12 V 30 rpm metal gear** ×3 | JGA25-370 12 V (25 mm class) for the heaviest train |
| Motor driver | **Pololu TB6612FNG** ×2 (4 channels: 3 motors + pump) | DRV8871 (one channel, for a larger pump only) |
| Power | **12 V main**, local buck converters to 6 V (servos) and 5 V (logic) | 5 V-only architecture (rejected; see §5) |
| PSU | **Mean Well GST60A12-P1M 12 V 5 A 60 W** (Core, A$46.05) plus IEC lead | Altronics M8941 12 V 7.5 A plugpack (A$69.95, RCM UNVERIFIED) |
| Kill switch | Rocker switch (16 A at 12 V) in the 12 V+ line after a 5 A fuse. Firmware defaults to motors off. | Mushroom e-stop (A$9.56), optional |

---

## 1. mmWave radar for person position

### 1.1 What the job needs
The piece needs each person's **X/Y position and distance** in front of the wall, so the eyes can converge on them and fear can scale with approach distance. Presence-only sensors are not enough. That rules out most cheap "human presence" modules (LD2410-class, C4001, S3KM1110), even though they are cheap and in stock.

### 1.2 Comparison table

| Module | Band | Output | Interface / supply | Range / field of view | Multi-person | Price + AU availability | URL |
|---|---|---|---|---|---|---|---|
| **Ai-Thinker Rd-03D** | 24 GHz | **X/Y coordinates**, distance, speed | UART **256000 baud**, **5 V supply (up to 200 mA)**, **3.3 V logic** | **8 m max**; range resolution 0.75 m; range accuracy 0.15 m. Angle not on the listing: **UNVERIFIED** | Core lists it as a "Multi-Human Position Sensor". Target count (commonly 3): **UNVERIFIED** | **A$17.25, in stock** (Core; 5+ at A$15.36 ex GST) | https://core-electronics.com.au/mmwave-sensor-rd03d-presence-detection-sensor.html |
| **Hi-Link HLK-LD2450** | 24 GHz | Moving-target tracking: distance, angle, speed (X/Y) | UART, 256000 baud (ESPHome docs). Supply voltage: **UNVERIFIED this pass** | **6 m**, azimuth **±60°**, pitch **±35°** (Hi-Link official) | Up to 3 targets (Reddit reports; ESPHome exposes per-target data) | **A$19.99, 5 available**, Altona North VIC (eBay AU seller pico_sort, 5 feedback). Postage **UNVERIFIED**. Hi-Link direct US$4.46-ish + shipping: **UNVERIFIED** for AU | https://www.ebay.com.au/itm/366816577267 · official: https://www.hlktech.net/index.php?id=1157 |
| Hi-Link LD2450S | 24 GHz | Moving-target tracking | UART | **8 m**, azimuth **±70°**, elevation **±30°**, 15×40 mm | UNVERIFIED | Hi-Link $6.11 (currency/shipping UNVERIFIED). **No AU listing found** | https://www.hlktech.net/index.php?id=1640 |
| Hi-Link LD2454 | 24 GHz | Multi-target trajectory tracking | UART | **8 m**, ±60° / ±30°, 34×15 mm | "Multi-target" (count UNVERIFIED) | Hi-Link $4.15. **No AU listing found** | https://www.hlktech.net/index.php?id=1540 |
| Hi-Link LD6003D | 60 GHz | **X/Y for up to 4 people**, moving + still | UART | **6 m**, 60° horizontal / 30° elevation (as worded on Hi-Link) | **4** | Hi-Link $11.60. **No AU listing found** | https://www.hlktech.net/index.php?id=1554 |
| Hi-Link LD2451 / LD2452 | 24 GHz | Specs not retrieved. LD2451 appears to be vehicle-oriented: **UNVERIFIED** | UNVERIFIED | UNVERIFIED | UNVERIFIED | Not found in AU retail | n/a |
| DFRobot **C1001** (SEN0623) | 60 GHz | Fall detection, sleep and breathing, posture via point cloud. **X/Y coordinate output not documented on the listing (UNVERIFIED)** | UART (Arduino/ESP32/micro:bit) | 11 m (per title) | UNVERIFIED | **A$51.00, in stock** (Core) | https://core-electronics.com.au/c1001-60ghz-mmwave-fall-detection-sensor-arduino-esp32-microbit.html |
| Seeed 24 GHz mmWave for XIAO | 24 GHz | **Static presence only** | XIAO expansion board | UNVERIFIED | No | A$9.70. Page showed both "In stock" and "Out of stock" text, so treat as **UNVERIFIED** | https://core-electronics.com.au/24ghz-mmwave-sensor-for-xiao.html |
| DFRobot C4001 (12 m / 25 m) | 24 GHz | Presence, distance, speed. **No X/Y** | I2C/UART | 12 m / 25 m | No | A$21.08 / A$23.08, in stock (Core search) | Core search results |
| DFRobot 24 GHz 6 m presence | 24 GHz | Presence only | UART | 6 m | No | A$15.67, in stock (Core search) | Core search results |
| Waveshare S3KM1110 | 24 GHz | Micro-motion presence | UART | UNVERIFIED | No | A$4.70, in stock (Core search) | Core search results |

### 1.3 How reliable is position tracking in practice?
- **Reddit (LD2450):** users report tracking **up to three targets at once, as long as targets don't overlap or block each other**. Others report trouble from bad mounting, missing calibration and noisy power. Search: https://www.reddit.com/search/?q=ld2450+position+tracking
- **Home Assistant community:** one user's sensor misbehaved because it was pointed at the ceiling. After correct mounting and calibration they reported about **seven months of good tracking**. That is one anecdote, not a guarantee.
- **ESPHome** has maintained components for **both** the LD2450 (https://esphome.io/components/sensor/ld2450/) and the RD-03D (https://esphome.io/components/sensor/rd03d/).
  - The LD2450 docs describe it as tracking "(moving) targets". They require firmware **V2.02.23090617 or later**, updated through the HLKRadarTool app.
  - They recommend a **hardware UART** for the 256000 baud stream.
  - They expose `has_still_target` and a configurable `link_timeout` (default 5 s) for detecting a radar that has gone silent.
- **Core Electronics** has Rd-03D tutorials for the **Pico**, Raspberry Pi and Arduino: https://core-electronics.com.au/guides/how-to-add-mmwave-radar-to-a-pico-to-detect-and-track-humans/. The guide notes the sensor must be **stationary**, which suits a wall piece.
- **Honest gap:** I found no measured accuracy data for a person **standing still** at 0.5–2 m in front of a wall. Both modules are built around motion tracking. **Plan for dropouts:** the firmware should hold the last known position and let it decay over 5–10 s. Artistically this works: the eyes keep staring at where you were.

### 1.4 Recommendation
- **Primary: Rd-03D.** It is in stock domestically at the same supplier as most of the BOM (one shipping charge), the listing gives verified X/Y, 8 m and accuracy specs, there is a Core Pico tutorial, and ESPHome supports it.
- **Fallback: HLK-LD2450.** It has the larger community track record specifically for **position** tracking, a config and visualisation app (HLKRadarTool), and an AU eBay seller.
- Both use **5 V power, 3.3 V UART at 256000 baud** and the same 4-wire hookup. Whether their frame formats are compatible is **UNVERIFIED**, so write the parser behind a small `radar_read() → [(x_mm, y_mm, v)]` interface.
- **Advice:** buy both (about A$37) and bench-test with the real cover material in place before committing. Mount the radar at the **front face, not behind metal gears or the ribcage**. Thin PLA or fabric in front is generally tolerated by 24 GHz radar but is **UNVERIFIED for your exact cover; test it**. Mount it level, roughly at chest height of a viewer.

---

## 2. Microcontroller

### 2.1 Load to coordinate
- 13–14 servos (via PCA9685)
- 3 DC gear motors + 1 peristaltic pump: 4 H-bridge channels, about 12 pins, quiet PWM at 20 kHz or above
- One radar UART at 256000 baud
- LED accents
- 3 ADC inputs: 12 V rail monitor, servo rail monitor, leak sensor
- Test button, I2C, and a software kill output

### 2.2 Comparison

| Option | Hardware UARTs | PWM / timers | RAM | Wireless for tuning | AU listing | Verdict |
|---|---|---|---|---|---|---|
| Arduino Uno-class (ATmega328P) | 1, shared with USB | 6 PWM pins | 2 KB | No | Not priced (not recommended) | **Reject.** A 256000 baud radar stream needs a hardware UART (ESPHome says so explicitly), and the Uno's only UART is the USB one. 2 KB RAM is tight for a 6-state machine plus filtering. |
| **Raspberry Pi Pico 2 WH (RP2350)** | **2** | **16 controllable PWM channels**, PIO | **520 KB SRAM**, 4 MB flash | Wi-Fi + BT 5.2 | **A$14.30, in stock**, Core | **Recommended.** Cheapest verified in-stock option. Core Rd-03D Pico guide. 26 GPIO is plenty because the PCA9685 handles the servos. 3.3 V logic matches the radar. |
| ESP32-S3-DevKitC-1 | 3 | LEDC PWM + MCPWM | 512 KB + PSRAM | Wi-Fi + BLE | Adafruit N8R8 at Core A$45.20, **out of stock**. Generic N16R8 on eBay AU A$19.99, 9 available, Bentleigh East VIC | Good alternative if the team wants ESPHome/YAML or an over-Wi-Fi tuning dashboard. More boot-strap-pin pitfalls for a beginner. |

**Recommendation: Raspberry Pi Pico 2 WH, A$14.30, Core Electronics:** https://core-electronics.com.au/raspberry-pi-pico-2-wh-with-headers.html. MicroPython (Core guide) or Arduino-Pico both work. Use Wi-Fi only for an optional tuning page; the artwork must run fully offline.

---

## 3. Servo control and servo choice

### 3.1 PCA9685 vs direct GPIO
Direct GPIO could drive 14 servos on a Pico, but it would use most of the PWM slices that the quiet 20 kHz motor PWM needs.

A **PCA9685** gives 16 channels of 12-bit PWM over **two I2C pins**. Its **OE pin** disables every servo output at once, which is the cleanest software kill. It also has spare channels for LED dimming.

- Adafruit original: **A$26.80, in stock**, Core: https://core-electronics.com.au/adafruit-16-channel-12-bit-pwm-servo-driver-i2c-interface-pca9685.html
- Clone: **A$11.40** (eBay AU auscomtech, 99.8% positive, 7.1K feedback): https://www.ebay.com.au/itm/273712597483. Postage **UNVERIFIED**. Cheapest seen: A$5.20 + A$3.70 delivery (ajmcvoss): https://www.ebay.com.au/itm/287051935274

**Community jitter evidence:**
- r/adafruit, "PCA9685 annoying jitter sound": users fixed jitter by **upgrading bulk capacitance well beyond the stock 1000 µF** with many servos. https://www.reddit.com/r/adafruit/comments/1senbhp/pca9685_annoying_jitter_sound/
- r/robotics, "Servos jittering": advice was to **share ground** between MCU and servos, check the actual PWM frequency and pulse range, and **add capacitance** for current spikes. https://www.reddit.com/r/robotics/comments/1uav2ja/servos_jittering/

**Rule:** at least one large low-ESR capacitor (1000–2200 µF, 10 V or higher) per servo power bank, right at the servo header. Price **UNVERIFIED**.

### 3.2 Servo types

| Servo | Gears | Specs (verified where listed) | AU price | Noise / reliability notes |
|---|---|---|---|---|
| SG90 | Plastic | 4.8–6 V (typical, **UNVERIFIED**) | **UNVERIFIED** | Plastic gears strip and develop backlash. Fine for the hidden eye, poor for the dominant eye. |
| MG90S | Metal | Clone quality varies | **A$5.95 "AUS STOCK"** (eBay): https://www.ebay.com.au/itm/255533815682. Others A$10.35–10.89 | Same form factor as SG90. Quality lottery. |
| **Feetech FS90MG** | Metal | **4.8–6 V, 2.2 kg·cm peak / 0.7 kg·cm continuous, 800 mA stall, 180°, 22.5×12.1×26.7 mm, 13 g** | **A$7.40, in stock**, Core (6+ at A$6.19 ex GST ≈ **A$6.81 inc**): https://core-electronics.com.au/feetech-2-2kg-micro-servo.html | Named brand with a datasheet, local returns. **Default choice.** |
| Adafruit MG90D | Metal | 4.8–6 V, 0.08–0.1 s/60°, 13.4 g | **A$19.50, in stock**, Core: https://core-electronics.com.au/micro-servo-high-torque-metal-gear.html | Optional upgrade for the dominant eye. Being quieter is **plausible but UNVERIFIED**. |
| EMAX ES08MA II | Metal | UNVERIFIED | A$9.99 to about A$18.89 (eBay search): https://www.ebay.com.au/sch/i.html?_nkw=emax+es08ma&LH_PrefLoc=1 | RC-grade alternative. No noise measurements found. |
| MG996R | Metal | **9 kg·cm at 4.8 V / 11 kg·cm at 6 V, 0.19/0.18 s/60°, 5 µs dead band** | **A$8.66, lead time** (not in stock), Core: https://core-electronics.com.au/mg996r-metal-gear-servo-11-kg-cm.html | Only for the **ribcage tighten**, which moves rarely. Louder and higher current (stall current **UNVERIFIED**). Gets its own power bank. |

### 3.3 What the community says about servo noise
From Reddit search results (individual thread URLs not captured):
- *"I have never found a 'quiet' servo."*
- *"gearboxes inside make a LOT of noise."*
- *"Stepper Motors when paired with a Silent Driver like one of the Trinamics can be quite quiet."*

**Quiet strategy, in order of payoff.** Proven = standard practice. Plausible = untested here.
1. **Slow, eased motion** (S-curve or ease-in-out over 300–1500 ms). This cuts gear whine and motor current. *Proven.*
2. **Stop the PWM signal when holding** (PCA9685 channel full-off). This kills holding buzz and jitter. Use it on the eyes, eyelid and hidden eye, where friction holds position; not on loaded servos. *Proven technique; artistically it also produces a "limp" fault state.*
3. **Decouple servos from the MDF board** with TPU grommets or foam tape. Never clamp the servo body hard against a large panel, because the board becomes a speaker (see the N20 report in §4). *Plausible.*
4. **Run servos at 5.5 V rather than 6 V.** Slightly slower and lower current. *Plausible.*
5. **Prefer analog over digital servos for quiet holding.** Common community belief; **UNVERIFIED** with measurements.
6. **Grease gears** (white lithium or PTFE). Reddit suggestion, *plausible*.

### 3.4 Channel allocation (PCA9685 @ 0x40)

| Ch | Function | Servo |
|---|---|---|
| 0, 1, 2 | Dominant eye pan / tilt / eyelid | FS90MG (MG90D optional) |
| 3, 4 | REV4 eye pan / tilt (laggy, jerky in firmware) | FS90MG |
| 5, 6 | Crossed-out eye pan / tilt (+3–5° offset in firmware) | FS90MG |
| 7 | Trapped eye, single axis, limited range | FS90MG |
| 8 | Hidden eye peek slide | FS90MG |
| 9 | Heart beat pusher / cam | FS90MG |
| 10 | Escapement / ratchet pawl tick | FS90MG |
| 11 | Takeover clamp | FS90MG |
| 12 | Cam-tapper / twitch cable | FS90MG |
| 13 | Ribcage tighten | **MG996R** (separate 6 V bank) |
| 14, 15 | Spare, or LED PWM via logic MOSFET | n/a |

That is 13 micro servos + 1 MG996R.

---

## 4. DC gear motors and drivers

### 4.1 Motor classes

| Class | Typical | AU listing | Noise evidence |
|---|---|---|---|
| **N20 (GA12-N20) metal gear** | 12×10 mm, many ratios | **GA12-N20 12 V 30 rpm, A$17.95**, >10 available, Revesby (Phipps Electronics, 99.8%, 10.4K feedback): https://www.ebay.com.au/itm/285992220789. The 50 rpm version is the same price: https://www.ebay.com.au/itm/285992220254. Postage showed A$17.00 but the browser was geolocated outside AU, so **domestic postage is UNVERIFIED**. Generic N20 listings A$13.45–17.95: https://www.ebay.com.au/sch/i.html?_nkw=n20+gear+motor&LH_PrefLoc=1 | r/3Dprinting "Noisy N20 DC motors": tolerable on the bench but **"ridiculous (50dB+)" once mounted in a print, because the print acts as a speaker**. The fix that worked: grip the motor only near the shaft and at the end cap, loosen tolerances, use fins instead of a full sleeve. https://www.reddit.com/r/3Dprinting/comments/1v5t7do/noisy_n20_dc_motors/ |
| Pololu-style micro metal gearmotor | 50:1, **260 rpm at 6 V, 55 mA rated, 350 mA stall** | **A$11.04, in stock**, Core: https://core-electronics.com.au/micro-metal-gearmotor-50-1.html | Too fast for 6–30 rpm gear trains without extra reduction. 6 V means another rail. |
| 25 mm (JGA25-370, 12 V) | More torque, larger | A$10.44–28.14, often + A$6.59 delivery: https://www.ebay.com.au/sch/i.html?_nkw=jga25-370+12v&LH_PrefLoc=1 | No measured dB found. Larger, lower-pitched gearbox; *plausibly* quieter per unit of torque. 25 mm diameter fits a 30 mm cavity with only about 5 mm to spare. |
| TT (yellow plastic) | 3–6 V, plastic gearbox | Not priced (not recommended) | Known for plastic gearbox slop and whine; general community reputation, **UNVERIFIED** measurement. Reject for a quiet piece. |

**Recommendation:** **3× GA12-N20 12 V 30 rpm**.
- **M1, lung crank/bellows:** 30 rpm at full speed is about 30 breaths/min (tense); calm is about 10–15 at partial PWM.
- **M2, main gear train.**
- **M3, secondary train** (races or stalls on cue).
- Mount each in a **TPU sleeve clamped only at the gearbox face and end cap**.
- Use the 25 mm JGA25-370 only if the 60-gear PLA field binds under an N20.
- Low-PWM starting torque at 30 rpm is **UNVERIFIED**; test calm-speed reliability on the bench.

### 4.2 Drivers

| Driver | Specs (verified) | Price | Verdict |
|---|---|---|---|
| **Pololu TB6612FNG** | Dual H-bridge, **4.5–13.5 V motor supply, 1 A continuous / 3 A peak per channel**, MOSFET, STBY pin | **A$8.25, in stock**, Core: https://core-electronics.com.au/tb6612fng-dual-motor-driver-carrier.html | **Recommended, ×2.** 4 channels cover 3 N20s + pump. Run PWM at **20–25 kHz** so the motor whine is above hearing. TB6612's 100 kHz maximum PWM is **UNVERIFIED this pass**. |
| Adafruit DRV8871 | Single channel, **6.5–45 V, 3.6 A peak**, current limit, thermal/OC/UV protection | **A$13.80, in stock**, Core: https://core-electronics.com.au/adafruit-drv8871-dc-motor-driver-breakout-board-3-6a-max.html | Only needed if the circulation worker picks a pump over 1 A. |
| Makerverse 2-ch | **1.6 A continuous / 2 A max, 3–16 V**, 3.3/5 V logic | **A$6.60, in stock**, Core: https://core-electronics.com.au/makerverse-motor-driver-2-channel.html | Cheaper alternative. PWM frequency limit **UNVERIFIED**. |
| L298N | Bipolar, old design | Not priced | **Reject.** Core's TB6612 page cites the MOSFET efficiency advantage over L298N. The L298N's voltage drop wastes power as heat in a sealed 30 mm cavity. |

---

## 5. Power architecture

### 5.1 12 V vs 5 V

| | All-5 V | **12 V main + local bucks (recommended)** |
|---|---|---|
| Pump | Core pump is 12 V; would need a different pump | Native 12 V |
| N20s | Would need 6 V versions | Native 12 V, slow 30 rpm variant |
| Distribution current across a 914 mm board | About 2.4× higher, so more voltage drop and brownout jitter | Lower current; regulate locally near each servo bank |
| PSU options | 5 V 10 A bricks, fewer certified options found | Mean Well 12 V 5 A plugpack in stock |
| Servo isolation | Servo spikes share a rail with logic | Separate bucks: servo spikes can't reset the MCU |

### 5.2 PSU options

| PSU | Specs | Price | RCM evidence | URL |
|---|---|---|---|---|
| **Mean Well GST60A12-P1M** | **12 V 5 A 60 W**, universal AC input, **IEC C14 inlet, Class I (earthed)**, short-circuit / overload / overvoltage protection, fanless, **LPS**, efficiency level VI, no-load <0.075 W, 3-year warranty. Fixed 2.5 mm plug ("will still fit a 2.1 mm quite well" per Core) | **A$46.05, in stock** | **RCM mark not shown on the listing: UNVERIFIED.** Check the unit label and the national ERAC/EESS certification database before buying. | https://core-electronics.com.au/12v-5a-switching-power-supply-45158.html |
| + 2 m IEC C13 mains lead (AU 3-pin) | 10 A, "Energy authority approved" | **A$10.20, in stock** | Listing says approved | https://core-electronics.com.au/2m-iec-c13-10a-3-pin-black-appliance-mains-lead.html |
| Altronics M8941 12 V 7.5 A plugpack | Fixed 2.1 mm plug | A$69.95 (search result) | **UNVERIFIED**; direct product URL 404'd | Altronics site search |
| Altronics M8405A Mean Well MDR-60-12 | DIN-rail 12 V 5 A | A$73.50 | **UNVERIFIED** | **Reject**: needs hard-wired mains. In Queensland, mains wiring is licensed-electrician work; it is outside a beginner's scope. |
| Laptop-style 19–20 V brick (salvaged or owned) | n/a | n/a | Many carry RCM. Check the label. | Would need a 12 V buck as well. Only worth it if already owned with a visible RCM mark. |

### 5.3 Buck converters
- **XL4015 adjustable 5 A / 75 W module**: 4–38 V in, 1.25–36 V out, 62×26×12 mm. **A$2.40, in stock**, Core: https://core-electronics.com.au/dc-dc-adjustable-step-down-module-5a-75w.html. Use **×3**:
  - **Buck A, 5.5 V:** eye servos (ch 0–8), about 2 A peak in practice.
  - **Buck B, 6.0 V:** heart, escapement, clamp, tapper + **MG996R**.
  - **Buck C, 5.1 V:** Pico (VSYS), radar (5 V, up to 200 mA), LEDs.
- Running cheap XL4015s at a continuous 5 A without a heatsink is commonly discouraged; that limit is **UNVERIFIED**. The budget below keeps each under about 2.5 A average.
- Turn the trim pot to the target voltage **before** connecting loads, then glue it.
- Premium alternative: Pololu D36V50F6 (6 V 5.5 A), **A$57.25, lead time**: https://core-electronics.com.au/pololu-6v-5-5a-step-down-voltage-regulator-d36v50f6.html. Not justified on this budget.

### 5.4 Power budget
Rows marked "est." are engineering estimates, not measurements.

| Subsystem | Calm (W) | Tense (W) | Managed peak (W) | Basis |
|---|---|---|---|---|
| 9 eye servos (5.5 V) | 1.5 | 5 | 10 | est.: 2–4 moving at once at about 0.2–0.4 A; idle servos PWM-off. FS90MG stall 0.8 A (verified) |
| 4 utility micro servos (6 V) | 1 | 3 | 6 | est. |
| MG996R ribcage (6 V) | 0.1 | 3 | 9 | est.: stall current UNVERIFIED; rare, brief moves |
| 3× N20 12 V | 1.5 | 3.5 | 6 | est.: datasheet current UNVERIFIED |
| Peristaltic pump 12 V | 1.5 | 3 | 4 | Current **UNVERIFIED**; spec only says 12 V, 3/5 mm tubing, 19–100 mL/min |
| Pico 2 W + radar + PCA9685 | 1.3 | 1.5 | 1.8 | Radar ≤1 W (5 V × 200 mA verified); rest est. |
| LED accents | 0.5 | 1 | 2 | est. |
| Buck losses (about 12%) | 0.9 | 2.4 | 4.6 | est. |
| **Total** | **≈8.3** | **≈22.4** | **≈43.4** | |
| **Headroom vs 60 W** | 86% | 63% | **28%** | |

The firmware **must stagger servo starts** (no more than 4 servos accelerating in the same 50 ms window). Worst-case simultaneous stall of everything (13 × 0.8 A × 5.5 V + MG996R + motors) would be about 70 W or more. The 5 A fuse and the PSU's overload protection cover that case.

---

## 6. Architecture

### 6.1 Block diagram

```
 AU wall GPO (switched) ──► 2 m IEC lead ──► Mean Well GST60A12 12V 5A brick
                                             (sits OUTSIDE the frame, on the floor/behind)
                                                   │ 2.5mm DC plug
                       ┌───────────────────────────┴───────────────── frame side wall ──┐
                       │  [Panel DC jack] ─► [5A blade FUSE] ─► [ROCKER SW 16A@12V] ────┤ ONE OFF SWITCH
                       └────────────────────────────┬──────────────────────────────────┘
                                                    │ 12V+  (18 AWG)   GND (18 AWG)
                                       ┌────────────┴──── WAGO 221 12V bus / GND bus ──────────┐
                                       │                         │                  │         │
                               ┌───────┴──────┐          ┌───────┴──────┐   ┌───────┴──────┐  │
                               │ BUCK A 5.5V  │          │ BUCK B 6.0V  │   │ BUCK C 5.1V  │  │
                               │ eye servos   │          │ util+MG996R  │   │ logic+radar  │  │
                               └──────┬───────┘          └──────┬───────┘   └──┬───────┬───┘  │
                         2200µF ══════╡             2200µF ═════╡              │       │      │
                                      ▼ V+ (split)              ▼              │       │      │
                ┌──────────────── PCA9685 (0x40)  V+ terminal ──────────┐      │       │      │
                │ ch0-8 eyes (bank A) │ ch9-13 util+MG996R (bank B)     │      │       │      │
                │ OE ◄── GP10 (pull-up = outputs OFF at boot)           │      │       │      │
                └───▲────────────────────────────────────────────────────┘      │       │      │
                    │ I2C SDA GP8 / SCL GP9, 3V3                                  │       │      │
             ┌──────┴────────────────────────────────────┐   VSYS ◄─────────────┘       │      │
             │        RASPBERRY PI PICO 2 WH             │                              │      │
             │  UART1 GP4 TX ─► radar RX                 │   5V ─► Rd-03D / LD2450 ◄────┘      │
             │  UART1 GP5 RX ◄─ radar TX (3.3V logic)    │                                     │
             │  GP12-17 ─► TB6612 #1 (M1 lungs, M2 main) │◄── VM 12V ──────────────────────────┤
             │  GP18-22,11 ─► TB6612 #2 (M3 2nd, PUMP)   │◄── VM 12V ──────────────────────────┘
             │  GP6 ─► STBY both (pull-down = OFF)       │
             │  GP2 ─► LED data   GP3 ◄─ TEST button      │
             │  GP26 ADC ◄─ 12V divider  GP28 ◄─ servo V  │
             │  GP27 ADC ◄─ LEAK strips in pump drip tray │
             └───────────────────────────────────────────┘
   ALL GROUNDS COMMON (star point at the WAGO GND bus). Fluid zone (pump + tray) mounted BELOW all electronics.
```

### 6.2 Pin assignment (Pico 2 WH)

| Pico pin | Function | Notes |
|---|---|---|
| GP0 / GP1 | UART0 spare / debug | USB serial is the normal debug path |
| **GP4 / GP5** | **UART1 TX / RX → radar** | 256000 baud, 8N1 |
| GP2 | LED accent data / PWM | 330 Ω series resistor |
| GP3 | Test-mode button to GND | Internal pull-up; long press = subsystem test menu |
| GP6 | TB6612 STBY (both boards) | **10 kΩ pull-down**: motors off unless firmware is alive |
| GP7 | Spare (optional e-stop sense) | |
| **GP8 / GP9** | **I2C0 SDA / SCL → PCA9685** | 400 kHz. Keep under about 30 cm, or slow it to 100 kHz |
| GP10 | PCA9685 OE | **10 kΩ pull-up to 3V3**: servos disabled at boot or on crash |
| GP11 | TB6612 #2 BIN2 | Pump runs one direction |
| GP12 / 13 / 14 | TB6612 #1 PWMA / AIN1 / AIN2 | M1 lungs; PWM slice 6A |
| GP15 / 16 / 17 | TB6612 #1 PWMB / BIN1 / BIN2 | M2 main train; slice 7B |
| GP18 / 19 / 20 | TB6612 #2 PWMA / AIN1 / AIN2 | M3 secondary; slice 1A |
| GP21 / 22 | TB6612 #2 PWMB / BIN1 | Pump; slice 2B |
| GP26 (ADC0) | 12 V monitor | 47 kΩ / 10 kΩ divider (12 V → about 2.1 V) |
| GP27 (ADC1) | Leak sensor | Two copper-tape strips in the drip tray, 100 kΩ pull-up |
| GP28 (ADC2) | Servo rail monitor | 10 kΩ / 10 kΩ divider |
| VSYS | 5.1 V from Buck C | Add a Schottky diode if USB will be plugged in at the same time (Pico datasheet practice); diode part **UNVERIFIED** |

### 6.3 Behaviour safety: simulated malfunction vs real faults
- **Artistic glitches** (gear stall, REV4 lag, uneven recovery, takeover metronome) are **scripted, bounded and labelled ART** in the serial log. They never exceed the normal speed or current envelope.
- **Real faults force SAFE mode:** pump off, motors STBY low, PCA9685 OE high (eyes go limp), and a **rear-cavity status LED blink code**. Triggers:

| Code | Trigger |
|---|---|
| 1 | Radar link lost for more than 5 s (mirrors ESPHome's `link_timeout` idea) |
| 2 | 12 V rail below 11.0 V |
| 3 | Servo rail below 5.0 V |
| 4 | Leak strips wet |
| 5 | Watchdog reset |

- A radar fault alone may fall back to **idle** behaviour, with motion but no tracking, instead of full SAFE. **Leak and undervoltage always go to full SAFE.**
- **Test modes (GP3 menu):** radar coordinate print, each servo slow-swept alone, each motor at 30% and then 100%, pump prime, LED test, and a "burn-in" loop of the full state machine.

### 6.4 Connector strategy
- **Power:** WAGO 221-415 lever connectors (A$1.95, in stock): https://core-electronics.com.au/wago-snap-action-solderless-connection-5-conductor-221-415.html. Use 4: 12 V bus, GND bus, 6 V bank, 5.5 V bank.
  - 18 AWG (about 0.8 mm²) for 12 V trunks; 22 AWG for branches. Wire sizes are **UNVERIFIED stock items**.
- **Servos:** native 3-pin Dupont into the PCA9685 header. **300 mm extensions (A$1.19, in stock):** https://core-electronics.com.au/servo-extension-cable-300mm.html. Chain two for far eyes. Hot-glue or tape each joint, and label both ends with the PCA channel number.
- **Logic, radar, motors:** JST-XH 2.54 mm kit (A$10.78, in stock): https://core-electronics.com.au/jst-connector-kit-2-54mm.html. Optional; screw terminals also work. Use a keyed connector for anything that crosses the board, so subsystems can be unplugged for service.
- **Board:** Makerverse 30-row protoboard (A$3.10, in stock): https://core-electronics.com.au/makerverse-protoboard-30-row.html. Holds the Pico, dividers and pull-ups. Modules mount on printed standoffs.
- **Board penetrations:** printed grommets. Drip loops on every wire that runs near the fluid zone.

### 6.5 Physical layout in the 30 mm rear cavity (914 × 610 board, viewed from behind)

```
 ┌──────────────────────────────── 914 ────────────────────────────────┐
 │ VENT SLOTS (top of depth extension)                                 │
 │   ┌─ DRY ELECTRONICS BAY ~260×150, printed tray, raised lip ─┐      │
 │   │ Pico+protoboard │ PCA9685 │ TB6612×2 │ Buck C │ status LED│      │ 610
 │   └───────────────────────────────────────────────────────────┘      │
 │  N20 M2 (main train)        N20 M3 (2nd train)      Buck A  Buck B   │
 │       servo extension trunks run along printed cable clips          │
 │  N20 M1 (lung crank)                       ┌─POWER ENTRY───────────┐ │
 │  ┌──WET BAY (lowest)───────────────┐       │ DC jack, fuse, rocker │ │
 │  │ pump + drip tray + leak strips  │       │ (side wall), WAGO bus │ │
 │  └─────────────────────────────────┘       └───────────────────────┘ │
 │ VENT SLOTS (bottom)                     radar: FRONT face, bottom-ctr │
 └─────────────────────────────────────────────────────────────────────┘
```

- **Height check against 30 mm:**

| Part | Height |
|---|---|
| XL4015 | 12 mm |
| PCA9685 with servo plugs | about 20 mm (**UNVERIFIED**) |
| Pico on headers + protoboard | about 18 mm (**UNVERIFIED**) |
| N20 lying flat | 10–12 mm |
| Peristaltic pump | **UNVERIFIED**; check that it fits under 28 mm or recess it through the board |

- **Fluid separation:** the wet bay sits at the **bottom**, with a printed tray (PETG) sloping to the leak strips. Nothing electrical sits below or beside it except the leak wires. Electronics stay at the top behind a raised lip.
- **Radar** goes on the front face, bottom-centre, with a clear view and no metal in front. A 4-core lead runs to the UART header.

### 6.6 Heat
- The PSU brick stays **outside** the frame, which keeps its 5–8 W of conversion losses out of the cavity (an estimate from efficiency level VI).
- Inside, the expected dissipation is roughly **1–5 W** in total (bucks plus TB6612s; est.). Top and bottom vent slots in the printed depth extension create chimney airflow. That is enough at this level; *plausible, unmeasured*.
- Keep the bucks off PLA surfaces that touch them (PLA softens at roughly 55–60 °C). Mount on PETG standoffs.
- Burn-in test: run the tense loop for 30 min and touch-check the bucks and motors.

### 6.7 Kill switch / emergency stop
1. **Primary, and the single required physical off switch:** an illuminated rocker, **rated to 16 A at 12 V, 20.2 mm hole, A$3.20, in stock**: https://core-electronics.com.au/rocker-switch-round-w-blue-led.html. It sits in the **12 V+ line right after the inlet jack and a 5 A blade fuse**. Mount it in the side wall of the printed depth extension, reachable without removing the piece. It kills motors, servos, pump and logic together.
2. **Fuse:** standard blade fuse holder, **A$4.30, in stock**: https://core-electronics.com.au/standard-duty-30a-blade-fuse-holder.html. Fit a **5 A blade fuse**; source and price **UNVERIFIED** (Core showed only 15 A at A$1.15).
3. **Upstream:** the switched wall GPO.
4. **Fail-safe defaults:** the OE pull-up and STBY pull-down mean any MCU crash, reset or unplugged USB stops all actuation.
5. **Optional visible e-stop:** a 22 mm mushroom button, **A$9.56, in stock**, 40×40×68 mm: https://core-electronics.com.au/emergency-stop-mushroom-push-button-switch.html. Wire it in series with the rocker. DC contact rating **UNVERIFIED**, and at 68 mm deep it must mount on the side wall, not in the cavity.

---

## 7. Proven vs plausible

| Technique | Status |
|---|---|
| PCA9685 + bulk capacitors + common ground for many hobby servos | Proven (widespread; Reddit fixes) |
| 24 GHz X/Y radar tracking moving people at 1–6 m | Proven in community use (LD2450); Rd-03D shown in Core guides |
| Tracking a **still** person a short distance from a wall | **Plausible; must be tested.** Use hold-and-decay in software |
| Radar through a thin PLA/fabric cover | Plausible; test |
| PWM-off holding to silence servos | Proven technique |
| Foam/TPU decoupling to stop a panel amplifying noise | Supported by the N20 Reddit report |
| 20–25 kHz motor PWM to avoid audible whine | Standard practice; TB6612 max frequency UNVERIFIED this pass |
| XL4015 at 2–2.5 A continuous without heatsink | Plausible; derate |

---

## 8. Budget reality and lean path
The recommended set below totals **A$319.24** before shipping, without the pump. Core standard shipping starts at A$7. eBay postage is UNVERIFIED.

Options to cut it, cheapest-to-implement first:

| Change | Saves (A$) | Cost |
|---|---|---|
| Use an RCM-labelled 12 V ≥3 A brick you already own instead of the Mean Well + lead | 56.25 | Need to verify the label; may have less headroom |
| 10 micro servos instead of 13 (tapper and twitch driven off a gear-train cam; trapped eye static) | 20.43 | Less independent motion |
| Skip the panel DC jack (grommet the PSU lead straight in, strain-relieved) | 11.90 | Less tidy |
| 2 N20s instead of 3 (secondary train "stalls" via a slip clutch off the main train) | 17.95 | Mechanical design change |
| Adafruit PCA9685 → already-chosen clone | (already applied) | n/a |

The first three bring it to about **A$231**. All four bring it to about **A$213**. AliExpress N20s and servos are likely cheaper, but I did not verify those prices.

---

## BOM COSTED

Evidence date for every row: **2026-12-16 (AEST)**. Unit prices are AUD inc GST as listed. Core Electronics shipping: **A$7+ standard / A$11+ express** (listing text). eBay postage **UNVERIFIED** unless stated.

| # | Item | Spec | Qty | Unit AUD | Total AUD | Supplier | URL | In-stock evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | Rd-03D mmWave radar (primary) | 24 GHz, X/Y multi-human, UART 256000, 5 V / 3.3 V logic, 8 m | 1 | 17.25 | 17.25 | Core Electronics | https://core-electronics.com.au/mmwave-sensor-rd03d-presence-detection-sensor.html | In stock, 2026-12-16 |
| 2 | Raspberry Pi Pico 2 WH | RP2350, Wi-Fi/BT, 2 UART, 16 PWM ch, headers | 1 | 14.30 | 14.30 | Core Electronics | https://core-electronics.com.au/raspberry-pi-pico-2-wh-with-headers.html | In stock, 2026-12-16 |
| 3 | PCA9685 16-ch PWM board (clone) | 12-bit, I2C | 1 | 11.40 | 11.40 | eBay AU (auscomtech) | https://www.ebay.com.au/itm/273712597483 | Listed in search, 2026-12-16; stock qty and postage **UNVERIFIED** |
| 4 | Feetech FS90MG micro servo | Metal gear, 4.8–6 V, 2.2 kg·cm peak, 800 mA stall | 13 | 6.81 (6+ tier, A$6.19 ex GST) | 88.53 | Core Electronics | https://core-electronics.com.au/feetech-2-2kg-micro-servo.html | In stock, 2026-12-16 |
| 5 | MG996R servo (ribcage) | 9–11 kg·cm, metal gear | 1 | 8.66 | 8.66 | Core Electronics | https://core-electronics.com.au/mg996r-metal-gear-servo-11-kg-cm.html | **Lead time, not in stock**, 2026-12-16 |
| 6 | GA12-N20 gear motor | 12 V, 30 rpm, metal gearbox | 3 | 17.95 | 53.85 | eBay AU (Phipps Electronics, Revesby) | https://www.ebay.com.au/itm/285992220789 | ">10 available", 2026-12-16; domestic postage **UNVERIFIED** |
| 7 | Pololu TB6612FNG driver | Dual H-bridge, 4.5–13.5 V, 1 A cont / 3 A peak | 2 | 8.25 | 16.50 | Core Electronics | https://core-electronics.com.au/tb6612fng-dual-motor-driver-carrier.html | In stock, 2026-12-16 |
| 8 | Mean Well GST60A12-P1M PSU | 12 V 5 A 60 W, IEC C14, Class I, LPS, fanless | 1 | 46.05 | 46.05 | Core Electronics | https://core-electronics.com.au/12v-5a-switching-power-supply-45158.html | In stock, 2026-12-16; **RCM mark UNVERIFIED** |
| 9 | IEC C13 mains lead, 2 m | AU 3-pin, 10 A, "Energy authority approved" | 1 | 10.20 | 10.20 | Core Electronics | https://core-electronics.com.au/2m-iec-c13-10a-3-pin-black-appliance-mains-lead.html | In stock, 2026-12-16 |
| 10 | XL4015 buck module | 4–38 V in, 1.25–36 V out, 5 A / 75 W | 3 | 2.40 | 7.20 | Core Electronics | https://core-electronics.com.au/dc-dc-adjustable-step-down-module-5a-75w.html | In stock, 2026-12-16 |
| 11 | Illuminated rocker switch | 16 A at 12 V, 20.2 mm hole | 1 | 3.20 | 3.20 | Core Electronics | https://core-electronics.com.au/rocker-switch-round-w-blue-led.html | In stock (prior check this session) |
| 12 | Blade fuse holder | Standard duty, 30 A holder | 1 | 4.30 | 4.30 | Core Electronics | https://core-electronics.com.au/standard-duty-30a-blade-fuse-holder.html | In stock, 2026-12-16 |
| 13 | Blade fuse 5 A | Standard blade | 1 | **UNVERIFIED** | **UNVERIFIED** | **UNVERIFIED** (auto parts / Jaycar) | n/a | **UNVERIFIED** |
| 14 | Panel DC jack + 30 cm lead | 5.5×2.1 mm (PSU has a 2.5 mm plug; Core says it fits; test it) | 1 | 11.90 | 11.90 | Core Electronics | https://core-electronics.com.au/round-panel-mount-55mm21mm-dc-barrel-jack-extension-cable-30cm-long.html | In stock (prior check this session) |
| 15 | WAGO 221-415 lever connector | 5-conductor | 4 | 1.95 | 7.80 | Core Electronics | https://core-electronics.com.au/wago-snap-action-solderless-connection-5-conductor-221-415.html | In stock (prior check this session) |
| 16 | Servo extension cable | 300 mm, 3-pin | 10 | 1.19 | 11.90 | Core Electronics | https://core-electronics.com.au/servo-extension-cable-300mm.html | In stock, 2026-12-16 |
| 17 | Makerverse protoboard | 30-row solderable | 2 | 3.10 | 6.20 | Core Electronics | https://core-electronics.com.au/makerverse-protoboard-30-row.html | In stock, 2026-12-16 |
| 18 | Bulk electrolytic capacitor | 1000–2200 µF, ≥10 V, low-ESR | 3 | **UNVERIFIED** | **UNVERIFIED** | **UNVERIFIED** | n/a | **UNVERIFIED** |
| 19 | Hook-up wire 18 / 22 AWG, resistors, Schottky diode | Assorted | 1 lot | **UNVERIFIED** | **UNVERIFIED** | Salvage / **UNVERIFIED** | n/a | **UNVERIFIED** |
| 20 | LED accents (WS2812 or warm LEDs) | 5 V | n/a | **UNVERIFIED** | **UNVERIFIED** | **UNVERIFIED** | n/a | **UNVERIFIED** |
| | **SUBTOTAL, verified rows 1–17** | | | | **319.24** | | | Plus Core shipping A$7+ and eBay postage (UNVERIFIED) |
| 21 | Peristaltic pump (**may already be in the circulation BOM; don't double count**) | 12 V, 3 mm ID / 5 mm OD tubing, about 19–100 mL/min | 1 | 20.65 | 20.65 | Core Electronics | https://core-electronics.com.au/peristaltic-pump.html | In stock, 2026-12-16 |
| | **TOTAL incl. pump** | | | | **339.89** | | | |

**Optional / alternative rows (not in totals):**

| Item | Spec | Qty | Unit AUD | Supplier | URL | Evidence |
|---|---|---|---|---|---|---|
| HLK-LD2450 radar (fallback / bench comparison) | 24 GHz, 6 m, ±60° az / ±35° pitch, 3 targets | 1 | 19.99 | eBay AU (pico_sort, Altona North VIC) | https://www.ebay.com.au/itm/366816577267 | 5 available, 2026-12-16; postage UNVERIFIED |
| Adafruit PCA9685 (genuine) | 16-ch 12-bit | 1 | 26.80 | Core | https://core-electronics.com.au/adafruit-16-channel-12-bit-pwm-servo-driver-i2c-interface-pca9685.html | In stock, 2026-12-16 |
| ESP32-S3-DevKitC-1 N16R8 (alt MCU) | 16 MB flash / 8 MB PSRAM, dual USB-C | 1 | 19.99 | eBay AU (tdcreates, Bentleigh East VIC) | https://www.ebay.com.au/itm/287786891449 | 9 available, 2026-12-16 |
| Adafruit MG90D (dominant-eye upgrade) | Metal gear, 0.08–0.1 s/60° | 1–2 | 19.50 | Core | https://core-electronics.com.au/micro-servo-high-torque-metal-gear.html | In stock (prior check this session) |
| MG90S "AUS STOCK" (cheaper servo) | Metal gear micro | n/a | 5.95 | eBay AU | https://www.ebay.com.au/itm/255533815682 | Listed, 2026-12-16; qty/postage UNVERIFIED |
| Emergency-stop mushroom switch | 22 mm hole, 40×40×68 mm | 1 | 9.56 | Core | https://core-electronics.com.au/emergency-stop-mushroom-push-button-switch.html | In stock (prior check); DC rating UNVERIFIED |
| DRV8871 (only if the pump exceeds 1 A) | 6.5–45 V, 3.6 A peak | 1 | 13.80 | Core | https://core-electronics.com.au/adafruit-drv8871-dc-motor-driver-breakout-board-3-6a-max.html | In stock (prior check) |
| Makerverse 2-ch motor driver (TB6612 alternative) | 1.6 A cont, 3–16 V | 1 | 6.60 | Core | https://core-electronics.com.au/makerverse-motor-driver-2-channel.html | In stock (prior check) |
| Pololu D36V50F6 6 V 5.5 A buck (premium servo rail) | Step-down | 1 | 57.25 | Core | https://core-electronics.com.au/pololu-6v-5-5a-step-down-voltage-regulator-d36v50f6.html | Lead time |
| Micro metal gearmotor 50:1 | 6 V, 260 rpm, 55 mA / 350 mA stall | 1 | 11.04 | Core | https://core-electronics.com.au/micro-metal-gearmotor-50-1.html | In stock (prior check) |
