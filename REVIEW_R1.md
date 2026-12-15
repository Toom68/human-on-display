# INDEPENDENT REVIEW R1 — BUILDABILITY AUDIT (*HUMAN ON DISPLAY*)

**Reviewer:** R1 (Buildability — skeptical maker-space veteran)  
**Target Builder:** Beginner in Brisbane, Australia; Bambu Lab A1 Mini (180 × 180 × 180 mm, 0.4 mm nozzle, no AMS) + hand tools only; zero woodwork.  
**Repo State Reviewed:** `main` @ `1444126` (plus checked unmerged `origin/w15-ribcage`). No design files modified.

---

## Overall Verdict

**NO — a careful beginner cannot build this artwork from the current repository docs and CAD alone.**

Individual worker packages are impressively detailed in isolation, and the digital mesh checks (`trimesh`/`admesh`) are clean. However, **this is not yet an integrated buildable product** — it is a set of parallel overnight sub-projects that contradict each other on coordinate axes, motor types, MCU pins, gear modules, part ownership, and Z-stack geometry. Even before hitting those integration clashes, the core frame extension has a **physical assembly-order impossibility** (neither MDF board can be inserted into the assembled perimeter frame), **two entire CAD subsystems are missing from `main`** (all organ moulds/masters `cad/organs/`, and the unmerged `cad/ribcage/`), **43 of 48 front layer-plate tiles do not exist as STLs**, and the **65-gear field has no printed bearing-carrier plates** despite `DECISIONS.md` ruling out hand-drilling MDF.

**What IS buildable today:** With minor fixes (swapping Pico 2 WH to ESP32-S3 and 25 mm cabochons to 10–12 mm, or accepting them as throwaway), the **Phase-0 A4 study piece** (`study-piece/STUDY-PIECE.md`) is close to buildable and is by far the smartest thing in the repo. Do **not** buy parts for or print the 914 × 610 mm piece until the blockers below are resolved.

---

## Single Most Dangerous Assumption

> **"Each worker's independently validated CAD/firmware package can be assembled onto a single 914 × 610 × 90 mm board without a master integration model."**

That assumption produced **silent, cascading incompatibilities** that no single-package validator (`trimesh`, `admesh`, `arduino-cli`, `test_firmware.cpp`) can catch:
- Y-up and Y-down coordinates mixed *within the same documents* (causing 50–114 mm placement errors and rigid 12 mm acrylic pipes running straight through the trapped eye and gear clusters).
- A closed perimeter frame whose inner opening (`878 × 574 mm` front, `886 × 582 mm` rear) is smaller than the `900 × 600 mm` boards it claims to "drop in" and "lift straight off in 2 minutes".
- Firmware compiled for `ESP32S3 Dev Module` while still hardcoding classic-ESP32 GPIOs `22, 25, 26–32, 19` (non-existent pins, internal SPI flash bus, and native USB D−) and driving DC `PWM+DIR` while `DECISIONS.md` switched the gears and heart escapement to 28BYJ-48 steppers.
- A beginner quoted `~199 h` / `2.42 kg` filament / `~A$970–1,095`, when true multi-copy printing is **~6–7 kg filament (~400–500 h)**, real all-in cost with AU multi-vendor shipping + beginner tools is **~A$1,250–1,550+**, and true hanging weight is **~14–16 kg** (exceeding the 8–12 kg structural basis).

---

## Prioritized Findings

### BLOCKER (Build physically fails, crashes, or cannot be completed)

