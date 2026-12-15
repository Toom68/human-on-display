# W7 — Eye Mechanisms CAD Package (`HUMAN ON DISPLAY`)

Parametric, 3D-printable animatronic eye mechanism family engineered for the **HUMAN ON DISPLAY** wall-mounted kinetic artwork (914 × 610 mm landscape, ~90 mm total wall depth, Bambu Lab A1 Mini 180 × 180 × 180 mm FDM printer).

All 5 eye modules fit strictly within **≤ 39.5 mm depth behind the front surface plane (`Z = 0`)** and **≤ 60.0 mm width**, use standard **9g micro servos (SG90 / MG90S)** on **removable rear service plates**, and are driven by silent pushrod linkages (no internal gears).

---

## 1. Open-Source Animatronic Eye Research & Adaptation Decision

Three real open-source animatronic eye mechanisms were evaluated before designing our CAD package:

| Project & URL | Author & License | Architecture & Servos | Depth / Fit Assessment | Verdict |
|---|---|---|---|---|
| **EyeMech ε3.2** ([GitHub](https://github.com/will-cogley/EyeMech_Epsilon), [Printables #1220172](https://www.printables.com/model/1220172-animatronic-eye-mechanism-e31)) | Will Cogley / NM Robotics — **CC BY-NC-SA 4.0** (non-commercial, share-alike, attribution) | Dual coupled eyes (63 mm IPD), 6× 9g servos (SG90/MG90S/M0090), print-in-place captive cone pivots & rear pushrods | Dual-eye rig; depth & width exceed a single 60 mm isolated socket, and our artwork requires 5 scattered, revision-differentiated single eyes (no stereo pairs that read as a face). | **Adapted architecture** (credited below): adopted its concentric pan/tilt gimbal, rear pushrod layout, spherical eyelid shells, and 9g servo fit strategy into custom shallow single-eye OpenSCAD modules. |
| **Compact Single & Double Animatronic Eyes** ([Tinkster / Instructables](https://tinkster.dev/project/animatronic-eyes-double-and-single-3d-printed-compact-with-arduino)) | MorganManly — **CC BY-NC-SA** | Single or dual eye, 6× MG90S/SG90 (4× for single with 4 independent eyelids), 1 mm steel wire pushrods, M3 heat-set inserts | Good single-eye reference using 1 mm steel wire linkages, but uses 4 servos per single eye and a deeper rear servo bay (> 55 mm behind front face). | **Reference only**: validated 1.0 mm steel wire pushrod sizing (`Ø1.4 mm` clearance holes) and support-free PLA printing, but rejected 4-servo depth/cost. |
| **Animatronic Eyes (Singular)** ([Printables #815908](https://www.printables.com/model/815908-animatronic-eyes-singular/files)) | ParksPrinter — Printables Standard Digital File License | Single eye, SolidWorks `.sldprt`, M2 ball-joint tie-rod ends, threaded rods, captive pins | Explicitly noted by author as *"Needed further refinement"*; relies on M2 tie-rod hardware & SolidWorks proprietary source, not parametric FDM-native. | **Rejected**: too hardware-heavy for a lean A$200–350 beginner build. |

### Attribution & Why Custom Parametric OpenSCAD
Our mechanism architecture is **inspired by and adapted from Will Cogley's EyeMech lineage** (CC BY-NC-SA 4.0, [github.com/will-cogley/EyeMech_Epsilon](https://github.com/will-cogley/EyeMech_Epsilon)), re-engineered from scratch in parametric OpenSCAD (`cad/eyes/scad/`) specifically to:
1. Isolate each eye into an independent **≤ 60 mm wide** module (breaking face symmetry across the 914 × 610 mm board).
2. Compress total rear depth to **≤ 39.5 mm behind `Z = 0`** by laying the 9g servos flat (`12.0 mm` width along Z) on a **removable rear service plate** (servos swap out from behind the backing board without disturbing front silicone/flesh).
3. Drive both upper and lower eyelids on the Dominant eye from **ONE extra 9g servo** via an asymmetric dual-hole horn (saving 3 servos vs 4-lid designs).

---

## 2. Five-Eye System Summary & Depth Budget

Coordinate system across all modules: `Z = 0` is the front bezel / board surface plane; `+Z` is forward half-relief protrusion (eyeball front pole at `+6.0 mm`, except Hidden eye recessed inside dark cavity at `-4.5 mm`); `-Z` is depth behind the front surface plane.

| # | Eye Module | Board Pos (mm) | Motion / DOF | 9g Servos | Face Footprint (mm) | Depth Behind `Z=0` (mm) | Key Feature |
|---|---|---|---|---:|---:|---:|---|
| 1 | **Dominant** (`eye_dominant.scad`) | `(370, 140)` | Pan ±35°, Tilt ±25°, Blink/Squint/Wide | 3 | `60.0 × 60.0` | `39.5` | Concentric upper+lower smooth eyelid cores for silicone skin; 1-servo asymmetric blink |
| 2 | **REV4** (`eye_simple_pantilt.scad` + `rev4_occluding_gear.scad`) | `(795, 330)` | Pan ±35°, Tilt ±25° + passive occluding gear | 2 | `58.0 × 58.0` | `39.5` | 5-tooth Ø72 mm thin occluding gear on offset hub (`ΔX = +26 mm`) with rear 24T mod-1.0 passive drive pinion |
| 3 | **Crossed-Out** (`eye_simple_pantilt.scad`) | `(110, 470)` | Pan ±35°, Tilt ±25° (off-target in firmware) | 2 | `58.0 × 58.0` | `39.5` | Identical hardware to REV4; firmware adds deliberate ~6–10° gaze error |
| 4 | **Trapped** (`eye_trapped.scad`) | `(505, 250)` *(reconciled from 360 typo)* | Pan-only ±32° | 1 | `38.0 × 38.0` front (`44 × 54` rear) | `38.5` | Chamfered octagonal bezel clears surrounding gear cluster; no gimbal ring needed |
| 5 | **Hidden** (`eye_hidden.scad`) | `(440, 330)` | Rotate-out reveal (86° swing) | 1 | `60.0 × 56.0` | `39.0` | Swings out of opaque left shroud into dark recessed cavity only when room is empty |
| — | **Total across artwork** | — | — | **9 servos** | All ≤ 60 mm | All ≤ 39.5 mm | Every module has a 4-bolt M3 removable rear service plate |

---

## 3. Hidden-Eye Reveal Mechanism Trade-Off Study

Three reveal architectures were evaluated for the Hidden Eye at the dark inlet cavity `(440, 330)`:

| Criterion | A. Linear Slide-Out (Rail / Rack) | B. Rotate-Out Swing Arm *(Selected)* | C. Mechanical Iris Shutter |
|---|---|---|---|
| **Depth behind `Z=0`** | 48–60 mm (rack/leadscrew) or wide > 95 mm lateral rail | **39.0 mm** (vertical 9g servo behind opaque left shroud) | 25–30 mm, but leaves eye stationary behind blades |
| **Acoustic Quietness** | Poor — FDM linear rails bind/squeak; rack gears chatter | **Excellent** — single direct-drive rotary pivot, zero sliding friction | Fair — 6 overlapping PLA blades rub continuously |
| **Part Count & Printability** | 6–8 parts, tight rail clearances | **3 parts** (`housing`, `swing_arm`, `rear_plate`), forgiving tolerances | 9–12 tiny blade/pin parts, fragile on 0.4 mm FDM |
| **Horror Staging** | Mechanical drawer feel | **Organic peeking** — eye slides sideways out of pitch-black shadow and snaps back when approached | Camera-lens feel (too clean/optical) |
| **Servo Count (1 vs 2)** | 1 servo (reveal) + 1–2 (gaze) | **1 servo fixed gaze** (recommended: eye only appears when room is empty, so viewer never sees it track; saves A$4–6 & 10 mm depth). Optional 2-servo pan is unnecessary because the eye retracts the instant mmWave detects entry. | 1 servo (shutter) + 1–2 (gaze) |

**Decision**: Implemented **Option B — 1-servo direct-drive Rotate-Out Swing Arm** (`eye_hidden.scad`). Pivot at `(-10.0, -16.0)`, arm radius `20.0 mm`:
- **Retracted (`128°`)**: eyeball center at `(-22.3, -0.2, -16.5)` — right edge at `X = -10.3 mm`, **6.3 mm behind** the opaque left shroud edge (`X = -4.0 mm`), completely invisible in the pitch-black cavity.
- **Peeking (`42°`)**: eyeball center at `(+4.9, -2.6, -16.5)` — centered in the `24 × 26 mm` beveled viewing window, peering out from `4.5 mm` inside the dark shadow.

---

## 4. Servo Horn Linkage Math & Kinematics

All servos are standard **9g micro servos (SG90 / MG90S)**: body `22.5 × 12.0 × 22.7 mm`, total height `29.5 mm`, spline **20T Ø4.8 mm**, typical linear range `±60°` (`1000–2000 µs` PWM, center `1500 µs`, ~`11.1 µs/deg`).

### Governing Pushrod Equation
For a lever of radius \( R_{\text{eye}} \) driven by a parallel servo horn of radius \( r_h \) via a straight Z-axis pushrod:
\[
\Delta Z = R_{\text{eye}} \sin(\theta_{\text{eye}}) = r_h \sin(\theta_{\text{servo}}) \implies \theta_{\text{servo}} = \arcsin\!\left(\frac{R_{\text{eye}}}{r_h} \sin(\theta_{\text{eye}})\right)
\]

### Module Kinematics Table

| Axis / Mechanism | Lever \(R_{\text{eye}}\) (mm) | Horn \(r_h\) (mm) | Target Eye Range | Linear Stroke \(\Delta Z\) (mm) | Required Servo Angle \(\theta_{\text{servo}}\) | Approx. PWM Range (µs) |
|---|---:|---:|---|---:|---:|---|
| **Pan** (Dominant, REV4, Crossed-out) | `11.5` | `10.0` | `±35°` | `±6.60` | `±41.3°` | `1040 – 1960` |
| **Tilt** (Dominant, REV4, Crossed-out) | `11.5` | `10.0` | `±25°` | `±4.86` | `±29.1°` | `1175 – 1825` |
| **Upper Eyelid** (Dominant) | `11.0` | `10.0` (outer hole) | `-2°` (closed) to `+50°` (wide) | `±4.8` | `±28.5°` (shared) | `1185 – 1815` |
| **Lower Eyelid** (Dominant) | `13.0` | `7.0` (inner hole) | `+2°` (closed) to `-36°` (wide) | `±4.2` | `±28.5°` (shared) | `1185 – 1815` |
| **Trapped Pan** (Pan-only) | `10.5` | `8.0` | `±32°` | `±5.56` | `±44.1°` | `1010 – 1990` |
| **Hidden Reveal** (Direct drive) | `20.0` (direct) | Direct spline | `128°` (hide) ↔ `42°` (peek) | `86°` arc | `86°` (`±43°` from mid) | `1020 – 1980` |

**Eyelid Coupling Note (Right-Hand Rule Verified)**:
Both the upper lid rear tab (`Y = +11.0 mm`, above pivot) and lower lid rear tab (`Y = -13.0 mm`, below pivot) close their respective lids when pushed **forward (`+Z`)** and open when pulled **backward (`-Z`)**. Mounting both pushrods onto the **same side** of `servo_horn_eyelid_dual.stl` at `r = 10.0 mm` (upper) and `r = 7.0 mm` (lower) produces natural asymmetric human blink motion (~1.4× more upper-lid travel than lower-lid travel) from a single servo.

**Tilt/Pan Cross-Coupling Note**:
Because the tilt lug sits at `Z = -7.2 mm` behind the eyeball center, panning `±35°` shifts the tilt lug laterally by `ΔX = ±4.1 mm`. Over the `16.8 mm` pushrod length, this introduces `< 1.8°` of pitch coupling at extreme pan corners — imperceptible visually and easily compensated in firmware if desired.

---

## 5. Multi-Pose Mechanism Renders

| Dominant — Neutral (`0°, 0°, 75% open`) | Dominant — Look + Squint (`+30°, +18°, 35%`) | Dominant — Rear Service Plate & Blink |
|---|---|---|
| ![Dominant neutral](renders/dominant_neutral.png) | ![Dominant look squint](renders/dominant_look_squint.png) | ![Dominant rear blink](renders/dominant_blink_rear.png) |

| REV4 — Occluding Gear Gap (Eye Visible) | REV4 — Occluding Gear Tooth (Eye Covered) | Trapped — Pan Left (`-30°`) |
|---|---|---|
| ![REV4 open](renders/rev4_occluding_open.png) | ![REV4 covered](renders/rev4_occluding_covered.png) | ![Trapped pan left](renders/trapped_pan_left.png) |

| Hidden — Retracted (100% Hidden) | Hidden — Peeking (Room Empty) | Hidden — Rear Service Plate |
|---|---|---|
| ![Hidden retracted](renders/hidden_retracted.png) | ![Hidden peeking](renders/hidden_peeking.png) | ![Hidden rear](renders/hidden_rear_service.png) |

*(Additional render: `renders/trapped_pan_right.png` showing Trapped eye rear servo & pushrod at `+30°` pan.)*

---

## 6. STL Validation Results & Bambu Lab A1 Mini Print Settings

Every STL was generated with OpenSCAD and validated with **both `trimesh` and `admesh`** (`cad/eyes/build_and_validate.py`, full JSON in `validation_report.json`). All 20 parts are **watertight, manifold, positive-volume, single-component**, and fit well within the **180 × 180 × 180 mm** Bambu Lab A1 Mini bed.

| STL File | Qty to Print | BBox X × Y × Z (mm) | Volume (cm³) | Faces | Watertight / Manifold | Layer Height & Orientation |
|---|---:|---|---:|---:|:---:|---|
| `eyeball_24mm_gimbal.stl` | 3 (Dom, REV4, Cross) | `23.91 × 25.69 × 20.17` | 2.80 | 8,756 | PASS | `0.12 mm`, flat rear down, tree support on rear lug |
| `eyeball_24mm_trapped.stl` | 1 | `24.69 × 23.91 × 20.17` | 2.78 | 8,800 | PASS | `0.12 mm`, flat rear down |
| `eyeball_24mm_hidden.stl` | 1 | `23.98 × 23.98 × 22.17` | 4.28 | 6,848 | PASS | `0.12 mm`, flat rear boss down |
| `dominant_housing.stl` | 1 | `60.00 × 60.00 × 36.00` | 21.94 | 6,000 | PASS | `0.20 mm`, face-down (as exported), no supports |
| `dominant_pan_yoke.stl` | 3 (Dom, REV4, Cross) | `30.40 × 34.80 × 19.90` | 1.31 | 3,966 | PASS | `0.12 mm`, rear arch down, light tree support |
| `dominant_eyelid_upper.stl` | 1 | `32.90 × 16.90 × 23.88` | 1.22 | 11,358 | PASS | `0.12 mm`, tree support, sand outer face smooth |
| `dominant_eyelid_lower.stl` | 1 | `36.50 × 17.60 × 23.88` | 1.26 | 11,350 | PASS | `0.12 mm`, tree support, sand outer face smooth |
| `dominant_rear_plate.stl` | 1 | `60.00 × 60.00 × 17.50` | 16.91 | 3,700 | PASS | `0.20 mm`, flat back down, no supports |
| `servo_horn_single_10mm.stl` | 7 | `15.80 × 7.20 × 2.20` | 0.14 | 780 | PASS | `0.12 mm`, flat down (or use stock SG90 horn) |
| `servo_horn_eyelid_dual.stl` | 1 | `15.90 × 7.40 × 2.40` | 0.16 | 1,040 | PASS | `0.12 mm`, flat down |
| `simple_housing.stl` | 2 (REV4, Cross) | `58.00 × 58.00 × 36.00` | 21.23 | 4,424 | PASS | `0.20 mm`, face-down, no supports |
| `simple_rear_plate.stl` | 2 (REV4, Cross) | `58.00 × 58.00 × 17.50` | 13.09 | 2,826 | PASS | `0.20 mm`, flat back down, no supports |
| `rev4_gear_mount.stl` | 1 | `14.00 × 33.00 × 10.60` | 1.39 | 1,556 | PASS | `0.16 mm`, flat flange down, 4 walls |
| `rev4_occluding_gear.stl` | 1 | `69.61 × 71.90 × 7.00` | 8.82 | 2,020 | PASS | `0.16 mm`, pinion down, light brim |
| `rev4_gear_cap.stl` | 1 | `12.50 × 12.50 × 2.00` | 0.23 | 512 | PASS | `0.16 mm`, flat down |
| `trapped_housing.stl` | 1 | `44.00 × 52.00 × 35.00` | 17.98 | 4,176 | PASS | `0.20 mm`, face-down, no supports |
| `trapped_rear_plate.stl` | 1 | `44.00 × 54.00 × 17.50` | 10.86 | 2,180 | PASS | `0.20 mm`, flat back down, no supports |
| `hidden_housing.stl` | 1 | `60.00 × 56.00 × 35.50` | 28.25 | 3,768 | PASS | `0.20 mm`, face-down, no supports |
| `hidden_swing_arm.stl` | 1 | `30.20 × 24.40 × 11.00` | 1.93 | 1,220 | PASS | `0.16 mm`, flat side down (as exported), 4 walls |
| `hidden_rear_plate.stl` | 1 | `60.00 × 56.00 × 19.50` | 13.95 | 2,196 | PASS | `0.20 mm`, flat back down, no supports |

**Filament total**: ~185 cm³ (~230 g PLA/PETG, < A$6 of filament). Print eyeballs in matte white/ivory PLA for easy painting; print housings & rear plates in matte black PLA/PETG to disappear inside dark cavities.

---

## 7. Hardware BOM, Quietness & Lubrication

| Item | Qty | Spec | Notes / AUD Estimate |
|---|---:|---|---|
| **9g Micro Servos** | 9 (buy 10-pack for 1 spare) | **MG90S** (preferred for Dominant) or **SG90** (lighter/cheaper for Hidden/Trapped) | UNVERIFIED exact live price: typically ~A$25–40 for a 10-pack on Amazon AU / eBay AU / AliExpress, or ~A$5–8 ea at Core Electronics / Jaycar. |
| **Pushrod wire** | 1 m | `1.0–1.2 mm` steel music wire or straightened jumbo paperclips | ~A$2–5 (Bunnings / hobby shop / stationery). |
| **M3 × 10 mm machine screws** | 25 | Rear service plates (4 per eye) + board mounting + REV4 gear mount/cap + Hidden eyeball | ~A$5 (Bunnings / Jaycar). |
| **M2 × 8 mm screws / 2 mm pins** | 30 | Servo tab mounting (18×) + gimbal/eyelid pivot pins (12×) | ~A$5 (or cut 2 mm brass/steel rod / 1.75 mm filament pins for light pivots). |
| **Silicone or PTFE dry grease** | 1 tube | Plastic-safe silicone grease (e.g. Super Lube PTFE or plumbing silicone grease) | ~A$8–12 (Bunnings). **Never use petroleum oil/WD-40 on PLA/PETG.** |

### Quiet Operation & Anti-Hunting Guidelines
1. **Lubricate all sliding contacts**: Apply a thin smear of **plastic-safe PTFE/silicone grease** to:
   - M2 gimbal & eyelid pivot bores before inserting pins,
   - `rev4_gear_mount` Ø8.0 mm stub axle and thrust face before fitting `rev4_occluding_gear`,
   - Pushrod Z-bend holes in eyeballs and horns.
2. **Eliminate servo hunting (buzzing)**:
   - Drive servos via a **PCA9685** or clean hardware PWM with a **dedicated 5 V / 3–5 A rail** (brownouts cause jitter/buzz).
   - In firmware, apply a **deadband of ±1.5°** on radar tracking targets, smooth-ramp target angles (slew-rate limit), and **detach / stop PWM** (`0%` duty) on the Hidden Eye servo once retracted (it holds position silently with zero power!).
   - Mount each module to the MDF backing board with a **1 mm EVA foam or thin silicone washer** under the front bezel to decouple servo vibration from the large MDF soundboard!

---

## 8. Assembly, Eyelid Silicone Skin & Calibration Procedure

### A. Eyeball Painting & Finishing (Beginner-Friendly)
1. Sand `eyeball_24mm_*.stl` lightly (`400 → 800` grit) and prime in matte ivory/off-white.
2. Paint iris details inside the `Ø11.0 mm` recessed well (pupil centered in the `Ø3.8 mm` dimple); add fine red scleral veins with a 00 brush or frayed red embroidery thread.
3. For **Dominant Eye**: pour a drop of **clear UV resin** (or 3 coats of gloss polyurethane varnish) into the 11 mm iris recess to create a domed refractive cornea catchlight.
4. For **REV4 Eye**: brush a thin matte/satin cloudy wash over the iris for the aged, cataract look.

### B. Mechanical Assembly (Dominant / Simple / Trapped)
1. **Bench-zero every servo BEFORE installing horns**: command `1500 µs` (90° neutral) on all 9 servos.
2. Screw servos into the **rear service plate** cradles (`2× M2 × 8 mm` per servo).
3. Install `dominant_pan_yoke` into `housing` using two M2 pivot pins along Y (`Y = ±15.8 mm`). Grease bores first.
4. Seat `eyeball_24mm_gimbal` inside the pan yoke and insert two short M2 pins along X (`X = ±13.7 mm`). Confirm silky smooth hand movement in pan & tilt.
5. *(Dominant only)*: Slide `dominant_eyelid_upper` and `dominant_eyelid_lower` over the eyeball, align their concentric X-axis collars (`X = ±15.7` and `±17.5`), and insert two M2 pivot pins through the housing's side bosses.
   - **Silicone skin tip**: Cast a `0.6–0.8 mm` thin pigmented silicone sheet (Ecoflex 00-30 / Dragon Skin FX-Pro), glue its front edge to the smooth eyelid outer core with Sil-Poxy, and tuck the outer perimeter behind the front bezel so it stretches organically during blinks without wrinkling.
6. Cut `1.0 mm` steel wire pushrods (~`22–25 mm` raw length), bend a **Z-bend** on the eyeball/yoke/eyelid end, thread through the lug, bolt the rear service plate on (`4× M3 × 10 mm`), and mark/bend the servo-horn end with eyeball centered and servo at `1500 µs`.
7. **REV4 Occluding Gear**: Bolt `rev4_gear_mount` onto the right-hand M3 holes (`X = +23.5, Y = ±12.0`) of REV4's `simple_housing`. Grease the Ø8.0 mm axle, slide on `rev4_occluding_gear`, and secure with `rev4_gear_cap` + `M3 × 10 mm` screw (tighten just shy of binding so it spins freely off the adjacent gear train).

### C. Software Calibration & Zeroing
1. Power up in **Subsystem Calibration Mode** (all servos commanded to `1500 µs`).
2. Verify each eyeball looks dead-straight forward; trim `center_us` in firmware (`±80 µs`) rather than forcing linkage bends.
3. Slowly jog each axis in `10 µs` increments to record hard-stop-safe `min_us` and `max_us` **before** running automated tracking:
   - Dominant / Simple Pan: target `±35°`
   - Dominant / Simple Tilt: target `±25°`
   - Dominant Eyelids: record `blink_closed_us` (lids just kiss — **never overdrive closed** or the servo stalls and buzzes!), `squint_us`, `neutral_us`, and `wide_us`.
   - Crossed-Out Eye: apply a fixed firmware offset (e.g., `+7°` pan, `-5°` tilt) on top of the tracked target so it visibly aims slightly off-target.
   - Hidden Eye: record `retracted_us` (fully behind shroud) and `peeking_us` (centered in window); disable PWM 300 ms after reaching `retracted_us`.

### D. Rear Service Access
If a 9g servo strips or dies during exhibition:
1. Open the rear service cavity behind the backing board.
2. Remove the **4× M3 rear plate screws** on the affected eye module.
3. Pull the rear service plate straight back (`-Z`), unhook the Z-bend pushrod(s), swap the servo (`2× M2`), re-zero, and bolt the plate back on — **zero disruption to front organs, blood, or silicone flesh**.

---

## 9. Honest Status — What Still Needs Physical Print Testing

Everything in this package is **CAD-verified and mesh-validated (20/20 STLs watertight/manifold)**, NOT yet physically printed on a Bambu Lab A1 Mini. Before printing all 5 eyes, run a **1-eye test print** (Dominant housing + yoke + eyeball + rear plate + horns) to verify:
1. **20T Ø4.8 mm printed servo horn spline fit**: FDM spline bores vary by ±0.15 mm across filaments and SG90 vs MG90S batches; test `servo_horn_single_10mm.stl` first (or use the stock injection-molded SG90/MG90S horns, which fit the exact same 10 mm radius!).
2. **SG90 vs MG90S cradle clearance (`TOL_PRESS = 0.12 mm`)**: Cheap clone SG90s vary by up to 0.4 mm in body length; adjust `TOL_PRESS` in `eye_params.scad` if your batch is tight.
3. **Eyelid silicone skin stretch tension**: Thin silicone over `dominant_eyelid_upper/lower` adds a small elastic restoring force — confirm an MG90S (higher torque than plastic-gear SG90) is used on the Dominant eyelid servo.
4. **REV4 passive 24T mod-1.0 pinion meshing**: Confirm exact center-to-center distance with the adjacent gear from W5's gear-field layout once integrated.
