# HUMAN ON DISPLAY — System Integration Reconciliation (W20)

**Status:** Pre-human-review master integration audit (branch `integration-fixes`).  
**Scope:** Reconciles all merged subsystem packages on `main` (`W1` electronics, `W2` fluids, `W5` gears, `W6` structure, `W7` eyes, `W9` pneumatics, `W10` firmware, `W11` hydraulics, `W21` compile check, `W22` community validation) plus unmerged `origin/w15-ribcage` (`W15`).  
**Companion artifacts:**
- Machine-readable master positions: `docs/integration_positions.json`
- Unified electrical & pin specification: `docs/WIRING.md`

> **EXECUTIVE VERDICT — DO NOT START FULL-BOARD PRINTING YET.**  
> Individual subsystem STLs are digitally watertight and fit the 180×180 mm A1 Mini bed, **but 15 cross-subsystem integration BLOCKERS exist**, driven by:
> 1. **Y-axis coordinate flip (`Y-up` vs `Y-down`)** between `LAYOUT.md` (Y-down), `W5` gears (Y-up), and `W9` pneumatics (declared Y-up, partially unconverted).
> 2. **90 mm Z-depth envelope overrun** in almost every front region (`94–117 mm` actual vs `90 mm` target).
> 3. **Physical 3D collisions** between `W5` gears, `W6` layer plates, `W7` eye housings, `W9` bellows, `W11` pipe highway / drip gutter, and `W15` ribcage.
> 4. **Interface conflicts** (bellows crank `m=2.0 Z=30` vs `m=2.5 Z=24`; REV4 occluder `m=2.0` vs `m=1.0`; 6 DC motors vs 4 TB6612 channels; classic ESP32 pins vs ESP32-S3 — pinout now fixed).
> 5. **Missing packages on `main`:** `W8` silicone organs CAD is not merged, leaving heart/lung fluid attachments and exact organ-backplate clearances unspecified; `W15` ribcage is only on branch `origin/w15-ribcage`.

---

## 0. Canonical Coordinate System

All coordinates in this document and `docs/integration_positions.json` use ONE canonical frame:
- **Origin `(0, 0)`:** Top-left corner of the `914 × 610 mm` Main Board front face (viewed from front).
- **`+X`:** Left → Right (`0 .. 914 mm`).
- **`+Y`:** Top → Bottom (`0 .. 610 mm`, **Y-down**, matching `docs/LAYOUT.md`, `concepts/sketches/d5.py`, `W7`, `W10`).
- **`+Z` (`z_local`):** `0 mm` at Main Board front face; `+Z` forward toward viewer; `-Z` rearward into the 30 mm service cavity. W6 wall-referenced `Z_wall = z_local + 57.5 mm`.
- **Conversion from Y-up packages (`W5`, `W9`, `W6` rear):** `y_canonical = 610.0 - y_up`.

---

## 1. Master Position Map & Discrepancy Audit (>5 mm Flagged)

Full machine-readable records (with source coordinates, bounding boxes, and Z ranges) live in `docs/integration_positions.json`. Every component with `> 5 mm` discrepancy across packages is flagged below:

| Component | Canonical XY (mm) | Source Positions (converted to Y-down) | Max Δ (mm) | Status |
|---|---:|---|---:|---|
| **Heart center** | `(190, 240)` | LAYOUT `(190,240)`, W15 `(190,240)` | 0.0 | **MATCH** |
| **Ribcage footprint** | `X=26..262, Y=172..322` | LAYOUT `X=130..260, Y=170..320` vs W15 `X=26..262, Y=172..322` | **51.0** | **BLOCKER** (W15 servo mount extends to `X=26`, overlaps W5 worm) |
| **Heart escapement** | `(280, 310)` | LAYOUT/W15 `(280,310)` vs W5 `y_up=310 → (280,300)` | **10.0** | **BLOCKER** (Y-up/Y-down flip) |
| **Aux escapement** | `(330, 230)` | LAYOUT `(330,230)` vs W5 `mech_escapement_anchor (280,269)` | **63.4** | **BLOCKER** |
| **Bellows unit** | `(554, 280)` | LAYOUT `(540→554,280)` (fixed), DECISIONS `X=554`, W9 `y_up=280 → (554,330)` | **51.9** | **BLOCKER** (W9 Y-up puts bellows over pipe highway) |
| **Bellows crank gear** | `(430, 280)` | LAYOUT `(430,280)`, W5 `y_up=330 → (430,280)`, W9 `y_up=330 → (430,280)` | 0.0 | **SPEC BLOCKER** (`W5 m=2.0 Z=30` vs `W9 m=2.5 Z=24`) |
| **Bellows motor pinion** | `(384.9, 280)` vs `(401.6, 313.8)` | W5 `M2_00 (401.6,313.8)` vs W9 `A02 (384.85,280)` | **37.7** | **BLOCKER** (duplicate motor/pinion) |
| **Lung BIG** | `(710, 440)` | LAYOUT `(710,440)` *(W8 organs CAD not on main)* | — | **UNVERIFIED** (W8 missing) |
| **Lung SMALL** | `(400, 470)` | LAYOUT `(400,470)` *(W8 organs CAD not on main)* | — | **UNVERIFIED** (W8 missing) |
| **Throat** | `(855, 140)` | LAYOUT/W11 `(855,140)`, W9 `y_up=470 → (855,140)` | 0.0 | **MATCH** |
| **Voice machine** | `(872, 260)` | LAYOUT `(872,260)`, W9 `y_up=350 → (872,260)` vs W5 `mech_voice_pulley (855,175)` | **86.7** | **BLOCKER** (W5 pulley misplaced) |
| **Eye 0: Dominant** | `(370, 140)` | LAYOUT, W7, W10 `(370,140)` | 0.0 | **MATCH** |
| **Eye 1: REV4** | `(795, 330)` | LAYOUT/W7/W10 `(795,330)` vs W5 `M3_03_rev4_occluder y_up=330 → (795,280)` | **50.0** | **BLOCKER** (W5 Y-up flip + module mismatch) |
| **Eye 2: Crossed-Out** | `(110, 470)` | LAYOUT, W7, W10 `(110,470)` | 0.0 | **MATCH** |
| **Eye 3: Trapped** | `(505, 250)` | `d5.py`/W5 `(505,250)`; **FIXED** LAYOUT/W7 `(505,360→250)` & W10 `(511,246→505,250)` | **0.0** *(was 114.2)* | **FIXED IN DOCS & FW** |
| **Eye 4: Hidden** | `(440, 330)` | LAYOUT, W7, W10 `(440,330)` | 0.0 | **MATCH** |
| **Supply Main** | `X=70..865, Y=365` | LAYOUT `Y=365`, W11 `Y=365` | 0.0 | **MATCH** |
| **Return Main** | `X=70..865, Y=391` | **FIXED** LAYOUT `392→391` to match W11 `365+26=391` | **0.0** *(was 1.0)* | **FIXED IN DOCS** |
| **Throat Valve** | `(770, 300)` | LAYOUT/W11 `(770,300)`, W9 `B08 y_up=310 → (770,300)` | 0.0 | **CLASH & DUPLICATE** (hits REV4 eye; duplicate W9/W11 part) |
| **Peristaltic Pump (rear)** | `(150, 460)` | **FIXED** LAYOUT `(150,150→460)`, W11 `y_up=150 → (150,460)`, W6 `~(135,475)` | 21.2 *(was 325.3)* | **FIXED IN DOCS** (W6 bay ~21 mm offset OK) |
| **Electronics Tray (rear)** | `(767, 120)` | **FIXED** LAYOUT `(700→767,120)` to match W6 right dry zone `X=640..895` | **0.0** *(was 67.5)* | **FIXED IN DOCS** |
| **mmWave Radar (rear)** | `(457, 580)` | **FIXED** LAYOUT `(457,80→580)` to match W10 `config.h (457,580)` | **0.0** *(was 500.0)* | **FIXED IN DOCS** |
| **Cam Tapper** | `(596.7, 427.9)` vs `(655, 500)` | W5 `(596.7,427.9)` vs LAYOUT `(655,500)` | **92.7** | **BLOCKER** (misses Flesh P-b) |
| **Worm Drive** | `(75, 300)` vs `(60, 300)` | W5 `(75,300)` vs LAYOUT `(60,300)` | **15.0** | **BLOCKER** (collides with W15 ribcage) |
| **Chain Run** | `Y=542..552` vs `Y=556..570` | W5 `X=652..804, Y=542..552` vs LAYOUT `X=660..810, Y=556..570` | **16.1** | **WARNING** (minor) |
| **Jammed Gear (Left)** | `(255, 395)` vs `(260, 390)` | W5 `(255,395)` vs LAYOUT `(260,390)` | **7.1** | **WARNING** (minor) |
| **Jammed Gear (Right)** | `(720, 395)` vs `(700, 210)` | W5 `y_up=215 → (720,395)` vs LAYOUT `(700,210)` | **186.1** | **BLOCKER** (W5 Y-up flip puts it under Return Main / Lung Big) |
| **Motors M1–M4** | W5 vs LAYOUT | LAYOUT: `A(280,310), B(300,180), C(560,300), D(480,100)` vs W5: `M1(300,180), M2(401.6,313.8), M3(560,300), M4(124.2,235.1)` | **356–380** | **BLOCKER** (W6 rear cavity motor slots must match final W5/W9 positions) |

---

## 2. 3D Collision Scan (STL Validation BBoxes + Canonical Positions)

Bounding boxes were extracted from `cad/gears/layout/stl_validation_report.json`, `cad/eyes/validation_report.json`, `cad/pneumatics/stl/*/part_*_validation.json`, `cad/hydraulics/validation_report.json`, `cad/structure/validation_report.json`, and `origin/w15-ribcage:cad/ribcage/RIBCAGE.md`. Minimum 3D signed clearance `< 3.0 mm` (negative = solid penetration) is flagged **BLOCKER**:

| Subsystem Pair | Worst Offending Components | Min Clearance (mm) | Root Cause & Action |
|---|---|---:|---|
| **W5 Gears vs W6 Layer Plates** | `P1` gears (`z_local=1..7.5`) & `P2` gears (`z_local=10..17`) vs W6 Plate 1 (`z=10..13.5`) & Plate 2 (`z=22.5..25.5`) | **-7.0 mm** (96 gear/plate pairs) | **BLOCKER:** W5 `P2` (`z=10..17`) overlaps W6 Plate 1 (`z=10..13.5`) across the ENTIRE board! W5 `P1/P2/P3` planes (`1/10/18`) were never aligned to W6 cavity bands (`0..10`, `13.5..22.5`, `25.5+`). Also `layer_plate_generator.scad` only defines 14 cutouts vs 65 gear shafts. |
| **W15 Ribcage vs W5 Gears** | W15 ribcage servo/base (`X=26..262, Y=172..322, z=0..51`) vs W5 `M4_02` (`(75,300)`), `M4_03`, `M4_01`, `M1_01..M1_05` | **-26.2 mm** (29 pairs) | **BLOCKER:** W15's rear-left servo bracket extends to `X=26`, directly colliding with W5's vertical worm drive `(75,300)` and M4 drive gears. Heart `(190,240)` also overlaps W5 `M1_03/M1_05/c190` cluster (`-21 mm`). |
| **W7 Eyes vs W5 Gears** | (a) REV4 Eye `(795,330)` vs W5 `M3_03` `(795,280)` (missed by 50 mm); (b) Trapped Eye `(505,250)` vs W5 `M2_02` `(505,250)` & `M2_03`; (c) Hidden Eye `(440,330)` vs W5 `M2_00` `(401.6,313.8)` & `M2_01_crank` `(430,280)` | **-28.4 mm** (15 pairs) | **BLOCKER:** Hidden Eye shroud (`X=410..470, Y=302..358`) intersects Bellows Crank Gear (`(430,280), R=32 → Y_max=312`) and W5 `M2_00` (`(401.6,313.8), R=19.8`). Trapped Eye housing (`44×54 mm` rear) intersects surrounding M2 gears unless recessed cleanly into rear cavity. |
| **W9 Pneumatics vs W5 Gears** | W9 Bellows (`X=478..630`, `Y=205..355` if Y-down or `255..405` if Y-up) vs W5 `M2`/`M3` gears (`M3_00` at `(560,300)` is dead-center under bellows!); W9 `B08` valve vs REV4 gear; W9 throat collar vs W5 `mech_voice_pulley` | **-34.0 mm** (47 pairs) | **BLOCKER:** W5 put motor `M3_00` at `(560,300)` — **directly inside the W9 bellows footprint (`554,280`)**! And W9's bellows is `152×150 mm` actual vs LAYOUT's `90×70 mm` estimate. |
| **W9 Pneumatics vs W7 Eyes** | W9 Bellows (`X=478..630, Y=205..355`) vs Trapped Eye `(505,250)` (`-29.5 mm`) & Hidden Eye `(440,330)`; W9 Voice Machine `(872,260)` vs W7 `rev4_occluding_gear` `(821,330)` | **-29.5 mm** (9 pairs) | **BLOCKER:** W9's `152×150 mm` bellows envelope swallows the Trapped Eye `(505,250)` completely! Either shrink bellows to `~90×90 mm` or relocate Trapped Eye / bellows. |
| **W11 Hydraulics vs W7 Eyes** | (a) W11 Throat Valve `(770,300)` vs REV4 Eye `(795,330)` (`-21.0 mm`) & REV4 occluder (`-27.9 mm`); (b) W11 Drip Gutter (`Y=420..463, X=70..820`) vs Crossed-Out Eye `(110,470)` (`-19.5 mm`) | **-27.9 mm** (13 pairs) | **BLOCKER:** Shift Throat Valve to `(715, 290)` or `(855, 310)`; shorten Drip Gutter to `X=160..760` (4 segments) with sump at `(185, 480)` right of Crossed-Out Eye. *(Note: Trapped Eye collision with Supply Main `Y=365` is RESOLVED by our fix moving Trapped Eye back to `(505, 250)`!)* |
| **W11 Hydraulics vs W9 Pneumatics** | W11 Supply Main (`Y=365`) vs W9 Bellows (if Y-up `Y=255..405`); W11 `03_valve` vs W9 `B08_valve` at `(770,300)` | **-35.0 mm** (11 pairs) | **BLOCKER:** Confirm Bellows at canonical Y-down `(554, 280)` AND shrink height so `Y_max ≤ 345` (`≥ 14 mm` clear of Supply Main `Y=365`). Drop duplicate W9 `B08` valve. |
| **W11 Hydraulics vs W5 Gears** | W11 Drip Gutter vs W5 `mech_cam_tapper (596.7, 427.9)`; Supply Main vs W5 `M3_03` (`2.0 mm` clearance) | **-12.0 mm** (3 pairs) | **BLOCKER:** Reconcile Cam Tapper to `(655, 500)` (below Return Main & Drip Gutter, actually tapping Flesh P-b!). |

---

## 3. 90 mm Z-Depth Budget Audit (Per Region)

**Target envelope:** `≤ 90.0 mm` total off wall (`Z_wall = 0` at wall surface).  
**W6 baseline structural stack (`cad/structure/STRUCTURE.md`):**
- Wall cleat (`0..12 mm`, **12.0 mm**) + Backing board (`12..21 mm`, **9.0 mm**) + Rear cavity (`21.5..51.5 mm`, **30.0 mm**) + Main Board (`51.5..57.5 mm`, **6.0 mm**) = **`57.5 mm` consumed BEFORE the Main Board front face (`z_local = 0`)!**
- That leaves only **`32.5 mm`** (`z_local = 0 .. 32.5 mm`) for ALL front machinery, plates, pipes, eyes, organs, and ribcage to stay within `90.0 mm`.