#### B1. Captured-Channel Frame Makes Board Insertion & Rear Service Physically Impossible
- **Files:** `cad/structure/01_frame_extension/frame_extension.scad:15-26, 63-83`, `cad/structure/STRUCTURE.md:140-144, 158-164`
- **Problem:**
  - `ext_w = 914.0`, `ext_h = 610.0`, `outer_shell_t = 4.5` → board pocket is `905 × 601 mm` for `900 × 600 mm` MDF boards (`0.5 mm` per side on height — Bunnings panel-saw tolerance is ±1–2 mm, so a 601.5 mm board won't fit at all).
  - Worse, `profile_2d()` puts `wall_total_t = 18.0 mm` lips **both in front of and behind** the main board (`Z=58..75` opening is `878 × 574 mm`, `Z=21.5..27.5` opening is `878 × 574 mm`), and puts a rear lip `wall_total_t - 4 = 14.0 mm` at `Z=0..12` (`886 × 582 mm` opening) **behind** the `900 × 600 mm` rear backing board!
  - `STRUCTURE.md` Step 4 assembles all 20 frame segments into a closed rectangle, Step 7 says *"Drop the main board onto the Z = 51.5 mm support ledge"*, and §5 says *"Lift the 9 mm Rear Backing Board straight off!"*. **Neither `900 × 600 mm` board can pass through an `878 × 574 mm` or `886 × 582 mm` opening.**
  - Additionally, `segment_mounting_holes()` (`frame_extension.scad:133-135`) drills vertical holes from the underside of the `7 mm` main-board ledge (`Z=44.5..52.5`), while `STRUCTURE.md:106` specifies `6G × 16 mm` wood screws — `16 mm` through `7 mm` ledge + `6 mm` MDF **pokes 3 mm out the front face**, and you cannot fit a screwdriver vertically inside a `30 mm` rear cavity anyway.
- **Concrete Fix:**
  1. Redesign `profile_2d()` as a **stepped open-rear rebate**: remove the rear inner lip at `Z=0..12` so the rear opening is full `904 × 604 mm` (`board_w/h = 896 × 596 mm` for ±2 mm Bunnings cut tolerance), allowing the `9 mm` rear backing board to actually drop in from the back and rest against the `Z=21.5` stop ledge, held solely by the 12× `frame_retainer.stl` clips.
  2. Either make the front rim (`Z=58..75`) flush at `outer_shell_t` so the `6 mm` main board drops in from the front (secured with `M3 × 10 mm` bolts into heat-set inserts from the front), OR make the main board smaller (`874 × 570 mm`) than the rear opening so it loads from the back before the backing board.

#### B2. Missing Core CAD Subsystems & 43 Unbuilt Layer-Plate Tiles
- **Files:** `cad/` (tree), `origin/w15-ribcage`, `cad/structure/STRUCTURE.md:71-72, 91`, `docs/MORNING_BRIEF.md:18-24`
- **Problem:**
  - **`cad/organs/` does not exist anywhere** (heart, big lung, small lung, throat, and flesh-patch casting moulds/masters). A beginner cannot cast a single organ.
  - **`cad/ribcage/` (17 STLs + `RIBCAGE.md`) sits unmerged on `origin/w15-ribcage`**, excluded from `main`, `PRINTING.md`, and `print/PLATES.md`.
  - **`cad/structure/02_layer_plates/` only exports 5 "representative" tiles** out of a `6 × 4` grid per layer (**48 tiles total** for Plate 1 + Plate 2). `STRUCTURE.md:91` tells the beginner to *"generate additional custom tiles for any of the 6×4 grid zones by passing your `cutouts` and `edges` parameters"* in OpenSCAD — completely unrealistic for a beginner and impossible without knowing exact cutout coordinates for every organ, eye, gear, pipe, and bellows.
  - **No master assembly booklet** exists; `docs/MORNING_BRIEF.md` still has `[fill at end]` / `[pending]` placeholders.
- **Concrete Fix:**
  1. Merge `origin/w15-ribcage` (after checking clash with heart/gears/board).
  2. Complete and merge `cad/organs/` moulds (heart, 2× lungs, throat, flesh patches) with verified A1 Mini splits (`≤180 mm`).
  3. Generate and commit **all required Plate 1 and Plate 2 tile STLs** (or replace the 48-tile grid with targeted sub-train carrier plates — see B3).

#### B3. No Printed Gear Bearing-Carrier Plates — Forces Impossible Hand-Drilling of 65 Precision Shafts
- **Files:** `docs/DECISIONS.md:9`, `cad/gears/GEARMAP.md:17, 76`, `cad/gears/layout/gear_layout.json`, `cad/structure/02_layer_plates/layer_plate_generator.scad:16`, `PRINTING.md:30, 43, 102`
- **Problem:**
  - `DECISIONS.md:9` locks: *"Centre distances locked by PRINTED bearing-carrier plates (A1 Mini XY precision), not hand-drilled board."*
  - `cad/gears/` contains **zero carrier plates** and **zero 608ZZ/MR105ZZ bearing pockets** (every gear is a plain `4.2 mm` / `5.2 mm` bore on an M4/M5 rod).
  - `cad/structure/02_layer_plates/` only has a **generic `25.0 mm` square hole grid**, which cannot mount gears at non-grid coordinates like `(596.739, 182.059)` or `(384.85, 330)` where `GEARMAP.md` relies on `<0.01 mm` center-distance accuracy.
  - Hand-drilling 65 shaft holes into 6 mm MDF with a beginner hand drill produces ±0.5–1.5 mm center-distance errors — enough to bind or skip every `m = 2.0 mm` herringbone mesh (`~0.31 mm` backlash).
- **Concrete Fix:**
  - Write a script reading `cad/gears/layout/gear_layout.json` to auto-generate **interlocking A1-Mini-sized (`≤165 mm`) printed sub-train carrier plates** with exact shaft/bearing bosses (and motor-mount flanges) for each of the 4 gear trains, bolting cleanly onto the MDF main board. Drop the redundant 48 generic 25 mm-grid tiles where carrier plates sit.

#### B4. Cross-Worker Coordinate Chaos (Y-Up vs Y-Down) & Direct Physical Clashes
- **Files:** `docs/LAYOUT.md:1-4, 28, 32, 71`, `cad/gears/GEARMAP.md:3, 46-50`, `cad/gears/layout/gear_layout.json`, `cad/pneumatics/PNEUMATICS.md:10-21`, `cad/hydraulics/HYDRAULICS.md:125-138`, `firmware/human_on_display/config.h:111-120`
- **Problem:** Workers mixed Y-up (`y=0` bottom) and Y-down (`y=0` top) across and even *within* files:
  1. **Pipe Highway runs straight through the Trapped Eye:** `LAYOUT.md:28, 32` puts Trapped Eye at `(505, 360)` (`38×38 mm` bezel → `Y=341..379`) and the rigid `12 mm` OD acrylic Supply Main at **`Y = 365 mm`** (`X = 70..865`, P2 `+24 mm`), directly occluding/colliding with the eye.
  2. **W5 Gears copied Y-down eye coords into a Y-up layout:** `gear_layout.json` flipped `M1_01` (`(300,180)→(300,430)`) and `M2_01` (`(430,280)→(430,330)`) to Y-up, but left `M2_02_trapped_eye` at `(505, 360)` (**110 mm off** from Y-up `250`) and `M3_01_rev4_occluder` at `(795, 330)` (**50 mm off** from Y-up `280`).
  3. **W9 Lung Bellows sits directly on top of W5's 20-gear M2 cluster:** `PNEUMATICS.md:17` places the `152 × 108 mm` bellows at `(554, 280)` (Y-up), directly colliding with W5's `(560, 280)` dense gear cluster (`GEARMAP.md:47`). Meanwhile `PNEUMATICS.md:18` cites Big/Small Lung at `(710, 440)` and `(400, 470)` — which are **Y-down** coordinates (putting the lungs at the *top* of the board in Y-up!).
  4. **Radar position contradicts itself 3 ways:** `LAYOUT.md:71` says `(457, 80) center-bottom` (in Y-down, `y=80` is **top**-center, colliding with flesh patch P-a!), while `config.h:111-112` uses `(457, 580)` (bottom-center).
  5. **Firmware parallax coordinate wrong by 114 mm:** `config.h:119` sets Trapped Eye to `(511, 246)` instead of `(505, 360)`.
- **Concrete Fix:**
  - Pick **one** canonical coordinate system (recommend **Y-down, top-left origin** to match `LAYOUT.md`, `d5.py`, and `config.h`), generate a single `docs/master_layout.json`, and run an automated 2D+Z bounding-box clash checker across all subsystems before exporting any final STLs. Shift the Pipe Highway (e.g. `Y=388 / 414`) or Trapped Eye (`Y=320`) so they clear by ≥15 mm, and carve a dedicated keep-out zone for the bellows `(554, 280)` in `layout_engine.py`.

#### B5. Firmware Pinout Crashes ESP32-S3 & Cannot Drive Adopted Stepper / TB6612FNG / MOSFET Hardware
- **Files:** `firmware/human_on_display/hal_esp32.h:17-38, 72-84, 118-136`, `firmware/COMPILE.md:6-8`, `docs/DECISIONS.md:38, 55-57, 71-73`, `research/electronics.md:10-23`
- **Problem:**
  1. **ESP32-S3 boot/flash crash:** `DECISIONS.md:55` and `COMPILE.md:3` target **ESP32-S3-DevKitC-1**, yet `hal_esp32.h:19-34` still assigns classic-ESP32 pins: `I2C_SCL = 22` and `MOTOR_PWM[0] = 25` (**do not exist on ESP32-S3**), `MOTOR_PWM[1..2] = 26, 27` and `MOTOR_DIR[0] = 32` (**internal SPI Flash/PSRAM bus — touching these crashes/hangs the chip**), and `REVEAL_ENDSTOP_PIN = 19` (**native USB D−**). `COMPILE.md:7` tells the beginner to fix `Esp32Pins` themselves without providing a valid ESP32-S3 pinout.
  2. **Zero 28BYJ-48 stepper support:** `DECISIONS.md:38, 72` moved the heart escapement AND continuous light gear trains to **28BYJ-48 steppers + ULN2003** (4 GPIO coils each, or I2C expander), but `hal_esp32.h` only implements `PWM + DIR` for 5 DC motors and a raw `45–90 ms` digital pulse on `HEART_PULSE_PIN` (`GPIO 18`) — which cannot drive a 28BYJ-48 stepper OR an SG90 servo (`GEARMAP.md:50`).
  3. **TB6612FNG pin-protocol mismatch:** `hal_esp32.h:26` cites `TB6612FNG`, which requires **3 pins per channel (`IN1`, `IN2`, `PWM`) + `STBY`**, not 2-pin `PWM + DIR`.
  4. **No servo-rail MOSFET kill switch:** `DECISIONS.md:71` adopted a P-MOSFET high-side switch on the 6 V servo rail (`COMMUNITY_VALIDATION.md:105`), but `hal_esp32.h` has no pin or control logic for it.
  5. **No unified wiring diagram:** `research/electronics.md` was written for **Pico 2 WH + Rd-03D + N20s**, leaving the beginner with zero wiring schematic for the actual **ESP32-S3 + HLK-LD2450 + PCA9685 + ULN2003 + TB6612FNG + MOSFET** stack.
- **Concrete Fix:**
  - Update `Esp32Pins` in `hal_esp32.h` to verified safe ESP32-S3 GPIOs (e.g., `GPIO 4–18, 21, 38–42`, avoiding `0, 3, 19–20, 26–37, 45–46`), add a real 28BYJ-48 stepper driver (using a cheap PCF8574/MCP23017 I2C expander if GPIO-tight), fix TB6612FNG `IN1/IN2/PWM` output, add the `SERVO_PWR_EN` MOSFET pin, and ship one verified `docs/WIRING.md` schematic.

#### B6. Duplicate & Geometrically Incompatible Parts Across Workers
- **Files:** `cad/gears/GEARMAP.md` vs `cad/eyes/EYES.md` vs `cad/pneumatics/PNEUMATICS.md` vs `cad/hydraulics/HYDRAULICS.md` vs `cad/structure/STRUCTURE.md`
- **Problem:** Four critical assemblies were engineered twice by different workers with **incompatible geometry**, and *both* versions are currently packed into `print/PLATES.md`:
  1. **REV4 Occluding Gear:** W5 (`anchor_rev4_occluder_5t_z24.stl`) uses a **24T module 2.0** rear spur gear centered at `(795, 330)`; W7 (`rev4_occluding_gear.stl`) uses a **24T module 1.0** rear pinion mounted on `rev4_gear_mount.stl` at `ΔX = +26 mm` (`(821, 330)`). **Module 1.0 cannot mesh with Module 2.0.**
  2. **Lung Bellows Crank Gear & Pinion:** W5 (`anchor_bellows_crank_m2.0_z30_p.stl`) is **30T m=2.0** driving 19 other field gears in Train M2; W9 (`A04_crank_gear_24t_m25_petg.stl` + `A05`) is **24T m=2.5** on its own dedicated motor with variable inhale/exhale/pause PWM. Both occupy `(430, 330)`.
  3. **Peristaltic Pump Mount:** W6 (`peristaltic_pump_mount.stl`) assumes a `27.5 mm` motor fitting inside the 30 mm cavity with no board cutout; W11 (`04_pump_cradle.stl` + `06_pump_drip_tray.stl`) assumes a `42.5 mm` Kamoer KPHM100 recessed through a **board cutout slot**.
  4. **Throat Artery Valve:** W9 (`B08_artery_valve_wheel_petg.stl`, 30 mm 6-spoke saddle clamp for 12 mm pipe) vs W11 (`03_valve_*.stl`, 5-part 43 mm 8-spoke TPU diaphragm valve with 4 mm barbs).
- **Concrete Fix:**
  - Pick ONE authoritative owner per interface, delete the duplicate STLs from `print/PLATES.md`, and reconcile:
    - Keep **W7's `rev4_gear_mount` + offset hub**, but change `rev4_occluding_gear.stl` rear pinion to **module 2.0** at W5's exact center distance.
    - Keep **W9's dedicated lung crank (`A04`/`A05`)** decoupled from W5 Train M2 so breathing pauses/sighs don't freeze 20 unrelated field gears.
    - Delete W6's `peristaltic_pump_mount.stl` (keep W11's `04_pump_cradle` + `06_pump_drip_tray`) and delete W9's `B08` (keep W11's `03_valve_*` as a dry/sealed prop).

