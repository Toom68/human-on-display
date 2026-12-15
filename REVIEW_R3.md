# REVIEW_R3.md — Independent Systems / Mechatronics Integration Review

**Reviewer:** R3 — Systems / Mechatronics Engineer  
**Repo:** `Toom68/human-on-display` (`main` @ `1444126`, plus unmerged `origin/w15-ribcage`)  
**Date:** 2026-12-16  
**Scope:** Cross-CAD spatial & Z-stack consistency vs 90 mm, torque/power/pneumatic/hydraulic math sanity, firmware-hardware interface, failure modes, maintenance/serviceability, and safety (pinch, heat, liquid + electricity, wall mounting). No design files were modified.

---

## Executive Verdict

**HOLD FULL-BUILD PRINTING AND PURCHASING.** Phase 0 (A4 study piece, ~A$50) is unaffected and should proceed, but the full 914 × 610 mm build currently has **9 integration blockers** and **8 major conflicts** caused by parallel worker drift. Printing the 35 plates in `print/plates/` (~199 h, 2.4 kg filament) before reconciling these will produce parts that physically collide, motors that cannot fit inside the 30 mm rear cavity, and firmware that crashes an ESP32-S3 on boot.

### Top 5 Showstoppers at a Glance
1. **30 mm rear cavity cannot fit perpendicular JGA25-370 / 37 mm gearmotors** (54–80 mm long; W6 built a horizontal bracket with no right-angle drive, while W5 & W9 assume perpendicular through-board shafts).
2. **Z-stack breaches 90 mm by +18.5 to +19.5 mm and collides internally** (W5 gears intersect W6 Plate 1 & Plate 2; W7 eyes crash 3.5 mm into the 9 mm rear backing board; W11 pump drip tray is 36 mm deep in a 30 mm cavity).
3. **Y-axis coordinate split (Y-down vs Y-up) is mixed inside individual worker tables**, putting the radar at top-center, the wet pump at upper-left (above electronics/motors), and the ribcage on top of W5 gear trains.
4. **Duplicate, mechanically incompatible CAD parts occupy identical anchors** (REV4 occluder `m=2.0` vs `m=1.0`; lung bellows crank `m=2.0` 30T vs `m=2.5` 24T; two throat valves; two pump mounts).
5. **Firmware (`hal_esp32.h`, `config.h`) does not match locked hardware** (classic ESP32 GPIOs including SPI-flash pins on ESP32-S3; Phase/Enable driver instead of TB6612FNG; zero stepper support for W22 28BYJ-48s; 4-way heart/ratchet conflict; `SERVO_RIBCAGE` capped at 60° vs W15's 180° two-stage cam; zero leak/voltage/MOSFET-kill interlocks).

---

## Severity Definitions
- **BLOCKER:** Physical collision, impossible fit, electrical/MCU damage, safety hazard, or missing core subsystem that prevents assembly or safe operation.
- **MAJOR:** Significant functional degradation, wrong sizing/math, or cross-worker contradiction requiring CAD/firmware/BOM rework before full build.
- **MINOR / NIT:** Non-blocking inconsistency, documentation drift, or durability improvement.

---

## BLOCKERS

### B1. Rear Cavity (30 mm) Cannot Fit Perpendicular JGA25-370 or 37 mm Gearmotors
- **Evidence:**
  - `cad/structure/STRUCTURE.md` §1 (`Z = 21.5–51.5 mm`): Rear service cavity is **30.0 mm** deep behind the 6 mm main board.
  - `cad/gears/GEARMAP.md` §3 (lines 46–47) and `cad/pneumatics/PNEUMATICS.md` §2.4 & §6 step 3 (line 187): Both specify **12V JGA25-370** motors mounted **perpendicularly behind the board** with their 4 mm D-shafts protruding straight through the board into `pinion_JGA25_*` / `A05`. `docs/DECISIONS.md` (line 39) specifies a **12V 37 mm gearmotor (Altronics J0064)** for the lung crank.
  - `cad/structure/03_rear_cavity/rear_cavity_modules.scad` (lines 74–120): `motor_bracket_25mm` mounts the 25 mm motor **horizontally** (shaft parallel to the board along X, height 27.7 mm) because a JGA25-370 is ~54–62 mm axially (and a 37 mm gearmotor is ~65–80 mm).
- **Failure Mode:** Mounting a JGA25-370 or 37 mm motor perpendicularly behind the 6 mm main board protrudes **48–74 mm** into the 30 mm cavity — punching through the 9 mm backing board, through the 12 mm cleat recess, and into the wall. Conversely, W6's horizontal `motor_bracket_25mm.stl` has **no bevel/worm right-angle drive** to transmit torque through the main board. Even N20 motors (`motor_bracket_n20`, ~25–26 mm body + 4 mm rear terminals = 29–30 mm) have ~0 mm clearance for 2 mm TPU isolation pads + wiring.
- **Concrete Fix:**
  1. For continuous light gear trains, adopt W22's **28BYJ-48** steppers (axial depth **19 mm**, fits 30 mm cavity with 11 mm spare for TPU isolation + wiring).
  2. For the high-torque lung crank, either (a) use a **right-angle worm-gear motor** (e.g., 12V JGY-370 / GW370 flat worm gearmotor, ~25–28 mm deep across the output shaft axis), or (b) add a printed 1:1 bevel or worm stage to W6's horizontal `motor_bracket_25mm`, or (c) recess a local rear bump-out / board cutout matching the pump strategy.

### B2. Z-Stack Violates 90 mm Depth Budget (+19.5 mm) and Causes Internal Plane Collisions
- **Evidence (all `z_rel` measured forward from W6 Main Board front face `Z_wall = 57.5 mm`):**

| Subsystem / File | Component | `z_rel` (mm) | `Z_wall` (mm) | Conflict |
|---|---|---:|---:|---|
| `cad/structure/STRUCTURE.md` §1 | Rear backing board | `-45.5 .. -36.5` | `12.0 .. 21.0` | Baseline |
| `cad/structure/STRUCTURE.md` §1 | Rear cavity | `-36.0 .. -6.0` | `21.5 .. 51.5` | **30.0 mm** clear |
| `cad/structure/STRUCTURE.md` §1 | Main board (6 mm) | `-6.0 .. 0.0` | `51.5 .. 57.5` | Datum `z_rel = 0` |
| `cad/structure/STRUCTURE.md` §1 | Plate 1 (mid) | `+10.0 .. +13.5` | `67.5 .. 71.0` | Baseline |
| `cad/structure/STRUCTURE.md` §1 | Plate 2 (front) | `+22.5 .. +25.5` | `80.0 .. 83.0` | Baseline |
| `cad/structure/STRUCTURE.md` §1 | Kmart frame face | `+17.5 .. +32.5` | `75.0 .. 90.0` | **90.0 mm target** |
| `cad/gears/GEARMAP.md` §1 | Gear Plane 0 / Plane 2 | `+4..+11` / `+24..+29` | `61.5..68.5` / `81.5..86.5` | **Collides 1.0 mm w/ Plate 1 & 1.5 mm w/ Plate 2** |
| `cad/eyes/EYES.md` §2 | Eye housings (×5) | `-39.5 .. +6.0` | **`18.0 .. 63.5`** | **Crashes 3.5 mm into 9 mm rear backing board (`Z=21.0`)** |
| `cad/pneumatics/PNEUMATICS.md` §1 | Throat collar `B06` | `0 .. +42.0` | **`99.5`** | **+9.5 mm over 90 mm** |
| `cad/hydraulics/HYDRAULICS.md` §1–2 | Pipe highway on P2 | `+24 + 28 = +52.0` | **`109.5`** | **+19.5 mm over 90 mm** |
| `cad/hydraulics/HYDRAULICS.md` §2.1 | `06_pump_drip_tray` | 36 mm deep in cavity | **-6 mm clash** | **Exceeds 30 mm rear cavity by 6 mm** |
| `origin/w15-ribcage:RIBCAGE.md` §2 | Heart + R4 rib crown | `0 .. +51.0` | **`108.5`** | **+18.5 mm over 90 mm**; passes through Plate 1 & Plate 2 |

- **Concrete Fix:** Establish one master Z-datum table before any prints:
  1. Either accept **~105–110 mm** total wall protrusion at the heart/pipe crown (still zero woodwork — just extend `frame_extension.scad` by 15 mm, or let organs sit proud of the 90 mm frame face and add perimeter bumpers for face-down servicing), OR recess the heart base 10 mm through a main-board cutout and drop Pipe Highway datum onto Plate 1 (`z_rel = +13.5 mm`).
  2. Shift all 5 eye bezels forward onto a **+6 mm collar** (or Plate 1 at `+13.5 mm`) so rear plates stop at `Z_wall ≥ 24 mm` (≥3 mm clear of the backing board).
  3. Re-index W5 gear planes (`P0 = 1..8 mm`, `P1 = 14..21 mm`, `P2 = 26..31 mm`) to clear W6 plates, and trim `06_pump_drip_tray` height from 36 mm to ≤27 mm.

### B3. Y-Axis Coordinate Split (Y-Down vs Y-Up) Mixed Inside Single Files
- **Evidence:**
  - `docs/LAYOUT.md` (lines 1–4) is **Y-down** (`y = 0` top, `y = 610` bottom). Yet line 71 places the radar at `(457, 80)` while calling it *"center-bottom"* (in Y-down, `y = 80` is **top-center**; `firmware/human_on_display/config.h` line 112 puts radar at `y = 580` = bottom-center). Line 69 places the pump at `(150, 150)` — in Y-down, that is **upper-left**, directly contradicting `STRUCTURE.md` §5 and `HYDRAULICS.md` §4 ("Wet Zone = lower-left").
  - `cad/pneumatics/PNEUMATICS.md` §1 (lines 10–21) declares **Y-up** and converts throat to `(855, 470)`, voice machine to `(872, 350)`, and valve to `(770, 310)` — **but in the exact same table** leaves Big Lung at `(710, 440)`, Small Lung at `(400, 470)`, and Bellows at `(554, 280)` (unconverted Y-down values!). Consequently `A08` manifold at `(554, 188)` sits *below* the bellows while the lungs sit *above* it.
  - `cad/gears/GEARMAP.md` & `cad/gears/layout/gear_layout.json` declare **Y-up** and convert `M1_01_big_drive` `(300, 430)` and `M2_01_bellows_crank` `(430, 330)` — **but leave** `M2_02_trapped_eye` `(505, 360)`, `M3_01_rev4_occluder` `(795, 330)`, and `HEART_01_escapement` `(280, 310)` at unconverted Y-down values.
  - `firmware/human_on_display/config.h` (line 119): `eye_pos[3]` (Trapped eye) is `{511.0f, 246.0f}` (Y-up value!) while the other 4 eyes are Y-down — **114 mm vertical parallax error**.
  - `origin/w15-ribcage:cad/ribcage/RIBCAGE.md` §2 explicitly flags that W5 gears overlap the ribcage footprint under **both** Y-down (`M4` worm train `(75,310)/(88,274)/(123,254)` hits spine plate `x=26..130, y=176..322`; `STATIC_01` `(255,215)` hits sternum rail `x=250..262`) and Y-up (`M1` `c190` cluster sits directly under the heart).
- **Concrete Fix:** Lock **Y-down** (`docs/layout.json`) as the single canonical coordinate system, write a small CI/validation script that asserts every subsystem's `(x, y)` bounding boxes against `docs/layout.json`, fix `LAYOUT.md` radar `(457, 580)` and pump `(150, 460)` (true lower-left), fix `config.h` trapped eye to `(505, 360)`, and re-run W5 gear layout + W9 pneumatics with ribcage keep-out zone `x=26..262, y=172..322`.

### B4. Duplicate, Mechanically Incompatible CAD Parts at Identical Anchors
Parallel workers independently designed overlapping hardware with incompatible standards:

| Feature & Anchor | Worker A | Worker B | Conflict |
|---|---|---|---|
| **REV4 Occluding Gear** `(795, 330)` | W5 `anchor_rev4_occluder_5t_z24.stl` (`79.1×83.2×8 mm`, **m=2.0** 24T rear spur, meshes w/ `M3_02` 14T at CD=38.15 mm) | W7 `rev4_occluding_gear.stl` (`69.6×71.9×7 mm`, **m=1.0** 24T rear pinion, offset hub `ΔX=+26 mm`) | **Incompatible tooth module (m=2.0 vs m=1.0)**; cannot mesh; both included in `print/plates/`. |
| **Lung Bellows Crank** `(430, 330)` | W5 `anchor_bellows_crank_m2.0_z30_p.stl` (**m=2.0, 30T**, OD 64 mm, driven by M2 20 RPM driving 20 gears incl. trapped eye & cam tapper) | W9 `A04` (**m=2.5, 24T**, OD 64.75 mm, driven by dedicated `A05` 12T pinion at `(384.85, 330)` on 45–60 RPM motor) | **Same `(430, 330)` coordinate, incompatible module (2.0 vs 2.5)**, incompatible RPM (9.3 vs 30 RPM), and W9 breath pauses would freeze W5's 20-gear train. |
| **Throat Artery Valve** `(770, 300/310)` | W9 `B08` dummy saddle over 12 mm pipe (`Ø30 mm` 6-spoke wheel) | W11 `03_valve_*` live TPU-diaphragm valve w/ 4 mm barbs (`Ø43 mm` 8-spoke wheel) | Duplicate parts; W11's live valve is plumbed into 4 mm silicone vs W9's 12 mm pipe saddle. |
| **Throat Voice Pulley** | W5 `mech_voice_pulley_18t_htd3m.stl` at `(855, 435)` | W9 `B01–B05` voice machine at `(872, 350)` (`Ø28 / Ø20 mm` round-belt pulleys) | Duplicate pulley; drop W5's standalone pulley. |
| **Peristaltic Pump Mount** | W6 `peristaltic_pump_mount.stl` (27 mm motor OD, 48 mm 2-hole flange) | W11 `04_pump_cradle.stl` + `06_pump_drip_tray.stl` (universal 60–80 × 40–43 mm bay + TPU grommets) | Duplicate mounts; W6's mount does not fit Kamoer KPHM100 (`~42.5×42.5×79 mm`). |

- **Concrete Fix:** Designate **one** canonical owner per part and delete duplicates from `print/inventory.csv`:
  - REV4 occluder: keep W7's `rev4_gear_mount` + update `rev4_occluding_gear` rear ring to W5's **m=2.0 24T** (or delete W7's gear and bolt W5's `anchor_rev4_occluder_5t_z24` onto W7's mount).
  - Lung bellows crank: decouple W9's dedicated lung drive (`A04`/`A05`) from W5's Train M2, and remove `anchor_bellows_crank` from W5.
  - Throat valve: keep W11's `03_valve_*` as a sealed decorative branch (zero live-loop pressure risk per `research/fluids.md` §1.1); drop W9's `B08`.
  - Voice machine & pump mount: keep W9 `B01–B05` and W11 `04_pump_cradle` (after fixing drip-tray depth to ≤27 mm); drop W5's voice pulley and W6's `peristaltic_pump_mount`.

### B5. ESP32-S3 Pinout & Motor-Driver Interface Mismatch (`hal_esp32.h`)
- **Evidence:**
  - `docs/DECISIONS.md` (line 55) and `firmware/COMPILE.md` (line 3) lock **ESP32-S3-DevKitC-1** (`esp32:esp32:esp32s3`).
  - `firmware/human_on_display/hal_esp32.h` (lines 19–34) still hardcodes **classic ESP32** pins:
    - `I2C_SCL = 22` and `MOTOR_PWM[0] = 25` (**do not exist on ESP32-S3**).
    - `MOTOR_PWM[1..2] = 26, 27` and `MOTOR_DIR[0] = 32` (**internal SPI flash/PSRAM on ESP32-S3** — driving them crashes/corrupts flash!).
    - `REVEAL_ENDSTOP_PIN = 19` (**native USB D- on ESP32-S3**).
    - `MOTOR_PWM[4] = 12` (boot strapping pin on classic ESP32).
  - `hal_esp32.h` (lines 27–28, 118–130) drives 5 motors using **Phase/Enable** (`1× PWM + 1× DIR`). However, `research/electronics.md` §4.2 specifies **Pololu TB6612FNG**, which requires **2 direction pins (`AIN1`, `AIN2`) + 1 PWM pin + `STBY` HIGH** per channel — a single `DIR` pin cannot drive a TB6612FNG without an external inverter.
  - `docs/DECISIONS.md` (line 72, W22) switched continuous light gear trains from brushed N20s to **28BYJ-48 unipolar steppers** (4-wire ULN2003 driver per stepper), yet `hal_esp32.h` has **zero stepper driver implementation** and would run out of GPIOs if 3–4 steppers (12–16 pins) are added directly without a shift register / MCP23017 I2C expander.
- **Concrete Fix:**
  1. Remap `Esp32Pins` to safe ESP32-S3 GPIOs (e.g., `GPIO 4–18, 21, 38–42, 47–48`, avoiding `0, 3, 19–20, 26–37, 45–46`).
  2. Either switch the DC motor driver in `hal_esp32.h` to full `IN1/IN2/PWM + STBY` for TB6612FNG, or switch BOM drivers to Phase/Enable (e.g., DRV8838 / DRV8871).
  3. Add a non-blocking stepper driver (via `MCP23017` I2C expander or dedicated GPIOs) for the 28BYJ-48 gear trains + heart escapement.

### B6. Four-Way Conflict on Heart/Ratchet Actuator + Missing `cad/organs/`
- **Evidence:**
  - `cad/organs/` **does not exist** anywhere in `main` or remote branches — there is **no CAD for the silicone heart mould, lung moulds, or any heart-beat actuator** (cam/pusher/bladder to make the silicone heart visibly beat).
  - `origin/w15-ribcage` (`cad/ribcage/`) is **not merged into `main`** and explicitly states *"Not part of W15: the heart itself, the ratchet, and firmware."*
  - The **heart-beat / ratchet escapement actuator** has 4 conflicting definitions:
    1. `docs/DECISIONS.md` (line 38): **28BYJ-48 stepper** ticking the escapement.
    2. `cad/gears/GEARMAP.md` §3 (line 50): **SG90 / MG90S micro-servo** via wire linkage to `mech_escapement_anchor.stl`.
    3. `research/electronics.md` §3.4 (lines 137–138): **Two separate PCA9685 servos** — Ch 9 (`Heart beat pusher / cam`) + Ch 10 (`Escapement / ratchet pawl tick`).
    4. `firmware/human_on_display/hal_esp32.h` (lines 31, 132–136): **`HEART_PULSE_PIN = GPIO 18`** emitting a **45–90 ms digital HIGH pulse** (expects a solenoid/MOSFET trigger — cannot drive either a 28BYJ-48 stepper or a hobby servo, and has **no heart-beat pusher channel at all**).
- **Concrete Fix:** Decide on one heart-beat mechanism (e.g., rear-cavity cam/servo pusher behind the silicone heart on PCA9685 Ch 12 or 13) and one ratchet actuator (e.g., 28BYJ-48 stepper or PCA9685 servo), merge `origin/w15-ribcage`, and create the W8 organ mould + heart-pusher CAD package before printing.

### B7. Firmware Servo Ranges, Channel Map & Endstop Mismatches
- **Evidence:**
  - **Ribcage range too small (`config.h` line 194 vs W15 `RIBCAGE.md` §1):** W15's two-stage cam requires **`0°` (rest), `90°` (tense), `180°` (takeover)** on a 180° FS90 servo. `config.h` configures `SERVO_RIBCAGE = {1100, 1500, 1900, 0.0f, 60.0f, 75.0f, false}` and `behaviour.h` line 344 commands `ribcage_tighten * 55.0f` — **capped at 55° (`~1833 µs`)**, so the cam can **never reach W15's 105°–165° takeover track**!
  - **Hidden eye permanent fault (`config.h` / `hal_esp32.h` vs W7 `EYES.md` §3):** Firmware allocates 2 servos (`SERVO_HIDDEN_REVEAL` ch8 + `SERVO_HIDDEN_PAN` ch9) AND polls `REVEAL_ENDSTOP_PIN` (active-LOW microswitch). W7 designed a **1-servo** swing-arm with **no pan servo and no microswitch mount**. With `REVEAL_ENDSTOP_PIN` unwired (`INPUT_PULLUP` → always HIGH → `readRevealEndstopRetracted() == false`), `behaviour.h` will latch `FAULT_REVEAL_TIMEOUT` after 1.5 s on every retraction!
  - **Missing hardware safety pins:** `hal_esp32.h` omits `PCA9685 OE` (pull-up = off at boot), `TB6612 STBY` (pull-down = off at boot), and W22's adopted **MOSFET servo-rail kill switch** (`docs/DECISIONS.md` line 71).
- **Concrete Fix:** Update `SERVO_RIBCAGE` in `config.h` to `{500, 1500, 2500, 0.0f, 180.0f, 40.0f, false}` (calibrated to actual FS90 0–180° travel) and map `behaviour.h` tense → `90°`, takeover → `180°`. Make `REVEAL_ENDSTOP_PIN = -1` (optional) when no switch is fitted, remove unused `SERVO_HIDDEN_PAN` (freeing PCA9685 Ch 9 for the heart-beat pusher), and add `OE`, `STBY`, and `SERVO_PWR_MOSFET` GPIOs to `hal_esp32.h`.

### B8. Wall-Mounting Load Path, Mass Overrun, and Face-Down Serviceability Hazard
- **Evidence:**
  - **Mass overrun vs 12 kg design load (`cad/structure/STRUCTURE.md` §2):** Summing actual subsystems: 9 mm MDF (`3.65 kg`) + 6 mm MDF (`2.43 kg`) + printed parts (`~2.5–3.2 kg` incl. multi-copy frame segments/plates/ribcage) + Kmart frame (`~1.3 kg`) + Ecoflex silicone (`0.87 kg` per `FABRICATION.md` line 53) + 4–5 motors + 11–14 servos + pump + electronics + acrylic pipes + ~240 mL coolant + fasteners (`~2.0–2.5 kg`) = **~12.8–14.2 kg** (exceeds W6's `8–12 kg` target).
  - **Dangerous load path (`STRUCTURE.md` §5 & §6 step 10):** The wall French cleat bolts to the **removable 9 mm Rear Backing Board**. The rest of the artwork (~9–10 kg of frame extension + main board + front machinery/organs) hangs from that backing board solely via **12× printed M3 `frame_retainer.stl` clips** and **6× M4 cavity standoffs**. All gravity shear and peel loads pass through removable service fasteners!
  - **PLA+ frame extension creep (`PRINTING.md` §2 line 29):** `PRINTING.md` assigns **PLA+** (HDT ~55 °C, notorious creep under sustained load) to the perimeter frame depth extension segments that carry the sandwich-box shear load in Brisbane's 30–35 °C summers.
  - **Face-down servicing crushes proud organs (`STRUCTURE.md` §5 line 142):** Instructs laying the artwork *"face-down on a padded table (rest the Kmart frame perimeter on two rolled towels)"*. Because the ribcage (`Z = 108.5 mm`) and pipe highway (`Z = 109.5 mm`) protrude **18.5–19.5 mm proud of the Kmart frame (`Z = 90 mm`)**, laying it face-down risks crushing the ribs, heart, throat collar, and acrylic mains.
- **Concrete Fix:**
  1. Adopt the commercial **aluminium French cleat** (`DECISIONS.md` line 70) and **tie it structurally into the main load-bearing frame** (e.g., bolt the cleat to a fixed upper rear structural rail / top strip of the 9 mm backing board that stays permanently bolted to the frame extension, and make only the lower 75% of the backing board a removable service hatch — or use captive M5 steel through-bolts into metal T-nuts on the main board).
  2. Print all frame depth extension segments in **PETG**, never PLA+.
  3. Add 4× removable corner service legs (or specify padded support blocks ≥30 mm tall under the frame corners) for face-down bench servicing.

### B9. Exposed High-Torque Front Gears Have Zero Slip Clutches (Pinch & Burnout Hazard)
- **Evidence:**
  - `AGENTS.md`: *"No glass."* All 56 active gears (`m = 2.0–2.5 mm`), the walking-beam lung linkage (`17 N` peak axial force), and the JGA25-370 drives (`0.68 N·m` rated / `1.4 N·m` stall crank torque) are completely exposed on a wall piece in a living/exhibition space.
  - `research/mechanical.md` §3 (line 135) marked **printed slip clutches on every motor output pinion** as *"Mandatory Motor Protection"* against finger/hair pinch, gear bind, and motor burnout.
  - Neither `cad/gears/` (W5) nor `cad/pneumatics/` (W9) implemented a slip clutch — every pinion (`pinion_JGA25_*`, `pinion_N20_*`, `A05`) is rigidly locked to the motor D-shaft via set-screw or clamp bolt.
- **Concrete Fix:** Replace rigid motor pinions with a **TPU 95A friction-ring / split-C flexure slip clutch** calibrated to slip at ~`1.3–1.5×` nominal running torque (well below finger-pinch injury and tooth-shear thresholds), and add firmware over-current/stall protection or low-torque 28BYJ-48 steppers (which safely skip steps on obstruction) on all non-lung trains.

---

## MAJORS

### M1. Power Budget, PSU Connector & Electrical Safety Interlock Gaps
- **Evidence:**
  - **No servo-start staggering (`servo_mgr.h` lines 51–81):** `research/electronics.md` §5.4 (line 225) mandates *"no more than 4 servos accelerating in the same 50 ms window"* because simultaneous stall of 13–14 servos + motors exceeds **70 W** (tripping the 60 W PSU / 5 A fuse). `servo_mgr.h` commands **all 13 servos simultaneously** on first tick (`!initialized_[i]`) and on every `STARTLE` snap!
  - **Missing ADC safety interlocks:** `research/electronics.md` §6.2–6.3 requires leak-strip ADC (`GP27` → immediate `SAFE` shutdown of pump + motors + servos) and 12 V / servo-rail undervoltage ADCs (`GP26`, `GP28`). None are implemented in `hal_esp32.h` or `behaviour.h`.
  - **PSU barrel-plug & RCM gap (`research/electronics.md` §5.2):** Mean Well `GST60A12-P1M` RCM mark is **UNVERIFIED** on Core Electronics, and its fixed **2.5 mm ID barrel plug** mated to a 2.1 mm panel jack ("will still fit a 2.1 mm quite well") is a known **high-resistance heating/arcing hazard at 3–5 A**.
  - **TB6612FNG under-rated for JGA25-370 / 37 mm motors:** TB6612FNG is rated **1.0 A continuous / 3.0 A peak** (`research/electronics.md` §4.2). A 12 V 37 mm gearmotor (`Altronics J0064`) or JGA25-370 stalls at **2.0–3.5 A**, risking driver thermal failure.
  - **Missing 5 V stepper rail:** Adopting 3–4× 28BYJ-48 5 V steppers (`~200–250 mA` each = `0.8–1.0 A` continuous) cannot share Buck C (`5.1 V` logic + radar) without risking radar power noise / MCU resets.
- **Concrete Fix:** Add a 4-servo/50 ms start-stagger queue in `servo_mgr.h`; wire & implement leak-strip ADC + 12 V/servo-rail ADC + `OE`/`STBY`/MOSFET-kill in `hal_esp32.h`; match a **2.5 mm** panel jack (≥5 A rated) or XT30/Anderson connector to the PSU and verify RCM in the ERAC/EESS database before purchase; use a **DRV8871** (3.6 A) for the lung crank motor; give 5 V steppers a dedicated XL4015 buck (or Buck B if MG996R is dropped in favour of W15's FS90).

### M2. Bearing-Carrier Plates vs Hand-Drilled MDF & Ball Bearings vs Bare Bolts
- **Evidence:**
  - `docs/DECISIONS.md` (line 9) and `research/mechanical.md` §3 (line 130) explicitly forbid hand-drilling 40+ gear shafts into MDF (±0.5–1.0 mm error jams gears) and mandate **printed PETG bearing-carrier plates** with **608ZZ / MR105ZZ bearings** (also assumed in `PRINTING.md` §6 line 102).
  - `cad/gears/GEARMAP.md` (lines 76, 224–226) generated **zero bearing-carrier plates** and **zero bearing pockets** — all 56 active gears have **4.2 mm PLA bores sliding directly on bare M4 steel bolts** with 54 loose spacers (`spacer_p0/p1/p2`).
  - `cad/structure/02_layer_plates/layer_plate_generator.scad` generated only **5 generic 25 mm grid tiles** (out of 24 tiles for 900 × 600 mm) with **zero gear-shaft holes** from `gear_layout.json`.
- **Concrete Fix:** Generate the 3 sub-train PETG carrier plates directly from `gear_layout.json` (split into ≤170 × 170 mm A1 Mini tiles with exact shaft bores + press-fit MR105ZZ/684ZZ bearings or brass-sleeved bushings for high-speed pinions/idlers). Never run 20 PLA gears on bare M4 bolts under a low-torque 28BYJ-48.

### M3. Pneumatic Lung Volume Undercapacity, Torque Math, Firmware Shaping & Slicer Wall Bug
- **Evidence:**
  - **Lung footprint mismatch:** `docs/LAYOUT.md` (lines 15–16) specifies Big Lung `~150 mm` and Small Lung `~110 mm`. `cad/pneumatics/PNEUMATICS.md` §2.2 sized the bellows for `110 × 75 mm` + `90 × 65 mm` (`83.1 mL` paraboloid). If cast at `150 × 100 mm` + `110 × 75 mm`, paraboloid volume at `h = 15 mm` is `88.4 + 48.6 = 137.0 mL` (+ `15.6 mL` compression/bleed = **`152.6 mL`**) — **exceeding `A01` bellows swept volume (`122.2 mL`) by 25%** (lungs will only inflate ~11–12 mm).
  - **Crank torque under-reported (`PNEUMATICS.md` §2.4 lines 95–97):** At `F = 17.2 N`, `r_c = 0.022 m`, `L = 0.070 m`, `T = F · r_c · sin(θ) · (1 + (r_c/L)cos(θ))` peaks at `θ ≈ 75°` with **`0.395 N·m`** (and `0.336 N·m` at `105°`), not `0.220 N·m`. JGA25-370 (`0.68 N·m` crank torque) still passes at `1.7×` margin (not `3.1×`), but leaves little margin if TPU 95A pleat stiffness exceeds the unverified `6.0 N` estimate.
  - **Firmware does not shape inhale/exhale or kick-start (`lungs.h` lines 113–116):** `PNEUMATICS.md` §2.3–2.4 requires fast inhale (`60–85%` PWM) → peak dwell → slow exhale (`25–40%` PWM) → pause, plus a `20 ms / 60%` anti-stall kick-start pulse. `lungs.h` outputs a **flat constant `crank_duty = 0.24 + 0.52 * speed_norm`** with no kick-start and **no crank TDC/BDC position sensor** (so firmware cannot know whether the crank is inhaling or exhaling!).
  - **Guaranteed leaky bellows in `PRINTING.md` (§4 line 74 vs `PNEUMATICS.md` §4 line 155):** `A01` CAD wall is `1.2 mm`. `PNEUMATICS.md` slices with **3 walls (1.2 mm solid) / 100% infill**, whereas `PRINTING.md` specifies **2 walls (0.8 mm) / 0% infill** — leaving a **0.4 mm hollow air gap inside every pleat wall**!
- **Concrete Fix:** Lock lung footprints to `110×75` + `90×65 mm` (or enlarge `A01` to ≥155 mL); add a **cheap Hall sensor + magnet** (or microswitch) on `A04` crank gear so `lungs.h` knows TDC/BDC for true asymmetric inhale/exhale + 20 ms 60% kick-start; fix `PRINTING.md` §4 to **3 walls (1.2 mm) / 100% solid** for `A01`.

### M4. Hydraulic Pulse Visibility & Wet/Dry Placement Contradiction
- **Evidence:**
  - **Invisible flow in rigid acrylic mains:** `HYDRAULICS.md` §3.2 adds a 42 mL baffled de-aerator reservoir to strip all air bubbles from transparent **Thermaltake T1000 Red** coolant. At `Kamoer KPHM100` normal PWM (`~0.5–1.0 mL/s`), fluid velocity in a rigid `10 mm` ID acrylic pipe (`A = 78.5 mm²`) is only **`6–13 mm/s`**. A bubble-free, particle-free homogeneous transparent red liquid moving at 1 cm/s inside a rigid non-expanding acrylic tube **looks completely static**! (`research/fluids.md` §5.3 only gets visible wall-twitch in thin 4 mm silicone vessels, not the rigid highway.)
  - **Pump placed at upper-left in `LAYOUT.md`:** `docs/LAYOUT.md` line 69 (`pump (150, 150)`) is **upper-left** in Y-down, directly above Motor M4, Crossed-Out eye servos `(110, 470)`, and bottom cable raceways — violating the wet-zone-lowest rule (`research/electronics.md` §6.5, `STRUCTURE.md` §5).
- **Concrete Fix:** Move pump + reservoir + drip tray explicitly to **lower-left (`(150, 480)` Y-down)**; test pulse legibility in Phase 0 (either add a compliant thin-wall silicone "aneurysm" pulse chamber per `research/fluids.md` §5.3.2 at the heart exit, or intentionally meter a tiny visual bubble/indicator, or defer rigid liquid loop to Phase 3 per `docs/BUDGET.md`).

### M5. 24 mm Eyeball vs 25 mm Glass Cabochon Dome Physical Impossibility
- **Evidence:**
  - `docs/DECISIONS.md` (lines 16, 26) and `PRINTING.md` §1.5 & §6 (line 106) specify **25 mm glass cabochon domes** over printed irises (`assets/iris/`).
  - `cad/eyes/EYES.md` §6 & §8 (`eyeball_24mm_*.stl`) designed **24.0 mm OD eyeballs** with an **Ø11.0 mm recessed painted iris well** (for UV resin) and concentric eyelids wrapping a 24.0 mm sphere. A **25 mm glass cabochon is wider than the entire 24 mm eyeball** and cannot seat or clear the eyelids!
- **Concrete Fix:** Either buy **12 mm** (or **10 mm**) glass cabochons to drop into W7's existing `Ø11.0 mm` iris well (and scale `assets/iris/` prints to 11 mm), OR enlarge W7 eyeballs/yokes/lids to ≥28–30 mm (which would break the 39.5 mm depth budget). **10–12 mm cabochon in the existing 24 mm eyeball is the clean fix.**

### M6. Thermal Protection Uses Wrong Sensor & Will False-Alarm in Brisbane Summers
- **Evidence:**
  - `firmware/human_on_display/hal_esp32.h` (lines 37, 142–145): `TEMP_ADC_PIN = -1`, falling back to ESP32-S3 internal die temperature (`temperatureRead()`).
  - `firmware/human_on_display/config.h` (lines 176–177): `thermal_warn_c = 55.0f`, `thermal_crit_c = 70.0f`.
  - An ESP32-S3 die normally runs **15–25 °C above ambient**. In a 30–35 °C Brisbane summer room inside an enclosed 30 mm rear cavity, die temp will sit at **48–60 °C at idle** — triggering continuous `FAULT_THERMAL_WARN` throttling while remaining **completely blind** to overheating XL4015 buck converters, TB6612 drivers, or stalled motors!
- **Concrete Fix:** Wire a cheap 10 kΩ NTC thermistor (A$1–2) taped to the warmest XL4015 heatsink / motor bay on an ESP32-S3 ADC pin (and raise MCU die-temp fallback thresholds to `75 °C warn / 88 °C crit`).

### M7. Unmerged & Missing Repo Deliverables vs `PRINTING.md`
- **Evidence:**
  - `origin/w15-ribcage` (15 validated STLs + `RIBCAGE.md`) is **unmerged** and absent from `print/INVENTORY.md` and `print/plates/`.
  - `cad/organs/` (W8 heart/lung/flesh moulds + heart-beat actuator) is **completely missing**.
  - `print/plates/` packs **1 copy per unique STL** (`PRINTING.md` §3 line 46), so the quoted "35 plates / ~199 h / 2.4 kg" undercounts multi-copy structural parts (20 frame segments, 12 retainers, 20 adapter clips, 46 standoffs, 24 splice keys, 46 chain links, repeated gears).
- **Concrete Fix:** Merge `origin/w15-ribcage` after resolving B3/B4/B6, add W8 organ/heart-actuator CAD, then re-run `print/scripts/print_pipeline.py` with true build quantities (`qty`) so filament and time estimates reflect reality.

### M8. Motor Count & Sub-Train Topology Contradiction Across Workers
- **Evidence:**
  - `research/electronics.md`: 3× N20 + 1× pump = **4 DC channels** (2× TB6612FNG).
  - `cad/gears/GEARMAP.md`: 2× JGA25-370 (M1, M2) + 2× N20 (M3, M4) = **4 gearmotors** (M2 drives 20 gears + bellows at max **9.3 RPM = 6.4 s/breath**, 3× too slow for `config.h`'s 34 BPM tense panting!).
  - `cad/pneumatics/PNEUMATICS.md`: **1× dedicated JGA25-370 (45–60 RPM)** for lung bellows.
  - `firmware/human_on_display/hal.h`: `NUM_MOTORS = 5` (3 gear trains A/B/C + 1 lung crank + 1 pump).
  - `docs/DECISIONS.md` (W22): **28BYJ-48 steppers** for continuous light gear trains + heart escapement, **1× 12V gearmotor** for lung crank, **1× 12V peristaltic pump**.
- **Concrete Fix:** Freeze the exact actuator count in `docs/DECISIONS.md` as: **3× 28BYJ-48 steppers** (light gear trains A/B/C — quiet, brushless-like life, 19 mm deep, stall-safe) + **1× 28BYJ-48** (heart escapement) + **1× 12V right-angle gearmotor on DRV8871** (dedicated lung crank) + **1× 12V Kamoer KPHM100 on TB6612/DRV8871** (pump) + **11–12 servos on PCA9685** (9 eye + 1 ribcage + 1 throat + 1 heart-beat pusher).

---

## MINORS & NITS

- **N1. Gear Backlash Spec Drift:** `research/mechanical.md` specifies `0.15 mm` CAD backlash; `cad/gears/GEARMAP.md` implements `~0.31 mm` total mesh backlash (`0.20 mm` tooth thinning + `+0.15 mm` CD). Reconcile via `print/fit_test_kit/01_gear_mesh_test.scad` before printing 56 gears.
- **N2. Snap-Together Printable Chain Durability (`cad/gears/GEARMAP.md` §4 vs `research/mechanical.md` §3 line 140):** W5 exports 46 snap-together `mech_chain_link_8mm.stl` links; W4 explicitly warned snap-fit printed chains stretch, bind, and snap under continuous duty. Make the chain run decorative/intermittent or use M3 pin-and-roller links.
- **N3. `docs/MORNING_BRIEF.md` Unfinished Placeholders:** Contains `[fill at end]`, `[pending]`, `[more during integration]`, and still lists firmware as *"NOT compiled for ESP32 yet"* despite W21 `firmware/COMPILE.md`.
- **N4. `research/fluids.md` vs `cad/hydraulics/HYDRAULICS.md` Bulkhead Location:** `HYDRAULICS.md` §4 routes return main into a bulkhead at `(150, 150)` (Y-down upper-left) while drawing it at the bottom-left of the schematic. Update to `(150, 480)` Y-down.

---

## Cross-Worker Consistency Matrix

| Subsystem | Master / Research | CAD Package(s) | Firmware (`W10`) | Status |
|---|---|---|---|---|
| **Coordinate System** | `LAYOUT.md` Y-down (radar/pump wrong) | W5/W9 mix Y-up & Y-down; W15 Y-down | Y-down (trapped eye Y-up!) | **CONFLICT (B3)** |
| **90 mm Depth Stack** | `LAYOUT.md` 90 mm | W6 90 mm frame; W7 -3.5 mm rear clash; W11/W15 ~109 mm | n/a | **CONFLICT (B2)** |
| **MCU & Pinout** | `DECISIONS.md` ESP32-S3; W1 Pico 2 WH | W6 tray fits ESP32 + PCA9685 | Classic ESP32 pins (flash crash on S3!) | **CONFLICT (B5)** |
| **Gear Motors & Drivers** | W1 TB6612 + N20; W22 28BYJ-48 | W5 JGA25+N20; W6 horizontal 25 mm bracket | 5× Phase/Enable PWM+DIR; no steppers | **CONFLICT (B1, B5, M8)** |
| **Heart & Ratchet** | `DECISIONS.md` 28BYJ-48; W1 2× servos | W5 SG90 ratchet; `cad/organs/` missing | `GPIO 18` 45–90 ms digital pulse; no heart pusher | **CONFLICT (B6)** |
| **Ribcage Servo** | W1 MG996R | W15 (unmerged) FS90 0°/90°/180° two-stage cam | `SERVO_RIBCAGE` 0–60° cap | **CONFLICT (B7, M7)** |
| **Eyes (×5)** | `DECISIONS.md` 25 mm cabochon | W7 24 mm eyeball (Ø11 mm well), 9 servos, no endstop | 10 eye servos + required endstop (`FAULT_REVEAL_TIMEOUT`) | **CONFLICT (B7, M5)** |
| **REV4 Occluder** | `LAYOUT.md` `(795, 330)` | W5 `m=2.0` 24T vs W7 `m=1.0` 24T | Driven by Train B | **CONFLICT (B4)** |
| **Lung Drive** | `LAYOUT.md` lungs 150 / 110 mm | W5 `m=2.0` 30T vs W9 `m=2.5` 24T; 110×75/90×65 | Flat `crank_duty`, no TDC sensor, no kick-start | **CONFLICT (B4, M3)** |
| **Hydraulics** | W2 series loop, wet bay lowest | W11 36 mm drip tray (>30 mm cavity); W9 duplicate valve | No leak ADC, no rail-voltage ADC | **CONFLICT (B2, B4, M1, M4)** |
| **Wall Mount & Safety** | W22 aluminium French cleat; W4 slip clutches | W6 cleat on removable rear board; PLA+ frame in `PRINTING.md`; no slip clutches | No servo stagger; die-temp 55 °C false alarm | **CONFLICT (B8, B9, M1, M6)** |

---

## Recommended Integration Fix Sequence (Before Full-Build Spend)

1. **Freeze Master Spec (`docs/layout.json` + `docs/DECISIONS.md`):** Canonical Y-down coordinates (radar `(457, 580)`, pump `(150, 480)`), unified Z-datum table (either ~108 mm max crown or recessed heart + Plate 1 highway), exact actuator list (M8), and delete duplicate STLs (B4).
2. **Fix Hardware/Firmware Interface (`firmware/human_on_display/`):** Safe ESP32-S3 pins, TB6612/DRV8871 + 28BYJ-48 stepper HAL, `SERVO_RIBCAGE` 0–180°, optional reveal endstop, 4-servo start staggering, leak + voltage ADCs, external NTC thermistor, `OE`/`STBY`/MOSFET-kill, and lung TDC sensor + kick-start.
3. **Fix Mechanical Fit & Safety (`cad/`):** Resolve 30 mm rear cavity for lung motor (right-angle worm motor) and eye bezels (+6 mm forward collar), add TPU slip clutches to motor pinions, generate true PETG gear-carrier plates from `gear_layout.json`, fix W11 drip tray to ≤27 mm, fix `PRINTING.md` `A01` to 3 walls solid + PETG frame extension, tie aluminium cleat to a fixed structural upper rail.
4. **Land Missing CAD & Re-Plate:** Merge `origin/w15-ribcage` (after gear keep-out reconciliation), add W8 organ moulds + heart-beat pusher, and re-run `print/scripts/print_pipeline.py` with full build quantities.
5. **Execute Phase 0 Study Piece First (~A$50):** Bench-validate A1 Mini gear backlash, TPU bellows fatigue/airtightness, 12 mm cabochon eye fit, servo noise/auto-detach, and LD2450 radar tracking through cover material before committing to full-build spend.
