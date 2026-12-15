# HUMAN ON DISPLAY — W15 Heart Ribcage + Takeover Clamp

**Worker**: W15 (Heart Ribcage + Takeover Clamp CAD)
**Board Zone**: Heart center `(190, 240)` on the `914 × 610 mm` landscape board (`LAYOUT.md` Y-down convention); ribcage backplate footprint `X = 123..257 mm`, `Y = 162..318 mm`.
**Printer Target**: Bambu Lab A1 Mini (`180 × 180 × 180 mm` build volume, 0.4 mm nozzle, **100% support-free**).
**Actuation Architecture**: **Single 9g servo (`SERVO_RIBCAGE`, PCA9685 ch. 10)** with a **two-stage dual-track cam** matching `firmware/human_on_display/behaviour.h` (`cfg_.separate_takeover_clamp = false` default).

---

## 1. Design Intent & Storytelling

The machine is halfway through building a metal ribcage around the half-relief silicone heart — copying human anatomy without understanding whether it is **protecting** the heart or **caging** it:

- **4 Active Curved Steel Ribs (`L1–L4`)** pivot from the Left Spine Rail, arching rightward over the heart with **4.5–6.0 mm clearance at rest** (no bolts ever pierce flesh).
  - `Rib 1 (Upper)`, `Rib 2 (Main + Takeover Clamp)`, and `Rib 3 (Mid)` use smooth cubic-Bézier flanged I-beam steel strap profiles with real M3 bolt-head bosses.
  - `Rib 4 (Bent/Misfit)` has a deliberate sharp mid-span dog-leg kink and a notched outer flange — reading immediately as a hammered-to-fit fabrication mistake.
- **6 Empty Mounting Posts (`L5` + `R1–R5`)** are cast integrally into the backplate with raised steel collars, alignment lugs, and dual-purpose **M3 heat-set insert bores (Ø4.6 × 5.5 mm)** over **M3 pilot holes (Ø2.8 mm)** — showing the planned ribs the machine never finished installing.
- **Maker's Marker Notes**: Flat riveted `"V1"` marker tab on the upper-left backplate (`board (121, 184)`) plus a flat strut boss near Rib 2's heel for the handwritten `"V1"` industrial paint-marker note.

---

## 2. Multi-Pose Renders

| Rest (`0°`) — 4.6–5.9 mm Clearance | Tightened (`38.5°`) — Stage 1 | Clamped (`55.0°`) — Stage 2 Takeover |
|---|---|---|
| ![Rest 3/4](renders/pose_01_rest_front34.png) | ![Tightened 3/4](renders/pose_02_tightened_front34.png) | ![Clamped 3/4](renders/pose_03_clamped_front34.png) |

| Side Profile — Rest (`0°`) | Side Profile — Clamped (`55°`) | Rear Cavity Mechanism |
|---|---|---|
| ![Rest Side](renders/pose_04_rest_side_profile.png) | ![Clamped Side](renders/pose_05_clamped_side_profile.png) | ![Rear Mechanism](renders/pose_06_rear_mechanism.png) |

### Top Layout & Ratchet/Escapement Interface Zone

![Top Layout with Ratchet Keep-Out](renders/pose_07_top_layout_ratchet.png)

**Interface & Keep-Out Verification** (board coordinates, `LAYOUT.md` Y-down):
- **Heart Center**: `(190, 240)` — local CAD origin `(0, 0, 0)` on front face of 6 mm MDF main board (`P0`).
- **Backplate Footprint**: `144 × 156 mm` (`X = 123..257`, `Y = 162..318`), with an open `86 × 126 mm` central window for the silicone half-relief heart.
- **Ratchet / Escapement Interface (`(280, 310)`, W5)**: The backplate's lower-right corner is chamfered inward (`X > 230, Y > 276`), leaving **>22 mm clear gap** to the 28 mm-radius escape wheel and pallet fork at `(280, 310)` (shown in translucent gold above). All moving linkages sit on the **left** side (`X = 136`), keeping the entire ratchet-facing edge static and low-profile.
- **Pipe Highway (`Y = 365`)**: Bottom edge of backplate ends at `Y = 318` (**47 mm clear**).
- **Peristaltic Pump (rear cavity behind `(150, 150)`)**: Rear servo mount sits behind `(190, 252)` (`X = 149..231`, `Y = 206..298`) — **>55 mm clear** of the pump.
- **Main Board Cutouts Required (6 mm MDF)**:
  1. Vertical crank-tail pass-through slot: `16 × 106 mm` centered at board `(136, 233)` (`X = 128..144`, `Y = 180..286`).
  2. Bowden tendon pass-through hole: `Ø4.0 mm` at board `(156, 220)`.