---

### MAJOR (Causes serious failure, rework, safety hazard, or budget/schedule blow-up)

#### M1. Eye Module Depth (`39.5 mm`) & Square Board Cutouts Violate Zero-Woodwork + Z-Stack
- **Files:** `cad/eyes/EYES.md:5, 31-38`, `cad/structure/STRUCTURE.md:14-26, 159`
- **Problem:**
  - Every eye module extends `38.5–39.5 mm` behind its front bezel (`Z=0`).
  - If mounted to the `6 mm` Main Board (`Z=51.5..57.5`), `57.5 - 39.5 = 18.0 mm` — **crashing 3.5 mm through the `9 mm` Rear Backing Board (`Z=12..21`)**.
  - If mounted to Plate 1 (`Z=71.0`) or Plate 2 (`Z=83.0`), the `60 × 60 mm` square housing still plunges straight through the `6 mm` MDF Main Board, requiring **five precision `60 × 60 mm` square cutouts** (plus an `82 × 44 mm` pump slot and `12 × 16 mm` throat slot) in MDF.
  - `STRUCTURE.md:159` suggests a *"hand drill + hole saw / coping saw"*, but a **coping saw has a ~120 mm throat depth and cannot reach `(440, 330)` in the center of a `900 × 600 mm` board**! A round hole saw large enough for a `60 × 60 mm` square (`Ø85 mm`) leaves nothing for the `60 × 60 mm` bezel to screw into.
