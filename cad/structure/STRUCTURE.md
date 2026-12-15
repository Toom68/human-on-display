# HUMAN ON DISPLAY — Structural CAD Package (`cad/structure/`) — W24 Revision

**Owner:** Worker W24 (Structure + Depth Fixer, updating W6 baseline)  
**Coordinate Convention:** Canonical **Y-down** (`X = 0..914 mm` left-to-right, `Y = 0..610 mm` top-to-bottom, `Z_board = 0` at Main Board front face, `+Z` forward toward viewer; wall-referenced `Z_wall = Z_board + 51.0 mm`).  
**Validation Status:** **79/79 STLs** (stale W6 placeholder tiles/cleats/standoffs removed) and **4/4 `.3mf` print-plate bundles** verified watertight, consistent winding, positive volume, and **≤ 180 × 180 × 180 mm** (Bambu Lab A1 Mini) in `validation_report.json`.

---

## 1. W24 Fixes Summary (Resolving R1 & R3 Blockers)

| ID | Blocker Fixed | W24 Resolution |
|---|---|---|
| **R1-B1** | Perimeter frame impossible to assemble (captured pockets smaller than boards) | Redesigned `01_frame_extension/` to a **double-open stepped rebate** (`898 × 594 mm` open rear & front pockets). Assemble perimeter frame first; drop `890 × 586 mm` Main Board in from **front** onto `Z = 44.5 mm` ledge; drop split `890 × 586 mm` Backing Board in from **rear** onto `Z = 14.5 mm` ledge. |
| **R1-M2** | Blind rear Kmart adapter screws & face-down servicing crushes proud organs | Redesigned `05_frame_adapter/` to **radial telescoping clips** (screwed to Kmart rear MDF on bench first, then locked externally via flush matte-black M3 bolts at `Z = 67 mm`) + added **4× `frame_service_foot.stl`** (`32 mm` tall slip-on corner bumpers for safe face-down bench servicing). |
| **R3-B1 / B8** | 30 mm rear cavity cannot fit perpendicular 55 mm JGA25/37 mm motors | Added **horizontal/flat motor mounts** in `03_rear_cavity/`: `motor_bracket_jgy370_rightangle.stl` (flat worm gearmotor, `≤27 mm` tall, shaft exits perpendicularly through board), `motor_bracket_25mm.stl` (horizontal JGA25, `27.5 mm` tall), `motor_bracket_37mm_horiz.stl` (recessed `6 mm` into Main Board cutout → `29.5 mm` in cavity), and `motor_bracket_28byj48.stl` (`19 mm` axial depth → `11 mm` spare). |
| **R1-M3 / B6** | Electronics tray too small for 69 mm ESP32-S3; duplicate W6 pump mount | Split into **two drip-shielded trays**: `electronics_tray_logic.stl` (`71 × 27 mm` ESP32-S3-DevKitC-1 bay + PCA9685 + P-MOSFET) and `electronics_tray_power.stl` (3× XL4015 bucks + 3× motor drivers + 5 A fuse + WAGO bus). Removed duplicate `peristaltic_pump_mount.stl` (use W11 `04_pump_cradle.stl` + `06_pump_drip_tray.stl`). |
| **R3-B2** | Z-depth overran 90 mm (`94–117 mm`) and Plate 1/2 collided with W5 gear planes | Compressed wall stack by **`6.5 mm`** (`Z_wall` at Main Board front = **`51.0 mm`**, down from `57.5 mm`) and tightened Plate 1 (`11.5..13.5 mm`) & Plate 2 (`21.5..23.5 mm`) to `2.0 mm` thick, **eliminating both W5 gear-plane collisions** and bringing **all machinery-only, pipe, eye, bellows, throat, and lung regions to `≤ 90.0 mm`**. |
| **R1-B2** | Only 5 generic plate tiles existed instead of full 6×4 set | Generated all **48 custom plate tiles** (`plate1_r0_c0..plate1_r3_c5.stl` and `plate2_r0_c0..plate2_r3_c5.stl`, `148.3 × 146.5 mm`) with cutouts from `docs/integration_positions.json` and shaft holes from `cad/gears/layout/gear_layout.json`. |
| **R1-M1** | No printed bearing carriers (relied on hand-drilled MDF gear centres) | Added **5 printed bearing-carrier & spacer STLs** (`bearing_carrier_608zz_single`, `bearing_carrier_608zz_twin_32mm`, `bearing_carrier_m4_624zz_single`, `bearing_carrier_motor_pinion_608zz`, `plate_standoff_spacer_pack`) + new 1:1 **`templates/main_board_gear_drill_template.svg/.pdf`** mapping all 65 W5 shafts. |
| **W22 / R3-B8** | Printed PETG French cleat unsafe as primary mount for ~8–11 kg vibrating liquid piece | Replaced primary mount with **commercial Bunnings Hangman 18" Heavy Duty Aluminium Cleat** (`A$26.60`, 40 kg, spans 450 mm AU studs, nests inside `8.0 mm` rear recess) + mandatory **1.5 mm stainless steel safety tether**. Printed PETG cleats demoted to backup/study-piece only. |