---

## 3. Two-Stage Single-Servo Mechanism & Motion Study

### Why Single-Servo Two-Stage?
In `firmware/human_on_display/behaviour.h`:
```cpp
float ribcage_tighten = clampf(fmaxf(t_heart * 0.70f, clamp_amt), 0.0f, 1.0f);
servos_.setTargetDeg(SERVO_RIBCAGE, ribcage_tighten * 55.0f);
```
- **Stage 1 (`0.0° → 38.5°`) — Tension Tightening**: `servo_dual_cam.stl` Track A rises smoothly by `6.4 mm`, driving the `4:1` `reduction_rocker.stl` → `spring_compliance_stage.stl` → `actuator_bar.stl` (`1.60 mm` linear travel) → rotating all 4 ribs inward by **`3.52°`** (`2.52 mm` at Rib 2 crest, **`5.87 mm`** at Rib 2 tip — right inside the 3–6 mm spec). Meanwhile Track B dwells at `0.0 mm`, so the takeover clamp stays retracted and clear (`+3.17 mm` gap).
- **Stage 2 (`38.5° → 55.0°`) — Takeover Attempt**: Track A holds a gentle dwell (`+0.5 mm` extra, ribs stay at `+0.36..+1.74 mm` clearance — never crushing the heart), while Track B rises **`7.5 mm`**, pulling a `1.0 mm` braided fishing-line tendon (routed through a `2 mm` PTFE liner over Rib 2's pivot axis so rib rotation induces `<0.2 mm` slack) to rotate `takeover_clamp_arm.stl` downward by **`19.0°`**. The soft TPU 95A `takeover_clamp_pad.stl` gently depresses the silicone heart dome by **`~4.5 mm`**.
- **Optional Dual-Servo Conversion**: If independent clamp timing is ever desired (`cfg_.separate_takeover_clamp = true` using `SERVO_CLAMP_ALT`), simply omit the tendon from Track B and tie it to a second 9g servo horn mounted adjacent to `servo_mount_rear.stl`.

![Motion Study Charts](renders/motion_study_charts.png)

### Key Pose Table (`analysis/motion_study.json`)

| Metric | Rest (`0.0°`) | Tightened (`38.5°`) | Clamped (`55.0°`) |
|---|---:|---:|---:|
| Cam Track A Lift (mm) | 0.00 | 6.40 | 6.90 |
| Cam Track B Lift (mm) | 0.00 | 0.00 | 7.50 |
| Actuator Bar Travel (mm) | 0.00 | 1.60 | 1.73 |
| Rib Closing Angle (deg) | 0.00° | 3.52° | 3.80° |
| Rib 2 Crest / Tip Inward Travel (mm) | 0.00 / 0.00 | 2.52 / **5.87** | 2.72 / 6.32 |
| Rib 1 Min Clearance to Heart (mm) | **5.94** | 1.68 | 1.33 |
| Rib 2 Min Clearance to Heart (mm) | **5.77** | 2.03 | 1.74 |
| Rib 3 Min Clearance to Heart (mm) | **4.59** | 0.78 | 0.47 |
| Rib 4 (Bent) Min Clearance to Heart (mm) | **4.57** | 0.68 | 0.36 |
| Clamp Pad Gap to Heart (mm) | **+6.74** (clear) | **+3.17** (clear) | **−4.55** (soft press) |

### Spring Compliance & Worst-Case Contact Force Analysis

Because hand-cast silicone hearts vary by `±2–4 mm` in height, the `spring_compliance_stage.stl` sits in series between the 4:1 rocker and the actuator bar so a stalled rib can never crush the silicone or strip the 9g servo:

| Compliance Option | Effective Stiffness | Worst-Case Over-Travel | Max Rib-Crest Contact Force | Est. Servo Torque (SG90 Stall = 147 N·mm) |
|---|---|---|---|---|
| **Option A (Recommended for ultra-soft touch)**: Drop-in Ø6×15 mm steel compression spring (0.5 mm wire) | `0.45 N/mm` | `1.60 mm` (full Stage 1 blocked) | **`0.31 N` (~32 gf)** | `15 N·mm` (**89.8% margin**) |
| **Option B (Zero extra hardware)**: Printed PETG serpentine flexure (`1.25 mm` wall) | `~6.96 N/mm` (FDM est.) | `0.80 mm` accidental contact | **`2.41 N` (~246 gf)** | `35 N·mm` (**76.2% margin**) |
| **Takeover Clamp Pad** (TPU 95A twin-leaf cushion + Ecoflex 00-30 heart in series) | `k_eff = 0.30 N/mm` | `4.55 mm` Stage 2 depression | **`1.38 N` (~141 gf)** | Included in Track B pull |

> **Honest note**: The analytical stiffness of the printed 1.25 mm PETG serpentine flexure is ~7 N/mm (stiffer than a 0.5 mm wire spring). It prevents hard binding for small misalignments (`<0.8 mm`) at zero hardware cost, but if your hand-cast heart runs taller than 41 mm, drop a cheap Ø6×15 mm light compression spring into the compliance pocket (or trim the flexure wall to 0.9 mm in `ribcage_parts.scad`) for feathery `<0.4 N` compliance.

### Quiet Operation (Zero Buzz, Zero Click)
- **No servo buzz at hold**: Cam Tracks A and B have low pressure angle (`<20°`) and flat dwell zones at `0°`, `38.5°`, and `55°`. Combined with firmware `servo_detach_ms = 650` and `servo_deadband_deg = 0.35°` (`config.h`), the PCA9685 cuts PWM after settling and the mechanism holds silently with zero hunting buzz.
- **No gear/endstop clatter**: Use an **MG90S** or quiet **SG90** at the slow firmware slew rate (`75 deg/s`, `config.h`), lubricate cam tracks with a smear of silicone grease, insert PTFE/nylon M3 washers in the 4 pivot clevises, and snap the 2× TPU `endstop_bumper.stl` pads into `servo_mount_rear.stl`.

---

## 4. Printed Parts List & STL Validation Results

All **14 STLs** were exported from OpenSCAD and validated with **both `trimesh` and `admesh`** (`validation_report.json`): **14/14 watertight, 14/14 manifold (`is_volume=True`, `winding_consistent=True`), 14/14 single-component (`comp=1`), 14/14 zero `admesh` defects, 14/14 fit Bambu Lab A1 Mini (`≤180×180×180 mm`)**.

| STL File | Qty | Material | BBox (mm) | Vol (cm³) | Est. Mass | Print Notes (0.2 mm layer, no supports) |
|---|---:|---|---|---:|---:|---|
| `ribcage_backplate.stl` | 1 | PLA / PETG | `144.0 × 156.0 × 10.0` | 58.08 | 32.4 g | Flat on bed, 4 walls, 20% gyroid |
| `rib_01_upper.stl` | 1 | PLA / PETG | `88.3 × 63.5 × 10.0` | 7.06 | 3.9 g | Flat on bed (web pocket up), 4 walls |
| `rib_02_main_clamp.stl` | 1 | PLA / PETG | `103.5 × 72.2 × 10.5` | 9.06 | 5.1 g | Flat on bed (web pocket up), 4 walls |
| `rib_03_mid.stl` | 1 | PLA / PETG | `98.4 × 69.5 × 10.0` | 8.05 | 4.5 g | Flat on bed (web pocket up), 4 walls |
| `rib_04_bent_misfit.stl` | 1 | PLA / PETG | `86.3 × 69.9 × 10.0` | 7.71 | 4.3 g | Flat on bed (web pocket up), 4 walls |
| `pivot_clevis.stl` | 4 | PETG / PLA | `16.0 × 16.4 × 11.0` | 0.78 | 1.8 g (4×) | Flat on base, 4 walls, 30% infill |
| `actuator_bar.stl` | 1 | PETG / PLA | `23.3 × 94.5 × 6.2` | 5.70 | 3.2 g | Flat on bed, 4 walls, 30% infill |
| `spring_compliance_stage.stl` | 1 | **PETG** | `42.0 × 25.3 × 6.0` | 2.19 | 1.2 g | Flat on bed, 3 walls, 100% infill in flexures |
| `reduction_rocker.stl` | 1 | PETG / PLA | `14.8 × 53.8 × 9.0` | 3.04 | 1.7 g | Flat on bed, 4 walls, 30% infill |
| `servo_dual_cam.stl` | 1 | PETG / PLA | `26.3 × 27.4 × 9.0` | 3.41 | 1.9 g | Flat on horn-pocket face, 0.16 mm layers |
| `servo_mount_rear.stl` | 1 | PETG / PLA | `82.0 × 92.0 × 21.5` | 40.49 | 22.6 g | Flat on base plate, 4 walls, 20% gyroid |
| `takeover_clamp_arm.stl` | 1 | **PETG** | `40.6 × 15.0 × 7.0` | 2.02 | 1.1 g | Flat on bed, 3 walls (return flexure) |
| `takeover_clamp_pad.stl` | 1 | **TPU 95A** (or PLA+foam) | `24.2 × 13.1 × 14.0` | 1.20 | 0.7 g | Flat on side, 2 walls, 15% gyroid |
| `endstop_bumper.stl` | 2 | **TPU 95A** (or PLA+foam) | `9.0 × 9.0 × 10.0` | 0.38 | 0.4 g (2×) | Flat on base stem, 2 walls |

**Total filament**: ~85–95 g (fits easily on **2 A1 Mini print plates**: Plate 1 = backplate + 4 ribs; Plate 2 = rear mechanism + clevises + TPU pads).

---

## 5. Hardware BOM (Metric, AUD)

*Note: Individual retail prices/SKUs below are marked **UNVERIFIED** — check current listings at Core Electronics, Jaycar, Bunnings, or AliExpress AU before purchasing.*

| Item | Spec | Qty | Typical AU Supplier | Est. Cost (AUD) |
|---|---|---:|---|---:|
| 9g Micro Servo | SG90 or MG90S (MG90S quieter/stronger) | 1 | Core Electronics / Jaycar / AliExpress (**UNVERIFIED**) | ~A$4–9 |
| M3 × 16 mm Bolts + Nyloc Nuts | Stainless or black oxide (4 pivots + 8 clevis mounts + 6 linkage pins) | 18 | Bunnings / AliExpress (**UNVERIFIED**) | ~A$4 |
| M3 × 6 mm Decorative Hex/Socket Bolts | Thread into rib bosses for forged-steel realism | 8 | Bunnings / AliExpress (**UNVERIFIED**) | ~A$2 |
| M3 Nylon / PTFE Washers | 0.5 mm thick, quiet zero-play rib pivots | 8 | Jaycar / AliExpress (**UNVERIFIED**) | ~A$2 |
| M3 × 5 mm Brass Heat-Set Inserts | 4.6 mm OD (6 empty rib posts — optional, M3 pilot holes also work) | 6 | Core Electronics / AliExpress (**UNVERIFIED**) | ~A$2 |
| M2 × 8 mm Self-Tapping Screws | 2× servo ears + 2× cam-to-stock-horn | 4 | Included with servo / AliExpress (**UNVERIFIED**) | A$0–1 |
| 6G (3.5 mm) × 16 mm Wood Screws | Mount backplate & rear servo bracket to 6 mm MDF board | 10 | Bunnings (**UNVERIFIED**) | ~A$2 |
| Braided Fishing Line (20–30 lb) + 2 mm PTFE Tube | ~250 mm tendon for Stage 2 takeover clamp | 1 | Kmart / BCF / AliExpress (**UNVERIFIED**) | ~A$2 |
| Optional Light Compression Spring | Ø6 × 15 mm, 0.5 mm wire (`k ≈ 0.45 N/mm`) | 1 | Bunnings / Jaycar / AliExpress (**UNVERIFIED**) | ~A$2 |

---

## 6. Assembly, Servo Linkage Setup & Adjustment Procedure

### Step-by-Step Assembly
1. **Board Prep**: Cut the `16 × 106 mm` vertical slot at board `(136, 233)` and drill the `Ø4 mm` tendon hole at `(156, 220)` in the 6 mm MDF main board.
2. **Backplate & Empty Posts**: Press 6× M3 heat-set inserts into the 6 empty mounting posts (`L5`, `R1–R5`) with a soldering iron at ~210°C (or leave bare as tapped M3 pilot holes). Bolt `ribcage_backplate.stl` to the front of the main board.
3. **Mount Active Ribs (`L1–L4`)**: Bolt the 4× `pivot_clevis.stl` brackets onto the Left Spine Rail with 2× M3×16 bolts + rear hex nuts each. Slide each rib's crank tail through the backplate slot, sandwich two M3 nylon washers around the heel, and secure with an M3×16 pivot bolt + nyloc nut tightened **just** until axial play disappears (must swing freely under gravity). Thread decorative M3×6 bolts into the rib strap bosses.
4. **Mount Takeover Clamp on Rib 2**: Bolt `takeover_clamp_pad.stl` onto `takeover_clamp_arm.stl` (snug-free swivel), then bolt the arm to Rib 2's crest boss (`U=42, V=36.5`) with the return-flexure whisker tucked gently under Rib 2's inner flange.
5. **Rear Cavity Mechanism**: Bolt `servo_mount_rear.stl` to the rear of the main board centered at board `(190, 252)`. Snap in the 2× TPU `endstop_bumper.stl` pads. Mount `reduction_rocker.stl` on the M3 pivot post. Couple `actuator_bar.stl` to all 4 rib crank tails with M3 pins, then link the bar to the rocker output via `spring_compliance_stage.stl`.
6. **Zero the Servo BEFORE Attaching the Cam**:
   - Power the controller and run `TEST RIBCAGE` or command `SERVO_RIBCAGE` to `0.0°` (`1100 µs` per `config.h`).
   - Screw `servo_dual_cam.stl` onto the stock 9g straight horn with 2× M2 screws, then press the horn onto the servo shaft so **Track A's base radius (`0°`) just touches the rocker follower nose** with zero preload.
7. **Rig the Stage 2 Takeover Tendon**:
   - Feed a `~200 mm` length of braided fishing line from the clamp arm's pull ear, through Rib 2's heel guide eye, through the `Ø4 mm` board hole (lined with a `30 mm` snippet of `2 mm` PTFE tube), and tie off to Cam Track B's anchor ear.
   - **Adjustment**: At `SERVO_DEG = 0°` and `38.5°`, the tendon should have **~0.5–1.0 mm of light slack** so the clamp stays completely retracted during normal tension. At `55.0°`, verify the pad swings smoothly down and presses gently against your fingertip (should feel softer than pressing a keyboard key!).
8. **Final Clearance Check with Silicone Heart**:
   - Place the cast silicone heart in the central window. Confirm **3–6 mm air gap** under all 4 ribs at `0°`.
   - Sweep `0° → 38.5°`: all 4 ribs should visibly close inward `3–6 mm` with **zero hard contact** and silent motion.
   - Sweep `38.5° → 55.0°`: the clamp pad should visibly press onto the heart crest without stalling or buzzing the servo. Fine-tune `min_us` / `max_us` over Serial CLI if needed.

---

## 7. Steel-Look Painting, Rust & Weathering Guide (Beginner-Friendly)

1. **Prep**: Lightly sand top layer lines on the ribs with 240–400 grit sandpaper. **Mask all M3 pivot bores and cam/linkage sliding surfaces** (never paint moving contact faces!).
2. **Base Coat**: 2 thin coats of matte black primer/spray (Bunnings Krylon/Dulux matte black).
3. **Forged Steel Dry-Brush**: Load a stiff flat brush with dark gunmetal/silver metallic acrylic, wipe 90% off on paper towel, and briskly dry-brush across the raised flanges, bolt bosses, and backplate rails so recessed web channels stay dark oil-grime black.
4. **Rust & Age**: Sponge tiny dabs of burnt umber + raw sienna + a pinpoint of burnt orange acrylic into the seams, empty mounting post collars, and heavily along the kinked scar of **Rib 4 (the bent/misfit rib)**.
5. **Maker's Marker Notes**: Use a fine white or silver industrial paint marker (e.g. Uni Paint PX-21) to hand-write `"V1"` on Rib 2's strut boss and the upper-left backplate tab, plus clinical arrows pointing at empty posts `R1–R5`. Age lightly with a diluted brown/black wash.
6. **Blood & Clear Coat**: Seal with matte clear varnish **before** adding selective dark dried-blood pooling in the backplate seams (keep moving pivot clevises and rib undersides clean!).

---

## 8. Physical Print Testing Checklist (Honest Status)

All 14 STLs are **mathematically and topologically verified** (watertight, manifold, A1 Mini fit, kinematic clearances, and analytical force bounds), **NOT yet physically printed on an A1 Mini**. Before final installation, physically verify:
- [ ] M3 pivot clevis axial clearance (`9.6 mm` gap for `9.0 mm` rib + 2× washers) — adjust XY contour compensation if ribs bind.
- [ ] `spring_compliance_stage.stl` PETG flexure stiffness — test by hand; if stiffer than desired for your silicone heart's shore hardness, drop in a `Ø6×15 mm` light steel compression spring.
- [ ] Stock 9g servo horn pocket (`22 × 5.4 mm`) in `servo_dual_cam.stl` — SG90/MG90S clone horns vary by `±0.4 mm` in width; light file fit if snug.
- [ ] Tendon slack calibration at `38.5°` vs `55.0°` with the actual cast silicone heart in place.