- **Concrete Fix:**
  - Redesign eye housing rear bodies to be **cylindrical (`Ø56 mm` body inside a `68 × 68 mm` square front flange)** so a beginner can drill clean `Ø58–60 mm` circular holes anywhere on the MDF with a single A$15 Bunnings hole saw, and mount the front bezel on Plate 1 (`Z=71 mm`) so the rear plate stops at `Z=31.5 mm` (leaving `10 mm` wire clearance inside the rear cavity).

#### M2. Kmart Frame Adapter Clips (`frame_adapter.scad`) Have Impossible Screwdriver Access & Backwards Reach
- **Files:** `cad/structure/05_frame_adapter/frame_adapter.scad:38-63`, `cad/structure/STRUCTURE.md:162-163`
- **Problem:**
  - `STRUCTURE.md` Step 8 installs Plate 1 (`Z=67.5`) and Plate 2 (`Z=80.0`), then Step 9 places the Kmart frame at `Z=75..90` and tells the builder to *"drive short 3.0 × 10 mm screws into the Kmart MDF rear edge"* through `frame_adapter_clip_straight.stl` sitting at `Z=75`. With the main board at `Z=57.5` and Plate 2 at `Z=80.0`, **there is zero clearance behind `Z=75` to insert a screwdriver**.
  - Furthermore, `frame_adapter_clip_straight` reaches `X = 18..40 mm` *inward* from the outer edge, assuming the Kmart frame moulding overlaps inward past `18 mm` — most Kmart poster frames have a ~20–25 mm outer moulding whose rear rebate sits at `X = 8..22 mm`, so the screw slot at `X = 24.5..33.5 mm` will **miss the Kmart frame completely into thin air**!