---

## 2. Compressed Z-Depth Stack & Per-Region Budget (`≤ 90.0 mm` Target)

### Base Structural Stack (Wall `Z = 0` to Kmart Front Face `Z = 90.0 mm`)
| Layer | `Z_wall` Range (mm) | Thickness (mm) | Notes |
|---|---|---|---|
| Rear Cleat Recess | `0.0 – 8.0` | `8.0` | Houses commercial Hangman aluminium cleat (`~6.4–7.0 mm` engaged depth) flush to wall |
| Backing Board (6 mm MDF/Ply, split) | `8.0 – 14.5` | `6.0` (+`0.5` clear) | Fixed upper `110 mm` cleat rail + removable lower `474 mm` service hatch |
| Rear Service Cavity | `14.5 – 44.5` | `30.0` | Motors (horizontal/flat/28BYJ-48), split electronics trays, W11 pump cradle, raceways |
| Main Board (6 mm MDF/Ply) | `44.5 – 51.0` | `6.0` (+`0.5` clear) | **`Z_board = 0.0 mm` at `Z_wall = 51.0 mm`** (saved `6.5 mm` vs W6 `57.5 mm`!) |
| Printed Depth Extension Front Rim | `51.0 – 75.0` | `24.0` | Matte-black PETG perimeter (`ext_depth = 75.0 mm`), radial Kmart lock bolts at `Z = 67.0 mm` |
| Kmart 61 × 91.5 cm Poster Frame | `75.0 – 90.0` | `15.0` | Visible wood-look face (`90.0 mm` total off wall) |

### Per-Region Front Z-Stack Audit (`Z_wall = 51.0 + Z_board`)
| Region | Internal `Z_board` Layers (mm) | Max `Z_wall` (mm) | vs 90 mm Budget | Status |
|---|---|---|---|---|
| **Machinery-Only (3 Gear Planes + 2 Plates)** | Plane 0 (`4–11`), **Plate 1 (`11.5–13.5`)**, Plane 1 (`14–21`), **Plate 2 (`21.5–23.5`)**, Plane 2 (`24–29`) | **80.0 mm** | `-10.0 mm` | **PASS (0 collisions!)** |
| **Pipe Highway (Supply + Return)** | Rigid clear mains `Z_board = 12–28 mm` | **79.0 mm** | `-11.0 mm` | **PASS** |
| **Bellows Unit (W9)** | `Z_board = 0–28 mm` | **79.0 mm** | `-11.0 mm` | **PASS** |
| **Throat + Voice Machine** | `Z_board = 0–32.1 mm` | **83.1 mm** | `-6.9 mm` | **PASS** |
| **Eyes ×5 (W7)** | Recessed `-14..+31.5 mm` through Main Board | **82.5 mm** | `-7.5 mm` | **PASS** |
| **Lungs (W8/W9, Inflated +15 mm)** | `Z_board = 0–39.0 mm` max inflation | **90.0 mm** | `0.0 mm` | **PASS (exact fit)** |
| **Heart (W8 Silicone Half-Relief)** | `Z_board = 0–44.5 mm` | **95.5 mm** | **`+5.5 mm`** | **OVERRUN (see below)** |
| **Heart Ribcage (W15 Curved Ribs)** | `Z_board = 0–50.5 mm` (`+6 mm` over heart) | **101.5 mm** | **`+11.5 mm`** | **OVERRUN (see below)** |