| Board Region | Rear Stack (`Z_wall` to Main Board front) | Front Stack (`z_local` above Main Board) | Actual Total `Z_wall` | vs 90 mm Target | Status |
|---|---:|---:|---:|---:|---|
| **Rear Service Cavity (motors/pump)** | Cleat 12 + Back 9 + Cavity **30** + Main 6 = 57.5 | *(Rear-only check)* Kamoer pump = `34–40 mm`, JGA25-370 = `25 mm Ø + bracket`, N20 = `12 mm` | Cavity needs **35–42 mm** for pump | **-5 to -12 mm cavity shortfall** | **BLOCKER** (W11 pump `40 mm` won't fit W6 `30 mm` rear cavity without protruding through board or growing cavity) |
| **W6 Layer Plates + W5 Gears** | 57.5 mm | W6 Plate 1 (`10..13.5`) + Plate 2 (`22.5..25.5`) + P3 gears (`18..27` or W6 `25.5..36.5`) | **84.5 – 94.0 mm** | **+4.0 mm OVER** | **BLOCKER** (W6's own table sums to `94.0 mm`!) |
| **Eye Modules (W7)** | 57.5 mm *(recessed 15–20 mm into rear cavity)* | `39.5 mm` total depth: `~20 mm` rear + `19.5 mm` front (`+4 mm` REV4 occluder = `23.5 mm`) | **77.0 – 81.0 mm** | `-9.0 mm` OK | **VERIFIED FIT** (provided rear recess clears motors/trays) |
| **Bellows & Crank (W9)** | 57.5 mm | Crank + Bellows `28 mm` (on top of Layer 1 or Main Board) | **85.5 mm** (on Main Board) / **99.0 mm** (on Plate 1) | `-4.5 mm` OK / **+9.0 mm OVER** | **CONDITIONAL** (must mount directly to Main Board `z_local=0`, NOT on Plate 1) |
| **Pipe Highway (W11)** | 57.5 mm | `01_clamp` + 12 mm OD pipe (`z_local = 14..32 mm`, front of clamp `~34 mm`) | **91.5 mm** | **+1.5 mm OVER** | **WARNING** (borderline; drop clamp pedestal by 3 mm) |
| **Heart + W15 Ribcage** | 57.5 mm | Heart half-relief (`40 mm`) + W15 ribcage arch (`z_local = 0 .. 51.0 mm`!) | **108.5 mm** | **+18.5 mm OVER** | **BLOCKER** (18.5 mm over 90 mm envelope!) |
| **Lungs (Inflated)** | 57.5 mm | Base half-relief (`~30 mm`) + `15 mm` inflation (`45 mm`) | **~102.5 mm** | **+12.5 mm OVER** | **BLOCKER** (12.5 mm over 90 mm; organs protrude past frame face unless recessed into Main Board cutout) |
| **Voice Machine & Throat (W9)** | 57.5 mm | Throat collar `35 mm`, Voice machine `40 mm` | **92.5 – 97.5 mm** | **+2.5 to +7.5 mm OVER** | **BLOCKER** |

**Recommended Depth Fix (W6 Owner):**
1. **Recess the French cleat** into the backing board or use slim **6 mm steel keyhole hangers** (`-6 mm` saved immediately).
2. Use **6 mm MDF backing** instead of 9 mm (`-3 mm` saved) and **6 mm Main Board** (`57.5 → 48.5 mm`, saving `9 mm`, or grow rear cavity to `36 mm` for the Kamoer pump while keeping `Z_front = 54.5 mm`).
3. **Recess Heart, Lungs, and Throat backplates** into cutouts in the Main Board (`z_local = -6 mm`), reclaiming another `6 mm` for organs.
4. Accept **105 mm** total envelope at the Heart/Ribcage relief apex (organic sculpture protruding ~15 mm proud of the Kmart frame face — visually intentional, requires zero extra woodwork!).

---

## 4. Interface Specifications Reconciliation

### 4.1 Shafts, Bearings & Gear Modules

| Interface | Subsystem A | Subsystem B | Match / Conflict |
|---|---|---|---|
| **Standard passive gear bore** | W5: `608ZZ` (`8×22×7 mm`) or `625ZZ` (`5×16×5 mm`) / M4-M5 axle pins | W6: Main Board & plate standoffs (`M4`/`M5`) | **WARNING:** W5 uses `5 mm` (`625ZZ`) + `8 mm` (`608ZZ`) + `3 mm` N20 D-shafts + `4 mm` JGA25 D-shafts; W6 `drilling_template` does not yet encode W5's 65 shaft holes! |
| **Bellows Crank Gear** | W5 `M2_01_bellows_crank`: **`m = 2.0, Z = 30`** (`PCD 60 mm, OD 64 mm`) | W9 `A01_crank_gear`: **`m = 2.5, Z = 24`** (`PCD 60 mm, OD 65 mm`) | **BLOCKER:** Same PCD (`60 mm`) at `(430,280)`, **incompatible tooth pitch** — cannot mesh! Standardize on **W5 `m = 2.0, Z = 30`** (quieter, meshes with W5 field) and regenerate W9 `A01`/`A02`. |
| **REV4 Occluding Gear** | W5 `M3_03_rev4_occluder`: **`m = 2.0`** at `(795,280)` | W7 `rev4_occluding_gear.scad`: **`m = 1.0, 24T` rear pinion** at `(795,330)` (`ΔX=+26 mm`) | **BLOCKER:** 50 mm apart AND incompatible modules (`m=2.0` vs `m=1.0`)! Drop W5 `M3_03`, keep W7's `rev4_occluding_gear` at `(795,330)`, and add a `m=1.0` intermediate idler or change W7's rear pinion to `m=2.0`. |
| **Throat Valve** | W9 `B08_artery_valve_closed` (prop) | W11 `03_valve_*` (functional TPU diaphragm valve) | **BLOCKER (DUPLICATE):** Drop W9 `B08`; use W11 `03_valve_*` (sealed decorative stub). |
| **Eye Gimbal Bearings** | W7: `608ZZ` / M3 pivots | W10 firmware: `±35° pan / ±25° tilt` | **VERIFIED FIT** |

### 4.2 Servos, Motors, Drivers & ESP32-S3 Pin Budget

Full details, block diagram, power rails, and pin table are in **`docs/WIRING.md`**. Summary:
- **Servos:** **13× 9g micro servos** (`9` W7 eyes + `1` heart pusher + `1` W15 ribcage/takeover + `1` W9 throat + `1` W5 escapement) → fits **1× PCA9685 (16 ch)** with **3 spare channels** (`Ch 13–15`). W15's 2-stage cam eliminates W1's MG996R (`0.03 kg·cm` peak torque), cutting peak current by ~1.5 A.
- **Motors vs Drivers (W23 Final Reconciled Architecture — fits 2× TB6612FNG + Stepper Drivers):**
  Per W22 community validation (`docs/DECISIONS.md`) and W23 mechanical reconciliation:
  - **All 4 continuous light gear trains (`M1–M4`)** are standardized on **28BYJ-48 5 V unipolar steppers** (19 mm rear-cavity depth, brushless life, near-silent at 5–15 RPM) driven via **ULN2003 driver boards** (or MCP23017 I2C expander → ULN2003 to save ESP32-S3 GPIOs; W25 owns firmware driver updates).
  - **High-torque / wet-loop DC motors (2 total)** run on **TB6612FNG** channels — leaving **2 of 4 channels spare** on the original **2× TB6612FNG** BOM (zero extra TB6612 boards required!):

  | Motor ID | Subsystem & Function | Actuator Spec | Rear Cavity Depth | Canonical Shaft `(X, Y)` Y-down | Driver Channel | Slip Clutch / Notes |
  |---|---|---|---|---|---|---|
  | **M1** | W5 Big Drive + Left-Mid Field (16 gears) | 28BYJ-48 5 V stepper | 19 mm | `(289.1, 143.2)` | Stepper #1 (ULN2003) | `pinion_28BYJ_m2.5_z12_n_t7.stl`; R3-B9 slip clutch on `M1_01_big_drive` |
  | **M2** | W5 Trapped Eye `(505,250)` + Upper-Center (14 gears) | 28BYJ-48 5 V stepper | 19 mm | `(469.6, 220.3)` | Stepper #2 (ULN2003) | `pinion_28BYJ_m2.0_z14_n_t7.stl`; clears W9 Crank & Bellows |
  | **M3** | W5 REV4 Occluder `(795,330)` + Right Cluster + Cam-Tapper `(663.2,488.6)` (19 gears) | 28BYJ-48 5 V stepper | 19 mm | `(717.6, 189.6)` | Stepper #3 (ULN2003) | `pinion_28BYJ_m2.0_z12_n_t7.stl`; R3-B9 slip clutch on `M3_01_rev4_occluder` |
  | **M4** | W5 Slow Worm Drive `(75,110)` (5 gears) | 28BYJ-48 5 V stepper | 19 mm | `(47.9, 110.0)` | Stepper #4 (ULN2003) | Drives `mech_worm_screw_m2.stl`; moved above W15 Ribcage (`Y>=172`) |
  | **MOTOR_LUNGS** | W9 Lung Bellows Crank `A04` `(430,280)` (`m=2.0 Z=30 / Z=15`) | 12 V JGA25-370 (20–30 RPM) | ~34 mm *(verify rear bay)* | `(384.85, 280.0)` | **TB6612 #1 Ch A** | Sole lung power train (`A05_motor_pinion_m2_15t_petg.stl`); R3-B9 slip clutch on `A04` |
  | **MOTOR_PUMP** | W11 Closed-Loop Circulation | 12 V Kamoer Peristaltic | ~40 mm *(rear wet bay)* | `(150.0, 460.0)` | **TB6612 #1 Ch B** | Feeds inline pulse chambers at `(150,365)` & `(575,365)` |
  | *(Spare)* | Reserved / Future | — | — | — | **TB6612 #2 Ch A & B** | 2 DC channels spare on 2× TB6612FNG |
- **ESP32-S3 Pin Budget:** **24 verified safe GPIOs** assigned in `docs/WIRING.md` and **applied in `firmware/human_on_display/hal_esp32.h`** (`#if defined(CONFIG_IDF_TARGET_ESP32S3)`). Zero conflicts with flash/PSRAM (`26–37`), native USB (`19–20`), or strapping pins (`0, 3, 45, 46`).
- **Power Budget vs PSU:** Calm `7.5 W` / Tense `20.2 W` / Managed Peak `36.1 W` vs Mean Well GST60A12-P1M `60 W` (**40% headroom**). Three XL4015 bucks (`5.5 V` eyes, `6.0 V` utility servos, `5.1 V` ESP32-S3 + LD2450) + W22 high-side P-MOSFET servo kill (`GPIO 47`).

---

## 5. Electrical Reconciliation

Fully specified in **`docs/WIRING.md`** — covers:
- System block diagram (single RCM-verified 12 V 5 A PSU, 5 A fuse, single 16 A off switch, WAGO star bus, split PCA9685 V+ rails, wet/dry separation).
- Master 24-pin ESP32-S3-DevKitC-1 table (reconciled with `hal_esp32.h`).
- PCA9685 16-channel map (`Ch 0–12` active, `Ch 13–15` spare).
- 3× TB6612FNG motor driver wiring & W22 stepper alternative.
- Power budget (`36.1 W` peak vs `60 W` PSU) and bulk capacitor / Schottky USB back-feed protection.

---

## 6. Series-Loop Pipe Routing Audit

Traced through actual canonical coordinates (`Y-down`) from `cad/hydraulics/HYDRAULICS.md` + `docs/LAYOUT.md`:

```text
[REAR LOWER-LEFT WET BAY (150, 460)]
  04_pump_cradle (Kamoer 12V)
    └─► 04_bulkhead #1 (Supply, ~(150,460)) ──► [FRONT FACE]
          │
          ├─► ⚠️ MISSING PLUMBING: LAYOUT specifies "pump → heart visual feed (190,240) → supply main (70,365)",
          │      but W11 routes Bulkhead → (70,365) directly and W8 heart vessel ports do not exist!
          │      Also 05_fill_bleed_body ("above heart") has NO assigned XY coordinate and must clear W15 ribcage!
          │
          ▼
  02_junction_end_barb (70, 365) ═══ SUPPLY MAIN (12mm OD clear acrylic, Y=365) ═══►
          │
          ├─► (300, 365) 02_junction_tee_detour (internal septum = 100% series)
          │     └─► 4mm silicone (~290mm loop) → Lung Small (400, 470) → back to (300, 365)
          │         ⚠️ MISSING PLUMBING: No W8 organ-surface vessel clips/channels for silicone lung!
          │
          ├─► (520, 365) 02_junction_tee_detour (⚠️ collides with W9 bellows if bellows stays 152×150mm)
          │     └─► 4mm silicone (~410mm loop) → Lung Big (710, 440) → back to (520, 365)
          │         ⚠️ MISSING PLUMBING: No W8 organ-surface vessel clips/channels for silicone lung!
          │
          ├─► (770, 365) → (770, 300) THROAT VALVE (03_valve_* — MUST BE SEALED DECORATIVE STUB, NOT LIVE!)
          │     ⚠️ CLASH: (770,300) hits REV4 Eye (795,330) by -21mm! Shift to (715,290) or (855,310).
          │
          ▼
  (865, 365) 02_junction_end_barb ──┐
                                    │ ⚠️ KINK RISK: 26mm spacing = R13mm bend (<20mm min for 4×6 silicone)!
                                    │    Add wide sweeping loop or printed 180° curved guide!
  (865, 391) 02_junction_end_barb ◄─┘
          │
          ▼ ◄═══ RETURN MAIN (12mm OD clear acrylic, Y=391, 26mm below Supply Main) ═══
          │   (Note: LAYOUT flanges at (650,391) & (430,391) have no active detours unless Lung Big
          │    detour is moved onto Return Main — do NOT bridge Supply→Return or it breaks series flow!)
          ▼
  (70, 391) 02_junction_end_barb ──► 04_bulkhead #2 (Return, ~(150,460)) ──► [REAR WET BAY]
          └─► 05_reservoir_body (42mL header, ABOVE pump at ~(150,380))
                └─► 05_drain_body (lowest point ~(150,540)) ──► 04_pump_cradle inlet
```

### Missing Plumbing Designs Flagged
1. **Heart `(190, 240)` visual artery/vein loop & mounting clips** (`W8` + `W11` owner).
2. **Lung Small `(400, 470)` & Lung Big `(710, 440)` silicone-safe vessel routing clips** (`W8` + `W11` owner).
3. **`05_fill_bleed_body` exact XY coordinate** above heart clearing W15 ribcage (`W11` + `W15` owner).
4. **Right-end `(865, 365→391)` anti-kink 180° curved tube guide** (`W11` owner).
5. **Shortened Drip Gutter (`X=160..760`) + relocated sump `(185, 480)`** clearing Crossed-Out Eye `(110, 470)` (`W11` owner).

---

## 7. Final Summary Tables

### 7.1 BLOCKERS (Require CAD / Subsystem Redesign Before Printing)

| ID | Blocker | Severity | Owner Subsystem(s) | Required Resolution |
|---|---|---|---|---|
| **B1** | **W5 Gear Planes vs W6 Plate Z-Collision (`-7.0 mm`, 96 pairs)** | CRITICAL | `W5` + `W6` | Align W5 `P1/P2/P3` Z planes to W6 cavity bands (`0..10`, `13.5..22.5`, `25.5+`) and add all gear shaft holes to `layer_plate_generator.scad` & `drilling_template.scad`. |
| **B2** | **Bellows Crank Spec Conflict + Duplicate Motor (`m=2.0 Z=30` vs `m=2.5 Z=24`)** | CRITICAL | `W5` + `W9` | Standardize `(430,280)` crank on `m=2.0 Z=30`; unify W5 `M2_00` & W9 `A02` into ONE `MOTOR_LUNGS` drive. |
| **B3** | **W9 Bellows Envelope (`152×150 mm`) Swallows Trapped Eye `(505,250)` & W5 `M3_00` `(560,300)`** | CRITICAL | `W9` + `W5` | Confirm Y-down `(554,280)`, shrink bellows footprint to `~95×90 mm` (or relocate), and move W5 `M3_00` out from under bellows. |
| **B4** | **W5 Y-Up Flip Errors (`REV4` occluder 50 mm off, `Jammed Right` 186 mm off, `Heart Escapement` 10 mm off)** | CRITICAL | `W5` | Re-export `gear_layout.json` in canonical Y-down; reconcile `M3_03`, `jammed_right`, `mech_escapement_anchor`, `mech_voice_pulley` (87 mm off), `mech_cam_tapper` (93 mm off). |
| **B5** | **REV4 Occluder Module & Position Mismatch (`W5 m=2.0` vs `W7 m=1.0`)** | HIGH | `W5` + `W7` | Keep W7 `rev4_occluding_gear` at `(795,330)`, drop W5 `M3_03`, and match rear pinion module to the W5 drive train. |
| **B6** | **90 mm Z-Depth Overrun (`94–108.5 mm` actual; Kamoer pump `40 mm` vs `30 mm` rear cavity)** | CRITICAL | `W6` + `W15` + `W11` | Replace 12 mm cleat with slim hangers, recess heart/lungs/throat into Main Board, grow rear wet bay to 38–42 mm (or choose slim pump), and approve ~105 mm relief apex at heart/ribcage. |
| **B7** | **W15 Ribcage (`X=26..262`) Collides with W5 Worm Drive `(75,300)` & M4 Gears (`-26.2 mm`)** | HIGH | `W15` + `W5` | Move W15 servo mount to top-right or rear-cavity behind `(190,240)`, keeping ribcage inside `X=130..260`, and merge `origin/w15-ribcage` to `main`. |
| **B8** | **Hidden Eye `(440,330)` Collides with Bellows Crank `(430,280)` & `M2_00` (`-28.4 mm`)** | HIGH | `W7` + `W5` + `W9` | Shift Hidden Eye down/left slightly (e.g. `(430, 338)` with shroud trimmed to `Y≥314`) or shrink crank OD / relocate `M2_00`. |
| **B9** | **Throat Valve `(770,300)` Collides with REV4 Eye `(795,330)` (`-27.9 mm`) + Duplicate W9/W11 Part** | HIGH | `W11` + `W9` | Drop W9 `B08`; relocate W11 `03_valve_*` to `(715, 290)` or `(855, 310)` as a sealed decorative stub. |
| **B10** | **W11 Drip Gutter Collides with Crossed-Out Eye `(110,470)` (`-19.5 mm`)** | HIGH | `W11` | Shorten gutter to `X=160..760` (4 segments) and place sump at `(185, 480)`. |
| **B11** | **Missing W8 Organ CAD & Heart/Lung Fluid Plumbing Connections** | HIGH | `W8` + `W11` | Merge W8 organ CAD; add heart artery/vein feed, lung vessel clips, `05_fill_bleed_body` XY coordinate, and `(865,365→391)` 180° anti-kink clip. |
| **B12** | **Motor Driver Shortfall (5–6 DC Motors vs W1's 2× TB6612FNG = 4 ch)** | HIGH | `W1` (BOM) | Add **1× TB6612FNG** (+A$8.25, 3 boards = 6 ch) per `docs/WIRING.md` (or adopt W22 stepper+MCP23017 option). |
| **B13** | **Motor Rear-Cavity Positions Mismatch (`LAYOUT` vs `W5` by 356–380 mm)** | MEDIUM | `W6` + `W5` | Regenerate W6 `rear_cavity_modules.scad` & `drilling_template.scad` from finalized W5+W9 motor XY coordinates. |
| **B14** | **RCM Mark Unverified on Mean Well GST60A12-P1M PSU Listing** | MEDIUM | `W1` (BOM) | Visually confirm Australian RCM compliance mark on physical label or supplier datasheet before purchase. |
| **B15** | **W22 TPU Bellows Fatigue & Brushed N20 Brush Life (~200–500 h)** | MEDIUM | `W9` + `W1` | Verify TPU bellows cycle life on bench test before final glue-up; consider W22 28BYJ-48 steppers for continuous light trains. |

---

### 7.2 FIXES-APPLIED (Committed on Branch `integration-fixes`)

| # | File(s) Modified / Created | Fix Applied |
|---|---|---|
| **F1** | `firmware/human_on_display/hal_esp32.h` | Added `#if defined(CONFIG_IDF_TARGET_ESP32S3)` with 24 verified safe ESP32-S3-DevKitC-1 GPIOs (avoiding flash/PSRAM `26–37`, USB `19–20`, strapping pins) + fail-safe boot initialization for `PCA_OE_PIN`, `MOTOR_STBY_PIN`, and `SERVO_PWR_EN_PIN`. Classic ESP32 preserved in `#else`. |
| **F2** | `firmware/human_on_display/config.h` | Reconciled Trapped Eye coordinate from `{511.0, 246.0}` → `{505.0, 250.0}` (exact match to `d5.py`, `W5`, and `LAYOUT.md`). |
| **F3** | `docs/LAYOUT.md` & `docs/layout.json` | Fixed 5 coordinate errors: Trapped Eye `(505,360→250)` (resolves Pipe Highway clash!), Radar `(457,80→580)`, Pump `(150,150→460)`, Bellows `(540→554,280)`, Return Main `y=392→391`, Electronics Tray `(700→767,120)`. |
| **F4** | `cad/eyes/EYES.md` | Fixed Trapped Eye board position table entry `(505,360)` → `(505,250)`. |
| **F5** | `firmware/COMPILE.md` | Updated ESP32-S3 pinout caveat to reflect the reconciled `CONFIG_IDF_TARGET_ESP32S3` pinout in `hal_esp32.h`. |
| **F6** | `docs/WIRING.md` *(created)* | Unified `research/electronics.md`, `hal_esp32.h`, `DECISIONS.md`, and `W22` into one master electrical/wiring spec (24-pin ESP32-S3 map, 16-ch PCA9685 map, 3× TB6612FNG resolution, 60 W PSU budget). |
| **F7** | `docs/integration_positions.json` *(created)* | Machine-readable canonical master position table (31 components, source vs canonical XY, discrepancies, BBoxes, Z ranges). |
| **F8** | `docs/INTEGRATION.md` *(created)* | Master pre-human-review system integration reference (this document). |

---

### 7.3 VERIFIED-FITS (Confirmed Clean Across Subsystems)

| Subsystem / Interface | Verified Parameter | Status |
|---|---|---|
| **Board Face Dimensions** | `914 × 610 mm` landscape (matches Kmart 61×91.5 cm poster frame across W5, W6, W7, W9, W10, W11) | **VERIFIED** |
| **A1 Mini Build Volume (`180×180×180 mm`)** | All merged STL validation JSONs (`W5` 46 STLs, `W6` plates/frame, `W7` 5 eyes, `W9` pneumatics, `W11` hydraulics) pass `≤ 180 mm` per part | **VERIFIED** |
| **Core Anchor XY Alignment** | Heart `(190,240)`, Throat `(855,140)`, Dominant Eye `(370,140)`, REV4 Eye `(795,330)`, Crossed-Out Eye `(110,470)`, Trapped Eye `(505,250)`, Hidden Eye `(440,330)`, Supply Main `Y=365`, Return Main `Y=391`, Radar `(457,580)` | **VERIFIED** |
| **Eye Module Z-Depth** | All 5 W7 eye modules `≤ 39.5 mm` total depth (`~77–81 mm` wall-to-front with rear recess) | **VERIFIED** |
| **PCA9685 Servo Capacity** | 13× 9g micro servos fit single 16-ch PCA9685 (`0x40`) with 3 spare channels; zero MG996R needed | **VERIFIED** |
| **Power Supply Headroom** | Managed peak `36.1 W` (calm `7.5 W`) vs `60 W` Mean Well GST60A12-P1M = `40%` headroom | **VERIFIED** |
| **Firmware Host Tests & Sim** | C++17 host test suite (`firmware/tests/test_firmware.cpp`) + Python simulator verified after `config.h` / `hal_esp32.h` updates | **VERIFIED** |
| **Wet / Dry Rear Separation** | Pump + reservoir + drain strictly lower-left `(150,460)`; electronics tray upper-right `(767,120)` with vertical baffle | **VERIFIED** |

---

### 7.4 W23 Mechanical Integration Fixes Applied (Branch `w23-mech-fixes`)

| Blocker Fixed | Files Updated | Verification Result |
|---|---|---|
| **B1 (W5 Z-planes vs W6 plates)** | `cad/gears/layout_engine.py`, `export_and_validate.py`, `GEARMAP.md` | W5 planes shifted to `Z=1.5..8.5`, `14.5..21.5`, `26.5..31.5 mm` clearing W6 Plate 1 (`10..13.5`) & Plate 2 (`22.5..25.5`); spacers regenerated (`1.5 / 14.5 / 26.5 mm`). |
| **B2 (Duplicate Bellows Crank)** | `cad/gears/layout_engine.py`, `cad/pneumatics/scripts/build_lung_drive.py`, `PNEUMATICS.md` | Deleted W5 `anchor_bellows_crank_m2.0_z30_p.stl`; standardized W9 `A04` (`m=2.0 Z=30`) + `A05` (`m=2.0 Z=15`, exact `CD=45.15 mm`) on dedicated 12 V lung gearmotor. |
| **B3, B4, B7, B8 (Y-down flips & collisions)** | `cad/gears/layout_engine.py`, `GEARMAP.md`, `docs/integration_positions.json` | Re-exported all 65 gears in canonical Y-down with active keep-outs (`W15 Ribcage`, `W9 Bellows/Crank/Voice`, `W11 Pipe/Gutter/Valve`, `Eyes 0/2/4`). Moved Voice Pulley → `(818,250)`, REV4 Occluder → `(795,330)`, Cam-Tapper → `(663.2,488.6)` hitting Flesh P-b `(655,500)`, Worm Drive → `(75,110)`, Jammed Right → `(664,234)`, Big Drive → `(308,195)`. **65 gears, 42 meshes, max CD error `0.00006 mm`, min clearance `2.13 mm` — PASS.** |
| **B9 (Duplicate Throat Valve)** | `cad/pneumatics/scripts/build_throat_voice.py`, `PNEUMATICS.md`, `HYDRAULICS.md` | Deleted W9 `B08_artery_valve_wheel_petg.stl` & `ASM_artery_valve_complete.stl`; W11 `03_valve_*` is canonical at `(715,290)`; kept W9 6-spoke scalloped handwheel standalone (`B08_alt_scalloped_handwheel_for_W11_petg.stl`). |
| **B12, B15 (Motor Architecture)** | `cad/gears/gears_gen.py`, `layout_engine.py`, `docs/INTEGRATION.md` | Standardized M1–M4 on 28BYJ-48 5 V steppers (5 mm double-flat pinions, 19 mm depth); Lung + Pump on 2 of 4 TB6612FNG channels (2 spare). |
| **R3-B9 (Pinch Safety Slip Clutches)** | `cad/gears/gears_gen.py`, `export_and_validate.py` | Added 3-piece printable friction-slip clutch hubs (`slip_clutch_flange_m4`, `slip_clutch_flange_6mmD`, `slip_clutch_tpu_pad_24mm`, `slip_clutch_spring_cap_m4`) for `M1_01_big_drive`, `M3_01_rev4_occluder`, and `W9_A04_crank_gear`. **50/50 W5 STLs PASS.** |
| **R2 (Inline Pulse Chambers)** | `cad/hydraulics/src/07_pulse_chambers.py`, `06_drip_containment.py`, `HYDRAULICS.md` | Added inline aneurysm pulse chambers at Heart Splice `(150,365)` & Lung Splice `(575,365)` (housing, clamp ring, thin-wall TPU bulb, 2-part silicone cast mold) + trimmed `06_pump_drip_tray` splash wall to `28.0 mm`. **42/42 W11 STLs PASS.** |

### 7.5 Remaining Cross-Subsystem Conflicts & Owners (Out of W23 Scope)

| Item | Conflict / Pending Action | Owner |
|---|---|---|
| **W6 Drilling Template & Layer Plates (`B1`, `B13`)** | Regenerate `cad/structure/layer_plate_generator.scad`, `rear_cavity_modules.scad`, and `drilling_template.scad` using the finalized W23 shaft/motor XY positions in `cad/gears/layout/gear_layout.json` and `docs/integration_positions.json`. | **W24 (`cad/structure`)** |
| **Rear Cavity Depth for Pump/Lung Motor (`B6`)** | 28BYJ-48 steppers (`19 mm`) and trimmed `06_pump_drip_tray` (`28 mm`) fit the 30 mm rear cavity, but Kamoer pump (`~40 mm`) and JGA25-370 (`~34 mm`) still need rear wet/lung bay recess or slim-profile substitution in `cad/structure/`. | **W24 (`cad/structure`)** |
| **Stepper Driver Firmware Support (`B12`)** | Update `firmware/human_on_display/` (`hal_esp32.h`, motor controller) to drive M1–M4 via 28BYJ-48/ULN2003 (or MCP23017) alongside TB6612 Ch A/B (`MOTOR_LUNGS`, `MOTOR_PUMP`). | **W25 (`firmware`)** |
| **REV4 Rear Pinion Module in W7 (`B5`)** | W5 `M3_01_rev4_occluder` is canonical at `(795,330)` with `m=2.0 Z=24` rear spur ring; W7 `rev4_occluding_gear.scad` (`m=1.0 Z=24`) should be retired or synced to W5's `anchor_rev4_occluder_5t_z24.stl`. | **W7 / W26** |
| **W8 Organ CAD & Layout Art Sync (`B11`, `B10`)** | Merge W8 heart/lung vessel splice ports & update `docs/LAYOUT.md` / `docs/FABRICATION.md` artwork callouts for shortened drip gutter (`X=160..760`), valve at `(715,290)`, and inline pulse chambers at `(150,365)` & `(575,365)`. | **W26 (`docs/FABRICATION+LAYOUT`) & W8** |
| **Physical Bench Tests (`B14`, `B15`)** | Verify RCM mark on physical PSU; print & bench-test TPU bellows fatigue, slip-clutch breakaway torque, and 24-hour W11 hydraulic + pulse-chamber pressure test. | **Builder (Physical Bench)** |