- **Concrete Fix:**
  - Attach the Kmart frame to the printed extension **before** installing the main board / front plates (or use external low-profile L-clips screwed into the outer perimeter of the extension, or bond/clamp into the Kmart frame's existing rear rebate channel from behind with the frame face-down on a bench before Step 7). Verify actual Kmart frame moulding width first.

#### M3. Motor Mount & Electronics Tray Hardware Mismatches (`rear_cavity_modules.scad`)
- **Files:** `cad/structure/03_rear_cavity/rear_cavity_modules.scad:28-128, 185-225`, `docs/DECISIONS.md:38-39, 71-73`
- **Problem:**
  1. **No 28BYJ-48 stepper mount exists** anywhere in `cad/structure/`, despite `DECISIONS.md:38, 72` adopting 28BYJ-48 steppers for the heart escapement and continuous light gear trains.
  2. **`motor_bracket_25mm.stl` mounts a 25 mm motor HORIZONTALLY** (shaft parallel to the MDF board), with no right-angle gearbox or bevel gear to drive front gears whose shafts are perpendicular to the board! And `DECISIONS.md:39` specifies a **37 mm gearmotor** for the lung crank, which neither fits `motor_bracket_25mm` nor fits inside the 30 mm rear cavity!
  3. **`electronics_tray.stl` cannot fit the actual electronics:** Bay 2 is `56.5 mm` long (`esp_ox - 2.5` to `esp_ox + 56.5`), whereas **ESP32-S3-DevKitC-1 is `69 × 25.4 mm`** (12.5 mm too long!). Bay 3 (`54 × 82 × 16 mm`) must somehow hold 2× buck converters (incl. 10 A 6 V servo buck), 3–4× ULN2003 stepper boards, 1–2× TB6612FNG boards, P-MOSFET switch, 2200 µF bulk caps, 5 A fuse holder, and terminal blocks — physically impossible in `54 × 82 mm`.
- **Concrete Fix:**
  - Standardize lung drive on the **25 mm JGA25-370** (which `PNEUMATICS.md:100` already proved has 3.1–3.8× torque margin) mounted perpendicular through a recessed board pocket (or use a right-angle worm gearmotor that fits inside 30 mm).
  - Add a TPU-isolated **28BYJ-48 perpendicular mount**.
  - Split `electronics_tray.stl` into two modular `155 × 110 mm` trays (Logic/Servo tray sized for `72 mm` ESP32-S3 + PCA9685; Power/Drivers tray for bucks, ULN2003s, TB6612FNG, fuse, MOSFET).

#### M4. Real Print Volume (~6–7 kg / 400–500 h) & Real Weight (~14–16 kg) Exceed Design Basis
- **Files:** `print/PLATES.md:3-5`, `docs/BUDGET.md:8`, `cad/structure/STRUCTURE.md:3, 31-49, 140-144`, `cad/structure/validation_report.json`
- **Problem:**
  - `print/PLATES.md:3-5` quotes **35 plates / 198.6 h / 2.42 kg filament**, but only plates **1 copy of each unique STL**. Counting actual required quantities (`20` frame segments ≈ 1.8 kg, `48` layer-plate tiles ≈ 2.9 kg, `172` gear/chain/spacer instances ≈ 0.41 kg, eyes 0.23 kg, multi-copy hydraulics ≈ 0.7 kg, pneumatics 0.35 kg, ribcage ~0.2 kg, standoffs/clips ~0.3 kg, plus missing organ moulds) totals **~6.5–7.5 kg of filament (~A$190–250, not A$87)** and **~400–500+ print hours** (~6–8 weeks of beginner evenings/weekends).
  - Real assembled mass: `9 mm` MDF (`3.65 kg`) + `6 mm` MDF (`2.43 kg`) + Kmart frame (`~1.6 kg`) + printed parts (`~5.5–6.5 kg`) + silicone/FX (`~0.9 kg`) + motors/servos/300+ fasteners (`~1.2 kg`) + fluid/pipes (`~0.5 kg`) = **~15–16.5 kg**, exceeding `STRUCTURE.md`'s `8–12 kg` structural/cleat basis.
  - Worse, the entire ~12 kg front artwork hangs cantilevered off the removable `9 mm` backing board via **12× M3 printed PLA/PETG clips** + 6× M4 bolts, and lifting a **15+ kg liquid-filled 914 × 610 mm frame** overhead off a French cleat while unclipping a rear tether is a **two-person lift** and drop hazard.
- **Concrete Fix:**
  - Drop the 48 full-coverage printed layer-plate tiles (saves **~2.5 kg weight, ~2.5 kg PETG, ~100+ h print time**); paint the 6 mm MDF main board matte black and print only compact gear-train carrier plates.
  - Replace the `9 mm` MDF rear service door with **3 mm masonite/ply** (or 6 mm ply) and bolt the **Bunnings Hangman 45 kg aluminium French cleat** directly to a dedicated **structural cross-batten tied to the main board**, NOT to a removable service door! That cuts total weight to **~9–11 kg** and lets you open a light rear hatch without unbolting the wall-hanging load path.

#### M5. Slicer Setting Contradictions Will Cause Bellows Failure & Weeping Coolant Loops
- **Files:** `PRINTING.md:74, 89`, `print/PLATES.md:47-52`, `cad/pneumatics/PNEUMATICS.md:155`, `cad/hydraulics/HYDRAULICS.md:82-89`, `docs/COMMUNITY_VALIDATION.md:22, 36`
- **Problem:**
  1. **Bellows wall conflict:** `PNEUMATICS.md:155` requires **3 walls (`1.2 mm` solid), 100% infill, aligned rear seam**. `PRINTING.md:74, 89` tells the beginner **2 walls (`0.8 mm`), 0% infill, randomised seams** — directly triggering the `0.8 mm` TPU overhang failure documented in `COMMUNITY_VALIDATION.md:36`.
  2. **Porous hydraulic fittings:** `HYDRAULICS.md:84-86` mandates **5 perimeters, 100% rectilinear infill, flow 1.02, 245–255 °C, ≤30% fan, random seam** for wetted PETG parts. `print/PLATES.md:48-52` schedules `plate_30`–`plate_34` at **`4w / 25%` infill** — which will weep staining red coolant through inter-layer pores.
- **Concrete Fix:**
  - Lock `PRINTING.md` and `print/scripts/print_pipeline.py` to `PNEUMATICS.md` (`1.2 mm` 3-wall solid TPU) and `HYDRAULICS.md` (5-wall 100% rectilinear PETG on wetted plates, split from dry clamps/gutters).

#### M6. AU Cost Realism: Missing Multi-Vendor Shipping, Beginner Tools, Filament & Silicone Margin
- **Files:** `docs/BUDGET.md:4-18`, `study-piece/STUDY-PIECE.md:81-113`, `docs/FABRICATION.md:53-55`
- **Problem:**
  - `BUDGET.md` totals **A$970–1,095** ex-shipping, under-budgeting filament by ~A$100–160 (M4), omitting **AU multi-supplier shipping across 6–10 vendors (~A$80–150)**, omitting a **2nd Ecoflex kit** (`FABRICATION.md:53` notes only `40 g` margin out of `910 g` — one bad pour forces another A$66 + freight), and omitting **essential tools** a beginner with "only hand tools" must buy: soldering iron + heat-set tips (~A$40), 0.01 g scale (~A$15), multimeter (~A$20), hole saw + wire strippers/Dupont crimps (~A$45), nitrile gloves/cups/respirator (~A$30).
  - Realistic full-build spend for a Brisbane beginner is **A$1,250–1,550+**.
  - Even Phase 0 (`STUDY-PIECE.md:86-96`, "A$53.54") splits 5 items across **4 separate suppliers** (IKEA, Core Electronics, Little Bird, Barnes Biggera Waters — which is a 150 km round-trip to the Gold Coast or DG freight), adding **A$25–50+ in postage/fuel** before Tier 2 consumables (+A$54.94 + postage).
- **Concrete Fix:**
  - Add a **Shipping + Tools + 15% Reprint/Recast Contingency** row to `BUDGET.md` so the user sees the honest ~A$1,300–1,550 full-vision figure upfront, and consolidate Phase 0 onto **Core Electronics + Bunnings + IKEA** (2–3 stops max).

#### M7. Phase-0 Study Piece Buys Non-Reusable Parts & Tests Wrong Silicone Chemistry
- **Files:** `study-piece/STUDY-PIECE.md:86-112`, `docs/DECISIONS.md:55`, `docs/FABRICATION.md:36-40`, `assets/iris/README.md:3-6`
- **Problem:**
  - `STUDY-PIECE.md:91` buys a **Pico 2 WH** claiming *"carries to big build"*, but `DECISIONS.md:55` switched the main build to **ESP32-S3-DevKitC-1**.
  - `STUDY-PIECE.md:108` buys **25 mm glass cabochons** (*"+9 spares for main build's 5 eyes"*), but W7's eyeballs are `Ø24 mm` with an `Ø11 mm` iris well (`FABRICATION.md:36-40` switched to **10 mm cabochons**).
  - `STUDY-PIECE.md:94, 98` uses **Polytek PlatSil Gel-00** (6-minute pot life — ~3–4 minutes in Brisbane summer, terrifying for a first-time caster!) instead of **Smooth-On Ecoflex 00-30** (45-min pot life), so Phase 0 does **not** actually validate Ecoflex cure inhibition on the builder's PLA.
- **Concrete Fix:**
  - Switch Phase 0 MCU to **ESP32-S3-DevKitC-1** (or switch main firmware back to Pico 2 WH if preferred), switch Phase 0 cabochons to **10–12 mm** matching W7 eyeballs, and either use an **Ecoflex 00-30 trial kit** for Phase 0 or explicitly flag PlatSil Gel-00's 3–4 min Brisbane summer pot life and note it does not replace Ecoflex G1 testing.

---

### MINOR (Causes confusion, wasted time, or rework during build)

#### m1. Fit-Test Kit Tests Wrong Gear Specs, Wrong Insert Size & Misstates Print Time by 7×
- **Files:** `print/fit_test_kit/FIT_TEST_INSTRUCTIONS.md:3, 9-15`, `print/PLATES.md:19-20`, `cad/structure/01_frame_extension/frame_extension.scad:42`
- **Problem:**
  - `FIT_TEST_INSTRUCTIONS.md:3` promises `~45 g / 2–2.5 hours`, while `PLATES.md:19-20` shows `plate_01 + plate_02` = **`194.6 g` / `16h 46m`** (7× longer!).
  - Tests `25°` helix / `0.15 mm` backlash gears and `608ZZ/MR105ZZ` bearings, neither of which `cad/gears/` actually uses (`20°` helix / `0.31 mm` backlash / plain `4.2 mm` bores).
  - Tests M3 heat-set insert bores `3.8 / 4.0 / 4.2 mm`, whereas `frame_extension.scad:42` uses **`4.6 mm`** (Voron standard M3×5×4.6 OD).
- **Concrete Fix:** Regenerate the fit-test kit directly from production parameters (`20°` helix `m=2.0/2.5`, `4.2/5.2 mm` shaft bores, `4.4/4.6/4.8 mm` M3 insert bores) and trim coupon thickness so it genuinely prints in ≤3 hours.

#### m2. Servo Count Inconsistency Across Docs (9 vs 12 vs 13 vs 14 Servos)
- **Files:** `research/electronics.md:17`, `docs/BUDGET.md:10`, `cad/eyes/EYES.md:38`, `docs/FIRMWARE.md:100-108`
- **Problem:** `electronics.md` & `BUDGET.md` budget `13× FS90MG + 1× MG996R = 14`; `EYES.md` uses `9` eye servos (+ `1` throat strain in W9 + `1` ribcage in W15 = `11`, or `12` with W5's escapement servo); `FIRMWARE.md:105` maps a `Hidden Eye Pan` servo (`ch 9`) that **does not exist** in W7's 1-servo `eye_hidden.scad` (`EYES.md:52`).
- **Concrete Fix:** Lock the canonical servo table to **11 servos** (`9` eye + `1` throat strain + `1` MG996R ribcage, plus `1` spare = 12 bought) and remove phantom `ch 9` (Hidden Eye Pan) from `FIRMWARE.md`.

#### m3. Service Access for Bellows & Pump Tubing Requires Full Wall Unmount
- **Files:** `cad/structure/STRUCTURE.md:140-144`, `docs/COMMUNITY_VALIDATION.md:44, 148-159`, `cad/hydraulics/HYDRAULICS.md:153`
- **Problem:** `COMMUNITY_VALIDATION.md` flags both the TPU bellows (`A01`) and peristaltic pump tube as wear consumables. Replacing the pump tube requires lifting the 15 kg piece off the wall and laying it **face-down on towels** over delicate silicone organs, eyes, and rigid acrylic pipes! Meanwhile `A01` is clamped with **16× M3 bolts + nuts** (`PNEUMATICS.md:171`), not a 5-minute tool-free quick-swap cartridge.
- **Concrete Fix:** Add removable **front-access stand-off feet** (4 temporary M4 posts screwed into frame corners so the piece can safely lie face-down without crushing organs), and convert `A01`'s cuffs to 2-bolt split clamps or stainless hose clips.

#### m4. Rear Cavity Drip-Tray Physics & Dual-Board Bulkhead Depth
- **Files:** `cad/structure/03_rear_cavity/rear_cavity_modules.scad:232-250`, `cad/hydraulics/HYDRAULICS.md:22, 59, 172`
- **Problem:** W6's `peristaltic_pump_mount.stl` has an `8 mm` lip around a **vertical** floor (holds almost nothing when hanging upright). W11's `04_bulkhead_body.stl` is `66.8 mm` long (`HYDRAULICS.md:59`), which sticks `~30 mm` out the front AND `~30 mm` into the rear `30 mm` cavity — leaving zero bend radius for silicone tubing before hitting the rear backing board!
- **Concrete Fix:** Shorten `04_bulkhead_body` to `36–40 mm` total length or use low-profile 90° barbed bulkhead elbows in the rear cavity.

#### m5. `A02` / `A03` Bellows Frame at `174 mm` Risks A1 Mini Purge-Line Collision
- **Files:** `PRINTING.md:18`, `print/INVENTORY.md:24-25`
- **Problem:** `A02_bellows_base_frame_petg.stl` (`174 × 163 mm`) and `A03` (`174 × 27 mm`) leave only `3 mm` per side on the A1 Mini's `180 × 180 mm` bed, risking collision with Bambu's front purge line or bed-edge warping in PETG.
- **Concrete Fix:** Trim `A02`/`A03` outer flange length by `6–8 mm` (or split `A02` into two dovetailed halves) to stay comfortably `≤165 mm`.

---

### NIT (Polish / clarity improvements)

- **N1. `docs/MORNING_BRIEF.md` has unfilled template stubs:** Lines 5, 18–24, 38, 44, 47 still contain `[fill at end]`, `[pending]`, and `[more during integration]` even though W12, W17, W19, W21, and W22 are merged. Update before handing to the user.
- **N2. `cad/structure/STRUCTURE.md` BOM marks every single Bunnings fastener `UNVERIFIED`:** Lines 97–110 leave all 12 hardware rows unpriced, even though `research/mechanical.md` already verified AU fastener kits. Cross-link to `research/mechanical.md`.
- **N3. `cad/hydraulics/HYDRAULICS.md:125` schematic header says `Y up` while plotting Y-down coordinates:** `(855, 140)` is drawn at top-right and `(400, 470)` at bottom-center while the header says `Y up`. Fix the header to `Y down`.
- **N4. `study-piece/STUDY-PIECE.md:12` quotes obsolete main-piece numbers:** Says *"~A$300 and 70–95 hours of A1 Mini print time"*, contradicting `docs/BUDGET.md` (`~A$970–1,095`) and `print/PLATES.md` (`198.6 h` 1-of-each / `400+ h` real). Sync the numbers.

---

## Recommended Integration Sequence Before Any Beginner Spends a Dollar

1. **Freeze one `docs/master_layout.json` (Y-down)** and run an automated 2D+Z clash check across gears, eyes, bellows, pipe highway, heart/ribcage, and radar.
2. **Fix the 6 Blockers** in order: (a) open-rear `frame_extension.scad` profile, (b) deduplicate REV4/crank/pump/valve STLs, (c) generate gear sub-train carrier plates from `gear_layout.json`, (d) fix `hal_esp32.h` for ESP32-S3 + 28BYJ-48 + TB6612FNG + MOSFET + write `docs/WIRING.md`, (e) merge `w15-ribcage` and create `cad/organs/` moulds.
3. **Align Phase 0 (`study-piece/`)** to ESP32-S3 + 10–12 mm cabochons so 100% of Phase-0 parts genuinely carry forward, and have the beginner build Phase 0 first.