### Honest Morning-Brief Decision Table — Heart & Ribcage Overrun (`+5.5 to +11.5 mm`)
The W8 heart (`44.5 mm` relief) + W15 ribcage (`+6 mm` = `50.5 mm`) cannot fit below `90.0 mm` without either altering W8/W15 organ geometry or letting the heart/ribcage project slightly proud of the glassless Kmart frame.

| Option | Resulting `Z_wall` (Heart / Ribcage) | Pros | Cons |
|---|---|---|---|
| **Option A (RECOMMENDED): Accept sculptural relief proud of glassless frame** | `95.5 / 101.5 mm` (`+5.5 / +11.5 mm` proud) | Zero W8/W15 CAD rework; matches glassless horror bas-relief aesthetic; `frame_service_foot.stl` (`32 mm`) protects ribs during face-down servicing. | Ribs extend `11.5 mm` past front face of Kmart frame (deliberately reaching out). |
| **Option B: Recess heart backplate `6 mm` into Main Board cutout (`108 × 134 mm`)** | `89.5 / 95.5 mm` (Heart flush, Ribcage `+5.5 mm`) | Heart sits completely inside 90 mm frame; cuts rib overhang in half. | Requires cutting a `108 × 134 mm` window in Main Board at `(190, 240)` and shifting rear cavity wiring around it. |
| **Option C: Extend frame depth `+12 mm` (`ext_depth = 87 mm`)** | `102.0 mm` frame (`101.5 mm` ribcage flush) | Everything strictly inside frame rim. | Entire artwork grows to `102 mm` off wall (`+12 mm` over `~90 mm` target) and uses ~15% more PETG. |

---

## 3. New Assembly Order (Fixes R1-B1)

1. **Order 2 store-cut `890 × 586 × 6 mm` MDF/ply boards** at Bunnings (Panel Saw cut, zero home woodwork). Have the Backing Board ripped horizontally into:
   - **Fixed Upper Cleat Rail:** `890 × 110 × 6 mm` (`Y = 12..122 mm`)
   - **Removable Lower Service Hatch:** `890 × 474 × 6 mm` (`Y = 124..598 mm`)
2. **Assemble Perimeter Frame Extension first:** Press M3 heat-set inserts into all `01_frame_extension/` segments, join dovetails, and lock with M3 × 16 mm joint bolts (`914 × 610 × 75 mm` rigid shell).
3. **Prepare & drill Main Board on bench:** Tape `templates/main_board_gear_drill_template.svg` (1:1) to the `890 × 586 mm` Main Board. Drill motor/eye/organ pass-throughs, mount **printed bearing-carrier blocks** (`02_layer_plates/bearing_carrier_*.stl`) on the **REAR face of the 6 mm Main Board** (inside the 30 mm cavity, `Z_board = -15.5..-6.0 mm`, shaft protruding forward through an oversized clearance hole — zero Z-collision with Plane 0 gears at `Z_board = +4..+11 mm` and zero precision hand-drilling!), plus rear motor brackets, split electronics trays, and W11 pump cradle.
4. **Drop Main Board in from FRONT:** Lower the `890 × 586 mm` Main Board straight into the `898 × 594 mm` front pocket (`4 mm/side` clearance absorbs ±2 mm Bunnings cut tolerance!) until it seats on the `Z = 44.5 mm` ledge. Bolt from the front with M3 × 12 mm screws into the ledge inserts.
5. **Install Layer Plates & Front Machinery:** Mount the 24× Plate 1 tiles (`11.5 mm` standoffs), W5 gears, 24× Plate 2 tiles (`8.0 mm` spacers), Pipe Highway, eyes, bellows, lungs, heart, and ribcage.
6. **Attach Kmart Frame (Externally Locked):** On the bench, screw the 4× corner + 8× straight `05_frame_adapter/` clips into the rear MDF face of the Kmart frame (`8–20 mm` slot hits actual ~22 mm Kmart moulding). Lower the Kmart frame onto `Z = 75 mm` and lock from the **outside** with flush matte-black M3 × 12 mm countersunk bolts at `Z = 67 mm`.
7. **Slip on `4× frame_service_foot.stl`** onto the 4 Kmart corners before flipping face-down (`32 mm` clearance protects proud Heart/Ribcage!).
8. **Install Rear Split Backing Board:** Bolt the commercial Hangman 18" aluminium board-track + 2× `safety_tether_anchor.stl` onto the **Fixed Upper Cleat Rail** (`890 × 110 mm`) with M5/M4 bolts + 20 mm steel fender washers. Drop both backing panels into the `898 × 594 mm` rear pocket onto the `Z = 14.5 mm` ledge and lock with **12× `frame_retainer.stl`**. To service electronics/pump later, remove only the lower 8 retainers and lift off the `474 mm` hatch — the fixed upper rail stays bolted!

---

## 4. Rear 30 mm Cavity Motor & Cutout Strategy (Fixes R3-B1 / R3-B8)

| Motor / Role | Canonical `(X, Y)` (Y-down) | Bracket STL | Cavity Fit (`≤ 30 mm`) |
|---|---|---|---|
| **M1 Big Drive** (JGY-370 right-angle OR 28BYJ-48) | `(317.0, 127.5)` | `motor_bracket_jgy370_rightangle.stl` or `motor_bracket_28byj48.stl` | **25–27 mm** (JGY-370 flat) or **19 mm** (28BYJ-48) — zero board cutout needed! |
| **M2 Bellows / Lung Crank** (12V JGY-370 right-angle OR horizontal JGA25) | `(401.6, 313.8)` / `(384.9, 280.0)` | `motor_bracket_jgy370_rightangle.stl` (recommended) or `motor_bracket_25mm.stl` | **≤ 27.5 mm** — lies completely flat; JGY-370 shaft exits perpendicularly straight through Main Board! |
| **M3 Field / REV4** (28BYJ-48 or N20) | `(669.8, 194.6)` | `motor_bracket_28byj48.stl` or `motor_bracket_n20.stl` | **19 mm** (28BYJ-48) or **26 mm** (N20) — fits with TPU isolation pad. |
| **Optional 37 mm Class Gearmotor** (e.g. Altronics J0064) | Any flat zone | `motor_bracket_37mm_horiz.stl` | Cut **`38 × 68 mm` recess slot** in 6 mm Main Board; motor sinks 6 mm into board → **`29.5 mm`** in cavity! |
| **Logic & Servo Tray (Dry Zone, Upper-Right)** | `(760, 195)` | `electronics_tray_logic.stl` (`169 × 110 × 16 mm`) | Fits `69 × 25.4 mm` ESP32-S3-DevKitC-1 + PCA9685 + P-MOSFET + `4.5 mm` drip dam; **100% inside removable service hatch (`Y = 140..250 mm`)**. |
| **Power & Drivers Tray (Dry Zone, Upper-Mid-Right)** | `(585, 195)` | `electronics_tray_power.stl` (`169 × 110 × 16 mm`) | Fits 3× XL4015 bucks + 3× TB6612/ULN2003 + 5 A blade fuse + WAGO 221 star bus; **100% inside removable service hatch (`Y = 140..250 mm`)**. |
| **Peristaltic Pump (Wet Zone, Lower-Left)** | `(150, 460)` | **W11 `04_pump_cradle.stl` + `06_pump_drip_tray.stl`** | W6 duplicate deleted; physically separated `> 400 mm` below/left of dry electronics! |
| **Cable Raceways** | `Y = 550 mm` lower bus | `cable_raceway_140mm.stl` (qty 3, `14 mm` tall) | Runs clear of pump wet bay (`X = 65..220`) and all motors. |

---

## 5. Wall Mounting & Safety Tether (Fixes W22 / R3-B8)

- **PRIMARY MOUNT (MANDATORY FOR FULL BUILD):** **Bunnings Hangman 18" Heavy Duty Picture/Mirror Hanger** (aircraft-grade aluminium interlocking French cleat, **40 kg / 100 lb**, `457 mm` wide — spans standard **450 mm Australian timber stud centres**, `~6.4–7.0 mm` engaged depth fits inside our `8.0 mm` rear recess).
  - Verified listing: `https://www.bunnings.com.au/hangman-18-heavy-duty-picture-mirror-hanger_p0440871` — **A$26.60** (includes hardware + bubble level).
  - Budget alternative: **Bunnings Hangman 45KG Picture & Mirror Hanger (12", 45 kg)** — `https://www.bunnings.com.au/hangman-45kg-picture-mirror-picture-hanger_p0390342` — **A$20.96**.
- **SECONDARY / BACKUP / STUDY-PIECE ONLY:** `04_wall_mounting/french_cleat_wall.stl` & `french_cleat_board.stl` (PETG, `7.5 mm` thick, **oriented ON SIDE** with the bevel profile in the XY print plane per W22 `COMMUNITY_VALIDATION.md` so pull-out never loads Z-layers). Do NOT use as sole primary mount for the full ~8–11 kg vibrating liquid-bearing artwork. Glue 2× `wall_spacer_pad.stl` (`7.5 mm` TPU 95A) to the bottom-left and bottom-right rear corners for plumb hanging and vibration isolation.
- **MANDATORY STEEL SAFETY TETHER:**
  1. Bolt **2× `safety_tether_anchor.stl`** (PETG 100% infill) to the **Fixed Upper Cleat Rail** (`X = 170, 744 mm`, `Y = 70 mm` — squarely inside `Y = 12..122 mm` fixed rail, flanking the 457 mm Hangman cleat!) using M4 × 20 mm bolts + 20 mm steel fender washers on the cavity side.
  2. Install 2× matching wall eye-screws / masonry anchors into the wall per `templates/wall_drilling_template.svg` (`X = 170, 744 mm`, `Y = 70 mm`).
  3. Loop **1.5 mm 7×7 stainless steel wire rope** (~350 mm/side) through each anchor and crimp with aluminium ferrules (or clip with M4 stainless quick-links) BEFORE releasing weight onto the aluminium cleat. This prevents catastrophic drop if the artwork is bumped upward off the cleat.

---

## 6. Updated Structural Hardware BOM (Australian Suppliers, AUD)

| Item | Qty | Supplier & Verified URL | Price (AUD) |
|---|---|---|---|
| **Kmart Large Poster Frame 61 × 91.5 cm (Wood-look)** | 1 | Kmart (`https://www.kmart.com.au/product/large-poster-frame-61cm-x-91.5cm-wood-42376491`) | A$20.00 |
| **Hangman 18" Heavy Duty Aluminium Picture/Mirror Hanger (40 kg)** | 1 | Bunnings (`https://www.bunnings.com.au/hangman-18-heavy-duty-picture-mirror-hanger_p0440871`) | A$26.60 |
| **6 mm MDF / Structural Ply (1200 × 900 mm sheet, store-cut to 2× 890 × 586 mm, 1 split 110+474)** | 2 sheets | Bunnings Panel Saw (Brisbane in-store) | ~A$24.00 |
| **1.5 mm Stainless Wire Rope (1 m) + 4× Aluminium Ferrules + 2× M4 Quick-Links** | 1 kit | Bunnings Rigging aisle | ~A$12.00 |
| **M3 × 5 mm Brass Heat-Set Inserts (100 pack) + M3 Socket/CSK Bolts (12–16 mm)** | 1 set | Core Electronics / Amazon AU / AliExpress | ~A$15.00 |
| **608ZZ Bearings (10 pack) + 624ZZ Bearings (20 pack)** | 1 set | Jaycar / Amazon AU / AliExpress | ~A$14.00 |
| **Matte Black PETG Filament (Frame, Plates, Brackets, Carriers, ~1.8 kg)** | 2 spools | Siddament / Bambu Lab AU | ~A$44.00 |
| **Total Structure Hardware + Filament** | — | — | **~A$155.60** |
